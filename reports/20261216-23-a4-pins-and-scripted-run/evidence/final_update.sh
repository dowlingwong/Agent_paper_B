#!/bin/bash
# Post-Local-21 update for compute/20261216-23: clone state, deploy scripts, build/check pins.
# Usage: final_update.sh <expected-main-sha>
set -euo pipefail
EXPECT="${1:?expected full main sha required}"
ROOT=/work/dwong/pbc-20261216-19-a4
SRC="$ROOT/src"
PREP=/tmp/pbc-20261216-23-prep
EV="$PREP/evidence"
PY=/home/dwong/anaconda3/bin/python3
[ "$(git -C "$SRC" status --porcelain --untracked-files=all | wc -l)" -eq 0 ] || { echo "STOP: src dirty"; exit 1; }
git -C "$SRC" fetch origin main
ACTUAL=$(git -C "$SRC" rev-parse FETCH_HEAD)
[ "$ACTUAL" = "$EXPECT" ] || { echo "STOP: origin/main $ACTUAL != expected $EXPECT"; exit 1; }
git -C "$SRC" show "$ACTUAL:r1/c3/a4_pilot_batch.py" | grep -q 'pair_hours_before' || { echo "STOP: pair_hours_before absent"; exit 1; }
git -C "$SRC" cat-file -e "$ACTUAL^{commit}"
git -C "$SRC" checkout --detach --no-overwrite-ignore "$ACTUAL"
[ "$(git -C "$SRC" rev-parse HEAD)" = "$ACTUAL" ] || { echo "STOP: checkout mismatch"; exit 1; }
[ -z "$(git -C "$SRC" status --porcelain --untracked-files=all)" ] || { echo "STOP: src dirty after checkout"; exit 1; }
cp "$EV/a4_job.py" "$ROOT/a4_job.py"
cp "$EV/lease_runner.py" "$ROOT/lease_runner.py"
cp "$EV/run_audit.sh" "$ROOT/scripts/run_audit.sh"
chmod 755 "$ROOT/a4_job.py" "$ROOT/lease_runner.py" "$ROOT/scripts/run_audit.sh"
sha256sum "$ROOT/a4_job.py" "$ROOT/lease_runner.py" "$ROOT/scripts/run_audit.sh"
A4_CODE_COMMIT="$ACTUAL" bash "$PREP/run_prep.sh"
echo "FINAL_UPDATE_OK main=$ACTUAL"
