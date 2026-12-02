#!/bin/bash
set -euo pipefail
B=/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin
M=/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf
L=/ceph/dwong/paperc_a03_20261202/r1_locks/gpu1.lock
LOG=/ceph/dwong/paperc_a03_20261202/logs/server.log
exec >> "$LOG" 2>&1
echo "SERVER_START $(date -u +%FT%TZ) CUDA_VISIBLE_DEVICES=GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279"
exec flock -n "$L" taskset -c 0-62 env CUDA_VISIBLE_DEVICES=GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279 "$B/llama-server" -m "$M" --host 127.0.0.1 --port 18095 -ngl 999 -c 32768 -np 1 --jinja --chat-template-kwargs "{\"enable_thinking\":false}" --cache-type-k q8_0 --cache-type-v q8_0 --alias gemma4_31b --no-webui
