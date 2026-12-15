#!/usr/bin/env bash
# compute/20261213-10 FS-1: rerun r1/tests/test_t1_g5_job.py::test_review_m2_start_of_job_and_before_tar_checks
# ~20x at tip 4e023faf1 and ~20x at base 8d7b1a3e on TASL-2. Engineering only; no lease, GPU, model, campaign or protected read.
# Stable remote name: d3c-fs1-rerun-20261215a.
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_fs1_rerun_20261215a
PAPER_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/paper
HARNESS_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/harness
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
PAPER_TIP=4e023faf137e3ca1904e14f2b6714bc34e4a4b20
PAPER_TIP_TREE=4661f1794054883892e3ae458dbd5d5f8e077c9a
PAPER_BASE=8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4
HARNESS_TIP=51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09
PAPER_URL=https://github.com/dowlingwong/Agent_paper_B.git
HARNESS_URL=https://github.com/dowlingwong/autoresearch_harness.git
BRANCH=compute-20261214-10-foreign-share
TEST_ID=r1/tests/test_t1_g5_job.py::test_review_m2_start_of_job_and_before_tar_checks
LOG=$ROOT/run.log
N=20

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$ROOT" || fail "output root already exists: $ROOT"
test -d "$PAPER_SRC/.git" || fail "paper source clone missing"
test -d "$HARNESS_SRC/.git" || fail "harness source clone missing"
test -x "$PY" || fail "interpreter missing: $PY"
test "$("$PY" -c 'import numpy; print(numpy.__version__)')" = "2.4.4" || fail "numpy is not 2.4.4"
free_kb=$(df -Pk /home/dowling | awk 'NR==2 {print $4}')
test "$free_kb" -ge 5242880 || fail "less than 5 GiB free on the staging volume"
mkdir -p "$ROOT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-fs1-rerun-20261215a task=compute/20261213-10 host=$(hostname)"
echo "[$(date -u +%FT%TZ)] interpreter=$PY ($("$PY" -V 2>&1), numpy $("$PY" -c 'import numpy; print(numpy.__version__)'))"

# ---------- fresh checkouts ----------
git clone --quiet --no-hardlinks "$PAPER_SRC" "$ROOT/paper_tip"
git -C "$ROOT/paper_tip" fetch --quiet --no-tags "$PAPER_URL" \
  "refs/heads/$BRANCH:refs/remotes/origin/$BRANCH"
git -C "$ROOT/paper_tip" checkout --quiet --detach "$PAPER_TIP"
test "$(git -C "$ROOT/paper_tip" rev-parse HEAD)" = "$PAPER_TIP" || fail "paper tip mismatch"
test "$(git -C "$ROOT/paper_tip" rev-parse HEAD^{tree})" = "$PAPER_TIP_TREE" || fail "paper tip tree mismatch"
test -z "$(git -C "$ROOT/paper_tip" status --porcelain)" || fail "paper tip dirty"

git clone --quiet --no-hardlinks "$PAPER_SRC" "$ROOT/paper_base"
git -C "$ROOT/paper_base" checkout --quiet --detach "$PAPER_BASE"
test "$(git -C "$ROOT/paper_base" rev-parse HEAD)" = "$PAPER_BASE" || fail "paper base mismatch"
test -z "$(git -C "$ROOT/paper_base" status --porcelain)" || fail "paper base dirty"

git clone --quiet --no-hardlinks "$HARNESS_SRC" "$ROOT/harness_tip"
git -C "$ROOT/harness_tip" fetch --quiet --no-tags "$HARNESS_URL" \
  refs/heads/compute-20261214-d3c-data-link:refs/remotes/origin/compute-20261214-d3c-data-link
git -C "$ROOT/harness_tip" checkout --quiet --detach "$HARNESS_TIP"
test "$(git -C "$ROOT/harness_tip" rev-parse HEAD)" = "$HARNESS_TIP" || fail "harness tip mismatch"
test -z "$(git -C "$ROOT/harness_tip" status --porcelain)" || fail "harness tip dirty"

mkdir -p "$ROOT/results/tip" "$ROOT/results/base"
export PATH="$(dirname "$PY"):$PATH"
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1
note "checkouts: paper_tip $PAPER_TIP tree $PAPER_TIP_TREE; paper_base $PAPER_BASE; harness_tip $HARNESS_TIP"
echo "test_file_sha_tip=$(sha256sum "$ROOT/paper_tip/r1/tests/test_t1_g5_job.py" | awk '{print $1}')"
echo "test_file_sha_base=$(sha256sum "$ROOT/paper_base/r1/tests/test_t1_g5_job.py" | awk '{print $1}')"

run_matrix() {
  local label=$1 cwd=$2
  local i
  for i in $(seq 1 "$N"); do
    local tmp log rc summary
    tmp=$(mktemp -d "/tmp/d3c-fs1-${label}-XXXXXX")
    log="$ROOT/results/$label/run-$(printf '%02d' "$i").log"
    set +e
    ( cd "$cwd" && AR_HARNESS_ROOT="$ROOT/harness_tip" PYTHONPATH="$cwd" TMPDIR="$tmp" \
        "$PY" -m pytest -q -p no:cacheprovider -rfE "$TEST_ID" ) > "$log" 2>&1
    rc=$?
    set -e
    summary=$(grep -E '[0-9]+ (passed|failed|error|errors|skipped)' "$log" | tail -1 || true)
    echo "[$(date -u +%FT%TZ)] $label run $i/$N rc=$rc | $summary"
    rm -rf "$tmp"
  done
}

run_matrix tip "$ROOT/paper_tip"
run_matrix base "$ROOT/paper_base"

python3 - "$ROOT" <<'PY'
import hashlib, json, re, sys
from pathlib import Path
root = Path(sys.argv[1])
out = {"root": str(root), "runs_per_checkout": 20, "matrices": {}}
for label, checkout in (("tip", "paper_tip"), ("base", "paper_base")):
    runs = []
    passed = failed = 0
    for log in sorted((root / "results" / label).glob("run-*.log")):
        text = log.read_text(errors="replace")
        tail = [line for line in text.splitlines()
                if re.search(r"\b(?:passed|failed|error|errors|skipped)\b.* in [0-9.]+s", line)]
        line = tail[-1] if tail else ""
        m = re.search(r"(\d+) passed\b", line)
        ok = bool(m) and "failed" not in line and "error" not in line
        if ok:
            passed += 1
        else:
            failed += 1
        runs.append({"run": log.name, "ok": ok, "summary": line,
                     "sha256": hashlib.sha256(log.read_bytes()).hexdigest()})
    out["matrices"][label] = {"checkout": checkout, "passed": passed, "failed": failed, "runs": runs}
(root / "summary.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
print("FS1_SUMMARY", json.dumps({k: {"passed": v["passed"], "failed": v["failed"]}
                                  for k, v in out["matrices"].items()}, sort_keys=True))
PY

( cd "$ROOT" && find results summary.json -type f -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS )
echo "[$(date -u +%FT%TZ)] D3C_FS1_RERUN_DONE" | tee -a "$LOG"
printf '%s\n' "$(date -u +%FT%TZ)" > "$ROOT/DONE"
