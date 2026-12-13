#!/usr/bin/env bash
# Read-only host inventory capture for compute/20261213-01.
# No submission, no sudo, no credential-file content. Run from the evidence dir.
set -u
SSH="ssh -o BatchMode=yes -o ConnectTimeout=10 -o LogLevel=ERROR"
OUT=$(cd "$(dirname "$0")" && pwd)

common='hostname; id -un; id -u; nproc; uptime; free -g; df -h /work /ceph 2>/dev/null | tail -2; nvidia-smi --query-gpu=index,name,memory.total,memory.used,utilization.gpu --format=csv,noheader; echo TMUX; tmux list-sessions 2>&1; echo PAPERB_PS; ps -eo pid,ppid,lstart,user,args | grep -E "paperb|d3b|a4_|hpo_|theory_diag|t1_tasl|release_driver" | grep -v grep; echo END'

$SSH deepthought "$common; echo CONDOR_Q; condor_q -all 2>&1 | tail -6; echo CONDOR_GPU; condor_status -af:h Name Gpus GpusFree State Activity 2>&1 | grep -v ' 0 ' ; echo PYTEST_ID; ps -o pid,ppid,lstart,etime,user,args -p 3951598 2>&1; readlink /proc/3951598/cwd 2>&1; echo STEP5_KEY; stat -c 'mode=%a size=%s mtime=%y owner=%U' /home/dwong/STEP_API_KEY 2>&1" > "$OUT/host-deepthought.txt" 2>&1

$SSH deepthought2 "$common; echo GPU_APPS; nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader; for p in \$(nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>/dev/null); do ps -o pid,user,lstart,args -p \$p | tail -1 | cut -c1-200; done" > "$OUT/host-deepthought2.txt" 2>&1

$SSH tasl2 "$common; echo LOCKS; ls -la ~/r1_locks 2>&1" > "$OUT/host-tasl2.txt" 2>&1

$SSH tasl7 "$common; echo LOCKS; ls -la ~/r1_locks 2>&1" > "$OUT/host-tasl7.txt" 2>&1

$SSH ada_server "$common; echo PANES; tmux list-panes -a -F '#{session_name} #{pane_id} dead=#{pane_dead} cmd=#{pane_current_command} start=#{pane_start_command}' 2>&1; echo GPU_APPS; nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader 2>&1; echo WHO; who 2>&1" > "$OUT/host-ada_server.txt" 2>&1

echo "captured $(date -u +%FT%TZ)" > "$OUT/captured_at.txt"
