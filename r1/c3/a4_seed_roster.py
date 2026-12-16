"""§4A variance-pilot seed roster and registry collision check (local/20261216-12, tier 2).

Builds the 56 fresh starts (8 per primary T0 task) and ten audit seeds per start from the
proposed disjoint blocks, draws the balanced F/X arm order within each task from a fixed
seed, checks the seeds against every published registry in the repository, and writes the
roster with a canonical digest.  No start, campaign, audit, model call or reservation is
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

from r1.c3 import d3_analysis as D3
from r1.c3 import d3_verify_namespaces as D3V
from r1.c3 import d3c_namespaces as D3C
from r1.c3.a4_reduced_x_fit import PRIMARY_TASKS

SCHEMA = "paperb_a4_seed_roster/v1"
TASKS = tuple(PRIMARY_TASKS)
STARTS_PER_TASK = 8
AUDIT_K = 10
STARTS_TOTAL = len(TASKS) * STARTS_PER_TASK
# The originally proposed block 3,000,001-3,204,830 collides with Paper C's registry
# claims (claim:esyn_rng_root:p3_decomposition [3,000,000, 4,000,000)).  This block is
# the same relative layout shifted +8,000,000 into the clear range [11,000,000, 20,261,013).
DEFAULT_START_BASE = 11_000_001
DEFAULT_START_LAST = DEFAULT_START_BASE + STARTS_TOTAL - 1
DEFAULT_AUDIT_BASE = 11_200_001
DEFAULT_AUDIT_LAST = DEFAULT_AUDIT_BASE + STARTS_TOTAL * AUDIT_K - 1
DEFAULT_AUDIT_RESERVED_LAST = DEFAULT_AUDIT_BASE + (STARTS_TOTAL + 427) * AUDIT_K - 1
DEFAULT_CONFIRMATION_BLOCK = (11_100_001, 11_100_427)
ROSTER_SEED = 20261216
# Published LeadingOnes B v1.1 stage ledger (DACBENCH_B_CPU_PREFLIGHT_20261216.md and the
# 16 Dec stage records): 8,021,776 SHA-256-derived 63-bit seeds, minimum
# 98,293,473,189 (sha256 530546d9c8a1838d17a18b98dc0c5b131e1d48aea52cc55e0a66e9b7df3676b0).
LEADINGONES_MIN_SEED = 98_293_473_189
LEADINGONES_MAX_SEED = (1 << 63) - 1


class RosterError(ValueError):
    """A roster build, digest or collision check failed."""


def _canonical_bytes(obj: Mapping[str, Any]) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _digest_body(roster: Mapping[str, Any]) -> str:
    body = {k: v for k, v in roster.items() if k != "roster_sha256"}
    return hashlib.sha256(_canonical_bytes(body)).hexdigest()


def _registry_entries() -> list[dict[str, Any]]:
    """All published seed namespaces, as exact sets or closed/half-open ranges."""
    entries: list[dict[str, Any]] = []

    def add_set(label: str, seeds: set[int]) -> None:
        entries.append({"name": label, "kind": "set", "values": set(seeds),
                        "summary": [min(seeds), max(seeds), len(seeds)] if seeds else None})

    def add_closed(label: str, lo: int, hi: int) -> None:
        entries.append({"name": label, "kind": "closed", "intervals": [(lo, hi)],
                        "summary": [lo, hi, hi - lo + 1]})

    def add_halfopen(label: str, lo: int, hi: int) -> None:
        entries.append({"name": label, "kind": "halfopen", "intervals": [(lo, hi)],
                        "summary": [lo, hi - 1, hi - lo]})

    for name, seeds in D3.declared_d3_seeds().items():
        add_set(f"D3 declared {name}", seeds)
    for label, interval in D3.RESERVED_SEED_NAMESPACES.items():
        if interval is None:
            add_set(f"D3 reserved: {label}", D3.sweep_instance_seed_universe())
        else:
            add_closed(f"D3 reserved: {label}", int(interval[0]), int(interval[1]))
    verify = D3V.check_verify_namespaces()
    add_closed("D3 verify seeds (20000 + 10*budget_index + pair_index)", int(verify["min_seed"]),
               int(verify["max_seed"]))
    for name, seeds in D3C.declared_d3c_seeds().items():
        add_set(f"D3c declared {name}", seeds)

    registry = D3C._load_json(D3C.REGISTRY_PATH, D3C.REGISTRY_SCHEMA)
    extension = D3C._load_json(D3C.EXTENSION_PATH, D3C.EXTENSION_SCHEMA)
    for label, lo, hi in D3C._registry_ranges(registry, extension):
        add_halfopen(f"Paper C registry/extension: {label}", int(lo), int(hi))

    add_closed("LeadingOnes B v1.1 stage seed ledger floor", LEADINGONES_MIN_SEED, LEADINGONES_MAX_SEED)
    return entries


def _seed_hits(seed: int, entry: Mapping[str, Any]) -> bool:
    if entry["kind"] == "set":
        return seed in entry["values"]
    for lo, hi in entry["intervals"]:
        if entry["kind"] == "closed":
            if lo <= seed <= hi:
                return True
        elif lo <= seed < hi:
            return True
    return False


def collision_check(start_seeds: list[int], audit_seeds: list[int],
                    confirmation_block: tuple[int, int] | None = None,
                    audit_reserved_block: tuple[int, int] | None = None) -> dict[str, Any]:
    """Check the pilot seeds (and reserved blocks) against all published registries."""
    entries = _registry_entries()
    collisions: list[dict[str, Any]] = []
    labels = ("starts", "audits", "confirmation", "audit_reserved")
    blocks = [start_seeds, audit_seeds]
    for label, block in (("confirmation", confirmation_block), ("audit_reserved", audit_reserved_block)):
        if block is None:
            blocks.append([])
            continue
        lo, hi = int(block[0]), int(block[1])
        if lo > hi:
            raise RosterError(f"{label} block must have lo <= hi")
        blocks.append(list(range(lo, hi + 1)))
    for label, values in zip(labels, blocks):
        for seed in values:
            for entry in entries:
                if _seed_hits(int(seed), entry):
                    collisions.append({"block": label, "seed": int(seed), "registry": entry["name"]})
    if collisions:
        names = sorted({c["registry"] for c in collisions})
        raise RosterError(f"seed collision with published registries: {names}")
    return {
        "verdict": "PASS",
        "registries_checked": len(entries),
        "registry_names": [entry["name"] for entry in entries],
        "starts": len(start_seeds),
        "audits": len(audit_seeds),
        "confirmation_excluded": confirmation_block is not None,
        "audit_reserved_checked": len(blocks[3]),
        "collisions": [],
    }


def build_roster(*, start_base: int = DEFAULT_START_BASE, audit_base: int = DEFAULT_AUDIT_BASE,
                 confirmation_block: tuple[int, int] = DEFAULT_CONFIRMATION_BLOCK,
                 seed: int = ROSTER_SEED) -> dict[str, Any]:
    """Build the deterministic 56-start roster and its canonical digest."""
    if any(type(v) is not int for v in (start_base, audit_base, seed)):
        raise RosterError("bases and seed must be integers")
    if start_base <= 0 or audit_base <= 0:
        raise RosterError("seed bases must be positive")
    confirmation = (int(confirmation_block[0]), int(confirmation_block[1]))
    if confirmation[0] > confirmation[1]:
        raise RosterError("confirmation block must have lo <= hi")

    rng = random.Random(int(seed))
    starts: list[dict[str, Any]] = []
    start_seeds: list[int] = []
    all_audits: list[int] = []
    for task_index, task in enumerate(TASKS):
        task_start_base = start_base + task_index * STARTS_PER_TASK
        task_starts = list(range(task_start_base, task_start_base + STARTS_PER_TASK))
        arm_orders = [["F", "X"]] * (STARTS_PER_TASK // 2) + \
                     [["X", "F"]] * (STARTS_PER_TASK // 2)
        rng.shuffle(arm_orders)
        for j, (start_seed, arm_order) in enumerate(zip(task_starts, arm_orders)):
            index = task_index * STARTS_PER_TASK + j
            audits = [audit_base + index * AUDIT_K + k for k in range(AUDIT_K)]
            start_seeds.append(start_seed)
            all_audits.extend(audits)
            starts.append({
                "order": index,
                "task": task,
                "start_seed": start_seed,
                "campaign_id": f"{task}__s{start_seed}",
                "arm_order": list(arm_order),
                "audit_seeds": audits,
            })

    body: dict[str, Any] = {
        "schema": SCHEMA,
        "seed": int(seed),
        "tasks": list(TASKS),
        "starts_per_task": STARTS_PER_TASK,
        "audit_k": AUDIT_K,
        "start_block": [start_seeds[0], start_seeds[-1]],
        "audit_block": [all_audits[0], all_audits[-1]],
        "audit_reserved_block": [
            audit_base,
            audit_base + (STARTS_TOTAL + (confirmation[1] - confirmation[0] + 1)) * AUDIT_K - 1,
        ],
        "confirmation_block": [confirmation[0], confirmation[1]],
        "starts": starts,
    }
    collision_check(start_seeds, all_audits, confirmation, tuple(body["audit_reserved_block"]))
    body["roster_sha256"] = _digest_body(body)
    check_roster(body)
    return body


def check_roster(roster: Mapping[str, Any]) -> dict[str, Any]:
    """Validate an existing roster, its digest and its registry collisions."""
    if not isinstance(roster, Mapping) or roster.get("schema") != SCHEMA:
        raise RosterError(f"roster schema must be {SCHEMA!r}")
    if roster.get("roster_sha256") != _digest_body(roster):
        raise RosterError("roster_sha256 differs from the canonical roster body")
    if tuple(roster.get("tasks") or ()) != TASKS:
        raise RosterError("roster tasks differ from the seven primary T0 tasks")
    if roster.get("starts_per_task") != STARTS_PER_TASK or roster.get("audit_k") != AUDIT_K:
        raise RosterError("roster start/audit counts differ from 8 per task and K=10")
    starts = roster.get("starts")
    if not isinstance(starts, list) or len(starts) != STARTS_TOTAL:
        raise RosterError(f"roster must have exactly {STARTS_TOTAL} starts")
    seen_starts: set[int] = set()
    seen_audits: set[int] = set()
    per_task: dict[str, list[dict[str, Any]]] = {task: [] for task in TASKS}
    for index, row in enumerate(starts):
        if not isinstance(row, Mapping):
            raise RosterError("roster start row is not an object")
        if row.get("order") != index:
            raise RosterError("roster start order is not contiguous")
        task = row.get("task")
        if task not in per_task:
            raise RosterError(f"roster has an unknown task {task!r}")
        seed = row.get("start_seed")
        if type(seed) is not int or seed <= 0 or seed in seen_starts:
            raise RosterError("roster start seeds must be distinct positive integers")
        seen_starts.add(seed)
        if row.get("campaign_id") != f"{task}__s{seed}":
            raise RosterError("roster campaign_id differs from task__s<start_seed>")
        audits = row.get("audit_seeds")
        if (not isinstance(audits, list) or len(audits) != AUDIT_K
                or any(type(s) is not int or s <= 0 for s in audits)
                or len(set(audits)) != AUDIT_K):
            raise RosterError("each roster start needs ten distinct positive audit seeds")
        if seen_audits & set(audits):
            raise RosterError("audit seeds are duplicated across starts")
        seen_audits.update(audits)
        arm_order = row.get("arm_order")
        if arm_order not in (["F", "X"], ["X", "F"]):
            raise RosterError("each roster start needs an arm order containing F and X")
        per_task[task].append(row)
    for task, rows in per_task.items():
        if len(rows) != STARTS_PER_TASK:
            raise RosterError(f"{task}: expected {STARTS_PER_TASK} starts, got {len(rows)}")
        if sum(1 for row in rows if row["arm_order"] == ["F", "X"]) != STARTS_PER_TASK // 2:
            raise RosterError(f"{task}: F/X order is not balanced 4/4 within the task")
    start_seeds = sorted(seen_starts)
    audit_seeds = sorted(seen_audits)
    if roster.get("start_block") != [start_seeds[0], start_seeds[-1]]:
        raise RosterError("start_block differs from the actual start seeds")
    if roster.get("audit_block") != [audit_seeds[0], audit_seeds[-1]]:
        raise RosterError("audit_block differs from the actual audit seeds")
    confirmation = roster.get("confirmation_block")
    if (not isinstance(confirmation, list) or len(confirmation) != 2
            or any(type(v) is not int for v in confirmation)
            or confirmation[0] > confirmation[1]):
        raise RosterError("confirmation_block must be [lo, hi]")
    reserved = roster.get("audit_reserved_block")
    if (not isinstance(reserved, list) or len(reserved) != 2
            or any(type(v) is not int for v in reserved) or reserved[0] > reserved[1]
            or not (reserved[0] <= audit_seeds[0] and audit_seeds[-1] <= reserved[1])):
        raise RosterError("audit_reserved_block must cover the pilot audit seeds")
    if set(start_seeds) & set(range(confirmation[0], confirmation[1] + 1)) or \
            set(audit_seeds) & set(range(confirmation[0], confirmation[1] + 1)):
        raise RosterError("pilot seeds enter the reserved confirmation block")
    collision = collision_check(start_seeds, audit_seeds, tuple(confirmation), tuple(reserved))
    return {
        **collision,
        "roster_sha256": roster["roster_sha256"],
        "start_block": roster["start_block"],
        "audit_block": roster["audit_block"],
        "audit_reserved_block": roster["audit_reserved_block"],
        "confirmation_block": roster["confirmation_block"],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--start-base", type=int, default=DEFAULT_START_BASE)
    ap.add_argument("--audit-base", type=int, default=DEFAULT_AUDIT_BASE)
    ap.add_argument("--confirmation-lo", type=int, default=DEFAULT_CONFIRMATION_BLOCK[0])
    ap.add_argument("--confirmation-hi", type=int, default=DEFAULT_CONFIRMATION_BLOCK[1])
    ap.add_argument("--seed", type=int, default=ROSTER_SEED)
    args = ap.parse_args(argv)
    try:
        roster = build_roster(start_base=args.start_base, audit_base=args.audit_base,
                              confirmation_block=(args.confirmation_lo, args.confirmation_hi),
                              seed=args.seed)
    except (RosterError, D3.D3InputError, D3V.D3InputError, D3C.D3CNamespaceError, OSError) as exc:
        print(f"STOP: {exc}")
        return 2
    out = Path(args.out)
    raw = (json.dumps(roster, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except OSError as exc:
        print(f"STOP: refusing output {out}: {exc}")
        return 2
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    report = check_roster(roster)
    print(json.dumps({
        "out": str(out), "roster_sha256": roster["roster_sha256"],
        "file_sha256": hashlib.sha256(raw).hexdigest(),
        "start_block": roster["start_block"], "audit_block": roster["audit_block"],
        "audit_reserved_block": roster["audit_reserved_block"],
        "confirmation_block": roster["confirmation_block"],
        "starts": len(roster["starts"]), "audit_seeds": report["audits"],
        "registries_checked": report["registries_checked"], "verdict": report["verdict"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
