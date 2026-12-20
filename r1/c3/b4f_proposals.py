"""§4F option (b) for study proposals only: the CPU trace contract and the live proposer client.

Scope of the 1,024 limit: every study proposal request of the four arms, including E1 revisions,
sent through ``option_b_manager``. Conformance calls keep 128 (``b4f_ada8h``); refits and the
controller keep the frozen 4,096. Nothing here opens a transport on import.
"""
from collections.abc import Mapping
from dataclasses import replace
from hashlib import sha256
import json

LIMIT = 1024
LIMIT_KEYS = frozenset({"max_tokens", "max_completion_tokens", "n_predict", "max_new_tokens"})


def check(ok):
    if not ok:
        raise ValueError("invalid §4F proposal trace")


def serialize(template):
    """Use the frozen request fields except for the proposal limit."""
    check(type(template) is dict and template.get("max_tokens") == 4096)
    check(not template.keys() & {"max_completion_tokens", "n_predict", "max_new_tokens"})
    check(template.get("stream", False) is False and template.get("n", 1) == 1)
    return json.dumps(dict(template, max_tokens=LIMIT), allow_nan=False).encode()


def _unique(pairs):
    check(len({key for key, _ in pairs}) == len(pairs))
    return dict(pairs)


def _no_constant(name):
    raise ValueError(f"non-finite JSON constant {name}")


def ingress_guard(wire, limit=LIMIT):
    """Server-ingress check on the exact request bytes (addendum 71 B1).

    Refuses: no cap; a cap field other than ``max_tokens``; more than one cap field; a cap that is
    not the integer ``limit``; duplicate keys at any depth; non-finite constants. ``limit`` is
    1,024 for study proposals and 128 for conformance calls.
    """
    check(type(wire) is bytes and type(limit) is int and limit in (LIMIT, 128))
    body = json.loads(wire, object_pairs_hook=_unique, parse_constant=_no_constant)
    check(isinstance(body, dict) and [key for key in body if key in LIMIT_KEYS] == ["max_tokens"])
    check(type(body["max_tokens"]) is int and body["max_tokens"] == limit)
    return body


def _strict(raw):
    """Strict JSON: unique keys at every depth, no non-finite constants."""
    check(type(raw) is bytes)
    return json.loads(raw, object_pairs_hook=_unique, parse_constant=_no_constant)


def _same(a, b):
    """Type-exact structural equality (``1``, ``1.0`` and ``True`` differ)."""
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if type(a) is list:
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    return a == b


def admit(wire, expected):
    """Check the exact sent bytes against an independently rendered request (add. 71 B2).

    ``wire`` is what the transport sent (sealed byte for byte). The pinned transport (httpx 0.28.1
    through the OpenAI SDK) chooses its own separators and key order, so the comparison with the
    independent render is type-exact on the strictly parsed body, after the ingress guard.
    """
    rendered = _strict(serialize(expected))
    ingress_guard(wire)
    check(_same(_strict(wire), rendered))


def consume(template, wire, response, validate):
    """Return no executable content for length, including parseable prefixes.

    ``response`` is the sealed exchange ``{"status": int, "raw": hex}``; the raw response body bytes
    are parsed here, never taken from a recorder's parsed copy.
    """
    admit(wire, template)
    check(type(response) is dict and set(response) == {"status", "raw"})
    check(type(response["status"]) is int and response["status"] == 200)
    body = _strict(bytes.fromhex(response["raw"]))
    choice, = body["choices"]
    reason = choice["finish_reason"]
    check(reason in ("stop", "length"))
    usage = body["usage"]
    x, y = usage["prompt_tokens"], usage["completion_tokens"]
    check(type(x) is int and type(y) is int and x > 0 and 0 < y <= LIMIT and x+y <= 32768)
    check(usage.get("total_tokens", x+y) == x+y)
    text = choice["message"]["content"]
    check(type(text) is str)
    edit = None if reason == "length" else validate(text)
    return edit, dict(prompt=x, generated=y, length=reason == "length", invalid=edit is None,
                      request_sha256=sha256(wire).hexdigest())


