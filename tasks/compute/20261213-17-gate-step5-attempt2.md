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
