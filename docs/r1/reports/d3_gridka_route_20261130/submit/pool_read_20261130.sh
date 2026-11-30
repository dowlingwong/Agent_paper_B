#!/bin/bash
# 3-hourly GPU pool read (compute/20261129-21 cadence, rewritten by compute/20261130-02).
#
# GridKa's `Start` and `Requirements` are job-dependent: `condor_status -af Start`
# prints `undefined`, which is NOT false. This read therefore:
#   * aggregates GPU ads per MACHINE (unique DetectedGPUs) instead of summing the
#     partitionable-slot `GPUs` field, which is a per-pslot view and overcounts;
#   * prints each slot's raw Start/Requirements expression;
#   * for each named job runs the pool-aware `condor_q <job> -better-analyze -pool`
#     (the pool's own match analysis, including "would match if drained"), and
#   * reports the observed `RemoteHost`/`AssignedGPUs` or "no running match observed".
#
#   pool_read_20261130.sh [job-id ...]
set -uo pipefail
POOL=${POOL:-c03-001-140.gridka.de}
STAMP=$(date -u +%FT%TZ)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
echo "# GPU pool read $STAMP host=$(hostname) user=$(id -un) pool=$POOL"
echo
condor_status -pool "$POOL" -constraint 'GPUs_DeviceName =!= undefined' -json > "$TMP/pool.json" 2>"$TMP/pool.err" \
  || { echo "STOP: condor_status failed"; cat "$TMP/pool.err"; exit 2; }
python3 - "$TMP/pool.json" <<'PY'
import json, sys
ads = json.load(open(sys.argv[1]))
machines = {}
for a in ads:
    m = a.get("Machine", "?")
    d = machines.setdefault(m, {"models": set(), "gpus": set(), "pslots": 0,
                                "unclaimed_pslots": 0, "advertised_unclaimed_gpus": 0,
                                "cpus": 0, "memory": 0, "states": set(), "start": "",
                                "requirements": "", "total_gpus": 0})
    if a.get("GPUs_DeviceName"):
        d["models"].add(a["GPUs_DeviceName"])
    if a.get("PartitionableSlot"):
        d["pslots"] += 1
        for g in a.get("DetectedGPUs") or []:
            d["gpus"].add(g)
        if a.get("State") == "Unclaimed" and a.get("Activity") == "Idle":
            d["unclaimed_pslots"] += 1
            d["advertised_unclaimed_gpus"] += int(a.get("GPUs") or 0)
        d["total_gpus"] = max(d["total_gpus"], int(a.get("TotalGPUs") or 0))
        d["cpus"] = max(d["cpus"], int(a.get("TotalSlotCPUs") or a.get("Cpus") or 0))
        d["memory"] = max(d["memory"], int(a.get("TotalSlotMemory") or a.get("Memory") or 0))
        if not d["start"] and a.get("Start"):
            d["start"] = str(a["Start"])
        if not d["requirements"] and a.get("Requirements"):
            d["requirements"] = str(a["Requirements"])
    d["states"].add(f"{a.get('State')}/{a.get('Activity')}")
print("## Per-machine GPU summary")
print("machine | gpu_models | machine_gpus | pslots | unclaimed_pslots | advertised_unclaimed_gpus | cpus | memory_mb | states")
print("---|---|---:|---:|---:|---:|---:|---:|---")
for m, d in sorted(machines.items()):
    machine_gpus = (d["total_gpus"] // d["pslots"]) if d["pslots"] else 0
    if machine_gpus == 0:
        machine_gpus = len(d["gpus"])
    print(f"{m} | {','.join(sorted(d['models']))} | {machine_gpus} | {d['pslots']} | "
          f"{d['unclaimed_pslots']} | {d['advertised_unclaimed_gpus']} | {d['cpus']} | {d['memory']} | "
          f"{','.join(sorted(d['states']))}")
print()
print("Note: `machine_gpus` is the machine's `TotalGPUs` divided by its partitionable-slot "
      "count (the pslot field is a partition view); `advertised_unclaimed_gpus` "
      "sums the partitionable slots' `GPUs` field and is a partition view, not an additive "
      "free-GPU count. The pool's own job analysis below is authoritative for a concrete job.")
print()
print("## Per-slot admission expressions (raw; job-dependent, `undefined` is not false)")
for a in sorted(ads, key=lambda x: (x.get("Machine", ""), x.get("Name", ""))):
    print(f"### {a.get('Name','?')} state={a.get('State')}/{a.get('Activity')} "
          f"gpus={a.get('GPUs')} cpus={a.get('Cpus')} memory={a.get('Memory')}")
    print(f"Start: {str(a.get('Start',''))[:240]}")
    print(f"Requirements: {str(a.get('Requirements',''))[:160]}")
    print(f"WithinResourceLimits: {str(a.get('WithinResourceLimits',''))[:120]}")
PY
echo
echo "## Job observations and pool-aware analysis"
if [ "$#" -eq 0 ]; then
  echo "(no job ids given)"
else
  for job in "$@"; do
    echo "### job $job"
    condor_q "$job" -af:h ClusterId ProcId JobStatus RemoteHost AssignedGPUs LastMatchTime 2>&1
    host=$(condor_q "$job" -af RemoteHost 2>/dev/null | tr -d ' \n')
    if [ -n "$host" ] && [ "$host" != "undefined" ]; then
      echo "observed_match=RemoteHost $host"
    else
      echo "observed_match=NONE (no RemoteHost at $STAMP; see the pool analysis below)"
    fi
    condor_history "$job" -af:h ClusterId JobStatus ExitCode AssignedGPUs LastRemoteHost 2>/dev/null | head -3
    echo "--- condor_q -better-analyze -pool $POOL ---"
    condor_q "$job" -better-analyze -pool "$POOL" 2>&1 | tail -22
    echo
  done
fi
echo "## Requirement-level matches for the two GridKa GPU classes (probe shape)"
for spec in "Tesla V100S-PCIE-32GB:1:2048" "NVIDIA A100-PCIE-40GB:1:2048"; do
  cls=${spec%%:*}; rest=${spec#*:}; cpus=${rest%%:*}; mem=${rest#*:}
  echo "### $cls (>= $cpus CPU, >= $mem MB, docker+file-transfer)"
  condor_status -pool "$POOL" \
    -constraint "(GPUs_DeviceName =?= \"$cls\") && (Arch == \"X86_64\") && HasDocker && HasFileTransfer && GPUs >= 1 && Cpus >= $cpus && Memory >= $mem" \
    -af:h Machine Name Cpus GPUs Memory State Activity 2>&1 | head -20
done
