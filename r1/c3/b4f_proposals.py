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

# add. 83 item 3: the joint prompt/decode bound, retries included (full-context reservation).
# Manager model of the priced quote (8h r3 quote.py), in integer nanoseconds per arm:
#   0.301912 n + 0.001358400 X + 0.028934645 Y      (n sends, X prompt, Y generated tokens)
CONTEXT = 32768           # proposer context per slot (x + y <= CONTEXT; bound in the server flags)
CALLS = 80                # matched manager-call cap per arm (20/80/80)
NS_PER_SEND = 301_912_000
NS_PER_PROMPT_TOKEN = 1_358_400
NS_PER_GENERATED_TOKEN = 28_934_645


def send_cost_ns(x, y):
    """Modelled manager time of one send with ``x`` prompt and ``y`` generated tokens."""
    return NS_PER_SEND + NS_PER_PROMPT_TOKEN * x + NS_PER_GENERATED_TOKEN * y


# Decode is dearer than prompt, so over {x + y <= CONTEXT, 0 <= y <= LIMIT} the maximum is at
# y = LIMIT, x = CONTEXT - LIMIT: any send costs at most WORST_SEND_NS, whether or not it is answered.
assert NS_PER_GENERATED_TOKEN > NS_PER_PROMPT_TOKEN
WORST_SEND_NS = send_cost_ns(CONTEXT - LIMIT, LIMIT)
# = quote.py manager(80, 80*32768 - 80*1024, 80*1024): X = 2,539,520, Y = 81,920 (the priced arm).
ARM_BUDGET_NS = CALLS * WORST_SEND_NS


def check(ok):
    if not ok:
        raise ValueError("invalid §4F proposal trace")


class RefusedRetry(BaseException):
    """add. 87 R12: the reservation refused a **retry** (``open_sends >= 1``) of a call in progress.

    The refusal is the transport loss that caused the retry, not a scientific budget end: the unit
    ends ``INFRASTRUCTURE_STOP`` (class ``transport_loss``, retry allowed within the existing attempt
    limits). A ``BaseException`` like ``BudgetStop``, so the harness's bounded retry cannot catch it
    and send again. Design residual (8h r3): in the low-slack window a transport loss costs a
    unit-level retry, not an in-call retry.
    """

    stop_class = "transport_loss"

    def __init__(self, snapshot):
        super().__init__("proposal_send_reservation refused a retry after a transport loss")
        self.snapshot = dict(snapshot)


