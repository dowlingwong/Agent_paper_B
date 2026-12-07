#!/bin/bash
# compute/20261207-02 — Kev-4B vs task-mean one-step decision value, CPU only.
# Runs from the frozen roster rebuilt byte-identically in roster-decision-20261207.
set -u
KEY=kev-decision-value-20261207-a1
ROOT=/ceph/dwong/qwen4_20261206
RUN=$ROOT/run-kev-decision-value-20261207
CO=$ROOT/repo-decision-20261207
OUT=$ROOT/scoring-out/$KEY
LOG=$RUN/$KEY.log
STATUS=$RUN/$KEY.status
DELIVERY_SHA=7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f

: > "$LOG"
: > "$STATUS"
rc=0
{
  echo "key $KEY"
  echo "task compute/20261207-02"
  echo "host $(hostname)"
  echo "user $(id -un)"
  echo "start_utc $(date -u +%FT%TZ)"
  echo "delivery_sha $DELIVERY_SHA"
  cd "$CO" || { echo "CHECKOUT_MISSING"; rc=90; }
  if [ "$rc" = 0 ]; then
    head=$(git rev-parse HEAD)
    echo "checkout_head $head"
    [ "$head" = "$DELIVERY_SHA" ] || { echo "HEAD_MISMATCH"; rc=91; }
  fi
  if [ "$rc" = 0 ]; then
    git fetch origin main 2>&1 | tail -2
    echo "origin_main $(git rev-parse origin/main)"
  fi
  if [ "$rc" = 0 ]; then
    test ! -e "$OUT" || { echo "OUTPUT_EXISTS"; rc=92; }
  fi
  if [ "$rc" = 0 ]; then
    mkdir "$OUT" || rc=93
  fi
  if [ "$rc" = 0 ]; then
    echo "roster_manifest_sha256 $(sha256sum $ROOT/roster-decision-20261207/manifest.json | cut -d' ' -f1)"
    echo "kev_dev_sha256 $(sha256sum $ROOT/scoring-inputs/pred-kev-4b-dev.jsonl | cut -d' ' -f1)"
    echo "release_receipt_sha256 $(sha256sum /work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev/RECEIPT.json | cut -d' ' -f1)"
    echo "python $(PYTHONPATH=$CO /home/dwong/anaconda3/bin/python3 -c 'import sys,numpy;print(sys.version.split()[0],numpy.__version__)' 2>&1)"
    echo "command: python -m r1.c3.train.kev_decision_value roster release_root pred-kev-4b-dev.jsonl out"
    start=$(date +%s)
    PYTHONPATH=$CO /home/dwong/anaconda3/bin/python3 -m r1.c3.train.kev_decision_value \
      "$ROOT/roster-decision-20261207" \
      /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
      "$ROOT/scoring-inputs/pred-kev-4b-dev.jsonl" \
      "$OUT/kev-decision-value.json"
    rc=$?
    end=$(date +%s)
    echo "elapsed_s $((end-start))"
    echo "score_rc $rc"
  fi
  if [ -e "$OUT/kev-decision-value.json" ]; then
    echo "output_sha256 $(sha256sum $OUT/kev-decision-value.json | cut -d' ' -f1)"
    echo "output_bytes $(stat -c %s $OUT/kev-decision-value.json)"
  fi
  echo "end_utc $(date -u +%FT%TZ)"
} >> "$LOG" 2>&1
echo "EXIT=$rc" > "$STATUS"
exit "$rc"
