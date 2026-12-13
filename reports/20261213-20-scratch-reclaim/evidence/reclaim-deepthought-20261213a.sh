#!/usr/bin/env bash
# compute/20261213-20 — deepthought CLEARED SCRATCH reclamation (R1-REMOTE-STORAGE-PROTOCOL §3)
# Two items that passed the §3 preconditions on 13 Dec 2026:
#   /ceph/dwong/cache  (apptainer cache only; keep the directory, ~/.apptainer/cache points into it)
#   /ceph/dwong/envs   (one 3.11 prefix env; no symlink into it, no open file, no pinned interpreter)
# HOLD (not touched): /ceph/dwong/deepthought_tasks_20261025 (contents are other-paper outputs),
#                     /work/dwong/current-main-20261125 (shares a git dir with five linked worktrees).
set -u
ROOT=/ceph/dwong/scratch_reclaim_20261213a
LOG=$ROOT/reclaim.log
mkdir -p "$ROOT"
log(){ echo "$*" | tee -a "$LOG"; }
dfb(){ df -B1 --output=avail /ceph | tail -1 | tr -d ' '; }
has_open(){ lsof +D "$1" 2>/dev/null | grep -q .; }
log "START $(date -u +%FT%TZ) host $(hostname) user $(id -un) remote-name=scratch-reclaim-dt-20261213a"
log "df_before_all $(dfb)"

# --- item 1: apptainer cache, tools' own command, keep the directory ---
ITEM=/ceph/dwong/cache/apptainer
BEFORE=$(dfb)
log "ITEM $ITEM method=apptainer-cache-clean start=$(date -u +%FT%TZ) df_before=$BEFORE"
if [ ! -d "$ITEM" ]; then
  log "ABSENT $ITEM"
elif has_open "$ITEM"; then
  log "HOLD $ITEM open-files-present"
else
  APPTAINER_CACHEDIR="$ITEM" apptainer cache clean --force >>"$LOG" 2>&1
  AFTER=$(dfb)
  log "DONE $ITEM end=$(date -u +%FT%TZ) df_after=$AFTER freed_df=$((AFTER - BEFORE))"
fi

# --- item 2: the 3.11 prefix env ---
ITEM=/ceph/dwong/envs
BEFORE=$(dfb)
log "ITEM $ITEM method=rm start=$(date -u +%FT%TZ) df_before=$BEFORE"
if [ ! -e "$ITEM" ]; then
  log "ABSENT $ITEM"
elif has_open "$ITEM"; then
  log "HOLD $ITEM open-files-present"
elif pgrep -af '[l]ucid_e651e836' >/dev/null 2>&1; then
  log "HOLD $ITEM process-uses-env"
else
  SIZE=$(du -sb "$ITEM" 2>/dev/null | cut -f1)
  rm -rf -- "$ITEM"
  AFTER=$(dfb)
  log "REMOVED bytes=$SIZE"
  log "DONE $ITEM end=$(date -u +%FT%TZ) df_after=$AFTER freed_df=$((AFTER - BEFORE))"
fi
log "END $(date -u +%FT%TZ) df_after_all $(dfb)"
echo ALLDONE > "$ROOT/ALLDONE"
