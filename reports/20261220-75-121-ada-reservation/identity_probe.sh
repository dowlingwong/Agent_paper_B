#!/bin/bash
# compute -75 add. 121: read-only Ada card identity check (all eight cards).
# Reads only device attributes. No process list, no other user's data, no writes.
set -u
echo "# probe_utc $(date -u +%Y-%m-%dT%H:%M:%SZ) host $(hostname -s)"
echo "--- nvidia-smi query (index, uuid, pci, name, compute_mode, driver, persistence)"
nvidia-smi --query-gpu=index,uuid,pci.bus_id,name,compute_mode,driver_version,persistence_mode --format=csv,noheader
echo "--- nvidia-smi -q identity (GPU block header, UUID, Minor Number)"
nvidia-smi -q | grep -E '^GPU [0-9A-Fa-f]{8}:|^    GPU UUID|^    Minor Number'
echo "--- /proc/driver/nvidia/gpus/*/information (independent driver view)"
for d in /proc/driver/nvidia/gpus/*; do
  echo "[$(basename "$d")]"
  grep -E '^(GPU UUID|Device Minor|Bus Location|Model):' "$d/information"
done
echo "--- device nodes (major 195)"
ls -l /dev/nvidia[0-9]* /dev/nvidiactl /dev/nvidia-uvm 2>&1
echo "--- driver params"
grep -E '^(ModifyDeviceFiles|DeviceFileUID|DeviceFileGID|DeviceFileMode):' /proc/driver/nvidia/params
echo "--- driver version file"
head -1 /proc/driver/nvidia/version
echo "--- cgroup version of /sys/fs/cgroup"
stat -f -c '%T' /sys/fs/cgroup
echo "# end"
