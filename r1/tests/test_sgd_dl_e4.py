# ==== part A ====
"""Tests of E4. Expected values come from the request; each test holds a valid and a broken control."""
from __future__ import annotations

import copy
import math
from collections import Counter

import numpy as np
import pytest

from r1.c3 import sgd_dl_e4 as E

LN10 = 2.302585092994046
A_I = [[1.0, 0.2, 0.3], [0.9, -0.1, 0.4], [1.2, 0.1, 0.1]]
A_T = [[0.5, 0.1, 0.2], [0.6, 0.0, 0.3], [0.4, 0.2, 0.25]]


def a_encode(value):
    from r1.c3 import sgd_dl_pilot as P
    return P.encode(value)


def a_pilot():
    from r1.c3 import sgd_dl_pilot as P
    return [P.seed(0, "initialization", 0, split="pilot")]


def a_plan(pilot=None, ledger=(1,), taken=()):
    old = E.SOURCES["pilot"]
    E.SOURCES["pilot"] = lambda: a_pilot() if pilot is None else pilot
    try:
        return E.plan_e4_roots(taken=taken, ledger_values=list(ledger), registries=[4])
    finally:
        E.SOURCES["pilot"] = old


@pytest.fixture(scope="module")
def a_roster():
    return a_plan()


def a_entry(roster, name, slot):
    return next(e for e in roster["entries"] if (e["set"], e["slot"]) == (name, slot))


def a_values(roster):
    return [v for e in roster["entries"] for v in (e["seeds"]["init"], *e["seeds"]["orders"], *e["seeds"]["path"])]


def a_redigest(roster):
    roster["sha256"] = E._digest({k: v for k, v in roster.items() if k != "sha256"})
    return roster


def a_out(terminal=1.0, immediate=1.5, fail=None, accuracy=50.0):
    return {"immediate": immediate, "terminal": None if fail else terminal, "accuracy": None if fail else accuracy,
            "accuracy_immediate": None if immediate is None else accuracy,
            "failure": {"epoch": fail, "trigger": "divergence_ceiling", "loss": None} if fail else None}


def a_linear(p, z):
    row = np.array([1.0, p, z])
    return {str(a): a_out(float(row @ A_T[a]), float(row @ A_I[a])) for a in range(3)}


def a_forks(roster, name, outs=a_linear):
    views = []
    for e in roster["entries"]:
        if e["set"] == name:
            z = 1 + e["slot"] * 37 % 101 / 101
            views.append({k: e[k] for k in ("set", "slot", "root", "p", "checkpoint")}
                         | {"kind": "fork", "empty": False, "z": z, "actions": outs(e["p"], z)})
    return views


def a_arm_view(e, z, losses, finished=12):
    arms, refers = {a: a_out(x) for a, x in zip(("N", "C3", "C6", "C9"), losses)}, []
    if finished < 12:
        arms["N"] = a_out(fail=finished + 1)
        refers = [f"C{c}" for c in (3, 6, 9) if c > finished]
        arms.update({a: arms["N"] for a in refers})
    return {k: e[k] for k in ("set", "slot", "root", "p")} | {
        "kind": "arms", "empty": False, "z": {str(c): z if finished >= c else None for c in (3, 6, 9)},
        "arms": arms, "refers_to_N": refers, "no_call_finished": finished}


def a_hand_d3(roster):
    """Gains at z = 1.5: G3 = .2, G6 = .1, G9 = -.2; at z = 2.5: G3 = .2, G6 = .3, G9 = .4."""
    views = []
    for e in roster["entries"]:
        if e["set"] == "e4_d3":
            high = e["slot"] // 2 % 2
            views.append(a_arm_view(e, 2.5 if high else 1.5, (1.0, 0.8, 0.7, 0.6) if high else (1.0, 0.8, 0.9, 1.2)))
    return views


def a_pair(c, end, mean=1.0, sd=0.5):
    """Always a_I = 0 and a_T = 2 with d = 1.0 - 0.5 = 0.5."""
    return {"checkpoint": c, "mean": mean, "sd": sd, "immediate": [0.0, 0, 0, 1, 0, 0, 2, 0, 0],
            "terminal": [1.0, 0, 0, 2, 0, 0, 0.5, 0, 0], "rank": 9, "rows": 144, "capped": 0, "end": end}


def a_bundle(beta=(1.0, 0.0, 0.0, 0.0)):
    fit = {"beta": list(beta), "rank": 1, "rows": 96, "by_prefix": {"0": 48, "1": 48}, "capped": 0}
    forks = {str(c): a_pair(c, 10) for c in (3, 5, 7)}
    return {"q2": forks, "q2_transfer": forks, "prefix_rule": {str(c): {"0": 1, "1": 1} for c in (3, 5, 7)},
            "q1": {str(c): a_pair(c, 12) for c in (3, 6, 9)}, "trigger": {str(c): fit for c in (3, 6, 9)},
            "static": {"0": "N", "1": "N"}, "static_single": "N"}


def a_case(roster):
    """The worked example of section 5: D = +0.040 on every H2 root and +0.020 on every H1 root."""
    h2 = a_forks(roster, "e4_h2", lambda p, z: {"0": a_out(1.04), "1": a_out(1.5), "2": a_out(1.0, accuracy=60.0)})
    h1 = [a_arm_view(e, 1.5, (1.02, 1.0, 1.5, 1.5)) for e in roster["entries"] if e["set"] == "e4_h1"]
    return h2, h1, {f"{e['set']}/{e['slot']}": "complete" for e in roster["entries"]}


def a_empty(view):
    return {**view, "empty": True, "z": None, "actions": {}}


def test_a_allocation_also_after_a_skipped_id(a_roster):
    cells = Counter((e["set"], e["checkpoint"], e["prefix"]) for e in a_roster["entries"])
    table = {"e4_eng": ((None,), 1), "e4_d1": ((3, 5, 7), 24), "e4_d2": ((3, 6, 9), 24),
             "e4_d3": ((None,), 48), "e4_h2": ((3, 5, 7), 32), "e4_h1": ((None,), 64)}
    assert cells == {(s, c, q): n for s, (points, n) in table.items() for c in points for q in (0.001, 0.01)}
    assert len(a_roster["entries"]) == 706 and a_roster["values"] == 8650 == E.verify_orders_e4(a_roster)
    d2 = [e for e in a_roster["entries"] if e["set"] == "e4_d2"]
    assert sum(len(e["seeds"]["path"]) for e in d2) == 144
    from r1.c3 import sgd_dl_pilot as P
    first = a_entry(a_roster, "e4_h1", 0)["seeds"]["orders"]  # steps from 0, as in the pilot
    assert (len(first), first[0]) == (12, P.seed(5000, "epoch-order", 0, split="e4_h1"))
    assert first[0] != P.seed(5000, "epoch-order", 1, split="e4_h1")
    assert all(e["path_rates"] == [(0.001, 0.01, 0.05)[v % 3] for v in e["seeds"]["path"]] for e in d2)
    moved = a_plan(taken=[a_entry(a_roster, "e4_d1", 5)["seeds"]["orders"][2]])
    new = a_entry(moved, "e4_d1", 5)
    assert (new["root"], new["prefix"], new["checkpoint"]) == (1144, 0.01, 7)
    assert E.verify_orders_e4(moved) == 8650
    bad = copy.deepcopy(a_roster)
    a_entry(bad, "e4_d1", 5)["checkpoint"] = 3
    with pytest.raises(ValueError):
        E.verify_orders_e4(a_redigest(bad))


def test_a_seed_values_are_disjoint_at_both_widths(a_roster, monkeypatch):
    pilot = a_pilot()

    def disjoint(roster):
        values = a_values(roster) + pilot
        return len(set(values)) == len({v % 2**32 for v in values}) == len(values)
    assert disjoint(a_roster) and all(0 <= v < 2**63 for v in a_values(a_roster))
    bad = copy.deepcopy(a_roster)
    a_entry(bad, "e4_h2", 0)["seeds"]["init"] = pilot[0]
    assert not disjoint(bad)
    with pytest.raises(ValueError):
        E.verify_orders_e4(a_redigest(bad))
    moved = a_plan(pilot=[a_entry(a_roster, "e4_h2", 0)["seeds"]["init"]])
    assert a_entry(moved, "e4_h2", 0)["root"] == 4192 and moved["skipped"][0]["source"] == "pilot"
    monkeypatch.setitem(E.SOURCES, "pilot", None)
    with pytest.raises(ValueError):
        E.plan_e4_roots(ledger_values=[1], registries=[4])


def test_a_collision_takes_the_next_reserve_id(a_roster, monkeypatch):
    value = a_entry(a_roster, "e4_d2", 7)["seeds"]["orders"][0]
    low_match = value ^ (1 << 40)
    assert low_match != value and low_match % 2**32 == value % 2**32
    first = a_plan(ledger=[low_match])
    assert first == a_plan(ledger=[low_match])
    assert first["skipped"] == [{"set": "e4_d2", "slot": 7, "root": 2007, "value": value, "width": 32,
                                 "source": "ledger"}]
    assert a_entry(first, "e4_d2", 7)["root"] == 2144 and a_entry(first, "e4_d2", 8)["root"] == 2008
    second = a_plan(ledger=[low_match, a_entry(first, "e4_d2", 7)["seeds"]["init"]])
    assert a_entry(second, "e4_d2", 7)["root"] == 2145
    assert [s["width"] for s in second["skipped"]] == [32, 63]
    with pytest.raises(ValueError, match="exhausted"):
        a_plan(taken=[E.seeds_e4("e4_eng", r)["init"] for r in (900, *range(902, 1000))])
    widths = E._widths
    monkeypatch.setattr(E, "_widths", lambda v: (widths(v)[0], np.array([], dtype=np.uint32)))
    assert a_entry(a_plan(ledger=[low_match]), "e4_d2", 7)["root"] == 2007  # broken: low-32 match ignored


def test_a_inputs_ignore_later_epochs(a_roster):
    trace, other = [2.0, 1.8, 1.6, 1.4, 1.2], [2.0, 1.8, 1.6, 9.0, 9.0]
    assert E.build_inputs(trace, 3, p=1) == E.build_inputs(other, 3, p=1) == (1, 1.6)
    view = a_forks(a_roster, "e4_h2")[0]
    assert E.build_inputs(view, 3) == E.build_inputs({**view, "actions": {}}, 3)
    with pytest.raises(ValueError):
        E.build_inputs(trace[:2], 3, p=1)

    def reads_next_epoch(losses, c):
        return losses[c]
    assert reads_next_epoch(trace, 3) != reads_next_epoch(other, 3)


def test_a_standardiser_is_frozen_on_development(a_roster):
    assert E.fit_standardizer([1.0, 3.0]) == (2.0, 1.0)  # population SD
    d1 = [v for v in a_forks(a_roster, "e4_d1") if v["checkpoint"] == 3]
    h2 = [v for v in a_forks(a_roster, "e4_h2") if v["checkpoint"] == 3]
    pair = E.fit_predictor_pair(d1, 3, 10)
    before = a_encode(pair)
    for v in h2:
        E.recommend(pair, "terminal", v["p"], v["z"])
    assert a_encode(pair) == before
    assert pair["mean"] == pytest.approx(np.mean([v["z"] for v in d1]))
    assert pair["sd"] == pytest.approx(np.std([v["z"] for v in d1]))
    refitted = E.fit_standardizer([v["z"] for v in h2])
    assert E.apply_standardizer(1.5, *refitted) != pytest.approx(E.apply_standardizer(1.5, pair["mean"], pair["sd"]))


def test_a_predictors_share_rows_columns_and_rank(a_roster):
    views = [v for v in a_forks(a_roster, "e4_d1") if v["checkpoint"] == 5]
    for v in views:
        v["actions"] = {a: {**o, "immediate": o["terminal"]} for a, o in v["actions"].items()}
    pair = E.fit_predictor_pair(views, 5, 10)

    def equal_size(q):
        return len(q["immediate"]) == len(q["terminal"]) == q["rank"] == 9
    assert equal_size(pair) and pair["rows"] == 144
    assert pair["immediate"] == pytest.approx(pair["terminal"], abs=1e-12)  # equal targets, equal fits
    broken = {**pair, "terminal": pair["terminal"] + [0.0]}
    assert not equal_size(broken)
    with pytest.raises(ValueError):
        E.recommend(broken, "terminal", 1, 1.5)


def test_a_known_coefficients_are_recovered(a_roster):
    views = [v for v in a_forks(a_roster, "e4_d1") if v["checkpoint"] == 3]
    pair = E.fit_predictor_pair(views, 3, 10)

    def expected(table):
        return [x for b0, bp, bz in table for x in (b0 + bz * pair["mean"], bp, bz * pair["sd"])]
    assert pair["immediate"] == pytest.approx(expected(A_I), abs=1e-9)
    assert pair["terminal"] == pytest.approx(expected(A_T), abs=1e-9)
    swapped = [{**v, "actions": {a: {**o, "immediate": o["terminal"], "terminal": o["immediate"]}
                                 for a, o in v["actions"].items()}} for v in views]
    assert E.fit_predictor_pair(swapped, 3, 10)["immediate"] != pytest.approx(expected(A_I), abs=1e-3)
    tie = {**pair, "terminal": [1.0, 0, 0, 1.0 - 1e-14, 0, 0, 2, 0, 0]}
    assert E.recommend(tie, "terminal", 0, 1.5) == 0  # equal after 12 places: lower rate


def test_a_failed_branch_is_capped_in_fits_only(a_roster, monkeypatch):
    views = [v for v in a_forks(a_roster, "e4_d1") if v["checkpoint"] == 3]

    def with_first(out):
        return [{**views[0], "actions": {**views[0]["actions"], "2": out}}, *views[1:]]
    failed = with_first(a_out(immediate=None, fail=4))
    pair, as_ln10 = E.fit_predictor_pair(failed, 3, 10), E.fit_predictor_pair(with_first(a_out(LN10, LN10)), 3, 10)
    assert pair["capped"] == 2
    assert pair["terminal"] == pytest.approx(as_ln10["terminal"], abs=1e-12)
    assert E.score(failed[0]["actions"]["2"], "terminal", 3) == (20.0, 10.0)
    assert E.cap_development_target(20.0) == pytest.approx(2.302585, abs=1e-6)
    assert E.cap_development_target(20.0) != 20.0  # broken scoring would return the cap
    monkeypatch.setattr(E, "cap_development_target", lambda loss: loss)
    assert E.fit_predictor_pair(failed, 3, 10)["terminal"] != pytest.approx(as_ln10["terminal"], abs=1e-3)


def test_a_l2_excludes_the_target_checkpoint(a_roster):
    views = a_forks(a_roster, "e4_d1")
    changed = [{**v, "actions": {a: a_out(2.0, 0.1) for a in "012"}} if v["checkpoint"] == 3 else v for v in views]
    valid = E.fit_transfer_pairs(views)
    assert valid["3"] == E.fit_transfer_pairs(changed)["3"] and valid["3"]["rows"] == 288
    assert valid["5"] != E.fit_transfer_pairs(changed)["5"]
    target = next(v for v in changed if v["checkpoint"] == 3)
    leaking = [v for v in views if v["checkpoint"] != 3] + [{**target, "checkpoint": 5}]
    assert E.fit_transfer_pairs(leaking + [v for v in views if v["checkpoint"] == 3])["3"] != valid["3"]


def test_a_held_out_outcomes_never_reach_the_bundle(a_roster):
    d1, d2, d3 = a_forks(a_roster, "e4_d1"), a_forks(a_roster, "e4_d2"), a_hand_d3(a_roster)
    h2 = a_forks(a_roster, "e4_h2")
    h2_changed = [{**v, "actions": {str(a): a_out(0.3 + a, 2.0 - 0.5 * a) for a in range(3)}} for v in h2]
    h1 = a_case(a_roster)[1]
    h1_changed = [{**v, "arms": {a: a_out(0.1) for a in v["arms"]}} for v in h1]

    def run(held_q2, held_q1, leak=False):
        extra = [{**held_q2[0], "set": "e4_d1", "slot": 999}] if leak else []
        bundle = {**E.fit_all_q2(d1 + extra), **E.fit_all_q1(d2)}
        bundle.update(E.fit_decisions(d3, bundle["q1"]))
        advice = [E.recommend(bundle["q2"][str(v["checkpoint"])], t, *E.build_inputs(v, v["checkpoint"]))
                  for v in held_q2 for t in ("immediate", "terminal")]
        arms = [E.kev_arm(bundle, v) for v in held_q1]
        return a_encode([bundle, advice, arms, a_plan()])
    assert run(h2, h1) == run(h2_changed, h1_changed)
    assert run(h2, h1, leak=True) != run(h2_changed, h1_changed, leak=True)
    with pytest.raises(ValueError):
        E.fit_all_q2(d1 + h2[:1])


