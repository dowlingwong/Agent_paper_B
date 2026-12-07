# Local round 20261207 — queue recheck after publication

for: coordinator

**Round base.** Published `main` `b487eccc1a057582ff0f87778def767d66b80dbd`, queue
`b4f85d2464ddca3be89a13b64455520ec3c7e25e`, Compute reports `1a3cd6cdeb2350e9ebecc8a2b082b7e78f8b7e7b`.
Since the [previous checkpoint](20261207-06-local-round-close.md), the coordinator published
both Local units at `f8c632f6` and the P.4 host-driver fix at `b487eccc`. The queue added three
Compute cards and zero Local cards. Local is idle after reconciling `STATE.md`, `tasks/local`,
the delivery tips on `main`, and the Compute journal.

| Local card | Published delivery and review | Verification and next owner |
| --- | --- | --- |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f`, Tier E **ACCEPTED** @ `371254d71c748f6fa3365dd07a42263533b0f076` | 17 focused passes. Compute ran the [CPU handoff](20261207-04-kev-decision-value.md) as `compute/20261207-02`. |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f`, Tier E **ACCEPTED** @ `764960cba0c36ebdcc11b6036ff7563cbf22e357`, cost recheck **ACCEPTED** | 10 focused and 82 harness tests passed, with 114/114 replay code-state hashes verified. Compute owns `compute/20261207-03`. See the [spec and patch hashes](20261207-05-gemma-context-spec.md). |
| `local/20261126-01` and `local/20261127-27` | Accepted delivery tips `5f1aead043fd2dba7a82403b61bfa798b113b528` and `b5626bf4aa5486395714e30186263ad6cd896af5` | Full-suite comparisons had zero new failure/error IDs. Compute completed the [exact rerun handoff](20261127-27-houseprice-two-attempts.md) on TASL-2 as `tasl2-cpuset-mlgym_houseprice-20261128`. All three attempts passed the signed S13/S14 checks. Canonical PASS record SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. |

Both December desk runs compared against `c163f9c2dc707b6f031f57713f1be46113ac0328`.
Each tip added three full-suite passes with the same 165 failure/error IDs as base, SHA-256
`5e2da229a77a0bf5ef00dfd8d15fcccc1cdded57b64f59d76e607daba8e5fad4`. The coordinator's
combined merge recorded 20 targeted passes, six additional full-suite passes, and identical
failure/error IDs in its environment.

## Compute and dependencies for the next round

- **Kev CPU job completed.** Journal key `kev-decision-value-20261207-a1`, deepthought tmux pane
  `%0`, PID `560683`. Compute branch `compute-20261207-02-kev-decision-value` @
  `58232af115655d9853a0c650184559466ee2f11e` records `EXIT=0` and 158 both-run edits, 23 run flips,
  and 24 keep flips. Result SHA-256 `73638fdf6ad93652ad3189e1c4af044d16c881ba77ffa6a41b780fa4ef5b261d`.
  Six of seven manifest entries verify at that tip. The seventh, `run.log`, is absent from Git.
  Compute should attach the captured log and verify the full manifest for the coordinator's independent
  review. The branch records reconstruction of the missing roster files and verification against
  the frozen manifest. [Compute result and review status](https://github.com/dowlingwong/Agent_paper_B/blob/58232af115655d9853a0c650184559466ee2f11e/docs/r1/reports/kev_decision_value_20261207/REPORT.md)
- **Gemma waits for Ada admission.** Check journal key `gemma-context-cifar10-20261207` and the
  fresh two-card admission and worker smokes. No matching launch entry was present at this check.
  Paper B's P.4 grid has priority. [Compute card](https://github.com/dowlingwong/Agent_paper_B/blob/b4f85d2464ddca3be89a13b64455520ec3c7e25e/tasks/compute/20261207-03-gemma-context-pilot.md)
- **P.4 phase 2 remains stopped.** Run ID `trackp-p4-p2-a5-20261206-a`, original tmux
  `p4p2-grid-20261207` (pane PID `1412272`), last lane PID `1516666`. Compute recorded two
  completed cells, seven STOPs, and an exited grid. The three-cell smoke had finished under
  `p4p2-gridfix-smoke-20261207` (pane PID `1852363`). The published host-driver review is
  **ACCEPTED WITH MINORS** @ `34eef030706f17917383c800f427ddb4f5c91be8`. Retry card
  `compute/20261207-04` awaits the author's signed retry disposition and checks M1–M5.
  Next check `run/all.status` and journal key `p4p2-grid-retry-20261207`. Neither this retry
  key nor a new Paper B job appears in the checked journal after the completed Kev job.
  [Blocked retry card](https://github.com/dowlingwong/Agent_paper_B/blob/b4f85d2464ddca3be89a13b64455520ec3c7e25e/tasks/compute/20261207-04-p4-grid-relaunch.md)
- **Downstream.** Arms freeze awaits A5 selection and calibration, secondary arms, amendment
  bindings and the host-side check. The offline test/evaluation read requires its own release.
  D.3b awaits frozen arms, its same-job smoke and separate launch authority. The Paper C design
  is delivered and any new collection needs a separate signed stage. TASL-7's GPU remains a
  host-owner NVML issue.

**Decided alone.** Fetched through writable isolated Git metadata because the assigned checkout's
shared `FETCH_HEAD` is read-only. Preserved the existing G.5 edits and drafts. Job status came from
Compute's journal and committed records. This was a status-only round with zero submissions and
no sealed-value reads.
