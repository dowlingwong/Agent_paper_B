"""§4F timing fixtures to the Science item 1/6 standard (compute/20261219-75 add. 124 item 1). Tier-2 CPU.

Extends ``test_b4f_timing_fixtures`` (add. 123) with the same matched start (``digits_mlp``, order 0,
arm order K, P, L, X; identical inputs, seeds, scripted replies, worker outcomes and arm order):

* asymmetric delays: x3 on one arm only (each arm), and x3 on one component only (proposer, worker,
  sidecar), all other factors at baseline;
* deadline boundaries: the search-run limit (a 1 s stand-in for 600 s), the unit deadline U_max
  (3,599.9 vs 3,600.0 virtual card-seconds) and the telemetry gap (29.9 vs 30.1 s);
* exhausted retries: an HTTP 503 left after the harness's bounded retries, and a retry refused by the
  send reservation, on each arm;
* a proposer call that never returns (the pinned client has no request timeout) ended by the unit
  deadline inside the arm, through the stop hook's release;
* the occupancy events of the inactive monitor (benign arrival, uncertain ownership, owned leak) through
  the owned-resource diagnostic and the interval rule, and the absence of any wire into a decision;
* the joint token/time bound of the send reservation, with short outputs and failed sends.

Fixture-scale magnitudes; the comparison fields are those of add. 123 plus keeps and the opportunity
(budget-index) sequence. ``B4F_TIMING_FIXTURE_OUT`` collects every scenario as JSON.
"""
from __future__ import annotations

import ast
import json
import time
from pathlib import Path

import pytest

from r1.c3 import a4_campaign_runner as R4
from r1.c3 import b4f_occupancy as O
from r1.c3 import b4f_proposals as P
from r1.tests import test_b4f_occupancy as OT
from r1.tests import test_b4f_timing_fixtures as T
from r1.tests.test_b4f_timing_fixtures import base  # noqa: F401  (module fixture: the matched baseline)

REPO = Path(__file__).resolve().parents[2]
SLOW = T.BASE_S * 3.0


def _record(name, fp, base_fp):
    return T._record(f"r2_{name}", fp, base_fp)


def _json_out(name, doc):
    if T.OUT:
        Path(T.OUT).mkdir(parents=True, exist_ok=True)
        Path(T.OUT, f"r2_{name}.json").write_text(json.dumps(doc, indent=1, sort_keys=True, default=str))


# ------------------------------------------------------------------ asymmetric delays

@pytest.mark.parametrize("arm", ["K", "P", "L", "X"])
def test_one_arm_slowed_x3_changes_no_decision_in_any_arm(base, tmp_path, arm):  # noqa: F811
    side = {arm: {"delay_s": SLOW}} if arm in ("K", "P") else {}
    fp = T.run_unit(tmp_path, {"manager": {"delay_by_arm": {arm: SLOW}},
                               "worker": {"delay_by_arm": {arm: SLOW}}}, sidecar=side)
    cmp = _record(f"asym_arm_{arm}_x3", fp, base)
    assert fp["unit_status"] == "complete"
    assert T._unchanged(cmp, base["order"]), cmp


@pytest.mark.parametrize("component", ["proposer", "worker", "sidecar"])
def test_one_component_slowed_x3_changes_no_decision(base, tmp_path, component):  # noqa: F811
    plan, side = {}, {}
    if component == "proposer":
        plan = {"manager": {"delay": SLOW}}
    elif component == "worker":
        plan = {"worker": {"delay": SLOW}}
    else:
        side = {"K": {"delay_s": SLOW}, "P": {"delay_s": SLOW}}
    fp = T.run_unit(tmp_path, plan, sidecar=side)
    cmp = _record(f"asym_component_{component}_x3", fp, base)
    assert fp["unit_status"] == "complete"
    assert T._unchanged(cmp, base["order"]), cmp


# ------------------------------------------------------------------ deadline boundaries

@pytest.mark.parametrize("stall_s,over", [(0.5, False), (1.5, True)])
def test_search_run_limit_boundary(base, tmp_path, monkeypatch, stall_s, over):  # noqa: F811
    """A 1 s stand-in for SEARCH_RUN_LIMIT_S = 600 s; run 4 of L stalls below or above it."""
    monkeypatch.setattr(R4, "SEARCH_RUN_LIMIT_S", 1.0)
    fp = T.run_unit(tmp_path, {"worker": {"arm": "L", "index": 4, "kind": "stall", "stall_s": stall_s}})
    cmp = _record(f"run_limit_boundary_{'over' if over else 'under'}", fp, base)
    a = fp["arms"]["L"]
    if over:
        assert a["status"] == "STOP" and a["stop_class"] == "limit_hit" and a["retry_allowed"] is False
        assert T._unchanged(cmp, ["K", "P", "X"]), cmp
    else:
        assert fp["unit_status"] == "complete"
        assert T._unchanged(cmp, base["order"]), cmp


