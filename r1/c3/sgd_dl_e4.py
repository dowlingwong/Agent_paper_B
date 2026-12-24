# ==== part A ====
"""E4 of Paper C (SGD-DL): rules (part A), records (part B) and runner (part C).

Part A holds the rules of the accepted request. It uses neither torch nor files; published seed values
come from the readers in SOURCES, which only the roster uses.
"""
from __future__ import annotations

import argparse  # noqa: F401  (parts B and C may not import at module level)
import base64  # noqa: F401
import copy  # noqa: F401
import fcntl  # noqa: F401
import hashlib  # noqa: F401
import io  # noqa: F401
import json  # noqa: F401
import math
import os  # noqa: F401
import random  # noqa: F401
import re  # noqa: F401
import resource  # noqa: F401
import signal  # noqa: F401
import subprocess  # noqa: F401
import sys  # noqa: F401
import time  # noqa: F401
from collections import Counter
from functools import lru_cache
from pathlib import Path  # noqa: F401

import numpy as np

RATES = (0.001, 0.01, 0.05)
PREFIXES = (0.001, 0.01)
CONTINUATION = 0.01
FAIL_LOSS = 20.0
CAP = math.log(10)
FAIL_ACCURACY = 10.0
CALLS = (3, 6, 9)
ARMS = ("N", "C3", "C6", "C9")
TARGETS = ("immediate", "terminal")
LOW32 = 0xFFFFFFFF
LEDGER_RECORDS = 8_021_776

MINIMUM_EFFECTS = {"q2": 0.028546700, "q1": 0.009515567}
BOOTSTRAP_SEED = 20261223
BOOTSTRAP_DRAWS = 10_000
NOMINAL_TAIL = 0.0125
SENSITIVITY_TAIL = 0.00625
SECONDARY_TAIL = 0.025
PREDICTOR_MINIMUM = 18
DECISION_MINIMUM = 36

PILOT_GPU_H_PER_UNIT = 0.241779555 / 1280
CEILING_CPU_H = 3.90
HELD_CPU_H = 0.10
OVERHEAD_CPU_H = 0.20
TESTS_CPU_H = 0.15
NON_RUN_CPU_H = 0.30
HELD_OUT_MARGIN = 1.10
START_FACTOR = 0.98
START_RATE_MAX = 0.700
GPU_CLOCK_S = 18_000.0
GPU_FITS_S = 900.0
KINDS = ("tests", "start", "engineering", "development", "held_out", "fits", "publication", "scoring")


def _set(first, count, reserve_last, kind, checkpoints, end, held_out=False):
    return dict(first=first, count=count, last=first + count - 1, reserve=(first + count, reserve_last),
                kind=kind, checkpoints=checkpoints, end=end, held_out=held_out)


# The order of this table is the order of processing in the collision rule.
SETS = {
    "e4_eng": _set(900, 2, 999, "engineering", None, 12),
    "e4_d1": _set(1000, 144, 1999, "fork", (3, 5, 7), 10),
    "e4_d2": _set(2000, 144, 2999, "fork", (3, 6, 9), 12),
    "e4_d3": _set(3000, 96, 3999, "arms", None, 12),
    "e4_h2": _set(4000, 192, 4999, "fork", (3, 5, 7), 10, True),
    "e4_h1": _set(5000, 128, 5999, "arms", None, 12, True),
}

def _pilot():
    from r1.c3 import sgd_dl_pilot as P
    return P


def _pilot_values():
    """All seeds of the 64 pilot roots and of the two pilot engineering roots."""
    P = _pilot()
    rows = [P.seeds(r) for r in range(P.MAX_ROOTS)] + [P.engineering_seeds(r) for r in (0, 1)]
    return [v for row in rows for v in (row["init"], *row["orders"])]


def _registry_values():
    """The registries that the pilot checks. The floor entry of LeadingOnes is an envelope of nearly the
    whole 63-bit space; as in the pilot, the actual ledger replaces it."""
    from r1.c3 import a4_seed_roster as RS
    parts = []
    for e in RS._registry_entries():
        if e["name"] == "LeadingOnes B v1.1 stage seed ledger floor":
            continue
        if e["kind"] == "set":
            parts.append(np.fromiter(e["values"], dtype=np.uint64, count=len(e["values"])))
        else:
            parts += [np.arange(lo, hi + (e["kind"] == "closed"), dtype=np.uint64) for lo, hi in e["intervals"]]
    return np.concatenate(parts)


def _ledger_values():
    from r1.c3 import dacbench_screen as DS
    P = _pilot()
    values = np.fromiter(DS.allocation(), dtype=">u8")
    P.require(hashlib.sha256(values).hexdigest() == P.LEADINGONES_LEDGER_SHA256, "LeadingOnes ledger digest")
    return values.astype(np.uint64)


# Readers of the published seed values, each as one flat array.
SOURCES = {"pilot": _pilot_values, "registries": _registry_values, "ledger": _ledger_values}


def _need(condition, reason):
    _pilot().require(bool(condition), reason)


def _digest(value):
    P = _pilot()
    return P.sha(P.encode(value))


# ---- roots and seeds

def _cell(name, slot):
    points = SETS[name]["checkpoints"]
    return slot % 2, points[slot // 2 % 3] if points else None


def _stratum(entry):
    p, c = entry["p"], entry["checkpoint"]
    return f"p{p}" if c is None else f"c{c}_p{p}"


def seeds_e4(name, root, path_steps=0):
    """Seeds of one root: initialisation, one order per epoch (steps 0..end-1 as in the pilot), and the random path of a D2 root."""
    P = _pilot()
    return {"init": P.seed(root, "initialization", 0, split=name),
            "orders": [P.seed(root, "epoch-order", e, split=name) for e in range(SETS[name]["end"])],
            "path": [P.seed(root, "path", s, split=name) for s in range(path_steps)]}


def _entry(name, slot, root):
    p, c = _cell(name, slot)
    seeds = seeds_e4(name, root, CALLS.index(c) if name == "e4_d2" else 0)
    return {"set": name, "slot": slot, "root": root, "prefix": PREFIXES[p], "p": p, "checkpoint": c,
            "end": SETS[name]["end"], "seeds": seeds, "path_rates": [RATES[v % 3] for v in seeds["path"]]}


def _seed_values(entry):
    seeds = entry["seeds"]
    return [seeds["init"], *seeds["orders"], *seeds["path"]]


def _published(name):
    _need(SOURCES[name] is not None, f"source {name} is not bound")
    values = SOURCES[name]()
    _need(name != "ledger" or len(values) == LEDGER_RECORDS, "ledger does not hold 8021776 records")
    return values


def _widths(values):
    """Sorted full values and sorted low halves."""
    full = np.unique(np.asarray(values if isinstance(values, np.ndarray) else list(values), dtype=np.uint64))
    return full, np.unique((full & np.uint64(LOW32)).astype(np.uint32))


def _hits(table, values):
    if not len(table):
        return np.zeros(len(values), dtype=bool)
    return table[np.minimum(np.searchsorted(table, values), len(table) - 1)] == values


def _collision(values, known, own):
    """First match as (value, width, source), full width before the low 32 bits, or None."""
    full = np.array(values, dtype=np.uint64)
    low = (full & np.uint64(LOW32)).astype(np.uint32)
    for width, column, mine in ((63, 0, full), (32, 1, low)):
        keys = mine.tolist()
        seen = Counter(keys)
        for value, key in zip(values, keys):
            if key in own[column] or seen[key] > 1:
                return value, width, "e4"
        for source, tables in known.items():
            hit = np.flatnonzero(_hits(tables[column], mine))
            if len(hit):
                return values[hit[0]], width, source
    return None


def plan_e4_roots(*, taken=(), ledger_values=None, registries=None):
    """The complete roster. An ID with any collision is skipped for the next reserve ID of its set."""
    known = {"pilot": _widths(_published("pilot")), "taken": _widths(taken),
             "registries": _widths(_published("registries") if registries is None else registries),
             "ledger": _widths(_published("ledger") if ledger_values is None else ledger_values)}
    own, entries, skipped = (set(), set()), [], []
    for name, spec in SETS.items():
        reserve = iter(range(spec["reserve"][0], spec["reserve"][1] + 1))
        for slot in range(spec["count"]):
            root = spec["first"] + slot
            while True:
                entry = _entry(name, slot, root)
                values = _seed_values(entry)
                hit = _collision(values, known, own)
                if hit is None:
                    break
                skipped.append({"set": name, "slot": slot, "root": root,
                                "value": hit[0], "width": hit[1], "source": hit[2]})
                root = next(reserve, None)
                _need(root is not None, f"{name}: reserve block exhausted")
            own[0].update(values)
            own[1].update(v & LOW32 for v in values)
            entries.append(entry)
    roster = {"schema": "paperc_sgd_dl_e4_roster/v1", "entries": entries, "skipped": skipped,
              "values": sum(len(_seed_values(e)) for e in entries)}
    return {**roster, "sha256": _digest(roster)}


def verify_orders_e4(roster):
    """Recompute digest, allocation, seeds and paths of a roster; return the number of seed values."""
    _need(roster["sha256"] == _digest({k: v for k, v in roster.items() if k != "sha256"}), "roster digest")
    entries = roster["entries"]
    _need([(e["set"], e["slot"]) for e in entries]
          == [(name, slot) for name, spec in SETS.items() for slot in range(spec["count"])], "roster slots")
    skipped = {(s["set"], s["root"]) for s in roster["skipped"]}
    _need(len({(e["set"], e["root"]) for e in entries}) == len(entries), "roster uses a root twice")
    values = []
    for e in entries:
        name, spec = e["set"], SETS[e["set"]]
        label = f"{name}/{e['slot']}"
        first = spec["first"] + e["slot"]
        _need((name, e["root"]) not in skipped, f"{label}: skipped root in use")
        _need(e["root"] == first or ((name, first) in skipped
                                     and spec["reserve"][0] <= e["root"] <= spec["reserve"][1]),
              f"{label}: root outside its block")
        _need(e == _entry(name, e["slot"], e["root"]), f"{label}: cell or seeds differ from the rule")
        values += _seed_values(e)
    _need(len(set(values)) == len({v & LOW32 for v in values}) == len(values) == roster["values"],
          "seed values are not disjoint")
    return len(values)


# ---- cost and gates

def _planned_units(name):
    spec = SETS[name]
    if spec["kind"] == "engineering":
        return spec["count"] * 120
    if spec["kind"] == "arms":
        return spec["count"] * (spec["end"] + sum(spec["end"] - c for c in CALLS))
    return sum(c + 3 * (spec["end"] - c) for c in (_cell(name, i)[1] for i in range(spec["count"])))


def estimate_e4_cost():
    parts = {name: _planned_units(name) for name in SETS}
    units = sum(parts.values())
    return {"parts": parts, "units": units, "gpu_h_per_unit": PILOT_GPU_H_PER_UNIT,
            "gpu_h": units * PILOT_GPU_H_PER_UNIT + GPU_FITS_S / 3600,
            "cpu_h": (units - parts["e4_eng"]) * PILOT_GPU_H_PER_UNIT + NON_RUN_CPU_H + TESTS_CPU_H}


def _charged(charges, field, *kinds):
    for c in charges:
        _need(c["kind"] in KINDS and all(0 <= c[k] < math.inf for k in ("units", "cpu_s", "gpu_s")), "invalid charge")
    return math.fsum(c[field] for c in charges if not kinds or c["kind"] in kinds)


def remaining_allowance(charges, *, stage_cpu_h=CEILING_CPU_H):
    """CPU-h left for the runner: ceiling, minus the part held for closing, minus everything charged."""
    return stage_cpu_h - HELD_CPU_H - _charged(charges, "cpu_s") / 3600


def check_gate(kind, charges, *, stage_cpu_h=CEILING_CPU_H, engineering_completed=None):
    """Start gate ("start") or H2 gate ("h2") from the resource ledger, with every number used.

    The ledger counts started epochs, but the engineering rate divides by completed ones. The number of
    completed epochs must be given unless exactly the planned units were started.
    """
    _need(kind in ("start", "h2"), "unknown gate")
    parts = estimate_e4_cost()["parts"]
    development = parts["e4_d1"] + parts["e4_d2"] + parts["e4_d3"]
    held_out = HELD_OUT_MARGIN * (parts["e4_h2"] + parts["e4_h1"])
    remaining = remaining_allowance(charges, stage_cpu_h=stage_cpu_h)
    report = {"gate": kind, "stage_cpu_h": stage_cpu_h, "held_cpu_h": HELD_CPU_H,
              "tests_cpu_h": _charged(charges, "cpu_s", "tests") / 3600,
              "charged_cpu_h": _charged(charges, "cpu_s") / 3600, "remaining_cpu_h": remaining,
              "development_units": development, "held_out_units_with_margin": held_out}
    if kind == "start":
        started = int(_charged(charges, "units", "engineering"))
        if engineering_completed is None:
            _need(started == parts["e4_eng"], "completed engineering epochs must be given")
            engineering_completed = started
        _need(0 < engineering_completed <= started, "completed engineering epochs")
        rate = _charged(charges, "cpu_s", "engineering") / engineering_completed
        spent = _charged(charges, "cpu_s", "start", "engineering", "fits", "publication") / 3600
        unused = max(0.0, OVERHEAD_CPU_H - spent)
        limit = min(START_FACTOR * 3600 * (remaining - unused) / (development + held_out), START_RATE_MAX)
        return {**report, "engineering_started": started, "engineering_completed": engineering_completed,
                "cpu_s_per_unit": rate, "unused_overhead_cpu_h": unused, "limit_cpu_s_per_unit": limit,
                "passes": rate <= limit}
    units = _charged(charges, "units", "development")
    _need(units > 0, "no development units in the ledger")
    rate = _charged(charges, "cpu_s", "development") / units
    gpu_rate = _charged(charges, "gpu_s", "development") / units
    required = held_out * rate / 3600
    gpu_left = GPU_CLOCK_S - _charged(charges, "gpu_s")
    gpu_unused = max(0.0, GPU_FITS_S - _charged(charges, "gpu_s", "fits", "publication"))
    gpu_required = held_out * gpu_rate + gpu_unused
    cpu_passes, gpu_passes = remaining >= required, gpu_left >= gpu_required
    return {**report, "observed_units": units, "cpu_s_per_unit": rate, "required_cpu_h": required,
            "gpu_s_per_unit": gpu_rate, "gpu_left_s": gpu_left, "gpu_unused_fits_s": gpu_unused,
            "gpu_required_s": gpu_required, "cpu_passes": cpu_passes, "gpu_passes": gpu_passes,
            "passes": cpu_passes and gpu_passes}


# ---- scores, inputs, predictors

def score(out, endpoint, c=None):
    """(loss, accuracy) of a branch. A failure scores 20 and 10% at its epoch and every later endpoint."""
    _need(endpoint in TARGETS and (endpoint == "terminal" or c is not None), "unknown endpoint")
    failure = out["failure"]
    if failure and (endpoint == "terminal" or failure["epoch"] <= c + 1):
        return FAIL_LOSS, FAIL_ACCURACY
    loss, accuracy = ((out["terminal"], out["accuracy"]) if endpoint == "terminal"
                      else (out["immediate"], out["accuracy_immediate"]))
    _need(loss is not None and accuracy is not None and 0 <= loss < FAIL_LOSS,
          "outcome without a valid value or a failure")
    return float(loss), float(accuracy)


def cap_development_target(loss):
    return min(loss, CAP)


def build_inputs(source, c, p=None):
    """(p, z) at checkpoint c from a view, or from a list of validation losses that starts at epoch 1."""
    if isinstance(source, dict):
        _need(source["kind"] == "arms" or source["checkpoint"] == c, "view of another checkpoint")
        p, z = source["p"], source["z"][str(c)] if source["kind"] == "arms" else source["z"]
    else:
        _need(1 <= c <= len(source), "trace ends before the checkpoint")
        z = source[c - 1]
    _need(p in (0, 1) and z is not None and math.isfinite(z), "inputs are not available")
    return int(p), float(z)


def fit_standardizer(values):
    """Mean and population SD."""
    _need(len(values) > 0, "no values to standardise")
    mean = math.fsum(values) / len(values)
    sd = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / len(values))
    _need(sd > 0, "z does not vary")
    return mean, sd


def apply_standardizer(z, mean, sd):
    return (z - mean) / sd


def _design(p, zs):
    """One row per rate; the columns are (1, p, zs) for rate 0, then rate 1, then rate 2."""
    return np.kron(np.eye(3), np.array([[1.0, p, zs]]))


def _need_minimum(roots, minimum, fit):
    count = Counter(v["p"] for v in roots)
    for p in (0, 1):
        _need(count[p] >= minimum, f"{fit}: {count[p]} of {minimum} eligible roots for prefix {PREFIXES[p]}")
    return {"0": count[0], "1": count[1]}


def fit_predictor_pair(views, checkpoint, end, fit="predictor pair", source=None):
    """Both predictors from one design matrix, fitted on the roots of the `source` checkpoints."""
    source = source or (checkpoint,)
    roots = sorted((v for v in views if not v["empty"] and v["checkpoint"] in source), key=lambda v: v["slot"])
    for c in source:
        _need_minimum([v for v in roots if v["checkpoint"] == c], PREDICTOR_MINIMUM, f"{fit} at checkpoint {c}")
    inputs = [build_inputs(v, v["checkpoint"]) for v in roots]
    mean, sd = fit_standardizer([z for _, z in inputs])
    X = np.vstack([_design(p, apply_standardizer(z, mean, sd)) for p, z in inputs])
    raw = [[score(v["actions"][str(a)], t, v["checkpoint"])[0] for t in TARGETS] for v in roots for a in range(3)]
    Y = np.array([[cap_development_target(x) for x in row] for row in raw])
    beta, _, rank, _ = np.linalg.lstsq(X, Y, rcond=None)
    _need(rank == 9, f"{fit} for checkpoint {checkpoint}: design rank {rank}, not 9")
    return {"checkpoint": checkpoint, "mean": mean, "sd": sd, "immediate": beta[:, 0].tolist(),
            "terminal": beta[:, 1].tolist(), "rank": int(rank), "rows": len(X),
            "capped": sum(x > CAP for row in raw for x in row), "end": end}


