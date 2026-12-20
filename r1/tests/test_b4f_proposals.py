from hashlib import sha256
import json
import pytest
from r1.c3 import b4f_proposals as p


def template(i):
    return dict(max_tokens=4096, seed=i, messages=[], cache_prompt=False)


def raw(reason="length", x=31744, y=1024):
    return json.dumps(dict(choices=[dict(finish_reason=reason, message=dict(content='{"x":1}'))],
                           usage=dict(prompt_tokens=x, completion_tokens=y))).encode().hex()


def row(i=0, reason="length"):
    return dict(index=i, wire=p.serialize(template(i)).hex(), edit=None, worker=False,
                response=dict(status=200, raw=raw(reason)))


def seal(rows):
    return sha256(b"b4f-option-b-v1"+b"".join(
        sha256(json.dumps(r, sort_keys=True).encode()).digest() for r in rows)).hexdigest()


def test_length_never_parsed():
    rows = [row(), row(1, "stop"), row(2, "stop")]
    rows[1].update(edit={"x": 1}, worker=True)
    parsed = iter([{"x": 1}, None])
    result = p.replay(rows, template, lambda text: next(parsed), 3, seal(rows))
    assert result == dict(calls=3, prompt=95232, generated=3072, invalid=2,
                          length=1, length_rate=1/3, invalid_rate=2/3,
                          attempted_calls=3, failed_calls=0, sends=3, retries=0,
                          spent_ns=3 * p.WORST_SEND_NS, arm_budget_ns=p.ARM_BUDGET_NS)
    assert p.replay([], template, None, 0, seal([]))["invalid_rate"] is None


# ------------------------------------------------------------------ add. 83 item 3

def attempt(i=0, status=None, raw_hex=None, wire=None):
    w = wire if wire is not None else p.serialize(template(i)).hex()
    return dict(wire=w, status=status, raw=raw_hex, dropped=status is None)


def test_quote_constants_are_the_priced_arm():
    # quote.py: manager(80, 80*32768 - 80*1024, 80*1024) = 0.301912*80 + 0.0013584*2539520 + 0.028934645*81920
    assert p.ARM_BUDGET_NS == 80 * 301_912_000 + 2_539_520 * 1_358_400 + 81_920 * 28_934_645
    assert p.WORST_SEND_NS == max(p.send_cost_ns(x, y) for y in (0, 1, 512, 1024) for x in (32768 - y,))


def test_reservation_fills_exactly_and_refuses_the_81st_call():
    from r1.c3.a4_campaign_runner import BudgetStop
    res = p.SendReservation()
    for _ in range(80):
        res.reserve()
        res.answered(31744, 1024)  # the worst send every time
    assert res.spent_ns == p.ARM_BUDGET_NS and res.snapshot()["within_budget"]
    with pytest.raises(BudgetStop, match="proposal_send_reservation"):
        res.reserve()


def test_reservation_retry_needs_slack():
    res = p.SendReservation()
    res.reserve()  # first send of call 1: always fits
    with pytest.raises(p.RefusedRetry):  # its retry would leave calls 2..80 unpriced (add. 87 R12)
        res.reserve()
    res.abandoned()  # call 1 ends unanswered: its send stays at the worst case
    assert res.completed == 1 and res.spent_ns == p.WORST_SEND_NS
    res.reserve()
    res.answered(2000, 200)  # call 2 is cheap: slack appears, but less than one worst send
    res.reserve()  # call 3, first send
    with pytest.raises(p.RefusedRetry):
        res.reserve()
    res.answered(2000, 200)
    res.reserve()  # call 4, first send
    res.reserve()  # call 4, retry paid from the slack of calls 2 and 3
    res.answered(2000, 200)
    snap = res.snapshot()
    assert snap["sends"] == 5 and snap["completed"] == 4 and snap["within_budget"]
    assert snap["refusals"] == 2 and snap["refused_retries"] == 2 and snap["last_refusal"] == "retry"


