"""T1 paired noise scales from the released engineering copies (R1-T1-FEAT-DECISIONS, D6 A and D6-sigma B).

Run at the repository root of a checkout whose HEAD is on origin/main:
    AR_HARNESS_ROOT=<harness> PYTHONPATH=.:sweep2/t1_tasl:<harness>/src python -B <this file> > result.json
Every hash, seed and count guard of ``g5_noise.derive`` stays active; nothing else is read.
"""
import json
import sys
from pathlib import Path

import g5_noise
from r1.c3 import release

SPEC = Path("sweep2/t1_tasl/g5_tasl_spec.json")
ADDENDA = ("sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json",)
KEEP = ("sigma_node", "delta_n", "sigma_joint", "n_edits", "n_material_edits",
        "runs_copy", "runs_sha256", "assembly_sha256", "summary", "summary_sha256")

record = g5_noise.derive(json.loads(SPEC.read_bytes()), release.release_row("T1", "traindev"), addendum_paths=ADDENDA)
out = {"status": "engineering descriptive (no test, no verdict)", "rule": record["rule"],
       "decisions_row": record["decisions_row"], "train_dev_row": record["train_dev_row"],
       "nodes": {k: {**{f: v[f] for f in KEEP}, "d21_qualifies": v["d21"]["qualifies_D21"],
                     "scale_from": "material edits" if v["n_material_edits"] else "all edits"}
                 for k, v in record["nodes"].items()}}
json.dump(out, sys.stdout, indent=2, sort_keys=True)
print()
