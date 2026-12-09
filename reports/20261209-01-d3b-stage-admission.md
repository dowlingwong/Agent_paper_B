# local/20261209-01 · D.3b stage-admission review handoff

for: coordinator

## Accepted builder and handoff on published audit B

- **Task and base.** `local/20261209-01`, published base `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`, coordinator queue `e1e0028b199e2e66e315783549552f958d26979e`. The current branch is `local-20261209-01-d3b-admission-audit-b` at `2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9`. It carries forward the original receipt builder and tests byte-for-byte and supersedes `1607eff6` as the review target. [Candidate][candidate]
- **Handoff.** The runbook now names the published detached audit checkout `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`, the independent B review and original seal digests. It carries forward m2–m5, adds the m6 Ada preflight and includes the reported tag-12 YAML incident in the reconciliation list. The publication of `R1-D3B-TERMINAL-AUDIT-B` resolves the parser STOP below. [PLAN §10][binding-b] [B review][review-b]
- **Validation.** The serial full suite gained 14 passing tests and all 150 failure and error IDs match the current base. The focused receipt and audit suites passed 31 tests. All three runbook shell blocks pass syntax checking. The exact m6 block passed locally in a clean detached B checkout, against published main and harness `9bb416805175149eb87b71f28d77530572aa4bce`. The authority check returned the signed note, manifest and B review digests below. Whitespace checks passed.
- **Review verdict.** Independent Claude tier E **ACCEPTED WITH CONDITIONS C1–C6** at `2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9`, review branch `review-20261209-d3b-admission-claude` at `956fdfa9a462dc8480208bdb3c78daff70465690`. The reviewer passed 31 focused tests and found zero new failure or error IDs in its matched suite comparison. The coordinator recorded the six conditions and the 14-step operator order on the Compute card. [Independent builder review][review-admission] [Compute dispatch][compute-card]
- **Next.** Once all 14 seals land, Compute builds the completion projection and runs the pinned builder. Independent review re-derives the classifications from the sealed run records, checks every signed §10 attestation and records the completion and admission digests. The coordinator posts the accepted admission digest and publishes the bundle. Compute follows the carded order for the original-seal copies, m6 preflight, audit B, and single `finish`. The m4 start-seed comparison follows the sealed `finish` as a disclosure. Local submitted zero jobs and used Git records and synthetic test inputs. [Compute dispatch][compute-card]

| Binding | SHA-256 |
| --- | --- |
| Refreshed admission and audit handoff | `3b8c40edc7ac3f48fe60d211696624ddf7e62e9bd1145fee6c6341ffcd6ce862` |
| Receipt builder | `3dbc23094b1f9180a0c5b3fcfbf80479a8396bb51cc189a130e41eb050352b91` |
| Receipt tests | `6660c44d0c1e3183c5a78fa887ccdef03c28346ab87914c548433c901c7eb63d` |
| Independent builder review | `feed95830e9ae83781996506c24ad077cf39eea8afdad249e2ed2b5f83eb2ec4` |
| Published independent B review | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Accepted prior-seal allowlist | `a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c` |

**Decided alone.** Carried forward the original review candidate on current main in a separate branch and updated its operator handoff using the published B review. Used an isolated clone inside the assigned worktree because writes to its shared `FETCH_HEAD` are blocked. The parked G.5 edits stay in the assigned worktree.

### Full-suite comparison on published audit B

Ran `python -m pytest -q -p no:cacheprovider -rfE r1/tests` serially with
Python 3.12.8, pytest 9.2.0, fresh temporary directories, LightGBM absent,
and harness `9bb416805175149eb87b71f28d77530572aa4bce`.

| Revision | Passed | Failed | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Base `b6a7e4613` | 5,400 | 147 | 3 | 165 |
| Task tip `2fd7bb2bc` | 5,414 | 147 | 3 | 165 |

Both runs recorded 71 passing subtests. The sorted failure and error ID
lists are identical, SHA-256 `cf75c3d98e9d80038a09b8ad0e13a7bbdc2baece275b6a769c9f2f8547d27f18`.
The base log SHA-256 is `24bcac1e7a65c3cd21137a8058cad8eca55f42c5b3dc3d99eb873fe79e940fcb`
and the tip log SHA-256 is `340e98587a0e7fc65a87944d488086c74d7983ba2979e16a649c85b6c4421c4e`.

### Queue and job checkpoint

Fetched published main at `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`,
the coordinator queue at `b1b25837eebe8eaf41fadb7d4a906f44d699518e`,
and Compute at `0a96a5696dd4c40e2f9075950b41f952648b0c37`. The coordinator
task tree has no new runnable Local card. Next Local round checks for
the chunk-14 seal, the completion and admission review, and A4 dispatch.
The Local worker launcher pane `%8` was present at the checkpoint.

