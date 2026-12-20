"""Local -83 batch 3, item 1: option-(b) LLM-call and token accounting across a pause.

Test-only, CPU only. One invocation = one fresh Python process (``python -m r1.tests.local_83_optionb
<args.json>``). The proposer stack is the production one the §4F factory builds
(``b4f_executor._make_factory``): ``b4f_proposals.option_b_manager``'s class (``B4FOptionBManager``)
-> ``a4_campaign_runner._BudgetedManager`` (send meter + BudgetGuard) -> ``b4f_executor._B4FLimitedManager``
(``B4FCampaignLimits``). Replaced parts (labelled in every outcome):

* transport: Compute's stub OpenAI client (``test_b4f_option_b_live.Chat``) behind the real ``WireTap``
  hooks; the stub server answers by a fixed script keyed on (budget index, revision attempt);
* LangGraph graph: replaced, as in Compute's r3 fixtures, by the harness node's own call path
  (``invoke_with_retry`` with ``DEFAULT_POLICY``, no sleep) and the pinned ``_validate_proposal``.

The option-(b) state is the per-arm, in-memory accounting the arm terminal reads
(``b4f_executor`` 1373-1409 and ``_worker_accounting``): call records, failed-call attempts, the send
reservation, the send meter, the BudgetGuard request count and ``B4FCampaignLimits``. A checkpoint
is taken only at a decision boundary (no open send, no pending wire); otherwise it is refused.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any, Mapping

from r1.harness import import_harness

import_harness()

from r1.c3 import a4_campaign_runner as R4  # noqa: E402
from r1.c3 import b4f_executor as E  # noqa: E402
from r1.c3 import b4f_guards as G  # noqa: E402
from r1.c3 import b4f_proposals as P  # noqa: E402
from r1.tests import test_b4f_option_b_live as LV  # noqa: E402

sys.modules["httpx"] = LV.FakeHttpx  # stub transport (tap_client imports httpx lazily)

from autoresearch.llm.transport_retry import DEFAULT_POLICY, invoke_with_retry  # noqa: E402
from autoresearch.manager.langgraph_manager import manager_seed  # noqa: E402

SCHEMA = "local83_optionb_checkpoint/v1"
REPLACED_PARTS = [
    "transport=stub OpenAI client (test_b4f_option_b_live.Chat) behind the real WireTap hooks",
    "server=fixed reply script keyed on (budget index, revision attempt)",
    "graph=harness node call path (invoke_with_retry DEFAULT_POLICY, no sleep) + pinned _validate_proposal",
]
CAMPAIGN_ID = "local83-optionb"
OPTION_B_FIELDS = ("proposal_calls", "failed_call_attempts", "option_b_responses")
RESERVATION_FIELDS = ("spent_ns", "completed", "sends", "open_sends", "refusals", "refused_retries",
                      "last_refusal")
GUARD_LIMITS = {"charged_runs": 20, "manager_requests": 80, "charged_runs_first": 20,
                "manager_requests_first": 80, "manager_request_timeout_s": R4.MANAGER_REQUEST_TIMEOUT_S}


class CheckpointRefused(Exception):
    pass


def sha256_json(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


# ------------------------------------------------------------------------------------- stub server

def reply_for(index: int, revision: int, worst: bool) -> Any:
    """The stub server's answer for one logical call (identical in every process)."""
    if worst:
        x, y = P.CONTEXT - P.LIMIT, P.LIMIT
    else:
        x, y = 900 + 37 * index + 5 * revision, 40 + 3 * index
    if not worst and index % 7 == 3 and revision == 0:
        return LV.Msg(LV.GOOD, "length", x=x, y=P.LIMIT)          # invalid call (length stop)
    if not worst and index % 11 == 5:
        return LV.Msg("not json", "stop", x=x, y=y)                # parse failure (invalid proposal)
    content = json.dumps(dict(summary=f"s{index}", rationale=f"r{index}.{revision}",
                              objective=f"change HIDDEN_UNITS from 64 to {64 + 8 * (index % 5 + 1)}",
                              param="HIDDEN_UNITS", old_value="64", new_value=str(64 + 8 * (index % 5 + 1))))
    return LV.Msg(content, "stop", x=x, y=y)


