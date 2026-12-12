set -u
me=$(id -un)
echo "## hostname"; hostname
echo "## utc"; date -u +%FT%TZ
echo "## nproc"; nproc
echo "## memory_gib"; free -g | head -2
echo "## gpu"; nvidia-smi --query-gpu=index,name,memory.total,memory.used,utilization.gpu,driver_version --format=csv,noheader 2>&1 | head -12
echo "## gpu_apps"; nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader 2>&1 | head -20
echo "## tmux"; tmux ls 2>&1 | head -20
echo "## our_procs"; pgrep -u "$me" -af '(r1\.c3|test_release|g5_tasl|run_t0|run_sweep2|a4_|paperb)' 2>/dev/null | cut -c1-220 | head -20
echo "## disk"; df -h /work /ceph /data1 /home 2>&1 | head -12
