#!/bin/bash
# compute/20261213-17 Part B -- gate step-6 primary capture (single authorised run).
set -euo pipefail
ROOT=/work/dwong/c3_gate_read_20261212
CHECKOUT="$ROOT/attempt-02/checkout"
ATTEMPT_DIR="$ROOT/attempt-02"
BRANCH=gate-20261213-a2-primary
export ROOT CHECKOUT ATTEMPT_DIR BRANCH
export PY=/work/dwong/arms_t0_20261123/venv/bin/python
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 CUDA_VISIBLE_DEVICES=''
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset PYTHONPATH || true
step() { echo "== $* == $(date -u +%FT%TZ)"; }

cd "$CHECKOUT"
step "primary capture start host=$(hostname)"
git fetch -q origin main
HEAD=$(git rev-parse HEAD)
MAIN=$(git rev-parse origin/main)
test "$HEAD" = "$MAIN"
echo "HEAD=$HEAD origin/main=$MAIN"
DIRTY=$(git status --porcelain)
if [ -n "$DIRTY" ]; then echo "STOP dirty"; echo "$DIRTY"; exit 1; fi
test ! -e results/r1/evidence/d8_gate_step6
echo "NO_STEP6_OUTPUT"

TMPDIR=$(mktemp -d "$ATTEMPT_DIR/tmp-primary.XXXXXXXX")
export TMPDIR
set +e
"$PY" -m r1.c3.d3_gate_output capture primary > "$ATTEMPT_DIR/primary-capture.stdout" 2> "$ATTEMPT_DIR/primary-capture.stderr"
rc=$?
set -e
echo "CAPTURE_RC=$rc"
echo "CAPTURE_STDERR_LINES=$(wc -l < "$ATTEMPT_DIR/primary-capture.stderr")"
echo "CAPTURE_STDOUT_LINES=$(wc -l < "$ATTEMPT_DIR/primary-capture.stdout")"

if [ "$rc" -ne 0 ]; then
    echo "STOP: capture primary refused"
    "$PY" - "$rc" <<'PY' || true
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, sys
attempt = Path(os.environ["ATTEMPT_DIR"])
rec = json.loads((attempt / "ATTEMPT.json").read_text())
rec["captures"]["primary"] = {
    "status": "refused", "rc": int(sys.argv[1]),
    "stdout_sha256": hashlib.sha256((attempt / "primary-capture.stdout").read_bytes()).hexdigest(),
    "stderr_sha256": hashlib.sha256((attempt / "primary-capture.stderr").read_bytes()).hexdigest(),
    "step6_dir_present": (Path(os.environ["CHECKOUT"]) / "results/r1/evidence/d8_gate_step6").exists(),
}
rec["status"] = "primary_refused"
rec["stopped_utc"] = datetime.now(timezone.utc).isoformat()
(attempt / "ATTEMPT.json").write_text(json.dumps(rec, sort_keys=True, indent=1) + "\n")
print("ATTEMPT02_RECORD_UPDATED primary_refused")
PY
    exit 1
fi

REL=results/r1/evidence/d8_gate_step6/primary
test -d "$REL"
step "primary capture produced"
ls -la "$REL"
( cd "$REL" && shasum -a 256 -c SHA256SUMS )
if [ -e "$REL/statistical_stop.txt" ]; then STOP=yes; else STOP=no; fi
echo "STATISTICAL_STOP_PRESENT=$STOP"

step "publish primary"
git add -- "$REL"
git diff --cached --check
git -c user.name="Paper B Compute" -c user.email=compute@paperb.local \
    commit -m "gate: publish $REL (attempt 2)"
PUB=$(git rev-parse HEAD)
git push origin "HEAD:refs/heads/$BRANCH"
echo "PRIMARY_PUBLISHED $PUB $BRANCH STATISTICAL_STOP=$STOP"

"$PY" - "$PUB" "$BRANCH" "$STOP" <<'PY'
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, sys
attempt = Path(os.environ["ATTEMPT_DIR"])
rec = json.loads((attempt / "ATTEMPT.json").read_text())
rel = Path(os.environ["CHECKOUT"]) / "results/r1/evidence/d8_gate_step6/primary"
hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(rel.iterdir()) if p.is_file()}
rec["captures"]["primary"] = {
    "status": "published", "branch": sys.argv[2], "commit": sys.argv[1],
    "statistical_stop_present": sys.argv[3] == "yes",
    "files": hashes,
    "stdout_sha256": hashlib.sha256((attempt / "primary-capture.stdout").read_bytes()).hexdigest(),
    "stderr_sha256": hashlib.sha256((attempt / "primary-capture.stderr").read_bytes()).hexdigest(),
}
if sys.argv[3] == "yes":
    rec["status"] = "primary_statistical_stop_published"
else:
    rec["status"] = "primary_published"
rec["primary_published_utc"] = datetime.now(timezone.utc).isoformat()
(attempt / "ATTEMPT.json").write_text(json.dumps(rec, sort_keys=True, indent=1) + "\n")
print("ATTEMPT02_RECORD_UPDATED", rec["status"])
PY
step "primary capture DONE"
