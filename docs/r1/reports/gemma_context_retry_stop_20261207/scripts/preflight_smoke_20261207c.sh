#!/bin/bash
# Inner preflight + isolated-worker smoke, run as the main process of the delegated
# gemma-context-worker-cg-20261207.service.  The smoke script hardcodes that unit's cgroup path.
set -uo pipefail
L=/data1/zli538/paperb_gemma_context_20261207/launch-20261207c
P=/data1/zli538/paperb_gemma_context_20261207/fresh-20261207
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
SPEC_DIR=$L/repo/docs/r1/proposals/cifar10_context_dev_20261207
CG=/sys/fs/cgroup/user.slice/user-1008.slice/user@1008.service/app.slice/gemma-context-worker-cg-20261207.service
ORIG_SHA=b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd
CORR_SHA=5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e
DATA_SHA=ac954e82b5bfefb4065d99fd835fffbf0b2a686c74b6e088648ea4af79c87e6f
ORIG_MANIFEST=/data1/zli538/paperb_qwen4_20261206/exp3/cifar10-source/data_manifest.json
LOCK=/data1/zli538/r1_locks/gpu6.lock
SERVER_GPU=5
WORKER_GPU=6
PORT=18086

echo "INNER_START $(date -u +%FT%TZ) host=$(hostname) user=$(id -un) pid=$$"
echo "cgroup=$(cat /proc/self/cgroup)"
test -f "$CG/cgroup.procs" || { echo "service cgroup missing"; exit 15; }

for iface in original corrected; do
  if [ "$iface" = original ]; then SPEC=$SPEC_DIR/SPEC_ORIGINAL.json; SHA=$ORIG_SHA; else SPEC=$SPEC_DIR/SPEC_CORRECTED.json; SHA=$CORR_SHA; fi
  "$PY" "$P/preflight.py" \
    --spec "$SPEC" --spec-sha256 "$SHA" --repo "$L/repo" --harness "$L/harness-$iface" \
    --data "$P/train-only" --data-sha256 "$DATA_SHA" --original-manifest "$ORIG_MANIFEST" \
    --worker-gpu "$WORKER_GPU" --server-gpus "$SERVER_GPU" --cgroup "$CG" --lock "$LOCK" \
    --out "$L/preflight/preflight-$iface.json" --env-out "$L/preflight/worker-environment-$iface.json" \
    > "$L/preflight/preflight-$iface.out" 2>&1 || { echo "preflight $iface FAILED"; cat "$L/preflight/preflight-$iface.out"; exit 17; }
  echo "PREFLIGHT_${iface}_PASS"
done

"$PY" "$P/smoke.py" \
  --spec "$SPEC_DIR/SPEC_ORIGINAL.json" --harness "$L/harness-original" \
  --incumbent "$L/harness-original/nodes/mlab_cifar10" --arm gemma4_31b \
  --base-url "http://127.0.0.1:$PORT/v1" --out "$L/servers/gemma/synthetic-smoke.json" \
  > "$L/smoke/endpoint.out" 2>&1 || { echo "endpoint smoke FAILED"; cat "$L/smoke/endpoint.out"; exit 18; }
grep -q '"pass": true' "$L/servers/gemma/synthetic-smoke.json" || { echo "endpoint smoke did not pass"; cat "$L/smoke/endpoint.out"; exit 18; }
echo "ENDPOINT_SMOKE_PASS"

for iface in original corrected; do
  if [ "$iface" = original ]; then SPEC=$SPEC_DIR/SPEC_ORIGINAL.json; else SPEC=$SPEC_DIR/SPEC_CORRECTED.json; fi
  "$PY" "$P/sandbox_smoke_ctx.py" "$SPEC" "$L/harness-$iface" "$L/smoke/sandbox-$iface" "$iface" \
    > "$L/smoke/sandbox-$iface.out" 2>&1 || { echo "sandbox smoke $iface FAILED"; cat "$L/smoke/sandbox-$iface.out"; exit 18; }
  grep -q '"kind": "ok"' "$L/smoke/sandbox-$iface/smoke.json" || { echo "sandbox smoke $iface not ok"; cat "$L/smoke/sandbox-$iface/smoke.json"; exit 18; }
  echo "SANDBOX_SMOKE_${iface}_PASS"
done
echo "INNER_DONE $(date -u +%FT%TZ)"
