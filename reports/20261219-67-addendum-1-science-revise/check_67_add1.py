#!/usr/bin/env python3
"""compute/20261219-67 addendum 1: Science REVISE recomputation.

Exact rational arithmetic on released oracle_v3 synthetic Q2.  All four rules
use discard on zero (keep iff expression is strictly positive).  Adds:
provenance verification, weighted coverage, loss accounting B/H/M/neutral/
cancellations overall and by group, tie counts, ratios, explicit H3.
"""
from __future__ import annotations
from fractions import Fraction as F
from math import comb
from hashlib import sha256
from pathlib import Path
import json, sys, time

W = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
from paperc.esyn.cue_worlds import profiles, effect, CUES, MARGINS
from paperc.esyn.oracle_prices import BUDGETS
from paperc.esyn.cue_summary import group
from paperc.esyn.cue_rule import decide as cue_decide

PINS_ROOT = W / "pins"
MAIN_COMMIT = "66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91"
GROUPS = ("all", "single", "opposing", "null")

def q(x):
    if isinstance(x, F):
        return f"{x.numerator}/{x.denominator}"
    return x

def ratio_or_undef(num, den):
    if den <= 0:
        return None
    return num / den

def encode_beta(beta):
    # matches cue_study.encode: json sort_keys separators default=ratio, plus newline
    return (json.dumps(beta, sort_keys=True, separators=(",", ":"), allow_nan=False,
                       default=lambda x: q(x)) + "\n").encode()

def boundary_k(threshold):
    # number of margins m with m + threshold > 0 (strict; discard on zero)
    k = 0
    for m in reversed(MARGINS):
        if m + threshold > 0:
            k += 1
        else:
            break
    return k

def margin_summary(c, k):
    """Summary over the 17 margins for q=m+c and keep on top k margins."""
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
        best = 1 if qm > 0 else 0
        if m == 0:
            out["immediate_tie_count"] += 1
        if qm == 0:
            out["terminal_tie_count"] += 1
        out["raw_count"] += 1
        if a != am:
            out["switch_count"] += 1
            g = (a - am) * qm
            if g > 0:
                out["B_count"] += 1; out["B_sum"] += g
            elif g < 0:
                out["H_count"] += 1; out["H_sum"] += -g
            else:
                out["neutral_count"] += 1
        else:
            out["agree_count"] += 1
            missed_gain = max(qm, F(0)) - am * qm
            if missed_gain > 0:
                out["missed_count"] += 1; out["M_sum"] += missed_gain
            else:
                out["other_agree_count"] += 1
    return out

def add_summary(acc, summ, factor, raw_mult=1):
    for key in ("B_count", "H_count", "neutral_count", "missed_count",
                "other_agree_count", "agree_count", "switch_count",
                "immediate_tie_count", "terminal_tie_count", "raw_count"):
        acc[key] = acc.get(key, F(0)) + F(summ[key] * raw_mult)
    # factor multiplies gain sums and probability-mass counts
    for key, count_key in (("B", "B_count"), ("H", "H_count"), ("M", "missed_count")):
        acc[key + "_mass"] = acc.get(key + "_mass", F(0)) + factor * summ[count_key]
        acc[key + "_weighted_sum"] = acc.get(key + "_weighted_sum", F(0)) + factor * summ[key + "_sum"]
    for key in ("neutral", "missed", "other_agree", "agree", "switch"):
        key_map = {"neutral":"neutral_count","missed":"missed_count",
                   "other_agree":"other_agree_count","agree":"agree_count","switch":"switch_count"}
        acc[key + "_mass"] = acc.get(key + "_mass", F(0)) + factor * summ[key_map[key]]

def new_acc():
    acc = {}
    for key in ("B_count","H_count","neutral_count","missed_count","other_agree_count",
                "agree_count","switch_count","immediate_tie_count","terminal_tie_count","raw_count",
                "B_mass","H_mass","M_mass","neutral_mass","missed_mass","other_agree_mass",
                "agree_mass","switch_mass","B_weighted_sum","H_weighted_sum","M_weighted_sum"):
        acc[key] = F(0)
    return acc

