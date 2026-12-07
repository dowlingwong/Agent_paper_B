#!/bin/bash
# Gemma 4 31B original-vs-corrected context pilot, retry after the 2026-12-07 cgroup-join STOP.
# Host-side fix: each preflight/smoke/shot driver runs as the MAIN PROCESS of its own delegated
# systemd user service, so the run cgroup it creates is a child of the service cgroup it lives in
# (the kernel's common-ancestor cgroup.procs permission check then succeeds).  The server stays
# outside these 16G services on GPU 5; workers use GPU 6.
set -uo pipefail
export XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-/run/user/1008}
L=/data1/zli538/paperb_gemma_context_20261207/launch-20261207c
P=/data1/zli538/paperb_gemma_context_20261207/fresh-20261207
P4=/data1/zli538/paperb_p4_phase2_20261206
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
PAPER_SHA=b9a8c6120bf8465f5019e6aad10f261c56dfb925
ORIG_SHA=b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd
CORR_SHA=5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e
DATA_SHA=ac954e82b5bfefb4065d99fd835fffbf0b2a686c74b6e088648ea4af79c87e6f
ORIG_MANIFEST=/data1/zli538/paperb_qwen4_20261206/exp3/cifar10-source/data_manifest.json
SPEC_DIR=$L/repo/docs/r1/proposals/cifar10_context_dev_20261207
VALIDATION=$L/repo/docs/r1/proposals/qwen4_cifar10_pilot_20261206/validation_only.patch
SERVER_GPU=5
WORKER_GPU=6
SERVER_UUID=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
WORKER_UUID=GPU-3b36edea-1a09-a37e-aa42-8277c7319e77
PORT=18086
APPSLICE=/sys/fs/cgroup/user.slice/user-1008.slice/user@1008.service/app.slice
CG_UNIT=gemma-context-worker-cg-20261207
CG=$APPSLICE/$CG_UNIT.service
LOCK=/data1/zli538/r1_locks/gpu6.lock
STATUS=$L/logs/launch.status
LOG=$L/logs/launch.log
mkdir -p "$L"/{logs,servers/gemma,preflight,smoke,attempts}
exec > "$LOG" 2>&1
STEP=init
SERVER_PID=
finish() {
  rc=$?
  trap - EXIT
  echo "EXIT=$rc STEP=$STEP $(date -u +%FT%TZ)" > "$STATUS"
  if [ -n "${SERVER_PID:-}" ] && kill -0 "$SERVER_PID" 2>/dev/null; then kill "$SERVER_PID" 2>/dev/null || true; fi
  systemctl --user stop "$CG_UNIT.service" >/dev/null 2>&1 || true
  systemctl --user reset-failed "$CG_UNIT.service" >/dev/null 2>&1 || true
  exit "$rc"
}
trap finish EXIT
echo "LAUNCH_START $(date -u +%FT%TZ) host=$(hostname) user=$(id -un) pid=$$"

STEP=wait_learning
echo "WAIT_LEARNING $(date -u +%FT%TZ)"
while true; do
  if grep -q '^DONE learning' "$P4/run/learning.status" 2>/dev/null; then break; fi
  if grep -q '^STOP' "$P4/run/learning.status" 2>/dev/null; then
    echo "P4_LEARNING_STOP $(cat "$P4/run/learning.status")"; exit 12
  fi
  sleep 30
done
echo "P4_LEARNING_DONE $(cat "$P4/run/learning.status")"

STEP=wait_gpus
echo "WAIT_GPUS $(date -u +%FT%TZ)"
free=0
for _ in $(seq 1 240); do
  busy=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader 2>/dev/null | grep -E "$SERVER_UUID|$WORKER_UUID" || true)
  if [ -z "$busy" ]; then free=$((free+1)); else free=0; fi
  [ "$free" -ge 3 ] && break
  sleep 10
done
[ "$free" -ge 3 ] || { echo "GPUS_NOT_FREE"; exit 13; }
echo "GPUS_FREE $(date -u +%FT%TZ)"

