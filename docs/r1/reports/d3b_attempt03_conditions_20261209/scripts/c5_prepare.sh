#!/usr/bin/env bash
# C5: install the reviewed host copies and exercise start_supervisor.sh in
# --prepare-only mode on an empty Ada card.  No supervisor, no tmux, no campaign.
set -uo pipefail
RECORD=${1:?usage: c5_prepare.sh RECORD_DIR FRESH_OUTPUT_DIR}
OUT=${2:?usage: c5_prepare.sh RECORD_DIR FRESH_OUTPUT_DIR}
if [ -e "$OUT" ]; then echo "STOP: refusing an existing output dir $OUT" >&2; exit 77; fi
mkdir -p "$OUT"
R=/data1/zli538/paperb_d3b_prod_20261208
PREP=/data1/zli538/paperb_d3b_attempt03_prep_20261209/scripts
UUID=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
INDEX=5

install -m 755 "$RECORD/scripts/run_d3b_prod_20261208a.sh" "$R/run_d3b_prod_20261208a.sh"
install -m 755 "$RECORD/scripts/run_d3b_prod_20261208a.sh" "$PREP/run_d3b_prod_20261208a.sh"
install -m 755 "$RECORD/scripts/start_supervisor.sh" "$PREP/start_supervisor.sh"
{
  sha256sum "$R/run_d3b_prod_20261208a.sh" "$PREP/run_d3b_prod_20261208a.sh" "$PREP/start_supervisor.sh"
  stat -c '%a %n' "$R/run_d3b_prod_20261208a.sh" "$PREP/run_d3b_prod_20261208a.sh" "$PREP/start_supervisor.sh"
} > "$OUT/host-copies.txt"
cat "$OUT/host-copies.txt"

D3B_SESSION=d3b-prod-20261208-a-a03 bash "$PREP/start_supervisor.sh" --prepare-only \
  "$INDEX" "$UUID" "$OUT/root" a03 01 > "$OUT/prepare.log" 2>&1
RC=$?
cat "$OUT/prepare.log"
cp -p "$OUT/root/supervisor_env.sh" "$OUT/" 2>/dev/null || true
cp -p "$OUT/root/launch-env-names.txt" "$OUT/" 2>/dev/null || true
[ "$RC" = "0" ] || { echo "C5_FAIL prepare-only rc=$RC" >&2; exit 1; }
WRAPPER_SHA=$(sha256sum "$R/run_d3b_prod_20261208a.sh" | cut -d' ' -f1)
RECORD_SHA=$(sha256sum "$RECORD/scripts/run_d3b_prod_20261208a.sh" | cut -d' ' -f1)
[ "$WRAPPER_SHA" = "$RECORD_SHA" ] || { echo "C5_FAIL wrapper hash differs from the record" >&2; exit 1; }
grep -qx "wrapper_sha256=$WRAPPER_SHA" "$OUT/launch-env-names.txt" \
  || { echo "C5_FAIL launch-env-names wrapper hash" >&2; exit 1; }
grep -qx 'start_tag=01' "$OUT/launch-env-names.txt" || { echo "C5_FAIL start_tag" >&2; exit 1; }
grep -qx "gpu_uuid=$UUID" "$OUT/launch-env-names.txt" || { echo "C5_FAIL uuid" >&2; exit 1; }
printf 'C5_PASS wrapper=%s start_supervisor=%s\n' "$WRAPPER_SHA" "$(sha256sum "$PREP/start_supervisor.sh" | cut -d' ' -f1)" | tee "$OUT/result.txt"
