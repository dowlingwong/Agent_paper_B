"""Planted tests for local/20261217-46 (v6 Science ruling points 2 and 5).

Pair identity: the precise legal terminal E0 stop for a COMPLETE arm, comparison of
the next trial's E0 common inputs before the action, and refusal of incomplete arms.
Audit CPU: child ready -> guard armed -> parent go, rolling CPU including reaped
descendants, delayed guard/monitor, remaining-budget boundary and the seven task
start configurations through the real function.  Synthetic fixtures only; the
independent CPU plants run on Linux.
"""
from __future__ import annotations

import hashlib
import json
import os
import resource
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_pair_check as PC
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256
from r1.tests import test_a4_pilot_batch as T

SEED = 13_000_000


# --------------------------------------------------------------------------- helpers

def _a4_row(seq, trial, epoch, action, history, proposal):
    return {
        "seq": int(seq), "prev": "0" * 64, "hash": "0" * 64,
        "record": {
            "prefix_sha256": hashlib.sha256(history.encode()).hexdigest(),
            "proposal_sha256": hashlib.sha256(proposal.encode()).hexdigest(),
            "charges": {"worker_runs_used": trial - 1, "llm_calls_used": 0},
            "randomization": {"action_selected": action, "epoch": epoch,
                              "request_index": trial},
        },
    }


def _read_a4(cdir: Path):
    return [json.loads(line) for line in (cdir / "a4_ledger.jsonl").read_text().splitlines()
            if line.strip()]


def _write_a4(cdir: Path, rows):
    (cdir / "a4_ledger.jsonl").write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def _append_stop(cdir: Path, trial: int, *, action="stop", history=None,
                 proposal=None, extra_epochs=()):
    rows = _read_a4(cdir)
    history = history if history is not None else f"h-{trial}-E0"
    proposal = proposal if proposal is not None else f"p-{trial}-E0"
    seq = len(rows)
    rows.append(_a4_row(seq, trial, "E0", action, history, proposal))
    for index, epoch in enumerate(extra_epochs, start=1):
        rows.append(_a4_row(seq + index, trial, epoch, "continue",
                            f"h-{trial}-{epoch}", f"p-{trial}-{epoch}"))
    _write_a4(cdir, rows)


def _set_snapshot(cdir: Path, *, ended_on: str | None):
    path = cdir / "snapshots" / "final.json"
    snap = json.loads(path.read_text())
    snap["final"] = True
    if ended_on is None:
        snap.pop("ended_on", None)
    else:
        snap["ended_on"] = ended_on
    path.write_text(json.dumps(snap, sort_keys=True) + "\n")


def _set_spending(fx, arm, runs, requests=0):
    fx["terminals"][arm]["spending"] = {
        "worker_runs": int(runs), "manager_requests": int(requests),
        "reconciled": True}
    fx["terminals"][arm]["spending_reconciled"] = True


def _complete_stop_fixture(tmp_path, name, *, both=True, history_b=False):
    fx = T._pair_fixture(tmp_path / name, n_trials=4, arms=("F", "X"))
    arms = ("F", "X") if both else ("F",)
    for arm in arms:
        _append_stop(fx["cdirs"][arm], 5,
                     history=(f"other-{arm}" if (history_b and arm == "X") else None))
        _set_snapshot(fx["cdirs"][arm], ended_on="stop")
    return fx


# --------------------------------------------------------------------------- point A

def test_a1_stop_both_arms_same_history_passes(tmp_path):
    fx = _complete_stop_fixture(tmp_path, "both-stop")
    public, _ = T._check_pair(fx)
    assert public["status"] == "pass", public


def test_a2_stop_history_mismatch_halts(tmp_path):
    fx = _complete_stop_fixture(tmp_path, "stop-history", history_b=True)
    public, private = T._check_pair(fx)
    assert public["status"] == "history_mismatch", public
    assert private["field"] == "history"


def test_a3_stop_orphan_e1_or_e2_halts(tmp_path):
    for epoch in ("E1", "E2"):
        fx = T._pair_fixture(tmp_path / f"orphan-{epoch}", n_trials=4, arms=("F", "X"))
        for arm in ("F", "X"):
            _append_stop(fx["cdirs"][arm], 5, extra_epochs=(epoch,))
            _set_snapshot(fx["cdirs"][arm], ended_on="stop")
        public, private = T._check_pair(fx)
        assert public["status"] != "pass", (epoch, public)
        assert private["field"] == "a4_row"


