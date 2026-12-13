#!/bin/bash
# compute/20261213-20 — Ada CLEARED SCRATCH reclamation (R1-REMOTE-STORAGE-PROTOCOL §3)
# Literal allow-list only. Any failed precondition -> HOLD, no removal.
set -u
ROOT=/data1/zli538/scratch_reclaim_20261213a
LOG=$ROOT/reclaim.log
ITEMS=(
"/data1/zli538/paperb_qwen4_20261206/models3|rm"
"/data1/zli538/paperb_p4_20261127/uvcache|uvcache"
"/data1/zli538/paperb_qwen4_20261206/models|rm"
"/data1/zli538/paperb_qwen4_20261206/models2|rm"
"/data1/zli538/a4_build_inputs_20261211k|rm"
"/data1/zli538/a4_build_inputs_20261211j|rm"
"/data1/zli538/a4_preflight_20261211f|rm"
"/data1/zli538/a4_preflight_20261211h|rm"
"/data1/zli538/a4_preflight_20261211g|rm"
"/data1/zli538/a4_preflight_20261211e|rm"
"/data1/zli538/a4_preflight_20261211c|rm"
"/data1/zli538/a4_preflight_20261211|rm"
"/data1/zli538/a4_preflight_20261211d|rm"
)
log(){ echo "$*" | tee -a "$LOG"; }
dfb(){ df -B1 --output=avail /data1 | tail -1 | tr -d ' '; }
symlinks_dump=$ROOT/symlinks.txt
log "START $(date -u +%FT%TZ) host $(hostname) user $(id -un)"
log "df_before_all $(dfb)"
find /data1/zli538 /home/zli538 -xdev -type l -printf '%p\t%l\n' 2>/dev/null > "$symlinks_dump"
log "symlink_snapshot $(wc -l < "$symlinks_dump")"
check_ext_symlinks(){
  python3 - "$1" "$symlinks_dump" <<'PY'
import os,sys
cand=sys.argv[1]; snap=sys.argv[2]; hits=[]
for line in open(snap,errors='replace'):
    p,_,t=line.rstrip('\n').partition('\t')
    if not t: continue
    # resolve relative links against their directory
    tt=t if os.path.isabs(t) else os.path.normpath(os.path.join(os.path.dirname(p),t))
    tt=os.path.realpath(tt)
    if tt==cand or tt.startswith(cand+'/'):
        if not os.path.realpath(p).startswith(cand+'/'):
            hits.append((p,tt))
for p,tt in hits[:5]: print('HIT %s -> %s'%(p,tt))
print('EXTERNAL_HITS %d'%len(hits))
PY
}
for entry in "${ITEMS[@]}"; do
  p=${entry%%|*}; method=${entry##*|}
  start=$(date -u +%FT%TZ); before=$(dfb)
  log "ITEM $p method=$method start=$start df_before=$before"
  case "$p" in
    /data1/zli538/paperb_qwen4_20261206/models3|/data1/zli538/paperb_p4_20261127/uvcache|/data1/zli538/paperb_qwen4_20261206/models|/data1/zli538/paperb_qwen4_20261206/models2|/data1/zli538/a4_build_inputs_20261211k|/data1/zli538/a4_build_inputs_20261211j|/data1/zli538/a4_preflight_20261211f|/data1/zli538/a4_preflight_20261211h|/data1/zli538/a4_preflight_20261211g|/data1/zli538/a4_preflight_20261211e|/data1/zli538/a4_preflight_20261211c|/data1/zli538/a4_preflight_20261211|/data1/zli538/a4_preflight_20261211d) : ;;
    *) log "HOLD not-in-allowlist"; continue ;;
  esac
  if [ ! -e "$p" ] || [ -L "$p" ]; then log "HOLD absent-or-symlink"; continue; fi
  if [ "$(realpath -e -- "$p" 2>/dev/null)" != "$p" ]; then log "HOLD realpath-mismatch $(realpath -e -- "$p" 2>/dev/null)"; continue; fi
  if [ "$(stat -c %U -- "$p")" != "zli538" ]; then log "HOLD owner=$(stat -c %U -- "$p")"; continue; fi
  timeout 150 lsof -nP +D "$p" >/tmp/lsof.$$ 2>/dev/null; lrc=$?
  if [ "$lrc" -eq 124 ]; then log "HOLD lsof-timeout"; continue; fi
  if [ "$lrc" -gt 1 ]; then log "HOLD lsof-error rc=$lrc"; continue; fi
  nopen=$(tail -n +2 /tmp/lsof.$$ | wc -l); rm -f /tmp/lsof.$$
  if [ "$nopen" -ne 0 ]; then log "HOLD open-files=$nopen"; continue; fi
  sres=$(check_ext_symlinks "$p"); echo "$sres" | tee -a "$LOG"
  if ! echo "$sres" | grep -q '^EXTERNAL_HITS 0$'; then log "HOLD external-symlink"; continue; fi
  size=$(du -sb -- "$p" 2>/dev/null | cut -f1)
  if [ "$method" = "uvcache" ]; then
    UV=/home/zli538/.local/bin/uv
    if ! "$UV" cache clean --cache-dir "$p" >>"$LOG" 2>&1; then log "HOLD uv-clean-failed"; continue; fi
  else
    rm -rf --one-file-system -- "$p" 2>>"$LOG"
  fi
  if [ -e "$p" ]; then
    left=$(du -sb -- "$p" 2>/dev/null | cut -f1)
    log "PARTIAL path-still-exists left_bytes=$left"
  else
    log "REMOVED bytes=$size"
  fi
  after=$(dfb); end=$(date -u +%FT%TZ)
  log "DONE $p end=$end df_after=$after freed_df=$((after-before))"
done
log "END $(date -u +%FT%TZ) df_after_all $(dfb)"
echo ALLDONE > "$ROOT/ALLDONE"