STEP=repo
echo "CLONE $(date -u +%FT%TZ)"
rm -rf "$L/repo" "$L/harness-original" "$L/harness-corrected"
git clone --shared -q "$P/repo" "$L/repo" || { echo "repo clone failed"; exit 14; }
git -C "$L/repo" checkout -q "$PAPER_SHA" || { echo "repo checkout failed"; exit 14; }
test "$(git -C "$L/repo" rev-parse HEAD)" = "$PAPER_SHA" || exit 14
test -z "$(git -C "$L/repo" status --porcelain)" || { echo "repo not clean"; exit 14; }
test "$(sha256sum "$SPEC_DIR/SPEC_ORIGINAL.json" | cut -d' ' -f1)" = "$ORIG_SHA" || { echo "spec original pin mismatch"; exit 14; }
test "$(sha256sum "$SPEC_DIR/SPEC_CORRECTED.json" | cut -d' ' -f1)" = "$CORR_SHA" || { echo "spec corrected pin mismatch"; exit 14; }
for iface in original corrected; do
  git clone --shared -q "$P/harness-$iface" "$L/harness-$iface" || exit 14
  ( cd "$L/harness-$iface" && patch --batch -p1 < "$VALIDATION" ) || { echo "validation patch $iface failed"; exit 14; }
done
( cd "$L/harness-corrected" && git apply "$SPEC_DIR/context_only.patch" ) || { echo "context patch failed"; exit 14; }
for iface in original corrected; do
  ln -sfn "$P/train-only" "$L/harness-$iface/nodes/mlab_cifar10/data"
done
echo "CHECKOUTS $(date -u +%FT%TZ)"

STEP=server
echo "SERVER_START $(date -u +%FT%TZ)"
cat > "$L/servers/gemma/launch.sh" <<SRV
#!/bin/bash
set -uo pipefail
export LD_LIBRARY_PATH=/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada/bin
export CUDA_VISIBLE_DEVICES=$SERVER_UUID
exec /data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada/bin/llama-server \
  -m /data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf \
  -c 32768 -ngl 999 -np 1 --jinja --reasoning off --cache-type-k q8_0 --cache-type-v q8_0 \
  --no-webui --host 127.0.0.1 --port $PORT --alias gemma4_31b
SRV
chmod +x "$L/servers/gemma/launch.sh"
{
  echo "utc_start=$(date -u +%FT%TZ)"
  echo "host=ucrtasl"
  echo "binary=/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada/bin/llama-server"
  echo "binary_sha256=4abcf3205804e61c618ede7a72fd21aaf9a7c742b9a00a5cfbcaf134d45c7161"
  echo "model_sha256=2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75"
  echo "ld_library_path=/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada/bin"
  echo "cuda_visible_devices=$SERVER_UUID"
  echo "command=/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada/bin/llama-server -m /data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf -c 32768 -ngl 999 -np 1 --jinja --reasoning off --cache-type-k q8_0 --cache-type-v q8_0 --no-webui --host 127.0.0.1 --port $PORT --alias gemma4_31b"
} > "$L/servers/gemma/server-command.txt"
"$L/servers/gemma/launch.sh" > "$L/servers/gemma/server.log" 2>&1 &
SERVER_PID=$!
echo "SERVER_PID=$SERVER_PID"
for _ in $(seq 1 120); do
  if curl -sf "http://127.0.0.1:$PORT/health" >/dev/null 2>&1; then break; fi
  if ! kill -0 "$SERVER_PID" 2>/dev/null; then echo "server process exited"; tail -20 "$L/servers/gemma/server.log"; exit 16; fi
  sleep 5
done
curl -sf "http://127.0.0.1:$PORT/health" >/dev/null || { echo "server health failed"; tail -20 "$L/servers/gemma/server.log"; exit 16; }
echo "SERVER_READY $(date -u +%FT%TZ)"

STEP=preflight_smoke
echo "PREFLIGHT_SMOKE $(date -u +%FT%TZ)"
systemctl --user reset-failed "$CG_UNIT.service" >/dev/null 2>&1 || true
systemd-run --user --unit="$CG_UNIT" --property=Delegate=yes --property=MemoryMax=16G \
  --property=CPUQuota=400% --collect --wait --pipe -- bash "$L/preflight_smoke_20261207c.sh" \
  > "$L/logs/preflight-smoke.out" 2>&1
rc=$?
echo "PREFLIGHT_SMOKE rc=$rc"
if [ "$rc" -ne 0 ]; then echo "PREFLIGHT_SMOKE_FAILED"; tail -60 "$L/logs/preflight-smoke.out"; exit 17; fi

STEP=receipt
"$PY" - "$L" "$SPEC_DIR/SPEC_ORIGINAL.json" "$L/preflight/preflight-original.json" \
  "$L/preflight/worker-environment-original.json" "$L/servers/gemma" "$SERVER_GPU" "$PORT" <<'PY' || exit 19