def _predict(pair, target, p, z):
    return _design(p, apply_standardizer(z, pair["mean"], pair["sd"])) @ np.asarray(pair[target])


def recommend(pair, target, p, z):
    """Index of the lowest prediction after rounding to 12 places; ties go to the lower rate."""
    return int(np.argmin(np.round(_predict(pair, target, p, z), 12)))


def _lowest(columns):
    # A tie is judged after the same 12 places as a recommendation; without them the last bit would decide.
    means = [round(math.fsum(x) / len(x), 12) for x in columns]
    return means.index(min(means))


def fit_prefix_rule(views):
    """Best mean capped terminal rate per checkpoint and prefix."""
    rule = {}
    for c in SETS["e4_d1"]["checkpoints"]:
        roots = [v for v in views if not v["empty"] and v["checkpoint"] == c]
        _need_minimum(roots, PREDICTOR_MINIMUM, f"prefix_rule at checkpoint {c}")
        rule[str(c)] = {str(p): _lowest([[cap_development_target(score(v["actions"][str(a)], "terminal")[0])
                                          for v in roots if v["p"] == p] for a in range(3)]) for p in (0, 1)}
    return rule


def fit_transfer_pairs(views):
    """L2: for each checkpoint a pair fitted and standardised on the other two checkpoints only."""
    points, end = SETS["e4_d1"]["checkpoints"], SETS["e4_d1"]["end"]
    return {str(c): fit_predictor_pair(views, c, end, "q2_transfer", tuple(x for x in points if x != c))
            for c in points}


def _only(views, name):
    _need(all(v["set"] == name for v in views), f"fit on {name} received a view of another set")
    _need(len({v["slot"] for v in views}) == len(views), f"fit on {name} received a slot twice")


def fit_all_q2(views_d1):
    _only(views_d1, "e4_d1")
    spec = SETS["e4_d1"]
    return {"q2": {str(c): fit_predictor_pair(views_d1, c, spec["end"], "q2") for c in spec["checkpoints"]},
            "q2_transfer": fit_transfer_pairs(views_d1), "prefix_rule": fit_prefix_rule(views_d1)}


def fit_all_q1(views_d2):
    _only(views_d2, "e4_d2")
    spec = SETS["e4_d2"]
    return {"q1": {str(c): fit_predictor_pair(views_d2, c, spec["end"], "q1") for c in spec["checkpoints"]}}


# ---- the trigger and the static schedule

def _trigger_row(q1, c, p, z):
    """Inputs (1, p, z, d) with the frozen D2 constants, and both recommendations."""
    pair = q1[str(c)]
    a_I, a_T = (recommend(pair, t, p, z) for t in TARGETS)
    terminal = _predict(pair, "terminal", p, z)
    d = float(terminal[a_I] - terminal[a_T])
    return [1.0, float(p), apply_standardizer(z, pair["mean"], pair["sd"]), d], a_I, a_T


def kev_decide(bundle, c, p, z):
    row, a_I, a_T = _trigger_row(bundle["q1"], c, p, z)
    value = float(np.dot(row, bundle["trigger"][str(c)]["beta"]))
    return {"call": value > 0, "d": row[3], "value": value, "a_I": a_I, "a_T": a_T}


def kev_arm(bundle, view):
    """The arm that Kev selects: the first call on the no-call path, or N."""
    for c in CALLS:
        if view["no_call_finished"] < c:
            break
        if kev_decide(bundle, c, *build_inputs(view, c))["call"]:
            return f"C{c}"
    return "N"


def call_gains(view):
    """G_c for every checkpoint that the no-call path finished; losses are capped before subtraction."""
    if view["empty"]:
        return {}
    loss = {a: cap_development_target(score(view["arms"][a], "terminal")[0]) for a in ARMS}
    return {c: loss["N"] - loss[f"C{c}"] for c in CALLS if view["no_call_finished"] >= c}


def fit_kev_trigger(views, q1):
    """Backward induction over the call points 9, 6, 3."""
    roots = sorted((v for v in views if not v["empty"]), key=lambda v: v["slot"])
    gains = [call_gains(v) for v in roots]
    later = [0.0] * len(roots)  # value of the later opportunities; 0 if the path never reaches one
    trigger = {}
    for c in reversed(CALLS):
        use = [i for i, g in enumerate(gains) if c in g]
        by_prefix = _need_minimum([roots[i] for i in use], DECISION_MINIMUM, f"trigger at checkpoint {c}")
        inputs = {i: build_inputs(roots[i], c) for i in use}
        X = np.array([_trigger_row(q1, c, *inputs[i])[0] for i in use])
        y = np.array([gains[i][c] - later[i] for i in use])
        beta, _, rank, _ = np.linalg.lstsq(X, y, rcond=1e-10)
        capped = sum(score(roots[i]["arms"][a], "terminal")[0] > CAP for i in use for a in ("N", f"C{c}"))
        trigger[str(c)] = {"beta": beta.tolist(), "rank": int(rank), "rows": len(use),
                           "by_prefix": by_prefix, "capped": capped}
        for i in use:
            if kev_decide({"q1": q1, "trigger": trigger}, c, *inputs[i])["call"]:
                later[i] = gains[i][c]
    return {str(c): trigger[str(c)] for c in CALLS}


def tune_static_schedule(views):
    """Arm with the lowest mean capped loss, per prefix and over both; ties go to the earlier arm."""
    roots = [v for v in views if not v["empty"]]
    _need_minimum(roots, DECISION_MINIMUM, "static schedule")

    def best(group):
        return ARMS[_lowest([[cap_development_target(score(v["arms"][a], "terminal")[0]) for v in group]
                             for a in ARMS])]
    return {"static": {str(p): best([v for v in roots if v["p"] == p]) for p in (0, 1)},
            "static_single": best(roots)}


def fit_decisions(views_d3, q1):
    _only(views_d3, "e4_d3")
    return {"trigger": fit_kev_trigger(views_d3, q1), **tune_static_schedule(views_d3)}


# ---- intervals

@lru_cache(maxsize=None)
def _log_choose(n):
    return np.array([math.log(math.comb(n, j)) for j in range(n + 1)])


def _binomial_cdf(k, n, u):
    j = np.arange(k + 1)
    return float(np.exp(_log_choose(n)[:k + 1] + j * math.log(u) + (n - j) * math.log1p(-u)).sum())


def _upper_root(k, n):
    low, high = 0.0, 1.0
    for _ in range(60):
        middle = (low + high) / 2
        if _binomial_cdf(k, n, middle) > SENSITIVITY_TAIL:
            low = middle
        else:
            high = middle
    return high


def failure_allowance(k, n):
    """U(k, n): exact one-sided 99.375% upper bound on a failure probability."""
    _need(0 <= k <= n and n > 0, "failure count")
    # At k = n - 1 the pooled bound for unequal strata does not hold, and at k = n there is no root.
    return 1.0 if k >= n - 1 else _upper_root(k, n)


def sensitivity_interval(low, high, k_minus, k_plus, n):
    """Interval of D without differential failures, widened by the failures that were possible."""
    return low - FAIL_LOSS * failure_allowance(k_minus, n), high + FAIL_LOSS * failure_allowance(k_plus, n)


def reading_line(low, high, minimum):
    """First matching line of the reading rule as (number, text)."""
    if low > minimum:
        return 1, "a benefit of at least the size of interest"
    if low > -minimum and high < minimum:
        return 2, "no effect of the size of interest"
    if low > 0:
        return 3, "a benefit, but its relevant size is not established"
    if high < 0:
        return 4, "an adverse result"
    return 5, "inconclusive"


def bootstrap_roots(sizes, *, seed=BOOTSTRAP_SEED, draws=BOOTSTRAP_DRAWS):
    """One index matrix (draws x roots) per stratum, shared by all contrasts of a part."""
    rng = np.random.default_rng(seed)
    return {key: rng.integers(0, n, size=(draws, n)) if n else np.empty((draws, 0), dtype=np.int64)
            for key, n in sizes.items()}


def _multiplicity(index):
    draws, n = index.shape
    flat = (np.arange(draws)[:, None] * n + index).ravel()
    return np.bincount(flat, minlength=draws * n).reshape(draws, n).astype(float)


def _estimate(part, metric, tail, strata=None):
    """Equal-weight mean over strata with a percentile interval. None marks a root outside the contrast."""
    result = {"status": "available", "mean": None, "low": None, "high": None, "n": 0, "level": 1 - 2 * tail}
    points, draws, used = [], [], 0
    for key in strata or list(part["rows"]):
        column = [row.get(metric) for row in part["rows"][key]]
        inside = np.array([x is not None for x in column], dtype=float)
        if not part["observed"][key] or not inside.sum():
            return {**result, "status": "unavailable, n = 0", "stratum": key}
        x = np.array([0.0 if v is None else v for v in column], dtype=float)
        weights = part["weights"][key]
        used += int(inside.sum())
        points.append(x.sum() / inside.sum())
        with np.errstate(divide="ignore", invalid="ignore"):
            draws.append((weights @ x) / (weights @ inside))
    result.update(mean=float(np.mean(points)), n=used)
    means = np.mean(draws, axis=0)
    if not np.isfinite(means).all():  # a resample without any root of a stratum has no value
        return {**result, "status": "mean only, interval undefined"}
    low, high = np.quantile(means, [tail, 1 - tail])
    return {**result, "low": float(low), "high": float(high)}


# ---- scoring

COMPARATORS = ("always_immediate", "first_checkpoint", "random_call", "static_single")
# Differences, which are 0 for an empty root because no choice was possible.
DIFFERENCES = {
    "e4_h2": ("accuracy", "immediate_cost", "regret_terminal", "regret_immediate", "prefix_rule", "transfer"),
    "e4_h1": ("accuracy", "gap_to_best_arm",
              *(f"{name}_{unit}" for name in COMPARATORS for unit in ("loss", "accuracy")))}
CONDITIONAL = {"e4_h2": ("eligible", "raw", "best_rate_differs"), "e4_h1": ("eligible", "raw")}


def _pair_row(reference, policy):
    """D = L_R - L_P of one root in the forms of section 5; accuracy is signed so that positive favours P."""
    (loss_r, acc_r), (loss_p, acc_p) = score(reference, "terminal"), score(policy, "terminal")
    fail_r, fail_p = bool(reference["failure"]), bool(policy["failure"])
    d = loss_r - loss_p
    return {"loss": d, "loss_core": 0.0 if fail_r != fail_p else d, "eligible": d, "accuracy": acc_p - acc_r,
            "raw": None if fail_r or fail_p else d,
            "k_minus": fail_p and not fail_r, "k_plus": fail_r and not fail_p}


def _q2_row(bundle, view):
    c, outs = view["checkpoint"], [view["actions"][str(a)] for a in range(3)]
    p, z = build_inputs(view, c)
    a_I, a_T = (recommend(bundle["q2"][str(c)], t, p, z) for t in TARGETS)
    b_I, b_T = (recommend(bundle["q2_transfer"][str(c)], t, p, z) for t in TARGETS)
    rule = bundle["prefix_rule"][str(c)][str(p)]
    now, end = ([score(o, t, c)[0] for o in outs] for t in TARGETS)
    choices = {"terminal": a_T, "immediate": a_I, "prefix_rule": rule,
               "transfer_terminal": b_T, "transfer_immediate": b_I}
    return {**_pair_row(outs[a_I], outs[a_T]), "immediate_cost": now[a_T] - now[a_I],
            "regret_terminal": end[a_T] - min(end), "regret_immediate": end[a_I] - min(end),
            "prefix_rule": end[rule] - end[a_T], "transfer": end[b_I] - end[b_T],
            "best_rate_differs": float(now.index(min(now)) != end.index(min(end))),
            "same_choice": a_I == a_T, "choices": choices, "outs": {k: [outs[a]] for k, a in choices.items()}}


def _q1_row(bundle, view):
    arms, kev, static = view["arms"], kev_arm(bundle, view), bundle["static"][str(view["p"])]
    choices = {"kev": kev, "static": static, "always_immediate": "N", "first_checkpoint": "C3",
               "static_single": bundle["static_single"]}
    outs = {k: [arms[a]] for k, a in choices.items()}
    outs["random_call"] = [arms[f"C{c}"] for c in CALLS]
    loss, accuracy = score(arms[kev], "terminal")
    row = {**_pair_row(arms[static], arms[kev]), "same_choice": kev == static, "choices": choices, "outs": outs,
           "gap_to_best_arm": loss - min(score(arms[a], "terminal")[0] for a in ARMS)}
    for name in COMPARATORS:
        scores = [score(o, "terminal") for o in outs[name]]
        row[f"{name}_loss"] = math.fsum(s[0] for s in scores) / len(scores) - loss
        row[f"{name}_accuracy"] = accuracy - math.fsum(s[1] for s in scores) / len(scores)
    return row


def _root_counts(roster, statuses):
    """Counts per cell; a planned root without a status counts as missing."""
    table = {}
    for e in roster["entries"]:
        cell = table.setdefault(e["set"], {}).setdefault(
            _stratum(e), dict.fromkeys(("planned", "skipped", "complete", "empty", "missing"), 0))
        state = statuses.get(f"{e['set']}/{e['slot']}", "missing")
        _need(state in ("complete", "empty", "missing"), "unknown root status")
        cell["planned"] += 1
        cell[state] += 1
    for s in roster["skipped"]:
        p, c = _cell(s["set"], s["slot"])
        table[s["set"]][_stratum({"p": p, "checkpoint": c})]["skipped"] += 1
    return table


def _endpoint_tables(rows):
    """Failure-assigned and raw endpoints per policy in separate tables, and divergences by trigger."""
    def means(pairs):
        n = len(pairs)
        return {"loss": math.fsum(x[0] for x in pairs) / n if n else None,
                "accuracy": math.fsum(x[1] for x in pairs) / n if n else None, "branches": n}
    assigned, raw, divergences = {}, {}, {}
    for policy in rows[0]["outs"] if rows else ():
        outs = [o for r in rows for o in r["outs"][policy]]
        assigned[policy] = means([score(o, "terminal") for o in outs])
        raw[policy] = means([(o["terminal"], o["accuracy"]) for o in outs if not o["failure"]])
        divergences[policy] = dict(Counter(o["failure"]["trigger"] for o in outs if o["failure"]))
    return {"failure_assigned": assigned, "raw": raw, "divergences": divergences}


def _primary(part, effect, counts, breach):
    rows = [r for group in part["rows"].values() for r in group]
    n = sum(cell["planned"] for cell in counts.values())
    missing = sum(cell["missing"] for cell in counts.values())
    nominal = _estimate(part, "loss", NOMINAL_TAIL)
    k_minus, k_plus = (sum(r.get(k, False) for r in rows) for k in ("k_minus", "k_plus"))
    mean = nominal["mean"]
    notes = (("incomplete and descriptive", missing), ("descriptive, blindness not established", breach),
             ("unavailable, n = 0", mean is None))
    label = "; ".join(text for text, applies in notes if applies) or "complete"
    result = {"label": label, "minimum_effect": effect, "n_planned": n, "nominal": nominal,
              "sign": None if mean is None else "positive" if mean > 0 else "negative" if mean < 0 else "zero",
              "k_minus": k_minus, "k_plus": k_plus}
    if label != "complete":  # neither a value for a missing root nor a smaller n is allowed
        return {**result, **dict.fromkeys(("core", "u_minus", "u_plus", "sensitivity", "nominal_line",
                                           "decision_line"), "unavailable")}
    core = _estimate(part, "loss_core", SENSITIVITY_TAIL)
    low, high = sensitivity_interval(core["low"], core["high"], k_minus, k_plus, n)
    nominal_line, line = reading_line(nominal["low"], nominal["high"], effect), reading_line(low, high, effect)
    return {**result, "core": core, "u_minus": failure_allowance(k_minus, n),
            "u_plus": failure_allowance(k_plus, n), "sensitivity": {"low": low, "high": high},
            "nominal_line": {"line": nominal_line[0], "text": nominal_line[1], "label": "nominal, descriptive"},
            "decision_line": {"line": line[0], "text": line[1],
                              "label": "descriptive, no claim" if line[0] == 5 else "may be stated"}}


