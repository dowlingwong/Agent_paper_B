"""Science ruling on §4A v6, points 2 and 5: the stop row of a pair and the audit CPU guard.

Synthetic data and test seeds only; no campaign data, real root or launch.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_pair_check as PC
from r1.c3.d3_sidecar import D3SidecarRuleController
from r1.tests.test_a4_v40_independent import _run_pair

THREADS = {k: "1" for k in AR.THREAD_VARS}
linux_only = pytest.mark.skipif(not sys.platform.startswith("linux"),
                                reason="process accounting and subreaper need Linux")


# ---------------------------------------------------------------- point 2: pair identity

@pytest.fixture
def stopped_pair(tmp_path, monkeypatch):
    """One real pair: F is stopped by the controller at E0 of trial 3, X runs on."""
    from autoresearch.control_plane.controller import ControlDecision
    orig = D3SidecarRuleController.decide

    def decide(self, view, mask):
        if view.epoch == "E0" and int(view.budget_index) == 3 and "F/scripted" in str(self.version):
            return ControlDecision("stop", {}, self.version, view.input_hash(), detail={})
        return orig(self, view, mask)

    monkeypatch.setattr(D3SidecarRuleController, "decide", decide)
    with _run_pair(tmp_path, monkeypatch, name="v7-stop") as (result, env, _guards, _terms):
        assert result["status"] == "COMPLETE", result
        dirs, terminals, manifests = {}, {}, {}
        for call in env["calls"]:
            adir = Path(call["attempt_dir"])
            arm = adir.parent.name
            dirs[arm] = adir
            terminals[arm] = json.loads((adir / "terminal.json").read_text())
            manifests[arm] = json.loads(Path(call["manifest_path"]).read_text())
        yield env["start"], manifests, dirs, terminals


def _status(pair):
    start, manifests, dirs, terminals = pair
    return PC.check_pair(start, manifests, dirs, terminals)["public"]["status"]


def _cdir(pair, arm):
    start, _m, dirs, terminals = pair
    return PC._campaign_dir(dirs[arm], start["campaign_id"], terminals[arm])


def _edit_rows(pair, arm, change):
    path = _cdir(pair, arm) / "a4_ledger.jsonl"
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    rows = change(rows)
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def _at(row, trial, epoch):
    z = row["record"]["randomization"]
    return z["request_index"] == trial and z["epoch"] == epoch


def test_stop_with_equal_history_passes(stopped_pair):
    assert _status(stopped_pair) == "pass"


@pytest.mark.parametrize("field,code", [("prefix_sha256", "history_mismatch"),
                                        ("proposal_sha256", "proposal_mismatch")])
def test_stop_on_unequal_inputs_is_refused(stopped_pair, field, code):
    def change(rows):
        hit = [r for r in rows if _at(r, 3, "E0")]
        assert len(hit) == 1 and hit[0]["record"]["randomization"]["action_selected"] == "stop"
        hit[0]["record"][field] = "ab" * 32
        return rows
    _edit_rows(stopped_pair, "F", change)
    assert _status(stopped_pair) == code


@pytest.mark.parametrize("epoch", ["E1", "E2"])
def test_orphan_row_behind_the_stop_is_refused(stopped_pair, epoch):
    def change(rows):
        extra = json.loads(json.dumps([r for r in rows if _at(r, 3, "E0")][0]))
        extra["record"]["randomization"]["epoch"] = epoch
        return rows + [extra]
    _edit_rows(stopped_pair, "F", change)
    assert _status(stopped_pair) != "pass"


@pytest.mark.parametrize("action", ["continue", "go", "skip"])
def test_last_row_with_another_action_is_refused(stopped_pair, action):
    def change(rows):
        [r for r in rows if _at(r, 3, "E0")][0]["record"]["randomization"]["action_selected"] = action
        return rows
    _edit_rows(stopped_pair, "F", change)
    assert _status(stopped_pair) != "pass"


def test_stop_end_without_its_row_and_row_without_stop_end_are_refused(stopped_pair):
    path = _cdir(stopped_pair, "F") / "a4_ledger.jsonl"
    keep = path.read_bytes()
    _edit_rows(stopped_pair, "F", lambda rows: [r for r in rows if not _at(r, 3, "E0")])
    assert _status(stopped_pair) != "pass"
    path.write_bytes(keep)
    assert _status(stopped_pair) == "pass"
    final = _cdir(stopped_pair, "F") / "snapshots" / "final.json"
    doc = json.loads(final.read_text())
    doc["ended_on"] = "worker_runs"
    final.write_text(json.dumps(doc, sort_keys=True))
    assert _status(stopped_pair) != "pass"


def _arm(rows, ledger_trials, complete=True):
    led = {t: {"decision": "discard", "proposer_seeds": [t], "verify_seeds": None,
               "verify_metrics": None, "no_e1": None,
               "measurement": {f: 0 for f in PC.MEASUREMENT_FIELDS} | {
                   "execution_status": "success", "validity_status": "valid"}}
           for t in ledger_trials}
    return {"start_digest": "d", "complete": complete, "documented_end": True, "ledger": led,
            "seeds": {"start_seed": 1, "repetition": 0, "verify_seed_base": 2,
                      "verify_split_policy": "vary"},
            "a4_rows": [{"index": i, "trial": t, "epoch": e, "action": a, "history": h, "proposal": "p"}
                        for i, (t, e, a, h) in enumerate(rows)]}


def _full(t, action="run"):
    return [(t, "E0", "go", f"h{t}"), (t, "E1", action, f"k{t}"), (t, "E2", "discard", f"m{t}")]


def test_stop_rows_compared_directly():
    stop = lambda t, h: [(t, "E0", "stop", h)]
    go = _arm(_full(1) + _full(2), [1, 2])
    assert PC._compare_arm_pair(_arm(_full(1) + stop(2, "h2"), [1]), go)[0] == "pass"
    assert PC._compare_arm_pair(_arm(_full(1) + stop(2, "other"), [1]), go)[0] == "history_mismatch"
    # both stop at the same trial
    both = _arm(_full(1) + stop(2, "h2"), [1])
    assert PC._compare_arm_pair(both, _arm(_full(1) + stop(2, "h2"), [1]))[0] == "pass"
    assert PC._compare_arm_pair(both, _arm(_full(1) + stop(2, "x"), [1]))[0] == "history_mismatch"
    # one arm asked again, the other ended with the same trials without a question
    assert PC._compare_arm_pair(both, _arm(_full(1), [1]))[0] == "missing_field"
    # after an earlier divergence the later histories may differ
    early = _arm(_full(1, "skip") + stop(2, "other"), [1])
    assert PC._compare_arm_pair(early, go)[0] == "pass"


# ---------------------------------------------------------------- point 5: audit CPU

class _Second:
    """Act in the second forked child of the next fit, which is the guard."""

    def __init__(self, monkeypatch, act):
        self.n, real = 0, os.fork

        def fork():
            self.n += 1
            number = self.n
            pid = real()
            if pid == 0 and number == 2:
                act()
            return pid
        monkeypatch.setattr(AR.os, "fork", fork)


def test_no_work_before_the_guard_runs(tmp_path, monkeypatch):
    mark, armed = tmp_path / "work", tmp_path / "armed"

    def late():
        time.sleep(1.5)
        armed.write_text(repr(time.monotonic()))

    _Second(monkeypatch, late)

    def fit():
        mark.write_text(repr(time.monotonic()))
        return "ok"

    # The limit is shorter than the delay: waiting is not charged as work.
    out = AR._run_fit_in_group(fit, (), {}, 1.0, THREADS)
    assert out["value"] == "ok"
    assert float(mark.read_text()) >= float(armed.read_text())
    assert out["cpu_seconds"] < 0.75


def test_guard_that_never_starts_means_no_work(tmp_path, monkeypatch):
    mark = tmp_path / "work"
    _Second(monkeypatch, lambda: os._exit(1))
    with pytest.raises(AR.AuditRunError, match="guard did not start"):
        AR._run_fit_in_group(lambda: mark.write_text("x"), (), {}, 1.0, THREADS)
    time.sleep(0.2)
    assert not mark.exists()


BURN = """
import os, sys, time
path, cpu = sys.argv[1], float(sys.argv[2])
if os.fork():
    os._exit(0)
