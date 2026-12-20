#!/bin/bash
# §4F per-card all-user busy probe (compute/20261219-75 add. 78, binder wiring). Read-only.
# Its SHA-256 is the LaneBinder probe_sha256 frozen in stage record 8h r3; b4f_busy.parse reads
# the output. No argument, no write, no device acquisition. Any failure exits non-zero (hold).
set -euo pipefail
export LC_ALL=C
REGISTRY=/data1/zli538/paperbc_ada_20261219/b4f/leases
test -d "$REGISTRY"
echo BEGIN_GPUS
nvidia-smi --query-gpu=index,uuid,pci.bus_id,memory.used,utilization.gpu --format=csv,noheader,nounits
echo END_GPUS
echo BEGIN_APPS
nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader,nounits
echo END_APPS
echo BEGIN_PIDS
nvidia-smi -q -d PIDS
echo END_PIDS
echo BEGIN_LEASES
ls -1A -- "$REGISTRY"
echo END_LEASES
echo END_PROBE