def test_r12_refused_retry_is_transport_loss_not_budget_stop():
    """add. 87 R12: a refused retry is never a BudgetStop; only completed >= CALLS is."""
    from r1.c3.a4_campaign_runner import BudgetStop
    res = p.SendReservation()
    res.reserve()  # call 1, first send (lost on the wire)
    with pytest.raises(p.RefusedRetry) as info:
        res.reserve()
    assert not isinstance(info.value, BudgetStop) and not isinstance(info.value, Exception)
    assert info.value.stop_class == "transport_loss"
    sealed = info.value.snapshot  # the refusal is sealed in the snapshot carried by the exception
    assert sealed["refused_retries"] == 1 and sealed["last_refusal"] == "retry"
    assert sealed["open_sends"] == 1 and sealed["sends"] == 1 and sealed["within_budget"]
    # the refused send was never charged
    assert res.spent_ns == p.WORST_SEND_NS and res.sends == 1


def test_r12_first_send_refusal_outside_calls_exhausted_is_an_invariant_breach():
    from r1.c3.a4_campaign_runner import BudgetStop
    res = p.SendReservation()
    res.spent_ns = p.ARM_BUDGET_NS  # impossible by the invariant: no first send can be refused
    with pytest.raises(ValueError):
        res.reserve()
    res2 = p.SendReservation()
    res2.completed = p.CALLS
    with pytest.raises(BudgetStop, match="proposal_send_reservation"):
        res2.reserve()
    assert res2.snapshot()["last_refusal"] == "calls_exhausted" and res2.refused_retries == 0
    with pytest.raises(ValueError):
        p.SendReservation().answered(1, 1)  # no open send
    r2 = p.SendReservation()
    r2.reserve()
    with pytest.raises(ValueError):
        r2.answered(31745, 1024)  # x + y > CONTEXT


def test_wire_permit_refuses_an_unreserved_resend():
    tap = p.WireTap()
    tap.permits = 1

    class Req:
        content = p.serialize(template(0))

    tap.on_request(Req())
    tap.pending = None
    with pytest.raises(ValueError):
        tap.on_request(Req())  # a second send without a reservation never reaches the socket
    assert tap.refused


def _call(i, x=1000, y=100, reason="stop", attempts=None, invalid_proposal=False):
    raw_hex = raw(reason, x, y)
    wire = p.serialize(template(i)).hex()
    atts = attempts if attempts is not None else [attempt(i, 200, raw_hex)]
    return dict(prompt_tokens=x, completion_tokens=y, length=reason == "length",
                invalid_call=reason != "stop", invalid_proposal=invalid_proposal or reason != "stop",
                revision=False, max_tokens=1024, wire=wire, response=dict(status=200, raw=raw_hex),
                transport_attempts=len(atts), attempts=atts)


def test_call_summary_uses_attempted_calls_and_reconciles_sends():
    calls = [_call(0), _call(1, reason="length", y=1024),
             _call(2, attempts=[attempt(2), attempt(2, 503, "00"), attempt(2, 200, raw("stop", 1000, 100))])]
    failed = [dict(transport_attempts=2, attempts=[attempt(3), attempt(3)]),
              dict(transport_attempts=0, attempts=[])]  # refused by the reservation before any send
    s = p.call_summary(calls, failed)
    assert s["denominator"] == p.DENOMINATOR
    assert (s["attempted_calls"], s["answered_calls"], s["failed_calls"]) == (5, 3, 2)
    assert (s["sends"], s["retries"], s["refused_before_send"]) == (7, 3, 1)
    assert (s["http_error_sends"], s["dropped_sends"]) == (1, 3)
    assert s["length_rate"] == 1/5 and s["invalid_proposal_rate"] == 1/5 and s["failed_call_rate"] == 2/5
    assert p.call_summary([])["length_rate"] is None


@pytest.mark.parametrize("drop", ["prompt_tokens", "completion_tokens"])
def test_call_summary_missing_usage_blocks(drop):
    c = _call(0)
    c[drop] = None
    with pytest.raises(ValueError):
        p.call_summary([c])