import hashlib, json, subprocess, sys, time
from pathlib import Path
L, spec_path, pre_path, env_path, d, gpu_index, port = sys.argv[1:8]
L = Path(L); d = Path(d); gpu_index = int(gpu_index); port = int(port)
spec = json.loads(Path(spec_path).read_bytes())
pre = json.loads(Path(pre_path).read_bytes())
env = json.loads(Path(env_path).read_bytes())
gpus = {}
for line in subprocess.check_output(["nvidia-smi", "--query-gpu=index,uuid", "--format=csv,noheader"], text=True).splitlines():
    idx, uuid = [x.strip() for x in line.split(",")]
    gpus[int(idx)] = uuid
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
smoke = json.loads((d / "synthetic-smoke.json").read_bytes())
command = (d / "server-command.txt").read_text()
started = next((ln.split("=", 1)[1] for ln in command.splitlines() if ln.startswith("utc_start=")), None)
record = {
    "schema": "qwen4-cifar10-server/1",
    "arm": "gemma4_31b",
    "model": spec["arms"]["gemma4_31b"],
    "settings": spec["settings"],
    "gpu_model": spec["gpu_model"],
    "gpu_uuid": gpus[gpu_index],
    "worker_gpu_uuid": env["worker_gpu"]["uuid"],
    "binary_sha256": sha("/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada/bin/llama-server"),
    "worker_environment_sha256": sha(Path(env_path)),
    "preflight_sha256": sha(Path(pre_path)),
    "base_url": "http://127.0.0.1:%d/v1" % port,
    "synthetic_smoke_pass": bool(smoke["pass"]),
    "synthetic_smoke_sha256": sha(d / "synthetic-smoke.json"),
    "server_command_sha256": sha(d / "server-command.txt"),
    "server_log_sha256": sha(d / "server.log"),
    "hostname": "ucrtasl",
    "server_start_utc": started,
    "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
}
(d / "server-receipt.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
print("RECEIPT", sha(d / "server-receipt.json"))
PY

STEP=check_pair
cd "$L/repo" || exit 20
"$PY" -m r1.scripts.gemma_context_pilot --original-sha256 "$ORIG_SHA" --corrected-sha256 "$CORR_SHA" check-pair \
  > "$L/logs/check-pair.out" 2>&1 || { echo "check-pair FAILED"; cat "$L/logs/check-pair.out"; exit 20; }
cat "$L/logs/check-pair.out"

STEP=attempts
SRV=$L/servers/gemma/server-receipt.json
SRV_SHA=$("$PY" -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$SRV")
for start in 33210101 33210102 33210103 33210104 33210105 33210106 33210107 33210108; do
  if [ $((start % 2)) -eq 1 ]; then order="original corrected"; else order="corrected original"; fi
  for iface in $order; do
    STEP="$iface/$start"
    if [ "$iface" = original ] && [ "$start" = 33210101 ]; then ATT=3; SUF=r3; else ATT=1; SUF=r1; fi
    OUT=$L/attempts/gemma4_31b-$start-$iface-$SUF
    if [ -f "$OUT/attempt.json" ]; then echo "SKIP_EXISTING $iface $start"; continue; fi
    U=gemma-context-shot-20261207c-$iface-$start
    CGSHOT=$APPSLICE/$U.service
    systemctl --user reset-failed "$U.service" >/dev/null 2>&1 || true
    echo "SHOT_START $iface $start attempt=$ATT $(date -u +%FT%TZ)"
    systemd-run --user --unit="$U" --property=Delegate=yes --property=MemoryMax=16G \
      --property=CPUQuota=400% --property=WorkingDirectory="$L/repo" --collect --wait --pipe -- \
      "$PY" -m r1.scripts.gemma_context_pilot --original-sha256 "$ORIG_SHA" --corrected-sha256 "$CORR_SHA" \
      "$iface" run --arm gemma4_31b --start "$start" --attempt "$ATT" \
      --harness "$L/harness-$iface" --data-sha256 "$DATA_SHA" --original-data-manifest "$ORIG_MANIFEST" \
      --server "$SRV" --server-sha256 "$SRV_SHA" --gpu-lock "$LOCK" --lease-log "$L/lease.jsonl" \
      --cgroup "$CGSHOT" --memory-limit 16G --cpus 0 1 2 3 --interpreter "$PY" --out "$OUT" \
      > "$L/logs/attempt-$iface-$start.out" 2>&1
    rc=$?
    echo "SHOT_DONE $iface $start rc=$rc $(date -u +%FT%TZ)"
    if [ "$rc" -ne 0 ]; then echo "PILOT_STOPPED $iface $start rc=$rc"; tail -40 "$L/logs/attempt-$iface-$start.out"; exit "$rc"; fi
  done
done
echo "PILOT_DONE $(date -u +%FT%TZ)"
STEP=done