def test_a_trigger_matches_the_case_solved_by_hand(a_roster):
    # With u = -1 at z = 1.5 and u = +1 at z = 2.5: at 9 the target is .1 + .3u, so only u = +1 calls and V9 = 0, .4.
    # At 6 it is -.1u, so V6 = .1, .4. At 3 it is -.05 - .15u. D2 constants (1, .5) give u = zs - 2, and
    # d = .5 shares the intercept a with the constant as .8a and .4a (minimum norm).
    views = a_hand_d3(a_roster)
    q1 = {str(c): a_pair(c, 12) for c in (3, 6, 9)}
    trigger = E.fit_kev_trigger(views, q1)
    hand = {"9": [-0.4, 0, 0.3, -0.2], "6": [0.16, 0, -0.1, 0.08], "3": [0.2, 0, -0.15, 0.1]}
    for c, beta in hand.items():
        assert trigger[c]["beta"] == pytest.approx(beta, abs=1e-9)
        assert (trigger[c]["rank"], trigger[c]["rows"]) == (3, 96)
    bundle = {"q1": q1, "trigger": trigger}
    for c, low, high in ((3, 0.1, -0.2), (6, 0.1, -0.1), (9, -0.2, 0.4)):
        assert E.kev_decide(bundle, c, 0, 1.5)["value"] == pytest.approx(low)
        assert E.kev_decide(bundle, c, 1, 2.5)["value"] == pytest.approx(high)
    decision = E.kev_decide(bundle, 3, 0, 1.5)
    assert (decision["a_I"], decision["a_T"], decision["d"], decision["call"]) == (0, 2, 0.5, True)
    assert {E.kev_arm(bundle, v) for v in views if v["z"]["3"] == 1.5} == {"C3"}
    assert {E.kev_arm(bundle, v) for v in views if v["z"]["3"] == 2.5} == {"C9"}
    # Means at both z: N 1.0, C3 .8, C6 .8, C9 .9. The tie goes to C3.
    assert E.tune_static_schedule(views) == {"static": {"0": "C3", "1": "C3"}, "static_single": "C3"}
    d3_constants = E.fit_kev_trigger(views, {str(c): a_pair(c, 12, mean=2.0) for c in (3, 6, 9)})
    assert d3_constants["3"]["beta"] != pytest.approx(hand["3"], abs=1e-3)
    forward_gain = E.call_gains(next(v for v in views if v["z"]["3"] == 2.5))[3]
    assert forward_gain > 0 and not E.kev_decide(bundle, 3, 0, 2.5)["call"]  # forward induction would call at 3


def test_a_never_more_than_one_call(a_roster):
    e = a_entry(a_roster, "e4_h1", 0)
    view, bundle = a_arm_view(e, 1.5, (1.0, 1.0, 1.0, 1.0)), a_bundle()
    assert E.kev_arm(bundle, view) == "C3"
    calls_every_time = [c for c in (3, 6, 9) if E.kev_decide(bundle, c, 0, 1.5)["call"]]
    assert len(calls_every_time) == 3  # broken: ignores the single allowance
    assert E.kev_arm(a_bundle((0.0, 0.0, 0.0, 0.0)), view) == "N"  # a tie means no call
    late = a_bundle((0.0, 0.0, 0.0, 0.0))
    late["trigger"] = {**late["trigger"], "6": a_bundle()["trigger"]["6"]}
    assert E.kev_arm(late, view) == "C6"
    assert E.kev_arm(late, a_arm_view(e, 1.5, (1.0,) * 4, finished=4)) == "N"


def test_a_contrast_signs(a_roster):
    h2, h1, statuses = a_case(a_roster)
    report = E.score_e4(a_bundle(), h2, h1, a_roster, statuses)
    a_encode(report)
    q2, q1 = report["q2"], report["q1"]
    assert q2["primary"]["nominal"]["mean"] == pytest.approx(0.04) and q2["primary"]["sign"] == "positive"
    assert q1["primary"]["nominal"]["mean"] == pytest.approx(0.02)
    assert q2["secondary"]["accuracy"]["mean"] == pytest.approx(10.0)
    assert q2["secondary"]["prefix_rule"]["mean"] == pytest.approx(0.5)
    assert q2["secondary"]["regret_immediate"]["mean"] == pytest.approx(0.04)
    assert q1["secondary"]["random_call_loss"]["mean"] == pytest.approx(1 / 3)
    assert q1["choices"]["p0"]["kev"] == {"C3": 64} and q1["same_choice"] == {"count": 0, "of": 128}
    reversed_sign = E._pair_row(h2[0]["actions"]["2"], h2[0]["actions"]["0"])
    assert reversed_sign["loss"] == pytest.approx(-0.04) and reversed_sign["accuracy"] == pytest.approx(-10.0)


def test_a_bootstrap_draws_whole_roots_within_strata(a_roster):
    index = E.bootstrap_roots({"a": 3, "b": 5}, draws=2000)
    assert index["a"].shape == (2000, 3) and index["b"].shape == (2000, 5)
    assert set(index["a"].ravel()) == {0, 1, 2} and set(index["b"].ravel()) == set(range(5))
    assert all(np.array_equal(index[k], v) for k, v in E.bootstrap_roots({"a": 3, "b": 5}, draws=2000).items())
    policy = np.array([0.0, 10.0, 20.0])
    reference = policy + 0.04
    whole = (reference[index["a"]] - policy[index["a"]]).mean(axis=1)
    rows = np.random.default_rng(1).integers(0, 3, size=(2000, 3))
    independent = reference[index["a"]].mean(axis=1) - policy[rows].mean(axis=1)
    assert np.ptp(whole) < 1e-9 and np.std(independent) > 1
    h2, h1, statuses = a_case(a_roster)
    h2 = [{**v, "actions": {**v["actions"], "0": a_out(1.08 if v["p"] else 1.0)}} for v in h2]
    nominal = E.score_e4(a_bundle(), h2, h1, a_roster, statuses)["q2"]["primary"]["nominal"]
    assert (nominal["low"], nominal["high"]) == pytest.approx((0.04, 0.04))  # no variance within strata
    pooled = np.random.default_rng(1).choice([0.0, 0.08], size=(2000, 192)).mean(axis=1)
    assert np.quantile(pooled, 0.9875) - np.quantile(pooled, 0.0125) > 0.005


def a_charges(engineering=0.689, development=None, gpu=0.68, tests=540.0):
    def charge(kind, units, cpu_s, gpu_s):
        return {"part": kind, "units": units, "cpu_s": cpu_s, "gpu_s": gpu_s, "kind": kind}
    charges = [charge("tests", 0, tests, 0.0), charge("engineering", 240, 240 * engineering, 240 * gpu)]
    if development:
        charges += [charge("start", 0, 720 - 240 * engineering, 0.0),
                    charge("development", 9216, 9216 * development, 9216 * gpu)]
    return charges


def test_a_gates_and_cost():
    cost = E.estimate_e4_cost()
    assert cost["parts"] == {"e4_eng": 240, "e4_d1": 2880, "e4_d2": 3456, "e4_d3": 2880, "e4_h2": 3840, "e4_h1": 3840}
    assert (cost["units"], round(cost["gpu_h"], 4), round(cost["cpu_h"], 4)) == (17136, 3.4868, 3.6415)
    assert E.check_gate("h2", a_charges(development=0.703))["passes"]
    assert not E.check_gate("h2", a_charges(development=0.704))["passes"]
    table = E.check_gate("h2", a_charges(development=0.680))
    assert (round(table["remaining_cpu_h"], 3), round(table["required_cpu_h"], 3)) == (1.709, 1.596)
    start = E.check_gate("start", a_charges(0.689))
    assert start["passes"] and round(start["limit_cpu_s_per_unit"], 3) == 0.689
    assert not E.check_gate("start", a_charges(0.690))["passes"]
    assert E.check_gate("start", a_charges(0.690, tests=0.0))["limit_cpu_s_per_unit"] == 0.700
    assert E.check_gate("h2", a_charges(development=0.68, gpu=0.955))["gpu_passes"]
    assert not E.check_gate("h2", a_charges(development=0.68, gpu=0.956))["passes"]
    for bad in (math.nan, math.inf, -1.0):  # a comparison with NaN must not open a gate
        with pytest.raises(ValueError):
            E.remaining_allowance([{"part": "x", "units": 1, "cpu_s": bad, "gpu_s": 0.0, "kind": "start"}])
    # Broken controls: the 4.0 cap as ceiling, and test charges left out, pass what must fail.
    for wrong in ({"stage_cpu_h": 4.0}, {}):
        tests = 540.0 if wrong else 0.0
        assert E.check_gate("h2", a_charges(development=0.704, tests=tests), **wrong)["passes"]
        assert E.check_gate("start", a_charges(0.690, tests=tests), **wrong)["passes"]
    repeated = a_charges(0.689)
    repeated[1]["units"] = 241
    with pytest.raises(ValueError):
        E.check_gate("start", repeated)
    assert E.check_gate("start", repeated, engineering_completed=240)["cpu_s_per_unit"] == pytest.approx(0.689)


def test_a_d3_root_that_fails_in_epoch_7(a_roster):
    views = a_hand_d3(a_roster)
    views[2] = a_arm_view(a_entry(a_roster, "e4_d3", 2), 2.5, (1.0, 0.9, 1.0, 1.0), finished=6)
    gains = E.call_gains(views[2])
    assert set(gains) == {3, 6}
    assert gains[3] == pytest.approx(1.402585, abs=1e-6) and gains[6] == pytest.approx(1.302585, abs=1e-6)
    trigger = E.fit_kev_trigger(views, {str(c): a_pair(c, 12) for c in (3, 6, 9)})
    assert [trigger[c]["rows"] for c in ("3", "6", "9")] == [96, 96, 95]
    X = np.array([[1.0, v["p"], (v["z"]["3"] - 1.0) / 0.5, 0.5] for v in views])
    y = np.array([0.1 if v["z"]["3"] == 1.5 else 0.3 - 0.4 for v in views])
    y[2] = 1.302585092994046  # G6 - V9 with V9 = 0

    def solve(keep):
        return np.linalg.lstsq(X[keep], y[keep], rcond=1e-10)[0]
    everyone = np.arange(96)
    assert trigger["6"]["beta"] == pytest.approx(solve(everyone).tolist(), abs=1e-9)
    assert not np.allclose(trigger["6"]["beta"], solve(everyone != 2), atol=1e-4)  # broken: root dropped
    late_cap = E.cap_development_target(20.0 - 1.0)
    assert late_cap != pytest.approx(gains[6], abs=0.5)  # broken: subtraction before the cap


def test_a_immediate_target_survives_a_later_failure(a_roster):
    later, at_once = a_out(immediate=1.1, fail=5), a_out(immediate=None, fail=4)
    assert E.score(later, "immediate", 3)[0] == 1.1 and E.score(later, "terminal", 3)[0] == 20.0
    assert E.score(at_once, "immediate", 3)[0] == E.score(at_once, "terminal", 3)[0] == 20.0
    views = [v for v in a_forks(a_roster, "e4_d1") if v["checkpoint"] == 3]

    def fit(out):
        return E.fit_predictor_pair([{**views[0], "actions": {**views[0]["actions"], "1": out}}, *views[1:]], 3, 10)
    valid, both_capped = fit(later), fit(a_out(LN10, LN10))
    assert valid["capped"] == 1 and fit(at_once)["capped"] == 2
    assert valid["immediate"] == pytest.approx(fit(a_out(LN10, 1.1))["immediate"], abs=1e-12)
    assert valid["immediate"] != pytest.approx(both_capped["immediate"], abs=1e-3)


def test_a_trigger_minimum_holds_at_every_checkpoint(a_roster):
    q1 = {str(c): a_pair(c, 12) for c in (3, 6, 9)}

    def d3(failures):
        return [a_arm_view(v, v["z"]["3"], (1.0, 0.8, 0.9, 1.0), finished=7) if v["slot"] < 2 * failures else v
                for v in a_hand_d3(a_roster)]
    assert E.fit_decisions(d3(12), q1)["trigger"]["9"]["by_prefix"] == {"0": 36, "1": 36}
    with pytest.raises(ValueError, match="trigger at checkpoint 9"):
        E.fit_decisions(d3(13), q1)
    at_three = Counter(v["p"] for v in d3(13) if 3 in E.call_gains(v))
    assert min(at_three.values()) == 48  # broken: a check at checkpoint 3 alone would pass
    d1 = a_forks(a_roster, "e4_d1")
    slots = [v["slot"] for v in d1 if v["checkpoint"] == 7 and v["p"] == 1]
    E.fit_all_q2([a_empty(v) if v["slot"] in slots[:6] else v for v in d1])
    with pytest.raises(ValueError, match="q2 at checkpoint 7"):
        E.fit_all_q2([a_empty(v) if v["slot"] in slots[:7] else v for v in d1])


def test_a_stratum_without_observation(a_roster):
    h2, h1, statuses = a_case(a_roster)

    def emptied(slots):
        views = [a_empty(v) if v["slot"] in slots else v for v in h2]
        return E.score_e4(a_bundle(), views, h1, a_roster, {**statuses, **{f"e4_h2/{s}": "empty" for s in slots}})
    one = emptied({0})["q2"]
    assert one["primary"]["label"] == "complete"
    assert one["primary"]["nominal"]["mean"] == pytest.approx(0.04 * 191 / 192)
    assert one["secondary"]["eligible"]["mean"] == pytest.approx(0.04) and one["secondary"]["eligible"]["n"] == 191
    cell = {v["slot"] for v in h2 if (v["checkpoint"], v["p"]) == (3, 0)}
    report = emptied(cell)
    q2 = report["q2"]
    assert q2["primary"]["nominal"]["status"] == "unavailable, n = 0"
    assert q2["primary"]["sensitivity"] == q2["primary"]["decision_line"] == "unavailable"
    assert q2["roots"]["c3_p0"] == {"planned": 32, "skipped": 0, "complete": 0, "empty": 32, "missing": 0}
    available = {g for g, r in q2["by_group"].items() if r["mean"] is not None}
    assert available == {"c3_p1", "c5_p0", "c5_p1", "c7_p0", "c7_p1", "checkpoint_5", "checkpoint_7", "prefix_0.01"}
    others = [q2["by_group"][g]["mean"] for g in ("c3_p1", "c5_p0", "c5_p1", "c7_p0", "c7_p1")]
    assert np.mean(others) == pytest.approx(0.04)  # broken: moving the weights would give this number
    assert q2["primary"]["nominal"]["mean"] is None
    assert report["q1"]["primary"]["label"] == "complete"


def test_a_failure_allowance_and_worked_example(a_roster):
    assert E.failure_allowance(0, 128) == pytest.approx(0.038874, abs=5e-7)
    assert E.failure_allowance(0, 192) == pytest.approx(0.026087, abs=5e-7)
    u = E.failure_allowance(1, 192)
    assert (1 - u) ** 192 + 192 * u * (1 - u) ** 191 == pytest.approx(0.00625)
    h2, h1, statuses = a_case(a_roster)
    report = E.score_e4(a_bundle(), h2, h1, a_roster, statuses)
    for part, d, low, high in (("q2", 0.04, -0.4817, 0.5617), ("q1", 0.02, -0.7575, 0.7975)):
        primary = report[part]["primary"]
        assert (primary["nominal"]["low"], primary["nominal"]["high"]) == pytest.approx((d, d))
        assert primary["sensitivity"]["low"] == pytest.approx(low, abs=6e-5)
        assert primary["sensitivity"]["high"] == pytest.approx(high, abs=6e-5)
        assert (primary["nominal_line"]["line"], primary["decision_line"]["line"]) == (1, 5)
        assert E.reading_line(d, d, primary["minimum_effect"])[0] == 1  # broken: U = 0 would allow line 1
    h2[0] = {**h2[0], "actions": {**h2[0]["actions"], "2": a_out(fail=9)}}
    q2 = E.score_e4(a_bundle(), h2, h1, a_roster, statuses)["q2"]
    assert (q2["primary"]["k_minus"], q2["primary"]["k_plus"], q2["secondary"]["raw"]["n"]) == (1, 0, 191)
    assert q2["primary"]["nominal"]["mean"] == pytest.approx((191 * 0.04 + 1.04 - 20) / 192)
    assert q2["primary"]["core"]["mean"] == pytest.approx(191 * 0.04 / 192)
    assert q2["primary"]["u_minus"] == pytest.approx(u)


def test_a_failure_allowance_at_the_edge():
    for n in (128, 192):
        assert E.failure_allowance(n - 1, n) == E.failure_allowance(n, n) == 1
        slack = [n * E.failure_allowance(k, n) - 1 - k for k in range(n - 1)]
        assert min(slack) == pytest.approx(0.883, abs=1e-3)
        assert n * E._upper_root(n - 1, n) - 1 < n - 1  # broken: the search violates the condition here
        assert E._binomial_cdf(n, n, 0.999) == pytest.approx(1.0)  # and at k = n there is no root to find


def test_a_one_missing_root_closes_only_its_part(a_roster):
    h2, h1, statuses = a_case(a_roster)
    full = E.score_e4(a_bundle(), h2, h1, a_roster, statuses)
    lost = E.score_e4(a_bundle(), h2[1:], h1, a_roster, {**statuses, "e4_h2/0": "missing"})
    primary = lost["q2"]["primary"]
    assert primary["label"] == "incomplete and descriptive" and primary["n_planned"] == 192
    assert primary["sensitivity"] == primary["decision_line"] == "unavailable"
    assert primary["nominal"]["mean"] == pytest.approx(0.04) and primary["nominal"]["n"] == 191
    assert lost["q2"]["roots"]["c3_p0"]["missing"] == 1
    assert a_encode(lost["q1"]) == a_encode(full["q1"])
    lowered = E.sensitivity_interval(0.04, 0.04, 0, 0, 191)
    assert all(math.isfinite(x) for x in lowered) and primary["sensitivity"] != lowered  # broken: n lowered
    breach = E.score_e4(a_bundle(), h2, h1, a_roster, statuses, breach=True)
    assert all(breach[part]["primary"]["decision_line"] == "unavailable" for part in ("q2", "q1"))
    assert breach["q1"]["primary"]["label"] == "descriptive, blindness not established"
    with pytest.raises(ValueError):
        E.score_e4(a_bundle(), h2[1:], h1, a_roster, statuses)


def test_a_reading_rule_takes_the_first_matching_line():
    m = 0.028546700
    cases = (((0.03, 0.05), 1), ((-0.01, 0.01), 2), ((0.001, 0.01), 2), ((0.001, 0.04), 3), ((-0.04, -0.001), 4),
             ((-0.04, 0.04), 5), ((m, 0.05), 3))
    assert [E.reading_line(*interval, m)[0] for interval, _ in cases] == [line for _, line in cases]

    def wrong_order(low, high):
        return 3 if low > 0 else E.reading_line(low, high, m)[0]
    assert wrong_order(0.001, 0.01) != 2
