#!/usr/bin/env bash
# W2 engineering check: one real digits_mlp worker with the unmodified train.py
# in the fixed wrapper environment.  CPU only, no campaign, no roster, no GPU,
# no label/test read.  It records rc, success and the interpreter path/version;
# stdout/stderr stay in the scratch directory and only their SHA-256 and byte
# counts are published (the worker stdout may contain a validation metric).
set -uo pipefail
OUT=${1:?usage: w2_worker_check.sh FRESH_OUTPUT_DIR}
if [ -e "$OUT" ]; then echo "STOP: refusing an existing output dir $OUT" >&2; exit 77; fi
mkdir -p "$OUT/node"

SEALED=/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-02
SRC=$SEALED/chunks/01-A3-digits_mlp/campaigns/digits_mlp__s6201/node
[ -r "$SRC/train.py" ] && [ -r "$SRC/benchmark.py" ] || { echo "STOP: sealed node copy missing" >&2; exit 70; }
cp -p "$SRC/train.py" "$SRC/benchmark.py" "$OUT/node/"
cmp -s "$SRC/train.py" "$OUT/node/train.py" || { echo "STOP: train.py copy differs" >&2; exit 70; }
cmp -s "$SRC/benchmark.py" "$OUT/node/benchmark.py" || { echo "STOP: benchmark.py copy differs" >&2; exit 70; }

PY=/data1/zli538/paperb_d3a_20261129/venv/bin/python
export PATH="$(dirname "$PY"):$PATH"
export PYTHONPATH=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada:/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208
export AR_HARNESS_ROOT=/data1/zli538/paperb_d3a_20261129/repo/harness
export HF_HOME=/data1/zli538/paperb_p4_phase2_20261206/assets/hf
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
unset HF_HUB_CACHE HUGGINGFACE_HUB_CACHE TRANSFORMERS_CACHE
unset OMP_NUM_THREADS MKL_NUM_THREADS OPENBLAS_NUM_THREADS NUMEXPR_NUM_THREADS
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
unset CUDA_VISIBLE_DEVICES

INTERP=$(command -v python3)
INTERP_VERSION=$("$INTERP" --version 2>&1)
printf '%s\n%s\n' "$INTERP" "$INTERP_VERSION" > "$OUT/interpreter.txt"

cd "$OUT/node"
START_NS=$(python3 -c 'import time; print(time.time_ns())')
timeout 900 python3 train.py > "$OUT/worker.stdout" 2> "$OUT/worker.stderr"
RC=$?
END_NS=$(python3 -c 'import time; print(time.time_ns())')
WALL=$(python3 -c "print(round(($END_NS-$START_NS)/1e9,3))")
if [ "$RC" = "0" ] && grep -q '^val_score:' "$OUT/worker.stdout"; then SUCCESS=true; else SUCCESS=false; fi
python3 - "$OUT" "$RC" "$SUCCESS" "$INTERP" "$INTERP_VERSION" "$WALL" <<'PY'
import hashlib, json, sys
out, rc, success, interp, version, wall = sys.argv[1:7]
def digest(name):
    data = open(f"{out}/{name}", "rb").read()
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
record = {
    "schema": "r1_d3b_w2_worker_check/v1",
    "rc": int(rc),
    "success": success == "true",
    "interpreter": interp,
    "interpreter_version": version,
    "wall_seconds": float(wall),
    "train_py_sha256": digest("node/train.py")["sha256"],
    "benchmark_py_sha256": digest("node/benchmark.py")["sha256"],
    "worker_stdout": digest("worker.stdout"),
    "worker_stderr": digest("worker.stderr"),
    "note": "stdout/stderr stay local; no metric value is copied into this record",
}
with open(f"{out}/w2-result.json", "w") as handle:
    json.dump(record, handle, indent=1, sort_keys=True)
    handle.write("\n")
print("W2_RESULT rc=%d success=%s interpreter=%s version=%r wall=%ss" % (record["rc"], str(record["success"]).lower(), interp, version, wall))
PY
# The interpreter check must show the campaign venv, not /usr/bin/python3.
case "$INTERP" in
  /data1/zli538/paperb_d3a_20261129/venv/bin/python3) ;;
  *) echo "W2_FAIL interpreter is $INTERP" >&2; exit 1 ;;
esac
[ "$SUCCESS" = "true" ] || { echo "W2_FAIL rc=$RC success=false" >&2; exit 1; }
echo "W2_PASS"
