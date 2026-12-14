#!/usr/bin/env python3
"""Compute -13 recheck of Local's proposed budget-pilot seed table (read-only, no reservation).

Checks the three Local generator bound intervals against the 83 distinct reserved
intervals in Compute's registry metadata at 10cd31084, checks that the three blocks
are mutually disjoint, and records the D26 / later-Paper-C coverage gaps.
No seed is assigned, reserved or drawn; no label, evaluation, test, audit or
campaign value is opened.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
META = json.loads((HERE / "registry_metadata.json").read_text())
INPUT = json.loads((HERE / "input.json").read_text())

# The two committed Paper C registries were byte-identical at 10cd31084 and at
# origin/main dceffdd78 when this recheck was prepared (checked with git show).
PAPER_C_HASHES = {
    "paperC/seeds/registry_v1.json": {
        "10cd31084": "e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733",
        "origin_main_dceffdd78": "e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733",
    },
    "paperC/seeds/registry_e2_extension_v1.json": {
        "10cd31084": "de958af79eb73647f795305bcfe5a309ef55116fafc1d6f2cb25eeb7a2cdc68f",
        "origin_main_dceffdd78": "de958af79eb73647f795305bcfe5a309ef55116fafc1d6f2cb25eeb7a2cdc68f",
    },
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(lo: int, hi: int, semantics: str) -> tuple[int, int]:
    return (lo, hi + 1) if semantics == "closed" else (lo, hi)


def overlap(a: tuple[int, int], b: tuple[int, int]):
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return (lo, hi - 1) if lo < hi else None


reserved = []
for row in META["reserved_blocks"]:
    reserved.append((row["name"], *normalize(row["lo"], row["hi"], row["semantics"])))
for row in META["paper_c_blocks"]:
    reserved.append((row["name"], *normalize(row["lo"], row["hi"], row["semantics"])))
distinct = sorted({(lo, hi) for _, lo, hi in reserved})
name_of = {}
for name, lo, hi in reserved:
    name_of.setdefault((lo, hi), name)

hits = []
for block in INPUT["blocks"]:
    local = (block["lo"], block["hi"])
    for lo, hi in distinct:
        hit = overlap(local, (lo, hi))
        if hit:
            hits.append({"purpose": block["purpose"], "reserved": name_of[(lo, hi)],
                         "lo": hit[0], "hi": hit[1]})
    if not (block["lo"] <= block["synthetic_min"] <= block["synthetic_max"] < block["hi"]):
        raise SystemExit(f"STOP: synthetic extrema outside block for {block['purpose']}")
    for value in (block["synthetic_min"], block["synthetic_max"]):
        for lo, hi in distinct:
            if lo <= value < hi:
                raise SystemExit(
                    f"STOP: synthetic {block['purpose']} extremum {value} in reserved [{lo},{hi})")

blocks = INPUT["blocks"]
disjoint = []
for i, a in enumerate(blocks):
    for b in blocks[i + 1:]:
        hit = overlap((a["lo"], a["hi"]), (b["lo"], b["hi"]))
        disjoint.append({"a": a["purpose"], "b": b["purpose"], "disjoint": hit is None,
                         "overlap": hit})

updates = {}
for path, hashes in PAPER_C_HASHES.items():
    same = hashes["10cd31084"] == hashes["origin_main_dceffdd78"]
    updates[path] = {"same_at_10cd31084_and_origin_main": same, **hashes}

metadata_source_hashes = {row["path"]: row["sha256"] for row in META["sources"]}
metadata_match = {
    path: metadata_source_hashes.get(path) == hashes["10cd31084"]
    for path, hashes in PAPER_C_HASHES.items()
}

verdict = "PASS" if not hits and all(row["disjoint"] for row in disjoint) else "STOP"
result = {
    "schema": "paper_b_budget_pilot_seed_recheck/v1",
    "purpose": "Compute -13 independent interval recheck of Local's proposed pilot seed table",
    "labels_or_values_read": False,
    "local_branch": INPUT["local_branch"],
    "local_commit": INPUT["local_commit"],
    "proposal_path": INPUT["proposal_path"],
    "proposal_sha256": INPUT["proposal_sha256"],
    "registry_metadata_path": str(HERE / "registry_metadata.json"),
    "registry_metadata_sha256": sha(HERE / "registry_metadata.json"),
    "input_path": str(HERE / "input.json"),
    "input_sha256": sha(HERE / "input.json"),
    "reserved_descriptors": len(reserved),
    "distinct_reserved_intervals": len(distinct),
    "local_blocks": blocks,
    "collisions": hits,
    "mutual_disjointness": disjoint,
    "paper_c_registry_updates": updates,
    "paper_c_registry_hashes_match_metadata": metadata_match,
    "d26": {
        "actual_streams_stored": False,
        "status": "INCOMPLETE: the external harness manager_seed() stream is not stored in the "
                  "pinned checkout; only the derivation and the committed Paper C example "
                  "manager_seed(\"pc-guarded-first-digits_mlp__s62000\",0,0,0)=3705560136 are reviewed. "
                  "The pilot must enumerate the actual values at launch and compare them with Local's map.",
    },
    "later_paper_c": {
        "status": "No later Paper C reservation file is present beyond registry_v1.json and "
                  "registry_e2_extension_v1.json in the pinned coverage; both are byte-identical at "
                  "10cd31084 and origin/main dceffdd78. Any later file is unenumerated, not passed.",
        "pending_namespaces": META["pending_namespaces"],
        "coverage": META["coverage"],
    },
    "verdict": verdict,
}
(HERE / "recheck.json").write_text(json.dumps(result, indent=2) + "\n")

lines = [
    "paper_b_budget_pilot seed-table recheck",
    f"verdict {verdict}",
    f"local_commit {INPUT['local_commit']}",
    f"proposal_sha256 {INPUT['proposal_sha256']}",
    f"registry_metadata_sha256 {result['registry_metadata_sha256']}",
    f"reserved_descriptors {len(reserved)}",
    f"distinct_reserved_intervals {len(distinct)}",
    f"collisions {len(hits)}",
    "",
    "local blocks:",
]
lines += [f"- {b['purpose']} [{b['lo']},{b['hi']}) distinct {b['distinct']} "
          f"synthetic {b['synthetic_min']}..{b['synthetic_max']}" for b in blocks]
lines += ["", "mutual disjointness:"]
lines += [f"- {row['a']} vs {row['b']}: {'disjoint' if row['disjoint'] else 'OVERLAP'}"
          for row in disjoint]
lines += ["", "Paper C registry updates:"]
lines += [f"- {path}: same={row['same_at_10cd31084_and_origin_main']} "
          f"sha256 {row['10cd31084']}" for path, row in updates.items()]
lines += ["", "D26:", f"- {result['d26']['status']}",
          "", "later Paper C:", f"- {result['later_paper_c']['status']}"]
(HERE / "receipt.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
