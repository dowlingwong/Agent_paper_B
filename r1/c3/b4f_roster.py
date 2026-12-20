"""Paper B §4F four-policy new-start roster, locked arms and preflight checks.

Implements the tier-2 preparation for ``local/20261219-74``:

* N = 7 * min(52, floor(260 / (30.8 * c))) from a qualified summed GPU-hours
  per campaign c, frozen with N before exposure (Science ruling v2);
* disjoint start block 11,300,001..11,300,000+N and audit block
  11,400,001..11,400,000+10N, equal starts per primary T0 task, balanced
  four-arm order (Kev-Decision K, Kev-Pred P, fitted LADDER L, History-only X)
  and a full collision scan against every published registry plus the §4A
  pilot and confirmation blocks;
* the two locked refit configurations selected on the L1 development folds
  (Kev-Decision lr 1e-4 by one-step utility at price 0.1; Kev-Pred lr 3e-5
  by mean RPS), source-only refit lineage and frozen policy identities;
* registry, configuration and exposure disjointness, task scales and scoring
  rule preflight checks.

No experiment, fit, launch, read or reservation is performed here.  The module
imports the released §4A registry helpers without modifying any §4A file.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import random
import re
from decimal import Decimal, localcontext, ROUND_FLOOR
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from r1.c3 import a4_seed_roster as RS
from r1.c3.a4_reduced_x_fit import PRIMARY_TASKS

SCHEMA = "paperb_b4f_roster/v1"
LOCKED_REFITS_SCHEMA = "paperb_b4f_locked_refits/v1"
TASKS = tuple(PRIMARY_TASKS)
N_TASKS = len(TASKS)
ARMS = ("K", "P", "L", "X")
ARM_NAMES = {
    "K": "Kev-Decision",
    "P": "Kev-Pred",
    "L": "fitted LADDER",
    "X": "History-only",
}
ARM_SELECTORS = {
    "K": "Kev-Decision",
    "P": "Kev-Pred",
    "L": "fitted LADDER",
    "X": "History-only",
}
AUDIT_K = 10
MAX_PER_TASK = 52
MAX_STARTS = N_TASKS * MAX_PER_TASK  # 364
START_BASE = 11_300_001
AUDIT_BASE = 11_400_001
MAX_START_BLOCK = (START_BASE, START_BASE + MAX_STARTS - 1)
MAX_AUDIT_BLOCK = (AUDIT_BASE, AUDIT_BASE + MAX_STARTS * AUDIT_K - 1)
CAP_GPU_HOURS_CAMPAIGNS = 260.0
CAP_GPU_HOURS_ENGINEERING = 2.0
CAP_GPU_HOURS_REFITS = 2.0
CAP_AUDIT_CPU_HOURS = 48.0
CAP_RUNS_PER_CAMPAIGN = 20
CAP_MANAGER_CALLS_PER_CAMPAIGN = 80
AUDIT_FITS_PER_START = 50
AUDIT_START_FITS = 10
AUDIT_FINAL_FITS_PER_CAMPAIGN = 10
N_FORMULA = "N = 7 * min(52, floor(260 / (30.8 * c)))"
ROSTER_SEED = 20261219
PRACTICAL_MARGIN = 0.20
ALPHA = 0.05

KEV_DECISION_LR = 1e-4
KEV_PRED_LR = 3e-5
KEV_DECISION_CRITERION = "one_step_utility_at_price_0.1"
KEV_PRED_CRITERION = "mean_rps"
LADDER_CONSTANTS_SHA256 = "4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93"
X_MODEL_SHA256 = "cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d"
LADDER_RULE = "every_valid_proposal_once_no_verify_no_forecast"
X_RULE = "same_rule_layer_verification_caps_no_current_edit"
_HEX64 = re.compile(r"[0-9a-f]{64}")

# Frozen stage binding from Compute -75 addendum 24 (§4F stage record draft,
# reports/20261219-4f-stage-record/pins.json @ e75921e4d, "frozen" block).
# N is a constant here, checked against that stage record, not a free
# parameter of the stage path.
FROZEN_STAGE_RECORD = "reports/20261219-4f-stage-record/pins.json"
FROZEN_N = 364
FROZEN_STARTS_PER_TASK = 52
FROZEN_QUALIFIED_C_GPU_HOURS = 0.056427638043637596
FROZEN_CAMPAIGNS = 1456
FROZEN_AUDIT_FITS = 18200
FROZEN_START_BLOCK = (11_300_001, 11_300_364)
FROZEN_AUDIT_BLOCK = (11_400_001, 11_403_640)
FROZEN_ROSTER_SEED = 20261219
FROZEN_ROSTER_SHA256 = "d42d8af1891b8557dfaea86f18699563924c446c20738d59152839f3e883029c"
FROZEN_ROSTER_FILE_SHA256 = "2ab820d9bbd846a47535c7bdec3bab3d7804b4cee3056cde211023140209b2d6"
FROZEN_ROSTER_BYTES = 87741
FROZEN_FIRST_START = "digits_mlp__s11300001"
FROZEN_FIRST_ARM_ORDER = ("P", "K", "X", "L")
FROZEN_LAST_START = "tabular_mlp__s11300364"
FROZEN_LAST_ARM_ORDER = ("L", "K", "X", "P")


class RosterError(ValueError):
    """A §4F roster, refit, policy or preflight check failed."""


class PolicyIdentityError(RosterError):
    """A frozen policy identity or locked configuration check failed."""


def _canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _digest_body(doc: Mapping[str, Any], *, digest_key: str) -> str:
    body = {k: v for k, v in doc.items() if k != digest_key}
    return hashlib.sha256(_canonical_bytes(body)).hexdigest()


def _is_hex64(value: Any) -> bool:
    return isinstance(value, str) and _HEX64.fullmatch(value) is not None


def _finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def compute_n(c: Any, *, cap_gpu_hours: float = CAP_GPU_HOURS_CAMPAIGNS,
              factor: float = 30.8, max_per_task: int = MAX_PER_TASK) -> dict[str, Any]:
    """Frozen N formula from a qualified summed GPU-hours per campaign c."""
    if not _finite(c) or float(c) <= 0:
        raise RosterError("qualified c (summed GPU-hours per campaign) must be positive and finite")
    if not _finite(cap_gpu_hours) or float(cap_gpu_hours) <= 0:
        raise RosterError("cap_gpu_hours must be positive and finite")
    if not _finite(factor) or float(factor) <= 0:
        raise RosterError("factor must be positive and finite")
    if type(max_per_task) is not int or max_per_task < 2:
        raise RosterError("max_per_task must be an integer >= 2")
    with localcontext() as ctx:
        ctx.prec = 40
        c_dec = Decimal(str(float(c)))
        raw = Decimal(str(float(cap_gpu_hours))) / (Decimal(str(float(factor))) * c_dec)
        per_task_raw = int(raw.to_integral_value(rounding=ROUND_FLOOR))
    per_task = min(max_per_task, max(0, per_task_raw))
    needs_redesign = per_task < 2
    return {
        "c_gpu_hours": float(c),
        "formula": N_FORMULA,
        "per_task_raw": per_task_raw,
        "per_task": per_task,
        "n": 0 if needs_redesign else N_TASKS * per_task,
        "needs_redesign": bool(needs_redesign),
        "max_per_task": max_per_task,
    }


def _a4_forbidden_blocks() -> dict[str, tuple[int, int]]:
    """Published §4A pilot and confirmation seed blocks (closed intervals)."""
    pilot_audit_last = RS.DEFAULT_AUDIT_BASE + RS.STARTS_TOTAL * RS.AUDIT_K - 1
    confirmation_start = tuple(int(v) for v in RS.DEFAULT_CONFIRMATION_BLOCK)
    confirmation_audit_lo = RS.DEFAULT_AUDIT_BASE + RS.STARTS_TOTAL * RS.AUDIT_K
    confirmation_audit_hi = confirmation_audit_lo + 427 * RS.AUDIT_K - 1
    return {
        "a4_pilot_starts": (RS.DEFAULT_START_BASE, RS.DEFAULT_START_LAST),
        "a4_pilot_audits": (RS.DEFAULT_AUDIT_BASE, pilot_audit_last),
        "a4_confirmation_starts": (int(confirmation_start[0]), int(confirmation_start[1])),
        "a4_confirmation_audits": (int(confirmation_audit_lo), int(confirmation_audit_hi)),
    }


def collision_check(start_seeds: Sequence[int], audit_seeds: Sequence[int]) -> dict[str, Any]:
    """Scan §4F seeds against every published registry and the §4A blocks."""
    starts = [int(s) for s in start_seeds]
    audits = [int(s) for s in audit_seeds]
    if any(s <= 0 for s in starts + audits):
        raise RosterError("seed values must be positive integers")
    if len(set(starts)) != len(starts) or len(set(audits)) != len(audits):
        raise RosterError("start and audit seeds must be distinct within their blocks")
    if set(starts) & set(audits):
        raise RosterError("start seeds and audit seeds must be disjoint")
    entries = RS._registry_entries()
    collisions: list[dict[str, Any]] = []
    for label, values in (("starts", starts), ("audits", audits)):
        for seed in values:
            for entry in entries:
                if RS._seed_hits(seed, entry):
                    collisions.append({"block": label, "seed": seed, "registry": entry["name"]})
    forbidden = _a4_forbidden_blocks()
    for label, values in (("starts", starts), ("audits", audits)):
        for seed in values:
            for name, (lo, hi) in forbidden.items():
                if lo <= seed <= hi:
                    collisions.append({"block": label, "seed": seed, "registry": name})
    if collisions:
        names = sorted({c["registry"] for c in collisions})
        raise RosterError(f"seed collision with published registries or §4A blocks: {names}")
    return {
        "verdict": "PASS",
        "registries_checked": len(entries),
        "registry_names": [entry["name"] for entry in entries],
        "a4_forbidden_blocks_checked": {k: list(v) for k, v in forbidden.items()},
        "starts": len(starts),
        "audits": len(audits),
        "collisions": [],
    }


def _arm_order_cycle() -> list[list[str]]:
    """24 permutations with balanced first-arm and permutation counts in prefixes."""
    cycle: list[list[str]] = []
    for index in range(6):
        for first in ARMS:
            rest = [a for a in ARMS if a != first]
            perms = list(itertools.permutations(rest))
            cycle.append([first, *perms[index]])
    assert len(cycle) == 24 and len({tuple(p) for p in cycle}) == 24
    return cycle


_ARM_CYCLE = _arm_order_cycle()


def _balanced_arm_orders(per_task: int, rng: random.Random) -> list[list[str]]:
    repeats = (per_task + len(_ARM_CYCLE) - 1) // len(_ARM_CYCLE)
    orders = [list(p) for p in (_ARM_CYCLE * repeats)[:per_task]]
    rng.shuffle(orders)
    return orders


# ---- add. 128 (Science trace r3 item 5, D15): prospective arm-order correction. INACTIVE ----
# The default rule stays the frozen 24-permutation cycle (shuffled per task) of the published stage roster.
# The paired rule is selected only by ``build_roster(..., order_rule=ORDER_RULE_PAIRED)``.
ORDER_RULE_CYCLE24 = "cycle24_shuffled_v1"
ORDER_RULE_PAIRED = "williams_mirror_pairs_v1"
ORDER_RULES = (ORDER_RULE_CYCLE24, ORDER_RULE_PAIRED)
# Williams Latin square for four treatments (indices into ARMS = K, P, L, X): every arm once per position.
_WILLIAMS = ((0, 1, 3, 2), (1, 2, 0, 3), (2, 3, 1, 0), (3, 0, 2, 1))


def paired_balanced_orders(per_task: int, task_index: int) -> list[list[str]]:
    """Deterministic, outcome-independent arm orders for one task.

    Consecutive starts form mirror pairs (a Williams row and its reverse): within every pair each arm's
    positions sum to 3, so every even prefix has equal mean positions (1.5) for K, P, L and X and K runs
    before P in exactly half the starts; every 8 starts use each arm in each position twice. Rows start at
    Williams row ``task_index mod 4`` and the pair orientation alternates with the task parity, so the one
    residual row of an odd per-task count rotates across tasks (its first arm and its K/P precedence).
    """
    if type(per_task) is not int or per_task < 1:
        raise RosterError("per_task must be a positive integer")
    seq: list[list[str]] = []
    k = 0
    while len(seq) < per_task:
        row = [ARMS[i] for i in _WILLIAMS[(task_index + k) % 4]]
        pair = (row, row[::-1]) if task_index % 2 == 0 else (row[::-1], row)
        seq.extend([list(pair[0]), list(pair[1])])
        k += 1
    return seq[:per_task]


def order_balance(roster: Mapping[str, Any]) -> dict[str, Any]:
    """Arm-position exposure of a roster: per task and overall position counts, mean positions and the
    number of starts with K before P."""
    def stats(rows):
        pos = {arm: [0, 0, 0, 0] for arm in ARMS}
        for row in rows:
            for i, arm in enumerate(row["arm_order"]):
                pos[arm][i] += 1
        n = len(rows)
        mean = {arm: (sum(i * c for i, c in enumerate(pos[arm])) / n if n else None) for arm in ARMS}
        k_first = sum(row["arm_order"].index("K") < row["arm_order"].index("P") for row in rows)
        return {"n": n, "positions": pos, "mean_position": mean, "K_before_P": k_first}
    starts = list(roster["starts"])
    return {"overall": stats(starts),
            "by_task": {task: stats([r for r in starts if r["task"] == task]) for task in TASKS}}


def check_order_rule(roster: Mapping[str, Any]) -> dict[str, Any]:
    """Freeze check: recompute every arm order from the roster's declared rule and verify the balance
    properties of the paired rule (equal mean positions and K/P precedence within each task up to one
    residual start)."""
    rule = roster.get("arm_order_rule", ORDER_RULE_CYCLE24)
    if rule not in ORDER_RULES:
        raise RosterError(f"unknown arm_order_rule {rule!r}")
    report = order_balance(roster)
    if rule == ORDER_RULE_PAIRED:
        per_task = int(roster["starts_per_task"])
        for task_index, task in enumerate(TASKS):
            rows = [r for r in roster["starts"] if r["task"] == task]
            if [r["arm_order"] for r in rows] != paired_balanced_orders(per_task, task_index):
                raise RosterError(f"{task}: arm orders differ from {ORDER_RULE_PAIRED}")
            st = report["by_task"][task]
            if abs(2 * st["K_before_P"] - per_task) > 1:
                raise RosterError(f"{task}: K/P precedence is not balanced")
            sums = {arm: sum(i * c for i, c in enumerate(st["positions"][arm])) for arm in ARMS}
            if max(sums.values()) - min(sums.values()) > 3:
                raise RosterError(f"{task}: arm positions are not balanced")
    return {"arm_order_rule": rule, "roster_sha256": roster.get("roster_sha256"),
            "roster_file_sha256": canonical_roster_file_sha256(roster), **report}


def _check_arm_balance(rows: Sequence[Mapping[str, Any]], per_task: int) -> dict[str, Any]:
    counts: dict[tuple[str, ...], int] = {}
    first = {arm: 0 for arm in ARMS}
    for row in rows:
        order = tuple(row["arm_order"])
        if sorted(order) != sorted(ARMS):
            raise RosterError("arm_order must be a permutation of K, P, L, X")
        counts[order] = counts.get(order, 0) + 1
        first[order[0]] += 1
    values = list(counts.values())
    if max(values) - min(values) > 1:
        raise RosterError("arm permutation counts are not near-balanced within the task")
    first_values = list(first.values())
    if max(first_values) - min(first_values) > 1:
        raise RosterError("first-arm counts are not near-balanced within the task")
    if len(rows) != per_task:
        raise RosterError("arm balance checked on the wrong row count")
    return {
        "permutation_counts": {"".join(k): v for k, v in counts.items()},
        "first_arm_counts": dict(first),
    }


def validate_n(n: Any) -> int:
    if type(n) is not int:
        raise RosterError("N must be an integer")
    if n < 2 * N_TASKS or n > MAX_STARTS:
        raise RosterError(f"N must lie in [{2 * N_TASKS}, {MAX_STARTS}], got {n}")
    if n % N_TASKS != 0:
        raise RosterError(f"N must be divisible by {N_TASKS} for equal starts per task, got {n}")
    return int(n)


def canonical_roster_bytes(roster: Mapping[str, Any]) -> bytes:
    """Canonical compact roster file bytes (sorted keys, final newline)."""
    return (
        json.dumps(roster, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    ).encode("utf-8")


def canonical_roster_file_sha256(roster: Mapping[str, Any]) -> str:
    return hashlib.sha256(canonical_roster_bytes(roster)).hexdigest()


def check_stage_record_binding(
        roster: Mapping[str, Any],
        stage_record: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Check the roster against the frozen §4F stage record (N = 364).

    ``stage_record`` may be the full ``pins.json`` document or its ``frozen``
    block.  With no argument the built-in published constants are checked.
    """
    report = check_roster(roster)
    if roster.get("n") != FROZEN_N:
        raise RosterError(f"stage roster must bind N={FROZEN_N}, got {roster.get('n')!r}")
    if roster.get("starts_per_task") != FROZEN_STARTS_PER_TASK:
        raise RosterError(f"stage roster must have {FROZEN_STARTS_PER_TASK} starts per task")
    if roster.get("seed") != FROZEN_ROSTER_SEED or FROZEN_ROSTER_SEED != ROSTER_SEED:
        raise RosterError(f"stage roster seed must be {FROZEN_ROSTER_SEED}")
    if roster.get("qualified_c_gpu_hours") is None or not math.isclose(
            float(roster["qualified_c_gpu_hours"]), FROZEN_QUALIFIED_C_GPU_HOURS,
            rel_tol=0.0, abs_tol=1e-18):
        raise RosterError("stage roster must freeze the qualified r4 cost c")
    formula = compute_n(FROZEN_QUALIFIED_C_GPU_HOURS)
    if formula["needs_redesign"] or formula["n"] != FROZEN_N or \
            formula["per_task"] != FROZEN_STARTS_PER_TASK:
        raise RosterError("frozen r4 cost no longer gives the stage N=364")
    if roster.get("reserved_start_block") != list(FROZEN_START_BLOCK):
        raise RosterError("stage roster reserved_start_block differs from the stage record")
    if roster.get("reserved_audit_block") != list(FROZEN_AUDIT_BLOCK):
        raise RosterError("stage roster reserved_audit_block differs from the stage record")
    if roster.get("start_block") != list(FROZEN_START_BLOCK):
        raise RosterError("stage roster start_block differs from the stage record")
    if roster.get("audit_block") != list(FROZEN_AUDIT_BLOCK):
        raise RosterError("stage roster audit_block differs from the stage record")
    if roster.get("roster_sha256") != FROZEN_ROSTER_SHA256:
        raise RosterError("stage roster_sha256 differs from the stage record")
    raw = canonical_roster_bytes(roster)
    if len(raw) != FROZEN_ROSTER_BYTES:
        raise RosterError(f"stage roster file is {len(raw)} bytes, expected {FROZEN_ROSTER_BYTES}")
    file_sha = hashlib.sha256(raw).hexdigest()
    if file_sha != FROZEN_ROSTER_FILE_SHA256:
        raise RosterError("stage roster file sha256 differs from the stage record")
    first, last = roster["starts"][0], roster["starts"][-1]
    if first.get("campaign_id") != FROZEN_FIRST_START or \
            tuple(first.get("arm_order", ())) != FROZEN_FIRST_ARM_ORDER:
        raise RosterError("first stage start differs from the stage record")
    if last.get("campaign_id") != FROZEN_LAST_START or \
            tuple(last.get("arm_order", ())) != FROZEN_LAST_ARM_ORDER:
        raise RosterError("last stage start differs from the stage record")
    if stage_record is not None:
        if not isinstance(stage_record, Mapping):
            raise RosterError("stage_record must be a mapping")
        frozen = stage_record.get("frozen", stage_record)
        if not isinstance(frozen, Mapping):
            raise RosterError("stage_record.frozen must be a mapping")
        expected = {
            "n": FROZEN_N,
            "starts_per_task": FROZEN_STARTS_PER_TASK,
            "c_gpu_hours_per_campaign": FROZEN_QUALIFIED_C_GPU_HOURS,
            "campaigns": FROZEN_CAMPAIGNS,
            "audit_fits": FROZEN_AUDIT_FITS,
            "roster_sha256": FROZEN_ROSTER_SHA256,
            "roster_file_sha256": FROZEN_ROSTER_FILE_SHA256,
            "reserved_start_block": list(FROZEN_START_BLOCK),
            "reserved_audit_block": list(FROZEN_AUDIT_BLOCK),
            "start_block": list(FROZEN_START_BLOCK),
            "audit_block": list(FROZEN_AUDIT_BLOCK),
            "roster_seed": FROZEN_ROSTER_SEED,
        }
        for key, value in expected.items():
            if key not in frozen:
                raise RosterError(f"stage record lacks frozen.{key}")
            actual = frozen[key]
            if isinstance(value, float):
                if not _finite(actual) or not math.isclose(
                        float(actual), value, rel_tol=0.0, abs_tol=1e-18):
                    raise RosterError(f"stage record frozen.{key} differs from the frozen constant")
            elif actual != value:
                raise RosterError(f"stage record frozen.{key} differs from the frozen constant")
    return {
        "verdict": "PASS",
        "n": FROZEN_N,
        "starts_per_task": FROZEN_STARTS_PER_TASK,
        "campaigns": FROZEN_CAMPAIGNS,
        "audit_fits": FROZEN_AUDIT_FITS,
        "roster_sha256": FROZEN_ROSTER_SHA256,
        "roster_file_sha256": FROZEN_ROSTER_FILE_SHA256,
        "roster_file_bytes": FROZEN_ROSTER_BYTES,
        "start_block": list(FROZEN_START_BLOCK),
        "audit_block": list(FROZEN_AUDIT_BLOCK),
        "registries_checked": report["registries_checked"],
        "stage_record_checked": stage_record is not None,
    }


