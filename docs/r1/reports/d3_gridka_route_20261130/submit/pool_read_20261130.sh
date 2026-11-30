#!/bin/bash
# 3-hourly GPU pool read (compute/20261129-21 cadence, rewritten by compute/20261130-02).
#
# Reads ETP and TOpAS GPU slots per machine. `condor_status -af Start` prints
# `undefined` for GridKa's job-dependent Start expression; that is NOT false. This
# script therefore reports, for each named job, whether the batch system actually
# matched it (`RemoteHost`/`AssignedGPUs`) and keeps the raw Start expression and the
# job ad so the next read can evaluate the same expressions. A job that is idle is
# reported as "no match observed", never as a capacity fact on its own.
#
#   pool_read_20261130.sh [job-id ...]
set -uo pipefail
STAMP=$(date -u +%FT%TZ)
echo "# GPU pool read $STAMP host=$(hostname) user=$(id -un)"
echo
echo "## Per-slot advertisement"
for pool in "" "c03-001-140.gridka.de"; do
  label=${pool:-ETP-local}
  echo "### pool=${label}"
  condor_status ${pool:+-pool "$pool"} \
    -constraint 'GPUs_DeviceName =!= undefined' \
    -af:h Machine Name SlotType PartitionableSlot GPUs Cpus Memory Disk State Activity Start 2>&1 \
    | sort -u
  echo
done
echo "## Job observations"
if [ "$#" -eq 0 ]; then
  echo "(no job ids given)"
else
  for job in "$@"; do
    echo "### job $job"
    condor_q "$job" -af:h ClusterId ProcId JobStatus RemoteHost AssignedGPUs LastMatchTime 2>&1
    ad="/tmp/pool_read_job_${job}.ad"
    if condor_q "$job" -long > "$ad" 2>/dev/null && [ -s "$ad" ]; then
      grep -Ei '^(Requirements|RequestCpus|RequestMemory|RequestDisk|RequestGPUs|RequestWalltime|RemoteJob|GlobalJobId) ' "$ad" || true
      state=$(condor_q "$job" -af JobStatus 2>/dev/null | tr -d ' ')
      host=$(condor_q "$job" -af RemoteHost 2>/dev/null | tr -d ' ')
      if [ -n "$host" ] && [ "$host" != "undefined" ]; then
        echo "start_evaluated_against_job_ad=MATCH ($host)"
      elif [ "${state:-}" = "1" ]; then
        echo "start_evaluated_against_job_ad=NO MATCH OBSERVED (idle at $STAMP; job-dependent Start not evaluated by condor_status)"
      else
        echo "start_evaluated_against_job_ad=NO RUNNING MATCH (state=${state:-unknown})"
      fi
      echo "--- submit-schedd better-analyze (local pool only; not the flocked pool) ---"
      condor_q "$job" -better-analyze 2>&1 | tail -12
    else
      echo "(job ad unavailable; not in this schedd)"
    fi
    echo
  done
fi
echo "## Requirement-level matches for the two GridKa GPU classes (our probe shape)"
for spec in "Tesla V100S-PCIE-32GB:1:2048" "NVIDIA A100-PCIE-40GB:1:2048"; do
  cls=${spec%%:*}; rest=${spec#*:}; cpus=${rest%%:*}; mem=${rest#*:}
  echo "### $cls (>= $cpus CPU, >= $mem MB, docker+file-transfer)"
  condor_status -pool c03-001-140.gridka.de \
    -constraint "(GPUs_DeviceName =?= \"$cls\") && (Arch == \"X86_64\") && HasDocker && HasFileTransfer && GPUs >= 1 && Cpus >= $cpus && Memory >= $mem" \
    -af:h Machine Name Cpus GPUs Memory State Activity 2>&1 | head -12
done
