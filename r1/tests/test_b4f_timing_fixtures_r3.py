"""§4F SHARE-1 trace/fixtures r3 (compute/20261219-75 add. 127). Tier-2 CPU; no GPU, no launch, no contact.

Science ruling 20261220-4f-share1-trace-fixtures (REVISE), items 1-3. Tests only; no production file changes.

* Item 2 (accounting): **executable** proposer-call trajectories on the production option-(b) manager
  (``B4FOptionBManager`` -> ``OptionBChat`` -> ``SendReservation``) over the stub transport of
  ``test_b4f_option_b_live``, with the harness graph node replaced by the same bounded-retry call it makes
  (``invoke_with_retry(..., DEFAULT_POLICY)``; back-off sleep skipped). They are set against the
  reservation-only simulation of add. 124 (``_drive``), which keeps sending after a refused retry and so is
  not an executable trajectory. Token totals: hard limits versus pricing assumptions.
* Item 3 (records and boundaries), on the four-arm production fixture path of add. 123/124:
  order-dependent losses on the two ``digits_mlp`` roster rows (arm orders K,P,L,X and P,K,L,X) and the
  roster position exposure at the candidate N; downstream paired omission and missing-primary suppression
  through the frozen ``b4f_analysis``; incident retention and no replacement; a unit stopped before its
  audit has no analysis record (fail closed); a unit deadline inside the audit still yields scored
  endpoints (boundary gap); the worker-failure mechanism (a failed run changes an arm's score only when that
  arm would have kept the run).
* Item 1 (clocks and persistence): the coded deadline constants and the non-durable writes, as facts.

``B4F_TIMING_FIXTURE_OUT`` (as in add. 123/124) receives one JSON per scenario, prefixed ``r3_``.
"""
from __future__ import annotations

import ast
import copy
import json
import sys
import threading
import time
from pathlib import Path

import pytest

from r1.c3 import a4_campaign_runner as R4
from r1.c3 import b4f_analysis as A
from r1.c3 import b4f_containment as CT
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_proposals as P
from r1.c3 import b4f_roster as R
from r1.tests import test_b4f as TB
from r1.tests import test_b4f_timing_fixtures as T
from r1.tests.test_b4f_timing_fixtures import base  # noqa: F401  (module fixture: the matched baseline)

REPO = Path(__file__).resolve().parents[2]
REAL_BUILD_ROSTER = R.build_roster
W = P.WORST_SEND_NS


def _json_out(name, doc):
    if T.OUT:
        Path(T.OUT).mkdir(parents=True, exist_ok=True)
        Path(T.OUT, f"r3_{name}.json").write_text(json.dumps(doc, indent=1, sort_keys=True, default=str))


# ====================================================================== item 2: executable call trajectories

def _option_b_manager(monkeypatch, replies, lose=None):
    """The production option-(b) manager on the stub transport; ``lose`` maps a 1-based call number to the
    number of its sends whose response is lost (connection reset after the send)."""
    LV = pytest.importorskip("r1.tests.test_b4f_option_b_live")
    from autoresearch.llm.transport_retry import DEFAULT_POLICY, invoke_with_retry
    monkeypatch.setitem(sys.modules, "httpx", LV.FakeHttpx)
    lose = dict(lose or {})
    state = {"call": 0}
    sent: list = []

    class LossyChat(LV.Chat):
        def invoke(self, messages, **kwargs):
            left = state.setdefault(("left", state["call"]), lose.get(state["call"], 0))
            if left:
                state[("left", state["call"])] = left - 1
                self.lose_responses = 1
            return super().invoke(messages, **kwargs)

    monkeypatch.setattr(LV.lgm, "_build_chat_model",
                        lambda config, temperature, seed=None, **kw: LossyChat(replies, sent))
    mgr = P.manager_class()(model="llamacpp/proposer.gguf", temperature=0.2, proposal_schema=LV.SCHEMA)

    def run_graph(graph, status, memory_context, node_spec, revision_feedback, seed, call_llm, _kw):
        # what the harness node _generate_proposal does: the same request under the bounded retry
        state["call"] += 1
        response, _attempts = invoke_with_retry(lambda: call_llm.invoke(["prompt"]), DEFAULT_POLICY,
                                                sleep=lambda s: None)
        u = response.usage_metadata or {}
        return LV.lgm._validate_proposal(dict(
            status=status, node_spec=node_spec, raw_proposal=response.content, context_text="",
            proposal_schema=LV.SCHEMA, revision_feedback=revision_feedback,
            llm_meta=dict(prompt_tokens=u.get("input_tokens"), completion_tokens=u.get("output_tokens"))))

    monkeypatch.setattr(mgr, "_get_graph", lambda: None)
    monkeypatch.setattr(mgr, "_invoke_graph", run_graph)
    return mgr, sent, LV


