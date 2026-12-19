from decimal import Decimal
import pytest
from r1.c3 import b4f_ada8h as guard


def test_reject_substitution():
    with pytest.raises(ValueError):
        guard.profile(b'{"version":"8h"}')


@pytest.mark.parametrize("index", [-1, 41, True, 1.0])
def test_bad_position(index):
    with pytest.raises(ValueError):
        guard.admit(b"", index, "greedy1", 0, b"")


def test_quote(monkeypatch):
    rows = dict(zip("abcdefghi", [364,364,526,6688,120]+[6702]*4))
    rows = {("rehearsal" if k == "e" else k): v for k,v in rows.items()}
    monkeypatch.setattr(guard, "profile", lambda _: {"prices":{"1.25":{"rows":rows}}})
    times = {k: Decimal(v-25) for k,v in rows.items()}
    rates = dict.fromkeys(rows, Decimal("1.25"))
    assert guard.reservations(None, times, 1, rates) == rows
    for changed in [dict(a=Decimal("339.001")), dict(a=Decimal("NaN"))]:
        with pytest.raises(ValueError):
            guard.reservations(None, times | changed, 1, rates)
    with pytest.raises(ValueError):
        guard.reservations(None, times, 60, rates)
    with pytest.raises(ValueError):
        guard.reservations(None, times, 1, rates | dict(a=Decimal("1.251")))
