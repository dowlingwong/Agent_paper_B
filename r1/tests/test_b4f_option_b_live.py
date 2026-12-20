"""§4F option (b) live enforcement and worker accounting (compute/20261219-75 addendum 68).

CPU only: a stub OpenAI-compatible client stands in for ChatOpenAI. The proposal parser is the
pinned harness ``_validate_proposal``; no network, GPU or model call.
"""
import copy
import json
import sys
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
    def __init__(self, content, reason, x=900, y=40, usage=True, raw=None):
        self.content = content
        self.response_metadata = {"finish_reason": reason}
        if usage:
            self.response_metadata["token_usage"] = {"prompt_tokens": x, "completion_tokens": y}
        self.usage_metadata = {"input_tokens": x, "output_tokens": y} if usage else None
        body = dict(choices=[dict(index=0, finish_reason=reason,
                                  message=dict(role="assistant", content=content))])
        if usage:
            body["usage"] = dict(prompt_tokens=x, completion_tokens=y, total_tokens=x + y)
        self.raw = raw if raw is not None else json.dumps(body).encode()

    def model_copy(self, update):
        new = copy.copy(self)
        new.__dict__.update(update)
        return new


class FakeHttpx:
    """Stands in for httpx 0.28.1 (not installed in this venv): only ``Client(event_hooks=...)``."""

    class Client:
        def __init__(self, event_hooks):
            self.event_hooks = event_hooks


class Root:
    """Stub of ``openai.OpenAI``: ``copy(http_client=...)`` returns a client on that transport."""

    def __init__(self, http=None):
        self.http = http
        self.chat = SimpleNamespace(completions=SimpleNamespace(root=self))

    def copy(self, http_client):
        return Root(http_client)


class Req:
    def __init__(self, content):
        self.content = content


class Resp:
    def __init__(self, status, raw):
        self.status_code, self._raw = status, raw

    def read(self):
        return self._raw


class TransportError(Exception):
    """What the SDK raises when a request hook raises (it wraps, as APIConnectionError does)."""


@pytest.fixture(autouse=True)
def fake_httpx(monkeypatch):
    monkeypatch.setitem(sys.modules, "httpx", FakeHttpx)


