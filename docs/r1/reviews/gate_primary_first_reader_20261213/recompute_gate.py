"""Independent recomputation of the C3 primary gate report from input.json.

Written from the preregistration / PLAN row text (R1-BX-D8, V3-A, V3-B) and the gate's
documented conventions; does not import r1.c3.gate.  Usage:
    python -I recompute_gate.py INPUT.json REPORT.json
"""
import json
import math
import sys

import numpy as np

B = 2000
SEED = 20261108
BIG = 1e12
ZMIN = 3.0
FLOOR = {"T0": 9, "T1": 3}
ARMS = ("A3", "A5")


def iqm_weights(k):
    # sorted value i occupies [i/k, (i+1)/k]; weight = 2 * overlap with [0.25, 0.75]
    w = []
    for i in range(k):
        lo, hi = i / k, (i + 1) / k
        w.append(2.0 * max(0.0, min(hi, 0.75) - max(lo, 0.25)))
    return np.array(w)


def iqm(values):
    v = np.sort(np.asarray(values, float), kind="stable")
    return float(v @ iqm_weights(len(v)))


def wins(x, y):
    return np.where(x > y, 1.0, np.where(x == y, 0.5, 0.0))


def ratio_se(a, d):
    """delta-method se of mean(a)/mean(d) along last axis, ddof 1."""
    n = a.shape[-1]
    ma, md = a.mean(-1), d.mean(-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        g = np.where(md > 0, ma / md, 0.0) if np.ndim(md) else (ma / md)
        ac, dc = a - ma[..., None] if np.ndim(ma) else a - ma, d - md[..., None] if np.ndim(md) else d - md
        va = (ac ** 2).sum(-1) / (n - 1)
        vd = (dc ** 2).sum(-1) / (n - 1)
        cv = (ac * dc).sum(-1) / (n - 1)
        num = np.clip(va + g ** 2 * vd - 2 * g * cv, 0, None)
        return np.sqrt(num / (n * md ** 2))


def load(path):
    raw = json.load(open(path))
    nodes = {}
    for nd in raw["nodes"]:
        blk = {}
        for sp in ("train", "dev", "test"):
            b = nd[sp]
            order = np.argsort(np.array(b["instance_ids"], dtype=object), kind="stable")
            ids = sorted(b["instance_ids"])
            blk[sp] = {"ids": ids, **{k: np.asarray(v, float)[order] for k, v in b.items() if k != "instance_ids"}}
        nodes[nd["node"]] = dict(tier=nd["tier"], suite=nd["suite"], delta=float(nd["delta_n"]), **blk)
    return raw, dict(sorted(nodes.items()))


def main(inp, rep):
    raw, nodes = load(inp)
    report = json.load(open(rep))
    rows, elig = {}, []
    for name, n in nodes.items():
        tr, dv, te = n["train"], n["dev"], n["test"]
        assert not (set(tr["ids"]) & set(dv["ids"]) or set(tr["ids"]) & set(te["ids"]) or set(dv["ids"]) & set(te["ids"]))
        dev_den = dv["oracle"].mean() - dv["A2"].mean()
        dd = np.concatenate([tr["oracle"] - tr["A2"], dv["oracle"] - dv["A2"]])
        sd = dd.std(ddof=1)
        z = dd.mean() / (sd / math.sqrt(len(dd))) if sd > 0 else None
        zok = (z >= ZMIN) if z is not None else dd.mean() > 0
        reasons = (["delta_n"] if not dev_den >= n["delta"] else []) + (["z"] if not zok else []) + \
                  (["test_floor"] if len(te["ids"]) < FLOOR[n["tier"]] else [])
        d = te["oracle"] - te["A2"]
        row = dict(tier=n["tier"], n_train=len(tr["ids"]), n_dev=len(dv["ids"]), n_test=len(te["ids"]),
                   dev_denominator=float(dev_den), train_dev_z=z, test_denominator=float(d.mean()),
                   ineligible_reasons=reasons, included_in_iqm=not reasons, delta_n=n["delta"])
        for arm in ARMS:
            a = te[arm] - te["A2"]
            row[f"poi_{arm}"] = float(wins(te[arm], te["A2"]).mean())
            if not reasons:
                assert d.mean() > 0, name
                row[f"gap_closed_{arm}"] = float(a.mean() / d.mean())
                row[f"se_gap_closed_{arm}"] = float(ratio_se(a, d))
            else:
                row[f"gap_closed_{arm}"] = None
                row[f"se_gap_closed_{arm}"] = None
        if not reasons:
            elig.append(name)
        rows[name] = row
    w = iqm_weights(len(elig))
    summ = {}
    for arm in ARMS:
        g = np.array([rows[k][f"gap_closed_{arm}"] for k in elig])
        se = np.array([rows[k][f"se_gap_closed_{arm}"] for k in elig])
        o = np.argsort(g, kind="stable")
        summ[arm] = dict(iqm_gap_closed=iqm(g), se_iqm_gap_closed=float(math.sqrt(((w * se[o]) ** 2).sum())),
                         probability_of_improvement=float(np.mean([rows[k][f"poi_{arm}"] for k in nodes])))
    tiers = {}
    for t in ("T0", "T1"):
        nm = [k for k in nodes if nodes[k]["tier"] == t]
        el = [k for k in nm if k in elig]
        tiers[t] = dict(n_nodes=len(nm), n_iqm_nodes=len(el))
        for arm in ARMS:
            tiers[t][f"iqm_gap_closed_{arm}"] = iqm([rows[k][f"gap_closed_{arm}"] for k in el])
            tiers[t][f"poi_{arm}"] = float(np.mean([rows[k][f"poi_{arm}"] for k in nm]))

    # ---- bootstrap (seeded as declared: one integers(0,n,(B,n)) draw per node, sorted node order)
    rng = np.random.Generator(np.random.PCG64(SEED))
    col = {k: j for j, k in enumerate(elig)}
    G = {a: np.zeros((B, len(elig))) for a in ARMS}
    S = {a: np.zeros((B, len(elig))) for a in ARMS}
    bad = np.zeros((B, len(elig)), bool)
    P = {a: np.zeros(B) for a in ARMS}
    for name, n in nodes.items():
        te = n["test"]
        m = len(te["ids"])
        idx = rng.integers(0, m, size=(B, m))
        for arm in ARMS:
            P[arm] += wins(te[arm], te["A2"])[idx].mean(1)
        if name in col:
            j = col[name]
            db = (te["oracle"] - te["A2"])[idx]
            dm = db.mean(1)
            bad[:, j] = ~(dm > 0)
            for arm in ARMS:
                ab = (te[arm] - te["A2"])[idx]
                with np.errstate(divide="ignore", invalid="ignore"):
                    gb = np.where(dm > 0, ab.mean(1) / np.where(dm > 0, dm, 1.0), 0.0)
                G[arm][:, j] = gb
                S[arm][:, j] = ratio_se(ab, db)
    nonpos = {k: int(bad[:, col[k]].sum()) for k in elig}
    boot = {}
    for arm in ARMS:
        ok = ~bad.any(1)
        o = np.argsort(G[arm], 1, kind="stable")
        gs, ss = np.take_along_axis(G[arm], o, 1), np.take_along_axis(S[arm], o, 1)
        I = gs @ w
        SE = np.sqrt(((w * ss) ** 2).sum(1))
        th, se = summ[arm]["iqm_gap_closed"], summ[arm]["se_iqm_gap_closed"]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (I - th) / SE
        scr = ~ok | ~(SE > 0) | ~np.isfinite(t)
        t = np.where(scr, BIG, t)
        poi = P[arm] / len(nodes)
        boot[arm] = dict(t=t, poi=poi, th=th, se=se, inf=int(scr.sum()))

    def lb_iqm(b, L):
        return b["th"] - float(np.quantile(b["t"], L, method="linear")) * b["se"] if b["se"] > 0 else b["th"]

    def lb_poi(b, L):
        return float(np.quantile(b["poi"], 1 - L, method="linear"))

    def passes(b, L):
        return lb_iqm(b, L) > 0 and lb_poi(b, L) > 0.5

    rk = []
    for i, arm in enumerate(ARMS):
        b = boot[arm]
        piqm = float(np.mean(b["t"] >= b["th"] / b["se"]))
        ppoi = float(np.mean(b["poi"] <= 0.5))
        rk.append((not passes(b, 0.975), max(piqm, ppoi), i, arm, piqm, ppoi))
    rk.sort()
    arms, go = {}, True
    for r, (_, pc, _, arm, piqm, ppoi) in enumerate(rk):
        L = (0.975, 0.95)[r]
        b = boot[arm]
        li, lp = lb_iqm(b, L), lb_poi(b, L)
        passed = go and li > 0 and lp > 0.5
        arms[arm] = dict(rank=r + 1, level=L, tested=go, passed=passed, lower_iqm_gap_closed=li,
                         lower_probability_of_improvement=lp,
                         tstar_quantile=float(np.quantile(b["t"], L, method="linear")),
                         resamples_with_infinite_tstar=b["inf"], ranking_p_iqm=piqm, ranking_p_poi=ppoi,
                         ranking_p_composite=pc, **summ[arm],
                         meets_practical_size=summ[arm]["iqm_gap_closed"] >= 0.1)
        go = go and passed
    verdict = "PASS" if arms[rk[0][3]]["passed"] else "FAIL"

    # ---- compare
    def close(x, y, tol=1e-9):
        if x is None or y is None:
            return x is None and y is None
        if isinstance(x, bool) or isinstance(y, bool) or isinstance(x, (str, list)):
            return x == y
        return abs(float(x) - float(y)) <= tol * max(1.0, abs(float(y)))

    mism, nchk = [], 0
    for k, row in rows.items():
        rr = report["nodes"][k]
        for f, v in row.items():
            if f == "tier":
                continue
            nchk += 1
            if not close(v, rr[f]):
                mism.append((k, f, v, rr[f]))
        if k in elig:
            nchk += 1
            if nonpos[k] != rr["resamples_nonpositive_denominator"]:
                mism.append((k, "resamples_nonpositive_denominator", nonpos[k], rr["resamples_nonpositive_denominator"]))
    for arm in ARMS:
        for f, v in arms[arm].items():
            nchk += 1
            if not close(v, report["arms"][arm][f]):
                mism.append((arm, f, v, report["arms"][arm][f]))
    for t in tiers:
        for f, v in tiers[t].items():
            nchk += 1
            if not close(v, report["tier_descriptive"][t][f]):
                mism.append((t, f, v, report["tier_descriptive"][t][f]))
    for f, v in (("verdict", verdict), ("first_ranked_arm", rk[0][3]),
                 ("excluded_from_iqm", [k for k in nodes if k not in elig])):
        nchk += 1
        if v != report[f]:
            mism.append((f, v, report[f]))
    print(json.dumps(dict(numpy=np.__version__, eligible=elig, verdict=verdict, first=rk[0][3],
                          arms={a: {k: v for k, v in arms[a].items()} for a in ARMS},
                          nonpositive=nonpos, fields_checked=nchk, mismatches=mism), indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
