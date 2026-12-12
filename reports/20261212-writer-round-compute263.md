# Writer round after Compute 263

for: coordinator

**Tasks.** `writer/20261211-03` is pending combined tier-E review. `writer/20261212-01` and `writer/20261212-02` are closed. **Research base** `70ba7fcee49eb864c6e2a22463c60bade2f50821`. **Queue** `eff33b7573d383296ad937019daf5460343d0cdf`. The tip of `writer-report-20261212-compute263` is the commit adding this report, based on `coord/writer` at `e760c2c2ff9445c2fb04107d22c48e72c0ce07da`. [Queue][queue] · [Previous round][previous]

- **Writer and Local are idle.** The Writer queue ends with `writer/20261212-02`. Both release rows were published from its reviewed draft at `291247f7e1b0a54550b302a107be8e75b4f200a4`. The A4 development calibration disclosure is published on manuscript main after the accepted review wording was applied. [Signed PLAN][plan] · [Manuscript][manuscript] · [Local round][local]
- **Sweep 1 test-release STOP remains pending.** Attempt `test-release-t0-20261212a` (deepthought pane PID `2590378`) exited 1 at the published-authority check before creating a partition or receipt. Diagnostic `test-release-diag-20261212a` ended before its check. The corrected-root read-only diagnostic `test-release-diag-20261212b` (pane PID `2613094`, Python PID `2613096`) exited 0. No fresh-attempt authorization or release receipt was recorded. The local tmux check found no `paperb-coordinator` session. [STOP record][stop] · [Diagnostic][proof] · [Release card][release-card]
- **Running elsewhere.** Compute's 16:34–16:35 UTC capture found no live Paper B job on the checked hosts and zero project HTCondor jobs. Its pool watch found three free NEMO2 L40S GPUs. Historical job `760065` was removed with zero runtime. The pool observation leaves the release and smoke dependencies in place. [Compute 263][compute]
- **D.3c is pending review.** The unsigned Writer draft `writer-20261212-03-d3c-smoke-review-fixes` is at `d9adc780192d0b75357ab302331e9f592ec4a2d1`. The prior draft received **CHANGES REQUIRED**. The seventh S2 worker recheck at `84b56eccf1247c6b6d8811225d42c62714482050` requested changes on `35d5951a`. The combined tier-E verdict remains pending for the revised draft, pre-declaration, fixture and S2 candidate `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`. Smoke needs a signed authorization and launch card. It has no recorded job ID. Gemma attempt 3 waits for that smoke. Its last attempt was `gemma-context-retry2-20261208c` (last recorded PID `2304547`). [Writer delivery][d3c] · [Local round][local]
- **Manuscript deliveries await integration.** D.3b asked whether forecast-based control improves final campaign gain. It matched worker-run and LLM-call caps, then audited the final incumbents on fresh seeds. Across 126 pairs, A5 minus A2 was +0.231 task noise-scale units (unadjusted 95% t interval [0.028, 0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, so the trial did not establish a learned forecast gain under these caps. The D.3b/E-SYN revision and development diagnostics have accepted reviews. The appendix follow-up awaits an independent verdict. HPO-REF `stage-20261210g` completed 252 audits and awaits a manuscript card. [Released D.3b table][d3b] · [Diagnostics handoff][diagnostics] · [HPO-REF record][hpo]

## Manuscript verification

Repository [dowlingwong/paper_B_manuscript][manuscript], branch `main`, exact commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. Both README `latexmk` builds passed. Ghostscript counted the pages. Each build reported three overfull boxes and zero undefined references or citations. The research submodule pin is `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Research pin][pin]

| Draft preview | Build | Pages | PDF SHA-256 |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `4a3c4b5b3c8b0cf68041928f716a4044d338a7f7875653df09efd20a4eae1b0e` |
| Gate pass | PASS | 45 | `7efe53bb0901105e83b2a8f143de18a7ec09ed7db6c71a41847afe0c48b03b58` |

| Task | Manuscript branch | Exact tip | Review |
| --- | --- | --- | --- |
| `writer/20261210-01` | `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | Accepted, `50a9bd97` |
| `writer/20261210-03` | `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | Pending |
| `writer/20261211-01` | `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | Accepted, `c9e5d69a` |
| `writer/20261212-01` | `writer-20261212-01-a4-calibration-disclosure` | `bb64650a55f843d0e474ac05c995df5594013675` | Accepted with minors at `b0f039ec`, wording applied and published |

The published draft still has slots for D.3b integration, the offline gate and rank agreement, formal C1, A4 secondary results, D.3c and HPO-REF. The offline gate compares A3 and A5 with A2 on held-out proposals using audited outcomes and a fixed run price. The effects, intervals and verdict depend on the single authorized read after both tiers' release receipts. Formal C1 needs the T0 release and its own analysis card. A4 needs its descriptive per-node secondary read under PRE-SECONDARY A. [Signed PLAN][plan] · [Release card][release-card]

## Checks and next round

Compute 263's evidence manifest passed 14/14 checks. `git diff --check` passed. This status report has no new independent verdict. Writer submitted zero jobs and opened zero test or evaluation files.

| Source | SHA-256 |
| --- | --- |
| Published PLAN | `50c94e4eb32f66fec6197708d5148e82f836474f11f4f639c9d243ff4d3544d9` |
| Coordinator STATE | `c8e1b55594427efacde0c9880d04b7b3dc3fdde3d8ef3b464bad5980b0219bbe` |
| Release card | `7f234008ea4a997ddffb99fed80b226cb21fa9544bfb88e645a76bc582bae547` |
| Reviewed release-row draft | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| Signed G.5 supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| Confirmed A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Effective release script | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| Compute 263 report | `2b0a332f9c0a8f5ab9f334947c188c7ad28684af8bb67c776b0dca371446f76b` |
| Compute 263 evidence manifest | `41a56e353453d994d76bef91438b23430b6a42d7bfc13737ab1671e46c7704d2` |
| Revised unsigned D.3c draft | `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |

**Next round.** Check the coordinator runtime and authorization for a fresh Sweep 1 attempt with the corrected checkout. Compute then follows `sweep1` → `sweep2` → `g5` and records each attempt and receipt. Check the combined D.3c verdict and manuscript integration, then take the first ready Writer card in queue order. Publication to both main branches and the research manuscript pin update belong to the coordinator.

**Decided alone.** Fetched into isolated Git metadata in the assigned research worktree after direct fetch was denied at `FETCH_HEAD`. Rebuilt a clean archive of published manuscript main inside the manuscript checkout. Preserved the parked claim-sheet and pre-migration manuscript edits on `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a`. The remote job status comes from Compute's timestamped host capture.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/eff33b7573d383296ad937019daf5460343d0cdf/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/e760c2c2ff9445c2fb04107d22c48e72c0ce07da/reports/20261212-writer-round-compute262.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/PLAN.md#12-december-2026-c--first-test-release-t0-and-t1-author
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/c6fd9b46e761377ed626b2bfe8feccac23c00764/reports/20261212-263-round-close.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/c6fd9b46e761377ed626b2bfe8feccac23c00764/reports/20261212-255-test-release-stop.md
[proof]: https://github.com/dowlingwong/Agent_paper_B/blob/c6fd9b46e761377ed626b2bfe8feccac23c00764/reports/20261212-256-test-release-proof.md
[release-card]: https://github.com/dowlingwong/Agent_paper_B/blob/eff33b7573d383296ad937019daf5460343d0cdf/tasks/compute/20261212-01-test-release-runs.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/530e013d3a3820986ae67c062a0c35e4e009108b/reports/20261212-local-round-close-compute263.md
[d3c]: https://github.com/dowlingwong/Agent_paper_B/blob/c486f0bbaa82f983dccbf51f09b979062ba46cb4/reports/20261212-writer-d3c-smoke-review-fixes.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[diagnostics]: https://github.com/dowlingwong/Agent_paper_B/blob/1a35fbdfba96855527388a32dda3ed6cbf0a81f3/reports/20261211-01-diagnostics-wording.md#independent-acceptance-and-round-close
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/70ba7fcee49eb864c6e2a22463c60bade2f50821/papers/manuscript
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
