# Writer round after Compute 264

for: coordinator

**Task IDs.** No ready Writer card. `writer/20261211-03` and `writer/20261210-03` await review. `writer/20261212-01` and `writer/20261212-02` are published. **Research base** `70ba7fcee49eb864c6e2a22463c60bade2f50821`. **Coordinator queue** `eff33b7573d383296ad937019daf5460343d0cdf`. The commit adding this report is the tip of `writer-report-20261212-compute264`, based on `coord/writer` at `21f276c70efd5520b3a118b1eac0720ea5a22c5c`. [Queue][queue] · [Previous round][previous]

**Next action recorded at intake.** Refresh the queue, reconcile Compute 264 against the recorded attempt IDs, and verify both published manuscript previews before closing an idle round.

- **Writer is idle.** The newest card is `writer/20261212-02`. Its reviewed release rows are published in PLAN §10. The A4 development calibration disclosure (`writer/20261212-01`) is published on manuscript `main`. The local session list includes Writer, Local and Compute workers. The `paperb-coordinator` runtime named in `COORDINATOR` is absent, and the published holder record has no successor. [Queue][queue] · [Signed PLAN][plan] · [Manuscript][manuscript] · [Local round][local]
- **The Sweep 1 STOP stands.** `compute/20261212-01` attempt `test-release-t0-20261212a` (deepthought pane PID `2590378`) exited 1 at the published-authority check. Read-only diagnostic `test-release-diag-20261212a` ended before its check, and `test-release-diag-20261212b` (pane PID `2613094`, Python PID `2613096`) exited 0 with the correct execution checkout. Compute 264 reports that the three test output roots and receipts are absent. A fresh authorization is required before retrying. [STOP record][stop] · [Diagnostic][proof] · [Release card][release-card] · [Compute 264][compute]
- **Running elsewhere.** Compute's 17:08–17:11 UTC captures found zero project HTCondor jobs and no Paper B job on the checked hosts. Historical job `760065` was removed with zero runtime. The three free NEMO2 L40S GPUs seen in round 263 were gone in round 264's captures. [Compute 264][compute]
- **D.3c is pending.** The revised unsigned Writer draft is on `writer-20261212-03-d3c-smoke-review-fixes` at `d9adc780192d0b75357ab302331e9f592ec4a2d1`. The prior draft's tier-E verdict was **CHANGES REQUIRED**. The revised draft, pre-declaration, fixture and S2 driver candidate `9fa56be7d4b95689790bacf5e1aba9b377b59c2e` await the combined tier-E decision. The seventh worker review (`84b56eccf`) requested changes on prior candidate `35d5951a`. The smoke needs a signed authorization and launch card. It has no recorded job ID. Gemma attempt 3 waits for that smoke. Its last attempt was `gemma-context-retry2-20261208c` (last recorded PID `2304547`). [Writer delivery][d3c] · [Local round][local]
- **Published result awaiting manuscript integration.** D.3b asked whether forecast-based control improves final campaign gain. It matched worker-run and LLM-call caps, then audited the final incumbents on fresh seeds. Across 126 pairs, A5 minus A2 was +0.231 task noise-scale units (unadjusted 95% t interval [0.028, 0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, so the trial did not establish a learned forecast gain under these caps. The D.3b/E-SYN revision and development diagnostics have accepted reviews. The appendix follow-up awaits an independent verdict. HPO-REF `stage-20261210g` completed 252 audits and awaits a manuscript card. [Released D.3b table][d3b] · [Prior delivery status][previous] · [HPO-REF record][hpo]

## Manuscript verification

Repository [dowlingwong/paper_B_manuscript][manuscript], branch `main`, exact commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. Both README `latexmk` builds passed. Ghostscript counted the pages. Each build reported three overfull boxes and zero undefined references or citations. The research repository still pins manuscript commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Research pin][pin]

| Draft preview | Build | Pages | PDF SHA-256 |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `1db2c91a06de748d9c4bc361f58615ea44f478c8a8bff6a67b21991185e2e034` |
| Gate pass | PASS | 45 | `35f4758ce5858f254571c54a3c8978587cb1c58ad17979aaf9d2cd50ad8161e1` |

| Task | Manuscript branch | Exact tip | Review |
| --- | --- | --- | --- |
| `writer/20261210-01` | `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | Accepted, `50a9bd97` |
| `writer/20261210-03` | `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | Pending |
| `writer/20261211-01` | `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | Accepted, `c9e5d69a` |
| `writer/20261212-01` | `writer-20261212-01-a4-calibration-disclosure` | `bb64650a55f843d0e474ac05c995df5594013675` | Accepted with minors at `b0f039ec`, wording applied and published |

The published drafts retain placeholders for D.3b integration, the offline gate and offline–online agreement, formal C1, A4 secondary results, D.3c and HPO-REF. The offline gate compares A3 and A5 with A2 on held-out proposals using audited outcomes and a fixed run price. Its estimates and verdict come from one authorized read after both tiers' receipts. Formal C1 needs released T0 data and a separate analysis card routed after both tiers' receipts. A4 is a descriptive per-node secondary read under PRE-SECONDARY A. [Signed PLAN][plan] · [Release card][release-card]

## Checks and next round

**Independent review: ACCEPTED.** The fresh round-report reviewer verified the queue, attempt IDs, reported evidence, build logs, page counts and hashes. The verdict applies to this report.

Compute 264's evidence manifest passed 15/15 SHA-256 checks. `git diff --check` passed. The builds are local draft checks. Writer opened zero test or evaluation files and submitted zero jobs.

| Source | SHA-256 |
| --- | --- |
| Published PLAN | `50c94e4eb32f66fec6197708d5148e82f836474f11f4f639c9d243ff4d3544d9` |
| Coordinator STATE | `c8e1b55594427efacde0c9880d04b7b3dc3fdde3d8ef3b464bad5980b0219bbe` |
| Release card | `7f234008ea4a997ddffb99fed80b226cb21fa9544bfb88e645a76bc582bae547` |
| Reviewed release-row draft | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| Signed G.5 supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| Confirmed A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Effective release script | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| Compute 264 report | `d6891f751259bcea1c02a973e40cd7e3281aaaf8ae87372382d6358062e48cef` |
| Compute 264 evidence manifest | `4f0bb25feaa9270f9ed52a7be2fbbf2186e4fde54ad1d31a8e30f9ac8f0310a6` |
| Revised unsigned D.3c draft | `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |

**Next round.** Check the coordinator runtime and authorization for a fresh Sweep 1 attempt with the corrected checkout. Compute then follows `sweep1` → `sweep2` → `g5` and records each attempt and receipt. Writer checks the combined D.3c verdict and manuscript integration, then takes the first ready card. The coordinator publishes to both main branches and updates the research manuscript pin.

**Decided alone.** Fetched into isolated Git metadata in the assigned research and manuscript worktrees after the direct fetches were denied at `FETCH_HEAD`. Rebuilt a clean archive of published manuscript main inside its checkout. This round created one registered worktree for the pushed report. Its checkout and this round's build and verification scratch are disposable after the push. Preserved the parked claim-sheet and pre-migration manuscript edits on `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a`. The remote job status comes from Compute's timestamped host capture.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/eff33b7573d383296ad937019daf5460343d0cdf/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/21f276c70efd5520b3a118b1eac0720ea5a22c5c/reports/20261212-writer-round-compute263.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/PLAN.md#12-december-2026-c--first-test-release-t0-and-t1-author
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/1ad5eb18d6047600bd25741587e3b2e486c1f644/reports/20261212-264-round-close.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/1ad5eb18d6047600bd25741587e3b2e486c1f644/reports/20261212-255-test-release-stop.md
[proof]: https://github.com/dowlingwong/Agent_paper_B/blob/1ad5eb18d6047600bd25741587e3b2e486c1f644/reports/20261212-256-test-release-proof.md
[release-card]: https://github.com/dowlingwong/Agent_paper_B/blob/eff33b7573d383296ad937019daf5460343d0cdf/tasks/compute/20261212-01-test-release-runs.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/9a9cfd69204925d3e249282e94141c0b268ebd92/reports/20261212-local-round-close-compute264.md
[d3c]: https://github.com/dowlingwong/Agent_paper_B/blob/c486f0bbaa82f983dccbf51f09b979062ba46cb4/reports/20261212-writer-d3c-smoke-review-fixes.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/70ba7fcee49eb864c6e2a22463c60bade2f50821/papers/manuscript
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
