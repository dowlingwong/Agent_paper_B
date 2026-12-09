#!/usr/bin/env bash
# Engineering dry run for the attempt-04 resume guards.
# Processes and verifies ONLY the earlier chunks (D3B_SKIP_ONLY=1), then exits
# before the first live chunk.  No campaign, no GPU card lease, no label read.
set -uo pipefail
LABEL=$1; PRIOR=$2; START=$3; HELD=$4; OUT=$5; EXPECTED=${6:-}
SCR=/data1/zli538/paperb_d3b_attempt04_prep_20261209
case "$OUT" in
  "$SCR"/dryrun-*) ;;
  *) echo "refuse: scratch root must be under $SCR/dryrun-*" >&2; exit 2 ;;
esac
rm -rf "$OUT" "$OUT.launch.out" "$OUT.skip.out"
mkdir -p "$SCR/captures/$LABEL"
D3B_PRIOR_ROOT="$PRIOR" D3B_PRIOR_HELD="$HELD" \
  bash "$SCR/scripts/start_supervisor.sh" --prepare-only any any "$OUT" a04 "$START" \
  > "$SCR/captures/$LABEL/launch.out" 2>&1
LRC=$?
cp "$OUT/launch-env-names.txt" "$SCR/captures/$LABEL/launch-env-names.txt" 2>/dev/null || true
cp "$OUT/logs/launcher-card-wait.log" "$SCR/captures/$LABEL/launcher-card-wait.log" 2>/dev/null || true
cp "$OUT/supervisor_env.sh" "$OUT/supervisor_env_skip.sh" 2>/dev/null || true
if [ -f "$OUT/supervisor_env_skip.sh" ]; then
  sed -i 's#^exec env -i #exec env -i D3B_SKIP_ONLY=1 #' "$OUT/supervisor_env_skip.sh"
  if [ -n "$EXPECTED" ]; then
    sed -i "s#^exec env -i #exec env -i D3B_EXPECTED_SEALS=$EXPECTED #" "$OUT/supervisor_env_skip.sh"
  fi
  bash "$OUT/supervisor_env_skip.sh" > "$SCR/captures/$LABEL/skip.out" 2>&1
  SRC=$?
else
  SRC=99
fi
echo "$LABEL launch_rc=$LRC skip_rc=$SRC"
cp "$OUT/driver.log" "$SCR/captures/$LABEL/driver.log" 2>/dev/null || true
cp "$OUT/chunk_roots.json" "$SCR/captures/$LABEL/chunk_roots.json" 2>/dev/null || true
cp "$OUT/STOP.json" "$SCR/captures/$LABEL/STOP.json" 2>/dev/null || true
ls -1 "$OUT/logs" > "$SCR/captures/$LABEL/logs.list" 2>/dev/null || true
exit 0