class SendReservation:
    """Per-arm full-context reservation over every send, transport retries included (add. 83 item 3).

    Each send is charged ``WORST_SEND_NS`` before it may leave; an answered send is re-charged at its
    actual ``send_cost_ns(x, y)`` from the sealed usage (never more); an unanswered send keeps the
    worst case. A send is refused unless ``spent + WORST_SEND_NS * (CALLS - completed) <=
    ARM_BUDGET_NS`` and ``completed < CALLS``. Only ``completed >= CALLS`` is a scientific
    ``BudgetStop("proposal_send_reservation")``; a refused retry (``open_sends >= 1``) raises
    ``RefusedRetry`` (add. 87 R12). Invariant: ``spent + WORST_SEND_NS * (calls still to start) <=
    ARM_BUDGET_NS``, so the modelled manager time of all sends of the arm never exceeds the priced
    arm (X <= 2,539,520 and Y <= 81,920 in the linear model). A first send always fits; a retry
    needs slack left by earlier answered calls that cost less than the worst case.
    """

    def __init__(self):
        self.spent_ns = 0
        self.completed = 0  # calls that ended: answered, or abandoned with no answer
        self.sends = 0
        self.open_sends = 0  # sends of the call in progress
        self.refusals = 0
        self.refused_retries = 0  # add. 87 R12: refusals of a retry (transport loss)
        self.last_refusal = None  # None, "calls_exhausted" or "retry"

    def reserve(self):
        if self.completed >= CALLS:
            self.refusals += 1
            self.last_refusal = "calls_exhausted"
            from r1.c3.a4_campaign_runner import BudgetStop
            raise BudgetStop("proposal_send_reservation")
        if self.spent_ns + WORST_SEND_NS * (CALLS - self.completed) > ARM_BUDGET_NS:
            check(self.open_sends >= 1)  # the invariant: a first send always fits
            self.refusals += 1
            self.refused_retries += 1
            self.last_refusal = "retry"
            raise RefusedRetry(self.snapshot())
        self.spent_ns += WORST_SEND_NS
        self.sends += 1
        self.open_sends += 1

    def answered(self, x, y):
        check(self.open_sends >= 1 and type(x) is int and type(y) is int)
        check(x > 0 and 0 <= y <= LIMIT and x + y <= CONTEXT)
        self.spent_ns += send_cost_ns(x, y) - WORST_SEND_NS
        self.open_sends = 0
        self.completed += 1

    def abandoned(self):
        """The call ended without an answer: its sends stay charged at the worst case."""
        if self.open_sends:
            self.open_sends = 0
            self.completed += 1

    def snapshot(self):
        return dict(spent_ns=self.spent_ns, completed=self.completed, sends=self.sends,
                    open_sends=self.open_sends, refusals=self.refusals,
                    refused_retries=self.refused_retries, last_refusal=self.last_refusal,
                    worst_send_ns=WORST_SEND_NS, arm_budget_ns=ARM_BUDGET_NS,
                    within_budget=self.spent_ns + WORST_SEND_NS * max(0, CALLS - self.completed
                                                                      - (1 if self.open_sends else 0))
                    <= ARM_BUDGET_NS)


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
    # 0 <= y as in the live client (OptionBChat); a length stop has y > 0 by construction
    check(type(x) is int and type(y) is int and x > 0 and 0 <= y <= LIMIT and x+y <= CONTEXT)
    check(reason != "length" or y > 0)
    check(usage.get("total_tokens", x+y) == x+y)
    text = choice["message"]["content"]
    check(type(text) is str)
    edit = None if reason == "length" else validate(text)
    return edit, dict(prompt=x, generated=y, length=reason == "length", invalid=edit is None,
                      request_sha256=sha256(wire).hexdigest())


def _replay_attempts(attempts, answered_wire=None, answered_raw=None):
    """Every sealed send of one call: 1,024 on the wire; only the last may be answered (200)."""
    check(isinstance(attempts, list))
    for k, a in enumerate(attempts):
        check(isinstance(a, dict))
        ingress_guard(bytes.fromhex(a["wire"]), LIMIT)
        last = k == len(attempts) - 1
        if answered_wire is not None and last:
            check(a["status"] == 200 and a["wire"] == answered_wire and a["raw"] == answered_raw)
        else:
            check(a["status"] != 200)  # no free retry after an answer, a length stop included
    return len(attempts)


