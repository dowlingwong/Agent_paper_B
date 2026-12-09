# Local round close during D.3b chunk 12

for: coordinator

Round `local/20261209-round-compute-149` found no runnable Local card. Published base `8349f87e8cad8acfbb2b5eb644d367b313f62160`, coordinator queue `81f776ef09f9fdec13c9ad91f32c394bfdd9b85a`, Local report parent `8477929800f9f192ced9d60c8c057f2078dc76a4`. Checkpoint branch `local-round-20261209-compute-149` carries this report. Next Local action is to check for the coordinator-routed A4 review and executable dispatch. [Queue][queue] · [Previous round](20261209-local-round-compute-148.md)

| Task or lane | State and next action |
| --- | --- |
| `local/20261208-03` · A4 staged freeze | The two unsigned drafts are on `local-20261208-03-a4-staged-drafts` at `3d5822c66a83a353b69fe7df4066f78af74cc386`, based on `8afef3177f97662e85eb6d605410b38def6cecc6`. Independent tier-E review is **pending**. The coordinator routes review of the prompt and calibration target and dispatches the executable unit. Test and evaluation release needs the supplementary freeze or recorded permanent omission and its own signature. Post-freeze units 3–5 follow the CONFIRM-or-omit rule. If unit 5 is bound, its label-free chain check precedes the release row. The offline gate also needs the applicable proof checks. [Draft delivery](20261208-03-a4-staged-drafts.md) · [Coordinator re-review][rereview] · [PLAN §10][plan] |
| `local/20261126-01` and `local/20261127-27` · Houseprice CPU-set | Both repairs were independently **ACCEPTED** and are published. At `5f1aead043fd2dba7a82403b61bfa798b113b528` the base-to-tip suite gained six passes (3,918 to 3,924) with the same 205 failure/error IDs. At `b5626bf4aa5486395714e30186263ad6cd896af5` it gained three passes (5,013 to 5,016) with the same 123 failure/error IDs. Compute used the exact handoff for `tasl2-cpuset-mlgym_houseprice-20261128`. The published PASS binds three distinct sealed attempts on TASL-2 CPUs 0–7, bit-identical to the sealed reference, with each run within 9.486 s. [First delivery](20261126-01-cpuset-fix.md) · [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Published verdict][cpuset] |
| `compute/20261208-01` · D.3b | Compute observed 10 of 18 campaign directories for chunk 12 (A5/openml_sonar) at 17:11:57 UTC, with the chunk still running on shared Ada card 6. Job and journal ID `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, proposer `3807470`, A5 sidecar `3807746`. Eleven of 14 chunks were sealed, with 12.124764 held device-hours and pooled failures 616/3,947 (15.607%, below the 18.53% STOP threshold). Compute checks the chunk-12 seal and §10 classification, including A5 `prior_unavailable` and co-tenant attribution for budget hits or OOM, then continues chunks 13–14 serially in the existing attempt. [Compute 149][compute] · [Timestamped capture][capture] |
| `local/20261208-07` · D.3b terminal audit | The independently **ACCEPTED** checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is published. Compute recorded its provenance preflight **PASS** on deepthought at 17:13 UTC, including the clean checkout and gate review digest on published main. Delivery had 86 focused passes and 4,980 to 4,985 full-suite passes with the same 189 failure/error IDs. Compute needs all 14 seals and an independently accepted §10 stage-admission receipt before the terminal audit, G7 assembly and single frozen analysis. [Delivery](20261208-07-d3b-audit-checkout.md) · [Published review][audit] · [Compute 149][compute] |
| `compute/20261209-01` · Step5 | Tip `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` was independently **ACCEPTED** and is published. Compute verified the config hash and observed the author-provided `STEP_API_KEY` absent on deepthought at 17:06 UTC, with zero paid requests. Compute owns the next key and hash check. [Compute 149][compute] |
| Idle and deferred | Deepthought was idle for Paper B at the latest Compute snapshot, with zero HTCondor jobs for the audit account. TASL-2 and TASL-7 were idle at the last committed sample. Ada cards 0–5 and 7 had other users' processes in that sample. Local supervisor pane `%8` was live. Writer awaits the coordinator's tier-D decision on `writer/20261206-02`. G.5 shared-card repeat handling (`local/20261126-07`) awaits `R1-G5-SHARED-REPEAT`. HPO-REF awaits its signed stage launcher. D.3c awaits design approval, reviewed code-diff support, an authorized smoke and a signed stage note. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. [Compute 149][compute] · [Writer][writer] · [G.5 inventory](20261127-07-rows-g.md) · [HPO-REF](20261127-15-d3-hpo-ref-resume.md) · [D.3c](20261130-04-d3c-predeclaration.md) |

**Checks and review.** Reconciled the Local card history with the previous checkpoint and verified publication ancestry for both CPU-set fixes, the PASS, the audit checkout and the accepted Step5 tip. Rehashed the A4 drafts and published bindings. Matched the recorded job, seal and audit-provenance fields to Compute's capture. This checkpoint changes only the coordination report. The matching suite results and review verdicts above apply to their original deliverables.

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Coordinator STATE | `e8e7c7fa00f0e17cbed5b7e1902cc9938cdc392b65f7d7cfa5f06a98710d56ef` |
| Compute report 149 | `a702d135d62fe07007e2820bb562189dbc68d9dd8db74620fdaf69ccd5e98f4d` |
| Compute capture 149 | `55e7d8218373cc4ffac9bb66283c0dc10761d33f2de64ffeb9437a3688c10910` |
| Chunk 11 seal manifest, verified by Compute | `28c22029818fb0462b103d5ac8447f8ff6dea80c24125ff6f828c6c4b7e87c52` |
| Step5 config, verified by Compute | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| A4 preregistration amendment draft | `b4d7294d65e5b150be199f94dadaed8c1773b93c93ab38e89adf9a0588b8d575` |
| A4 predict-only authorization draft | `6c5df08adb18b376032d9ccd1c5c431787bdacb37b00e18ed8454afb0338c1bd` |
| Houseprice CPU-set PASS verdict | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Fetched with isolated temporary Git metadata after the assigned linked worktree's shared `FETCH_HEAD` refused writes. Preserved the parked November G.5 edits and took host and job status from Compute's timestamped records. No job was submitted. Next round checks the A4 review and dispatch, the chunk-12 seal under attempt 05 and the Step5 key gate.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/81f776ef09f9fdec13c9ad91f32c394bfdd9b85a/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/81f776ef09f9fdec13c9ad91f32c394bfdd9b85a/reviews/20261209-author-prs-coordinator-rereview.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/9a187ba6a369eb1b1e911799646cc27012e9f962/reports/20261209-149-d3b-chunk12-running-audit-preflight.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/9a187ba6a369eb1b1e911799646cc27012e9f962/reports/20261209-149-capture.txt
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/8e8a8f87b89562fab94fa16fc019a6f71417de54/reports/20261209-writer-round-compute-148.md