def replay(rows, render, validate, expected_calls, expected_seal):
    """Recompute blinded per-campaign counters from the sealed ordered raw stream."""
    check(type(expected_calls) is int and 0 <= expected_calls <= 80 and len(rows) == expected_calls)
    chain = sha256(b"b4f-option-b-v1")
    totals = dict(prompt=0, generated=0, length=0, invalid=0)
    for i, row in enumerate(rows):
        check(type(row["index"]) is int and row["index"] == i)
        wire = bytes.fromhex(row["wire"])
        edit, counts = consume(render(i), wire, row["response"], validate)
        check(row["edit"] == edit)
        if edit is None:
            check(row["worker"] is False)
        for key in totals:
            totals[key] += counts[key]
        chain.update(sha256(json.dumps(row, sort_keys=True, allow_nan=False).encode()).digest())
    check(chain.hexdigest() == expected_seal)
    return dict(totals, calls=expected_calls,
                **{k+"_rate": totals[k]/expected_calls if expected_calls else None
                   for k in ("length", "invalid")})


# ---------------------------------------------------------------------------
# Live client (compute/20261219-75 addendum 68 item 1). Inactive until launch.
# ---------------------------------------------------------------------------

def limit_chat_model(llm):
    """Copy an OpenAI-compatible proposer client so every request body carries ``max_tokens: 1024``.

    The limit rides in ``extra_body``, which the OpenAI SDK merges verbatim into the JSON body of
    every request (transport retries included), so the wire key is ``max_tokens`` whatever name the
    installed langchain-openai gives its own field. Any other limit already present is refused.
    """
    check(callable(getattr(llm, "model_copy", None)))
    check(getattr(llm, "max_tokens", None) is None)
    check(getattr(llm, "max_completion_tokens", None) is None)
    extra = getattr(llm, "model_kwargs", None) or {}
    body = getattr(llm, "extra_body", None) or {}
    check(isinstance(extra, Mapping) and isinstance(body, Mapping)
          and not (set(extra) | set(body)) & LIMIT_KEYS)
    limited = llm.model_copy(update={"extra_body": dict(body, max_tokens=LIMIT)})
    check(limited.extra_body.get("max_tokens") == LIMIT and getattr(limited, "max_tokens", None) is None)
    return limited


class WireTap:
    """httpx event hooks on the proposer transport (add. 71 B2).

    ``on_request`` runs the ingress guard on the exact body bytes before httpx sends them; a refusal
    raises, so the request is never sent, and latches ``refused``. ``on_response`` reads and keeps the
    complete raw response body bytes. One request in flight at a time (the harness sets
    ``max_retries=0``; its own transport retry calls ``invoke`` again).
    """

    def __init__(self, limit=LIMIT):
        check(type(limit) is int and limit in (LIMIT, 128))
        self.limit = limit
        self.exchanges = []
        self.unanswered = []  # sent bytes of transport attempts that got no response
        # Every attempt that passed the guard and was handed to the transport, in order (N1):
        # {"wire", "status", "raw", "dropped"}; status/raw stay None for a dropped attempt.
        self.attempts = []
        self.pending = None
        self.refused = None

    def abandon(self):
        """After a transport error: keep the sent bytes of an unanswered attempt, clear the slot."""
        if self.pending is not None:
            self.unanswered.append(self.pending)
            self.attempts[-1]["dropped"] = True
            self.pending = None

    def on_request(self, request):
        wire = request.content
        try:
            check(self.pending is None and type(wire) is bytes)
            ingress_guard(wire, self.limit)
        except ValueError as exc:
            self.refused = self.refused or repr(exc)
            raise
        self.pending = wire
        self.attempts.append(dict(wire=wire, status=None, raw=None, dropped=False))

    def on_response(self, response):
        check(self.pending is not None)
        raw = response.read()
        check(type(raw) is bytes)
        self.exchanges.append(dict(wire=self.pending, status=int(response.status_code), raw=raw))
        self.attempts[-1].update(status=int(response.status_code), raw=raw)
        self.pending = None