def build(args: Mapping[str, Any], prior_guard: Mapping[str, Any] | None):
    from autoresearch.manager import langgraph_manager as lgm

    run = {"current": None, "sent": [], "seeds": [], "lose": {str(k): int(v) for k, v in
                                                             (args.get("lose") or {}).items()}}

    class LossyChat(LV.Chat):
        def invoke(self, messages, **kwargs):
            key = run["current"]
            left = run["lose"].get(key, 0)
            if left:
                run["lose"][key] = left - 1
                self.lose_responses = 1
            return super().invoke(messages, **kwargs)

    def build_chat(config, temperature, seed=None, **kw):
        run["seeds"].append(seed)
        index, revision = (int(v) for v in run["current"].split(":"))
        return LossyChat([reply_for(index, revision, bool(args.get("worst")))], run["sent"])

    lgm._build_chat_model = build_chat
    mgr = P.manager_class()(model="llamacpp/proposer.gguf", temperature=0.2, proposal_schema=LV.SCHEMA)

    def run_graph(graph, status, memory_context, node_spec, revision_feedback, seed, call_llm, _kw):
        response, _attempts = invoke_with_retry(lambda: call_llm.invoke(["prompt"]), DEFAULT_POLICY,
                                                sleep=lambda s: None)
        u = response.usage_metadata or {}
        return lgm._validate_proposal(dict(
            status=status, node_spec=node_spec, raw_proposal=response.content, context_text="",
            proposal_schema=LV.SCHEMA, revision_feedback=revision_feedback,
            llm_meta=dict(prompt_tokens=u.get("input_tokens"), completion_tokens=u.get("output_tokens"),
                          seed=seed)))

    mgr._get_graph = lambda: None
    mgr._invoke_graph = run_graph
    guard = R4.BudgetGuard(dict(GUARD_LIMITS), 1, dict(prior_guard) if prior_guard else None)
    budgeted = R4._BudgetedManager(mgr, guard)
    limits = G.B4FCampaignLimits(CAMPAIGN_ID)
    outer = E._B4FLimitedManager(budgeted, limits)
    return {"mgr": mgr, "guard": guard, "budgeted": budgeted, "limits": limits, "outer": outer, "run": run}


def status_for(index: int):
    s = LV._status(index)
    s.campaign_id = CAMPAIGN_ID
    return s


# ------------------------------------------------------------------------------------- state

def capture(stack) -> dict[str, Any]:
    mgr, res = stack["mgr"], stack["mgr"].send_reservation
    # a decision boundary: no call in progress anywhere in the option-(b) stack
    if res.open_sends != 0:
        raise CheckpointRefused(f"send reservation has {res.open_sends} open send(s): not a decision boundary")
    pending = [c for c in mgr._option_b_chats if c._tap.pending is not None]
    if pending:
        raise CheckpointRefused("a tapped exchange is pending: not a decision boundary")
    unsealed = [c for c in mgr._option_b_chats if c._sealed != len(c._tap.attempts)]
    if unsealed:
        raise CheckpointRefused("unsealed transport attempts: not a decision boundary")
    return {
        "option_b": {f: copy.deepcopy(getattr(mgr, f)) for f in OPTION_B_FIELDS},
        "reservation": {f: getattr(res, f) for f in RESERVATION_FIELDS},
        "meter": {"sent": stack["budgeted"]._meter.sent, "last_seed": stack["budgeted"]._meter.last_seed},
        "guard": {"charged_runs": stack["guard"].runs, "manager_requests": stack["guard"].requests,
                  "pair_hours": 0.0},
        "limits": {"counts": dict(stack["limits"].counts), "audit_fits": stack["limits"].audit_fits},
        "not_restored": {
            "_option_b_chats": "per-call clients (a new OptionBChat and WireTap per call); only indexed within a call",
            "D26 seed": "manager_seed(campaign_id, budget_index, repetition, revision_attempt): stateless",
            "guard.pair_hours": "wall clock (physical accounting stays live)",
            "guard.last_operation_s": "timing of the last send (physical)",
        },
    }


def restore(stack, state: Mapping[str, Any], drop: set[str]) -> None:
    mgr, res = stack["mgr"], stack["mgr"].send_reservation
    for f in OPTION_B_FIELDS:
        if f"option_b.{f}" not in drop:
            setattr(mgr, f, copy.deepcopy(state["option_b"][f]))
    if "reservation" not in drop:
        for f in RESERVATION_FIELDS:
            setattr(res, f, state["reservation"][f])
    if "meter" not in drop:
        stack["budgeted"]._meter.sent = int(state["meter"]["sent"])
        stack["budgeted"]._meter.last_seed = state["meter"]["last_seed"]
    if "limits" not in drop:
        stack["limits"].counts = dict(state["limits"]["counts"])
        stack["limits"].audit_fits = int(state["limits"]["audit_fits"])


def write_ckpt(path: Path, state: Mapping[str, Any], position: int, previous: str | None) -> str:
    doc = {"schema": SCHEMA, "position": position, "previous_sha256": previous, "state": state}
    doc["sha256"] = sha256_json({k: v for k, v in doc.items() if k != "sha256"})
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, sort_keys=True))
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    return doc["sha256"]


