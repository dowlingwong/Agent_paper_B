#!/usr/bin/env bash
# D.3b same-job smoke REHEARSAL (dry run, no campaign, no forecasts on real data).
# Task compute/20261208-01.  Engineered by the Compute worker; the official smoke
# stays gated on the arms-frozen record and the signed launch note.
#
# What this does:
#   * leases Ada GPU 7 with flock and records the holder/UUID;
#   * checks the rev 7 proposer pins and starts a job-owned llama-server on
#     loopback 18087 with the frozen arguments;
#   * starts the A5 sidecar in the P.4 venv with a *fake* pin/loader (the frozen
#     A5 artifacts do not exist before the arms freeze) on loopback 18088;
#   * checks /health and the pin digest from the campaign venv, exercises one
#     fake forecast through the real SidecarPrior client;
#   * records the campaign- and P.4-environment imports the same-job spec
#     requires, and deliberately reports failures as findings;
#   * stops both job-owned processes, records co-tenancy and peak VRAM.
set -uo pipefail

RUN=/data1/zli538/paperb_d3b_smoke_20261208/dryrun-20261208a
GPU_INDEX=7
GPU_UUID=GPU-3719bd35-06de-4674-7c7a-e56136fed589
LOCK=/data1/zli538/r1_locks/gpu7.lock
SERVER_PORT=18087
SIDECAR_PORT=18088
P4=/data1/zli538/paperb_p4_20261127/venv/bin/python
CAMPAIGN=/data1/zli538/paperb_d3a_20261129/venv/bin/python
AUDIT_SHIM=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada
HARNESS=/data1/zli538/paperb_d3a_20261129/repo/harness
LLAMA=/data1/zli538/paperb_d3a_20261129/opt/llama.cpp/build/bin/llama-server
GGUF=/data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf
STAGE_REPO=/data1/zli538/paperb_gemma_context_20261207/launch-20261208c/repo
COMMIT=5766d5a092d496942997fb497d95d43d95ac63ba
TOK_CACHE=/data1/zli538/paperb_p4_20261129/runs/p4-fix2-labelfree-20261129-g/hf/hub

mkdir -p "$RUN"/{logs,fake,repo,env}
exec > >(tee -a "$RUN/logs/dryrun.log") 2>&1
echo "DRYRUN_START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) user=$(id -un)"

SERVER_PID=""; SIDECAR_PID=""; SAMPLER_PID=""; LOCKED=0
cleanup() {
  [[ -n "$SIDECAR_PID" ]] && kill "$SIDECAR_PID" 2>/dev/null || true
  [[ -n "$SERVER_PID" ]] && kill "$SERVER_PID" 2>/dev/null || true
  sleep 2
  [[ -n "$SIDECAR_PID" ]] && kill -9 "$SIDECAR_PID" 2>/dev/null || true
  [[ -n "$SERVER_PID" ]] && kill -9 "$SERVER_PID" 2>/dev/null || true
  [[ -n "$SAMPLER_PID" ]] && kill "$SAMPLER_PID" 2>/dev/null || true
  touch "$RUN/sampling.stop"
  [[ "$LOCKED" == 1 ]] && exec 9>&-
}
trap cleanup EXIT

fail() { echo "DRYRUN_FAIL: $*"; echo "DRYRUN_EXIT=1"; exit 1; }

# ---- lease -----------------------------------------------------------------
exec 9>"$LOCK"
if ! flock -n 9; then
  echo "DRYRUN_FAIL: gpu7 lease is held by another process"
  echo "DRYRUN_EXIT=3"; exit 3
fi
LOCKED=1
HOLDER=$$
cat > "$RUN/lease.json" <<EOF
{"schema":"d3b_dryrun_lease/v1","host":"$(hostname)","card_index":$GPU_INDEX,
 "gpu_uuid":"$GPU_UUID","lock_path":"$LOCK","holder_pid":$HOLDER,
 "acquired_utc":"$(date -u +%Y-%m-%dT%H:%M:%SZ)"}
EOF
echo "LEASE_OK $RUN/lease.json holder=$HOLDER"