def _score_part(name, effect, make_row, bundle, views, roster, statuses, counts, breach):
    by_slot = {v["slot"]: v for v in views}
    _need(len(by_slot) == len(views), f"{name}: a slot appears twice")
    rows, failed = {key: [] for key in counts}, []
    for e in roster["entries"]:
        if e["set"] != name:
            continue
        label = f"{name}/{e['slot']}"
        state, view = statuses.get(label, "missing"), by_slot.pop(e["slot"], None)
        _need((view is None) == (state == "missing"), f"{label}: status and view disagree")
        if view is None:
            continue
        _need((view["set"], view["root"], view["p"], view.get("checkpoint"), view["empty"])
              == (name, e["root"], e["p"], e["checkpoint"], state == "empty"), f"{label}: view and roster differ")
        if view["empty"]:
            rows[_stratum(e)].append(dict.fromkeys(("loss", "loss_core", *DIFFERENCES[name]), 0.0))
            continue
        rows[_stratum(e)].append(make_row(bundle, view))
        for branch, out in view["actions" if view["kind"] == "fork" else "arms"].items():
            if out["failure"] and branch not in view.get("refers_to_N", ()):
                failed.append({"slot": e["slot"], "branch": branch, "immediate": out["immediate"],
                               **out["failure"]})
    _need(not by_slot, f"{name}: view outside the roster")
    index = bootstrap_roots({key: len(group) for key, group in rows.items()})
    part = {"rows": rows, "weights": {key: _multiplicity(i) for key, i in index.items()},
            "observed": {key: cell["complete"] for key, cell in counts.items()}}
    groups = {key: [key] for key in rows}
    for c in SETS[name]["checkpoints"] or ():
        groups[f"checkpoint_{c}"] = [key for key in rows if key.startswith(f"c{c}_")]
    for p in (0, 1):
        groups[f"prefix_{PREFIXES[p]}"] = [key for key in rows if key.endswith(f"p{p}")]
    chosen = {key: [r for r in group if "outs" in r] for key, group in rows.items()}
    eligible = [r for group in chosen.values() for r in group]
    return {"primary": _primary(part, effect, counts, breach),
            "by_group": {g: _estimate(part, "loss", SECONDARY_TAIL, keys) for g, keys in groups.items()},
            "secondary": {m: _estimate(part, m, SECONDARY_TAIL) for m in DIFFERENCES[name] + CONDITIONAL[name]},
            "secondary_label": "95%, unadjusted, descriptive", "roots": counts,
            "choices": {key: {k: dict(Counter(str(r["choices"][k]) for r in group)) for k in group[0]["choices"]}
                        if group else {} for key, group in chosen.items()},
            "same_choice": {"count": sum(r["same_choice"] for r in eligible), "of": len(eligible)},
            "endpoints": _endpoint_tables(eligible), "failed_branches": failed}


def score_e4(bundle, views_h2, views_h1, roster, statuses, *, breach=False):
    """The report on both held-out parts. Completeness is judged per part; a breach affects both."""
    counts = _root_counts(roster, statuses)
    pairs = ("q2", "q2_transfer", "q1")
    return {
        "schema": "paperc_sgd_dl_e4_score/v1", "breach": bool(breach),
        "q2": _score_part("e4_h2", MINIMUM_EFFECTS["q2"], _q2_row, bundle, views_h2, roster, statuses,
                          counts["e4_h2"], breach),
        "q1": _score_part("e4_h1", MINIMUM_EFFECTS["q1"], _q1_row, bundle, views_h1, roster, statuses,
                          counts["e4_h1"], breach),
        "roots": counts, "skipped": roster["skipped"],
        "capped_development_targets": {k: {c: fit["capped"] for c, fit in bundle[k].items()}
                                       for k in (*pairs, "trigger")},
        "trigger_regressions": {c: {"rows": fit["rows"], "by_prefix": fit["by_prefix"], "rank": fit["rank"]}
                                for c, fit in bundle["trigger"].items()},
        "frozen": {k: bundle[k] for k in (*pairs, "prefix_rule", "trigger", "static", "static_single")},
        "planned_units": estimate_e4_cost()["parts"],
        # Section 8 also asks for these; neither views nor statuses hold them.
        "from_records": ["claimed, prepared, interrupted and unstarted roots", "triggers of prefix failures",
                         "actual units", "continuation, session and breach records",
                         "reconciled GPU-h and CPU-h with the E4 tests and the matched suite on their own lines"]}
# ==== part B ====
# Durable records of E4, without torch. Used from the imports of part A:
# base64, hashlib, json, math, os, re, resource, signal, subprocess, time, Path.

ZERO_SHA = "0" * 64
LINE_LIMIT = 1 << 17
SEAL_BLOCK = 1 << 16  # every sealed text is padded to a multiple of this
TRACE_LOSS = "val"  # key of the raw validation loss in the trace of P.scientific_epoch
CALLS = (3, 6, 9)
SET_ORDER = ("e4_d1", "e4_d2", "e4_d3", "e4_h2", "e4_h1")
REQUIRED_ARMS = {"fork": ("0", "1", "2"), "arms": ("N", "C3", "C6", "C9")}
TEST_CPU_S, CPU_STOP_S, GPU_STOP_S = 540.0, 14040.0, 18000.0
FOLLOW = {None: ("claimed",), "claimed": ("prefix",), "prefix": ("prefix", "prefix_done", "empty"),
          "prefix_done": ("exposed",), "empty": ("receipt",), "recommended": ("exposed",),
          "exposed": ("branch",), "branch": ("branch", "records_done"),
          "records_done": ("receipt",), "receipt": ()}
PHASES = tuple(phase for phase in FOLLOW if phase)
BEFORE_EXPOSURE = ("claimed", "prefix", "prefix_done", "empty", "recommended")
SAFE_FILE = re.compile(r"\.?((claim|manifest|recommendation|receipt|prefix-\d+)\.json|checkpoint\.pt)(\.part)?"
                       r"|ledger\.jsonl")
STATUSES = ("planned", "claimed", "prepared", "complete", "empty", "interrupted", "missing", "unstarted")
CHARGE_KINDS = ("tests", "start", "engineering", "development", "held_out", "fits", "publication", "scoring")
FREEZE_KEYS = ("schema", "q2", "q2_transfer", "prefix_rule", "q1", "trigger", "static", "static_single",
               "roster_sha256", "code_sha256", "environment", "inputs", "bootstrap_seed",
               "minimum_effects", "public_key_sha256", "template_sha256")
SESSION_KEYS = ("id", "user", "start", "end", "commands")
NOT_BLIND = "descriptive, blindness not established"
RUNNER_ENDED = {"ended": True, "gpu_free": True}


def _bneed(ok, reason):
    from r1.c3 import sgd_dl_pilot as P
    P.require(bool(ok), reason)


def _bjson(value):
    from r1.c3 import sgd_dl_pilot as P
    raw = P.encode(value)
    return (raw if isinstance(raw, bytes) else raw.encode()).rstrip(b"\n")


def _bsha(raw):
    return hashlib.sha256(raw).hexdigest()


def _bread(path):
    path = Path(path)
    _bneed(path.is_file() and not path.is_symlink(), f"no file {path.name}")
    return path.read_bytes()


def _bload(path):
    return json.loads(_bread(path))


def _bfinite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _bplain(value):
    if isinstance(value, dict):
        return {str(k): _bplain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_bplain(v) for v in value]
    return None if isinstance(value, float) and not math.isfinite(value) else value


# ---- files and ledgers

def sync_folder(path):
    handle = os.open(path, os.O_RDONLY)
    try:
        os.fsync(handle)
    finally:
        os.close(handle)


def new_folder(path):
    path = Path(path)
    _bneed(not path.exists(), f"folder {path.name} exists already")
    for item in reversed([p for p in (path, *path.parents) if not p.exists()]):
        os.mkdir(item)
        sync_folder(item.parent)


