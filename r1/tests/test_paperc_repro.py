"""Toy and input checks for r1.c3.paperc_repro (local/20261219-73 part 1).

Toy instances are built and derived by hand.  The released-input check only
verifies hashes, counts, fit digests and published recommendations; it does not
run the SPEC section 4 full mixture calculation.
"""
from fractions import Fraction as F
from pathlib import Path

import pytest

from r1.c3 import paperc_repro as R


def test_prices_and_continuation_examples_hand_derived():
    # ORACLE.md sanity: price with one run left is 0 at one call and 1/12 at two;
    # at two runs and two calls it returns to 0.
    assert R.price(1, 1) == F(0)
    assert R.price(1, 2) == F(1, 12)
    assert R.price(2, 2) == F(0)
    assert R.price(2, 3) == F(7, 144)
    assert R.price(2, 4) == F(11, 144)
    # Hand-derived effects: g=1/4, h_I=[g*s-lambda]_+/2, h_L=s*[g-lambda]_+/2, C=sum sign*h/3.
    assert R.continuation_value((F(1, 4), F(0), F(0)), (1, 1)) == F(1, 96)
    assert R.continuation_value((F(0), F(1, 4), F(0)), (1, 1)) == F(1, 96)
    assert R.continuation_value((F(0), F(1, 4), F(0)), (2, 4)) == F(25, 3456)
    assert R.continuation_value((F(1, 4), F(0), F(0)), (2, 4)) == F(0)
    # Opposing equal channels cancel exactly at budget (1,1).
    assert R.continuation_value((F(1, 4), F(-1, 4), F(0)), (1, 1)) == F(0)


def test_cue_distribution_sums_and_hand_value():
    cues = [(a, b, c) for a in range(5) for b in range(5) for c in range(5)]
    prof = (F(1, 4), F(-1, 4), F(0))
    for rho in (F(0), F(3, 8), F(3, 4), F(1)):
        ps = R.cue_distribution(prof, rho, cues)
        assert sum(ps) == 1
        assert all(p > 0 for p in ps)
    # At rho=0 all three coordinates have p=1/2; cue (0,0,0) probability=(1/2)^12.
    ps0 = R.cue_distribution(prof, F(0), [(0, 0, 0)])
    assert ps0[0] == (F(1, 2) ** 12)
    # At strong rho=1, t=(1/4,-1/4,0): p=(5/8,3/8,1/2).
    ps1 = R.cue_distribution(prof, F(1), [(0, 0, 0)])
    assert ps1[0] == (F(3, 8) ** 4) * (F(5, 8) ** 4) * (F(1, 2) ** 4)


def test_h3_toy_values():
    h = R.h3_toy_check()
    assert h == {"average_world_wise_maxima": "7/60", "maximum_after_pooling": "0/1"}


def test_t_quantile_df31_15sig():
    s = R.t_quantile_15sig(31)
    assert s == "2.03951344639641"


