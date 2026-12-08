#!/usr/bin/env bash
# C3 worker check: one real worker for one roster node under the D.3b wrapper
# environment.  CPU only, no campaign, no label/test read.  The caller supplies
# the env -i allowlist and the taskset affinity; this script sets exactly the
# wrapper's PATH/PYTHONPATH/HF_*/AR_HARNESS_ROOT exports and records rc and
# success only (worker stdout/stderr stay local, as hashes and byte counts).
set -uo pipefail
OUT=${1:?usage: c3_worker_check.sh FRESH_OUTPUT_DIR NODE}
NODE=${2:?usage: c3_worker_check.sh FRESH_OUTPUT_DIR NODE}
if [ -e "$OUT" ]; then echo "STOP: refusing an existing output dir $OUT" >&2; exit 77; fi

HARNESS=/data1/zli538/paperb_d3a_20261129/repo/harness
DATA=/data1/zli538/paperb_d3a_20261129/work/data_cache
SRC=$HARNESS/nodes/$NODE
[ -d "$SRC" ] || { echo "STOP: harness node tree missing: $SRC" >&2; exit 70; }
mkdir -p "$OUT"
cp -a "$SRC" "$OUT/node"
if [ ! -d "$OUT/node/data_cache" ] && [ -d "$DATA/$NODE/data_cache" ]; then
  cp -a "$DATA/$NODE/data_cache" "$OUT/node/data_cache"
fi
case "$NODE" in
  openml_*) [ -d "$OUT/node/data_cache" ] || { echo "STOP: $NODE has no data_cache" >&2; exit 70; } ;;
esac

PY=/data1/zli538/paperb_d3a_20261129/venv/bin/python
export PATH="$(dirname "$PY"):$PATH"
export PYTHONPATH=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada:/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208
export AR_HARNESS_ROOT="$HARNESS"
export HF_HOME=/data1/zli538/paperb_p4_phase2_20261206/assets/hf
unset HF_HUB_CACHE HUGGINGFACE_HUB_CACHE TRANSFORMERS_CACHE
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
unset OMP_NUM_THREADS MKL_NUM_THREADS OPENBLAS_NUM_THREADS NUMEXPR_NUM_THREADS
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR

# C3 requires the launch UUID to be set and never unset, even for a CPU worker.
[ -n "${CUDA_VISIBLE_DEVICES:-}" ] || { echo "STOP: CUDA_VISIBLE_DEVICES is not set" >&2; exit 70; }
python3 - <<'PY' || { echo "STOP: affinity is not the signed 64-79 set" >&2; exit 70; }
import os, sys
sys.exit(0 if os.sched_getaffinity(0) == set(range(64, 80)) else 1)
PY

INTERP=$(command -v python3)
INTERP_VERSION=$("$INTERP" --version 2>&1)
printf '%s\n%s\n' "$INTERP" "$INTERP_VERSION" > "$OUT/interpreter.txt"
printf '%s\n' "$CUDA_VISIBLE_DEVICES" > "$OUT/cuda_visible_devices.txt"

cd "$OUT/node"
START_NS=$(python3 -c 'import time; print(time.time_ns())')
timeout 900 python3 train.py > "$OUT/worker.stdout" 2> "$OUT/worker.stderr"
RC=$?
END_NS=$(python3 -c 'import time; print(time.time_ns())')
WALL=$(python3 -c "print(round(($END_NS-$START_NS)/1e9,3))")
SUCCESS=false
if [ "$RC" = "0" ] && { grep -q '^val_score:' "$OUT/worker.stdout" || grep -q '^STATUS=success$' "$OUT/worker.stdout"; }; then
  SUCCESS=true
fi
python3 - "$OUT" "$NODE" "$RC" "$SUCCESS" "$INTERP" "$INTERP_VERSION" "$WALL" <<'PY'
import hashlib, json, sys
out, node, rc, success, interp, version, wall = sys.argv[1:8]
def digest(name):
    data = open(f"{out}/{name}", "rb").read()
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
record = {
    "schema": "r1_d3b_c3_worker_check/v1",
    "node": node,
    "rc": int(rc),
    "success": success == "true",
    "interpreter": interp,
    "interpreter_version": version,
    "wall_seconds": float(wall),
    "cuda_visible_devices": open(f"{out}/cuda_visible_devices.txt").read().strip(),
    "affinity": "64-79",
    "train_py": digest("node/train.py"),
    "benchmark_py": digest("node/benchmark.py"),
    "data_cache_present": __import__("os").path.isdir(f"{out}/node/data_cache"),
    "worker_stdout": digest("worker.stdout"),
    "worker_stderr": digest("worker.stderr"),
    "note": "worker stdout/stderr stay local; only rc, success, interpreter and hashes are recorded",
}
with open(f"{out}/c3-result.json", "w") as handle:
    json.dump(record, handle, indent=1, sort_keys=True)
    handle.write("\n")
print("C3_RESULT node=%s rc=%d success=%s interpreter=%s version=%r wall=%ss"
      % (node, record["rc"], str(record["success"]).lower(), interp, version, wall))
PY
case "$INTERP" in
  /data1/zli538/paperb_d3a_20261129/venv/bin/python3) ;;
  *) echo "C3_FAIL $NODE interpreter is $INTERP" >&2; exit 1 ;;
esac
[ "$SUCCESS" = "true" ] || { echo "C3_FAIL $NODE rc=$RC success=false" >&2; exit 1; }
echo "C3_PASS $NODE"
