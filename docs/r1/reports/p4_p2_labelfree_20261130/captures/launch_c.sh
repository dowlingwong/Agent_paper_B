#!/bin/sh
set -eu
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV CONDA_PREFIX
cd /data1/zli538/paperb_p4_p2_20261130/driver
exec python3 docs/r1/reports/p4_p2_labelfree_20261130/preflight.py \
  --code 957f4fe73a71710386f59f3eb747e0ffaad870b1 \
  --cap /data1/zli538/paperb_p4_p2_20261130/c \
  --python /data1/zli538/paperb_p4_20261127/venv/bin/python \
  --harness /data1/zli538/paperb_p4_20261127/harness \
  --gpu-index 2 \
  --gpu-uuid GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154 \
  --cpus 0-7
