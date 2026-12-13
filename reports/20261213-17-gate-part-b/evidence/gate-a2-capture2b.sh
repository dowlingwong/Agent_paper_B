#!/bin/bash
# compute/20261213-17 Part B -- gate step-6 secondary capture, one authorised run.
# usage: gate-a2-capture2.sh <run> <branch>
set -euo pipefail
RUN="${1:?run}"
BRANCH="${2:?branch}"
case "$RUN" in
    dup_secondary|wdbc_sensitivity) ;;
    *) echo "STOP: unsupported run $RUN"; exit 2 ;;
esac
ROOT=/work/dwong/c3_gate_read_20261212
CHECKOUT="$ROOT/attempt-02/checkout"
ATTEMPT_DIR="$ROOT/attempt-02"
export ROOT CHECKOUT ATTEMPT_DIR RUN BRANCH
export PY=/work/dwong/arms_t0_20261123/venv/bin/python
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 CUDA_VISIBLE_DEVICES=''
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset PYTHONPATH || true
step() { echo "== $* == $(date -u +%FT%TZ)"; }

cd "$CHECKOUT"
step "capture $RUN start host=$(hostname)"
git fetch -q origin main
HEAD=$(git rev-parse HEAD)
MAIN=$(git rev-parse origin/main)
test "$HEAD" = "$MAIN"
echo "HEAD=$HEAD origin/main=$MAIN"
DIRTY=$(git status --porcelain)
if [ -n "$DIRTY" ]; then echo "STOP dirty"; echo "$DIRTY"; exit 1; fi
REL="results/r1/evidence/d8_gate_step6/$RUN"
test ! -e "$REL"
echo "NO_${RUN}_OUTPUT"

TMPDIR=$(mktemp -d "$ATTEMPT_DIR/tmp-$RUN.XXXXXXXX")
export TMPDIR
set +e
"$PY" -m r1.c3.d3_gate_output capture "$RUN" > "$ATTEMPT_DIR/$RUN-capture.stdout" 2> "$ATTEMPT_DIR/$RUN-capture.stderr"
rc=$?
set -e
echo "CAPTURE_RC=$rc"
echo "CAPTURE_STDERR_LINES=$(wc -l < "$ATTEMPT_DIR/$RUN-capture.stderr")"
echo "CAPTURE_STDOUT_LINES=$(wc -l < "$ATTEMPT_DIR/$RUN-capture.stdout")"

if [ "$rc" -ne 0 ]; then
    echo "STOP: capture $RUN refused"
    "$PY" - "$rc" <<'PY' || true
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, sys
attempt = Path(os.environ["ATTEMPT_DIR"]); run = os.environ["RUN"]
rec = json.loads((attempt / "ATTEMPT.json").read_text())
rec["captures"][run] = {
    "status": "refused", "rc": int(sys.argv[1]),
    "stdout_sha256": hashlib.sha256((attempt / f"{run}-capture.stdout").read_bytes()).hexdigest(),
    "stderr_sha256": hashlib.sha256((attempt / f"{run}-capture.stderr").read_bytes()).hexdigest(),
}
rec["status"] = f"{run}_refused"
rec["stopped_utc"] = datetime.now(timezone.utc).isoformat()
(attempt / "ATTEMPT.json").write_text(json.dumps(rec, sort_keys=True, indent=1) + "\n")
print("ATTEMPT02_RECORD_UPDATED", rec["status"])
PY
    exit 1
fi

test -d "$REL"
step "capture $RUN produced"
ls -la "$REL"
( cd "$REL" && shasum -a 256 -c SHA256SUMS )
if [ -e "$REL/statistical_stop.txt" ]; then STOP=yes; else STOP=no; fi
echo "STATISTICAL_STOP_PRESENT=$STOP"

step "publish $RUN"
git add -- "$REL"
git diff --cached --check
git -c user.name="Paper B Compute" -c user.email=compute@paperb.local \
    commit -m "gate: publish $REL (attempt 2)"
PUB=$(git rev-parse HEAD)
git push origin "HEAD:refs/heads/$BRANCH"
echo "CAPTURE_PUBLISHED $RUN $PUB $BRANCH STATISTICAL_STOP=$STOP"

"$PY" - "$PUB" <<'PY'
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, sys
attempt = Path(os.environ["ATTEMPT_DIR"]); run = os.environ["RUN"]
rec = json.loads((attempt / "ATTEMPT.json").read_text())
rel = Path(os.environ["CHECKOUT"]) / f"results/r1/evidence/d8_gate_step6/{run}"
hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(rel.iterdir()) if p.is_file()}
rec["captures"][run] = {
    "status": "published", "branch": os.environ["BRANCH"], "commit": sys.argv[1],
    "statistical_stop_present": (rel / "statistical_stop.txt").exists(),
    "files": hashes,
    "stdout_sha256": hashlib.sha256((attempt / f"{run}-capture.stdout").read_bytes()).hexdigest(),
    "stderr_sha256": hashlib.sha256((attempt / f"{run}-capture.stderr").read_bytes()).hexdigest(),
}
rec["status"] = f"{run}_published"
rec[f"{run}_published_utc"] = datetime.now(timezone.utc).isoformat()
(attempt / "ATTEMPT.json").write_text(json.dumps(rec, sort_keys=True, indent=1) + "\n")
print("ATTEMPT02_RECORD_UPDATED", rec["status"])
PY
step "capture $RUN DONE"