# ==== part B ====
import json
import shutil

import pytest

from r1.c3 import sgd_dl_e4 as B4

B_RUN = {"ended": True, "gpu_free": True}
B_DIGESTS = {"code": "c" * 64, "input": "i" * 64, "design": "d" * 64}
B_REC = {"q2": {"immediate": 0, "terminal": 1}, "q2_transfer": None, "prefix_rule": 1}


def b_entry(name="e4_d1", slot=0):
    spec = B4.SETS[name]
    return {"set": name, "slot": slot, "root": spec["first"] + slot, "prefix": slot % 2, "p": slot % 2,
            "checkpoint": 7 if spec["kind"] == "fork" else None, "end": spec["end"],
            "seeds": {"init": slot, "orders": [1, 2], "path": [3]}, "path_rates": []}


def b_refused(match, call, *args, **kw):
    with pytest.raises(ValueError, match=match):
        call(*args, **kw)


def b_receipt(out, kind, path, sha=None):
    target = out.parent / f"{out.name}-{kind}-{'wrong' if sha else 'good'}.json"
    sha = sha or B4.hashlib.sha256(path.read_bytes()).hexdigest()
    target.write_text(B4.json.dumps({"kind": kind, "sha256": sha, "branch": "coord/compute"}))
    return target


def b_charge(units=0, cpu=1.0, kind="development"):
    return {"part": "e4_d1", "units": units, "cpu_s": cpu, "gpu_s": 1.0, "kind": kind}


def b_failure(epoch):
    return {"epoch": epoch, "trigger": "nonfinite_loss", "loss": None}


def b_state(n):
    return B4._bsha(f"state {n}".encode())


def b_visible(lab, e):
    """Names, sizes and clear content of a root, without digests, seeds, slot and root."""
    def clean(v):
        if isinstance(v, dict):
            return {k: len(x) if k == "sealed" else clean(x) for k, x in v.items()
                    if k not in ("seeds", "slot", "root")}
        if isinstance(v, list):
            return [clean(x) for x in v]
        return "digest" if isinstance(v, str) and B4.re.fullmatch("[0-9a-f]{64}", v) else v

    folder, seen = lab.folder(e), {}
    for path in folder.rglob("*"):
        name, raw = path.relative_to(folder).as_posix(), path.read_bytes() if path.is_file() else b""
        clear = name.endswith((".json", ".jsonl")) or name == "decisions.sealed"
        seen[name] = len(raw), clean([B4.json.loads(line) for line in raw.splitlines()]) if clear else None
    return seen


class BLab:
    """Drives the record functions as the runner does; returning early is the state after a kill."""

    def __init__(self, out, key, cert):
        self.out, self.key, self.cert, self.locked = out, key, cert, None
        out.mkdir()
        B4.open_lease(out, "L1", B_DIGESTS, 1000.0)
        bundle = dict.fromkeys(B4.FREEZE_KEYS)
        bundle.update(schema="paperc_sgd_dl_e4_freeze/v1",
                      public_key_sha256=B4.hashlib.sha256(cert.read_bytes()).hexdigest())
        B4.write_freeze(out, bundle)
        self.freeze = b_receipt(out, "freeze", out / "freeze.json")

    def folder(self, e, attempt=1):
        return B4.root_folder(self.out, e, attempt)

    def status(self, e):
        return B4.root_status(self.out, e, B4.read_run(self.out), B_RUN)["status"]

    def claim(self, e, attempt=1):
        B4.claim_root(self.out, e, attempt, B_RUN, self.freeze)

    def prefix(self, e, attempt=1, kill=None, fail=None, broken=False):
        """broken: a runner that stops writing after the failure, also on a held-out root."""
        self.claim(e, attempt)
        B4.write_prefix(self.out, e, attempt, 0, b_state(0), ["o"])
        last, held = B4.prefix_end(e), B4.SETS[e["set"]]["held_out"]
        lost = {B4.TRACE_LOSS: float("nan")}, b_failure(fail)
        for n in range(1, last + 1):
            B4.begin_epoch(self.out, e, attempt, "prefix", n)
            if kill == n:
                return
            if fail == n and (broken or not held):
                break
            if fail is None or n < fail:
                B4.write_prefix(self.out, e, attempt, n, b_state(n), f"o{n}", {B4.TRACE_LOSS: 0.5}, 50.0,
                                certificate=self.cert)
            else:
                kw = {"trace": lost[0], "failure": lost[1]} if n == fail else {"run": False}
                B4.write_prefix(self.out, e, attempt, n, None, f"o{n}", certificate=self.cert, **kw)
        if fail is not None:
            B4.close_empty_root(self.out, e, attempt, *lost, None, self.cert)
            return
        B4.finish_prefix(self.out, e, attempt, b"weights", b_state(last), ["r"], 0.5)
        if e["set"] == "e4_h2":
            B4.record_recommendation(self.out, e, attempt, B_REC, self.freeze)

    def expose(self, e, attempt=1):
        B4.record_exposure(self.out, e, attempt, {"cpu_s": 1.0, "gpu_s": 2.0}, self.freeze, self.locked)

    def branches(self, e, fail=None, loss=0.25, accuracy=60.0, kill=None, broken=False):
        rows, finished = [], e["end"]
        goes_on = B4.SETS[e["set"]]["held_out"] and not broken
        for arm in B4.required_arms(e):
            first = B4.first_epoch(e, arm)
            run = arm[0] != "C" or first - 1 <= finished
            for n in range(first, e["end"] + 1):
                if not (run or goes_on):
                    break
                if e["set"] == "e4_h1" and arm == "N" and n - 1 in (3, 6, 9):
                    B4.append_decision(self.out, e, 1, n - 1, {"z": 0.5, "action": 1} if run else None,
                                       self.cert)
                B4.begin_epoch(self.out, e, 1, arm, n)
                if kill == (arm, n):
                    return rows, finished
                bad = b_failure(n) if run and (fail or {}).get(arm) == n else None
                result = ({B4.TRACE_LOSS: None if bad else loss}, bad, None if bad else accuracy)
                rows.append(B4.write_branch(self.out, e, 1, arm, n, *(result if run else (None, None, None)),
                                            self.cert, run=run))
                if bad:
                    finished = n - 1 if arm == "N" else finished
                    run = False
        return rows, finished

    def complete(self, e, prefix=True, **kw):
        if prefix:
            self.prefix(e)
        self.expose(e)
        rows, finished = self.branches(e, **kw)
        z = 0.5 if e["checkpoint"] else {str(c): 0.5 if c <= finished else None for c in (3, 6, 9)}
        B4.write_final_receipt(self.out, e, 1, rows, z, self.cert)

    def state(self, entries, left=1e6, lease="L1", digests=B_DIGESTS):
        have = {"left_s": left, "rate_s": 1.0, "unused_s": 10.0}
        return B4.continuation_state(self.out, {"entries": entries}, B_RUN, lease, digests,
                                     {"cpu": have, "gpu": have})

    def lock(self):
        entries = [b_entry("e4_h2", s) for s in range(192)]
        for e in entries:
            self.folder(e).mkdir(parents=True, exist_ok=True)  # a bare folder is a missing root
        B4.lock_predictions(self.out, {"entries": entries}, self.freeze)
        self.locked = b_receipt(self.out, "lock", self.out / "lock.json")

    def end(self, entries):
        step = B4.record_next_step(self.out, self.state(entries))
        B4.write_terminal_record(self.out, {"entries": entries}, B_RUN, step)


@pytest.fixture(scope="module")
def b_keys(tmp_path_factory):
    folder = tmp_path_factory.mktemp("seal")
    key, cert = folder / "key.pem", folder / "cert.pem"
    B4.subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-subj", "/CN=e4-test",
                       "-days", "2", "-keyout", str(key), "-out", str(cert)], check=True, capture_output=True)
    return key, cert


@pytest.fixture
def blab(tmp_path, b_keys):
    return BLab(tmp_path / "out", *b_keys)


def test_b_files_and_ledger(tmp_path):
    B4.write_once(tmp_path / "a", b"1")
    b_refused("exists already", B4.write_once, tmp_path / "a", b"2")
    assert (tmp_path / "a").read_bytes() == b"1" and [p.name for p in tmp_path.iterdir()] == ["a"]
    path = tmp_path / "l.jsonl"
    for n in range(3):
        B4.append_ledger(path, "x", {"v": n})
    good = path.read_bytes()
    assert [e["body"]["v"] for e in B4.read_ledger(path)] == [0, 1, 2]
    lines = good.splitlines(keepends=True)
    for broken in (good.replace(b'"v":1', b'"v":7').replace(b'"v": 1', b'"v": 7'), lines[0] + lines[2], good[:-5]):
        path.write_bytes(broken)
        b_refused("ledger", B4.read_ledger, path)


def test_b_next_step_mandatory_or_forbidden(blab):
    dev, held = b_entry(), b_entry("e4_h2")
    # 7 prefix epochs and 3 branches of 3 epochs are 16 units; 10 s are unused allowances
    assert B4.next_step(blab.state([dev], left=26.0))["next"] == [dev]
    assert B4.next_step(blab.state([dev], left=25.9))["action"] == "terminal"
    assert B4.next_step(blab.state([held], left=27.7))["action"] == "continue"
    assert B4.next_step(blab.state([held], left=27.5))["action"] == "terminal"
    assert B4.next_step(blab.state([dev], lease="L2"))["action"] == "terminal"
    assert B4.next_step(blab.state([dev], digests={**B_DIGESTS, "code": "x"}))["action"] == "terminal"
    blab.prefix(dev, kill=2)
    other = b_entry(slot=1)
    step = B4.record_next_step(blab.out, blab.state([held, other, dev]))
    assert (step["restart"], step["next"]) == (dev, [other, held])
    b_refused("mandatory", B4.write_terminal_record, blab.out, {"entries": [dev]}, B_RUN, step)
    B4.enter_run(blab.out, "stop", {"reason": "unclear GPU identity"})
    assert B4.next_step(blab.state([dev]))["action"] == "terminal"


def test_b_h2_lock_prepared_roots_and_continuation(blab):
    a, b, c, d = four = [b_entry("e4_h2", s) for s in range(4)]
    wrong = b_receipt(blab.out, "freeze", None, "f" * 64)
    b_refused("freeze receipt", B4.claim_root, blab.out, a, 1, B_RUN, wrong)
    blab.prefix(a)
    blab.prefix(b)
    blab.prefix(c, fail=2)
    blab.prefix(d, kill=2)  # kill in the prefix phase
    step = B4.next_step(blab.state(four[::-1]))
    assert (step["restart"], step["prepared"], step["next"]) == (d, [a, b], [])
    b_refused("restart refused: prepared", blab.claim, a, 2)
    b_refused("interrupted before the lock", blab.lock)
    B4.reconcile_attempt(blab.out, d, b_charge(2))
    blab.prefix(d, 2)
    b_refused("lock", blab.expose, a)
    blab.lock()
    lock = B4.json.loads((blab.out / "lock.json").read_text())
    states = [r["status"] for r in lock["entries"]]
    assert (len(states), states[:4], states.count("MISSING")) == (192, ["READY", "READY", "EMPTY", "READY"], 188)
    slots = list(range(192))
    B4.check_lock(lock, slots)
    for rows in (lock["entries"][:2] + lock["entries"][3:], lock["entries"] + lock["entries"][:1]):
        b_refused("one entry for each slot", B4.check_lock, {"entries": rows}, slots)
    step = B4.next_step(blab.state(four))  # kill just after the lock
    assert (step["action"], step["restart"], step["prepared"]) == ("continue", None, [a, b, d])
    good, blab.locked = blab.locked, b_receipt(blab.out, "lock", None, "f" * 64)
    b_refused("lock receipt", blab.expose, a)
    assert blab.status(a) == "prepared"
    blab.locked = good
    blab.complete(a, prefix=False, fail={"0": 8, "1": 8})
    step = B4.next_step(blab.state(four))  # kill between two branch roots
    assert blab.status(a) == "complete" and step["prepared"] == [b, d]
    blab.expose(b)
    B4.begin_epoch(blab.out, b, 1, "0", 8)  # first step done, no output
    assert blab.status(b) == "missing" and B4.next_step(blab.state(four))["prepared"] == [d]
    (blab.folder(d, 2) / "checkpoint.pt").write_bytes(b"other")
    assert "STOP" in B4.next_step(blab.state(four))["reason"]
    b_refused("checkpoint differs", blab.expose, d, 2)


def test_b_h1_decision_precedes_epoch(blab):
    good, bad = b_entry("e4_h1"), b_entry("e4_h1", 1)
    for e in (good, bad):
        blab.prefix(e)
        blab.expose(e)
    b_refused("no recorded decision", B4.begin_epoch, blab.out, good, 1, "N", 4)
    blab.branches(good, kill=("N", 4))
    assert len(B4.check_decisions(blab.out, good, 1)) == 1
    # broken control: the epoch enters the ledger first and the decision follows
    head = {"n": 0, "sha256": B4.ZERO_SHA}
    B4.enter_phase(blab.out, bad, 1, "branch", {"arm": "N", "epoch": 4, "decisions": head})
    b_refused("precede", B4.append_decision, blab.out, bad, 1, 3, {"z": 0.5}, blab.cert)
    B4.append_ledger(blab.folder(bad) / "decisions.sealed", "decision", {"checkpoint": 3})
    b_refused("precede", B4.check_decisions, blab.out, bad, 1)


def test_b_test_counter_is_cumulative(tmp_path):
    ledger = tmp_path / "tests.jsonl"
    assert B4.run_counted_tests(ledger, ["sh", "-c", "exit 3"], 5)[0] == 3  # a failed run counts
    code, spent = B4.run_counted_tests(ledger, ["sh", "-c", "while :; do :; done"], 0.3)
    assert code < 0 and spent > 0.2 and B4.tests_cpu_used(ledger) >= spent
    B4.append_ledger(ledger, "tests_start", {"reserve_s": 538.0})  # a killed run keeps its reservation
    b_refused("540 CPU seconds", B4.run_counted_tests, ledger, ["true"], 3)
    assert B4.tests_cpu_used(tmp_path / "new.jsonl") == 0  # a counter that restarts would allow the run


def test_b_clock_and_charges_continue(blab):
    run = B4.read_run(blab.out)
    assert B4.gpu_clock(run, 1500.0) == 500.0
    b_refused("never restarts", B4.open_lease, blab.out, "L1", B_DIGESTS, 15000.0)
    B4.record_next_step(blab.out, blab.state([b_entry()]))
    B4.require_gpu_time(blab.out, 18999.0)
    b_refused("18,000", B4.require_gpu_time, blab.out, 19000.0)  # a restarted clock would show 4,000 s
    B4.post_charge(blab.out, b_charge(cpu=13000.0))
    B4.release_lease(blab.out, 9000.0)
    assert B4.gpu_clock(B4.read_run(blab.out), 99999.0) == 8000.0
    B4.require_cpu_room(blab.out, 1040.0)
    b_refused("3.90", B4.require_cpu_room, blab.out, 1041.0)
    B4.post_charge(blab.out, b_charge(cpu=1000.0, kind="scoring"))
    b_refused("3.90", B4.post_charge, blab.out, b_charge(cpu=41.0, kind="scoring"))
    assert sum(c["cpu_s"] for c in B4.read_charges(B4.read_run(blab.out))) == 14041.0


def test_b_next_step_sees_no_outcome(tmp_path, b_keys):
    done, fresh, states = b_entry("e4_h1"), b_entry("e4_h1", 1), []
    for name, n_fails, loss in (("a", 4, 0.25), ("b", 5, 2.0)):
        lab = BLab(tmp_path / name, *b_keys)
        lab.complete(done, fail={"N": n_fails, "C3": 4}, loss=loss)
        states.append(lab.state([done, fresh]))
    assert states[0] == states[1] and B4.next_step(states[0]) == B4.next_step(states[1])
    assert B4.next_step(states[0])["next"] == [fresh]
    for extra in ("loss", "approval"):
        b_refused("must not see", B4.next_step, {**states[0], extra: 1})


def test_b_second_claim_and_retry_after_exposure(blab):
    a, b = b_entry(), b_entry(slot=1)
    blab.claim(a)
    b_refused("claimed already", blab.claim, a)
    (blab.folder(a) / "claim.json").unlink()
    b_refused("claimed already", blab.claim, a)
    blab.folder(a).parent.rename(blab.out / "gone")
    b_refused("claimed already", blab.claim, a)  # the ledger of the run still knows it
    blab.prefix(b)
    blab.expose(b)
    b_refused("restart refused: missing", blab.claim, b, 2)


def test_b_no_outcome_in_clear(blab, capfd):
    marks = (b"0.123456789", b"61.4321", b"nonfinite_loss")

    def leaks(folder):
        return {m for p in folder.rglob("*") if p.is_file() for m in marks if m in p.read_bytes()}

    done, killed, empty, dev = b_entry("e4_h1"), b_entry("e4_h1", 1), b_entry("e4_h1", 2), b_entry()
    kw = dict(loss=0.123456789, accuracy=61.4321)
    blab.complete(done, fail={"N": 5, "C3": 5}, **kw)
    blab.prefix(killed)
    blab.expose(killed)
    blab.branches(killed, kill=("N", 5), **kw)
    blab.prefix(empty, fail=2)
    b_refused("public key", B4.write_branch, blab.out, killed, 1, "N", 5, {B4.TRACE_LOSS: 0.123456789},
              None, 61.4321)
    with pytest.raises(ValueError) as error:
        B4.seal_record(blab.out / "x.sealed", {"loss": 0.123456789}, blab.out / "no-certificate")
    said = capfd.readouterr()
    assert "0.123" not in str(error.value) + said.out + said.err and not (blab.out / "x.sealed").exists()
    assert leaks(blab.out) == set()
    blab.complete(dev, fail={"1": 8}, **kw)  # control: the search finds records in clear
    assert leaks(blab.out) == set(marks)


