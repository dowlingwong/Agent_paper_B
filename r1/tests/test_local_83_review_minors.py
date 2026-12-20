"""Local -83 add. 10: Compute's review of -83 (fb3558f5e) M1-M7, N1 and D8, each fixed fail-closed.

Every test here fails at f654c4c49 (the add. 7 code before these fixes) and passes after them.  CPU only;
development evidence.  The driver tests run the real §4F composition in fresh processes
(``r1.tests.local_83_driver``), with the replaced parts listed in each outcome.
"""
from __future__ import annotations

import json
import math
import socket
from pathlib import Path

import pytest

from r1.c3 import b4f_checkpoint as CK
from r1.c3 import b4f_ownership as O
from r1.c3.b4f_checkpoint import CheckpointStop
from r1.tests.local_83_compare import compare
from r1.tests.test_local_83_checkpoint import ALLOWED, drive

BINDING = {k: f"v-{k}" for k in CK.BINDING_KEYS}
STATE = {k: {} for k in CK.STATE_SECTIONS}
STATE["stop"] = {"terminal": False, "reason": None}
HOST = socket.gethostname()
PREBOUND = {"s": ("ada", "topas")}
COMPONENTS = dict.fromkeys(O.LIABILITY_COMPONENTS, 10.0)
# The required observation sets, pinned here so that the module constants cannot shrink unnoticed.
RECONCILE_OBS = ("ledger_sha256", "ledger_records", "pending_guards", "other_owner", "unknown_remote_jobs",
                 "later_checkpoint")
EVICTION_OBS = ("ledger_records", "ledger_sha256", "pending_guards", "commit_events_after_boundary",
                "late_completion", "handback_verified")


def test_required_observation_sets_are_pinned():
    assert tuple(CK.OBSERVATION_KEYS) == RECONCILE_OBS
    assert tuple(O.EVICTION_OBSERVATION_KEYS) == EVICTION_OBS


def _ckpt(root: Path, segment: int = 0, previous: str | None = None, fault: str | None = None):
    led = root.parent / "ledger.jsonl"
    led.write_bytes(b'{"budget_index":1}\n')
    return CK.write_checkpoint(root, segment=segment, binding=BINDING, state=STATE, files={"ledger": led},
                               boundary={"next_index": 2, "ledger_records": 1, "forecast_ledger_count": None},
                               trigger=CK.ProspectiveTrigger(pause_at=(2,)), previous_digest=previous,
                               inject_fault=fault)


def _claim(root: Path) -> CK.ResumeClaim:
    doc = CK.load_checkpoint(root)
    CK.record_release(root, doc, owned={"lease": True}, release_started_ns=0, release_ended_ns=1, cost={})
    return CK.ResumeClaim(root, doc, claimant="t", expected_binding_sha256=CK.sha256_json(BINDING))


def _clean(doc) -> dict:
    return {"ledger_sha256": doc["files"]["ledger"]["sha256"], "ledger_records": 1, "pending_guards": [],
            "other_owner": [], "unknown_remote_jobs": [], "later_checkpoint": []}


# ----------------------------------------------------------------------------- M1 reconcile_once

def test_m1_reconcile_with_nothing_observed_is_incomplete(tmp_path):
    root = tmp_path / "ck"
    _ckpt(root)
    claim = _claim(root)
    with pytest.raises(CheckpointStop) as exc:
        CK.reconcile_once(claim, observed={})
    assert exc.value.reason == "reconcile_incomplete"
    rec = json.loads((root / "reconcile-000.json").read_text())
    assert sorted(x.split()[0] for x in rec["incomplete"]) == sorted(RECONCILE_OBS)