def _executable(monkeypatch, x, y, *, lose=None, calls=80):
    """Drive one arm's proposer calls until the arm would end: an unanswered call ends the arm
    (RefusedRetry -> INFRASTRUCTURE_STOP/transport_loss; exhausted transport retries -> INFRASTRUCTURE_STOP/
    service_lost, b4f_executor; the four-arm fixtures r2_refused_retry_*, r2_http5xx_exhausted_*)."""
    LVmod = pytest.importorskip("r1.tests.test_b4f_option_b_live")
    replies = [LVmod.Msg(LVmod.GOOD, "stop", x=x, y=y) for _ in range(calls)]
    mgr, _sent, LV = _option_b_manager(monkeypatch, replies, lose)
    ended = None
    for i in range(calls):
        try:
            mgr.propose_next_trial(LV._status(i), None, LV.NODE)
        except P.RefusedRetry:
            ended = "RefusedRetry"
            break
        except R4.BudgetStop as exc:
            ended = f"BudgetStop:{exc.operation}"
            break
        except Exception as exc:  # noqa: BLE001 - transport exhausted: the arm ends
            ended = type(exc).__name__
            break
    snap = mgr.send_reservation.snapshot()
    s = P.call_summary(mgr.proposal_calls, mgr.failed_call_attempts, snap)
    keep = ("attempted_calls", "answered_calls", "failed_calls", "sends", "retries", "failed_call_sends",
            "refused_before_send", "refused_retries", "http_error_sends", "dropped_sends", "prompt_tokens",
            "generated_tokens", "length", "invalid", "invalid_proposals")
    return {"ended": ended, "arm_continues": ended is None, **{k: s[k] for k in keep},
            "reservation": {k: snap[k] for k in ("spent_ns", "completed", "sends", "refusals",
                                                 "refused_retries", "within_budget")},
            "modelled_s": round(snap["spent_ns"] / 1e9, 6)}


def _simulation(seq):
    """The add. 124 reservation-only drive (r2 ``_drive``): it records a refused retry and goes on with the
    next call. Executable arms never do; kept only to explain the reported 80 sends."""
    from r1.tests import test_b4f_timing_fixtures_r2 as T2
    trace, snap = T2._drive(seq)
    return {"outcomes_ok": [t[0] for t in trace].count("ok"),
            "refused_retries": [t[0] for t in trace].count("refused_retry"),
            "sends": snap["sends"], "completed": snap["completed"],
            "calls_after_refusal": len(trace) - 1 - next((i for i, t in enumerate(trace)
                                                         if t[0] == "refused_retry"), len(trace) - 1)}


def test_eighty_sends_were_a_reservation_simulation_not_an_executable_trajectory(monkeypatch):
    worst = (P.CONTEXT - P.LIMIT, P.LIMIT)
    full = [("answer", *worst)] * 80
    sim = _simulation(full[:10] + [("retry_then_answer", 8000, 200)] + full[11:])
    # the simulation continued with calls 12..80 after the refusal at call 11
    assert sim == {"outcomes_ok": 79, "refused_retries": 1, "sends": 80, "completed": 80,
                   "calls_after_refusal": 69}
    ex = _executable(monkeypatch, *worst, lose={11: 1})
    _json_out("eighty_sends", {"simulation_add124": sim, "executable": ex})
    assert ex["ended"] == "RefusedRetry" and ex["arm_continues"] is False
    assert (ex["attempted_calls"], ex["answered_calls"], ex["failed_calls"]) == (11, 10, 1)
    assert (ex["sends"], ex["retries"], ex["refused_retries"], ex["dropped_sends"]) == (11, 0, 1, 1)
    assert (ex["prompt_tokens"], ex["generated_tokens"]) == (10 * worst[0], 10 * worst[1])
    assert ex["reservation"]["spent_ns"] == 11 * W and ex["reservation"]["completed"] == 11


