"""Paper C · independent reproduction of the oracle_v3 Q2 decomposition and reliability grid.

Implements frozen SPEC v2 (reports/20261219-c-repro-stage/SPEC.md, sha256
6dc80eef6ce2c537eb604a9592037b0667c590b2695f585fa8bb686022b9d04f) using only
the released oracle_v3 input files bound in the SPEC.  Standalone stdlib code:
it does not import or read Compute's -67/-69 scripts, results or tables.

All rational values are exact Fraction internally and serialised as "p/q".
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

SPEC_SHA256 = "6dc80eef6ce2c537eb604a9592037b0667c590b2695f585fa8bb686022b9d04f"
SCHEMA = "paperc_repro_v1"

INPUT_HASHES = {
    "paperC/docs/reports/oracle_v3/lock/fits.jsonl": "c126d6ee8c35cc9d8955e566de8923fb3547d440bbc701262218614f327d2732",
    "paperC/docs/reports/oracle_v3/lock/lock.json": "1536b030000faa0df4363aa9d7765cbb001b7d92d285bb65870d6f13f662d8c2",
    "paperC/docs/reports/oracle_v3/lock/predictions.jsonl": "24b73344d68c97b08d9dd9f7bd76b91382318943b4b59f98552f35c474468169",
    "paperC/docs/reports/oracle_v3/score/test.json": "723a4730f994b286e9f0926528fe85896ed322ca361564d801ef899767126db3",
    "paperC/docs/reports/oracle_v3/score/verdict.json": "dc88691050d8c18c0e0c7b8abb1dd00e8ebad3674bf0d027506d8f7988608581",
    "paperC/src/paperc/esyn/cue_rule.py": "ab219669c9c54a5672ac3e539b21fef40bbbef065545b1cad2efa2a41b3111de",
    "paperC/src/paperc/esyn/cue_summary.py": "0a44d4d52411febab2e69945a79e43b38c04b66d64356059c336dd094dccbbac",
    "paperC/src/paperc/esyn/cue_worlds.py": "114160be8bbca58c46facb2ae071003ccb34b02ffbe97afb38bd179accc14e05",
    "paperC/src/paperc/esyn/oracle_exact.py": "257844c03744706b2f339f23cff807a1f09165f10043b0d8dcd01df641fb23da",
    "paperC/src/paperc/esyn/oracle_prices.py": "eab2dd6ec5348724720985fafda776f80c10961fc467016df70d78ba16ae1d23",
    "docs/r1/proposals/paperc_icml_outline_20261213/ORACLE.md": "75438c8b28f9088a0717b77ca9cad190a9f99498d960d6027c966b84a4ffd7f6",
    "docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md": "9a2441feab8bf0f0ea7fc1a875e05f247389961a71d50e7ff102f62046fec6a3",
    "paperC/docs/oracle_v3_manifest.json": "763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b",
}

BUDGETS = ((1, 1), (2, 2), (2, 3), (2, 4))
OFFERS = (F(-1, 16), F(1, 16), F(3, 16))
MARGIN_JS = tuple(range(-8, 9))
MARGINS = tuple(F(j, 192) for j in MARGIN_JS)
LEVELS = (
    ("none", F(0)),
    ("weak", F(3, 8)),
    ("current", F(3, 4)),
    ("strong", F(1)),
    ("disclosure", None),
)
GROUPS = ("single", "opposing", "null")
CATEGORIES = (
    "agreement",
    "switch_to_keep",
    "switch_to_discard",
    "beneficial",
    "harmful",
    "neutral_switch",
    "beneficial_to_keep",
    "beneficial_to_discard",
    "harmful_to_keep",
    "harmful_to_discard",
    "neutral_to_keep",
    "neutral_to_discard",
    "missed",
    "immediate_tie",
    "terminal_tie",
    "reversal",
    "c_zero_cells",
    "c_zero_switch",
)
NCAT = len(CATEGORIES)
GROUP_INDEX = {"single": 0, "opposing": 1, "null": 2}


def fs(x) -> str:
    if isinstance(x, str):
        return x
    f = x if isinstance(x, F) else F(x)
    return f"{f.numerator}/{f.denominator}"


def group_of(profile) -> str:
    k = sum(bool(x) for x in profile)
    if k == 0:
        return "null"
    if k == 1:
        return "single"
    if k == 2:
        return "opposing"
    raise ValueError(f"unexpected profile group count {k}")


@lru_cache(maxsize=None)
def value(w: int, n: int) -> F:
    if not w or not n:
        return F(0)
    return sum(max(value(w, n - 1), max(F(0), v) + value(w - 1, n - 1)) for v in OFFERS) / 3


@lru_cache(maxsize=None)
def price(w: int, n: int) -> F:
    if not w or not n:
        raise ValueError("no decision at exhausted state")
    return value(w, n - 1) - value(w - 1, n - 1)


def priced_effect(channel: str, s: F, w: int, n: int) -> F:
    if channel not in ("I", "L", "X"):
        raise ValueError(channel)
    g = F(1, 4)
    base = g - price(w, n) if channel == "L" else g * s - price(w, n)
    return (s if channel == "L" else F(1)) * max(F(0), base) / 2


def continuation_value(profile, budget) -> F:
    w, n = budget
    total = F(0)
    for ch, x in zip("ILX", profile):
        if x:
            total += (1 if x > 0 else -1) * priced_effect(ch, abs(x), w, n)
    return total / 3


def cue_distribution(profile, rho: F, cues) -> list[F]:
    out = []
    for r in cues:
        prob = F(1)
        for k in range(3):
            p = (1 + rho * profile[k]) / 2
            rk = int(r[k])
            prob *= F(math.comb(4, rk)) * (p ** rk) * ((1 - p) ** (4 - rk))
        out.append(prob)
    return out


# --- Student t quantile / formatting (stdlib) ---
def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 200, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < EPS:
            break
    return h


def _betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                  + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1 - x) / b


def _t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * _betai(df / 2, 0.5, x)
    return 1 - p if t >= 0 else p


def t_quantile_975(df: int) -> float:
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if _t_cdf(mid, df) < 0.975:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


@lru_cache(maxsize=None)
def t_quantile_975_df31_str() -> str:
    """15-significant-digit t_{0.975,31} computed in 90-digit Decimal arithmetic."""
    with localcontext() as ctx:
        ctx.prec = 90
        PI = Decimal("3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679")
        def betacf(a, b, x):
            MAXIT, EPS, FPMIN = 1000, Decimal("1e-80"), Decimal("1e-85")
            qab, qap, qam = a + b, a + 1, a - 1
            c, d = Decimal(1), Decimal(1) - qab * x / qap
            if abs(d) < FPMIN:
                d = FPMIN
            d = Decimal(1) / d
            h = d
            for m in range(1, MAXIT + 1):
                m2 = Decimal(2 * m)
                aa = Decimal(m) * (b - m) * x / ((qam + m2) * (a + m2))
                d = Decimal(1) + aa * d
                if abs(d) < FPMIN:
                    d = FPMIN
                c = Decimal(1) + aa / c
                if abs(c) < FPMIN:
                    c = FPMIN
                d = Decimal(1) / d
                h *= d * c
                aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
                d = Decimal(1) + aa * d
                if abs(d) < FPMIN:
                    d = FPMIN
                c = Decimal(1) + aa / c
                if abs(c) < FPMIN:
                    c = FPMIN
                d = Decimal(1) / d
                de = d * c
                h *= de
                if abs(de - Decimal(1)) < EPS:
                    break
            return h
        # df=31: P(|T|>t) = I_{t^2/(31+t^2)}(1/2, 31/2);
        # B(1/2,31/2) = 30! * pi / (4^15 * (15!)^2).
        B = Decimal(math.factorial(30)) * PI / (Decimal(4 ** 15) * (Decimal(math.factorial(15)) ** 2))
        a, b = Decimal("0.5"), Decimal("15.5")
        def cdf_abs(t):
            # I_{t^2/(31+t^2)}(1/2, 31/2) = P(|T| <= t)
            y = t * t / (Decimal(31) + t * t)
            return (y ** a) * ((Decimal(1) - y) ** b) / B * betacf(a, b, y) / a
        lo, hi = Decimal("2.0"), Decimal("2.1")
        for _ in range(300):
            mid = (lo + hi) / 2
            if cdf_abs(mid) < Decimal("0.95"):
                lo = mid
            else:
                hi = mid
        t = (lo + hi) / 2
        return format(t, ".15g")


def t_quantile_15sig(df: int) -> str:
    if df == 31:
        return t_quantile_975_df31_str()
    return format(t_quantile_975(df), ".15g")


def _fmt_sig(value: Decimal, sig: int) -> str:
    if value == 0:
        return "0"
    with localcontext() as ctx:
        ctx.prec = sig + 12
        exp = value.adjusted() - sig + 1
        q = Decimal(1).scaleb(exp)
        r = value.quantize(q, rounding=ROUND_HALF_EVEN)
    s = format(r, "f")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def derived_interval(per_seed: list[F], t_str: str | None = None) -> dict:
    n = len(per_seed)
    mean = sum(per_seed) / n
    var = sum((x - mean) ** 2 for x in per_seed) / (n - 1)
    if t_str is None:
        t_str = t_quantile_15sig(n - 1)
    with localcontext() as ctx:
        ctx.prec = 60
        m = Decimal(mean.numerator) / Decimal(mean.denominator)
        v = Decimal(var.numerator) / Decimal(var.denominator)
        sd = v.sqrt()
        t = Decimal(t_str)
        half = t * sd / Decimal(n).sqrt()
        lo, hi = m - half, m + half
    return {
        "mean": fs(mean), "sd_squared": fs(var), "n": n,
        "t_quantile_15sig": t_str,
        "lower_12sig": _fmt_sig(lo, 12), "upper_12sig": _fmt_sig(hi, 12),
        "mean_12sig": _fmt_sig(m, 12),
    }


def h3_toy_check() -> dict:
    worlds = [F(7, 12), F(-2, 12), F(-2, 12), F(-2, 12), F(-1, 12)]
    world_max = sum(max(q, F(0)) for q in worlds) / len(worlds)
    pooled_mean = sum(worlds) / len(worlds)
    pooled_max = max(pooled_mean, F(0))
    assert world_max == F(7, 60) and pooled_max == F(0)
    # SPEC v2 section 4/7: report the two H3 check values only.
    return {
        "average_world_wise_maxima": fs(world_max),
        "maximum_after_pooling": fs(pooled_max),
    }


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_released_inputs(root: Path) -> dict:
    root = Path(root)
    verified = {}
    for rel, expected in INPUT_HASHES.items():
        p = root / rel
        if not p.is_file():
            raise FileNotFoundError(rel)
        got = sha256_file(p)
        if got != expected:
            raise ValueError(f"input hash mismatch {rel}: {got} != {expected}")
        verified[rel] = got
    test = json.loads((root / "paperC/docs/reports/oracle_v3/score/test.json").read_text())
    cues = [tuple(int(x) for x in c) for c in test["cues"]]
    profiles = [tuple(F(x) for x in p) for p in test["profiles"]]
    test_weights = [[F(x) for x in row] for row in test["weights"]]
    lock = json.loads((root / "paperC/docs/reports/oracle_v3/lock/lock.json").read_text())
    fits = []
    fits_map = {}
    for line in (root / "paperC/docs/reports/oracle_v3/lock/fits.jsonl").read_text().splitlines():
        seed, budget_idx, beta, digest = json.loads(line)
        if type(seed) is not int or type(budget_idx) is not int:
            raise ValueError("fit seed/budget must be int")
        beta_list = [fs(F(s)) for s in beta]
        calc = hashlib.sha256((json.dumps(beta_list, separators=(",", ":")) + "\n").encode()).hexdigest()
        if calc != digest:
            raise ValueError(f"fit digest mismatch seed={seed} budget={budget_idx}")
        fits.append({"seed": seed, "budget": budget_idx, "beta": beta_list, "digest": digest})
        fits_map[(seed, budget_idx)] = [F(s) for s in beta]
    pred_count = 0
    pred_seen = set()
    with open(root / "paperC/docs/reports/oracle_v3/lock/predictions.jsonl") as fh:
        for line in fh:
            seed, b, rc, j, hat, act = json.loads(line)
            x = [F(v, 2) - 1 for v in rc]
            beta = fits_map[(seed, b)]
            eff = sum(bb * xx for bb, xx in zip(beta, x))
            if fs(eff) != hat or act != int(F(j, 192) + eff > 0):
                raise ValueError(f"prediction mismatch line {pred_count}: {line.strip()}")
            pred_seen.add((seed, b, tuple(rc), j))
            pred_count += 1
    if pred_count != 272000 or len(pred_seen) != 272000:
        raise ValueError(f"predictions count/coverage failed: {pred_count} {len(pred_seen)}")
    if lock.get("count") != pred_count or lock.get("sha256") != verified["paperC/docs/reports/oracle_v3/lock/predictions.jsonl"]:
        raise ValueError("lock.json does not bind predictions")
    if len(cues) != 125 or len(profiles) != 37:
        raise ValueError("unexpected cues/profiles count")
    if any(len(c) != 3 or any(not (0 <= v <= 4) for v in c) for c in cues):
        raise ValueError("bad cue triple")
    for i, prof in enumerate(profiles):
        if len(prof) != 3 or sum(bool(v) for v in prof) not in (0, 1, 2):
            raise ValueError("bad profile")
        if cue_distribution(prof, F(3, 4), cues) != test_weights[i]:
            raise ValueError(f"released cue weights mismatch profile {i}")
        if sum(test_weights[i]) != 1:
            raise ValueError("profile cue mass != 1")
    groups = Counter(group_of(p) for p in profiles)
    if dict(groups) != {"single": 12, "opposing": 24, "null": 1}:
        raise ValueError(f"unexpected group counts: {groups}")
    if len(fits_map) != 128:
        raise ValueError("fits count != 128")
    if set(s for s, _ in fits_map) != set(range(32)) or set(b for _, b in fits_map) != set(range(4)):
        raise ValueError("fits seed/budget grid incomplete")
    cells = len(profiles) * 4 * len(cues) * 17
    if cells != 314500:
        raise ValueError(f"cells {cells} != 314500")
    return {
        "root": str(root),
        "verified_hashes": verified,
        "test": test,
        "cues": cues,
        "profiles": profiles,
        "test_weights": test_weights,
        "fits": fits,
        "fits_map": fits_map,
        "lock": lock,
        "checks": {
            "hashes_verified": len(verified),
            "hash_mismatches": 0,
            "cues": len(cues),
            "profiles": len(profiles),
            "budgets": 4,
            "margins": 17,
            "cells_per_level": cells,
            "group_profile_counts": dict(groups),
            "cue_mass_per_profile": "1/1",
            "fits": 128,
            "fit_digests_verified": 128,
            "predictions_verified": pred_count,
            "lock_count": lock["count"],
            "predictions_sha256": verified["paperC/docs/reports/oracle_v3/lock/predictions.jsonl"],
            "current_law_weights_match_test_json": True,
        },
    }


def _action_stats_for_t(qi: int, m_int: int, a: int, c_zero: bool):
    b_i = 1 if m_int > 0 else 0
    q_positive = 1 if qi > 0 else 0
    z = (a - b_i) * qi
    g = z
    b = max(z, 0)
    h = max(-z, 0)
    missed_val = (q_positive - b_i) * qi if a == b_i else 0
    m = max(missed_val, 0)
    switch = a != b_i
    flags = (
        not switch,
        a == 1 and b_i == 0,
        a == 0 and b_i == 1,
        switch and z > 0,
        switch and z < 0,
        switch and z == 0,
        a == 1 and b_i == 0 and z > 0,
        a == 0 and b_i == 1 and z > 0,
        a == 1 and b_i == 0 and z < 0,
        a == 0 and b_i == 1 and z < 0,
        a == 1 and b_i == 0 and z == 0,
        a == 0 and b_i == 1 and z == 0,
        m > 0,
        m_int == 0,
        qi == 0,
        m_int * qi < 0,
        c_zero,
        c_zero and switch,
    )
    true_idx = tuple(i for i, v in enumerate(flags) if v)
    return g, b, h, m, true_idx


def evaluate_core(profiles, cues, margins, margin_js, budgets, c_values, betas,
                  seeds=None, verbose=False, label_prefix=""):
    """Generic exact evaluation for a roster of profiles and frozen fits.

    profiles: list of 3-tuples of Fraction
    cues: list of 3-tuples counts 0..4
    margins / margin_js: matching lists (Fraction, int)
    budgets: list of (w,n) (only used for shape/metadata here)
    c_values[t][b]: Fraction continuation value C_t
    betas[(seed,b)] = tuple 3 Fractions
    """
    nprof = len(profiles)
    ncues = len(cues)
    nm = len(margins)
    nb = len(budgets)
    if seeds is None:
        seeds = sorted(set(s for s, _ in betas))
    nseeds = len(seeds)
    seed_index = {s: i for i, s in enumerate(seeds)}
    group_ids = [GROUP_INDEX[group_of(p)] for p in profiles]
    profile_members = [[t for t in range(nprof) if group_ids[t] == g] for g in range(3)]
    group_counts = [len(x) for x in profile_members]
    group_masses = {GROUPS[g]: F(group_counts[g], nprof) for g in range(3)}
    group_masses["all"] = F(1)
    c_zero = [[c_values[t][b] == 0 for b in range(nb)] for t in range(nprof)]
    qd = 1
    for m in margins:
        qd = math.lcm(qd, m.denominator)
    for t in range(nprof):
        for b in range(nb):
            qd = math.lcm(qd, c_values[t][b].denominator)
    qint = [[[0] * nm for _ in range(nb)] for _ in range(nprof)]
    m_scaled = [F(m) * qd for m in margins]
    for m in m_scaled:
        assert m.denominator == 1
    mints = [int(m) for m in m_scaled]
    cint = [[int(c_values[t][b] * qd) for b in range(nb)] for t in range(nprof)]
    for t in range(nprof):
        for b in range(nb):
            assert F(c_values[t][b] * qd).denominator == 1
            for ji in range(nm):
                qint[t][b][ji] = mints[ji] + cint[t][b]
    cell_count = nm * nb * ncues
    fit_masks = [0] * cell_count
    for s in seeds:
        bit = 1 << seed_index[s]
        for b in range(nb):
            beta = betas[(s, b)]
            for xi, cue in enumerate(cues):
                xs = [F(v, 2) - 1 for v in cue]
                eff = sum(bb * xx for bb, xx in zip(beta, xs))
                for ji, m in enumerate(margins):
                    if m + eff > 0:
                        cell = (ji * nb + b) * ncues + xi
                        fit_masks[cell] |= bit
    tstr = t_quantile_15sig(nseeds - 1)
    levels_out = {}
    for level_name, rho in LEVELS:
        if verbose:
            print(f"[paperc_repro] {label_prefix}level {level_name}", file=sys.stderr, flush=True)
        weight_rho = F(1) if level_name == "disclosure" else rho
        probs = [cue_distribution(profiles[t], weight_rho, cues) for t in range(nprof)]
        wd = 1
        for t in range(nprof):
            for p in probs[t]:
                wd = math.lcm(wd, p.denominator)
        pwm = [[int(p * wd) for p in probs[t]] for t in range(nprof)]
        for t in range(nprof):
            assert sum(pwm[t]) == wd
        mass_den = nprof * nb * nm * wd
        # full rule: decisions depend only on t,b,m (x marginal sums to 1)
        full_stats = [[0] * (4 + 2 * NCAT) for _ in range(3)]
        full_count_total = [0] * 3
        full_mass_total = [0] * 3
        for t in range(nprof):
            g = group_ids[t]
            row = full_stats[g]
            for b in range(nb):
                for ji, j in enumerate(margin_js):
                    qi = qint[t][b][ji]
                    a_full = 1 if qi > 0 else 0
                    gi, bi, hi, mi, true_idx = _action_stats_for_t(qi, j, a_full, c_zero[t][b])
                    row[0] += wd * gi
                    row[1] += wd * bi
                    row[2] += wd * hi
                    row[3] += wd * mi
                    full_count_total[g] += ncues
                    full_mass_total[g] += wd
                    for ci in true_idx:
                        row[4 + ci] += ncues
                        row[4 + NCAT + ci] += wd
        # action-constant precomputation
        pre_mass_tot = [None] * cell_count
        pre_stats = [None] * cell_count
        count_tpl = [[[[0] * NCAT for _ in range(2)] for _ in range(3)] for _ in range(nm * nb)]
        per_bj = {}
        for ji, j in enumerate(margin_js):
            for b in range(nb):
                rows = [[None, None] for _ in range(nprof)]
                for t in range(nprof):
                    qi = qint[t][b][ji]
                    c0 = c_zero[t][b]
                    for a in (0, 1):
                        rows[t][a] = _action_stats_for_t(qi, j, a, c0)
                per_bj[(ji, b)] = rows
                for a in (0, 1):
                    for g in range(3):
                        arr = count_tpl[ji * nb + b][g][a]
                        for t in profile_members[g]:
                            for ci in rows[t][a][4]:
                                arr[ci] += 1
        for ji in range(nm):
            for b in range(nb):
                rows = per_bj[(ji, b)]
                for xi in range(ncues):
                    cell = (ji * nb + b) * ncues + xi
                    stats_g = [[[0] * (4 + NCAT) for _ in range(2)] for _ in range(3)]
                    mass_tot = [0, 0, 0]
                    for t in range(nprof):
                        g = group_ids[t]
                        wi = pwm[t][xi]
                        mass_tot[g] += wi
                        for a in (0, 1):
                            gi, bi, hi, mi, true_idx = rows[t][a]
                            st = stats_g[g][a]
                            st[0] += wi * gi
                            st[1] += wi * bi
                            st[2] += wi * hi
                            st[3] += wi * mi
                            for ci in true_idx:
                                st[4 + ci] += wi
                    pre_mass_tot[cell] = mass_tot
                    pre_stats[cell] = stats_g
        def aggregate_action_constant(action_fn):
            stats = [[0] * (4 + NCAT) for _ in range(3)]
            counts = [[0] * NCAT for _ in range(3)]
            mass_tot = [0] * 3
            for ji in range(nm):
                for b in range(nb):
                    ctpl = count_tpl[ji * nb + b]
                    for xi in range(ncues):
                        cell = (ji * nb + b) * ncues + xi
                        a = action_fn(ji, b, xi)
                        sg = pre_stats[cell]
                        mt = pre_mass_tot[cell]
                        for g in range(3):
                            st = stats[g]
                            src = sg[g][a]
                            for idx in range(4 + NCAT):
                                st[idx] += src[idx]
                            csrc = ctpl[g][a]
                            cd = counts[g]
                            for ci in range(NCAT):
                                cd[ci] += csrc[ci]
                            mass_tot[g] += mt[g]
            return stats, counts, mass_tot
        def aggregate_fitted_mean():
            stats_sum = [[0] * (4 + NCAT) for _ in range(3)]
            counts_sum = [[0] * NCAT for _ in range(3)]
            mass_sum = [0] * 3
            per_seed_G = [[0] * 3 for _ in range(nseeds)]
            per_seed_B = [[0] * 3 for _ in range(nseeds)]
            per_seed_H = [[0] * 3 for _ in range(nseeds)]
            per_seed_M = [[0] * 3 for _ in range(nseeds)]
            per_seed_counts = [[[0] * NCAT for _ in range(3)] for _ in range(nseeds)]
            for ji in range(nm):
                for b in range(nb):
                    ctpl = count_tpl[ji * nb + b]
                    for xi in range(ncues):
                        cell = (ji * nb + b) * ncues + xi
                        mask = fit_masks[cell]
                        n1 = mask.bit_count()
                        n0 = nseeds - n1
                        sg = pre_stats[cell]
                        mt = pre_mass_tot[cell]
                        for g in range(3):
                            s1 = sg[g][1]
                            s0 = sg[g][0]
                            dst = stats_sum[g]
                            for idx in range(4 + NCAT):
                                dst[idx] += n1 * s1[idx] + n0 * s0[idx]
                            c1 = ctpl[g][1]
                            c0 = ctpl[g][0]
                            cd = counts_sum[g]
                            for ci in range(NCAT):
                                cd[ci] += n1 * c1[ci] + n0 * c0[ci]
                            mass_sum[g] += nseeds * mt[g]
                            for s in range(nseeds):
                                a = 1 if (mask >> s) & 1 else 0
                                src = sg[g][a]
                                per_seed_G[s][g] += src[0]
                                per_seed_B[s][g] += src[1]
                                per_seed_H[s][g] += src[2]
                                per_seed_M[s][g] += src[3]
                                csrc = ctpl[g][a]
                                cdst = per_seed_counts[s][g]
                                for ci in range(NCAT):
                                    cdst[ci] += csrc[ci]
            return (stats_sum, counts_sum, mass_sum, per_seed_G, per_seed_B,
                    per_seed_H, per_seed_M, per_seed_counts)
        def full_group_dict(g):
            row = full_stats[g]
            return {
                "G": fs(F(row[0], mass_den * qd)),
                "B": fs(F(row[1], mass_den * qd)),
                "H": fs(F(row[2], mass_den * qd)),
                "M": fs(F(row[3], mass_den * qd)),
                "counts": {cname: row[4 + ci] for ci, cname in enumerate(CATEGORIES)},
                "mass": {cname: fs(F(row[4 + NCAT + ci], mass_den)) for ci, cname in enumerate(CATEGORIES)},
                "count_total": full_count_total[g],
                "mass_total": fs(F(full_mass_total[g], mass_den)),
            }
        def action_rule_group_dict(stats_row, counts_row, mass_total_int, count_total_int, mean_div=1):
            return {
                "G": fs(F(stats_row[0], mean_div * mass_den * qd)),
                "B": fs(F(stats_row[1], mean_div * mass_den * qd)),
                "H": fs(F(stats_row[2], mean_div * mass_den * qd)),
                "M": fs(F(stats_row[3], mean_div * mass_den * qd)),
                "counts": {cname: counts_row[ci] for ci, cname in enumerate(CATEGORIES)},
                "mass": {cname: fs(F(stats_row[4 + ci], mass_den)) for ci, cname in enumerate(CATEGORIES)},
                "count_total": count_total_int,
                "mass_total": fs(F(mass_total_int, mass_den)),
            }
        full_res = {GROUPS[g]: full_group_dict(g) for g in range(3)}
        all_row = [sum(full_stats[g][i] for g in range(3)) for i in range(4 + 2 * NCAT)]
        full_res["all"] = {
            "G": fs(F(all_row[0], mass_den * qd)),
            "B": fs(F(all_row[1], mass_den * qd)),
            "H": fs(F(all_row[2], mass_den * qd)),
            "M": fs(F(all_row[3], mass_den * qd)),
            "counts": {cname: sum(full_stats[g][4 + ci] for g in range(3)) for ci, cname in enumerate(CATEGORIES)},
            "mass": {cname: fs(F(sum(full_stats[g][4 + NCAT + ci] for g in range(3)), mass_den)) for ci, cname in enumerate(CATEGORIES)},
            "count_total": sum(full_count_total),
            "mass_total": fs(F(sum(full_mass_total), mass_den)),
        }
        if level_name == "disclosure":
            obs_res = full_res
        else:
            def observable_action_fn(ji, b, xi):
                den = 0
                num = 0
                for t in range(nprof):
                    pw = pwm[t][xi]
                    den += pw
                    num += pw * cint[t][b]
                return 1 if margins[ji] * den * qd + num > 0 else 0
            ost, oc, omt = aggregate_action_constant(observable_action_fn)
            obs_res = {GROUPS[g]: action_rule_group_dict(ost[g], oc[g], omt[g],
                                                          group_counts[g] * nb * ncues * nm) for g in range(3)}
            all_ost = [sum(ost[g][i] for g in range(3)) for i in range(4 + NCAT)]
            all_oc = [sum(oc[g][ci] for g in range(3)) for ci in range(NCAT)]
            obs_res["all"] = action_rule_group_dict(all_ost, all_oc, sum(omt),
                                                    sum(group_counts) * nb * ncues * nm)
        (fst, fc, fmt_int, per_seed_G, per_seed_B, per_seed_H, per_seed_M,
         per_seed_counts) = aggregate_fitted_mean()
        fitted_res = {}
        for g in range(3):
            gname = GROUPS[g]
            count_total = group_counts[g] * nb * ncues * nm
            fitted_res[gname] = {
                "G": fs(F(fst[g][0], nseeds * mass_den * qd)),
                "B": fs(F(fst[g][1], nseeds * mass_den * qd)),
                "H": fs(F(fst[g][2], nseeds * mass_den * qd)),
                "M": fs(F(fst[g][3], nseeds * mass_den * qd)),
                "counts_mean": {cname: fs(F(fc[g][ci], nseeds)) for ci, cname in enumerate(CATEGORIES)},
                "mass_mean": {cname: fs(F(fst[g][4 + ci], nseeds * mass_den)) for ci, cname in enumerate(CATEGORIES)},
                "counts_sum": {cname: int(fc[g][ci]) for ci, cname in enumerate(CATEGORIES)},
                "mass_sum": {cname: fs(F(fst[g][4 + ci], mass_den)) for ci, cname in enumerate(CATEGORIES)},
                "count_total_mean": fs(F(count_total, 1)),
                "mass_total_mean": fs(group_masses[gname]),
                "count_total_sum": int(count_total * nseeds),
                "mass_total_sum": fs(F(count_total * nseeds * wd, mass_den)),
                "per_seed_G": [fs(F(per_seed_G[s][g], mass_den * qd)) for s in range(nseeds)],
                "per_seed_B": [fs(F(per_seed_B[s][g], mass_den * qd)) for s in range(nseeds)],
                "per_seed_H": [fs(F(per_seed_H[s][g], mass_den * qd)) for s in range(nseeds)],
                "per_seed_M": [fs(F(per_seed_M[s][g], mass_den * qd)) for s in range(nseeds)],
                "per_seed_counts": [
                    {cname: int(per_seed_counts[s][g][ci]) for ci, cname in enumerate(CATEGORIES)}
                    for s in range(nseeds)
                ],
                "per_seed_count_total": [int(count_total) for _ in range(nseeds)],
                "mean_G": fs(F(sum(per_seed_G[s][g] for s in range(nseeds)), nseeds * mass_den * qd)),
                "mean_B": fs(F(sum(per_seed_B[s][g] for s in range(nseeds)), nseeds * mass_den * qd)),
                "mean_H": fs(F(sum(per_seed_H[s][g] for s in range(nseeds)), nseeds * mass_den * qd)),
                "mean_M": fs(F(sum(per_seed_M[s][g] for s in range(nseeds)), nseeds * mass_den * qd)),
                "derived_interval_G": derived_interval([F(per_seed_G[s][g], mass_den * qd) for s in range(nseeds)], tstr),
            }
        all_fst = [sum(fst[g][i] for g in range(3)) for i in range(4 + NCAT)]
        all_fc = [sum(fc[g][ci] for g in range(3)) for ci in range(NCAT)]
        all_count_total = nprof * nb * ncues * nm
        all_per_seed_G = [sum(per_seed_G[s][g] for g in range(3)) for s in range(nseeds)]
        all_per_seed_B = [sum(per_seed_B[s][g] for g in range(3)) for s in range(nseeds)]
        all_per_seed_H = [sum(per_seed_H[s][g] for g in range(3)) for s in range(nseeds)]
        all_per_seed_M = [sum(per_seed_M[s][g] for g in range(3)) for s in range(nseeds)]
        all_per_seed_counts = [
            {cname: sum(per_seed_counts[s][g][ci] for g in range(3))
             for ci, cname in enumerate(CATEGORIES)}
            for s in range(nseeds)
        ]
        fitted_res["all"] = {
            "G": fs(F(all_fst[0], nseeds * mass_den * qd)),
            "B": fs(F(all_fst[1], nseeds * mass_den * qd)),
            "H": fs(F(all_fst[2], nseeds * mass_den * qd)),
            "M": fs(F(all_fst[3], nseeds * mass_den * qd)),
            "counts_mean": {cname: fs(F(all_fc[ci], nseeds)) for ci, cname in enumerate(CATEGORIES)},
            "mass_mean": {cname: fs(F(all_fst[4 + ci], nseeds * mass_den)) for ci, cname in enumerate(CATEGORIES)},
            "counts_sum": {cname: int(all_fc[ci]) for ci, cname in enumerate(CATEGORIES)},
            "mass_sum": {cname: fs(F(all_fst[4 + ci], mass_den)) for ci, cname in enumerate(CATEGORIES)},
            "count_total_mean": fs(F(all_count_total, 1)),
            "mass_total_mean": "1/1",
            "count_total_sum": int(all_count_total * nseeds),
            "mass_total_sum": fs(F(all_count_total * nseeds * wd, mass_den)),
            "per_seed_G": [fs(F(v, mass_den * qd)) for v in all_per_seed_G],
            "per_seed_B": [fs(F(v, mass_den * qd)) for v in all_per_seed_B],
            "per_seed_H": [fs(F(v, mass_den * qd)) for v in all_per_seed_H],
            "per_seed_M": [fs(F(v, mass_den * qd)) for v in all_per_seed_M],
            "per_seed_counts": all_per_seed_counts,
            "per_seed_count_total": [int(all_count_total) for _ in range(nseeds)],
            "mean_G": fs(F(sum(all_per_seed_G), nseeds * mass_den * qd)),
            "mean_B": fs(F(sum(all_per_seed_B), nseeds * mass_den * qd)),
            "mean_H": fs(F(sum(all_per_seed_H), nseeds * mass_den * qd)),
            "mean_M": fs(F(sum(all_per_seed_M), nseeds * mass_den * qd)),
            "derived_interval_G": derived_interval([F(v, mass_den * qd) for v in all_per_seed_G], tstr),
        }
        G_full_all = F(full_res["all"]["G"])
        G_obs_all = F(obs_res["all"]["G"])
        G_fit_all = F(fitted_res["all"]["G"])
        def ratio(num, den):
            return fs(num / den) if den > 0 else "undefined"
        ordering_all = {
            "G_full": fs(G_full_all),
            "G_obs": fs(G_obs_all),
            "G_fit_mean": fs(G_fit_all),
            "G_full_ge_G_obs": G_full_all >= G_obs_all,
            "G_obs_ge_max0_G_fit": G_obs_all >= max(F(0), G_fit_all),
        }
        identity_resid = {}
        for gname in ("all", "single", "opposing", "null"):
            vals = {}
            G_full_g = F(full_res[gname]["G"])
            for rname, rdict in (("full", full_res), ("observable", obs_res), ("fitted", fitted_res)):
                rg = rdict[gname]
                G, B, H, M = F(rg["G"]), F(rg["B"]), F(rg["H"]), F(rg["M"])
                vals[rname] = {
                    "G_minus_B_minus_H": fs(G - (B - H)),
                    "G_full_minus_G_minus_H_minus_M": fs(G_full_g - G - (H + M)),
                }
            identity_resid[gname] = vals
        levels_out[level_name] = {
            "rho": fs(rho) if rho is not None else "disclosure",
            "rules": {"full": full_res, "observable": obs_res, "fitted": fitted_res},
            "ratios_all": {
                "G_obs_over_G_full": ratio(G_obs_all, G_full_all),
                "G_fit_over_G_full": ratio(G_fit_all, G_full_all),
                "G_fit_over_G_obs": ratio(G_fit_all, G_obs_all),
            },
            "identity_residuals": identity_resid,
            "checks": {
                "cells_expected": nprof * nb * ncues * nm,
                "full_count_total": full_res["all"]["count_total"],
                "full_mass_total": full_res["all"]["mass_total"],
                "observable_count_total": obs_res["all"]["count_total"],
                "observable_mass_total": obs_res["all"]["mass_total"],
                "fitted_count_total_mean": fitted_res["all"]["count_total_mean"],
                "fitted_mass_total_mean": fitted_res["all"]["mass_total_mean"],
                "group_masses_full": {g: full_res[g]["mass_total"] for g in GROUPS},
                "mixture_ordering_all": ordering_all,
            },
        }
    return {
        "schema": SCHEMA,
        "spec_sha256": SPEC_SHA256,
        "weights": {
            "profile": fs(F(1, nprof)),
            "budget": fs(F(1, nb)),
            "margin": fs(F(1, nm)),
            "cue_law": "P_t(x)=prod_k C(4,r_k) p_k^r_k (1-p_k)^(4-r_k), p_k=(1+rho*t_k)/2",
            "disclosure": "oracle/observable given profile; fitted keeps strong (rho=1) cues",
            "total_mass": "1/1",
            "group_masses": {
                "all": fs(group_masses["all"]),
                "single": fs(group_masses["single"]),
                "opposing": fs(group_masses["opposing"]),
                "null": fs(group_masses["null"]),
            },
            "cells_per_level": nprof * nb * ncues * nm,
        },
        "levels": levels_out,
        "checks": {
            "cells_per_level": nprof * nb * ncues * nm,
            "total_mass": "1/1",
            "group_masses": {
                "all": fs(group_masses["all"]),
                "single": fs(group_masses["single"]),
                "opposing": fs(group_masses["opposing"]),
                "null": fs(group_masses["null"]),
            },
            "h3_toy": h3_toy_check(),
            "t_quantile_975_15sig": tstr,
            "n_seeds": nseeds,
        },
    }


def evaluate_reproduction(data: dict, *, verbose=False) -> dict:
    profiles = data["profiles"]
    cues = data["cues"]
    c_values = [[continuation_value(profiles[t], BUDGETS[b]) for b in range(len(BUDGETS))] for t in range(len(profiles))]
    out = evaluate_core(profiles, cues, MARGINS, MARGIN_JS, BUDGETS, c_values, data["fits_map"],
                        seeds=list(range(32)), verbose=verbose, label_prefix="")
    out["inputs"] = {
        "root_note": "released oracle_v3 inputs on research main 66f9a4c13",
        "sha256": data["verified_hashes"],
        "input_checks": data["checks"],
    }
    out["checks"]["input_checks"] = data["checks"]
    out["checks"]["cells_per_level"] = 314500
    out["checks"]["group_masses"] = {"all": "1/1", "single": "12/37", "opposing": "24/37", "null": "1/37"}
    out["weights"]["cells_per_level"] = 314500
    out["weights"]["group_masses"] = {"all": "1/1", "single": "12/37", "opposing": "24/37", "null": "1/37"}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["input-check", "run"])
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)
    data = load_released_inputs(args.root)
    if args.mode == "input-check":
        out = {"schema": "paperc_repro_input_check_v1", "spec_sha256": SPEC_SHA256,
               "checks": data["checks"], "hashes": data["verified_hashes"]}
    else:
        out = evaluate_reproduction(data, verbose=True)
    txt = json.dumps(out, indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(txt)
        print(sha256_file(args.out))
    else:
        sys.stdout.write(txt)


if __name__ == "__main__":
    main()
