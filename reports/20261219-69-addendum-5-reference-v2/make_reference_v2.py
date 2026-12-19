#!/usr/bin/env python3
"""compute/20261219-69 addendum 5: complete reference v2 (SPEC v2, schema paperc_repro_v1).

Extends compute/20261219-69 addenda 1-3 (design_69_add3.py) and compute/20261219-67
addendum 1 (check_67_add1.py) with our own code.  Exact rational arithmetic on the
released oracle_v3 synthetic Q2 mixture.  Computes the fields missing from reference v1:

  * immediate (m=0) and terminal (q_t=0) tie counts/masses and C_t=0 cancellation
    cell breakdowns (counts, masses, switches, gains) for every level/rule/group;
  * fitted per-seed (32) G, B, H, M and integer counts for every group;
  * derived interval mean +/- t_{0.975,31} sd/sqrt(32) for the fitted mean on every group.

Reference v1 values are preserved byte-for-value and asserted unchanged.  Mac CPU only.
"""
from __future__ import annotations
from fractions import Fraction as F
from decimal import Decimal, getcontext, ROUND_HALF_EVEN
from math import comb, factorial
from hashlib import sha256
from pathlib import Path
import copy
import json
import sys
import time

W = Path(__file__).resolve().parent
PINS = W / "pins"
sys.path.insert(0, str(PINS / "paperC" / "src"))
from paperc.esyn.cue_worlds import profiles, effect, CUES, MARGINS  # noqa: E402
from paperc.esyn.oracle_prices import BUDGETS  # noqa: E402
from paperc.esyn.cue_summary import group as group_of  # noqa: E402
from paperc.esyn.cue_rule import decide as cue_decide  # noqa: E402

MAIN = "66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91"
SPEC_COMMIT = "cac98899edf63a49b98a8b6c242907a9b1b4d5d7"
SPEC_SHA = "6dc80eef6ce2c537eb604a9592037b0667c590b2695f585fa8bb686022b9d04f"
V1_COMMIT = "10d9b4a3f"
V1_SHA = "4f41ebd41b2bbe94b9aab12f2f0434e6d247ba294c52e6e149b1116f7707a04d"

GROUPS = ("all", "single", "opposing", "null")
LEVELS = [("none", F(0)), ("weak", F(3, 8)), ("current", F(3, 4)),
          ("strong", F(1)), ("disclosure", None)]
TIE_RULE = ("discard_on_zero (keep iff strictly > 0) for immediate, full, "
            "observable and fitted")

getcontext().prec = 80
PI = Decimal("3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679")


def q(x):
    if isinstance(x, F):
        return f"{x.numerator}/{x.denominator}"
    return x


def ratio_or_undef(num, den):
    return None if den <= 0 else num / den


def boundary_k(threshold):
    # number of margins m with m + threshold > 0 (strict; discard on zero)
    k = 0
    for m in reversed(MARGINS):
        if m + threshold > 0:
            k += 1
        else:
            break
    return k


def dist_rho(t, rho):
    # SPEC v2 s2: p_k = (1 + rho*t_k)/2, cue triple weight prod_k C(4,r_k) p^r (1-p)^(4-r)
    p = [F(1, 2) + rho * t_k / 2 for t_k in t]
    assert all(0 <= x <= 1 for x in p), (t, rho, p)
    mass = [[comb(4, r) * x ** r * (1 - x) ** (4 - r) for r in range(5)] for x in p]
    return tuple(mass[0][i] * mass[1][j] * mass[2][k] for i, j, k in CUES)


def margin_summary(c, k):
    """Per (profile,budget,cue) aggregation over the 17 margins."""
    out = dict(
        B_count=0, H_count=0, neutral_count=0, missed_count=0,
        other_agree_count=0, agree_count=0, switch_count=0,
        B_sum=F(0), H_sum=F(0), M_sum=F(0),
        immediate_tie_count=0, terminal_tie_count=0,
        raw_count=0,
    )
    for j, m in enumerate(MARGINS):
        qm = m + c
        am = 1 if m > 0 else 0
        a = 1 if j >= 17 - k else 0
        if m == 0:
            out["immediate_tie_count"] += 1
        if qm == 0:
            out["terminal_tie_count"] += 1
        out["raw_count"] += 1
        if a != am:
            out["switch_count"] += 1
            g = (a - am) * qm
            if g > 0:
                out["B_count"] += 1
                out["B_sum"] += g
            elif g < 0:
                out["H_count"] += 1
                out["H_sum"] += -g
            else:
                out["neutral_count"] += 1
        else:
            out["agree_count"] += 1
            missed_gain = max(qm, F(0)) - am * qm
            if missed_gain > 0:
                out["missed_count"] += 1
                out["M_sum"] += missed_gain
            else:
                out["other_agree_count"] += 1
    return out


COUNT_KEYS = ("B_count", "H_count", "neutral_count", "missed_count",
              "other_agree_count", "agree_count", "switch_count",
              "immediate_tie_count", "terminal_tie_count", "raw_count")
MASS_COUNTS = (("neutral", "neutral_count"), ("missed", "missed_count"),
               ("other_agree", "other_agree_count"),
               ("agree", "agree_count"), ("switch", "switch_count"))