@pytest.mark.parametrize("per_arm,fires", [(899.975, False), (900.0, True)])
def test_unit_deadline_boundary_at_the_audit(base, tmp_path, per_arm, fires):  # noqa: F811
    """Virtual held card-seconds: 4 arms x per_arm = 3,599.9 or 3,600.0 at the heartbeat before the audit
    (the trigger is ``card_seconds >= 3,600``, b4f_guards watchdog)."""
    def probe(runner, root, attempt_id, order):
        now = time.monotonic()
        started = float((runner.budget.state.get("active") or {}).get("started_at", now))
        virtual = T._completed(root, attempt_id, order) * per_arm
        return {"now": now, "observed_card_seconds": max(now - started, virtual), "last_telemetry_at": now}
    fp = T.run_unit(tmp_path, {}, probe=probe)
    cmp = _record(f"umax_boundary_{'at' if fires else 'below'}", fp, base)
    assert fp["completed_arms"] == base["order"]
    if fires:
        assert fp["budget_stop_reason"] == "budget_stop_held_card_seconds_deadline"
        assert T._no_audit(fp)  # four complete searches, no scored endpoint
        assert T._unchanged(cmp, base["order"], search_only=True), cmp
    else:
        assert fp["unit_status"] == "complete"
        assert T._unchanged(cmp, base["order"]), cmp


@pytest.mark.parametrize("gap_s,uncertain", [(29.9, False), (30.1, True)])
def test_telemetry_gap_boundary(base, tmp_path, gap_s, uncertain):  # noqa: F811
    def probe(runner, root, attempt_id, order):
        now = time.monotonic() + 100.0
        started = float((runner.budget.state.get("active") or {}).get("started_at", now))
        last = now - gap_s if T._completed(root, attempt_id, order) == 2 else now
        return {"now": now, "observed_card_seconds": max(0.0, last - started), "last_telemetry_at": last}
    fp = T.run_unit(tmp_path, {}, probe=probe)
    cmp = _record(f"gap_boundary_{gap_s}", fp, base)
    assert fp["unit_status"] == "complete"
    assert bool(fp["budget_uncertain_card_s"]) is uncertain
    assert T._unchanged(cmp, base["order"]), cmp


# ------------------------------------------------------------------ exhausted retries

@pytest.mark.parametrize("arm", ["K", "P", "L", "X"])
def test_exhausted_5xx_retries_end_only_that_arm_as_infrastructure(base, tmp_path, arm):  # noqa: F811
    fp = T.run_unit(tmp_path, {"manager": {"arm": arm, "call": 5, "kind": "http_5xx_exhausted"}})
    cmp = _record(f"http5xx_exhausted_{arm}", fp, base)
    a = fp["arms"][arm]
    assert a["status"] == "INFRASTRUCTURE_STOP" and a["stop_class"] == "service_lost" and a["retry_allowed"] is True
    assert fp["unit_status"] == "interrupted" and arm not in fp["completed_arms"]
    assert T._unchanged(cmp, [o for o in base["order"] if o != arm]), cmp


@pytest.mark.parametrize("arm", ["K", "P", "L", "X"])
def test_refused_retry_ends_only_that_arm_as_transport_loss(base, tmp_path, arm):  # noqa: F811
    fp = T.run_unit(tmp_path, {"manager": {"arm": arm, "call": 5, "kind": "refused_retry"}})
    cmp = _record(f"refused_retry_{arm}", fp, base)
    a = fp["arms"][arm]
    assert a["status"] == "INFRASTRUCTURE_STOP" and a["stop_class"] == "transport_loss" and a["retry_allowed"] is True
    assert fp["unit_status"] == "interrupted" and arm not in fp["completed_arms"]
    assert T._unchanged(cmp, [o for o in base["order"] if o != arm]), cmp


# ------------------------------------------------------------------ liveness: the independent dead-man

def test_missed_heartbeat_releases_the_unit_through_the_deadman(base, tmp_path):  # noqa: F811
    """No heartbeat loop during the arms (a stalled heartbeat thread) and a P arm of > 5 s:
    the independent dead-man (detection 5 s, b4f_guards DETECTION_LATENCY_S) releases the unit."""
    fp = T.run_unit(tmp_path, {"manager": {"delay_by_arm": {"P": 0.35}}}, monitor_interval_s=None)
    cmp = _record("deadman_missed_heartbeat_P", fp, base)
    assert fp["budget_stop_reason"] == "budget_stop_independent_deadman_release"
    assert fp["release_called"] is True
    assert not fp["arms"]["L"]["ran"] and not fp["arms"]["X"]["ran"]
    assert T._no_audit(fp)
    assert T._unchanged(cmp, ["K"], search_only=True), cmp


