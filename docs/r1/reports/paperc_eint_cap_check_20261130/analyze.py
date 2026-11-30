#!/usr/bin/env python3
"""Analyzer for the E-INT bounded cap check (compute/20261130-01).

Reads the sealed attempt directories and applies the R1-PAPERC-EINT-CAP-CHECK rule:
a cap qualifies when both B attempts OOM and both A+B attempts finish at seed 61005;
the highest qualifying cap is confirmed with all four cells at seeds 61006 and 61007;
a replicated boundary needs baseline, A and A+B to finish and B to OOM on both seeds.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PHASES = {"phase1": ROOT / "phase1", "phase1b": ROOT / "phase1b", "phase2": ROOT / "phase2"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_attempts():
    attempts = []
    for phase, root in PHASES.items():
        for result_path in sorted(root.glob("*/result.json")):
            result = json.loads(result_path.read_text())
            result["_phase"] = phase
            result["_dir"] = str(result_path.parent.relative_to(ROOT))
            attempts.append(result)
    return attempts


def is_oom(result):
    return result["status"] == "out_of_memory"


def main():
    attempts = load_attempts()
    by = {(a["seed"], a["context"], bool(a["packed"])): a for a in attempts}
    # Seed 61005 phase-1 caps.
    cap2176 = [a for a in attempts if a["_phase"] == "phase1"]
    cap2208 = [a for a in attempts if a["_phase"] == "phase1b"]
    def classify(cases):
        b = [a for a in cases if a["context"] == 1536 and not a["packed"]]
        ab = [a for a in cases if a["context"] == 1536 and a["packed"]]
        return {
            "B_attempts": len(b), "B_oom": sum(is_oom(a) for a in b),
            "A+B_attempts": len(ab), "A+B_complete": sum(a["status"] == "complete" for a in ab),
            "qualifies": len(b) == 2 and all(is_oom(a) for a in b)
            and len(ab) == 2 and all(a["status"] == "complete" for a in ab),
        }
    c2176, c2208 = classify(cap2176), classify(cap2208)
    qualifying = []
    if c2176["qualifies"]:
        qualifying.append(2176)
    if c2208["qualifies"]:
        qualifying.append(2208)
    highest = max(qualifying) if qualifying else None

    # Confirmation cells at the highest qualifying cap.
    confirm = {}
    replicated = False
    if highest is not None:
        cap_bytes = highest * 1048576
        for seed in (61006, 61007):
            cells = {}
            for name, context, packed in (("baseline", 512, False), ("A", 512, True),
                                          ("B", 1536, False), ("A+B", 1536, True)):
                a = by.get((seed, context, packed))
                cells[name] = None if a is None else {
                    "status": a["status"], "peak_reserved_bytes": a.get("whole_process_peak_reserved_bytes"),
                    "cap_bytes": a["allocator_cap_bytes"], "dir": a["_dir"],
                }
            confirm[str(seed)] = cells
        replicated = all(
            cells["baseline"] and cells["baseline"]["status"] == "complete"
            and cells["A"] and cells["A"]["status"] == "complete"
            and cells["A+B"] and cells["A+B"]["status"] == "complete"
            and cells["B"] and cells["B"]["status"] == "out_of_memory"
            for cells in confirm.values())

    if replicated:
        verdict = "replicated split"
    elif highest is not None:
        verdict = "cap-sensitive unreplicated"
    else:
        verdict = "no split"

    # GPU-hours: attempt process wall time and the phase lease windows.
    attempt_seconds = sum(float(a.get("wall_seconds", 0.0)) for a in attempts)
    leases = {}
    for phase, root in PHASES.items():
        lease = root / "lease.json"
        released = root / "lease-released-utc.txt"
        if lease.is_file() and released.is_file():
            start = json.loads(lease.read_text())["acquired_utc"]
            end = released.read_text().strip()
            leases[phase] = {"acquired_utc": start, "released_utc": end,
                             "seconds": round((datetime.fromisoformat(end.replace("Z", "+00:00"))
                                               - datetime.fromisoformat(start.replace("Z", "+00:00"))).total_seconds(), 3)}
    lease_seconds = sum(v["seconds"] for v in leases.values())

    # Per-seed ordered-target digests must agree across cells and phases.
    per_seed = {}
    for a in attempts:
        seed = str(a["seed"])
        per_seed.setdefault(seed, {})[a["_dir"]] = {
            str(step["update"]): step["target_sha256"] for step in a.get("steps", [])}
    seed_checks = {}
    for seed, dirs in per_seed.items():
        by_update = {}
        for dirname, steps in dirs.items():
            for update, digest in steps.items():
                by_update.setdefault(update, set()).add(digest)
        seed_checks[seed] = {u: sorted(v) for u, v in sorted(by_update.items())}

    # Pins and digests across every attempt.
    pins = {
        "paper_commit": sorted({a.get("paper_commit") for a in attempts}),
        "driver_sha256": sorted({a.get("driver_sha256") for a in attempts}),
        "binding_receipt_sha256": sorted({a.get("binding_receipt_sha256") for a in attempts}),
        "source_sha256": sorted({json.dumps(a.get("source_sha256"), sort_keys=True) for a in attempts}),
        "gpu_uuid": sorted({a.get("gpu_uuid") for a in attempts}),
        "initial_weights_sha256": sorted({a.get("initial_weights_sha256") for a in attempts}),
    }
    target_digests = {}
    for a in attempts:
        for step in a.get("steps", []):
            target_digests.setdefault(str(step["update"]), set()).add(step["target_sha256"])

    out = {
        "schema": "paperc_eint_cap_check_verdict/v1",
        "task": "compute/20261130-01",
        "verdict": verdict,
        "caps": {"2176": c2176, "2208": c2208, "highest_qualifying_mib": highest},
        "confirmation": confirm,
        "replicated": replicated,
        "attempts": len(attempts),
        "attempt_wall_seconds": round(attempt_seconds, 4),
        "ads_gpu_hours_from_attempts": round(attempt_seconds / 3600.0, 6),
        "leases": leases,
        "lease_seconds_total": round(lease_seconds, 3),
        "ads_gpu_hours_from_leases": round(lease_seconds / 3600.0, 6),
        "pins": pins,
        "target_digests": {k: sorted(v) for k, v in sorted(target_digests.items())},
        "target_digests_by_seed": seed_checks,
        "target_digest_consistent_within_seed": all(
            all(len(v) == 1 for v in per_seed_update.values())
            for per_seed_update in seed_checks.values()),
        "attempt_dirs": sorted(a["_dir"] for a in attempts),
    }
    (ROOT / "CAP_CHECK.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: out[k] for k in ("verdict", "caps", "replicated", "attempts",
                                         "attempt_wall_seconds", "ads_gpu_hours_from_attempts")}, indent=2))
    print("pins", json.dumps(pins, indent=2))
    print("targets", json.dumps(out["target_digests"], indent=2))


if __name__ == "__main__":
    main()
