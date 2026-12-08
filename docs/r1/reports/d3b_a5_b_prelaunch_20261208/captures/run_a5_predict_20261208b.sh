#!/usr/bin/env bash
# PREPARED ONLY: do not launch until the coordinator publishes the author re-signed -b note and PLAN row.
# compute/20261208-01 (8 Dec 2026): signed P.4 phase-2 A5-family predict-only run.
# Authority: docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md
# (sha256 <the re-signed -b note sha256>, base main 483a6f42), run_id trackp-p4-p2-a5-predict-20261208-b,
# code eba246c2, inputs 1447c879...
# 13 frozen arms, production mode, one Ada card per process on cards 0-3 only.
# Private predictions stay on Ada; this driver publishes only aggregate receipts.
set -uo pipefail

BASE=/data1/zli538/paperb_d3b_dev_replay_20261208
B=/data1/zli538/paperb_d3b_a5_b_prelaunch_20261208
RUN=$BASE/predict-20261208b
CODE=$B/code-eba246c2
PHASE2=/data1/zli538/paperb_p4_phase2_20261206
REPLAY=$PHASE2/paper
ASSETS=$PHASE2/assets
HARNESS=/data1/zli538/paperb_p4_20261127/harness
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
COMMIT=eba246c2a8788a862f0577f4c9b5ad0622fac1a3
CALLER=a951e25c430c5626786829f87417dbf76c32fe60
HARNESS_PIN=897d83c8efa364ec2fdd37288241cc42e01d7274
RUN_ID=trackp-p4-p2-a5-predict-20261208-b
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
INPUTS_SHA=1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f

declare -A CARD=(
  [0]=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
  [1]=GPU-aa340032-6f94-9783-8f3d-50a15da47a6f
  [2]=GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154
  [3]=GPU-5d61f1bc-1a65-f322-6feb-3aeaf6051f94
)
declare -A LANE=(
  [0]="A5 A5@lono:openml_credit_approval A5@loso:MLAgentBench"
  [1]="A5-kev-0.8b A5@lono:openml_ionosphere A5@loso:MLGym"
  [2]="A5-qwen3.5-0.8b-base A5@lono:openml_sonar A5@lono:tabular_mlp"
  [3]="A5-qwen3.5-4b-base A5@lono:digits_mlp A5@lono:openml_breast_w A5@lono:openml_climate"
)

mkdir -p "$RUN/logs" "$RUN/legs" "$RUN/preflight"
exec > >(tee -a "$RUN/logs/driver.log") 2>&1
status() { printf '%s\n' "$*" > "$RUN/status"; }
status "RUNNING $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "A5PREDICT_START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) user=$(id -un) run=$RUN"

export PATH=/home/zli538/.local/bin:$PATH
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
export AR_HARNESS_ROOT="$HARNESS"
export HF_HOME="$ASSETS/hf"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export TRITON_PRINT_AUTOTUNING=1

fail=0
# ---- preflight -------------------------------------------------------------
head=$(git -C "$CODE" rev-parse HEAD 2>/dev/null) || head=""
[[ "$head" == "$COMMIT" ]] || { echo "A5PREDICT_FAIL HEAD=$head"; fail=1; }
[[ -z "$(git -C "$CODE" status --porcelain --untracked-files=no 2>/dev/null)" ]] || { echo "A5PREDICT_FAIL code dirty"; fail=1; }
[[ "$(git -C "$HARNESS" rev-parse HEAD 2>/dev/null)" == "$HARNESS_PIN" ]] || { echo "A5PREDICT_FAIL harness pin"; fail=1; }
[[ -z "$(git -C "$HARNESS" status --porcelain --untracked-files=no 2>/dev/null)" ]] || { echo "A5PREDICT_FAIL harness dirty"; fail=1; }
[[ "$(git -C "$REPLAY" rev-parse HEAD 2>/dev/null)" == "$CALLER" ]] || { echo "A5PREDICT_FAIL replay root HEAD"; fail=1; }
[[ -z "$(git -C "$REPLAY" status --porcelain --untracked-files=no 2>/dev/null)" ]] || { echo "A5PREDICT_FAIL replay root dirty"; fail=1; }
[[ "$(sha256sum "$CODE/docs/r1/proposals/trackp_p4_predict_only_20261208/INPUTS.json" | cut -d' ' -f1)" == "$INPUTS_SHA" ]] || { echo "A5PREDICT_FAIL INPUTS sha"; fail=1; }
[[ ! -e "$PHASE2/$RUN_ID" ]] || { echo "A5PREDICT_FAIL run root already exists"; fail=1; }
[[ -s "$ASSETS/hf" ]] || true
if [[ $fail -ne 0 ]]; then
  status "EXIT=3 PREFLIGHT $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "A5PREDICT_EXIT=3"
  exit 3