def test_b_sealed_records_need_the_key(tmp_path, b_keys):
    key, cert = b_keys
    record, path = {"loss": 0.75}, tmp_path / "r.sealed"
    row = B4.seal_record(path, record, cert)
    raw = path.read_bytes()
    assert B4.open_sealed(raw, key) == (record, row["content"])
    assert row["stored"] == B4.hashlib.sha256(raw).hexdigest() and b"0.75" not in raw
    b_refused("cannot be opened", B4.open_sealed, raw, cert)
    b_refused("sealed record", B4.open_sealed, raw[:-1] + bytes([raw[-1] ^ 1]), key)
    b_refused("sealed record", B4.open_sealed, b'{"record": {"loss": 0.75}, "salt": "0"}', key)


def test_b_held_out_layout_shows_no_outcome(blab):
    # slots of one parity share the cell
    whole, late, stops2 = [b_entry("e4_h2", s) for s in (0, 2, 4)]
    calm, seven, one, three, stops1 = [b_entry("e4_h1", s) for s in (0, 2, 4, 6, 8)]
    cut, cut_failed, stops0 = [b_entry("e4_h1", s) for s in (1, 3, 5)]
    for e in (whole, late, stops2):
        blab.prefix(e)
    blab.lock()
    blab.complete(whole, prefix=False)
    blab.complete(late, prefix=False, fail={"0": 9})
    blab.complete(calm)
    blab.complete(seven, fail={"N": 7})
    blab.prefix(one, fail=1)
    blab.prefix(three, fail=3)
    blab.prefix(cut, kill=3)
    blab.prefix(cut_failed, kill=3, fail=1)  # killed in an epoch that is not run
    for a, b in ((whole, late), (calm, seven), (one, three), (cut, cut_failed)):
        assert b_visible(blab, a) == b_visible(blab, b)
    assert len(B4.read_decisions(blab.folder(seven))) == 3
    # the restart fails again; two attempts side by side must not show where
    B4.reconcile_attempt(blab.out, cut_failed, b_charge(3))
    blab.prefix(cut_failed, 2, fail=1)
    first, second = [[B4._bload(blab.folder(cut_failed, a) / f"prefix-{n}.json")["state_sha256"]
                      for n in (1, 2)] for a in (1, 2)]
    assert first == second and first[0] != b_state(1)
    # broken control: a runner that stops writing after the failure gets no receipt
    b_refused("an arm has a gap", blab.complete, stops2, prefix=False, fail={"0": 9}, broken=True)
    b_refused("an arm has a gap", blab.complete, stops1, fail={"N": 7}, broken=True)
    b_refused("planned prefix", blab.prefix, stops0, fail=1, broken=True)
    assert blab.status(stops2) == blab.status(stops1) == "missing"
    b_refused("one block", B4._bcover, blab.out, {"trace": "x" * 70000}, blab.cert)
    # the views are those of today: a development twin keeps the layout without the rule
    twin, entries = b_entry(), [whole, late, calm, seven, one, three, cut_failed]
    blab.complete(twin, fail={"0": 9})
    blab.end(entries)
    found = B4.load_views(blab.out, entries, blab.key)
    assert found["missing"] == []
    views = found["views"]
    plain = B4.load_views(blab.out, [twin])["views"][0]
    names = ("set", "slot", "root")
    assert {k: v for k, v in views[1].items() if k not in names} == {
        k: v for k, v in plain.items() if k not in names}
    assert (views[2]["refers_to_N"], views[2]["no_call_finished"]) == ([], calm["end"])
    assert (views[3]["refers_to_N"], views[3]["no_call_finished"]) == (["C9"], 6)
    assert views[3]["z"] == {"3": 0.5, "6": 0.5, "9": None}
    assert views[3]["arms"]["N"] == views[3]["arms"]["C9"] == {
        "immediate": 0.25, "terminal": None, "accuracy": None, "accuracy_immediate": 60.0, "failure": b_failure(7)}
    assert views[3]["arms"]["C3"]["terminal"] == 0.25
    assert [(v["empty"], v["arms"], v["no_call_finished"]) for v in views[4:]] == [
        (True, {}, 0), (True, {}, 2), (True, {}, 0)]
    # real units: one epoch of the late root, and N after 7 and all of C9 were not run
    end = calm["end"]
    h1 = 2 * B4.root_units(calm) - (end - 7) - (end - 9) + 1 + 3 + 2
    assert found["started_units"] == {"e4_h2": 31, "e4_h1": h1}
    closed = B4.load_views(blab.out, entries)
    assert closed["views"] == [] and closed["started_units"]["e4_h2"] == 32
    assert B4._bload(blab.out / "terminal.json")["started_units_upper_bound"] == ["e4_h2", "e4_h1"]
    (blab.folder(calm) / "failed.json").write_text("{}")
    b_refused("visible layout", B4.verify_complete_root, blab.out, calm)


def test_b_missing_session_record():
    log = {"id": "s1", "user": "u", "start": "t0", "end": "t1", "commands": []}
    full = {**log, "published_sha256": B4._bsha(B4._bjson(log))}
    assert B4.blindness_label([full], ["s1"]) == "confirmatory"
    label = "descriptive, blindness not established"
    assert B4.blindness_label([full], ["s1", "s2"]) == label
    assert B4.blindness_label([{**full, "end": None}], ["s1"]) == label
    assert B4.blindness_label([full], ["s1"], ["key used"]) == label


def test_b_kills_classify(blab):
    done, prefix, branch, writing, cut, fresh = entries = [b_entry(slot=s) for s in range(6)]
    blab.complete(done)
    blab.prefix(prefix, kill=3)
    blab.prefix(branch)
    blab.expose(branch)  # after the exposure, before the first step
    assert blab.status(branch) == "missing"
    blab.branches(branch, kill=("1", 9))
    blab.prefix(writing)
    blab.expose(writing)
    blab.branches(writing, kill=("0", 8))  # first step done, no output
    assert blab.status(writing) == "missing"
    (blab.folder(writing) / "0").mkdir()
    (blab.folder(writing) / "0" / ".epoch-8.json.part").write_bytes(b'{"se')
    blab.prefix(cut, kill=3)
    assert blab.status(cut) == "interrupted"
    path = blab.folder(cut) / "ledger.jsonl"
    path.write_bytes(path.read_bytes()[:-9])
    found = B4.classify_roots(blab.out, {"entries": entries}, B_RUN)
    assert [r["status"] for r in found["roots"]] == [
        "complete", "interrupted", "missing", "missing", "missing", "unstarted"]
    cell = found["cells"]["e4_d1/0/7"]
    assert (cell["planned"], cell["claimed"], cell["complete"], cell["missing"]) == (3, 3, 1, 2)
    alive = B4.prove_no_exposure(blab.out, prefix, 1, {"ended": False, "gpu_free": True})
    assert not alive["proved"] and B4.prove_no_exposure(blab.out, prefix, 1, B_RUN)["proved"]


def test_b_kill_before_and_during_exposure_record(blab):
    before, part, file, ledger, torn = [b_entry(slot=s) for s in range(5)]
    for e in (before, part, file, ledger, torn):
        blab.prefix(e)
        assert blab.status(e) == "interrupted"
    B4.reconcile_attempt(blab.out, before, b_charge(7))
    blab.prefix(before, 2)
    blab.expose(before, 2)
    (blab.folder(part) / ".exposure.json.part").write_bytes(b"{")
    (blab.folder(file) / "exposure.json").write_bytes(b"{}")
    for e in (ledger, torn):  # the ledger of the root is ahead of the ledger of the run
        B4.append_ledger(blab.folder(e) / "ledger.jsonl", "exposed", {}, B4._btag(e, 1))
    for e in (part, file, ledger):
        assert blab.status(e) == "missing"
        b_refused("restart refused: missing", blab.claim, e, 2)
    with open(blab.out / "run.jsonl", "ab") as handle:
        handle.write(b'{"attempt":1,"bo')
    b_refused("torn", blab.claim, torn, 2)
    assert B4.mend_run_ledger(blab.out) and not B4.mend_run_ledger(blab.out)
    b_refused("restart refused: missing", blab.claim, torn, 2)
    assert B4.next_step(blab.state([torn, b_entry(slot=5)]))["next"] == [b_entry(slot=5)]


def test_b_kill_at_prefix_failure(blab):
    early, closed = b_entry(), b_entry(slot=1)
    blab.prefix(early, kill=2)
    B4.enter_phase(blab.out, early, 1, "empty", {})  # killed before the final record
    assert blab.status(early) == "interrupted"
    B4.reconcile_attempt(blab.out, early, b_charge(2))
    blab.prefix(early, 2, fail=2)
    blab.prefix(closed, fail=2)
    for e in (early, closed):
        assert blab.status(e) == "empty"
        b_refused("restart refused: empty", blab.claim, e, 2)


@pytest.mark.parametrize("held", [False, True])
@pytest.mark.parametrize("gap", ["name", "both", "run"])
@pytest.mark.parametrize("failed", [False, True])
def test_b_kill_after_the_synced_receipt(blab, monkeypatch, held, gap, failed):
    """The receipt is the final record: the root is neither run again nor called missing."""
    e = b_entry("e4_h1" if held else "e4_d1")
    later, real = b_entry("e4_h1" if held else "e4_d1", 1), getattr(B4, "enter_run" if gap == "run" else "enter_phase")

    def kill(*args):
        if "receipt" in args:
            raise KeyboardInterrupt
        return real(*args)

    with monkeypatch.context() as patch:
        patch.setattr(B4, "enter_run" if gap == "run" else "enter_phase", kill)
        with pytest.raises(KeyboardInterrupt):
            blab.prefix(e, fail=2) if failed else blab.complete(e)
    if gap == "name":  # killed between the link and the removal of the first name
        B4.os.link(blab.folder(e) / "receipt.json", blab.folder(e) / ".receipt.json.part")
    # broken control: without the entry a failed root is run again and a finished one is lost
    assert blab.status(e) == ("interrupted" if failed and gap != "run" else "missing")
    if gap != "run":  # the reconciliation itself is killed between its two entries
        with monkeypatch.context() as patch:
            patch.setattr(B4, "enter_run", lambda *a: (_ for _ in ()).throw(KeyboardInterrupt()))
            with pytest.raises(KeyboardInterrupt):
                B4.enter_last_receipt(blab.out, [later, e])
        assert blab.status(e) == "missing"
    assert B4.enter_last_receipt(blab.out, [later, e]) and not B4.enter_last_receipt(blab.out, [later, e])
    assert blab.status(e) == ("empty" if failed else "complete")
    assert B4.verify_complete_root(blab.out, e)["empty"] is failed
    b_refused("restart refused", blab.claim, e, 2)
    blab.complete(later)
    assert blab.status(later) == "complete"


@pytest.mark.parametrize("failed", [False, True])
@pytest.mark.parametrize("field", ["root", "slot", "attempt", "kind", "seeds", "path_rates", "claim_sha256", "units",
                                   "checkpoint_sha256", "exposure_sha256", "files", "own", "part", "text", None])
def test_b_only_a_fitting_receipt_is_entered(blab, monkeypatch, failed, field):
    """A receipt that names something else, or a second one, is not entered; section 8 stays as it was."""
    e, real = b_entry(), B4.enter_phase

    def kill(*args):
        if "receipt" in args:
            raise KeyboardInterrupt
        return real(*args)

    with monkeypatch.context() as patch:
        patch.setattr(B4, "enter_phase", kill)
        with pytest.raises(KeyboardInterrupt):
            blab.prefix(e, fail=2) if failed else blab.complete(e)
    path = blab.folder(e) / "receipt.json"
    if field == "own":  # the ledger of the root names another receipt
        B4.append_ledger(blab.folder(e) / "ledger.jsonl", "receipt", {"receipt_sha256": "0" * 64, "kind": "COMPLETE"},
                         B4._btag(e, 1))
    elif field == "part":
        path.rename(path.with_name(".receipt.json.part"))
    elif field == "text":
        path.write_bytes(path.read_bytes()[:-9])
    elif field:
        path.write_bytes(B4._bjson({**json.loads(path.read_bytes()), field: "other"}))
    fits = field is None or failed and field == "files"  # an empty root has none, the check of the root sees it
    assert B4.enter_last_receipt(blab.out, [e]) is fits
    kept = "interrupted" if failed and field != "own" else "missing"
    good = "missing" if field else "empty" if failed else "complete"
    assert blab.status(e) == (good if fits else kept)
    assert not B4.enter_last_receipt(blab.out, [e])


def test_b_changed_records_of_a_development_root(blab):
    """Prefix records of a root in clear: missing, extra, changed or exchanged ones are seen at use."""
    whole = [b_entry(slot=s) for s in range(5)]
    empty = [b_entry(slot=s) for s in range(5, 10)]
    for e in whole:
        blab.complete(e)
    for e in empty:
        blab.prefix(e, fail=3)
    assert {blab.status(e) for e in whole} == {"complete"} and {blab.status(e) for e in empty} == {"empty"}
    for group in (whole, empty):
        gone, extra, other, changed, good = [blab.folder(e) for e in group]
        (gone / "prefix-1.json").unlink()
        shutil.copy(extra / "prefix-2.json", extra / "prefix-8.json")
        shutil.copy(good / "prefix-1.json", other / "prefix-1.json")
        value = json.loads((changed / "prefix-1.json").read_bytes())
        (changed / "prefix-1.json").write_bytes(B4._bjson({**value, "order_sha256": "x"}))
        assert [blab.status(e) for e in group[:4]] == ["missing"] * 4
        assert blab.status(group[4]) in ("complete", "empty")


def test_b_a_prefix_record_of_another_root_is_seen_in_the_manifest(blab, monkeypatch):
    e, real = b_entry(), B4._brecord
    with monkeypatch.context() as patch:  # the wrong record is written before the manifest binds it
        patch.setattr(B4, "_brecord", lambda entry, *a: real({**entry, "root": 1077}, *a)
                      if a[1] == "prefix" and a[2] == 2 else real(entry, *a))
        with pytest.raises(ValueError, match="a prefix record differs"):
            blab.complete(e)
    assert blab.status(e) == "interrupted"  # seen before the exposure record


@pytest.mark.parametrize("name", ["e4_d3", "e4_h1"])
def test_b_an_arm_that_refers_to_n_has_no_records(blab, name):
    e = b_entry(name)
    blab.complete(e, fail={"N": 5, "C3": 5})
    n = {"status": "FAILED", "failure": b_failure(5), "first": 4, "last": 5, "count": 2,
         "records": [{"epoch": 4}, {"epoch": 5}]}
    refers = {"status": "REFERS_TO_N", "sha256": B4._bsha(B4._bjson(n))}
    arms = {"N": n, "C3": n, "C6": refers, "C9": refers}
    if name == "e4_h1":
        for arm in arms:
            rest = range((5 if arm in ("N", "C3") else B4.first_epoch(e, arm) - 1) + 1, e["end"] + 1)
            arms[arm] = {**arms[arm], "not_run": [{"epoch": k} for k in rest]}
        arms["C6"]["sha256"] = arms["C9"]["sha256"] = B4._bsha(B4._bjson(arms["N"]))
    body = {"z": {"3": 0.5, "6": None, "9": None}, "arms": arms, "units": B4.prefix_end(e) + 4}
    assert B4._bcheck_body(e, body) == 4
    body["arms"] = {**arms, "C6": {**arms["C6"], "records": [{"epoch": 10}]}}
    b_refused("refers to N wrongly", B4._bcheck_body, e, body)


@pytest.mark.parametrize("change", [{"root": 1077}, {"attempt": 2}, {"arm": "0"}, {"epoch": 3},
                                    {"failure": {"epoch": 1, "trigger": "nonfinite_validation", "loss": None}}, {}])
def test_b_the_failure_record_of_an_empty_root(blab, change):
    e = b_entry()
    blab.prefix(e, fail=2)
    folder = blab.folder(e)
    receipt = json.loads((folder / "receipt.json").read_bytes())
    body = {"record": {**receipt["body"]["record"], **change}}
    if change:
        b_refused("the prefix failure differs", B4._bview, e, 1, folder, receipt, None, body, [], None)
    else:
        assert B4._bview(e, 1, folder, receipt, None, body, [], None)["empty"]


@pytest.mark.parametrize("name,status", [("e4_d1", "interrupted"), ("e4_d2", "interrupted"), ("e4_d3", "interrupted"),
                                         ("e4_h1", "interrupted"), ("e4_h2", "prepared")])
def test_b_only_h2_roots_are_ever_prepared(blab, name, status):
    """A finished prefix without exposure: outside H2 the root restarts once, no root is left out."""
    e = b_entry(name)
    blab.prefix(e)
    assert blab.status(e) == status
    step = B4.next_step(blab.state([e]))
    assert (step["restart"] == e, step["prepared"] == [e]) == (status == "interrupted", status == "prepared")


def test_b_kill_before_final_receipt(blab, monkeypatch):
    e, good = b_entry(), b_entry(slot=1)
    blab.complete(good)

    def kill(*args):
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(B4, "_bwrite_receipt", kill)
        with pytest.raises(KeyboardInterrupt):
            blab.complete(e)
    assert len(list(blab.folder(e).glob("*/epoch-*.json"))) == 9  # every branch file exists
    assert B4.read_ledger(blab.folder(e) / "ledger.jsonl")[-1]["phase"] == "records_done"
    found = B4.load_views(blab.out, [e, good])
    assert blab.status(e) == "missing" and [v["root"] for v in found["views"]] == [good["root"]]
    assert [m["root"] for m in found["missing"]] == [e["root"]]
    b_refused("no final receipt", B4.verify_complete_root, blab.out, e)


