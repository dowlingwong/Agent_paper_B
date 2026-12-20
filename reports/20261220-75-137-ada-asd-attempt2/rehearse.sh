#!/bin/bash
# compute/20261219-75 add. 137 (after the attempt-2 STOP): LOCAL payload-only rehearsal, development-only (tier 1).
# Runs the four measurement parts of cpu.sh (fbe5d835) against the EXACT shipped code.tgz / harness-git.tgz,
# with nothing from a repo checkout on the path. Variant "exact": the payload as shipped (must reproduce the
# Ada failure). Variant "seeds": the same plus paperC/seeds/*.json from 01e23e4cc (the proposed correction).
# Local substitutions (disclosed): Mac venv interpreter; no systemd-run scope; local scratch only.
# CPU only, loopback only, no network, no Ada contact. usage: rehearse.sh exact|seeds
set -u
W=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-a2read
P=$W/payload
SRC=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add116
VPY=/Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python
J=$W/rehearse-$1
test ! -e "$J" || { echo "exists $J"; exit 2; }
mkdir -p "$J/out" "$J/tmp" "$J/code" "$J/harness"
cd "$J"
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export HOME="$J" TMPDIR="$J/tmp" LANG=C.UTF-8 TZ=UTC
unset AR_HARNESS_ROOT PYTHONPATH
stamp() { echo "$1 $(date -u +%FT%TZ) $(python3 -c 'import time;print(time.time())')" >> out/stamps.txt; }
stamp started
tar xzf "$P/code.tgz" -C code
(cd code && shasum -a 256 -c --quiet "$P/code.manifest") && echo ok > out/code_manifest_ok.txt
tar xzf "$P/harness-git.tgz" -C harness
git -C harness reset -q --hard
git -C harness rev-parse HEAD > out/harness_head.txt
if [ "$1" = seeds ]; then
  git -C "$SRC" archive --format=tar 01e23e4ccfa5002f765b8bd9b762d991933b9725 paperC/seeds | tar xf - -C code
  find code/paperC -type f | sort > out/added_files.txt
fi
echo '{}' > out/cache_map.json   # as on Ada (2-byte map; no OpenML cache staged)
TASKS="digits_mlp,tabular_mlp"
run() {
  local part=$1; shift
  stamp "${part}_begin"
  env -u LD_PRELOAD PYTHONPATH="$J/code" AR_HARNESS_ROOT="$J/harness" \
    "$VPY" -B "$J/code/tools/b4f_ladder_measure.py" "$@" > "out/${part}.log" 2>&1
  echo $? > "out/${part}.rc"
  stamp "${part}_end"
}
run settle settle "$J/out/m" --n 100 --units 5
run delta delta "$J/out/m" --n 10 --child 5
run audit audit "$J/out/m" --harness "$J/harness" --tasks "$TASKS" --reps 5 --cache-map "$J/out/cache_map.json"
run summary summarize "$J/out/m"
stamp finished
for p in settle delta audit summary; do echo "$p rc $(cat out/$p.rc)"; done