fi
nvidia-smi --query-gpu=index,uuid,memory.used,utilization.gpu --format=csv,noheader > "$RUN/preflight/gpu-start.csv" 2>&1 || true
nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader > "$RUN/preflight/apps-start.csv" 2>&1 || true
for i in 0 1 2 3; do
  used=$(nvidia-smi -i "${CARD[$i]}" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null)
  apps=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader 2>/dev/null | grep -c "${CARD[$i]}" || true)
  echo "PREFLIGHT card$i uuid=${CARD[$i]} mem_used_mib=${used:-?} apps=$apps"
  { [[ "${used:-99999}" -le 200 ]] && [[ "$apps" -eq 0 ]]; } || { echo "A5PREDICT_FAIL card$i busy"; fail=1; }
done
if [[ $fail -ne 0 ]]; then
  status "EXIT=3 PREFLIGHT_CARD $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "A5PREDICT_EXIT=3"
  exit 3
fi
echo "PREFLIGHT_OK $(date -u +%Y-%m-%dT%H:%M:%SZ)"

# Read-only authorization gate from the exact checkout.
( cd "$CODE" && "$PY" -IB "$ENTRY" authorize ) > "$RUN/preflight/authorize.json" 2> "$RUN/preflight/authorize.err"
auth_rc=$?
echo "AUTHORIZE_RC=$auth_rc"
[[ $auth_rc -eq 0 ]] || { status "EXIT=3 AUTHORIZE $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "A5PREDICT_EXIT=3"; exit 3; }

# ---- one process on one leased card ---------------------------------------
run_one() {
  local idx=$1 arm=$2
  local uuid=${CARD[$idx]}
  local dir="$RUN/legs/$idx-${arm//[:\/]/_}"
  mkdir -p "$dir"
  local used apps
  used=$(nvidia-smi -i "$uuid" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null)
  apps=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader 2>/dev/null | grep -c "$uuid" || true)
  echo "STEP_PRECHECK card=$idx arm=$arm mem_used_mib=${used:-?} apps=$apps $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  if [[ "${used:-99999}" -gt 200 || "$apps" -ne 0 ]]; then
    echo "A5PREDICT_FAIL card$idx busy before $arm"
    echo "CARD_BUSY" > "$dir/rc"; return 9
  fi
  nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader > "$dir/card-apps-start.txt" 2>&1 || true
  echo "STEP_START card=$idx arm=$arm $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  ( cd "$CODE" && CUDA_VISIBLE_DEVICES="$uuid" exec "$PY" -IB "$ENTRY" predict --arm "$arm" --attempt 1 \
      --replay-root "$REPLAY" --assets "$ASSETS" --harness "$HARNESS" ) \
      >"$dir/stdout.txt" 2>"$dir/stderr.txt" &
  local pid=$!
  local seen=0 foreign=""
  while kill -0 "$pid" 2>/dev/null; do
    while IFS=, read -r apid auuid _rest; do
      apid=${apid// /}; auuid=${auuid// /}
      if [[ "$apid" == "$pid" ]]; then
        if [[ "$auuid" == "$uuid" ]]; then seen=1; else foreign="$auuid"; fi
      fi
    done < <(nvidia-smi --query-compute-apps=pid,gpu_uuid --format=csv,noheader 2>/dev/null)
    sleep 0.5
  done
  wait "$pid"; local rc=$?
  nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader > "$dir/card-apps-end.txt" 2>&1 || true
  sha256sum "$dir/stdout.txt" "$dir/stderr.txt" > "$dir/SHA256SUMS"
  echo "$rc" > "$dir/rc"
  echo "STEP_END card=$idx arm=$arm rc=$rc gpu_seen=$seen foreign_uuid=${foreign:-none} out_sha=$(sha256sum "$dir/stdout.txt" | cut -d' ' -f1) err_sha=$(sha256sum "$dir/stderr.txt" | cut -d' ' -f1) $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  if [[ -n "$foreign" ]]; then echo "A5PREDICT_FAIL $arm PID on foreign card $foreign"; fail=1; fi
  if [[ "$rc" -eq 0 && "$seen" -ne 1 ]]; then echo "A5PREDICT_FAIL $arm no PID observed on leased card"; fail=1; fi
  [[ $rc -eq 0 ]] || fail=1
  return $rc
}

lane() {
  local idx=$1; shift
  local arm
  for arm in "$@"; do
    run_one "$idx" "$arm"
    local rc=$?
    echo "$arm rc=$rc" >> "$RUN/logs/lane-$idx.status"
    if [[ $rc -ne 0 ]]; then
      echo "LANE_STOP card=$idx arm=$arm rc=$rc $(date -u +%Y-%m-%dT%H:%M:%SZ)"
      return $rc
    fi
  done
  echo "LANE_DONE card=$idx $(date -u +%Y-%m-%dT%H:%M:%SZ)"
}

for idx in 0 1 2 3; do
  read -r -a arms <<< "${LANE[$idx]}"
  lane "$idx" "${arms[@]}" &
  sleep 2
done
wait

# ---- aggregate manifest and seal -------------------------------------------
python3 - "$RUN" "$PHASE2" "$RUN_ID" "$CODE" <<'PY'
import hashlib, json, sys
from pathlib import Path

run, phase2, run_id, code = map(Path, sys.argv[1:5])
root = phase2 / run_id
out = {"schema": "compute_a5_predict_only_manifest_20261208/v1",
       "run_id": str(run_id), "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
       "arms": {}, "verdict": "FAIL"}
ok = True

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

for arm_dir in sorted(root.iterdir()):
    if not arm_dir.is_dir():
        continue
    arm = arm_dir.name
    attempt = arm_dir / "attempt-01"
    cpath = attempt / "complete.json"
    if not cpath.is_file():
        out["arms"][arm] = {"error": "missing complete.json"}
        ok = False
        continue
    c = json.loads(cpath.read_bytes())
    pred = attempt / "predictions.json"
    rec = {
        "complete_sha256": sha(cpath),
        "n_predictions": c.get("n_predictions"),
        "expected_n_predictions": c.get("n_predictions"),
        "predictions_sha256": c.get("predictions_sha256"),
        "predictions_file_sha256": sha(pred) if pred.is_file() else None,
        "dev_replay": c.get("dev_replay"),
        "kernel_replay": c.get("kernel_replay"),
        "lease": c.get("lease"),
        "staged_weights_sha256": c.get("staged_weights_sha256"),
        "run_pin": c.get("run_pin"),
    }
    if arm.startswith("A5-qwen"):
        q = attempt / "qwen-bin-logits.json"
        rec["qwen_bin_logits_sha256"] = c.get("qwen_bin_logits_sha256")
        rec["qwen_bin_logits_file_sha256"] = sha(q) if q.is_file() else None
    if not (rec["predictions_sha256"] and rec["predictions_file_sha256"] == rec["predictions_sha256"]
            and rec["n_predictions"]):
        ok = False
    out["arms"][arm] = rec

out["n_arms"] = len(out["arms"])
out["total_held_device_hours"] = sum(
    (a.get("lease") or {}).get("held_device_hours", 0) or 0 for a in out["arms"].values())
out["verdict"] = "PASS" if ok and out["n_arms"] == 13 else "FAIL"
(run / "run-manifest.json").write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
print("SUMMARY " + json.dumps({k: out[k] for k in ("verdict", "n_arms", "total_held_device_hours")}, sort_keys=True))
raise SystemExit(0 if out["verdict"] == "PASS" else 2)
PY
summary_rc=$?

# Hash the private run tree (never print vectors) and the driver run tree.
( cd "$root" && find . -type f -print0 | sort -z | xargs -0 sha256sum > "$RUN/private-SHA256SUMS" ) 2>/dev/null || true
( cd "$RUN" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS )
nvidia-smi --query-gpu=index,uuid,memory.used,utilization.gpu --format=csv,noheader > "$RUN/preflight/gpu-end.csv" 2>&1 || true
nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader > "$RUN/preflight/apps-end.csv" 2>&1 || true

if [[ $fail -ne 0 || $summary_rc -ne 0 ]]; then
  status "EXIT=2 $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "A5PREDICT_EXIT=2"
  exit 2
fi
status "EXIT=0 DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "A5PREDICT_EXIT=0"
