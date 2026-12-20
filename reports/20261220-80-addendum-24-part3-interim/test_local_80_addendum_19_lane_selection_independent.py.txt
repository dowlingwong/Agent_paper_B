"""Local -80 addendum 19 item 4: independent checks of the lane-binding selection function.

Reviewed bytes: coord/compute e2ac237e7 reports/20261219-75-67/selection.py (exported beside this
tree as selection_75_67.py). Synthetic UUIDs only; no Ada query.
"""
import importlib.util
import pathlib

import pytest

_spec = importlib.util.spec_from_file_location(
    "selection_75_67", pathlib.Path(__file__).resolve().parents[2] / "selection_75_67.py")
sel = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sel)

U = {g: "GPU-%08x-1111-2222-3333-%012x" % (0xabc00000 + g, g) for g in (4, 5, 6, 7)}
ORDER = [U[5], U[6], U[7], U[4]]
FIELDS = ("processes", "contexts", "excess_memory_bytes", "leases", "utilization")


def idle():
    return {u: dict(uuid=u, mapping_verified=True, **{k: 0 for k in FIELDS}) for u in ORDER}


def test_first_k_picks_first_idle_in_frozen_order():
    assert sel.choose(ORDER, idle(), None, True) == U[5]


@pytest.mark.parametrize("field", FIELDS)
def test_each_busy_field_alone_skips_the_card(field):
    ev = idle()
    ev[U[5]][field] = 1
    assert sel.choose(ORDER, ev, None, True) == U[6]


def test_all_busy_holds_without_choosing():
    ev = idle()
    for u in ORDER:
        ev[u]["processes"] = 2
    assert sel.choose(ORDER, ev, None, True) is None


def test_bound_lane_never_switches():
    ev = idle()
    ev[U[6]]["utilization"] = 99
    # bound card busy: hold (None), even though 5, 7 and 4 are idle
    assert sel.choose(ORDER, ev, U[6], False) is None
    ev[U[6]]["utilization"] = 0
    assert sel.choose(ORDER, ev, U[6], False) == U[6]


@pytest.mark.parametrize("bound,first_k", [
    (None, False),          # continuation without a bound card
    (U[5], True),           # re-selection after binding
    ("GPU-not-frozen", False),
    (U[5], None), (None, None), (None, 1),
])
def test_binding_state_conflicts_refused(bound, first_k):
    with pytest.raises(ValueError):
        sel.choose(ORDER, idle(), bound, first_k)


@pytest.mark.parametrize("order", [
    [], [U[5], U[5]], ORDER + ["GPU-%08x-1111-2222-3333-%012x" % (1, 1)],
    ["5", U[6]], [U[5].upper()], ["GPU-0"], [U[5] + " "],
])
def test_frozen_set_shape_refused(order):
    with pytest.raises(ValueError):
        sel.choose(order, idle(), None, True)


@pytest.mark.parametrize("mutate", [
    lambda r: r.update(uuid=U[6]),                  # aliasing
    lambda r: r.update(mapping_verified=1),
    lambda r: r.update(mapping_verified=None),
    lambda r: r.update(processes=None),
    lambda r: r.update(contexts=True),
    lambda r: r.update(excess_memory_bytes=-1),
    lambda r: r.update(leases=0.0),
    lambda r: r.update(utilization="0"),
])
def test_bad_or_incomplete_probe_holds(mutate):
    ev = idle()
    mutate(ev[U[5]])
    with pytest.raises(ValueError):
        sel.choose(ORDER, ev, None, True)


def test_missing_receipt_fails_closed():
    ev = idle()
    del ev[U[5]]
    with pytest.raises(KeyError):          # fails closed, but not as ValueError
        sel.choose(ORDER, ev, None, True)
    ev = idle()
    del ev[U[5]]["leases"]
    with pytest.raises(KeyError):
        sel.choose(ORDER, ev, None, True)


def test_FINDING_stale_receipt_is_not_detectable_by_the_function():
    """The function has no observation time, lock or nonce input: a receipt of any age selects."""
    ev = idle()
    ev[U[5]]["observed_at"] = "2026-12-01T00:00:00Z"   # weeks old
    assert sel.choose(ORDER, ev, None, True) == U[5]


def test_FINDING_once_only_binding_is_not_enforced_by_code():
    """Called again with first_k=True and bound=None (e.g. lost record, retried K), it re-selects."""
    ev = idle()
    first = sel.choose(ORDER, ev, None, True)
    ev[U[5]]["processes"] = 1
    second = sel.choose(ORDER, ev, None, True)
    assert (first, second) == (U[5], U[6])