def test_toy_full_evaluation_identities_and_partitions():
    profiles = [F(1, 4), F(-1, 4), F(0)]
    profiles = [
        (F(1, 4), F(0), F(0)),       # single
        (F(1, 4), F(-1, 4), F(0)),   # opposing
        (F(0), F(0), F(0)),          # null
    ]
    cues = [(a, b, c) for a in range(5) for b in range(5) for c in range(5)]
    margins = [F(-1, 192), F(0), F(1, 192)]
    margin_js = [-1, 0, 1]
    budgets = [(1, 1), (2, 4)]
    cvals = [[R.continuation_value(t, b) for b in budgets] for t in profiles]
    seals = {0, 1, 2, 3}
    betas = {}
    for s in seals:
        for bi in range(len(budgets)):
            # simple hand rules: identity, constant 0, constant 1, reversed sign on channel I
            if s == 0:
                beta = (F(0), F(0), F(0))
            elif s == 1:
                beta = (F(1, 2), F(0), F(0))
            elif s == 2:
                beta = (F(-1, 2), F(0), F(0))
            else:
                beta = (F(0), F(1, 4), F(0))
            betas[(s, bi)] = beta
    out = R.evaluate_core(profiles, cues, margins, margin_js, budgets, cvals, betas, seeds=list(seals))
    cells = len(profiles) * len(budgets) * len(cues) * len(margins)
    assert out["schema"] == "paperc_repro_v1"
    assert out["checks"]["cells_per_level"] == cells
    assert set(out["levels"]) == {"none", "weak", "current", "strong", "disclosure"}
    for lname, level in out["levels"].items():
        assert level["rules"]["full"]["all"]["count_total"] == cells
        assert level["rules"]["observable"]["all"]["count_total"] == cells
        assert F(level["rules"]["full"]["all"]["mass_total"]) == 1
        assert F(level["rules"]["observable"]["all"]["mass_total"]) == 1
        assert F(level["rules"]["fitted"]["all"]["mass_total_mean"]) == 1
        assert F(level["rules"]["fitted"]["all"]["count_total_mean"]) == cells
        assert F(level["rules"]["full"]["single"]["mass_total"]) == F(1, 3)
        assert F(level["rules"]["full"]["opposing"]["mass_total"]) == F(1, 3)
        assert F(level["rules"]["full"]["null"]["mass_total"]) == F(1, 3)
        # identities residual exactly zero for every group/rule
        for gname in ("all", "single", "opposing", "null"):
            for rname in ("full", "observable", "fitted"):
                res = level["identity_residuals"][gname][rname]
                assert res["G_minus_B_minus_H"] == "0/1"
                assert res["G_full_minus_G_minus_H_minus_M"] == "0/1"
            # category partitions: agreement+beneficial+harmful+neutral = total
            for rule in ("full", "observable"):
                rg = level["rules"][rule][gname]
                c = rg["counts"]
                m = rg["mass"]
                part_c = sum(c[k] for k in ("agreement", "beneficial", "harmful", "neutral_switch"))
                part_m = sum(F(m[k]) for k in ("agreement", "beneficial", "harmful", "neutral_switch"))
                assert part_c == rg["count_total"]
                assert part_m == F(rg["mass_total"])
            rg = level["rules"]["fitted"][gname]
            c = rg["counts_mean"]
            m = rg["mass_mean"]
            part_c = sum(F(c[k]) for k in ("agreement", "beneficial", "harmful", "neutral_switch"))
            part_m = sum(F(m[k]) for k in ("agreement", "beneficial", "harmful", "neutral_switch"))
            assert part_c == F(rg["count_total_mean"])
            assert part_m == F(rg["mass_total_mean"])
        # disclosure observable equals full (oracle/observable given profile)
        if lname == "disclosure":
            for gname in ("all", "single", "opposing", "null"):
                for key in ("G", "B", "H", "M"):
                    assert level["rules"]["observable"][gname][key] == level["rules"]["full"][gname][key]
        # ratios fields exist and are rational or undefined; mixture ordering holds on all
        for key, val in level["ratios_all"].items():
            assert val == "undefined" or "/" in val
        mo = level["checks"]["mixture_ordering_all"]
        assert mo["G_full_ge_G_obs"] is True
        assert mo["G_obs_ge_max0_G_fit"] is True
        # cancellation cells exist for null profile (C_t = 0)
        assert level["rules"]["full"]["null"]["counts"]["c_zero_cells"] > 0
        # SPEC v2: per-seed G/B/H/M and integer counts for every group,
        # with 32-seed means and per-seed identities.
        assert "h3_toy" in out["checks"] and set(out["checks"]["h3_toy"]) == {
            "average_world_wise_maxima", "maximum_after_pooling"}
        nseeds = len(seals)
        for gname in ("all", "single", "opposing", "null"):
            rg = level["rules"]["fitted"][gname]
            for key in ("per_seed_G", "per_seed_B", "per_seed_H", "per_seed_M"):
                assert len(rg[key]) == nseeds
                for value in rg[key]:
                    assert "/" in value
            assert len(rg["per_seed_counts"]) == nseeds
            assert all(type(v) is int for v in rg["per_seed_count_total"])
            for s in range(nseeds):
                G = F(rg["per_seed_G"][s])
                B = F(rg["per_seed_B"][s])
                H = F(rg["per_seed_H"][s])
                M = F(rg["per_seed_M"][s])
                assert G == B - H
                assert F(level["rules"]["full"][gname]["G"]) - G == H + M
                c = rg["per_seed_counts"][s]
                assert set(c) == set(R.CATEGORIES)
                assert all(type(v) is int for v in c.values())
                assert sum(c[k] for k in ("agreement", "beneficial", "harmful",
                                          "neutral_switch")) == rg["per_seed_count_total"][s]
            for field, per_seed_field in (("mean_G", "per_seed_G"), ("mean_B", "per_seed_B"),
                                          ("mean_H", "per_seed_H"), ("mean_M", "per_seed_M")):
                vals = [F(v) for v in rg[per_seed_field]]
                assert F(rg[field]) == sum(vals) / nseeds
            assert rg["mean_G"] == rg["G"] and rg["mean_B"] == rg["B"]
            assert rg["mean_H"] == rg["H"] and rg["mean_M"] == rg["M"]
            for cat in ("immediate_tie", "terminal_tie", "c_zero_cells", "c_zero_switch"):
                assert cat in rg["per_seed_counts"][0]


def test_released_input_checks_only():
    root = Path(__file__).resolve().parents[2]
    data = R.load_released_inputs(root)
    c = data["checks"]
    assert c["hashes_verified"] == 13
    assert c["cues"] == 125 and c["profiles"] == 37
    assert c["cells_per_level"] == 314500
    assert c["group_profile_counts"] == {"single": 12, "opposing": 24, "null": 1}
    assert c["fits"] == 128 and c["fit_digests_verified"] == 128
    assert c["predictions_verified"] == 272000
    assert c["lock_count"] == 272000
    assert c["current_law_weights_match_test_json"] is True