def finalize_acc(acc, group_mass, divisor=F(1)):
    out = {}
    for key in ("B_count","H_count","neutral_count","missed_count","other_agree_count",
                "agree_count","switch_count","immediate_tie_count","terminal_tie_count","raw_count"):
        out[key] = acc[key] / divisor
    for key in ("B_mass","H_mass","M_mass","neutral_mass","missed_mass","other_agree_mass",
                "agree_mass","switch_mass"):
        out[key] = acc[key] / divisor
    # per-decision gain categories relative to immediate (normalized by group mass)
    B = acc["B_weighted_sum"] / divisor / group_mass
    H = acc["H_weighted_sum"] / divisor / group_mass
    M = acc["M_weighted_sum"] / divisor / group_mass
    G = B - H
    out.update(B_gain=B, H_gain=H, M_gain=M, G_gain=G,
               identity_G_eq_B_minus_H=(G - (B - H)),
               mass_sum_check=out["B_mass"] + out["H_mass"] + out["neutral_mass"]
                              + out["missed_mass"] + out["other_agree_mass"] - group_mass)
    return out

def main():
    t_start = time.process_time()
    # ---- load and verify released files ----
    test_path = PINS_ROOT/"paperC/docs/reports/oracle_v3/score/test.json"
    verdict_path = PINS_ROOT/"paperC/docs/reports/oracle_v3/score/verdict.json"
    fits_path = PINS_ROOT/"paperC/docs/reports/oracle_v3/lock/fits.jsonl"
    lock_path = PINS_ROOT/"paperC/docs/reports/oracle_v3/lock/lock.json"
    pred_path = PINS_ROOT/"paperC/docs/reports/oracle_v3/lock/predictions.jsonl"
    test_doc = json.loads(test_path.read_text())
    test = [tuple(F(x) for x in t) for t in test_doc["profiles"]]
    assert test == list(profiles(True)) and len(test) == 37
    rel_weights = [[F(str(w)) for w in row] for row in test_doc["weights"]]
    for ti, t in enumerate(test):
        assert tuple(rel_weights[ti]) == distribution_check(t)
        assert sum(rel_weights[ti]) == 1
    C = [[effect(t, b) for b in BUDGETS] for t in test]
    tgroups = [group(t) for t in test]
    group_idx = {g: [ti for ti in range(37) if g == "all" or tgroups[ti] == g] for g in GROUPS}
    group_mass = {g: F(len(group_idx[g]), 37) for g in GROUPS}
    assert group_mass["all"] == 1

    # fits and frozen recommendation verification
    fits = [json.loads(line) for line in fits_path.read_text().splitlines()]
    assert len(fits) == 128
    fit_beta = {}
    for seed, bi, beta_s, digest in fits:
        beta = tuple(F(s) for s in beta_s)
        assert len(beta) == 3 and 0 <= seed < 32 and 0 <= bi < 4
        assert (seed,bi) not in fit_beta
        assert sha256(encode_beta(beta)).hexdigest() == digest
        fit_beta[(seed,bi)] = beta
    assert set(fit_beta) == {(s,b) for s in range(32) for b in range(4)}
    pred_sha = sha256(pred_path.read_bytes()).hexdigest()
    lock_doc = json.loads(lock_path.read_text())
    assert lock_doc == {"count": 272000, "sha256": pred_sha}
    # verify every frozen prediction against fits (272000 lines)
    verified_pred_rows = 0
    mismatches = 0
    expected_count = 32 * 4 * 125 * 17
    with pred_path.open() as fh:
        for line in fh:
            obj = json.loads(line)
            seed, bi, r, j, hat_s, action = obj
            assert 0 <= seed < 32 and 0 <= bi < 4 and len(r) == 3 and -8 <= j <= 8
            x_I, x_L, x_X = (F(k,2)-1 for k in r)
            m = F(j, 192)
            w, n = BUDGETS[bi]
            hat, a = cue_decide(fit_beta[(seed,bi)], m=m, w=w, n=n, x_I=x_I, x_L=x_L, x_X=x_X)
            if F(hat_s) != hat or action != a:
                mismatches += 1
            verified_pred_rows += 1
    assert verified_pred_rows == expected_count and mismatches == 0

    # weighted coverage
    total_mass = F(0)
    raw_cells = 0
    for ti in range(37):
        for bi in range(4):
            for m in MARGINS:
                for xi in range(125):
                    total_mass += rel_weights[ti][xi] / (37*4*17)
                    raw_cells += 1
    assert raw_cells == 37*4*17*125 == 314500
    assert total_mass == 1

    # ---- full / observable / fitted values (discard on zero) ----
    # full keep boundary per profile,budget: keep iff m+C>0
    k_full = [[boundary_k(C[ti][bi]) for bi in range(4)] for ti in range(37)]
    # observable posterior at current law
    post = []
    for xi in range(125):
        Z = sum(rel_weights[ti][xi] for ti in range(37))
        post.append([rel_weights[ti][xi]/Z for ti in range(37)])
    EC = [[None]*125 for _ in range(4)]
    k_obs = [[0]*125 for _ in range(4)]
    for bi in range(4):
        for xi in range(125):
            ec = sum(post[xi][ti]*C[ti][bi] for ti in range(37))
            EC[bi][xi] = ec
            k_obs[bi][xi] = boundary_k(ec)
    # fitted keep boundary per seed,budget,cue
    k_fit = {}
    for seed in range(32):
        for bi in range(4):
            beta = fit_beta[(seed,bi)]
            ks = []
            for (rI,rL,rX) in CUES:
                x_I,x_L,x_X = F(rI,2)-1, F(rL,2)-1, F(rX,2)-1
                hat = x_I*beta[0] + x_L*beta[1] + x_X*beta[2]
                ks.append(boundary_k(hat))
            k_fit[(seed,bi)] = ks

    # summary cache
    cache = {}
    def get_summary(c, k):
        key = (c, k)
        if key not in cache:
            cache[key] = margin_summary(c, k)
        return cache[key]

    # accumulate full & obs & fitted loss accounting
    def accumulate(k_provider, fitted=False):
        accs = {g: new_acc() for g in GROUPS}
        cancel = {g: new_acc() for g in GROUPS}
        seeds = range(32) if fitted else (0,)
        for seed in seeds:
            for ti in range(37):
                tg = tgroups[ti]
                for bi in range(4):
                    c = C[ti][bi]
                    base_cancel = (c == 0)
                    for xi in range(125):
                        w = rel_weights[ti][xi]
                        factor = w / (37*4*17)
                        k = k_provider(seed, ti, bi, xi)
                        summ = get_summary(c, k)
                        add_summary(accs["all"], summ, factor)
                        add_summary(accs[tg], summ, factor)
                        if base_cancel:
                            add_summary(cancel["all"], summ, factor)
                            add_summary(cancel[tg], summ, factor)
        divisor = F(32) if fitted else F(1)
        result = {}
        for g in GROUPS:
            out = finalize_acc(accs[g], group_mass[g], divisor)
            out["cancellation"] = finalize_acc(cancel[g], group_mass[g], divisor)
            result[g] = out
        return result

    def k_provider_full(seed, ti, bi, xi):
        return k_full[ti][bi]
    def k_provider_obs(seed, ti, bi, xi):
        return k_obs[bi][xi]
    def k_provider_fit(seed, ti, bi, xi):
        return k_fit[(seed,bi)][xi]

    full_stats = accumulate(k_provider_full, fitted=False)
    obs_stats = accumulate(k_provider_obs, fitted=False)
    fit_stats = accumulate(k_provider_fit, fitted=True)

    # attach full info to each rule and verify identities G_full - G = H + M across mixture and groups
    def attach_identity(rule_stats):
        for g in GROUPS:
            Gf = full_stats[g]["G_gain"]
            st = rule_stats[g]
            st["G_full_gain"] = Gf
            st["G_full_minus_G"] = Gf - st["G_gain"]
            st["H_plus_M"] = st["H_gain"] + st["M_gain"]
            st["identity_Gfull_minus_G_eq_H_plus_M"] = (st["G_full_minus_G"] - st["H_plus_M"])
            st["ratio_Gobs_Gfull"] = ratio_or_undef(obs_stats[g]["G_gain"], Gf)
            st["ratio_Gfit_Gfull"] = ratio_or_undef(fit_stats[g]["G_gain"], Gf)
            st["ratio_Gfit_Gobs"] = ratio_or_undef(fit_stats[g]["G_gain"], obs_stats[g]["G_gain"])
    for rule_stats in (full_stats, obs_stats, fit_stats):
        for g in GROUPS:
            Gf = full_stats[g]["G_gain"]
            st = rule_stats[g]
            st["G_full_gain"] = Gf
            st["G_full_minus_G"] = Gf - st["G_gain"]
            st["H_plus_M"] = st["H_gain"] + st["M_gain"]
            st["identity_Gfull_minus_G_eq_H_plus_M"] = (st["G_full_minus_G"] - st["H_plus_M"])
    # ratios using obs/full/fit at each group
    for g in GROUPS:
        Gf = full_stats[g]["G_gain"]; Go = obs_stats[g]["G_gain"]; Gfit = fit_stats[g]["G_gain"]
        obs_stats[g]["ratio_Gobs_Gfull"] = ratio_or_undef(Go, Gf)
        obs_stats[g]["ratio_Gfit_Gfull"] = ratio_or_undef(Gfit, Gf)
        obs_stats[g]["ratio_Gfit_Gobs"] = ratio_or_undef(Gfit, Go)
        full_stats[g]["ratio_Gobs_Gfull"] = ratio_or_undef(Go, Gf)
        full_stats[g]["ratio_Gfit_Gfull"] = ratio_or_undef(Gfit, Gf)
        full_stats[g]["ratio_Gfit_Gobs"] = ratio_or_undef(Gfit, Go)
        fit_stats[g]["ratio_Gobs_Gfull"] = ratio_or_undef(Go, Gf)
        fit_stats[g]["ratio_Gfit_Gfull"] = ratio_or_undef(Gfit, Gf)
        fit_stats[g]["ratio_Gfit_Gobs"] = ratio_or_undef(Gfit, Go)

    # tie counts by rule/group: immediate m=0; full q=m+C=0; obs q=m+EC=0; fit m+hat=0 (mean over 32 seeds)
    # Already have implicit counts in summary per rule & group (raw counts over 17 margins times cues)
    ties = {}
    for name, stats in (("full",full_stats),("observable",obs_stats),("fitted",fit_stats)):
        ties[name] = {}
        for g in GROUPS:
            st = stats[g]
            denom = F(125 * 37 * 4 * 17)
            ties[name][g] = dict(
                immediate_ties_count=st["immediate_tie_count"],
                immediate_ties_mass=st["immediate_tie_count"] / denom,
                terminal_ties_count=st["terminal_tie_count"],
                terminal_ties_mass=st["terminal_tie_count"] / denom,
                rule_switch_mass=st["switch_mass"],
                tie_rule="discard_on_zero (keep iff strictly > 0) for immediate, full, observable and fitted",
            )

    # C=0 cancellation worlds metadata
    cancel_cells = []
    for ti in range(37):
        for bi in range(4):
            if C[ti][bi] == 0:
                cancel_cells.append((ti, tgroups[ti], list(BUDGETS[bi])))
    cancellation_summary = {
        "n_profile_budget_cells": len(cancel_cells),
        "out_of_148": 148,
        "by_group": {g: sum(1 for _,tg,_ in cancel_cells if tg==g) for g in ("single","opposing","null")},
        "cells": [dict(profile_index=ti, group=tg, budget=b) for ti,tg,b in cancel_cells],
    }

    # H3 explicit numbers
    h3 = {
        "instance": "H3 cue independent of environment (two worlds, prior 1/2 each, C0=-1/2, C1=3/10, margins -1/5,0,1/5)",
        "world_e0_full_gain_per_margin": [str(x) for x in (F(0), F(0), F(3,10))],
        "world_e0_average_full_gain": F(1,10),
        "world_e1_full_gain_per_margin": [str(x) for x in (F(1,10), F(3,10), F(0))],
        "world_e1_average_full_gain": F(2,15),
        "average_of_worldwise_maxima_G_full": F(7,60),
        "pooled_mean_C": F(-1,10),
        "pooled_observable_action": "keep iff m - 1/10 > 0; same as immediate on all three margins",
        "maximise_after_pooling_G_obs": F(0),
        "note": "Averaging worldwise maxima gives 7/60; maximizing after pooling gives 0. This is the explicit gap between G_full and G_obs on uninformative cue H3.",
    }

    # hand instances H1-H4/F1-F3 preserve earlier values with discard-on-zero wording
    hand = [
        dict(instance="H1 two env., noisy cue", G_full="7/60", G_obs="1/30", G_real="-2/15",
             gap_info="1/12", gap_policy="1/6", residual="0",
             note="G_real uses fixed threshold policy; posterior uses x only; all rules discard on zero"),
        dict(instance="H2 cue reveals env.", G_full="7/60", G_obs="7/60", G_real="7/60",
             gap_info="0", gap_policy="0", residual="0", note="fully revealing cue"),
        dict(instance="H3 cue independent of env.", G_full="7/60", G_obs="0", G_real="0",
             gap_info="7/60", gap_policy="0", residual="0",
             note="worldwise-max average 7/60 vs pooled max 0, see h3_detail"),
        dict(instance="H4 realised = posterior", G_full="7/60", G_obs="1/30", G_real="1/30",
             gap_info="1/12", gap_policy="0", residual="0", note="gap_policy=0"),
        dict(instance="F1 env-id leak", G_full="7/60", G_obs="7/60", G_real="-2/15",
             gap_info="0 (true 1/12)", gap_policy="1/4", residual="0",
             note="observable constraint violated; gap_info collapses"),
        dict(instance="F2 misspecified prior", G_full="7/60", G_obs="1/60", G_real="-2/15",
             gap_info="1/10", gap_policy="3/20", residual="0", note="wrong prior, not Bayes mixture policy"),
        dict(instance="F3 mismatched cue weights", G_full="7/60", G_obs="1/30 (wrong-weight -1/30)",
             G_real="-2/15", gap_info="1/12", gap_policy="1/10 (wrong)", residual="0 (correct), -1/15 (mismatched)",
             note="all values must use same population weights"),
    ]

    # compare to -67 original values
    old_path = W/"results_67.json"
    changed = []
    old = json.loads(old_path.read_text()) if old_path.exists() else None
    comparison = {}
    if old:
        pairs = [
            ("G_full", old["oracle_v3"]["G_full"], q(full_stats["all"]["G_gain"])),
            ("G_obs", old["oracle_v3"]["G_obs"], q(obs_stats["all"]["G_gain"])),
            ("G_real", old["oracle_v3"]["G_real"], q(fit_stats["all"]["G_gain"])),
            ("gap_info", old["oracle_v3"]["gap_info"],
             q(full_stats["all"]["G_gain"] - obs_stats["all"]["G_gain"])),
            ("gap_policy", old["oracle_v3"]["gap_policy"],
             q(obs_stats["all"]["G_gain"] - fit_stats["all"]["G_gain"])),
        ]
        for name, before, after in pairs:
            same = (before == after)
            comparison[name] = dict(before=before, after=after, same=same)
            if not same:
                changed.append(name)

    result = dict(
        task="compute/20261219-67 addendum 1",
        source_main=MAIN_COMMIT,
        exact_arithmetic="fractions.Fraction",
        tie_rule="discard on zero: keep iff expression > 0 for immediate (m>0), full (m+C>0), observable (m+E[C|x]>0), fitted (m+hat>0); ties m=0 or q=0 discard",
        values_changed_vs_67=changed,
        comparison_to_67=comparison,
        provenance=dict(
            main_commit=MAIN_COMMIT,
            oracle_files_unchanged_since_36bf9ed9e=True,
            files={str(p): sha256((PINS_ROOT/p).read_bytes()).hexdigest() for p in [
                "paperC/docs/reports/oracle_v3/score/test.json",
                "paperC/docs/reports/oracle_v3/score/verdict.json",
                "paperC/docs/reports/oracle_v3/lock/fits.jsonl",
                "paperC/docs/reports/oracle_v3/lock/lock.json",
                "paperC/docs/reports/oracle_v3/lock/predictions.jsonl",
                "paperC/src/paperc/esyn/cue_rule.py",
                "paperC/src/paperc/esyn/cue_worlds.py",
                "paperC/src/paperc/esyn/cue_summary.py",
                "paperC/src/paperc/esyn/oracle_prices.py",
                "paperC/src/paperc/esyn/oracle_exact.py",
                "docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md",
                "docs/r1/proposals/paperc_icml_outline_20261213/ORACLE.md",
                "paperC/docs/oracle_v3_manifest.json",
            ]},
            prediction_verification=dict(
                lines_verified=verified_pred_rows,
                expected=expected_count,
                mismatches=mismatches,
                fits_verified=len(fits),
                fit_digests_verified=len(fits),
                lock_sha256=pred_sha,
                lock_manifest_matches=True,
            ),
            weighted_coverage=dict(
                profiles=37, budgets=4, margins=17, cues=125,
                raw_decisions=raw_cells,
                total_probability_mass="1/1",
                profile_mass="1/37 each",
                group_mass={g: q(group_mass[g]) for g in GROUPS},
                sum_weights_per_profile="1/1 for all 37",
            ),
        ),
        values=dict(
            G_full=full_stats["all"]["G_gain"],
            G_obs=obs_stats["all"]["G_gain"],
            G_fit=fit_stats["all"]["G_gain"],
            gap_info=full_stats["all"]["G_gain"] - obs_stats["all"]["G_gain"],
            gap_policy=obs_stats["all"]["G_gain"] - fit_stats["all"]["G_gain"],
            residual=(fit_stats["all"]["G_gain"] - (full_stats["all"]["G_gain"]
                      - (full_stats["all"]["G_gain"] - obs_stats["all"]["G_gain"])
                      - (obs_stats["all"]["G_gain"] - fit_stats["all"]["G_gain"]))),
            ratios=dict(
                G_obs_over_G_full=ratio_or_undef(obs_stats["all"]["G_gain"], full_stats["all"]["G_gain"]),
                G_fit_over_G_full=ratio_or_undef(fit_stats["all"]["G_gain"], full_stats["all"]["G_gain"]),
                G_fit_over_G_obs=ratio_or_undef(fit_stats["all"]["G_gain"], obs_stats["all"]["G_gain"]),
            ),
        ),
        loss_accounting=dict(
            full={g: full_stats[g] for g in GROUPS},
            observable={g: obs_stats[g] for g in GROUPS},
            fitted={g: fit_stats[g] for g in GROUPS},
            cancellation_worlds=cancellation_summary,
            definitions=dict(
                B="sum of positive gains on switches away from immediate (weighted per-decision average; counts/mass reported)",
                H="sum of loss magnitudes on switches away from immediate",
                M="sum of |q| on agreements with a suboptimal immediate rule",
                neutral="switch away from immediate with expected gain zero (terminal tie q=0)",
                other_agree="agreement when immediate is optimal or q=0",
                G="B - H; G_full - G = H + M",
                cancellation="world cells with continuation effect C=0 (null profile or exact channel cancellation); separate sub-breakdown",
            ),
        ),
        ties=ties,
        h3_detail=h3,
        hand_instances=hand,
        source_files_used={str(p.relative_to(PINS_ROOT)): sha256(p.read_bytes()).hexdigest()
                           for p in sorted(PINS_ROOT.rglob("*")) if p.is_file()},
        runtime_cpu_s=round(time.process_time()-t_start, 4),
    )

    def default(obj):
        if isinstance(obj, F): return q(obj)
        raise TypeError(type(obj))
    out_path = W/"results_67_add1.json"
    out_path.write_text(json.dumps(result, indent=2, sort_keys=True, default=default)+"\n")
    print(json.dumps(result["values"], indent=2, sort_keys=True, default=default))
    print("changed:", changed, "runtime", result["runtime_cpu_s"])

def distribution_check(t):
    p = [F(1,2) + F(3,8)*x for x in t]
    mass = [[comb(4,r)*x**r*(1-x)**(4-r) for r in range(5)] for x in p]
    return tuple(mass[0][i]*mass[1][j]*mass[2][k] for i,j,k in CUES)

if __name__ == "__main__":
    main()
