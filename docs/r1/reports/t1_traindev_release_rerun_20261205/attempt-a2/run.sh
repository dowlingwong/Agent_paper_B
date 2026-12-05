#!/bin/bash
# T1 train/dev release rerun — compute/20261205-04.
# Fresh clean checkout of origin/main ab10e2dc; corrected executable base a481d13c;
# C15 candidate manifest ba44d787; metadata preflight before any seal open.
set -uo pipefail
DRIVER=/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261205-ab10e2dc-a2
WORK="$DRIVER/work"
T1_RELEASE_WORK="$WORK"
export T1_RELEASE_WORK
PAPER=/home/dowling/r1_tracks/t1_tasl/release-checkout-ab10e2dc
PY=/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python
BASE=ab10e2dc9d0e8866b3835f0b86b265f627d4f23b
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
umask 077
trap 'rc=$?; printf "DRIVER_EXIT=%s\n" "$rc" >> "$DRIVER/status.txt"; printf "DRIVER_EXIT=%s\n" "$rc"' EXIT
{
  set -euo pipefail
  printf 'START %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf 'DRIVER %s\nPAPER %s\nPY %s\nWORK %s\nBASE %s\n' "$DRIVER" "$PAPER" "$PY" "$WORK" "$BASE"
  hostname
  id -un
  nproc
  cd "${PAPER:?set PAPER to the fresh checkout}"
  git rev-parse HEAD
  git status --porcelain --untracked-files=no
  "$PY" -V
  sha256sum sweep2/g1b/env/torch312.freeze.txt
  sha256sum docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md

  echo '=== BLOCK 1: post-publication metadata preflight ==='
  git fetch origin
  test "$(git rev-parse HEAD)" = "$BASE"
  test "$(git rev-parse origin/main)" = "$BASE"
  test -z "$(git status --porcelain --untracked-files=no)"
  coverage=docs/r1/reports/g5_p11_c15_recoverage_20261205/candidate-code.sha256
  printf '%s  %s\n' ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344 "$coverage" |
    sha256sum -c -
  sha256sum -c "$coverage"
  git diff --exit-code a481d13c239b778ece63e638fc24a8195c9aaca2 HEAD -- \
    sweep2/t1_tasl sweep2/g1b sweep2/g4 sweep2/s2_c2_lib.py \
    ':(exclude)sweep2/t1_tasl/g5_tasl_spec.json' \
    ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_etth1_20261128.json' \
    ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_forestcover_20261128.json' \
    ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_metamaze_20261128.json' \
    ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json'
  "$PY" -B - <<'PY'
import hashlib
import json
from pathlib import Path
import sys

from r1.c3 import p3_split, release
from r1.c3.analysis_guard import require_d8_confirmation

require_d8_confirmation()
reader_rows = [
    decision for key, decision in release.author_rows(Path("docs/r1/PLAN.md").read_text(encoding="utf-8"))
    if key == "R1-G5-T1-TRAINDEV-SEALED-READER"
]
reader_sha256 = "bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e"
if len(reader_rows) != 1 or hashlib.sha256(reader_rows[0].encode("utf-8")).hexdigest() != reader_sha256:
    raise SystemExit("STOP: exact sealed-reader authority required")
row = release.release_row("T1", "traindev", writing=True)
if row["split_sha256"] != p3_split.P3_SPLIT_V2_SHA256 or release.test_released("T1"):
    raise SystemExit("STOP: the train/dev operation requires P3 v2 before the T1 test release")
if "g5_tail_amendment_sha256" not in row:
    raise SystemExit("STOP: the T1 release row requires the signed tail-law amendment")
sys.path.insert(0, "sweep2/t1_tasl")
import g5_assemble
import g5_tasl as g5

main_nodes = set(p3_split.T1_NODES_V1) - {g5.AR}
expected_nodes = main_nodes | {"mlgym_titanic"}
if set(row["g1b_summaries"]) != expected_nodes:
    raise SystemExit("STOP: the train/dev row differs from the closed eight-node roster")
spec_path = g5_assemble.S.REPO_ROOT / g5_assemble.SPEC_REL
spec = g5.load_spec(spec_path)
g5.check_seven_copy(spec, g5.G._read_main)
print(json.dumps(row, sort_keys=True))
PY
  spec=sweep2/t1_tasl/g5_tasl_spec.json
  sha256sum "$spec" sweep2/t1_tasl/g5_tasl_addendum_*.json \
    docs/r1/authorizations/c3_t1_labels_20261128*.md

  echo '=== BLOCK 1.5: node-spec metadata preflight (canonical; no seal open) ==='
  "$PY" -B - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "sweep2/t1_tasl")
