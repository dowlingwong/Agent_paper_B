#!/bin/bash
# Qwen4-35B-A3B proposer for the Exp 3 paired CIFAR-10 development pilot (build B).
set -uo pipefail
R=/data1/zli538/paperb_qwen4_20261206/exp3-r2
M=/data1/zli538/paperb_qwen4_20261206/models3
D="/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada"
BIN="$D/bin/llama-server"
DIR="$R/servers/qwen4_35b_a3b-b"
mkdir -p "$DIR"
cd "$DIR" || exit 90
export CUDA_VISIBLE_DEVICES=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
export LD_LIBRARY_PATH="$D/bin"
CMD=("$BIN" -m "$M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf" -c 32768 -ngl 999 -np 1 --jinja --reasoning off --cache-type-k q8_0 --cache-type-v q8_0 --no-webui --host 127.0.0.1 --port 18081 --alias qwen4_35b_a3b)
{
  echo "utc_start=$(date -u +%FT%TZ)"
  echo "host=$(hostname)"
  echo "binary=$BIN"
  echo "binary_sha256=$(sha256sum "$BIN" | cut -d' ' -f1)"
  echo "ld_library_path=$LD_LIBRARY_PATH"
  echo "cuda_visible_devices=$CUDA_VISIBLE_DEVICES"
  printf 'command='; printf '%q ' "${CMD[@]}"; echo
} > server-command.txt
"${CMD[@]}" > server.log 2>&1
echo "EXIT=$? $(date -u +%FT%TZ)" > server.status
