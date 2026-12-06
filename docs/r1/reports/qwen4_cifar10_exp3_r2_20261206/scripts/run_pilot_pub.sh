#!/bin/bash
set -uo pipefail
R=/data1/zli538/paperb_qwen4_20261206/exp3-r2
REPO=$R/repo-pub
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
SPEC_SHA=d58379103917a4cef8f60a909c73654230142128bb8f24ae1a0b7745922f0016
DATA_SHA=ac954e82b5bfefb4065d99fd835fffbf0b2a686c74b6e088648ea4af79c87e6f
CG=/sys/fs/cgroup/user.slice/user-1008.slice/user@1008.service/app.slice/qwen4-exp3-r2-pilot-20261206.scope
STATUS=$R/logs/pilot-pub.status
LOG=$R/logs/pilot-pub.log
mkdir -p "$R/attempts" "$R/logs"
exec > "$LOG" 2>&1
STEP=start
finish() { rc=$?; echo "EXIT=$rc STEP=$STEP $(date -u +%FT%TZ)" > "$STATUS"; }
trap finish EXIT
cd "$REPO" || exit 11
echo "PILOT_START $(date -u +%FT%TZ) host=$(hostname)"
for start in 33110101 33110102 33110103 33110104 33110105 33110106 33110107 33110108; do
  for arm in qwen4_35b_a3b gemma4_31b; do
    STEP="$arm/$start"
    case "$arm" in
      qwen4_35b_a3b) SRV="$R/servers/qwen4_35b_a3b-b/server-receipt.json" ;;
      gemma4_31b)    SRV="$R/servers/gemma4_31b-b/server-receipt.json" ;;
    esac
    SRV_SHA=$("$PY" -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$SRV")
    OUT="$R/attempts/${arm}-${start}-r2"
    if [ -f "$OUT/attempt.json" ]; then
      echo "SKIP_EXISTING $arm $start $(date -u +%FT%TZ)"
      continue
    fi
    echo "RUN $arm $start $(date -u +%FT%TZ)"
    "$PY" -m r1.scripts.qwen4_cifar_pilot --spec-sha256 "$SPEC_SHA" run       --harness "$R/harness" --data-sha256 "$DATA_SHA"       --original-data-manifest "/data1/zli538/paperb_qwen4_20261206/exp3/cifar10-source/data_manifest.json"       --arm "$arm" --start "$start" --attempt 1       --server "$SRV" --server-sha256 "$SRV_SHA"       --gpu-lock /data1/zli538/r1_locks/gpu7.lock --lease-log "$R/lease.jsonl"       --cgroup "$CG" --memory-limit 16G --cpus 0 1 2 3       --interpreter "$PY" --out "$OUT"
    rc=$?
    echo "EXIT $arm $start rc=$rc $(date -u +%FT%TZ)"
    if [ "$rc" -ne 0 ]; then
      echo "PILOT_STOPPED $arm $start rc=$rc $(date -u +%FT%TZ)"
      exit "$rc"
    fi
  done
done
echo "PILOT_DONE $(date -u +%FT%TZ)"
exit 0
