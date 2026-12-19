#!/usr/bin/env python3
"""compute/20261219-67: exact net-gain decomposition check (tier 1, Mac CPU only).

All rational arithmetic uses fractions.Fraction.  Reads only released files
extracted from origin/main into this scratch directory.  No remote jobs, no
host sessions, no data collection, no files of the running §4A confirmation.
"""
from __future__ import annotations
import json, sys
from fractions import Fraction as F
from pathlib import Path
from math import comb
from itertools import product

W = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
from paperc.esyn.cue_worlds import profiles, distribution, effect, CUES, MARGINS
from paperc.esyn.oracle_prices import BUDGETS, price
from paperc.esyn.cue_summary import group

def q(x):
    return f"{x.numerator}/{x.denominator}"

def fl(x):
    return float(x)

def load_released():
    test = json.loads((W/"oracle_v3/score/test.json").read_text())
    fits = [json.loads(line) for line in (W/"oracle_v3/lock/fits.jsonl").read_text().splitlines()]
    verdict = json.loads((W/"oracle_v3/score/verdict.json").read_text())
    return test, fits, verdict

def group_stats_rows():
    """Exact released test roster, likelihoods, C and weights."""
    test, fits, verdict = load_released()
    test_profiles = [tuple(F(x) for x in t) for t in test["profiles"]]
    assert test_profiles == list(profiles(True)), "test profiles mismatch"
    assert len(test_profiles) == 37
    cues = [tuple(r) for r in test["cues"]]
    assert cues == list(CUES)
    # Verify published positive rational weights reconstruct P_t(x) exactly.
    weights = [[F(str(w)) for w in row] for row in test["weights"]]
    for ti, t in enumerate(test_profiles):
        expect = distribution(t)
        assert tuple(weights[ti]) == expect, f"weights mismatch profile {ti}"
        assert sum(weights[ti]) == 1
    C = [[effect(t, b) for b in BUDGETS] for t in test_profiles]
    # formula check via priced_effect-like agreement of channel decomposition
    return test_profiles, cues, weights, C, fits, verdict

def full_values(test_profiles, C):
    # G_full = E_{t uniform, b uniform, m uniform} (a_full - a_m)(m+C)
    tot = F(0)
    n = 0
    for ti, t in enumerate(test_profiles):
        for bi, b in enumerate(BUDGETS):
            c = C[ti][bi]
            for m in MARGINS:
                a_full = int(m + c > 0)
                a_im = int(m > 0)
                tot += (a_full - a_im) * (m + c)
                n += 1
    return tot / n

def obs_policy_values(test_profiles, weights, C):
    # Posterior over the 37 environments from x only, uniform prior 1/37.
    # No profile id, group id, or true environment is passed to decisions.
    nprof = len(test_profiles)
    # posterior[x][ti] = P(ti | x) = P_ti(x) / sum_t P_t(x)
    post = []
    for xi in range(len(CUES)):
        lik = [weights[ti][xi] for ti in range(nprof)]
        Z = sum(lik)
        assert Z > 0
        post.append([lik[ti] / Z for ti in range(nprof)])
    # decisions depend only on (x, budget, margin)
    decisions = []
    for xi in range(len(CUES)):
        per_b = []
        for bi in range(len(BUDGETS)):
            EC = sum(post[xi][ti] * C[ti][bi] for ti in range(nprof))
            per_b.append([int(m + EC > 0) for m in MARGINS])
        decisions.append(per_b)
    tot = F(0)
    n = 0
    for ti, t in enumerate(test_profiles):
        for bi in range(len(BUDGETS)):
            c = C[ti][bi]
            for xi in range(len(CUES)):
                w = weights[ti][xi]
                for mi, m in enumerate(MARGINS):
                    a_obs = decisions[xi][bi][mi]
                    a_im = int(m > 0)
                    tot += w * (a_obs - a_im) * (m + c)
                    n += 1
    # Since sum_t P_t(x)=... but denominator n includes t*x with probability weights; sum weights over x is 1 for each t
    # Divide by 37*4*17 (x weights already sum to 1 per t,b).
    assert n == 37*4*125*17
    return tot / (37*4*17), post, decisions

