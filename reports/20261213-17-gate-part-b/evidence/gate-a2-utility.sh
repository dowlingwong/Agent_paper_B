#!/bin/bash
# compute/20261213-17 Part B -- gate step-6 UTILITY, one authorised run.
set -euo pipefail
ROOT=/work/dwong/c3_gate_read_20261212
CHECKOUT="$ROOT/attempt-02/checkout"
ATTEMPT_DIR="$ROOT/attempt-02"
export ROOT CHECKOUT ATTEMPT_DIR
export PY=/work/dwong/arms_t0_20261123/venv/bin/python
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 CUDA_VISIBLE_DEVICES=''
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset PYTHONPATH || true
step() { echo "== $* == $(date -u +%FT%TZ)"; }

cd "$CHECKOUT"
step "utility start host=$(hostname)"
git fetch -q origin main
HEAD=$(git rev-parse HEAD)
MAIN=$(git rev-parse origin/main)
test "$HEAD" = "$MAIN"
echo "HEAD=$HEAD origin/main=$MAIN"
DIRTY=$(git status --porcelain)
if [ -n "$DIRTY" ]; then echo "STOP dirty"; echo "$DIRTY"; exit 1; fi
REL="results/r1/evidence/d3_offline_online_utility"
test ! -e "$REL"
echo "NO_UTILITY_OUTPUT"

TMPDIR=$(mktemp -d "$ATTEMPT_DIR/tmp-utility.XXXXXXXX")
export TMPDIR
set +e
"$PY" -m r1.c3.d3_gate_output utility > "$ATTEMPT_DIR/utility-capture.stdout" 2> "$ATTEMPT_DIR/utility-capture.stderr"
rc=$?
set -e
echo "UTILITY_RC=$rc"
echo "UTILITY_STDERR_LINES=$(wc -l < "$ATTEMPT_DIR/utility-capture.stderr")"
echo "UTILITY_STDOUT_LINES=$(wc -l < "$ATTEMPT_DIR/utility-capture.stdout")"

if [ "$rc" -ne 0 ]; then
    echo "STOP: utility refused"
    "$PY" - "$rc" <<'PY' || true
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, sys
attempt = Path(os.environ["ATTEMPT_DIR"])
rec = json.loads((attempt / "ATTEMPT.json").read_text())
rec["utility"] = {
    "status": "refused", "rc": int(sys.argv[1]),
    "stdout_sha256": hashlib.sha256((attempt / "utility-capture.stdout").read_bytes()).hexdigest(),
    "stderr_sha256": hashlib.sha256((attempt / "utility-capture.stderr").read_bytes()).hexdigest(),
}
rec["status"] = "utility_refused"
rec["stopped_utc"] = datetime.now(timezone.utc).isoformat()
(attempt / "ATTEMPT.json").write_text(json.dumps(rec, sort_keys=True, indent=1) + "\n")
print("ATTEMPT02_RECORD_UPDATED", rec["status"])
PY
    exit 1
fi

test -d "$REL"
step "utility produced"
ls -la "$REL"
( cd "$REL" && shasum -a 256 -c SHA256SUMS )

step "publish utility"
git add -- "$REL"
git diff --cached --check
git -c user.name="Paper B Compute" -c user.email=compute@paperb.local \
    commit -m "gate: publish $REL (attempt 2)"
PUB=$(git rev-parse HEAD)
git push origin "HEAD:refs/heads/gate-20261213-a2-utility"
echo "UTILITY_PUBLISHED $PUB gate-20261213-a2-utility"

"$PY" - "$PUB" <<'PY'
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, sys
attempt = Path(os.environ["ATTEMPT_DIR"])
rec = json.loads((attempt / "ATTEMPT.json").read_text())
rel = Path(os.environ["CHECKOUT"]) / "results/r1/evidence/d3_offline_online_utility"
hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(rel.iterdir()) if p.is_file()}
rec["utility"] = {
    "status": "published", "branch": "gate-20261213-a2-utility", "commit": sys.argv[1],
    "files": hashes,
    "stdout_sha256": hashlib.sha256((attempt / "utility-capture.stdout").read_bytes()).hexdigest(),
    "stderr_sha256": hashlib.sha256((attempt / "utility-capture.stderr").read_bytes()).hexdigest(),
}
rec["status"] = "utility_published"
rec["utility_published_utc"] = datetime.now(timezone.utc).isoformat()
(attempt / "ATTEMPT.json").write_text(json.dumps(rec, sort_keys=True, indent=1) + "\n")
print("ATTEMPT02_RECORD_UPDATED", rec["status"])
PY
step "utility DONE"