def test_a4_extra_e0_non_stop_and_stop_snapshot_both_directions_halt(tmp_path):
    # Extra E0 row at trial 5 with a non-stop action.
    fx = T._pair_fixture(tmp_path / "nonstop", n_trials=4, arms=("F", "X"))
    for arm in ("F", "X"):
        _append_stop(fx["cdirs"][arm], 5, action="continue")
        _set_snapshot(fx["cdirs"][arm], ended_on="stop")
    public, private = T._check_pair(fx)
    assert public["status"] == "invalid_field" and private["field"] == "stop_action"

    # Stop row without ended_on stop.
    fx = _complete_stop_fixture(tmp_path, "stop-no-snap")
    for arm in ("F", "X"):
        _set_snapshot(fx["cdirs"][arm], ended_on=None)
    public, private = T._check_pair(fx)
    assert public["status"] == "invalid_field" and private["field"] == "ended_on"

    # Reverse: ended_on stop without the stop row.
    fx = T._pair_fixture(tmp_path / "snap-no-stop", n_trials=4, arms=("F", "X"))
    for arm in ("F", "X"):
        _set_snapshot(fx["cdirs"][arm], ended_on="stop")
    public, private = T._check_pair(fx)
    assert public["status"] == "missing_field" and private["field"] == "stop_row"


def test_a5_genuine_stop_one_arm_equal_history_passes(tmp_path):
    fx = T._pair_fixture(tmp_path / "one-stop", n_trials=5, arms=("F", "X"))
    # F stops at E0 trial 5: ledger has trials 1..4, a4 keeps trial 5 E0 stop only.
    f = fx["cdirs"]["F"]
    T._drop_rows(f / "ledger.jsonl", lambda r: r["budget_index"] == 5)
    rows = _read_a4(f)
    rows = [r for r in rows if not (
        r["record"]["randomization"]["request_index"] == 5
        and r["record"]["randomization"]["epoch"] in ("E1", "E2"))]
    for r in rows:
        if r["record"]["randomization"]["request_index"] == 5 \
                and r["record"]["randomization"]["epoch"] == "E0":
            r["record"]["randomization"]["action_selected"] = "stop"
    _write_a4(f, rows)
    _set_snapshot(f, ended_on="stop")
    _set_spending(fx, "F", 4)
    _set_spending(fx, "X", 5)
    public, _ = T._check_pair(fx)
    assert public["status"] == "pass", public


def test_a6_stop_after_earlier_divergence_passes(tmp_path):
    fx = T._pair_fixture(tmp_path / "stop-after-div", n_trials=4, arms=("F", "X"))
    x = fx["cdirs"]["X"]
    rows = _read_a4(x)
    for r in rows:
        if r["record"]["randomization"]["request_index"] == 2 \
                and r["record"]["randomization"]["epoch"] == "E1":
            r["record"]["randomization"]["action_selected"] = "skip"
    _write_a4(x, rows)
    def make_skip(row):
        if row.get("budget_index") == 2:
            row["decision"] = "skipped"
            row["worker_mode"] = "control_plane"
    T._set_ledger_trial(x, 2, make_skip)
    _set_spending(fx, "X", 3)
    _append_stop(fx["cdirs"]["F"], 5)
    _set_snapshot(fx["cdirs"]["F"], ended_on="stop")
    public, _ = T._check_pair(fx)
    assert public["status"] == "pass", public


def test_a7_one_arm_next_row_without_other_refused(tmp_path):
    fx = _complete_stop_fixture(tmp_path, "one-sided-stop", both=False)
    public, private = T._check_pair(fx)
    assert public["status"] == "missing_field", public
    assert private["row"] == 5


@pytest.mark.parametrize("status,stop_class,error", [
    ("STOP", "limit_hit", "WorkerLimitHit"),
    ("BUDGET_STOP", "budget_stop", "BudgetStop"),
    ("INFRASTRUCTURE_STOP", "service_lost", "SidecarLost"),
])
def test_a8_documented_noncomplete_pair_never_passes(tmp_path, status, stop_class, error):
    fx = T._pair_fixture(tmp_path / f"incomplete-{status}", n_trials=4, arms=("F", "X"))
    fx["terminals"]["X"].update({"status": status, "stop_class": stop_class,
                                 "error": error})
    public, private = T._check_pair(fx)
    assert public["status"] == "incomplete_arm", public
    assert private["kind"] == "incomplete_arm" and private["field"] == "terminal_status"


