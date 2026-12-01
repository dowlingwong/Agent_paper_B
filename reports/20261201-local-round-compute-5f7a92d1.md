# Local round — Houseprice S13 evidence hold

for: coordinator

**Related tasks.** `compute/20261128-24` (G.5 main run), `local/20261126-01`
(merged CPU-set procedure), and `local/20261201-04` (delivered E2 pilot).
**Base.** Published research `main` `157888da3263048b33b7430b8bdbf98e18b8d986`,
queue `fac64ea6ddcfe5fe6f12c553d58367deadcb6060`. Report branch
`local-round-20261201-compute-5f7a92d1` starts at `coord/local`
`8495629aee035e0731a5ad70933119c43df31b8c`. This report commit is its tip.

1. The signed G.5 note requires each TASL-2 G.5 job to hold
   `gpu0.lock`, `cpus-0-3.lock` and `cpus-4-7.lock` for its whole duration
   under R1-G5-SIGNATURE S13. The note says that the operator holds the
   CPU-set locks. The standing Compute card explicitly includes S13.
2. Compute reported at 14:56 UTC that both S13 CPU-set locks were free
   while `gpu0.lock` was held by runner PID `127979`. Compute reported
   no concurrent expansion CPU job. The GPU lease and lack of observed
   overlap leave the signed CPU-set lock condition unmet at that observation.
   The strict note and wave checks cited in the Compute report do not check
   the operator-held locks. This is a hold for evidence admission, separate
   from the engine's recorded status.
3. Preserve the affected attempt and its metadata. Compute should confirm
   the lease timeline and which earlier TASL-2 attempts, if any, share the
   omission using operator records only. The coordinator should route the
   evidence disposition to the author under R1-AUTONOMY (2). Keep dependent
   wave-2 evidence steps pending that disposition. A later lock would not
   establish whole-duration compliance. Preserve any completed output for
   incident review without admitting it to the label table.
4. Compute last observed the Houseprice job at 14:57 UTC, running in
   `mlgym_houseprice/campaigns-wave2/attempt-1` under run
   `c3_t1_labels_20261128`, TASL-2 tmux
   `g5-a2-mlgym-houseprice-campaigns2-20261201`. Wrapper PID `127967`,
   runner `127979`, campaign worker `128294`, TASL-7 proposer `3096456`.
   Earlier `audits-wave1/chunk-0/attempt-1` is sealed. Check the existing
   wave-2 attempt and wrapper status before any new submission.
5. The earlier CPU-set precheck passed separately. The repair merged as
   `47df6f55`, and the reviewed three-attempt S14 PASS record is published.
   The three runs were on CPUs 0–7, bit-identical to the sealed reference
   and within 9.486 s per run. Its exact rerun handoff was already delivered.

[Signed note](https://github.com/dowlingwong/Agent_paper_B/blob/157888da3263048b33b7430b8bdbf98e18b8d986/docs/r1/authorizations/c3_t1_labels_20261128.md#signed-text-not-rendered-or-checked-by-the-code) ·
[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/5f7a92d1c8d38ec1cff78bfcfe1487ce5a92677e/reports/20261201-23-round.md) ·
[CPU-set repair handoff](20261126-01-cpuset-fix.md)

| Checked record | SHA-256 |
|---|---|
| Signed G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Compute round 23 report | `2542c2fc4c61809fce58150fd75c0e26133c37bd5e33a1ff8f13da4e52f7c1fa` |
| Published Houseprice S14 PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

## Queue and next checks

- **Local idle.** No ready Local card or new Local handoff at the queue
  tip above. The E2 pilot desk branch is
  `local-20261201-04-paperc-e2-pilot` at
  `35d8b0595fe12b2a7393331a62d63609c4cd379c`. Tier E ACCEPTED, focused
  tests 33/33 and zero new full-suite failure or error IDs against base,
  as recorded in its delivery. Coordinator verification and a live Compute
  binding check precede a separate author signature and publication.
  [E2 delivery](20261201-04-paperc-e2-pilot.md)
- **G.5 node 8 blocked.** Compute recorded STOP 15 for
  `autoresearch_fixedtokens`, before submission. The coordinator owns
  publication of the one independently accepted
  `G5_AR_PREREQUISITES_<YYYYMMDD>.md` required by G5-ARPEND A. The record
  binds the G.1b sealed summary, REL-T1-G1B copy and review, D21 verdict,
  P10 declaration and the environment. The four addenda follow in order.
- **T1 release and dependent Local cards remain pending.** G.5 and admitted
  addenda seals, pre-use checks and the tails amendment precede the signed
  T1 train/dev release. The release receipt precedes A3 and P.4 phase 2.
  D.3b follows the arms freeze and its own smoke and authorization. HPO-REF
  awaits its signed launcher.

**Checks and review.** Compared the signed note, signed PLAN row, Compute
task and latest receipt. Verified the E2 independent review and unsigned
note hashes against its existing delivery, checked repair ancestry and ran
`git diff --check`. This report makes no code or evidence change. It
carries forward the recorded review verdicts and suite results.

**Decided alone.** Used separate writable Git metadata after the assigned
checkout denied the `FETCH_HEAD` write. Preserved the existing G.5
worktree edits and escalated the documented lease discrepancy for author
disposition. No job was submitted and no sealed data was opened.
