"""§4F option (b) live enforcement and worker accounting (compute/20261219-75 addendum 68).

CPU only: a stub OpenAI-compatible client stands in for ChatOpenAI. The proposal parser is the
pinned harness ``_validate_proposal``; no network, GPU or model call.
"""
import copy
import json
from dataclasses import dataclass, field
from types import SimpleNamespace

import pytest

from r1.c3 import a4_campaign_runner as R4
from r1.c3 import b4f_executor as E
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_proposals as P

lgm = pytest.importorskip("autoresearch.manager.langgraph_manager")
from autoresearch.llm.providers import MANAGER_PROPOSAL_SCHEMA_VERSION  # noqa: E402

SCHEMA = MANAGER_PROPOSAL_SCHEMA_VERSION
GOOD = json.dumps(dict(summary="s", rationale="r", objective="change HIDDEN_UNITS from 64 to 128",
                       param="HIDDEN_UNITS", old_value="64", new_value="128"))


class Msg:
    def __init__(self, content, reason, x=900, y=40, usage=True):
        self.content = content
        self.response_metadata = {"finish_reason": reason}
        if usage:
            self.response_metadata["token_usage"] = {"prompt_tokens": x, "completion_tokens": y}
        self.usage_metadata = {"input_tokens": x, "output_tokens": y} if usage else None

    def model_copy(self, update):
        new = copy.copy(self)
        new.__dict__.update(update)
        return new


class Chat:
    """Stub of the harness-built ChatOpenAI (llamacpp provider: extra_body carries cache_prompt)."""
    max_tokens = None

    def __init__(self, replies, sent, extra_body=None, model_kwargs=None):
        self.replies, self.sent = replies, sent
        self.extra_body = {"cache_prompt": False} if extra_body is None else extra_body
        self.model_kwargs = model_kwargs or {}

    def model_copy(self, update):
        new = copy.copy(self)
        new.__dict__.update(update)
        return new

    def invoke(self, messages, **kwargs):
        self.sent.append(dict(self.extra_body, **kwargs))
        return self.replies.pop(0)


@pytest.mark.parametrize("wire", [
    b'{"messages": []}',                                        # no cap
    b'{"max_completion_tokens": 1024}',                         # other field
    b'{"n_predict": 1024}',
    b'{"max_tokens": 1024, "max_completion_tokens": 1024}',     # two cap fields
    b'{"max_tokens": 1024, "n_predict": 4096}',
    b'{"max_tokens": 1025}', b'{"max_tokens": 1024.0}', b'{"max_tokens": true}',
    b'{"max_tokens": 1024, "max_tokens": 1024}',                # duplicate key
    b'{"max_tokens": 1024, "m": {"a": 1, "a": 2}}',             # nested duplicate
    b'{"max_tokens": 1024, "t": NaN}', b'[1024]', "{}",
])
def test_ingress_guard_refuses(wire):
    with pytest.raises(ValueError):
        P.ingress_guard(wire)


def test_ingress_guard_limits():
    assert P.ingress_guard(b'{"max_tokens": 1024, "cache_prompt": false}')["max_tokens"] == 1024
    assert P.ingress_guard(b'{"max_tokens": 128}', 128)["max_tokens"] == 128
    with pytest.raises(ValueError):
        P.ingress_guard(b'{"max_tokens": 128}')
    with pytest.raises(ValueError):
        P.ingress_guard(b'{"max_tokens": 4096}', 4096)
    wire = json.dumps({"cache_prompt": False, "max_tokens": P.LIMIT}).encode()
    assert P.ingress_guard(wire)["cache_prompt"] is False


def test_limit_rides_in_body_and_keeps_cache_prompt():
    sent = []
    chat = P.limit_chat_model(Chat([Msg(GOOD, "stop")], sent))
    chat.invoke(["m"])
    assert sent == [{"cache_prompt": False, "max_tokens": 1024}]


@pytest.mark.parametrize("kwargs", [dict(extra_body={"max_tokens": 4096}),
                                    dict(extra_body={"n_predict": 10}),
                                    dict(model_kwargs={"max_completion_tokens": 9})])
def test_other_limits_refused(kwargs):
    with pytest.raises(ValueError):
        P.limit_chat_model(Chat([], [], **kwargs))
    chat = Chat([], [])
    chat.max_tokens = 4096
    with pytest.raises(ValueError):
        P.limit_chat_model(chat)