def test_executable_trajectories_and_both_denominators(monkeypatch):
    """attempted = answered + failed; an unanswered call ends the arm, so every arm that continues has
    attempted == answered and failed == 0; the two denominators differ by exactly the one failed call of an
    arm that ended on it (never an audit-eligible ending)."""
    out = {
        "all_worst_case": _executable(monkeypatch, P.CONTEXT - P.LIMIT, P.LIMIT),
        "short_outputs_retry_admitted_at_11": _executable(monkeypatch, 8000, 200, lose={11: 1}),
        "short_outputs_call_11_exhausts_3_sends": _executable(monkeypatch, 8000, 200, lose={11: 3}),
        "first_call_retry_refused": _executable(monkeypatch, 8000, 200, lose={1: 1}),
        "worst_case_refused_retry_at_11": _executable(monkeypatch, P.CONTEXT - P.LIMIT, P.LIMIT,
                                                      lose={11: 1}),
    }
    _json_out("executable_trajectories", out)
    a = out["all_worst_case"]
    assert a["arm_continues"] and (a["attempted_calls"], a["answered_calls"], a["sends"]) == (80, 80, 80)
    assert a["reservation"]["spent_ns"] == P.ARM_BUDGET_NS
    b = out["short_outputs_retry_admitted_at_11"]
    assert b["arm_continues"] and (b["attempted_calls"], b["answered_calls"], b["failed_calls"]) == (80, 80, 0)
    assert (b["sends"], b["retries"], b["dropped_sends"]) == (81, 1, 1)
    c = out["short_outputs_call_11_exhausts_3_sends"]
    assert c["ended"] == "TransportError" and (c["attempted_calls"], c["answered_calls"]) == (11, 10)
    assert (c["sends"], c["retries"], c["failed_call_sends"], c["dropped_sends"]) == (13, 2, 3, 3)
    d = out["first_call_retry_refused"]  # a first call has no slack: its retry is always refused
    assert d["ended"] == "RefusedRetry" and (d["attempted_calls"], d["answered_calls"], d["sends"]) == (1, 0, 1)
    for name, r in out.items():
        assert r["attempted_calls"] == r["answered_calls"] + r["failed_calls"], name
        assert r["failed_calls"] == (0 if r["arm_continues"] else 1), name
        assert r["reservation"]["within_budget"] is True and r["reservation"]["spent_ns"] <= P.ARM_BUDGET_NS


def test_token_totals_hard_limits_versus_pricing_assumptions(monkeypatch):
    """Y <= 81,920 (answered) is hard: <= 1,024 per answered call, <= 80 answered calls. X <= 2,539,520 is the
    quote's decomposition of the priced time, not a limit: the reservation bounds modelled time, and
    prompt-heavy answered calls exceed the quoted X inside it."""
    quoted_x, quoted_y = 80 * (P.CONTEXT - P.LIMIT), 80 * P.LIMIT
    assert (quoted_x, quoted_y) == (2_539_520, 81_920)
    science = _executable(monkeypatch, 32_000, 512)          # Science's example: 80 x (32,000 + 512)
    extreme = _executable(monkeypatch, P.CONTEXT - 1, 1)      # the largest prompt with one generated token
    _json_out("token_totals", {"quoted": {"X": quoted_x, "Y": quoted_y},
                               "science_example_32000_512": science, "max_prompt_32767_1": extreme})
    for r, x in ((science, 32_000), (extreme, P.CONTEXT - 1)):
        assert r["arm_continues"] and r["answered_calls"] == 80 and r["prompt_tokens"] == 80 * x
        assert r["prompt_tokens"] > quoted_x and r["generated_tokens"] <= quoted_y
        assert r["reservation"]["within_budget"] and r["reservation"]["spent_ns"] < P.ARM_BUDGET_NS
    assert science["prompt_tokens"] == 2_560_000 and extreme["prompt_tokens"] == 2_621_360
    # an answer beyond the context or the 1,024 cap is refused (ValueError -> arm STOP), never re-charged
    res = P.SendReservation()
    res.reserve()
    with pytest.raises(ValueError):
        res.answered(P.CONTEXT - P.LIMIT + 1, P.LIMIT)
    with pytest.raises(ValueError):
        res.answered(100, P.LIMIT + 1)
    # no client-side prompt-length admission: the reservation and the ingress guard never read the prompt size
    src = (REPO / "r1/c3/b4f_proposals.py").read_text()
    assert "prompt_tokens" not in src.split("def reserve(self):")[1].split("def answered")[0]