def test_a9_documented_noncomplete_partial_next_trial_shape(tmp_path):
    # A documented non-COMPLETE arm may carry a partial next trial but no stop action;
    # the pair is still refused (not complete).
    fx = T._pair_fixture(tmp_path / "partial", n_trials=4, arms=("F", "X"))
    fx["terminals"]["X"].update({"status": "INFRASTRUCTURE_STOP",
                                 "stop_class": "service_lost", "error": "SidecarLost"})
    _append_stop(fx["cdirs"]["X"], 5, action="continue")
    _set_snapshot(fx["cdirs"]["X"], ended_on="stop")
    public, _ = T._check_pair(fx)
    assert public["status"] != "pass", public
    # A controller stop row on a non-COMPLETE arm is refused at load.
    fx2 = T._pair_fixture(tmp_path / "partial-stop", n_trials=4, arms=("F", "X"))
    fx2["terminals"]["X"].update({"status": "INFRASTRUCTURE_STOP",
                                  "stop_class": "service_lost", "error": "SidecarLost"})
    _append_stop(fx2["cdirs"]["X"], 5, action="stop")
    _set_snapshot(fx2["cdirs"]["X"], ended_on="stop")
    public2, private2 = T._check_pair(fx2)
    assert public2["status"] == "invalid_field"
    assert private2["field"] == "stop_action"


# --------------------------------------------------------------------------- point B

def test_b1_guard_arms_before_go_and_timeout(tmp_path, monkeypatch):
    marker = tmp_path / "work-started"
    monkeypatch.setattr(AR, "HANDSHAKE_WAIT_S", 5.0)
    original = AR._guard_child_main

    def slow_guard(mm, pid, stop_at):
        time.sleep(0.35)
        return original(mm, pid, stop_at)

    monkeypatch.setattr(AR, "_guard_child_main", slow_guard)

    def fit():
        marker.write_text(str(time.monotonic()))
        return "ok"

    t0 = time.monotonic()
    outcome = AR._run_fit_in_group(fit, (), {}, limit_s=2.0,
                                   thread_vars={k: "1" for k in AR.THREAD_VARS})
    assert outcome["kind"] == "ok" and outcome["value"] == "ok"
    assert float(marker.read_text()) - t0 >= 0.30

    # Guard not armed in time: the child ends without work and the handshake STOP fires.
    marker2 = tmp_path / "must-not-run"
    monkeypatch.setattr(AR, "HANDSHAKE_WAIT_S", 0.15)

    def never_arms(mm, pid, stop_at):
        time.sleep(5.0)
        return original(mm, pid, stop_at)

    monkeypatch.setattr(AR, "_guard_child_main", never_arms)
    with pytest.raises(AR.AuditRunError):
        AR._run_fit_in_group(lambda: (marker2.write_text("ran"), "ok")[1], (), {},
                             limit_s=2.0, thread_vars={k: "1" for k in AR.THREAD_VARS})
    assert not marker2.exists()


def _record_cpu(cpu_dir: Path) -> None:
    pid = os.getpid()
    ru = resource.getrusage(resource.RUSAGE_SELF)
    (cpu_dir / f"{pid}.txt").write_text(f"{ru.ru_utime + ru.ru_stime:.9f}")


def _independent_cpu(cpu_dir: Path) -> float:
    total = 0.0
    for path in cpu_dir.glob("*.txt"):
        try:
            total += float(path.read_text().strip())
        except (OSError, ValueError):
            pass
    return total


def _orphan_descendant_fit(cpu_dir: Path, *, each_s: float = 0.04,
                           max_burners: int = 100):
    def fit():
        _record_cpu(cpu_dir)
        for _ in range(max_burners):
            pid = os.fork()
            if pid == 0:
                p2 = os.fork()
                if p2 == 0:
                    # Orphaned grandchild: reparented to the subreaper parent.
                    end = time.process_time() + each_s
                    while True:
                        _record_cpu(cpu_dir)
                        now = time.process_time()
                        if now >= end:
                            break
                        stop = min(end, now + 0.01)
                        while time.process_time() < stop:
                            pass
                    _record_cpu(cpu_dir)
                    os._exit(0)
                _record_cpu(cpu_dir)
                os._exit(0)
            os.waitpid(pid, 0)
            _record_cpu(cpu_dir)
            time.sleep(0.02)
        while True:
            _record_cpu(cpu_dir)
            time.sleep(0.05)
    return fit