# ---- card preflight --------------------------------------------------------
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total,utilization.gpu,driver_version \
  --format=csv,noheader -i "$GPU_INDEX" | tee "$RUN/card-before.txt"
USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$GPU_INDEX")
[[ "$USED" -le 200 ]] || fail "card $GPU_INDEX is not empty (${USED} MiB)"
nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader \
  > "$RUN/co-tenants-before.txt"
cat "$RUN/co-tenants-before.txt"
if grep -q "$GPU_UUID" "$RUN/co-tenants-before.txt"; then
  fail "another compute process already uses $GPU_UUID"
fi

# ---- pins ------------------------------------------------------------------
echo "== pins =="
sha256sum "$LLAMA" "$GGUF" "$P4" "$CAMPAIGN" | tee "$RUN/pins.sha256"
[[ "$(sha256sum "$LLAMA" | cut -d' ' -f1)" == 1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609 ]] || fail "llama-server pin mismatch"
[[ "$(sha256sum "$GGUF" | cut -d' ' -f1)" == 2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75 ]] || fail "GGUF pin mismatch"
"$LLAMA" --version 2>&1 | head -2 | tee "$RUN/llama-version.txt"

# ---- code checkout ---------------------------------------------------------
# A read-only archive of the commit the Gemma pilot already checked out; no network.
if [[ ! -f "$RUN/repo/r1/c3/serve.py" ]]; then
  git -C "$STAGE_REPO" archive "$COMMIT" | tar -x -C "$RUN/repo" || fail "repo archive failed"
fi
[[ "$(git -C "$STAGE_REPO" rev-parse HEAD)" == "$COMMIT" ]] || fail "staging repo is not at $COMMIT"
echo "CHECKOUT_OK $RUN/repo commit=$COMMIT"

# ---- fake pin (no frozen A5 artifact exists before the arms freeze) --------
PYTHONPATH="$RUN/repo" "$P4" - "$RUN/fake" <<'PY' | tee "$RUN/fake-pin.out"
import json, sys
from pathlib import Path
from r1.c3.serve import Pin, write_fake_pin
d = Path(sys.argv[1])
pin = write_fake_pin(d, name="A5")
want = [0.10, 0.00, 0.00, 0.05, 0.10, 0.15, 0.20, 0.20, 0.10, 0.05, 0.03, 0.02]
(d / "fixed.json").write_text(json.dumps({"default": want}))
(d / "expected-digest.txt").write_text(Pin.load(pin).digest + "\n")
print(json.dumps({"pin": str(pin), "digest": Pin.load(pin).digest, "fake": True}, sort_keys=True))
PY
EXPECTED_DIGEST=$(cat "$RUN/fake/expected-digest.txt")
echo "EXPECTED_DIGEST=$EXPECTED_DIGEST"

# ---- VRAM sampler ----------------------------------------------------------
rm -f "$RUN/sampling.stop"
(
  while [[ ! -f "$RUN/sampling.stop" ]]; do
    nvidia-smi --query-gpu=timestamp,memory.used,memory.total,utilization.gpu \
      --format=csv,noheader,nounits -i "$GPU_INDEX" >> "$RUN/vram-gpu.csv"
    nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader,nounits \
      >> "$RUN/vram-pids.csv"
    sleep 1
  done
) &
SAMPLER_PID=$!

# ---- proposer --------------------------------------------------------------
echo "SERVER_START $(date -u +%Y-%m-%dT%H:%M:%SZ)"
"$LLAMA" -m "$GGUF" --host 127.0.0.1 --port "$SERVER_PORT" -ngl 999 -c 32768 -np 1 \
  --jinja --chat-template-kwargs '{"enable_thinking":false}' \
  --cache-type-k q8_0 --cache-type-v q8_0 --no-webui \
  > "$RUN/logs/llama-server.log" 2>&1 &
SERVER_PID=$!
echo "SERVER_PID=$SERVER_PID"
for i in $(seq 1 240); do
  if python3 - "$SERVER_PORT" >/dev/null 2>&1 <<'PY'
