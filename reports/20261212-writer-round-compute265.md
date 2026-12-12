# Writer round after Compute 265

for: coordinator

**Task IDs.** No runnable Writer card. `writer/20261212-01` and `writer/20261212-02` are published. `writer/20261211-03` and `writer/20261210-03` await review. Research base `70ba7fcee49eb864c6e2a22463c60bade2f50821`, queue `eff33b7573d383296ad937019daf5460343d0cdf`, report parent `c7312a689479350c69461a30067e7b3a85100a5a`. The commit adding this report is the tip of `writer-report-20261212-compute265`. [Queue][queue] · [Previous round][previous]

**Intake action.** Fetch the queue and reports, check the recorded job IDs against Compute 265, and rebuild both published manuscript previews before closing the round.

- **Idle.** Writer and Local found no runnable cards. The `paperb-coordinator` tmux session was absent at intake. The holder record still names Claude Code session `ca57c183-9968-4874-9890-384ae125185a`. [Queue][queue] · [Holder][holder] · [Local round][local]
- **Sweep 1 STOP.** Under `compute/20261212-01`, `test-release-t0-20261212a` (deepthought pane PID `2590378`) exited 1 in the published-authority check. Read-only diagnostic `test-release-diag-20261212a` ended before its check. Diagnostic `test-release-diag-20261212b` (pane PID `2613094`, Python PID `2613096`) exited 0 in the corrected checkout. Compute 265 found the three test output roots and receipts absent. Attempt 2 still needs fresh authorization. [STOP][stop] · [Diagnostic][proof] · [Compute 265][compute]
- **Running elsewhere.** Compute's 17:43–17:44 UTC captures showed zero Paper B HTCondor jobs and no Paper B job on the checked hosts. Historical job `760065` was removed without matching. The running job `760361` belongs to Paper A. The pool advertised one free NEMO2 L40S on `g3608` in both captures. [Compute 265][compute]
- **D.3c.** The revised unsigned smoke draft `writer-20261212-03-d3c-smoke-review-fixes` at `d9adc780192d0b75357ab302331e9f592ec4a2d1` awaits the combined tier-E decision with the pre-declaration, fixture and S2 driver candidate `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`. Review `84b56eccf` requested changes on prior candidate `35d5951a`. The smoke still needs a signed authorization and launch card. It has no recorded job ID. Gemma attempt 3 waits for that smoke. Its last attempt was `gemma-context-retry2-20261208c`, most recently recorded with PID `2304547`. [Writer delivery][d3c] · [Local round][local] · [Previous round][previous]
- **Manuscript evidence.** D.3b asked whether forecast-based control improves final campaign gain at matched worker-run and LLM-call caps. Fresh-seed audits of the final incumbents gave A5 minus A2 of +0.231 task noise-scale units across 126 pairs (unadjusted 95% t interval [0.028, 0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, so the trial did not establish an improvement from learned control under these caps. The accepted D.3b/E-SYN revision and development diagnostics await integration. HPO-REF `stage-20261210g` completed 252 audits and awaits a manuscript card. [D.3b result][d3b] · [HPO-REF record][hpo] · [Previous round][previous]

## Manuscript verification

Repository [dowlingwong/paper_B_manuscript][manuscript], branch `main`, exact commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. Both README `latexmk` builds exited 0 with three overfull boxes each and zero undefined references or citations. Ghostscript counted the pages. Research still pins manuscript commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Research pin][pin]

| Draft preview | Build | Pages | PDF SHA-256 |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `cc825ba85a0e6d62e4eae27753d5f3084550a2b1f8e3b36d2cdde3c3aae4d6e7` |
| Gate pass | PASS | 45 | `bdb0c90d15cff707ab5ca6da7a25ec8ebc6e66506c3a810f5b8b9b37e319a0b1` |

| Task | Manuscript branch | Exact tip | Review |
| --- | --- | --- | --- |
| `writer/20261210-01` | `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | Accepted, `50a9bd97` |
| `writer/20261210-03` | `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | Pending |
| `writer/20261211-01` | `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | Accepted, `c9e5d69a` |
| `writer/20261212-01` | `writer-20261212-01-a4-calibration-disclosure` | `bb64650a55f843d0e474ac05c995df5594013675` | Accepted with minors at `b0f039ec`, wording applied and published |

The published drafts retain placeholders for D.3b integration, the offline gate and offline–online agreement, formal C1, A4 secondary results, D.3c and HPO-REF. The offline gate compares A3 and A5 with A2 on held-out proposals using audited outcomes and a fixed run price. The signed plan requires both tiers' receipts before the single gate read. C1 needs the released T0 data and its analysis card. A4 is a descriptive per-node secondary read under PRE-SECONDARY A. [Signed PLAN][plan] · [Release card][release-card]

## Checks and next round

Compute 265's manifest passed 13/13 SHA-256 checks. `git diff --check` passed. This is a status checkpoint. The delivery review verdicts above still apply, and the D.3c tier-E verdict is pending. Writer submitted zero jobs and opened zero test or evaluation files.

| Source | SHA-256 |
| --- | --- |
| Published PLAN | `50c94e4eb32f66fec6197708d5148e82f836474f11f4f639c9d243ff4d3544d9` |
| Coordinator STATE | `c8e1b55594427efacde0c9880d04b7b3dc3fdde3d8ef3b464bad5980b0219bbe` |
| Release card | `7f234008ea4a997ddffb99fed80b226cb21fa9544bfb88e645a76bc582bae547` |
| Reviewed release-row draft | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| Signed G.5 supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| Confirmed A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Effective release script | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| Compute 265 report | `2b0d1122b304f814fa11e67a43c1ad701f241fbb9407b994679ab14ada17af81` |
| Compute 265 manifest | `2b33206aa8e22f3c2ac77d1948214517b0db02774ceb03aabecfa6ee09add555` |
| Revised unsigned D.3c draft | `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |
| D.3b released author table | `db34bf842dc2455586700b7cb212dd8ef9fea7de3da0fea63d38b68df37fab35` |

**Next round.** Check the coordinator runtime, fresh authorization for Sweep 1 on the corrected checkout, and the combined D.3c review. After authorization, Compute follows `sweep1` → `sweep2` → `g5` and records each attempt and receipt. Writer takes the first ready card. The coordinator owns manuscript integration, publication to both main branches and the research manuscript pin.

**Decided alone.** Used isolated Git metadata after the assigned research checkout refused the direct fetch at `FETCH_HEAD`. Rebuilt a clean archive of published manuscript main inside its assigned checkout. Preserved the parked claim-sheet and pre-migration manuscript changes on `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a`. Remote job status comes from Compute's timestamped host capture.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/eff33b7573d383296ad937019daf5460343d0cdf/STATE.md
[holder]: https://github.com/dowlingwong/Agent_paper_B/blob/eff33b7573d383296ad937019daf5460343d0cdf/COORDINATOR
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/c7312a689479350c69461a30067e7b3a85100a5a/reports/20261212-writer-round-compute264.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/PLAN.md#12-december-2026-c--first-test-release-t0-and-t1-author
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/f21d07e5ef120e6be4c60b5baaba86f4547c6bc1/reports/20261212-265-round-close.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/f21d07e5ef120e6be4c60b5baaba86f4547c6bc1/reports/20261212-255-test-release-stop.md
[proof]: https://github.com/dowlingwong/Agent_paper_B/blob/f21d07e5ef120e6be4c60b5baaba86f4547c6bc1/reports/20261212-256-test-release-proof.md
[release-card]: https://github.com/dowlingwong/Agent_paper_B/blob/eff33b7573d383296ad937019daf5460343d0cdf/tasks/compute/20261212-01-test-release-runs.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/38ee3fcd9835f446b3fa8e2ad5dc8197933c7e46/reports/20261212-local-round-close-compute265.md
[d3c]: https://github.com/dowlingwong/Agent_paper_B/blob/c486f0bbaa82f983dccbf51f09b979062ba46cb4/reports/20261212-writer-d3c-smoke-review-fixes.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/70ba7fcee49eb864c6e2a22463c60bade2f50821/papers/manuscript
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
