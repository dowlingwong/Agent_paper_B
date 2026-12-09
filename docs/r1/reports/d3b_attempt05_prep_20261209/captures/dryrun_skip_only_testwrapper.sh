#!/usr/bin/env bash
# Test-only variant of dryrun_skip_only.sh for the attempt-05 preparation.
# Attempt-04 is still waiting for its card and holds the CPU lease 64-79, so
# this variant uses a *test copy* of the wrapper whose CPU flock is non-fatal
# (the only changed line) and verifies the prior-root/expected-seal resume path.
# It is not the production wrapper and is never used for a live chunk.
set -uo pipefail
LABEL=${1:?label}
PRIOR03=${2:?attempt-03 root}
PRIOR04=${3:?attempt-04 root}
START=${4:-09}
HELD=${5:-8.719179}
SCR=/data1/zli538/paperb_d3b_attempt05_prep_20261209
case "$LABEL" in
  dryrun-*) ;;
  *) echo "refuse: label must start with dryrun-" >&2; exit 2 ;;
esac
OUT=$SCR/$LABEL
rm -rf "$OUT"
mkdir -p "$SCR/captures/$LABEL"
D3B_PRIOR_ROOTS="$PRIOR03:$PRIOR04" D3B_PRIOR_HELD="$HELD" \
  bash "$SCR/scripts/start_supervisor.sh" --prepare-only any any "$OUT" a05 "$START" \
  > "$SCR/captures/$LABEL/launch.out" 2>&1
LRC=$?
cp "$OUT/launch-env-names.txt" "$SCR/captures/$LABEL/launch-env-names.txt" 2>/dev/null || true
cp "$OUT/logs/launcher-card-wait.log" "$SCR/captures/$LABEL/launcher-card-wait.log" 2>/dev/null || true
cp "$OUT/supervisor_env.sh" "$OUT/supervisor_env_skip.sh" 2>/dev/null || true
if [ -f "$OUT/supervisor_env_skip.sh" ]; then
  sed -i 's#^exec env -i #exec env -i D3B_SKIP_ONLY=1 #' "$OUT/supervisor_env_skip.sh"
  sed -i 's#/scripts/run_d3b_prod_20261208a.sh#/scripts/run_d3b_prod_20261208a.dryrun.sh#' "$OUT/supervisor_env_skip.sh"
  bash "$OUT/supervisor_env_skip.sh" > "$SCR/captures/$LABEL/skip.out" 2>&1
  SRC=$?
else
  SRC=99
fi
echo "$LABEL launch_rc=$LRC skip_rc=$SRC" | tee "$SCR/captures/$LABEL/result.txt"
cp "$OUT/driver.log" "$SCR/captures/$LABEL/driver.log" 2>/dev/null || true
cp "$OUT/chunk_roots.json" "$SCR/captures/$LABEL/chunk_roots.json" 2>/dev/null || true
cp "$OUT/STOP.json" "$SCR/captures/$LABEL/STOP.json" 2>/dev/null || true
ls -1 "$OUT/logs" > "$SCR/captures/$LABEL/logs.list" 2>/dev/null || true
exit 0
