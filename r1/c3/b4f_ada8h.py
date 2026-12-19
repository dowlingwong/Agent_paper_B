"""Inactive 8h conformance runner. No transport, lease, refit or activation."""
import hashlib
import json
from decimal import Decimal, ROUND_CEILING

PROFILE = "4de5bfd23dc2a1aed6b374550f0f4bf16e706c2e97d248f6f9ddf56ca6fa7ccd"
FLOORS = (339, 339, 339, 5342, 95, 6677, 6677, 6677, 6677)


def require(ok):
    if not ok:
        raise ValueError("8h STOP")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def profile(raw):
    require(type(raw) is bytes and digest(raw) == PROFILE)
    return json.loads(raw)


def admit(raw, position, mode, index, wire):
    require(type(position) is int and 0 <= position < 41 and type(index) is int)
    m, i, _, expected = profile(raw)["calls"][position]
    require((mode, index) == (m, i) and type(wire) is bytes and digest(wire) == expected)
    require(json.loads(wire)["max_tokens"] == 128)


def serialize(raw, position, mode, index, original):
    require(type(position) is int and 0 <= position < 41)
    before = profile(raw)["calls"][position][2]
    require(type(original) is bytes and digest(original) == before)
    body = json.loads(original)
    require(body["max_tokens"] == 4096)
    body["max_tokens"] = 128
    wire = json.dumps(body, allow_nan=False).encode()
    admit(raw, position, mode, index, wire)
    return wire


def reservations(raw, projections, quantum, ratios):
    """Integer seconds, upper quote only. Never grants admission."""
    rows = profile(raw)["prices"]["1.25"]["rows"]
    require(type(quantum) is int and quantum > 0)
    require(list(projections) == list(rows) == list(ratios))
    result = {}
    for key, floor in zip(rows, FLOORS):
        t, ratio = projections[key], ratios[key]
        require(type(t) is Decimal and t.is_finite() and t > 0)
        require(type(ratio) is Decimal and ratio.is_finite() and 0 < ratio <= Decimal("1.25"))
        seconds = max(floor, int(t.to_integral_value(rounding=ROUND_CEILING))) + 25
        rounded = ((seconds + quantum - 1) // quantum) * quantum
        require(rounded <= rows[key] <= 6702)
        result[key] = rounded
    require(result["rehearsal"] == 120)
    require(sum(list(result.values())[:4]) <= 7942 and 3024 + sum(result.values()) <= 37894)
    return result


def run_cpu(raw, originals, responses, check):
    """Validate a complete recorded proposer stream offline, without retry."""
    calls = profile(raw)["calls"]
    require(len(originals) == len(responses) == len(calls))
    greedy = []
    for pos, (mode, index, _, _) in enumerate(calls):
        wire = serialize(raw, pos, mode, index, originals[pos])
        admit(raw, pos, mode, index, wire)
        row = responses[pos]
        require(row["status"] == 200 and row["body_truncated"] is False)
        choice, = row["json"]["choices"]
        require(choice["finish_reason"] == "stop")
        text = choice["message"]["content"]
        require(type(text) is str and text.strip())
        count = row["json"]["usage"]["completion_tokens"]
        require(type(count) is int and 0 < count <= 128)
        ids = row["generated_ids"]
        require(type(ids) is list and len(ids) == count and all(type(i) is int and i >= 0 for i in ids))
        require(check(pos, wire, row) is True)
        if pos < 8:
            greedy.append(tuple(ids))
        elif pos < 16:
            require(tuple(ids) == greedy[index])
    return "CPU stream only"
