#!/usr/bin/env python3
"""Read-only reproduction of the G.5 assembly node_metric() binding check (STOP evidence)."""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path("/home/dowling/r1_tracks/t1_tasl/release-checkout-3b6abfb0")
MAIN = ROOT / "sweep2/t1_tasl/g5_tasl_spec.json"
ADD = ROOT / "sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json"
XSPEC = ROOT / "sweep2/t1_tasl/g1b_tasl_x_spec.json"


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def show(harness_dir: str, commit: str, path: str) -> str:
    r = subprocess.run(["git", "-C", harness_dir, "show", f"{commit}:{path}"], capture_output=True)
    return sha(r.stdout) if r.returncode == 0 else "MISSING"


rows = []
main = json.loads(MAIN.read_text())
for n in main["nodes"]:
    fam = main["harness_families"][n["family"]]
    actual = show(fam["harness_dir"], fam["g5_commit"], n["spec_path"])
    rows.append(("sweep2/t1_tasl/g5_tasl_spec.json", n["node"], fam["g5_commit"], actual, n["node_spec_sha256"]))

add = json.loads(ADD.read_text())
x = json.loads(XSPEC.read_text())
t = next(n for n in x["nodes"] if n["node"] == "mlgym_titanic")
actual = show(add["harness"]["harness_dir"], add["harness"]["g5_commit"], t["spec_path"])
rows.append(("sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json", "mlgym_titanic",
             add["harness"]["g5_commit"], actual, t["node_spec_sha256"]))

print("spec\tnode\tfamily_commit\tactual_sha256\texpected_sha256\tverdict")
for spec, node, commit, actual, expected in rows:
    verdict = "PASS" if actual == expected else "MISMATCH"
    print(f"{spec}\t{node}\t{commit}\t{actual}\t{expected}\t{verdict}")
