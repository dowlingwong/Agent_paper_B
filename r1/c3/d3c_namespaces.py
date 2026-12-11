"""Check D.3c instance, audit, verify and engineering-smoke seed namespaces.

The proposed blocks come from the D.3c pre-declaration draft and smoke spec.
Paper C's registry uses half-open ``[lo, hi)`` ranges; the D.3 reserved table
uses closed intervals.  This checker keeps those semantics distinct and reads
no label, test or evaluation value.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

from r1.c3 import p3_split
from r1.c3.analysis_guard import refuse_sealed
from r1.c3.d3_analysis import RESERVED_SEED_NAMESPACES, sweep_instance_seed_universe

REPO_ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = REPO_ROOT / "paperC/seeds/registry_v1.json"
EXTENSION_PATH = REPO_ROOT / "paperC/seeds/registry_e2_extension_v1.json"
REGISTRY_SCHEMA = "paperc_seed_registry/v1"
EXTENSION_SCHEMA = "paperc_e2_seed_registry_extension/v1"

NODES = ("mlab_cifar10", "mlgym_fmnist", "mlgym_breakout_minatar")
NODE_SUITES = {"mlab_cifar10": "MLAgentBench", "mlgym_fmnist": "MLGym",
               "mlgym_breakout_minatar": "MLGym"}
INSTANCE_BLOCKS = {
    "mlab_cifar10": (71001, 71012),
    "mlgym_fmnist": (71013, 71024),
    "mlgym_breakout_minatar": (71025, 71036),
}
INSTANCE_SEEDS = tuple(seed for low, high in INSTANCE_BLOCKS.values() for seed in range(low, high + 1))
AUDIT_BASE = 72001
AUDIT_K = 10
VERIFY_BASE = 73001
VERIFY_CALLS = 80
VERIFY_RUNS = 2
SMOKE_NODE = "mlgym_fmnist"
SMOKE_INSTANCE_SEEDS = (79001, 79002)
SMOKE_VERIFY_BASE = 79201


class D3CNamespaceError(ValueError):
    """A fail-closed seed-namespace refusal."""


def _instance_index(instance_seed: int) -> int:
    if type(instance_seed) is not int or instance_seed not in INSTANCE_SEEDS:
        raise D3CNamespaceError("instance seed is outside the D.3c production blocks")
    return instance_seed - INSTANCE_SEEDS[0]


def instance_seed(node: str, index: int) -> int:
    if node not in INSTANCE_BLOCKS or type(index) is not int or not 0 <= index < 12:
        raise D3CNamespaceError("D.3c node/index is outside the declared 3 x 12 roster")
    return INSTANCE_BLOCKS[node][0] + index


def audit_seed(instance_seed: int, k: int) -> int:
    if type(k) is not int or not 0 <= k < AUDIT_K:
        raise D3CNamespaceError("D.3c audit index must be in 0..9")
    return AUDIT_BASE + AUDIT_K * _instance_index(instance_seed) + k


def verify_seed(instance_seed: int, call_index: int, pair_index: int) -> int:
    if type(call_index) is not int or not 1 <= call_index <= VERIFY_CALLS or \
            type(pair_index) is not int or not 0 <= pair_index < VERIFY_RUNS:
        raise D3CNamespaceError("D.3c verify call/pair index is outside the declared law")
    return VERIFY_BASE + 160 * _instance_index(instance_seed) + 2 * (call_index - 1) + pair_index


def smoke_verify_seed(smoke_index: int, call_index: int, pair_index: int) -> int:
    if type(smoke_index) is not int or not 0 <= smoke_index < len(SMOKE_INSTANCE_SEEDS) or \
            type(call_index) is not int or not 1 <= call_index <= VERIFY_CALLS or \
            type(pair_index) is not int or not 0 <= pair_index < VERIFY_RUNS:
        raise D3CNamespaceError("D.3c smoke verify index is outside the declared law")
    return SMOKE_VERIFY_BASE + 160 * smoke_index + 2 * (call_index - 1) + pair_index


def declared_d3c_seeds() -> dict[str, set[int]]:
    blocks = {f"instance:{node}": set(range(low, high + 1))
              for node, (low, high) in INSTANCE_BLOCKS.items()}
    blocks["audit"] = {audit_seed(seed, k) for seed in INSTANCE_SEEDS for k in range(AUDIT_K)}
    blocks["verify"] = {verify_seed(seed, call, pair) for seed in INSTANCE_SEEDS
                        for call in range(1, VERIFY_CALLS + 1) for pair in range(VERIFY_RUNS)}
    blocks[f"smoke_instance:{SMOKE_NODE}"] = set(SMOKE_INSTANCE_SEEDS)
    blocks["smoke_verify"] = {smoke_verify_seed(index, call, pair)
                              for index in range(len(SMOKE_INSTANCE_SEEDS))
                              for call in range(1, VERIFY_CALLS + 1) for pair in range(VERIFY_RUNS)}
    return blocks


def _sha(path: Path) -> str:
    refuse_sealed(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_json(path: Path, schema: str) -> dict[str, Any]:
    refuse_sealed(path)
    try:
        data = json.loads(path.read_text())
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise D3CNamespaceError(f"cannot read seed registry {path}") from exc
    if not isinstance(data, dict) or data.get("schema") != schema:
        raise D3CNamespaceError(f"seed registry {path} does not use {schema}")
    return data


def _range(row: Mapping[str, Any], label: str) -> tuple[int, int]:
    lo, hi = row.get("lo"), row.get("hi")
    if type(lo) is not int or type(hi) is not int or lo < 0 or hi <= lo:
        raise D3CNamespaceError(f"seed registry range {label} is malformed")
    return lo, hi


def _registry_ranges(data: Mapping[str, Any], extension: Mapping[str, Any]) -> list[tuple[str, int, int]]:
    ranges: list[tuple[str, int, int]] = []
    for section in ("paper_b", "paper_c"):
        rows = data.get(section)
        if not isinstance(rows, list):
            raise D3CNamespaceError(f"seed registry lacks {section}")
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("name"), str):
                raise D3CNamespaceError(f"seed registry {section} row is malformed")
            lo, hi = _range(row, f"{section}:{row['name']}")
            ranges.append((f"{section}:{row['name']}", lo, hi))
    reservations = extension.get("paper_c_real_reservations")
    if not isinstance(reservations, dict):
        raise D3CNamespaceError("seed registry extension lacks real reservations")
    paper_c_names = {row["name"] for row in data["paper_c"]}
    for name, row in reservations.items():
        if not isinstance(name, str) or not isinstance(row, dict) or row.get("parent") not in paper_c_names:
            raise D3CNamespaceError(f"seed extension reservation {name!r} has an unknown Paper C parent")
        lo, hi = _range(row, f"extension:{name}")
        parent = next(item for item in data["paper_c"] if item["name"] == row["parent"])
        parent_lo, parent_hi = _range(parent, f"paper_c:{parent['name']}")
        if lo < parent_lo or hi > parent_hi:
            raise D3CNamespaceError(f"seed extension reservation {name!r} lies outside its parent")
        ranges.append((f"extension:{name}", lo, hi))
    claims = data.get("paper_c_claims")
    if not isinstance(claims, list):
        raise D3CNamespaceError("seed registry claims section is missing or malformed")
    for claim in claims:
        if not isinstance(claim, dict) or not isinstance(claim.get("index_ranges", {}), dict):
            raise D3CNamespaceError("seed registry claim row is malformed")
        claim_name = claim.get("claim") or claim.get("name")
        if not isinstance(claim_name, str):
            raise D3CNamespaceError("seed registry claim has no name")
        block, value = claim.get("block"), claim.get("value")
        if block not in paper_c_names or type(value) is not int:
            raise D3CNamespaceError(f"seed registry claim {claim_name!r} has an invalid parent/value")
        parent = next(item for item in data["paper_c"] if item["name"] == block)
        parent_lo, parent_hi = _range(parent, f"paper_c:{block}")
        if not parent_lo <= value < parent_hi:
            raise D3CNamespaceError(f"seed registry claim {claim_name!r} value lies outside its parent")
        ranges.append((f"claim:{claim_name}:value", value, value + 1))
        for name, interval in claim.get("index_ranges", {}).items():
            if not isinstance(name, str) or not isinstance(interval, list) or len(interval) != 2 or \
                    any(type(value) is not int for value in interval) or interval[1] <= interval[0]:
                raise D3CNamespaceError(f"seed registry claim range {claim_name}:{name} is malformed")
            ranges.append((f"claim:{claim_name}:{name}", interval[0], interval[1]))
    return ranges


def _summary(seeds: set[int]) -> list[int]:
    return [min(seeds), max(seeds), len(seeds)]


def check_d3c_namespaces(*, registry_path: Path | str = REGISTRY_PATH,
                         extension_path: Path | str = EXTENSION_PATH) -> dict[str, Any]:
    """Refuse any overlap among D.3c blocks or with a registered namespace."""
    if any(NODE_SUITES[node] != p3_split.T1_SUITES[node] for node in NODES):
        raise D3CNamespaceError("D.3c node mapping differs from the pinned P3 T1 mapping")
    registry_file, extension_file = Path(registry_path), Path(extension_path)
    registry = _load_json(registry_file, REGISTRY_SCHEMA)
    extension = _load_json(extension_file, EXTENSION_SCHEMA)
    ranges = _registry_ranges(registry, extension)
    blocks = declared_d3c_seeds()

    names = sorted(blocks)
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            overlap = blocks[left] & blocks[right]
            if overlap:
                raise D3CNamespaceError(f"D.3c {left} and {right} seeds overlap at {min(overlap)}")

    reserved: dict[str, list[int]] = {}
    for label, interval in RESERVED_SEED_NAMESPACES.items():
        used = sweep_instance_seed_universe() if interval is None else set(range(interval[0], interval[1] + 1))
        reserved[label] = _summary(used)
        for name, seeds in blocks.items():
            overlap = seeds & used
            if overlap:
                raise D3CNamespaceError(f"D.3c {name} seeds meet reserved namespace {label!r} at {min(overlap)}")

    for label, lo, hi in ranges:
        used = set(range(lo, hi))  # Paper C registry and extension ranges are half-open.
        for name, seeds in blocks.items():
            overlap = seeds & used
            if overlap:
                raise D3CNamespaceError(f"D.3c {name} seeds meet {label!r} at {min(overlap)}")

    return {
        "verdict": "PASS",
        "blocks": {name: _summary(seeds) for name, seeds in blocks.items()},
        "node_mapping": dict(NODE_SUITES),
        "registry": {
            "path": registry_file.relative_to(REPO_ROOT).as_posix()
            if registry_file.is_relative_to(REPO_ROOT) else str(registry_file),
            "sha256": _sha(registry_file), "ranges_checked": len(ranges),
        },
        "extension": {
            "path": extension_file.relative_to(REPO_ROOT).as_posix()
            if extension_file.is_relative_to(REPO_ROOT) else str(extension_file),
            "sha256": _sha(extension_file),
        },
        "reserved": reserved,
        "code": {path: _sha(REPO_ROOT / path) for path in
                 ("r1/c3/d3c_namespaces.py", "r1/c3/d3_analysis.py", "r1/c3/p3_split.py")},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        verdict = check_d3c_namespaces()
    except D3CNamespaceError as exc:
        parser.exit(1, f"STOP: {exc}\n")
    print(json.dumps(verdict, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
