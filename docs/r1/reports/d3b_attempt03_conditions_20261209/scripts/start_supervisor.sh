#!/usr/bin/env bash
# Start one D.3b supervisor from a clean environment (W6).
#
# It writes a generated `supervisor_env.sh` that runs the production wrapper
# under `env -i` with an explicit allowlist, then starts one tmux session.
# No credential or *TOKEN* variable is ever passed.  `--prepare-only` writes
# and syntax-checks the generated launcher without starting tmux.
set -uo pipefail

PREPARE_ONLY=0
if [ "${1:-}" = "--prepare-only" ]; then PREPARE_ONLY=1; shift; fi
if [ "$#" -lt 4 ] || [ "$#" -gt 5 ]; then
  echo "usage: start_supervisor.sh [--prepare-only] GPU_INDEX GPU_UUID RUN_ROOT ATTEMPT [START_TAG]" >&2
  exit 2
fi
INDEX=$1
UUID=$2
RUN=$3
ATTEMPT=$4
START_TAG=${5:-01}
WRAPPER=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/run_d3b_prod_20261208a.sh
SESSION=${D3B_SESSION:-d3b-prod-20261208-a-$ATTEMPT}

[[ "$INDEX" =~ ^[0-7]$ ]] || { echo "STOP: GPU index must be 0..7" >&2; exit 70; }
[[ "$UUID" =~ ^GPU-[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$ ]] || { echo "STOP: bad GPU UUID" >&2; exit 70; }
[[ "$ATTEMPT" =~ ^a[0-9]{2}$ ]] || { echo "STOP: attempt id must be aNN" >&2; exit 70; }
[[ "$START_TAG" =~ ^0[1-9]$|^1[0-4]$ ]] || { echo "STOP: start tag must be 01..14" >&2; exit 70; }
[ -x "$WRAPPER" ] || { echo "STOP: wrapper is not executable: $WRAPPER" >&2; exit 70; }
if [ -e "$RUN/STOP.json" ] || [ -e "$RUN/SHA256SUMS" ] || [ -e "$RUN/DONE" ] || [ -e "$RUN/PREFLIGHT_ONLY_DONE" ]; then
  echo "STOP: refusing an existing or sealed run root $RUN" >&2
  exit 77
fi
if tmux has-session -t "$SESSION" 2>/dev/null; then
  echo "STOP: tmux session already exists: $SESSION" >&2
  exit 78
fi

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

mkdir -p "$RUN/logs" "$RUN/status" "$RUN/chunks" "$RUN/cache/torch"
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
  printf ' bash %q\n' "$WRAPPER"
} > "$GEN"
chmod 700 "$GEN"
bash -n "$GEN" || { echo "STOP: generated supervisor_env.sh has a syntax error" >&2; exit 70; }

{
  echo "session=$SESSION"
  echo "gpu_index=$INDEX"
  echo "gpu_uuid=$UUID"
  echo "run_root=$RUN"
  echo "attempt=$ATTEMPT"
  echo "start_tag=$START_TAG"
  echo "wrapper=$WRAPPER"
  echo "wrapper_sha256=$(sha256sum "$WRAPPER" | cut -d' ' -f1)"
  echo "generated_env=$GEN"
  echo "generated_env_sha256=$(sha256sum "$GEN" | cut -d' ' -f1)"
  echo "env_names=PATH HOME USER LOGNAME SHELL LANG TMPDIR XDG_RUNTIME_DIR HF_HOME HF_HUB_OFFLINE TRANSFORMERS_OFFLINE PYTHONDONTWRITEBYTECODE CUDA_VISIBLE_DEVICES TORCH_HOME D3B_RUN_ROOT D3B_ATTEMPT D3B_START_TAG D3B_SESSION"
  echo "env_not_passed=HF_HUB_CACHE HUGGINGFACE_HUB_CACHE TRANSFORMERS_CACHE PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR CUBLAS_WORKSPACE_CONFIG TRITON_CACHE_DIR CUDA_HOME NVIDIA_VISIBLE_DEVICES"
} > "$RUN/launch-env-names.txt"
cat "$RUN/launch-env-names.txt"

if [ "$PREPARE_ONLY" = "1" ]; then
  echo "PREPARE_ONLY: not starting tmux $SESSION"
  exit 0
fi
tmux new-session -d -s "$SESSION" "bash '$GEN'"
echo "started tmux:$SESSION"
