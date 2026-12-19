"""§4F option (b) CPU contract for study proposals only. No transport authority."""
from hashlib import sha256
import json

LIMIT = 1024


def check(ok):
    if not ok:
        raise ValueError("invalid §4F proposal trace")


def serialize(template):
    """Use the frozen request fields except for the proposal limit."""
    check(type(template) is dict and template.get("max_tokens") == 4096)
    check(not template.keys() & {"max_completion_tokens", "n_predict", "max_new_tokens"})
    check(template.get("stream", False) is False and template.get("n", 1) == 1)
    return json.dumps(dict(template, max_tokens=LIMIT), allow_nan=False).encode()


def admit(wire, expected):
    """Compare exact bytes to an independently rendered request at server ingress."""
    check(type(wire) is bytes and wire == serialize(expected))
    check(json.loads(wire)["max_tokens"] == LIMIT)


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