def test_call_summary_checks_the_reservation():
    res = p.SendReservation()
    res.reserve()
    res.answered(1000, 100)
    assert p.call_summary([_call(0)], (), res.snapshot())["reservation"]["sends"] == 1
    with pytest.raises(ValueError):  # a send that was never reserved
        p.call_summary([_call(0, attempts=[attempt(0), attempt(0, 200, raw("stop", 1000, 100))])], (),
                       res.snapshot())


def test_replay_enforces_1024_on_every_send_and_no_free_retry():
    good = row(0, "stop")
    good["edit"], good["worker"] = {"x": 1}, True
    ans = attempt(0, 200, good["response"]["raw"])
    lost = attempt(0)
    rows = [dict(good, attempts=[lost, ans])]
    r = p.replay(rows, template, lambda t: {"x": 1}, 1, seal(rows))
    assert (r["sends"], r["retries"]) == (2, 1) and r["spent_ns"] <= p.ARM_BUDGET_NS
    over = attempt(0, wire=p.serialize(template(0)).replace(b"1024", b"4096").hex())
    rows = [dict(good, attempts=[over, ans])]
    with pytest.raises(ValueError):  # a retry with another cap
        p.replay(rows, template, lambda t: {"x": 1}, 1, seal(rows))
    length = row(0)
    rows = [dict(length, attempts=[attempt(0, 200, length["response"]["raw"]),
                                   attempt(0, 200, length["response"]["raw"])])]
    with pytest.raises(ValueError):  # a resend after an answered length stop
        p.replay(rows, template, None, 1, seal(rows))


def test_replay_counts_failed_calls_and_the_joint_bound():
    rows = [row(i) for i in range(79)]  # 79 worst-case answered calls
    failed = [dict(transport_attempts=1, attempts=[attempt(79)])]
    r = p.replay(rows, template, None, 79, seal(rows), failed)
    assert r["attempted_calls"] == 80 and r["length_rate"] == 79/80 and r["spent_ns"] == p.ARM_BUDGET_NS
    failed2 = [dict(transport_attempts=2, attempts=[attempt(79), attempt(79)])]
    with pytest.raises(ValueError):  # one send more than the priced arm
        p.replay(rows, template, None, 79, seal(rows), failed2)
    with pytest.raises(ValueError):  # 81 attempted calls
        p.replay(rows, template, None, 79, seal(rows), failed + failed)


@pytest.mark.parametrize("bad", [b"1025", b"4096", b"1024.0", b'1025, "max_tokens": 1024'])
def test_guard(bad):
    with pytest.raises(ValueError):
        p.admit(p.serialize(template(0)).replace(b"1024", bad), template(0))


@pytest.mark.parametrize("key,value", [("worker", True), ("edit", {}), ("index", 1)])
def test_no_length_dispatch(key, value):
    rows = [dict(row(), **{key:value})]
    with pytest.raises(ValueError):
        p.replay(rows, template, None, 1, seal(rows))


def test_raw_and_cap():
    rows = [row(i) for i in range(81)]
    with pytest.raises(ValueError):
        p.replay(rows, template, None, 81, seal(rows))
    old = seal(rows[:80])
    assert p.replay(rows[:80], template, None, 80, old)["generated"] == 81920
    rows[0]["response"]["raw"] = raw(x=31743)
    with pytest.raises(ValueError):
        p.replay(rows[:80], template, None, 80, old)


@pytest.mark.parametrize("response", [
    dict(status=200, raw=raw(y=1025)),                                       # cap not honoured
    dict(status=200, raw=b'{"choices":[],"choices":[]}'.hex()),               # duplicate key
    dict(status=200, raw=raw()[:-2]),                                         # cut body
    dict(status=500, raw=raw()),
    dict(status=200, raw=raw(), json={}),                                     # parsed copy refused
    dict(status=200, body_truncated=False, json={}),                          # old recorder form
])
def test_raw_response_bytes_parsed_by_replay(response):
    rows = [dict(row(), response=response)]
    with pytest.raises(ValueError):
        p.replay(rows, template, None, 1, seal(rows))