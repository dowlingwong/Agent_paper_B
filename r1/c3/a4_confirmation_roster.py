"""§4A confirmation roster generator (local/20261216-19, tier 2).

Builds the balanced confirmation roster for an input N in the reserved range
11,100,001-11,100,427 (N divisible by seven, at least 112 and at most 427), with
equal starts per primary T0 task, a balanced order of the three live arms
F, X and L within each task, ten audit seeds per start from the free block after
the pilot audit seeds, and a collision check against every published registry.
No roster is committed and no campaign, audit, model call or reservation is
performed here.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
from pathlib import Path
from typing import Any, Mapping

from r1.c3 import a4_seed_roster as RS
from r1.c3.a4_reduced_x_fit import PRIMARY_TASKS

SCHEMA = "paperb_a4_confirmation_roster/v1"
TASKS = tuple(PRIMARY_TASKS)
N_TASKS = len(TASKS)
AUDIT_K = RS.AUDIT_K
ARMS = ("F", "X", "L")
MIN_STARTS = 112
MAX_STARTS = 427
RESERVED_START_BLOCK = tuple(RS.DEFAULT_CONFIRMATION_BLOCK)
RESERVED_AUDIT_BLOCK = (
    RS.DEFAULT_AUDIT_BASE + RS.STARTS_TOTAL * RS.AUDIT_K,
    RS.DEFAULT_AUDIT_BASE + RS.STARTS_TOTAL * RS.AUDIT_K + MAX_STARTS * RS.AUDIT_K - 1,
)
ROSTER_SEED = RS.ROSTER_SEED
# Six permutations ordered so every prefix balances the first arm and every
# full cycle contains each permutation once.
PERMUTATION_CYCLE = (
    ("F", "X", "L"),
    ("X", "F", "L"),
    ("L", "F", "X"),
    ("F", "L", "X"),
    ("X", "L", "F"),
    ("L", "X", "F"),
)


class ConfirmationRosterError(ValueError):
    """A confirmation roster build, digest or collision check failed."""


def _canonical_bytes(obj: Mapping[str, Any]) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _digest_body(roster: Mapping[str, Any]) -> str:
    body = {k: v for k, v in roster.items() if k != "roster_sha256"}
    return hashlib.sha256(_canonical_bytes(body)).hexdigest()


def validate_n(n: Any) -> int:
    if type(n) is not int:
        raise ConfirmationRosterError("N must be an integer")
    if n < MIN_STARTS or n > MAX_STARTS:
        raise ConfirmationRosterError(
            f"N must lie in [{MIN_STARTS}, {MAX_STARTS}], got {n}")
    if n % N_TASKS != 0:
        raise ConfirmationRosterError(
            f"N must be divisible by {N_TASKS} for equal starts per task, got {n}")
    return int(n)


def _balanced_permutations(per_task: int, rng: random.Random) -> list[list[str]]:
    orders = [list(PERMUTATION_CYCLE[i % len(PERMUTATION_CYCLE)]) for i in range(per_task)]
    rng.shuffle(orders)
    return orders


def _check_arm_balance(rows: list[Mapping[str, Any]]) -> dict[str, Any]:
    counts = {tuple(order): 0 for order in PERMUTATION_CYCLE}
    first = {arm: 0 for arm in ARMS}
    for row in rows:
        order = tuple(row["arm_order"])
        if order not in counts:
            raise ConfirmationRosterError("arm_order is not a permutation of F, X and L")
        counts[order] += 1
        first[order[0]] += 1
    values = list(counts.values())
    if max(values) - min(values) > 1:
        raise ConfirmationRosterError("arm permutation counts are not balanced within the task")
    first_values = list(first.values())
    if max(first_values) - min(first_values) > 1:
        raise ConfirmationRosterError("first-arm counts are not balanced within the task")
    return {
        "permutation_counts": {"".join(k): v for k, v in counts.items()},
        "first_arm_counts": first,
    }


def collision_check(start_seeds: list[int], audit_seeds: list[int]) -> dict[str, Any]:
    """Check the confirmation seeds and both reserved blocks against all registries."""
    report = RS.collision_check(
        [int(s) for s in start_seeds], [int(s) for s in audit_seeds],
        confirmation_block=RESERVED_START_BLOCK,
        audit_reserved_block=RESERVED_AUDIT_BLOCK,
    )
    return {
        "verdict": report["verdict"],
        "registries_checked": report["registries_checked"],
        "registry_names": report["registry_names"],
        "starts": report["starts"],
        "audits": report["audits"],
        "reserved_start_block_checked": RESERVED_START_BLOCK,
        "reserved_audit_block_checked": RESERVED_AUDIT_BLOCK,
        "collisions": [],
    }


def build_confirmation_roster(n: int, *, seed: int = ROSTER_SEED) -> dict[str, Any]:
    """Build the deterministic confirmation roster for N starts and its digest."""
    n = validate_n(n)
    if type(seed) is not int:
        raise ConfirmationRosterError("roster seed must be an integer")
    per_task = n // N_TASKS
    rng = random.Random(int(seed))
    starts: list[dict[str, Any]] = []
    start_seeds: list[int] = []
    audit_seeds: list[int] = []
    for task_index, task in enumerate(TASKS):
        task_seed_base = RESERVED_START_BLOCK[0] + task_index * per_task
        task_starts = list(range(task_seed_base, task_seed_base + per_task))
        orders = _balanced_permutations(per_task, rng)
        for j, (start_seed, order) in enumerate(zip(task_starts, orders)):
            index = task_index * per_task + j
            audits = [RESERVED_AUDIT_BLOCK[0] + index * AUDIT_K + k for k in range(AUDIT_K)]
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
        "reserved_start_block": list(RESERVED_START_BLOCK),
        "reserved_audit_block": list(RESERVED_AUDIT_BLOCK),
        "start_block": [start_seeds[0], start_seeds[-1]],
        "audit_block": [audit_seeds[0], audit_seeds[-1]],
        "starts": starts,
    }
    collision_check(start_seeds, audit_seeds)
    body["roster_sha256"] = _digest_body(body)
    check_confirmation_roster(body)
    return body


def check_confirmation_roster(roster: Mapping[str, Any]) -> dict[str, Any]:
    """Validate an existing confirmation roster, its layout, balance and collisions."""
    if not isinstance(roster, Mapping) or roster.get("schema") != SCHEMA:
        raise ConfirmationRosterError(f"roster schema must be {SCHEMA!r}")
    if roster.get("roster_sha256") != _digest_body(roster):
        raise ConfirmationRosterError("roster_sha256 differs from the canonical roster body")
    n = validate_n(roster.get("n"))
    per_task = n // N_TASKS
    if tuple(roster.get("tasks") or ()) != TASKS:
        raise ConfirmationRosterError("roster tasks differ from the seven primary T0 tasks")
    if roster.get("starts_per_task") != per_task or roster.get("audit_k") != AUDIT_K:
        raise ConfirmationRosterError("roster start/audit counts differ from N and K=10")
    if tuple(roster.get("arms") or ()) != ARMS:
        raise ConfirmationRosterError("roster arms must be exactly F, X and L")
    if roster.get("reserved_start_block") != list(RESERVED_START_BLOCK) or \
            roster.get("reserved_audit_block") != list(RESERVED_AUDIT_BLOCK):
        raise ConfirmationRosterError("reserved start/audit blocks differ from the published reservation")
    starts = roster.get("starts")
    if not isinstance(starts, list) or len(starts) != n:
        raise ConfirmationRosterError(f"roster must have exactly {n} starts")
    expected_starts = list(range(RESERVED_START_BLOCK[0], RESERVED_START_BLOCK[0] + n))
    expected_audits = [RESERVED_AUDIT_BLOCK[0] + index * AUDIT_K + k
                       for index in range(n) for k in range(AUDIT_K)]
    seen_starts: set[int] = set()
    seen_audits: set[int] = set()
    per_task_rows: dict[str, list[dict[str, Any]]] = {task: [] for task in TASKS}
    for index, row in enumerate(starts):
        if not isinstance(row, Mapping):
            raise ConfirmationRosterError("roster start row is not an object")
        if row.get("order") != index:
            raise ConfirmationRosterError("roster start order is not contiguous")
        task = row.get("task")
        if task not in per_task_rows:
            raise ConfirmationRosterError(f"roster has an unknown task {task!r}")
        seed = row.get("start_seed")
        if type(seed) is not int or seed <= 0 or seed in seen_starts:
            raise ConfirmationRosterError("roster start seeds must be distinct positive integers")
        seen_starts.add(seed)
        if row.get("campaign_id") != f"{task}__s{seed}":
            raise ConfirmationRosterError("roster campaign_id differs from task__s<start_seed>")
        audits = row.get("audit_seeds")
        if (not isinstance(audits, list) or len(audits) != AUDIT_K
                or any(type(s) is not int or s <= 0 for s in audits)
                or len(set(audits)) != AUDIT_K):
            raise ConfirmationRosterError("each roster start needs ten distinct positive audit seeds")
        if seen_audits & set(audits):
            raise ConfirmationRosterError("audit seeds are duplicated across starts")
        expected_row_audits = [RESERVED_AUDIT_BLOCK[0] + index * AUDIT_K + k for k in range(AUDIT_K)]
        if audits != expected_row_audits:
            raise ConfirmationRosterError("audit seeds do not follow the reserved confirmation audit layout")
        seen_audits.update(audits)
        order = row.get("arm_order")
        if not isinstance(order, list) or tuple(order) not in PERMUTATION_CYCLE:
            raise ConfirmationRosterError("each roster start needs an arm order containing F, X and L")
        per_task_rows[task].append(dict(row))
    if sorted(seen_starts) != expected_starts:
        raise ConfirmationRosterError("roster start seeds do not use the reserved confirmation block prefix")
    if sorted(seen_audits) != expected_audits:
        raise ConfirmationRosterError("roster audit seeds do not use the free confirmation audit block")
    for task, rows in per_task_rows.items():
        if len(rows) != per_task:
            raise ConfirmationRosterError(f"{task}: expected {per_task} starts, got {len(rows)}")
        _check_arm_balance(rows)
    start_seeds = sorted(seen_starts)
    audit_seeds = sorted(seen_audits)
    if roster.get("start_block") != [start_seeds[0], start_seeds[-1]]:
        raise ConfirmationRosterError("start_block differs from the actual start seeds")
    if roster.get("audit_block") != [audit_seeds[0], audit_seeds[-1]]:
        raise ConfirmationRosterError("audit_block differs from the actual audit seeds")
    if set(start_seeds) & set(range(RS.DEFAULT_START_BASE, RS.DEFAULT_START_LAST + 1)) or \
            set(audit_seeds) & set(range(RS.DEFAULT_AUDIT_BASE,
                                         RS.DEFAULT_AUDIT_BASE + RS.STARTS_TOTAL * AUDIT_K)):
        raise ConfirmationRosterError("confirmation seeds overlap the pilot seed blocks")
    collision = collision_check(start_seeds, audit_seeds)
    return {
        **collision,
        "roster_sha256": roster["roster_sha256"],
        "n": n,
        "starts_per_task": per_task,
        "audit_k": AUDIT_K,
        "start_block": roster["start_block"],
        "audit_block": roster["audit_block"],
        "reserved_start_block": roster["reserved_start_block"],
        "reserved_audit_block": roster["reserved_audit_block"],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n", required=True, type=int)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--seed", type=int, default=ROSTER_SEED)
    args = ap.parse_args(argv)
    try:
        roster = build_confirmation_roster(args.n, seed=args.seed)
        out = Path(args.out)
        raw = (json.dumps(roster, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        out.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            os.write(fd, raw)
            os.fsync(fd)
        finally:
            os.close(fd)
        report = check_confirmation_roster(roster)
    except (ConfirmationRosterError, RS.RosterError, OSError, ValueError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps({
        "out": str(args.out), "n": roster["n"],
        "roster_sha256": roster["roster_sha256"],
        "file_sha256": hashlib.sha256(raw).hexdigest(),
        "starts_per_task": roster["starts_per_task"],
        "start_block": roster["start_block"], "audit_block": roster["audit_block"],
        "reserved_start_block": roster["reserved_start_block"],
        "reserved_audit_block": roster["reserved_audit_block"],
        "audit_seeds": report["audits"], "registries_checked": report["registries_checked"],
        "verdict": report["verdict"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