def build_stage_roster() -> dict[str, Any]:
    """Build and validate the one frozen §4F stage roster (N = 364)."""
    roster = build_roster(FROZEN_N, c=FROZEN_QUALIFIED_C_GPU_HOURS, seed=FROZEN_ROSTER_SEED)
    check_stage_record_binding(roster)
    return roster


def build_roster(n: int | None = None, *, c: float | None = None,
                 seed: int = ROSTER_SEED, order_rule: str = ORDER_RULE_CYCLE24) -> dict[str, Any]:
    """Build the deterministic §4F roster and canonical digest.

    Supply either N or the qualified cost c; if both are given, N must equal
    the frozen formula from c.  A c yielding fewer than two starts per task
    returns a redesign STOP, never a partial roster.
    """
    if type(seed) is not int:
        raise RosterError("roster seed must be an integer")
    if order_rule not in ORDER_RULES:
        raise RosterError(f"unknown arm order rule {order_rule!r}")
    formula_info = None
    if c is not None:
        formula_info = compute_n(c)
        if formula_info["needs_redesign"]:
            raise RosterError(
                f"redesign required: c={c!r} gives {formula_info['per_task']} starts per task (< 2)")
        if n is not None and int(n) != formula_info["n"]:
            raise RosterError(f"N={n} differs from the frozen formula N={formula_info['n']} for c={c!r}")
        n = formula_info["n"]
    if n is None:
        raise RosterError("supply N or the qualified cost c")
    n = validate_n(n)
    per_task = n // N_TASKS
    rng = random.Random(int(seed))
    starts: list[dict[str, Any]] = []
    start_seeds: list[int] = []
    audit_seeds: list[int] = []
    for task_index, task in enumerate(TASKS):
        task_start_base = START_BASE + task_index * per_task
        task_starts = list(range(task_start_base, task_start_base + per_task))
        orders = (_balanced_arm_orders(per_task, rng) if order_rule == ORDER_RULE_CYCLE24
                  else paired_balanced_orders(per_task, task_index))
        for j, (start_seed, order) in enumerate(zip(task_starts, orders)):
            index = task_index * per_task + j
            audits = [AUDIT_BASE + index * AUDIT_K + k for k in range(AUDIT_K)]
            start_seeds.append(start_seed)
            audit_seeds.extend(audits)
            starts.append({
                "order": index,
                "task": task,
                "start_seed": start_seed,
                "campaign_id": f"{task}__s{start_seed}",
                "arm_order": list(order),
                "audit_seeds": audits,
            })
    body: dict[str, Any] = {
        "schema": SCHEMA,
        "seed": int(seed),
        "n": int(n),
        "tasks": list(TASKS),
        "starts_per_task": per_task,
        "audit_k": AUDIT_K,
        "arms": list(ARMS),
        "arm_names": dict(ARM_NAMES),
        "reserved_start_block": [START_BASE, START_BASE + n - 1],
        "reserved_audit_block": [AUDIT_BASE, AUDIT_BASE + n * AUDIT_K - 1],
        "max_reserved_start_block": list(MAX_START_BLOCK),
        "max_reserved_audit_block": list(MAX_AUDIT_BLOCK),
        "start_block": [start_seeds[0], start_seeds[-1]],
        "audit_block": [audit_seeds[0], audit_seeds[-1]],
        "starts": starts,
    }
    if order_rule != ORDER_RULE_CYCLE24:
        body["arm_order_rule"] = order_rule
    if formula_info is not None:
        body["qualified_c_gpu_hours"] = formula_info["c_gpu_hours"]
        body["n_formula"] = formula_info
    collision_check(start_seeds, audit_seeds)
    body["roster_sha256"] = _digest_body(body, digest_key="roster_sha256")
    check_roster(body)
    return body