def write_once(path, raw, stale=False):
    """Atomic and exclusive. A left-over .part file is evidence of a kill; only run files replace it."""
    path = Path(path)
    part = path.with_name(f".{path.name}.part")
    if stale and part.exists() and not path.exists():
        os.unlink(part)
    _bneed(not path.exists() and not part.exists(), f"{path.name} exists already")
    with open(part, "xb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    os.link(part, path)  # link, unlike rename, never replaces a file
    os.unlink(part)
    sync_folder(path.parent)
    _bneed(path.read_bytes() == raw, f"{path.name} was not read back")
    return _bsha(raw)


def _bentry(line):
    try:
        value = json.loads(line)
        rest = {k: v for k, v in value.items() if k != "sha256"}
        return value if value["sha256"] == _bsha(_bjson(rest)) else None
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def _bline(n, prev, phase, body, tag):
    value = {**tag, "n": n, "prev": prev, "phase": phase, "body": body}
    value["sha256"] = _bsha(_bjson(value))
    return value, _bjson(value) + b"\n"


def _bcontinue(entries, raw):
    """Verify further complete lines after `entries`."""
    more, bad = _bscan(raw[:-1], entries)
    _bneed(not bad, "the ledger chain is broken")
    return more


def _bscan(raw, before=()):
    entries, prev, bad = list(before), before[-1]["sha256"] if before else ZERO_SHA, []
    for line in raw.split(b"\n"):
        value = _bentry(line)
        if value is None or value.get("prev") != prev or value.get("n") != len(entries):
            bad.append(line)
            continue
        if bad:
            _bneed(value["phase"] == "torn" and len(bad) == 1
                   and value["body"]["sha256"] == _bsha(bad[0]), "the ledger chain is broken")
            bad = []
        entries.append(value)
        prev = value["sha256"]
    return entries, bad


def read_ledger(path):
    """Read and verify the whole chain."""
    raw = _bread(path)
    _bneed(raw.endswith(b"\n"), "the ledger is empty or torn")
    entries, bad = _bscan(raw[:-1])
    _bneed(entries and not bad, "the ledger chain is broken")
    return entries


def _btail(path):
    with open(path, "rb") as handle:
        size = handle.seek(0, 2)
        handle.seek(max(0, size - LINE_LIMIT))
        raw = handle.read()
    _bneed(raw.endswith(b"\n"), "the ledger is empty or torn")
    value = _bentry(raw[:-1].rpartition(b"\n")[2])
    _bneed(value is not None, "the last ledger entry is damaged")
    return value


def _bextend(path, raw):
    fresh = not path.exists()
    with open(path, "ab") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    if fresh:
        sync_folder(path.parent)


def append_ledger(path, phase, body, tag=None):
    path = Path(path)
    last = _btail(path) if path.exists() else {"n": -1, "sha256": ZERO_SHA}
    value, line = _bline(last["n"] + 1, last["sha256"], phase, body, tag or {})
    _bneed(len(line) < LINE_LIMIT, "the ledger entry is too long")
    _bextend(path, line)
    _bneed(_btail(path)["sha256"] == value["sha256"], "the ledger entry was not read back")
    return value


_RUNS = {}  # path -> (bytes read, entries): a long run would otherwise verify the whole chain for every root


def read_run(out, fresh=False):
    """The ledger of the run. Only lines added since the last call are parsed, unless `fresh`."""
    path = Path(out) / "run.jsonl"
    if not path.exists():
        return []
    size, entries = (0, []) if fresh else _RUNS.get(str(path), (0, []))
    if path.stat().st_size < size:
        size, entries = 0, []
    with open(path, "rb") as handle:
        handle.seek(size)
        raw = handle.read()
    if raw:
        _bneed(raw.endswith(b"\n"), "the ledger is empty or torn")
        entries = _bcontinue(entries, raw)
        _RUNS[str(path)] = (size + len(raw), entries)
    _bneed(entries, "the ledger is empty or torn")
    return list(entries)


def enter_run(out, phase, body, tag=None):
    return append_ledger(Path(out) / "run.jsonl", phase, body, tag)


def mend_run_ledger(out):
    """Keep a line torn by a kill and mark it by digest, so that the other roots can continue.
    The root that was writing stays ahead in its own ledger and therefore counts as exposed."""
    path = Path(out) / "run.jsonl"
    raw = _bread(path)
    if raw.endswith(b"\n"):
        return False
    entries, bad = _bscan(raw)
    _bneed(len(bad) <= 1, "the ledger chain is broken")
    extra = b"\n"
    if bad:
        prev = entries[-1]["sha256"] if entries else ZERO_SHA
        extra += _bline(len(entries), prev, "torn", {"sha256": _bsha(bad[0])}, {})[1]
    _bextend(path, extra)
    read_ledger(path)
    return True


def _bwrite_run(out, name, phase, value):
    """A file of the run and its ledger entry; safe to repeat after a kill between the two."""
    path, raw = Path(out) / name, _bjson(value)
    if path.exists():
        _bneed(_bread(path) == raw, f"{name} exists with other content")
    else:
        write_once(path, raw, stale=True)
    body = {"sha256": _bsha(raw)}
    if not any(e["phase"] == phase and e["body"] == body for e in read_run(out)):
        enter_run(out, phase, body)
    return body["sha256"]


# ---- roots, phases, resources

def _btag(entry, attempt):
    return {"set": entry["set"], "slot": entry["slot"], "root": entry["root"], "attempt": attempt}


def root_folder(out, entry, attempt):
    return Path(out) / entry["set"] / f"{entry['slot']}-{entry['root']}" / f"attempt-{attempt}"


def _bheld(entry):
    return SETS[entry["set"]]["held_out"]


def required_arms(entry):
    kind = SETS[entry["set"]]["kind"]
    _bneed(kind in REQUIRED_ARMS, "an engineering root has no claim and no arms")
    return REQUIRED_ARMS[kind]


def prefix_end(entry):
    return entry["checkpoint"] or CALLS[0]


def first_epoch(entry, arm):
    return (int(arm[1:]) if arm[0] == "C" else prefix_end(entry)) + 1


def root_units(entry, prepared=False):
    branch = sum(entry["end"] - first_epoch(entry, arm) + 1 for arm in required_arms(entry))
    return branch + (0 if prepared else prefix_end(entry))


def _bsteps(entry):
    """Every planned epoch of a root in its fixed order."""
    return [("prefix", n) for n in range(1, prefix_end(entry) + 1)] + [
        (arm, n) for arm in required_arms(entry) for n in range(first_epoch(entry, arm), entry["end"] + 1)]


def _bstarted(own):
    return [(e["body"]["arm"], e["body"]["epoch"]) for e in own if e["phase"] in ("prefix", "branch")]


def _bown(run, entry, attempt=None):
    key = (entry["set"], entry["slot"], entry["root"])
    return [e for e in run if (e.get("set"), e.get("slot"), e.get("root")) == key
            and e["phase"] in PHASES and attempt in (None, e["attempt"])]


def _bsame(own, mine):
    short = [[(e["phase"], e["body"], e["attempt"]) for e in part] for part in (own, mine)]
    return bool(own) and short[0] == short[1]


def _bledger(out, entry, attempt):
    return read_ledger(root_folder(out, entry, attempt) / "ledger.jsonl")


def enter_phase(out, entry, attempt, phase, body):
    """First the ledger of the root, then the ledger of the run; both synced and read back."""
    path = root_folder(out, entry, attempt) / "ledger.jsonl"
    last = read_ledger(path)[-1]["phase"] if path.exists() else None
    allowed = FOLLOW[last]
    if entry["set"] == "e4_h2" and last == "prefix_done":
        allowed = ("recommended",)
    _bneed(phase in allowed, f"phase {phase} is not allowed after {last}")
    append_ledger(path, phase, body, _btag(entry, attempt))
    enter_run(out, phase, body, _btag(entry, attempt))


def _bopen_run(out):
    _bneed(not (Path(out) / "terminal.json").exists(), "the run has ended")


def _bcharge(charge):
    _bneed(set(charge) == {"part", "units", "cpu_s", "gpu_s", "kind"} and charge["kind"] in CHARGE_KINDS
           and isinstance(charge["units"], int) and all(
               _bfinite(charge[k]) and charge[k] >= 0 for k in ("units", "cpu_s", "gpu_s")),
           "the charge is not valid")
    return charge


def read_charges(run):
    return [e["body"] for e in run if e["phase"] in ("charge", "reconciled")]


def require_cpu_room(out, reserve_s):
    used = sum(c["cpu_s"] for c in read_charges(read_run(out)))
    _bneed(reserve_s >= 0 and used + reserve_s <= CPU_STOP_S, "the CPU stop of 3.90 h is reached")


def post_charge(out, charge):
    """The ledger never closes. A charge above the stop is recorded and its output is refused."""
    enter_run(out, "charge", _bcharge(charge))
    require_cpu_room(out, 0.0)


def enter_last_receipt(out, entries):
    """Ruling quality-e4-admission-r2, point 2: a kill between the synced final receipt of a root and its two
    ledger entries. Only the last root and attempt of the run are looked at. The receipt has to name exactly what
    the ledgers hold; it is never made or changed here. Whether the root is complete, verify_complete_root decides."""
    run = read_run(out)
    last = next((e for e in reversed(run) if e["phase"] in PHASES), None)
    if last is None or last["phase"] not in ("records_done", "empty"):
        return False
    attempt = last["attempt"]
    folder, mine = root_folder(out, last, attempt), _bown(run, last, attempt)
    path, part = folder / "receipt.json", folder / ".receipt.json.part"
    if not path.is_file():
        return False
    try:
        entry = next(e for e in entries if _btag(e, attempt) == _btag(last, attempt))
        raw, own = _bread(path), read_ledger(folder / "ledger.jsonl")
        receipt, phase = json.loads(raw), {e["phase"]: e["body"] for e in mine}
        body = {"receipt_sha256": _bsha(raw), "kind": "EMPTY" if last["phase"] == "empty" else "COMPLETE"}
        expected = {**_btag(entry, attempt), "kind": body["kind"], "seeds": entry["seeds"],
                    "path_rates": entry["path_rates"], "claim_sha256": phase["claimed"]["claim_sha256"],
                    ("planned_units" if _bheld(entry) else "units"): _bunits(mine),
                    "checkpoint_sha256": phase.get("prefix_done", {}).get("checkpoint_sha256"),
                    "exposure_sha256": phase.get("exposed", {}).get("exposure_sha256")}
        fits = (_bsha(_bread(folder / "claim.json")) == expected["claim_sha256"]
                and all(receipt[k] == v for k, v in expected.items())
                and (last["phase"] == "empty"
                     or phase["records_done"]["files_sha256"] == _bsha(_bjson(receipt["files"]))))
    except (ValueError, OSError, KeyError, TypeError, StopIteration):
        return False
    both = _bsame(own, mine)
    if not fits or not (both or (own[-1]["phase"] == "receipt" and own[-1]["body"] == body
                                 and _bsame(own[:-1], mine))):
        return False
    if part.exists() and part.samefile(path):
        os.unlink(part)  # the second name of the whole file, left between link and unlink
    sync_folder(folder)
    if both:
        enter_phase(out, entry, attempt, "receipt", body)
    else:
        enter_run(out, "receipt", body, _btag(entry, attempt))
    return True


def reconcile_attempt(out, entry, charge):
    run = read_run(out)
    started = sum(e["phase"] in ("prefix", "branch") for e in _bown(run, entry, 1))
    _bneed(_bcharge(charge)["units"] == started, "the units of the first attempt do not match the ledger")
    _bneed(not _breconciled(run, entry), "the first attempt is reconciled already")
    enter_run(out, "reconciled", charge, _btag(entry, 1))


def _breconciled(run, entry):
    tag = _btag(entry, 1)
    return any(e["phase"] == "reconciled" and all(e.get(k) == v for k, v in tag.items()) for e in run)


def started_units(run):
    """Every started epoch per set, with interrupted and repeated ones. A held-out set counts the epochs of
    the planned layout: an upper bound until the seal is opened, when load_views gives the real number."""
    count = {}
    for e in run:
        if e["phase"] in ("prefix", "branch", "engineering"):
            name = "e4_eng" if e["phase"] == "engineering" else e["set"]
            count[name] = count.get(name, 0) + 1
    return count


def open_lease(out, lease, digests, now):
    _bneed(not any(e["phase"] == "lease" for e in read_run(out)), "the GPU clock never restarts")
    _bneed(lease and {"code", "input", "design"} <= set(digests), "the lease record is not complete")
    enter_run(out, "lease", {"lease": lease, "digests": digests, "time": now})


def release_lease(out, now):
    enter_run(out, "released", {"time": now})


def gpu_clock(run, now):
    start = [e["body"]["time"] for e in run if e["phase"] == "lease"]
    _bneed(start, "there is no lease")
    end = ([e["body"]["time"] for e in run if e["phase"] == "released"] or [now])[0]
    _bneed(end >= start[0], "the clock runs backwards")
    return end - start[0]


def require_gpu_time(out, now):
    _bneed(gpu_clock(read_run(out), now) < GPU_STOP_S, "the GPU stop of 18,000 s is reached")


def tests_cpu_used(ledger):
    entries = read_ledger(ledger) if Path(ledger).exists() else []
    ends = {e["body"]["start"]: e["body"]["cpu_s"] for e in entries if e["phase"] == "tests_end"}
    # a killed run has no end; its whole reservation counts
    return sum(ends.get(e["n"], e["body"]["reserve_s"]) for e in entries if e["phase"] == "tests_start")


def _btree_cpu(pid):
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        return sum(map(int, fields[11:15])) / os.sysconf("SC_CLK_TCK")
    except (OSError, IndexError):
        return 0.0


def run_counted_tests(ledger, command, reserve_s):
    _bneed(reserve_s > 0 and tests_cpu_used(ledger) + reserve_s <= TEST_CPU_S,
           "the 540 CPU seconds of the E4 tests do not cover this run")
    start = append_ledger(ledger, "tests_start", {"reserve_s": float(reserve_s)})
    before, cap = resource.getrusage(resource.RUSAGE_CHILDREN), math.ceil(reserve_s)
    child = subprocess.Popen(command, start_new_session=True, preexec_fn=lambda: resource.setrlimit(
        resource.RLIMIT_CPU, (cap, cap)))
    while child.poll() is None:
        if _btree_cpu(child.pid) > reserve_s:
            os.killpg(child.pid, signal.SIGKILL)
        time.sleep(0.1)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    spent = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    append_ledger(ledger, "tests_end", {"start": start["n"], "cpu_s": spent, "code": child.returncode})
    _bneed(tests_cpu_used(ledger) <= TEST_CPU_S, "the 540 CPU seconds of the E4 tests are used up")
    return child.returncode, spent


# ---- sealing

def _bseal(record, certificate):
    # the salt makes the digest of the sealed text useless for guessing, so it may stand in clear
    plain = _bjson({"salt": os.urandom(32).hex(), "record": record})
    plain += b" " * (-len(plain) % SEAL_BLOCK)  # JSON ignores the padding, the size shows nothing
    done = subprocess.run(["openssl", "cms", "-encrypt", "-binary", "-aes-256-gcm", "-outform", "DER",
                           "-recip", str(certificate)], input=plain, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL)
    _bneed(done.returncode == 0 and done.stdout, "sealing failed")
    return done.stdout, _bsha(plain)


def seal_record(path, record, certificate):
    raw, content = _bseal(record, certificate)
    return {"content": content, "stored": write_once(path, raw)}


def open_sealed(raw, key):
    """Return the record and the digest of the sealed text."""
    done = subprocess.run(["openssl", "cms", "-decrypt", "-binary", "-inform", "DER", "-inkey", str(key)],
                          input=raw, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    _bneed(done.returncode == 0, "the sealed record cannot be opened")
    try:
        value = json.loads(done.stdout)
    except ValueError:
        value = None
    _bneed(isinstance(value, dict) and set(value) == {"salt", "record"}
           and len(done.stdout) % SEAL_BLOCK == 0, "the sealed record is damaged")
    return value["record"], _bsha(done.stdout)


def _bcertificate(out, certificate):
    _bneed(certificate is not None, "a held-out record needs the public key")
    _bneed(_bsha(_bread(certificate)) == _bload(Path(out) / "freeze.json")["public_key_sha256"],
           "the certificate is not the frozen one")
    return certificate


def _bcover(out, record, certificate):
    """Seal for a held-out root. A second block would show that an epoch was run, so it is refused."""
    raw, content = _bseal(record, _bcertificate(out, certificate))
    _bneed(len(raw) < 2 * SEAL_BLOCK, "a sealed text does not fit into one block")
    return raw, content


# ---- published digests: design, freeze, lock

def _bpublished(kind, data, receipt):
    _bneed(receipt is not None, f"no valid {kind} receipt")
    value, sha = _bload(receipt), _bsha(_bread(data))
    _bneed(isinstance(value, dict) and value.get("kind") == kind and value.get("sha256") == sha
           and value.get("branch") == "coord/compute", f"no valid {kind} receipt")
    return sha


def require_design_receipt(design, receipt):
    return _bpublished("design", design, receipt)


def write_freeze(out, bundle):
    _bneed(set(bundle) == set(FREEZE_KEYS) and bundle["schema"] == "paperc_sgd_dl_e4_freeze/v1",
           "the bundle is not complete")
    return _bwrite_run(out, "freeze.json", "freeze", bundle)


def require_freeze_receipt(out, receipt):
    return _bpublished("freeze", Path(out) / "freeze.json", receipt)


def check_lock(value, slots):
    fields = {"READY": {"checkpoint_sha256", "recommendations"}, "EMPTY": {"receipt_sha256"},
              "MISSING": {"reason"}}
    rows = value["entries"]
    _bneed(len(slots) == len(set(slots)) == SETS["e4_h2"]["count"]
           and sorted(r["slot"] for r in rows) == sorted(slots), "the lock needs one entry for each slot")
    _bneed(all(r["status"] in fields and set(r) == {"slot", "root", "status"} | fields[r["status"]]
               for r in rows), "a lock entry is not complete")


def lock_predictions(out, roster, freeze_receipt):
    """Called between roots, after the last H2 prefix."""
    frozen, run, rows = require_freeze_receipt(out, freeze_receipt), read_run(out), []
    entries = sorted((e for e in roster["entries"] if e["set"] == "e4_h2"), key=lambda e: e["slot"])
    for entry in entries:
        found = root_status(out, entry, run, RUNNER_ENDED)
        folder = root_folder(out, entry, found["attempt"])
        row = {"slot": entry["slot"], "root": entry["root"]}
        if found["status"] == "prepared":
            _bneed(not found["mismatch"], "a prepared root has another digest")
            row.update(status="READY", checkpoint_sha256=_bload(folder / "manifest.json")["checkpoint_sha256"],
                       recommendations=_bload(folder / "recommendation.json")["recommendations"])
        elif found["status"] == "empty":
            row.update(status="EMPTY", receipt_sha256=_bsha(_bread(folder / "receipt.json")))
        else:
            _bneed(found["status"] == "missing", f"a root is {found['status']} before the lock")
            row.update(status="MISSING", reason=found["reason"])
        rows.append(row)
    value = {"schema": "paperc_sgd_dl_e4_lock/v1", "freeze_sha256": frozen, "entries": rows}
    check_lock(value, [e["slot"] for e in entries])
    return _bwrite_run(out, "lock.json", "lock", value)


def require_lock_receipt(out, receipt):
    _bpublished("lock", Path(out) / "lock.json", receipt)
    value = _bload(Path(out) / "lock.json")
    check_lock(value, [r["slot"] for r in value["entries"]])
    return value


# ---- the life of a root

def _bclaim(entry):
    return _bjson({"schema": "paperc_sgd_dl_e4_claim/v1", "reservation": entry})


def claim_root(out, entry, attempt=1, runner=None, freeze_receipt=None):
    _bopen_run(out)
    required_arms(entry)
    _bneed(attempt in (1, 2), "a root restarts at most once")
    if _bheld(entry):
        require_freeze_receipt(out, freeze_receipt)
    folder, run, raw = root_folder(out, entry, attempt), read_run(out), _bclaim(entry)
    if attempt == 1:
        taken = any(e.get("set") == entry["set"] and (e["slot"] == entry["slot"] or e["root"] == entry["root"])
                    for e in run)
        _bneed(not taken and not folder.parent.exists(), "the root is claimed already")
    else:
        found = root_status(out, entry, run, runner)
        _bneed(found["status"] == "interrupted", f"restart refused: {found['status']}")
        _bneed(_bread(folder.parent / "attempt-1" / "claim.json") == raw,
               "STOP: restart with a changed reservation")
        _bneed(_breconciled(run, entry), "restart refused: charges are not reconciled")
    new_folder(folder)
    enter_phase(out, entry, attempt, "claimed", {"claim_sha256": write_once(folder / "claim.json", raw)})


def _brecord(entry, attempt, arm, epoch, trace, failure, accuracy, units, run=True):
    _bneed(run or (_bheld(entry) and trace is None and failure is None and accuracy is None),
           "only a held-out root records an epoch that was not run, and without any outcome")
    value = _bplain({**_btag(entry, attempt), "arm": arm, "epoch": epoch, "trace": trace,
                     "failure": failure, "accuracy": accuracy, "units": units if run else 0})
    if _bheld(entry):
        value["run"] = bool(run)
    _bneed(failure is None or (set(failure) == {"epoch", "trigger", "loss"} and failure["epoch"] == epoch
                               and isinstance(failure["trigger"], str) and failure["trigger"]),
           "the failure is not complete")
    if run:
        _bloss(value)
    return value


def _bloss(record):
    loss = record["trace"].get(TRACE_LOSS)
    _bneed(record["failure"] or (_bfinite(loss) and _bfinite(record["accuracy"])),
           "an epoch without failure needs its loss and accuracy")
    return loss


def begin_epoch(out, entry, attempt, arm, epoch):
    """Count the epoch before it starts. A branch epoch needs the exposure and, in H1, its decisions."""
    _bopen_run(out)
    own = _bledger(out, entry, attempt)
    phase = "prefix" if arm == "prefix" else "branch"
    _bneed(phase == "prefix" or arm in required_arms(entry), "unknown arm")
    done = [e["body"]["epoch"] for e in own if e["phase"] == phase and e["body"]["arm"] == arm]
    first, last = (1, prefix_end(entry)) if phase == "prefix" else (first_epoch(entry, arm), entry["end"])
    _bneed(epoch == (done[-1] + 1 if done else first) and epoch <= last, "the epoch is out of order")
    body = {"arm": arm, "epoch": epoch}
    if phase == "branch" and entry["set"] == "e4_h1":
        body["decisions"] = _bhead(read_decisions(root_folder(out, entry, attempt)))
        _bneed(body["decisions"]["n"] >= _bgoverning(arm, epoch), "the epoch has no recorded decision")
    enter_phase(out, entry, attempt, phase, body)


def write_prefix(out, entry, attempt, epoch, state_sha256, order_sha256, trace=None, accuracy=None, units=1,
                 failure=None, certificate=None, run=True):
    """Epoch 0 holds the initial state and the fingerprints of all orders. A held-out root gets every epoch
    up to the checkpoint, also the failed one and, with run=False, those after it; each with its planned
    order digest. The failed epoch of a development root is never written here: close_empty_root takes it."""
    folder, last = root_folder(out, entry, attempt), _bledger(out, entry, attempt)[-1]
    _bneed(last["phase"] == ("prefix" if epoch else "claimed") and last["body"].get("epoch", 0) == epoch,
           "the prefix record has no started epoch")
    held, real = _bheld(entry), run and failure is None
    _bneed(real or (held and epoch), "close_empty_root takes the failed epoch of a development root")
    _bneed(not held or (order_sha256 and (not real or re.fullmatch("[0-9a-f]{64}", str(state_sha256)))),
           "a held-out prefix record needs its digests in the common form")
    record = _brecord(entry, attempt, "prefix", epoch, trace, failure, accuracy, units, run) if epoch else None
    earlier = root_folder(out, entry, 1) / f"prefix-{epoch}.json"
    old = _bload(earlier) if attempt == 2 and earlier.exists() else None
    if not real:  # a second salt would differ from the first attempt and so show where the failure was
        record["state_salt"] = None if old else os.urandom(32).hex()
        state_sha256 = old["state_sha256"] if old else _bsha(record["state_salt"].encode())
    value = {"epoch": epoch, "state_sha256": state_sha256, "order_sha256": order_sha256}
    if held and epoch:
        raw, value["content"] = _bcover(out, record, certificate)
        value["sealed"] = base64.b64encode(raw).decode()
    else:
        value["record"] = record
    if old:
        _bneed(old["state_sha256"] == state_sha256, "STOP: the restart has another state")
        _bneed(_bjson(old["order_sha256"]) == _bjson(order_sha256), "STOP: the restart has another order")
    return write_once(folder / f"prefix-{epoch}.json", _bjson(value))


def _bprefix(folder, last):
    return {f"prefix-{n}.json": _bsha(_bread(folder / f"prefix-{n}.json")) for n in range(last + 1)}


def _bsealed_prefix(entry, folder):
    """Binds all prefix files of an empty held-out root in its ledger."""
    return {"prefix_sha256": _bsha(_bjson(_bprefix(folder, prefix_end(entry))))}


def _bcheck_prefix(entry, attempt, folder, key, failure):
    """After opening: run epochs up to the failure or the checkpoint, then only epochs that were not run."""
    last = failure["epoch"] if failure else prefix_end(entry)
    for n in range(1, prefix_end(entry) + 1):
        value = _bload(folder / f"prefix-{n}.json")
        record, content = open_sealed(base64.b64decode(value["sealed"]), key)
        tag = {**_btag(entry, attempt), "arm": "prefix", "epoch": n, "run": n <= last,
               "failure": failure if n == last else None}
        good = (content == value["content"] and value["epoch"] == n
                and all(record[k] == v for k, v in tag.items()))
        if good and failure and n >= last:
            salt = record["state_salt"]  # None: the restart kept the digest of the first attempt
            good = (salt or attempt == 2) and value["state_sha256"] == (
                _bsha(salt.encode()) if salt
                else _bload(folder.parent / "attempt-1" / f"prefix-{n}.json")["state_sha256"])
        _bneed(good, "the content of a prefix record differs")


def finish_prefix(out, entry, attempt, checkpoint, state_sha256, orders, z):
    """checkpoint: the bytes of checkpoint.pt; orders: fingerprints of the remaining epochs."""
    folder, last = root_folder(out, entry, attempt), _bledger(out, entry, attempt)[-1]
    c = prefix_end(entry)
    _bneed(last["phase"] == "prefix" and last["body"]["epoch"] == c and _bfinite(z),
           "the prefix is not finished")
    value = {"epoch": c, "state_sha256": state_sha256, "order_sha256": orders, "z": z,
             "prefix": _bprefix(folder, c)}
    _bneed(_bload(folder / f"prefix-{c}.json")["state_sha256"] == state_sha256, "the checkpoint state differs")
    value["checkpoint_sha256"] = write_once(folder / "checkpoint.pt", checkpoint)
    sha = write_once(folder / "manifest.json", _bjson(value))
    enter_phase(out, entry, attempt, "prefix_done",
                {"manifest_sha256": sha, "checkpoint_sha256": value["checkpoint_sha256"]})


def record_recommendation(out, entry, attempt, recommendations, freeze_receipt):
    folder, frozen = root_folder(out, entry, attempt), require_freeze_receipt(out, freeze_receipt)
    _bneed(entry["set"] == "e4_h2" and set(recommendations) == {"q2", "q2_transfer", "prefix_rule"},
           "the recommendations are not complete")
    _bneed(_bledger(out, entry, attempt)[-1]["phase"] == "prefix_done", "the root has no checkpoint")
    sha = write_once(folder / "recommendation.json", _bjson({
        "freeze_sha256": frozen, "manifest_sha256": _bsha(_bread(folder / "manifest.json")),
        "recommendations": recommendations}))
    enter_phase(out, entry, attempt, "recommended", {"recommendation_sha256": sha})


def _bstart(folder, own, entry):
    """Check claim, checkpoint and recommendation against the ledger; return the manifest."""
    phase = {e["phase"]: e["body"] for e in own}
    raw = _bread(folder / "claim.json")
    _bneed(raw == _bclaim(entry) and _bsha(raw) == phase["claimed"]["claim_sha256"], "the claim differs")
    raw = _bread(folder / "manifest.json")
    _bneed(_bsha(raw) == phase.get("prefix_done", {}).get("manifest_sha256"), "the manifest differs")
    manifest = json.loads(raw)
    _bneed(_bsha(_bread(folder / "checkpoint.pt")) == manifest["checkpoint_sha256"], "the checkpoint differs")
    _bneed(manifest["epoch"] == prefix_end(entry)
           and _bprefix(folder, manifest["epoch"]) == manifest["prefix"], "a prefix record differs")
    if not _bheld(entry):
        _bneed({p.name for p in folder.glob("prefix-*.json")} == set(manifest["prefix"]), "a prefix record differs")
        for n in range(1, manifest["epoch"] + 1):
            val = _bload(folder / f"prefix-{n}.json")
            tag = {**_btag(entry, own[-1]["attempt"]), "arm": "prefix", "epoch": n, "failure": None}
            _bneed(val["epoch"] == n and isinstance(val.get("record"), dict)
                   and all(val["record"].get(k) == v for k, v in tag.items()), "a prefix record differs")
    if entry["set"] == "e4_h2":
        _bneed(_bsha(_bread(folder / "recommendation.json"))
               == phase.get("recommended", {}).get("recommendation_sha256"), "the recommendation differs")
    return manifest


def record_exposure(out, entry, attempt, spent, freeze_receipt=None, lock_receipt=None):
    """spent: {"cpu_s", "gpu_s"} so far. After this record there is no retry of any kind."""
    _bopen_run(out)
    folder, own = root_folder(out, entry, attempt), _bledger(out, entry, attempt)
    _bneed(own[-1]["phase"] == ("recommended" if entry["set"] == "e4_h2" else "prefix_done"),
           "the root is not ready for exposure")
    manifest = _bstart(folder, own, entry)
    if _bheld(entry):
        require_freeze_receipt(out, freeze_receipt)
    if entry["set"] == "e4_h2":
        rows = require_lock_receipt(out, lock_receipt)["entries"]
        _bneed(any(r["slot"] == entry["slot"] and r["root"] == entry["root"] and r["status"] == "READY"
                   and r["checkpoint_sha256"] == manifest["checkpoint_sha256"] for r in rows),
               "the lock does not hold this root")
    sha = write_once(folder / "exposure.json", _bjson({
        "schema": "paperc_sgd_dl_e4_exposure/v1", **_btag(entry, attempt),
        "claim_sha256": own[0]["body"]["claim_sha256"], "seeds": entry["seeds"],
        "path_rates": entry["path_rates"], "state_sha256": manifest["state_sha256"],
        "order_sha256": manifest["order_sha256"], "units": _bunits(own), "charges": spent}))
    enter_phase(out, entry, attempt, "exposed", {"exposure_sha256": sha})
    return sha


def _bunits(own):
    return sum(e["phase"] in ("prefix", "branch") for e in own)


def prove_no_exposure(out, entry, attempt, runner, run=None):
    """The four points of the request; anything unclear counts as exposed."""
    folder, reasons, phase = root_folder(out, entry, attempt), [], None
    if any((runner or {}).get(k) is not True for k in ("ended", "gpu_free")):
        reasons.append("the runner may still hold the GPU")
    try:
        own = _bledger(out, entry, attempt)
        _bneed(_bsame(own, _bown(read_run(out) if run is None else run, entry, attempt)),
               "the ledgers disagree")
        phase = own[-1]["phase"]
        _bneed(phase in BEFORE_EXPOSURE, "the last phase is not before exposure")
    except ValueError as error:
        reasons.append(str(error))
    names = [p.relative_to(folder).as_posix() for p in folder.rglob("*")] if folder.exists() else []
    if not names or not all(SAFE_FILE.fullmatch(name) for name in names):
        reasons.append("the folder is missing or holds a file of the exposed part")
    return {**_btag(entry, attempt), "proved": not reasons, "phase": phase, "reasons": reasons}


# ---- decisions of H1

def read_decisions(folder):
    path = Path(folder) / "decisions.sealed"
    return read_ledger(path) if path.exists() else []


def _bhead(chain):
    return {"n": len(chain), "sha256": chain[-1]["sha256"] if chain else ZERO_SHA}


def _bgoverning(arm, epoch):
    return sum(c < epoch and (arm == "N" or c <= int(arm[1:])) for c in CALLS)


def append_decision(out, entry, attempt, checkpoint, decision, certificate):
    folder, own = root_folder(out, entry, attempt), _bledger(out, entry, attempt)
    _bneed(entry["set"] == "e4_h1" and own[-1]["phase"] in ("exposed", "branch"),
           "a decision needs an exposed H1 root")
    chain = read_decisions(folder)
    _bneed(len(chain) < 3 and checkpoint == CALLS[len(chain)], "the decision is out of order")
    done = [e["body"]["epoch"] for e in own if e["phase"] == "branch" and e["body"]["arm"] == "N"]
    _bneed((done or [CALLS[0]])[-1] == checkpoint, "the decision does not precede its epoch")
    _bneed(not done or (folder / _bname(entry, "N", checkpoint)).exists(), "the epoch has no record")
    if decision is None:  # the no-call path never got here; only the sealed text says so
        _bneed(checkpoint != CALLS[0], "the first call point is always reached")
        decision = {"z": None, "reached": False}
    else:
        _bneed(_bfinite(decision.get("z")), "the decision has no state")
    raw, content = _bcover(out, decision, certificate)
    append_ledger(folder / "decisions.sealed", "decision", {
        "checkpoint": checkpoint, "content": content, "sealed": base64.b64encode(raw).decode()})


def check_decisions(out, entry, attempt):
    """Each governed epoch carries the chain head it saw, in the ledger, before it started."""
    chain = read_decisions(root_folder(out, entry, attempt))
    _bneed([e["body"]["checkpoint"] for e in chain] == list(CALLS[:len(chain)]), "the H1 chain is not in order")
    for e in _bledger(out, entry, attempt):
        if e["phase"] == "branch":
            head = e["body"]["decisions"]
            _bneed(head["n"] >= _bgoverning(e["body"]["arm"], e["body"]["epoch"])
                   and head == _bhead(chain[:head["n"]]), "a decision does not precede its epoch")
    return chain


# ---- branch records and receipts

def _bname(entry, arm, epoch):
    return f"{arm}/epoch-{epoch}.{'sealed' if _bheld(entry) else 'json'}"


def write_branch(out, entry, attempt, arm, epoch, trace, failure, accuracy, certificate=None, units=1,
                 run=True):
    """Store one epoch and return its row for write_final_receipt; the row stays in memory. A held-out
    root gets every planned epoch; one that was not run has run=False and no trace, failure or accuracy."""
    last = _bledger(out, entry, attempt)[-1]
    _bneed(last["phase"] == "branch" and (last["body"]["arm"], last["body"]["epoch"]) == (arm, epoch),
           "the record has no started epoch")
    record = _brecord(entry, attempt, arm, epoch, trace, failure, accuracy, units, run)
    path = root_folder(out, entry, attempt) / _bname(entry, arm, epoch)
    if _bheld(entry):
        raw, content = _bcover(out, record, certificate)
    if not path.parent.exists():
        new_folder(path.parent)
    if _bheld(entry):
        row = {"content": content, "stored": write_once(path, raw)}
    else:
        sha = write_once(path, _bjson(record))
        row = {"content": sha, "stored": sha}
    return {"arm": arm, "epoch": epoch, "run": bool(run), "failure": record["failure"], **row}


def _barm_files(folder):
    return {p.relative_to(folder).as_posix(): _bsha(p.read_bytes()) for p in sorted(folder.glob("*/*"))}


def _bcheck_layout(entry, folder, own, receipt, chain, empty):
    """All that is visible of a held-out root follows from its set, checkpoint, attempt and status."""
    c, steps, h2 = prefix_end(entry), _bsteps(entry), entry["set"] == "e4_h2"
    phases = ["claimed"] + ["prefix"] * c
    names = {"claim.json", "ledger.jsonl", "receipt.json"} | {f"prefix-{n}.json" for n in range(c + 1)}
    if empty:
        steps = steps[:c]
        phases += ["empty", "receipt"]
    else:
        phases += ["prefix_done"] + ["recommended"] * h2 + ["exposed"]
        phases += ["branch"] * (len(steps) - c) + ["records_done", "receipt"]
        names |= {"manifest.json", "checkpoint.pt", "exposure.json",
                  "recommendation.json" if h2 else "decisions.sealed"}
    arm_names = {_bname(entry, arm, n) for arm, n in steps[c:]}
    found = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if not p.is_dir()}
    reason = "the visible layout is not the planned one"
    _bneed([e["phase"] for e in own] == phases and _bstarted(own) == steps and found == names | arm_names
           and len(chain) == (0 if empty or h2 else len(CALLS)), reason)
    start, *prefix = [_bload(folder / f"prefix-{n}.json") for n in range(c + 1)]
    clear = {"epoch", "state_sha256", "order_sha256"}
    _bneed(set(start) == clear | {"record"} and start["record"] is None
           and all(set(v) == clear | {"content", "sealed"} for v in prefix)
           and not {"units", "body"} & set(receipt), reason)
    sizes = {len(base64.b64decode(v["sealed"])) for v in (*prefix, receipt, *(e["body"] for e in chain))}
    sizes |= {(folder / name).stat().st_size for name in arm_names}
    _bneed(len(sizes) == 1 and SEAL_BLOCK < min(sizes) < 2 * SEAL_BLOCK, reason)


def _bcheck_body(entry, body):
    """Arms, epochs and counts. Returns the last epoch that the no-call path finished, or None."""
    arms, end, z = body["arms"], entry["end"], body["z"]
    _bneed(set(arms) == set(required_arms(entry)), "an arm is missing or extra")
    _bneed(not _bheld(entry) or body["units"] == prefix_end(entry) + sum(
        item.get("count", 0) for item in arms.values()), "the units really run differ")
    finished = None
    if "N" in arms:
        finished = arms["N"]["failure"]["epoch"] - 1 if arms["N"]["failure"] else end
    for arm, item in arms.items():
        first = first_epoch(entry, arm)
        reached = arm == "N" or finished is None or first - 1 <= finished
        rest = range(item.get("last", first - 1) + 1, end + 1) if _bheld(entry) else ()
        _bneed([r["epoch"] for r in item.get("not_run", ())] == list(rest), "an arm has a gap")
        if item["status"] == "REFERS_TO_N":
            _bneed(not reached and item["sha256"] == _bsha(_bjson(arms["N"]))
                   and set(item) == ({"status", "sha256", "not_run"} if _bheld(entry) else {"status", "sha256"}),
                   "an arm refers to N wrongly")
            continue
        epochs, failure = [r["epoch"] for r in item["records"]], item["failure"]
        _bneed(reached and epochs and epochs == list(range(first, item["last"] + 1))
               and item["first"] == first and item["count"] == len(epochs), "an arm has a gap")
        _bneed(item["status"] == ("FAILED" if failure else "OK")
               and (failure["epoch"] if failure else end) == item["last"], "an arm ends without a failure")
    if finished is None:
        _bneed(_bfinite(z), "z is missing")
    else:
        _bneed(set(z) == {str(c) for c in CALLS} and all(
            _bfinite(z[str(c)]) if c <= finished else z[str(c)] is None for c in CALLS), "z is missing")
    return finished


def _bwrite_receipt(out, entry, attempt, kind, body, files, certificate):
    folder, own = root_folder(out, entry, attempt), _bledger(out, entry, attempt)
    phase = {e["phase"]: e["body"] for e in own}
    value = {"schema": "paperc_sgd_dl_e4_receipt/v1", "kind": kind, **_btag(entry, attempt),
             "claim_sha256": phase["claimed"]["claim_sha256"], "seeds": entry["seeds"],
             "path_rates": entry["path_rates"], "files": files,
             ("planned_units" if _bheld(entry) else "units"): _bunits(own),
             "checkpoint_sha256": phase.get("prefix_done", {}).get("checkpoint_sha256"),
             "exposure_sha256": phase.get("exposed", {}).get("exposure_sha256"),
             "decisions": _bhead(read_decisions(folder))}
    if _bheld(entry):  # status, trigger and epochs of an arm are outcomes, so the body is sealed
        raw, value["body_sha256"] = _bcover(out, body, certificate)
        value["sealed"] = base64.b64encode(raw).decode()
    else:
        value.update(body=body, body_sha256=_bsha(_bjson(body)))
    sha = write_once(folder / "receipt.json", _bjson(value))
    enter_phase(out, entry, attempt, "receipt", {"receipt_sha256": sha, "kind": kind})
    return sha


def close_empty_root(out, entry, attempt, trace, failure, accuracy=None, certificate=None, units=1):
    """Final record of a prefix failure, before any other root starts."""
    last = _bledger(out, entry, attempt)[-1]
    _bneed(last["phase"] == "prefix" and failure is not None, "the root has no prefix failure")
    epoch, inside, seen = last["body"]["epoch"], {}, {}
    if _bheld(entry):  # write_prefix has sealed the failed epoch and the rest of the prefix already
        _bneed(epoch == prefix_end(entry) >= failure["epoch"], "the planned prefix is not complete")
        seen, epoch = _bsealed_prefix(entry, root_folder(out, entry, attempt)), failure["epoch"]
        inside = {"units": epoch}
    else:
        seen = {"prefix_sha256": _bsha(_bjson(_bprefix(root_folder(out, entry, attempt), epoch - 1)))}
    record = _brecord(entry, attempt, "prefix", epoch, trace, failure, accuracy, units)
    enter_phase(out, entry, attempt, "empty", seen)
    return _bwrite_receipt(out, entry, attempt, "EMPTY", {"record": record, **inside}, {}, certificate)


def write_final_receipt(out, entry, attempt, written, z, certificate=None):
    """written: the rows of write_branch. z: a number, or {"3", "6", "9"} on the no-call path."""
    arms = {}
    for arm in required_arms(entry):
        rows = [r for r in written if r["arm"] == arm and r["run"]]
        if rows:
            failure = rows[-1]["failure"]
            _bneed(not any(r["failure"] for r in rows[:-1]), "an arm goes on after its failure")
            arms[arm] = {"status": "FAILED" if failure else "OK", "first": rows[0]["epoch"],
                         "last": rows[-1]["epoch"], "count": len(rows), "failure": failure,
                         "records": [{k: r[k] for k in ("epoch", "content", "stored")} for r in rows]}
        else:
            _bneed("N" in arms, "an arm is missing")
            arms[arm] = {"status": "REFERS_TO_N", "sha256": _bsha(_bjson(arms["N"]))}
        if _bheld(entry):
            arms[arm]["not_run"] = [{k: r[k] for k in ("epoch", "content", "stored")} for r in written
                                    if r["arm"] == arm and not r["run"]]
    body = {"z": z, "arms": arms}
    if _bheld(entry):
        body["units"] = prefix_end(entry) + sum(r["run"] for r in written)
    _bcheck_body(entry, body)
    if _bheld(entry):
        _bneed(_bstarted(_bledger(out, entry, attempt)) == _bsteps(entry),
               "the visible layout is not the planned one")
        _bneed(entry["set"] != "e4_h1" or len(check_decisions(out, entry, attempt)) == len(CALLS),
               "a decision is missing")
    files = {_bname(entry, r["arm"], r["epoch"]): r["stored"] for r in written}
    _bneed(_barm_files(root_folder(out, entry, attempt)) == files, "a record is missing, extra or damaged")
    enter_phase(out, entry, attempt, "records_done", {"files_sha256": _bsha(_bjson(files))})
    return _bwrite_receipt(out, entry, attempt, "COMPLETE", body, files, certificate)


def verify_complete_root(out, entry, *, run=None, key=None):
    """The only source of views. Held-out roots give digests until the terminal record and the key."""
    run = read_run(out) if run is None else run
    mine = _bown(run, entry)
    _bneed(mine, "the root has no claim")
    attempt = mine[-1]["attempt"]
    folder, own = root_folder(out, entry, attempt), _bledger(out, entry, attempt)
    _bneed(_bsame(own, [e for e in mine if e["attempt"] == attempt]), "the ledgers disagree")
    _bneed(own[-1]["phase"] == "receipt", "the root has no final receipt")
    phase, raw = {e["phase"]: e["body"] for e in own}, _bread(folder / "receipt.json")
    _bneed(_bsha(raw) == phase["receipt"]["receipt_sha256"], "the final receipt is damaged")
    receipt, claim = json.loads(raw), _bread(folder / "claim.json")
    _bneed(claim == _bclaim(entry) and _bsha(claim) == phase["claimed"]["claim_sha256"]
           == receipt["claim_sha256"], "the claim differs")
    expected = {**_btag(entry, attempt), "seeds": entry["seeds"], "path_rates": entry["path_rates"],
                ("planned_units" if _bheld(entry) else "units"): _bunits(own), "kind": "EMPTY" if "empty" in phase else "COMPLETE"}
    _bneed(all(receipt[k] == v for k, v in expected.items()), "the final receipt names another root")
    empty, files, manifest = "empty" in phase, _barm_files(folder), None
    _bneed(files == receipt["files"] and not list(folder.glob("*.part")), "a record is missing, extra or damaged")
    if empty:
        _bneed(not files and not (folder / "exposure.json").exists(), "an empty root has branch files")
        expected_prefix = (_bsealed_prefix(entry, folder) if _bheld(entry)
                           else {"prefix_sha256": _bsha(_bjson(_bprefix(folder, receipt["units"] - 1)))})
        _bneed(phase["empty"] == expected_prefix
               and (_bheld(entry) or {p.name for p in folder.glob("prefix-*.json")}
                    == {f"prefix-{n}.json" for n in range(receipt["units"])}), "a prefix record differs")
    else:
        manifest = _bstart(folder, own, entry)
        _bneed(manifest["checkpoint_sha256"] == receipt["checkpoint_sha256"], "the checkpoint differs")
        _bneed(_bsha(_bread(folder / "exposure.json")) == phase["exposed"]["exposure_sha256"]
               == receipt["exposure_sha256"], "the exposure record differs")
        started = [_bname(entry, e["body"]["arm"], e["body"]["epoch"]) for e in own if e["phase"] == "branch"]
        _bneed(sorted(started) == sorted(files) and phase["records_done"]["files_sha256"]
               == _bsha(_bjson(files)), "the records do not match the ledger")
    chain = check_decisions(out, entry, attempt) if entry["set"] == "e4_h1" else []
    _bneed(receipt["decisions"] == _bhead(chain), "the H1 chain differs")
    if _bheld(entry):
        _bcheck_layout(entry, folder, own, receipt, chain, empty)
    if _bheld(entry) and key is None:
        return {**_btag(entry, attempt), "empty": empty, "receipt_sha256": _bsha(raw), "files": files}
    if _bheld(entry):
        _bneed(any(e["phase"] == "terminal" for e in run), "the seal is closed until the terminal record")
        body, content = open_sealed(base64.b64decode(receipt["sealed"]), key)
    else:
        body, content = receipt["body"], _bsha(_bjson(receipt["body"]))
    _bneed(content == receipt["body_sha256"], "the content of the receipt differs")
    return _bview(entry, attempt, folder, receipt, manifest, body, chain, key)


def _bview(entry, attempt, folder, receipt, manifest, body, chain, key):
    kind, empty = SETS[entry["set"]]["kind"], manifest is None
    view = {"set": entry["set"], "slot": entry["slot"], "root": entry["root"], "p": entry["p"],
            "kind": kind, "empty": empty}
    if kind == "fork":
        view["checkpoint"] = entry["checkpoint"]
    if empty:
        record = body["record"]
        tag = {**_btag(entry, attempt), "arm": "prefix", "epoch": (body if _bheld(entry) else receipt)["units"]}
        _bneed(isinstance(record.get("failure"), dict) and record["failure"].get("epoch") == record.get("epoch")
               and all(record.get(k) == v for k, v in tag.items()) and record.get("run", True) is True,
               "the prefix failure differs")
        if _bheld(entry):
            _bcheck_prefix(entry, attempt, folder, key, record["failure"])
        rest = {"z": None, "actions": {}} if kind == "fork" else {
            "z": {str(c): None for c in CALLS}, "arms": {}, "refers_to_N": [],
            "no_call_finished": record["epoch"] - 1}
        return {**view, **rest}
    finished, outs, seen = _bcheck_body(entry, body), {}, set()
    if _bheld(entry):
        _bcheck_prefix(entry, attempt, folder, key, None)
    z = body["z"]
    _bneed((z if kind == "fork" else z["3"]) == manifest["z"], "z differs from the checkpoint")
    for arm, item in body["arms"].items():
        records = []
        ran = item.get("records", ())
        for row in (*ran, *item.get("not_run", ())):
            name = _bname(entry, arm, row["epoch"])
            raw = _bread(folder / name)
            record, content = open_sealed(raw, key) if _bheld(entry) else (json.loads(raw), _bsha(raw))
            tag = {**_btag(entry, attempt), "arm": arm, "epoch": row["epoch"]}
            _bneed(_bsha(raw) == row["stored"] and content == row["content"]
                   and all(record[k] == v for k, v in tag.items())
                   and record["failure"] == (item["failure"] if row["epoch"] == item.get("last") else None)
                   and record.get("run", True) == (row in ran),
                   "the content of a record differs")
            if row in ran:
                records.append(record)
            seen.add(name)
        if records:
            first, last = records[0], records[-1] if records[-1]["epoch"] == entry["end"] else None
            outs[arm] = {"immediate": _bloss(first), "terminal": _bloss(last) if last else None,
                         "accuracy": last["accuracy"] if last else None,
                         "accuracy_immediate": first["accuracy"], "failure": item["failure"]}
    _bneed(seen == set(receipt["files"]), "the receipt does not cover every record")
    if kind == "fork":
        return {**view, "z": z, "actions": outs}
    if entry["set"] == "e4_h1":
        _bneed(len(chain) == len(CALLS), "a decision is missing or extra")
        for e in chain:
            decision, content = open_sealed(base64.b64decode(e["body"]["sealed"]), key)
            _bneed(content == e["body"]["content"] and decision["z"] == z[str(e["body"]["checkpoint"])]
                   and decision.get("reached", True) == (e["body"]["checkpoint"] <= finished),
                   "the content of a decision differs")
    refers = [arm for arm in body["arms"] if arm not in outs]
    outs.update({arm: outs["N"] for arm in refers})
    return {**view, "z": z, "arms": outs, "refers_to_N": refers, "no_call_finished": finished}


def _breason(error):
    return str(error) if isinstance(error, ValueError) else "a record is damaged"


def _breal_units(out, entries, run, key):
    """started_units of these roots. Once the seal may be opened, held-out epochs that were not run are taken
    off; an epoch without a readable record counts, unless its arm had stopped before."""
    count = started_units([e for entry in entries for e in _bown(run, entry)])
    if key is None or not any(e["phase"] == "terminal" for e in run):
        return count
    for entry in filter(_bheld, entries):
        stopped = set()
        for e in _bown(run, entry):
            if e["phase"] not in ("prefix", "branch"):
                continue
            arm, n, folder = e["body"]["arm"], e["body"]["epoch"], root_folder(out, entry, e["attempt"])
            if (e["attempt"], arm) not in stopped:
                try:
                    raw = (base64.b64decode(_bload(folder / f"prefix-{n}.json")["sealed"]) if arm == "prefix"
                           else _bread(folder / _bname(entry, arm, n)))
                    record = open_sealed(raw, key)[0]
                    ran, failed = record["run"], record["failure"]
                except (ValueError, OSError, KeyError, TypeError):
                    continue
                if failed or not ran:
                    stopped.add((e["attempt"], arm))
                if ran:
                    continue
            count[entry["set"]] -= 1
    return count


def load_views(out, entries, key=None):
    """Fits, scoring and tables take their roots from here; an unverified root is only listed."""
    run, views, missing = read_run(out, fresh=True), [], []
    for entry in entries:
        try:
            view = verify_complete_root(out, entry, run=run, key=key)
            _bneed("kind" in view, "the seal is closed")
            views.append(view)
        except (ValueError, OSError, KeyError, TypeError) as error:
            missing.append({"set": entry["set"], "slot": entry["slot"], "root": entry["root"],
                            "reason": _breason(error)})
    return {"views": views, "missing": missing, "started_units": _breal_units(out, entries, run, key)}


# ---- classification, continuation, end

def root_status(out, entry, run, runner):
    base, mine = root_folder(out, entry, 1).parent, _bown(run, entry)
    if not mine and not base.exists():
        return {"status": "unstarted", "attempt": 0, "reason": None, "mismatch": False}
    attempt = max([e["attempt"] for e in mine] + [n for n in (1, 2) if (base / f"attempt-{n}").exists()] + [1])
    found = {"status": "missing", "attempt": attempt, "reason": None, "mismatch": False}
    last = [e["phase"] for e in mine if e["attempt"] == attempt][-1:]
    if last == ["receipt"]:
        try:
            done = verify_complete_root(out, entry, run=run)
            return {**found, "status": "empty" if done["empty"] else "complete"}
        except (ValueError, OSError, KeyError, TypeError) as error:
            return {**found, "reason": _breason(error)}
    proof = prove_no_exposure(out, entry, attempt, runner, run)
    if not proof["proved"]:
        return {**found, "reason": "; ".join(proof["reasons"])}
    if proof["phase"] == "recommended":
        try:
            _bstart(root_folder(out, entry, attempt), _bledger(out, entry, attempt), entry)
        except ValueError:
            found["mismatch"] = True
        return {**found, "status": "prepared"}
    if attempt == 1:
        return {**found, "status": "interrupted"}
    return {**found, "reason": "second interruption before exposure"}


def _border(entry):
    return SET_ORDER.index(entry["set"]), entry["slot"]


def classify_roots(out, roster, runner):
    run, roots, cells = read_run(out, fresh=True), [], {}
    for entry in sorted((e for e in roster["entries"] if e["set"] in SET_ORDER), key=_border):
        found = root_status(out, entry, run, runner)
        cell = cells.setdefault(f"{entry['set']}/{entry['prefix']}/{entry['checkpoint']}",
                                dict.fromkeys(STATUSES, 0))
        cell["planned"] += 1
        cell["claimed"] += found["status"] != "unstarted"
        cell[found["status"]] += 1
        roots.append({"entry": entry, **found})
    return {"roots": roots, "cells": cells}


def continuation_state(out, roster, runner, lease, digests, allowances):
    """lease and digests: as found now. allowances: {"cpu"|"gpu": {"left_s", "rate_s", "unused_s"}},
    with the rate of rule 6 from the gates. No sealed file is opened here."""
    run, path = read_run(out, fresh=True), Path(out)
    first = ([e["body"] for e in run if e["phase"] == "lease"] or [{"lease": None, "digests": {}}])[0]
    pairs = {name: {"bound": sha, "now": digests.get(name)} for name, sha in first["digests"].items()}
    for e in run:
        if e["phase"] in ("freeze", "lock"):
            file = path / f"{e['phase']}.json"
            pairs[e["phase"]] = {"bound": e["body"]["sha256"],
                                 "now": _bsha(_bread(file)) if file.exists() else None}
    released = any(e["phase"] == "released" for e in run)
    keep = ("entry", "status", "attempt", "mismatch")
    return {"roots": [{k: r[k] for k in keep} for r in classify_roots(out, roster, runner)["roots"]],
            "lease": {"bound": first["lease"], "held": None if released else lease}, "digests": pairs,
            "allowances": allowances, "stops": [e["body"]["reason"] for e in run if e["phase"] == "stop"]}


def next_step(state):
    _bneed(set(state) == {"roots", "lease", "digests", "allowances", "stops"}
           and all(set(r) == {"entry", "status", "attempt", "mismatch"} for r in state["roots"]),
           "the state holds something that the rule must not see")
    roots = sorted(state["roots"], key=lambda r: _border(r["entry"]))
    restart, prepared, fresh = ([r["entry"] for r in roots if r["status"] == s]
                                for s in ("interrupted", "prepared", "unstarted"))

    def terminal(reason):
        return {"action": "terminal", "reason": reason, "restart": None, "prepared": [], "next": []}

    if not (restart or prepared or fresh):
        return terminal("no root remains")
    if state["stops"]:
        return terminal(f"STOP: {state['stops'][0]}")
    if not state["lease"]["bound"] or state["lease"]["bound"] != state["lease"]["held"]:
        return terminal("the lease is not the same")
    for name in sorted({"code", "input", "design"} | set(state["digests"])):
        pair = state["digests"].get(name) or {"bound": None}
        if not pair["bound"] or pair["bound"] != pair["now"]:
            return terminal(f"STOP: digest of {name}")
    if any(r["mismatch"] for r in roots):
        return terminal("STOP: digest of a prepared root")
    if len(restart) > 1:
        return terminal("STOP: more than one interrupted root")
    units = {False: 0, True: 0}
    for entry in restart + prepared + fresh:
        units[bool(_bheld(entry))] += root_units(entry, prepared=entry in prepared)
    for name in ("cpu", "gpu"):
        have = state["allowances"][name]
        if not have["left_s"] >= (units[False] + 1.10 * units[True]) * have["rate_s"] + have["unused_s"]:
            return terminal(f"the {name} allowance does not cover the rest")
    return {"action": "continue", "reason": "all conditions of rule 1 hold",
            "restart": restart[0] if restart else None, "prepared": prepared, "next": fresh}


def record_next_step(out, state):
    """Inputs and result are durable before anything acts on them."""
    step, path = next_step(state), Path(out)
    name = f"continuation-{len(list(path.glob('continuation-*.json')))}.json"
    sha = write_once(path / name, _bjson({"state": state, "result": step}), stale=True)
    enter_run(out, "continuation", {"file": name, "sha256": sha, "action": step["action"]})
    return step


def write_terminal_record(out, roster, runner, step, manual=None):
    _bneed(step["action"] == "terminal" or manual in ("safety", "loss of the host"),
           "continuation is mandatory")
    found = classify_roots(out, roster, runner)
    rows = [{**_btag(r["entry"], r["attempt"]), "status": r["status"], "reason": r["reason"]}
            for r in found["roots"]]
    return _bwrite_run(out, "terminal.json", "terminal", {
        "schema": "paperc_sgd_dl_e4_terminal/v1", "reason": step["reason"], "manual": manual,
        "cells": found["cells"], "roots": rows, "started_units": started_units(read_run(out)),
        "started_units_upper_bound": [name for name in SET_ORDER if SETS[name]["held_out"]]})


def blindness_label(sessions, seen, breaches=()):
    """seen: the ids of all sessions that could reach the output volume or the private key."""
    def complete(s):
        return (all(s.get(k) for k in SESSION_KEYS[:4]) and isinstance(s.get("commands"), list)
                and s.get("published_sha256") == _bsha(_bjson({k: s[k] for k in SESSION_KEYS})))
    ok = sessions and all(map(complete, sessions)) and set(seen) <= {s["id"] for s in sessions}
    return "confirmatory" if ok and not breaches else NOT_BLIND
# ==== part C ====
RUNNER_CPU_STOP_S = CPU_STOP_S - 3600 * HELD_CPU_H
GPU_BYTES, HOST_BYTES = 2 << 30, 8 << 30
RECORD_LIMIT, BLOCK, POLL_S, SCORING_RESERVE_S = 48_000, 16, 5.0, 180.0
ENGINEERING_POINTS = (3, 5, 6, 7, 9)


class StageStop(ValueError):
    """A stop whose reason holds no outcome. After the freeze no other exception text is shown."""


def _restore():
    return _pilot()._restore_module()


def epoch_with_accuracy(model, opt, data, order, device, number, rate):
    """P.scientific_epoch, unchanged, and the validation accuracy in percent from a hook that only reads."""
    import torch
    vy, hits, seen = data[3], [], [0]

    def read(module, _args, output):
        if not module.training:
            n = len(output)
            hits.append((output.detach().argmax(1) == vy[seen[0]:seen[0] + n]).sum())
            seen[0] += n

    handle = model.register_forward_hook(read)
    try:
        trace, failure = _pilot().scientific_epoch(model, opt, data, order, device, number, rate)
    finally:
        handle.remove()
    if failure is not None:
        return trace, failure, None
    _need(seen[0] == len(vy), "the validation pass is not complete")
    return trace, None, 100.0 * int(torch.stack(hits).sum()) / len(vy)


def path_rate(entry, epoch):  # Rate of a prefix epoch. Only D2 roots have earlier decisions.
    if epoch <= CALLS[0] or not entry["path_rates"]:
        return entry["prefix"]
    return entry["path_rates"][(epoch - 4) // 3] if epoch - 1 in CALLS else CONTINUATION


def _start(job, entry):
    import torch
    S, keys = _restore(), entry["seeds"]
    random.seed(keys["init"])
    np.random.seed(keys["init"] & LOW32)
    torch.manual_seed(keys["init"])
    model, opt = S.initialize(job["factory"] or S.network, job["device"], entry["prefix"])
    orders = [torch.randperm(len(job["data"][0]), generator=torch.Generator().manual_seed(k),
                             dtype=torch.int32) for k in keys["orders"]]
    return {"model": model, "opt": opt, "orders": orders, "history": [],
            "init": S.fingerprint(model.state_dict())}


def _fill(job):
    """A planned epoch of a held-out root that is not run takes the usual time: the times of the files
    would otherwise show a failure before the seal is opened."""
    recent = sorted(job.get("pace", ())[-31:])
    if recent:
        time.sleep(recent[len(recent) // 2])


def _train(job, live, epoch, rate):
    began = time.monotonic()
    trace, failure, accuracy = epoch_with_accuracy(live["model"], live["opt"], job["data"],
                                                   live["orders"][epoch - 1], job["device"], epoch, rate)
    live["history"].append(trace)
    if failure is None:
        job.setdefault("pace", []).append(time.monotonic() - began)
    else:  # the form of part B; the pilot's own failure stays in the trace
        failure = {"epoch": failure["epoch"], "trigger": failure["trigger"], "loss": trace.get("val")}
    return trace, failure, accuracy


def snapshot_e4(job, entry, live, epoch):
    """The full state in memory, and what a restoration must reproduce."""
    import torch
    S, past, keys = _restore(), live["history"], entry["seeds"]
    meta = {
        "config": job["config"], "set": entry["set"], "slot": entry["slot"], "root": entry["root"],
        "prefix": entry["prefix"], "p": entry["p"], "epoch": epoch, "init": live["init"], "seeds": keys,
        "numpy_seed": keys["init"] & LOW32, "history": list(past), "orders": live["orders"],
        "validation_order": torch.arange(len(job["data"][2])),
        "last_two_losses": [[e["train"], e["val"]] for e in past[-2:]],
        "weights_norm": S.norm(live["model"].parameters()),
        "momentum_norm": S.norm(s["momentum_buffer"] for s in live["opt"].state.values()),
        "steps": past[-1]["steps"], "validations": epoch, "next_epoch": epoch + 1,
        "remaining": entry["end"] - epoch, "batch_position": 0, "grads_zeroed": True,
        "loader_rng": None, "scheduler": None, "augmentation": None,
        "features": {"p": entry["p"], "z": past[-1]["val"]},
    }
    state = S.snapshot(live["model"], live["opt"], job["device"], meta)
    return copy.deepcopy(state), {"state": S.fingerprint(state), "config": job["config"]}


def _pack(state):
    import torch
    buffer = io.BytesIO()
    torch.save(state, buffer)
    return buffer.getvalue()


def _planned_points(entry):
    kind = SETS[entry["set"]]["kind"]
    return ENGINEERING_POINTS if kind == "engineering" else CALLS if kind == "arms" else (entry["checkpoint"],)


def restore_e4(source, entry, device, expected, *, factory=None):
    """source: the bytes of a checkpoint file or a snapshot in memory. It is never changed."""
    import torch
    S = _restore()
    state = torch.load(io.BytesIO(source), weights_only=False) if isinstance(source, bytes) \
        else copy.deepcopy(source)  # the optimiser would otherwise update the buffers of the snapshot
    meta = state["meta"]
    _need(all(meta[k] == entry[k] for k in ("set", "slot", "root", "prefix", "seeds"))
          and meta["epoch"] in _planned_points(entry) and meta["config"] == expected["config"],
          "STOP: the checkpoint belongs to another root, epoch or configuration")
    model, opt = S.initialize(factory or S.network, device, entry["prefix"])
    model.load_state_dict(state["model"], strict=True)
    opt.load_state_dict(state["optimizer"])
    for module, mode in zip(model.modules(), state["modes"], strict=True):
        module.train(mode)
    S.reset_rng(state["rng"])
    _need(S.fingerprint(S.snapshot(model, opt, device, meta)) == expected["state"],
          "STOP: pre-action mismatch")
    return {"model": model, "opt": opt, "orders": meta["orders"], "history": list(meta["history"]),
            "init": meta["init"]}


def run_prefix(job, entry, attempt=1):
    """Train to the checkpoint and stop. Returns False for an empty root."""
    P, S, out, cert = _pilot(), _restore(), job["out"], job["certificate"]
    held, last = _bheld(entry), prefix_end(entry)
    claim_root(out, entry, attempt, job["runner"], job["receipts"].get("freeze"))
    live, failed = _start(job, entry), None
    prints = [S.fingerprint(order) for order in live["orders"]]
    write_prefix(out, entry, attempt, 0, live["init"], prints, certificate=cert)
    for epoch in range(1, last + 1):
        job["meter"].check()
        begin_epoch(out, entry, attempt, "prefix", epoch)
        if failed:  # held-out only: the visible layout must not show the failure
            _fill(job)
            write_prefix(out, entry, attempt, epoch, None, prints[epoch - 1], certificate=cert, run=False)
            continue
        trace, failure, accuracy = _train(job, live, epoch, path_rate(entry, epoch))
        state = None if failure else P.sha(P.encode([trace[k] for k in ("model", "optimizer", "rng")]))
        if failure is None and epoch == last:  # the manifest and the last record name the same digest
            kept, expected = snapshot_e4(job, entry, live, last)
            state = expected["state"]
        if held or failure is None:
            write_prefix(out, entry, attempt, epoch, state, prints[epoch - 1], trace, accuracy,
                         failure=failure, certificate=cert)
        if failure:
            failed = (trace, failure, accuracy)
            if not held:
                break
    if failed:
        close_empty_root(out, entry, attempt, *failed, certificate=cert)
        return False
    finish_prefix(out, entry, attempt, _pack(kept), expected["state"], prints[last:],
                  live["history"][-1]["val"])
    return True


def _expose(job, entry, attempt):
    receipts = job["receipts"]
    record_exposure(job["out"], entry, attempt, job["meter"].spent(), receipts.get("freeze"),
                    receipts.get("lock"))


def _checkpoint(job, entry, attempt):  # Part B has compared the file with the ledger at the exposure.
    folder = root_folder(job["out"], entry, attempt)
    manifest = json.loads((folder / "manifest.json").read_bytes())
    return ((folder / "checkpoint.pt").read_bytes(),
            {"state": manifest["state_sha256"], "config": job["config"]}, manifest["z"])


def _run_arm(job, entry, attempt, arm, live, first, rate_of):
    """Epochs first..end of one arm. live=None is a held-out arm that only fills the planned layout.
    rate_of(epoch, live) records a decision, if one governs the epoch, before the epoch is entered."""
    rows, held = [], _bheld(entry)
    for epoch in range(first, entry["end"] + 1):
        job["meter"].check()
        rate = rate_of(epoch, live)
        begin_epoch(job["out"], entry, attempt, arm, epoch)
        if live is None:
            _fill(job)
        result = (None, None, None) if live is None else _train(job, live, epoch, rate)
        rows.append(write_branch(job["out"], entry, attempt, arm, epoch, *result, job["certificate"],
                                 run=live is not None))
        if result[1] is not None:
            live = None
            if not held:
                break
    return rows


def run_fork_branches(job, entry, attempt=1):
    """Exposure first, then the three actions, each from the same checkpoint."""
    _expose(job, entry, attempt)
    raw, expected, z = _checkpoint(job, entry, attempt)
    rows, first = [], entry["checkpoint"] + 1
    for index, action in enumerate(RATES):
        live = restore_e4(raw, entry, job["device"], expected, factory=job["factory"])
        rows += _run_arm(job, entry, attempt, str(index), live, first,
                         lambda epoch, _live, rate=action: rate if epoch == first else CONTINUATION)
    write_final_receipt(job["out"], entry, attempt, rows, z, job["certificate"])


def _choose(q1, bundle, c, p, z):  # Both recommendations and, once frozen, the trigger; from the path's own z.
    made = {"z": z, "reached": True, **{t: int(recommend(q1[str(c)], t, p, z)) for t in TARGETS}}
    if bundle is not None:
        made["trigger"] = kev_decide(bundle, c, p, z)
    return made


def _record_decision(job, entry, attempt, arm, c, decision):
    """N in H1 uses the chain of the root. That chain has no place for the later decisions of a call
    arm, so these go to the ledger of the run, which is a hash chain too; sealed in H1."""
    if _bheld(entry) and arm == "N":
        append_decision(job["out"], entry, attempt, c, decision, job["certificate"])
        return
    value = decision or {"z": None, "reached": False}
    if _bheld(entry):
        raw, content = _bcover(job["out"], value, job["certificate"])
        value = {"content": content, "sealed": base64.b64encode(raw).decode()}
    enter_run(job["out"], "arm_decision", {"set": entry["set"], "slot": entry["slot"], "attempt": attempt,
                                           "arm": arm, "checkpoint": c, "decision": value})


def run_timing_arms(job, entry, attempt=1):
    """The no-call path N with a snapshot at every call point, then the call arms from the snapshots."""
    _expose(job, entry, attempt)
    raw, expected, _z = _checkpoint(job, entry, attempt)
    p, snaps, made = entry["p"], {}, {}

    def no_call(epoch, live):
        c = epoch - 1
        if c not in CALLS:
            return CONTINUATION
        if live is not None:
            snaps[c] = snapshot_e4(job, entry, live, c)
            made[c] = job["choose"](c, p, live["history"][-1]["val"])
        _record_decision(job, entry, attempt, "N", c, made.get(c))
        return RATES[made[c]["immediate"]] if live is not None else None

    live = restore_e4(raw, entry, job["device"], expected, factory=job["factory"])
    rows = _run_arm(job, entry, attempt, "N", live, CALLS[0] + 1, no_call)
    for call in CALLS:
        arm, live = f"C{call}", None
        if call in made:  # also with equal actions: every reached arm runs (sections 6 and 7)
            state, expected = snaps[call]
            live = restore_e4(state, entry, job["device"], expected, factory=job["factory"])
        elif not _bheld(entry):
            continue  # the call point was not reached: the arm refers to N

        def after_call(epoch, live, call=call, arm=arm):
            c = epoch - 1
            if c == call:
                return RATES[made[call]["terminal"]] if live is not None else None
            if c not in CALLS:
                return CONTINUATION
            decision = None  # the call is spent: the immediate rule goes on at the state of this arm
            if live is not None:
                full = job["choose"](c, p, live["history"][-1]["val"])
                decision = {k: full[k] for k in ("z", "reached", "immediate")}
            _record_decision(job, entry, attempt, arm, c, decision)
            return RATES[decision["immediate"]] if decision else None

        rows += _run_arm(job, entry, attempt, arm, live, call + 1, after_call)
    write_final_receipt(job["out"], entry, attempt, rows,
                        {str(c): made[c]["z"] if c in made else None for c in CALLS}, job["certificate"])


def largest_record(entry, trace):
    """Upper bound in bytes of a sealed text: the longest trace with a failure, or a receipt with all arms."""
    encode, sha = _pilot().encode, "f" * 64
    failure = {"trigger": "nonfinite_optimizer_buffer", "epoch": 12, "rate": 0.001, "batch_index": 10 ** 6,
               "detail": "x" * 96}
    wide = dict(trace, losses=[-sys.float_info.max] * len(trace["losses"]), failure=failure)
    record = {"entry": entry, "arm": "prefix", "trace": wide, "failure": failure, "accuracy": 100 / 3}
    arms = {arm: {"status": "REFERS_TO_N", "sha256": sha, "first": 4, "last": 12, "count": 9, "not_run": [],
                  "failure": failure, "records": [{"epoch": 12, "content": sha, "stored": sha}] * 9}
            for arm in ARMS}
    files = {f"{arm}/epoch-{epoch}.sealed": sha for arm in ARMS for epoch in range(4, 13)}
    receipt = {"entry": entry, "z": [-sys.float_info.max] * 3, "arms": arms, "files": files}
    return 1024 + max(len(encode(record)), len(encode(receipt)))


def run_engineering_root(job, entry, attempt):
    """120 epochs of section 7. The first mismatch stops. Returns the size of the largest record."""
    P, out, device = _pilot(), job["out"], job["device"]
    folder = out / "engineering" / f"{entry['root']}-{attempt}"
    for path in (folder.parent, folder):
        if not path.exists():
            new_folder(path)
    kept, reference = {}, []

    def go(name, live, first, last, rate_of):
        kept[name] = []
        for epoch in range(first, last + 1):
            job["meter"].check()
            enter_run(out, "engineering_epoch", {"root": entry["root"], "path": name, "epoch": epoch})
            trace, failure, _accuracy = _train(job, live, epoch, rate_of(epoch))
            _need(failure is None, "STOP: an engineering path failed")
            kept[name].append(trace)
        return kept[name]

    def same(left, right, what):  # a trace holds order, counters, losses and the digests of all tensors
        _need(len(left) == len(right) and P.encode(left) == P.encode(right),
              f"STOP: engineering mismatch, {what}")

    def prefix(name, last):
        live = _start(job, entry)
        rows = go(name, live, 1, last, lambda _epoch: entry["prefix"])
        n = min(len(rows), len(reference))
        same(rows[:n], reference[:n], f"repeated prefix {name}")
        reference.extend(rows[n:])
        return live

    def disk(name, state):
        write_once(folder / f"{name}.pt", _pack(state))
        return (folder / f"{name}.pt").read_bytes()

    def restored(source, expected):
        return restore_e4(source, entry, device, expected, factory=job["factory"])

    for c in (3, 5, 7):
        live = prefix(f"prefix-{c}", c)
        state, expected = snapshot_e4(job, entry, live, c)
        raw = disk(f"fork-{c}", state)
        for action in RATES:
            rate_of = (lambda epoch, c=c, rate=action: rate if epoch == c + 1 else CONTINUATION)
            rows = go(f"fork-{c}-{action}", restored(raw, expected), c + 1, 10, rate_of)
        same(go(f"live-{c}", live, c + 1, 10, rate_of), rows, f"live and restored at {c}")

    low, high = RATES[0], RATES[2]  # the fixed a_I and a_T of the engineering roots

    def no_call(epoch):
        return low if epoch - 1 in CALLS else CONTINUATION

    live, path, snaps, raws = prefix("prefix-N", 3), [], {}, {}
    for c in CALLS:
        snaps[c] = snapshot_e4(job, entry, live, c)
        raws[c] = disk(f"arm-{c}", snaps[c][0])
        path += go(f"N-{c}", live, c + 1, c + 3, no_call)
    for c in CALLS:
        go(f"C{c}", restored(*snaps[c]), c + 1, 12, lambda epoch, c=c: high if epoch == c + 1 else no_call(epoch))
    for c, last in ((3, 12), (6, 9), (9, 12)):
        same(go(f"again-{c}", restored(raws[c], snaps[c][1]), c + 1, last, no_call), path[c - 3:last - 3],
             f"arm N from disk at {c}")
    write_once(folder / "traces.json", P.encode(kept))
    return largest_record(entry, path[-1])


def _note(out, name, value=None):  # Written once; a repetition after a kill must agree.
    old = _noted(out, name)
    if old is None:
        enter_run(out, "note", {"name": name, "value": value})
    else:
        _need(old["value"] == value, f"STOP: {name} has changed")


def _noted(out, name):
    return next((e["body"] for e in read_run(out) if e["phase"] == "note" and e["body"]["name"] == name), None)


def _keep(out, name, value):
    P, path = _pilot(), out / f"runner-{name}.json"
    raw = P.encode(value)
    if path.exists():
        _need(path.read_bytes() == raw, f"STOP: {name} has changed")
    else:
        write_once(path, raw, stale=True)
    _note(out, name, P.sha(raw))


def _kept(out, name):
    raw, note = (out / f"runner-{name}.json").read_bytes(), _noted(out, name)
    _need(note is not None and note["value"] == _pilot().sha(raw), f"STOP: digest of {name}")
    return json.loads(raw)


def _views(out, entries, key=None):
    """Views of the verified roots, and the others with the place of the refusal."""
    run, views, refused = read_run(out, fresh=True), [], []
    for entry in entries:
        try:
            views.append(verify_complete_root(out, entry, run=run, key=key))
        except (ValueError, KeyError, TypeError, OSError) as error:
            refused.append({**{k: entry[k] for k in ("set", "slot", "root")}, "refused": _place(error)})
    return views, refused


def process_cpu():
    used = [resource.getrusage(who) for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
    return math.fsum(u.ru_utime + u.ru_stime for u in used)


def limit_breach(gpu_s, cpu_s, gpu_bytes, host_bytes):
    for name, value, limit in (("time", gpu_s, GPU_STOP_S), ("CPU", cpu_s, RUNNER_CPU_STOP_S),
                               ("GPU memory", gpu_bytes, GPU_BYTES), ("host memory", host_bytes, HOST_BYTES)):
        if value > limit:
            return f"{name} limit"
    return None


def _charge(part, units=0, cpu_s=0.0, gpu_s=0.0):
    kind = part
    if part in SETS:
        kind = "engineering" if part == "e4_eng" else "held_out" if SETS[part]["held_out"] else "development"
    return {"part": part, "units": units, "cpu_s": cpu_s, "gpu_s": gpu_s, "kind": kind}


def _open_units(run, charges, part):  # Started epochs that no charge covers yet.
    started = sum(e["phase"] == "engineering_epoch" for e in run) if part == "e4_eng" \
        else started_units(run).get(part, 0)
    return started - sum(c["units"] for c in charges if c["part"] == part)


class Meter:
    """CPU of the process and its children; GPU from the lease clock, so no gap can stay uncharged."""

    def __init__(self, out, device, clock=time.time, cpu=process_cpu):
        self.out, self.device, self.clock, self.cpu = out, device, clock, cpu
        self.last, self.part = 0.0, "start"

    def sync(self):
        run, now = read_run(self.out), self.clock()
        charges = read_charges(run)
        self.cpu_s = math.fsum(c["cpu_s"] for c in charges)
        self.gpu_s = math.fsum(c["gpu_s"] for c in charges)
        self.shift = gpu_clock(run, now) - now

    def spent(self):  # Posted charges only: a live value would show the length of the last held-out root.
        return {"cpu_s": self.cpu_s, "gpu_s": self.gpu_s}

    def check(self):
        host = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
        reason = limit_breach(self.clock() + self.shift, self.cpu_s + self.cpu() - self.last,
                              _pilot()._gpu_peak_bytes(self.device) or 0, host)
        if reason:
            raise StageStop(reason)

    def post(self, part):
        run, now, used = read_run(self.out), self.clock(), self.cpu()
        charges = read_charges(run)
        gpu = max(0.0, gpu_clock(run, now) - math.fsum(c["gpu_s"] for c in charges))
        charge = _charge(part, _open_units(run, charges, part), max(0.0, used - self.last), gpu)
        self.last = used
        post_charge(self.out, charge)
        enter_run(self.out, "account", {"now": now})
        self.sync()


def _settle(job, state, alive):
    """Charge what the last start left open: one CPU second per second up to its last sign of life."""
    out = job["out"]
    run = read_run(out)
    names = [n for n in SETS if _open_units(run, read_charges(run), n) > 0] or ["start"]
    mark = max((e["body"]["now"] for e in run if e["phase"] == "account"), default=alive)
    for root in state["roots"]:
        entry = root["entry"]
        if root["status"] == "interrupted" and not _breconciled(run, entry):  # units here, seconds below
            reconcile_attempt(out, entry, _charge(entry["set"], len(_bstarted(_bledger(out, entry, 1)))))
    for name in names:
        run = read_run(out)
        charges, cpu, gpu = read_charges(run), 0.0, 0.0
        if name == names[-1]:
            cpu = max(0.0, alive - mark)
            gpu = max(0.0, gpu_clock(run, alive) - math.fsum(c["gpu_s"] for c in charges))
        post_charge(out, _charge(name, _open_units(run, charges, name), cpu, gpu))
    # From here on this process pays, from its own beginning: the pause between two starts is no CPU time.
    enter_run(out, "account", {"now": max(alive, mark, job["meter"].clock() - job["meter"].cpu())})


def _allowances(job):
    out, run = job["out"], read_run(job["out"])
    charges = read_charges(run)

    def spent(field, *kinds):
        return math.fsum(c[field] for c in charges if c["kind"] in kinds)

    kinds = ("development",) if _noted(out, "e4_d3") else ("engineering", "development")
    units, finished = spent("units", *kinds), _noted(out, "lock") is not None
    left = {"cpu": 3600 * remaining_allowance(charges),
            "gpu": GPU_STOP_S - gpu_clock(run, job["meter"].clock())}
    unused = {"cpu": 3600 * OVERHEAD_CPU_H - spent("cpu_s", "start", "engineering", "fits", "publication"),
              "gpu": GPU_FITS_S - spent("gpu_s", "fits", "publication")}
    return {name: {"left_s": left[name],
                   "rate_s": spent(f"{name}_s", *kinds) / units if units else 3600 * PILOT_GPU_H_PER_UNIT,
                   "unused_s": 0.0 if finished else max(0.0, unused[name])} for name in left}


def _state(job):
    out = job["out"]
    state = continuation_state(out, job["roster"], job["runner"], job["lease"], job["digests"], _allowances(job))
    own = [e["body"]["reason"] for e in read_run(out) if e["phase"] == "stop"]
    return dict(state, stops=[*state["stops"], *(r for r in own if r not in state["stops"])])


def _gate(job, kind, **known):  # From the ledger, once, without a person.
    out, name = job["out"], f"{kind}_gate"
    if _noted(out, name) is None:
        _note(out, name, check_gate(kind, read_charges(read_run(out)), **known))
    flags = [v for v in _noted(out, name)["value"].values() if type(v) is bool]
    if not flags or not all(flags):
        raise StageStop(f"the {kind} gate fails")


def run_engineering(job):
    out, sizes = job["out"], []
    job["meter"].part = "e4_eng"
    for entry in (e for e in job["roster"]["entries"] if e["set"] == "e4_eng"):
        root = entry["root"]
        if _noted(out, f"engineering-{root}") is None:
            opened = sum(e["phase"] == "engineering_open" and e["body"]["root"] == root for e in read_run(out))
            if opened >= 2:
                raise StageStop("an engineering root was interrupted twice")
            enter_run(out, "engineering_open", {"root": root})
            _note(out, f"engineering-{root}", run_engineering_root(job, entry, opened + 1))
            job["meter"].post("e4_eng")
        sizes.append(_noted(out, f"engineering-{root}")["value"])
    if max(sizes) > RECORD_LIMIT:
        raise StageStop("a record can exceed the sealed size")
    phases = [e["phase"] for e in read_run(out)]
    interrupted = phases.count("engineering_open") - len(sizes)
    _gate(job, "start", engineering_completed=phases.count("engineering_epoch") - interrupted)
    job["meter"].part = "start"


def _sweep(job, name, entries, work, label="roots"):
    """All roots of one phase. Held-out charges and progress lines come in blocks, never for one root."""
    meter, step = job["meter"], BLOCK if SETS[name]["held_out"] else 1
    meter.part = name
    for closed, entry in enumerate(entries, 1):
        work(job, entry, job["attempts"].get((name, entry["slot"]), 1))
        if closed % step == 0 or closed == len(entries):
            meter.post(name)
            print(f"{name} {label}: {closed} closed", flush=True)
    meter.part = "start"


def _publish(job, name, make, check):
    """Write the digest file, then wait for the receipt on the running clock."""
    out, meter = job["out"], job["meter"]
    digest, receipt = out / "digests" / f"{name}.json", out / "receipts" / f"{name}.json"
    meter.part = "publication"
    for folder in (digest.parent, receipt.parent):
        if not folder.exists():
            new_folder(folder)
    if not digest.exists():
        write_once(digest, _pilot().encode({"name": name, "sha256": make()}), stale=True)
    used, began = math.fsum(c["gpu_s"] for c in read_charges(read_run(out))
                            if c["kind"] in ("fits", "publication")), meter.clock()
    while not receipt.exists():
        meter.check()
        if used + meter.clock() - began > GPU_FITS_S:
            raise StageStop(f"no receipt of the {name} within the allowance")
        time.sleep(POLL_S)
    try:
        check(out, receipt)
    except ValueError:
        raise StageStop(f"the receipt of the {name} does not match") from None
    job["receipts"][name] = receipt
    meter.post("publication")
    _note(out, name)
    meter.part = "start"


def _fork(job, entry, attempt):
    if run_prefix(job, entry, attempt):
        run_fork_branches(job, entry, attempt)


def _arms(job, entry, attempt):
    if run_prefix(job, entry, attempt):
        run_timing_arms(job, entry, attempt)


def _develop(job, todo):  # Engineering, D1, D2, D3 and all fits. Ends with the bundle on disk.
    P, out, meter, roster = _pilot(), job["out"], job["meter"], job["roster"]

    def views(name):
        return _views(out, [e for e in roster["entries"] if e["set"] == name])[0]

    run_engineering(job)
    _sweep(job, "e4_d1", todo("e4_d1"), _fork)
    _sweep(job, "e4_d2", todo("e4_d2"), _fork)
    meter.part = "fits"
    d1, d2 = views("e4_d1"), views("e4_d2")
    q2 = {str(c): fit_predictor_pair(d1, c, 10) for c in (3, 5, 7)}
    q1 = {str(c): fit_predictor_pair(d2, c, 12) for c in CALLS}
    fitted = {"q2": q2, "q2_transfer": fit_transfer_pairs(d1), "prefix_rule": fit_prefix_rule(d1), "q1": q1}
    _note(out, "predictors", P.sha(P.encode(fitted)))
    meter.post("fits")
    job["choose"] = lambda c, p, z: _choose(q1, None, c, p, z)
    _sweep(job, "e4_d3", todo("e4_d3"), _arms)
    _note(out, "e4_d3")
    meter.part = "fits"
    _keep(out, "bundle", {
        "schema": "paperc_sgd_dl_e4_freeze/v1", **fitted, **fit_decisions(views("e4_d3"), q1),
        "roster_sha256": roster["sha256"],
        "environment": next(e["body"] for e in read_run(out) if e["phase"] == "environment"),
        "bootstrap_seed": BOOTSTRAP_SEED, "minimum_effects": MINIMUM_EFFECTS,
        "public_key_sha256": P.sha(Path(job["certificate"]).read_bytes()), **job["frozen"]})
    meter.post("fits")


def _recommendations(bundle, entry, z):
    c, p = str(entry["checkpoint"]), entry["p"]
    return {**{name: {t: int(recommend(bundle[name][c], t, p, z)) for t in TARGETS}
               for name in ("q2", "q2_transfer")}, "prefix_rule": bundle["prefix_rule"][c][str(p)]}


def _phases(job, step):
    """The order of events of section 4, from the first open root on."""
    out, meter, receipts = job["out"], job["meter"], job["receipts"]
    job["data"], environment = job["open"]()
    if not any(e["phase"] == "environment" for e in read_run(out)):
        enter_run(out, "environment", environment)
    meter.post("start")
    queue = ([step["restart"]] if step["restart"] else []) + step["next"]

    def todo(name):
        return [e for e in queue if e["set"] == name]

    if not (out / "digests" / "freeze.json").exists():
        _develop(job, todo)
    bundle = _kept(out, "bundle")
    _publish(job, "freeze", lambda: write_freeze(out, bundle), require_freeze_receipt)
    _gate(job, "h2")
    job["choose"] = lambda c, p, z: _choose(bundle["q1"], bundle, c, p, z)
    ready = [e for e in step["prepared"] if e["set"] == "e4_h2"]

    def prefix(job, entry, attempt):
        if run_prefix(job, entry, attempt):
            z = _checkpoint(job, entry, attempt)[2]
            record_recommendation(out, entry, attempt, _recommendations(bundle, entry, z), receipts["freeze"])
            ready.append(entry)

    _sweep(job, "e4_h2", todo("e4_h2"), prefix, "prefixes")
    _publish(job, "lock", lambda: lock_predictions(out, job["roster"], receipts["freeze"]), require_lock_receipt)
    _sweep(job, "e4_h2", sorted(ready, key=lambda e: e["slot"]), run_fork_branches, "branches")
    _sweep(job, "e4_h1", todo("e4_h1"), _arms)


def _place(error):
    at = error.__traceback__
    while at.tb_next and at.tb_next.tb_frame.f_code.co_name not in ("require", "_need", "_bneed"):
        at = at.tb_next
    return f"{type(error).__name__} at {Path(at.tb_frame.f_code.co_filename).name}:{at.tb_lineno}"


def _seal_detail(out, error, certificate):
    """The full text of a stop after the freeze, for the diagnosis once the seal is open."""
    try:
        raw, _content = _bcover(out, {"stop": f"{_place(error)}: {error}"[:4000]}, certificate)
        enter_run(out, "stop_detail", {"sealed": base64.b64encode(raw).decode()})
    except (ValueError, OSError):
        pass  # the stop itself is recorded in any case


def _finish(job, stop=None, step=None):
    out, meter = job["out"], job["meter"]
    if stop:
        enter_run(out, "stop", {"reason": stop})
    try:
        meter.post(meter.part)
    except ValueError:
        pass  # the charge is recorded; the limit is a stop already
    if step is None:
        state = _state(job)
        record_next_step(out, state)
        step = next_step(state)
    if step["action"] == "terminal":  # also when a STOP comes before the freeze
        write_terminal_record(out, job["roster"], job["runner"], step)
    release_lease(out, meter.clock())
    return step


def _may_be_ours(pid):
    try:
        return os.stat(f"/proc/{pid}").st_uid == os.getuid()
    except FileNotFoundError:
        return True  # just ending


def _gpu_free(device, limit=60.0):
    """Has the earlier runner let go of the card? Asked before this process touches it. Processes of others may
    stay (R1-CARD-SHARE). An unclear answer is asked again and then counts as not free."""
    end = time.monotonic() + limit
    while device == "cuda":
        try:
            found = subprocess.run(["nvidia-smi", "--query-compute-apps=pid", "--format=csv,noheader"],
                                   capture_output=True, text=True, timeout=60)
            if found.returncode == 0 and not any(_may_be_ours(int(line)) for line in found.stdout.split("\n")
                                                 if line.strip()):
                return True
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
        if time.monotonic() >= end:
            return False
        time.sleep(1.0)
    return True


def run_stage(out, data, roster, *, design, receipt, lease, digests, certificate, frozen, device="cuda",
              factory=None, tests_s=TEST_CPU_S, clock=time.time, cpu=process_cpu):
    """Start or continue the stage. design, receipt: paths. data() opens the images and is called only after
    the design receipt."""
    out = Path(out)
    verify_orders_e4(roster)
    require_design_receipt(design, receipt)
    if not out.exists():
        new_folder(out)
    with open(out / "runner.lock", "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)  # held until the process ends, however it ends
        except OSError:
            raise StageStop("the earlier runner has not ended") from None
        job = {"out": out, "open": data, "roster": roster, "lease": lease["id"], "digests": digests,
               "certificate": certificate, "frozen": frozen, "device": device, "factory": factory,
               "config": _pilot().sha(_pilot().encode(digests)), "receipts": {}, "attempts": {},
               "runner": {"ended": True, "gpu_free": _gpu_free(device)},
               "meter": Meter(out, device, clock, cpu)}
        # The last sign of life: the ledger, or the mark that the wrapper sets when the runner has ended.
        alive = max(p.stat().st_mtime for p in (out / "run.jsonl", out / "runner.end") if p.exists()) \
            if (out / "run.jsonl").exists() else None
        if alive is None:
            open_lease(out, lease["id"], digests, lease["acquired_at"])
        else:
            mend_run_ledger(out)
            enter_last_receipt(out, roster["entries"])
        try:
            if not any(c["kind"] == "tests" for c in read_charges(read_run(out, fresh=True))):
                post_charge(out, _charge("tests", cpu_s=tests_s))
                enter_run(out, "account", {"now": clock() if alive is None else alive})
            _keep(out, "roster", roster)
            state = _state(job)
            if alive is not None:
                _settle(job, state, alive)
                state = _state(job)
            job["meter"].sync()
            record_next_step(out, state)
            step = next_step(state)
            if step["action"] == "terminal":
                return _finish(job, step=step)
            job["attempts"] = {(r["entry"]["set"], r["entry"]["slot"]): r["attempt"] or 1 for r in state["roots"]}
            if step["restart"]:
                job["attempts"][step["restart"]["set"], step["restart"]["slot"]] = 2
            _phases(job, step)
            return _finish(job)
        except Exception as error:
            hidden = (out / "digests" / "freeze.json").exists() and not isinstance(error, StageStop)
            text = _place(error) if hidden else f"{_place(error)}: {error}"
            if isinstance(error, StageStop):
                text = str(error)
            if hidden:
                _seal_detail(out, error, certificate)
            if not isinstance(error, ValueError):  # not a STOP of the request: the rule decides at the next start
                raise StageStop(f"interrupted, {text}") from None
        return _finish(job, text)


def summarize_e4(out, roster, key, *, breach=False):
    """The report from raw records. Only verified roots reach score_e4; the others count as missing."""
    out, views, refused, statuses = Path(out), {}, [], {}
    for name in SET_ORDER:  # the clear sets are counted too; their views went into the fits before the freeze
        views[name], bad = _views(out, [e for e in roster["entries"] if e["set"] == name],
                                  key if SETS[name]["held_out"] else None)
        refused += bad
        statuses.update({f"{name}/{v['slot']}": "empty" if v["empty"] else "complete" for v in views[name]})
    statuses.update({f"e4_eng/{e['slot']}": "complete" for e in roster["entries"]
                     if e["set"] == "e4_eng" and _noted(out, f"engineering-{e['root']}") is not None})
    run = read_run(out)
    started = {**started_units(run), "e4_eng": sum(e["phase"] == "engineering_epoch" for e in run)}
    return {"report": score_e4(_kept(out, "bundle"), views["e4_h2"], views["e4_h1"], roster, statuses,
                               breach=breach),
            "refused": refused, "units": {"planned": estimate_e4_cost()["parts"], "started": started}}


def refuse_test_batch(folder):  # Looks at names only.
    folder = Path(folder)
    _need(folder.is_dir() and not folder.is_symlink(), "STOP: the training folder is a link or missing")
    for path in folder.rglob("*"):
        _need(not path.is_symlink() and not path.name.lower().startswith("test_batch"),
              "STOP: the training folder holds test_batch or a link")


def code_digests():
    P = _pilot()
    paths = (Path(__file__), Path(P.__file__), Path(_restore().__file__))
    return {f"r1/c3/{path.name}": P.sha(path.read_bytes()) for path in paths}


def _main_run(args):
    P, S = _pilot(), _restore()
    refuse_test_batch(args.train_dir)
    receipt, source = args.design_receipt, args.design_receipt.with_name("design.json")
    require_design_receipt(source, receipt)
    raw = source.read_bytes()
    design, code, lease = json.loads(raw), code_digests(), json.loads(args.lease.read_bytes())
    _need(len(args.commit) == 40 and design["commit"] == args.commit, "STOP: commit")
    _need(design["code_sha256"] == code, "STOP: code digest")
    _need(args.device != "cuda" or lease["device"] == os.environ.get("CUDA_VISIBLE_DEVICES"),
          "STOP: the visible device is not the leased one")
    tests = args.design_receipt.with_name("tests.jsonl")
    tests_s = tests_cpu_used(tests) if tests.exists() else TEST_CPU_S
    _need(tests_s <= TEST_CPU_S, "the test allowance is used up")
    inputs = {str(path.relative_to(args.train_dir)): P.sha(path.read_bytes())
              for path in sorted(args.train_dir.rglob("*")) if path.is_file()}

    def data():
        import torch
        S.configure(args.device)
        if args.device == "cuda":  # the measured ceiling as a hard one too; others may use the card
            torch.cuda.set_per_process_memory_fraction(
                GPU_BYTES / torch.cuda.get_device_properties(0).total_memory, 0)
        try:
            S.load_training(args.train_dir, "test")
        except PermissionError:
            pass
        else:
            raise StageStop("test split is accessible")
        tensors, info = S.load_training(args.train_dir)
        environment = S.pins(args.device, info, args.commit)
        return tuple(t.to(args.device, dtype=torch.float32).div_(255) if i % 2 == 0 else t.to(args.device)
                     for i, t in enumerate(tensors)), environment

    try:
        step = run_stage(
            args.out, data, design["roster"], design=source, receipt=receipt, lease=lease, tests_s=tests_s,
            digests={"code": P.sha(P.encode(code)), "input": P.sha(P.encode(inputs)), "design": P.sha(raw)},
            certificate=args.public_key, device=args.device,
            frozen={"code_sha256": code, "inputs": inputs, "template_sha256": design["template_sha256"]})
    except StageStop as stop:
        print("STOPPED", stop)
        return 1
    print("ENDED", step["reason"])
    return 0 if step["reason"] == "no root remains" else 2


def _main_score(args):
    P, out = _pilot(), args.out
    try:
        _bopen_run(out)
    except ValueError:
        pass
    else:
        raise ValueError("no terminal record: the seal stays closed")
    require_cpu_room(out, SCORING_RESERVE_S)
    log = json.loads(args.sessions.read_bytes())
    label = blindness_label(log["sessions"], log["seen"], log.get("breaches", ()))
    report = summarize_e4(out, _kept(out, "roster"), args.key, breach=label == NOT_BLIND)
    raw = P.encode({**report, "blindness": label})
    post_charge(out, _charge("scoring", cpu_s=process_cpu()))  # above the stop this raises: not scored
    write_once(out / "report.json", raw)
    print("SCORED", P.sha(raw))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="E4 of Paper C")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("roster").add_argument("--out", type=Path, required=True)
    modes.add_parser("test-report").add_argument("--ledger", type=Path, required=True)
    run = modes.add_parser("run")
    for name in ("--train-dir", "--out", "--design-receipt", "--public-key", "--lease"):
        run.add_argument(name, type=Path, required=True)
    run.add_argument("--commit", required=True)
    run.add_argument("--device", choices=("cpu", "cuda"), required=True)
    scoring = modes.add_parser("score")
    for name in ("--out", "--key", "--sessions"):
        scoring.add_argument(name, type=Path, required=True)
    args = parser.parse_args(argv)
    if args.mode == "run":
        return _main_run(args)
    if args.mode == "score":
        return _main_score(args)
    if args.mode == "roster":
        roster = plan_e4_roots()
        verify_orders_e4(roster)
        write_once(args.out, _pilot().encode(roster))
        print("ROSTER", roster["sha256"])
        return 0
    used = tests_cpu_used(args.ledger)
    print(json.dumps({"tests_cpu_s": used, "left_s": TEST_CPU_S - used}, sort_keys=True))
    return 0 if used <= TEST_CPU_S else 1


if __name__ == "__main__":
    sys.exit(main())