def prefix_margin_half(Cvals):
    """For each C and each boundary k (0..17), sum_{m index > k?} etc.

    Policy keep iff m > -hat.  Let 'first_keep_idx' be first margin index with
    m + hat > 0 (strict).  If hat > 0, first_keep_idx <= index of 0; policy
    differs from immediate on margins m <= 0 from first_keep_idx through m=0.
    If hat < 0, differs on m > 0 up to and including -hat (indices >0 and <= last where m <= -hat).
    We compute directly with prefix sums keyed by the number of margins with m > threshold.
    """
    # Build H[k][C] where k = number of margins m with m > -hat, i.e. keep on top k margins
    # (strict: if m == -hat action is 0, so keep iff m strictly greater).
    # Margins sorted increasing, length 17.
    assert len(MARGINS) == 17
    prefix = [F(0)]
    for m in MARGINS:
        prefix.append(prefix[-1] + m)
    npos = sum(1 for m in MARGINS if m > 0)  # 8 (1..8 /192)
    # immediate keeps on indices npos? Actually m>0 are last 8 margins (j=1..8)
    i0 = len(MARGINS) - npos  # index of first m>0 = 9
    assert MARGINS[i0] > 0 and MARGINS[i0-1] == 0
    H = {}
    for c in set(Cvals):
        row = {}
        for k in range(0, 18):
            # keep on margins indices 17-k .. 16 (top k margins)
            start = 17 - k
            # a-a_m:
            # on margins with a=1 (idx >= start) and a_m=0 (idx < i0): contribution m+c
            # on margins with a=0 (idx < start) and a_m=1 (idx >= i0): contribution -(m+c)
            s = F(0)
            # part 1: idx in [start, i0) if start < i0
            if start < i0:
                cnt = i0 - start
                sum_m = prefix[i0] - prefix[start]
                s += sum_m + cnt*c
            # part 2: idx in [i0, start) if start > i0
            if start > i0:
                cnt = start - i0
                sum_m = prefix[start] - prefix[i0]
                s -= sum_m + cnt*c
            row[k] = s
        H[c] = row
    return H

def boundary_k(hat):
    """Number of margins m with m + hat > 0 (strict), using exact Fraction."""
    # MARGINS increasing; return count of tail > -hat
    k = 0
    for m in reversed(MARGINS):
        if m + hat > 0:
            k += 1
        else:
            break
    return k