import json, sys, urllib.request
urllib.request.urlopen(f"http://127.0.0.1:{sys.argv[1]}/health", timeout=2).read()
PY
  then break; fi
  kill -0 "$SERVER_PID" 2>/dev/null || fail "llama-server exited before /health"
  sleep 1
done
python3 - "$SERVER_PORT" "$RUN/server-health.json" <<'PY'
import json, sys, urllib.request
body = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{sys.argv[1]}/health", timeout=5).read())
open(sys.argv[2], "w").write(json.dumps(body, indent=1, sort_keys=True) + "\n")
print(json.dumps(body, sort_keys=True))
PY
echo "SERVER_HEALTH_OK $(date -u +%Y-%m-%dT%H:%M:%SZ)"
cat "$RUN/server-health.json"
[[ "$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["status"])' "$RUN/server-health.json")" == ok ]] || fail "server health not ok"

# ---- sidecar (P.4 venv, fake loader) --------------------------------------
echo "SIDECAR_START $(date -u +%Y-%m-%dT%H:%M:%SZ)"
(
  cd "$RUN/repo" || exit 1
  PYTHONPATH="$RUN/repo" "$P4" -m r1.c3.serve --pin "$RUN/fake/A5_pin.json" \
    --port "$SIDECAR_PORT" --fake "$RUN/fake/fixed.json" --ready-file "$RUN/sidecar.ready" \
    > "$RUN/logs/sidecar.log" 2>&1
) &
SIDECAR_PID=$!
echo "SIDECAR_PID=$SIDECAR_PID"
for i in $(seq 1 120); do
  if python3 - "$SIDECAR_PORT" >/dev/null 2>&1 <<'PY'
import sys, urllib.request
urllib.request.urlopen(f"http://127.0.0.1:{sys.argv[1]}/health", timeout=2).read()
PY
  then break; fi
  kill -0 "$SIDECAR_PID" 2>/dev/null || fail "sidecar exited before /health"
  sleep 1
done
python3 - "$SIDECAR_PORT" "$RUN/sidecar-health.json" <<'PY'
import json, sys, urllib.request
body = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{sys.argv[1]}/health", timeout=5).read())
open(sys.argv[2], "w").write(json.dumps(body, indent=1, sort_keys=True) + "\n")
print(json.dumps(body, sort_keys=True))
PY
echo "SIDECAR_HEALTH $(date -u +%Y-%m-%dT%H:%M:%SZ)"
OBSERVED=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["digest"])' "$RUN/sidecar-health.json")
[[ "$OBSERVED" == "$EXPECTED_DIGEST" ]] || fail "sidecar digest $OBSERVED != pin $EXPECTED_DIGEST"
echo "SIDECAR_HEALTH_OK digest=$OBSERVED"

# ---- process ownership -----------------------------------------------------
{
  echo "host=$(hostname) server_pid=$SERVER_PID sidecar_pid=$SIDECAR_PID"
  echo "-- server on card (nvidia-smi) --"
  nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader |
    awk -v u="$GPU_UUID" -v p="$SERVER_PID" 'index($0,u) && index($0,p)'
  echo "-- sidecar has no CUDA context (fake loader) --"
  nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader |
    awk -v p="$SIDECAR_PID" 'index($0,p)'
  echo "-- /proc identity --"
  for p in "$SERVER_PID" "$SIDECAR_PID"; do
    echo "pid=$p cmd=$(tr '\0' ' ' < /proc/$p/cmdline | head -c 300)"
    echo "pid=$p pidns=$(readlink /proc/$p/ns/pid)"
  done
} | tee "$RUN/process-ownership.txt"