def seal_attempt(attempt):
    """The sealed JSON form of one transport attempt: exact bytes as hex plus their digests."""
    wire, raw = attempt["wire"], attempt["raw"]
    return dict(wire=wire.hex(), wire_sha256=sha256(wire).hexdigest(), status=attempt["status"],
                raw=None if raw is None else raw.hex(),
                raw_sha256=None if raw is None else sha256(raw).hexdigest(),
                dropped=bool(attempt["dropped"]))


def tap_client(llm, tap):
    """Copy ``llm`` so its OpenAI client sends through a fresh httpx client carrying ``tap``.

    A fresh client (never the shared default) so no other model in the process is tapped. The
    attachment is checked on every call by ``OptionBChat``: a call that leaves no tapped exchange
    raises, so a wrong attachment fails closed.
    """
    import httpx  # pinned 0.28.1 (harness uv.lock); imported only on the live path

    hx = httpx.Client(event_hooks={"request": [tap.on_request], "response": [tap.on_response]})
    root = llm.root_client.copy(http_client=hx)
    return llm.model_copy(update={"root_client": root, "client": root.chat.completions})


def _status_of(exc):
    """The HTTP status an SDK status error carries (``openai.APIStatusError.status_code``)."""
    code = getattr(exc, "status_code", None)
    if not isinstance(code, int):
        code = getattr(getattr(exc, "response", None), "status_code", None)
    return code if isinstance(code, int) else None


def _is_length_stop(exc):
    """openai 2.36.0 ``LengthFinishReasonError`` (raised by ``parse`` on a length stop)."""
    return any(cls.__name__ == "LengthFinishReasonError" for cls in type(exc).__mro__)


class _LengthStopMessage:
    """The invalid-call message for a length stop the SDK refused to parse.

    Built only from the sealed raw response bytes: no content (the frozen parser can never see a
    partial prefix), and the finish reason and token usage exactly as the server sent them.
    """

    def __init__(self, reason, x, y):
        self.content = ""
        self.response_metadata = {"finish_reason": reason,
                                  "token_usage": {"prompt_tokens": x, "completion_tokens": y,
                                                  "total_tokens": x + y}}
        self.usage_metadata = {"input_tokens": x, "output_tokens": y, "total_tokens": x + y}

    def model_copy(self, update):
        check(set(update) == {"content"} and update["content"] == "")
        return self


def _length_stop_message(raw):
    body = _strict(raw)
    check(type(body) is dict and type(body.get("choices")) is list and len(body["choices"]) == 1)
    choice, usage = body["choices"][0], body.get("usage")
    check(type(choice) is dict and choice.get("finish_reason") == "length" and type(usage) is dict)
    x, y = usage.get("prompt_tokens"), usage.get("completion_tokens")
    check(type(x) is int and type(y) is int)
    return _LengthStopMessage("length", x, y)


def _usage(response):
    meta = getattr(response, "response_metadata", None) or {}
    usage = meta.get("token_usage") or {}
    x, y = usage.get("prompt_tokens"), usage.get("completion_tokens")
    if x is None or y is None:
        alt = getattr(response, "usage_metadata", None) or {}
        x, y = alt.get("input_tokens"), alt.get("output_tokens")
    return meta.get("finish_reason"), x, y