def check_roster(roster: Mapping[str, Any]) -> dict[str, Any]:
    """Validate an existing §4F roster, layout, arm balance and collisions."""
    if not isinstance(roster, Mapping) or roster.get("schema") != SCHEMA:
        raise RosterError(f"roster schema must be {SCHEMA!r}")
    if roster.get("roster_sha256") != _digest_body(roster, digest_key="roster_sha256"):
        raise RosterError("roster_sha256 differs from the canonical roster body")
    n = validate_n(roster.get("n"))
    per_task = n // N_TASKS
    if tuple(roster.get("tasks") or ()) != TASKS:
        raise RosterError("roster tasks differ from the seven primary T0 tasks")
    if roster.get("starts_per_task") != per_task or roster.get("audit_k") != AUDIT_K:
        raise RosterError("roster start/audit counts differ from N and K=10")
    if tuple(roster.get("arms") or ()) != ARMS:
        raise RosterError("roster arms must be exactly K, P, L, X")
    if roster.get("arm_names") != ARM_NAMES:
        raise RosterError("roster arm_names differ from the locked arm mapping")
    reserved_start = roster.get("reserved_start_block")
    reserved_audit = roster.get("reserved_audit_block")
    if reserved_start != [START_BASE, START_BASE + n - 1]:
        raise RosterError("reserved_start_block differs from the published §4F layout")
    if reserved_audit != [AUDIT_BASE, AUDIT_BASE + n * AUDIT_K - 1]:
        raise RosterError("reserved_audit_block differs from the published §4F layout")
    if roster.get("max_reserved_start_block") != list(MAX_START_BLOCK) or \
            roster.get("max_reserved_audit_block") != list(MAX_AUDIT_BLOCK):
        raise RosterError("max reserved §4F blocks differ from the published reservation")
    if "qualified_c_gpu_hours" in roster:
        info = compute_n(roster["qualified_c_gpu_hours"])
        if info["needs_redesign"] or info["n"] != n:
            raise RosterError("roster N differs from the frozen formula for qualified_c_gpu_hours")
        if roster.get("n_formula") != info:
            raise RosterError("n_formula differs from the frozen computation")
    elif "n_formula" in roster:
        raise RosterError("n_formula present without qualified_c_gpu_hours")
    starts = roster.get("starts")
    if not isinstance(starts, list) or len(starts) != n:
        raise RosterError(f"roster must have exactly {n} starts")
    expected_starts = list(range(START_BASE, START_BASE + n))
    expected_audits = [AUDIT_BASE + index * AUDIT_K + k for index in range(n) for k in range(AUDIT_K)]
    seen_starts: set[int] = set()
    seen_audits: set[int] = set()
    per_task_rows: dict[str, list[dict[str, Any]]] = {task: [] for task in TASKS}
    for index, row in enumerate(starts):
        if not isinstance(row, Mapping):
            raise RosterError("roster start row is not an object")
        if row.get("order") != index:
            raise RosterError("roster start order is not contiguous")
        task = row.get("task")
        if task not in per_task_rows:
            raise RosterError(f"roster has an unknown task {task!r}")
        start_seed = row.get("start_seed")
        if type(start_seed) is not int or start_seed <= 0 or start_seed in seen_starts:
            raise RosterError("roster start seeds must be distinct positive integers")
        seen_starts.add(start_seed)
        if row.get("campaign_id") != f"{task}__s{start_seed}":
            raise RosterError("roster campaign_id differs from task__s<start_seed>")
        audits = row.get("audit_seeds")
        if (not isinstance(audits, list) or len(audits) != AUDIT_K
                or any(type(s) is not int or s <= 0 for s in audits)
                or len(set(audits)) != AUDIT_K):
            raise RosterError("each roster start needs ten distinct positive audit seeds")
        expected_row_audits = [AUDIT_BASE + index * AUDIT_K + k for k in range(AUDIT_K)]
        if audits != expected_row_audits:
            raise RosterError("audit seeds do not follow the reserved §4F audit layout")
        if seen_audits & set(audits):
            raise RosterError("audit seeds are duplicated across starts")
        seen_audits.update(audits)
        order = row.get("arm_order")
        if not isinstance(order, list) or sorted(order) != sorted(ARMS):
            raise RosterError("each roster start needs an arm order containing K, P, L, X")
        per_task_rows[task].append(dict(row))
    if sorted(seen_starts) != expected_starts:
        raise RosterError("roster start seeds do not use the reserved §4F start block prefix")
    if sorted(seen_audits) != expected_audits:
        raise RosterError("roster audit seeds do not use the reserved §4F audit block")
    balance = {}
    for task, rows in per_task_rows.items():
        if len(rows) != per_task:
            raise RosterError(f"{task}: expected {per_task} starts, got {len(rows)}")
        balance[task] = _check_arm_balance(rows, per_task)
    if "arm_order_rule" in roster:
        if roster["arm_order_rule"] == ORDER_RULE_CYCLE24:
            raise RosterError("the default arm order rule is never declared in the roster body")
        check_order_rule(roster)
    start_seeds = sorted(seen_starts)
    audit_seeds = sorted(seen_audits)
    if roster.get("start_block") != [start_seeds[0], start_seeds[-1]]:
        raise RosterError("start_block differs from the actual start seeds")
    if roster.get("audit_block") != [audit_seeds[0], audit_seeds[-1]]:
        raise RosterError("audit_block differs from the actual audit seeds")
    collision = collision_check(start_seeds, audit_seeds)
    return {
        **collision,
        "roster_sha256": roster["roster_sha256"],
        "n": n,
        "starts_per_task": per_task,
        "audit_k": AUDIT_K,
        "start_block": roster["start_block"],
        "audit_block": roster["audit_block"],
        "arm_balance_by_task": balance,
    }