# ====================================================================== item 3: four-arm records and boundaries

def _run_row(tmp_path, monkeypatch, order_index, plan, **kw):
    """One matched four-arm start of the ``digits_mlp`` roster row with ``order`` = order_index."""
    roster = REAL_BUILD_ROSTER(n=14)
    row = next(r for r in roster["starts"] if r["task"] == T.TASK and r["order"] == order_index)
    first = dict(roster, starts=[row] + [r for r in roster["starts"] if r is not row])
    monkeypatch.setattr(R, "build_roster", lambda n=14, **k: copy.deepcopy(first))
    try:
        fp = T.run_unit(tmp_path, plan, **kw)
    finally:
        monkeypatch.setattr(R, "build_roster", REAL_BUILD_ROSTER)
    attempt_root = tmp_path / "launch" / row["campaign_id"] / f"{row['campaign_id']}__a01"
    audits = attempt_root / "audits" / f"audits-{row['campaign_id']}__a01.json"
    unit_term = attempt_root / "terminal.json"
    fp["row"] = {"order": row["order"], "arm_order": row["arm_order"], "campaign_id": row["campaign_id"]}
    fp["audit_record"] = json.loads(audits.read_text())["starts"][0] if audits.is_file() else None
    fp["unit_terminal"] = json.loads(unit_term.read_text()) if unit_term.is_file() else None
    fp["arm_terminal_files"] = sorted(p.parent.parent.name for p in
                                      attempt_root.glob("search/*/*/terminal.json"))
    return fp


def _analyze(rec, settlement):
    """The frozen analysis over the 14-start roster: the fixture start's real record and settlement, the
    other 13 starts synthetic and sealed (test_b4f._audits)."""
    roster = REAL_BUILD_ROSTER(n=14)
    scales = R.load_task_scales(REPO / TB.CONSTANTS_REL)
    audits = TB._audits(roster, scales["sigma_node"], include_traces=False)
    seals = TB._settlements(audits)
    if rec is None:
        audits["starts"] = [s for s in audits["starts"] if s["campaign_id"] != settlement["unit_id"]]
    else:
        audits["starts"] = [rec if s["campaign_id"] == rec["campaign_id"] else s for s in audits["starts"]]
    if settlement is not None:
        seals[settlement["unit_id"]] = settlement
    out = A.analyze(audits, roster, TB._scoring(), scales, settlements=seals)
    return {"status": out["status"], "flags": out["flags"],
            "primary": {k: out["primary_contrast"][k] for k in (
                "status", "estimable", "theta", "ci95", "planned_complete_pair_interpretation",
                "missing_endpoint_starts", "n_complete_pairs_total", "complete_pair_descriptive")},
            "references": {k: {"status": v["status"], "missing_endpoint_starts": v["missing_endpoint_starts"],
                               "planned_complete_pair_interpretation": v["planned_complete_pair_interpretation"]}
                           for k, v in out["reference_contrasts"].items()},
            "missingness": out["missingness"]}


