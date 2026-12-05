#!/bin/bash
set -euo pipefail
DRIVER=/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261204-3b6abfb0
WORK="$DRIVER/work"
PAPER=/home/dowling/r1_tracks/t1_tasl/release-checkout-3b6abfb0
PY=/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
umask 077
trap 'rc=$?; printf "DRIVER_EXIT=%s\n" "$rc" >> "$DRIVER/status.txt"; printf "DRIVER_EXIT=%s\n" "$rc"' EXIT
{
  set -euo pipefail
  T1_RELEASE_WORK="$WORK"
  export T1_RELEASE_WORK
  printf 'START %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf 'DRIVER %s\nPAPER %s\nPY %s\nWORK %s\n' "$DRIVER" "$PAPER" "$PY" "$WORK"
  cd "${PAPER:?set PAPER to the published checkout}"
  "$PY" -V
  sha256sum sweep2/g1b/env/torch312.freeze.txt

  echo '=== BLOCK 1: post-publication metadata preflight ==='
  : "${PY:?set PY to the attested interpreter}"
  : "${T1_RELEASE_WORK:?set T1_RELEASE_WORK to the fresh private output path}"
  export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
  export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
  umask 077
  git fetch origin
  test "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)"
  test -z "$(git status --porcelain --untracked-files=no)"
  coverage=docs/r1/reports/g5_p11_c15_rehearsal_20261204/candidate-code.sha256
  printf '%s  %s\n' 8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6 "$coverage" |
    sha256sum -c -
  sha256sum -c "$coverage"
  git diff --exit-code a70c8872ead621696b8f8f14134319009f0fa3e6 HEAD -- \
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
  find "$T1_RELEASE_WORK" -maxdepth 5 -type f -printf '%P\t%s\n' | sort
  for f in \
    "$T1_RELEASE_WORK/table/build.json" \
    "$T1_RELEASE_WORK/evidence/evidence_completion.json" \
    "$T1_RELEASE_WORK/release/g5/traindev/RECEIPT.json" \
    "$T1_RELEASE_WORK/release/g5/traindev/label_block.traindev.jsonl"; do
    if [ -f "$f" ]; then sha256sum "$f"; fi
  done
  printf 'DONE %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
} 2>&1 | tee -a "$DRIVER/driver.log"
