echo "utc=$(date -u +%FT%TZ) host=$(hostname) user=$(id -un)"
echo "--- uptime ---"; uptime
echo "--- cpus ---"; nproc
echo "--- mem GiB ---"; free -g
echo "--- gpus (index,name,used,total,util) ---"; nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv,noheader 2>&1
echo "--- gpu compute apps aggregate ---"; nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader 2>/dev/null | awk -F', ' '{n++; s+=$2} END{printf "count=%d used_mib=%d\n", n, s}'
echo "--- disk ---"; df -h / /work /ceph /data1 2>/dev/null
echo "--- tmux ---"; tmux ls 2>&1
echo "--- our paperb-pattern processes ---"; ps -u "$(id -un)" -o pid,etime,args 2>/dev/null | grep -Ei 'paperb|paperB|d3b|a4_|hpo_|llama|vllm|run_' | grep -vE 'grep|codex|vscode|extensionHost|code-server' | head -20
echo "--- our python process count ---"; pgrep -u "$(id -un)" -f python 2>/dev/null | wc -l