class Chat:
    """Stub of the harness-built ChatOpenAI (llamacpp provider: extra_body carries cache_prompt).

    ``invoke`` imitates the SDK path: body = request fields merged with ``extra_body``, encoded the
    way httpx 0.28.1 encodes ``json=`` (compact separators, ``ensure_ascii=False``), sent through
    the event hooks of ``root_client``'s transport, then the raw reply bytes go through the
    response hooks. ``drop`` removes body keys before encoding (a mis-wired client).
    """
    max_tokens = None

    def __init__(self, replies, sent, extra_body=None, model_kwargs=None, drop=(), extra_requests=0):
        self.replies, self.sent = replies, sent
        self.extra_body = {"cache_prompt": False} if extra_body is None else extra_body
        self.model_kwargs = model_kwargs or {}
        self.root_client = Root()
        self.client = self.root_client.chat.completions
        self.drop, self.extra_requests, self.lose_responses = drop, extra_requests, 0

    def model_copy(self, update):
        new = copy.copy(self)
        new.__dict__.update(update)
        return new

    def invoke(self, messages, **kwargs):
        body = dict(messages=[dict(role="user", content=str(m)) for m in messages],
                    model="proposer.gguf", temperature=0.2, seed=7, **self.extra_body, **kwargs)
        for key in self.drop:
            body.pop(key, None)
        self.sent.append(dict(self.extra_body, **kwargs))
        msg = self.replies.pop(0)
        http = self.client.root.http
        if http is None:  # untapped transport
            return msg
        wire = json.dumps(body, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
        for _ in range(1 + self.extra_requests):
            try:
                for hook in http.event_hooks["request"]:
                    hook(Req(wire))
            except Exception as exc:
                raise TransportError("connection error") from exc
            if self.lose_responses:
                self.lose_responses -= 1
                self.replies.insert(0, msg)
                raise TransportError("connection reset after send")
            for hook in http.event_hooks["response"]:
                hook(Resp(200, msg.raw))
        return msg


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
    rec, = sink
    assert {k: rec[k] for k in ("finish_reason", "max_tokens", "prompt_tokens", "completion_tokens",
                                "length", "invalid_call")} == dict(
        finish_reason=reason, max_tokens=1024, prompt_tokens=900, completion_tokens=1024,
        length=reason == "length", invalid_call=True)


# -- add. 71 B2: the bytes actually sent and received ------------------------------------------

def _template(seed=7, content="m"):
    """The independent render of call ``seed`` (frozen 4,096 template, as in the trace contract)."""
    return dict(messages=[dict(role="user", content=content)], model="proposer.gguf",
                temperature=0.2, seed=seed, cache_prompt=False, max_tokens=4096)


def test_sealed_wire_is_the_transport_bytes_and_replays():
    sink = []
    chat = P.OptionBChat(Chat([Msg(GOOD, "stop"), Msg(GOOD, "length", y=1024)], []), sink)
    chat.invoke(["m"])
    chat.invoke(["m"])
    first = sink[0]
    wire = bytes.fromhex(first["wire"])
    assert b", " not in wire and wire != P.serialize(_template())  # compact transport encoding
    assert first["request_sha256"] == P.sha256(wire).hexdigest()
    assert bytes.fromhex(first["response"]["raw"]) == Msg(GOOD, "stop").raw
    rows = [dict(index=i, wire=c["wire"], response=c["response"],
                 edit=({"ok": 1} if c["finish_reason"] == "stop" else None),
                 worker=c["finish_reason"] == "stop") for i, c in enumerate(sink)]
    seal = P.sha256(b"b4f-option-b-v1")
    for r in rows:
        seal.update(P.sha256(json.dumps(r, sort_keys=True).encode()).digest())
    out = P.replay(rows, lambda i: _template(), lambda text: {"ok": 1}, 2, seal.hexdigest())
    assert (out["length"], out["invalid"], out["generated"]) == (1, 1, 1064)


@pytest.mark.parametrize("drop", [("max_tokens",), ("max_tokens", "cache_prompt")])
def test_uncapped_transport_body_is_never_sent(drop):
    # Attack C: the sent body has no cap although the client was limited.
    sink, chat = [], Chat([Msg(GOOD, "stop", y=700)], [], drop=drop)
    bchat = P.OptionBChat(chat, sink)
    with pytest.raises(ValueError, match="ingress guard refused"):
        bchat.invoke(["m"])
    assert sink == [] and bchat._tap.exchanges == [] and bchat._tap.pending is None


def test_untapped_client_fails_closed():
    sink = []
    chat = P.OptionBChat(Chat([Msg(GOOD, "stop")], []), sink, attach=lambda llm, tap: llm)
    with pytest.raises(ValueError):
        chat.invoke(["m"])
    assert sink == []


def slack():
    """A reservation after two cheap answered calls: their slack pays for one retry (add. 83 item 3).

    One cheap call leaves WORST_SEND_NS - cost < WORST_SEND_NS of slack, not enough for a retry.
    """
    res = P.SendReservation()
    for _ in range(2):
        res.reserve()
        res.answered(1000, 100)
    return res


def test_transport_retry_keeps_unanswered_attempt():
    sink, chat = [], Chat([Msg(GOOD, "stop")], [])
    chat.lose_responses = 1
    bchat = P.OptionBChat(chat, sink, reservation=slack())
    with pytest.raises(TransportError):
        bchat.invoke(["m"])
    assert sink == [] and len(bchat._tap.unanswered) == 1 and bchat._tap.pending is None
    bchat.invoke(["m"])  # the harness's bounded transport retry
    assert len(sink) == 1 and bytes.fromhex(sink[0]["wire"]) == bchat._tap.unanswered[0]


def test_two_requests_for_one_call_refused():
    sink = []
    with pytest.raises(ValueError):
        P.OptionBChat(Chat([Msg(GOOD, "stop")], [], extra_requests=1), sink).invoke(["m"])
    assert sink == []


@pytest.mark.parametrize("raw", [
    b'{"choices":[{"finish_reason":"length","message":{"content":"x"}}],'
    b'"usage":{"prompt_tokens":900,"completion_tokens":40}}',                   # other reason
    b'{"choices":[{"finish_reason":"stop","message":{"content":"x"}}],'
    b'"usage":{"prompt_tokens":900,"completion_tokens":1500}}',                 # other count
    b'{"choices":[{"finish_reason":"stop"}],"usage":{"prompt_tokens":900,'
    b'"completion_tokens":40,"completion_tokens":40}}',                         # duplicate key
    b'{"choices":[],"usage":{"prompt_tokens":900,"completion_tokens":40}}',
    b'not json',
])
def test_parsed_reply_must_match_raw_bytes(raw):
    sink = []
    with pytest.raises(ValueError):
        P.OptionBChat(Chat([Msg(GOOD, "stop", raw=raw)], []), sink).invoke(["m"])
    assert sink == []


def test_fresh_transport_per_client_not_shared():
    a, b = Chat([], []), Chat([], [])
    ta, tb = P.WireTap(), P.WireTap()
    ca, cb = P.tap_client(P.limit_chat_model(a), ta), P.tap_client(P.limit_chat_model(b), tb)
    assert ca.client.root.http is not cb.client.root.http
    assert ca.client.root.http.event_hooks["request"] == [ta.on_request]
    assert a.client.root.http is None  # the original client is untouched


@pytest.mark.parametrize("change", [
    dict(seed=7.0), dict(cache_prompt=0), dict(temperature=0.25), dict(extra=1),
])
def test_replay_admission_is_type_exact(change):
    wire = json.dumps(dict(_template(), max_tokens=1024, **change), separators=(",", ":")).encode()
    with pytest.raises(ValueError):
        P.admit(wire, _template())
    keys = dict(_template(), max_tokens=1024)
    reordered = json.dumps(dict(reversed(list(keys.items())))).encode()
    P.admit(reordered, _template())  # key order and separators are the transport's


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
                 budgeted_manager=SimpleNamespace(_meter=SimpleNamespace(sent=4)),
                 proposal_manager=SimpleNamespace(proposal_calls=[
                     _call(0, False), _call(1, True), _call(2, False)]))
    out = E._worker_accounting(_events(tmp_path, [0, 1, 2]), state, limits)
    assert (out["worker_invocations"], out["search_invocations"], out["verify_invocations"]) == (3, 2, 1)
    assert (out["worker_started_events"], out["synthetic_worker_events"]) == (3, 1)
    assert out["synthetic_budget_indices"] == [1] and out["unmatched_search_invocations"] == []
    assert out["unexplained_synthetic_indices"] == [] and out["answered_proposal_calls"] == 3
    assert (out["charged_sends"], out["manager_calls"], out["meters_agree"]) == (4, 1, True)
    assert out["disagreements"] == []
    limits.worker_run()
    assert E._worker_accounting(_events(tmp_path, [0]), state, limits)["meters_agree"] is False
    assert E._worker_accounting(tmp_path / "missing.jsonl", {}, limits)["meters_agree"] is False


