#!/bin/bash
# local/20261206-08, exact desk package. Production requires a dedicated Compute card.
set -euo pipefail
umask 077
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset PYTHONPATH PYTHONHOME

PACKAGE=docs/r1/proposals/t1_traindev_neg_inf_production_20261206
C15=docs/r1/proposals/g5_p11_c15_neg_inf_20261206
COVERAGE=docs/r1/reports/g5_p11_c15_neg_inf_20261206
FIX_BASE=7adb9b4b0a4178486dbe833ee7b817ee0d94aa54
ACCEPTED_TIP=16edac3650b379562ada02844f5d89e08bbe1a4f
REVIEW_BASE=03f9b24792d5ef7d2b42c35e9f53f2cab61cc4b4
SPEC=sweep2/t1_tasl/g5_tasl_spec.json
NOTE=docs/r1/authorizations/c3_t1_labels_20261128.md
TITANIC=sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json
BASE_DIR=/home/dowling/r1_tracks/t1_tasl

stop() {
  printf 'STOP: %s\n' "$*" >&2
  exit 1
}

preflight() {
  git fetch origin main
  test "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)"
  test "$(git rev-parse HEAD)" = "${published:-$(git rev-parse HEAD)}"
  test -z "$(git status --porcelain --untracked-files=all)"
  git merge-base --is-ancestor "$REVIEW_BASE" HEAD
  git merge-base --is-ancestor "$FIX_BASE" HEAD
  git merge-base --is-ancestor "$ACCEPTED_TIP" HEAD
  git diff --exit-code "$ACCEPTED_TIP" HEAD -- "$C15"
  printf '%s  %s\n' 9566935e9292775039216b9c9a22e98be446ee42402123342d3096f173bd5a34 \
    "$COVERAGE/candidate-code.sha256" | sha256sum -c -
  cmp "$COVERAGE/candidate-code.sha256" "$C15/candidate-code.sha256"
  sha256sum -c "$COVERAGE/candidate-code.sha256"
  sha256sum -c "$package_dir/inputs.sha256"

  # These two development-only modules were added by the reviewed merge at REVIEW_BASE.
  # Check their exact bytes separately and require the remaining SPEC paths to match FIX_BASE.
  git diff --exit-code "$REVIEW_BASE" HEAD -- \
    r1/c3/train/kev_distill_pilot.py r1/c3/train/qwen4_pilot.py
  git diff --exit-code "$FIX_BASE" HEAD -- r1/c3 sweep2/t1_tasl sweep2/g1b \
    sweep2/g4 sweep2/s2_c2_lib.py r1/tests/test_c3_release.py r1/tests/test_t1_g5_seal.py \
    r1/tests/test_gate_input_builder.py r1/tests/g5_spec_fixtures.py \
    ':(exclude)r1/c3/train/kev_distill_pilot.py' ':(exclude)r1/c3/train/qwen4_pilot.py' \
    ':(exclude)sweep2/t1_tasl/g5_tasl_spec.json' \
    ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_etth1_20261128.json' \
    ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_forestcover_20261128.json' \
    ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_metamaze_20261128.json' \
    ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json'

  "$PY" -VV
  "$PY" -B "$C15/authority.py" "$FIX_BASE" "$ACCEPTED_TIP"
  "$PY" -B "$package_dir/check.py" preflight "${1:-}"
  "$PY" -B sweep2/t1_tasl/g5_tasl.py assemble --help >/dev/null
  "$PY" -B -m r1.c3.release --help >/dev/null
  printf 'METADATA_PREFLIGHT=PASS\n'
}

package_dir=$(cd "$(dirname "$0")" && pwd -P)
case "${1:-}" in
  --preflight)
    test "$#" -eq 4 || stop 'usage: run.sh --preflight PAPER PY LOCAL_HARNESS'
    PY=$3
    cd "$2"
    preflight "$4"
    exit
    ;;
  --run)
    test "$#" -eq 2 || stop 'usage: run.sh --run PUBLISHED_SHA'
    published=$2
    [[ "$published" =~ ^[0-9a-f]{40}$ ]] || stop 'the Compute card must pin the full published commit'
    ;;
  *)
    stop 'specify --preflight or --run'
    ;;
esac

test "$(hostname)" = TASL-2 && test "$(id -un)" = dowling || stop 'production requires dowling on TASL-2'
PAPER=$BASE_DIR/release-checkout-20261206-neg-inf-a1
PY=$BASE_DIR/envs/torch312/bin/python
DRIVER=$BASE_DIR/release_driver_t1-traindev-release-20261206-neg-inf-a1
export T1_RELEASE_WORK="$DRIVER/work"

cd "$PAPER"
test "$package_dir" = "$(pwd -P)/$PACKAGE" || stop 'invoke the published driver from the fresh release checkout'
mkdir -m 700 "$DRIVER" || stop 'attempt directory already exists or could not be created'

capture_after=0
finish() {
  rc=$?
  trap - EXIT
  if (( capture_after )); then
    "$PY" -B "$package_dir/check.py" readers >"$DRIVER/readers-after.json" 2>>"$DRIVER/readers.stderr" || rc=1
  fi
  printf 'DRIVER_EXIT=%s\n' "$rc" >"$DRIVER/status.txt"
  printf 'DRIVER_EXIT=%s\n' "$rc"
  exit "$rc"
}
trap finish EXIT

# Keep all command output and exceptions private. The scheduler sees only the exit status.
{
  printf 'START %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf 'PAPER=%s\nPY=%s\nWORK=%s\n' "$PAPER" "$PY" "$T1_RELEASE_WORK"
  git rev-parse HEAD
  test "$("$PY" -V)" = 'Python 3.12.16'
  preflight
} >"$DRIVER/preflight.log" 2>&1

mkdir -m 700 "$T1_RELEASE_WORK"
"$PY" -B "$package_dir/check.py" readers >"$DRIVER/readers-before.json" 2>"$DRIVER/readers.stderr"
capture_after=1

"$PY" -B sweep2/t1_tasl/g5_tasl.py assemble "$SPEC" --stage traindev \
  --note "$NOTE" --addendum-spec "$TITANIC" \
  --table "$T1_RELEASE_WORK/table" --evidence "$T1_RELEASE_WORK/evidence" \
  >"$T1_RELEASE_WORK/assembly.log" 2>&1
"$PY" -B -m r1.c3.release --stage traindev --source g5 \
  --table "$T1_RELEASE_WORK/table" --audit "$T1_RELEASE_WORK/evidence" \
  --out "$T1_RELEASE_WORK/release" \
  >"$T1_RELEASE_WORK/release.log" 2>&1

"$PY" -B "$package_dir/check.py" receipt "$T1_RELEASE_WORK" \
  >"$DRIVER/summary.json" 2>"$DRIVER/receipt.stderr"
