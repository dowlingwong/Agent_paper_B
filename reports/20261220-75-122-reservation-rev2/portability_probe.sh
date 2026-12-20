#!/bin/bash
# compute -75 add. 122 C: read-only device attributes for the 1b portability comparison (indices 5 and 6; all
# eight listed for context). Device attributes only: no process list, no other user's data, no writes, no GPU use.
set -u
echo "# probe_utc $(date -u +%Y-%m-%dT%H:%M:%SZ) host $(hostname -s)"
echo "--- nvidia-smi query A (identity, mode, driver)"
nvidia-smi --query-gpu=index,uuid,pci.bus_id,name,driver_version,vbios_version,compute_mode,persistence_mode,mig.mode.current,ecc.mode.current,memory.total --format=csv,noheader
echo "--- nvidia-smi query B (PCIe link, clocks, power limit)"
nvidia-smi --query-gpu=index,uuid,pcie.link.gen.max,pcie.link.gen.current,pcie.link.width.max,pcie.link.width.current,clocks.max.sm,clocks.max.memory,power.default_limit,power.limit --format=csv,noheader
echo "--- nvidia-smi -q PCI blocks for indices 5 and 6 (link generation/width: max, device max, host max, current)"
for i in 5 6; do
  echo "[index $i]"
  nvidia-smi -q -i "$i" | sed -n '/^    PCI$/,/^    Fan Speed/p' | grep -vE 'Fan Speed|Tx Throughput|Rx Throughput|Replays|Replay Number'
done
echo "--- sysfs (NUMA node, local CPUs, link) for the eight GPU functions"
for d in /proc/driver/nvidia/gpus/*; do
  p=$(basename "$d")
  s=/sys/bus/pci/devices/$p
  echo "[$p] numa_node=$(cat $s/numa_node) local_cpulist=$(cat $s/local_cpulist) max_link_speed=$(cat $s/max_link_speed) max_link_width=$(cat $s/max_link_width) current_link_speed=$(cat $s/current_link_speed) current_link_width=$(cat $s/current_link_width)"
done
echo "--- nvidia-smi topo -m (affinity matrix)"
nvidia-smi topo -m
echo "--- NUMA nodes"
ls -d /sys/devices/system/node/node* 2>&1
echo "--- driver/kernel"
head -1 /proc/driver/nvidia/version
uname -r
echo "# end"
