#!/bin/bash
set -uo pipefail
ROOT=/work/dwong/pbc-20261216-19-a4
PREP=/tmp/pbc-20261216-23-prep
EV=$PREP/evidence
PY=/home/dwong/anaconda3/bin/python3
HARNESS=/ceph/dwong/pbc-20261216-16-a4/harness
mkdir -p "$EV" "$PREP/tmp"
export PYTHONDONTWRITEBYTECODE=1
echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname)"
sha256sum "$ROOT"/a4_job.py "$ROOT"/a4_start_check.py "$ROOT"/donor_counts_by_cell_and_fold.json \
  "$ROOT"/folds.json "$ROOT"/launch_wrapper.py "$ROOT"/lease_runner.py "$ROOT"/observed.json \
  "$ROOT"/roster.json "$ROOT"/x_model.json "$ROOT"/scripts/*.sh > "$EV/root_inputs_sha256.txt" 2>&1
export A4_CODE_COMMIT=$(git -C "$ROOT/src" rev-parse HEAD)
echo "A4_CODE_COMMIT=$A4_CODE_COMMIT" | tee "$EV/code_commit.txt"
echo "== build pins =="
"$PY" -B "$PREP/build_pins.py" "$ROOT" > "$EV/build_pins.out" 2> "$EV/build_pins.err"
echo "build_pins_rc=$?" | tee "$EV/build_pins.rc"
echo "== wrapper verify =="
"$PY" -B "$ROOT/launch_wrapper.py" verify > "$EV/wrapper_verify.json" 2> "$EV/wrapper_verify.err"
echo "wrapper_verify_rc=$?" | tee "$EV/wrapper_verify.rc"
echo "== dry run full =="
"$PY" -B "$ROOT/launch_wrapper.py" batch --roster "$ROOT/roster.json" --pins "$ROOT/pins-full.json" --dry-run > "$EV/dryrun_full.json" 2> "$EV/dryrun_full.err"
echo "dryrun_full_rc=$?" | tee "$EV/dryrun_full.rc"
echo "== dry run first pair =="
"$PY" -B "$ROOT/launch_wrapper.py" batch --roster "$ROOT/roster.json" --pins "$ROOT/pins-first-pair.json" --dry-run > "$EV/dryrun_first.json" 2> "$EV/dryrun_first.err"
echo "dryrun_first_rc=$?" | tee "$EV/dryrun_first.rc"
echo "== start checks =="
"$PY" -B "$ROOT/a4_start_check.py" --root "$ROOT" --remaining-campaigns 112 --remaining-audit-fits 2240 --receipt "$EV/start-check-full.json" > "$EV/start-check-full.out" 2> "$EV/start-check-full.err"
echo "start_check_full_rc=$?" | tee "$EV/start-check-full.rc"
"$PY" -B "$ROOT/a4_start_check.py" --root "$ROOT" --remaining-campaigns 2 --remaining-audit-fits 40 --receipt "$EV/start-check-first-pair.json" > "$EV/start-check-first-pair.out" 2> "$EV/start-check-first-pair.err"
echo "start_check_first_rc=$?" | tee "$EV/start-check-first-pair.rc"
echo "== prep checks =="
"$PY" -B "$PREP/prep_checks.py" > "$EV/prep_checks.out" 2> "$EV/prep_checks.err"
echo "prep_checks_rc=$?" | tee "$EV/prep_checks.rc"
sha256sum "$ROOT"/pins-full.json "$ROOT"/pins-first-pair.json "$ROOT"/launch_wrapper.py "$ROOT"/lease_runner.py "$ROOT"/a4_job.py "$ROOT"/a4_start_check.py "$ROOT"/scripts/*.sh > "$EV/final_sha256.txt" 2>&1
cp "$ROOT"/pins-full.json "$ROOT"/pins-first-pair.json "$EV/" 2>/dev/null
echo "done $(date -u +%Y-%m-%dT%H:%M:%SZ)"
