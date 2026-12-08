#!/usr/bin/env bash
# compute/20261208-01 (admitted 8 Dec 03:00): four-arm A5-family dev-only replay
# measurement on Ada.  Clean checkout of 28fc6676; feature-only dev prompts;
# no test proposal, label, ledger or table is read by the GPU step.
#
# Attempt c (PATH fix for uv): the attempt-b driver was refused by the predictor
# with `STOP: [Errno 2] No such file or directory: 'uv'` before any attempt
# directory was created (the freeze check runs before the lease); `uv` is at
# /home/zli538/.local/bin.  This driver exports that directory, reuses the
# staged, hash-verified dev projections and records a fail-closed status.
set -uo pipefail

BASE=/data1/zli538/paperb_d3b_dev_replay_20261208
RUN=${1:-$BASE/run-20261208c}
CODE=$BASE/code-28fc6676
PHASE2=/data1/zli538/paperb_p4_phase2_20261206
STAGE=$PHASE2/trackp-p4-p2-a5-dev-replay-20261208
ASSETS=$PHASE2/assets
HARNESS=/data1/zli538/paperb_p4_20261127/harness
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
COMMIT=28fc6676b8540e99f67d72a58b94400353be1fd5
CALLER=a951e25c430c5626786829f87417dbf76c32fe60
HARNESS_PIN=897d83c8efa364ec2fdd37288241cc42e01d7274
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
ARMS=(A5 A5-kev-0.8b A5-qwen3.5-0.8b-base A5-qwen3.5-4b-base)
U1=GPU-9be33fd1-8eeb-497d-772a-87362d6720be   # card 0
U2=GPU-aa340032-6f94-9783-8f3d-50a15da47a6f   # card 1
U3=GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154   # card 2
U4=GPU-5d61f1bc-1a65-f322-6feb-3aeaf6051f94   # card 3
declare -A UUID=( [A5]=$U1 [A5-kev-0.8b]=$U2 [A5-qwen3.5-0.8b-base]=$U3 [A5-qwen3.5-4b-base]=$U4 )
declare -A CARD=( [A5]=0 [A5-kev-0.8b]=1 [A5-qwen3.5-0.8b-base]=2 [A5-qwen3.5-4b-base]=3 )

mkdir -p "$RUN/logs"
exec > >(tee -a "$RUN/logs/driver.log") 2>&1
status() { printf '%s\n' "$*" > "$RUN/status"; }
status "RUNNING $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "DEVREPLAY_START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) user=$(id -un) run=$RUN"

export PATH=/home/zli538/.local/bin:$PATH
echo "TOOL uv=$(command -v uv) version=$(uv --version 2>&1)"
export AR_HARNESS_ROOT="$HARNESS"
export HF_HOME="$ASSETS/hf"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1

fail=0
# ---- preflight -------------------------------------------------------------
head=$(git -C "$CODE" rev-parse HEAD 2>/dev/null) || head=""
[[ "$head" == "$COMMIT" ]] || { echo "DEVREPLAY_FAIL HEAD=$head"; fail=1; }
[[ -z "$(git -C "$CODE" status --porcelain --untracked-files=no 2>/dev/null)" ]] || { echo "DEVREPLAY_FAIL code dirty"; fail=1; }
[[ "$(git -C "$HARNESS" rev-parse HEAD 2>/dev/null)" == "$HARNESS_PIN" ]] || { echo "DEVREPLAY_FAIL harness pin"; fail=1; }
[[ -z "$(git -C "$HARNESS" status --porcelain 2>/dev/null)" ]] || { echo "DEVREPLAY_FAIL harness dirty"; fail=1; }
for name in r1/c3/arms.py r1/c3/arms_freeze.py r1/c3/dataset.py r1/c3/features.py \
            r1/c3/gate_input_builder.py r1/c3/labels.py r1/c3/train/metrics.py \
            r1/c3/train/model.py r1/c3/train/registry.yaml r1/c3/train/run.py \
            r1/c3/train/serialize.py r1/c3/train/serialize_t1.py r1/c3/train/sft.py \
            r1/c3/train/sft_data.py r1/c3/train/types.py \
            r1/scripts/configs/trackp_ada_v1.json r1/scripts/trackp.py; do
  if ! git -C "$CODE" show "$CALLER:$name" 2>/dev/null | cmp -s - "$CODE/$name"; then
    echo "DEVREPLAY_FAIL identity $name"; fail=1
  fi
done
for arm in "${ARMS[@]}"; do
  p="$STAGE/prompts/$arm.json"
  [[ -s "$p" ]] || { echo "DEVREPLAY_FAIL missing projection $arm"; fail=1; }
done
for arm in "${ARMS[@]}"; do
  uuid=${UUID[$arm]}
  used=$(nvidia-smi -i "$uuid" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null)
  apps=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader 2>/dev/null | grep -c "$uuid" || true)
  echo "PREFLIGHT $arm card=${CARD[$arm]} uuid=$uuid mem_used_mib=${used:-?} apps=$apps"
  { [[ "${used:-99999}" -le 200 ]] && [[ "$apps" -eq 0 ]]; } || { echo "DEVREPLAY_FAIL card $uuid busy"; fail=1; }