# ---- campaign-venv health/digest + one fake forecast ----------------------
echo "== campaign venv: health + SidecarPrior forecast =="
(
  cd "$RUN/repo" || exit 1
  AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$RUN/repo:$AUDIT_SHIM" "$CAMPAIGN" - \
    "$SIDECAR_PORT" "$EXPECTED_DIGEST" > "$RUN/campaign-forecast.json" 2>"$RUN/campaign-forecast.err" <<'PY'
import json, sys
from r1.c3.prior_model import FixedPrior, SidecarPrior
a1 = [0.3, 0.02, 0.03, 0.08, 0.15, 0.17, 0.1, 0.06, 0.05, 0.02, 0.01, 0.01]
url = f"http://127.0.0.1:{sys.argv[1]}"
prior = SidecarPrior(url, FixedPrior(a1, "A1"), expected_digest=sys.argv[2])
f = prior.forecast({"node": "digits_mlp", "features": {"key_code": 1.0, "budget_index": 3.0}})
print(json.dumps({"probs": f.probs, "fallback": f.fallback, "digest": f.digest,
                  "version": f.version, "llm_calls": f.llm_calls,
                  "sidecar_compute_s": f.info.get("sidecar_compute_s")}, sort_keys=True))
PY
)
rc=$?
cat "$RUN/campaign-forecast.json" 2>/dev/null
cat "$RUN/campaign-forecast.err" 2>/dev/null
[[ $rc -eq 0 ]] || fail "campaign-venv SidecarPrior forecast failed (rc=$rc)"
python3 - "$RUN/campaign-forecast.json" "$EXPECTED_DIGEST" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
assert d["fallback"] is None, d
assert d["digest"] == sys.argv[2], d
assert d["llm_calls"] == 0, d
assert len(d["probs"]) == 12 and abs(sum(d["probs"]) - 1) < 1e-9, d
print("CAMPAIGN_FORECAST_OK")
PY

# ---- environment checks ----------------------------------------------------
echo "== P.4 environment =="
PYTHONPATH="$RUN/repo" "$P4" - > "$RUN/env/p4.txt" 2>&1 <<'PY'
import importlib, json, sys
out = {"python": sys.version, "executable": sys.executable}
for m in ("torch", "transformers", "peft", "accelerate", "tokenizers", "safetensors", "numpy", "scipy", "sklearn", "lightgbm"):
    try:
        x = importlib.import_module(m)
        out[m] = getattr(x, "__version__", "?")
    except Exception as e:  # noqa: BLE001
        out[m] = f"FAIL {e!r}"
import torch
out["cuda_available"] = bool(torch.cuda.is_available())
out["torch_cuda_version"] = getattr(torch.version, "cuda", None)
from r1.c3.serve import Sidecar, TorchLoraLoader
out["serve"] = "OK"
out["torch_lora_loader"] = True
print(json.dumps(out, indent=1, sort_keys=True))
PY
rc=$?; cat "$RUN/env/p4.txt"; [[ $rc -eq 0 ]] || fail "P.4 environment import failed"

echo "== campaign environment =="
(
  cd "$RUN/repo" || exit 1
  AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$RUN/repo:$AUDIT_SHIM" "$CAMPAIGN" - > "$RUN/env/campaign.txt" 2>&1 <<'PY'
import importlib, json, sys
out = {"python": sys.version, "executable": sys.executable}
for m in ("numpy", "scipy", "sklearn", "pandas"):
    try:
        x = importlib.import_module(m)
        out[m] = getattr(x, "__version__", "?")
    except Exception as e:  # noqa: BLE001
        out[m] = f"FAIL {e!r}"
for mod in ("r1.c3.d3.campaign_chunk", "r1.c3.d3.learned", "r1.c3.d3.adapter"):
    try:
        importlib.import_module(mod)
        out[mod] = "OK"
    except Exception as e:  # noqa: BLE001
        out[mod] = f"FAIL {e!r}"
try:
    from r1.c3.d3_verify_namespaces import check_verify_namespaces
    out["verify_namespaces"] = check_verify_namespaces()
except Exception as e:  # noqa: BLE001
    out["verify_namespaces"] = f"FAIL {e!r}"
print(json.dumps(out, indent=1, sort_keys=True))
PY
)
rc=$?; cat "$RUN/env/campaign.txt"; [[ $rc -eq 0 ]] || fail "campaign environment import failed"
(
  cd "$RUN/repo" || exit 1
  AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$RUN/repo:$AUDIT_SHIM" "$CAMPAIGN" - > "$RUN/env/campaign-learned.txt" 2>&1 <<'PY'
import importlib, json, sys
out = {}
for m in ("transformers", "tokenizers", "huggingface_hub", "lightgbm", "yaml"):
    try:
        x = importlib.import_module(m)
        out[m] = {"version": getattr(x, "__version__", "?"), "file": getattr(x, "__file__", "?")}
    except Exception as e:  # noqa: BLE001
        out[m] = {"error": repr(e)}
try:
    from r1.c3.train.serialize import pool_tokenizers
    out["pool_tokenizers_offline"] = sorted(pool_tokenizers(local_files_only=True))
except Exception as e:  # noqa: BLE001
    out["pool_tokenizers_offline"] = {"error": repr(e)}
print(json.dumps(out, indent=1, sort_keys=True))
PY
)
rc=$?; cat "$RUN/env/campaign-learned.txt"; [[ $rc -eq 0 ]] || echo "ENV_LEARNED_IMPORT_RC=$rc (findings above)"

