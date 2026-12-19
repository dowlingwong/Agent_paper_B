"""Local -80 addendum 19: independent CPU checks of the §4F option-(b) proposal contract.

Reviewed bytes: r1/c3/b4f_proposals.py at bf8522c1a (SHA-256 4bd4224b...). Fixtures here are
written independently of Compute's r1/tests/test_b4f_proposals.py. Synthetic data only: no
model, server, GPU, study data or protected read.
"""
from hashlib import sha256
import json

import pytest

from r1.c3 import b4f_proposals as p

PROMPT = 2000


def tmpl(i=0, **extra):
    base = {"messages": [{"role": "user", "content": f"call {i}"}], "seed": 7 + i,
            "temperature": 0.7, "cache_prompt": False, "max_tokens": 4096}
    base.update(extra)
    return base


def response(reason="stop", generated=50, content='{"edit": 1}', prompt=PROMPT, **over):
    usage = {"prompt_tokens": prompt, "completion_tokens": generated}
    usage.update(over.pop("usage_extra", {}))
    body = {"choices": [{"index": 0, "finish_reason": reason,
                         "message": {"role": "assistant", "content": content}}],
            "usage": usage}
    out = {"status": 200, "body_truncated": False, "json": body}
    out.update(over)
    return out


class Validator:
    """Records every parse; returns an edit for '{"edit": n}' and None otherwise."""

    def __init__(self):
        self.calls = []

    def __call__(self, text):
        self.calls.append(text)
        try:
            obj = json.loads(text)
        except ValueError:
            return None
        return obj if isinstance(obj, dict) and "edit" in obj else None


def chain(rows):
    h = sha256(b"b4f-option-b-v1")
    for r in rows:
        h.update(sha256(json.dumps(r, sort_keys=True, allow_nan=False).encode()).digest())
    return h.hexdigest()


def make_row(i, resp, edit, worker):
    return {"index": i, "wire": p.serialize(tmpl(i)).hex(), "response": resp, "edit": edit,
            "worker": worker}


# 1. The limit at serialisation -------------------------------------------------------------

def test_limit_constant_and_serialised_cap():
    assert p.LIMIT == 1024
    wire = p.serialize(tmpl())
    assert json.loads(wire)["max_tokens"] == 1024
    # every other frozen field survives byte-for-byte
    body = json.loads(wire)
    assert {k: v for k, v in body.items() if k != "max_tokens"} == \
        {k: v for k, v in tmpl().items() if k != "max_tokens"}


@pytest.mark.parametrize("bad", [
    tmpl(max_tokens=1024), tmpl(max_tokens=4095), tmpl(max_tokens=None),
    {k: v for k, v in tmpl().items() if k != "max_tokens"},
    tmpl(max_completion_tokens=1024), tmpl(n_predict=1024), tmpl(max_new_tokens=1024),
    tmpl(stream=True), tmpl(n=2), [("max_tokens", 4096)], None,
])
def test_serialise_refuses_non_frozen_templates(bad):
    with pytest.raises(ValueError):
        p.serialize(bad)


def test_serialise_does_not_mutate_template():
    t = tmpl()
    p.serialize(t)
    assert t["max_tokens"] == 4096


# 2. The limit at admission ------------------------------------------------------------------

def test_admit_exact_bytes():
    p.admit(p.serialize(tmpl(3)), tmpl(3))


@pytest.mark.parametrize("mutate", [
    lambda w: w.decode(),                                               # not bytes
    lambda w: w.replace(b'"max_tokens": 1024', b'"max_tokens": 1025'),  # over the cap
    lambda w: w.replace(b'"max_tokens": 1024', b'"max_tokens": 4096'),  # frozen 4096
    lambda w: w.replace(b'"max_tokens": 1024', b'"max_tokens": 1024.0'),
    lambda w: w.replace(b'"max_tokens": 1024', b'"max_completion_tokens": 1024'),
    lambda w: w.replace(b'"max_tokens": 1024', b'"n_predict": 1024'),
    lambda w: w[:-1] + b', "max_tokens": 99999}',                       # duplicate key, last wins
    lambda w: w[:-1] + b', "n_predict": 99999}',                        # extra cap field
    lambda w: w + b" ",                                                 # whitespace
    lambda w: json.dumps(json.loads(w), sort_keys=True).encode(),       # re-ordered keys
])
def test_admit_refuses_altered_wire(mutate):
    with pytest.raises(ValueError):
        p.admit(mutate(p.serialize(tmpl(3))), tmpl(3))


def test_admit_refuses_a_different_call():
    with pytest.raises(ValueError):
        p.admit(p.serialize(tmpl(4)), tmpl(3))


# 3. Length stop: invalid call, suppressed before parsing -------------------------------------

@pytest.mark.parametrize("content", ['{"edit": 1}', '{"edit": 1', "", "not json"])
def test_length_is_never_parsed(content):
    v = Validator()
    edit, counts = p.consume(tmpl(), p.serialize(tmpl()), response("length", 1024, content), v)
    assert v.calls == []
    assert edit is None
    assert counts["length"] is True and counts["invalid"] is True
    assert counts["generated"] == 1024 and counts["prompt"] == PROMPT


def test_length_below_limit_context_clamp_is_still_length():
    v = Validator()
    edit, counts = p.consume(tmpl(), p.serialize(tmpl()), response("length", 300, '{"edit": 1}',
                                                                    prompt=32768 - 300), v)
    assert v.calls == [] and edit is None and counts["length"] is True


