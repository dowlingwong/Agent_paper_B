#!/bin/bash
# 3-hourly GPU pool read (compute/20261129-21 cadence, rewritten by compute/20261130-02).
#
# GridKa's `Start` and `Requirements` are job-dependent: `condor_status -af Start`
# prints `undefined`, which is NOT false. This read therefore:
#   * aggregates GPU ads per MACHINE: `machine_gpus` is the unique `DetectedGPUs`
#     count (7 on c03-001-159, 8 on the A100s) and `free_gpus` is the largest
#     `GPUs` field among unclaimed/idle partitionable slots (a pslot is a partition
#     view, so summing pslots overcounts);
#   * prints each slot's full raw Start/Requirements/WithinResourceLimits expression
#     and the evaluated `Start`/`Requirements`/`WithinResourceLimits` values (an
#     evaluated `undefined` is job-dependent, not false);
#   * for each named job runs the pool-aware `condor_q <job> -better-analyze -pool`
#     (the pool's own match analysis, including "would match if drained"), and
#   * reports the observed `RemoteHost`/`AssignedGPUs`, the completed history, or
#     "no running match observed".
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

def detected_set(value):
    items = value if isinstance(value, list) else str(value or "").split(",")
    out = set()
    for item in items:
        item = str(item).strip().strip("{}")
        if item:
            out.add(item.replace("GPUs_GPU_", "GPU-"))
    return out

ads = json.load(open(sys.argv[1]))
machines = {}
for a in ads:
    m = a.get("Machine", "?")
    d = machines.setdefault(m, {"models": set(), "gpus": set(), "pslots": 0,
                                "unclaimed_pslots": 0, "free_gpus": 0,
                                "advertised_pslot_gpus": 0, "cpus": 0, "memory": 0,
                                "states": set(), "start": "", "requirements": "",
                                "wrl": ""})
    if a.get("GPUs_DeviceName"):
        d["models"].add(a["GPUs_DeviceName"])
    if a.get("PartitionableSlot"):
        d["pslots"] += 1
        d["gpus"] |= detected_set(a.get("DetectedGPUs"))
        if a.get("State") == "Unclaimed" and a.get("Activity") == "Idle":
            d["unclaimed_pslots"] += 1
            d["advertised_pslot_gpus"] += int(a.get("GPUs") or 0)
            d["free_gpus"] = max(d["free_gpus"], int(a.get("GPUs") or 0))
        d["cpus"] = max(d["cpus"], int(a.get("TotalSlotCPUs") or a.get("Cpus") or 0))
        d["memory"] = max(d["memory"], int(a.get("TotalSlotMemory") or a.get("Memory") or 0))
        if not d["start"] and a.get("Start"):
            d["start"] = str(a["Start"])
        if not d["requirements"] and a.get("Requirements"):
            d["requirements"] = str(a["Requirements"])
        if not d["wrl"] and a.get("WithinResourceLimits"):
            d["wrl"] = str(a["WithinResourceLimits"])
    d["states"].add(f"{a.get('State')}/{a.get('Activity')}")
print("## Per-machine GPU summary")
print("machine | gpu_models | machine_gpus | free_gpus | pslots | unclaimed_pslots | advertised_pslot_gpus | cpus | memory_mb | states")
print("---|---|---:|---:|---:|---:|---:|---:|---:|---")
for m, d in sorted(machines.items()):
    print(f"{m} | {','.join(sorted(d['models']))} | {len(d['gpus'])} | {d['free_gpus']} | "
          f"{d['pslots']} | {d['unclaimed_pslots']} | {d['advertised_pslot_gpus']} | {d['cpus']} | "
          f"{d['memory']} | {','.join(sorted(d['states']))}")
print()
print("Note: `machine_gpus` is the unique `DetectedGPUs` count; `free_gpus` is the largest "
      "unclaimed/idle partitionable slot's `GPUs` field (a partition view, not an additive "
      "count). `advertised_pslot_gpus` sums the pslot views and is shown only to expose the "
      "overcount. The pool's own job analysis below is authoritative for a concrete job.")
print()
print("## Per-slot raw admission expressions (full; job-dependent, `undefined` is not false)")
for a in sorted(ads, key=lambda x: (x.get("Machine", ""), x.get("Name", ""))):
    print(f"### {a.get('Name','?')} state={a.get('State')}/{a.get('Activity')} "
          f"gpus={a.get('GPUs')} cpus={a.get('Cpus')} memory={a.get('Memory')}")
    print(f"Start: {a.get('Start','')}")
    print(f"Requirements: {a.get('Requirements','')}")
    print(f"WithinResourceLimits: {a.get('WithinResourceLimits','')}")
PY
echo
echo "## Evaluated admission values (an evaluated `undefined` is job-dependent, not false)"
condor_status -pool "$POOL" -constraint 'GPUs_DeviceName =!= undefined' \
  -af:h Machine Name State Activity Start Requirements WithinResourceLimits 2>&1
echo
echo "## Job observations and pool-aware analysis"
if [ "$#" -eq 0 ]; then
  echo "(no job ids given)"
else
  for job in "$@"; do
    echo "### job $job"
    condor_q "$job" -af:h ClusterId ProcId JobStatus RemoteHost AssignedGPUs LastMatchTime 2>&1
    host=$(condor_q "$job" -af RemoteHost 2>/dev/null | tr -d ' \n')
    hist_status=$(condor_history "$job" -af JobStatus 2>/dev/null | tr -d ' \n' | head -1)
    if [ -n "$host" ] && [ "$host" != "undefined" ]; then
      echo "observed_match=RemoteHost $host"
    elif [ "$hist_status" = "4" ]; then
      echo "observed_match=COMPLETED (condor_history JobStatus 4; see the history line below)"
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
    -af:h Machine Name Cpus GPUs Memory State Activity 2>&1
done