fd = os.open(path, os.O_WRONLY | os.O_CREAT, 0o600)
while True:
    used = time.process_time()
    os.pwrite(fd, b"%012.6f" % used, 0)
    if used >= cpu:
        break
os.rename(path, path + ".done")
"""


@linux_only
@pytest.mark.parametrize("delay", [0.0, 0.3])
@pytest.mark.parametrize("limit_s", [1.0, 2.0])
def test_successive_orphans_stay_inside_the_reservation(tmp_path, monkeypatch, delay, limit_s):
    """Each descendant writes its own CPU clock; the sum is compared with the reservation."""
    script, where = tmp_path / "burn.py", tmp_path / "clocks"
    script.write_text(BURN)
    where.mkdir()

    def fit():
        own = os.open(where / "fit.done", os.O_WRONLY | os.O_CREAT, 0o600)
        for i in range(60):
            pid = os.posix_spawn(sys.executable, [sys.executable, "-I", "-S", "-B", str(script),
                                                  str(where / f"c{i:02d}"), "0.12"], dict(os.environ))
            os.waitpid(pid, 0)
            while not (where / f"c{i:02d}.done").exists():
                os.pwrite(own, b"%012.6f" % time.process_time(), 0)
                time.sleep(0.005)
        return "not stopped"

    if delay:
        orig = AR._group_cpu_seconds

        def slow(pgid):
            time.sleep(delay)
            return orig(pgid)
        monkeypatch.setattr(AR, "_group_cpu_seconds", slow)
    with pytest.raises(AR._FitCpuLimit) as caught:
        AR._run_fit_in_group(fit, (), {}, limit_s, THREADS)
    clocks = sorted(where.iterdir())
    total = sum(float(p.read_bytes()[:12] or b"0") for p in clocks)
    assert len(clocks) > 3
    assert total <= limit_s, total
    assert caught.value.cpu_seconds >= limit_s
    print(f"independent {total:.3f} of {limit_s} CPU-s, {len(clocks)} processes, delay {delay}")