def _require_str(value: Any, what: str) -> str:
    if not isinstance(value, str) or not value:
        raise RosterError(f"{what} must be a non-empty string")
    return value


def _require_hex64(value: Any, what: str) -> str:
    if not _is_hex64(value):
        raise RosterError(f"{what} must be a full lowercase SHA-256")
    return value


def validate_source_only_lineage(lineage: Mapping[str, Any]) -> dict[str, Any]:
    """Refuse a refit lineage whose source groups overlap exclusion/evaluation groups."""
    if not isinstance(lineage, Mapping):
        raise RosterError("lineage must be an object")
    if lineage.get("source_only") is not True:
        raise RosterError("lineage.source_only must be true")
    source = lineage.get("source_groups")
    excluded = lineage.get("excluded_groups")
    evaluation = lineage.get("evaluation_inputs_excluded")
    if not isinstance(source, list) or not source or any(not isinstance(s, str) or not s for s in source):
        raise RosterError("lineage.source_groups must be a non-empty list of names")
    if not isinstance(excluded, list) or not excluded or any(not isinstance(s, str) or not s for s in excluded):
        raise RosterError("lineage.excluded_groups must be a non-empty list of names")
    if not isinstance(evaluation, list) or not evaluation or any(not isinstance(s, str) or not s for s in evaluation):
        raise RosterError("lineage.evaluation_inputs_excluded must be a non-empty list")
    overlap = sorted(set(source) & set(excluded))
    if overlap:
        raise RosterError(f"source and excluded groups overlap: {overlap}")
    if any("test" in str(x).lower() or "eval" in str(x).lower() for x in source):
        raise RosterError("source_groups must not name test/evaluation data")
    target = lineage.get("target_groups", [])
    if not isinstance(target, list) or any(not isinstance(s, str) or not s for s in target):
        raise RosterError("lineage.target_groups must be a list of names when present")
    if set(source) & set(target):
        raise RosterError("source groups overlap the §4F target groups")
    overlap_count = lineage.get("overlap_count", 0)
    if type(overlap_count) is not int or overlap_count != 0:
        raise RosterError("lineage.overlap_count must be integer 0")
    return {
        "source_only": True,
        "source_groups": list(source),
        "excluded_groups": list(excluded),
        "evaluation_inputs_excluded": list(evaluation),
        "target_groups": list(target),
        "overlap_count": 0,
    }