import g5_assemble as A
import g5_tasl as S
from r1.c3 import release

spec = S.load_spec(S.REPO_ROOT / A.SPEC_REL)
row = release.release_row("T1", "traindev")
main = {n["node"] for n in spec["nodes"]}
metrics = A.node_spec_preflight(spec, sorted(set(row["g1b_summaries"]) & main))
add = S.load_spec(Path("sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json"))
metrics.update(A.node_spec_preflight(add, ["mlgym_titanic"]))
assert set(metrics) == set(row["g1b_summaries"]), "roster mismatch"
for node in sorted(metrics):
    print("node-spec preflight PASS", node, metrics[node]["metric_direction"], metrics[node]["suite"])
PY

  echo '=== BLOCK 2: train/dev-only assembly and release ==='
  mkdir -m 700 "$T1_RELEASE_WORK"
  "$PY" -B sweep2/t1_tasl/g5_tasl.py assemble "$spec" --stage traindev \
    --note docs/r1/authorizations/c3_t1_labels_20261128.md \
    --addendum-spec sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json \
    --table "$T1_RELEASE_WORK/table" --evidence "$T1_RELEASE_WORK/evidence" \
    >"$T1_RELEASE_WORK/assembly.log" 2>&1
  "$PY" -B -m r1.c3.release --stage traindev --source g5 \
    --table "$T1_RELEASE_WORK/table" --audit "$T1_RELEASE_WORK/evidence" \
    --out "$T1_RELEASE_WORK/release" \
    >"$T1_RELEASE_WORK/release.log" 2>&1
  sha256sum "$T1_RELEASE_WORK/release/g5/traindev/RECEIPT.json"

  echo '=== POST: sanitized metadata digests ==='
  find "$T1_RELEASE_WORK" -maxdepth 5 -type f -printf '%P\t%s\n' | sort > "$DRIVER/file-list.tsv"
  sha256sum "$T1_RELEASE_WORK/table/build.json" \
    "$T1_RELEASE_WORK/evidence/evidence_completion.json" \
    "$T1_RELEASE_WORK/release/g5/traindev/RECEIPT.json" \
    "$T1_RELEASE_WORK/release/g5/traindev/label_block.traindev.jsonl"
  "$PY" -B - "$T1_RELEASE_WORK/release/g5/traindev/RECEIPT.json" "$DRIVER/summary.json" <<'PY'
import json
import sys

receipt = json.load(open(sys.argv[1], encoding="utf-8"))
counts = receipt.get("counts") or {}
integrity = receipt.get("integrity") or {}
completion = integrity.get("completion") or {}
out = {
    "schema": receipt.get("schema"),
    "source": receipt.get("source"),
    "tier": receipt.get("tier"),
    "stage": receipt.get("stage"),
    "row_id": receipt.get("row_id"),
    "decision_sha256": receipt.get("decision_sha256"),
    "head": receipt.get("head"),
    "published": receipt.get("published"),
    "release_commit": receipt.get("release_commit"),
    "split_sha256": receipt.get("split_sha256"),
    "prereg_sha256": receipt.get("prereg_sha256"),
    "g5_tail_amendment_sha256": receipt.get("g5_tail_amendment_sha256"),
    "gate_sha256": receipt.get("gate_sha256"),
    "builder_sha256": receipt.get("builder_sha256"),
    "release_checks_sha256": receipt.get("release_checks_sha256"),
    "inputs": {"proposals_sha256": (receipt.get("inputs") or {}).get("proposals_sha256"),
               "label_block_sha256": (receipt.get("inputs") or {}).get("label_block_sha256")},
    "outputs": receipt.get("outputs"),
    "counts": {"label_rows": counts.get("label_rows"),
               "released_label_rows": counts.get("released_label_rows"),
               "evaluation_rows": counts.get("evaluation_rows")},
    "integrity": {"check": integrity.get("check"), "pass": integrity.get("pass"),
                  "stage": integrity.get("stage"),
                  "completion_sha256": integrity.get("completion_sha256"),
                  "build_sha256": completion.get("build_sha256")},
    "utc": receipt.get("utc"),
}
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), indent=1, sort_keys=True)
print(json.dumps(out, sort_keys=True))
PY
  printf 'DONE %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
} 2>&1 | tee -a "$DRIVER/driver.log"
