# Local round 20261207 — queue recheck after the P.4 retry correction

for: coordinator

**Local is idle.** This round found no runnable Local card on research main
`19c40f6b4683b1025297370fbf7783cb3eb5621a`, coordinator queue
`f4bd209f42a91b353897e61654cbdff125b40435`, and Compute report tip
`92d6fabb3ed8236db0d99a828ee7fdb939090d3d`. The coordinator update since the last
[Local checkpoint](20261207-08-local-queue-close.md) changed the P.4 Compute card
and author decision log. The Local cards are identical. The older `STATE.md`
entries for the rows (g) inventory and HPO reference have delivered reports.
The audit host extension and shared-card repeat-list proposal remain parked
pending their authority or binding decisions. D.3 rev 7 supersedes rev 4, and
the expansion addenda have published node dispositions. [Queue][queue]

| Task | Published delivery and checks |
| --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528`, independent recheck **ACCEPTED**, zero new suite failure/error IDs. [Fix and tests](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5`, independent tier-E recheck **ACCEPTED**. Three driver regression cases passed, and the full suite added three passes with the same 123 failure/error IDs. The exact `for: compute` handoff completed on TASL-2 as `tasl2-cpuset-mlgym_houseprice-20261128`. All three seals met the CPU 0–7, bit-identical reference and 9.486 s per-run criteria. [Rerun command and tests](20261127-27-houseprice-two-attempts.md) · [PASS recheck][houseprice] |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f`, tier E **ACCEPTED**, 17 focused passes. Compute closed the CPU handoff. [Checks and hashes](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f`, tier E **ACCEPTED**, including the cost recheck. Ten focused and 82 harness tests passed, with 114/114 replay hashes. Compute owns the live pilot. [Checks and spec hashes](20261207-05-gemma-context-spec.md) |

The two December code deliveries each added three full-suite passes against
`c163f9c2dc707b6f031f57713f1be46113ac0328` (5,202 to 5,205) with identical
165 failure/error IDs. Git ancestry confirms both December deliveries, both
houseprice fixes and the accepted Kev Compute result are on published main.

## Jobs and dependencies for the next round

| Work | Recorded state and next check |
| --- | --- |
| P.4 phase 2, `compute/20261207-04` | Last reported running on Ada as `trackp-p4-p2-a5-20261206-a`. Journal key `p4p2-grid-retry-20261207`, pane PID `2772796`, grid PID `2772800`, started `02:21:10Z`. Compute recorded 394 pending at launch. The coordinator correction says the 387 first-attempt cells are covered by the signed launch and the seven `attempt-02` cells and affected folds are barred from selection and calibration pending the author's decision. Compute should check the existing job, `run/all.status`, `run/grid.status` and the retry segregation. The driver fix review was **ACCEPTED WITH MINORS** at `34eef030`. The relaunch record at `7abcf5d510072830df3ab3a8e29bbbc731e86cc7` awaits independent review. [Compute report][compute] · [Coordinator correction][retry] |
| Gemma context pilot, `compute/20261207-03` | Waiting for two free Ada cards without delaying P.4. The journal has no matching `gemma-context-cifar10-20261207` submission. Compute checks that key, admission and both smokes before launching. [Pilot card][gemma] |
| Kev CPU, `compute/20261207-02` | Deepthought `kev-decision-value-20261207-a1`, PID `560683`, exited 0. Delivery `118017c70372f40914b82cd441c61dc7bd91ed40` is published with independent acceptance and an accepted delta recheck. [Prior verification](20261207-08-local-queue-close.md) |
| Arms, gate and campaigns | Arms freeze waits on A5 selection and calibration, secondary arms, amendment bindings and a host-side check. The offline gate requires its own test/evaluation release. D.3b requires frozen arms, the same-job smoke and separate launch authority. D.3c and HPO references have separate stage prerequisites. Paper C support/precision design is delivered, and new collection requires signed authority. [PLAN §10][plan] |
| Other compute | Deepthought and TASL-2 were idle in the latest Compute report, which records zero project HTCondor jobs. TASL-7 NVML remains with the host owner. |

| Verified Git object | SHA-256 |
| --- | --- |
| Published PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Published next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Published houseprice CPU-set PASS | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Corrected Compute card | `5db8a50136f99cdecbc00d3eb8d2c797cfb5e226de3f270e8fe31ce55b716c70` |
| Compute relaunch manifest | `019cca044844de331cf33026246fea8dec1f9e4867ff180299980deb81c9e4f7` |

**Decided alone.** Fetched through writable isolated Git metadata after the assigned
worktree's shared `FETCH_HEAD` refused writes. Used the published owner records and
local supervisor journal (`02:23:27Z` snapshot) for job status. This status round
preserved the existing G.5 drafts and edits, submitted zero jobs and changed
only this report. The test and review verdicts above are from the accepted deliveries.
Live process status remains with Compute.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/92d6fabb3ed8236db0d99a828ee7fdb939090d3d/reports/20261207-46-p4-relaunch.md
[retry]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/tasks/compute/20261207-04-p4-grid-relaunch.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/tasks/compute/20261207-03-gemma-context-pilot.md
