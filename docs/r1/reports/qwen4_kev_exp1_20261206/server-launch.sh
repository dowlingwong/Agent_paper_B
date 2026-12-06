#!/bin/bash
set -uo pipefail
R=/ceph/dwong/qwen4_20261206
cd "$R/models" || exit 1
export CUDA_VISIBLE_DEVICES=0
export LD_LIBRARY_PATH="$R/llama-master/build4/bin:${LD_LIBRARY_PATH:-}"
BIN="$R/llama-master/build4/bin/llama-server"
sha256sum "$BIN" > "$R/server-binary.sha256"
exec "$BIN" -m Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf \
  --host 127.0.0.1 --port 8080 --alias qwen4-35b-a3b \
  -c 8192 -ngl 99 --parallel 1 --jinja --reasoning off \
  --temp 0 --top-p 1 --seed 20261206 > "$R/logs/server2.log" 2>&1
