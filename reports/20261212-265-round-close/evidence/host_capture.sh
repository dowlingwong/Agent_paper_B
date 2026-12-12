#!/bin/sh
set -u
echo "## hostname"; hostname
echo "## utc"; date -u +%FT%TZ
echo "## nproc"; nproc
echo "## memory_gib"; free -g | head -2
echo "## gpu"; nvidia-smi --query-gpu=index,name,memory.total,memory.used,utilization.gpu,driver_version --format=csv,noheader 2>&1 | head -12
echo "## gpu_apps"; nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader 2>&1 | head -20
echo "## tmux"; tmux ls 2>&1 | head -20