class OptionBChat:
    """Proposal client: 1,024 at serialisation; a non-``stop`` ending returns no content.

    A ``length`` ending (or any other non-``stop`` ending) is an invalid call: the returned message
    has empty content, so the frozen parser can never recover a partial JSON prefix. A response
    without usage, or one that generated more than 1,024 tokens, means the limit was not enforced on
    the wire and raises before anything reaches the parser.
    """

    def __init__(self, inner, sink, *, tap=None, attach=None):
        self._tap = tap if tap is not None else WireTap()
        self._inner = (attach or tap_client)(limit_chat_model(inner), self._tap)
        self._sink = sink
        self._sealed = 0  # attempts already sealed into a call record

    def take_unsealed(self):
        """Seal and return every attempt not yet in a call record (add. 76 N1)."""
        attempts = self._tap.attempts[self._sealed:]
        self._sealed = len(self._tap.attempts)
        return [seal_attempt(a) for a in attempts]

    def invoke(self, messages, **kwargs):
        check(not kwargs.keys() & LIMIT_KEYS)
        tap, start = self._tap, len(self._tap.exchanges)
        try:
            response = self._inner.invoke(messages, **kwargs)
        except Exception as exc:
            if tap.refused:  # the SDK may wrap the hook's refusal; never let it look like transport
                raise ValueError(f"§4F ingress guard refused the request: {tap.refused}") from exc
            tap.abandon()  # a transport failure; the harness's bounded retry may call invoke again
            answered = tap.exchanges[start:]
            if not answered:
                raise
            check(len(answered) == 1)
            sent, = answered
            if sent["status"] != 200:
                # An HTTP error status (e.g. 503): the SDK raised its own status error. Re-raise it
                # unchanged so the harness classifies it (server_5xx) and logs the true type; the
                # attempt (wire, status, raw bytes) stays in ``tap.attempts`` for the call record.
                check(_status_of(exc) == sent["status"])
                raise
            if not _is_length_stop(exc):
                raise
            # Schema path: langchain-openai sends ``response_format`` through the SDK's ``parse``,
            # which raises LengthFinishReasonError on ``finish_reason == "length"`` before any
            # message exists. Option (b) makes that an invalid call, decided from the raw bytes.
            response = _length_stop_message(sent["raw"])
        new = tap.exchanges[start:]
        check(tap.refused is None and tap.pending is None and len(new) == 1)
        sent, = new
        check(sent["status"] == 200)
        body = _strict(sent["raw"])
        check(type(body) is dict and type(body.get("choices")) is list and len(body["choices"]) == 1)
        choice, usage = body["choices"][0], body.get("usage")
        check(type(choice) is dict and type(usage) is dict)
        reason, x, y = _usage(response)
        # the parsed message must be the one in the raw bytes that were received
        check(reason == choice.get("finish_reason") and _same(x, usage.get("prompt_tokens"))
              and _same(y, usage.get("completion_tokens")))
        check(type(x) is int and type(y) is int and x > 0 and 0 <= y <= LIMIT)
        invalid = reason != "stop"
        # every transport attempt of this call, failed ones first, the answered one last (N1)
        attempts = self.take_unsealed()
        check(attempts and attempts[-1]["wire"] == sent["wire"].hex()
              and attempts[-1]["raw"] == sent["raw"].hex() and attempts[-1]["status"] == 200
              and all(a["status"] != 200 for a in attempts[:-1]))
        self._sink.append(dict(finish_reason=reason, max_tokens=LIMIT, prompt_tokens=x,
                               completion_tokens=y, length=reason == "length", invalid_call=invalid,
                               request_sha256=sha256(sent["wire"]).hexdigest(),
                               response_sha256=sha256(sent["raw"]).hexdigest(),
                               wire=sent["wire"].hex(),
                               response=dict(status=sent["status"], raw=sent["raw"].hex()),
                               transport_attempts=len(attempts), attempts=attempts))
        return response.model_copy(update={"content": ""}) if invalid else response

    def __getattr__(self, name):
        if name.startswith("__") or name in ("_inner", "_sink", "_tap"):
            raise AttributeError(name)
        return getattr(self._inner, name)


def apply_call_record(proposal, record):
    """Bind the call record into ``extra.llm_call``; an invalid call becomes a parse failure."""
    llm = dict(proposal.extra.get("llm_call") or {}, **record)
    extra = dict(proposal.extra, llm_call=llm)
    if not record["invalid_call"]:
        return replace(proposal, extra=extra)
    for key in ("structured_edit", "deterministic_patch", "inactive_key"):
        extra.pop(key, None)
    extra.update(parse_failed=True, proposal_precondition_failed=True,
                 option_b_invalid=str(record["finish_reason"]))
    return replace(proposal, objective="", extra=extra)