@pytest.mark.parametrize("key", RECONCILE_OBS)
@pytest.mark.parametrize("how", ["absent", "none"])
def test_m1_each_missing_observation_is_incomplete(tmp_path, key, how):
    root = tmp_path / "ck"
    doc = _ckpt(root)
    obs = _clean(doc)
    if how == "absent":
        del obs[key]
    else:
        obs[key] = None
    with pytest.raises(CheckpointStop) as exc:
        CK.reconcile_once(_claim(root), observed=obs)
    assert exc.value.reason == "reconcile_incomplete" and key in exc.value.detail


@pytest.mark.parametrize("key,value", [("pending_guards", False), ("other_owner", ""), ("later_checkpoint", 0),
                                       ("ledger_records", "1"), ("ledger_sha256", "x")])
def test_m1_an_ill_typed_observation_is_incomplete(tmp_path, key, value):
    root = tmp_path / "ck"
    doc = _ckpt(root)
    with pytest.raises(CheckpointStop) as exc:
        CK.reconcile_once(_claim(root), observed={**_clean(doc), key: value})
    assert exc.value.reason == "reconcile_incomplete"


def test_m1_complete_clean_observations_reconcile(tmp_path):
    root = tmp_path / "ck"
    doc = _ckpt(root)
    rec = CK.reconcile_once(_claim(root), observed=_clean(doc))
    assert rec["problems"] == [] and rec["incomplete"] == []


def test_m1_driver_reconciles_against_the_disk(tmp_path):
    ckpt = tmp_path / "ckpt"
    seg0 = drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                                  "ckpt_root": str(ckpt), "pause_at": [4]})
    assert seg0["status"] == "paused"
    out = drive(tmp_path, "r1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "r1"),
                                 "ckpt_root": str(ckpt), "prior_roots": [str(tmp_path / "s0")]})
    assert out["status"] == "complete", out
    obs = out["reconcile"]["observed"]
    assert set(RECONCILE_OBS) <= set(obs)
    doc0 = json.loads((ckpt / "ckpt-000" / "checkpoint.json").read_text())
    assert obs["ledger_sha256"] == doc0["files"]["ledger"]["sha256"]
    assert obs["ledger_records"] == doc0["boundary"]["ledger_records"] == 3
    assert obs["live_cdir"].startswith(str(tmp_path / "s0"))
    assert obs["pending_guards"] == [] and obs["later_checkpoint"] == [] and obs["other_owner"] == []


@pytest.mark.parametrize("key", ["pending_guards", "ledger_sha256", "later_checkpoint"])
def test_m1_driver_refuses_an_unobserved_key(tmp_path, key):
    ckpt = tmp_path / "ckpt"
    drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                           "ckpt_root": str(ckpt), "pause_at": [4]})
    out = drive(tmp_path, "r1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "r1"),
                                 "ckpt_root": str(ckpt), "unobserve": [key]})
    assert out["status"] == "refused" and out["reason"] == "reconcile_incomplete", out


def test_m1_driver_refuses_when_the_live_campaign_is_unknown(tmp_path):
    ckpt = tmp_path / "ckpt"
    drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                           "ckpt_root": str(ckpt), "pause_at": [4]})
    (ckpt / "LIVE").unlink()
    out = drive(tmp_path, "r1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "r1"),
                                 "ckpt_root": str(ckpt)})
    assert out["status"] == "refused" and out["reason"] == "reconcile_incomplete", out


def test_m1_in_flight_loss_is_refused_from_disk_alone(tmp_path):
    """No injected observation: the resume itself sees decisions 4..6 and the open guard of 7 on disk."""
    ckpt = tmp_path / "ckpt"
    drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                           "ckpt_root": str(ckpt), "pause_at": [4]})
    lost = drive(tmp_path, "s1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "s1"),
                                  "ckpt_root": str(ckpt), "lose_at": [7, "worker_started"]})
    assert lost["status"] == "lost"
    (ckpt / "resume-000.claim").unlink()  # even a fresh claim, with no earlier claimant
    (ckpt / "reconcile-000.json").unlink()
    out = drive(tmp_path, "s2", {"mode": "resume", "arm": "L", "root": str(tmp_path / "s2"),
                                 "ckpt_root": str(ckpt)})
    assert out["status"] == "refused" and out["reason"] == "reconcile_failed", out
    rec = json.loads((ckpt / "reconcile-000.json").read_text())
    assert rec["observed"]["ledger_records"] == 6 and rec["observed"]["pending_guards"]
    assert rec["observed"]["live_cdir"].startswith(str(tmp_path / "s1"))


