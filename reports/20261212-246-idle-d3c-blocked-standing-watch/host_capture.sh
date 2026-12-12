#!/bin/bash
# read-only host capture for compute round 246
set -u
for h in deepthought deepthought2 tasl7 ada_server; do
  echo "===== $h ====="
  timeout 30 ssh -o BatchMode=yes -o ConnectTimeout=10 "$h" '
    hostname; date -u +%FT%TZ
    uptime; nproc
    free -g | head -2
    df -h /work /ceph / /home /data1 2>/dev/null | tail -4
    nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv,noheader
    echo "--compute-apps--"
    nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader 2>/dev/null
    echo "--tmux--"
    tmux ls 2>&1 | head -10
    echo "--own-paperb-processes--"
    ps -u dwong -o pid,etime,args --no-headers 2>/dev/null | grep -Ei "paperb|hpo|a4_|d3b|d3c|g5_|r1/scripts" | grep -v grep | head -5
    ps -u dowling -o pid,etime,args --no-headers 2>/dev/null | grep -Ei "paperb|hpo|a4_|d3b|d3c|g5_|r1/scripts" | grep -v grep | head -5
  ' 2>&1 | grep -v "WARNING: connection\|vulnerable to\|openssh.com/pq"
done
echo "===== tasl2 ====="
timeout 30 ssh -o BatchMode=yes -o ConnectTimeout=10 dowling@100.120.160.70 '
  hostname; date -u +%FT%TZ
  uptime; nproc
  free -g | head -2
  df -h / 2>/dev/null | tail -1
  nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv,noheader
  echo "--compute-apps--"
  nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader 2>/dev/null
  echo "--tmux--"
  tmux ls 2>&1 | head -10
  ps -u dowling -o pid,etime,args --no-headers 2>/dev/null | grep -Ei "paperb|hpo|a4_|d3b|d3c|g5_|r1/scripts" | grep -v grep | head -5
' 2>&1 | grep -v "WARNING: connection\|vulnerable to\|openssh.com/pq"
