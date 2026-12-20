"""Local -83 add. 7: Q2/I3 versioned, digest-bound state()/restore(state) (``r1.c3.b4f_state``) and
the add. 7 item 4 cases (across-arm restores, reconstructed state, variable histories, near-ceiling).

CPU only; development evidence (tier 1/2).  Split runs are fresh processes (``local_83_driver``)
on the I1 harness candidate; the codec negative tests compose the production §4F arm objects
in-process (``local_83_driver.compose`` -> ``b4f_executor._make_factory``).  CPU agreement does
not show GPU equivalence.
"""
from __future__ import annotations

import copy
import json
import os
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import b4f_checkpoint as CK
from r1.c3 import b4f_state as T
from r1.tests.test_local_83_checkpoint import ARMS, assert_matched, drive, full_run, split_run

RESULTS = Path(os.environ["LOCAL83_RESULTS"]) if os.environ.get("LOCAL83_RESULTS") else None


def _record(name: str, data) -> None:
    if RESULTS is not None:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / f"{name}.json").write_text(json.dumps(data, indent=1, sort_keys=True, default=str))


@pytest.fixture(scope="module")
def fulls(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("full-state")
    return {arm: full_run(tmp, arm) for arm in ARMS}


# ----------------------------------------------------------------------------- fresh-process

@pytest.mark.parametrize("arm", ARMS)
def test_bundle_restore_reconciles_and_matches(tmp_path, fulls, arm):
    """Every resume goes through the codecs and reconciles every counter before any work."""
    split = split_run(tmp_path, arm, [6, 13])
    rec = assert_matched(fulls[arm], split, f"state-bundle-{arm}")
    resumed = [s for s in split["segments"] if s["mode"] == "resume"]
    assert len(resumed) == 2
    for seg in resumed:
        checks = seg["reconciled"]["checks"]
        assert checks and all(c["ok"] for c in checks.values()), checks
        assert {c["kind"] for c in checks.values()} >= {"durable", "pair"}
    _record(f"state-reconcile-{arm}", {"pauses": rec["pauses"],
                                       "reconciled": [s["reconciled"] for s in resumed]})


@pytest.mark.parametrize("kind", T.REQUIRED)
def test_missing_required_kind_refuses_before_any_decision(tmp_path, kind):
    ckpt = tmp_path / "ckpt"
    seg0 = drive(tmp_path, "seg0", {"mode": "segment", "arm": "K", "root": str(tmp_path / "s0"),
                                     "ckpt_root": str(ckpt), "pause_at": [5], "drop_kinds": [kind]})
    assert seg0["status"] == "paused"
    seg1 = drive(tmp_path, "seg1", {"mode": "resume", "arm": "K", "root": str(tmp_path / "s1"),
                                     "ckpt_root": str(ckpt), "pause_at": []})
    assert seg1["status"] == "refused" and seg1["reason"] == "state_missing", seg1
    assert "outcome" not in seg1  # refused before another decision ran


@pytest.mark.parametrize("src,dst", [("K", "P"), ("P", "K"), ("L", "X"), ("X", "L")])
def test_across_arm_resume_refuses(tmp_path, src, dst):
    ckpt = tmp_path / "ckpt"
    seg0 = drive(tmp_path, "seg0", {"mode": "segment", "arm": src, "root": str(tmp_path / "s0"),
                                     "ckpt_root": str(ckpt), "pause_at": [5]})
    assert seg0["status"] == "paused"
    seg1 = drive(tmp_path, "seg1", {"mode": "resume", "arm": dst, "root": str(tmp_path / "s1"),
                                     "ckpt_root": str(ckpt), "pause_at": []})
    assert seg1["status"] == "refused" and seg1["reason"] == "stale_identity", seg1


@pytest.mark.parametrize("arm", ARMS)
def test_variable_histories(tmp_path, fulls, arm):
    """Pauses at varied history lengths: every boundary for K, every third for the others."""
    last = len(fulls[arm]["outcome"]["decisions"])
    boundaries = list(range(2, last + 1)) if arm == "K" else list(range(2, last + 1, 3))
    out = {}
    for b in boundaries:
        (tmp_path / f"b{b}").mkdir()
        split = split_run(tmp_path / f"b{b}", arm, [b])
        rec = assert_matched(fulls[arm], split, f"history-{arm}-{b}")
        out[b] = rec["first_divergence"]
    _record(f"variable-histories-{arm}", {"boundaries": boundaries, "first_divergence": out})
    assert all(v is None for v in out.values())


def test_resume_without_observer_events_refuses(tmp_path):
    """A pre-I1 checkpoint (no harness boundary digests) cannot be resumed."""
    ckpt = tmp_path / "ckpt"
    seg0 = drive(tmp_path, "seg0", {"mode": "segment", "arm": "K", "root": str(tmp_path / "s0"),
                                     "ckpt_root": str(ckpt), "pause_at": [5]})
    assert seg0["status"] == "paused"
    doc = CK.load_checkpoint(ckpt)
    with pytest.raises(CK.CheckpointStop) as exc:
        CK.verify_paused_files({"state": {"loop": {}}}, CK.blob_bytes(doc, "ledger"), CK.blob_bytes(doc, "events"))
    assert exc.value.reason == "checkpoint_incomplete"
    events = CK.blob_bytes(doc, "events")
    with pytest.raises(CK.CheckpointStop):  # events past the boundary (a decision ran after the pause)
        CK.verify_paused_files(doc, CK.blob_bytes(doc, "ledger"), events + events.splitlines(keepends=True)[-2])
    with pytest.raises(CK.CheckpointStop):  # ledger not the boundary ledger
        CK.verify_paused_files(doc, CK.blob_bytes(doc, "ledger")[:-10], events)


# ----------------------------------------------------------------------------- in-process codecs

@pytest.fixture(scope="module")
def stacks(tmp_path_factory):
    from r1.tests import local_83_driver as D
    out = {}
    for arm in ARMS:
        root = tmp_path_factory.mktemp(f"compose-{arm}")
        cdir = root / "unit" / "search" / arm / "campaign"
        comp = D.compose({"arm": arm}, cdir, root / "unit", guard_prior=None)
        kwargs, _ = comp["factory"](comp["spec"], comp["seed"], cdir, comp["recorder"])
        out[arm] = (D, comp, kwargs)
    return out


def _fresh(stacks, arm, tmp_path):
    D = stacks[arm][0]
    cdir = tmp_path / f"fresh-{arm}" / "unit" / "search" / arm / "campaign"
    comp = D.compose({"arm": arm}, cdir, tmp_path / f"fresh-{arm}" / "unit", guard_prior=None)
    kwargs, _ = comp["factory"](comp["spec"], comp["seed"], cdir, comp["recorder"])
    return comp, kwargs


@pytest.mark.parametrize("arm", ARMS)
def test_every_kind_round_trips_exactly(stacks, arm, tmp_path):
    D, comp, kwargs = stacks[arm]
    comp["limits"].counts["runs"] = 7
    comp["limits"].counts["manager_calls"] = 8
    comp["runtime_state"]["limited_worker"].invocations = [{"kind": "search", "budget_index": i} for i in range(1, 8)]
    comp["guard"].runs, comp["guard"].requests = 7, 3
    loop = {"next_index": 9}
    b = D.export_bundle(comp, kwargs, loop)
    states = T.open_bundle(b)
    comp2, kwargs2 = _fresh(stacks, arm, tmp_path)
    D2 = stacks[arm][0]
    T.restore_arm_controller(D2._arm_obj(kwargs2), states["arm_controller"])
    T.restore_snapshot_recorder(comp2["recorder"], states["snapshot_recorder"])
    T.restore_campaign_limits(comp2["limits"], states["campaign_limits"])
    T.restore_limited_worker(comp2["runtime_state"]["limited_worker"], states["limited_worker"])
    T.restore_budget_guard(comp2["guard"], states["budget_guard"])
    again = D2.export_bundle(comp2, kwargs2, loop)
    for k in ("arm_controller", "snapshot_recorder", "campaign_limits", "limited_worker", "random_positions"):
        assert again["states"][k]["sha256"] == b["states"][k]["sha256"], k
    g1, g2 = b["states"]["budget_guard"]["payload"], again["states"]["budget_guard"]["payload"]
    assert {k: v for k, v in g1.items() if k != "elapsed_hours"} == {k: v for k, v in g2.items() if k != "elapsed_hours"}
    assert g2["elapsed_hours"] >= g1["elapsed_hours"]  # carried, never reset


@pytest.mark.parametrize("src", ARMS)
def test_across_arm_codec_restore_refuses(stacks, src, tmp_path):
    D, comp, kwargs = stacks[src]
    states = T.open_bundle(D.export_bundle(comp, kwargs, {"next_index": 3}))
    out = {}
    for dst in ARMS:
        if dst == src:
            continue
        comp2, kwargs2 = _fresh(stacks, dst, tmp_path / dst)
        refused = []
        for kind, target in (("campaign_limits", comp2["limits"]),
                             ("snapshot_recorder", comp2["recorder"]),
                             ("arm_controller", D._arm_obj(kwargs2))):
            restore = getattr(T, f"restore_{kind}")
            try:
                restore(target, states[kind])
            except CK.CheckpointStop as exc:
                refused.append((kind, exc.reason))
        out[dst] = refused
        assert {k for k, _ in refused} >= {"campaign_limits", "snapshot_recorder"}, (src, dst, refused)
    _record(f"across-arm-codec-{src}", out)


def test_tamper_version_digest_and_bundle(stacks):
    D, comp, kwargs = stacks["K"]
    b = D.export_bundle(comp, kwargs, {"next_index": 3})
    bad = copy.deepcopy(b)
    bad["states"]["campaign_limits"]["payload"]["counts"]["runs"] = 3
    with pytest.raises(CK.CheckpointStop) as e1:
        T.open_bundle(bad)
    assert e1.value.reason in ("state_corrupt",)
    bad = copy.deepcopy(b)
    bad["versions"]["budget_guard"] = "b4f_state.budget_guard/v0"
    with pytest.raises(CK.CheckpointStop) as e2:
        T.open_bundle(bad)
    assert e2.value.reason == "state_version"
    bad = copy.deepcopy(b)
    bad["states"]["limited_worker"] = None
    with pytest.raises(CK.CheckpointStop) as e3:
        T.open_bundle(bad)
    assert e3.value.reason in ("state_corrupt", "state_missing")
    st = copy.deepcopy(b["states"]["budget_guard"])
    st["version"] = "b4f_state.budget_guard/v2"
    with pytest.raises(CK.CheckpointStop) as e4:
        T.restore_budget_guard(comp["guard"], st)
    assert e4.value.reason == "state_version"


def test_limits_invariants_refuse(stacks, tmp_path):
    from r1.c3 import b4f_guards as G
    D, comp, kwargs = stacks["L"]
    good = T.export_campaign_limits(comp["limits"])
    over = T._envelope("campaign_limits", {**good["payload"], "counts": {**good["payload"]["counts"],
                                                                          "runs": G.CAMPAIGN_CAPS["runs"] + 1}})
    comp2, _ = _fresh(stacks, "L", tmp_path)
    with pytest.raises(CK.CheckpointStop):
        T.restore_campaign_limits(comp2["limits"], over)
    # the fresh process already charged more than the export
    comp2["limits"].counts["runs"] = good["payload"]["counts"]["runs"] + 1
    with pytest.raises(CK.CheckpointStop):
        T.restore_campaign_limits(comp2["limits"], good)


def test_guard_deadline_is_carried_never_renewed():
    from r1.c3 import a4_campaign_runner as R4
    limits = {"charged_runs_first": 20, "manager_requests_first": 80, "pair_hours_first": 8.0,
              "manager_request_timeout_s": R4.MANAGER_REQUEST_TIMEOUT_S}
    now = time.monotonic()
    g = R4.BudgetGuard(dict(limits), 1, None, deadline_monotonic=now + 1000.0)
    g.runs, g.requests = 4, 9
    st = T.export_budget_guard(g, now=now)
    later = now + 50.0
    renewed = R4.BudgetGuard(dict(limits), 1, None, deadline_monotonic=later + 1000.0)
    with pytest.raises(CK.CheckpointStop) as exc:
        T.restore_budget_guard(renewed, st, now=later, waited_s=50.0)
    assert exc.value.reason == "deadline_renewed"
    carried = R4.BudgetGuard(dict(limits), 1, None, deadline_monotonic=later + 950.0)
    T.restore_budget_guard(carried, st, now=later, waited_s=50.0)
    assert (carried.runs, carried.requests) == (4, 9)
    assert carried.prior_hours >= 50.0 / 3600.0  # waiting is charged to the hours
    no_deadline = R4.BudgetGuard(dict(limits), 1, None)
    with pytest.raises(CK.CheckpointStop):
        T.restore_budget_guard(no_deadline, st, now=later, waited_s=50.0)
    other = R4.BudgetGuard({**limits, "charged_runs_first": 19}, 1, None, deadline_monotonic=later + 900.0)
    with pytest.raises(CK.CheckpointStop):
        T.restore_budget_guard(other, st, now=later, waited_s=50.0)


def _reservation_mgr():
    from r1.c3 import b4f_proposals as P
    return SimpleNamespace(proposal_calls=[], failed_call_attempts=[], option_b_responses=[],
                           _option_b_chats=[], send_reservation=P.SendReservation())


def _answer(res, mgr, x=900, y=40):
    res.reserve()
    res.answered(x, y)
    mgr.proposal_calls.append({"index": len(mgr.proposal_calls), "budget_index": len(mgr.proposal_calls) + 1,
                               "invalid_proposal": False})


def test_option_b_near_ceiling_restore_behaves_like_uninterrupted():
    """Near the CALLS ceiling: a restored reservation admits and refuses exactly like the original."""
    from r1.c3 import a4_campaign_runner as R4
    from r1.c3 import b4f_proposals as P
    a = _reservation_mgr()
    for _ in range(P.CALLS - 1):
        _answer(a.send_reservation, a)
    st = T.export_option_b(a)
    b = _reservation_mgr()
    T.restore_option_b(b, st)
    assert {f: getattr(b.send_reservation, f) for f in T.RESERVATION_FIELDS} == \
        {f: getattr(a.send_reservation, f) for f in T.RESERVATION_FIELDS}
    for mgr in (a, b):  # the last call fits in both
        _answer(mgr.send_reservation, mgr)
    for mgr in (a, b):  # and the next is the same scientific STOP in both
        with pytest.raises(R4.BudgetStop):
            mgr.send_reservation.reserve()
    assert T.export_option_b(a)["payload"] == T.export_option_b(b)["payload"]


def test_option_b_refusals():
    from r1.c3 import b4f_proposals as P
    a = _reservation_mgr()
    _answer(a.send_reservation, a)
    a.send_reservation.reserve()  # a send in flight: not a boundary
    with pytest.raises(CK.CheckpointStop) as exc:
        T.export_option_b(a)
    assert exc.value.reason == "not_at_decision_boundary"
    a = _reservation_mgr()
    _answer(a.send_reservation, a)
    st = T.export_option_b(a)
    lost = T._envelope("option_b", {**st["payload"], "proposal_calls": []})  # a call record lost
    with pytest.raises(CK.CheckpointStop):
        T.restore_option_b(_reservation_mgr(), lost)
    used = _reservation_mgr()
    _answer(used.send_reservation, used)
    with pytest.raises(CK.CheckpointStop):
        T.restore_option_b(used, st)  # the target already made a call
    over = T._envelope("option_b", {**st["payload"], "reservation": {**st["payload"]["reservation"],
                                                                    "spent_ns": P.ARM_BUDGET_NS + 1}})
    with pytest.raises(CK.CheckpointStop):
        T.restore_option_b(_reservation_mgr(), over)


def test_guard_and_limits_near_ceiling_restore_behaves_like_uninterrupted(stacks, tmp_path):
    from r1.c3 import a4_campaign_runner as R4
    from r1.c3 import b4f_guards as G
    D, comp, kwargs = stacks["X"]
    comp2, _ = _fresh(stacks, "X", tmp_path / "a")
    comp3, _ = _fresh(stacks, "X", tmp_path / "b")
    cap = G.CAMPAIGN_CAPS["runs"]
    comp2["limits"].counts["runs"] = cap - 1
    comp2["guard"].runs = cap - 1
    T.restore_campaign_limits(comp3["limits"], T.export_campaign_limits(comp2["limits"]))
    T.restore_budget_guard(comp3["guard"], T.export_budget_guard(comp2["guard"]))
    for c in (comp2, comp3):
        c["limits"].worker_run()  # the last run fits in both
    for c in (comp2, comp3):
        with pytest.raises(G.B4FBudgetStop):
            c["limits"].worker_run()
    assert comp2["limits"].counts == comp3["limits"].counts
    comp2["guard"].runs = comp2["guard"].max_runs
    T2 = T.export_budget_guard(comp2["guard"])
    T.restore_budget_guard(comp3["guard"], T2)
    for c in (comp2, comp3):
        with pytest.raises(R4.BudgetStop):
            c["guard"].check("worker_run")


def test_reconcile_catches_silent_counter_drift():
    inv = [{"kind": "search", "budget_index": i} for i in (1, 2, 3)] + [{"kind": "verify", "budget_index": None}] * 2
    states = {
        "campaign_limits": {"payload": {"counts": {"runs": 5, "manager_calls": 3, "forecasts": 0}}},
        "limited_worker": {"payload": {"invocations": inv}},
        "budget_guard": {"payload": {"limits": {"enabled": True}, "runs": 5, "requests": 0}},
    }
    events = [{"event_type": "worker_started", "trial_id": f"c-trial-{i:03d}"} for i in (1, 2, 3)] + \
             [{"event_type": "proposal_created", "trial_id": f"c-trial-{i:03d}"} for i in (1, 2, 3)]
    ledger = [{"budget_index": 1}, {"budget_index": 2},
              {"budget_index": 3, "extra": {"control": {"verify": {"candidate_metrics": [1.0],
                                                                    "incumbent_metrics": [1.0]}}}}]
    ok = T.reconcile(states, ledger_rows=ledger, events=events, boundary_budget={"worker_runs": 5})
    assert all(c["ok"] for c in ok["checks"].values())
    drifts = {
        "invocation lost": (lambda s: s["limited_worker"]["payload"].__setitem__("invocations", inv[:-1])),
        "limits reset": (lambda s: s["campaign_limits"]["payload"]["counts"].__setitem__("runs", 0)),
        "guard reset": (lambda s: s["budget_guard"]["payload"].__setitem__("runs", 2)),
        "manager calls": (lambda s: s["campaign_limits"]["payload"]["counts"].__setitem__("manager_calls", 2)),
    }
    for name, mutate in drifts.items():
        s = copy.deepcopy(states)
        mutate(s)
        with pytest.raises(CK.CheckpointStop) as exc:
            T.reconcile(s, ledger_rows=ledger, events=events, boundary_budget={"worker_runs": 5})
        assert exc.value.reason == "reconcile_failed", name
    with pytest.raises(CK.CheckpointStop):  # the harness budget disagrees with the meters
        T.reconcile(states, ledger_rows=ledger, events=events, boundary_budget={"worker_runs": 4})
    with pytest.raises(CK.CheckpointStop):  # a worker_started with no metered invocation
        T.reconcile(states, ledger_rows=ledger,
                    events=events + [{"event_type": "worker_started", "trial_id": "c-trial-004"}],
                    boundary_budget={"worker_runs": 5})
    with pytest.raises(CK.CheckpointStop):  # verify runs in the ledger the meter did not see
        T.reconcile(states, ledger_rows=ledger[:2] + [{"budget_index": 3, "extra": {"control": {"verify": {
            "candidate_metrics": [1.0, 1.0], "incumbent_metrics": [1.0, 1.0]}}}}], events=events,
            boundary_budget={"worker_runs": 5})


def test_module_is_inactive_and_reads_no_frame():
    import r1.c3.b4f_state as mod
    text = Path(mod.__file__).read_text()
    for needle in ("_getframe", "f_locals", "currentframe", "settrace"):
        assert needle not in text
    driver = (Path(__file__).parent / "local_83_driver.py").read_text()
    for needle in ("_getframe", "f_locals", "currentframe"):
        assert needle not in driver
    ck = Path(CK.__file__).read_text()
    assert "import autoresearch" not in ck and "from autoresearch" not in ck
