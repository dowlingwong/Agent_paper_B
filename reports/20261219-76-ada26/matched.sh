set -eu
z=$(dirname "$0")
export PATH=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/venv-bc-20261216/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1 AR_HARNESS_ROOT="$z/harness" PYTHONPATH="$z/harness/src" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for side in base tip; do
  cd "$z/$side"
  export HOME="$z/$side-home" TMPDIR="$z/$side-tmp"
  mkdir "$HOME" "$TMPDIR"
  code=0
  python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests > "$z/$side.log" 2>&1 || code=$?
  echo "$code" > "$z/$side.status"
  grep -E '^(FAILED|ERROR) ' "$z/$side.log" | awk '{print $2}' | LC_ALL=C sort -u > "$z/$side.ids"
done
LC_ALL=C comm -13 "$z/base.ids" "$z/tip.ids" > "$z/new.ids"