def test_b_missing_or_damaged_arm(blab):
    arm, cut, sealed = b_entry(), b_entry(slot=1), b_entry("e4_h1")
    blab.complete(arm)
    blab.complete(cut)
    blab.complete(sealed, fail={"N": 4, "C3": 4})
    assert {blab.status(e) for e in (arm, cut, sealed)} == {"complete"}
    (blab.folder(arm) / "2").rename(blab.out / "removed")
    path = blab.folder(cut) / "1" / "epoch-9.json"
    path.write_bytes(path.read_bytes()[:-4])
    path = blab.folder(sealed) / "N" / "epoch-4.sealed"
    raw = path.read_bytes()
    path.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))  # the number of files is unchanged
    for e in (arm, cut, sealed):
        assert blab.status(e) == "missing"
        b_refused("missing, extra or damaged", B4.verify_complete_root, blab.out, e)
    assert B4.load_views(blab.out, [arm, cut])["views"] == []


def test_b_failed_and_empty_roots_stay(blab):
    failed, empty = b_entry(), b_entry(slot=1)
    held, held_empty = b_entry("e4_h1"), b_entry("e4_h1", 1)
    blab.complete(failed, fail={"1": 9})
    blab.prefix(empty, fail=3)
    blab.complete(held, fail={"N": 5, "C3": 4})
    blab.prefix(held_empty, fail=2)
    one, two = B4.load_views(blab.out, [failed, empty])["views"]
    assert one["actions"]["1"] == {"immediate": 0.25, "terminal": None, "accuracy": None,
                                   "accuracy_immediate": 60.0, "failure": b_failure(9)}
    assert one["actions"]["0"]["terminal"] == 0.25 and one["z"] == 0.5
    assert two["empty"] and two["z"] is None and two["actions"] == {}
    closed = B4.verify_complete_root(blab.out, held)
    assert "arms" not in closed and "z" not in closed
    b_refused("seal is closed", B4.verify_complete_root, blab.out, held, key=blab.key)
    blab.end([failed, empty, held, held_empty])
    view = B4.verify_complete_root(blab.out, held, key=blab.key)
    assert (view["refers_to_N"], view["no_call_finished"]) == (["C6", "C9"], 4)
    assert view["z"] == {"3": 0.5, "6": None, "9": None} and view["arms"]["C9"] == view["arms"]["N"]
    assert (view["arms"]["N"]["immediate"], view["arms"]["C3"]["failure"]["epoch"]) == (0.25, 4)
    assert B4.verify_complete_root(blab.out, held_empty, key=blab.key)["empty"]
    b_refused("run has ended", blab.claim, b_entry(slot=2))


def test_b_restart_rules_and_started_epochs(blab):
    e = b_entry()
    blab.prefix(e, kill=2)
    first = (blab.folder(e) / "ledger.jsonl").read_bytes()
    b_refused("not reconciled", blab.claim, e, 2)
    b_refused("do not match", B4.reconcile_attempt, blab.out, e, b_charge(1))
    B4.reconcile_attempt(blab.out, e, b_charge(2))
    for change in ({"path_rates": [0.05]}, {"seeds": {**e["seeds"], "init": 9}}):
        b_refused("changed reservation", blab.claim, {**e, **change}, 2)
    blab.claim(e, 2)
    b_refused("another state", B4.write_prefix, blab.out, e, 2, 0, "x", ["o"])
    b_refused("another order", B4.write_prefix, blab.out, e, 2, 0, b_state(0), ["x"])
    B4.write_prefix(blab.out, e, 2, 0, b_state(0), ["o"])
    B4.begin_epoch(blab.out, e, 2, "prefix", 1)  # kill in the second attempt
    assert blab.status(e) == "missing"
    b_refused("restart refused: missing", blab.claim, e, 2)
    b_refused("at most once", blab.claim, e, 3)
    assert (blab.folder(e) / "ledger.jsonl").read_bytes() == first and blab.folder(e, 2).exists()
    blab.complete(b_entry(slot=1))
    B4.enter_run(blab.out, "engineering", {"slot": 0, "epoch": 1})
    # 2 + 1 epochs of the interrupted attempts and 16 of the complete root; planned were 32
    assert B4.started_units(B4.read_run(blab.out)) == {"e4_d1": 19, "e4_eng": 1}


def test_b_no_validation_image_without_design_receipt(tmp_path):
    design, opened = tmp_path / "design.json", []
    design.write_text("{}")

    def images(receipt):
        B4.require_design_receipt(design, receipt)
        opened.append(True)

    b_refused("design receipt", images, None)
    b_refused("design receipt", images, b_receipt(tmp_path, "design", design, "f" * 64))
    assert opened == []
    images(b_receipt(tmp_path, "design", design))
    assert opened == [True]
# ==== part C ====
import copy
import json
import os
import shutil
import subprocess
import time
from collections import Counter

import pytest

from r1.c3 import sgd_dl_e4 as E

C_P, C_S = E._pilot(), E._pilot()._restore_module()


class Kill(BaseException):
    """Ends the runner as a kill does: no handler of the runner sees it."""


def _c_net():
    from torch import nn
    return nn.Sequential(nn.Flatten(), nn.Linear(3 * 32 * 32, 10))


def _c_raw():
    import torch
    g = torch.Generator().manual_seed(7)
    return tuple(t for n in (48, 16) for t in (
        torch.randint(0, 13, (n, 3, 32, 32), generator=g, dtype=torch.uint8),
        torch.randint(0, 10, (n,), generator=g)))


class _CMeter:
    def check(self):
        pass

    def spent(self):
        return {"cpu_s": 0.0, "gpu_s": 0.0}


def _c_job(out=None):
    data = tuple(t.float().div(255) if i % 2 == 0 else t for i, t in enumerate(_c_raw()))
    return {"out": out, "data": data, "device": "cpu", "factory": _c_net, "config": "c", "certificate": None,
            "receipts": {}, "meter": _CMeter(), "runner": E.RUNNER_ENDED}


def _c_entry(name, c=None, path=()):
    root = E.SETS[name]["first"]
    return {"set": name, "slot": 0, "root": root, "prefix": 0.001, "p": 0, "checkpoint": c,
            "end": E.SETS[name]["end"], "seeds": E.seeds_e4(name, root, len(path)), "path_rates": list(path)}


def _c_go(job, live, first, rates):
    return [E._train(job, live, first + i, rate)[0] for i, rate in enumerate(rates)]


def _c_same(left, right):
    return C_P.encode(left) == C_P.encode(right)


def _c_forget(live):  # the broken restoration: momentum is lost
    for state in live["opt"].state.values():
        state["momentum_buffer"].zero_()
    return live


def _c_book(mp, log):
    """Replaces the records of part B by a list of events, to look at the order alone."""
    mp.setattr(E, "record_exposure", lambda *a, **k: log.append(("exposed",)))
    mp.setattr(E, "begin_epoch", lambda out, entry, attempt, arm, epoch: log.append(("begin", arm, epoch)))
    mp.setattr(E, "append_decision", lambda out, entry, attempt, c, decision, cert:
               log.append(("decision", "N", c, C_P.encode(decision))))
    mp.setattr(E, "enter_run", lambda out, phase, body, tag=None:
               log.append(("decision", body["arm"], body["checkpoint"], C_P.encode(body["decision"]))))
    mp.setattr(E, "_bcover", lambda out, record, cert: (C_P.encode(record), "0" * 64))

    def write(out, entry, attempt, arm, epoch, trace, failure, accuracy, certificate=None, units=1, run=True):
        log.append(("write", arm, epoch))
        return {"arm": arm, "epoch": epoch, "run": run, "failure": failure, "trace": trace}
    mp.setattr(E, "write_branch", write)
    mp.setattr(E, "write_final_receipt", lambda out, entry, attempt, rows, z, certificate=None:
               log.append(("final", rows, z)))


def _c_ready(mp, job, entry, last):
    live = E._start(job, entry)
    _c_go(job, live, 1, [E.path_rate(entry, e) for e in range(1, last + 1)])
    state, expected = E.snapshot_e4(job, entry, live, last)
    raw = E._pack(state)
    mp.setattr(E, "_checkpoint", lambda *a: (raw, expected, live["history"][-1]["val"]))


def test_c_accuracy_hook_changes_nothing():
    import torch
    job, entry, found = _c_job(), _c_entry("e4_d1", 3), []
    for mode in ("plain", "hook", "noisy"):
        live = E._start(job, entry)
        args = (live["model"], live["opt"], job["data"], live["orders"][0], "cpu", 1, 0.01)
        if mode == "hook":
            trace, failure, accuracy = E.epoch_with_accuracy(*args)
        else:
            if mode == "noisy":  # broken control: a hook that draws a number; the pilot itself refuses it
                live["model"].register_forward_hook(lambda *a: torch.rand(1) and None)
                with pytest.raises(ValueError):
                    C_P.scientific_epoch(*args)
                continue
            trace, failure = C_P.scientific_epoch(*args)
        state = [C_S.fingerprint(live[k].state_dict()) for k in ("model", "opt")]
        found.append(C_P.encode([trace, failure, state]))
        if mode == "hook":
            assert not live["model"]._forward_hooks
            live["model"].eval()
            guess = live["model"](job["data"][2]).argmax(1)
            assert accuracy == 100.0 * int((guess == job["data"][3]).sum()) / 16
    assert found[0] == found[1]


@pytest.mark.parametrize("c,end", [(3, 10), (5, 10), (7, 10), (3, 12), (6, 12), (9, 12)])
def test_restoration_gate(c, end):
    """Separate command before launch: pytest r1/tests/test_sgd_dl_e4.py -k restoration_gate"""
    path = {6: (0.05,), 9: (0.05, 0.001)}.get(c, ()) if end == 12 else ()
    job, entry = _c_job(), _c_entry("e4_d1" if end == 10 else "e4_d2", c, path)
    live = E._start(job, entry)
    _c_go(job, live, 1, [E.path_rate(entry, e) for e in range(1, c + 1)])
    state, expected = E.snapshot_e4(job, entry, live, c)
    raw, rates = E._pack(state), [0.05] + [0.01] * (end - c - 1)
    whole = _c_go(job, live, c + 1, rates)
    for source in (raw, state, state):  # the second use of the snapshot shows that a sibling left it unchanged
        assert _c_same(_c_go(job, E.restore_e4(source, entry, "cpu", expected, factory=_c_net), c + 1, rates), whole)
    broken = _c_forget(E.restore_e4(raw, entry, "cpu", expected, factory=_c_net))
    assert not _c_same(_c_go(job, broken, c + 1, rates[:1]), whole[:1])
    damaged = copy.deepcopy(state)
    next(iter(damaged["model"].values())).view(-1)[0] += 1
    with pytest.raises(ValueError):
        E.restore_e4(damaged, entry, "cpu", expected, factory=_c_net)


def test_c_shared_arms_equal_full_runs(monkeypatch):
    job, entry, log = _c_job(), _c_entry("e4_h1"), []
    _c_ready(monkeypatch, job, entry, 3)
    _c_book(monkeypatch, log)
    actions = {3: (0, 2), 6: (1, 1), 9: (0, 2)}  # (a_I, a_T): equal at 6
    job["choose"] = lambda c, p, z: {"z": z, "reached": True, "immediate": actions[c][0], "terminal": actions[c][1]}

    def arms():
        log.clear()
        E.run_timing_arms(job, entry)
        rows = log[-1][1]
        return {a: [r["trace"] for r in rows if r["arm"] == a and r["run"]] for a in E.ARMS}

    def full(call=None, swap=False):
        live, rates = E._start(job, entry), [0.001] * 3
        for c in E.CALLS:
            rates += [E.RATES[actions[c][c == call]], 0.01, 0.01]
        if swap:
            live["orders"][6], live["orders"][7] = live["orders"][7], live["orders"][6]
        return _c_go(job, live, 1, rates)

    got = arms()
    assert _c_same(got["N"], full()[3:])
    assert _c_same(got["C3"], full(3)[3:]) and _c_same(got["C9"], full(9)[9:])
    assert _c_same(got["C6"], got["N"][3:]) and len(got["C6"]) == 6  # equal actions: C6 runs and equals N
    assert not _c_same(full(6, swap=True), full())
    real = E.restore_e4
    monkeypatch.setattr(E, "restore_e4", lambda *a, **k: _c_forget(real(*a, **k)))
    assert not _c_same(arms()["C3"], full(3)[3:])


def _c_precedes(log):
    keys = [e[:3] for e in log]
    return all(keys.index(("decision", a, c)) < keys.index(("begin", a, c + 1))
               for a, c in (("N", 3), ("N", 6), ("N", 9), ("C3", 6), ("C3", 9), ("C6", 9)))


def _c_scripted(mp, log, script):
    """The arms on given losses, without training."""
    _c_book(mp, log)

    def train(job, live, epoch, rate):
        trace = {"val": script[log[-1][1], epoch], "rate": rate}
        live["history"].append(trace)
        return trace, None, 50.0
    mp.setattr(E, "_train", train)
    mp.setattr(E, "_checkpoint", lambda *a: ([{"val": 2.0}], {}, 2.0))
    mp.setattr(E, "snapshot_e4", lambda job, entry, live, epoch: (list(live["history"]), {}))
    mp.setattr(E, "restore_e4", lambda source, *a, **k: {"history": list(source)})


def _c_bundle():
    pair = {"mean": 2.0, "sd": 0.5, "immediate": [2.0, 0, 0.5, 2.1, 0, -0.3, 2.2, 0, 0.0],
            "terminal": [1.5, 0, 0.2, 1.4, 0, 0.1, 1.3, 0, -0.4], "rank": 9, "rows": 9, "capped": 0, "end": 12}
    return {"q1": {str(c): dict(pair, checkpoint=c) for c in E.CALLS},
            "trigger": {str(c): {"beta": [0.0, 0.0, 0.1, 1.0], "rank": 4, "rows": 96} for c in E.CALLS}}


def test_c_decision_precedes_its_epoch(monkeypatch):
    log, script = [], {(a, e): 1.9 for a in E.ARMS for e in range(4, 13)}
    _c_scripted(monkeypatch, log, script)
    job, entry, bundle = _c_job(), _c_entry("e4_h1"), _c_bundle()
    job["choose"] = lambda c, p, z: E._choose(bundle["q1"], bundle, c, p, z)
    E.run_timing_arms(job, entry)
    assert log[0] == ("exposed",) and _c_precedes(log)
    log.clear()
    late, real, begin = [], E._record_decision, E.begin_epoch
    monkeypatch.setattr(E, "_record_decision", lambda *a: late.append(a))

    def begin_first(*a):
        begin(*a)
        event = log.pop()
        log.append(event)
        while late:
            real(*late.pop())
            log.append(event)
    monkeypatch.setattr(E, "begin_epoch", begin_first)
    E.run_timing_arms(job, entry)
    assert not _c_precedes(log)


def test_h1_decision_invariance(monkeypatch):
    log, script, bundle = [], {}, _c_bundle()
    base = {(a, e): 1.6 + 0.07 * ((3 * i + 5 * e) % 11) for i, a in enumerate(E.ARMS) for e in range(4, 13)}
    _c_scripted(monkeypatch, log, script)
    job, entry = _c_job(), _c_entry("e4_h1")

    def decisions(path, upto, keep=None, read=None):
        """Decisions of a path up to `upto`, with every loss outside keep(arm, epoch) changed."""
        script.clear()
        script.update({k: v if keep is None or keep(*k) else v + 0.41 for k, v in base.items()})
        job["choose"] = lambda c, p, z: E._choose(bundle["q1"], bundle, c, p, read(c, z) if read else z)
        log.clear()
        E.run_timing_arms(job, entry)
        return [e for e in log if e[0] == "decision" and e[1] == path and e[2] <= upto]

    for c in E.CALLS:
        own = (lambda a, e, c=c: a == "N" and e <= c)
        assert decisions("N", c) == decisions("N", c, own)
    for c in (6, 9):
        assert decisions("C3", c) == decisions("C3", c, lambda a, e, c=c: a == "C3" and e <= c)
    peek = (lambda c, z: script["C3", 6] if c == 6 else z)
    assert decisions("N", 9, None, peek) != decisions("N", 9, lambda a, e: a == "N" and e <= 9, peek)


def test_c_layout_after_a_failure(monkeypatch):
    log, job, real, waits = [], _c_job(), C_P.scientific_epoch, []
    _c_book(monkeypatch, log)
    monkeypatch.setattr(E.time, "sleep", waits.append)

    def run(name, fail):
        entry = _c_entry(name, 3)
        monkeypatch.setattr(C_P, "scientific_epoch", real)
        _c_ready(monkeypatch, job, entry, 3)
        monkeypatch.setattr(C_P, "scientific_epoch", _c_failing(real) if fail else real)
        log.clear()
        E.run_fork_branches(job, entry)
        return [e[:3] for e in log if e[0] != "final"], [r["run"] for r in log[-1][1]]

    good, ran = run("e4_h2", False)
    assert waits == []
    bad, stopped = run("e4_h2", True)
    assert len(waits) == stopped.count(False) > 0 and min(waits) > 0  # an epoch that is not run takes its time
    assert good == bad and all(ran) and stopped.count(True) == 6  # epochs 4 and 5 of three arms
    assert run("e4_d1", False)[0] != run("e4_d1", True)[0]  # the control stops after the failure


def _c_failing(real, at=5):
    def epoch(model, opt, data, order, device, number, rate):
        if number != at:
            return real(model, opt, data, order, device, number, rate)
        failure = {"trigger": "nonfinite_gradient", "epoch": number, "rate": rate, "batch_index": 0, "detail": ""}
        return {"epoch": number, "epoch_number": number, "rate": rate, "failed": True, "failure": failure,
                "train": None, "val": None, "val_sha": None, "batches": [], "losses": []}, failure
    return epoch


