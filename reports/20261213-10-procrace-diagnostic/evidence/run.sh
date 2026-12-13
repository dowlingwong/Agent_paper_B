#!/bin/bash
set -u
ROOT=/home/dowling/r1_tracks/d3c_m9_procrace_20261213a
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
HARNESS=/home/dowling/r1_tracks/d3c_smoke_20261213b/launch-b/harness
BASE=/home/dowling/r1_tracks/d3c_smoke_20261213b/launch-b/base
TIP=/home/dowling/r1_tracks/d3c_smoke_20261213b/launch-b/paper
TEST=r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONDONTWRITEBYTECODE=1
{
  date -u
  hostname
  "$PY" -c "import sys,numpy;print(sys.version.split()[0],numpy.__version__)"
  echo "base $(git -C "$BASE" rev-parse HEAD)"
  echo "tip $(git -C "$TIP" rev-parse HEAD)"
  echo "test $TEST"
} > "$ROOT/env.txt" 2>&1
: > "$ROOT/results.txt"
for side in base tip; do
  case "$side" in
    base) DIR="$BASE" ;;
    tip) DIR="$TIP" ;;
  esac
  cd "$DIR" || exit 1
  export PYTHONPATH="$DIR"
  pass=0; fail=0
  for i in $(seq 1 20); do
    mkdir -p "$ROOT/tmp-$side-$i"
    out=$(TMPDIR="$ROOT/tmp-$side-$i" "$PY" -m pytest -q -p no:cacheprovider "$TEST" 2>&1)
    rc=$?
    if [ "$rc" -eq 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); fi
    printf "RUN %s %02d rc=%d %s\n" "$side" "$i" "$rc" "$(printf "%s" "$out" | tail -1)" >> "$ROOT/results.txt"
  done
  printf "%s pass=%d fail=%d\n" "$side" "$pass" "$fail" > "$ROOT/$side.count"
done
printf "DONE %s\n" "$(date -u +%FT%TZ)" > "$ROOT/ALLDONE"
