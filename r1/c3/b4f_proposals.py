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
    check(type(wire) is bytes and limit in (LIMIT, 128))
    body = json.loads(wire, object_pairs_hook=_unique, parse_constant=_no_constant)
    check(isinstance(body, dict) and [key for key in body if key in LIMIT_KEYS] == ["max_tokens"])
    check(type(body["max_tokens"]) is int and body["max_tokens"] == limit)
    return body


def admit(wire, expected):
    """Compare exact bytes to an independently rendered request at server ingress."""
    check(type(wire) is bytes and wire == serialize(expected))
    ingress_guard(wire)


def consume(template, wire, response, validate):
    """Return no executable content for length, including parseable prefixes."""
    admit(wire, template)
    check(response["status"] == 200 and response["body_truncated"] is False)
    body = response["json"]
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

    def __init__(self, inner, sink):
        self._inner = limit_chat_model(inner)
        self._sink = sink

    def invoke(self, messages, **kwargs):
        check(not kwargs.keys() & LIMIT_KEYS)
        response = self._inner.invoke(messages, **kwargs)
        reason, x, y = _usage(response)
        check(type(x) is int and type(y) is int and x > 0 and 0 <= y <= LIMIT)
        invalid = reason != "stop"
        self._sink.append(dict(finish_reason=reason, max_tokens=LIMIT, prompt_tokens=x,
                               completion_tokens=y, length=reason == "length", invalid_call=invalid))
        return response.model_copy(update={"content": ""}) if invalid else response

    def __getattr__(self, name):
        if name.startswith("__") or name in ("_inner", "_sink"):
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

        def _resolve_llm(self, seed=None):
            check(self._injected_llm is None)
            return OptionBChat(super()._resolve_llm(seed=seed), self.option_b_responses)

        def propose_next_trial(self, status, memory_context, node_spec, *,
                               revision_feedback=None, revision_attempt=None):
            start = len(self.option_b_responses)
            proposal = super().propose_next_trial(
                status, memory_context, node_spec,
                revision_feedback=revision_feedback, revision_attempt=revision_attempt)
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