def _settlement(fp):
    term = fp["unit_terminal"] or {}
    return {"unit_id": fp["row"]["campaign_id"], "evidence": term.get("evidence")}


def _arm_records(fp):
    """Matched per-arm records: sends (manager calls), workers (charged runs), forecasts, decisions."""
    rows = {}
    for arm, a in fp["arms"].items():
        c = a.get("counts") or {}
        rows[arm] = {"ran": a["ran"], "status": a.get("status"), "stop_class": a.get("stop_class"),
                     "ended_on": a.get("ended_on"), "manager_calls": c.get("manager_calls"),
                     "worker_runs_charged": c.get("runs"), "failed_invalid": a.get("failed_invalid"),
                     "n_keeps": a.get("n_keeps"), "forecasts": c.get("forecasts"),
                     "sidecar_calls_attempted": a.get("sidecar_calls_attempted"),
                     "fallback_calls": a.get("fallback_calls"), "proposer_errors": a.get("proposer_errors"),
                     "audit_status": a.get("audit_status"),
                     # add. 129 item 7: the matched fields the r3 rows lacked (same names as the r1/r2 rows)
                     "endpoint_status": a.get("endpoint_status"), "retry_allowed": a.get("retry_allowed"),
                     "n_decisions": a.get("n_decisions"), "n_actions": a.get("n_actions"),
                     "decisions_sha256": a.get("decisions_sha256"), "actions_sha256": a.get("actions_sha256"),
                     "audit_gains_sha256": a.get("audit_gains_sha256")}
    return rows


@pytest.fixture(scope="module")
def base_order1(tmp_path_factory):
    mp = pytest.MonkeyPatch()
    try:
        return _run_row(tmp_path_factory.mktemp("base1"), mp, 1, {})
    finally:
        mp.undo()


def test_roster_position_exposure_at_candidate_n():
    """The 24-permutation cycle balances positions only per 24 starts of a task (N = 168); at the 8h r3
    illustrations N = 21 and 28 K runs before P in 14/21 and 21/28 starts and X runs last in 21/21 and 21/28."""
    out = {}
    for n in (14, 21, 28, 168):
        roster = REAL_BUILD_ROSTER(n=n)
        pos = {a: [0, 0, 0, 0] for a in R.ARMS}
        for s in roster["starts"]:
            for i, arm in enumerate(s["arm_order"]):
                pos[arm][i] += 1
        k_first = sum(s["arm_order"].index("K") < s["arm_order"].index("P") for s in roster["starts"])
        out[n] = {"starts_per_task": roster["starts_per_task"], "positions": pos, "K_before_P": k_first}
    _json_out("roster_positions", out)
    assert out[14]["positions"]["L"] == [0, 0, 14, 0] and out[14]["positions"]["X"] == [0, 0, 0, 14]
    assert out[21]["K_before_P"] == 14 and out[21]["positions"]["X"] == [0, 0, 0, 21]
    assert out[28]["K_before_P"] == 21 and out[28]["positions"]["X"][3] == 21
    assert all(p == [42, 42, 42, 42] for p in out[168]["positions"].values()) and out[168]["K_before_P"] == 84


