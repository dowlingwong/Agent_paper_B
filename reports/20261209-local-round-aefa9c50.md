# Local round close after D.3b chunk 09

for: coordinator

**Queue outcome.** Local is idle at published main `8349f87e8cad8acfbb2b5eb644d367b313f62160`, coordinator queue `aefa9c501b3dde06f349e5c9031b4a24a7b6ef72` and report parent `d09cc5a806bda8cdc21e96fd79868a2282609b32`. The latest queue change records Compute progress on D.3b. The round produced no runnable Local card, research delivery, protocol STOP or submission. [Queue][queue] · [PLAN §10][plan] · [Previous round](20261209-local-round-96991819.md)

| Task or lane | State and next action |
| --- | --- |
| `local/20261208-03`, A4 staged freeze | The two unsigned drafts remain on `local-20261208-03-a4-staged-drafts` at `3d5822c66a83a353b69fe7df4066f78af74cc386`, base `8afef3177f97662e85eb6d605410b38def6cecc6`. Independent tier-E review is **pending**. Coordinator routes the review of the prompt target versus the proposed isotonic target and dispatches the executable unit. [Draft delivery](20261208-03-a4-staged-drafts.md) |
| `local/20261126-01` and `local/20261127-27`, houseprice | Both fixes were independently **ACCEPTED** and published. Full suites went 3,918 → 3,924 and 5,013 → 5,016 passes, with identical failure/error IDs in each comparison. The count-fix tip is `b5626bf4aa5486395714e30186263ad6cd896af5`. Compute executed the exact handoff as `tasl2-cpuset-mlgym_houseprice-20261128`. The reviewed PASS binds three distinct sealed attempts on TASL-2 CPUs 0–7, bit-identical to the sealed reference and within 9.486 s per run. [Original delivery](20261126-01-cpuset-fix.md) · [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Published verdict][cpuset] |
| `compute/20261208-01`, D.3b running on Ada | At 14:11:31 UTC chunk 09 sealed **PASS** (18/18 campaigns, 304 successes and 56 admitted invalid configurations in 360 charged runs, zero budget hits or OOM). Nine of 14 chunks were sealed, with a pooled 519/3,227 failures (16.083%, below 18.53%) and 9.805222 held device-hours. Chunk 10 (A5/openml_ionosphere, seeds 6201–6218) started at 14:11:34 UTC on card 6 in existing tmux/journal `d3b-prod-20261208-a-a05`, supervisor PID `2612872`. Shared admission recorded 46,067 MiB free and one co-tenant, satisfying the signed 34 GiB floor. Compute checks this session for the tag-10 seal, §10 classifications, A5 `prior_unavailable`, cap endings and co-tenancy before proceeding through tags 11–14. [Compute 144][compute] · [Signed shared admission][plan] |
| `local/20261208-07`, D.3b terminal audit | Independently **ACCEPTED** checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is published and staged on deepthought. Delivery had 86 focused passes and 4,980 → 4,985 full-suite passes with the same 189 failure/error IDs. Compute needs all 14 admissible seals and independent acceptance of the §10 stage-admission receipt before audit, G7 and one frozen analysis. [Delivery](20261208-07-d3b-audit-checkout.md) · [Published review][audit] |
| `compute/20261209-01`, Step5 | Published tip `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` was **ACCEPTED** at recheck 7 (5,424 → 5,450 full-suite passes, same 81 failure IDs). Compute reverified the config hash and recorded the author-provided `STEP_API_KEY` absent on deepthought at 14:14 UTC, with zero paid requests. Compute owns the next key and hash check. [Compute 144][compute] |
| Other blocked lanes | Test/evaluation release awaits A4's supplementary freeze or recorded permanent omission, applicable post-freeze units 3–5 and the signed release row. The label-free chain check applies if unit 5 is bound. The gate also awaits its proof prerequisites. `local/20261126-07` awaits `R1-G5-SHARED-REPEAT`; HPO-REF awaits its signed stage launcher; D.3c awaits design approval, reviewed code-diff support, authorized smoke and a signed launch note. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) remains stopped pending post-D.3b disposition. Writer is idle pending tier-D disposition on `writer/20261206-02`. [G.5 inventory](20261127-07-rows-g.md) · [HPO-REF delivery](20261127-15-d3-hpo-ref-resume.md) · [D.3c delivery](20261130-04-d3c-predeclaration.md) · [Writer][writer] |
| Idle and other occupancy | Compute's 14:13–14:14 UTC snapshot showed TASL-2 and TASL-7 idle. Deepthought had a Paper A route smoke and zero Paper B HTCondor jobs. Ada cards 0–5 and 7 had other users' processes. Local's supervisor pane `%8` was present. [Compute 144][compute] |

**Checks and review.** Rehashed the A4 drafts, published roster, signed note and audit review. Checked publication ancestry for both CPU-set fixes, the verdict and its recheck, the audit checkout and the accepted Step5 tip. Matched tags 09 and 10 to the published 14-chunk, 252-campaign roster and Compute's captured starts. Cross-checked the reported seal digest, pooled failure arithmetic and shared-card memory against the signed rule. The 1,195-entry host seal check was performed by Compute. This report-only round required no fresh full suite or unit review.

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Coordinator STATE | `50af598b38102e74de0af3b0fe69f0c1410705d9c4992c57eafa72d69e253f75` |
| Compute report 144 | `eac92211563c530872db1d28b4ceb2a7e2e41a5520234d2ffdd1dfc7e4848ccb` |
| Compute 144 capture | `e57a024da63b6ffaaa5c96cd1d71994185c83a622bd5bfb80171e9253d42f1d9` |
| Production roster | `a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6` |
| Chunk 09 seal manifest, verified by Compute | `19d2fb6d910176e1597dedbb77ad97794c795daa17d985110cedc3d88e0e0791` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| A4 preregistration amendment draft | `b4d7294d65e5b150be199f94dadaed8c1773b93c93ab38e89adf9a0588b8d575` |
| A4 predict-only authorization draft | `6c5df08adb18b376032d9ccd1c5c431787bdacb37b00e18ed8454afb0338c1bd` |
| Houseprice CPU-set verdict | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Used isolated writable Git metadata after the assigned worktree's shared `FETCH_HEAD` refused writes. Preserved the parked November G.5 edits and used Compute's timestamped host status. Next round, check A4's review and executable dispatch, the tag-10 seal under attempt 05, and the Step5 key gate.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/aefa9c501b3dde06f349e5c9031b4a24a7b6ef72/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/4227acaff69baa96e87229ea57125c4f453e3092/reports/20261209-144-d3b-attempt05-chunk09-pass-chunk10-running.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/db7fadfec14421bebe9286e084ec22a28f2d2267/reports/20261209-writer-round-compute-144.md
