set +e
echo "=== date/host ==="
date -u +%FT%TZ; hostname; id -un
echo "=== uptime/load ==="
uptime
echo "=== nproc ==="
nproc
echo "=== free ==="
free -g
echo "=== nvidia-smi gpu ==="
nvidia-smi --query-gpu=index,name,driver_version,memory.total,memory.used,utilization.gpu --format=csv,noheader 2>&1
echo "=== nvidia-smi apps (pid,mem) with user ==="
nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader 2>&1 | while IFS=, read -r pid mem; do
  pid=$(echo "$pid" | tr -d ' '); mem=$(echo "$mem" | sed 's/^ *//')
  [ -z "$pid" ] && continue
  u=$(ps -o user= -p "$pid" 2>/dev/null | tr -d ' ')
  echo "$pid ${u:-gone} $mem"
done
echo "=== df ==="
df -h / /work /ceph /data1 /home 2>&1 | grep -v '^Filesystem' | sort -u
echo "=== tmux ==="
tmux ls 2>&1
echo "=== own procs (dwong/dowling/zli538) ==="
ps -u "$(id -un)" -o pid,etime,pcpu,rss,args --no-headers 2>/dev/null | cut -c1-180 | head -25
echo "=== any paperb-ish procs, truncated ==="
ps -eo pid,user,etime,pcpu,rss,args --no-headers 2>/dev/null | grep -Ei 'paperb|d3a_|d3b_|d3c_|a4_|p4_|hpo|g5_|g1b' | grep -v grep | cut -c1-180 | head -15
