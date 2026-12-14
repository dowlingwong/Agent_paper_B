#!/usr/bin/env bash
# compute/20261213-10 launch-04 prep: regenerate the launch_fixture receipt at the launch commit
# 2bd42a46 with the trackp-gpu interpreter on TASL-2. Offline: no lease, GPU, model load, sidecar,
# campaign or protected read.
set -euo pipefail
ROOT=/home/dowling/r1_tracks/d3c_launch04_lfixture_20261214e
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
LOG=$ROOT/driver.log
fail() { echo "STOP: $*" >&2; exit 2; }
test ! -e "$ROOT" || fail "output root exists: $ROOT"
mkdir -p "$ROOT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-launch04-lfixture-20261214e task=compute/20261213-10 host=$(hostname)"
test -x "$PY" || fail "interpreter missing"
cd "$R/launch-04/paper"
test "$(git rev-parse HEAD)" = "2bd42a462cd403fefda8a207b80099e4f7bbecdb" || fail "checkout not launch-04"
test -z "$(git status --porcelain)" || fail "checkout dirty"
export AR_HARNESS_ROOT="$R/launch-04/harness"
export PYTHONDONTWRITEBYTECODE=1
"$PY" -m r1.c3.d3c_smoke --build-launch-fixture \
  --launch "$R/runtime/launch-04.json" \
  --runtime "$R/runtime/runtime-04.json" \
  --output "$ROOT/launch-fixture-receipt.json" | tee "$ROOT/build.out"
sha256sum "$ROOT/launch-fixture-receipt.json" | tee "$ROOT/receipt.sha256"
if cmp -s "$ROOT/launch-fixture-receipt.json" "$R/launch-binding/launch04/launch-fixture-receipt.json"; then
  echo "IDENTICAL to launch-binding/launch04/launch-fixture-receipt.json" | tee "$ROOT/compare.txt"
else
  echo "DIFFERS from launch-binding/launch04/launch-fixture-receipt.json" | tee "$ROOT/compare.txt"
  diff -u "$R/launch-binding/launch04/launch-fixture-receipt.json" "$ROOT/launch-fixture-receipt.json" > "$ROOT/diff.txt" || true
  fail "launch fixture receipt differs from the binding copy"
fi
echo "D3C_LAUNCH04_LFIXTURE_DONE $(date -u +%FT%TZ)" | tee "$ROOT/DONE"