# ------------------------------------------------------------------ a call that never returns

def test_hanging_proposer_call_is_ended_by_the_unit_deadline_inside_the_arm(base, tmp_path):  # noqa: F811
    """P call 5 hangs (no client request timeout). While it hangs the watchdog loop sees the unit
    deadline; the stop hook releases the unit (services stopped), the call loses its connection."""
    def probe(runner, root, attempt_id, order):
        now = time.monotonic()
        started = float((runner.budget.state.get("active") or {}).get("started_at", now))
        observed = 3600.0 if T.HANGING.is_set() else max(0.0, now - started)
        return {"now": now, "observed_card_seconds": observed, "last_telemetry_at": now}
    fp = T.run_unit(tmp_path, {"manager": {"arm": "P", "call": 5, "kind": "hang_until_release"}},
                    probe=probe, monitor_interval_s=0.05)
    cmp = _record("hang_P5_ended_by_umax", fp, base)
    p = fp["arms"]["P"]
    assert fp["budget_stop_reason"] == "budget_stop_held_card_seconds_deadline"
    assert p["status"] == "INFRASTRUCTURE_STOP" and p["stop_class"] == "service_lost"
    assert not fp["arms"]["L"]["ran"] and not fp["arms"]["X"]["ran"]
    assert fp["completed_arms"] == ["K"]
    assert T._no_audit(fp)
    assert T._unchanged(cmp, ["K"], search_only=True), cmp


# ------------------------------------------------------------------ occupancy events (inactive monitor)

def _diag(apps, card, proc):
    return O.diagnostic(OT.U6, apps, card, OT.OWNED, idle_memory_mib=5, proc=proc, sample_uptime_s=OT.UP)


def test_occupancy_events_dispositions(tmp_path):
    """benign arrival = a verified foreign process; uncertain ownership = our uid outside our roots;
    owned leak = our own process left after release. Diagnostic and interval rule, as coded today."""
    proc = tmp_path / "proc"
    OT.mkproc(proc, 100, uid=OT.ME, cgroup=OT.LANE + "/b4f-job-9f8365e0814c8467", start=555)
    OT.mkproc(proc, 200, uid=OT.OTHER, cgroup=OT.FOREIGN_CG)
    OT.mkproc(proc, 300, uid=OT.ME, cgroup="/user.slice/user-1008.slice/session-575596.scope")
    cases = {
        "benign_arrival": ([(OT.U6, 200, 900)], {"used_mib": 905, "utilization": 40}, (1, 1, 0)),
        "uncertain_ownership": ([(OT.U6, 300, 900)], {"used_mib": 905, "utilization": 40}, (1, 0, 1)),
        "owned_leak_after_release": ([(OT.U6, 100, 300)], {"used_mib": 305, "utilization": 0}, (1, 0, 0)),
    }
    out = {}
    for name, (apps, card, counts) in cases.items():
        d = _diag(apps, card, proc)
        r = OT.rule(OT.log(OT.at(30, counts)), (20.0, 40.0))
        out[name] = {"diagnostic": {k: d[k] for k in ("processes", "ownership_reconciled",
                                                      "own_resources_released", "foreign_present")},
                     "rule": {k: r[k] for k in ("timing_valid", "occupancy_invalidates", "stop_useful_work",
                                                "retain_incident", "automatic_replacement",
                                                "signal_or_wait_on_foreign", "reasons")}}
    _json_out("occupancy_events", out)
    b, u, leak = out["benign_arrival"], out["uncertain_ownership"], out["owned_leak_after_release"]
    # exclusive-mode rule (rev 3): any foreign or unresolved occupancy invalidates the whole interval
    assert b["diagnostic"]["foreign_present"] and b["diagnostic"]["ownership_reconciled"]
    assert not b["rule"]["timing_valid"] and b["rule"]["stop_useful_work"]
    assert not u["diagnostic"]["ownership_reconciled"] and not u["diagnostic"]["own_resources_released"]
    assert not u["rule"]["timing_valid"]
    # an owned leak blocks release certification but is not occupancy contamination of the interval
    assert not leak["diagnostic"]["own_resources_released"] and leak["diagnostic"]["ownership_reconciled"]
    assert leak["rule"]["timing_valid"]
    for case in out.values():
        assert case["rule"]["signal_or_wait_on_foreign"] is False and case["rule"]["automatic_replacement"] is False