def _manager_invalid(proposal):
    """Invalid at the manager: unparseable, or no usable structured edit (no worker can run)."""
    extra = proposal.extra
    return bool(extra.get("parse_failed") or extra.get("proposal_precondition_failed"))


_MANAGER_CLASS = []


def manager_class():
    """The harness ``LangGraphManager`` with the option-(b) client (harness imported lazily)."""
    if _MANAGER_CLASS:
        return _MANAGER_CLASS[0]
    from autoresearch.manager.langgraph_manager import LangGraphManager

    class B4FOptionBManager(LangGraphManager):
        option_b_limit = LIMIT

        def __init__(self, *args, **kwargs):
            check(kwargs.get("llm") is None and not args)
            super().__init__(*args, **kwargs)
            self.option_b_responses = []
            self.proposal_calls = []
            self.failed_call_attempts = []  # sealed attempts of calls that never got an answer
            self._option_b_chats = []

        def _resolve_llm(self, seed=None):
            check(self._injected_llm is None)
            chat = OptionBChat(super()._resolve_llm(seed=seed), self.option_b_responses)
            self._option_b_chats.append(chat)
            return chat

        def propose_next_trial(self, status, memory_context, node_spec, *,
                               revision_feedback=None, revision_attempt=None):
            start = len(self.option_b_responses)
            chats = len(self._option_b_chats)
            try:
                proposal = super().propose_next_trial(
                    status, memory_context, node_spec,
                    revision_feedback=revision_feedback, revision_attempt=revision_attempt)
            except Exception as exc:
                # N1: a call with no answered attempt leaves no call record; seal what was sent.
                lost = [a for chat in self._option_b_chats[chats:] for a in chat.take_unsealed()]
                if lost:
                    self.failed_call_attempts.append(dict(
                        budget_index=int(status.budget_index),
                        revision=revision_feedback is not None,
                        error=type(exc).__name__, transport_attempts=len(lost), attempts=lost))
                raise
            responses = self.option_b_responses[start:]
            check(len(responses) == 1)
            record = dict(responses[0], budget_index=int(status.budget_index),
                          revision=revision_feedback is not None, index=len(self.proposal_calls))
            record["invalid_proposal"] = record["invalid_call"] or _manager_invalid(proposal)
            self.proposal_calls.append(record)
            return apply_call_record(proposal, record)

    _MANAGER_CLASS.append(B4FOptionBManager)
    return B4FOptionBManager


def option_b_manager(manifest, seed, repetition):
    """Drop-in for ``r1.c3.d3.adapter._manager`` with the same frozen settings."""
    return manager_class()(model=manifest.proposer_id(), temperature=manifest.temperature,
                           repetition=int(repetition), proposal_schema=manifest.proposal_schema)


def call_summary(calls):
    """Per-arm token use, length and invalid rates with explicit denominators (no outcomes)."""
    n = len(calls)
    summary = dict(limit=LIMIT, denominator="proposal calls answered by the proposer", calls=n,
                   prompt_tokens=sum(c["prompt_tokens"] for c in calls),
                   generated_tokens=sum(c["completion_tokens"] for c in calls),
                   length=sum(bool(c["length"]) for c in calls),
                   invalid=sum(bool(c["invalid_call"]) for c in calls),
                   invalid_proposals=sum(bool(c["invalid_proposal"]) for c in calls),
                   revisions=sum(bool(c["revision"]) for c in calls))
    summary.update(length_rate=summary["length"]/n if n else None,
                   invalid_rate=summary["invalid"]/n if n else None,
                   invalid_proposal_rate=summary["invalid_proposals"]/n if n else None,
                   records_sha256=sha256(json.dumps(list(calls), sort_keys=True,
                                                    allow_nan=False).encode()).hexdigest())
    return summary
