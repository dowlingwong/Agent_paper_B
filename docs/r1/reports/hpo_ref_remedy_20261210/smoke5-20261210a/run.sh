#!/bin/bash
set -u
cd /work/dwong/hpo_ref_stage_20261210/code-remedy || exit 1
export AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128
export PYTHONPATH=/work/dwong/hpo_ref_stage_20261210/code-remedy
out=/work/dwong/hpo_ref_stage_20261210/smoke5-20261210a
{
  date -u +START=%FT%TZ
  /work/dwong/hpo_ref_smac_20261210/bin/python /work/dwong/hpo_ref_stage_20261210/smoke5_driver_20261210.py
  rc=$?
  date -u +END=%FT%TZ
  echo "EXIT=$rc"
} > /work/dwong/hpo_ref_smoke5_20261210a.log 2>&1