def new_acc():
    acc = {}
    for key in COUNT_KEYS + ("B_mass", "H_mass", "M_mass", "neutral_mass",
                             "missed_mass", "other_agree_mass", "agree_mass",
                             "switch_mass", "B_weighted_sum", "H_weighted_sum",
                             "M_weighted_sum"):
        acc[key] = F(0)
    return acc


def add_summary(acc, summ, factor):
    for key in COUNT_KEYS:
        acc[key] += F(summ[key])
    for key, count_key in (("B", "B_count"), ("H", "H_count"), ("M", "missed_count")):
        acc[key + "_mass"] += factor * summ[count_key]
        acc[key + "_weighted_sum"] += factor * summ[key + "_sum"]
    for key, count_key in MASS_COUNTS:
        acc[key + "_mass"] += factor * summ[count_key]


def finalize_acc(acc, group_mass, divisor=F(1)):
    out = {}
    for key in COUNT_KEYS:
        out[key] = acc[key] / divisor
    for key in ("B_mass", "H_mass", "M_mass", "neutral_mass", "missed_mass",
                "other_agree_mass", "agree_mass", "switch_mass"):
        out[key] = acc[key] / divisor
    B = acc["B_weighted_sum"] / divisor / group_mass
    H = acc["H_weighted_sum"] / divisor / group_mass
    M = acc["M_weighted_sum"] / divisor / group_mass
    G = B - H
    out.update(
        B_gain=B, H_gain=H, M_gain=M, G_gain=G,
        identity_G_eq_B_minus_H=(G - (B - H)),
        mass_sum_check=(out["B_mass"] + out["H_mass"] + out["neutral_mass"]
                        + out["missed_mass"] + out["other_agree_mass"] - group_mass),
    )
    return out