def _call(index, invalid):
    return {"budget_index": index, "invalid_proposal": invalid}


def _r3_state(search, calls=None, sent=None, runs=None):
    limits = G.B4FCampaignLimits("c")
    for _ in range(len(search) if runs is None else runs):
        limits.worker_run()
    state = dict(limited_worker=SimpleNamespace(invocations=[
        {"kind": "search", "budget_index": i} for i in search]))
    if sent is not None:
        state["budgeted_manager"] = SimpleNamespace(_meter=SimpleNamespace(sent=sent))
    if calls is not None:
        state["proposal_manager"] = SimpleNamespace(proposal_calls=calls)
    return state, limits


@pytest.mark.parametrize("case, why", [
    ("unmatched", "without a worker_started event"),
    ("missing", "event stream not read"),
    ("unreadable", "event stream not read"),
    ("no_record", "without an invalid proposal record"),
    ("valid_record", "without an invalid proposal record"),
    ("one_record_two_events", "without an invalid proposal record"),
    ("under_sent", "charged sends fewer"),
    ("no_meter", "charged sends fewer"),
])
def test_r3_complete_needs_every_meter_condition(tmp_path, case, why):
    events, search, calls, sent = [0, 1, 2], [0, 2], [_call(0, False), _call(1, True), _call(2, False)], 3
    path = None
    if case == "unmatched":
        events = [0, 1]
    elif case == "missing":
        path = tmp_path / "absent.jsonl"
    elif case == "unreadable":
        path = tmp_path / "bad.jsonl"
        path.write_text('{"event_type": "worker_started"\n')
    elif case == "no_record":
        calls = [_call(0, False), _call(2, False)]
        sent = 2
    elif case == "valid_record":
        calls[1] = _call(1, False)
    elif case == "one_record_two_events":
        path = tmp_path / "twice.jsonl"
        path.write_text("".join(json.dumps({"event_type": "worker_started",
                                            "trial_id": f"c-s1-trial-{i:03d}"}) + "\n"
                                for i in (0, 1, 1, 2)))
    elif case == "under_sent":
        sent = 2
    elif case == "no_meter":
        sent = None
    state, limits = _r3_state(search, calls, sent)
    out = E._worker_accounting(path or _events(tmp_path, events), state, limits)
    assert out["meters_agree"] is False
    assert any(why in reason for reason in out["disagreements"]), out["disagreements"]


