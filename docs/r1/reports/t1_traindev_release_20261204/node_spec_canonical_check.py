#!/usr/bin/env python3
"""Read-only reproduction of the canonical vs raw node-spec digests (STOP evidence, r3).

The signed ``node_spec_sha256`` values are Track G's canonical digests:
``sha256(json.dumps(yaml.safe_load(blob), sort_keys=True, separators=(",", ":"),
ensure_ascii=False, default=str))``, the rule ``node_template._canonical_sha256``
assigns to ``TrackGNodeSpec.raw_sha256``.  ``g5_assemble.node_metric()`` instead
compares the raw Git blob SHA-256, so it refuses every roster node even though the
canonical digest is the recorded one.

Run on a host that carries the pinned harness checkouts (TASL-2):

    python3 node_spec_canonical_check.py > node_spec_canonical.tsv
"""
import hashlib
import json
import subprocess
from pathlib import Path

import yaml

ROOT = Path("/home/dowling/r1_tracks/t1_tasl/release-checkout-3b6abfb0")
MAIN = ROOT / "sweep2/t1_tasl/g5_tasl_spec.json"
ADD = ROOT / "sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json"
XSPEC = ROOT / "sweep2/t1_tasl/g1b_tasl_x_spec.json"


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def canonical(raw: bytes) -> str:
    payload = yaml.safe_load(raw)
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)
    return sha(text.encode("utf-8"))


def show(harness_dir: str, commit: str, path: str):
    r = subprocess.run(["git", "-C", harness_dir, "show", f"{commit}:{path}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


rows = []
main = json.loads(MAIN.read_text())
for n in main["nodes"]:
    fam = main["harness_families"][n["family"]]
    rows.append(("sweep2/t1_tasl/g5_tasl_spec.json", n, fam))

add = json.loads(ADD.read_text())
x = json.loads(XSPEC.read_text())
t = next(n for n in x["nodes"] if n["node"] == "mlgym_titanic")
rows.append(("sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json", t, add["harness"]))

print("\t".join(("spec", "node", "family_commit", "raw_sha256", "canonical_sha256",
                "recorded_node_spec_sha256", "raw_verdict", "canonical_verdict")))
for spec, n, fam in rows:
    raw = show(fam["harness_dir"], fam["g5_commit"], n["spec_path"])
    recorded = n["node_spec_sha256"]
    if raw is None:
        print(f"{spec}\t{n['node']}\t{fam['g5_commit']}\tMISSING\tMISSING\t{recorded}\tMISSING\tMISSING")
        continue
    r, c = sha(raw), canonical(raw)
    print(f"{spec}\t{n['node']}\t{fam['g5_commit']}\t{r}\t{c}\t{recorded}\t"
          f"{'MATCH' if r == recorded else 'DIFFERS'}\t{'MATCH' if c == recorded else 'DIFFERS'}")
