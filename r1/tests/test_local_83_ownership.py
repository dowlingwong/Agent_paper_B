"""Local -83 batch 2, add. 2/3 (owner B4F-A100-20 item 2; Science A100 ruling items 8–10).

Cross-lane / cross-route single ownership with a fenced generation, concurrent claimants, publication crashes,
uncontrolled requeue, route switches, HTCondor-style eviction (mid-decision, between decisions, with later
effects, without hand-back), late completion of an evicted owner, and aggregate worst-case admission across
concurrent lanes.  The eviction tests run the real §4F composition (``local_83_driver``, fresh processes).

CPU only; development evidence.  Every race uses separate OS processes released together by a ``go`` file.
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_checkpoint as CK
from r1.c3 import b4f_ownership as O
from r1.c3.b4f_checkpoint import CheckpointStop
from r1.tests.local_83_compare import compare

REPO = Path(__file__).resolve().parents[2]
RESULTS = Path(os.environ["LOCAL83_RESULTS"]) if os.environ.get("LOCAL83_RESULTS") else None
ALLOWED = {"segment_markers", "final_sha256_raw", "snapshot_hashes"}
START = "b4f-start-007"
PREBOUND = {START: ["ada", "topas"], "b4f-start-008": ["topas", "ada"]}
RECONCILED = {k: True for k in O.RECONCILE_KEYS}
FENCE_RECONCILED = {k: True for k in O.FENCE_RECONCILE_KEYS}
HOST = socket.gethostname()  # add. 10 M5: the single declared authority host of this test


def _record(name: str, data) -> None:
    if RESULTS is not None:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / f"{name}.json").write_text(json.dumps(data, indent=1, sort_keys=True, default=str))


def race(tmp: Path, jobs: list[dict]) -> list[dict]:
    go = tmp / "go"
    procs = []
    for i, job in enumerate(jobs):
        args = dict(job, go=str(go), out=str(tmp / f"race-{i}.json"))
        path = tmp / f"race-{i}.args.json"
        path.write_text(json.dumps(args))
        procs.append(subprocess.Popen([sys.executable, "-B", "-m", "r1.tests.local_83_ownership_cli", str(path)],
                                      cwd=REPO, env=dict(os.environ)))
    time.sleep(1.0)  # every claimant is running and polling
    go.write_text("go")
    for p in procs:
        assert p.wait(timeout=120) == 0
    return [json.loads((tmp / f"race-{i}.json").read_text()) for i in range(len(jobs))]


# ----------------------------------------------------------------------------- ownership

def test_concurrent_claimants_across_lanes_and_routes_one_winner(tmp_path):
    jobs = [{"op": "acquire", "who": f"claimant-{i}", "registry": str(tmp_path / "reg"), "prebound": PREBOUND, "authority_host": HOST,
             "start_id": START, "route": "ada" if i % 2 == 0 else "topas", "lane": f"lane-{i}"} for i in range(8)]
    out = race(tmp_path, jobs)
    winners = [o for o in out if o["ok"]]
    _record("ownership-concurrent-claimants", out)
    assert len(winners) == 1, out
    assert winners[0]["lease"]["generation"] == 1 and winners[0]["lease"]["route"] == "ada"
    assert {o["reason"] for o in out if not o["ok"]} <= {"duplicate_claim", "route_not_prebound"}
    reg = O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST)
    assert reg.active_claim(START)["owner"] == winners[0]["who"]


def test_fenced_generation_refuses_the_old_owner(tmp_path):
    reg = O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST)
    a = reg.acquire(START, route="ada", lane="ada-0", owner="A")
    log = tmp_path / "ledger.jsonl"
    reg.guarded_append(a, log, b'{"budget_index": 1}')
    with pytest.raises(CheckpointStop) as live:
        reg.fence_out(START, evidence={"old_owner_terminated": False})
    assert live.value.reason == "cannot_fence_live_owner"
    reg.fence_out(START, evidence={"handback_verified": True})
    reg.record_fence_reconciliation(START, reconciled=FENCE_RECONCILED)  # add. 10 M3
    b = reg.acquire(START, route="ada", lane="ada-1", owner="B")
    assert b.generation == 2
    for call in (lambda: reg.check(a), lambda: reg.guarded_append(a, log, b'{"late": true}')):
        with pytest.raises(CheckpointStop) as exc:
            call()
        assert exc.value.reason == "fenced_out"
    reg.guarded_append(b, log, b'{"budget_index": 2}')
    assert [json.loads(x) for x in log.read_text().splitlines()] == [{"budget_index": 1}, {"budget_index": 2}]


def test_publication_crash_between_generation_and_claim(tmp_path):
    reg = O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST)
    with pytest.raises(CheckpointStop) as exc:
        reg.acquire(START, route="ada", lane="ada-0", owner="A", inject_fault="after_generation")
    assert exc.value.reason == "injected_fault"
    assert reg.generation(START) == 1 and reg.active_claim(START) is None
    lease = reg.acquire(START, route="ada", lane="ada-0", owner="A2")
    assert lease.generation == 2  # a skipped generation, never two owners
    with pytest.raises(CheckpointStop) as dup:
        reg.acquire(START, route="ada", lane="ada-1", owner="A3")
    assert dup.value.reason == "duplicate_claim"


def test_requeue_is_refused():
    with pytest.raises(CheckpointStop) as exc:
        O.on_scheduler_requeue(START, scheduler_job="12345.0")
    assert exc.value.reason == "uncontrolled_requeue"


def test_route_switch_needs_reconciliation_and_the_prebound_order(tmp_path):
    reg = O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST)
    with pytest.raises(CheckpointStop) as first:
        reg.acquire(START, route="topas", lane="t-0", owner="A")
    assert first.value.reason == "route_not_prebound"
    a = reg.acquire(START, route="ada", lane="ada-0", owner="A")
    with pytest.raises(CheckpointStop) as unrec:
        reg.release(a, reconciled={**RECONCILED, "pending_submissions_zero": False}, route_switch=True)
    assert unrec.value.reason == "unreconciled_release"
    reg.release(a, reconciled=RECONCILED, route_switch=False)
    with pytest.raises(CheckpointStop) as noswitch:
        reg.acquire(START, route="topas", lane="t-0", owner="B")
    assert noswitch.value.reason == "route_switch_unreconciled"
    a2 = reg.acquire(START, route="ada", lane="ada-1", owner="A2")
    reg.release(a2, reconciled=RECONCILED, route_switch=True)
    b = reg.acquire(START, route="topas", lane="t-0", owner="B")
    assert b.generation == 3 and b.route == "topas"
    reg.fence_out(START, evidence={"old_owner_terminated": True})
    with pytest.raises(CheckpointStop) as back:
        reg.acquire(START, route="ada", lane="ada-2", owner="C")  # a fenced owner is no route switch
    assert back.value.reason == "route_switch_unreconciled"


def test_terminal_release_is_final(tmp_path):
    reg = O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST)
    a = reg.acquire(START, route="ada", lane="ada-0", owner="A")
    reg.release(a, reconciled=RECONCILED, terminal=True)
    with pytest.raises(CheckpointStop) as exc:
        reg.acquire(START, route="ada", lane="ada-1", owner="B")
    assert exc.value.reason == "terminal_stop"


# ----------------------------------------------------------------------------- eviction on the real composition

def drive(tmp: Path, name: str, args: dict) -> dict:
    args = dict(args, out=str(tmp / f"{name}.out.json"))
    path = tmp / f"{name}.args.json"
    path.write_text(json.dumps(args))
    proc = subprocess.run([sys.executable, "-B", "-m", "r1.tests.local_83_driver", str(path)],
                          cwd=REPO, capture_output=True, text=True, env=dict(os.environ), timeout=600)
    assert proc.returncode == 0, proc.stderr[-4000:]
    return json.loads((tmp / f"{name}.out.json").read_text())


def observed_from(root: Path, arm: str, **extra) -> dict:
    cdir = root / "unit" / "search" / arm / "campaign"
    data = (cdir / "ledger.jsonl").read_bytes()
    pending = [str(p) for p in cdir.glob("*_pending.json")]
    return {"ledger_records": len([x for x in data.splitlines() if x.strip()]),
            "ledger_sha256": CK.sha256_bytes(data), "pending_guards": pending,
            "commit_events_after_boundary": 0, "late_completion": False, **extra}


@pytest.fixture(scope="module")
def paused(tmp_path_factory):
    """Segment 0 of K, paused at boundary 10 under lease generation 1; plus the uninterrupted run."""
    tmp = tmp_path_factory.mktemp("evict")
    full = drive(tmp, "full", {"mode": "full", "arm": "K", "root": str(tmp / "full")})
    seg0 = drive(tmp, "seg0", {"mode": "segment", "arm": "K", "root": str(tmp / "seg0"),
                               "ckpt_root": str(tmp / "ckpt"), "pause_at": [10]})
    assert seg0["status"] == "paused"
    return {"tmp": tmp, "full": full, "seg0": seg0, "doc": CK.load_checkpoint(tmp / "ckpt")}


def test_eviction_between_decisions_at_the_checkpoint_is_a_pause_and_resumes_exactly(tmp_path, paused):
    reg = O.OwnershipRegistry(tmp_path / "reg", prebound_routes=PREBOUND, authority_host=HOST)
    a = reg.acquire(START, route="ada", lane="ada-0", owner="segment-0")
    obs = observed_from(paused["tmp"] / "seg0", "K", handback_verified=True)
    verdict = O.classify_eviction(at="between", checkpoint=paused["doc"], observed=obs)
    assert verdict["classification"] == "pause", verdict
    reg.fence_out(START, evidence={"handback_verified": True})
    reg.record_fence_reconciliation(START, reconciled=FENCE_RECONCILED)  # add. 10 M3
    b = reg.acquire(START, route="ada", lane="ada-1", owner="segment-1")
    ckpt = tmp_path / "ckpt"
    shutil.copytree(paused["tmp"] / "ckpt", ckpt)
    out = drive(tmp_path, "resume", {"mode": "resume", "arm": "K", "root": str(tmp_path / "resume"),
                                     "ckpt_root": str(ckpt), "prior_roots": [str(paused["tmp"] / "seg0")]})
    assert out["status"] == "complete"
    diffs = {k: v for k, v in compare(paused["full"]["outcome"], out["outcome"]).items()
             if v is not None and k not in ALLOWED}
    _record("eviction-between-pause-resume-K", {"verdict": verdict, "lease_old": O.lease_dict(a),
                                                "lease_new": O.lease_dict(b), "first_divergence": diffs or None})
    assert not diffs, diffs
    # The evicted owner's late completion cannot publish a checkpoint or append to the ledger.
    with pytest.raises(CheckpointStop) as late:
        O.fenced_write_checkpoint(reg, a, tmp_path / "late-ckpt", segment=1, binding={}, state={}, files={},
                                  boundary={}, trigger=CK.ProspectiveTrigger(pause_at=(11,)))
    assert late.value.reason == "fenced_out"
    assert not (tmp_path / "late-ckpt").exists()


@pytest.mark.parametrize("case", ["mid_decision", "later_commits", "no_handback", "pending_guard",
                                  "late_completion", "no_checkpoint"])
def test_eviction_that_is_not_a_clean_boundary_stops(tmp_path, paused, case):
    doc = paused["doc"]
    if case == "mid_decision":
        ckpt = tmp_path / "ckpt"
        shutil.copytree(paused["tmp"] / "ckpt", ckpt)
        lost = drive(tmp_path, "lost", {"mode": "resume", "arm": "K", "root": str(tmp_path / "lost"),
                                        "ckpt_root": str(ckpt), "lose_at": [12, "trial_started"],
                                        "prior_roots": [str(paused["tmp"] / "seg0")]})
        assert lost["status"] == "lost"
        verdict = O.classify_eviction(at="mid", checkpoint=doc,
                                      observed=observed_from(tmp_path / "lost", "K", handback_verified=True))
    elif case == "later_commits":
        ckpt = tmp_path / "ckpt"
        shutil.copytree(paused["tmp"] / "ckpt", ckpt)
        later = drive(tmp_path, "later", {"mode": "resume", "arm": "K", "root": str(tmp_path / "later"),
                                          "ckpt_root": str(ckpt), "pause_at": [13],
                                          "prior_roots": [str(paused["tmp"] / "seg0")]})
        assert later["status"] == "paused" and later["paused_at"] == 13
        # evicted at boundary 13 but judged against the checkpoint at 10 (the one at 13 is not trusted here)
        verdict = O.classify_eviction(at="between", checkpoint=doc,
                                      observed=observed_from(tmp_path / "later", "K", handback_verified=True))
    else:
        extra = {"no_handback": {"handback_verified": False},
                 "pending_guard": {"handback_verified": True, "pending_guards": ["ledger_pending.json"]},
                 "late_completion": {"handback_verified": True, "late_completion": True},
                 "no_checkpoint": {"handback_verified": True}}[case]
        obs = observed_from(paused["tmp"] / "seg0", "K")
        obs.update(extra)
        verdict = O.classify_eviction(at="between", checkpoint=None if case == "no_checkpoint" else doc, observed=obs)
    _record(f"eviction-{case}", verdict)
    expected = {"mid_decision": "eviction_mid_decision", "later_commits": "subsequent_effects",
                "no_handback": "handback_unverified", "pending_guard": "pending_guard",
                "late_completion": "late_completion", "no_checkpoint": "no_published_checkpoint"}[case]
    assert verdict == {**verdict, "classification": "stop", "reason": expected}, verdict


# ----------------------------------------------------------------------------- aggregate admission

COMPONENTS = {"queued": 100.0, "startup": 50.0, "pauses": 25.0, "restore": 25.0, "eviction": 60.0,
              "handback": 40.0, "run": 700.0}  # 1,000 s worst case per start


def test_concurrent_lanes_never_overcommit_the_global_cap(tmp_path):
    jobs = [{"op": "reserve", "who": f"lane-{i}", "admission": str(tmp_path / "adm.json"), "cap_s": 3500.0, "authority_host": HOST,
             "start_id": f"start-{i:02d}", "lane": f"lane-{i}", "route": "topas" if i % 2 else "ada",
             "components": COMPONENTS} for i in range(8)]
    O.AggregateAdmission(tmp_path / "adm.json", cap_s=3500.0, authority_host=HOST)
    out = race(tmp_path, jobs)
    ok = [o for o in out if o["ok"]]
    snap = O.AggregateAdmission(tmp_path / "adm.json", cap_s=3500.0, authority_host=HOST).snapshot()
    _record("admission-concurrent-lanes", {"results": out, "snapshot": snap})
    assert len(ok) == 3, out
    assert {o["reason"] for o in out if not o["ok"]} == {"insufficient_headroom"}
    assert snap["reserved_total_s"] == 3000.0 and snap["headroom_s"] == 500.0


def test_one_reservation_per_start_and_charges_counted_once(tmp_path):
    adm = O.AggregateAdmission(tmp_path / "adm.json", cap_s=5000.0, authority_host=HOST)
    adm.reserve("s1", lane="ada-0", route="ada", generation=1, components=COMPONENTS)
    for lane, route in (("ada-1", "ada"), ("topas-0", "topas")):
        with pytest.raises(CheckpointStop) as dup:
            adm.reserve("s1", lane=lane, route=route, generation=2, components=COMPONENTS)
        assert dup.value.reason == "double_reservation"
    with pytest.raises(CheckpointStop) as inc:
        adm.reserve("s2", lane="ada-0", route="ada", generation=1,
                    components={k: v for k, v in COMPONENTS.items() if k != "eviction"})
    assert inc.value.reason == "incomplete_liability"
    adm.transfer("s1", lane="topas-0", route="topas", generation=2)  # route switch keeps ONE reservation
    with pytest.raises(CheckpointStop) as stale:
        adm.settle("s1", generation=1, actual_s=400.0)  # the evicted generation cannot settle
    assert stale.value.reason == "fenced_out"
    first = adm.settle("s1", generation=2, actual_s=400.0)
    again = adm.settle("s1", generation=2, actual_s=400.0)
    assert again["repeat"] is True and first["actual_s"] == 400.0
    with pytest.raises(CheckpointStop) as conflict:
        adm.settle("s1", generation=2, actual_s=401.0)
    assert conflict.value.reason == "conflicting_settlement"
    with pytest.raises(CheckpointStop) as after:
        adm.reserve("s1", lane="ada-0", route="ada", generation=3, components=COMPONENTS)
    assert after.value.reason == "already_settled"
    adm.reserve("s3", lane="ada-0", route="ada", generation=1, components=COMPONENTS)
    adm.cancel("s3", generation=1, reason="not_run after campaign STOP")
    snap = adm.snapshot()
    _record("admission-once", snap)
    assert snap["charged_total_s"] == 400.0 and snap["reserved_total_s"] == 0.0
    assert snap["headroom_s"] == 4600.0


def test_overrun_is_charged_in_full_and_flagged(tmp_path):
    adm = O.AggregateAdmission(tmp_path / "adm.json", cap_s=2000.0, authority_host=HOST)
    adm.reserve("s1", lane="ada-0", route="ada", generation=1, components=COMPONENTS)
    out = adm.settle("s1", generation=1, actual_s=1100.0)
    assert out["overrun"] is True and adm.snapshot()["charged_total_s"] == 1100.0
    with pytest.raises(CheckpointStop) as full:
        adm.reserve("s2", lane="ada-0", route="ada", generation=1, components=COMPONENTS)
    assert full.value.reason == "insufficient_headroom"