def validate_locked_refits(refits: Mapping[str, Any]) -> dict[str, Any]:
    """Validate the two locked Kev refit configurations and source-only lineage."""
    if not isinstance(refits, Mapping) or refits.get("schema") != LOCKED_REFITS_SCHEMA:
        raise PolicyIdentityError(f"locked refits schema must be {LOCKED_REFITS_SCHEMA!r}")
    configs = refits.get("configs")
    if not isinstance(configs, Mapping) or set(configs) != {"K", "P"}:
        raise PolicyIdentityError("locked refits configs must contain exactly K and P")
    expected = {
        "K": (ARM_NAMES["K"], ARM_SELECTORS["K"], KEV_DECISION_LR, KEV_DECISION_CRITERION),
        "P": (ARM_NAMES["P"], ARM_SELECTORS["P"], KEV_PRED_LR, KEV_PRED_CRITERION),
    }
    base_models = []
    recipes = []
    out = {}
    for arm in ("K", "P"):
        cfg = configs[arm]
        if not isinstance(cfg, Mapping):
            raise PolicyIdentityError(f"configs.{arm} must be an object")
        name, selector, lr, criterion = expected[arm]
        if cfg.get("name") != name or cfg.get("selector") != selector:
            raise PolicyIdentityError(f"configs.{arm} name/selector must be {name!r}/{selector!r}")
        if not _finite(cfg.get("learning_rate")) or \
                not math.isclose(float(cfg["learning_rate"]), float(lr), rel_tol=1e-12, abs_tol=0.0):
            raise PolicyIdentityError(f"configs.{arm}.learning_rate must be {lr!r}")
        if cfg.get("criterion") != criterion:
            raise PolicyIdentityError(f"configs.{arm}.criterion must be {criterion!r}")
        base = _require_str(cfg.get("base_model"), f"configs.{arm}.base_model")
        recipe = cfg.get("recipe")
        if not isinstance(recipe, (str, Mapping)) or not recipe:
            raise PolicyIdentityError(f"configs.{arm}.recipe must be a non-empty string or object")
        base_models.append(base)
        recipes.append(_canonical_bytes(recipe))
        selection = cfg.get("selection_record")
        if not isinstance(selection, Mapping):
            raise PolicyIdentityError(f"configs.{arm}.selection_record is required")
        _require_str(selection.get("path"), f"configs.{arm}.selection_record.path")
        _require_hex64(selection.get("sha256"), f"configs.{arm}.selection_record.sha256")
        if cfg.get("locked") is not True:
            raise PolicyIdentityError(f"configs.{arm}.locked must be true")
        out[arm] = {
            "name": name,
            "selector": selector,
            "learning_rate": float(cfg["learning_rate"]),
            "criterion": criterion,
            "base_model": base,
            "recipe_sha256": hashlib.sha256(_canonical_bytes(recipe)).hexdigest(),
            "selection_record": dict(selection),
            "locked": True,
        }
    if base_models[0] != base_models[1]:
        raise PolicyIdentityError("Kev-Decision and Kev-Pred must share the same base model")
    if recipes[0] != recipes[1]:
        raise PolicyIdentityError("Kev-Decision and Kev-Pred must share the same training recipe")
    lineage = validate_source_only_lineage(refits.get("lineage"))
    return {"configs": out, "lineage": lineage, "selectors": list(expected)}


