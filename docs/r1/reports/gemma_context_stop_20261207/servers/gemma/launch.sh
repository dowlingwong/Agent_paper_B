#!/bin/bash
set -uo pipefail
export LD_LIBRARY_PATH=/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada/bin
export CUDA_VISIBLE_DEVICES=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
exec /data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada/bin/llama-server   -m /data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf   -c 32768 -ngl 999 -np 1 --jinja --reasoning off --cache-type-k q8_0 --cache-type-v q8_0   --no-webui --host 127.0.0.1 --port 18086 --alias gemma4_31b
