#!/bin/bash
# A100-Q rev 3 · a100q-01-entry · single literal submit-and-record script for the COORDINATOR (add. 151 item 2).
# DRAFT, INACTIVE. It refuses to run until (1) Science has accepted A100-Q, recorded in the receipt file below,
# (2) the Coordinator has replaced the ROUTE line with its existing authorized submit route (literal, no
# variables), and (3) the payload digests match. One submission, no retry. The intent is journaled BEFORE
# submission. A failed or ambiguous submit is reconciled from the live queue/history, never resubmitted.
# a100q-02-vacate gets its own copy only after a100q-01-entry PASSes (stage order; earmark 720 each).
set -euo pipefail
P=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/a100q-rev3-payload   # frozen copy
RECEIPT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/a100q-rev3-payload/SCIENCE_ACCEPT_A100Q.txt
REC=/Users/wongdowling/Documents/agent_paper_B/tools/start_workers.py
ROUTE="__COORDINATOR_ROUTE__"   # replace with the existing authorized submit route (literal) before use
test "$ROUTE" != "__COORDINATOR_ROUTE__" || { echo "REFUSE: submit route not filled in"; exit 2; }
test -s "$RECEIPT" || { echo "REFUSE: no Science acceptance of A100-Q recorded"; exit 2; }
echo "5b1733a591602251c1749f89a9d75c47df7bfbcbdedff3ca9bad59b49e3ecbe4  $P/a100q-01-entry.sub" | shasum -a 256 -c -
echo "588610772059d84835ed11c4e4fda6d3a70790b536e08d8ecc10fbe88490fe85  $P/b4f_a100q_probe.py" | shasum -a 256 -c -
# 1. intent (stable key = +PbcKey in the ad), BEFORE submission
printf '{"task":"compute/20261219-75","host":"topas","kind":"htcondor","key":"a100q-01-entry"}\n' \
  | python3 "$REC" --compute-event intent
# 2. the one submission (the route runs condor_submit on the frozen .sub with the probe beside it)
OUT=$($ROUTE condor_submit -terse "$P/a100q-01-entry.sub" 2>&1) || { echo "AMBIGUOUS: $OUT"; echo "reconcile by +PbcKey; never resubmit"; exit 3; }
echo "$OUT"
JOB=$(echo "$OUT" | head -1 | cut -d' ' -f1)
# 3. submitted, with the job id
printf '{"task":"compute/20261219-75","host":"topas","kind":"htcondor","key":"a100q-01-entry","remote_id":"%s"}\n' "$JOB" \
  | python3 "$REC" --compute-event submitted
