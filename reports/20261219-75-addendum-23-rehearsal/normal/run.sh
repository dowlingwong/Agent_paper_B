#!/bin/bash
set -euo pipefail
source "/work/dwong/pbc-75-rehearsal-r4-20261219T0450Z/run-normal/env.sh"
unshare -r -m bash -c '
  set -euo pipefail
  mount --bind "/work/dwong/pbc-75-rehearsal-r4-20261219T0450Z/rehearsal_assets/opt" /opt
  mount --bind "/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf" "/work/dwong/pbc-75-rehearsal-r4-20261219T0450Z/run-normal/google_gemma-4-31B-it-Q4_K_M.gguf"
  mount -o remount,bind,ro "/work/dwong/pbc-75-rehearsal-r4-20261219T0450Z/run-normal/google_gemma-4-31B-it-Q4_K_M.gguf"
  cd "/work/dwong/pbc-75-rehearsal-r4-20261219T0450Z/run-normal"
  exec bash replay75.sh
'
