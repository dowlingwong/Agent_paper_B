"""Independent attack on ae007a759 (v6 ruling points 2 and 5) — local/20261217-46.

Cases the author did not plant: released-loop stop/cap shapes, unequal histories
behind the last ledger trial, parent-killed / guard-killed / parent-loop-exception
CPU guards, descriptor and timing checks, and the seven start configurations.
No repairs of the author's code are included; failing tests are findings.
"""
from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_pair_check as PC
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256
from r1.tests import test_a4_pilot_batch as T
from r1.tests.test_a4_v40_independent import SKIP, _run_pair, _valid_proposal

THREADS = {k: "1" for k in AR.THREAD_VARS}
linux_only = pytest.mark.skipif(not sys.platform.startswith("linux"),
                                reason="Linux process checks")


def _pid_gone(pid: int) -> bool:
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return True
    except PermissionError:
        return False
    return False


def _a4_row(seq, trial, epoch, action, history, proposal="p"):
    return {
        "seq": seq, "prev": "0" * 64, "hash": "0" * 64,
        "record": {
            "prefix_sha256": hashlib.sha256(history.encode()).hexdigest(),
            "proposal_sha256": hashlib.sha256(proposal.encode()).hexdigest(),
            "charges": {"worker_runs_used": trial - 1, "llm_calls_used": 0},
            "randomization": {"action_selected": action, "epoch": epoch,
                              "request_index": trial},
        },
    }


def _append_rows(cdir, trial, rows_spec):
    path = cdir / "a4_ledger.jsonl"
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    for epoch, action, history in rows_spec:
        rows.append(_a4_row(len(rows), trial, epoch, action, history))
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def _set_snapshot(cdir, ended_on):
    path = cdir / "snapshots" / "final.json"
    doc = json.loads(path.read_text())
    doc["final"] = True
    doc["ended_on"] = ended_on
    path.write_text(json.dumps(doc, sort_keys=True) + "\n")


def _append_stop(cdir, trial, history=None):
    history = history if history is not None else f"h-{trial}-E0"
    _append_rows(cdir, trial, [("E0", "stop", history)])
    _set_snapshot(cdir, "stop")


# --------------------------------------------------------------------------- pair attack

def test_attack_stop_at_trial_one_and_different_stop_trials(tmp_path):
    # Stop at trial 1 in both arms (empty ledger, one E0 stop row).
    fx = T._pair_fixture(tmp_path / "trial1", n_trials=1, arms=("F", "X"))
    for arm in ("F", "X"):
        cdir = fx["cdirs"][arm]
        (cdir / "ledger.jsonl").write_text("")
        path = cdir / "a4_ledger.jsonl"
        path.write_text(json.dumps(_a4_row(0, 1, "E0", "stop", "h-1-E0"), sort_keys=True) + "\n")
        _set_snapshot(cdir, "stop")
        fx["terminals"][arm]["spending"]["worker_runs"] = 0
    assert T._check_pair(fx)[0]["status"] == "pass", T._check_pair(fx)
    # Both arms stop at different trials.
    fx = T._pair_fixture(tmp_path / "diff", n_trials=2, arms=("F", "X"))
    for arm, stop_trial in (("F", 3), ("X", 5)):
        cdir = fx["cdirs"][arm]
        # F ledger trials 1..2; X ledger trials 1..4 needed for stop trial 5.
        if arm == "X":
            rows = [json.loads(x) for x in (cdir / "ledger.jsonl").read_text().splitlines() if x.strip()]
            rows += [dict(rows[0], budget_index=3), dict(rows[0], budget_index=4)]
            (cdir / "ledger.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
            path = cdir / "a4_ledger.jsonl"
            a4 = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
            for t in (3, 4):
                for index, epoch in enumerate(("E0", "E1", "E2")):
                    a4.append(_a4_row(len(a4), t, epoch, "continue", f"h-{t}-{epoch}"))
            path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in a4))
            fx["terminals"]["X"]["spending"]["worker_runs"] = 4
        _append_stop(cdir, stop_trial)
    public, _ = T._check_pair(fx)
    assert public["status"] == "pass", public