def replay(rows, render, validate, expected_calls, expected_seal, failed=()):
    """Recompute blinded per-campaign counters from the sealed ordered raw stream.

    Add. 83 item 3: the 1,024 limit is re-checked on every sealed send (retries included); a length
    stop yields no edit and no worker; rates use the r5 denominator (answered + failed calls); the
    joint prompt/decode bound is recomputed from the sends (``spent_ns <= ARM_BUDGET_NS``).
    """
    failed = list(failed)
    check(type(expected_calls) is int and 0 <= expected_calls and len(rows) == expected_calls)
    attempted = expected_calls + len(failed)
    check(attempted <= CALLS)
    chain = sha256(b"b4f-option-b-v1")
    totals = dict(prompt=0, generated=0, length=0, invalid=0)
    sends, spent = 0, 0
    for i, row in enumerate(rows):
        check(type(row["index"]) is int and row["index"] == i)
        wire = bytes.fromhex(row["wire"])
        edit, counts = consume(render(i), wire, row["response"], validate)
        check(row["edit"] == edit)
        if edit is None:
            check(row["worker"] is False)
        n = 1 if "attempts" not in row else _replay_attempts(row["attempts"], row["wire"],
                                                             row["response"]["raw"])
        sends += n
        spent += (n - 1) * WORST_SEND_NS + send_cost_ns(counts["prompt"], counts["generated"])
        for key in totals:
            totals[key] += counts[key]
        chain.update(sha256(json.dumps(row, sort_keys=True, allow_nan=False).encode()).digest())
    check(chain.hexdigest() == expected_seal)
    for f in failed:
        n = _replay_attempts(f["attempts"])
        check(int(f["transport_attempts"]) == n)
        sends += n
        spent += n * WORST_SEND_NS
    check(spent <= ARM_BUDGET_NS)
    return dict(totals, calls=expected_calls, attempted_calls=attempted, failed_calls=len(failed),
                sends=sends, retries=sends - expected_calls - sum(1 for f in failed if f["attempts"]),
                spent_ns=spent, arm_budget_ns=ARM_BUDGET_NS,
                **{k+"_rate": totals[k]/attempted if attempted else None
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
        # add. 83 item 3: when set (by OptionBChat), each send needs one permit, granted only after
        # the send was reserved; an SDK-internal resend without a permit is refused before the socket.
        self.permits = None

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
            check(self.permits is None or self.permits > 0)
            ingress_guard(wire, self.limit)
        except ValueError as exc:
            self.refused = self.refused or repr(exc)
            raise
        if self.permits is not None:
            self.permits -= 1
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

    def __init__(self, inner, sink, *, tap=None, attach=None, reservation=None):
        self._tap = tap if tap is not None else WireTap()
        self._tap.permits = 0  # add. 83 item 3: every send needs a reservation first
        self._reservation = reservation if reservation is not None else SendReservation()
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
        self._reservation.reserve()  # BudgetStop before anything is sent when it does not fit
        tap.permits = 1
        try:
            response = self._inner.invoke(messages, **kwargs)
        except Exception as exc:
            tap.permits = 0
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
        tap.permits = 0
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
        self._reservation.answered(x, y)  # x + y <= CONTEXT, else the call is refused here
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
            self.send_reservation = SendReservation()  # add. 83 item 3: one per arm (manager)

        def _resolve_llm(self, seed=None):
            check(self._injected_llm is None)
            chat = OptionBChat(super()._resolve_llm(seed=seed), self.option_b_responses,
                               reservation=self.send_reservation)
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
            except BaseException as exc:  # BudgetStop (the send reservation) is a BaseException
                # N1: a call with no answered attempt leaves no call record; seal what was sent.
                answered = len(self.option_b_responses) > start
                lost = [a for chat in self._option_b_chats[chats:] for a in chat.take_unsealed()]
                self.send_reservation.abandoned()
                if lost or not answered:
                    self.failed_call_attempts.append(dict(
                        budget_index=int(status.budget_index),
                        revision=revision_feedback is not None,
                        error=type(exc).__name__, transport_attempts=len(lost), attempts=lost,
                        answered=answered, refused_retry=isinstance(exc, RefusedRetry),
                        reservation=self.send_reservation.snapshot()))
                raise
            responses = self.option_b_responses[start:]
            check(len(responses) == 1)
            record = dict(responses[0], budget_index=int(status.budget_index),
                          revision=revision_feedback is not None, index=len(self.proposal_calls),
                          reservation=self.send_reservation.snapshot())
            record["invalid_proposal"] = record["invalid_call"] or _manager_invalid(proposal)
            self.proposal_calls.append(record)
            return apply_call_record(proposal, record)

    _MANAGER_CLASS.append(B4FOptionBManager)
    return B4FOptionBManager


def option_b_manager(manifest, seed, repetition):
    """Drop-in for ``r1.c3.d3.adapter._manager`` with the same frozen settings."""
    return manager_class()(model=manifest.proposer_id(), temperature=manifest.temperature,
                           repetition=int(repetition), proposal_schema=manifest.proposal_schema)


DENOMINATOR = "attempted proposal calls (answered + failed); prediction r5 §2"


def _sends(record):
    attempts = record.get("attempts")
    if isinstance(attempts, list):
        check(int(record.get("transport_attempts", len(attempts))) == len(attempts))
        return attempts
    return None


def call_summary(calls, failed=(), reservation=None):
    """Per-arm (blinded) accounting with the r5 denominator: **all attempted proposal calls**.

    attempted = answered + failed. A failed call got no answer: a transport loss or an HTTP error
    after the bounded retries, or a send refused by the reservation (0 sends). Sends are transport
    attempts; retries are sends beyond the first of a call. Length stops and all invalid proposals
    (a length stop counted once) are divided separately by the attempted calls; rates are
    undefined (None) at 0 attempted calls. Every answered call must carry integer usage: missing
    usage raises, so nothing can be certified from it (add. 83 item 3).
    """
    calls, failed = list(calls), list(failed)
    for c in calls:
        check(type(c.get("prompt_tokens")) is int and type(c.get("completion_tokens")) is int)
        check(c["prompt_tokens"] > 0 and 0 <= c["completion_tokens"] <= LIMIT)
        check(c.get("max_tokens", LIMIT) == LIMIT)
    answered, n_failed = len(calls), len(failed)
    attempted = answered + n_failed
    sends = [int(c.get("transport_attempts", 1)) for c in calls]
    failed_sends = [int(f["transport_attempts"]) for f in failed]
    check(all(s >= 1 for s in sends) and all(s >= 0 for s in failed_sends))
    all_attempts = [a for r in calls + failed for a in (_sends(r) or [])]
    summary = dict(
        limit=LIMIT, denominator=DENOMINATOR,
        attempted_calls=attempted, answered_calls=answered, failed_calls=n_failed,
        calls=answered,  # kept for older readers: answered calls
        sends=sum(sends) + sum(failed_sends),
        retries=sum(s - 1 for s in sends) + sum(max(0, s - 1) for s in failed_sends),
        failed_call_sends=sum(failed_sends),
        refused_before_send=sum(1 for s in failed_sends if s == 0),
        refused_retries=sum(1 for f in failed if f.get("refused_retry")),
        http_error_sends=sum(1 for a in all_attempts if a.get("status") not in (None, 200)),
        dropped_sends=sum(1 for a in all_attempts if a.get("dropped")),
        prompt_tokens=sum(c["prompt_tokens"] for c in calls),
        generated_tokens=sum(c["completion_tokens"] for c in calls),
        length=sum(bool(c["length"]) for c in calls),
        invalid=sum(bool(c["invalid_call"]) for c in calls),
        invalid_proposals=sum(bool(c["invalid_proposal"]) for c in calls),
        revisions=sum(bool(c["revision"]) for c in calls),
        usage_complete=True)
    summary.update(length_rate=summary["length"]/attempted if attempted else None,
                   invalid_rate=summary["invalid"]/attempted if attempted else None,
                   invalid_proposal_rate=summary["invalid_proposals"]/attempted if attempted else None,
                   failed_call_rate=n_failed/attempted if attempted else None,
                   records_sha256=sha256(json.dumps(calls, sort_keys=True,
                                                    allow_nan=False).encode()).hexdigest(),
                   failed_records_sha256=sha256(json.dumps(failed, sort_keys=True,
                                                           allow_nan=False).encode()).hexdigest())
    if reservation is not None:
        # every send was reserved (a reservation may exceed the sends when nothing left the client)
        check(reservation["sends"] >= summary["sends"] and reservation["within_budget"] is True)
        # a call refused by the reservation before any send never opened, so it never completed
        check(reservation["open_sends"] == 0
              and reservation["completed"] == attempted - summary["refused_before_send"])
        summary["reservation"] = dict(reservation)
    return summary
