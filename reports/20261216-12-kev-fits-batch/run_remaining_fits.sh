#!/bin/bash
set -u
BASE=/home/dowling/r1_tracks/pbc-20261216-12-kev-fold-fit
SRC=$BASE/src
INPUTS=$BASE/inputs/kev_fold_inputs_v1_attempt-04
SCRIPT=$BASE/kev_fold_fit.py
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=8
export MKL_NUM_THREADS=8
export NUMEXPR_NUM_THREADS=8
export TOKENIZERS_PARALLELISM=false
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTHONPATH="$SRC"
BATCH_STATUS=$BASE/BATCH_STATUS_remaining26.json
BATCH_LOG=$BASE/batch_remaining26.log
STOP_FILE=$BASE/BATCH_STOP_remaining26.txt
GPU_BUDGET_S=72000
cd "$BASE" || exit 97

log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$BATCH_LOG"; }

log "batch start host=$(hostname) pid=$$ src_head=$(git -C "$SRC" rev-parse HEAD) src_status=$(git -C "$SRC" status --porcelain | wc -l) script_sha=$(sha256sum "$SCRIPT" | awk '{print $1}') manifest_sha=$(sha256sum "$INPUTS/fold_inputs_manifest.json" | awk '{print $1}')"
if [ "$(git -C "$SRC" rev-parse HEAD)" != "e41a7e30f0d125fbfb6da0b438b1da73b7b80b3f" ] || [ -n "$(git -C "$SRC" status --porcelain)" ]; then
  echo "STOP: source checkout not clean at e41a7e30f" | tee -a "$STOP_FILE" "$BATCH_LOG"; exit 1
fi
if [ "$(sha256sum "$SCRIPT" | awk '{print $1}')" != "1f4b16381590adc7f1fdff54e473241a47dca5420e850e0a50103c47c11caa0b" ]; then
  echo "STOP: kev_fold_fit.py sha256 mismatch" | tee -a "$STOP_FILE" "$BATCH_LOG"; exit 1
fi
if [ "$(sha256sum "$INPUTS/fold_inputs_manifest.json" | awk '{print $1}')" != "244b37ed2231990960ba804a8e4e6d7b355d3d581d52bcbbcc1d002fc892ee86" ]; then
  echo "STOP: fold_inputs_manifest.json sha256 mismatch" | tee -a "$STOP_FILE" "$BATCH_LOG"; exit 1
fi

# check all 26 target directories do not already exist
for fold in 0 1 2; do
  for lrtag in 1e-5 3e-5 1e-4; do
    for seed in 0 1 2; do
      if [ "$fold" = "0" ] && [ "$lrtag" = "1e-5" ] && [ "$seed" = "0" ]; then continue; fi
      OUT=$BASE/runs/pbc-20261216-12-kev-fit-f${fold}-${lrtag}-s${seed}-attempt01
      if [ -e "$OUT" ]; then
        echo "STOP: target output already exists: $OUT" | tee -a "$STOP_FILE" "$BATCH_LOG"; exit 1
      fi
    done
  done
done

gpu_used_s() {
  "$PY" - "$BASE" <<'PYEOF'
import json,sys,datetime
p="/home/dowling/r1_trackp/runs/gpu_lease_log.jsonl"
starts={}; total=0.0
def ts(s): return datetime.datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
try:
    for line in open(p):
        try: e=json.loads(line)
        except Exception: continue
        j=e.get("job","")
        if not j.startswith("kev-fold-fit"): continue
        key=(j,e.get("pid"))
        if e.get("event")=="start": starts[key]=ts(e["utc"])
        elif e.get("event")=="end" and key in starts: total += (ts(e["utc"])-starts.pop(key)).total_seconds()
except FileNotFoundError:
    pass
print(int(total))
PYEOF
}