def test_attack_request_cap_and_no_fundable_pair(tmp_path):
    for ended in ("llm_call_cap", "no_fundable_candidate"):
        fx = T._pair_fixture(tmp_path / ended, n_trials=4, arms=("F", "X"))
        for arm in ("F", "X"):
            _set_snapshot(fx["cdirs"][arm], ended)
        public, _ = T._check_pair(fx)
        assert public["status"] == "pass", (ended, public)


def test_attack_three_arm_fxl_with_stop(tmp_path):
    fx = T._pair_fixture(tmp_path / "fxl", n_trials=3, arms=("F", "X", "L"))
    _append_stop(fx["cdirs"]["F"], 4, "h-4-E0")
    _append_stop(fx["cdirs"]["X"], 4, "h-4-E0")
    _append_stop(fx["cdirs"]["L"], 4, "h-4-E0")
    for arm in ("F", "X", "L"):
        fx["terminals"][arm]["spending"]["worker_runs"] = 3
    public, _ = T._check_pair(fx)
    assert public["status"] == "pass", public


def test_attack_stop_after_rejected_or_skipped_trial_real_loop(tmp_path, monkeypatch):
    from autoresearch.control_plane.controller import ControlDecision
    from r1.c3.d3_sidecar import D3SidecarRuleController
    orig = D3SidecarRuleController.decide

    # Stop at E0 trial 3 after a rejected proposal on trial 2 (both arms).
    def stop_trial3(self, view, mask):
        if view.epoch == "E0" and int(view.budget_index) == 3:
            return ControlDecision("stop", {}, self.version, view.input_hash(), detail={})
        return orig(self, view, mask)

    monkeypatch.setattr(D3SidecarRuleController, "decide", stop_trial3)

    def proposals(b, rev, status):
        if b == 2:
            return {"summary": "bad-edit",
                    "objective": "In config.yaml, change C from 99.0 to 0.2. Edit only config.yaml.",
                    "structured_edit": {"type": "config_value", "path": "config.yaml",
                                        "symbol": "C", "old": "99.0", "new": "0.2"}}
        return _valid_proposal(status)

    with _run_pair(tmp_path / "stop-reject", monkeypatch, name="attack-stop-reject",
                   proposals=proposals) as (result, env, _g, _terms):
        assert result["status"] == "COMPLETE", result
        assert all(p["status"] == "pass" for p in result["pair_checks"]), result["pair_checks"]
        adir = Path(env["calls"][0]["attempt_dir"])
        ledger_path = next((adir / "chunk" / "campaigns").glob("*/ledger.jsonl"))
        ledger = [json.loads(x) for x in ledger_path.read_text().splitlines() if x.strip()]
        assert len(ledger) == 2 and PC._norm_decision(ledger[1].get("decision")) == "invalid", (
            len(ledger), [r.get("decision") for r in ledger])

    # Stop after a skipped trial (E1 skip on trial 2, E0 stop on trial 3, both arms).
    with _run_pair(tmp_path / "stop-skip", monkeypatch, name="attack-stop-skip",
                   vectors={"F": SKIP, "X": SKIP}) as (result, env, _g, _terms):
        assert result["status"] == "COMPLETE", result
        assert all(p["status"] == "pass" for p in result["pair_checks"]), result["pair_checks"]
        adir = Path(env["calls"][0]["attempt_dir"])
        ledger_path = next((adir / "chunk" / "campaigns").glob("*/ledger.jsonl"))
        ledger = [json.loads(x) for x in ledger_path.read_text().splitlines() if x.strip()]
        assert len(ledger) == 2 and PC._norm_decision(ledger[1].get("decision")) == "skipped", (
            len(ledger), [r.get("decision") for r in ledger])