@pytest.mark.parametrize("position", [2, 3])
def test_order_dependent_loss_paired_omission_and_primary_suppression(base, base_order1, tmp_path, monkeypatch,
                                                                     position):  # noqa: F811
    """The same position-located hazard (the arm running at ``position`` overruns the run limit at its run 4;
    a 1 s stand-in for 600 s) on the two digits rows: which arm is lost depends on the order; the frozen
    analysis omits the K-P pair and suppresses the primary when K or P is lost, and only reference pairs
    otherwise. Records, charges and terminals are retained; nothing is replaced."""
    monkeypatch.setattr(R4, "SEARCH_RUN_LIMIT_S", 1.0)
    out = {}
    for order_index, ref in ((0, base), (1, base_order1)):
        arm_order = ["K", "P", "L", "X"] if order_index == 0 else ["P", "K", "L", "X"]
        lost = arm_order[position - 1]
        fp = _run_row(tmp_path / f"o{order_index}", monkeypatch, order_index,
                      {"worker": {"arm": lost, "index": 4, "kind": "stall", "stall_s": 1.5}})
        assert fp["row"]["arm_order"] == arm_order
        cmp = T._compare(ref, fp)
        a = fp["arms"][lost]
        assert a["status"] == "STOP" and a["stop_class"] == "limit_hit" and a["audit_status"] != "COMPLETE"
        assert T._unchanged(cmp, [o for o in arm_order if o != lost]), cmp
        analysis = _analyze(fp["audit_record"], _settlement(fp))
        miss = analysis["missingness"]
        rec, = [m for m in miss["records"] if m["campaign_id"] == fp["row"]["campaign_id"]]
        assert rec["arm"] == lost and miss["no_replacement_or_retry"] is True       # retained, not replaced
        assert lost in fp["arm_terminal_files"] and a["counts"]["runs"] >= 4          # terminal and charges kept
        if lost in ("K", "P"):
            assert analysis["status"] == "MISSING_PRIMARY" and analysis["primary"]["estimable"] is False
            assert analysis["primary"]["theta"] is None and analysis["primary"]["missing_endpoint_starts"] == 1
            assert analysis["primary"]["planned_complete_pair_interpretation"] is False
        else:
            assert analysis["status"] == "OK" and analysis["primary"]["estimable"] is True
        for pair, doc in analysis["references"].items():
            assert (doc["missing_endpoint_starts"] == 1) is (lost in pair.split("-")), pair
        out[f"order{order_index}"] = {"arm_order": arm_order, "lost": lost, "vs_base": cmp,
                                      "per_arm_records": _arm_records(fp), "analysis": analysis}
    _json_out(f"order_hazard_position{position}", out)
    if position == 2:
        assert out["order0"]["lost"] == "P" and out["order1"]["lost"] == "K"
    else:
        assert out["order0"]["lost"] == out["order1"]["lost"] == "L"


def test_unit_stopped_before_its_audit_has_no_analysis_record(base_order1, tmp_path, monkeypatch):
    """U_max x1.5 on order 1 (P,K,L,X): X not run, no audit. No code writes the analysis record of such a
    start: the frozen analysis refuses an input without it (fail closed). With the all-MISSING record a
    consumer would have to write, all four endpoints are missing once, cause retained."""
    def probe(runner, root, attempt_id, order):
        now = time.monotonic()
        started = float((runner.budget.state.get("active") or {}).get("started_at", now))
        virtual = T._completed(root, attempt_id, order) * T.PER_ARM_CARD_S * 1.5
        return {"now": now, "observed_card_seconds": max(now - started, virtual), "last_telemetry_at": now}
    fp = _run_row(tmp_path, monkeypatch, 1, {}, probe=probe)
    assert fp["budget_stop_reason"] == "budget_stop_held_card_seconds_deadline"
    assert fp["completed_arms"] == ["P", "K", "L"] and not fp["arms"]["X"]["ran"]
    assert fp["audit_record"] is None and sorted(fp["arm_terminal_files"]) == ["K", "L", "P"]
    with pytest.raises(A.B4FAnalysisError, match="one record for every roster start"):
        _analyze(None, _settlement(fp))
    row = next(r for r in REAL_BUILD_ROSTER(n=14)["starts"] if r["campaign_id"] == fp["row"]["campaign_id"])
    cause = (fp["unit_terminal"] or {}).get("evidence", {}).get("stop_reason") or fp["budget_stop_reason"]
    rec = {"campaign_id": row["campaign_id"], "task": row["task"], "start_seed": row["start_seed"],
           "audit_seeds": row["audit_seeds"], "attempt_id": row["campaign_id"] + "__a01",
           "arms": {arm: {"status": "MISSING", "missing_reason": str(cause)} for arm in R.ARMS}}
    analysis = _analyze(rec, _settlement(fp))
    _json_out("unit_stop_before_audit", {"per_arm_records": _arm_records(fp), "analysis": analysis,
                                         "unit_terminal_status": (fp["unit_terminal"] or {}).get("status")})
    assert analysis["status"] == "MISSING_PRIMARY"
    assert sorted(m["arm"] for m in analysis["missingness"]["records"]) == sorted(R.ARMS)


