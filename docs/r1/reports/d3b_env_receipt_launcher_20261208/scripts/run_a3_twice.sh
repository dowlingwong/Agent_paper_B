#!/usr/bin/env bash
# compute/20261208-01 (8 Dec 2026), card section
# "D.3b environment receipt: launcher schema (8 Dec 13:05)".
#
# Runs the reviewed m6 label-free A3 train/dev reproduction TWICE in the
# installed D.3b campaign overlay (CPU only), requires identical outputs, then
# builds and validates the launcher-compatible r1_d3b_campaign_environment/v1
# successor receipt.  Reads released train/dev rows only; no labels, test
# proposal, evaluation value, sealed payload or GPU is used.
set -uo pipefail

R=/data1/zli538/paperb_d3b_env_receipt_20261208
RUN=$R/run-20261208a
CODE=$R/code-483a6f42
W=/data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b
OV=/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208
SHIM=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada
PY=/data1/zli538/paperb_d3a_20261129/venv/bin/python
HARNESS=/data1/zli538/paperb_p4_20261127/harness
ASSETS=/data1/zli538/paperb_p4_phase2_20261206/assets
A3DIR=$W/a3_repro/arms_t1_20261206/a3/A3
SCRIPT=$CODE/docs/r1/reports/d3b_env_lock_20261208/a3_reproduce_traindev.py
SCRIPT_SHA=8811c08f37e1f6a87bbc385687bcc17c3e4ec18e51a0ffe77d8c16988d7e2b9a
A3REC=$RUN/inputs/a3_reproduction_traindev.json
A3REC_SHA=7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc
BOOSTER_SHA=0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3
CALIB_SHA=dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8
PRED_SHA=ba72b524af72835f7c1014b35c8ab0101959717ae59d24c2a1857b000258e14b
INTERP_SHA=89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a
OVTREE_SHA=daece9a84e2eda0d96596e69bb9005c6824ba446861a8f9b45d7a94c69eb1528

mkdir -p "$RUN"
exec > >(tee -a "$RUN/driver.log") 2>&1
status() { printf '%s\n' "$*" > "$RUN/status"; }
fail=0
ck() { local got=$1 want=$2 what=$3; if [[ "$got" != "$want" ]]; then echo "FAIL $what got=$got want=$want"; fail=1; fi; }

status "RUNNING $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "D3B_RECEIPT_START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) user=$(id -un) run=$RUN"

# --- pin and input checks -------------------------------------------------
ck "$(sha256sum "$PY" | cut -d' ' -f1)" "$INTERP_SHA" interpreter
ck "$(sha256sum "$SCRIPT" | cut -d' ' -f1)" "$SCRIPT_SHA" a3_script
ck "$(sha256sum "$A3REC" | cut -d' ' -f1)" "$A3REC_SHA" a3_m6_receipt
ck "$(sha256sum "$A3DIR/model.txt" | cut -d' ' -f1)" "$BOOSTER_SHA" a3_booster
ck "$(sha256sum "$A3DIR/calibration.json" | cut -d' ' -f1)" "$CALIB_SHA" a3_calibration
ck "$(sha256sum "$A3DIR/predictions.json" | cut -d' ' -f1)" "$PRED_SHA" a3_predictions
ovtree=$(cd "$OV" && find . -type f ! -path '*/__pycache__/*' -print0 | sort -z | xargs -0 sha256sum | sha256sum | cut -d' ' -f1)
ck "$ovtree" "$OVTREE_SHA" overlay_tree
if [[ $fail -ne 0 ]]; then status "EXIT=3 PREFLIGHT $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "D3B_RECEIPT_EXIT=3"; exit 3; fi

if [[ -f "$W/A3_ENGINEERING_RECORD.md" ]]; then
  sha256sum "$W/A3_ENGINEERING_RECORD.md" > "$RUN/engineering-record-before.sha256"
fi

export PYTHONPATH="$SHIM:$OV"
export AR_HARNESS_ROOT="$HARNESS"
export HF_HOME="$ASSETS/hf"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
cd "$RUN"

for i in 1 2; do
  "$PY" -B "$SCRIPT" > "$RUN/a3-traindev-run-$i.json" 2> "$RUN/a3-traindev-run-$i.err"
  rc=$?
  echo "RUN${i}_RC=$rc"
  ck "$rc" "0" "run${i}_rc"
done
sha256sum "$RUN"/a3-traindev-run-*.json | tee "$RUN/a3-traindev-run.sha256"
h1=$(sha256sum "$RUN/a3-traindev-run-1.json" | cut -d' ' -f1)
h2=$(sha256sum "$RUN/a3-traindev-run-2.json" | cut -d' ' -f1)
echo "RUN1_SHA=$h1"
echo "RUN2_SHA=$h2"
ck "$h1" "$h2" deterministic_outputs

# Supporting pair under default thread counts (the campaign default): same
# script, same installed overlay, no OMP/OPENBLAS/MKL/NUMEXPR pinning.  It must
# equal the pinned pair; this rules out thread pinning as the reason the pair
# matched.
for i in 1 2; do
  ( unset OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS NUMEXPR_NUM_THREADS
    "$PY" -B "$SCRIPT" > "$RUN/a3-traindev-defaultthreads-run-$i.json" \
      2> "$RUN/a3-traindev-defaultthreads-run-$i.err" )
  rc=$?
  echo "DEFAULT_RUN${i}_RC=$rc"
  ck "$rc" "0" "default_run${i}_rc"
done
d1=$(sha256sum "$RUN/a3-traindev-defaultthreads-run-1.json" | cut -d' ' -f1)
d2=$(sha256sum "$RUN/a3-traindev-defaultthreads-run-2.json" | cut -d' ' -f1)
echo "DEFAULT_RUN1_SHA=$d1"
echo "DEFAULT_RUN2_SHA=$d2"
ck "$d1" "$d2" default_threads_identical
ck "$d1" "$h1" default_threads_equal_to_pinned

if [[ -f "$W/A3_ENGINEERING_RECORD.md" ]]; then
  sha256sum "$W/A3_ENGINEERING_RECORD.md" > "$RUN/engineering-record-after.sha256"
  ck "$(cut -d' ' -f1 "$RUN/engineering-record-before.sha256")" \
     "$(cut -d' ' -f1 "$RUN/engineering-record-after.sha256")" engineering_record_unchanged
fi

"$PY" -B "$R/scripts/build_receipt.py" "$RUN" > "$RUN/build-receipt.out" 2> "$RUN/build-receipt.err"
rc=$?
ck "$rc" "0" build_receipt
if [[ $fail -ne 0 ]]; then status "EXIT=2 $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "D3B_RECEIPT_EXIT=2"; exit 2; fi
status "EXIT=0 DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "D3B_RECEIPT_EXIT=0"