@pytest.mark.parametrize("msg", [Msg(GOOD, "stop", y=1025), Msg(GOOD, "stop", usage=False),
                                 Msg(GOOD, "stop", x=0)])
def test_unenforced_or_unmetered_response_raises(msg):
    sink = []
    with pytest.raises(ValueError):
        P.OptionBChat(Chat([msg], []), sink).invoke(["m"])
    assert sink == []
    with pytest.raises(ValueError):
        P.OptionBChat(Chat([Msg(GOOD, "stop")], []), sink).invoke(["m"], max_tokens=4096)


@pytest.mark.parametrize("reason", ["length", None, "tool_calls"])
def test_non_stop_returns_no_content(reason):
    sink = []
    out = P.OptionBChat(Chat([Msg(GOOD, reason, y=1024)], []), sink).invoke(["m"])
    assert out.content == "" and out.usage_metadata == {"input_tokens": 900, "output_tokens": 1024}
    assert sink == [dict(finish_reason=reason, max_tokens=1024, prompt_tokens=900,
                         completion_tokens=1024, length=reason == "length", invalid_call=True)]


def _status(i=0):
    return SimpleNamespace(campaign_id="c", budget_index=i, current_best_metric=None,
                           current_constants={"HIDDEN_UNITS": "64"})


NODE = SimpleNamespace(name="n", editable_paths=("train.py",), metric_name="val_score",
                       metric_direction="maximize", active_keys=None)


def _manager(monkeypatch, replies, schema=SCHEMA):
    sent = []
    monkeypatch.setattr(lgm, "_build_chat_model",
                        lambda config, temperature, seed=None, **kw: Chat(replies, sent))
    mgr = P.manager_class()(model="llamacpp/proposer.gguf", temperature=0.2, proposal_schema=schema)

    def run_graph(graph, status, memory_context, node_spec, revision_feedback, seed, call_llm, _kw):
        response = call_llm.invoke(["prompt"])
        u = response.usage_metadata or {}
        return lgm._validate_proposal(dict(
            status=status, node_spec=node_spec, raw_proposal=response.content, context_text="",
            proposal_schema=schema, revision_feedback=revision_feedback,
            llm_meta=dict(prompt_tokens=u.get("input_tokens"), completion_tokens=u.get("output_tokens"))))

    monkeypatch.setattr(mgr, "_get_graph", lambda: None)
    monkeypatch.setattr(mgr, "_invoke_graph", run_graph)
    return mgr, sent


@pytest.mark.parametrize("schema", [SCHEMA, None])
def test_manager_length_is_invalid_before_parse(monkeypatch, schema):
    # Free path: the frozen parser recovers the first {...} block from a cut response.
    content = GOOD if schema else ('{"summary": "s", "rationale": "r", '
                                   '"objective": "change HIDDEN_UNITS from 64 to 128"} and then')
    mgr, sent = _manager(monkeypatch, [Msg(content, "stop"), Msg(content, "length", y=1024)], schema)
    ok = mgr.propose_next_trial(_status(0), None, NODE)
    assert ok.extra["structured_edit"]["new"] == "128" and not ok.extra.get("parse_failed")
    assert ok.extra["llm_call"]["finish_reason"] == "stop"
    cut = mgr.propose_next_trial(_status(1), None, NODE, revision_feedback="again", revision_attempt=1)
    assert "structured_edit" not in cut.extra and cut.objective == ""
    assert cut.extra["parse_failed"] and cut.extra["proposal_precondition_failed"]
    assert cut.extra["llm_call"]["length"] and cut.extra["llm_call"]["completion_tokens"] == 1024
    assert all(body["max_tokens"] == 1024 for body in sent) and len(sent) == 2
    assert [c["revision"] for c in mgr.proposal_calls] == [False, True]
    summary = P.call_summary(mgr.proposal_calls)
    assert (summary["calls"], summary["length"], summary["invalid"], summary["invalid_proposals"],
            summary["generated_tokens"], summary["length_rate"]) == (2, 1, 1, 1, 1064, 0.5)