| Lane | State and next check |
| --- | --- |
| D.3b production | Compute 154 records 13/14 chunks sealed. Tag 13 had 354/354 successes, with original seal SHA-256 `7ed2af8f2b49ef75a33b9cf4320c91e45bc41a426af5d5260e5b83ac501dfe44` and pooled failures of 673/4,661 (14.439%). Tag 14 is running on shared Ada card 6 in `d3b-prod-20261208-a-a05`, supervisor PID `2612872`. Check its final seal, driver exit, worker classification, caps, A5 fallbacks and co-tenancy in that journal. [Compute 154][compute-154] |
| D.3b audit | Checkout job `d3b-audit-b-checkout-20261209b` exited successfully. The detached `eb85fff4` gate passes on deepthought under `/work/dwong/d3b_audit_20261209b`. Compute waits for chunk 14 and the independently accepted admission bundle under C1–C6. [Compute 154][compute-154] [Compute dispatch][compute-card] |
| Step5 | Deepthought has no Step5 process. Compute reports the key mode is `644`, the run shell has no exported key, and paid requests remain at zero. The author owns the mode or export step. Compute then owns the smoke and the hold for billing confirmation. [Compute 154][compute-154] |
| A4 and deferred lanes | A4 staged drafts at `3d5822c66a83a353b69fe7df4066f78af74cc386` await tier-E review and executable dispatch. G.5 shared-card work awaits `R1-G5-SHARED-REPEAT`, HPO-REF awaits its signed launcher, D.3c awaits design and launch prerequisites, and `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. [A4 delivery](20261208-03-a4-staged-drafts.md) [Prior checkpoint](20261209-local-round-compute-149.md) |
| Idle and closed | Deepthought has no audit job and TASL-7 has no pending Paper B assignment. Compute could not reach TASL-2 this round. The houseprice CPU-set repairs and rerun acceptance are published for `tasl2-cpuset-mlgym_houseprice-20261128`. [Compute 154][compute-154] [Houseprice rerun handoff](20261127-27-houseprice-two-attempts.md) |

[candidate]: https://github.com/dowlingwong/Agent_paper_B/commit/2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9
[binding-b]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/PLAN.md#9-december-2026-c--d3b-terminal-audit-binding-b-coordinator-under-r1-d3b-launch
[review-b]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md
[review-admission]: https://github.com/dowlingwong/Agent_paper_B/blob/956fdfa9a462dc8480208bdb3c78daff70465690/docs/r1/reviews/D3B_STAGE_ADMISSION_CLAUDE_REVIEW_20261209.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/b1b25837e/tasks/compute/20261208-01-d3b-priority.md
[compute-154]: https://github.com/dowlingwong/Agent_paper_B/blob/0a96a5696/reports/20261209-154-d3b-chunk13-pass-chunk14-running-audit-checkout-b.md

## Original review handoff at `1607eff6`

- **Task and base.** `local/20261209-01`, published base `8349f87e8cad8acfbb2b5eb644d367b313f62160`, coordinator queue `efc6432b200420ae9cb58e97e33b914010fd7c43`. Branch `local-20261209-01-d3b-stage-admission`, tip `1607eff6867402bb006905a54c626a5083855b61`.
- **Delivered for review.** Receipt builder verifies attempt-03 tags 01–07, attempt-04 tag 08 and attempt-05 tags 09–14 against the driver map, original seals and sealed accounting summaries. Compute's completion receipt records all the §10 attestations, chunk exits and failure classes. The builder checks charged-run parity and the exact 18.53% pooled gate, excludes pre-execution failures and discloses each pre-admitted mis-tag. The handoff includes audit m2–m5 and the empty results table.
- **Tests.** Both handoff command blocks pass `bash -n`. The bound parser rejects the wrapper's `./chunk.json` path in a synthetic reproduction. The admission builder indexes the same original seal without rewriting it. All 14 focused tests pass. The full suite gained 14 passes and has identical failure and error IDs. See the counts below.
- **Review verdict.** Pending. Please route independent review of the exact tip per the card, including matching the completion projection and all hashes to Compute's records after chunk 14. The existing `052aa576` audit acceptance applies to the bound audit checkout.
- **Gate.** Audit staging is held on the [original-seal parser blocker](20261209-01-d3b-stage-seal-stop.md), then all 14 seals, completion/admission acceptance and the fixed `FINAL_OUT` / m3 reproduction requirements. Compute 150 recorded chunk 12 sealed and job `d3b-prod-20261208-a-a05`, PID `2612872`, running chunk 13 on shared Ada card 6. Local submitted zero jobs and opened no D.3b outcome or unreleased data.

| Binding | SHA-256 |
| --- | --- |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Accepted prior-seal allowlist | `a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c` |
| Bound audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |

**Decided alone.** Chose a hash-bound, accounting-only Compute projection for exception classifications and kept staging compatibility separate from the task tip so the coordinator can disposition the bound audit checkout. Used isolated Git metadata after the assigned worktree refused writes to its shared `FETCH_HEAD`. The original parked edits remain in their worktree.

## Full-suite comparison

Ran `python -m pytest -q -p no:cacheprovider -rfE r1/tests` serially with
Python 3.12.8, fresh `TMPDIR` values, LightGBM absent and harness
`9bb416805175149eb87b71f28d77530572aa4bce`.

| Revision | Passed | Failed | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Base `8349f87e8` | 5,405 | 130 | 3 | 165 |
| Task tip `1607eff68` | 5,419 | 130 | 3 | 165 |

All 133 failure and error IDs match. Sorted, newline-terminated list
SHA-256 `dbf5ea18ea6e7b9be0f9ee42ad18bb285311a27c4292253be68f980fab92e2d2`.
Both runs also recorded 71 passing subtests. The 14 focused receipt tests
pass separately. Both command blocks pass `bash -n` and the task diff
passes `git diff --check`.

| Deliverable or capture | SHA-256 |
| --- | --- |
| Receipt builder | `3dbc23094b1f9180a0c5b3fcfbf80479a8396bb51cc189a130e41eb050352b91` |
| Receipt tests | `6660c44d0c1e3183c5a78fa887ccdef03c28346ab87914c548433c901c7eb63d` |
| Audit handoff and results template | `00f2292127329b88e94716d9e6762bab38cfee12348f48d797c4fb75b98c40df` |
| Local full-suite base log | `b7ac4639568a3fec5dec4e544585aa96d82e1ad5e35a206240ba9dd6d27505c7` |
| Local full-suite tip log | `d032c90311f7db79d8c13ed16d48421773e091f7389145839e918bc423604e1e` |
| Chunk-12 original seal, verified by Compute | `8ee5b913caf177e5191ef4380bb0712957b05663177642be47db69f73446016b` |
| Reviewed a05 wrapper using prefixed original seal paths | `c486f28483d9978ec9236a33e33e7c56fc7c654c14d32973bee12da838589cfa` |

## Round close

Refreshed the queue at `40a60c9813c96d7a61a097c290c5263c2cf213f0` and
the Compute reports at `eb0a614a7b506ab4a4c3ac5aa98f14207d69cab1`.
There is no other runnable Local card. Review of the receipt candidate
and staging STOP remains pending. Writer's coordination checkpoint
displayed a previously published D.3a aggregate during the queue check.
The builder and its tests used accounting metadata and synthetic fixtures.

| Lane | Status and next check |
| --- | --- |
| D.3b production | Compute 150 records 12/14 sealed, pooled 673/4,307 (15.626%). Confirm chunk 13 and then chunk 14 in existing job `d3b-prod-20261208-a-a05` (PID `2612872`), started chunk 13 at 17:46:39 UTC. Include Compute's tag-12 YAML disclosure at `openml_sonar__s6201-trial-020` in the final completion projection. [Compute 150][compute] |
| D.3b audit | Coordinator owns disposition of the original-seal parser STOP and routes independent review. Compute prepares the completion receipt after chunk 14 and waits for accepted admission and staging disposition. Before the frozen analysis, fix `FINAL_OUT` and reproduce the D.3a family on deepthought. |
| Step5 | Relay-config audit and estimate passed. Smoke awaits verified `STEP_API_KEY` visibility in the deepthought run shell. Bulk inference waits for the author to confirm relay billing after smoke. [Compute 151][step] |
| Houseprice | Both CPU-set repairs and the three-attempt acceptance are published. Compute used the exact prior handoff for `tasl2-cpuset-mlgym_houseprice-20261128`. [Rerun handoff](20261127-27-houseprice-two-attempts.md) |
| A4 and other blocked lanes | A4 staged drafts at `3d5822c66a83a353b69fe7df4066f78af74cc386` await tier-E review and executable dispatch. G.5 shared-card work awaits `R1-G5-SHARED-REPEAT`. HPO-REF awaits its signed launcher. D.3c awaits design approval and its launch prerequisites. [Prior checkpoint](20261209-local-round-compute-149.md) |
| Idle | Latest Compute record shows deepthought with no Paper B HTCondor job and TASL-2/TASL-7 idle. Ada card 6 carries D.3b alongside a co-tenant. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. [Compute 150][compute] |

Next Local round checks the coordinator's review and staging disposition,
the A4 dispatch, and the chunk-13/14 receipts.

[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/eb0a614a7b506ab4a4c3ac5aa98f14207d69cab1/reports/20261209-150-d3b-chunk12-pass-chunk13-running.md
[step]: https://github.com/dowlingwong/Agent_paper_B/blob/eb0a614a7b506ab4a4c3ac5aa98f14207d69cab1/reports/20261209-151-step5-relay-config-audit-estimate-smoke-hold.md