def test_r3_production_manager_requires_call_records(tmp_path):
    state, limits = _r3_state([0], calls=None, sent=0)
    for _ in range(5):
        limits.manager_call()
    state["option_b_required"] = True  # no injected manager_factory: the production manager
    state["proposal_manager"] = SimpleNamespace()  # but it left no proposal_calls
    out = E._worker_accounting(_events(tmp_path, [0]), state, limits)
    assert out["meters_agree"] is False and out["proposal_manager"] == "option_b"
    assert any("left no call records" in r for r in out["disagreements"])
    # an injected (rehearsal) manager is named, not flagged for this
    state["option_b_required"] = False
    out = E._worker_accounting(_events(tmp_path, [0]), state, limits)
    assert out["meters_agree"] is True and out["proposal_manager"] == "injected"


def test_r3_baseline_agrees_and_revision_records_explain_repeated_synthetic(tmp_path):
    path = tmp_path / "events.jsonl"
    path.write_text("".join(json.dumps({"event_type": "worker_started",
                                        "trial_id": f"c-s1-trial-{i:03d}"}) + "\n"
                            for i in (0, 1, 1, 2)))
    calls = [_call(0, False), _call(1, True), _call(1, True), _call(2, False)]
    state, limits = _r3_state([0, 2], calls, sent=4)
    out = E._worker_accounting(path, state, limits)
    assert out["meters_agree"] is True and out["synthetic_budget_indices"] == [1, 1]


# ---------------------------------------------------------------- add. 76 N1: every attempt sealed

def test_n1_dropped_attempt_is_sealed_in_the_call_record():
    sink, chat = [], Chat([Msg(GOOD, "stop")], [])
    chat.lose_responses = 1
    bchat = P.OptionBChat(chat, sink, reservation=slack())
    with pytest.raises(TransportError):
        bchat.invoke(["m"])
    bchat.invoke(["m"])  # the harness's bounded transport retry
    rec, = sink
    assert rec["transport_attempts"] == 2 and len(rec["attempts"]) == 2
    lost, answered = rec["attempts"]
    assert bytes.fromhex(lost["wire"]) == bchat._tap.unanswered[0]
    assert lost["dropped"] is True and lost["status"] is None and lost["raw"] is None
    assert answered["status"] == 200 and answered["wire"] == rec["wire"]
    assert answered["raw"] == rec["response"]["raw"] and answered["dropped"] is False
    assert lost["wire_sha256"] == P.sha256(bytes.fromhex(lost["wire"])).hexdigest()
    assert bchat.take_unsealed() == []  # nothing is sealed twice


def test_n1_single_attempt_record_and_no_double_sealing():
    sink, chat = [], Chat([Msg(GOOD, "stop"), Msg(GOOD, "stop")], [])
    bchat = P.OptionBChat(chat, sink)
    bchat.invoke(["m"])
    bchat.invoke(["m"])
    assert [r["transport_attempts"] for r in sink] == [1, 1]
    assert [len(r["attempts"]) for r in sink] == [1, 1]


def test_n1_call_with_no_answer_is_sealed_by_the_manager(monkeypatch):
    sent = []

    def build(config, temperature, seed=None, **kw):
        c = Chat([Msg(GOOD, "stop")], sent)
        c.lose_responses = 1
        return c

    monkeypatch.setattr(lgm, "_build_chat_model", build)
    mgr, _ = _manager(monkeypatch, [])
    monkeypatch.setattr(lgm, "_build_chat_model", build)
    with pytest.raises(TransportError):
        mgr.propose_next_trial(_status(3), None, NODE)
    assert mgr.proposal_calls == []
    failed, = mgr.failed_call_attempts
    assert failed["budget_index"] == 3 and failed["transport_attempts"] == 1
    assert failed["attempts"][0]["dropped"] is True
    assert json.loads(bytes.fromhex(failed["attempts"][0]["wire"]))["max_tokens"] == 1024


