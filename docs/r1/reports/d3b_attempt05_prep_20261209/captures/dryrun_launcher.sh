#!/usr/bin/env bash
# Engineering dry run for the D.3b attempt-05 shared-admission launcher.
# Runs only `start_supervisor.sh --prepare-only`: no tmux, no GPU lease, no
# campaign, no paid call, no label read.  A stub nvidia-smi supplies the card
# states; the real one is never masked outside this child PATH.
set -uo pipefail
LABEL=${1:?label}
SCENARIO=${2:?A|B|C|D}
MODE=${3:?auto|pinned}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
STUB=$ROOT/captures/stub-nvidia-smi.sh
OUT=$ROOT/.dryrun-a05/$LABEL
rm -rf "$OUT"
mkdir -p "$OUT" "$ROOT/captures/$LABEL"
mkdir -p "$OUT/prior-03/chunks" "$OUT/prior-04/chunks"
printf '{"held_device_hours_total":7.368906}\n' > "$OUT/prior-03/usage.json"
printf '{"held_device_hours_total":8.719179}\n' > "$OUT/prior-04/usage.json"
chmod 755 "$STUB"

if [ "$MODE" = "auto" ]; then
  ARGS=(any any "$OUT/run" a05 09)
else
  ARGS=(0 GPU-9be33fd1-8eeb-497d-772a-87362d6720be "$OUT/run" a05 09)
fi
PATH="$ROOT/captures/bin:$PATH" \
STUB_SCENARIO="$SCENARIO" \
D3B_CARD_WAIT_SECONDS=1 \
D3B_SESSION="dryrun-a05-$LABEL" \
D3B_PRIOR_ROOTS="$OUT/prior-03:$OUT/prior-04" \
D3B_PRIOR_HELD=8.719179 \
  timeout 4 bash "$ROOT/start_supervisor.sh" --prepare-only "${ARGS[@]}" \
  > "$OUT/launch.out" 2>&1
RC=$?
cp "$OUT/launch.out" "$ROOT/captures/$LABEL/launch.out" 2>/dev/null || true
cp "$OUT/run/launch-env-names.txt" "$ROOT/captures/$LABEL/launch-env-names.txt" 2>/dev/null || true
cp "$OUT/run/logs/launcher-card-wait.log" "$ROOT/captures/$LABEL/launcher-card-wait.log" 2>/dev/null || true
cp "$OUT/run/supervisor_env.sh" "$ROOT/captures/$LABEL/supervisor_env.sh" 2>/dev/null || true
if [ -f "$OUT/run/launch-env-names.txt" ]; then
  grep -E '^(gpu_index|gpu_uuid|card_mode|card_select_mode|min_free_mib|prior_root|prior_roots|prior_held|env_names)=' \
    "$OUT/run/launch-env-names.txt" > "$ROOT/captures/$LABEL/summary.txt" || true
fi
printf '%s scenario=%s mode=%s rc=%s\n' "$LABEL" "$SCENARIO" "$MODE" "$RC" | tee "$ROOT/captures/$LABEL/result.txt"
exit 0