@pytest.mark.parametrize("fit_s,recorded", [(0.05, "budget_stop_held_card_seconds_deadline"),
                                             (0.25, "budget_stop_independent_deadman_release")])
def test_unit_deadline_inside_the_audit_still_scores_the_start(base, tmp_path, monkeypatch, fit_s,
                                                               recorded):  # noqa: F811
    """Boundary gap (audit interruption), add. 127; **closed by add. 128 (D14)**. Fired while the CPU audit
    runs (default path, no controller link), the stop hook releases the card but nothing stops the audit and
    the unit settles 'stopped' with the audit digest and seals. Since add. 128 the analysis reads the unit
    stop through settlement and scores **no** endpoint of the start, as when the same trigger fires one
    heartbeat earlier (r2_umax_boundary_at). The monitor stops heartbeating at the budget stop; an audit
    lasting > 5 s after it lets the independent dead-man fire and overwrite ``stop_reason`` (40 fits x
    0.25 s); since add. 128 (D16) ``first_stop_reason`` keeps the deadline."""
    running = threading.Event()
    real_factory = T.X._audit_runner_factory

    def slow_factory(events):
        inner = real_factory(events)

        def runner(node, files, seeds):
            running.set()
            time.sleep(fit_s)
            return inner(node, files, seeds)
        return runner
    monkeypatch.setattr(T.X, "_audit_runner_factory", slow_factory)

    def probe(runner, root, attempt_id, order):
        now = time.monotonic()
        started = float((runner.budget.state.get("active") or {}).get("started_at", now))
        observed = 3600.0 if running.is_set() else max(0.0, now - started)
        return {"now": now, "observed_card_seconds": observed, "last_telemetry_at": now}
    fp = _run_row(tmp_path, monkeypatch, 0, {}, probe=probe, monitor_interval_s=0.05)
    events = [(e.get("event"), e.get("reason")) for e in
              json.loads((tmp_path / "budget.json").read_text()).get("events", [])
              if e.get("event") in ("budget_stop", "deadman_release", "independent_deadman_release")
              or "stop" in str(e.get("event"))]
    assert fp["budget_stop_reason"] == recorded
    assert fp["release_called"] is True
    term = fp["unit_terminal"] or {}
    assert term.get("status") == "stopped"
    assert all(fp["arms"][a]["audit_status"] == "COMPLETE" for a in R.ARMS)
    analysis = _analyze(fp["audit_record"], _settlement(fp))
    _json_out(f"umax_inside_audit_fit{fit_s}", {
        "unit_status": term.get("status"), "recorded_stop_reason": fp["budget_stop_reason"],
        "stop_events": events, "per_arm_records": _arm_records(fp), "analysis": analysis})
    assert events and events[0] == ("budget_stop", "held_card_seconds_deadline"), events
    budget = json.loads((tmp_path / "budget.json").read_text())
    assert budget["first_stop_reason"] == "budget_stop_held_card_seconds_deadline"          # D16
    assert analysis["status"] == "MISSING_PRIMARY"                                          # D14 closed
    assert analysis["missingness"]["total_missing_endpoints"] == 4
    assert all(m["cause"].startswith("unit_stop: ") for m in analysis["missingness"]["records"])


@pytest.mark.parametrize("arm,index,score_changes", [("K", 3, True), ("L", 9, False), ("L", 4, True),
                                                    ("K", 4, False)])