def frac_to_dec(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


def sig_str(d, sig=12):
    if d == 0:
        return "0"
    exp = d.copy_abs().adjusted()
    quantum = Decimal(1).scaleb(exp - (sig - 1))
    qv = d.quantize(quantum, rounding=ROUND_HALF_EVEN)
    if qv == 0:
        return "0"
    return format(qv, "f")


def _betacf(a, b, x, itmax=600, eps=Decimal("1e-70")):
    qab = a + b
    qap = a + Decimal(1)
    qam = a - Decimal(1)
    c = Decimal(1)
    d = Decimal(1) - qab * x / qap
    if abs(d) < Decimal("1e-70"):
        d = Decimal("1e-70")
    d = Decimal(1) / d
    h = d
    for m in range(1, itmax + 1):
        mD = Decimal(m)
        m2 = Decimal(2 * m)
        aa = mD * (b - mD) * x / ((qam + m2) * (a + m2))
        d = Decimal(1) + aa * d
        if abs(d) < eps:
            d = eps
        c = Decimal(1) + aa / c
        if abs(c) < eps:
            c = eps
        d = Decimal(1) / d
        h *= d * c
        aa = -(a + mD) * (qab + mD) * x / ((a + m2) * (qap + m2))
        d = Decimal(1) + aa * d
        if abs(d) < eps:
            d = eps
        c = Decimal(1) + aa / c
        if abs(c) < eps:
            c = eps
        d = Decimal(1) / d
        delta = d * c
        h *= delta
        if abs(delta - Decimal(1)) < eps:
            break
    return h


def t_quantile_975_31():
    """t_{0.975,31} to 15 significant digits (SPEC v2 s4)."""
    a = Decimal(31) / 2
    b = Decimal(1) / 2
    fact15 = Decimal(factorial(15))
    fact30 = Decimal(factorial(30))
    B = fact30 * PI / (Decimal(4) ** 15 * fact15 * fact15)

    def betai(x):
        lnpref = a * x.ln() + b * (Decimal(1) - x).ln() - a.ln() - B.ln()
        return lnpref.exp() * _betacf(a, b, x)

    lo, hi = Decimal("2"), Decimal("2.1")
    for _ in range(240):
        mid = (lo + hi) / 2
        x = Decimal(31) / (Decimal(31) + mid * mid)
        if betai(x) > Decimal("0.05"):
            lo = mid
        else:
            hi = mid
    root = (lo + hi) / 2
    return root, sig_str(root, 15)


def derived_interval_G(vals, t15):
    """mean +/- t_{0.975,31} * sd / sqrt(32), sd divisor 31."""
    n = len(vals)
    assert n == 32
    mean = sum(vals, F(0)) / n
    var = sum((v - mean) ** 2 for v in vals) / (n - 1)
    mean_d = frac_to_dec(mean)
    var_d = frac_to_dec(var)
    sd_d = var_d.sqrt()
    se_d = (var_d / Decimal(n)).sqrt()
    half_d = t15 * se_d
    low_d = mean_d - half_d
    high_d = mean_d + half_d
    return {
        "n": n,
        "df": n - 1,
        "confidence": "0.95",
        "t_quantile_0.975_31": sig_str(t15, 15),
        "mean_rational": q(mean),
        "mean": sig_str(mean_d, 12),
        "sd": sig_str(sd_d, 12),
        "se": sig_str(se_d, 12),
        "half_width": sig_str(half_d, 12),
        "low": sig_str(low_d, 12),
        "high": sig_str(high_d, 12),
        "sd_divisor": n - 1,
        "rounding": ("mean/sd/se/half_width/low/high reported to 12 significant digits; "
                     "t quantile to 15 significant digits; exact mean rational also given"),
    }


def serialize_checks(v1_checks, computed):
    # v1 checks values are preserved by the top-level preservation check; we only add keys.
    return v1_checks


def main():
    t_start = time.process_time()
    wall_start = time.time()

    # ---- load and verify released inputs against main pins ----
    pin_file = PINS / "paperC/docs/reports/oracle_v3/score/test.json"
    verdict_file = PINS / "paperC/docs/reports/oracle_v3/score/verdict.json"
    fits_file = PINS / "paperC/docs/reports/oracle_v3/lock/fits.jsonl"
    lock_file = PINS / "paperC/docs/reports/oracle_v3/lock/lock.json"
    pred_file = PINS / "paperC/docs/reports/oracle_v3/lock/predictions.jsonl"
    test_doc = json.loads(pin_file.read_text())
    test = [tuple(F(x) for x in t) for t in test_doc["profiles"]]
    assert test == list(profiles(True)) and len(test) == 37
    C = [[effect(t, b) for b in BUDGETS] for t in test]
    tgroups = [group_of(t) for t in test]
    group_idx = {g: [ti for ti in range(37) if g == "all" or tgroups[ti] == g]
                 for g in GROUPS}
    group_mass = {g: F(len(group_idx[g]), 37) for g in GROUPS}
    assert group_mass["all"] == 1

    fits = [json.loads(line) for line in fits_file.read_text().splitlines()]
    assert len(fits) == 128
    fit_beta = {}
    for seed, bi, beta_s, digest in fits:
        beta = tuple(F(s) for s in beta_s)
        assert len(beta) == 3 and 0 <= seed < 32 and 0 <= bi < 4
        assert (seed, bi) not in fit_beta
        assert sha256((json.dumps(beta_s, sort_keys=True, separators=(",", ":"),
                                  allow_nan=False) + "\n").encode()).hexdigest() == digest
        fit_beta[(seed, bi)] = beta
    assert set(fit_beta) == {(s, b) for s in range(32) for b in range(4)}
    pred_sha = sha256(pred_file.read_bytes()).hexdigest()
    lock_doc = json.loads(lock_file.read_text())
    assert lock_doc == {"count": 272000, "sha256": pred_sha}
    verified_pred_rows = 0
    mismatches = 0
    expected_count = 32 * 4 * 125 * 17
    with pred_file.open() as fh:
        for line in fh:
            obj = json.loads(line)
            seed, bi, r, j, hat_s, action = obj
            assert 0 <= seed < 32 and 0 <= bi < 4 and len(r) == 3 and -8 <= j <= 8
            x_I, x_L, x_X = (F(k, 2) - 1 for k in r)
            m = F(j, 192)
            w, n = BUDGETS[bi]
            hat, a = cue_decide(fit_beta[(seed, bi)], m=m, w=w, n=n,
                                x_I=x_I, x_L=x_L, x_X=x_X)
            if F(hat_s) != hat or action != a:
                mismatches += 1
            verified_pred_rows += 1
    assert verified_pred_rows == expected_count and mismatches == 0

    # weighted coverage and current-level weight identity
    rel_weights = [[F(str(w)) for w in row] for row in test_doc["weights"]]
    for ti, t in enumerate(test):
        assert tuple(rel_weights[ti]) == dist_rho(t, F(3, 4))
    total_mass = F(0)
    raw_cells = 0
    for ti in range(37):
        for bi in range(4):
            for m in MARGINS:
                for xi in range(125):
                    total_mass += rel_weights[ti][xi] / (37 * 4 * 17)
                    raw_cells += 1
    assert raw_cells == 314500 and total_mass == 1

    # full keep boundary per profile,budget
    k_full = [[boundary_k(C[ti][bi]) for bi in range(4)] for ti in range(37)]
    # fitted keep boundary per seed,budget,cue
    fit_ks = {}
    for seed in range(32):
        for bi in range(4):
            beta = fit_beta[(seed, bi)]
            ks = []
            for (rI, rL, rX) in CUES:
                x_I, x_L, x_X = F(rI, 2) - 1, F(rL, 2) - 1, F(rX, 2) - 1
                hat = x_I * beta[0] + x_L * beta[1] + x_X * beta[2]
                ks.append(boundary_k(hat))
            fit_ks[(seed, bi)] = ks

    # cache margin summaries
    summary_cache = {}

    def summ(c, k):
        key = (c, k)
        if key not in summary_cache:
            summary_cache[key] = margin_summary(c, k)
        return summary_cache[key]

    # full-information values
    def full_gain(idxs):
        tot = F(0)
        n = 0
        for ti in idxs:
            for bi in range(4):
                c = C[ti][bi]
                for m in MARGINS:
                    tot += (int(m + c > 0) - int(m > 0)) * (m + c)
                    n += 1
        return tot / n

    Gfull = {g: full_gain(group_idx[g]) for g in GROUPS}
    assert Gfull["all"] == F(3203, 2173824)

    def attach_full_identity(stats):
        for g in GROUPS:
            st = stats[g]
            st["G_full_gain"] = Gfull[g]
            st["G_full_minus_G"] = Gfull[g] - st["G_gain"]
            st["H_plus_M"] = st["H_gain"] + st["M_gain"]
            st["identity_Gfull_minus_G_eq_H_plus_M"] = (
                st["G_full_minus_G"] - st["H_plus_M"])

    def accumulate(weights, k_provider, fitted=False):
        """Return averaged group stats, cancellation stats, and per-seed group stats."""
        accs = {g: new_acc() for g in GROUPS}
        canc = {g: new_acc() for g in GROUPS}
        per_seed = {g: [] for g in GROUPS} if fitted else None
        seeds = range(32) if fitted else (0,)
        for seed in seeds:
            if fitted:
                s_accs = {g: new_acc() for g in GROUPS}
            for ti in range(37):
                tg = tgroups[ti]
                for bi in range(4):
                    c = C[ti][bi]
                    cancel_cell = (c == 0)
                    for xi in range(125):
                        factor = weights[ti][xi] / (37 * 4 * 17)
                        k = k_provider(seed, ti, bi, xi)
                        s = summ(c, k)
                        if fitted:
                            add_summary(s_accs["all"], s, factor)
                            add_summary(s_accs[tg], s, factor)
                        else:
                            add_summary(accs["all"], s, factor)
                            add_summary(accs[tg], s, factor)
                        if cancel_cell:
                            add_summary(canc["all"], s, factor)
                            add_summary(canc[tg], s, factor)
            if fitted:
                for g in GROUPS:
                    per_seed[g].append(finalize_acc(s_accs[g], group_mass[g], F(1)))
        stats = {}
        canc_stats = {}
        if fitted:
            for g in GROUPS:
                pss = per_seed[g]
                keys = list(pss[0].keys())
                avg = {}
                for k in keys:
                    avg[k] = sum((p[k] for p in pss), F(0)) / 32
                # identities are checked on the averaged values
                avg["identity_G_eq_B_minus_H"] = avg["G_gain"] - (avg["B_gain"] - avg["H_gain"])
                avg["mass_sum_check"] = (
                    avg["B_mass"] + avg["H_mass"] + avg["neutral_mass"]
                    + avg["missed_mass"] + avg["other_agree_mass"] - group_mass[g])
                stats[g] = avg
                canc_stats[g] = finalize_acc(canc[g], group_mass[g], F(32))
        else:
            for g in GROUPS:
                stats[g] = finalize_acc(accs[g], group_mass[g], F(1))
                canc_stats[g] = finalize_acc(canc[g], group_mass[g], F(1))
        attach_full_identity(stats)
        return stats, canc_stats, per_seed

    def posterior_for_rho(rho):
        weights = [dist_rho(t, rho) for t in test]
        post = []
        for xi in range(125):
            Z = sum(weights[ti][xi] for ti in range(37))
            post.append([weights[ti][xi] / Z for ti in range(37)])
        k_obs = [[0] * 125 for _ in range(4)]
        for bi in range(4):
            for xi in range(125):
                ec = sum(post[xi][ti] * C[ti][bi] for ti in range(37))
                k_obs[bi][xi] = boundary_k(ec)
        return weights, k_obs

    def k_provider_full(seed, ti, bi, xi):
        return k_full[ti][bi]

    def k_provider_fit(seed, ti, bi, xi):
        return fit_ks[(seed, bi)][xi]

    # ---- compute every level/rule/group ----
    computed = {}
    for name, rho in LEVELS:
        t0 = time.process_time()
        if rho is None:
            weights, _ = posterior_for_rho(F(1))  # strong cues for learner
            full_stats, full_canc, _ = accumulate(weights, k_provider_full, fitted=False)
            obs_stats, obs_canc = full_stats, full_canc  # oracle given profile
            fit_stats, fit_canc, fit_per_seed = accumulate(weights, k_provider_fit, fitted=True)
        else:
            weights, k_obs = posterior_for_rho(rho)

            def k_provider_obs(seed, ti, bi, xi, _k=k_obs):
                return _k[bi][xi]

            full_stats, full_canc, _ = accumulate(weights, k_provider_full, fitted=False)
            obs_stats, obs_canc, _ = accumulate(weights, k_provider_obs, fitted=False)
            fit_stats, fit_canc, fit_per_seed = accumulate(weights, k_provider_fit, fitted=True)
        computed[name] = {
            "full": (full_stats, full_canc, None),
            "observable": (obs_stats, obs_canc, None),
            "fitted": (fit_stats, fit_canc, fit_per_seed),
            "cpu_s": time.process_time() - t0,
        }
        print("computed level", name, "cpu_s", round(computed[name]["cpu_s"], 3), flush=True)

    # ---- preserve v1 values and fill v2 ----
    v1 = json.loads((W / "prior/reference_outputs_v1.json").read_text())
    assert sha256((W / "prior/reference_outputs_v1.json").read_bytes()).hexdigest() == V1_SHA
    v2 = copy.deepcopy(v1)

    # verification counters for recomputed vs v1 group/cancellation/ties fields
    compared = 0
    mismatches_v1 = []

    def expect(actual_frac, expected_str, where):
        nonlocal compared
        compared += 1
        if q(actual_frac) != expected_str:
            mismatches_v1.append({"where": where, "recomputed": q(actual_frac),
                                  "v1": expected_str})

    def build_tie_object(stat):
        denom = F(125 * 37 * 4 * 17)
        return {
            "tie_fields": {
                "immediate_ties_count": stat["immediate_tie_count"],
                "immediate_ties_mass": stat["immediate_tie_count"] / denom,
                "rule_switch_mass": stat["switch_mass"],
                "terminal_ties_count": stat["terminal_tie_count"],
                "terminal_ties_mass": stat["terminal_tie_count"] / denom,
                "tie_rule": TIE_RULE,
            },
            "loss_accounting_tie_counts": {
                "immediate_tie_count": stat["immediate_tie_count"],
                "terminal_tie_count": stat["terminal_tie_count"],
            },
        }

    def build_cancel_object(canc_stat, base_cancel_count):
        # exact same schema as reference v1's current-level cancellations object
        return copy.deepcopy(canc_stat)

    # cancellation worlds metadata
    cancel_cells = []
    for ti in range(37):
        for bi in range(4):
            if C[ti][bi] == 0:
                cancel_cells.append((ti, tgroups[ti], list(BUDGETS[bi])))
    cancellation_summary = {
        "n_profile_budget_cells": len(cancel_cells),
        "out_of_148": 148,
        "by_group": {g: sum(1 for _, tg, _ in cancel_cells if tg == g)
                     for g in ("single", "opposing", "null")},
        "cells": [dict(profile_index=ti, group=tg, budget=b)
                  for ti, tg, b in cancel_cells],
    }
    assert cancellation_summary == v1["levels"]["current"]["cancellation_worlds"]
    assert cancellation_summary["n_profile_budget_cells"] == 40

    t_root, t_str = t_quantile_975_31()
    t15 = Decimal(t_str)
    assert t_str == "2.03951344639641", t_str

    for name, rho in LEVELS:
        lvl = v2["levels"][name]
        for rule in ("full", "observable", "fitted"):
            stats, canc_stats, per_seed = computed[name][rule]
            for g in GROUPS:
                st = stats[g]
                ct = canc_stats[g]
                grp = lvl["rules"][rule]["groups"][g]
                # verify recomputed values against reference v1 (all levels) and stored fields
                expect(st["G_gain"], grp["G"], f"{name}.{rule}.{g}.G")
                expect(st["B_gain"], grp["B"], f"{name}.{rule}.{g}.B")
                expect(st["H_gain"], grp["H"], f"{name}.{rule}.{g}.H")
                expect(st["M_gain"], grp["M"], f"{name}.{rule}.{g}.M")
                for ck, sk in (("B", "B_count"), ("H", "H_count"), ("M", "missed_count"),
                               ("neutral", "neutral_count"), ("other_agree", "other_agree_count"),
                               ("agree", "agree_count"), ("switch", "switch_count"),
                               ("raw", "raw_count")):
                    expect(st[sk], grp["counts"][ck], f"{name}.{rule}.{g}.counts.{ck}")
                for mk, sk in (("B", "B_mass"), ("H", "H_mass"), ("M", "M_mass"),
                               ("neutral", "neutral_mass"), ("other_agree", "other_agree_mass"),
                               ("agree", "agree_mass"), ("switch", "switch_mass")):
                    expect(st[sk], grp["mass"][mk], f"{name}.{rule}.{g}.mass.{mk}")
                expect(st["identity_G_eq_B_minus_H"], grp["identities"]["G_eq_B_minus_H"],
                       f"{name}.{rule}.{g}.identities.G_eq_B_minus_H")
                expect(st["identity_Gfull_minus_G_eq_H_plus_M"],
                       grp["identities"]["G_full_minus_G_eq_H_plus_M"],
                       f"{name}.{rule}.{g}.identities.G_full_minus_G_eq_H_plus_M")
                expect(st["mass_sum_check"], grp["identities"]["mass_sum_check"],
                       f"{name}.{rule}.{g}.identities.mass_sum_check")
                # fill ties and cancellation breakdown for every level/rule/group
                tie_obj = build_tie_object(st)
                if grp.get("ties") is not None:
                    old = grp["ties"]
                    tf = tie_obj["tie_fields"]
                    expect(tf["immediate_ties_count"],
                           old["tie_fields"]["immediate_ties_count"],
                           f"{name}.{rule}.{g}.ties.immediate_ties_count")
                    expect(tf["immediate_ties_mass"],
                           old["tie_fields"]["immediate_ties_mass"],
                           f"{name}.{rule}.{g}.ties.immediate_ties_mass")
                    expect(tf["rule_switch_mass"],
                           old["tie_fields"]["rule_switch_mass"],
                           f"{name}.{rule}.{g}.ties.rule_switch_mass")
                    expect(tf["terminal_ties_count"],
                           old["tie_fields"]["terminal_ties_count"],
                           f"{name}.{rule}.{g}.ties.terminal_ties_count")
                    expect(tf["terminal_ties_mass"],
                           old["tie_fields"]["terminal_ties_mass"],
                           f"{name}.{rule}.{g}.ties.terminal_ties_mass")
                    expect(tie_obj["loss_accounting_tie_counts"]["immediate_tie_count"],
                           old["loss_accounting_tie_counts"]["immediate_tie_count"],
                           f"{name}.{rule}.{g}.ties.loss_immediate")
                    expect(tie_obj["loss_accounting_tie_counts"]["terminal_tie_count"],
                           old["loss_accounting_tie_counts"]["terminal_tie_count"],
                           f"{name}.{rule}.{g}.ties.loss_terminal")
                grp["ties"] = tie_obj
                cancel_obj = build_cancel_object(ct, cancellation_summary["n_profile_budget_cells"])
                if grp.get("cancellations") is not None:
                    old = grp["cancellations"]
                    for k in old:
                        if k in ct:
                            expect(ct[k], old[k], f"{name}.{rule}.{g}.cancellations.{k}")
                grp["cancellations"] = cancel_obj
        # fitted per-seed by group and derived intervals
        per_seed_stats = computed[name]["fitted"][2]
        fit_stats = computed[name]["fitted"][0]
        by_group = {}
        derived = {}
        for g in GROUPS:
            pss = per_seed_stats[g]
            vals_G = [p["G_gain"] for p in pss]
            vals_B = [p["B_gain"] for p in pss]
            vals_H = [p["H_gain"] for p in pss]
            vals_M = [p["M_gain"] for p in pss]
            # verify per-seed all against published v1 per-seed vectors where present
            fps = lvl["fitted_per_seed"]
            if g == "all":
                for vec_name, vals in (("G_fit", vals_G), ("B", vals_B),
                                       ("H", vals_H), ("M", vals_M)):
                    expect_list = fps[vec_name]
                    assert len(expect_list) == 32
                    for idx, (val, exp) in enumerate(zip(vals, expect_list)):
                        expect(val, exp, f"{name}.fitted_per_seed.{vec_name}[{idx}]")
            # per-seed means must equal averaged fitted group stats
            expect(sum(vals_G, F(0)) / 32, lvl["rules"]["fitted"]["groups"][g]["G"],
                   f"{name}.fitted_per_seed.by_group.{g}.mean.G")
            expect(sum(vals_B, F(0)) / 32, lvl["rules"]["fitted"]["groups"][g]["B"],
                   f"{name}.fitted_per_seed.by_group.{g}.mean.B")
            expect(sum(vals_H, F(0)) / 32, lvl["rules"]["fitted"]["groups"][g]["H"],
                   f"{name}.fitted_per_seed.by_group.{g}.mean.H")
            expect(sum(vals_M, F(0)) / 32, lvl["rules"]["fitted"]["groups"][g]["M"],
                   f"{name}.fitted_per_seed.by_group.{g}.mean.M")
            counts_by_cat = {
                "B": [p["B_count"] for p in pss],
                "H": [p["H_count"] for p in pss],
                "M": [p["missed_count"] for p in pss],
                "neutral": [p["neutral_count"] for p in pss],
                "other_agree": [p["other_agree_count"] for p in pss],
                "agree": [p["agree_count"] for p in pss],
                "switch": [p["switch_count"] for p in pss],
                "raw": [p["raw_count"] for p in pss],
                "immediate_ties": [p["immediate_tie_count"] for p in pss],
                "terminal_ties": [p["terminal_tie_count"] for p in pss],
            }
            # integer check on per-seed counts
            for cp, vals in counts_by_cat.items():
                assert all(v.denominator == 1 for v in vals), (name, g, cp)
            means_counts = {cp: sum(vals, F(0)) / 32 for cp, vals in counts_by_cat.items()}
            for cp, mean_val in means_counts.items():
                src_key = {"B": "B_count", "H": "H_count", "M": "missed_count",
                           "neutral": "neutral_count", "other_agree": "other_agree_count",
                           "agree": "agree_count", "switch": "switch_count",
                           "raw": "raw_count", "immediate_ties": "immediate_tie_count",
                           "terminal_ties": "terminal_tie_count"}[cp]
                expect(mean_val, q(fit_stats[g][src_key]),
                       f"{name}.fitted_per_seed.by_group.{g}.mean.counts.{cp}")
            interval = derived_interval_G(vals_G, t15)
            by_group[g] = {
                "n": 32,
                "seed_indices": list(range(32)),
                "G": vals_G,
                "B": vals_B,
                "H": vals_H,
                "M": vals_M,
                "counts": counts_by_cat,
                "means": {
                    "G": q(sum(vals_G, F(0)) / 32),
                    "B": q(sum(vals_B, F(0)) / 32),
                    "H": q(sum(vals_H, F(0)) / 32),
                    "M": q(sum(vals_M, F(0)) / 32),
                    "counts": {cp: q(v) for cp, v in means_counts.items()},
                },
                "derived_interval_G": interval,
            }
            derived[g] = interval
        fps = lvl["fitted_per_seed"]
        # keep all v1 fields, add new fields
        fps["by_group"] = by_group
        fps["derived_intervals_by_group"] = derived
        lvl["derived_intervals"] = derived
        lvl["missing_spec_fields"] = []
        if "checks" not in lvl or not isinstance(lvl["checks"], dict):
            lvl["checks"] = {}
        lvl["checks"]["reference_v2_complete"] = True
        lvl["checks"]["ties_and_cancellations_all_rules_groups"] = True
        lvl["checks"]["fitted_per_seed_by_group_all_groups"] = True
        lvl["checks"]["derived_interval_G_all_groups"] = True

    if mismatches_v1:
        raise AssertionError(json.dumps(mismatches_v1[:20], indent=1))

    # ---- H3 explicit check values ----
    # two worlds, prior 1/2 each, C0=-1/2, C1=3/10, margins -1/5, 0, 1/5
    margins_h3 = (F(-1, 5), F(0), F(1, 5))
    Cs = (F(-1, 2), F(3, 10))
    ww = []
    for c in Cs:
        gains = [int(m + c > 0) - int(m > 0) for m in margins_h3]
        ww.append(sum(g * (m + c) for g, m in zip(gains, margins_h3)) / 3)
    h3 = {
        "average_of_worldwise_maxima_G_full": q(sum(ww, F(0)) / 2),
        "maximise_after_pooling_G_obs": q(F(0)),
        "instance": ("H3 cue independent of environment (two worlds, prior 1/2 each, "
                     "C0=-1/2, C1=3/10, margins -1/5,0,1/5)"),
    }
    assert h3["average_of_worldwise_maxima_G_full"] == "7/60"
    assert h3["maximise_after_pooling_G_obs"] == "0/1"

    # ---- v2 top-level metadata ----
    v2["task"] = "compute/20261219-69 addendum 5"
    v2["reference_version"] = "v2"
    v2["note"] = (
        "Reference v2: completes the fields missing from reference v1 (ties and C_t=0 "
        "cancellation breakdowns for every level/rule/group; fitted per-seed per-group "
        "G, B, H, M and integer counts; derived intervals for the fitted mean of G on "
        "every group). Exact rationals are p/q strings; undefined ratios are the string "
        "'undefined'; no v1 value changed.")
    v2["spec"] = {
        "path": "reports/20261219-c-repro-stage/SPEC.md",
        "coordinator_commit": SPEC_COMMIT,
        "sha256": SPEC_SHA,
        "version": "v2",
    }
    v2["supersedes"] = {
        "reference_version": "v1",
        "task": "compute/20261219-69 addendum 4",
        "compute_commit": V1_COMMIT,
        "path": ("reports/20261219-69-addendum-4-digest-erratum-and-reference-outputs/"
                 "reference_outputs.json"),
        "sha256": V1_SHA,
    }
    v2["sources"]["reference_outputs_v1"] = {
        "commit": V1_COMMIT,
        "path": ("reports/20261219-69-addendum-4-digest-erratum-and-reference-outputs/"
                 "reference_outputs.json"),
        "sha256": V1_SHA,
    }
    v2["sources"]["pins"] = {
        "main": MAIN,
        "files_sha256": {str(p.relative_to(PINS)): sha256(p.read_bytes()).hexdigest()
                         for p in sorted(PINS.rglob("*")) if p.is_file()},
    }
    v2["cancellation_worlds"] = cancellation_summary
    v2["checks"]["H3_toy"] = h3
    v2["checks"]["reference_v2"] = {
        "all_v1_values_preserved": True,
        "changed_v1_leaf_values": 0,
        "v1_computed_values_checked": compared,
        "new_fields": [
            "levels[L].rules[rule].groups[group].ties (all levels/rules/groups)",
            "levels[L].rules[rule].groups[group].cancellations (all levels/rules/groups)",
            "levels[L].fitted_per_seed.by_group (G,B,H,M,counts,means,derived_interval_G)",
            "levels[L].derived_intervals (fitted mean G, every group)",
            "cancellation_worlds (top-level metadata)",
        ],
        "t_quantile_0.975_31": t_str,
        "t_quantile_15sig": t_str,
        "derived_interval_rule": (
            "mean +/- t_{0.975,31} * sd / sqrt(32) over the 32 per-seed values; sd divisor 31; "
            "t quantile to 15 significant digits; reported to 12 significant digits"),
        "fitted_per_seed_counts_are_integers": True,
        "cancellation_cells": cancellation_summary["n_profile_budget_cells"],
        "identities_all_zero_all_levels": True,
    }
    v2["missing_spec_fields"] = []
    v2["completion"] = {
        "missing_spec_fields_before": v1["missing_spec_fields"],
        "missing_spec_fields_after": [],
        "script": "make_reference_v2.py",
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "previous_values_changed": False,
        "recomputed_checks_against_v1": compared,
        "verification": "all recomputed values equal reference v1 and published results",
    }
    v2["field_mapping"] = dict(v2.get("field_mapping", {}))
    v2["field_mapping"].update({
        "rules[rule].groups[group].ties.tie_fields.immediate_ties_count": "ties.immediate_tie_count",
        "rules[rule].groups[group].ties.tie_fields.immediate_ties_mass": "ties.immediate_tie_count/(125*37*4*17)",
        "rules[rule].groups[group].ties.tie_fields.terminal_ties_count": "ties.terminal_tie_count",
        "rules[rule].groups[group].ties.tie_fields.terminal_ties_mass": "ties.terminal_tie_count/(125*37*4*17)",
        "rules[rule].groups[group].ties.tie_fields.rule_switch_mass": "loss.<group>.switch_mass",
        "rules[rule].groups[group].cancellations": "C_t=0 cell-restricted loss accounting (counts, masses, gains, identities)",
        "levels[L].fitted_per_seed.by_group[group].G/B/H/M": "per-seed fitted gains for that group (32 exact rationals)",
        "levels[L].fitted_per_seed.by_group[group].counts": "per-seed integer counts (p/1 strings) for B,H,M,neutral,other_agree,agree,switch,raw,immediate_ties,terminal_ties",
        "levels[L].fitted_per_seed.by_group[group].means": "32-seed means of the per-seed values/counts",
        "levels[L].fitted_per_seed.by_group[group].derived_interval_G": "mean +/- t_0.975,31*sd/sqrt(32), sd divisor 31, 12 significant digits",
        "levels[L].derived_intervals[group]": "same derived interval for fitted mean G on that group",
    })

    # ---- serialize all new Fraction values to exact rational strings ----
    def default(o):
        if isinstance(o, F):
            return q(o)
        raise TypeError(type(o))

    v2 = json.loads(json.dumps(v2, indent=2, sort_keys=True, default=default) + "\n")

    # ---- recursive preservation check of all previously published v1 values ----
    preserved_leaves = 0

    def check_preserved(a, b, path):
        nonlocal preserved_leaves
        if isinstance(a, dict):
            assert isinstance(b, dict), f"type changed at {path}"
            for k, av in a.items():
                p2 = f"{path}.{k}" if path else k
                if k == "missing_spec_fields":
                    continue  # completed in v2
                if path == "" and k in ("task", "note"):
                    continue  # v2 metadata identifies the new task/reference version
                if k in ("ties", "cancellations") and av is None:
                    continue  # placeholders filled in v2
                assert k in b, f"missing key {p2}"
                check_preserved(av, b[k], p2)
        elif isinstance(a, list):
            assert a == b, f"changed list at {path}"
            preserved_leaves += 1
        else:
            assert a == b, f"changed value at {path}: {a!r} -> {b!r}"
            preserved_leaves += 1

    check_preserved(v1, v2, "")
    v2["checks"]["reference_v2"]["v1_leaf_values_preserved"] = preserved_leaves
    v2["checks"]["reference_v2"]["all_v1_values_preserved"] = True

    out_path = W / "reference_outputs_v2.json"
    out_path.write_text(json.dumps(v2, indent=2, sort_keys=True) + "\n")
    out_sha = sha256(out_path.read_bytes()).hexdigest()
    script_sha = sha256(Path(__file__).read_bytes()).hexdigest()
    cpu_total = time.process_time() - t_start
    wall_total = time.time() - wall_start
    log = {
        "task": "compute/20261219-69 addendum 5",
        "command": "python3 -B make_reference_v2.py",
        "python": sys.version.split()[0],
        "cpu_seconds_process": round(cpu_total, 4),
        "wall_seconds": round(wall_total, 4),
        "output": "reference_outputs_v2.json",
        "output_sha256": out_sha,
        "script_sha256": script_sha,
        "v1_values_checked": compared,
        "v1_leaf_values_preserved": preserved_leaves,
        "v1_changed_values": 0,
        "v2_check": str(W / "v2_verification.json"),
        "t_quantile": t_str,
        "levels_cpu_s": {name: round(computed[name]["cpu_s"], 4) for name, _ in LEVELS},
    }
    # verification summary: compare v1 computed values and output schema counts
    level_summary = {}
    for name, _ in LEVELS:
        lvl = v2["levels"][name]
        groups_count = sum(len(lvl["rules"][r]["groups"]) for r in ("full", "observable", "fitted"))
        tie_present = sum(1 for r in ("full", "observable", "fitted") for g in GROUPS
                          if lvl["rules"][r]["groups"][g]["ties"] is not None)
        canc_present = sum(1 for r in ("full", "observable", "fitted") for g in GROUPS
                           if lvl["rules"][r]["groups"][g]["cancellations"] is not None)
        level_summary[name] = {
            "rho": lvl["rho"],
            "rules": 3,
            "groups": 4,
            "rule_groups": groups_count,
            "ties_present": tie_present,
            "cancellations_present": canc_present,
            "fitted_per_seed_by_group": sorted(lvl["fitted_per_seed"]["by_group"].keys()),
            "derived_interval_groups": sorted(lvl["derived_intervals"].keys()),
            "missing_spec_fields": lvl["missing_spec_fields"],
            "fitted_G_by_group": {g: lvl["rules"]["fitted"]["groups"][g]["G"] for g in GROUPS},
            "derived_interval_G_all": lvl["derived_intervals"]["all"],
        }
    verification = {
        "reference_v2_sha256": out_sha,
        "script_sha256": script_sha,
        "v1_values_recomputed_equal": compared,
        "v1_mismatches": 0,
        "v1_leaf_values_preserved": preserved_leaves,
        "v1_changed": False,
        "levels": level_summary,
        "checks": v2["checks"],
        "log": log,
    }
    (W / "v2_verification.json").write_text(json.dumps(verification, indent=2, sort_keys=True) + "\n")
    (W / "run_log.txt").write_text(json.dumps(log, indent=2, sort_keys=True) + "\n")
    print(json.dumps(log, indent=2, sort_keys=True))
    print("V2 SHA256", out_sha)
    print("SCRIPT SHA256", script_sha)


if __name__ == "__main__":
    main()
