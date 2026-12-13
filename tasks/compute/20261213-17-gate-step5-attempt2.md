# compute/20261213-17 — P0 gate: step-5 ATTEMPT 2 and captures (R1-GATE-STEP5-ATTEMPT-1-RULING + R1-GATE-STEP5-ATTEMPT-2)

Fix: `local-20261213-16-gate-template-sweep1-table` @ 0b4d75a9 (on 829a709d); tier-E ACCEPT review-20261213-gate-wrapper-claude @ ca49e32d.
**Part A — NOW (values-free preflight; no stage_inputs, no partition):** on deepthought, `realpath -e p == p` for: the 6 traindev/test
RECEIPT.json under the three release roots (sweep1 /work/dwong/s2_release_20261123/release_sweep1_traindev, sweep2
/work/dwong/s2_release_20261122/release_sweep2_traindev_v2, g5 /ceph/dwong/paperb_t1_release_20261206/release), each table's proposals.jsonl
and build.json (sweep1 sealed table /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table, sweep2 /work/dwong/s2_audit_20261122/table,
g5 /ceph/dwong/paperb_t1_release_20261206/table), both prediction files under /ceph/dwong/paperb_arms_frozen_20261208/artefacts, and the
planned attempt-02 checkout dir. Record all six host receipt hashes. Any path through a symlinked directory → report it (do not "fix" it;
the coordinator decides). Report Part A; END the round.
**Part B — only after the coordinator writes "gate attempt 2 go, FINAL_MAIN=<sha>" on this card** (after the C1 output is published, the
main freeze for C1 lifts, and -13/-16 are merged): attempt-02 per plan §3.3/§3.4 at FINAL_MAIN: new exclusive ATTEMPT.json (records attempt-1
hash 7e7028f6…, the six receipt hashes, Part A results), clone, detach, wrapper hash, push dry-run, no existing outputs; "$PY" everywhere;
transfer branches gate-20261213-a2-{step5,primary,dup-secondary,wdbc-sensitivity,utility}; MAIN FROZEN from the step-5 push to utility
publication; each wait ends the round; statistical STOP on primary → publish capture, stop before secondaries; any refusal = STOP.

## 13 Dec ~15:45 — gate attempt 2 go, FINAL_MAIN=d6a30f30064c7ac4b35ab676164f95c9fe316410 (coordinator)
Part A PASS (d5c5637b). C1 is published (main d6a30f30), the C1 freeze is lifted, and the reviewed fixes are on main (wrapper d3_gate_output.py
f8ce6a4c…; template fix 0b4d75a9; tier-E ca49e32d). Execute Part B exactly as written above at FINAL_MAIN: fresh detached checkout
/work/dwong/c3_gate_read_20261212/checkout-40f1ad9f-a2 (or a new name at d6a30f30 — record it), verify wrapper f8ce6a4c… and the 11 pins, new
exclusive ATTEMPT-02 record (attempt-1 ATTEMPT.json 7e7028f6… preserved and cited, six receipt hashes, Part A results), push dry-run, no
existing outputs, "$PY" everywhere, transfer branches gate-20261213-a2-{step5,primary,dup-secondary,wdbc-sensitivity,utility}. MAIN IS FROZEN
from your step-5 push until utility is published; each publication wait ends your round. Statistical STOP on primary → publish the capture and
stop before the secondaries. Any refusal = STOP (no attempt 3). Never open gate_report.json.

## main = d600fb271f7803fe53ffdb135423df961745252a (step 5 published; coordinator hash-only check PASS: primary efbf8e31 / dup_secondary e555b97c /
wdbc_sensitivity d34e60f2 = build.json inputs; pins arms_frozen 4818c70b, builder 0feed789, gate a3f7d002, prereg aa1a961b, splits b5967dd7/4dd46796,
predictions ba72b524/662991fa, receipts 5cdc1989/ac08fce0/18f2fb90). Proceed: fetch, verify HEAD == origin/main, then `capture primary`.

## main = 5ecbc539ce70ccc266087d45416ae5343d909dd8 (primary capture published; hash-only check PASS: gate_report.json + input.json match SHA256SUMS;
no statistical_stop.txt). Proceed: fetch, verify HEAD == origin/main, then `capture dup_secondary`.

## 13 Dec ~16:40 — dup_secondary disposition (coordinator, under R1-COORDINATOR-PROTECTED-AUTHORITY)
Report b96beebce: the capture DRIVER exited at line 32 (`RUN_OUTPUT: unbound variable`, set -u) at 14:31:16Z BEFORE invoking the wrapper; no gate
command ran; dup_secondary/ absent; log 4c3d0947…; ATTEMPT record c4360302… marks driver_error_before_invocation. Ruling: an operator-driver
error before any read; the dup_secondary single-read path is unconsumed; recorded as a deviation (PLAN row after utility). **Go:** fix the driver
(quote/define the variable; run `bash -n` and a dry `set -u` check with a stub command first), keep the failed log, then run
`"$PY" -m r1.c3.d3_gate_output capture dup_secondary` ONCE from the same checkout at origin/main 5ecbc539c; publish to gate-20261213-a2-dup-secondary.
Any wrapper refusal = STOP. Main stays frozen.

## main = a5833620d7b3a91daa15ae14d578cfae031a8cd3 (dup_secondary published; hash-only check PASS). Proceed: fetch, verify HEAD == origin/main,
then `capture wdbc_sensitivity` (driver checked with bash -n first).

## main = bd077dba719114170e666fe19bc8405fa4580b07 (wdbc_sensitivity published; hash-only check PASS). Proceed: fetch, verify HEAD == origin/main,
then `"$PY" -m r1.c3.d3_gate_output utility` → gate-20261213-a2-utility. After utility is published the main freeze ends.