def test_worker_failure_changes_a_score_only_where_the_arm_would_have_kept(base, tmp_path, arm, index,
                                                                           score_changes):  # noqa: F811
    """A charged worker failure (fixture OOM) replaces one run by failed_invalid. In the base, K kept runs 1,
    3, 8 and discarded 4; L kept 1-8, 11, 12, 18-20 and discarded 9. The failure changes the incumbent, the
    later trajectory and the score exactly when that arm would have kept the run, in any arm."""
    fp = T.run_unit(tmp_path, {"worker": {"arm": arm, "index": index, "kind": "oom"}})
    cmp = T._compare(base, fp)
    changed = cmp[arm]["decision_fields_changed"]
    _json_out(f"worker_oom_{arm}{index}", {"per_arm_records": _arm_records(fp), "vs_base": cmp})
    assert fp["arms"][arm]["failed_invalid"] == 1 and fp["arms"][arm]["counts"]["runs"] == 20
    assert ("audit_gains_sha256" in changed) is score_changes, changed
    assert ("final_config_sha256" in changed) is score_changes, changed
    assert T._unchanged(cmp, [o for o in base["order"] if o != arm]), cmp


# ====================================================================== item 1: clocks and persistence, as coded

def _functions_calling(path, names):
    tree = ast.parse((REPO / path).read_text())
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name in names:
            calls = {getattr(c.func, "attr", getattr(c.func, "id", None))
                     for c in ast.walk(node) if isinstance(c, ast.Call)}
            out[node.name] = sorted(c for c in calls if c)
    return out


def test_coded_clocks_and_persistence_facts():
    facts = {
        "unit_deadline_card_s": G.UNIT_DEADLINE_CARD_SECONDS, "release_bound_s": G.RELEASE_BOUND_SECONDS,
        "charge_bound_card_s": G.CHARGE_BOUND_CARD_SECONDS, "scheduler_job_limit_s": G.SCHEDULER_JOB_LIMIT_S,
        "balance_trigger_gpu_h": G.R_GPU_H + G.H_GPU_H, "cap_gpu_h": G.CAP_GPU_H,
        "telemetry_max_gap_s": G.TELEMETRY_MAX_GAP_S, "deadman_detection_s": G.DETECTION_LATENCY_S,
        "search_run_limit_s": R4.SEARCH_RUN_LIMIT_S,
        "containment": {"lead_s": CT.LEAD_S, "tail_s": CT.TAIL_S},
        "writers": {p: _functions_calling(p, {"_atomic_json", "_atomic_json_durable"})
                    for p in ("r1/c3/b4f_runner.py", "r1/c3/b4f_executor.py", "r1/c3/b4f_guards.py")},
    }
    _json_out("coded_clocks", facts)
    assert facts["unit_deadline_card_s"] == 3600.0 and facts["charge_bound_card_s"] == 3660.0
    assert facts["release_bound_s"] == 60.0 and facts["scheduler_job_limit_s"] == 3599.0
    assert facts["search_run_limit_s"] == 600.0 and (CT.LEAD_S, CT.TAIL_S) == (4.0, 21.0)
    # r3 recorded that no write path for terminals, seals, settlements or guard state called fsync.
    # add. 129 item 4 made the guard-state and runner writers durable (fsync, rename, fsync the directory).
    # The executor writer is unchanged: the file is pinned by the stage-record production identity, and the
    # arm terminal it writes is bound by the fsynced controller seal journal (a lost terminal is a cut).
    guards = facts["writers"]["r1/c3/b4f_guards.py"]
    assert "fsync" in guards["_atomic_json"] and "_atomic_json" in guards["_atomic_json_durable"]
    assert "_atomic_json" in facts["writers"]["r1/c3/b4f_runner.py"]["_atomic_json"]
    assert "G._atomic_json(" in (REPO / "r1/c3/b4f_runner.py").read_text()
    assert "fsync" not in facts["writers"]["r1/c3/b4f_executor.py"]["_atomic_json"]
    # the arm seals exist only in memory until the unit settlement writes them
    src = (REPO / "r1/c3/b4f_runner.py").read_text()
    assert "self.consumers.terminal_seals[arm] = analysis.terminal_digest(term)" in src
    assert '"terminal_seals": getattr(self.consumers, "terminal_seals", {})' in src
    # the analysis accepts a settlement on unit id, attempt and digests, whatever its status
    seal_src = (REPO / "r1/c3/b4f_analysis.py").read_text().split("def _sealed_start")[1].split("def ")[0]
    assert "status" not in seal_src