def test_attack_histories_differ_behind_last_ledger_trial_is_a_finding(tmp_path):
    """Finding: two documented STOP arms with extra partial trial rows pass with unequal history."""
    fx = T._pair_fixture(tmp_path / "partial-history", n_trials=4, arms=("F", "X"))
    for arm in ("F", "X"):
        fx["terminals"][arm].update({"status": "STOP", "stop_class": "limit_hit",
                                     "error": "WorkerLimitHit"})
        _set_snapshot(fx["cdirs"][arm], "stop")
    _append_rows(fx["cdirs"]["F"], 5, [("E0", "continue", "h5"), ("E1", "continue", "hist-F")])
    _append_rows(fx["cdirs"]["X"], 5, [("E0", "continue", "h5"), ("E1", "continue", "hist-X")])
    public, _ = T._check_pair(fx)
    assert public["status"] != "pass", public


# --------------------------------------------------------------------------- audit CPU attack

def test_attack_exception_in_parent_loop_leaks_children_and_temp(tmp_path, monkeypatch):
    """Finding: an exception in the monitor loop leaves fit child, guard and temp file."""
    pids = []
    real_fork = AR.os.fork

    def fork():
        p = real_fork()
        if p > 0:
            pids.append(p)
        return p

    monkeypatch.setattr(AR.os, "fork", fork)
    marker = tmp_path / "ran"
    fit_pid = tmp_path / "fit.pid"
    temps = []
    orig_mkstemp = AR.tempfile.mkstemp

    def mkstemp(*a, **kw):
        fd, name = orig_mkstemp(*a, **kw)
        temps.append(Path(name))
        return fd, name

    monkeypatch.setattr(AR.tempfile, "mkstemp", mkstemp)
    orig_group = AR._group_cpu_seconds
    calls = {"n": 0}

    def boom(pgid):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("injected monitor failure")
        return orig_group(pgid)

    monkeypatch.setattr(AR, "_group_cpu_seconds", boom)

    def fit():
        fit_pid.write_text(str(os.getpid()))
        time.sleep(0.5)
        marker.write_text("ran")
        return "ok"

    leaked = []
    temp_left = []
    try:
        with pytest.raises(RuntimeError, match="injected monitor failure"):
            AR._run_fit_in_group(fit, (), {}, 5.0, THREADS)
        time.sleep(0.7)
        leaked = [p for p in pids if not _pid_gone(p)]
        temp_left = [str(p) for p in temps if p.exists()]
    finally:
        for p in pids:
            try:
                os.kill(p, signal.SIGKILL)
            except OSError:
                pass
    assert not leaked, f"leaked children after monitor exception: {leaked}"
    assert not temp_left, f"temp files left after monitor exception: {temp_left}"
    assert not marker.exists(), "the fit ran after the parent monitor failed"


def test_attack_parent_killed_between_ready_and_go(tmp_path):
    parent = tmp_path / "parent.py"
    marker = tmp_path / "marker"
    fit_pid = tmp_path / "fit.pid"
    guard_pid = tmp_path / "guard.pid"
    parent.write_text(
        "import os, signal, sys, time\n"
        "from pathlib import Path\n"
        "from r1.c3 import a4_audit_runner as AR\n"
        f"marker=Path({str(marker)!r}); fit_pid=Path({str(fit_pid)!r}); guard_pid=Path({str(guard_pid)!r})\n"
        "real=os.fork; count={'n':0}\n"
        "def fork():\n"
        "    count['n']+=1; number=count['n']\n"
        "    p=real()\n"
        "    if p==0 and number==1:\n"
        "        fit_pid.write_text(str(os.getpid()))\n"
        "    elif p==0 and number==2:\n"
        "        guard_pid.write_text(str(os.getpid()))\n"
        "        os.kill(os.getppid(), signal.SIGKILL)\n"
        "    return p\n"
        "AR.os.fork=fork\n"
        "def fit():\n"
        "    marker.write_text('ran'); return 'ok'\n"
        f"AR._run_fit_in_group(fit, (), {{}}, 2.0, {{k:'1' for k in AR.THREAD_VARS}})\n"
    )
    env = dict(os.environ)
    proc = subprocess.run([sys.executable, "-B", str(parent)], env=env, timeout=10)
    assert proc.returncode != 0
    time.sleep(0.5)
    assert not marker.exists()
    for pid_file in (fit_pid, guard_pid):
        if pid_file.exists():
            pid = int(pid_file.read_text())
            deadline = time.monotonic() + 2.0
            while not _pid_gone(pid) and time.monotonic() < deadline:
                time.sleep(0.05)
            if not _pid_gone(pid):
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass
                pytest.fail(f"process {pid} survived parent death")