def check_policy_identities(arm_pins: Mapping[str, Any], *,
                            require_released_hashes: bool = True) -> dict[str, Any]:
    """Validate the four arm pins and refuse proven identical deployed policies."""
    if not isinstance(arm_pins, Mapping) or set(arm_pins) != set(ARMS):
        raise PolicyIdentityError("arm_pins must contain exactly K, P, L, X")
    out: dict[str, Any] = {}
    for arm in ARMS:
        doc = arm_pins[arm]
        if not isinstance(doc, Mapping):
            raise PolicyIdentityError(f"arm_pins.{arm} must be an object")
        if doc.get("name") != ARM_NAMES[arm] or doc.get("selector") != ARM_SELECTORS[arm]:
            raise PolicyIdentityError(f"arm_pins.{arm} name/selector must be {ARM_NAMES[arm]!r}")
    for arm, expected_lr in (("K", KEV_DECISION_LR), ("P", KEV_PRED_LR)):
        doc = arm_pins[arm]
        if not _finite(doc.get("learning_rate")) or \
                not math.isclose(float(doc["learning_rate"]), float(expected_lr), rel_tol=1e-12, abs_tol=0.0):
            raise PolicyIdentityError(f"arm_pins.{arm}.learning_rate must be {expected_lr!r}")
        model = doc.get("model")
        if not isinstance(model, Mapping):
            raise PolicyIdentityError(f"arm_pins.{arm}.model must be an object")
        path = _require_str(model.get("path"), f"arm_pins.{arm}.model.path")
        sha = _require_hex64(model.get("sha256"), f"arm_pins.{arm}.model.sha256")
        out[arm] = {
            "name": ARM_NAMES[arm], "selector": ARM_SELECTORS[arm],
            "learning_rate": float(doc["learning_rate"]),
            "model": {"path": path, "sha256": sha},
            "identity_sha256": hashlib.sha256(_canonical_bytes({
                "arm": arm, "name": ARM_NAMES[arm], "selector": ARM_SELECTORS[arm],
                "learning_rate": float(doc["learning_rate"]), "model_sha256": sha,
            })).hexdigest(),
        }
    if arm_pins["K"]["model"]["sha256"] == arm_pins["P"]["model"]["sha256"]:
        raise PolicyIdentityError("Kev-Decision and Kev-Pred frozen models are identical; stop before exposure")
    if out["K"]["identity_sha256"] == out["P"]["identity_sha256"]:
        raise PolicyIdentityError("Kev-Decision and Kev-Pred policy identities are identical")
    for arm, key, expected_sha, rule in (
        ("L", "constants", LADDER_CONSTANTS_SHA256, LADDER_RULE),
        ("X", "model", X_MODEL_SHA256, X_RULE),
    ):
        doc = arm_pins[arm]
        pin = doc.get(key)
        if not isinstance(pin, Mapping):
            raise PolicyIdentityError(f"arm_pins.{arm}.{key} must be an object")
        path = _require_str(pin.get("path"), f"arm_pins.{arm}.{key}.path")
        sha = _require_hex64(pin.get("sha256"), f"arm_pins.{arm}.{key}.sha256")
        if require_released_hashes and sha != expected_sha:
            raise PolicyIdentityError(f"arm_pins.{arm}.{key}.sha256 must equal released pin {expected_sha}")
        if doc.get("rule") != rule:
            raise PolicyIdentityError(f"arm_pins.{arm}.rule must be {rule!r}")
        out[arm] = {
            "name": ARM_NAMES[arm], "selector": ARM_SELECTORS[arm],
            key: {"path": path, "sha256": sha},
            "rule": rule,
            "identity_sha256": hashlib.sha256(_canonical_bytes({
                "arm": arm, "name": ARM_NAMES[arm], "selector": ARM_SELECTORS[arm],
                key: sha, "rule": rule,
            })).hexdigest(),
        }
    identities = {arm: out[arm]["identity_sha256"] for arm in ARMS}
    if len(set(identities.values())) != len(ARMS):
        raise PolicyIdentityError("two frozen policy identities coincide")
    return {
        "arms": {arm: {k: v for k, v in out[arm].items() if k != "identity_sha256"} for arm in ARMS},
        "identity_sha256": identities,
        "identical_policies": False,
    }


