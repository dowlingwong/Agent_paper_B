"""Paper C exact controls: frozen predictions and exact discrete scoring (local/20261217-36).

Tier 2 engineering for the exact-controls program of the 16 Dec 2026 Science design
ruling (sections 4 and 5).  ``predict`` uses only the stated one- and two-step
formulas, exact transitions and development-grid baseline tuning; it never calls a
full-horizon solver.  ``score`` requires the published prediction commit and a
PLAN row, then computes the discrete validation grid once and reports every
endpoint, including failed predictions and support conditions.

All arithmetic is exact rational arithmetic.  The shared kernels are the accepted
``r1.c3.dacbench`` module.  No validation cell is computed by this file's tests or
by ``predict``; a continuous-boundary root-isolation claim is explicitly outside
the discrete stage and must be costed separately.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import resource
import subprocess
import sys
import time
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from typing import Any, Mapping, Sequence

from r1.c3 import dacbench as db

PRED_SCHEMA = "paperc_exact_controls_prediction/v1"
SCORE_SCHEMA = "paperc_exact_controls_score/v1"
ATTEMPT_SCHEMA = "paperc_exact_controls_attempt/v1"
FAILURE_SCHEMA = "paperc_exact_controls_failure/v1"
PLAN_ROW_ID = "R1-PAPERC-EXACT-CONTROLS"
MAX_CPU_LIMIT_SECONDS = 1800
EXPECTED_GRID_COUNTS = {
    "bit_configs": 24,
    "bit_nonterminal_score_budget_rows": 3312,
    "bit_action_rows_before_reuse": 37904,
    "toy_cells": 32,
    "toy_complete_sequences": 2480,
}

BIT_TASKS = ("LO", "OM")
BIT_N = (14, 22)
BIT_RADII = {"full": None, "restricted": (1, 2, 5, 9)}
BIT_H = (4, 7, 12)

TOY_C = (F(3, 4), F(5, 4))
TOY_RATE_SETS = {
    "two": (F(1, 5), F(4, 5)),
    "three": (F(1, 6), F(1, 2), F(5, 6)),
}
TOY_BETA = (F(1, 7), F(2, 7), F(4, 7), F(6, 7))
TOY_H = (3, 5)

DEV_BIT_N = (10, 20, 50)
DEV_BIT_H = (2, 3, 5, 10, 20, 40)
DEV_BIT_RADII = {
    10: tuple(range(1, 11)),
    20: tuple(range(1, 21)),
    50: (1, 2, 4, 8, 16),
}
STATIC_BIT_RADII = (1, 2)

TOY_STATIC_C = F(1)
TOY_STATIC_H = 2
TOY_STATIC_BETA = (F(1, 10), F(3, 8), F(3, 5))

BIT_WEIGHT_NOTE = "natural initial laws: LO geometric with terminal mass; OM binomial"
TRIGGER_NOTE = {
    "LO": "never flags",
    "OM": "|2i-n| <= n/5 (exact integer inequality 5*abs(2*i-n) <= n) on active h>=2 decisions",
    "ToySGD": "beta*abs(v'_b) > abs(x'_b) using the immediate predicted update under exact greedy b",
    "immediate_margin": "best two immediate values differ by at most 5% of one fitness unit "
                        "(bit strings: 1/20) or initial ToySGD loss (c/2)",
}
TIE_NOTE = ("greedy and two-step deployment ties choose the smaller action/rate; "
            "static-baseline ties choose the smaller radius/rate; planning first-action sets keep every tie")

DEFINITIONS = {
    "fixed_middle": "one invocation at clock time t=H-h=floor((H-2)/2) if that decision is "
                    "active (h>=2); an inactive or expired time makes no call",
    "uniform_clock": "mean over clock times t0=0,1,...,H-2 of the one-invocation policy at "
                     "t=t0 (eligible h>=2); each run has its own deterministic transitions",
    "immediate_margin": "call when the two best immediate values differ by at most 5% of one "
                        "fitness unit (bit strings: 1/20) or of the initial ToySGD loss (c/2); "
                        "ties fire",
    "deployment_ties": TIE_NOTE,
    "top_10_percent": "within each bit configuration and policy, target = total active decision "
                      "mass / 10; order visited (gap,h,i) by gap descending, then h ascending, "
                      "then i ascending; equal-gap groups are taken whole while remaining >= "
                      "group mass; otherwise the cutoff gap group has selected occupancy = "
                      "occupancy * remaining / group mass; target 0 if no active mass",
    "pools": {
        "OM_conflict_full": {
            "configs": "six full-radius OneMax configurations: n in [14,22], H in [4,7,12]",
            "weights": "equal 1/6 per configuration; conflict fraction count/(nH) averaged over the six",
        },
        "OM_conflict_restricted": {
            "configs": "six restricted-radius [1,2,5,9] OneMax configurations: n in [14,22], H in [4,7,12]",
            "weights": "equal 1/6 per configuration; conflict fraction count/(nH) averaged over the six",
        },
        "OM_rolling_two_step_gain": {
            "configs": "all twelve OneMax configurations",
            "weights": "equal 1/12 per configuration",
        },
        "OM_first_gap_full": {
            "configs": "six full-radius OneMax configurations",
            "weights": "ratio of equally weighted sums (each configuration weight 1 then divide by summed D)",
        },
        "ToySGD_discrete": {
            "configs": "all 32 ToySGD cells",
            "weights": "equal 1/32 per cell; reversal error count over all cells",
        },
    },
}

LEADINGONES_CONDITION = {
    "G_subset_L_every_config": True,
    "every_exact_greedy_choice_has_zero_regret": True,
    "violation_blocks_qualification": True,
    "condition": "for every LeadingOnes configuration, state i<n and horizon 1<=h<=H, "
                 "G(i) is a subset of L_h(i) and every radius r in G(i) has zero h-step regret",
}
Q2_CONDITION = {
    "OneMax": {
        "positive_signed_gain": True,
        "strictly_above_feature_blind_benchmark": True,
        "flagged_and_unflagged_active_support": True,
        "otherwise": "withheld",
        "benchmark": "feature-blind active-only flag probability over active decisions with the "
                     "same expected number of calls (flagged mass / active mass) multiplied by "
                     "expected greedy-relative gain; all-slot flag probability reported next to "
                     "it; active-only is not stricter where a gain is negative",
    },
    "ToySGD": {
        "positive_signed_gain": True,
        "strictly_above_feature_blind_benchmark": True,
        "flagged_and_unflagged_active_support": True,
        "otherwise": "withheld",
        "benchmark": "shared flag probability within (c,A,H,time) across momenta, unchanged",
    },
}
Q1_CONDITION = {
    "OneMax": {
        "candidate": "first_flagged",
        "strictly_above": ["b", "first_eligible", "fixed_middle",
                           "uniform_clock", "immediate_margin"],
        "b_is_exact_greedy": True,
        "otherwise": "withheld",
    },
    "ToySGD": {
        "candidate": "first_flagged",
        "strictly_above": ["b", "first_eligible", "fixed_middle",
                           "uniform_clock", "immediate_margin"],
        "b_is_exact_greedy": True,
        "otherwise": "withheld",
    },
}
IDENTITY_CONDITION = {
    "applies_to": ["greedy_b", "rolling_two_step_l", "static"],
    "required": True,
    "condition": "for every bit configuration and every listed policy, D equals the summed "
                 "occupancy-weighted gaps and the final occupancy value equals the policy value",
    "else": "blocks qualification",
}


def code_binding() -> dict[str, Any]:
    """Bind the exact implementation and score schema used to build the predictions."""
    control = Path(__file__).resolve()
    dac = Path(db.__file__).resolve()
    return {
        "paperc_exact_controls": {
            "path": "r1/c3/paperc_exact_controls.py",
            "sha256": _sha(control.read_bytes()),
        },
        "dacbench": {
            "path": "r1/c3/dacbench.py",
            "sha256": _sha(dac.read_bytes()),
        },
        "python_version": platform.python_version(),
        "score_schema": SCORE_SCHEMA,
    }


def verify_code_binding(pred_doc: Mapping[str, Any]) -> dict[str, Any]:
    declared = pred_doc.get("code")
    if not isinstance(declared, Mapping):
        raise _err("code_binding_missing", "code")
    expected = code_binding()
    for name in ("paperc_exact_controls", "dacbench"):
        item = declared.get(name)
        if not isinstance(item, Mapping):
            raise _err("code_binding_missing", name)
        if item.get("path") != expected[name]["path"]:
            raise _err("code_binding_mismatch", f"{name}.path")
        if item.get("sha256") != expected[name]["sha256"]:
            raise _err("code_binding_mismatch", f"{name}.sha256")
    if declared.get("python_version") != expected["python_version"]:
        raise _err("code_binding_mismatch", "python_version")
    if declared.get("score_schema") != SCORE_SCHEMA:
        raise _err("code_binding_mismatch", "score_schema")
    return dict(declared)


class ExactControlsError(ValueError):
    def __init__(self, code: str, detail: str = ""):
        self.code = str(code)
        self.detail = str(detail)
        super().__init__(self.code)


def _err(code: str, detail: str = "") -> ExactControlsError:
    return ExactControlsError(code, detail)


def _s(x: Any) -> str:
    return str(x)


def _frac(x: Any) -> F:
    if isinstance(x, F):
        return x
    if isinstance(x, int) and not isinstance(x, bool):
        return F(x)
    if isinstance(x, str):
        return F(x)
    raise ExactControlsError("invalid_rational", repr(x))


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def _strict_json(raw: bytes, what: str):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise _err("input_json_invalid", f"{what}: duplicate key {k!r}")
            out[k] = v
        return out

    def constant(value):
        raise _err("input_json_invalid", f"{what}: non-finite constant")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except ExactControlsError:
        raise
    except (UnicodeDecodeError, ValueError) as exc:
        raise _err("input_json_invalid", f"{what}: {exc}") from exc


# --------------------------------------------------------------------------- grids


def _radii_for(n: int, family: str) -> tuple[int, ...]:
    if family == "full":
        return tuple(range(1, n + 1))
    if family == "restricted":
        return BIT_RADII["restricted"]
    raise _err("grid_invalid", f"unknown radii family {family!r}")


def bit_configs(task: str | None = None) -> list[dict[str, Any]]:
    tasks = (task,) if task else BIT_TASKS
    out = []
    for t in tasks:
        for n in BIT_N:
            for fam in ("full", "restricted"):
                radii = _radii_for(n, fam)
                for h in BIT_H:
                    out.append({
                        "key": f"{t}:n{n}:{fam}:H{h}", "task": t, "n": n,
                        "radii_family": fam, "radii": list(radii), "H": h,
                    })
    return out


def toy_configs() -> list[dict[str, Any]]:
    out = []
    for c in TOY_C:
        for aset, rates in TOY_RATE_SETS.items():
            for beta in TOY_BETA:
                for h in TOY_H:
                    out.append({
                        "key": f"ToySGD:c{_s(c)}:A{aset}:b{_s(beta)}:H{h}",
                        "c": _s(c), "action_set": aset, "rates": [_s(r) for r in rates],
                        "beta": _s(beta), "H": h,
                    })
    return out


def grid_counts() -> dict[str, int]:
    nonterminal = 0
    action_rows = 0
    for cfg in bit_configs():
        n, h, a = cfg["n"], cfg["H"], len(cfg["radii"])
        nonterminal += n * h
        action_rows += n * h * a
    toy_cells = len(toy_configs())
    toy_sequences = 0
    for cfg in toy_configs():
        toy_sequences += len(cfg["rates"]) ** cfg["H"]
    return {
        "bit_configs": len(bit_configs()),
        "bit_nonterminal_score_budget_rows": nonterminal,
        "bit_action_rows_before_reuse": action_rows,
        "toy_cells": toy_cells,
        "toy_complete_sequences": toy_sequences,
    }


def _check_result_counts(bit_results: Sequence[Mapping[str, Any]],
                         toy_results: Sequence[Mapping[str, Any]]) -> None:
    """Refuse a scoring run that lost a configuration, row, cell or sequence."""
    nonterminal = sum(len(r["map"]) for r in bit_results)
    action_rows = sum(len(r["map"]) * len(r["radii"]) for r in bit_results)
    actual = {
        "bit_configs": len(bit_results),
        "bit_nonterminal_score_budget_rows": int(nonterminal),
        "bit_action_rows_before_reuse": int(action_rows),
        "toy_cells": len(toy_results),
        "toy_complete_sequences": int(sum(int(r["sequences"]) for r in toy_results)),
    }
    for key, expected in EXPECTED_GRID_COUNTS.items():
        if actual.get(key) != int(expected):
            raise _err("grid_incomplete", f"{key}: {actual.get(key)} != {expected}")
    if len({r["key"] for r in bit_results}) != len(bit_results):
        raise _err("grid_incomplete", "duplicate bit configuration")
    if len({r["key"] for r in toy_results}) != len(toy_results):
        raise _err("grid_incomplete", "duplicate ToySGD cell")
    for rec in bit_results:
        n, H = int(rec["n"]), int(rec["H"])
        if len(rec["map"]) != n * H or len(set((int(r["i"]), int(r["h"])) for r in rec["map"])) != n * H:
            raise _err("grid_incomplete", f"bit map incomplete: {rec['key']}")
    for rec in toy_results:
        if "rates" not in rec or int(rec["sequences"]) != len(rec["rates"]) ** int(rec["H"]):
            raise _err("grid_incomplete", f"toy sequences incomplete: {rec['key']}")


def validate_score_input(pred_doc: Mapping[str, Any]) -> dict[str, Any]:
    """Cheap preflight guards before the attempt receipt and before any validation cell."""
    verify_code_binding(pred_doc)
    _validate_prediction_conditions(pred_doc)
    expected_bindings = prediction_bindings()
    for key in ("schema", "grid", "weights", "formulas", "triggers", "ties",
                "baselines_development_only", "continuous_boundaries",
                "definitions", "code"):
        if pred_doc.get(key) != expected_bindings[key]:
            raise _err("prediction_binding_mismatch", key)
    declared = grid_counts()
    if dict(declared) != EXPECTED_GRID_COUNTS:
        raise _err("grid_incomplete", "grid_counts differ from the expected complete grid")
    bit_cfgs = list(bit_configs())
    toy_cfgs = list(toy_configs())
    if len(bit_cfgs) != EXPECTED_GRID_COUNTS["bit_configs"] or \
            len({str(c.get("key")) for c in bit_cfgs}) != len(bit_cfgs):
        raise _err("grid_incomplete", "bit configuration list incomplete")
    if len(toy_cfgs) != EXPECTED_GRID_COUNTS["toy_cells"] or \
            len({str(c.get("key")) for c in toy_cfgs}) != len(toy_cfgs):
        raise _err("grid_incomplete", "ToySGD cell list incomplete")
    return expected_bindings


# --------------------------------------------------------------------------- exact bit-string helpers


def _maximizers(values: Mapping[int, F]) -> tuple[int, ...]:
    best = max(values.values())
    return tuple(sorted(r for r, v in values.items() if v == best))


def one_two_step(task: str, n: int, radii: Sequence[int]) -> dict[str, Any]:
    """Q_1, V_1, Q_2, V_2 from the exact transition kernel only (no full solve)."""
    rr = db.normalize_radii(radii, n)
    q1: dict[int, dict[int, F]] = {}
    v1: list[F] = [F(0)] * (n + 1)
    for i in range(n):
        row = {}
        for r in rr:
            tr = db.transition(task, n, i, r)
            row[r] = sum((p * F(j) for j, p in tr.items()), F(0))
        q1[i] = row
        v1[i] = max(row.values())
    v1[n] = F(n)
    q2: dict[int, dict[int, F]] = {}
    v2: list[F] = [F(0)] * (n + 1)
    for i in range(n):
        row = {}
        for r in rr:
            tr = db.transition(task, n, i, r)
            row[r] = sum((p * v1[j] for j, p in tr.items()), F(0))
        q2[i] = row
        v2[i] = max(row.values())
    v2[n] = F(n)
    greedy = {i: _maximizers(q1[i]) for i in range(n)}
    two = {i: _maximizers(q2[i]) for i in range(n)}
    return {"radii": rr, "q1": q1, "v1": v1, "q2": q2, "v2": v2,
            "greedy_sets": greedy, "two_step_sets": two,
            "greedy_radius": {i: min(greedy[i]) for i in range(n)},
            "two_step_radius": {i: min(two[i]) for i in range(n)}}


def _initial_distribution(task: str, n: int) -> list[F]:
    dist = db.initial_score_distribution(task, n)
    return [dist.get(i, F(0)) for i in range(n + 1)]


def _expected(dist: Sequence[F], values: Sequence[F]) -> F:
    return sum((p * v for p, v in zip(dist, values)), F(0))


def _apply_operator(task: str, n: int, radius_map: Mapping[int, int],
                    values: Sequence[F]) -> list[F]:
    out = [F(0)] * (n + 1)
    for i in range(n):
        out[i] = sum((p * values[j]
                      for j, p in db.transition(task, n, i, radius_map[i]).items()), F(0))
    out[n] = values[n]
    return out


def _bit_solution(task: str, n: int, radii: Sequence[int], H: int):
    return db.solve(task, n, radii, H)


def _bit_action_fn(sol, policy: str, *, static_radius: int | None = None):
    n = sol.n
    greedy = {i: min(sol.myopic_radii(i)) for i in range(n)}
    if policy == "greedy":
        return lambda i, h: greedy[i]
    if policy == "static":
        if static_radius is None:
            raise _err("static_radius_missing")
        return lambda i, h: int(static_radius)
    if policy == "two_step":
        if sol.horizon >= 2:
            q2 = sol.q_tables[1]
            two = {}
            for i in range(n):
                best = max(q2[i].values())
                two[i] = min(r for r, v in q2[i].items() if v == best)
        else:
            two = dict(greedy)
        return lambda i, h: two[i] if h >= 2 else greedy[i]
    raise _err("policy_invalid", policy)


def _policy_tables(task: str, n: int, action_at, H: int) -> list[list[F]]:
    tables = [[F(i) for i in range(n + 1)]]
    for h in range(1, H + 1):
        prev = tables[-1]
        cur = [F(0)] * (n + 1)
        for i in range(n):
            cur[i] = sum((p * prev[j]
                          for j, p in db.transition(task, n, i, action_at(i, h)).items()), F(0))
        cur[n] = F(n)
        tables.append(cur)
    return tables


def _top10(entries: list[tuple[F, int, int, F]], total_mass: F) -> dict[str, Any]:
    """Largest 10% of visited decision mass by gap, with proportional cutoff ties."""
    if total_mass <= 0:
        return {"target_mass": "0", "selected": [], "cutoff_gap": None,
                "selected_mass": "0", "note": "no active decision mass"}
    target = total_mass / 10
    ordered = sorted(entries, key=lambda e: (-e[0], e[1], e[2]))
    selected: list[dict[str, Any]] = []
    remaining = target
    i = 0
    cutoff = None
    while i < len(ordered) and remaining > 0:
        gap = ordered[i][0]
        group = []
        while i < len(ordered) and ordered[i][0] == gap:
            group.append(ordered[i])
            i += 1
        group_mass = sum((e[3] for e in group), F(0))
        if remaining >= group_mass:
            for g, h, state, occ in group:
                selected.append({"h": h, "state": state, "occupancy": _s(occ),
                                 "gap": _s(g), "selected_occupancy": _s(occ)})
            remaining -= group_mass
        else:
            cutoff = gap
            frac = remaining / group_mass
            for g, h, state, occ in group:
                selected.append({"h": h, "state": state, "occupancy": _s(occ),
                                 "gap": _s(g), "selected_occupancy": _s(occ * frac),
                                 "cutoff_fraction": _s(frac)})
            remaining = F(0)
    return {"target_mass": _s(target), "selected_mass": _s(target - remaining),
            "cutoff_gap": None if cutoff is None else _s(cutoff),
            "selected": selected}


def _bit_ever_conflict_probability(sol, task: str, n: int, action_at,
                                   initial: Sequence[F], H: int) -> F:
    dp: dict[tuple[int, bool], F] = {}
    for i, p in enumerate(initial):
        if p:
            dp[(i, False)] = p
    for h in range(H, 0, -1):
        new: dict[tuple[int, bool], F] = {}
        for (i, flag), p in dp.items():
            if p == 0:
                continue
            if i == n:
                new[(n, flag)] = new.get((n, flag), F(0)) + p
                continue
            g = set(sol.myopic_radii(i))
            l = set(sol.optimal_radii(h, i))
            conflict = not (g & l)
            nf = bool(flag or conflict)
            r = action_at(i, h)
            for j, prob in db.transition(task, n, i, r).items():
                new[(j, nf)] = new.get((j, nf), F(0)) + p * prob
        dp = new
    return sum((p for (i, flag), p in dp.items() if flag), F(0))


def bit_policy_metrics(sol, task: str, n: int, radii: Sequence[int], H: int,
                       action_at, initial: Sequence[F],
                       *, with_occupancy: bool = False) -> dict[str, Any]:
    tables = _policy_tables(task, n, action_at, H)
    ceiling = _expected(initial, sol.value_tables[H])
    policy_value = _expected(initial, tables[H])
    D = ceiling - policy_value
    occ = list(initial)
    stages: list[dict[str, Any]] = []
    occ_by_h: dict[int, list[F]] = {}
    entries: list[tuple[F, int, int, F]] = []
    total_gap = F(0)
    total_active = F(0)
    positive_mass = F(0)
    for h in range(H, 0, -1):
        occ_by_h[h] = list(occ)
        stage_gap = F(0)
        stage_active = F(0)
        stage_pos = F(0)
        occ_map: dict[str, str] = {}
        for i in range(n):
            p = occ[i]
            if p == 0:
                continue
            r = action_at(i, h)
            gap = sol.value_tables[h][i] - sol.q_tables[h - 1][i][r]
            if gap < 0:
                raise _err("negative_gap")
            stage_gap += p * gap
            stage_active += p
            occ_map[str(i)] = _s(p)
            if gap > 0:
                stage_pos += p
            entries.append((gap, h, i, p))
        total_gap += stage_gap
        total_active += stage_active
        positive_mass += stage_pos
        stage = {
            "h": h,
            "active_occupancy_mass": _s(stage_active),
            "expected_gap": _s(stage_gap),
            "gap_share_of_D": _s(stage_gap / D) if D != 0 else None,
            "positive_gap_mass": _s(stage_pos),
        }
        if with_occupancy:
            stage["occupancy"] = occ_map
        stages.append(stage)
        nxt = [F(0)] * (n + 1)
        for i in range(n):
            p = occ[i]
            if p == 0:
                continue
            r = action_at(i, h)
            for j, prob in db.transition(task, n, i, r).items():
                nxt[j] += p * prob
        nxt[n] += occ[n]
        occ = nxt
    final_value = sum((occ[i] * F(i) for i in range(n + 1)), F(0))
    identity_ok = (final_value == policy_value and D == total_gap)
    ever_conflict = _bit_ever_conflict_probability(sol, task, n, action_at, initial, H)
    out = {
        "policy_value": _s(policy_value),
        "ceiling_value": _s(ceiling),
        "D": _s(D),
        "summed_occupancy_weighted_gaps": _s(total_gap),
        "identity_ok": bool(identity_ok),
        "positive_gap_frequency": (
            _s(positive_mass / total_active) if total_active > 0 else None),
        "total_active_decision_mass": _s(total_active),
        "top_10_percent_decision_mass": _top10(entries, total_active),
        "ever_strict_conflict_probability": _s(ever_conflict),
        "stages": stages,
    }
    if with_occupancy:
        out["occupancy_by_h"] = {str(h): [_s(x) for x in occ_by_h[h]] for h in sorted(occ_by_h)}
    return out


def _first_gap_and_recovery(sol, task: str, n: int, initial: Sequence[F], H: int,
                            b_map: Mapping[int, int], l_map_h: Mapping[int, int]) -> dict[str, Any]:
    greedy_action = lambda i, h: b_map[i]
    tables = _policy_tables(task, n, greedy_action, H)
    EV = _expected(initial, sol.value_tables[H])
    EBH = _expected(initial, tables[H])
    D = EV - EBH
    pb_v = _apply_operator(task, n, b_map, sol.value_tables[H - 1])
    first_gap_num = EV - _expected(initial, pb_v)
    aH = {i: min(sol.optimal_radii(H, i)) for i in range(n)}
    pa_b = _apply_operator(task, n, aH, tables[H - 1])
    single_num = _expected(initial, pa_b) - EBH
    pl_b = _apply_operator(task, n, l_map_h, tables[H - 1])
    feasible_l_num = _expected(initial, pl_b) - EBH
    return {
        "D": _s(D),
        "first_gap_numerator": _s(first_gap_num),
        "first_gap_share": _s(first_gap_num / D) if D != 0 else None,
        "oracle_first_recovery_numerator": _s(single_num),
        "oracle_first_recovery_share": _s(single_num / D) if D != 0 else None,
        "feasible_l_recovery_numerator": _s(feasible_l_num),
        "feasible_l_recovery_share": _s(feasible_l_num / D) if D != 0 else None,
    }


# --------------------------------------------------------------------------- ToySGD exact helpers


def _toy_step(x: F, v: F, c: F, beta: F, alpha: F) -> tuple[F, F]:
    v_new = beta * v + alpha * c * x
    x_new = x - v_new
    return x_new, v_new


def _toy_loss(x: F, c: F) -> F:
    return c * x * x / 2


def toy_greedy_action(x: F, v: F, c: F, beta: F, rates: Sequence[F]) -> F:
    best_loss = None
    best_rate = None
    for a in sorted(rates):
        xn, _ = _toy_step(x, v, c, beta, a)
        loss = _toy_loss(xn, c)
        if best_loss is None or loss < best_loss:
            best_loss = loss
            best_rate = a
    assert best_rate is not None
    return best_rate


def toy_greedy_set(x: F, v: F, c: F, beta: F, rates: Sequence[F]) -> tuple[F, ...]:
    vals = {}
    for a in rates:
        xn, _ = _toy_step(x, v, c, beta, a)
        vals[a] = _toy_loss(xn, c)
    best = min(vals.values())
    return tuple(sorted(a for a, loss in vals.items() if loss == best))


def toy_two_step_action(x: F, v: F, c: F, beta: F, rates: Sequence[F]) -> tuple[F, dict[F, F]]:
    per_first: dict[F, F] = {}
    for a1 in sorted(rates):
        x1, v1 = _toy_step(x, v, c, beta, a1)
        best = None
        for a2 in rates:
            x2, _ = _toy_step(x1, v1, c, beta, a2)
            loss = _toy_loss(x2, c)
            if best is None or loss < best:
                best = loss
        per_first[a1] = best
    best_total = min(per_first.values())
    chosen = min(a for a, loss in per_first.items() if loss == best_total)
    return chosen, per_first


def toy_two_step_set(x: F, v: F, c: F, beta: F, rates: Sequence[F]) -> tuple[F, ...]:
    _, per_first = toy_two_step_action(x, v, c, beta, rates)
    best = min(per_first.values())
    return tuple(sorted(a for a, loss in per_first.items() if loss == best))


def toy_first_step_sets(c: F, beta: F, rates: Sequence[F]) -> dict[str, Any]:
    """Frozen greedy and two-step first-action sets using x1/x2 formulas only."""
    x, v = F(1), F(0)
    greedy = toy_greedy_set(x, v, c, beta, rates)
    two = toy_two_step_set(x, v, c, beta, rates)
    return {"greedy_first_set": [_s(a) for a in greedy],
            "two_step_first_set": [_s(a) for a in two],
            "predicted_reversal": bool(set(greedy).isdisjoint(set(two)))}


def toy_simulate(c: F, rates: Sequence[F], beta: F, H: int, action_fn) -> dict[str, Any]:
    x, v = F(1), F(0)
    xs, vs, actions = [x], [v], []
    for h in range(H, 0, -1):
        a = action_fn(x, v, h)
        actions.append(a)
        x, v = _toy_step(x, v, c, beta, a)
        xs.append(x)
        vs.append(v)
    return {"x": xs, "v": vs, "actions": actions,
            "terminal_loss": _toy_loss(x, c), "terminal_utility": -_toy_loss(x, c)}


def _toy_greedy_continuation(x: F, v: F, c: F, beta: F, rates: Sequence[F],
                             steps: int) -> F:
    for _ in range(steps):
        a = toy_greedy_action(x, v, c, beta, rates)
        x, v = _toy_step(x, v, c, beta, a)
    return -_toy_loss(x, c)


def toy_enumerate_sequences(c: F, rates: Sequence[F], beta: F, H: int) -> dict[str, Any]:
    """Exhaustively enumerate sequences, independently check prefix recursion."""
    by_first: dict[F, F] = {}
    prefix_best: dict[tuple[F, ...], F] = {}
    losses: dict[tuple[F, ...], F] = {}

    def rec(prefix: tuple[F, ...], x: F, v: F):
        if len(prefix) == H:
            loss = _toy_loss(x, c)
            losses[prefix] = loss
            return loss
        best = None
        for a in rates:
            xn, vn = _toy_step(x, v, c, beta, a)
            child = rec(prefix + (a,), xn, vn)
            best = child if best is None or child < best else best
        prefix_best[prefix] = best
        return best

    rec((), F(1), F(0))
    best_overall = min(losses.values())
    for seq, loss in losses.items():
        first = seq[0]
        if first not in by_first or loss < by_first[first]:
            by_first[first] = loss
    optimal_first = tuple(sorted(a for a in rates if by_first.get(a) == best_overall))
    # independent check against the accepted kernel's quadratic trajectory
    prefix_ok = True
    for seq in product(rates, repeat=H):
        rec_kernel = db.quadratic_trajectory(beta, seq, curvature=c, x0=1)
        if rec_kernel.terminal_loss != losses[seq]:
            prefix_ok = False
    # prefix recursion check: every prefix's recursive best equals min complete suffix loss
    for prefix, expected_best in prefix_best.items():
        if len(prefix) == H:
            if losses[prefix] != expected_best:
                prefix_ok = False
            continue
        best = None
        for seq, loss in losses.items():
            if seq[:len(prefix)] == prefix:
                best = loss if best is None or loss < best else best
        if best != expected_best:
            prefix_ok = False
    return {"by_first": {_s(a): _s(v) for a, v in sorted(by_first.items())},
            "optimal_first_set": [_s(a) for a in optimal_first],
            "best_terminal_loss": _s(best_overall),
            "prefix_recursion_ok": bool(prefix_ok),
            "sequence_count": len(losses)}


def toy_optimal_first_set(c: F, rates: Sequence[F], beta: F, H: int) -> tuple[F, ...]:
    data = toy_enumerate_sequences(c, rates, beta, H)
    return tuple(_frac(x) for x in data["optimal_first_set"])


# --------------------------------------------------------------------------- development baselines


def tune_bit_static_radii() -> dict[str, str]:
    """Per objective, tune a static radius in {1,2} on the development grid."""
    out = {}
    for task in BIT_TASKS:
        scores = {}
        for r in STATIC_BIT_RADII:
            gains = []
            for n in DEV_BIT_N:
                radii = DEV_BIT_RADII[n]
                initial = _initial_distribution(task, n)
                action_at = lambda i, h, radius=r: radius
                max_h = max(DEV_BIT_H)
                tables = _policy_tables(task, n, action_at, max_h)
                initial_mean = _expected(initial, [F(i) for i in range(n + 1)])
                for H in DEV_BIT_H:
                    gains.append(_expected(initial, tables[H]) - initial_mean)
            n_cases = len(gains)
            scores[r] = sum(gains, F(0)) / F(n_cases)
        best_radius = max(sorted(scores), key=lambda r: scores[r])
        out[task] = _s(best_radius)
    return out


def tune_toy_static_rates() -> dict[str, str]:
    """Per action set, tune a constant rate on the development cells (c=1,H=2)."""
    out = {}
    for aset, rates in TOY_RATE_SETS.items():
        means = {}
        for r in rates:
            losses = []
            for beta in TOY_STATIC_BETA:
                rec = toy_simulate(TOY_STATIC_C, rates, beta, TOY_STATIC_H,
                                   lambda x, v, h, rate=r: rate)
                losses.append(rec["terminal_loss"])
            means[r] = sum(losses, F(0)) / F(len(losses))
        best_rate = min(sorted(means), key=lambda r: means[r])
        out[aset] = _s(best_rate)
    return out


# --------------------------------------------------------------------------- prediction file


def prediction_bindings() -> dict[str, Any]:
    return {
        "schema": PRED_SCHEMA,
        "grid": {
            "bit_tasks": list(BIT_TASKS),
            "bit_n": list(BIT_N),
            "bit_radii_families": {
                "full": "range(1, n+1)",
                "restricted": list(BIT_RADII["restricted"]),
            },
            "bit_H": list(BIT_H),
            "toy_c": [_s(c) for c in TOY_C],
            "toy_action_sets": {k: [_s(x) for x in v]
                                for k, v in TOY_RATE_SETS.items()},
            "toy_beta": [_s(b) for b in TOY_BETA],
            "toy_H": list(TOY_H),
            "development_bit_n": list(DEV_BIT_N),
            "development_bit_H": list(DEV_BIT_H),
            "development_bit_radii": {str(k): list(v) for k, v in DEV_BIT_RADII.items()},
            "development_toy_static": {
                "c": _s(TOY_STATIC_C), "H": TOY_STATIC_H,
                "beta": [_s(b) for b in TOY_STATIC_BETA],
            },
            "counts": grid_counts(),
        },
        "weights": {
            "bit_initial": BIT_WEIGHT_NOTE,
            "configurations": "equal weight within each task/family/pool",
            "decision_times": "uniform over the first H-1 steps under b",
            "development_cells": "equal weight",
        },
        "formulas": {
            "Q": "Q_h*(i,r)=sum_j P(j|i,r) V_{h-1}*(j); V_h*(i)=max_r Q_h*(i,r); V_0(i)=i",
            "bit_kernel": "accepted r1.c3.dacbench RLS hypergeometric OneMax / LeadingOnes",
            "toy_update": "v'=beta v+alpha c x; x'=x-v'; raw terminal loss c x^2/2",
            "two_step_x2": "(1-c*a1)(1-c*a2)-beta*c*a1",
            "toy_two_step_planner": "greedy first-action set and two-step first-action set from x1,x2",
        },
        "triggers": TRIGGER_NOTE,
        "ties": TIE_NOTE,
        "baselines_development_only": {
            "bit_static_radius_by_task": tune_bit_static_radii(),
            "toy_static_rate_by_action_set": tune_toy_static_rates(),
        },
        "continuous_boundaries": {
            "claimed": False,
            "reason": "discrete cells do not establish continuous boundaries; exact polynomial "
                      "root isolation is a separate costed endpoint per ruling section 6",
        },
        "definitions": DEFINITIONS,
        "code": code_binding(),
    }


def build_predictions() -> dict[str, Any]:
    """Build the frozen prediction file without any full-horizon/validation solve."""
    bindings = prediction_bindings()
    toy_cells = {}
    for cfg in toy_configs():
        c, beta = _frac(cfg["c"]), _frac(cfg["beta"])
        rates = tuple(_frac(x) for x in cfg["rates"])
        toy_cells[cfg["key"]] = toy_first_step_sets(c, beta, rates)
    pred = {
        **bindings,
        "predictions": {
            "OM_conflict": {
                "full_radius_has_at_least_one_strict_conflict": True,
                "restricted_conflict_fraction_strictly_less_than_full": True,
                "rule": "strict conflict at (i,h) iff greedy G(i) and h-step L_h(i) are disjoint; "
                        "count every i<n and 1<=h<=H once; fraction=count/(nH); average six "
                        "configurations equally per action family",
            },
            "OM_rolling_two_step_gain": {
                "equal_weight_mean_terminal_gain_over_greedy_positive": True,
                "scope": "all twelve OneMax (n,action family,H) configurations",
            },
            "OM_first_gap_vs_single_recovery": {
                "pooled_full_radius_first_gap_share_exceeds_oracle_first_recovery": True,
                "pooling": "ratios of equally weighted sums over the six full-radius OneMax configurations",
            },
            "ToySGD_discrete": {
                "reversal_errors_strictly_less_than_always_no_reversal": True,
                "cells": toy_cells,
            },
            "LeadingOnes_consistency": dict(LEADINGONES_CONDITION),
            "Q2_localization": dict(Q2_CONDITION),
            "Q1_timing": dict(Q1_CONDITION),
            "identity_D_equals_summed_gaps": dict(IDENTITY_CONDITION),
        },
    }
    return pred


# --------------------------------------------------------------------------- publication/PLAN guards


def _git(args: Sequence[str], cwd: Path) -> str:
    try:
        return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        raise _err("git_check_failed", str(exc)) from exc


def verify_prediction_publication(predictions_path: Path, expected_sha256: str,
                                  prediction_commit: str, repo_root: Path) -> dict[str, Any]:
    if not isinstance(prediction_commit, str) or not re.fullmatch(r"[0-9a-f]{40}", prediction_commit):
        raise _err("prediction_commit_invalid")
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise _err("prediction_digest_invalid")
    path = Path(predictions_path).resolve()
    root = Path(repo_root).resolve()
    raw = path.read_bytes()
    actual = _sha(raw)
    if actual != expected_sha256:
        raise _err("prediction_digest_mismatch", f"{actual} != {expected_sha256}")
    try:
        rel = str(path.relative_to(root))
    except ValueError as exc:
        raise _err("prediction_path_outside_repo") from exc
    # commit contained in the project remote
    refs = subprocess.run(["git", "for-each-ref", "--contains", prediction_commit,
                           "--format=%(refname)", "refs/remotes/origin/"],
                          cwd=str(root), capture_output=True, text=True)
    if refs.returncode != 0 or not refs.stdout.strip():
        raise _err("prediction_commit_not_on_remote")
    # scoring checkout descends from the freeze
    anc = subprocess.run(["git", "merge-base", "--is-ancestor", prediction_commit, "HEAD"],
                         cwd=str(root), capture_output=True)
    if anc.returncode != 0:
        raise _err("scoring_commit_not_descendant")
    blob = subprocess.run(["git", "show", f"{prediction_commit}:{rel}"],
                          cwd=str(root), capture_output=True)
    if blob.returncode != 0 or blob.stdout != raw:
        raise _err("prediction_commit_bytes_differ")
    return {"path": str(path), "sha256": actual, "commit": prediction_commit}


def check_plan_row_text(plan_text: str) -> dict[str, Any]:
    rows = []
    for lineno, line in enumerate(plan_text.splitlines(), 1):
        m = re.match(r"^\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|\s*$", line)
        if m and m.group(1).strip().strip("*` ") == PLAN_ROW_ID:
            rows.append((lineno, m.group(2)))
    if len(rows) != 1 or not rows[0][1].strip():
        raise _err("plan_row_missing_or_duplicate")
    return {"id": PLAN_ROW_ID, "line": rows[0][0],
            "decision_sha256": _sha(rows[0][1].encode("utf-8"))}


def require_plan_row(repo_root: Path) -> dict[str, Any]:
    root = Path(repo_root).resolve()
    plan_path = root / "docs" / "r1" / "PLAN.md"
    try:
        head = _git(["rev-parse", "--verify", "HEAD"], root)
        if not re.fullmatch(r"[0-9a-f]{40}", head):
            raise _err("plan_head_invalid")
        committed = subprocess.run(["git", "-C", str(root), "show", f"{head}:docs/r1/PLAN.md"],
                                   capture_output=True, check=True).stdout
        worktree = plan_path.read_bytes()
    except ExactControlsError:
        raise
    except (OSError, subprocess.SubprocessError) as exc:
        raise _err("plan_read_failed", str(exc)) from exc
    if committed != worktree:
        raise _err("plan_differs_from_committed_head")
    result = check_plan_row_text(committed.decode("utf-8"))
    result["head"] = head
    result["plan_sha256"] = _sha(committed)
    return result


# --------------------------------------------------------------------------- score endpoints


def _bit_config_summary(cfg: dict[str, Any], sol, initial: Sequence[F],
                        static_radius: int | None) -> dict[str, Any]:
    task, n, radii, H = cfg["task"], cfg["n"], tuple(cfg["radii"]), cfg["H"]
    b_action = _bit_action_fn(sol, "greedy")
    l_action = _bit_action_fn(sol, "two_step")
    b_map = {i: b_action(i, 1) for i in range(n)}
    l_map_H = {i: l_action(i, H) for i in range(n)}
    b_metrics = bit_policy_metrics(sol, task, n, radii, H, b_action, initial, with_occupancy=True)
    l_metrics = bit_policy_metrics(sol, task, n, radii, H, l_action, initial, with_occupancy=False)
    static_metrics = None
    if static_radius is not None:
        s_action = _bit_action_fn(sol, "static", static_radius=static_radius)
        static_metrics = bit_policy_metrics(sol, task, n, radii, H, s_action, initial, with_occupancy=False)
    first = _first_gap_and_recovery(sol, task, n, initial, H, b_map, l_map_H)
    # strict conflicts and all map rows
    conflict_rows = []
    conflicts_by_h: dict[str, list[int]] = {}
    map_rows = []
    for h in range(1, H + 1):
        conflicts_by_h[str(h)] = []
        for i in range(n):
            G = list(sol.myopic_radii(i))
            L = list(sol.optimal_radii(h, i))
            strict = not (set(G) & set(L))
            if strict:
                conflicts_by_h[str(h)].append(i)
            def _gap_from_tables(radius: int) -> F:
                q_value = sum((prob * sol.value_tables[h - 1][j]
                               for j, prob in db.transition(task, n, i, radius).items()), F(0))
                gap_value = sol.value_tables[h][i] - q_value
                if gap_value < 0:
                    raise _err("negative_gap", cfg["key"])
                return gap_value

            greedy_gaps = {str(r): _s(_gap_from_tables(r)) for r in sorted(G)}
            planning_gaps = {str(r): _s(_gap_from_tables(r)) for r in sorted(L)}
            tied_gaps = {str(r): _s(_gap_from_tables(r)) for r in sorted(set(G) | set(L))}
            map_rows.append({
                "i": i, "h": h, "V_h": _s(sol.value_tables[h][i]),
                "G": list(G), "L_h": list(L), "strict_conflict": bool(strict),
                "regret_of_smallest_greedy": _s(sol.regret(h, i, min(G))),
                "greedy_gaps": greedy_gaps,
                "planning_gaps": planning_gaps,
                "tied_action_gaps": tied_gaps,
            })
    if len(map_rows) != n * H or len({(r["i"], r["h"]) for r in map_rows}) != n * H:
        raise _err("grid_incomplete", f"bit map rows: {cfg['key']}")
    conflict_count = sum(len(v) for v in conflicts_by_h.values())
    conflict_fraction = F(conflict_count, n * H)
    return {
        "key": cfg["key"], "task": task, "n": n, "radii_family": cfg["radii_family"],
        "radii": list(radii), "H": H,
        "initial_law_expectation": _s(_expected(initial, [F(i) for i in range(n + 1)])),
        "absorption": {"V0_n": _s(sol.value_tables[0][n]),
                       "VH_n": _s(sol.value_tables[H][n]), "absorbing": True},
        "conflict_count": conflict_count,
        "conflict_fraction": _s(conflict_fraction),
        "conflicts_by_h": conflicts_by_h,
        "map": map_rows,
        "policies": {
            "greedy_b": b_metrics,
            "rolling_two_step_l": l_metrics,
            "static": static_metrics,
            "ceiling": {
                "value": _s(_expected(initial, sol.value_tables[H])),
                "regret_vs_optimum": "0",
            },
        },
        "first_gap_and_recovery": first,
    }


def _lo_consistency(cfg: dict[str, Any], sol) -> dict[str, Any]:
    violations = []
    greedy_violations = []
    for h in range(1, cfg["H"] + 1):
        for i in range(cfg["n"]):
            G = set(sol.myopic_radii(i))
            L = set(sol.optimal_radii(h, i))
            if not G <= L:
                violations.append({"i": i, "h": h, "G": sorted(G), "L": sorted(L)})
            for r in G:
                if sol.regret(h, i, r) != 0:
                    greedy_violations.append({"i": i, "h": h, "radius": r,
                                              "regret": _s(sol.regret(h, i, r))})
    return {"key": cfg["key"], "G_subset_L_violations": violations,
            "greedy_regret_nonzero": greedy_violations,
            "pass": not violations and not greedy_violations}


def _toy_cell_score(cfg: dict[str, Any], pred_cell: Mapping[str, Any],
                    static_rate: F) -> dict[str, Any]:
    c, beta, H = _frac(cfg["c"]), _frac(cfg["beta"]), cfg["H"]
    rates = tuple(_frac(x) for x in cfg["rates"])
    formula = toy_first_step_sets(c, beta, rates)
    if formula["greedy_first_set"] != list(pred_cell.get("greedy_first_set", [])) or \
            formula["two_step_first_set"] != list(pred_cell.get("two_step_first_set", [])) or \
            formula["predicted_reversal"] != bool(pred_cell.get("predicted_reversal")):
        raise _err("prediction_formula_mismatch", cfg["key"])
    enum = toy_enumerate_sequences(c, rates, beta, H)
    if int(enum.get("sequence_count", -1)) != len(rates) ** H:
        raise _err("toy_sequences_incomplete", cfg["key"])
    if not enum.get("prefix_recursion_ok"):
        raise _err("toy_prefix_recursion_mismatch", cfg["key"])
    greedy_set = tuple(_frac(x) for x in formula["greedy_first_set"])
    two_set = tuple(_frac(x) for x in formula["two_step_first_set"])
    optimal_set = tuple(_frac(x) for x in enum["optimal_first_set"])
    actual_reversal = bool(set(greedy_set).isdisjoint(set(optimal_set)))
    pred_reversal = bool(formula["predicted_reversal"])
    err = pred_reversal != actual_reversal
    # best loss starting at each first rate under optimal continuation
    by_first = {_frac(k): _frac(v) for k, v in enum["by_first"].items()}
    best_loss = _frac(enum["best_terminal_loss"])
    greedy_choice = min(greedy_set)
    two_choice = min(two_set)
    greedy_regret = by_first[greedy_choice] - best_loss
    two_regret = by_first[two_choice] - best_loss
    b_policy = toy_simulate(c, rates, beta, H,
                            lambda x, v, h: toy_greedy_action(x, v, c, beta, rates))
    l_policy = toy_simulate(c, rates, beta, H,
                            lambda x, v, h: (toy_two_step_action(x, v, c, beta, rates)[0]
                                             if h >= 2 else toy_greedy_action(x, v, c, beta, rates)))
    static_policy = toy_simulate(c, rates, beta, H, lambda x, v, h: static_rate)
    return {
        "key": cfg["key"], "c": cfg["c"], "action_set": cfg["action_set"],
        "rates": cfg["rates"], "beta": cfg["beta"], "H": H,
        "greedy_first_set": [_s(x) for x in sorted(greedy_set)],
        "two_step_first_set": [_s(x) for x in sorted(two_set)],
        "optimal_first_set": [_s(x) for x in sorted(optimal_set)],
        "predicted_reversal": pred_reversal,
        "actual_reversal": actual_reversal,
        "reversal_error": bool(err),
        "miss": bool(not pred_reversal and actual_reversal),
        "false_alarm": bool(pred_reversal and not actual_reversal),
        "ties": {"greedy_set_size": len(greedy_set), "two_step_set_size": len(two_set),
                 "optimal_set_size": len(optimal_set),
                 "optimal_first_tie": len(optimal_set) > 1,
                 "tied_first_action_gaps": {
                     "greedy": {_s(a): _s(by_first[a] - best_loss) for a in sorted(greedy_set)},
                     "two_step": {_s(a): _s(by_first[a] - best_loss) for a in sorted(two_set)},
                     "optimal": {_s(a): _s(by_first[a] - best_loss) for a in sorted(optimal_set)},
                 }},
        "first_action_regret_greedy": _s(greedy_regret),
        "first_action_regret_two_step": _s(two_regret),
        "deployed_loss": {
            "greedy_b": _s(b_policy["terminal_loss"]),
            "rolling_two_step_l": _s(l_policy["terminal_loss"]),
            "exhaustive_optimum": _s(best_loss),
            "static_tuned": _s(static_policy["terminal_loss"]),
            "greedy_regret_vs_optimum": _s(b_policy["terminal_loss"] - best_loss),
            "rolling_two_step_regret_vs_optimum": _s(l_policy["terminal_loss"] - best_loss),
            "static_regret_vs_optimum": _s(static_policy["terminal_loss"] - best_loss),
        },
        "prefix_recursion_ok": bool(enum["prefix_recursion_ok"]),
        "sequences": enum["sequence_count"],
        "b_trajectory": {"actions": [_s(a) for a in b_policy["actions"]],
                         "terminal_loss": _s(b_policy["terminal_loss"]),
                         "terminal_utility": _s(b_policy["terminal_utility"])},
        "l_trajectory": {"actions": [_s(a) for a in l_policy["actions"]],
                         "terminal_loss": _s(l_policy["terminal_loss"]),
                         "terminal_utility": _s(l_policy["terminal_utility"])},
        "static_trajectory": {"actions": [_s(a) for a in static_policy["actions"]],
                              "terminal_loss": _s(static_policy["terminal_loss"]),
                              "terminal_utility": _s(static_policy["terminal_utility"])},
    }


def _bit_static_for_config(cfg: dict[str, Any], baselines: Mapping[str, Any]) -> int:
    return int(baselines["bit_static_radius_by_task"][cfg["task"]])


def _validate_prediction_conditions(pred_doc: Mapping[str, Any]) -> None:
    predictions = pred_doc.get("predictions")
    if not isinstance(predictions, Mapping):
        raise _err("prediction_missing", "predictions")
    required = {
        "OM_conflict": ("full_radius_has_at_least_one_strict_conflict",
                        "restricted_conflict_fraction_strictly_less_than_full"),
        "OM_rolling_two_step_gain": ("equal_weight_mean_terminal_gain_over_greedy_positive",),
        "OM_first_gap_vs_single_recovery": (
            "pooled_full_radius_first_gap_share_exceeds_oracle_first_recovery",),
        "ToySGD_discrete": ("reversal_errors_strictly_less_than_always_no_reversal",),
    }
    for name, fields in required.items():
        item = predictions.get(name)
        if not isinstance(item, Mapping):
            raise _err("prediction_missing", name)
        for field in fields:
            if item.get(field) is not True:
                raise _err("prediction_missing", f"{name}.{field}")
    for name, expected in (
            ("LeadingOnes_consistency", LEADINGONES_CONDITION),
            ("Q2_localization", Q2_CONDITION),
            ("Q1_timing", Q1_CONDITION),
            ("identity_D_equals_summed_gaps", IDENTITY_CONDITION)):
        item = predictions.get(name)
        if not isinstance(item, Mapping):
            raise _err("prediction_missing", name)
        if dict(item) != expected:
            raise _err("prediction_condition_mismatch", name)
    if not isinstance(predictions.get("ToySGD_discrete", {}).get("cells"), Mapping):
        raise _err("prediction_missing", "ToySGD_discrete.cells")


def score_validation_grid(pred_doc: Mapping[str, Any]) -> dict[str, Any]:
    """Compute the complete discrete validation grid once and report every endpoint."""
    expected_bindings = validate_score_input(pred_doc)
    baselines = expected_bindings["baselines_development_only"]
    counts = grid_counts()
    # ---- bit-string grid
    bit_results = []
    lo_checks = []
    om_conflicts = {"full": {}, "restricted": {}}
    om_pooled_prediction = {}
    for cfg in bit_configs():
        task, n, radii, H = cfg["task"], cfg["n"], tuple(cfg["radii"]), cfg["H"]
        sol = _bit_solution(task, n, radii, H)
        initial = _initial_distribution(task, n)
        static_r = (_bit_static_for_config(cfg, baselines) if task in BIT_TASKS else None)
        static_r = int(baselines["bit_static_radius_by_task"][task])
        rec = _bit_config_summary(cfg, sol, initial, static_r)
        bit_results.append(rec)
        if task == "LO":
            lo_checks.append(_lo_consistency(cfg, sol))
        else:
            fam = cfg["radii_family"]
            om_conflicts[fam][cfg["key"]] = {
                "conflict_count": rec["conflict_count"],
                "conflict_fraction": rec["conflict_fraction"],
                "nH": n * H,
            }
    full_fracs = [ _frac(v["conflict_fraction"]) for v in om_conflicts["full"].values() ]
    rest_fracs = [ _frac(v["conflict_fraction"]) for v in om_conflicts["restricted"].values() ]
    full_count_total = sum(v["conflict_count"] for v in om_conflicts["full"].values())
    full_avg = sum(full_fracs, F(0)) / F(len(full_fracs))
    rest_avg = sum(rest_fracs, F(0)) / F(len(rest_fracs))
    om_conflict_score = {
        "full_average_fraction": _s(full_avg),
        "restricted_average_fraction": _s(rest_avg),
        "full_total_conflicts": int(full_count_total),
        "restricted_total_conflicts": int(sum(v["conflict_count"] for v in om_conflicts["restricted"].values())),
        "full_has_at_least_one_strict_conflict": bool(full_count_total > 0),
        "restricted_fraction_strictly_smaller": bool(rest_avg < full_avg),
        "pass": bool(full_count_total > 0 and rest_avg < full_avg),
        "configs": om_conflicts,
    }
    # OM rolling two-step gain and pooled first-gap/recovery
    om_recs = [r for r in bit_results if r["task"] == "OM"]
    gains = []
    for r in om_recs:
        g = _frac(r["policies"]["rolling_two_step_l"]["policy_value"]) - \
            _frac(r["policies"]["greedy_b"]["policy_value"])
        gains.append(g)
    mean_gain = sum(gains, F(0)) / F(len(gains))
    om_rolling = {
        "per_config_terminal_gain_l_minus_b": {
            r["key"]: _s(_frac(r["policies"]["rolling_two_step_l"]["policy_value"]) -
                         _frac(r["policies"]["greedy_b"]["policy_value"]))
            for r in om_recs
        },
        "equal_weight_mean_terminal_gain": _s(mean_gain),
        "positive": bool(mean_gain > 0),
        "pass": bool(mean_gain > 0),
    }
    full_om = [r for r in om_recs if r["radii_family"] == "full"]
    sum_D = sum((_frac(r["first_gap_and_recovery"]["D"]) for r in full_om), F(0))
    sum_first = sum((_frac(r["first_gap_and_recovery"]["first_gap_numerator"]) for r in full_om), F(0))
    sum_single = sum((_frac(r["first_gap_and_recovery"]["oracle_first_recovery_numerator"]) for r in full_om), F(0))
    first_pool = sum_first / sum_D if sum_D != 0 else None
    single_pool = sum_single / sum_D if sum_D != 0 else None
    om_first_gap = {
        "sum_D": _s(sum_D),
        "sum_first_gap_numerator": _s(sum_first),
        "sum_oracle_first_recovery_numerator": _s(sum_single),
        "first_gap_share": None if first_pool is None else _s(first_pool),
        "oracle_first_recovery_share": None if single_pool is None else _s(single_pool),
        "first_gap_exceeds_oracle_first_recovery": bool(
            first_pool is not None and single_pool is not None and first_pool > single_pool),
        "pass": bool(first_pool is not None and single_pool is not None and first_pool > single_pool),
    }
    lo_blocked = any(not c["pass"] for c in lo_checks)
    identity_failures = []
    for rec in bit_results:
        for policy in IDENTITY_CONDITION["applies_to"]:
            item = rec["policies"].get(policy)
            if isinstance(item, Mapping) and not item.get("identity_ok"):
                identity_failures.append({"key": rec["key"], "policy": policy})
    identity_ok = not identity_failures
    # ---- ToySGD grid
    toy_static = baselines["toy_static_rate_by_action_set"]
    toy_results = []
    toy_predictions = pred_doc.get("predictions", {}).get("ToySGD_discrete", {}).get("cells", {})
    for cfg in toy_configs():
        cell_pred = toy_predictions.get(cfg["key"])
        if not isinstance(cell_pred, Mapping):
            raise _err("prediction_cell_missing", cfg["key"])
        rec = _toy_cell_score(cfg, cell_pred, _frac(toy_static[cfg["action_set"]]))
        toy_results.append(rec)
    _check_result_counts(bit_results, toy_results)
    toy_errors = sum(1 for r in toy_results if r["reversal_error"])
    toy_actual_reversals = sum(1 for r in toy_results if r["actual_reversal"])
    toy_misses = sum(1 for r in toy_results if r["miss"])
    toy_false = sum(1 for r in toy_results if r["false_alarm"])
    toy_prefix_ok = all(r["prefix_recursion_ok"] for r in toy_results)
    toy_prediction = {
        "cells": len(toy_results),
        "predicted_reversal_errors": toy_errors,
        "always_no_reversal_errors": toy_actual_reversals,
        "strictly_fewer_errors": bool(toy_errors < toy_actual_reversals),
        "pass": bool(toy_errors < toy_actual_reversals and toy_prefix_ok),
        "misses": toy_misses,
        "false_alarms": toy_false,
        "ties": sum(1 for r in toy_results if r["ties"]["optimal_first_tie"]),
        "prefix_recursion_all_ok": bool(toy_prefix_ok),
        "prefix_recursion_blocks_qualification": True,
        "mean_losses": {
            "greedy_b": _s(sum((_frac(r["deployed_loss"]["greedy_b"]) for r in toy_results), F(0)) / F(len(toy_results))),
            "rolling_two_step_l": _s(sum((_frac(r["deployed_loss"]["rolling_two_step_l"]) for r in toy_results), F(0)) / F(len(toy_results))),
            "exhaustive_optimum": _s(sum((_frac(r["deployed_loss"]["exhaustive_optimum"]) for r in toy_results), F(0)) / F(len(toy_results))),
            "static_tuned": _s(sum((_frac(r["deployed_loss"]["static_tuned"]) for r in toy_results), F(0)) / F(len(toy_results))),
        },
        "mean_first_action_regret": {
            "greedy": _s(sum((_frac(r["first_action_regret_greedy"]) for r in toy_results), F(0)) / F(len(toy_results))),
            "two_step": _s(sum((_frac(r["first_action_regret_two_step"]) for r in toy_results), F(0)) / F(len(toy_results))),
        },
    }
    # ---- Q2 localisation and Q1 timing (OneMax and ToySGD)
    q2 = _score_q2(bit_results, toy_results)
    q1 = _score_q1(bit_results, toy_results)
    q2["OneMax"]["declared"] = pred_doc["predictions"]["Q2_localization"]["OneMax"]
    q2["ToySGD"]["declared"] = pred_doc["predictions"]["Q2_localization"]["ToySGD"]
    q1["OneMax"]["declared"] = pred_doc["predictions"]["Q1_timing"]["OneMax"]
    q1["ToySGD"]["declared"] = pred_doc["predictions"]["Q1_timing"]["ToySGD"]
    q1["LeadingOnes"]["declared"] = {
        "Q2_flag_rule": pred_doc["predictions"]["Q2_localization"]["OneMax"].get("benchmark"),
        "Q1_condition": "not claimed: trigger never flags and exact greedy has zero gap",
    }
    return {
        "schema": SCORE_SCHEMA,
        "grid_counts": counts,
        "predictions_checks": {
            "OM_conflict": {**om_conflict_score,
                            "declared": pred_doc["predictions"]["OM_conflict"]},
            "OM_rolling_two_step_gain": {**om_rolling,
                                         "declared": pred_doc["predictions"]["OM_rolling_two_step_gain"]},
            "OM_first_gap_vs_single_recovery": {**om_first_gap,
                                                "declared": pred_doc["predictions"]["OM_first_gap_vs_single_recovery"]},
            "ToySGD_discrete": {**toy_prediction,
                                "declared": {"reversal_errors_strictly_less_than_always_no_reversal": True}},
            "LeadingOnes_consistency": {
                "pass": not lo_blocked, "blocked": bool(lo_blocked),
                "declared": pred_doc["predictions"]["LeadingOnes_consistency"]},
            "identity_D_equals_summed_gaps": {
                "pass": bool(identity_ok), "failures": identity_failures,
                "declared": pred_doc["predictions"]["identity_D_equals_summed_gaps"]},
        },
        "LeadingOnes_consistency": {
            "configs": lo_checks, "blocked": bool(lo_blocked),
            "pass": not lo_blocked,
            "violation_blocks_qualification": True,
            "declared": pred_doc["predictions"]["LeadingOnes_consistency"],
        },
        "qualification": {
            "blocked": bool(lo_blocked or not identity_ok or not toy_prefix_ok),
            "LeadingOnes_violation": bool(lo_blocked),
            "identity_violation": bool(not identity_ok),
            "ToySGD_prefix_recursion_violation": bool(not toy_prefix_ok),
            "blocked_reasons": (
                (["LeadingOnes_consistency"] if lo_blocked else [])
                + (["identity_D_equals_summed_gaps"] if not identity_ok else [])
                + (["ToySGD_prefix_recursion"] if not toy_prefix_ok else [])),
        },
        "bit_configs": bit_results,
        "toy_cells": toy_results,
        "Q2_localization": q2,
        "Q1_timing": q1,
        "continuous_boundaries": expectation_boundary_note(),
    }


def expectation_boundary_note() -> dict[str, Any]:
    return {
        "claimed": False,
        "reason": "discrete cells do not establish continuous boundaries; exact polynomial root "
                  "isolation for the full horizon is a separate endpoint to be costed before inclusion",
    }


# --------------------------------------------------------------------------- Q2/Q1 shared trigger helpers


def _bit_flag(task: str, i: int, n: int, h: int) -> bool:
    if task == "LO" or h < 2:
        return False
    if task == "OM":
        return 5 * abs(2 * i - n) <= n
    return False


def _bit_immediate_margin_triggered(sol, i: int) -> bool:
    vals = sorted(sol.q_tables[0][i].values(), reverse=True)
    if len(vals) < 2:
        return False
    return (vals[0] - vals[1]) <= F(1, 20)


def _bit_trigger_evaluate(sol, task: str, n: int, radii: Sequence[int], H: int,
                          initial: Sequence[F], trigger: str, *,
                          t0: int | None = None) -> dict[str, Any]:
    """Exact expected terminal score and terminal distribution for one trigger policy."""
    b_map = {i: min(sol.myopic_radii(i)) for i in range(n)}
    l_map = {}
    if sol.horizon >= 2:
        q2 = sol.q_tables[1]
        for i in range(n):
            best = max(q2[i].values())
            l_map[i] = min(r for r, v in q2[i].items() if v == best)
    else:
        l_map = dict(b_map)
    t_mid = (H - 2) // 2
    dp: dict[tuple[int, bool], F] = {}
    for i, p in enumerate(initial):
        if p:
            dp[(i, False)] = p
    total_calls = F(0)
    total_lookaheads = F(0)
    for h in range(H, 0, -1):
        t = H - h
        new: dict[tuple[int, bool], F] = {}
        for (i, called), p in dp.items():
            if p == 0:
                continue
            if i == n:
                new[(n, called)] = new.get((n, called), F(0)) + p
                continue
            call_now = False
            if not called and h >= 2:
                if trigger == "first_eligible":
                    call_now = True
                elif trigger == "fixed_middle":
                    call_now = (t == t_mid)
                elif trigger == "uniform_clock":
                    call_now = (t0 is not None and t == t0)
                elif trigger == "immediate_margin":
                    call_now = _bit_immediate_margin_triggered(sol, i)
                elif trigger == "first_flagged":
                    call_now = _bit_flag(task, i, n, h)
                elif trigger in ("b", "rolling_l"):
                    call_now = False
                else:
                    raise _err("trigger_invalid", trigger)
            if trigger == "b":
                action = b_map[i]
                lookahead = False
            elif trigger == "rolling_l":
                action = l_map[i] if h >= 2 else b_map[i]
                lookahead = (h >= 2)
            elif call_now:
                action = l_map[i]
                lookahead = True
            else:
                action = b_map[i]
                lookahead = False
            if call_now:
                total_calls += p
            if lookahead:
                total_lookaheads += p
            ncalled = bool(called or call_now)
            for j, prob in db.transition(task, n, i, action).items():
                new[(j, ncalled)] = new.get((j, ncalled), F(0)) + p * prob
        dp = new
    final = [F(0)] * (n + 1)
    for (i, called), p in dp.items():
        final[i] += p
    utility = sum((final[i] * F(i) for i in range(n + 1)), F(0))
    return {"utility": utility, "terminal_distribution": final,
            "calls": total_calls, "lookahead_actions": total_lookaheads}


def _bit_trigger_policies(sol, task: str, n: int, radii: Sequence[int], H: int,
                          initial: Sequence[F]) -> dict[str, Any]:
    base = _bit_trigger_evaluate(sol, task, n, radii, H, initial, "b")
    out = {}
    for name in ("b", "first_eligible", "fixed_middle", "immediate_margin",
                 "first_flagged", "rolling_l"):
        if name == "b":
            res = base
        else:
            res = _bit_trigger_evaluate(sol, task, n, radii, H, initial, name)
        out[name] = res
    # uniform preselected clock time: average over t0 = 0..H-2
    if H >= 2:
        runs = [_bit_trigger_evaluate(sol, task, n, radii, H, initial,
                                      "uniform_clock", t0=t0) for t0 in range(H - 1)]
        utility = sum((r["utility"] for r in runs), F(0)) / F(len(runs))
        calls = sum((r["calls"] for r in runs), F(0)) / F(len(runs))
        look = sum((r["lookahead_actions"] for r in runs), F(0)) / F(len(runs))
        final = [sum((r["terminal_distribution"][i] for r in runs), F(0)) / F(len(runs))
                 for i in range(n + 1)]
        out["uniform_clock"] = {"utility": utility, "terminal_distribution": final,
                                "calls": calls, "lookahead_actions": look}
    else:
        out["uniform_clock"] = dict(base)
    # state shifts vs b
    bdist = base["terminal_distribution"]
    for name, res in out.items():
        res["state_shift_l1_vs_b"] = sum(
            (abs(res["terminal_distribution"][i] - bdist[i]) for i in range(n + 1)), F(0))
        res["gain_over_b"] = res["utility"] - base["utility"]
    return out


def _toy_flag(c: F, beta: F, x: F, v: F, rates: Sequence[F]) -> bool:
    a = toy_greedy_action(x, v, c, beta, rates)
    xn, vn = _toy_step(x, v, c, beta, a)
    return beta * abs(vn) > abs(xn)


def _toy_margin_triggered(c: F, beta: F, x: F, v: F, rates: Sequence[F]) -> bool:
    losses = []
    for a in rates:
        xn, _ = _toy_step(x, v, c, beta, a)
        losses.append(_toy_loss(xn, c))
    losses.sort()
    if len(losses) < 2:
        return False
    initial_loss = c * F(1) * F(1) / 2
    return (losses[1] - losses[0]) <= initial_loss / 20


def _toy_trigger_policy(c: F, rates: Sequence[F], beta: F, H: int, trigger: str,
                        *, t0: int | None = None) -> dict[str, Any]:
    x, v = F(1), F(0)
    xs, vs, actions = [x], [v], []
    called = False
    calls = 0
    lookaheads = 0
    t_mid = (H - 2) // 2
    for h in range(H, 0, -1):
        t = H - h
        call_now = False
        if not called and h >= 2:
            if trigger == "first_eligible":
                call_now = True
            elif trigger == "fixed_middle":
                call_now = (t == t_mid)
            elif trigger == "uniform_clock":
                call_now = (t0 is not None and t == t0)
            elif trigger == "immediate_margin":
                call_now = _toy_margin_triggered(c, beta, x, v, rates)
            elif trigger == "first_flagged":
                call_now = _toy_flag(c, beta, x, v, rates)
            elif trigger in ("b", "rolling_l"):
                call_now = False
            else:
                raise _err("trigger_invalid", trigger)
        if trigger == "b":
            a = toy_greedy_action(x, v, c, beta, rates)
        elif trigger == "rolling_l":
            a = toy_two_step_action(x, v, c, beta, rates)[0] if h >= 2 else \
                toy_greedy_action(x, v, c, beta, rates)
            if h >= 2:
                lookaheads += 1
        elif call_now:
            a = toy_two_step_action(x, v, c, beta, rates)[0]
            lookaheads += 1
        else:
            a = toy_greedy_action(x, v, c, beta, rates)
        if call_now:
            called = True
            calls += 1
        actions.append(a)
        x, v = _toy_step(x, v, c, beta, a)
        xs.append(x)
        vs.append(v)
    loss = _toy_loss(x, c)
    return {"utility": -loss, "terminal_loss": loss, "terminal_x": x, "terminal_v": v,
            "x": xs, "v": vs, "actions": actions,
            "calls": F(calls), "lookahead_actions": F(lookaheads)}


def _toy_trigger_policies(c: F, rates: Sequence[F], beta: F, H: int) -> dict[str, Any]:
    out = {}
    base = _toy_trigger_policy(c, rates, beta, H, "b")
    for name in ("b", "first_eligible", "fixed_middle", "immediate_margin",
                 "first_flagged", "rolling_l"):
        out[name] = base if name == "b" else _toy_trigger_policy(c, rates, beta, H, name)
    if H >= 2:
        runs = [_toy_trigger_policy(c, rates, beta, H, "uniform_clock", t0=t0)
                for t0 in range(H - 1)]
        nrun = F(len(runs))
        out["uniform_clock"] = {
            "utility": sum((r["utility"] for r in runs), F(0)) / nrun,
            "terminal_loss": sum((r["terminal_loss"] for r in runs), F(0)) / nrun,
            "terminal_x": sum((r["terminal_x"] for r in runs), F(0)) / nrun,
            "terminal_v": sum((r["terminal_v"] for r in runs), F(0)) / nrun,
            "calls": sum((r["calls"] for r in runs), F(0)) / nrun,
            "lookahead_actions": sum((r["lookahead_actions"] for r in runs), F(0)) / nrun,
        }
    else:
        out["uniform_clock"] = dict(base)
    for name, res in out.items():
        res["gain_over_b"] = res["utility"] - base["utility"]
        res["state_shift_abs_terminal_x_vs_b"] = abs(res["terminal_x"] - base["terminal_x"])
    return out


def _q2_bit_config_summary(rec: dict[str, Any], sol, cfg: dict[str, Any],
                           initial: Sequence[F]) -> dict[str, Any]:
    task, n, H = cfg["task"], cfg["n"], cfg["H"]
    b_action = _bit_action_fn(sol, "greedy")
    l_action = _bit_action_fn(sol, "two_step")
    greedy_tables = _policy_tables(task, n, b_action, H)
    occ_by_h = {int(h): [ _frac(x) for x in vals ]
                for h, vals in rec["policies"]["greedy_b"].get("occupancy_by_h", {}).items()}
    # recompute occupancy if not stored
    if not occ_by_h:
        occ = list(initial)
        for h in range(H, 0, -1):
            occ_by_h[h] = list(occ)
            nxt = [F(0)] * (n + 1)
            for i in range(n):
                p = occ[i]
                if p == 0:
                    continue
                for j, prob in db.transition(task, n, i, b_action(i, h)).items():
                    nxt[j] += p * prob
            nxt[n] += occ[n]
            occ = nxt
    n_times = H - 1
    sums = {"eflag_gain": F(0), "benchmark_gain": F(0),
            "benchmark_gain_all_slots": F(0), "flagged_mass": F(0),
            "unflagged_active_mass": F(0), "flag_agreement_mass": F(0),
            "flag_harmful_mass": F(0), "unflag_missed_positive_mass": F(0),
            "optimal_gain_mass": F(0)}
    for h in range(H, 1, -1):
        occ = occ_by_h[h]
        p_flag = F(0)
        active_mass = F(0)
        e_g = F(0)
        for i in range(n):
            p = occ[i]
            if p == 0:
                continue
            active_mass += p
            flag = _bit_flag(task, i, n, h)
            la = l_action(i, h)
            ba = b_action(i, h)
            g = sum((pr * greedy_tables[h - 1][j]
                     for j, pr in db.transition(task, n, i, la).items()), F(0)) - \
                greedy_tables[h][i]
            # greedy_tables[h][i] == P_b B_{h-1}(i)
            sums["eflag_gain"] += p * (g if flag else F(0))
            e_g += p * g
            if flag:
                p_flag += p
                sums["flagged_mass"] += p
                if la == ba:
                    sums["flag_agreement_mass"] += p
                if g < 0:
                    sums["flag_harmful_mass"] += p
            else:
                sums["unflagged_active_mass"] += p
                if g > 0:
                    sums["unflag_missed_positive_mass"] += p
            sums["optimal_gain_mass"] += p * g
        # Old all-slot flag probability and the active-only blind rule (not stricter for negative gain).
        sums["benchmark_gain_all_slots"] += p_flag * e_g
        sums["benchmark_gain"] += ((p_flag / active_mass) * e_g
                                   if active_mass > 0 else F(0))
    div = F(n_times)
    return {k: v / div for k, v in sums.items()}


def _toy_q2_config_summary(cfg: dict[str, Any]) -> dict[str, Any]:
    c, beta, H = _frac(cfg["c"]), _frac(cfg["beta"]), cfg["H"]
    rates = tuple(_frac(x) for x in cfg["rates"])
    x, v = F(1), F(0)
    n_times = H - 1
    sums = {"eflag_gain": F(0), "flagged_mass": F(0), "unflagged_active_mass": F(0),
            "flag_agreement_mass": F(0), "flag_harmful_mass": F(0),
            "unflag_missed_positive_mass": F(0), "optimal_gain_mass": F(0)}
    for h in range(H, 1, -1):
        b_a = toy_greedy_action(x, v, c, beta, rates)
        l_a = toy_two_step_action(x, v, c, beta, rates)[0]
        flag = _toy_flag(c, beta, x, v, rates)
        xb, vb = _toy_step(x, v, c, beta, b_a)
        xl, vl = _toy_step(x, v, c, beta, l_a)
        val_b = _toy_greedy_continuation(xb, vb, c, beta, rates, h - 1)
        val_l = _toy_greedy_continuation(xl, vl, c, beta, rates, h - 1)
        g = val_l - val_b
        sums["eflag_gain"] += g if flag else F(0)
        sums["optimal_gain_mass"] += g
        if flag:
            sums["flagged_mass"] += F(1)
            if l_a == b_a:
                sums["flag_agreement_mass"] += F(1)
            if g < 0:
                sums["flag_harmful_mass"] += F(1)
        else:
            sums["unflagged_active_mass"] += F(1)
            if g > 0:
                sums["unflag_missed_positive_mass"] += F(1)
        # advance along b policy
        x, v = _toy_step(x, v, c, beta, b_a)
    div = F(n_times)
    return {k: v / div for k, v in sums.items()}


def _score_q2(bit_results: list[dict[str, Any]], toy_results: list[dict[str, Any]]) -> dict[str, Any]:
    # We need solution objects; recompute from configs deterministically (validation score path only).
    om_configs = [c for c in bit_configs() if c["task"] == "OM"]
    bit_by_key = {r["key"]: r for r in bit_results}
    om_rows = {}
    sums = {"eflag_gain": F(0), "benchmark_gain": F(0),
            "benchmark_gain_all_slots": F(0), "flagged_mass": F(0),
            "unflagged_active_mass": F(0), "flag_agreement_mass": F(0),
            "flag_harmful_mass": F(0), "unflag_missed_positive_mass": F(0),
            "optimal_gain_mass": F(0)}
    for cfg in om_configs:
        n, radii, H = cfg["n"], tuple(cfg["radii"]), cfg["H"]
        sol = _bit_solution("OM", n, radii, H)
        initial = _initial_distribution("OM", n)
        row = _q2_bit_config_summary(bit_by_key[cfg["key"]], sol, cfg, initial)
        om_rows[cfg["key"]] = {k: _s(v) for k, v in row.items()}
        for k in sums:
            sums[k] += row[k]
    n_om = F(len(om_configs))
    om_agg = {k: v / n_om for k, v in sums.items()}
    om_agg_s = {k: _s(v) for k, v in om_agg.items()}
    flagged_support = om_agg["flagged_mass"] > 0
    unflagged_support = om_agg["unflagged_active_mass"] > 0
    om_agg_s["flag_coverage"] = (_s(om_agg["flagged_mass"] /
                                   (om_agg["flagged_mass"] + om_agg["unflagged_active_mass"]))
                                 if (om_agg["flagged_mass"] + om_agg["unflagged_active_mass"]) > 0 else None)
    om_supported = bool(om_agg["eflag_gain"] > 0 and
                        om_agg["eflag_gain"] > om_agg["benchmark_gain"] and
                        flagged_support and unflagged_support)
    # ToySGD Q2: benchmark shares flag probability within (c,A,H,time) across momenta
    toy_summary = {}
    toy_rows = {}
    for cfg in toy_configs():
        toy_rows[cfg["key"]] = _toy_q2_config_summary(cfg)
    # aggregate toy config rows and compute benchmark
    toy_agg = {k: F(0) for k in sums}
    # per-time shared flag probability across beta
    for c in TOY_C:
        for aset, rates in TOY_RATE_SETS.items():
            for H in TOY_H:
                betas = list(TOY_BETA)
                cfgs = [cfg for cfg in toy_configs()
                        if _frac(cfg["c"]) == c and cfg["action_set"] == aset and cfg["H"] == H]
                cfgs_by_beta = {_frac(cfg["beta"]): cfg for cfg in cfgs}
                # compute flag per beta/time and G per beta/time
                flags = {b: [] for b in betas}
                gs = {b: [] for b in betas}
                for b in betas:
                    cfg = cfgs_by_beta[b]
                    cval, beta, rates_f = c, b, rates
                    x, v = F(1), F(0)
                    for h in range(H, 1, -1):
                        b_a = toy_greedy_action(x, v, cval, beta, rates_f)
                        l_a = toy_two_step_action(x, v, cval, beta, rates_f)[0]
                        flags[b].append(F(1) if _toy_flag(cval, beta, x, v, rates_f) else F(0))
                        xb, vb = _toy_step(x, v, cval, beta, b_a)
                        xl, vl = _toy_step(x, v, cval, beta, l_a)
                        g = (_toy_greedy_continuation(xl, vl, cval, beta, rates_f, h - 1) -
                             _toy_greedy_continuation(xb, vb, cval, beta, rates_f, h - 1))
                        gs[b].append(g)
                        x, v = xb, vb
                for t in range(H - 1):
                    p_shared = sum((flags[b][t] for b in betas), F(0)) / F(len(betas))
                    for b in betas:
                        # average over the 32 equal-weight configs and each config's H-1 times
                        toy_agg["benchmark_gain"] += (p_shared * gs[b][t] /
                                                      F(H - 1) / F(len(toy_configs())))
    # direct rule gains averaged equally over 32 configs and their H-1 times
    for cfg in toy_configs():
        row = toy_rows[cfg["key"]]
        for k in ("eflag_gain", "flagged_mass", "unflagged_active_mass",
                  "flag_agreement_mass", "flag_harmful_mass",
                  "unflag_missed_positive_mass", "optimal_gain_mass"):
            toy_agg[k] += row[k] / F(len(toy_configs()))
    toy_agg["benchmark_gain_all_slots"] = toy_agg["benchmark_gain"]
    toy_agg_s = {k: _s(v) for k, v in toy_agg.items()}
    flagged_support_t = toy_agg["flagged_mass"] > 0
    unflagged_support_t = toy_agg["unflagged_active_mass"] > 0
    toy_agg_s["flag_coverage"] = (_s(toy_agg["flagged_mass"] /
                                     (toy_agg["flagged_mass"] + toy_agg["unflagged_active_mass"]))
                                   if (toy_agg["flagged_mass"] + toy_agg["unflagged_active_mass"]) > 0 else None)
    toy_supported = bool(toy_agg["eflag_gain"] > 0 and
                         toy_agg["eflag_gain"] > toy_agg["benchmark_gain"] and
                         flagged_support_t and unflagged_support_t)
    return {
        "OneMax": {
            "configs": om_rows,
            "aggregate": om_agg_s,
            "flag_rules": TRIGGER_NOTE["OM"],
            "benchmark": "feature-blind active-only flag probability with the same expected "
                         "number of calls (flagged mass / active mass) multiplied by expected "
                         "greedy-relative gain; all-slot flag probability reported as "
                         "benchmark_gain_all_slots; active-only is not stricter where a gain "
                         "is negative",
            "benchmark_gain": _s(om_agg["benchmark_gain"]),
            "benchmark_gain_all_slots": _s(om_agg["benchmark_gain_all_slots"]),
            "positive_signed_gain": bool(om_agg["eflag_gain"] > 0),
            "strictly_above_benchmark": bool(om_agg["eflag_gain"] > om_agg["benchmark_gain"]),
            "flagged_support": bool(flagged_support),
            "unflagged_active_support": bool(unflagged_support),
            "localization_supported": om_supported,
            "withheld": not om_supported,
            "claim": "supported" if om_supported else "withheld",
        },
        "ToySGD": {
            "configs": {k: {kk: _s(vv) for kk, vv in v.items()} for k, v in toy_rows.items()},
            "aggregate": toy_agg_s,
            "flag_rules": TRIGGER_NOTE["ToySGD"],
            "benchmark": "shared flag probability within (c,A,H,time) across momenta, unchanged",
            "benchmark_gain": _s(toy_agg["benchmark_gain"]),
            "benchmark_gain_all_slots": _s(toy_agg["benchmark_gain_all_slots"]),
            "positive_signed_gain": bool(toy_agg["eflag_gain"] > 0),
            "strictly_above_benchmark": bool(toy_agg["eflag_gain"] > toy_agg["benchmark_gain"]),
            "flagged_support": bool(flagged_support_t),
            "unflagged_active_support": bool(unflagged_support_t),
            "localization_supported": toy_supported,
            "withheld": not toy_supported,
            "claim": "supported" if toy_supported else "withheld",
        },
    }


def _score_q1(bit_results: list[dict[str, Any]], toy_results: list[dict[str, Any]]) -> dict[str, Any]:
    # OneMax
    om_configs = [c for c in bit_configs() if c["task"] == "OM"]
    trigger_names = ("b", "first_eligible", "fixed_middle", "uniform_clock",
                     "immediate_margin", "first_flagged", "rolling_l")
    bit_rows = {}
    agg = {name: {"utility": F(0), "calls": F(0), "lookahead_actions": F(0),
                  "state_shift": F(0)} for name in trigger_names}
    for cfg in om_configs:
        n, radii, H = cfg["n"], tuple(cfg["radii"]), cfg["H"]
        sol = _bit_solution("OM", n, radii, H)
        initial = _initial_distribution("OM", n)
        pol = _bit_trigger_policies(sol, "OM", n, radii, H, initial)
        row = {}
        for name in trigger_names:
            res = pol[name]
            reported = res["lookahead_actions"] if name == "rolling_l" else res["calls"]
            row[name] = {
                "utility": _s(res["utility"]),
                "gain_over_b": _s(res["gain_over_b"]),
                "calls": _s(res["calls"]),
                "lookahead_actions": _s(res["lookahead_actions"]),
                "reported_calls": _s(reported),
                "reported_calls_source": "lookahead_actions" if name == "rolling_l" else "calls",
                "state_shift_l1_vs_b": _s(res["state_shift_l1_vs_b"]),
                **({"rolling_planner_calls": _s(res["lookahead_actions"])}
                   if name == "rolling_l" else {}),
            }
            agg[name]["utility"] += res["utility"]
            agg[name]["calls"] += res["calls"]
            agg[name]["lookahead_actions"] += res["lookahead_actions"]
            agg[name]["state_shift"] += res["state_shift_l1_vs_b"]
        bit_rows[cfg["key"]] = row
    n_om = F(len(om_configs))
    om_summary = {}
    b_util = agg["b"]["utility"] / n_om
    for name in trigger_names:
        util = agg[name]["utility"] / n_om
        reported = agg[name]["lookahead_actions"] if name == "rolling_l" else agg[name]["calls"]
        om_summary[name] = {
            "mean_utility": _s(util),
            "mean_gain_over_b": _s(util - b_util),
            "mean_calls": _s(reported / n_om),
            "mean_lookahead_actions": _s(agg[name]["lookahead_actions"] / n_om),
            "reported_calls_source": "lookahead_actions" if name == "rolling_l" else "calls",
            "mean_state_shift_l1_vs_b": _s(agg[name]["state_shift"] / n_om),
            "failures": "0",
            **({"mean_rolling_planner_calls": _s(agg[name]["lookahead_actions"] / n_om)}
               if name == "rolling_l" else {}),
        }
    candidate = "first_flagged"
    baselines = ("b", "first_eligible", "fixed_middle", "uniform_clock",
                 "immediate_margin")
    cand_util = _frac(om_summary[candidate]["mean_utility"])
    om_adv = bool(all(cand_util > _frac(om_summary[n]["mean_utility"]) for n in baselines))
    # ToySGD
    toy_rows = {}
    agg_t = {name: {"utility": F(0), "calls": F(0), "lookahead_actions": F(0),
                    "state_shift": F(0)} for name in trigger_names}
    for cfg in toy_configs():
        c, beta, H = _frac(cfg["c"]), _frac(cfg["beta"]), cfg["H"]
        rates = tuple(_frac(x) for x in cfg["rates"])
        pol = _toy_trigger_policies(c, rates, beta, H)
        row = {}
        for name in trigger_names:
            res = pol[name]
            reported = res["lookahead_actions"] if name == "rolling_l" else res["calls"]
            row[name] = {
                "utility": _s(res["utility"]),
                "gain_over_b": _s(res["gain_over_b"]),
                "calls": _s(res["calls"]),
                "lookahead_actions": _s(res["lookahead_actions"]),
                "reported_calls": _s(reported),
                "reported_calls_source": "lookahead_actions" if name == "rolling_l" else "calls",
                "state_shift_abs_terminal_x_vs_b": _s(res["state_shift_abs_terminal_x_vs_b"]),
                **({"rolling_planner_calls": _s(res["lookahead_actions"])}
                   if name == "rolling_l" else {}),
            }
            agg_t[name]["utility"] += res["utility"]
            agg_t[name]["calls"] += res["calls"]
            agg_t[name]["lookahead_actions"] += res["lookahead_actions"]
            agg_t[name]["state_shift"] += res["state_shift_abs_terminal_x_vs_b"]
        toy_rows[cfg["key"]] = row
    n_toy = F(len(toy_configs()))
    toy_summary = {}
    b_util_t = agg_t["b"]["utility"] / n_toy
    for name in trigger_names:
        util = agg_t[name]["utility"] / n_toy
        reported = agg_t[name]["lookahead_actions"] if name == "rolling_l" else agg_t[name]["calls"]
        toy_summary[name] = {
            "mean_utility": _s(util),
            "mean_gain_over_b": _s(util - b_util_t),
            "mean_calls": _s(reported / n_toy),
            "mean_lookahead_actions": _s(agg_t[name]["lookahead_actions"] / n_toy),
            "reported_calls_source": "lookahead_actions" if name == "rolling_l" else "calls",
            "mean_state_shift_abs_terminal_x_vs_b": _s(agg_t[name]["state_shift"] / n_toy),
            "failures": "0",
            **({"mean_rolling_planner_calls": _s(agg_t[name]["lookahead_actions"] / n_toy)}
               if name == "rolling_l" else {}),
        }
    cand_util_t = _frac(toy_summary[candidate]["mean_utility"])
    toy_adv = bool(all(cand_util_t > _frac(toy_summary[n]["mean_utility"]) for n in baselines))
    return {
        "OneMax": {
            "configs": bit_rows,
            "summary": om_summary,
            "task": "OneMax",
            "candidate_trigger": candidate,
            "baselines": list(baselines),
            "strictly_above_baselines": {
                n: bool(cand_util > _frac(om_summary[n]["mean_utility"]))
                for n in baselines},
            "timing_advantage": om_adv,
            "meets_requirement": om_adv,
            "withheld": not om_adv,
            "claim": "supported" if om_adv else "withheld",
        },
        "ToySGD": {
            "configs": toy_rows,
            "summary": toy_summary,
            "task": "ToySGD",
            "candidate_trigger": candidate,
            "baselines": list(baselines),
            "strictly_above_baselines": {
                n: bool(cand_util_t > _frac(toy_summary[n]["mean_utility"]))
                for n in baselines},
            "timing_advantage": toy_adv,
            "meets_requirement": toy_adv,
            "withheld": not toy_adv,
            "claim": "supported" if toy_adv else "withheld",
        },
        "LeadingOnes": {
            "candidate_trigger": candidate,
            "timing_advantage": False,
            "meets_requirement": False,
            "withheld": True,
            "claim": "not claimed: the trigger never flags and exact greedy has zero gap",
        },
        "triggers": {
            "first_flagged": "one invocation at the first active h>=2 decision meeting the Q2 flag rule",
            "first_eligible": "one invocation at the first active h>=2 decision",
            "fixed_middle": "one invocation at clock time floor((H-2)/2) if active",
            "uniform_clock": "uniformly preselected eligible clock time among 0..H-2",
            "immediate_margin": "one invocation at the first active h>=2 decision whose best two "
                                "immediate values differ by <=5% of one fitness unit or initial loss",
            "rolling_l": "rolling min(2,h)-step planner with unlimited allowance",
        },
    }


# --------------------------------------------------------------------------- CLI


def _write_exclusive(path: Path | str, raw: bytes) -> str:
    """Create path exclusively, write every byte, fsync file and folder, read back.

    Returns the SHA-256 of the bytes actually on disk.  A failure leaves the file
    in place (never overwritten); callers preserve a failure receipt with its reason.
    """
    out = Path(path)
    try:
        out.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    except OSError as exc:
        raise _err("output_parent_failed", f"{out}: {exc}") from exc
    try:
        fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise _err("output_exists", f"{out} already exists; refusing to overwrite") from exc
    except OSError as exc:
        raise _err("output_open_failed", f"{out}: {exc}") from exc
    try:
        view = memoryview(raw)
        offset = 0
        while offset < len(view):
            wrote = os.write(fd, view[offset:])
            if not isinstance(wrote, int) or isinstance(wrote, bool) or wrote <= 0:
                raise _err("output_short_write", f"{out}: {offset}/{len(raw)}")
            offset += wrote
        os.fsync(fd)
    except ExactControlsError:
        raise
    except OSError as exc:
        raise _err("output_write_failed", f"{out}: {exc}") from exc
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    try:
        dir_fd = os.open(out.parent, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except OSError as exc:
        raise _err("output_folder_fsync_failed", f"{out.parent}: {exc}") from exc
    try:
        disk = out.read_bytes()
    except OSError as exc:
        raise _err("output_readback_failed", f"{out}: {exc}") from exc
    if disk != bytes(raw):
        raise _err("output_digest_mismatch", f"{out}: disk bytes differ from written bytes")
    digest = _sha(disk)
    return digest


def _failure_receipt_path(out: Path | str) -> Path:
    return Path(str(out) + ".failure.json")


def _write_failure_receipt(out: Path | str, *, code: str, reason: str,
                           extra: Mapping[str, Any] | None = None) -> None:
    payload: dict[str, Any] = {
        "schema": FAILURE_SCHEMA,
        "out": str(out),
        "code": str(code),
        "reason": str(reason)[:1000],
    }
    if extra:
        payload.update(dict(extra))
    try:
        _write_exclusive(_failure_receipt_path(out), _canonical_bytes(payload))
    except Exception:
        pass  # preserve an earlier failure receipt; never overwrite


def _cpu_limit_file_in_force() -> dict[str, Any]:
    try:
        soft, hard = resource.getrlimit(resource.RLIMIT_CPU)
    except (OSError, ValueError) as exc:
        raise _err("cpu_limit_unavailable", str(exc)) from exc
    infinity = getattr(resource, "RLIM_INFINITY", -1)
    if not isinstance(soft, int) or isinstance(soft, bool) or soft == infinity or soft <= 0:
        raise _err("cpu_limit_missing", "no finite positive CPU limit is set")
    if soft > MAX_CPU_LIMIT_SECONDS:
        raise _err("cpu_limit_too_high", f"{soft} > {MAX_CPU_LIMIT_SECONDS}")
    return {
        "cpu_limit_seconds": int(soft),
        "cpu_limit_hard_seconds": None if hard == infinity else int(hard),
        "cpu_limit_source": "RLIMIT_CPU",
    }


def predict_main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Paper C exact controls: freeze predictions")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("predict")
    p.add_argument("--out", required=True, type=Path)
    args = ap.parse_args(argv)
    try:
        doc = build_predictions()
        raw = _canonical_bytes(doc)
        try:
            written_sha = _write_exclusive(args.out, raw)
        except (ExactControlsError, OSError) as exc:
            _write_failure_receipt(
                args.out, code=getattr(exc, "code", type(exc).__name__),
                reason=getattr(exc, "detail", "") or str(exc),
                extra={"intended_sha256": _sha(raw)})
            raise
        print(json.dumps({"schema": PRED_SCHEMA, "file_sha256": written_sha,
                          "out": str(args.out), "counts": grid_counts()}, sort_keys=True))
        return 0
    except (ExactControlsError, OSError, ValueError, TypeError) as exc:
        print(f"STOP: {getattr(exc, 'code', 'input_invalid')}")
        return 2


def score_main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Paper C exact controls: score the validation grid")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score")
    s.add_argument("--predictions", required=True, type=Path)
    s.add_argument("--prediction-sha256", required=True)
    s.add_argument("--prediction-commit", required=True)
    s.add_argument("--repo-root", required=True, type=Path)
    s.add_argument("--out", required=True, type=Path)
    s.add_argument("--attempt", type=Path, default=None)
    args = ap.parse_args(argv)
    try:
        plan_row = require_plan_row(args.repo_root)
        verify_prediction_publication(args.predictions, args.prediction_sha256,
                                      args.prediction_commit, args.repo_root)
        raw = args.predictions.read_bytes()
        pred_doc = _strict_json(raw, "predictions")
        # All cheap guards run before the attempt receipt: a refusal before the
        # receipt leaves the single attempt unused.
        validate_score_input(pred_doc)
        cpu = _cpu_limit_file_in_force()
        attempt_path = args.attempt if args.attempt is not None else Path(str(args.out) + ".attempt.json")
        attempt_doc = {
            "schema": ATTEMPT_SCHEMA,
            "prediction_sha256": _sha(raw),
            "prediction_commit": args.prediction_commit,
            "prediction_path": str(args.predictions),
            "plan_row_id": plan_row["id"],
            "plan_row_sha256": plan_row["decision_sha256"],
            "plan_row_decision_sha256": plan_row["decision_sha256"],
            "plan_sha256": plan_row["plan_sha256"],
            "plan_head": plan_row["head"],
            "score_schema": SCORE_SCHEMA,
            "out": str(args.out),
            **cpu,
        }
        try:
            _write_exclusive(attempt_path, _canonical_bytes(attempt_doc))
        except ExactControlsError as exc:
            if exc.code == "output_exists":
                raise _err("attempt_exists", str(attempt_path)) from exc
            raise _err("attempt_write_failed", str(exc)) from exc
        try:
            result = score_validation_grid(pred_doc)
            out_raw = _canonical_bytes(result)
            written_sha = _write_exclusive(args.out, out_raw)
        except Exception as exc:
            _write_failure_receipt(
                args.out, code=getattr(exc, "code", type(exc).__name__),
                reason=getattr(exc, "detail", "") or str(exc),
                extra={"attempt_path": str(attempt_path),
                       "prediction_sha256": _sha(raw),
                       "prediction_commit": args.prediction_commit,
                       **({"intended_sha256": _sha(out_raw)} if "out_raw" in locals() else {})})
            raise
        print(json.dumps({"schema": SCORE_SCHEMA, "file_sha256": written_sha,
                          "out": str(args.out),
                          "attempt": str(attempt_path),
                          "OM_conflict_pass": result["predictions_checks"]["OM_conflict"]["pass"],
                          "OM_rolling_gain_pass": result["predictions_checks"]["OM_rolling_two_step_gain"]["pass"],
                          "OM_first_gap_pass": result["predictions_checks"]["OM_first_gap_vs_single_recovery"]["pass"],
                          "ToySGD_reversal_pass": result["predictions_checks"]["ToySGD_discrete"]["pass"],
                          "leadingones_pass": result["LeadingOnes_consistency"]["pass"]},
                         sort_keys=True))
        return 0
    except (ExactControlsError, OSError, ValueError, TypeError, KeyError) as exc:
        print(f"STOP: {getattr(exc, 'code', 'score_input_invalid')}")
        return 2


def main(argv=None) -> int:
    # dispatch predict/score while keeping one program entry point
    args = list(argv) if argv is not None else None
    if args is None:
        import sys
        args = sys.argv[1:]
    if not args:
        print("STOP: command_required")
        return 2
    if args[0] == "predict":
        return predict_main(["predict", *args[1:]])
    if args[0] == "score":
        return score_main(["score", *args[1:]])
    print("STOP: command_invalid")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