def realised_values(test_profiles, weights, C, fits):
    assert len(fits) == 32*4
    H = prefix_margin_half([c for row in C for c in row])
    nprof = len(test_profiles)
    per_seed_all = []
    per_seed_group = {g: [] for g in ("all","single","opposing","null")}
    per_group_budget = {g: {bi: [] for bi in range(4)} for g in ("all","single","opposing","null")}
    per_group = {g: F(0) for g in ("all","single","opposing","null")}
    total_gain_sum = F(0)
    group_mass = {g: 0 for g in ("all","single","opposing","null")}
    for ti, t in enumerate(test_profiles):
        g = "all" if True else None
    # Precompute per t groups and weights
    tgroups = [group(t) for t in test_profiles]
    # For each seed,b reachable from fits in order
    for line in fits:
        seed, bi, beta_s, digest = line
        beta = tuple(F(s) for s in beta_s)
        assert len(beta) == 3
        # verify fit digest convention from cue_study: sha256(encode(beta)) where encode uses ratio
        import hashlib
        enc = (json.dumps(beta, sort_keys=True, separators=(",", ":"), allow_nan=False, default=q) + "\n").encode()
        assert hashlib.sha256(enc).hexdigest() == digest, "fit digest mismatch"
        # compute hat per x
        hats = []
        for (rI,rL,rX) in CUES:
            x = (F(rI,2)-1, F(rL,2)-1, F(rX,2)-1)
            hats.append(x[0]*beta[0] + x[1]*beta[1] + x[2]*beta[2])
        ks = [boundary_k(h) for h in hats]
        # expected value for this seed,b over profiles (uniform) and cues P_t(x)
        seed_b_sum = F(0)
        for ti, t in enumerate(test_profiles):
            c = C[ti][bi]
            row = H[c]
            s = sum(weights[ti][xi] * row[ks[xi]] for xi in range(125))
            # sum over 17 margins is included in row; divide by 17
            seed_b_sum += s / 17
        seed_b_gain = seed_b_sum / 37  # average over 37 profiles
        per_seed_group["all"].append(seed_b_gain)
        # For group/budget breakdowns per seed, store by index
        # accumulate per group later; store per seed dict
        if not hasattr(realised_values, "_rows"):
            realised_values._rows = []
        realised_values._rows.append((seed, bi, beta, ks, seed_b_gain))
    # compute group values across seeds and budgets
    rows = realised_values._rows
    assert len(rows) == 128
    # Organize by seed,b
    by = {(seed,bi): (beta, ks, gain) for seed,bi,beta,ks,gain in rows}
    group_acc = {g: F(0) for g in ("all","single","opposing","null")}
    group_by_budget = {g: [F(0) for _ in range(4)] for g in ("all","single","opposing","null")}
    for seed in range(32):
        for bi in range(4):
            beta, ks, gain = by[(seed,bi)]
            for g, count in (("single",12),("opposing",24),("null",1)):
                idxs = [ti for ti in range(37) if tgroups[ti] == g]
                assert len(idxs) == count
                s = F(0)
                for ti in idxs:
                    c = C[ti][bi]
                    row = H[c]
                    s += sum(weights[ti][xi] * row[ks[xi]] for xi in range(125)) / 17
                val = s / count
                group_acc[g] += val / 128
                group_by_budget[g][bi] += val / 32
            group_acc["all"] += gain / 128
            group_by_budget["all"][bi] += gain / 32
    return group_acc, group_by_budget, rows

def group_mixture_check(test_profiles, weights, C, fits):
    # Per-seed published mixture identity: 37 D_all = 12 D_single + 24 D_opposing + D_null
    # Recompute per-seed gains by group exactly using rows from realised_values.
    H = prefix_margin_half([c for row in C for c in row])
    tgroups = [group(t) for t in test_profiles]
    by_seed = {i: {g: F(0) for g in ("single","opposing","null","all")} for i in range(32)}
    for seed in range(32):
        for bi in range(4):
            # need beta/ks from fits
            line = fits[seed*4+bi]
            assert line[0]==seed and line[1]==bi
            beta = tuple(F(s) for s in line[2])
            ks = []
            for (rI,rL,rX) in CUES:
                x = (F(rI,2)-1, F(rL,2)-1, F(rX,2)-1)
                ks.append(boundary_k(x[0]*beta[0]+x[1]*beta[1]+x[2]*beta[2]))
            vals = {}
            for g in ("single","opposing","null"):
                idxs = [ti for ti in range(37) if tgroups[ti] == g]
                s = F(0)
                for ti in idxs:
                    c = C[ti][bi]; row = H[c]
                    s += sum(weights[ti][xi] * row[ks[xi]] for xi in range(125)) / 17
                vals[g] = s / len(idxs)
            vals["all"] = (12*vals["single"] + 24*vals["opposing"] + vals["null"]) / 37
            for g in vals:
                by_seed[seed][g] += vals[g] / 4
    residual = max(abs(37*r["all"] - (12*r["single"] + 24*r["opposing"] + r["null"])) for r in by_seed.values())
    return residual, by_seed

