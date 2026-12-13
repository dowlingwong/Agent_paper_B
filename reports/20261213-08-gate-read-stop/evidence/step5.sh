#!/usr/bin/env bash
# compute/20261213-08 step 1: stage the three declared gate inputs and publish step 5.
set -euo pipefail
ROOT=/work/dwong/c3_gate_read_20261212
CO="$ROOT/checkout-40f1ad9f"
PY=/work/dwong/arms_t0_20261123/venv/bin/python
MAIN=40f1ad9fd09cafe1d0770b0b5506615672780b75
BR=gate-20261213-step5
REL=results/r1/evidence/d8_gate_step5

cd "$CO"
test -z "$(git status --porcelain)" || { echo "STOP: checkout dirty"; exit 1; }
test "$(git rev-parse HEAD)" = "$MAIN" || { echo "STOP: HEAD"; exit 1; }
test "$(git rev-parse refs/remotes/origin/main)" = "$MAIN" || { echo "STOP: origin/main"; exit 1; }
test ! -e "$REL" || { echo "STOP: step5 exists"; exit 1; }
test ! -e results/r1/evidence/d8_gate_step6 || { echo "STOP: step6 exists"; exit 1; }

echo "== step5 staging $(date -u +%FT%TZ) HEAD=$MAIN =="
"$PY" - <<'PY'
from pathlib import Path
from r1.c3 import arms_freeze, d3_constants, d3_gate_output, release

repo = Path.cwd()
artefacts = Path("/ceph/dwong/paperb_arms_frozen_20261208/artefacts")
record = arms_freeze.parse_record((repo / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md").read_text())
prediction_files = {
    name: str(artefacts / record["arms"][name]["predictions"]["path"]) for name in ("A3", "A5")
}
release_roots = {
    "sweep1": "/work/dwong/s2_release_20261123/release_sweep1_traindev",
    "sweep2": "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2",
    "g5": "/ceph/dwong/paperb_t1_release_20261206/release",
}
receipt_pins = {
    "sweep1": {"path": release_roots["sweep1"] + "/sweep1/test/RECEIPT.json",
               "sha256": "5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248"},
    "sweep2": {"path": release_roots["sweep2"] + "/sweep2/test/RECEIPT.json",
               "sha256": "ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be"},
    "g5": {"path": release_roots["g5"] + "/g5/test/RECEIPT.json",
           "sha256": "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465"},
}

d3_gate_output._verify_receipts(receipt_pins, release_roots)
d3_gate_output._prediction_files(prediction_files)
sources = [
    release.builder_source(
        release_roots["sweep1"], "sweep1",
        "/work/dwong/htcondor_prep_20261114/w2_3_rebuild_20261115/tables/c3_features_v3_20261115T232007Z"),
    release.builder_source(
        release_roots["sweep2"], "sweep2", "/work/dwong/s2_audit_20261122/table"),
    release.builder_source(
        release_roots["g5"], "g5", "/ceph/dwong/paperb_t1_release_20261206/table"),
]
d3_gate_output.stage_inputs(
    sources, d3_constants.load_noise(repo), receipt_pins=receipt_pins,
    prediction_files=prediction_files, release_roots=release_roots)
print("STEP5_STAGED")
PY

"$PY" - <<'PY'
import hashlib, json, os
from pathlib import Path
root = Path("/work/dwong/c3_gate_read_20261212")
d = Path("results/r1/evidence/d8_gate_step5")
b = json.loads((d / "build.json").read_text())
inv = {}
for p in sorted(d.rglob("*")):
    if p.is_file():
        raw = p.read_bytes()
        inv[p.relative_to(d).as_posix()] = {"size": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
for run in ("primary", "dup_secondary", "wdbc_sensitivity"):
    got = inv[f"{run}.json"]["sha256"]
    assert got == b["inputs"][run], (run, got, b["inputs"][run])
    print(f"input_sha256 {run} {got}")
build_sha = inv["build.json"]["sha256"]
print("build_sha256", build_sha)
print("files", " ".join(sorted(inv)))
p = root / "ATTEMPT.json"
rec = json.loads(p.read_text())
rec["stage5"] = {"status": "staged", "build_sha256": build_sha, "inventory": inv}
p.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")
print("attempt_sha256", hashlib.sha256(p.read_bytes()).hexdigest())
PY

git add -- "$REL"
git diff --cached --check
git -c user.name="Paper B Compute" -c user.email=compute@paperb.local \
  commit -m "gate: publish results/r1/evidence/d8_gate_step5" >/dev/null
GIT_SSH_COMMAND="ssh -o BatchMode=yes" git push origin HEAD:refs/heads/"$BR"
git fetch origin
TIP=$(git rev-parse HEAD)
if [ "$TIP" = "$(git rev-parse refs/remotes/origin/main)" ]; then echo "MAIN_IS_HEAD=1"; else echo "MAIN_IS_HEAD=0"; fi
echo "STEP5_PUSHED $TIP"
