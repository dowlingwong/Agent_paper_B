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
                          length=1, length_rate=1/3, invalid_rate=2/3)
    assert p.replay([], template, None, 0, seal([]))["invalid_rate"] is None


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