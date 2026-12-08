#!/usr/bin/env bash
# compute/20261208-01, admitted 8 Dec 05:50 UTC: A5 discover-only -> L1 -> L2 (retry c; PATH fix and complete.json parse).
# One process at a time on Ada card 0, clean checkout 00de608a, dev rows only.
set -uo pipefail

BASE=/data1/zli538/paperb_d3b_dev_replay_20261208
RUN=$BASE/l1l2-20261208c
CODE=$BASE/code-00de608a
PHASE2=/data1/zli538/paperb_p4_phase2_20261206
ASSETS=$PHASE2/assets
HARNESS=/data1/zli538/paperb_p4_20261127/harness
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
COMMIT=00de608ae0afa959506bc2b7cb9f09c1f745b839
HARNESS_PIN=897d83c8efa364ec2fdd37288241cc42e01d7274
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py"
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
DEVP=19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc
REF=10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be
RUNID=trackp-p4-p2-a5-dev-diagnostics-20261208
SWEEP_MATCH=$PHASE2/$RUNID/A5-l1-sweep-c/attempt-01/match.json

mkdir -p "$RUN/logs" "$RUN/legs"
exec > >(tee -a "$RUN/logs/driver.log") 2>&1
status() { printf '%s\n' "$*" > "$RUN/status"; }
status "RUNNING $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "L1L2_START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) user=$(id -un) run=$RUN"

unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
export PATH=/home/zli538/.local/bin:$PATH
export AR_HARNESS_ROOT="$HARNESS"
export HF_HOME="$ASSETS/hf"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export TRITON_PRINT_AUTOTUNING=1

fail=0
# ---- preflight -------------------------------------------------------------
head=$(git -C "$CODE" rev-parse HEAD 2>/dev/null) || head=""
[[ "$head" == "$COMMIT" ]] || { echo "L1L2_FAIL HEAD=$head"; fail=1; }
[[ -z "$(git -C "$CODE" status --porcelain --untracked-files=no 2>/dev/null)" ]] || { echo "L1L2_FAIL code dirty"; fail=1; }
[[ "$(git -C "$HARNESS" rev-parse HEAD 2>/dev/null)" == "$HARNESS_PIN" ]] || { echo "L1L2_FAIL harness pin"; fail=1; }
used=$(nvidia-smi -i "$C0" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null)
apps=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader 2>/dev/null | grep -c "$C0" || true)
echo "PREFLIGHT card0 uuid=$C0 mem_used_mib=${used:-?} apps=$apps head=$head"
{ [[ "${used:-99999}" -le 200 ]] && [[ "$apps" -eq 0 ]]; } || { echo "L1L2_FAIL card busy"; fail=1; }
[[ ! -e "$SWEEP_MATCH" ]] || { echo "L1L2_FAIL stale sweep match"; fail=1; }
if [[ $fail -ne 0 ]]; then
  status "EXIT=3 PREFLIGHT $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "L1L2_EXIT=3"
  exit 3
fi
echo "PREFLIGHT_OK $(date -u +%Y-%m-%dT%H:%M:%SZ)"

# ---- steps -----------------------------------------------------------------
common=(--arm A5 --leg fresh --dev-prompts-sha256 "$DEVP" --reference-logits-sha256 "$REF" --assets "$ASSETS" --harness "$HARNESS")
run_step() {
  local leg=$1 secs=$2; shift 2
  local dir="$RUN/legs/$leg"
  mkdir -p "$dir"
  echo "STEP_START $leg $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  CUDA_VISIBLE_DEVICES="$C0" timeout -s INT -k 60 "$secs" \
    "$PY" -IB "$ENTRY" "${common[@]}" --leg-id "$leg" "$@" \
    >"$dir/stdout.txt" 2>"$dir/stderr.txt"
  local rc=$?
  echo "$rc" > "$dir/rc"
  sha256sum "$dir/stdout.txt" "$dir/stderr.txt" > "$dir/SHA256SUMS"
  echo "STEP_END $leg rc=$rc out_sha=$(sha256sum "$dir/stdout.txt" | cut -d' ' -f1) err_sha=$(sha256sum "$dir/stderr.txt" | cut -d' ' -f1) $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  [[ $rc -eq 0 ]] || fail=1
  return $rc
}

