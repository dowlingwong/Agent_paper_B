#!/usr/bin/env bash
# Start one D.3b supervisor from a clean environment (W6).
#
# It writes a generated `supervisor_env.sh` that runs the production wrapper
# under `env -i` with an explicit allowlist, then starts one tmux session.
# No credential or *TOKEN* variable is ever passed.  `--prepare-only` writes
# and syntax-checks the generated launcher without starting tmux.
#
# Attempt 04 addition: INDEX=any UUID=any selects any RTX 6000 Ada that is
# empty at admission and, if none is empty, waits and re-checks every
# D3B_CARD_WAIT_SECONDS (default 60).  This is a launch-time wait only; the
# signed D.3b route still binds one leased UUID in the supervisor's exec
# environment (R1-D3B-SIDECAR / PROTOCOL GPU binding), and the wrapper waits
# for that card at each chunk admission instead of STOPping.
set -uo pipefail

PREPARE_ONLY=0
if [ "${1:-}" = "--prepare-only" ]; then PREPARE_ONLY=1; shift; fi
if [ "$#" -lt 4 ] || [ "$#" -gt 5 ]; then
  echo "usage: start_supervisor.sh [--prepare-only] GPU_INDEX|any GPU_UUID|any RUN_ROOT ATTEMPT [START_TAG]" >&2
  exit 2
fi
INDEX=$1
UUID=$2
RUN=$3
ATTEMPT=$4
START_TAG=${5:-01}
WRAPPER=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/run_d3b_prod_20261208a.sh
SESSION=${D3B_SESSION:-d3b-prod-20261208-a-$ATTEMPT}

[[ "$ATTEMPT" =~ ^a[0-9]{2}$ ]] || { echo "STOP: attempt id must be aNN" >&2; exit 70; }
[[ "$START_TAG" =~ ^0[1-9]$|^1[0-4]$ ]] || { echo "STOP: start tag must be 01..14" >&2; exit 70; }
[ -x "$WRAPPER" ] || { echo "STOP: wrapper is not executable: $WRAPPER" >&2; exit 70; }
if [ "$INDEX" = "any" ] || [ "$UUID" = "any" ]; then
  [ "$INDEX" = "any" ] && [ "$UUID" = "any" ] || {
    echo "STOP: GPU_INDEX and GPU_UUID must both be 'any' for automatic card selection" >&2; exit 70; }
  CARD_MODE=auto
