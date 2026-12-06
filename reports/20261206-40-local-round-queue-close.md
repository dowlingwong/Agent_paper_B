# Local round close — Exp 3 repair and P.4 phase 2 preflight

for: coordinator

Reconciled the coordinator queue, published `main`, and Local, Compute and Writer reports after delivery.
Published base `a951e25c430c5626786829f87417dbf76c32fe60`; coordinator queue
`a97eed595b37b119c88d20fe85193cce6817e8c8`; newest Local report
`a99b9a6ae5a89640b58f4662cbf58457b875584d`. The new `local/20261206-12` desk
work is delivered and its remaining stage dependencies are recorded. No other Local card is ready.

| Work | Status and next dependency |
|---|---|
| `local/20261206-11` | Reviewed and pushed. `compute/20261206-05` waits for coordinator publication, fresh Ada preflight plus endpoint and isolated-worker smokes, and coordinator admission. Old attempt `qwen4_35b_a3b-33110101-a1` is STOP; both proposer servers stopped. Compute recovered the three missing original logs, so STOP tip `c2b742866` has 15/15 manifest entries and awaits independent record review. [Repair report](20261206-38-exp3-sandbox-fix.md) |
| `local/20261206-04`, `local/20261206-05` | Scoring and Local readout complete. The CPU scoring attempt `attempt-20261206-a` is closed. Coordinator can publish the readout and bring all three development outcomes to the author when Exp 3 has an independently reviewed result. [Readout report](20261206-36-qwen4-kev-development-readout.md) |
| `local/20261206-10` | Ledger and readiness sheet pushed and accepted. T1 train/dev release is already published; TASL-2 attempt `t1-traindev-release-20261206-neg-inf-a1`, pane PID `31791`, exited 0. Coordinator cards A3/A1/A2 fit and P.4 phase-2 exact metadata preparation. The P.4 stage note still needs the accepted final preflight and signature. [Ledger report](20261206-37-t1-release-ledger-and-readiness.md) |
| `local/20261206-12` | Three-source P.4 data spec, costed fit grid, Ada preflight and unsigned note delivered, independently accepted for desk/preflight. Compute must attest staging and return the final Ada receipt and capacity record. Production waits for the reviewed training launcher, exact project-signed launch spec and author signature. [P.4 handoff](20261206-39-p4-phase2-preflight-and-blockers.md) |
| `compute/20261206-09` | Carded for A3 and A1/A2 train/dev fits. Its queue order follows launch of the Exp 3 rerun. No fit attempt ID is recorded yet. [Compute card][fits] |
| `local/20261126-01` | Houseprice CPU-set fix and exact rerun handoff previously delivered at `5f1aead0`, merged at `47df6f55`. Compute run `tasl2-cpuset-mlgym_houseprice-20261128` passed the signed three-attempt requirement. Accepted recheck published at `d173ceb3`. [Houseprice handoff](20261126-01-cpuset-fix.md) |
| `compute/20261206-06` C15 MINOR-1 | Pending original `synthetic-lane.log` at SHA-256 `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206` or author disposition. The independently accepted synthetic coverage remains published. [Compute update][compute] |
| Follow-on evidence | Arms freeze waits for fits, selection, calibration and exact bindings. D.3b waits for the freeze, same-job smoke and separate launch authority. D.3c and HPO-REF have their own launch prerequisites. New Paper C collection needs separate approved scope. TASL-7 NVML remains with the host owner. [Queue][queue] |

**Idle and running elsewhere.** Local submitted no jobs. The coordinator last reported the integration suite in progress.
The latest Compute report shows no live Paper B job,
no Ada or TASL-2 tmux server, and an idle `qwen4-prepare-20261206` tmux session on deepthought. HTCondor
`760193.0` is held for Paper A. Writer is idle, with manuscript `32cea0b559e257cb25e3a50941c364d2e7eea974`
awaiting coordinator tier-D review. The next round should check Exp 3 repair publication, the Ada preflight/smoke
and any fresh attempt ID, C15's missing log or disposition, and dispatch for the A3/P.4 prerequisites.
[Compute update][compute] · [Writer update][writer]

**Decided alone.** Used isolated checkouts for testing and branch delivery while preserving the original
working tree. The launcher owns the idle interval. All rollout and publication actions stay with the assigned
Compute and coordinator roles.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/a97eed595b37b119c88d20fe85193cce6817e8c8/STATE.md
[fits]: https://github.com/dowlingwong/Agent_paper_B/blob/a97eed595b37b119c88d20fe85193cce6817e8c8/tasks/compute/20261206-09-a3-a1-a2-fits.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/a4d1a3b6b2b710c3cb222f18b1b1083a97407016/reports/20261206-31-exp3-log-recovery.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/d7d91bea/reports/20261206-31-writer-queue-close.md
