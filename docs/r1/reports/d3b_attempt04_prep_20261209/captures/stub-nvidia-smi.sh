#!/usr/bin/env bash
# Test-only stub: every Ada card looks foreign-occupied. Never installed on PATH
# outside this dry run.
args="$*"
idx=""
prev=""
for a in $args; do
  if [ "$prev" = "-i" ]; then idx="$a"; fi
  prev="$a"
done
case "$args" in
  *--query-gpu=uuid*)
    case "$idx" in
      0) echo "GPU-9be33fd1-8eeb-497d-772a-87362d6720be";;
      1) echo "GPU-aa340032-6f94-9783-8f3d-50a15da47a6f";;
      2) echo "GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154";;
      3) echo "GPU-5d61f1bc-1a65-f322-6feb-3aeaf6051f94";;
      4) echo "GPU-379470db-a02e-893a-57a0-71b119173890";;
      5) echo "GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d";;
      6) echo "GPU-3b36edea-1a09-a37e-aa42-8277c7319e77";;
      7) echo "GPU-3719bd35-06de-4674-7c7a-e56136fed589";;
    esac;;
  *--query-gpu=memory.used*) echo "512";;
  *--query-compute-apps=pid*) echo "99999";;
esac