def test_c_engineering_stops_at_the_first_mismatch(monkeypatch, tmp_path):
    job, entry, epochs = _c_job(tmp_path), _c_entry("e4_eng"), []
    monkeypatch.setattr(E, "enter_run", lambda out, phase, body, tag=None: epochs.append(body))
    assert E.run_engineering_root(job, entry, 1) < E.RECORD_LIMIT
    assert len(epochs) == 120
    real = E.restore_e4
    monkeypatch.setattr(E, "restore_e4", lambda *a, **k: _c_forget(real(*a, **k)))
    epochs.clear()
    with pytest.raises(ValueError, match="mismatch"):
        E.run_engineering_root(job, entry, 2)
    assert len(epochs) == 3 + 3 * 7 + 7


def test_c_record_size():
    entry, trace = _c_entry("e4_h1"), {"epoch": 12, "batches": [128] * 391, "losses": [1.0] * 391}
    assert E.largest_record(entry, trace) <= E.RECORD_LIMIT
    assert E.largest_record(entry, dict(trace, losses=[1.0] * 2000)) > E.RECORD_LIMIT


def test_c_clock_and_limits(tmp_path):
    out, now = tmp_path / "run", [1600.0]
    E.new_folder(out)
    E.open_lease(out, "L", {"code": "a" * 64, "input": "b" * 64, "design": "c" * 64}, 1000.0)
    for moment in (1600.0, 2600.0):  # two starts, each with its own meter
        now[0] = moment
        meter = E.Meter(out, "cpu", lambda: now[0], lambda: 5.0)
        meter.post("start")
    total = sum(c["gpu_s"] for c in E.read_charges(E.read_run(out)))
    restarted = 600.0  # a clock that restarts with the second start
    assert total == 1600.0 != restarted
    now[0] = 1000.0 + E.GPU_STOP_S
    meter.check()
    now[0] += 1
    with pytest.raises(E.StageStop, match="time limit"):
        meter.check()
    limits = [18_000.0, 3.80 * 3600, 2 << 30, 8 << 30]
    assert E.limit_breach(*limits) is None
    for i in range(4):
        assert E.limit_breach(*[v + (i == j) for j, v in enumerate(limits)])


def test_c_seed_width(record_property):
    import torch
    keys = [k for s in range(8) for k in E.seeds_e4("e4_d1", 1000 + s)["orders"]]
    assert all(0 <= k < 1 << 63 for k in keys) and max(keys) >= 1 << 62
    assert max(k & E.LOW32 for k in keys) < 1 << 32  # the control: a mask of 32 bits loses the width
    order = [torch.randperm(64, generator=torch.Generator().manual_seed(k)).tolist()
             for k in (keys[0], keys[0] & E.LOW32)]
    record_property("equal_low_32_bits_give_the_same_order", order[0] == order[1])


def test_c_test_batch_is_refused_before_any_read(monkeypatch, tmp_path):
    def forbidden(*a, **k):
        raise AssertionError("something was read")
    folder = tmp_path / "train"
    folder.mkdir()
    (folder / "data_batch_1").write_bytes(b"x")
    E.refuse_test_batch(folder)
    monkeypatch.setattr(C_S, "load_training", forbidden)
    monkeypatch.setattr(E, "require_design_receipt", forbidden)
    (folder / "test_batch").write_bytes(b"x")
    with pytest.raises(ValueError, match="test_batch"):
        E.main(["run", "--train-dir", str(folder), "--out", str(tmp_path / "o"), "--commit", "a" * 40,
                "--design-receipt", "none", "--public-key", "none", "--lease", "none", "--device", "cpu"])
    (folder / "test_batch").unlink()
    (folder / "other").symlink_to(folder / "data_batch_1")
    with pytest.raises(ValueError):
        E.refuse_test_batch(folder)


def _c_receipt(kind, digest):  # the only place that knows the form of a receipt
    return json.dumps({"kind": kind, "sha256": digest, "branch": "coord/compute"}).encode()


@pytest.fixture(scope="module")
def c_stage(tmp_path_factory):
    """The whole stage through main with small counts and one kill between two H2 branch roots. Copies of
    the folder in the H2 prefix phase and just after the lock are what a kill at these points leaves."""
    base, mp = tmp_path_factory.mktemp("stage"), pytest.MonkeyPatch()
    box = {"out": base / "run", "opened": 0, "branches": 0, "base": base}
    fork = E._set
    mp.setattr(E, "SETS", {
        "e4_eng": fork(900, 2, 999, "engineering", None, 12), "e4_d1": fork(1000, 12, 1999, "fork", (3, 5, 7), 10),
        "e4_d2": fork(2000, 12, 2999, "fork", (3, 6, 9), 12), "e4_d3": fork(3000, 8, 3999, "arms", None, 12),
        "e4_h2": fork(4000, 6, 4999, "fork", (3, 5, 7), 10, True),
        "e4_h1": fork(5000, 2, 5999, "arms", None, 12, True)})
    mp.setattr(E, "PREDICTOR_MINIMUM", 2)
    mp.setattr(E, "DECISION_MINIMUM", 2)

    def load(folder, split="train"):
        if split == "test":
            raise PermissionError
        box["opened"] += 1
        return _c_raw(), {"synthetic": True}
    mp.setattr(C_S, "load_training", load)
    mp.setattr(C_S, "network", _c_net)
    mp.setattr(C_S, "configure", lambda device: None)
    mp.setattr(C_S, "pins", lambda device, info, commit: {"device": device, "commit": commit})

    def coordinator(_seconds):
        for path in (box["out"] / "digests").glob("*.json"):
            (box["out"] / "receipts" / path.name).write_bytes(
                _c_receipt(path.stem, json.loads(path.read_bytes())["sha256"]))
    mp.setattr(E.time, "sleep", coordinator)
    (base / "train").mkdir()
    (base / "train" / "data_batch_1").write_bytes(b"synthetic")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-subj", "/CN=e4", "-keyout",
                    base / "key.pem", "-out", base / "cert.pem"], check=True, capture_output=True)
    roster = E.plan_e4_roots(ledger_values=[1, 2, 3], registries=[1])
    raw = C_P.encode({"roster": roster, "commit": "a" * 40, "code_sha256": E.code_digests(),
                      "template_sha256": "0" * 64})
    (base / "design.json").write_bytes(raw)
    (base / "receipt.json").write_bytes(_c_receipt("design", C_P.sha(raw)))
    (base / "wrong.json").write_bytes(_c_receipt("design", "0" * 64))
    (base / "lease.json").write_text(json.dumps({"id": "L", "acquired_at": time.time(), "device": "cpu"}))

    def run(out=None, receipt="receipt.json"):
        box["out"] = out or box["out"]
        return E.main(["run", "--train-dir", str(base / "train"), "--out", str(box["out"]), "--commit", "a" * 40,
                       "--design-receipt", str(base / receipt), "--public-key", str(base / "cert.pem"),
                       "--lease", str(base / "lease.json"), "--device", "cpu"])
    box.update(run=run, roster=roster)
    with pytest.raises(ValueError):  # broken control of the design receipt
        run(base / "refused", "wrong.json")
    box["opened_without_receipt"], box["out"] = box["opened"], base / "run"

    with pytest.MonkeyPatch.context() as once:
        begin, publish, branches = E.begin_epoch, E._publish, E.run_fork_branches

        def begin_and_copy(out, entry, attempt, arm, epoch):
            begin(out, entry, attempt, arm, epoch)
            if (entry["set"], entry["slot"], arm, epoch) == ("e4_h2", 2, "prefix", 2):
                shutil.copytree(out, base / "at-prefix")

        def publish_and_copy(job, name, *rest):
            publish(job, name, *rest)
            if name == "lock":
                shutil.copytree(job["out"], base / "at-lock")

        def branches_or_kill(job, entry, attempt):
            box["branches"] += entry["set"] == "e4_h2"
            if box["branches"] == 3:
                raise Kill
            branches(job, entry, attempt)
        once.setattr(E, "begin_epoch", begin_and_copy)
        once.setattr(E, "_publish", publish_and_copy)
        once.setattr(E, "run_fork_branches", branches_or_kill)
        with pytest.raises(Kill):
            run()
    box["at_kill"] = _c_claims(base / "run")
    box["code"] = run()  # the automatic continuation: the same command again
    yield box
    mp.undo()


def _c_claims(out):
    return Counter((e["set"], e["slot"]) for e in E.read_run(out, fresh=True) if e["phase"] == "claimed")


def _c_h2(out, phase):
    return [e["slot"] for e in E.read_run(out, fresh=True) if e["phase"] == phase and e.get("set") == "e4_h2"]


def _c_units(out, part):
    run = E.read_run(out, fresh=True)
    return sum(c["units"] for c in E.read_charges(run) if c["part"] == part), E.started_units(run)[part]


def test_c_whole_stage_with_one_kill(c_stage):
    out = c_stage["base"] / "run"
    assert c_stage["opened_without_receipt"] == 0 and c_stage["code"] == 0
    claims = _c_claims(out)
    assert set(claims.values()) == {1} and all(claims[k] == 1 for k in c_stage["at_kill"])
    assert _c_h2(out, "exposed") == list(range(6))
    for part in ("e4_d1", "e4_d2", "e4_h2", "e4_h1"):
        charged, started = _c_units(out, part)
        assert charged == started
    sessions = c_stage["base"] / "sessions.json"
    sessions.write_text(json.dumps({"seen": ["s1"], "sessions": [
        {"id": "s1", "user": "coordinator", "start": "2026-12-24T10:00:00Z", "end": "2026-12-24T11:00:00Z",
         "commands": ["score"]}]}))
    args = ["--key", str(c_stage["base"] / "key.pem"), "--sessions", str(sessions)]
    with pytest.raises(ValueError, match="terminal"):
        E.main(["score", "--out", str(c_stage["base"] / "at-lock"), *args])
    assert E.main(["score", "--out", str(out), *args]) == 0
    report = json.loads((out / "report.json").read_bytes())
    assert report["refused"] == [] and report["units"]["started"]["e4_eng"] == 240
    cells = [cell for part in report["report"]["roots"].values() for cell in part.values()]
    assert sum(cell["planned"] for cell in cells) == len(c_stage["roster"]["entries"])
    assert all(cell["complete"] == cell["planned"] and not cell["missing"] for cell in cells)  # the clear sets too


@pytest.mark.parametrize("listed,ours,free", [("", set(), True), ("7\\n8", set(), True), ("7\\n8", {8}, False),
                                              ("[N/A]", set(), False), ("exit 9", set(), False)])
def test_c_only_our_own_runner_holds_the_card(tmp_path, monkeypatch, listed, ours, free):
    """R1-CARD-SHARE: a process of others is no reason to doubt the end of the earlier runner."""
    fake = tmp_path / "nvidia-smi"
    fake.write_text(f"#!/bin/sh\n{listed}\n" if "exit" in listed else f"#!/bin/sh\nprintf '{listed}\\n'\n")
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setattr(E, "_may_be_ours", lambda pid: pid in ours)
    assert E._gpu_free("cuda", limit=0.0) is free and E._gpu_free("cpu")


def test_c_a_pause_between_two_starts_is_no_cpu_time(tmp_path):
    """Start 1 dies at 1010. Start 2 begins at 1308 and dies at 1315, before its first charge."""
    out = tmp_path / "run"
    out.mkdir()
    E.open_lease(out, "L", {"code": "a" * 64, "input": "b" * 64, "design": "c" * 64}, 1000.0)
    E.post_charge(out, E._charge("tests", cpu_s=1.0))
    E.enter_run(out, "account", {"now": 1000.0})
    now = [1310.0]
    job = {"out": out, "meter": E.Meter(out, "cpu", lambda: now[0], lambda: 2.0)}
    E._settle(job, {"roots": []}, 1010.0)
    now[0] = 1700.0
    E._settle(job, {"roots": []}, 1315.0)
    used = [c["cpu_s"] for c in E.read_charges(E.read_run(out)) if c["kind"] == "start"]
    assert used == [10.0, 7.0]  # the old rule charged 305 seconds for the second one


def test_c_a_vanished_process_may_be_ours():
    assert E._may_be_ours(2 ** 22 + 12345)


@pytest.mark.parametrize("point,restarted", [("at-prefix", {2}), ("at-lock", set())])
def test_c_prepared_roots_go_on_at_their_branches(c_stage, point, restarted):
    out = c_stage["base"] / f"{point}-continued"
    shutil.copytree(c_stage["base"] / point, out)
    before = _c_claims(out)
    prepared = [e for e in c_stage["roster"]["entries"]
                if e["set"] == "e4_h2" and before[e["set"], e["slot"]] and e["slot"] not in restarted]
    assert prepared
    for entry in prepared:  # broken control: a prepared root cannot start again at epoch 1
        for attempt in (1, 2):
            with pytest.raises(ValueError):
                E.claim_root(out, entry, attempt, E.RUNNER_ENDED,
                             out / "receipts" / "freeze.json")
    assert c_stage["run"](out) == 0
    claims = _c_claims(out)
    assert all(claims["e4_h2", slot] == 1 + (slot in restarted) for slot in range(6))
    assert _c_h2(out, "exposed") == list(range(6))
    charged, started = _c_units(out, "e4_h2")
    planned = sum(E.root_units(e) for e in c_stage["roster"]["entries"] if e["set"] == "e4_h2")
    assert charged == started == planned + 2 * len(restarted)  # the planned number alone would be too low
    assert (charged == planned) is (not restarted)


def test_c_failures_leave_no_visible_trace(c_stage, capsys):
    real, seen = C_P.scientific_epoch, []
    for name, epoch in (("good", real), ("failed", _c_failing(real))):
        out = c_stage["base"] / name
        shutil.copytree(c_stage["base"] / "at-lock", out)
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(C_P, "scientific_epoch", epoch)
            capsys.readouterr()
            assert c_stage["run"](out) == 0
        run = E.read_run(out, fresh=True)
        seen.append({
            "files": sorted(str(p.relative_to(out)) for p in out.rglob("*")), "output": tuple(capsys.readouterr()),
            "ledger": [(e.get("set"), e.get("slot"), e["phase"], e["body"].get("arm"), e["body"].get("epoch"))
                       for e in run],
            "charges": [(c["part"], c["kind"], c["units"]) for c in E.read_charges(run)]})
    assert seen[0] == seen[1]


def test_c_no_outcome_in_an_exception(c_stage, capsys, monkeypatch):
    out = c_stage["base"] / "error"
    shutil.copytree(c_stage["base"] / "at-lock", out)

    def broken(*a, **k):
        raise RuntimeError("validation loss 1.2345")
    monkeypatch.setattr(E, "write_branch", broken)
    capsys.readouterr()
    assert c_stage["run"](out) == 1
    shown = "".join(capsys.readouterr())
    assert "RuntimeError at" in shown and "1.2345" not in shown
    assert "1.2345" in str(pytest.raises(RuntimeError, broken).value)  # the raw text would have shown it
    assert not any(b"1.2345" in p.read_bytes() for p in out.rglob("*") if p.is_file())


def test_c_stop_before_the_freeze_is_recorded(c_stage, monkeypatch):
    out = c_stage["base"] / "early-stop"

    def stop(*_):
        raise E.StageStop("STOP: a check of the engineering roots")
    with monkeypatch.context() as broken:
        broken.setattr(E, "_phases", stop)
        assert c_stage["run"](out) == 2
    raw = (out / "terminal.json").read_bytes()
    value = json.loads(raw)
    assert "STOP: a check" in value["reason"] and not (out / "digests" / "freeze.json").exists()
    assert {row["status"] for row in value["roots"] if row["set"] != "e4_eng"} == {"unstarted"}
    assert c_stage["run"](out) == 2 and (out / "terminal.json").read_bytes() == raw  # no phase starts any more
# --- part D: launch wrapper and verifier ------------------------------------------------------------------
import fcntl
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

import r1.c3.sgd_dl_e4_verify as D_V
import r1.c3.sgd_dl_e4_wrapper as D_W
import r1.c3.sgd_dl_pilot_wrapper as D_PW

_D_SLEEP = time.sleep  # taken at import: c_stage replaces time.sleep for the whole process
_D_RULE = D_W.check_d3c
_D_CARD = "GPU-11111111-2222-3333-4444-555555555555"
_D_OTHER = "GPU-99999999-2222-3333-4444-555555555555"
_D_STUB = """
import json, os, pathlib, signal, sys, time
out, mode, tmp = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3])
if mode == 'absent':
    sys.exit(1)
if mode == 'lost':  # the ledger of a stage that had begun is gone
    out.mkdir()
    (out / 'roster.json').touch()
    os.kill(os.getpid(), signal.SIGKILL)
if mode == 'late' and not (tmp / 'once').exists():  # killed before the first line of the stage
    (tmp / 'once').touch()
    os.kill(os.getpid(), signal.SIGKILL)
if mode == 'stage':  # hand the command to the patched stage in the process of the test
    if not (tmp / 'once').exists():
        (tmp / 'once').touch()
        os.kill(os.getpid(), signal.SIGKILL)
    (tmp / 'ask').touch()
    while not (tmp / 'answer').exists():
        time.sleep(0.02)
    sys.exit(int((tmp / 'answer').read_text()))
out.mkdir(exist_ok=True)
run = out / 'run.jsonl'
def put(phase):
    with open(run, 'a') as handle:
        handle.write(json.dumps({'phase': phase}) + '\\n')
put('start')
n = run.read_text().count('start')
names = ('CUDA_VISIBLE_DEVICES', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS')
(tmp / 'env.json').write_text(json.dumps([os.environ.get(k) for k in names]))
if mode == 'stuck':
    sys.exit(1)
put('claimed')
if mode == 'slow':
    sys.exit(1)
if mode == 'orphan' and n == 1:  # the runner dies, a process of its group stays
    import subprocess
    subprocess.Popen(['sleep', '60'])
    os.kill(os.getpid(), signal.SIGKILL)
if mode in ('killed-once', 'killed-then-sleeps') and n == 1:
    os.kill(os.getpid(), signal.SIGKILL)
if mode == 'killed-then-sleeps' and n == 2:
    time.sleep(60)
if mode == 'stop-file':
    (tmp / 'stop').touch()
    time.sleep(60)
if mode == 'stop-signal':
    os.kill(os.getppid(), signal.SIGTERM)
    time.sleep(60)
(out / 'terminal.json').write_text('{}')
"""