def load_ckpt(path: Path) -> dict[str, Any]:
    doc = json.loads(path.read_text())
    if doc.get("schema") != SCHEMA or doc.get("sha256") != sha256_json({k: v for k, v in doc.items()
                                                                        if k != "sha256"}):
        raise CheckpointRefused("checkpoint digest mismatch")
    return doc


# ------------------------------------------------------------------------------------- outcome

def _proposal_view(p) -> dict[str, Any]:
    extra = dict(p.extra or {})
    return {"objective": p.objective, "extra": json.loads(json.dumps(extra, sort_keys=True, default=str))}


def run(args: Mapping[str, Any]) -> dict[str, Any]:
    calls = [(int(i), int(r)) for i, r in args["calls"]]
    start, stop = int(args.get("start", 0)), int(args.get("stop", len(calls)))
    ckpt = Path(args["ckpt"]) if args.get("ckpt") else None
    drop = set(args.get("drop", []))
    doc = None
    if args.get("mode") == "resume":
        doc = load_ckpt(ckpt)
        if int(doc["position"]) != start:
            raise CheckpointRefused(f"checkpoint position {doc['position']} is not segment start {start}")
    prior_guard = None if (doc is None or "guard" in drop) else doc["state"]["guard"]
    stack = build(args, prior_guard)
    if doc is not None:
        restore(stack, doc["state"], drop)
    proposals, ended = [], None
    for pos in range(start, stop):
        index, revision = calls[pos]
        stack["run"]["current"] = f"{index}:{revision}"
        try:
            p = stack["outer"].propose_next_trial(
                status_for(index), None, LV.NODE,
                revision_feedback=("revise" if revision else None), revision_attempt=(revision or None))
            proposals.append({"position": pos, "index": index, "revision": revision, **_proposal_view(p)})
        except BaseException as exc:  # noqa: BLE001 - BudgetStop/RefusedRetry are BaseExceptions
            if isinstance(exc, (KeyboardInterrupt, SystemExit)):
                raise
            ended = {"position": pos, "index": index, "type": type(exc).__name__,
                     "detail": str(getattr(exc, "operation", "") or exc)[:200]}
            break
    mgr = stack["mgr"]
    out: dict[str, Any] = {
        "replaced_parts": REPLACED_PARTS, "start": start, "stop": stop, "ended": ended,
        "proposals": proposals, "seeds": stack["run"]["seeds"],
        "expected_seeds": [manager_seed(CAMPAIGN_ID, calls[p][0], 0, calls[p][1])
                           for p in range(start, stop if ended is None else ended["position"] + 1)],
        "wire_bodies_sent": len(stack["run"]["sent"]),
        "restored_from": None if doc is None else doc["sha256"],
    }
    paused = ended is None and stop < len(calls)
    if paused:
        if args.get("force_open_send"):
            mgr.send_reservation.open_sends = 1      # negative test: not a boundary
        state = capture(stack)
        out["checkpoint_sha256"] = write_ckpt(ckpt, state, stop, None if doc is None else doc["sha256"])
        out["status"] = "paused"
    else:
        out["status"] = "ended" if ended else "complete"
    try:
        summary = P.call_summary(mgr.proposal_calls, mgr.failed_call_attempts, mgr.send_reservation.snapshot())
        summary.pop("records_sha256", None)
        out["summary"] = summary
        out["summary_error"] = None
    except Exception as exc:  # noqa: BLE001
        out["summary"], out["summary_error"] = None, f"{type(exc).__name__}: {exc}"
    out["records"] = {"proposal_calls": mgr.proposal_calls, "failed_call_attempts": mgr.failed_call_attempts,
                      "proposal_calls_sha256": sha256_json(mgr.proposal_calls),
                      "failed_call_attempts_sha256": sha256_json(mgr.failed_call_attempts)}
    out["reservation"] = mgr.send_reservation.snapshot()
    out["meter_sent"] = stack["budgeted"]._meter.sent
    out["guard_requests"] = stack["guard"].requests
    out["limits_counts"] = dict(stack["limits"].counts)
    # the terminal's add. 76 R3 check "charged sends >= answered proposal calls" (b4f_executor 1108)
    out["meter_covers_answered"] = out["meter_sent"] >= len(mgr.proposal_calls)
    return out


def main(argv: list[str]) -> int:
    args = json.loads(Path(argv[1]).read_text())
    try:
        out = run(args)
    except CheckpointRefused as exc:
        out = {"status": "refused", "reason": str(exc)}
    Path(args["out"]).write_text(json.dumps(out, sort_keys=True, indent=1, default=str) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