done
if [[ $fail -ne 0 ]]; then
  status "EXIT=3 PREFLIGHT $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "DEVREPLAY_EXIT=3"
  exit 3
fi
echo "PREFLIGHT_OK $(date -u +%Y-%m-%dT%H:%M:%SZ)"

# ---- predict (four arms, one idle card each) -------------------------------
pids=()
for arm in "${ARMS[@]}"; do
  digest=$(sha256sum "$STAGE/prompts/$arm.json" | cut -d' ' -f1)
  echo "PREDICT_START $arm card=${CARD[$arm]} uuid=${UUID[$arm]} dev_prompts_sha256=$digest $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  CUDA_VISIBLE_DEVICES="${UUID[$arm]}" "$PY" -IB "$ENTRY" predict --arm "$arm" --attempt 1 \
    --assets "$ASSETS" --harness "$HARNESS" --dev-replay-only \
    --dev-prompts-sha256 "$digest" \
    > "$RUN/logs/predict-$arm.json" 2> "$RUN/logs/predict-$arm.err" &
  echo "$!" > "$RUN/logs/pid-$arm.txt"
  pids+=("$!:$arm")
done

for pair in "${pids[@]}"; do
  pid=${pair%%:*}; arm=${pair#*:}
  if wait "$pid"; then
    echo "PREDICT_OK $arm $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    cat "$RUN/logs/predict-$arm.json"
  else
    rc=$?; fail=1
    echo "PREDICT_FAIL $arm rc=$rc"
    tail -20 "$RUN/logs/predict-$arm.err"
  fi
done

# ---- summary ---------------------------------------------------------------
"$PY" - "$RUN" "$CODE" "$STAGE" "${ARMS[@]}" > "$RUN/measurement.json" <<'PY'
import hashlib, json, sys
from pathlib import Path
run, code, stage = map(Path, sys.argv[1:4])
arms = sys.argv[4:]
out = {"schema": "d3b_dev_replay_measurement_summary/v1", "arms": {},
       "code_commit": None, "run_id": "trackp-p4-p2-a5-dev-replay-20261208"}
try:
    import subprocess
    out["code_commit"] = subprocess.check_output(["git", "-C", str(code), "rev-parse", "HEAD"], text=True).strip()
except Exception as exc:
    out["code_error"] = repr(exc)
ok = True
for arm in arms:
    entry = {"arm": arm, "predict_rc": None}
    pred = run / "logs" / f"predict-{arm}.json"
    err = run / "logs" / f"predict-{arm}.err"
    proj = stage / "prompts" / f"{arm}.json"
    if proj.is_file():
        entry["dev_prompts_sha256"] = hashlib.sha256(proj.read_bytes()).hexdigest()
    complete = stage / arm / "attempt-01" / "complete.json"
    if complete.is_file():
        raw = complete.read_bytes()
        entry["complete_sha256"] = hashlib.sha256(raw).hexdigest()
        try:
            c = json.loads(raw)
            entry.update({
                "n_compared": c.get("n_compared"),
                "max_abs_error": c.get("max_abs_error"),
                "dev_prompt_sha256": c.get("dev_prompt_sha256"),
                "absolute_tolerance": c.get("absolute_tolerance"),
                "within_ceiling": c.get("within_ceiling"),
                "batch_size": c.get("batch_size"),
                "held_device_hours": c.get("held_device_hours"),
                "gpu_uuid": (c.get("device") or {}).get("uuid"),
                "gpu_index": (c.get("device") or {}).get("index"),
                "stop": c.get("stop"),
                "stop_class": c.get("stop_class"),
                "start_utc": c.get("start_utc"),
                "end_utc": c.get("end_utc"),
            })
        except Exception as exc:
            entry["complete_error"] = repr(exc)
            ok = False
    else:
        entry["complete"] = "missing"
        ok = False
    if pred.is_file() and pred.stat().st_size:
        try:
            entry["result"] = json.loads(pred.read_text())
            entry["predict_rc"] = 0
        except Exception as exc:
            entry["result_error"] = repr(exc)
    else:
        entry["predict_rc"] = 1
    if err.is_file() and err.stat().st_size:
        entry["stderr_tail"] = err.read_text()[-2000:]
    if entry.get("predict_rc") != 0 or entry.get("stop") is not None:
        ok = False
    if entry.get("max_abs_error") is not None and entry["max_abs_error"] > 1e-3:
        ok = False
    out["arms"][arm] = entry
out["all_arms_pass"] = bool(ok)
print(json.dumps(out, indent=1, sort_keys=True))
PY
sumrc=$?
[ $sumrc -eq 0 ] || fail=1
cat "$RUN/measurement.json"

if [[ $fail -eq 0 ]]; then
  status "EXIT=0 $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "DEVREPLAY_EXIT=0"
else
  status "EXIT=1 $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "DEVREPLAY_EXIT=1"
fi
echo "DEVREPLAY_END $(date -u +%Y-%m-%dT%H:%M:%SZ)"
exit $fail
