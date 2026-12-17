#!/bin/bash
# compute/20261217-26 item 2: selector second run at main 7ca6d3a60 (tier 2, CPU only on TASL-7).
# New attempt directory; attempt-01 root and outputs untouched.
set -euo pipefail
ROOT=/home/dowling/r1_tracks/pbc-20261217-26-selector
OLD=/home/dowling/r1_tracks/pbc-20261216-19-selector
FITROOT=/home/dowling/r1_tracks/pbc-20261216-12-kev-fold-fit/runs
PY=/home/dowling/r1_tracks/venv/bin/python3
COMMIT=7ca6d3a609baa2fd426e26f867c6360ad803cc79
EXPECT_FOLD=244b37ed2231990960ba804a8e4e6d7b355d3d581d52bcbbcc1d002fc892ee86
EXPECT_INC=ab772e7baf61b4becc32784cc5afe5a4742deb66bb79704955603d41bbc42770
EXPECT_INCMAN=50c2376ca0bc7b4c81aa6365840aeae46d5b9204eb9b68a90e9ff7f6c2763195
mkdir -p "$ROOT/out" "$ROOT/tmp"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START commit=$COMMIT" > "$ROOT/out/status.log"
if [ -e "$ROOT/out/attempt-02.json" ]; then echo "STOP: attempt-02 output exists"; echo 2 > "$ROOT/out/rc"; exit 2; fi
# Fresh source clone at the exact approved main commit; old selector src untouched.
if [ ! -d "$ROOT/src/.git" ]; then
  git init -q "$ROOT/src"
  git -C "$ROOT/src" remote add origin https://github.com/dowlingwong/Agent_paper_B.git
  if ! git -C "$ROOT/src" fetch -q --depth 1 origin "$COMMIT"; then
    git -C "$ROOT/src" fetch -q origin refs/heads/main:refs/remotes/origin/main
    git -C "$ROOT/src" fetch -q origin "$COMMIT" || true
  fi
  git -C "$ROOT/src" checkout -q --detach "$COMMIT" 2>/dev/null || git -C "$ROOT/src" checkout -q --detach FETCH_HEAD
fi
HEAD_NOW=$(git -C "$ROOT/src" rev-parse HEAD)
if [ "$HEAD_NOW" != "$COMMIT" ]; then echo "STOP: src HEAD $HEAD_NOW != $COMMIT" > "$ROOT/out/status.log"; echo 2 > "$ROOT/out/rc"; exit 2; fi
if [ -n "$(git -C "$ROOT/src" status --porcelain --untracked-files=all)" ]; then echo "STOP: src not clean" > "$ROOT/out/status.log"; echo 2 > "$ROOT/out/rc"; exit 2; fi
# Same staged inputs and sidecar; copied to a new snapshot and verified by digest.
if [ ! -d "$ROOT/inputs" ]; then cp -a "$OLD/inputs" "$ROOT/inputs"; fi
FOLD_ROOT="$ROOT/inputs/kev_fold_inputs_v1/attempt-04"
INC="$ROOT/inputs/kev_fold_increments_v1/attempt-01"
sha256sum "$FOLD_ROOT/fold_inputs_manifest.json" "$INC/increments.jsonl" "$INC/increments_manifest.json" > "$ROOT/out/input-digests.txt"
echo "$EXPECT_FOLD  $FOLD_ROOT/fold_inputs_manifest.json" | sha256sum -c -
echo "$EXPECT_INC  $INC/increments.jsonl" | sha256sum -c -
echo "$EXPECT_INCMAN  $INC/increments_manifest.json" | sha256sum -c -
# Verify exactly the 27 fit dirs and build the fit arguments.
mapfile -t FITS < <(find "$FITROOT" -mindepth 1 -maxdepth 1 -type d -name 'pbc-20261216-12-kev-fit-f*' | sort)
if [ "${#FITS[@]}" -ne 27 ]; then echo "STOP: expected 27 fit dirs, found ${#FITS[@]}"; echo 2 > "$ROOT/out/rc"; exit 2; fi
FIT_ARGS=()
for d in "${FITS[@]}"; do
  [ -f "$d/fit_report.json" ] && [ -f "$d/heldout_predictions.jsonl" ] || { echo "STOP: incomplete fit dir $d"; echo 2 > "$ROOT/out/rc"; exit 2; }
  FIT_ARGS+=(--fit-dir "$d")
done
export PYTHONPATH="$ROOT/src"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR="$ROOT/tmp"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) RUN start fits=${#FITS[@]} src=$HEAD_NOW" >> "$ROOT/out/status.log"
set +e
"$PY" -B -m r1.c3.kev_fold_selector \
  --fold-inputs "$FOLD_ROOT" \
  "${FIT_ARGS[@]}" \
  --expected-fold-inputs-sha256 "$EXPECT_FOLD" \
  --increments-dir "$INC" \
  --expected-increments-sha256 "$EXPECT_INC" \
  --expected-increments-manifest-sha256 "$EXPECT_INCMAN" \
  --out "$ROOT/out/attempt-02.json" > "$ROOT/out/attempt-02.log" 2>&1
RC=$?
set -e
echo "$RC" > "$ROOT/out/rc"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) END rc=$RC" >> "$ROOT/out/status.log"
exit "$RC"