# ----------------------------------------------------------------------------- M2 classify_eviction

def _evict_obs(doc) -> dict:
    return {"ledger_records": 1, "ledger_sha256": doc["files"]["ledger"]["sha256"], "pending_guards": [],
            "commit_events_after_boundary": 0, "late_completion": False, "handback_verified": True}


def test_m2_complete_observations_classify_as_pause(tmp_path):
    doc = _ckpt(tmp_path / "ck")
    assert O.classify_eviction(at="between", checkpoint=doc, observed=_evict_obs(doc))["classification"] == "pause"


@pytest.mark.parametrize("key", EVICTION_OBS)
def test_m2_each_absent_field_stops(tmp_path, key):
    doc = _ckpt(tmp_path / "ck")
    obs = _evict_obs(doc)
    del obs[key]
    out = O.classify_eviction(at="between", checkpoint=doc, observed=obs)
    assert out["classification"] == "stop" and out["reason"] == "observation_incomplete", out


@pytest.mark.parametrize("key,value", [("late_completion", "no"), ("commit_events_after_boundary", False),
                                       ("pending_guards", 0), ("handback_verified", 1)])
def test_m2_ill_typed_field_stops(tmp_path, key, value):
    doc = _ckpt(tmp_path / "ck")
    out = O.classify_eviction(at="between", checkpoint=doc, observed={**_evict_obs(doc), key: value})
    assert out["classification"] == "stop" and out["reason"] == "observation_incomplete", out


# ----------------------------------------------------------------------------- M3 fence -> acquire

def test_m3_reacquire_after_fence_needs_a_logged_reconciliation(tmp_path):
    reg = O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST)
    first = reg.acquire("s", route="ada", lane="w1", owner="o1")
    with pytest.raises(CheckpointStop) as early:
        reg.record_fence_reconciliation("s", reconciled={k: True for k in O.FENCE_RECONCILE_KEYS})
    assert early.value.reason == "duplicate_claim"
    reg.fence_out("s", evidence={"old_owner_terminated": True})
    with pytest.raises(CheckpointStop) as exc:
        reg.acquire("s", route="ada", lane="w2", owner="o2")
    assert exc.value.reason == "fence_unreconciled"
    partial = {k: True for k in O.RECONCILE_KEYS}  # the release keys alone are not enough after a fence
    with pytest.raises(CheckpointStop) as inc:
        reg.record_fence_reconciliation("s", reconciled=partial)
    assert inc.value.reason == "unreconciled_fence"
    with pytest.raises(CheckpointStop):
        reg.acquire("s", route="ada", lane="w2", owner="o2")
    reg.record_fence_reconciliation("s", reconciled={k: True for k in O.FENCE_RECONCILE_KEYS})
    second = reg.acquire("s", route="ada", lane="w2", owner="o2")
    assert second.generation == first.generation + 1
    reg.release(second, reconciled={k: True for k in O.RECONCILE_KEYS})
    with pytest.raises(CheckpointStop) as nf:
        reg.record_fence_reconciliation("s", reconciled={k: True for k in O.FENCE_RECONCILE_KEYS})
    assert nf.value.reason == "not_fenced"