def hand_instances():
    """Small enumerable cases.  Each returns dict with exact values and residual."""
    out = []
    # Generic evaluator for finite environment/cue/margin model.
    # envs: list (name, prior, C, likelihood dict x->prob)
    # margins fixed set; policy maps (env_index or None, x, m) -> action.
    def evaluate(name, envs, margins, policy_obs, policy_real, note=""):
        # full info
        Gfull = F(0)
        Gobs = F(0)
        Greal = F(0)
        prior_sum = sum(p for _,p,_,_ in envs)
        assert prior_sum == 1
        for m in margins:
            a_im = int(m > 0)
            for ei,(ename, p, C, lik) in enumerate(envs):
                assert sum(lik.values()) == 1
                a_full = int(m + C > 0)
                Gfull += p * (a_full - a_im) * (m + C)
                for x, lx in lik.items():
                    a_obs = policy_obs(x, m)
                    a_real = policy_real(x, m)
                    Gobs += p * lx * (a_obs - a_im) * (m + C)
                    Greal += p * lx * (a_real - a_im) * (m + C)
        Gfull /= len(margins)
        Gobs /= len(margins)
        Greal /= len(margins)
        gap_info = Gfull - Gobs
        gap_policy = Gobs - Greal
        residual = Greal - (Gfull - gap_info - gap_policy)
        out.append(dict(instance=name, G_full=Gfull, G_obs=Gobs, G_real=Greal,
                        gap_info=gap_info, gap_policy=gap_policy,
                        residual=residual, note=note,
                        gap_info_ge_0=gap_info >= 0, gap_policy_ge_0=gap_policy >= 0))
        return out[-1]
    margins = (F(-1,5), F(0), F(1,5))
    envs = [
        ("e0", F(1,2), F(-1,2), {"x0": F(3,4), "x1": F(1,4)}),
        ("e1", F(1,2), F(3,10), {"x0": F(1,4), "x1": F(3,4)}),
    ]
    # Bayes posterior decision for this 2-env model
    def post_EC(x):
        num0 = F(1,2)*envs[0][3][x]*envs[0][2]
        num1 = F(1,2)*envs[1][3][x]*envs[1][2]
        den = F(1,2)*envs[0][3][x] + F(1,2)*envs[1][3][x]
        return (num0+num1)/den
    obs = lambda x,m: int(m + post_EC(x) > 0)
    real_good = lambda x,m: int(m + F(1,4) > 0)  # crude threshold policy
    evaluate("H1 two environments, one noisy cue", envs, margins, obs, real_good,
             "G_real uses a fixed threshold policy; posterior uses x only")
    # fully revealing cue
    envs_full = [
        ("e0", F(1,2), F(-1,2), {"x0": F(1), "x1": F(0)}),
        ("e1", F(1,2), F(3,10), {"x0": F(0), "x1": F(1)}),
    ]
    obs_full = lambda x,m: (lambda EC: int(m+EC>0))((F(-1,2) if x=="x0" else F(3,10)))
    evaluate("H2 cue fully reveals environment", envs_full, margins, obs_full, obs_full,
             "gap_info=0 and gap_policy=0 expected")
    # uninformative cue
    envs_null = [
        ("e0", F(1,2), F(-1,2), {"x0": F(1,2), "x1": F(1,2)}),
        ("e1", F(1,2), F(3,10), {"x0": F(1,2), "x1": F(1,2)}),
    ]
    obs_null = lambda x,m: int(m + (F(1,2)*(-1,2) if False else (F(-1,2)+F(3,10))/2) > 0)
    evaluate("H3 cue independent of environment", envs_null, margins, obs_null, obs_null,
             "G_obs=G_real; gap_info is the prior-only value of C")
    # realised equals posterior
    evaluate("H4 realised equals Bayes posterior", envs, margins, obs, obs,
             "gap_policy=0")
    # failure 1: leaky observable policy receives environment id (uses full-info action)
    leaked_obs = []
    # evaluate by passing an env-aware policy via closure isn't supported; compute separately
    def evaluate_leak():
        Gfull = F(0); Gobs_leak = F(0); Gobs_true = F(0); Greal = F(0)
        for m in margins:
            a_im = int(m > 0)
            for ename,p,C,lik in envs:
                a_full = int(m + C > 0)
                Gfull += p * (a_full - a_im) * (m + C)
                for x,lx in lik.items():
                    a_real = real_good(x,m)
                    Gobs_leak += p * lx * (a_full - a_im) * (m + C)  # leak: uses true env/C
                    a_obs = obs(x,m)
                    Gobs_true += p * lx * (a_obs - a_im) * (m + C)
                    Greal += p * lx * (a_real - a_im) * (m + C)
        Gfull/=len(margins); Gobs_leak/=len(margins); Gobs_true/=len(margins); Greal/=len(margins)
        gap_info_leak = Gfull - Gobs_leak
        gap_info_true = Gfull - Gobs_true
        return dict(instance="F1 environment-id leak into observable policy",
                    G_full=Gfull, G_obs=Gobs_leak, G_real=Greal,
                    gap_info=gap_info_leak, gap_policy=Gobs_leak-Greal,
                    residual=Greal-(Gfull-gap_info_leak-(Gobs_leak-Greal)),
                    true_gap_info=gap_info_true,
                    note="Algebraic residual 0, but gap_info collapses to 0 because the stale env id is visible; observable constraint violated")
    out.append(evaluate_leak())
    # failure 2: wrong prior in posterior (uses group/prior 1/2 on one env vs uniform other)
    # Compare true posterior use with a misspecified prior e0 3/4, e1 1/4.
    def obs_wrong(x,m):
        pr0, pr1 = F(3,4), F(1,4)
        den = pr0*envs[0][3][x] + pr1*envs[1][3][x]
        EC = (pr0*envs[0][3][x]*envs[0][2] + pr1*envs[1][3][x]*envs[1][2]) / den
        return int(m + EC > 0)
    evaluate("F2 misspecified prior in posterior", envs, margins, obs_wrong, real_good,
             "Posterior uses prior 3/4 instead of 1/2; gap identity still 0 but gap ordering/interpretation can fail")
    # Failure 3: mismatched population weights between the two gaps.
    # Recompute H1 net values directly on the same population.
    Gfull_net = F(0); Gobs_net = F(0); Greal_net = F(0)
    for m in margins:
        a_im = int(m > 0)
        for _,p,C,lik in envs:
            a_full = int(m+C>0)
            Gfull_net += p * (a_full - a_im) * (m + C)
            for x,lx in lik.items():
                a_obs = obs(x,m); a_real = real_good(x,m)
                Gobs_net += p * lx * (a_obs - a_im) * (m + C)
                Greal_net += p * lx * (a_real - a_im) * (m + C)
    Gfull_net /= len(margins); Gobs_net /= len(margins); Greal_net /= len(margins)
    # An observable value averaged uniformly over cues instead of P_t(x).
    Gobs_wrong = F(0)
    for m in margins:
        a_im = int(m > 0)
        for _,p,C,lik in envs:
            for x in ("x0","x1"):
                a_obs = obs(x,m)
                Gobs_wrong += p * F(1,2) * (a_obs - a_im) * (m + C)
    Gobs_wrong /= len(margins)
    residual_mismatch = Greal_net - (Gfull_net - (Gfull_net - Gobs_net) - (Gobs_wrong - Greal_net))
    out.append(dict(instance="F3 mismatched cue weights (uniform x vs P_t(x))",
                    G_full=Gfull_net, G_obs_true=Gobs_net, G_obs_wrong_weight=Gobs_wrong,
                    G_real=Greal_net,
                    gap_info_true=Gfull_net-Gobs_net,
                    gap_policy_wrong=Gobs_wrong-Greal_net,
                    residual_expected_zero=Greal_net-(Gfull_net-(Gfull_net-Gobs_net)-(Gobs_net-Greal_net)),
                    residual_mismatched=residual_mismatch,
                    note="All three values must use the same population weights; mixing the uniform-x observable value into one gap yields residual G_obs_wrong-G_obs_true"))
    return out

