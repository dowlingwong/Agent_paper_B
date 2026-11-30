#!/bin/sh
# Read-only reproduction of the seal and journal checks for compute/20261130-11.
# Run on deepthought (or any host that can see the /ceph paths); no writes.
set -eu
SEAL=/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01
LIVE=/ceph/dwong/paperc_measure_a/20261130T0925Z-a01/out
SCRATCH=/tmp/paperc_measure_a_20261130T0925Z-a01
V=/ceph/dwong/r1_prepare_20261025/venv

cd "$SEAL"
cat SEAL_STATUS.json
cat run.status
sha256sum -c SHA256SUMS.txt
find . -type f -printf '%TY-%Tm-%TdT%TH:%TM:%TS %p\n' | sort | tail -8
cat out/STOP.json

# Tree digests (same function as captures/journal_analysis.txt)
python3 - "$LIVE" "$SEAL/out" "$SCRATCH" <<'PY'
import hashlib, os, sys
def digest(root):
    h = hashlib.sha256()
    for dp, dn, fn in os.walk(root):
        dn.sort()
        for n in sorted(fn):
            p = os.path.join(dp, n)
            h.update(os.path.relpath(p, root).encode() + b"\0")
            with open(p, "rb") as fh:
                for b in iter(lambda: fh.read(1 << 20), b""):
                    h.update(b)
            h.update(b"\0")
    return h.hexdigest()
for root in sys.argv[1:]:
    print(root, digest(root))
PY

# Journal rows and per-config walls
python3 - "$SEAL" <<'PY'
import glob, json, statistics, sys
rows = [json.loads(line) for j in sorted(glob.glob(sys.argv[1] + "/out/workers/*.jsonl")) for line in open(j)]
print("journals", len(glob.glob(sys.argv[1] + "/out/workers/*.jsonl")), "rows", len(rows),
      "failed", sum(not r["success"] for r in rows))
print("failures", [(r["seed"], r["config"], r["wall_seconds"], r["failure"]) for r in rows if not r["success"]])
w = [r["wall_seconds"] for r in rows if r["success"]]
print("ok walls n=%d min=%.4f median=%.4f max=%.4f" % (len(w), min(w), statistics.median(w), max(w)))
for f in sorted(glob.glob(sys.argv[1] + "/out/workers/*16381fb9*.jsonl")):
    print(f, [(r["seed"], round(r["wall_seconds"], 2)) for r in map(json.loads, open(f))])
PY

# The default and capped BLAS/OpenMP pools
for envs in "" "OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1"; do
  echo "# thread pools: ${envs:-default}"
  env $envs "$V/bin/python3" - <<'PY'
import numpy, sklearn
from sklearn.neural_network import MLPClassifier
from threadpoolctl import threadpool_info
print([(d.get("internal_api"), d.get("num_threads")) for d in threadpool_info()])
PY
done

echo "# processes / tmux"
pgrep -u dwong -af 'paperc_measure|incumbent_audits|train.py' || true
tmux ls 2>&1 || true