DONE=0
SKIP_FIRST=0
for fold in 0 1 2; do
  for lrtag in 1e-5 3e-5 1e-4; do
    case "$lrtag" in
      1e-5) LR=1e-5 ;;
      3e-5) LR=3e-5 ;;
      1e-4) LR=1e-4 ;;
    esac
    for seed in 0 1 2; do
      if [ "$fold" = "0" ] && [ "$lrtag" = "1e-5" ] && [ "$seed" = "0" ]; then continue; fi
      label="f${fold}_lr${lrtag}_s${seed}"
      OUT=$BASE/runs/pbc-20261216-12-kev-fit-f${fold}-${lrtag}-s${seed}-attempt01
      used=$(gpu_used_s)
      if [ "$used" -ge $((GPU_BUDGET_S - 2700)) ]; then
        echo "STOP: 20 GPU-h budget guard before $label: used=${used}s" | tee -a "$STOP_FILE" "$BATCH_LOG"; exit 1
      fi
      {
        echo "host=$(hostname)"
        echo "start_utc=$(date -u +%FT%TZ)"
        echo "label=$label"
        echo "used_gpu_s_before=$used"
        echo "src_head=$(git -C "$SRC" rev-parse HEAD)"
        echo "src_status_count=$(git -C "$SRC" status --porcelain | wc -l)"
        echo "script_sha256=$(sha256sum "$SCRIPT" | awk '{print $1}')"
        echo "manifest_sha256=$(sha256sum "$INPUTS/fold_inputs_manifest.json" | awk '{print $1}')"
        echo "fold_manifest_sha256=$(sha256sum "$INPUTS/fold-${fold}/manifest.json" | awk '{print $1}')"
        echo "python=$PY"
        "$PY" -c "import sys,torch,transformers,peft; print('python',sys.version.split()[0],'torch',torch.__version__,'transformers',transformers.__version__,'peft',peft.__version__)" 2>&1
        nvidia-smi --query-gpu=index,name,memory.total,memory.used,memory.free,driver_version --format=csv
        echo "lock_held=$(flock -n /home/dowling/r1_locks/gpu0.lock true && echo no || echo yes)"
        echo "other_apps=$(nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader | wc -l)"
      } > "$BASE/before_fit_${label}.txt" 2>&1
      log "start $label used_gpu_s=$used out=$OUT"
      "$PY" -B "$SCRIPT" \
        --src "$SRC" --inputs "$INPUTS" \
        --fold "$fold" --lr "$LR" --seed "$seed" \
        --out "$OUT" \
        --base-model /home/dowling/r1_trackp/models/Qwen__Qwen3.5-4B-Base@1001bb4d826a \
        --adapter /home/dowling/r1_trackp/models/jaredpalmer__kev-4b@591dcb5bd6d0 \
        --gpu 0 --lock-path /home/dowling/r1_locks/gpu0.lock \
        --lease-log /home/dowling/r1_trackp/runs/gpu_lease_log.jsonl \
        --batch-size 8 > "$BASE/run_fit_${label}.log" 2>&1
      rc=$?
      echo "fit_rc=$rc utc=$(date -u +%FT%TZ)" > "$BASE/STATUS_fit_${label}.txt"
      if [ "$rc" -eq 0 ] && [ -d "$OUT" ]; then
        (cd "$OUT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
        sha256sum "$OUT/fit_report.json" "$OUT/heldout_predictions.jsonl" "$OUT/calibration_temperature.json" "$OUT/sanity_checks.json" "$OUT/stage_s/sft_report.json" > "$BASE/SHA256SUMS_fit_${label}.txt" 2>&1
        DONE=$((DONE+1))
        used_after=$(gpu_used_s)
        log "done $label rc=0 used_gpu_s=$used_after fits_done_this_batch=$DONE"
        "$PY" - "$BATCH_STATUS" "$label" "$DONE" "$used_after" <<'PYEOF'
import json,sys,time
p,label,done,used=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
try: d=json.load(open(p))
except Exception: d={"task":"compute/20261216-12","batch":"remaining26","fits_done":0,"labels":[]}
d["fits_done"]=done; d["labels"].append(label); d["used_gpu_s_all_fits"]=used; d["updated_utc"]=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()); d["status"]="running"
json.dump(d,open(p,"w"),indent=1,sort_keys=True)
PYEOF
        if [ "$used_after" -ge "$GPU_BUDGET_S" ]; then
          echo "STOP: 20 GPU-h budget reached after $label: used=${used_after}s" | tee -a "$STOP_FILE" "$BATCH_LOG"; exit 1
        fi
      else
        tail -20 "$BASE/run_fit_${label}.log" > "$STOP_FILE" 2>&1
        echo "STOP: fit $label failed rc=$rc at $(date -u +%FT%TZ)" | tee -a "$STOP_FILE" "$BATCH_LOG"
        exit 1
      fi
    done
  done
done
used_final=$(gpu_used_s)
"$PY" - "$BATCH_STATUS" "$DONE" "$used_final" <<'PYEOF'
import json,sys,time
p,done,used=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
try: d=json.load(open(p))
except Exception: d={"task":"compute/20261216-12","batch":"remaining26","fits_done":0,"labels":[]}
d["fits_done"]=done; d["used_gpu_s_all_fits"]=used; d["status"]="DONE"; d["updated_utc"]=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
json.dump(d,open(p,"w"),indent=1,sort_keys=True)
PYEOF
log "batch DONE fits_done=$DONE used_gpu_s=$used_final"
exit 0