def test_add83_reservation_refusal_sends_nothing_and_is_an_attempted_call(monkeypatch):
    from r1.c3.a4_campaign_runner import BudgetStop
    mgr, sent = _manager(monkeypatch, [Msg(GOOD, "stop"), Msg(GOOD, "stop")])
    ok = mgr.propose_next_trial(_status(0), None, NODE)
    assert ok.extra["llm_call"]["reservation"]["sends"] == 1
    res = mgr.send_reservation
    res.completed = P.CALLS  # add. 87 R12: only an exhausted call count is a BudgetStop
    with pytest.raises(BudgetStop, match="proposal_send_reservation"):
        mgr.propose_next_trial(_status(1), None, NODE)
    assert len(sent) == 1  # the refused call never reached the transport
    failed, = mgr.failed_call_attempts
    assert failed["transport_attempts"] == 0 and failed["answered"] is False
    assert failed["error"] == "BudgetStop" and failed["reservation"]["refusals"] == 1
    assert failed["refused_retry"] is False
    assert failed["reservation"]["last_refusal"] == "calls_exhausted"
    res.completed = 1  # restore the real count for the reconciliation
    s = P.call_summary(mgr.proposal_calls, mgr.failed_call_attempts, res.snapshot())
    assert (s["attempted_calls"], s["answered_calls"], s["refused_before_send"], s["sends"]) == (2, 1, 1, 1)
    assert s["refused_retries"] == 0


def test_r12_manager_seals_a_refused_retry_as_transport_loss(monkeypatch):
    """add. 87 R12: a refused retry (open_sends >= 1) is sealed and is not a BudgetStop."""
    from r1.c3.a4_campaign_runner import BudgetStop
    mgr, sent = _manager(monkeypatch, [Msg(GOOD, "stop")])
    res = mgr.send_reservation
    # call 1's first send already left and was lost: the next send of call 1 is its retry
    res.spent_ns, res.sends, res.open_sends = P.WORST_SEND_NS, 1, 1
    with pytest.raises(P.RefusedRetry) as info:
        mgr.propose_next_trial(_status(0), None, NODE)
    assert not isinstance(info.value, BudgetStop)
    assert sent == []  # the refused retry never reached the transport
    failed, = mgr.failed_call_attempts
    assert failed["error"] == "RefusedRetry" and failed["refused_retry"] is True
    snap = failed["reservation"]
    assert snap["refused_retries"] == 1 and snap["last_refusal"] == "retry"
    assert snap["open_sends"] == 0 and snap["completed"] == 1  # the call ended, worst case kept
    assert snap["spent_ns"] == P.WORST_SEND_NS and snap["within_budget"]


def test_r12_executor_maps_refused_retry_to_retryable_infrastructure_stop():
    import inspect
    from r1.c3 import b4f_executor as E
    src = inspect.getsource(E)
    clause = src.index("except P.RefusedRetry as exc:")
    budget = src.rindex("except R4.BudgetStop as exc:", 0, clause)
    assert clause - budget < 300  # the clause sits right after the arm's BudgetStop clause
    assert src.index("except Exception as exc:  # noqa: BLE001 - preserve every failure", clause) > clause
    body = src[clause:clause + 400]
    assert '"INFRASTRUCTURE_STOP", True, "transport_loss"' in body


def test_add83_manager_answered_calls_reconcile_with_the_reservation(monkeypatch):
    mgr, sent = _manager(monkeypatch, [Msg(GOOD, "stop"), Msg(GOOD, "length", y=1024), Msg("x", "stop")])
    for i in range(3):
        mgr.propose_next_trial(_status(i), None, NODE)
    s = P.call_summary(mgr.proposal_calls, mgr.failed_call_attempts, mgr.send_reservation.snapshot())
    assert (s["attempted_calls"], s["sends"], s["retries"], s["length"], s["invalid_proposals"]) == (3, 3, 0, 1, 2)
    assert s["reservation"]["completed"] == 3 and s["reservation"]["within_budget"]
    assert s["reservation"]["spent_ns"] == sum(P.send_cost_ns(c["prompt_tokens"], c["completion_tokens"])
                                               for c in mgr.proposal_calls)


# ------------------------- real-object finding (add. 79): SDK-raised length stop and HTTP status errors

class LengthFinishReasonError(Exception):
    """Same name as openai 2.36.0's: ``parse`` raises it after the response hooks have run."""


class InternalServerError(Exception):
    def __init__(self, status_code):
        super().__init__(f"Error code: {status_code}")
        self.status_code = status_code