def _imports(path: Path) -> set:
    tree = ast.parse(path.read_text())
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            names |= {f"{node.module}.{a.name}" if node.module else a.name for a in node.names}
            names.add(node.module or "")
    return names


def test_no_occupancy_wire_into_any_arm_decision():
    """The monitor is inactive: nothing on the unit path imports it, so no occupancy event can change an
    arm's opportunities, keeps, ending or score today. A shared-mode rule (Science item 5) does not exist."""
    files = ["r1/c3/b4f_runner.py", "r1/c3/b4f_executor.py", "r1/c3/a4_campaign_runner.py",
             "r1/c3/b4f_guards.py", "tools/b4f_job_wrapper.py", "r1/c3/b4f_lane_launch.py"]
    hits = {f: sorted(n for n in _imports(REPO / f) if "occupancy" in n) for f in files}
    _json_out("occupancy_wire", hits)
    assert not any(hits.values()), hits


# ------------------------------------------------------------------ the joint token/time bound

def _drive(calls, *, sleep_s=0.0):
    """calls: list of ("answer", x, y) | ("fail",) | ("retry_then_answer", x, y). Returns the snapshot
    after each call plus the final one; ``sleep_s`` waits between steps (wall time is never an input)."""
    res, trace = P.SendReservation(), []
    for c in calls:
        time.sleep(sleep_s)
        try:
            res.reserve()
            if c[0] == "fail":
                res.abandoned()
            elif c[0] == "retry_then_answer":
                res.reserve()  # the transport retry of the same call
                res.answered(c[1], c[2])
            else:
                res.answered(c[1], c[2])
            trace.append(("ok", res.snapshot()))
        except P.RefusedRetry as exc:
            res.abandoned()
            trace.append(("refused_retry", exc.snapshot))
        except R4.BudgetStop as exc:
            trace.append(("budget_stop", exc.operation))
    return trace, res.snapshot()


def test_send_reservation_has_no_clock_input():
    tree = ast.parse((REPO / "r1/c3/b4f_proposals.py").read_text())
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
            {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    assert not names & {"time", "monotonic", "perf_counter", "datetime", "sleep"}


def test_joint_token_time_bound_with_short_outputs_and_failed_sends():
    worst = P.send_cost_ns(P.CONTEXT - P.LIMIT, P.LIMIT)
    assert worst == P.WORST_SEND_NS == 73_052_038_080
    assert P.ARM_BUDGET_NS == 80 * worst == 5_844_163_046_400
    # Science stress: four serial arms at x1.5 of the modelled envelope = 35,064.98 s (> 30,579 s useful)
    assert round(4 * P.ARM_BUDGET_NS * 1.5 / 1e9, 2) == 35064.98
    full = [("answer", P.CONTEXT - P.LIMIT, P.LIMIT)] * 80
    short = [("answer", 8000, 200)] * 80
    seq = {
        "all_worst_case": full,
        "worst_case_then_retry": full[:10] + [("retry_then_answer", 8000, 200)] + full[11:],
        "short_outputs_then_retry": short[:10] + [("retry_then_answer", 8000, 200)] + short[11:],
        "failed_send_then_retry": [("fail",)] + short[1:10] + [("retry_then_answer", 8000, 200)] + short[11:],
        "length_stop_counts_as_answered": [("answer", 8000, P.LIMIT)] * 80,
        "eighty_first_call": short + [("answer", 8000, 200)],
    }
    out = {}
    for name, calls in seq.items():
        fast = _drive(calls)
        slow = _drive(calls[:3], sleep_s=0.01)  # the same prefix with wall time between the steps
        assert slow[0] == fast[0][:3], name  # identical outcomes at different speeds
        trace, snap = fast
        out[name] = {"outcomes": [t[0] for t in trace].count("ok"),
                     "refused_retries": [t[0] for t in trace].count("refused_retry"),
                     "budget_stops": [t[0] for t in trace].count("budget_stop"),
                     "final": snap, "modelled_s": round(snap["spent_ns"] / 1e9, 3)}
        assert snap["within_budget"] is True and snap["spent_ns"] <= P.ARM_BUDGET_NS
    _json_out("joint_token_time_bound", out)
    # A retry needs slack: refused after worst-case calls, admitted after short ones.
    assert out["worst_case_then_retry"]["refused_retries"] == 1
    assert out["short_outputs_then_retry"]["refused_retries"] == 0
    # A failed send keeps its worst-case charge; the later retry still fits after short outputs.
    assert out["failed_send_then_retry"]["refused_retries"] == 0
    assert out["failed_send_then_retry"]["final"]["sends"] == 81
    # The 81st call is a scientific budget stop, never a send.
    assert out["eighty_first_call"]["budget_stops"] == 1
