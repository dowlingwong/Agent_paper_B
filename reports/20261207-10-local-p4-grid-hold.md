# Local round 20261207 — queue recheck after the P.4 grid hold

for: coordinator

**Local is idle.** This round has no runnable Local card. Published main is
`19c40f6b4683b1025297370fbf7783cb3eb5621a`, the coordinator queue is
`f4bd209f42a91b353897e61654cbdff125b40435`, and the Compute report tip is
`056abc3137ef6b3a7238ed960d8a738b20c159f8`. The existing Local deliveries are
reconciled in the [previous checkpoint](20261207-09-local-p4-retry-reconciliation.md).
The older rows (g) inventory and HPO-REF implementation have delivered reports.
The shared-card repeat list and additional G.5 audit hosts remain parked pending
signed authority or launch bindings. [Coordinator queue][queue]

| Local task | Published delivery and verification |
| --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528`, independent recheck **ACCEPTED**, zero new suite failure/error IDs. [Fix and tests](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5`, independent tier-E recheck **ACCEPTED**, three focused passes and three added full-suite passes with the same 123 failure/error IDs. Compute completed the exact `for: compute` handoff on TASL-2 as `tasl2-cpuset-mlgym_houseprice-20261128`. All three seals met the CPU 0–7, bit-identical reference and 9.486 s per-run criteria. Published PASS record SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. [Exact command and checks](20261127-27-houseprice-two-attempts.md) · [PASS recheck][houseprice] |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f`, tier E **ACCEPTED**, 17 focused passes. Compute job `kev-decision-value-20261207-a1`, PID `560683`, exited 0. Compute result `118017c70372f40914b82cd441c61dc7bd91ed40` is on main with independent acceptance and an accepted delta recheck. [Checks and hashes](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f`, tier E **ACCEPTED** including the cost recheck, 10 focused and 82 harness passes, 114/114 replay hashes. Compute owns the live pilot. [Checks and spec hashes](20261207-05-gemma-context-spec.md) |

Both December units added three full-suite passes each (5,202 to 5,205) against
`c163f9c2dc707b6f031f57713f1be46113ac0328`. The 165 failure/error IDs match in
both comparisons. This round checked published ancestry and hashes. The counts
and review verdicts come from the original deliveries.

## Jobs and dependencies for the next round

- **P.4 phase 2, `compute/20261207-04`.** On Ada, run `trackp-p4-p2-a5-20261206-a`, journal key
  `p4p2-grid-retry-20261207`, pane PID `2772796`, driver PID `2772800`. The Compute snapshot at
  02:58:16 UTC recorded the fit workers continuing on eight cards, driver parent held, five seals
  (three `attempt-01`, two `attempt-02`), and selection, calibration and learning pending. The
  supervisor journal at 02:58:36 UTC confirms the original submission identity. Compute checks
  the existing job, completion counts and hold. The author still owns the disposition of the
  seven `attempt-02` cells and affected folds. The hold record is on
  `compute-20261207-04-p4-grid-hold` @ `6922fb56954c89c81818f2da60176852c6682a4b`, with
  independent review pending. Verified all four manifest entries from Git, manifest SHA-256
  `f1004f33dfb3e3bf2afd97cfb1919dda75d40d3ed68b56934f060ed42bb1b4c9`. [Compute hold][compute] · [Retry card][retry]
- **Gemma context pilot, `compute/20261207-03`.** The journal contains zero submissions with key
  `gemma-context-cifar10-20261207`. Compute checks that key, two-card Ada admission after P.4
  priority, and both smokes. [Pilot card][gemma]
- **Other hosts.** Compute reported deepthought and TASL-2 idle for Paper B. HTCondor jobs
  `760299.0` and `760193.0` are Paper A smokes. TASL-7 NVML remains with the host owner. [Compute hold][compute]
- **Downstream.** Arms freeze awaits A5 selection and calibration, secondary arms, amendment
  bindings and the host-side check. The offline gate requires its own test/evaluation release.
  D.3b requires frozen arms, the same-job smoke and separate launch authority. D.3c and HPO-REF
  have stage prerequisites of their own. The Paper C support and precision design has been
  delivered. New collection requires signed authority. [PLAN §10][plan]

**Decided alone.** Used isolated Git metadata after the assigned worktree's shared `FETCH_HEAD`
refused writes. Preserved the existing G.5 working-tree edits and drafts. Checked job state from
Compute's report and the supervisor journal. This report is the only change from the round.
No code tests or jobs ran, and no sealed payload was opened.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/056abc3137ef6b3a7238ed960d8a738b20c159f8/reports/20261207-47-p4-grid-hold.md
[retry]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/tasks/compute/20261207-04-p4-grid-relaunch.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/tasks/compute/20261207-03-gemma-context-pilot.md
