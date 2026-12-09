#!/usr/bin/env bash
# Test-only stub for the D.3b attempt-05 dry runs.  It is never installed on
# the production PATH; the dry-run script puts its directory first only for the
# child process.  Scenario A: an empty card (2).  Scenario B: no empty card,
# cards 0-2 have ~45 GiB free (shared admission).  Scenario C: no empty card
# and no card has 34 GiB free (the launcher must keep waiting).  Scenario D:
# pinned card 0 with a co-tenant and 45 GiB free (pinned shared admission).
set -uo pipefail
SCENARIO=${STUB_SCENARIO:?}
args="$*"
idx=""
prev=""
for a in $args; do
  if [ "$prev" = "-i" ]; then idx="$a"; fi
  prev="$a"
done
uuid() {
  case "$1" in
    0) echo "GPU-9be33fd1-8eeb-497d-772a-87362d6720be";;
    1) echo "GPU-aa340032-6f94-9783-8f3d-50a15da47a6f";;
    2) echo "GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154";;
    3) echo "GPU-5d61f1bc-1a65-f322-6feb-3aeaf6051f94";;
    4) echo "GPU-379470db-a02e-893a-57a0-71b119173890";;
    5) echo "GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d";;
    6) echo "GPU-3b36edea-1a09-a37e-aa42-8277c7319e77";;
    7) echo "GPU-3719bd35-06de-4674-7c7a-e56136fed589";;
  esac
}
used() {
  case "$SCENARIO" in
    A)
      if [ "$1" = "2" ]; then echo 5; else echo 40000; fi;;
    B)
      case "$1" in
        0|1|2) echo 3371;;
        3|4|5) echo 22560;;
        *) echo 512;;
      esac;;
    C)
      echo 25000;;
    D)
      if [ "$1" = "0" ]; then echo 3371; else echo 40000; fi;;
    *) echo 99999;;
  esac
}
has_pid() {
  case "$SCENARIO" in
    A) [ "$1" != "2" ];;
    B) :;;
    C) :;;
    D) [ "$1" = "0" ];;
    *) :;;
  esac
}
case "$args" in
  *--query-gpu=uuid*)
    uuid "$idx";;
  *--query-gpu=memory.total*)
    echo 49140;;
  *--query-gpu=memory.used*)
    used "$idx";;
  *--query-compute-apps=pid,used_memory*)
    if has_pid "$idx"; then echo "$((90000 + idx)), $(used "$idx")"; fi;;
  *--query-compute-apps=pid*)
    if has_pid "$idx"; then echo "$((90000 + idx))"; fi;;
  *)
    echo "stub: unsupported query: $args" >&2; exit 2;;
esac