def load_task_scales(constants_path: Path | str, *,
                     expected_sha256: str | None = LADDER_CONSTANTS_SHA256) -> dict[str, Any]:
    """Validate the frozen G2 constants and return task sigma_node and LADDER c."""
    path = Path(constants_path)
    if not path.is_file():
        raise RosterError(f"constants file not found: {path}")
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if expected_sha256 is not None and actual != expected_sha256:
        raise RosterError(f"constants sha256 {actual} differs from expected {expected_sha256}")
    try:
        constants = json.loads(raw)
    except ValueError as exc:
        raise RosterError(f"constants JSON invalid: {exc}") from exc
    if not isinstance(constants, Mapping):
        raise RosterError("constants must be a JSON object")
    nodes = constants.get("nodes")
    if not isinstance(nodes, Mapping):
        raise RosterError("constants lacks the nodes table")
    sigma: dict[str, float] = {}
    ladder_c = {}
    for task in TASKS:
        node = nodes.get(task)
        if not isinstance(node, Mapping):
            raise RosterError(f"{task}: missing from constants nodes")
        value = node.get("sigma_node")
        noise = node.get("noise") if isinstance(node.get("noise"), Mapping) else {}
        if not _finite(value) or float(value) <= 0:
            raise RosterError(f"{task}: sigma_node must be positive and finite")
        if "sigma_node" in noise and (
                not _finite(noise["sigma_node"])
                or float(noise["sigma_node"]) != float(value)):
            raise RosterError(f"{task}: node sigma_node differs from noise table sigma_node")
        if not _finite(noise.get("delta_n")):
            raise RosterError(f"{task}: noise delta_n must be finite")
        ladder = node.get("LADDER")
        if not isinstance(ladder, Mapping):
            raise RosterError(f"{task}: missing LADDER constants")
        c_val = ladder.get("c")
        if not _finite(c_val) or float(c_val) < -3.0 or float(c_val) > 3.0:
            raise RosterError(f"{task}: LADDER c must be finite in [-3, 3]")
        if not _finite(ladder.get("sigma_node")) or float(ladder["sigma_node"]) != float(value):
            raise RosterError(f"{task}: LADDER sigma_node differs from node sigma_node")
        sigma[task] = float(value)
        ladder_c[task] = float(c_val)
    return {
        "constants_sha256": actual,
        "sigma_node": sigma,
        "ladder_c": ladder_c,
    }


def check_scoring_rules(config: Mapping[str, Any]) -> dict[str, Any]:
    """Validate the frozen §4F scoring and analysis settings (descriptive only)."""
    if not isinstance(config, Mapping):
        raise RosterError("scoring config must be an object")
    if config.get("primary_contrast") != ["K", "P"]:
        raise RosterError("primary contrast must be Kev-Decision (K) minus Kev-Pred (P)")
    if list(config.get("reference_arms", [])) != ["L", "X"]:
        raise RosterError("reference arms must be L and X")
    if config.get("audit_k") != AUDIT_K:
        raise RosterError("audit_k must be 10")
    if not _finite(config.get("practical_margin")) or \
            not math.isclose(float(config["practical_margin"]), PRACTICAL_MARGIN, rel_tol=0.0, abs_tol=1e-12):
        raise RosterError("practical_margin must be 0.20 (position reported relative to +0.20)")
    if not _finite(config.get("alpha")) or \
            not math.isclose(float(config["alpha"]), ALPHA, rel_tol=0.0, abs_tol=1e-12):
        raise RosterError("alpha must be 0.05 (two-sided 95% interval)")
    if config.get("descriptive_only") is not True:
        raise RosterError("the §4F primary contrast is descriptive at every feasible N (no confirmatory/equivalence claim)")
    if config.get("equivalence_claim") is not False:
        raise RosterError("no equivalence claim is permitted for §4F")
    if config.get("oriented") != "final_minus_start" or config.get("divide_once_by_sigma_node") is not True:
        raise RosterError("scoring must orient final-minus-start and divide once by frozen task sigma_node")
    if config.get("paired_audit_seeds_per_start") != AUDIT_K:
        raise RosterError("scoring must average over the ten paired audit seeds per start")
    return {
        "primary_contrast": ["K", "P"],
        "reference_arms": ["L", "X"],
        "audit_k": AUDIT_K,
        "practical_margin": PRACTICAL_MARGIN,
        "alpha": ALPHA,
        "descriptive_only": True,
        "equivalence_claim": False,
        "oriented": "final_minus_start",
        "divide_once_by_sigma_node": True,
        "interval": "two_sided_95_stratified_paired_t_satterthwaite",
    }