class RaisingChat(Chat):
    """The schema path of the real stack: the reply bytes reach the response hooks, then the SDK
    raises (``LengthFinishReasonError`` for a length stop, a status error for a non-200 reply)."""

    def __init__(self, replies, sent, raise_with, status=200):
        super().__init__(replies, sent)
        self.raise_with, self.status = raise_with, status

    def invoke(self, messages, **kwargs):
        body = dict(messages=[dict(role="user", content=str(m)) for m in messages],
                    model="proposer.gguf", temperature=0.2, seed=7, **self.extra_body, **kwargs)
        self.sent.append(dict(self.extra_body, **kwargs))
        msg = self.replies.pop(0)
        http = self.client.root.http
        wire = json.dumps(body, separators=(",", ":"), ensure_ascii=False).encode()
        for hook in http.event_hooks["request"]:
            hook(Req(wire))
        for hook in http.event_hooks["response"]:
            hook(Resp(self.status, msg.raw))
        if self.raise_with is None:
            return msg
        raise self.raise_with()


def test_sdk_length_stop_is_an_invalid_call_from_the_raw_bytes():
    sink = []
    chat = P.OptionBChat(RaisingChat([Msg(GOOD, "length", y=1024)], [], LengthFinishReasonError), sink)
    out = chat.invoke(["m"])
    assert out.content == ""
    rec, = sink
    assert (rec["finish_reason"], rec["length"], rec["invalid_call"], rec["completion_tokens"]) == (
        "length", True, True, 1024)
    assert rec["transport_attempts"] == 1 and rec["attempts"][0]["status"] == 200


@pytest.mark.parametrize("msg", [
    Msg(GOOD, "stop", y=40),                 # the raw bytes do not say length
    Msg(GOOD, "length", y=1500),             # the limit was not enforced
    Msg(GOOD, "length", usage=False),        # no usage
])
def test_sdk_length_stop_must_be_proven_by_the_raw_bytes(msg):
    sink = []
    with pytest.raises(ValueError):
        P.OptionBChat(RaisingChat([msg], [], LengthFinishReasonError), sink).invoke(["m"])
    assert sink == []


def test_other_sdk_error_after_a_200_is_not_turned_into_an_invalid_call():
    sink = []
    with pytest.raises(KeyError):
        P.OptionBChat(RaisingChat([Msg(GOOD, "length", y=1024)], [], KeyError), sink).invoke(["m"])
    assert sink == []


def test_http_status_error_keeps_the_sdk_error_and_its_attempt():
    sink = []
    bad = Msg("", "stop", raw=b'{"error":{"code":503}}')
    chat = P.OptionBChat(RaisingChat([bad], [], lambda: InternalServerError(503), status=503), sink,
                         reservation=slack())
    with pytest.raises(InternalServerError):  # the harness classifies it server_5xx and retries
        chat.invoke(["m"])
    assert sink == []
    chat._inner.raise_with, chat._inner.status = None, 200
    chat._inner.replies.append(Msg(GOOD, "stop"))
    chat.invoke(["m"])  # the bounded transport retry
    rec, = sink
    assert [a["status"] for a in rec["attempts"]] == [503, 200]
    assert bytes.fromhex(rec["attempts"][0]["raw"]) == b'{"error":{"code":503}}'


def test_http_status_error_must_match_the_status_on_the_wire():
    sink = []
    bad = Msg("", "stop", raw=b'{"error":{"code":503}}')
    chat = P.OptionBChat(RaisingChat([bad], [], lambda: InternalServerError(500), status=503), sink)
    with pytest.raises(ValueError):
        chat.invoke(["m"])


def test_manager_sdk_length_stop_is_invalid_and_the_campaign_continues(monkeypatch):
    sent = []
    replies = [Msg(GOOD, "length", y=1024), Msg(GOOD, "stop")]

    def build(config, temperature, seed=None, **kw):
        head = replies[0]
        return RaisingChat(replies, sent, LengthFinishReasonError if head.response_metadata[
            "finish_reason"] == "length" else None)

    mgr, _ = _manager(monkeypatch, [])
    monkeypatch.setattr(lgm, "_build_chat_model", build)
    cut = mgr.propose_next_trial(_status(0), None, NODE)
    ok = mgr.propose_next_trial(_status(1), None, NODE)
    assert cut.extra["parse_failed"] and cut.objective == "" and cut.extra["llm_call"]["length"]
    assert ok.extra["structured_edit"]["new"] == "128"
    assert [c["invalid_proposal"] for c in mgr.proposal_calls] == [True, False]
    assert mgr.failed_call_attempts == []


def test_n3_guard_limit_must_be_an_int():
    with pytest.raises(ValueError):
        P.ingress_guard(b'{"max_tokens":128}', limit=128.0)
    with pytest.raises(ValueError):
        P.WireTap(limit=1024.0)