def test_stop_is_parsed_exactly_once():
    v = Validator()
    edit, counts = p.consume(tmpl(), p.serialize(tmpl()), response("stop", 1024), v)
    assert v.calls == ['{"edit": 1}'] and edit == {"edit": 1}
    assert counts["length"] is False and counts["invalid"] is False
    assert counts["request_sha256"] == sha256(p.serialize(tmpl())).hexdigest()


@pytest.mark.parametrize("resp", [
    response("stop", 1025),                        # server did not honour the cap
    response("length", 4096),
    response("stop", 0),
    response("stop", 50, prompt=0),
    response("stop", 50, prompt=32768 - 49),       # context overflow
    response("stop", True),                        # bool token count
    response("stop", 50.0),
    response("stop", 50, usage_extra={"total_tokens": 1}),
    response("content_filter"), response(None), response("tool_calls"),
    response("stop", content=None),
    response(status=500), response(body_truncated=True), response(body_truncated=None),
])
def test_consume_refuses_untrusted_responses(resp):
    v = Validator()
    with pytest.raises((ValueError, KeyError, TypeError)):
        p.consume(tmpl(), p.serialize(tmpl()), resp, v)
    assert v.calls == []


def test_consume_refuses_two_choices():
    resp = response()
    resp["json"]["choices"].append(resp["json"]["choices"][0])
    with pytest.raises(ValueError):
        p.consume(tmpl(), p.serialize(tmpl()), resp, Validator())


def test_consume_refuses_wire_not_matching_template():
    with pytest.raises(ValueError):
        p.consume(tmpl(1), p.serialize(tmpl(0)), response(), Validator())


# 4. Raw replay, no partial edit, no worker, no free retry, blinded denominators -----------------

def trace():
    rows = [
        make_row(0, response("stop", 40), {"edit": 1}, True),
        make_row(1, response("length", 1024, '{"edit": 2}'), None, False),
        make_row(2, response("stop", 60, "garbage"), None, False),
        make_row(3, response("length", 700, "x", prompt=32768 - 700), None, False),
        make_row(4, response("stop", 1024, '{"edit": 5}'), {"edit": 5}, True),
    ]
    return rows


def test_replay_counters_and_explicit_denominators():
    rows = trace()
    out = p.replay(rows, tmpl, Validator(), 5, chain(rows))
    assert out == {"calls": 5, "prompt": 4 * PROMPT + (32768 - 700),
                   "generated": 40 + 1024 + 60 + 700 + 1024,
                   "length": 2, "invalid": 3,
                   "length_rate": 2 / 5, "invalid_rate": 3 / 5}
    # no arm identity leaves the replay (blinded counters only)
    assert set(out) == {"calls", "prompt", "generated", "length", "invalid", "length_rate",
                        "invalid_rate"}


def test_replay_does_not_parse_length_rows():
    rows = trace()
    v = Validator()
    p.replay(rows, tmpl, v, 5, chain(rows))
    assert v.calls == ['{"edit": 1}', "garbage", '{"edit": 5}']


@pytest.mark.parametrize("i,field,value", [
    (1, "edit", {"edit": 2}),   # partial edit from a length stop
    (1, "worker", True),        # worker after a length stop
    (2, "worker", True),        # worker after an invalid parse
    (1, "worker", 0),
    (0, "edit", {"edit": 9}),   # recorded edit differs from the raw content
    (3, "index", 4),
])
def test_replay_refuses_forbidden_rows_even_with_a_matching_seal(i, field, value):
    rows = trace()
    rows[i][field] = value
    with pytest.raises(ValueError):
        p.replay(rows, tmpl, Validator(), 5, chain(rows))


def test_replay_refuses_tamper_reorder_drop_and_extra_calls():
    rows = trace()
    seal = chain(rows)
    t = json.loads(json.dumps(rows))
    t[1]["response"]["json"]["usage"]["completion_tokens"] = 1023
    with pytest.raises(ValueError):
        p.replay(t, tmpl, Validator(), 5, seal)
    with pytest.raises(ValueError):                     # dropped length call
        p.replay(rows[:1] + rows[2:], tmpl, Validator(), 5, seal)
    with pytest.raises(ValueError):                     # free retry: an unsealed extra row
        p.replay(rows + [make_row(5, response("stop"), {"edit": 1}, True)], tmpl, Validator(), 5, seal)
    swapped = [rows[1], rows[0]] + rows[2:]
    with pytest.raises(ValueError):
        p.replay(swapped, tmpl, Validator(), 5, chain(swapped))


def test_replay_call_cap_is_80():
    rows = [make_row(i, response("length", 1024, "x"), None, False) for i in range(81)]
    with pytest.raises(ValueError):
        p.replay(rows, tmpl, Validator(), 81, chain(rows))
    out = p.replay(rows[:80], tmpl, Validator(), 80, chain(rows[:80]))
    assert out["generated"] == 80 * 1024 == 81920 and out["length_rate"] == 1.0


def test_replay_empty_campaign_rates_are_undefined():
    out = p.replay([], tmpl, Validator(), 0, chain([]))
    assert out["calls"] == 0 and out["length_rate"] is None and out["invalid_rate"] is None


@pytest.mark.parametrize("n", [-1, True, 1.0, "1", 81])
def test_replay_refuses_bad_call_counts(n):
    with pytest.raises((ValueError, TypeError)):
        p.replay([], tmpl, Validator(), n, chain([]))