def check_configuration_exposure_disjointness(
        roster: Mapping[str, Any],
        start_configs: Mapping[str, Any],
        *,
        excluded_config_hashes: Iterable[str] = (),
        exposures: Mapping[str, Iterable[str]] | None = None,
        excluded_exposures: Iterable[str] = ()) -> dict[str, Any]:
    """Validate fresh start configurations and exposure disjointness for a roster."""
    check_roster(roster)
    starts = roster["starts"]
    expected_ids = [row["campaign_id"] for row in starts]
    if not isinstance(start_configs, Mapping):
        raise RosterError("start_configs must be an object keyed by campaign_id or start_seed")
    normalized: dict[str, str] = {}
    for row in starts:
        cid = row["campaign_id"]
        key = cid if cid in start_configs else str(row["start_seed"])
        if key not in start_configs:
            raise RosterError(f"missing start configuration for {cid}")
        raw = start_configs[key]
        if isinstance(raw, Mapping):
            value = raw.get("config_sha256")
        else:
            value = raw
        normalized[cid] = _require_hex64(value, f"start_configs[{key}]")
    extra = set(start_configs) - set(expected_ids) - {str(r["start_seed"]) for r in starts}
    if extra:
        raise RosterError(f"start_configs has unknown keys: {sorted(extra)}")
    excluded = set()
    for value in excluded_config_hashes:
        excluded.add(_require_hex64(value, "excluded_config_hashes item"))
    if set(normalized.values()) & excluded:
        raise RosterError("a §4F start configuration overlaps an excluded configuration")
    by_task: dict[str, list[str]] = {task: [] for task in TASKS}
    for row in starts:
        by_task[row["task"]].append(normalized[row["campaign_id"]])
    for task, hashes in by_task.items():
        if len(set(hashes)) != len(hashes):
            raise RosterError(f"{task}: duplicate fresh start configuration hash within the task")
    if len(set(normalized.values())) != len(normalized):
        raise RosterError("fresh start configuration hashes are not distinct across starts")
    excluded_exp = {_require_str(x, "excluded_exposures item") for x in excluded_exposures}
    exposure_report = {"checked": exposures is not None, "records": 0}
    if exposures is not None:
        if not isinstance(exposures, Mapping):
            raise RosterError("exposures must be an object keyed by campaign_id")
        for row in starts:
            cid = row["campaign_id"]
            if cid not in exposures:
                raise RosterError(f"missing exposure record for {cid}")
            ids = list(exposures[cid])
            if any(not isinstance(x, str) or not x for x in ids):
                raise RosterError(f"exposure identifiers for {cid} must be non-empty strings")
            overlap = set(ids) & excluded_exp
            if overlap:
                raise RosterError(f"{cid}: exposure overlaps excluded exposure: {sorted(overlap)}")
            exposure_report["records"] += len(ids)
    return {
        "verdict": "PASS",
        "starts": len(starts),
        "unique_configurations": len(set(normalized.values())),
        "configuration_disjoint_from_excluded": True,
        "exposure": exposure_report,
        "excluded_exposures_checked": len(excluded_exp),
    }


def preflight_checks(*, roster: Mapping[str, Any], refits: Mapping[str, Any],
                     arm_pins: Mapping[str, Any], scoring_config: Mapping[str, Any],
                     constants_path: Path | str | None = None,
                     require_released_hashes: bool = True,
                     start_configs: Mapping[str, Any] | None = None,
                     excluded_config_hashes: Iterable[str] = (),
                     exposures: Mapping[str, Iterable[str]] | None = None,
                     excluded_exposures: Iterable[str] = ()) -> dict[str, Any]:
    """Run the Local §4F preflight checks and return their combined report."""
    roster_report = check_roster(roster)
    refit_report = validate_locked_refits(refits)
    policy_report = check_policy_identities(arm_pins, require_released_hashes=require_released_hashes)
    scoring_report = check_scoring_rules(scoring_config)
    scales = None
    if constants_path is not None:
        expected = LADDER_CONSTANTS_SHA256 if require_released_hashes else None
        scales = load_task_scales(constants_path, expected_sha256=expected)
    config_report = None
    if start_configs is not None:
        config_report = check_configuration_exposure_disjointness(
            roster, start_configs, excluded_config_hashes=excluded_config_hashes,
            exposures=exposures, excluded_exposures=excluded_exposures)
    return {
        "roster": roster_report,
        "locked_refits": refit_report,
        "policy_identities": policy_report,
        "scoring_rules": scoring_report,
        "task_scales": scales,
        "configuration_exposure": config_report,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--n", type=int, default=None)
    parser.add_argument("--c", type=float, default=None,
                        help="qualified summed GPU-hours per campaign (sets N)")
    parser.add_argument("--seed", type=int, default=ROSTER_SEED)
    parser.add_argument("--stage-record", type=Path, default=None,
                        help="optional §4F stage-record pins.json to check the frozen binding against")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        stage_record = None
        stage_requested = args.n is None and args.c is None
        if args.stage_record is not None:
            raw_record = args.stage_record.read_bytes()
            stage_record = json.loads(raw_record)
        if stage_requested:
            if args.seed != FROZEN_ROSTER_SEED:
                raise RosterError(f"stage roster seed is frozen at {FROZEN_ROSTER_SEED}")
            roster = build_stage_roster()
            binding = check_stage_record_binding(roster, stage_record)
        else:
            roster = build_roster(args.n, c=args.c, seed=args.seed)
            binding = None
        raw = canonical_roster_bytes(roster)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            os.write(fd, raw)
            os.fsync(fd)
        finally:
            os.close(fd)
        report = check_roster(roster)
    except (RosterError, RS.RosterError, OSError, ValueError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps({
        "out": str(args.out), "n": roster["n"],
        "roster_sha256": roster["roster_sha256"],
        "file_sha256": hashlib.sha256(raw).hexdigest(),
        "file_bytes": len(raw),
        "starts_per_task": roster["starts_per_task"],
        "start_block": roster["start_block"], "audit_block": roster["audit_block"],
        "stage_binding": binding,
        "verdict": report["verdict"], "registries_checked": report["registries_checked"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
