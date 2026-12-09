#!/usr/bin/env bash
# C3 driver: one real worker per roster node, in the generated env -i allowlist.
# Run this by executing the C5-generated supervisor_env.sh with its final
# `bash <wrapper>` replaced by `bash run_c3_all.sh <fresh-root>`, so the
# environment is byte-for-byte the launcher's allowlist (the only additions are
# the wrapper's own PATH/PYTHONPATH/HF_*/AR_HARNESS_ROOT exports inside the
# per-node check).  CPU only; no campaign, no GPU lease, no label/test read.
set -uo pipefail
ROOT=${1:?usage: run_c3_all.sh FRESH_OUTPUT_DIR}
if [ -e "$ROOT" ]; then echo "STOP: refusing an existing output dir $ROOT" >&2; exit 77; fi
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
NODES=(digits_mlp openml_breast_w openml_climate openml_credit_approval openml_ionosphere openml_sonar tabular_mlp)
mkdir -p "$ROOT/results" "$ROOT/cache/torch"
env | cut -d= -f1 | sort > "$ROOT/env-names.txt"
[ -n "${CUDA_VISIBLE_DEVICES:-}" ] || { echo "STOP: CUDA_VISIBLE_DEVICES is not set" >&2; exit 70; }

FAIL=0
for node in "${NODES[@]}"; do
  out="$ROOT/results/$node"
  taskset -c 64-79 bash "$SCRIPT_DIR/c3_worker_check.sh" "$out" "$node" \
    > "$out.console.log" 2>&1
  rc=$?
  [ "$rc" = "0" ] || FAIL=1
  printf 'C3_NODE node=%s rc=%s\n' "$node" "$rc" | tee -a "$ROOT/c3-summary.txt"
done
python3 - "$ROOT" "$FAIL" <<'PY'
import json, sys
root, fail = sys.argv[1], int(sys.argv[2])
summary = {"schema": "r1_d3b_c3_conditions/v1", "nodes": [], "failed": bool(fail),
           "cuda_visible_devices": __import__("os").environ.get("CUDA_VISIBLE_DEVICES", "")}
import pathlib
for path in sorted(pathlib.Path(root, "results").glob("*/c3-result.json")):
    summary["nodes"].append(json.loads(path.read_text()))
pathlib.Path(root, "c3-summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
print(json.dumps({"failed": summary["failed"], "nodes": [n["node"] + ":" + str(n["success"]) for n in summary["nodes"]]}))
PY
[ "$FAIL" = "0" ] || { echo "C3_FAIL: at least one node did not pass" >&2; exit 1; }
echo "C3_ALL_PASS"