# 1. discovery (no forward)
run_step disc-c 900 --discover-only
if [[ $(cat "$RUN/legs/disc-c/rc") -eq 0 ]]; then
  python3 - "$RUN/legs/disc-c/stdout.txt" <<'PY'
import hashlib, json, sys
payload = json.load(open(sys.argv[1]))
complete = json.load(open(payload["path"]))
assert hashlib.sha256(open(payload["path"], "rb").read()).hexdigest() == payload["complete_sha256"]
kernels = complete["discovery"]["kernels"]
assert len(kernels) == 6, kernels
print("DISCOVERY_OK complete=" + payload["path"] + " sha256=" + payload["complete_sha256"] + " kernels=" + ",".join(sorted(kernels)))
PY
  [[ $? -eq 0 ]] || { echo "L1L2_FAIL discovery"; fail=1; }
else
  fail=1
fi

# 2. L1 batch-0 sweep (only if discovery passed)
if [[ $fail -eq 0 ]]; then
  run_step l1-sweep-c 3600 --batches 0 --sweep one-at-a-time,pairs
  if [[ $(cat "$RUN/legs/l1-sweep-c/rc") -eq 0 ]]; then
    python3 - "$SWEEP_MATCH" "$RUN/legs/l1-sweep-c/l1.json" <<'PY'
import hashlib, json, sys
raw = open(sys.argv[1], "rb").read()
payload = json.loads(raw)
out = {"match_sha256": hashlib.sha256(raw).hexdigest(), "matched": payload.get("match") is not None,
       "tested_batch": payload.get("tested_batch"), "trials": payload.get("trials")}
json.dump(out, open(sys.argv[2], "w"), sort_keys=True, indent=2)
print("L1_RESULT " + json.dumps(out, sort_keys=True))
assert out["matched"] is True, out
PY
    [[ $? -eq 0 ]] || { echo "L1L2_FAIL L1 unmatched"; fail=1; }
  else
    fail=1
  fi
fi

# 3. L2 pinned replay (only if L1 matched)
if [[ $fail -eq 0 ]]; then
  run_step l2-pin-c 1200 --pin "$SWEEP_MATCH" --passes 2
  if [[ $(cat "$RUN/legs/l2-pin-c/rc") -eq 0 ]]; then
    python3 - "$PHASE2/$RUNID/A5-l2-pin-c/attempt-01/complete.json" "$RUN/legs/l2-pin-c/l2.json" <<'PY'
import hashlib, json, sys
raw = open(sys.argv[1], "rb").read()
payload = json.loads(raw)
plt = payload["passes"]
out = {"complete_sha256": hashlib.sha256(raw).hexdigest(),
       "autotune_lines": payload.get("autotune_lines"),
       "passes": [{"pass": p["pass"], "bit_identical_rows": p["bit_identical_rows"],
                   "max_abs_logit_error": p["max_abs_logit_error"],
                   "max_abs_error": p["max_abs_error"],
                   "autotune_lines": p.get("autotune_lines"),
                   "logits_sha256": p["logits_sha256"]} for p in plt]}
json.dump(out, open(sys.argv[2], "w"), sort_keys=True, indent=2)
print("L2_RESULT " + json.dumps(out, sort_keys=True))
assert all(p["bit_identical_rows"] == 371 and p["max_abs_error"] == 0 for p in out["passes"]), out
assert out["autotune_lines"] == 0, out
PY
    [[ $? -eq 0 ]] || { echo "L1L2_FAIL L2"; fail=1; }
  else
    fail=1
  fi
fi

{
  echo "L1L2_SUMMARY $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "commit=$COMMIT harness=$HARNESS_PIN"
  for leg in disc-c l1-sweep-c l2-pin-c; do
    dir="$RUN/legs/$leg"
    echo "--- $leg rc=$(cat "$dir/rc" 2>/dev/null)"
    grep -h '^STOP' "$dir/stderr.txt" 2>/dev/null || true
  done
  cat "$RUN/legs/l1-sweep-c/l1.json" 2>/dev/null || true
  cat "$RUN/legs/l2-pin-c/l2.json" 2>/dev/null || true
} | tee "$RUN/summary.txt"

if [[ $fail -ne 0 ]]; then
  status "EXIT=2 $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "L1L2_EXIT=2"
  exit 2
fi
status "EXIT=0 DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "L1L2_EXIT=0"