def test_manager_parse_failure_counts_as_invalid_proposal(monkeypatch):
    mgr, _ = _manager(monkeypatch, [Msg("not json", "stop")])
    bad = mgr.propose_next_trial(_status(0), None, NODE)
    assert bad.extra["parse_failed"] and not bad.extra["llm_call"]["invalid_call"]
    assert P.call_summary(mgr.proposal_calls)["invalid_proposals"] == 1
    assert P.call_summary([])["length_rate"] is None


def test_injected_llm_refused():
    with pytest.raises(ValueError):
        P.manager_class()(llm=object(), model="llamacpp/proposer.gguf")


def test_budgeted_manager_meters_the_option_b_client(monkeypatch):
    mgr, sent = _manager(monkeypatch, [Msg(GOOD, "stop"), Msg(GOOD, "length", y=1024)])
    guard = R4.BudgetGuard({"charged_runs": 20, "manager_requests": 80, "charged_runs_first": 20,
                            "manager_requests_first": 80,
                            "manager_request_timeout_s": R4.MANAGER_REQUEST_TIMEOUT_S}, 1, None)
    budgeted = R4._BudgetedManager(mgr, guard)
    limits = G.B4FCampaignLimits("c")
    outer = E._B4FLimitedManager(budgeted, limits)
    outer.propose_next_trial(_status(0), None, NODE)
    cut = outer.propose_next_trial(_status(1), None, NODE, revision_feedback="x", revision_attempt=1)
    assert cut.extra["parse_failed"] and budgeted._meter.sent == 2 and limits.counts["manager_calls"] == 2
    assert [b["max_tokens"] for b in sent] == [1024, 1024]


@dataclass
class Result:
    success: bool = True
    parsed_metrics: dict = field(default_factory=lambda: {"val_score": 0.5})
    extra: dict = field(default_factory=dict)
    failure_message: str = ""


class Worker:
    mode = "stub"

    def run_trial(self, proposal, node_spec, budget_index):
        return Result()

    def run_trial_at_seed(self, proposal, node_spec, budget_index, **kw):
        return Result()


def test_runs_charged_in_parent_not_forked_copy():
    limits = G.B4FCampaignLimits("c")
    limited = E._B4FLimitedWorker(R4._SearchLimitWorker(Worker(), limit_s=30, train_seed=1, split_seed=1),
                                  limits, "val_score")
    limited.run_trial(None, None, 0)
    limited.run_trial(None, None, 2)
    limited.run_trial_at_seed(None, None, 2, train_seed=9, split_seed=9)
    assert limited._limits is limits and limits.counts["runs"] == 3
    assert limited.invocations == [{"kind": "search", "budget_index": 0},
                                   {"kind": "search", "budget_index": 2},
                                   {"kind": "verify", "budget_index": None}]


def _events(tmp_path, indices):
    path = tmp_path / "events.jsonl"
    path.write_text("".join(json.dumps({"event_type": t, "trial_id": f"c-s1-trial-{i:03d}"}) + "\n"
                            for i in indices for t in ("proposal_created", "worker_started",
                                                       "worker_finished")))
    return path


def test_accounting_separates_synthetic_worker_events(tmp_path):
    limits = G.B4FCampaignLimits("c")
    for _ in range(3):
        limits.worker_run()
    limits.manager_call()
    state = dict(limited_worker=SimpleNamespace(invocations=[
                     {"kind": "search", "budget_index": 0}, {"kind": "search", "budget_index": 2},
                     {"kind": "verify", "budget_index": None}]),
                 budgeted_manager=SimpleNamespace(_meter=SimpleNamespace(sent=4)))
    out = E._worker_accounting(_events(tmp_path, [0, 1, 2]), state, limits)
    assert (out["worker_invocations"], out["search_invocations"], out["verify_invocations"]) == (3, 2, 1)
    assert (out["worker_started_events"], out["synthetic_worker_events"]) == (3, 1)
    assert out["synthetic_budget_indices"] == [1] and out["unmatched_search_invocations"] == []
    assert (out["charged_sends"], out["manager_calls"], out["meters_agree"]) == (4, 1, True)
    limits.worker_run()
    assert E._worker_accounting(_events(tmp_path, [0]), state, limits)["meters_agree"] is False
    assert E._worker_accounting(tmp_path / "missing.jsonl", {}, limits)["meters_agree"] is False