def _d_lease(folder, acquired, **change):
    folder.mkdir()
    raw = json.dumps({"id": "L", "acquired_at": acquired, "device": "cpu", "host": socket.gethostname(), **change})
    (folder / "lease.json").write_text(raw)
    return raw


@pytest.fixture
def d_box(tmp_path, monkeypatch):
    """A clean checkout, a training folder and the wrapper with a stub as the runner."""
    monkeypatch.setattr(time, "sleep", _D_SLEEP)
    monkeypatch.setattr(D_W, "MIN_FREE", 0)
    monkeypatch.setattr(D_W, "POLL_S", 0.02)
    monkeypatch.setattr(D_W, "PAUSE_S", 0.01)
    monkeypatch.setattr(D_W, "check_d3c", lambda path, *, repo, science_queue_dir: (True, "open", {}))
    repo = tmp_path / "repo"
    for name in ("repo", "train", "design"):
        (tmp_path / name).mkdir()
    (repo / "file").write_text("x")
    (tmp_path / "train" / "data_batch_1").write_bytes(b"synthetic")
    (tmp_path / "design" / "receipt.json").write_text("{}")
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
           "-c", "commit.gpgsign=false"]
    for words in (["init", "-q"], ["add", "file"], ["commit", "-q", "-m", "x"]):
        subprocess.run(git + words, check=True, capture_output=True)
    commit = subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()
    rec = tmp_path / "rec"

    def run(mode, *extra, out=tmp_path / "out", commit=commit):
        cmd = [sys.executable, "-I", "-c", _D_STUB, str(out), mode, str(tmp_path)]
        return D_W.main(["run", "--repo", str(repo), "--out", str(out), "--train-dir", str(tmp_path / "train"),
                         "--d3c-state", str(tmp_path / "absent.json"), "--science-queue-dir", str(tmp_path / "q"),
                         "--design-receipt", str(tmp_path / "design" / "receipt.json"), "--public-key",
                         str(tmp_path / "cert.pem"), "--receipt-dir", str(rec), "--commit", commit,
                         "--stop-request-file", str(tmp_path / "stop"), "--command-json", json.dumps(cmd),
                         *(extra or ("--device", "cpu"))])
    return SimpleNamespace(run=run, tmp=tmp_path, out=tmp_path / "out", rec=rec, repo=repo,
                           doc=lambda: json.loads((rec / "wrapper.json").read_bytes()))


def test_d_one_kill_two_starts_one_lease(d_box):
    raw = _d_lease(d_box.rec, time.time() - 100)
    assert d_box.run("killed-once") == 0
    doc = d_box.doc()
    assert [s["exit_code"] for s in doc["starts"]] == [-9, 0] and doc["status"] == "COMPLETE"
    assert (d_box.rec / "lease.json").read_text() == raw  # the clock is not reset
    assert (d_box.out / "runner.end").exists()
    note = json.loads((d_box.rec / "interruption-1.json").read_bytes())
    assert (note["exit_code"], note["signal"], note["last_line"]) == (-9, "SIGKILL", 2)
    assert json.loads((d_box.tmp / "env.json").read_bytes()) == ["cpu", "1", "1", "1"]


def test_d_new_lease_is_made_once(d_box):
    before = time.time()
    assert d_box.run("killed-once") == 0
    lease = json.loads((d_box.rec / "lease.json").read_bytes())
    assert set(lease) == {"id", "acquired_at", "device", "host"}
    assert before <= lease["acquired_at"] <= d_box.doc()["starts"][0]["started_at"]
    (d_box.rec / "lease.json").unlink()  # broken control: a second lease for the same folder
    assert d_box.run("killed-once") == 3 and not (d_box.rec / "lease.json").exists()


def test_d_the_clock_begins_when_the_card_is_locked(d_box):
    since = time.time() - 40
    for wrong in (time.time() + 60, time.time() - 1000):  # broken controls: the future, and an old time
        assert d_box.run("plain", "--device", "cpu", "--held-since", str(wrong)) == 3 and not d_box.out.exists()
    shutil.rmtree(d_box.rec)
    assert d_box.run("plain", "--device", "cpu", "--held-since", str(since)) == 0
    assert json.loads((d_box.rec / "lease.json").read_bytes())["acquired_at"] == since


def test_d_watchdog_counts_from_the_lease(d_box):
    acquired = time.time() - D_W.WATCHDOG_S + 4
    _d_lease(d_box.rec, acquired)
    assert d_box.run("killed-then-sleeps") == 0
    first, second, third = d_box.doc()["starts"]
    assert first["exit_code"] == -9 and first["reason"] == "interrupted"
    assert second["reason"] == "watchdog" and not second["closing"] and third["closing"]
    assert D_W.WATCHDOG_S <= second["ended_at"] - acquired < D_W.WATCHDOG_S + 20


@pytest.mark.parametrize("restarts", [False, True])
def test_d_expired_lease_allows_only_the_closing_start(d_box, monkeypatch, restarts):
    _d_lease(d_box.rec, time.time() - D_W.WATCHDOG_S - 1)
    if restarts:  # broken control: a clock that begins again with each start
        monkeypatch.setattr(D_W, "_limit", lambda lease: time.time() + D_W.WATCHDOG_S)
    assert d_box.run("plain") == 0
    assert [s["closing"] for s in d_box.doc()["starts"]] == [not restarts]


@pytest.mark.parametrize("mode", ["stuck", "slow"])
def test_d_no_count_of_starts_ends_the_continuation(d_box, monkeypatch, mode):
    """Ruling quality-e4-admission-r1: a number of starts, also without progress, is no STOP. The clock is one."""
    monkeypatch.setattr(D_W, "WATCHDOG_S", 6.0)
    assert d_box.run(mode) == 5
    starts = d_box.doc()["starts"]
    assert len(starts) > 10 and [s["closing"] for s in starts] == [False] * (len(starts) - 1) + [True]
    assert starts[-2]["started_at"] < json.loads((d_box.rec / "lease.json").read_bytes())["acquired_at"] + 6
    assert {s["progress"] for s in starts} == ({0} if mode == "stuck" else {1})


def test_d_pause_grows_only_without_progress():
    def pause(*progress):
        return D_W._pause([{"progress": n} for n in progress])
    assert [pause(), pause(1), pause(0), pause(0, 0), pause(1, 0), pause(0, 0, 1)] == [0, 0, 15, 30, 15, 0]
    assert pause(*[0] * 30) == D_W.PAUSE_MAX_S


@pytest.mark.parametrize("mode", ["late", "orphan"])
def test_d_an_early_death_or_an_orphan_does_not_end_the_stage(d_box, mode):
    begin = time.monotonic()
    assert d_box.run(mode) == 0 and time.monotonic() - begin < 20
    first, second = d_box.doc()["starts"]
    assert first["exit_code"] == -9 and second["exit_code"] == 0 and not D_W._group_alive(first["pid"])


@pytest.mark.parametrize("closing", [False, True])
def test_d_a_start_that_never_ran_does_not_count(d_box, closing):
    """The wrapper itself was killed between the record of a start and the start."""
    raw = _d_lease(d_box.rec, time.time() - (D_W.WATCHDOG_S + 1 if closing else 100))
    assert d_box.run("plain") == 0
    doc = d_box.doc()
    never = {**doc["starts"][0], "pid": None, "exit_code": None, "closing": closing, "progress": 0}
    (d_box.rec / "wrapper.json").write_text(json.dumps({**doc, "starts": [never]}))
    shutil.rmtree(d_box.out)
    assert d_box.run("plain") == 0
    assert [s["closing"] for s in d_box.doc()["starts"]] == [closing] * 2
    assert (d_box.rec / "lease.json").read_text() == raw


def test_d_no_stage_and_a_lost_lease_need_a_decision(d_box):
    assert d_box.run("absent") == 5  # the runner ended by itself: a repetition would end the same way
    assert len(d_box.doc()["starts"]) == 1 and not d_box.out.exists()
    shutil.rmtree(d_box.rec)
    assert d_box.run("lost") == 5  # killed, but more is there than the traces of a start that never began
    assert "had begun" in d_box.doc()["reason"] and len(d_box.doc()["starts"]) == 1
    shutil.rmtree(d_box.rec)
    shutil.rmtree(d_box.out)
    cmd = [sys.executable, "-I", "-c", _D_STUB + "\n", str(d_box.out), "slow", str(d_box.tmp)]
    lost = cmd[:3] + [f"import os; os.unlink({str(d_box.rec / 'lease.json')!r})\n" + _D_STUB] + cmd[4:]
    assert d_box.run("slow", "--device", "cpu", "--command-json", json.dumps(lost)) == 5
    assert "lease" in d_box.doc()["reason"] and len(d_box.doc()["starts"]) == 1


@pytest.mark.parametrize("mode", ["stop-file", "stop-signal"])
def test_d_stop_kills_the_group_and_starts_nothing(d_box, mode):
    assert d_box.run(mode) == 6
    (start,) = d_box.doc()["starts"]
    assert start["exit_code"] == -9 and not D_W._group_alive(start["pid"])


def test_d_takeover_keeps_the_lease_and_refuses_a_living_runner(d_box):
    raw = _d_lease(d_box.rec, time.time() - 50)
    with open(d_box.rec / "wrapper.lock", "a") as lock:  # what a living runner has inherited
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert d_box.run("plain") == 3 and not d_box.out.exists()
    assert d_box.run("plain") == 0 and (d_box.rec / "lease.json").read_text() == raw
    assert d_box.run("plain") == 3 and len(d_box.doc()["starts"]) == 1  # the stage has ended


@pytest.mark.parametrize("change", [{"device": _D_CARD}, {"host": "elsewhere"}])
def test_d_lease_of_another_place_is_refused(d_box, change):
    _d_lease(d_box.rec, time.time(), **change)
    assert d_box.run("plain") == 3 and not d_box.out.exists()


@pytest.mark.parametrize("fault", ["none", "dirty", "commit", "test_batch", "link", "receipt", "space"])
def test_d_admission(d_box, monkeypatch, fault):
    train, options = d_box.tmp / "train", {}
    if fault == "dirty":
        (d_box.repo / "new").write_text("x")
    elif fault == "commit":
        options["commit"] = "a" * 40
    elif fault == "test_batch":
        (train / "test_batch").write_bytes(b"x")
    elif fault == "link":
        (train / "data_batch_2").symlink_to(train / "data_batch_1")
    elif fault == "receipt":
        (d_box.tmp / "design" / "receipt.json").unlink()
    elif fault == "space":
        monkeypatch.setattr(D_W, "MIN_FREE", 1 << 80)
    assert d_box.run("plain", **options) == (0 if fault == "none" else 3)
    assert d_box.out.exists() is d_box.rec.exists() is (fault == "none")


def _d_smi(d_box, monkeypatch, cards, apps):
    tools = d_box.tmp / "bin"
    tools.mkdir()
    (tools / "cards").write_text(cards + "\n")
    (tools / "apps").write_text(apps + "\n")
    fake = tools / "nvidia-smi"
    fake.write_text(f'#!/bin/sh\ncase "$1" in --query-gpu=uuid,memory.free) cat "{tools}/cards";; '
                    f'--query-compute-apps=gpu_uuid,pid,used_memory) cat "{tools}/apps";; *) exit 9;; esac\n')
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tools}{os.pathsep}{os.environ['PATH']}")
    return tools


@pytest.mark.parametrize("cards,apps,admitted", [
    (f"{_D_CARD}, 23000 MiB", "", True), (f"{_D_CARD}, 4096 MiB\n{_D_OTHER}, 9 MiB", f"{_D_OTHER}, 7, 5 MiB", True),
    (f"{_D_CARD}, 23000 MiB", f"{_D_CARD}, 7, 1188 MiB", True), (f"{_D_CARD}, 23000 MiB", f"{_D_CARD}, 7, [N/A]", True),
    (f"{_D_CARD}, 4095 MiB", "", False), (f"{_D_CARD}, 100 MiB\n{_D_OTHER}, 23000 MiB", "", False),
    (f"{_D_OTHER}, 23000 MiB", "", False), (f"{_D_CARD}, 23000 MiB\n{_D_CARD}, 23000 MiB", "", False),
    (f"{_D_CARD}, [N/A]", "", False), ("", "", False), (f"{_D_CARD}, 23000 MiB", "[Not Supported]", False),
    (f"{_D_CARD}, 23000 MiB", f"{_D_CARD}, [N/A], 5 MiB", False)])
def test_d_card_checks(d_box, monkeypatch, cards, apps, admitted):
    """R1-CARD-SHARE: enough free memory admits, also beside a process of others; an unclear answer refuses."""
    _d_smi(d_box, monkeypatch, cards, apps)
    # Broken control: a check of the return code alone would admit every case.
    assert subprocess.run(["nvidia-smi", "--query-gpu=uuid,memory.free"], capture_output=True).returncode == 0
    assert d_box.run("plain", "--device", "cuda", "--gpu-uuid", _D_CARD) == (0 if admitted else 3)
    assert d_box.out.exists() is admitted
    if admitted:
        assert json.loads((d_box.rec / "lease.json").read_bytes())["device"] == _D_CARD
        assert json.loads((d_box.tmp / "env.json").read_bytes())[0] == _D_CARD
        start = json.loads((d_box.rec / "wrapper.json").read_bytes())["starts"][0]
        assert start["card_at_start"] == start["card_at_end"] and "pid" not in start["card_at_start"]
        assert start["card_at_start"]["processes"] == apps.count(_D_CARD)


@pytest.mark.parametrize("room,pid,ahead,stop,free,waits", [
    (23000, os.getpid(), 60, None, True, False), (23000, 2 ** 22 + 12345, 60, None, True, True),
    (4095, os.getpid(), 60, "stop", False, True), (4095, os.getpid(), 1.0, None, True, True),
    (4095, os.getpid(), -1, None, True, False)])
def test_d_a_process_of_others_does_not_stop_the_continuation(d_box, monkeypatch, room, pid, ahead, stop, free, waits):
    """After an interruption: a living process of others may stay. An entry of a dead process gets time to clear.
    A full card is waited for to the end of the lease; then the closing start, which trains nothing, may follow."""
    _d_smi(d_box, monkeypatch, f"{_D_CARD}, {room} MiB", f"{_D_CARD}, {pid}, 1188 MiB")
    monkeypatch.setattr(D_W, "SETTLE_S", 0.6)
    proc = subprocess.Popen([sys.executable, "-c", "pass"], start_new_session=True)
    proc.wait()
    begin = time.monotonic()
    got, state = D_W._wait_free(proc, _D_CARD, time.time() + ahead, lambda: stop)
    assert (time.monotonic() - begin >= 0.6) is waits
    assert state == {"free_mib": room, "processes": 1, "used_mib": 1188}
    assert got is free


def test_d_an_unclear_card_is_not_free(d_box, monkeypatch):
    _d_smi(d_box, monkeypatch, f"{_D_CARD}, 23000 MiB", "[Not Supported]")
    monkeypatch.setattr(D_W, "SETTLE_S", 0.6)
    proc = subprocess.Popen([sys.executable, "-c", "pass"], start_new_session=True)
    proc.wait()
    begin = time.monotonic()
    assert D_W._wait_free(proc, _D_CARD, time.time() + 60, lambda: None) == (False, "unclear:gpu_process_list_unclear")
    assert 0.6 <= time.monotonic() - begin < 10


def _d_queue(folder, extra=()):
    """A staged inbox with the seven cases of 24 December. The excepted verdict is a stand-in with its own digest."""
    cases = [("20261219-b-d3c-144-stage", "REVISE"), ("20261219-b-d3c-144-stage-r2", "REVISE"),
             ("20261219-d3c-144-stage-r3", "REVISE"), ("20261219-d3c-144-stage-r4", "REVISE"),
             ("20261219-d3c-144-stage-r5", "REVISE"), ("20261219-d3c-ada-stage-r1", "REVISE"),
             (D_W.EXCEPTED[0], "ACCEPT"), ("quality-e4-stage-r3", "ACCEPT"), *extra]
    for name, decision in cases:
        (folder / name).mkdir(parents=True)
        (folder / name / "card.json").write_text(json.dumps({"request": {"id": name, "kind": "stage"}}))
        if decision:
            (folder / name / "verdict.json").write_text(json.dumps({"response": {"decision": decision}}))


@pytest.mark.parametrize("case,admitted", [
    ("present", True), ("second-accept", False), ("e5-accept", False), ("e5-revise", True), ("e5-open", False),
    ("byte", False), ("excepted-gone", False), ("plan-row", False), ("accept-flag", False), ("old", False),
    ("future", False), ("missing-row", False), ("queue-changed", False), ("plan-changed", False),
    ("no-evidence", False)])
