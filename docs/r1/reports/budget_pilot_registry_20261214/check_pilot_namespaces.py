#!/usr/bin/env python3
"""Budget-pilot seed-registry metadata and collision receipt (Compute -13, part 1).

Read-only: reads the Paper C seed registries and the pinned sources, and writes
the metadata receipt next to this script. It assigns no seed and opens no
label, evaluation, test, audit or campaign value.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
BASE_COMMIT = "bb5dcae4f77737910220f6eeb1889c1a1280a5f9"

# Paper B reserved blocks. Closed intervals, except Paper C entries, which keep
# the registry's half-open ``[lo, hi)`` semantics.
PAPER_B_BLOCKS = [
    ("d3_instance", 6201, 6218, "R7 §4.1: 6201-6218 on every T0 node; instance id <node>__s<seed>"),
    ("d3_smoke_instance", 6301, 6302, "R7 §4.1: engineering smoke on openml_climate"),
    ("d3_smoke_replicate_6301", 6311, 6319, "R7 §4.1: smoke replicate block for 6301"),
    ("d3_smoke_replicate_6302", 6321, 6329, "R7 §4.1: smoke replicate block for 6302"),
    ("d3_replicate", 6501, 6679, "R7 §4.1: replicate j=1..9 of instance i = 6500+10i+j"),
    ("d3_audit", 6701, 6880, "R7 §4.1: audit k=1..10 of instance i = 6700+10i+k"),
    ("d3_verify", 20010, 20801, "R7 §4.1: 20000+10*budget_index+pair_index, budget 1..80, pair 0/1"),
    ("d3c_instance", 71001, 71036, "D.3c predeclaration §5: 3 nodes x 12 instance seeds"),
    ("d3c_audit", 72001, 72360, "D.3c predeclaration §5: 36 x 10 audit seeds"),
    ("d3c_verify", 73001, 78760, "D.3c predeclaration §5: 36 x 160 verify seeds"),
    ("d3c_smoke_instance", 79001, 79002, "D.3c smoke spec: mlgym_fmnist"),
    ("d3c_smoke_verify", 79201, 79520, "D.3c smoke spec: 2 x 160 verify seeds"),
]

# From r1/c3/d3_analysis.py RESERVED_SEED_NAMESPACES (23 Nov 2026 snapshot),
# plus the R7 §4.2 table. These are the extra intervals not already above.
RESERVED_EXTRA = [
    ("p3_t0_split_universe", 100, 276, "R7 §4.2: sweep 1/2 instance seeds (P3 T0 split universe)"),
    ("b2_audit", 7001, 7010, "R7 §4.2: r1/c3/audit.py DEFAULT_SEEDS"),
    ("exam", 9001, 9303, "R7 §4.2: exam instance and audit seeds"),
    ("g1b", 8001, 8010, "R7 §4.2: G.1b training-seed block"),
    ("noise_train", 1001, 1030, "R7 §4.2: D21 noise floors"),
    ("noise_split", 2001, 2030, "R7 §4.2: D21 noise floors"),
    ("noise_joint", 3001, 3030, "R7 §4.2: D21 noise floors"),
    ("g4_pilot", 4001, 4003, "R7 §4.2: G.4 pilot instance seeds"),
    ("e1b_audit", 5001, 5006, "R7 §4.2: E1b pilot audits"),
    ("s2c3b_prompt", 6101, 6108, "R7 §4.2: S2-C3b prompt measurement"),
    ("track_s_instances", 30000, 39999, "R7 §4.2: Track S instance blocks"),
    ("track_s_audits", 100000, 799999, "R7 §4.2: Track S audit blocks"),
    ("e2e_smoke", 999, 999, "R7 §4.2: engineering smoke seed"),
    ("screen_measure", 3301, 3420, "R7 §4.2: supplementary screening measurement"),
]

# Candidate pilot block proposed by Compute for the coordinator to accept or
# replace. The natural extension of the e1b formula (k=18..25) is NOT used
# because paperC/seeds/registry_v1.json reserves the whole e1b formula range
# [100, 997] as `e1b_instances`.
CANDIDATE_PILOT = [
    ("pilot_instance", 6901, 6908, "closed", "8 fresh instance seeds, reused across the seven tasks = 56 roots"),
    ("pilot_audit", 24001, 24560, "closed", "56 roots x 10 audit seeds"),
    ("pilot_verify", 900000, 917919, "closed", "56 roots x 2 caps x 80 budget indices x 2 pairs = 17,920"),
]

SOURCES = [
    ("docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md", "signed D.3 revision 7; sections 4.1-4.2"),
    ("r1/c3/d3_analysis.py", "RESERVED_SEED_NAMESPACES and check_namespaces"),
    ("r1/c3/p3_split.py", "T0 instance-seed formula and split universe"),
    ("r1/c3/d3c_namespaces.py", "D.3c instance/audit/verify namespace law"),
    ("docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261212.md", "D.3c predeclaration; section 5"),
    ("docs/r1/authorizations/hpo_ref_20261210.md", "HPO-REF reuses D.3 instance and audit blocks"),
    ("paperC/seeds/registry_v1.json", "Paper C registry v1"),
    ("paperC/seeds/registry_e2_extension_v1.json", "Paper C E2 extension"),
    ("paperC/seeds/digits_e2_fork_manifest_20261205.json", "Paper C digits E2 fork manifest"),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_show(rev: str, path: str) -> str:
    return subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, check=True,
                          capture_output=True, text=True).stdout


def load_paper_c():
    blocks = []
    registry = json.loads(git_show(BASE_COMMIT, "paperC/seeds/registry_v1.json"))
    for x in registry["paper_b"]:
        if x.get("lo") is not None and x.get("hi") is not None:
            blocks.append(("pc_b_" + x["name"], int(x["lo"]), int(x["hi"]), "paper_c_registry_v1/paper_b/" + x["kind"]))
    for x in registry["paper_c"]:
        blocks.append(("pc_c_" + x["name"], int(x["lo"]), int(x["hi"]), "paper_c_registry_v1/paper_c/" + x["kind"]))
    ext = json.loads(git_show(BASE_COMMIT, "paperC/seeds/registry_e2_extension_v1.json"))
    for name, x in ext["paper_c_real_reservations"].items():
        blocks.append(("pc_ext_" + name, int(x["lo"]), int(x["hi"]), "paper_c_e2_extension/real_reservation"))
    return blocks


def norm(lo, hi, semantics):
    """Half-open normal form: Paper B blocks are closed, Paper C blocks are [lo, hi)."""
    return (lo, hi + 1) if semantics == "closed" else (lo, hi)


def overlap(a, b):
    """Non-empty intersection of two half-open intervals."""
    lo = max(a[0], b[0])
    hi = min(a[1], b[1])
    return (lo, hi - 1) if lo < hi else None


def main():
    sources = []
    for rel, role in SOURCES:
        p = ROOT / rel
        sources.append({"path": rel, "role": role, "sha256": sha256(p)})
    paper_c = load_paper_c()
    reserved = [(n, lo, hi, s, "closed") for n, lo, hi, s in PAPER_B_BLOCKS + RESERVED_EXTRA]
    reserved += [(n, lo, hi, s, "half_open") for n, lo, hi, s in paper_c]

    # The two committed Paper C registries describe some Paper B namespaces a
    # second time; deduplicate identical intervals before checking the proposal.
    distinct = {}
    for n, lo, hi, src, sem in reserved:
        distinct.setdefault(norm(lo, hi, sem), []).append(n)
    collisions = []
    contained = []
    keys = sorted(distinct)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            hit = overlap(a, b)
            if hit and hit[0] <= hit[1]:
                if (a[0] <= b[0] and b[1] <= a[1]) or (b[0] <= a[0] and a[1] <= b[1]):
                    contained.append({"a": distinct[a][0], "b": distinct[b][0], "lo": hit[0], "hi": hit[1]})
                else:
                    collisions.append({"a": distinct[a][0], "b": distinct[b][0], "lo": hit[0], "hi": hit[1]})

    pilot_hits = []
    for name, lo, hi, sem, note in CANDIDATE_PILOT:
        for rn, rlo, rhi, rsrc, rsem in reserved:
            hit = overlap(norm(lo, hi, sem), norm(rlo, rhi, rsem))
            if hit and hit[0] <= hit[1]:
                pilot_hits.append({"pilot": name, "reserved": rn, "lo": hit[0], "hi": hit[1]})

    d26 = {
        "derivation": "manager_seed(campaign_id, budget_index, repetition, revision_attempt) from the "
                      "external autoresearch harness; campaign_id is the instance id",
        "actual_streams_stored": False,
        "status": "INCOMPLETE: the harness function and the D.3/D.3b ledgers are not in this checkout; "
                  "the pilot derives its own streams from the new instance ids, which are disjoint by "
                  "campaign id. Enumerate the actual pilot values at launch and compare to Local's map.",
    }
    pending = [
        "budget pilot instance/audit/verify blocks (this proposal, needs coordinator assignment)",
        "D.3c production and smoke blocks (71001-71036, 72001-72360, 73001-78760, 79001-79002, 79201-79520)",
        "HPO-REF reuses the D.3 instance and audit blocks; no new numeric block",
        "Paper C later development reservations in registry_e2_extension_v1.json",
        "Paper C evidence registry (registry_v1 paper_c ranges up to 11,000,000)",
    ]
    coverage = [
        "COMPLETE: Paper B D.3 revision 7 sections 4.1-4.2 and d3_analysis.RESERVED_SEED_NAMESPACES.",
        "COMPLETE: Paper C registry_v1 (paper_b and paper_c ranges) and registry_e2_extension_v1.",
        "COMPLETE: D.3c production and smoke blocks from the D.3c namespace law and predeclaration.",
        "INCOMPLETE: actual D26 manager-seed values are not stored in the registry; derivation only.",
        "INCOMPLETE: the pilot numeric block is a proposal; the coordinator must accept or replace it "
        "before Local freezes the 56-root map.",
        "INCOMPLETE: Paper C 'subsequent reservations' beyond the two committed registries are not "
        "enumerated here; the current files are the pinned coverage.",
    ]

    meta = {
        "schema": "paper_b_budget_pilot_registry_metadata/v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "base_commit": BASE_COMMIT,
        "purpose": "Compute -13 part 1: registry metadata handoff for the unsigned budget-pilot declaration",
        "labels_or_values_read": False,
        "sources": sources,
        "reserved_blocks": [{"name": n, "lo": lo, "hi": hi, "semantics": "closed", "source": s}
                            for n, lo, hi, s in PAPER_B_BLOCKS + RESERVED_EXTRA],
        "paper_c_blocks": [{"name": n, "lo": lo, "hi": hi, "semantics": "half_open", "source": s}
                           for n, lo, hi, s in paper_c],
        "reserved_descriptors": len(reserved),
        "distinct_reserved_intervals": len(distinct),
        "internal_containment_pairs": contained,
        "internal_reserved_collisions": collisions,
        "internal_collision_note": "containment pairs are a broad declared range plus its sub-blocks in the "
                                   "committed registries (for example the Track S instance block); they are "
                                   "expected descriptors, not a new reservation. Any partial overlap would need "
                                   "coordinator attention; the candidate check is separate.",
        "candidate_pilot": [{"name": n, "lo": lo, "hi": hi, "semantics": sem, "note": note}
                            for n, lo, hi, sem, note in CANDIDATE_PILOT],
        "candidate_collisions": pilot_hits,
        "d26": d26,
        "pending_namespaces": pending,
        "coverage": coverage,
        "verdict": "PASS: candidate pilot blocks do not meet any pinned reserved namespace."
                   if not pilot_hits else "STOP: candidate pilot block collides.",
    }
    (OUT / "registry_metadata.json").write_text(json.dumps(meta, indent=2) + "\n")

    lines = ["paper_b_budget_pilot registry metadata receipt",
             f"base_commit {BASE_COMMIT}",
             f"generated_utc {meta['generated_utc']}",
             f"labels_or_values_read {meta['labels_or_values_read']}",
             ""]
    lines += [f"source {s['path']} sha256 {s['sha256']}" for s in sources]
    lines += ["", f"reserved_blocks {len(meta['reserved_blocks'])} paper_c_blocks {len(meta['paper_c_blocks'])}",
              f"internal_containment_pairs {len(contained)}",
              f"internal_reserved_collisions {len(collisions)} (deduplicated intervals {len(distinct)})",
              f"candidate_collisions {len(pilot_hits)}",
              f"verdict {meta['verdict']}"]
    lines += [f"candidate {c['name']} [{c['lo']},{c['hi']}] {c['semantics']}" for c in meta["candidate_pilot"]]
    lines += ["", "coverage:"] + [f"- {c}" for c in coverage]
    (OUT / "receipt.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
