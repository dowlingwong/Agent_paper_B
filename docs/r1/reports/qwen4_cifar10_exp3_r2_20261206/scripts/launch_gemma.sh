#!/bin/bash
# Gemma 4 31B proposer for the Exp 3 paired CIFAR-10 development pilot (build B).
set -uo pipefail
R=/data1/zli538/paperb_qwen4_20261206/exp3-r2
D="/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada"
BIN="$D/bin/llama-server"
MODEL=/data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf
DIR="$R/servers/gemma4_31b-b"
mkdir -p "$DIR"
cd "$DIR" || exit 90
export CUDA_VISIBLE_DEVICES=GPU-3b36edea-1a09-a37e-aa42-8277c7319e77
export LD_LIBRARY_PATH="$D/bin"
CMD=("$BIN" -m "$MODEL" -c 32768 -ngl 999 -np 1 --jinja --reasoning off --cache-type-k q8_0 --cache-type-v q8_0 --no-webui --host 127.0.0.1 --port 18082 --alias gemma4_31b)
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