def test_m3_a_reconciliation_of_an_earlier_fence_does_not_cover_a_later_one(tmp_path):
    reg = O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST)
    full = {k: True for k in O.FENCE_RECONCILE_KEYS}
    reg.acquire("s", route="ada", lane="w1", owner="o1")
    reg.fence_out("s", evidence={"handback_verified": True})
    reg.record_fence_reconciliation("s", reconciled=full)
    reg.acquire("s", route="ada", lane="w2", owner="o2")
    reg.fence_out("s", evidence={"handback_verified": True})
    with pytest.raises(CheckpointStop) as exc:
        reg.acquire("s", route="ada", lane="w3", owner="o3")
    assert exc.value.reason == "fence_unreconciled"


# ----------------------------------------------------------------------------- M4 cancel

def test_m4_cancel_is_generation_fenced_and_refuses_a_transferred_start(tmp_path):
    adm = O.AggregateAdmission(tmp_path / "adm.json", cap_s=100.0, authority_host=HOST)
    adm.reserve("s", lane="w1", route="ada", generation=1, components=COMPONENTS)
    adm.transfer("s", lane="w2", route="ada", generation=2)
    with pytest.raises(CheckpointStop) as stale:
        adm.cancel("s", generation=1, reason="stale owner says not_run")
    assert stale.value.reason == "fenced_out"
    with pytest.raises(CheckpointStop) as moved:
        adm.cancel("s", generation=2, reason="not_run")
    assert moved.value.reason == "executed_start_not_cancellable"
    assert adm.snapshot()["reserved_total_s"] == 70.0  # the reservation stays while s may run
    with pytest.raises(CheckpointStop) as full:
        adm.reserve("t", lane="w3", route="ada", generation=1, components=COMPONENTS)
    assert full.value.reason == "insufficient_headroom"


def test_m4_cancel_refuses_a_start_with_a_recorded_execution(tmp_path):
    adm = O.AggregateAdmission(tmp_path / "adm.json", cap_s=200.0, authority_host=HOST)
    adm.reserve("s", lane="w1", route="ada", generation=1, components=COMPONENTS)
    with pytest.raises(CheckpointStop) as wrong:
        adm.record_execution("s", generation=2, kind="dispatch")
    assert wrong.value.reason == "fenced_out"
    adm.record_execution("s", generation=1, kind="dispatch")
    with pytest.raises(CheckpointStop) as exc:
        adm.cancel("s", generation=1, reason="not_run")
    assert exc.value.reason == "executed_start_not_cancellable"
    adm.reserve("u", lane="w1", route="ada", generation=1, components=COMPONENTS)
    out = adm.cancel("u", generation=1, reason="not_run after campaign STOP")  # never ran: cancellable
    assert out["cancelled"] and adm.snapshot()["reserved_total_s"] == 70.0


# ----------------------------------------------------------------------------- M5 authority host

def test_m5_registry_refuses_a_non_authority_host(tmp_path):
    with pytest.raises(CheckpointStop) as other:
        O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST, this_host="topas-node")
    assert other.value.reason == "not_authority_host"
    O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST)
    with pytest.raises(CheckpointStop) as rebound:  # a second declared authority for the same registry
        O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host="topas-node",
                            this_host="topas-node")
    assert rebound.value.reason == "not_authority_host"
    with pytest.raises(CheckpointStop) as undeclared:
        O.OwnershipRegistry(tmp_path / "reg2", prebound_routes=PREBOUND, authority_host="")
    assert undeclared.value.reason == "authority_host_undeclared"


def test_m5_every_operation_rechecks_the_authority(tmp_path):
    reg = O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST)
    lease = reg.acquire("s", route="ada", lane="w1", owner="o1")
    (tmp_path / "reg" / "AUTHORITY").write_text(json.dumps({"authority_host": "elsewhere"}))
    for call in (lambda: reg.guarded_append(lease, tmp_path / "l.jsonl", b"{}"),
                 lambda: reg.fence_out("s", evidence={"old_owner_terminated": True}),
                 lambda: reg.release(lease, reconciled={k: True for k in O.RECONCILE_KEYS})):
        with pytest.raises(CheckpointStop) as exc:
            call()
        assert exc.value.reason == "not_authority_host"
    assert not (tmp_path / "l.jsonl").exists()