# ---- tokenizer snapshot presence (metadata only) --------------------------
echo "== staged tokenizer snapshots ==" | tee "$RUN/tokenizer-snapshots.txt"
for d in "$TOK_CACHE"/models--*; do
  [[ -d "$d" ]] || continue
  echo "$(basename "$d") refs=$(find "$d/refs" -type f 2>/dev/null | wc -l) files=$(find "$d/snapshots" -type f 2>/dev/null | wc -l)" | tee -a "$RUN/tokenizer-snapshots.txt"
done

# ---- teardown --------------------------------------------------------------
echo "SIDECAR_STOP $(date -u +%Y-%m-%dT%H:%M:%SZ)"
kill "$SIDECAR_PID" 2>/dev/null || true
echo "SERVER_STOP $(date -u +%Y-%m-%dT%H:%M:%SZ)"
kill "$SERVER_PID" 2>/dev/null || true
for i in $(seq 1 60); do
  kill -0 "$SERVER_PID" 2>/dev/null || break
  sleep 1
done
kill -9 "$SERVER_PID" 2>/dev/null || true
wait "$SERVER_PID" 2>/dev/null || true
wait "$SIDECAR_PID" 2>/dev/null || true
touch "$RUN/sampling.stop"
sleep 2
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total,utilization.gpu \
  --format=csv,noheader -i "$GPU_INDEX" | tee "$RUN/card-after.txt"
nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader \
  > "$RUN/co-tenants-after.txt"
cat "$RUN/co-tenants-after.txt"

PEAK=$(awk -F, 'BEGIN{m=0} {gsub(/ /,"",$2); if ($2+0>m) m=$2+0} END{print m+0}' "$RUN/vram-gpu.csv" 2>/dev/null)
echo "PEAK_VRAM_MIB=${PEAK:-0}" | tee "$RUN/timings.txt"
grep -E 'DRYRUN_START|SERVER_START|SERVER_HEALTH_OK|SIDECAR_START|SIDECAR_HEALTH |SIDECAR_STOP|SERVER_STOP' "$RUN/logs/dryrun.log" | tee -a "$RUN/timings.txt"
cat > "$RUN/receipt.json" <<EOF
{"schema":"d3b_smoke_rehearsal/v1","label":"ENGINEERING_ONLY","task":"compute/20261208-01",
 "host":"$(hostname)","card_index":$GPU_INDEX,"gpu_uuid":"$GPU_UUID","lease":"$RUN/lease.json",
 "commit":"$COMMIT","server_pin":"1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609",
 "gguf_pin":"2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75",
 "sidecar_pin":"fake (torch loader pending the frozen A5 artifact)",
 "sidecar_digest":"$EXPECTED_DIGEST","peak_vram_mib":${PEAK:-0},
 "result":"REHEARSAL_DONE"}
EOF
echo "RECEIPT $RUN/receipt.json"
echo "DRYRUN_EXIT=0"
echo "DRYRUN_END $(date -u +%Y-%m-%dT%H:%M:%SZ)"
