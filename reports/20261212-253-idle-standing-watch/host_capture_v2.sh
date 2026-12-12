#!/bin/sh
# Read-only host capture for the Paper B Compute standing watch. No lease, no run, no write on the host.
set -u
echo "## hostname"; hostname
echo "## utc"; date -u +%FT%TZ
echo "## uptime"; uptime
echo "## nproc"; nproc
echo "## memory_gib"; free -g | head -2
echo "## gpu"; nvidia-smi --query-gpu=index,name,memory.total,memory.used,utilization.gpu,driver_version --format=csv,noheader 2>&1 | head -12
echo "## gpu_apps"; nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader 2>&1 | head -20
echo "## df"; df -h / /work /ceph /data1 2>/dev/null | awk 'NR==1 || /\/$|\/work|\/ceph|\/data1/'
echo "## tmux"; tmux ls 2>&1 | head -20
echo "## own_processes"; ps -u "$(id -un)" -o pid,etime,pcpu,pmem,args --sort=-pmem 2>/dev/null | head -20