def test_m5_admission_refuses_a_non_authority_host(tmp_path):
    with pytest.raises(CheckpointStop) as other:
        O.AggregateAdmission(tmp_path / "adm.json", cap_s=100.0, authority_host=HOST, this_host="ada-node")
    assert other.value.reason == "not_authority_host"
    adm = O.AggregateAdmission(tmp_path / "adm.json", cap_s=100.0, authority_host=HOST)
    (tmp_path / "adm.json.AUTHORITY").write_text(json.dumps({"authority_host": "elsewhere"}))
    with pytest.raises(CheckpointStop) as exc:
        adm.reserve("s", lane="w1", route="ada", generation=1, components=COMPONENTS)
    assert exc.value.reason == "not_authority_host"


@pytest.mark.parametrize("round_", range(3))
def test_m5_concurrent_first_use_never_reads_a_partial_authority(tmp_path, round_):
    """Tier 2 found it: racing first users of a fresh registry / ledger read a half-written AUTHORITY file."""
    from r1.tests.test_local_83_ownership import race
    starts = [f"s{i:02d}" for i in range(12)]
    prebound = {s: ["ada", "topas"] for s in starts}
    jobs = []
    for i, s in enumerate(starts):
        if i % 2:
            jobs.append({"op": "reserve", "who": f"r{i}", "admission": str(tmp_path / "adm.json"), "cap_s": 1e6,
                         "authority_host": HOST, "start_id": s, "lane": f"l{i}", "route": "ada",
                         "components": COMPONENTS})
        else:
            jobs.append({"op": "acquire", "who": f"a{i}", "registry": str(tmp_path / "reg"), "prebound": prebound,
                         "authority_host": HOST, "start_id": s, "route": "ada", "lane": f"l{i}"})
    out = race(tmp_path, jobs)
    assert all(o["ok"] for o in out), [o for o in out if not o["ok"]]
    assert not [p for p in tmp_path.rglob(".*AUTHORITY*")], "temporary authority files left behind"


# ----------------------------------------------------------------------------- M6 carry_allowances

@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -math.inf])
def test_m6_nonfinite_restored_counter_is_refused(bad):
    doc = {"state": {"limits": {"counts": {"manager_calls": 11}}, "budget_guard": {}, "charges": {}}}
    with pytest.raises(CheckpointStop) as exc:
        CK.carry_allowances(doc, {"limits": {"counts": {"manager_calls": bad}}})
    assert exc.value.reason == "allowance_nonfinite"


def test_m6_nonfinite_saved_counter_and_bool_are_refused():
    doc = {"state": {"limits": {"counts": {"manager_calls": float("nan")}}, "budget_guard": {}, "charges": {}}}
    with pytest.raises(CheckpointStop) as saved:
        CK.carry_allowances(doc, {"limits": {"counts": {"manager_calls": 11}}})
    assert saved.value.reason == "allowance_nonfinite"
    doc = {"state": {"limits": {"counts": {"manager_calls": 1}}, "budget_guard": {}, "charges": {}}}
    with pytest.raises(CheckpointStop) as boolean:
        CK.carry_allowances(doc, {"limits": {"counts": {"manager_calls": True}}})
    assert boolean.value.reason == "allowance_reset"
    assert CK.carry_allowances(doc, {"limits": {"counts": {"manager_calls": 2}}}) == {"limits.counts.manager_calls": 2}


# ----------------------------------------------------------------------------- M7 NoReplayGuard

def test_m7_first_check_after_resume_must_be_next_index():
    with pytest.raises(CheckpointStop) as exc:
        CK.NoReplayGuard(5).check(7, "trial")
    assert exc.value.reason == "skip_refused"


