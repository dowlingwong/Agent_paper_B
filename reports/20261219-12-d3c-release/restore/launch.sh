#!/bin/bash
set -euo pipefail
umask 077
cd /home/dowling/r1_tracks/pbc-20261219-77-restore-01
set -C
exec >job.log 2>&1
test "$(hostname -s)" = TASL-7
test ! -e results
sha256sum -c deploy.sha256
sha256sum -c train.sha256
md5sum -c train.md5
test $(df -Pk . | awk 'END{ print $4 }') -gt 5242880
export PYTHONNOUSERSITE=1 PYTHONHASHSEED=0
unset PYTHONPATH PYTHONHOME
export CUBLAS_WORKSPACE_CONFIG=:4096:8 CUDA_VISIBLE_DEVICES=GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PY=/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python
sha256sum "$PY" > python.sha256
test -x "$PY"
exec 8>>"$HOME/r1_locks/cpus-4-7.lock"
flock -n 8
exec 9>>"$HOME/r1_locks/gpu0.lock"
ns=$(date +%s%N)
flock -n 9
finish() {
  rc=$?
  trap - EXIT
  flock -u 9
  end=$(date +%s%N)
  flock -u 8
  printf '%s %s %s %s\n' "$rc" "$ns" "$end" "$((end-ns))" > exit.status
  exit "$rc"
}
trap finish EXIT
printf '%s %s\n' "$$" "$ns" > lease.start
test "$(timeout 5 nvidia-smi --query-gpu=uuid --format=csv,noheader)" = "$CUDA_VISIBLE_DEVICES"
timeout 5 nvidia-smi --query-compute-apps=pid --format=csv,noheader > gpu-before.pids
test ! -s gpu-before.pids
timeout 5 nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits > free.mib
test "$(cat free.mib)" -ge 21000
timeout --signal=TERM --kill-after=10s 1700s taskset -c 4-7 "$PY" -B r1/c3/sgd_dl_restore.py --device cuda --commit 821ad18f54f610b484ac81fceb20ffeffd3c66bb --train-dir "$PWD/train" --out "$PWD/results"
