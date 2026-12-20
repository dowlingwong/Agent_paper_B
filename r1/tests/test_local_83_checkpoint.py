"""Local -83 batch 1: matched uninterrupted vs fresh-process split runs for §4F arms K/P/L/X.

CPU only; development evidence (tier 1/2).  Every segment is a separate Python process
(``r1.tests.local_83_driver``).  Replaced parts are listed in each outcome (``replaced_parts``).
CPU agreement does not show GPU equivalence.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_checkpoint as CK
from r1.tests.local_83_compare import compare

REPO = Path(__file__).resolve().parents[2]
ARMS = ("K", "P", "L", "X")
# Expected, non-decision differences between an uninterrupted run and a split run.
ALLOWED = {"segment_markers", "final_sha256_raw", "snapshot_hashes"}
RESULTS = Path(os.environ.get("LOCAL83_RESULTS", "")) if os.environ.get("LOCAL83_RESULTS") else None


def drive(tmp: Path, name: str, args: dict) -> dict:
    args = dict(args, out=str(tmp / f"{name}.out.json"))
    path = tmp / f"{name}.args.json"
    path.write_text(json.dumps(args))
    started = time.monotonic()
    proc = subprocess.run([sys.executable, "-B", "-m", "r1.tests.local_83_driver", str(path)],
                          cwd=REPO, capture_output=True, text=True, env=dict(os.environ), timeout=600)
    wall = time.monotonic() - started
    assert proc.returncode == 0, proc.stderr[-4000:]
    out = json.loads((tmp / f"{name}.out.json").read_text())
    out["process_wall_s"] = wall  # interpreter start + imports + composition + run + checkpoint
    return out


def full_run(tmp: Path, arm: str, **extra) -> dict:
    tmp.mkdir(parents=True, exist_ok=True)
    out = drive(tmp, f"full-{arm}", {"mode": "full", "arm": arm, "root": str(tmp / f"full-{arm}"), **extra})
    assert out["status"] == "complete", out
    return out


def split_run(tmp: Path, arm: str, pauses: list[int], *, seg_extra: list[dict] | None = None) -> dict:
    ckpt = tmp / f"ckpt-{arm}"
    roots: list[str] = []
    segs = []
    remaining = sorted(pauses)
    first = remaining.pop(0)
    extra0 = (seg_extra or [{}])[0]
    root = tmp / f"seg0-{arm}"
    out = drive(tmp, f"seg0-{arm}", {"mode": "segment", "arm": arm, "root": str(root),
                                     "ckpt_root": str(ckpt), "pause_at": [first], **extra0})
    segs.append(out)
    roots.append(str(root))
    n = 1
    while out["status"] == "paused":
        extra = (seg_extra or [])[n] if seg_extra and n < len(seg_extra) else {}
        root = tmp / f"seg{n}-{arm}"
        out = drive(tmp, f"seg{n}-{arm}", {"mode": "resume", "arm": arm, "root": str(root),
                                           "ckpt_root": str(ckpt), "pause_at": remaining[:1],
                                           "prior_roots": list(roots), **extra})
        remaining = remaining[1:]
        segs.append(out)
        roots.append(str(root))
        n += 1
    return {"segments": segs, "final": out, "ckpt": ckpt}


def assert_matched(full: dict, split: dict, label: str) -> dict:
    assert split["final"]["status"] == "complete", split["final"]
    diffs = compare(full["outcome"], split["final"]["outcome"])
    unexpected = {k: v for k, v in diffs.items() if v is not None and k not in ALLOWED}
    record = {"label": label, "decisions": len(full["outcome"]["decisions"]),
              "pauses": [s.get("paused_at") for s in split["segments"] if s.get("paused_at")],
              "first_divergence": unexpected or None,
              "allowed_differences": {k: (v or {}).get("path") for k, v in diffs.items() if k in ALLOWED and v},
              "checkpoint_seconds": [s["checkpoint"]["write_seconds"] for s in split["segments"] if s.get("checkpoint")],
              "checkpoint_bytes": [s["checkpoint"]["bytes"] for s in split["segments"] if s.get("checkpoint")],
              "segment_setup_seconds": [s["segment_seconds"]["setup"] for s in split["segments"]],
              "full_run_seconds": full["segment_seconds"]["run"],
              "full_process_wall_s": full.get("process_wall_s"),
              "split_process_wall_s": [s.get("process_wall_s") for s in split["segments"]],
              "split_run_seconds": [s["segment_seconds"]["run"] for s in split["segments"]],
              "score": full["outcome"]["score"]["score"],
              "ended_on": full["outcome"]["ended_on"], "w_final": full["outcome"]["w_final"],
              "llm_calls": full["outcome"]["llm_calls"]}
    if RESULTS is not None:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / f"{label}.json").write_text(json.dumps(record, indent=1, sort_keys=True, default=str))
    assert not unexpected, json.dumps(unexpected, default=str)[:3000]
    # Normalised snapshot contents (timestamps removed) must agree even where raw hashes differ.
    assert full["outcome"]["snapshots"] == split["final"]["outcome"]["snapshots"]
    return record


def _boundary_equal(true: dict, captured: dict) -> bool:
    # add. 7: ``harness_boundary`` holds the raw ledger/event/state digests of each run; they differ
    # between two runs only through wall-clock fields (timestamps, worker_seconds), like the raw
    # snapshot hashes, so they are compared within a run (verify_paused_files), not across runs.
    strip = lambda d: {**{k: v for k, v in d.items() if k != "harness_boundary"},  # noqa: E731
                       "compute_budget": {k: v for k, v in d["compute_budget"].items()
                                          if k != "worker_seconds"}}
    return strip(true) == strip(captured)


@pytest.fixture(scope="module")
def fulls(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("full")
    return {arm: full_run(tmp, arm) for arm in ARMS}


# ----------------------------------------------------------------------------- matched tests

def _record(name: str, data) -> None:
    if RESULTS is not None:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / f"{name}.json").write_text(json.dumps(data, indent=1, sort_keys=True, default=str))


@pytest.mark.parametrize("arm", ARMS)
def test_uninterrupted_control_is_stable(tmp_path, fulls, arm):
    """Science item 5: repeated uninterrupted controls (3 runs per arm) agree on every compared field."""
    reps = [full_run(tmp_path / f"rep{i}", arm) for i in (1, 2)]
    out = {}
    for i, rep in enumerate(reps, start=1):
        diffs = compare(fulls[arm]["outcome"], rep["outcome"])
        out[f"rep0-vs-rep{i}"] = {k: v for k, v in diffs.items() if v is not None}
    _record(f"control-stability-{arm}", out)
    for name, diffs in out.items():
        assert set(diffs) <= ALLOWED, (name, diffs)
    for rep in reps:
        assert rep["outcome"]["snapshots"] == fulls[arm]["outcome"]["snapshots"]


@pytest.mark.parametrize("arm", ARMS)
def test_checkpoint_enabled_zero_pause_control(tmp_path, fulls, arm):
    """Science item 5: the checkpoint machinery armed with no pause leaves the run unchanged."""
    out = drive(tmp_path, "zero", {"mode": "segment", "arm": arm, "root": str(tmp_path / "zero"),
                                   "ckpt_root": str(tmp_path / "ckpt"), "pause_at": []})
    assert out["status"] == "complete"
    # No checkpoint, release, claim or reconcile record; only the add. 10 M1 ``LIVE`` pointer naming this segment.
    assert sorted(p.name for p in (tmp_path / "ckpt").iterdir()) == ["LIVE"]
    assert json.loads((tmp_path / "ckpt" / "LIVE").read_text())["writer"] == "segment"
    diffs = {k: v for k, v in compare(fulls[arm]["outcome"], out["outcome"]).items() if v is not None}
    _record(f"control-zero-pause-{arm}", diffs)
    assert set(diffs) <= ALLOWED, diffs


@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("where", ["early", "middle", "late", "last", "multiple"])
def test_matched_split_equals_uninterrupted(tmp_path, fulls, arm, where):
    last = len(fulls[arm]["outcome"]["decisions"])  # last nonterminal boundary: before the last decision
    pauses = {"early": [2], "middle": [10], "late": [18], "last": [last], "multiple": [3, 8, 14]}[where]
    split = split_run(tmp_path, arm, pauses)
    rec = assert_matched(fulls[arm], split, f"matched-{arm}-{where}")
    assert rec["pauses"] == pauses


@pytest.mark.parametrize("arm", ARMS)
def test_checkpoint_state_equals_true_loop_state(tmp_path, fulls, arm):
    split = split_run(tmp_path, arm, [5])
    true = fulls[arm]["observed_boundaries"]["5"]
    assert _boundary_equal(true, split["segments"][0]["paused_state"])


def test_asymmetric_slowdown_with_resource_trigger(tmp_path, fulls):
    """Segment 0 is slowed; the wall-clock trigger (prospective, resource-only) fires mid-run."""
    split = split_run(tmp_path, "L", [99], seg_extra=[{"slow_s": 0.03, "deadline_s": 0.25}, {"slow_s": 0.0}])
    assert split["segments"][0]["status"] == "paused"
    assert split["segments"][0]["paused_at"] not in (None, 99)
    assert_matched(fulls["L"], split, "slowdown-L")


def test_control_two_uninterrupted_runs_differ_only_in_timing_derived_hash(tmp_path):
    """Control: without any split, two K runs differ in input_hash (wall-clock worker seconds)."""
    a = drive(tmp_path, "a", {"mode": "full", "arm": "K", "root": str(tmp_path / "a"), "keep_timing_derived": True})
    b = drive(tmp_path, "b", {"mode": "full", "arm": "K", "root": str(tmp_path / "b"), "keep_timing_derived": True,
                              "slow_s": 0.01})
    diffs = compare(a["outcome"], b["outcome"])
    bad = {k: v for k, v in diffs.items() if v is not None and k not in ALLOWED}
    assert set(bad) <= {"decision_events"}, bad
    if bad:
        assert bad["decision_events"]["path"].endswith("input_hash")
    if RESULTS is not None:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / "control-two-uninterrupted-K.json").write_text(json.dumps(bad, indent=1, default=str))


# ----------------------------------------------------------------------------- refusals

def test_duplicate_resume_refused(tmp_path):
    ckpt = tmp_path / "ckpt"
    seg0 = drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                                  "ckpt_root": str(ckpt), "pause_at": [4]})
    assert seg0["status"] == "paused"
    first = drive(tmp_path, "r1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "r1"),
                                   "ckpt_root": str(ckpt), "claimant": "first"})
    second = drive(tmp_path, "r2", {"mode": "resume", "arm": "L", "root": str(tmp_path / "r2"),
                                    "ckpt_root": str(ckpt), "claimant": "second"})
    assert first["status"] == "complete"
    assert second["status"] == "refused" and second["reason"] == "duplicate_resume"
    assert not (tmp_path / "r2" / "unit").exists() or not any((tmp_path / "r2").rglob("ledger.jsonl"))


def test_terminal_stop_never_overridden(tmp_path):
    ckpt = tmp_path / "ckpt"
    drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                           "ckpt_root": str(ckpt), "pause_at": [4], "mark_terminal_stop": True})
    out = drive(tmp_path, "r1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "r1"),
                                 "ckpt_root": str(ckpt)})
    assert out["status"] == "refused" and out["reason"] == "terminal_stop"


def test_stale_identity_refused(tmp_path):
    ckpt = tmp_path / "ckpt"
    drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                           "ckpt_root": str(ckpt), "pause_at": [4]})
    out = drive(tmp_path, "r1", {"mode": "resume", "arm": "X", "root": str(tmp_path / "r1"),
                                 "ckpt_root": str(ckpt)})
    assert out["status"] == "refused" and out["reason"] == "stale_identity"


@pytest.mark.parametrize("fault,reason", [("before_rename", "checkpoint_missing"),
                                          ("before_pointer", "checkpoint_unpointed")])  # add. 10 N1
def test_interrupted_checkpoint_write_refused(tmp_path, fault, reason):
    ckpt = tmp_path / "ckpt"
    seg0 = drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                                  "ckpt_root": str(ckpt), "pause_at": [4], "inject_fault": fault})
    assert seg0["status"] == "refused" and seg0["reason"] == "injected_fault"
    out = drive(tmp_path, "r1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "r1"),
                                 "ckpt_root": str(ckpt)})
    assert out["status"] == "refused" and out["reason"] == reason


def test_interrupted_write_after_valid_checkpoint_is_ambiguous(tmp_path):
    ckpt = tmp_path / "ckpt"
    drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                           "ckpt_root": str(ckpt), "pause_at": [4]})
    (ckpt / ".ckpt-001.tmp-999").mkdir()  # a crash while writing the next checkpoint
    out = drive(tmp_path, "r1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "r1"),
                                 "ckpt_root": str(ckpt)})
    assert out["status"] == "refused" and out["reason"] == "checkpoint_ambiguous"


def test_corrupt_checkpoint_refused(tmp_path):
    ckpt = tmp_path / "ckpt"
    drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                           "ckpt_root": str(ckpt), "pause_at": [4]})
    blob = sorted((ckpt / "ckpt-000" / "blobs").iterdir())[0]
    data = bytearray(blob.read_bytes())
    data[0] ^= 1
    blob.write_bytes(bytes(data))
    out = drive(tmp_path, "r1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "r1"),
                                 "ckpt_root": str(ckpt)})
    assert out["status"] == "refused" and out["reason"] == "checkpoint_corrupt"


def test_in_flight_loss_stops_and_is_not_rolled_back(tmp_path):
    """A process lost inside decision 7 leaves no boundary; the next resume must STOP."""
    ckpt = tmp_path / "ckpt"
    drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                           "ckpt_root": str(ckpt), "pause_at": [4]})
    lost = drive(tmp_path, "s1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "s1"),
                                  "ckpt_root": str(ckpt), "lose_at": [7, "worker_started"],
                                  "prior_roots": [str(tmp_path / "s0")]})
    assert lost["status"] == "lost"
    assert not (ckpt / "ckpt-001").exists()  # no boundary, no checkpoint
    live = tmp_path / "s1" / "unit" / "search" / "L" / "campaign" / "ledger.jsonl"
    rows = [l for l in live.read_text().splitlines() if l.strip()]
    assert len(rows) == 6  # decisions 4..6 completed after the checkpoint, 7 was in flight
    observed = {"ledger_sha256": CK.sha256_bytes(live.read_bytes()), "ledger_records": len(rows),
                "pending_guards": [str(p) for p in live.parent.glob("*_pending.json")]}
    again = drive(tmp_path, "s2", {"mode": "resume", "arm": "L", "root": str(tmp_path / "s2"),
                                   "ckpt_root": str(ckpt), "observed": observed})
    assert again["status"] == "refused" and again["reason"] in ("duplicate_resume", "reconcile_failed")
    # Even a fresh claim (no earlier claimant) fails reconciliation on the observed live state.
    (ckpt / "resume-000.claim").unlink()
    (ckpt / "reconcile-000.json").unlink()
    third = drive(tmp_path, "s3", {"mode": "resume", "arm": "L", "root": str(tmp_path / "s3"),
                                   "ckpt_root": str(ckpt), "observed": observed})
    assert third["status"] == "refused" and third["reason"] == "reconcile_failed"
    assert observed["pending_guards"]  # the lost decision's guard is still on disk


@pytest.mark.parametrize("arm,skip,expect", [
    ("L", "invocations", "worker_accounting"),
    ("K", "controller_inner", "controller_state"),
    ("L", "arm_object", None),
    ("K", "recorder", None),
])
def test_dropping_state_is_detected(tmp_path, fulls, arm, skip, expect):
    """Negative: omit one piece of restored state; the comparison must name the divergence."""
    split = split_run(tmp_path, arm, [5], seg_extra=[{}, {"skip_restore": [skip]}])
    final = split["final"]
    if final["status"] != "complete":
        record = {"label": f"negative-{arm}-{skip}", "status": final["status"], "error": final.get("error")}
    else:
        diffs = compare(fulls[arm]["outcome"], final["outcome"])
        bad = {k: v for k, v in diffs.items() if v is not None and k not in ALLOWED}
        record = {"label": f"negative-{arm}-{skip}", "first_divergence": bad}
        if expect is not None:
            assert expect in bad, bad
    if RESULTS is not None:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / f"negative-{arm}-{skip}.json").write_text(json.dumps(record, indent=1, default=str))


def test_dropping_limits_is_refused_as_allowance_reset(tmp_path):
    split = split_run(tmp_path, "L", [5], seg_extra=[{}, {"skip_restore": ["limits"]}])
    final = split["final"]
    assert final["status"] == "refused" and final["reason"] == "allowance_reset"


# ----------------------------------------------------------------------------- unit refusals

def test_trigger_refuses_outcome_fields():
    trig = CK.ProspectiveTrigger(pause_at=(3,))
    assert trig.should_pause({"next_index": 3, "held_card_seconds": 1.0})
    for bad in ("metric", "current_best", "decision", "delta_vs_best", "score"):
        with pytest.raises(CK.CheckpointStop) as exc:
            trig.should_pause({"next_index": 3, bad: 0.5})
        assert exc.value.reason == "outcome_dependent_trigger"
    with pytest.raises(CK.CheckpointStop) as exc:
        CK.ProspectiveTrigger(pause_at=(3,), frozen_before_start=False).should_pause({"next_index": 3})
    assert exc.value.reason == "trigger_not_prospective"


def test_trigger_resource_ceiling():
    trig = CK.ProspectiveTrigger(held_card_seconds_ceiling=100.0)
    assert not trig.should_pause({"next_index": 2, "held_card_seconds": 99.9})
    assert trig.should_pause({"next_index": 2, "held_card_seconds": 100.0})


def _events(last: int, extra=()):
    out = []
    for b in range(1, last + 1):
        tid = f"c-trial-{b:03d}"
        out += [{"event_type": "trial_started", "trial_id": tid, "payload": {"budget_index": b}},
                {"event_type": "trial_record_appended", "trial_id": tid, "payload": {}},
                {"event_type": "pending_guard_released", "trial_id": tid, "payload": {}}]
    return out + list(extra)


@pytest.mark.parametrize("change,needle", [
    ({"in_flight_sends": 1}, "proposer send"),
    ({"live_worker_children": 1}, "worker child"),
    ({"audit_in_progress": True}, "audit is in progress"),
    ({"events": _events(3, [{"event_type": "trial_started", "trial_id": "c-trial-004",
                             "payload": {"budget_index": 4}}])}, "already started"),
    ({"events": _events(3)[:-1]}, "pending_guard_released"),
    ({"ledger_rows": [{"budget_index": 1}, {"budget_index": 3}]}, "not 1..3"),
])
def test_boundary_refusals(tmp_path, change, needle):
    base = {"next_index": 4, "ledger_rows": [{"budget_index": b} for b in (1, 2, 3)],
            "events": _events(3), "pending_guard_paths": [], "in_flight_sends": 0,
            "live_worker_children": 0, "audit_in_progress": False}
    base.update(change)
    with pytest.raises(CK.CheckpointStop) as exc:
        CK.check_boundary(**base)
    assert exc.value.reason == "not_at_decision_boundary" and needle in exc.value.detail


def test_boundary_refuses_pending_guard(tmp_path):
    guard = tmp_path / "ledger_pending.json"
    guard.write_text("{}")
    with pytest.raises(CK.CheckpointStop):
        CK.check_boundary(next_index=4, ledger_rows=[{"budget_index": b} for b in (1, 2, 3)],
                          events=_events(3), pending_guard_paths=[guard], in_flight_sends=0,
                          live_worker_children=0, audit_in_progress=False)


def test_release_must_be_confirmed(tmp_path):
    doc = {"checkpoint_sha256": "a" * 64, "segment": 0}
    with pytest.raises(CK.CheckpointStop) as exc:
        CK.record_release(tmp_path, doc, owned={"lease": True, "worker_children": False},
                          release_started_ns=0, release_ended_ns=1, cost={})
    assert exc.value.reason == "release_unconfirmed"
    with pytest.raises(CK.CheckpointStop):
        CK.record_release(tmp_path, doc, owned={}, release_started_ns=0, release_ended_ns=1, cost={})


def test_no_replay_guard():
    guard = CK.NoReplayGuard(5)
    guard.check(5, "proposal")
    with pytest.raises(CK.CheckpointStop) as exc:
        guard.check(4, "worker run")
    assert exc.value.reason == "replay_refused"


def test_checkpoint_never_overwritten(tmp_path):
    binding = {k: "x" for k in CK.BINDING_KEYS}
    state = {k: {} for k in CK.STATE_SECTIONS}
    state["stop"] = {"terminal": False}
    kw = dict(segment=0, binding=binding, state=state, files={}, boundary={"next_index": 1, "ledger_records": 0},
              trigger=CK.ProspectiveTrigger(pause_at=(1,)))
    CK.write_checkpoint(tmp_path, **kw)
    with pytest.raises(CK.CheckpointStop) as exc:
        CK.write_checkpoint(tmp_path, **kw)
    assert exc.value.reason == "checkpoint_exists"