def test_d_admission_rule_of_the_ruling(d_box, monkeypatch, case, admitted):
    queue, state, git = d_box.tmp / "q", d_box.tmp / "state.json", ["git", "-C", str(d_box.repo)]
    extra = {"second-accept": [("20261224-D3C-x", "accept ")], "e5-accept": [("quality-e5-stage-r1", "ACCEPT")],
             "e5-revise": [("quality-e5-stage-r1", "REVISE")], "e5-open": [("quality-e5-stage-r1", None)]}
    _d_queue(queue, extra.get(case, ()))
    verdict = queue / D_W.EXCEPTED[0] / "verdict.json"
    monkeypatch.setattr(D_W, "EXCEPTED", (D_W.EXCEPTED[0], hashlib.sha256(verdict.read_bytes()).hexdigest()))
    monkeypatch.setattr(D_W, "check_d3c", _D_RULE)
    (d_box.repo / "docs" / "r1").mkdir(parents=True)

    def plan(text):
        (d_box.repo / "docs" / "r1" / "PLAN.md").write_text(text)
        subprocess.run(git + ["add", "docs"], check=True)
        subprocess.run(git + ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c",
                              "commit.gpgsign=false", "commit", "-q", "-m", "plan"], check=True)
        subprocess.run(git + ["update-ref", "refs/remotes/origin/main", "HEAD"], check=True)
        return subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()
    commit = plan("one")
    if case == "byte":
        verdict.write_bytes(verdict.read_bytes() + b" ")
    elif case == "excepted-gone":
        shutil.rmtree(verdict.parent)
    words = ["evidence", "--repo", str(d_box.repo), "--science-queue-dir", str(queue), "--d3c-state", str(state)]
    if case not in ("no-evidence", "e5-open"):
        assert D_W.main(words + ["--plan-row", "yes" if case == "plan-row" else "no"]) == 0
        value = json.loads(state.read_bytes())
        assert value["d3c_stage_accept"] is (case in ("second-accept", "e5-accept", "byte"))
        shift = {"old": -601, "future": 60}.get(case)
        if shift:
            value["checked_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + shift))
        if case in ("second-accept", "e5-accept", "byte"):  # a wrong flag does not help
            value["d3c_stage_accept"] = False
        if case == "accept-flag":
            value["d3c_stage_accept"] = True
        if case == "missing-row":
            value["d3c_cases"].pop()
        state.write_text(json.dumps(value))
    if case == "queue-changed":
        (queue / "quality-e4-stage-r3" / "verdict.json").write_text("{}")
    if case == "plan-changed":
        commit = plan("two")
    code = d_box.run("plain", "--device", "cpu", "--d3c-state", str(state), commit=commit)
    assert code == (0 if admitted else 3) and d_box.out.exists() is admitted
    if admitted:  # the excepted case stays visible with its decision and the reason
        rows = {row["science_case"]: row for row in d_box.doc()["d3c_admission"]["state"]["d3c_cases"]}
        assert rows[D_W.EXCEPTED[0]]["science_decision"] == "ACCEPT"
        assert "no accepted D.3c stage" in rows[D_W.EXCEPTED[0]]["exception"]
        assert not D_PW.check_d3c_state(state, repo=d_box.repo, science_queue_dir=queue)[0]  # the pilot refuses
    else:
        reason = json.loads(next(d_box.tmp.glob("rec/refused-*.json")).read_bytes())["reason"] \
            if d_box.rec.exists() else "d3c"
        assert reason.startswith("d3c")


def test_d_excepted_verdict_is_pinned():
    assert D_W.EXCEPTED == ("20261219-d3c-ada-residency-r1",
                            "7e931cde5be6843dbcdf6ed8cbe811e07c8b33fc30277972f694053054d73a7e")


def test_d_relay_writes_only_the_right_receipt(tmp_path, monkeypatch, capsys):
    for name in ("digests", "receipts"):
        (tmp_path / name).mkdir()
    for name, digest in (("freeze", "1" * 64), ("lock", "2" * 64)):
        (tmp_path / "digests" / f"{name}.json").write_text(json.dumps({"name": name, "sha256": digest}))

    def send(*parts):
        reader, writer = os.pipe()
        os.write(writer, b"".join(parts))
        os.close(writer)
        try:
            return D_W.relay(tmp_path, reader)
        finally:
            os.close(reader)

    def there():
        return sorted(p.name for p in (tmp_path / "receipts").iterdir())
    right, wrong = _c_receipt("freeze", "1" * 64), _c_receipt("freeze", "2" * 64)
    assert send(wrong, b"\n", _c_receipt("../x", "1" * 64), b"\n", right[:-5]) == 0  # the last line is cut
    assert there() == [] and json.loads(wrong)["kind"] == "freeze"  # a check of the kind alone would accept it
    shown = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert shown == [{"name": "freeze", "sha256": "1" * 64}, {"name": "lock", "sha256": "2" * 64}]
    with monkeypatch.context() as broken:  # a kill before the rename leaves no receipt under its name
        def fail(*_):
            raise OSError
        broken.setattr(D_W.os, "replace", fail)
        with pytest.raises(OSError):
            send(right, b"\n")
    assert "freeze.json" not in there()
    assert send(right, b"\n") == 0 and there() == ["freeze.json"]
    assert (tmp_path / "receipts" / "freeze.json").read_bytes() == right
    capsys.readouterr()
    (tmp_path / "run.jsonl").write_text('{"phase": "claimed", "body": {"val": 0.123}}\n')
    with monkeypatch.context() as often:
        often.setattr(D_W, "HEARTBEAT_S", 0.0)
        assert send(b"") == 0
    beats = [line for line in capsys.readouterr().out.splitlines() if "progress" in line]
    assert beats and set(beats) == {'{"progress": 1, "lines": 1}'}  # counts, never a value
    (tmp_path / "terminal.json").write_text("{}")
    reader, writer = os.pipe()  # the input stays open; the terminal record ends the relay
    assert D_W.relay(tmp_path, reader) == 0
    os.close(reader)
    os.close(writer)


def test_d_missing_session_record_gives_the_label(tmp_path, capsys):
    def session(action, *words):
        return D_W.main(["session", action, "--id", "s1", "--session-dir", str(tmp_path), *words])
    assert session("open", "--user", "compute") == 0 and session("open", "--user", "compute") == 3
    assert session("command", "--text", "relay \u00e9") == 0
    opened = json.loads((tmp_path / "s1.json").read_bytes())
    capsys.readouterr()
    assert session("close") == 0
    published = capsys.readouterr().out.strip()
    one = json.loads((tmp_path / "s1.json").read_bytes())
    assert session("close") == 3 and session("command", "--text", "late") == 3
    assert published == one["published_sha256"] and one["commands"] == ["relay \u00e9"]
    assert E.blindness_label([one], ["s1"]) == "confirmatory"
    for sessions, seen in (([one], ["s1", "s2"]), ([opened], ["s1"]), ([], []),
                           ([{**one, "commands": []}], ["s1"])):
        assert E.blindness_label(sessions, seen) == E.NOT_BLIND
    # Broken control: a report that asks only for the sessions it was given stays confirmatory.
    assert E.blindness_label([one], [s["id"] for s in [one]]) == "confirmatory"


# --- verifier, on copies of the finished stage ------------------------------------------------------------
@pytest.fixture(scope="module")
def d_finished(c_stage):
    """The two continued stages. The folder `run` is not used: an earlier test has scored it."""
    found = {}
    for point in ("at-prefix", "at-lock"):
        out = c_stage["base"] / f"{point}-continued"
        if not (out / "terminal.json").exists():
            out = c_stage["base"] / f"{point}-d"
            shutil.copytree(c_stage["base"] / point, out)
            assert c_stage["run"](out) == 0
        found[point] = out
    return found


def _d_verify(c_stage, out, folder, entries=6):
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(D_V, "H2_ENTRIES", entries)
        code = D_V.main(["--out", str(out), "--design", str(c_stage["base"] / "design.json"),
                         "--result", str(folder / "verify.json"), "--manifest", str(folder / "manifest.json")])
    value = json.loads((folder / "verify.json").read_bytes())
    return code, {(r["set"], r["slot"]): r for r in value["roots"]}, {f["code"] for f in value["findings"]}, value


def _d_root(out, name, slot):
    return next((out / name).glob(f"{slot}-*")) / "attempt-1"


def _d_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def _d_rechain(path, edit):
    """Change entries and close the chain again, so that only the rule itself can find the change."""
    entries, prev, lines = [json.loads(line) for line in path.read_bytes().splitlines()], "0" * 64, []
    edit(entries)
    for n, entry in enumerate(entries):
        entry = {**{k: v for k, v in entry.items() if k != "sha256"}, "n": n, "prev": prev}
        prev = hashlib.sha256(_d_json(entry)).hexdigest()
        lines.append(_d_json({**entry, "sha256": prev}) + b"\n")
    path.write_bytes(b"".join(lines))


def _d_damage(out, kind):
    h2, h1, run = _d_root(out, "e4_h2", 0), _d_root(out, "e4_h1", 0), out / "run.jsonl"

    def claim(name, attempt):
        def edit(entries):
            old = next(e for e in entries if e["phase"] == "claimed" and (e["set"], e["slot"]) == (name, 0))
            entries.append({**old, "attempt": attempt})
        return edit

    def charge(entries):
        next(e for e in entries if e["body"].get("part") == "e4_h2" and e["body"]["units"])["body"]["units"] += 1
    if kind == "byte":
        path = sorted((h1 / "C3").iterdir())[0]
        raw = bytearray(path.read_bytes())
        raw[100] ^= 1
        path.write_bytes(raw)
    elif kind == "arm":
        shutil.rmtree(h2 / "1")
    elif kind == "ledger":
        (h1 / "ledger.jsonl").write_bytes((h1 / "ledger.jsonl").read_bytes()[:-40])
    elif kind == "clear":
        value = json.loads((h1 / "exposure.json").read_bytes())
        (h1 / "exposure.json").write_bytes(_d_json({**value, "val": 1.0}))
    elif kind == "checkpoint":
        path = h1 / "checkpoint.pt"
        path.write_bytes(path.read_bytes() + b"x")
    elif kind in ("part", "part-outcome"):  # a kill while a file before exposure was written
        value = json.loads((h2 / "manifest.json").read_bytes())
        assert "z" in value
        (h2 / ".manifest.json.part").write_bytes(_d_json({**value, **({"val": 1.0} if kind != "part" else {})}))
    elif kind == "arm-planned":  # a receipt that agrees with itself but leaves out an arm
        path = _d_root(out, "e4_d1", 0) / "receipt.json"
        value = json.loads(path.read_bytes())
        del value["body"]["arms"]["2"]
        path.write_bytes(_d_json(value))
    elif kind == "unentered":  # what a kill between the two ledger entries of a receipt leaves
        _d_rechain(run, lambda entries: entries.remove(next(
            e for e in entries if e["phase"] == "receipt" and (e["set"], e["slot"]) == ("e4_h1", 1))))
    elif kind == "rechain":
        _d_rechain(run, lambda entries: None)
    else:
        _d_rechain(run, {"claim": claim("e4_d1", 1), "restart": claim("e4_h2", 2), "charge": charge}[kind])


@pytest.mark.parametrize("point,restarted", [("at-prefix", {2}), ("at-lock", set())])
def test_d_verifier_accepts_the_finished_stage(c_stage, d_finished, tmp_path, point, restarted):
    code, roots, codes, value = _d_verify(c_stage, d_finished[point], tmp_path)
    assert (code, codes) == (0, set()), value["findings"]
    assert len(roots) == 40 and {r["status"] for r in roots.values()} <= {"complete", "empty"}
    # Prepared roots went on at their branches: only the interrupted root has a second attempt.
    assert {slot for (name, slot), r in roots.items() if name == "e4_h2" and r["attempt"] == 2} == restarted
    listed = json.loads((tmp_path / "manifest.json").read_bytes())["files"]
    assert set(listed) == {p.relative_to(d_finished[point]).as_posix()
                           for p in d_finished[point].rglob("*") if p.is_file()}
    code, _, codes, _ = _d_verify(c_stage, d_finished[point], tmp_path, entries=192)
    assert (code, codes) == (1, {"lock"})  # broken control: six entries are not 192


@pytest.mark.parametrize("kind,expected", [
    ("rechain", None), ("byte", "receipt"), ("arm", "receipt"), ("ledger", "ledgers"), ("clear", "clear"),
    ("claim", "claims"), ("restart", "claims"), ("charge", "units"), ("checkpoint", "receipt"),
    ("part", None), ("part-outcome", "clear"), ("unentered", "receipt"), ("arm-planned", "receipt")])
def test_d_verifier_finds(c_stage, d_finished, tmp_path, kind, expected):
    out = tmp_path / "copy"
    shutil.copytree(d_finished["at-lock"], out)
    _d_damage(out, kind)
    code, roots, codes, value = _d_verify(c_stage, out, tmp_path)
    if expected is None:  # valid controls: a chain closed again, the state at the checkpoint in a part file
        assert "clear" not in codes and (kind == "part" or code == 0), value["findings"]
        return
    assert code == 1 and expected in codes, value["findings"]
    hit = {"byte": ("e4_h1", 0), "arm": ("e4_h2", 0), "ledger": ("e4_h1", 0), "unentered": ("e4_h1", 1)}.get(kind)
    text = {"unentered": "not entered in both", "arm-planned": "an arm is missing"}.get(kind, "")
    assert any(text in f["text"] for f in value["findings"])
    assert hit is None or roots[hit]["status"] == "missing"


def test_d_verifier_imports_nothing_of_the_stage():
    source = open(D_V.__file__).read()
    assert "import r1" not in source and "from r1" not in source


def _d_cut(out, name, slot, phase):
    """What a kill just after this entry leaves of the run."""
    lines = (out / "run.jsonl").read_bytes().splitlines(True)
    found = [json.loads(line) for line in lines]
    at = max(n for n, e in enumerate(found) if (e.get("set"), e.get("slot"), e["phase"]) == (name, slot, phase))
    (out / "run.jsonl").write_bytes(b"".join(lines[:at + 1]))
    (out / "terminal.json").unlink()


def _d_continue(c_stage, d_box, out):
    """Two starts through the wrapper: the first is killed, the second is the patched stage."""
    _d_lease(d_box.rec, json.loads((c_stage["base"] / "lease.json").read_bytes())["acquired_at"])
    done = threading.Event()

    def serve():
        while not (d_box.tmp / "ask").exists():
            if done.wait(0.02):
                return
        code = 9
        try:
            code = c_stage["run"](out)
        finally:
            (d_box.tmp / "part").write_text(str(code))
            os.replace(d_box.tmp / "part", d_box.tmp / "answer")
    thread = threading.Thread(target=serve)
    thread.start()
    try:
        code = d_box.run("stage", out=out)
    finally:
        done.set()
        thread.join()
    assert code == 0 and [s["exit_code"] for s in d_box.doc()["starts"]] == [-9, 0]


def _d_gate(c_stage, out, name, slot):
    """Status in the runner, and whether the common gate of the fits and the scoring lets the root through."""
    entry = next(e for e in c_stage["roster"]["entries"] if (e["set"], e["slot"]) == (name, slot))
    run = E.read_run(out, fresh=True)
    found = E.classify_roots(out, c_stage["roster"], E.RUNNER_ENDED)["roots"]
    status = next(r["status"] for r in found if (r["entry"]["set"], r["entry"]["slot"]) == (name, slot))
    try:
        E.verify_complete_root(out, entry, run=run)
    except (ValueError, OSError, KeyError, TypeError):
        return status, False
    return status, True


def test_d_kill_after_root_record_before_final_receipt(c_stage, d_finished, d_box):
    out = d_box.tmp / "stage"
    shutil.copytree(d_finished["at-lock"], out)
    folder = _d_root(out, "e4_h1", 1)
    _d_cut(out, "e4_h1", 1, "records_done")
    own = (folder / "ledger.jsonl").read_bytes().splitlines(True)
    (folder / "ledger.jsonl").write_bytes(b"".join(own[:-1]))
    (folder / "receipt.json").unlink()
    _d_continue(c_stage, d_box, out)
    code, roots, codes, value = _d_verify(c_stage, out, d_box.tmp)
    assert (code, codes) == (0, set()), value["findings"]  # missing by the rules is no finding
    assert roots["e4_h1", 1]["status"] == "missing" and roots["e4_h1", 0]["status"] == "complete"
    assert _d_gate(c_stage, out, "e4_h1", 1) == ("missing", False)
    assert _d_gate(c_stage, out, "e4_h1", 0) == ("complete", True)
    # Broken control: the root record and all four arms are there, so an inference from them says complete.
    assert json.loads(own[-2])["phase"] == "records_done"
    assert {p.name for p in folder.iterdir() if p.is_dir()} == {"N", "C3", "C6", "C9"}


def test_d_missing_or_damaged_arm(c_stage, d_finished, d_box):
    out = d_box.tmp / "stage"
    shutil.copytree(d_finished["at-lock"], out)
    _d_cut(out, "e4_h1", 1, "receipt")
    hit = {("e4_h2", 0): "arm", ("e4_h2", 1): "cut", ("e4_h1", 0): "byte"}

    def count(key):
        return sum(p.is_file() for p in _d_root(out, *key).rglob("*"))
    before = {key: count(key) for key in hit}
    _d_damage(out, "arm")
    _d_damage(out, "byte")
    record = sorted((_d_root(out, "e4_h2", 1) / "2").iterdir())[0]
    record.write_bytes(record.read_bytes()[:-7])
    # Broken control: a check that counts files only accepts two of the three damages.
    assert [key for key in hit if count(key) == before[key]] == [("e4_h2", 1), ("e4_h1", 0)]
    _d_continue(c_stage, d_box, out)
    code, roots, codes, value = _d_verify(c_stage, out, d_box.tmp)
    assert (code, codes) == (1, {"receipt"}), value["findings"]
    assert {key for key, row in roots.items() if row["status"] == "missing"} == set(hit)
    for key in hit:
        assert _d_gate(c_stage, out, *key) == ("missing", False)
    assert _d_gate(c_stage, out, "e4_h1", 1) == ("complete", True)