else
  CARD_MODE=pinned
  [[ "$INDEX" =~ ^[0-7]$ ]] || { echo "STOP: GPU index must be 0..7 or 'any'" >&2; exit 70; }
  [[ "$UUID" =~ ^GPU-[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$ ]] || { echo "STOP: bad GPU UUID" >&2; exit 70; }
fi
if [ -e "$RUN/STOP.json" ] || [ -e "$RUN/SHA256SUMS" ] || [ -e "$RUN/DONE" ] || [ -e "$RUN/PREFLIGHT_ONLY_DONE" ]; then
  echo "STOP: refusing an existing or sealed run root $RUN" >&2
  exit 77
fi
if tmux has-session -t "$SESSION" 2>/dev/null; then
  echo "STOP: tmux session already exists: $SESSION" >&2
  exit 78
fi

# D3b attempt-04 resume provenance: the prior sealed attempt root and its
# sealed held-device total must cross the `env -i` boundary explicitly.
PRIOR_ROOT=${D3B_PRIOR_ROOT:-}
if [ -n "$PRIOR_ROOT" ]; then
  [ -d "$PRIOR_ROOT" ] || { echo "STOP: D3B_PRIOR_ROOT is not a directory: $PRIOR_ROOT" >&2; exit 70; }
  case "$PRIOR_ROOT" in
    /*) ;;
    *) echo "STOP: D3B_PRIOR_ROOT must be an absolute path" >&2; exit 70 ;;
  esac
fi
PRIOR_HELD=${D3B_PRIOR_HELD:-}
if [ -n "$PRIOR_HELD" ]; then
  python3 -c 'import sys; v=float(sys.argv[1]); sys.exit(0 if v >= 0 and v == v else 1)' "$PRIOR_HELD" 2>/dev/null \
    || { echo "STOP: D3B_PRIOR_HELD must be a non-negative number" >&2; exit 70; }
fi
CARD_WAIT=${D3B_CARD_WAIT_SECONDS:-60}
[[ "$CARD_WAIT" =~ ^[1-9][0-9]*$ ]] || { echo "STOP: D3B_CARD_WAIT_SECONDS must be a positive integer" >&2; exit 70; }

mkdir -p "$RUN/logs" "$RUN/status" "$RUN/chunks" "$RUN/cache/torch"

if [ "$CARD_MODE" = "auto" ]; then
  WAITLOG="$RUN/logs/launcher-card-wait.log"
  echo "$(date -u +%FT%TZ) card_select_start wait_seconds=$CARD_WAIT" >> "$WAITLOG"
  while :; do
    FOUND=""
    BUSY=""
    for i in 0 1 2 3 4 5 6 7; do
      u=$(nvidia-smi -i "$i" --query-gpu=uuid --format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d '[:space:]')
      used=$(nvidia-smi -i "$i" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ')
      pids=$(nvidia-smi -i "$i" --query-compute-apps=pid --format=csv,noheader 2>/dev/null | tr -d '[:space:]')
      if [ -n "$u" ] && [ -n "$used" ] && [ -z "$pids" ] && [ "$used" -le 256 ]; then
        INDEX=$i; UUID=$u; FOUND=1; break
      fi
      BUSY="$BUSY $i(uuid=${u:-none},used=${used:-?},pids=${pids:-none})"
    done
    if [ -n "$FOUND" ]; then
      echo "$(date -u +%FT%TZ) card_selected index=$INDEX uuid=$UUID" >> "$WAITLOG"
      break
    fi
    echo "$(date -u +%FT%TZ) no_empty_card checked:$BUSY; sleeping ${CARD_WAIT}s" >> "$WAITLOG"
    sleep "$CARD_WAIT"
  done
else
  GOT_INDEX=""
  for i in 0 1 2 3 4 5 6 7; do
    got=$(nvidia-smi -i "$i" --query-gpu=uuid --format=csv,noheader,nounits 2>/dev/null | tr -d '[:space:]')
    if [ "$got" = "$UUID" ]; then GOT_INDEX=$i; break; fi
  done
  [ -n "$GOT_INDEX" ] || { echo "STOP: UUID $UUID is not an Ada card" >&2; exit 70; }
  [ "$GOT_INDEX" = "$INDEX" ] || { echo "STOP: index $INDEX does not match UUID $UUID" >&2; exit 70; }
  pids=$(nvidia-smi -i "$INDEX" --query-compute-apps=pid --format=csv,noheader 2>/dev/null | tr -d '[:space:]')
  used=$(nvidia-smi -i "$INDEX" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ')
  [ -z "$pids" ] && [ -n "$used" ] && [ "$used" -le 256 ] || {
    echo "STOP: card $INDEX is not empty (pids='${pids:-none}', used=${used:-?} MiB)" >&2; exit 79; }
fi

GEN=$RUN/supervisor_env.sh
{
  echo '#!/usr/bin/env bash'
  echo 'set -uo pipefail'
  printf 'exec env -i'
  # Fixed values; quoted with %q so an odd HOME or path cannot break the file.
  printf ' PATH=%q HOME=%q USER=%q LOGNAME=%q SHELL=%q LANG=%q TMPDIR=%q' \
    "/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin" "${HOME:-/home/zli538}" "${USER:-zli538}" \
    "${LOGNAME:-zli538}" "/bin/bash" "${LANG:-C.UTF-8}" "${TMPDIR:-/tmp}"
  printf ' XDG_RUNTIME_DIR=%q HF_HOME=%q HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1' \
    "${XDG_RUNTIME_DIR:-/run/user/$(id -u)}" "/data1/zli538/paperb_p4_phase2_20261206/assets/hf"
  printf ' CUDA_VISIBLE_DEVICES=%q TORCH_HOME=%q' "$UUID" "$RUN/cache/torch"
  printf ' D3B_RUN_ROOT=%q D3B_ATTEMPT=%q D3B_START_TAG=%q D3B_SESSION=%q' \
    "$RUN" "$ATTEMPT" "$START_TAG" "$SESSION"
  printf ' D3B_CARD_WAIT_SECONDS=%q' "$CARD_WAIT"
  [ -n "$PRIOR_ROOT" ] && printf ' D3B_PRIOR_ROOT=%q' "$PRIOR_ROOT"
  [ -n "$PRIOR_HELD" ] && printf ' D3B_PRIOR_HELD=%q' "$PRIOR_HELD"
  printf ' bash %q\n' "$WRAPPER"
} > "$GEN"
chmod 700 "$GEN"
bash -n "$GEN" || { echo "STOP: generated supervisor_env.sh has a syntax error" >&2; exit 70; }

{
  echo "session=$SESSION"
  echo "gpu_index=$INDEX"
  echo "gpu_uuid=$UUID"
  echo "card_mode=$CARD_MODE"
  echo "card_wait_seconds=$CARD_WAIT"
  echo "run_root=$RUN"
  echo "attempt=$ATTEMPT"
  echo "start_tag=$START_TAG"
  echo "prior_root=${PRIOR_ROOT:-none}"
  echo "prior_held=${PRIOR_HELD:-wrapper-default}"
  echo "wrapper=$WRAPPER"
  echo "wrapper_sha256=$(sha256sum "$WRAPPER" | cut -d' ' -f1)"
  echo "generated_env=$GEN"
  echo "generated_env_sha256=$(sha256sum "$GEN" | cut -d' ' -f1)"
  env_names="PATH HOME USER LOGNAME SHELL LANG TMPDIR XDG_RUNTIME_DIR HF_HOME HF_HUB_OFFLINE TRANSFORMERS_OFFLINE PYTHONDONTWRITEBYTECODE CUDA_VISIBLE_DEVICES TORCH_HOME D3B_RUN_ROOT D3B_ATTEMPT D3B_START_TAG D3B_SESSION D3B_CARD_WAIT_SECONDS"
  [ -n "$PRIOR_ROOT" ] && env_names="$env_names D3B_PRIOR_ROOT"
  [ -n "$PRIOR_HELD" ] && env_names="$env_names D3B_PRIOR_HELD"
  echo "env_names=$env_names"
  echo "env_not_passed=HF_HUB_CACHE HUGGINGFACE_HUB_CACHE TRANSFORMERS_CACHE PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR CUBLAS_WORKSPACE_CONFIG TRITON_CACHE_DIR CUDA_HOME NVIDIA_VISIBLE_DEVICES"
} > "$RUN/launch-env-names.txt"
cat "$RUN/launch-env-names.txt"

if [ "$PREPARE_ONLY" = "1" ]; then
  echo "PREPARE_ONLY: not starting tmux $SESSION"
  exit 0
fi
tmux new-session -d -s "$SESSION" "bash '$GEN'"
echo "started tmux:$SESSION"