def test_attack_guard_killed_during_fit_is_still_bounded(tmp_path, monkeypatch):
    guard_pid_file = tmp_path / "guard.pid"
    fit_pid_file = tmp_path / "fit.pid"
    pids = []
    real_fork = AR.os.fork
    count = {"n": 0}

    def fork():
        count["n"] += 1
        number = count["n"]
        p = real_fork()
        if p > 0:
            pids.append(p)
            if number == 2:
                guard_pid_file.write_text(str(p))
        return p

    monkeypatch.setattr(AR.os, "fork", fork)

    def fit():
        fit_pid_file.write_text(str(os.getpid()))
        deadline = time.monotonic() + 2.0
        while not guard_pid_file.exists() and time.monotonic() < deadline:
            time.sleep(0.005)
        if guard_pid_file.exists():
            os.kill(int(guard_pid_file.read_text()), signal.SIGKILL)
        t = time.process_time()
        while time.process_time() - t < 5.0:
            pass
        return "not stopped"

    try:
        with pytest.raises(AR._FitCpuLimit) as ei:
            AR._run_fit_in_group(fit, (), {}, 0.5, THREADS)
        assert ei.value.cpu_seconds >= 0.5
        assert _pid_gone(int(fit_pid_file.read_text()))
    finally:
        for p in pids:
            try:
                os.kill(p, signal.SIGKILL)
            except OSError:
                pass


@linux_only
def test_attack_fds_and_timing_over_many_fits(tmp_path):
    def fd_count():
        return len(os.listdir("/proc/self/fd"))

    before = fd_count()
    t0 = time.monotonic()
    for i in range(200):
        out = AR._run_fit_in_group(lambda x=i: x, (), {}, 2.0, THREADS)
        assert out["kind"] == "ok" and out["value"] == i
    elapsed = time.monotonic() - t0
    after = fd_count()
    assert after == before, (before, after)
    # Two fits in a row and a few-millisecond fit are included above; report timing only.
    assert elapsed / 200.0 < 0.2, elapsed / 200.0


def test_attack_quick_fit_and_two_in_a_row():
    direct = {"a": 1}
    first = AR._run_fit_in_group(lambda: direct, (), {}, 1.0, THREADS)
    second = AR._run_fit_in_group(lambda: {"b": 2}, (), {}, 1.0, THREADS)
    assert first["kind"] == "ok" and first["value"] == direct
    assert second["kind"] == "ok" and second["value"] == {"b": 2}


def test_attack_seven_start_configs_equal_objects(tmp_path):
    from r1.harness import harness_root
    root = Path(harness_root())
    seen = {}
    for node in AR.PRIMARY_TASKS:
        cfg = json.loads((root / "configs" / "nodes" / f"{node}.yaml").read_text())
        files = {rel: (root / "nodes" / node / rel).read_text(encoding="utf-8")
                 for rel in cfg["editable_paths"]}

        def runner(name, submitted, seeds):
            digest = config_sha256(submitted)
            return [G6.Run(seed=int(s), metric=0.25 + 0.001 * int(s),
                           run_sha256=hashlib.sha256(f"{name}:{digest}:{s}".encode()).hexdigest())
                    for s in seeds]

        def fit(name=node, start_files=files):
            return G6.audit_config(name, start_files, (13_000_000,), runner, None)

        direct = fit()
        out = AR._run_fit_in_group(fit, (), {}, 2.0, THREADS)
        assert out["kind"] == "ok" and out["value"] == direct
        seen[node] = out["value"]
    assert set(seen) == set(AR.PRIMARY_TASKS)