@pytest.mark.parametrize("monitor_delay", [0.0, 0.12])
def test_b2_successive_reaped_descendants_stay_inside_reservation_linux(
        tmp_path, monkeypatch, monitor_delay):
    if not sys.platform.startswith("linux"):
        pytest.skip("independent CPU plant uses Linux subreaper descendants")
    cpu_dir = tmp_path / "cpu"
    cpu_dir.mkdir()
    if monitor_delay > 0:
        original = AR._group_cpu_seconds

        def delayed(pgid):
            time.sleep(monitor_delay)
            return original(pgid)

        monkeypatch.setattr(AR, "_group_cpu_seconds", delayed)
    limit_s = 1.0
    fit = _orphan_descendant_fit(cpu_dir)
    with pytest.raises(AR._FitCpuLimit) as ei:
        AR._run_fit_in_group(fit, (), {}, limit_s=limit_s,
                             thread_vars={k: "1" for k in AR.THREAD_VARS})
    independent = _independent_cpu(cpu_dir)
    assert independent <= limit_s, (independent, limit_s)
    assert independent >= 0.5 * limit_s, independent
    assert ei.value.cpu_seconds <= limit_s + 1e-6


def test_b3_remaining_budget_boundary_whole_audit_linux(tmp_path, monkeypatch):
    if not sys.platform.startswith("linux"):
        pytest.skip("independent CPU plant uses Linux subreaper descendants")
    monkeypatch.setattr(AR, "AUDIT_FIT_MIN_START_CPU_S", 0.0)
    plan = T._synthetic_plan(tmp_path)
    cpu_dir = tmp_path / "cpu"
    cpu_dir.mkdir()
    counter = tmp_path / "calls.txt"

    def runner(node, files, seeds):
        calls = int(counter.read_text()) if counter.exists() else 0
        counter.write_text(str(calls + 1))
        digest = config_sha256(files)
        if calls == 0:
            end = time.process_time() + 0.35
            while time.process_time() < end:
                pass
            _record_cpu(cpu_dir)
            runs = [{"seed": int(s), "metric": 1.0, "run_sha256":
                     hashlib.sha256(f"{digest}:{s}".encode()).hexdigest()} for s in seeds]
            return [G6.Run(seed=r["seed"], metric=r["metric"],
                           run_sha256=r["run_sha256"]) for r in runs]
        fit = _orphan_descendant_fit(cpu_dir)
        fit()
        return []

    allowance_s = 0.8
    records = T._run_audit(
        plan, tmp_path / "audit", sigma_by_task={"digits_mlp": 0.5}, runner=runner,
        audit_cpu_hours_limit=allowance_s / 3600.0)
    independent = _independent_cpu(cpu_dir)
    assert records["status"] == "BUDGET_STOP", records["status"]
    assert independent <= allowance_s, (independent, allowance_s)
    state = json.loads((tmp_path / "audit" / "audit_fits_state.json").read_text())
    assert state["charged_cpu_seconds"] <= allowance_s + 1e-6


def test_b4_seven_task_start_configs_through_real_function(tmp_path):
    from r1.harness import harness_root
    root = Path(harness_root())
    seen = {}
    for node in AR.PRIMARY_TASKS:
        cfg = json.loads((root / "configs" / "nodes" / f"{node}.yaml").read_text())
        files = {rel: (root / "nodes" / node / rel).read_text(encoding="utf-8")
                 for rel in cfg["editable_paths"]}

        def runner(name, submitted, seeds):
            digest = config_sha256(submitted)
            return [G6.Run(seed=int(s), metric=0.5 + 0.001 * int(s),
                           run_sha256=hashlib.sha256(
                               f"{name}:{digest}:{s}".encode()).hexdigest())
                    for s in seeds]

        def fit(name=node, start_files=files):
            return G6.audit_config(name, start_files, (SEED,), runner, None)

        direct = fit()
        outcome = AR._run_fit_in_group(fit, (), {}, limit_s=4.0,
                                       thread_vars={k: "1" for k in AR.THREAD_VARS})
        assert outcome["kind"] == "ok"
        assert outcome["value"] == direct
        assert set(outcome["value"]) == {SEED}
        assert isinstance(outcome["value"][SEED], G6.Run)
        seen[node] = outcome["value"]
    assert set(seen) == set(AR.PRIMARY_TASKS)