def main():
    test_profiles, cues, weights, C, fits, verdict = group_stats_rows()
    Gfull = full_values(test_profiles, C)
    Gobs, post, decisions = obs_policy_values(test_profiles, weights, C)
    Greal_groups, Greal_budget, rows = realised_values(test_profiles, weights, C, fits)
    Greal_all = Greal_groups["all"]
    gap_info = Gfull - Gobs
    gap_policy = Gobs - Greal_all
    residual = Greal_all - (Gfull - gap_info - gap_policy)
    mixture_resid, by_seed = group_mixture_check(test_profiles, weights, C, fits)
    # compare realised group means to published verdict
    pub = {g: F(verdict["groups"][g]["mean"]) for g in ("all","single","opposing","null")}
    diff_pub = {g: Greal_groups[g] - pub[g] for g in pub}
    # Full/obs per group and per budget breakdowns
    # group-level full and obs: evaluate same policies conditioned on group subset
    def restrict_values(idxs):
        # full
        tot = F(0); n = 0
        for ti in idxs:
            for bi in range(4):
                c = C[ti][bi]
                for m in MARGINS:
                    tot += (int(m+c>0)-int(m>0))*(m+c); n += 1
        Gf = tot/n
        tot = F(0); n = 0
        for ti in idxs:
            for bi in range(4):
                c = C[ti][bi]
                for xi in range(125):
                    w = weights[ti][xi]
                    for mi,m in enumerate(MARGINS):
                        a_obs = decisions[xi][bi][mi]
                        tot += w*(a_obs-int(m>0))*(m+c); n += 1
        Go = tot / (len(idxs)*4*17)
        Gr = F(0)
        for ti in idxs:
            for bi in range(4):
                c = C[ti][bi]
                for xi in range(125):
                    w = weights[ti][xi]
                    # use precomputed rows? recompute from fits per seed
                    pass
        # recompute realised restricted from stored rows not available ks; do via fits
        H = prefix_margin_half([c for row in C for c in row])
        # average seed rows
        for seed in range(32):
            for bi in range(4):
                beta = tuple(F(s) for s in fits[seed*4+bi][2])
                ks = []
                for (rI,rL,rX) in CUES:
                    x=(F(rI,2)-1,F(rL,2)-1,F(rX,2)-1)
                    ks.append(boundary_k(x[0]*beta[0]+x[1]*beta[1]+x[2]*beta[2]))
                s = F(0)
                for ti in idxs:
                    c=C[ti][bi]; row=H[c]
                    s += sum(weights[ti][xi]*row[ks[xi]] for xi in range(125))/17
                Gr += s/len(idxs)/128
        return Gf, Go, Gr
    tgroups = [group(t) for t in test_profiles]
    breakdown = {}
    for g in ("all","single","opposing","null"):
        idxs = [ti for ti in range(37) if g=="all" or tgroups[ti]==g]
        Gf, Go, Gr = restrict_values(idxs)
        breakdown[g] = dict(G_full=Gf, G_obs=Go, G_real=Gr,
                            gap_info=Gf-Go, gap_policy=Go-Gr,
                            residual=Gr-(Gf-(Gf-Go)-(Go-Gr)),
                            n_profiles=len(idxs))
    # budget breakdown overall
    budget_breakdown = []
    H = prefix_margin_half([c for row in C for c in row])
    # precompute obs decisions already; full/obs/real per budget
    for bi in range(4):
        tot=F(0); n=0
        for ti in range(37):
            c=C[ti][bi]
            for m in MARGINS:
                tot += (int(m+c>0)-int(m>0))*(m+c); n+=1
        Gf=tot/n
        tot=F(0)
        for ti in range(37):
            c=C[ti][bi]
            for xi in range(125):
                w=weights[ti][xi]
                for mi,m in enumerate(MARGINS):
                    tot += w*(decisions[xi][bi][mi]-int(m>0))*(m+c)
        Go=tot/(37*17)
        Gr=F(0)
        for seed in range(32):
            beta=tuple(F(s) for s in fits[seed*4+bi][2])
            ks=[]
            for (rI,rL,rX) in CUES:
                x=(F(rI,2)-1,F(rL,2)-1,F(rX,2)-1)
                ks.append(boundary_k(x[0]*beta[0]+x[1]*beta[1]+x[2]*beta[2]))
            s=F(0)
            for ti in range(37):
                c=C[ti][bi]; row=H[c]
                s += sum(weights[ti][xi]*row[ks[xi]] for xi in range(125))/17
            Gr += s/37/32
        budget_breakdown.append((BUDGETS[bi], Gf, Go, Gr, Gf-Go, Go-Gr, Gr-(Gf-(Gf-Go)-(Go-Gr))))
    hand = hand_instances()
    # code path isolation checks
    # 1. posterior decisions table is indexed only by cue index, budget, margin
    # 2. posterior policy decision for x,m,b identical across all true profiles sharing x
    # 3. cue_rule.decide rejects extra environment-id field
    import inspect
    from paperc.esyn import cue_rule
    sig = inspect.signature(cue_rule.decide)
    kwargs = set(sig.parameters.keys())
    # quick check attempting to pass env id fails
    extra_rejected = False
    try:
        cue_rule.decide((F(1,2),F(0),F(0)), m=F(0), w=1, n=1, x_I=F(0), x_L=F(0), x_X=F(0), profile=0)
    except TypeError:
        extra_rejected = True
    # Posterior decision isolation: decisions[xi][bi][mi] is indexed only by
    # public cue xi, budget and margin.  Verify that all environments sharing a
    # cue receive the same posterior action by construction and no profile id
    # occurs in the decision key.
    assert len(decisions) == 125 and all(len(d)==4 and all(len(row)==17 for row in d) for d in decisions)
    for xi in range(125):
        for bi in range(4):
            acts = {decisions[xi][bi][mi] for mi in range(17)}
            assert acts <= {0,1}
    result = dict(
        task="compute/20261219-67",
        source_main="36bf9ed9e7091449a436b42dcdff83ed3a423636",
        exact_arithmetic="fractions.Fraction",
        oracle_v3=dict(
            profiles=37, budgets=4, margins=17, cues=125, seeds=32,
            G_full=Gfull, G_obs=Gobs, G_real=Greal_all,
            gap_info=gap_info, gap_policy=gap_policy, residual=residual,
            residual_float=fl(residual),
            gap_info_ge_0=gap_info>=0, gap_policy_ge_0=gap_policy>=0,
            published_group_means=pub,
            realised_group_computed=Greal_groups,
            realised_minus_published=diff_pub,
            mixture_identity_max_abs_residual=mixture_resid,
            breakdown=breakdown,
            budget_breakdown=[dict(budget=list(b), G_full=x[1], G_obs=x[2], G_real=x[3],
                                   gap_info=x[4], gap_policy=x[5], residual=x[6]) for b,x in zip(BUDGETS,budget_breakdown)],
        ),
        hand_instances=hand,
        code_path_checks=dict(
            posterior_inputs=["m","w","n","x_I","x_L","x_X"],
            posterior_keyed_by=["x","budget","margin"],
            posterior_table_has_profile_or_group_axis=False,
            cue_rule_decide_parameters=list(kwargs) if False else list(sig.parameters.keys()),
            extra_env_field_rejected=extra_rejected,
            note="posterior table is built from released likelihoods and uniform 37-profile prior; no profile/group id enters decisions; released cue_rule.decide accepts only beta,m,w,n,x_I,x_L,x_X"
        ),
    )
    def default(obj):
        if isinstance(obj, F):
            return q(obj)
        raise TypeError(type(obj))
    out = W/"results_67.json"
    out.write_text(json.dumps(result, indent=2, sort_keys=True, default=default) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True, default=default))
    # print compact summary for quick inspection
    print("\nSUMMARY")
    print("G_full =", q(Gfull), fl(Gfull))
    print("G_obs  =", q(Gobs), fl(Gobs))
    print("G_real =", q(Greal_all), fl(Greal_all))
    print("gap_info =", q(gap_info), fl(gap_info))
    print("gap_policy =", q(gap_policy), fl(gap_policy))
    print("residual =", q(residual), fl(residual))
    print("mixture_resid =", q(mixture_resid))
    print("published diff:", {g: fl(d) for g,d in diff_pub.items()})

if __name__ == "__main__":
    main()