def test_m7_later_checks_are_monotone_without_skips():
    g = CK.NoReplayGuard(5)
    for i in (5, 5, 6, 6, 7):  # several operations of one decision, then the next decision
        g.check(i, "op")
    with pytest.raises(CheckpointStop) as skip:
        g.check(9, "trial")
    assert skip.value.reason == "skip_refused"
    with pytest.raises(CheckpointStop) as back:
        g.check(6, "worker run")
    assert back.value.reason == "replay_refused"
    assert g.seen == [5, 5, 6, 6, 7]


# ----------------------------------------------------------------------------- N1 unpointed checkpoint

def test_n1_crash_before_pointer_is_named_unpointed(tmp_path):
    root = tmp_path / "ck"
    d0 = _ckpt(root, 0)
    _claim(root)
    with pytest.raises(CheckpointStop):
        _ckpt(root, 1, previous=d0["checkpoint_sha256"], fault="before_pointer")
    with pytest.raises(CheckpointStop) as exc:
        CK.load_checkpoint(root)
    assert exc.value.reason == "checkpoint_unpointed" and "ckpt-001" in exc.value.detail


def test_n1_first_checkpoint_without_pointer_is_unpointed(tmp_path):
    root = tmp_path / "ck"
    with pytest.raises(CheckpointStop):
        _ckpt(root, 0, fault="before_pointer")
    with pytest.raises(CheckpointStop) as exc:
        CK.load_checkpoint(root)
    assert exc.value.reason == "checkpoint_unpointed"


def test_n1_driver_second_segment_crash_before_pointer(tmp_path):
    ckpt = tmp_path / "ckpt"
    drive(tmp_path, "s0", {"mode": "segment", "arm": "L", "root": str(tmp_path / "s0"),
                           "ckpt_root": str(ckpt), "pause_at": [4]})
    s1 = drive(tmp_path, "s1", {"mode": "resume", "arm": "L", "root": str(tmp_path / "s1"),
                                "ckpt_root": str(ckpt), "pause_at": [7], "inject_fault": "before_pointer"})
    assert s1["status"] == "refused" and s1["reason"] == "injected_fault"
    out = drive(tmp_path, "s2", {"mode": "resume", "arm": "L", "root": str(tmp_path / "s2"),
                                 "ckpt_root": str(ckpt)})
    assert out["status"] == "refused" and out["reason"] == "checkpoint_unpointed", out


# ----------------------------------------------------------------------------- D8 unproxied control

@pytest.mark.parametrize("arm", ("K", "P", "L", "X"))
def test_d8_instrumentation_is_inert_against_the_unproxied_production_path(tmp_path, arm):
    """The observed full run (LossStore + boundary observer) equals a run with neither, decision for decision."""
    bare = drive(tmp_path, "bare", {"mode": "full", "arm": arm, "root": str(tmp_path / "bare"), "unproxied": True})
    seen = drive(tmp_path, "seen", {"mode": "full", "arm": arm, "root": str(tmp_path / "seen")})
    assert bare["status"] == seen["status"] == "complete", (bare, seen)
    assert bare["instrumented"]["boundary_observer"] is False and bare["instrumented"]["event_store"] != "LossStore"
    assert seen["instrumented"] == {"event_store": "LossStore", "boundary_observer": True}
    assert bare["observed_boundaries"] == {}
    assert len(seen["observed_boundaries"]) == len(seen["outcome"]["decisions"]) > 0
    diffs = {k: v for k, v in compare(seen["outcome"], bare["outcome"]).items() if v is not None and k not in ALLOWED}
    assert not diffs, json.dumps(diffs, default=str)[:3000]
    assert seen["outcome"]["snapshots"] == bare["outcome"]["snapshots"]


def test_d8_unproxied_is_only_an_uninterrupted_full_run(tmp_path):
    out = drive(tmp_path, "bad", {"mode": "full", "arm": "L", "root": str(tmp_path / "bad"), "unproxied": True,
                                  "pause_at": [3]})
    assert out["status"] == "refused" and out["reason"] == "unproxied_misuse"
