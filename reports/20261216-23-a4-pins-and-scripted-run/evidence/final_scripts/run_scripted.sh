#!/bin/bash
# Stage and run the scripted §4A test in a fresh /tmp base on deepthought.
# Usage: run_scripted.sh <fresh-base-path>
set -euo pipefail
BASE="${1:?fresh base path required}"
[ ! -e "$BASE" ] || { echo "STOP: base exists $BASE"; exit 2; }
mkdir -p "$BASE/stage/scripts" "$BASE/deploy/shim"
cp /tmp/pbc-20261216-22c/deploy/fake_server.c "$BASE/deploy/fake_server.c"
cp /tmp/pbc-20261216-22c/deploy/nvidia_smi.py "$BASE/deploy/nvidia_smi.py"
cp /tmp/pbc-20261216-22c/deploy/stub_sidecar.py "$BASE/deploy/stub_sidecar.py"
cp /tmp/pbc-20261216-23-prep/evidence/sitecustomize.py "$BASE/deploy/shim/sitecustomize.py"
cp /tmp/pbc-20261216-23-prep/evidence/a4_job.py "$BASE/stage/a4_job.py"
cp /tmp/pbc-20261216-23-prep/evidence/lease_runner.py "$BASE/stage/lease_runner.py"
cp /work/dwong/pbc-20261216-19-a4/scripts/resume_after_stop.sh "$BASE/stage/scripts/resume_after_stop.sh"
cp /tmp/pbc-20261216-23-prep/evidence/run_audit.sh "$BASE/stage/scripts/run_audit.sh"
cp /tmp/pbc-20261216-23-prep/evidence/run_test.py "$BASE/deploy/run_test.py"
chmod 755 "$BASE/stage/scripts/"*.sh
/home/dwong/anaconda3/bin/python3 -B "$BASE/deploy/run_test.py" "$BASE"
