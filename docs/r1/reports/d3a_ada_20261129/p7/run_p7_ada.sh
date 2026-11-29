#!/bin/bash
# D.3a P7 engineering smoke on the Ada route (compute/20261129-06).
#
# ENGINEERING_ONLY. One RTX 6000 Ada card (card 2), the frozen rev6 server settings,
# the seven rule arms, openml_climate seeds 6301/6302, no G6 audit.  The canonical
# per-card lease is held for the whole server lifetime; the card must be empty and
# have the required memory.  Every output is a new directory; nothing is resumed.
set -uo pipefail

ROOT=/data1/zli538/paperb_d3a_20261129
P7="$ROOT/work/p7_20261129"
REPO="$ROOT/repo/paper"
HARNESS="$ROOT/repo/harness"
VENV="$ROOT/venv"
SHIM="$ROOT/pydeps_audit_ada"
BIN="$ROOT/opt/llama.cpp/build/bin/llama-server"
MODEL="$ROOT/models/google_gemma-4-31B-it-Q4_K_M.gguf"
CPUS=64-79
PORT=8095
GPU_UUID=GPU-3719bd35-06de-4674-7c7a-e56136fed589
GPU_INDEX=7
LEASE=/data1/zli538/r1_locks/gpu7.lock
MANIFEST="$P7/manifest.json"
OBSERVED="$P7/observed.json"
SCOPE="systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0"
SPID=""
SAM=""

status() { echo "$(date -u +%FT%TZ) $*" | tee -a "$P7/status.log"; }
cleanup() {
  [ -n "$SAM" ] && kill "$SAM" 2>/dev/null || true
  if [ -n "$SPID" ]; then kill -TERM "$SPID" 2>/dev/null || true; wait "$SPID" 2>/dev/null || true; fi
}
trap cleanup EXIT

mkdir -p "$P7"
: > "$P7/status.log"
cd "$REPO" || exit 1

for f in "$MANIFEST" "$BIN" "$MODEL"; do
  [ -f "$f" ] || { status "STOP missing $f"; exit 80; }
done
[ -x "$BIN" ] || { status "STOP binary not executable"; exit 80; }

# The predeclaration's 18.53 % pooled-stage STOP is the rev6 value; the classifier is the
# accepted P7 one.  Nothing else about the gate is changed.
[ -f "$P7/worker_gate.py" ] || { status "STOP worker_gate.py missing"; exit 80; }

# Canonical per-card lease for the whole server lifetime.
exec 9>"$LEASE"
flock -n 9 || { status "STOP gpu lease busy $LEASE"; exit 75; }
status "lease_taken $LEASE"

# observed.json is built only after the lease, from the live card.
"$VENV/bin/python" "$P7/make_observed.py" --manifest "$MANIFEST" --out "$OBSERVED" --lease-held \
  >> "$P7/status.log" 2>&1
RC=$?
[ "$RC" = "0" ] || { status "STOP observed_refused rc=$RC"; exit 78; }
status "observed_ok"

mapfile -t SERVER_ARGV < <("$VENV/bin/python" -c \
  'import json,sys; print("\n".join(json.load(open(sys.argv[1]))["route"]["server_argv"]))' "$MANIFEST")
[ "${#SERVER_ARGV[@]}" -gt 0 ] || { status "STOP server_argv missing"; exit 80; }
printf "%q " "${SERVER_ARGV[@]}" > "$P7/server_argv.txt"; echo >> "$P7/server_argv.txt"

# GPU and host sampler for the whole server lifetime.
(
  while true; do
    ts=$(date -u +%FT%TZ)
    g=$(nvidia-smi --query-gpu=index,utilization.gpu,memory.used,memory.free,power.draw,temperature.gpu \
      --format=csv,noheader,nounits | tr '\n' ';')
    a=$(nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader | tr '\n' ';')
    echo "$ts,$g,$a" >> "$P7/gpu_samples.csv"
    sleep 2
  done
) & SAM=$!

# Frozen server settings: read from the reviewed route argv, not re-typed here.
CUDA_VISIBLE_DEVICES="$GPU_INDEX" taskset -c "$CPUS" "${SERVER_ARGV[@]}" > "$P7/server.log" 2>&1 &
SPID=$!
echo "$SPID" > "$P7/server.pid"
status "server_started pid=$SPID"

READY=0
for _ in $(seq 1 240); do
  if curl -sf --max-time 1 "http://127.0.0.1:$PORT/props" > "$P7/props.json" 2>/dev/null; then
    READY=1; break
  fi
  sleep 0.5
done
status "server_ready=$READY"
if [ "$READY" != "1" ]; then
  status "STOP server did not answer /props"
  exit 77
fi
nvidia-smi --query-gpu=index,uuid,memory.used,memory.free --format=csv,noheader > "$P7/gpu_at_load.txt"
nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader > "$P7/apps_at_load.txt"

export PYTHONPATH="$SHIM"
export AR_HARNESS_ROOT="$HARNESS"
export PATH="$VENV/bin:$PATH"
unset LLAMACPP_BASE_URL
# The proposer server owns the leased card; the campaign workers are CPU-only.
export CUDA_VISIBLE_DEVICES=""

for s in 6301 6302; do
  if [ "$s" = 6301 ]; then rid=d3a-p7-ada-20261129-a; else rid=d3a-p7-ada-20261129-b; fi
  [ -e "$P7/run-s$s" ] && { status "STOP existing run-s$s"; exit 82; }
  status "smoke_start seed=$s rid=$rid"
  $SCOPE taskset -c "$CPUS" "$VENV/bin/python" -B -m r1.scripts.d3_smoke_engineering run \
    --manifest "$MANIFEST" --observed "$OBSERVED" \
    --out "$P7/run-s$s" --harness-root "$HARNESS" \
    --repo-root . --node openml_climate --seed "$s" \
    --arms A0 A0R A1 A2 FIXR3 EGATE LADDER --run-id "$rid" \
    > "$P7/run-s$s.log" 2>&1
  RC=$?
  echo "seed $s rc $RC" >> "$P7/run.status"
  status "smoke_end seed=$s rc=$RC"
  if [ "$RC" != "0" ]; then status "STOP smoke seed=$s rc=$RC"; exit 79; fi
done

status "smoke_all_complete"

"$VENV/bin/python" "$P7/worker_gate.py" --root "$P7" --out "$P7/worker_gate.json" \
  > "$P7/worker_gate.stdout" 2>&1
GRC=$?
status "worker_gate_rc=$GRC"
cat "$P7/worker_gate.stdout" >> "$P7/status.log" 2>/dev/null || true

status "done"
exit 0
