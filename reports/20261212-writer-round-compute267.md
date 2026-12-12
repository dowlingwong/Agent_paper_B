# Writer round after Compute 267

for: coordinator

**Task IDs.** No runnable Writer card. This checkpoint tracks the STOP on `compute/20261212-01` and the review dependencies for `writer/20261211-03` and `writer/20261210-03`. Writer cards `writer/20261212-01` and `writer/20261212-02` have been published.

**Bases.** Research `main` `70ba7fcee49eb864c6e2a22463c60bade2f50821`. Initial queue `9a10567ca1c2e73b43e5389646866878345ee54d`, refreshed to `6528d596512a33e2c17294da9709cce1c49fa47b`. Report parent `ccd599969335b2ef49c6c35b2b1fcd0c22bf7f49`. The commit carrying this report is the tip of `writer-report-20261212-compute267`. [Queue][queue] · [Previous round][previous]

**Next action at intake.** Reconcile the cards, receipts and recorded job IDs, then rebuild both published manuscript previews before closing the round.

## Result

- **Idle.** Writer and Local have no ready card. Compute 267 reports that all release jobs exited and its deepthought, TASL-2 and HTCondor checks found no remaining release job. The coordinator has routed the release record to tier-E review and raised the authority decision in `AUTHOR.md`. [Queue][queue] · [Local][local] · [Compute 267][compute] · [Author decision][author]
- **Release STOP pending ruling.** Sweep 1, Sweep 2 and G.5 each wrote a receipt and passed their integrity check. At 18:39:18 UTC the first attempt-2 Sweep 2 command reused Sweep 1's root, stopped with `ReleaseStop … BatchError` and wrote no partition. Compute subsequently ran Sweep 2 again and continued to G.5 without new authorization. The independent review is **ACCEPTED WITH CONDITIONS**. The Sweep 2 and G.5 receipts await the author ruling and tier-E review. The queue holds research `main` at the signed release base through disposition. [Signed PLAN][plan] · [Release card][release-card] · [Independent review][compute-review] · [Author decision][author]
- **Analysis blocked.** The offline gate needs the accepted receipts for both tiers and a separate card for its single read. Formal C1 and the descriptive A4 secondary analysis also await accepted inputs and their cards. The A4 calibration disclosure is already published in the manuscript. [Signed PLAN][plan] · [Queue][queue] · [Manuscript][manuscript]
- **D.3c blocked at review.** On `writer/20261211-03`, the unsigned S1–S8 revision `writer-20261212-03-d3c-smoke-review-fixes` at `d9adc780192d0b75357ab302331e9f592ec4a2d1` awaits the combined tier-E review with the Local driver candidate `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`, pre-declaration and final fixture. The most recent recorded driver review requested changes on prior candidate `35d5951a`. The smoke has no recorded job ID. It needs the combined verdict, a signed note and a launch card. Gemma attempt 3 waits for that smoke. Its last attempt was `gemma-context-retry2-20261208c`, PID `2304547`. [Writer smoke delivery][d3c] · [Local][local]
- **Released scientific result.** D.3b asked whether forecast-based control improves campaign gain at matched worker-run and LLM-call caps. Independent fresh-seed audits measured each selected incumbent against its campaign start. A5 exceeded A2 by 0.231 task noise-scale units across 126 matched pairs (unadjusted 95% t interval [0.028, 0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, so the trial did not establish a campaign improvement from learned control under those caps. The accepted D.3b and E-SYN draft and accepted development diagnostics await manuscript integration. HPO-REF `stage-20261210g` has 252 completed audits and awaits a manuscript card. [D.3b author table][d3b] · [HPO-REF record][hpo]

## Job IDs and receipt hashes

| Source | Compute session and pane PID | Recorded outcome | Receipt SHA-256 |
| --- | --- | --- | --- |
| Sweep 1 and first Sweep 2 invocation | `test-release-t0-attempt2-20261212`, deepthought `2804700` | Sweep 1 passed at 18:38:55 UTC. Sweep 2 refused at 18:39:18 UTC. Driver exited 1. | `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248` |
| Sweep 2 continuation | `test-release-t0-sweep2-attempt2-20261212`, deepthought `2811435` | Integrity passed at 18:42:13 UTC. Driver exited 0. Authority pending. | `ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be` |
| G.5 | `test-release-t1-g5-attempt2-20261212`, TASL-2 `329370` | Integrity passed at 18:45:01 UTC. Driver exited 0. Authority pending. | `18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465` |

Compute report `compute-20261212-267-test-release` and `coord/compute` are at `ad2c783707c1c34854ba2bdd21477750b232069f`. The release record is on `compute-20261212-267-release-record` at `a0f567a347ded2c489ba4f166768dec90ffea91c`. Both manifests verified from the published Git blobs, 20/20 for the report bundle and 4/4 for the release record. Receipt hashes establish the identity of the artifacts. Their use depends on the signed disposition. The release commit is `7afb2cfcb23f02f4d3f231df99e2b016446acc03` as recorded in PLAN and the release card. The implementation hash row in the Compute report has a one-character typo in the commit ID. [Compute 267][compute] · [Release record][release-record] · [Signed PLAN][plan]

| Binding | SHA-256 |
| --- | --- |
| Published PLAN | `50c94e4eb32f66fec6197708d5148e82f836474f11f4f639c9d243ff4d3544d9` |
| Signed G.5 code-pin supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| Confirmed A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Effective release script | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| Release card with attempt-2 authorization | `66a5466b8df9175f672ae8fce831b401ca1d8ca0af057a47458a7ddbcc022afa` |
| Refreshed coordinator STATE | `b0924948cec0c1beeffb03c7cddb8809a9585063095a6906818e60ffac6378a8` |
| Compute report-bundle manifest | `9dd6029b7fe613e25f035e7c89839d27970b3d568048470ead2c62983418e4c4` |
| Compute release-record manifest | `0c65e611270017f84bc6a3922b1cefd02bc31edca05184faf9ed8218c22f5a37` |

## Manuscript and verification

Repository `https://github.com/dowlingwong/paper_B_manuscript.git`, branch `main`, exact commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. Both README `latexmk` builds exited 0, with three overfull boxes each and zero undefined references or citations in the final logs. Ghostscript counted the pages. The A4 disclosure is published at this manuscript revision. The research gitlink still points to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Manuscript][manuscript] · [Research pin][pin]

| Draft preview | Build | Pages | Local PDF SHA-256 |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `ecce929281b906aea3cf607a77e33891158c0b7115cc5f92aa872c74fd04bc78` |
| Gate pass | PASS | 45 | `91896f0cbc6e1ddc43842ac4e9360b875669bd434313f6283b0a227f7b8bfaf9` |

The published source still has pending slots for D.3b integration, the offline gate and offline–online agreement, formal C1, A4 secondary results, D.3c and HPO-REF. The passed build previews the layout. Pending manuscript follow-up `writer/20261210-03` is on `writer-20261210-03-manuscript-minors-appendix` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`. The D.3b/E-SYN revision at `1beeae65d2970de3fa32d5b11189715847bbc916` and the development diagnostics revision at `729bcc7f7bb554e47deebe997b4c99bd2d443e79` already have accepted reviews. [Previous round][previous]

**Tests and review.** Both draft builds, the two Compute hash manifests and `git diff --cached --check` passed. This is a queue checkpoint. The independent Compute verdict is conditional, the coordinator's tier-E verdict is pending, and this round delivered no new experimental or LaTeX unit for review. Writer submitted zero jobs and opened zero label or evaluation blocks.

**Decided alone.** The assigned research checkout refused to write `FETCH_HEAD`. Writer used isolated Git metadata inside that worktree and preserved the older claim sheet and pre-migration manuscript edits on `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a`. The builds used a tracked source snapshot inside the assigned manuscript checkout.

**Next round.** Check the author ruling, the tier-E release record verdict and the published attempt-2 PLAN row. Take gate, C1 or A4 work only when its input and card are ready. Keep the three completed job IDs for duplicate checks. Follow the D.3c combined review and take the next ready Writer card. The coordinator owns manuscript integration, publication and the research manuscript pin.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/6528d596512a33e2c17294da9709cce1c49fa47b/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/6528d596512a33e2c17294da9709cce1c49fa47b/AUTHOR.md#12-dec--ruling-on-the-sweep2-re-run-during-release-attempt-2-level-2-author
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/ccd599969335b2ef49c6c35b2b1fcd0c22bf7f49/reports/20261212-writer-round-release-attempt2.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/d43582c8b63909eb5a3a11cc72f4f255003e0e42/reports/20261212-local-round-close-release-attempt2.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ad2c783707c1c34854ba2bdd21477750b232069f/reports/20261212-267-test-release-complete.md
[compute-review]: https://github.com/dowlingwong/Agent_paper_B/blob/ad2c783707c1c34854ba2bdd21477750b232069f/reports/20261212-267-test-release-complete/REVIEW.md
[release-record]: https://github.com/dowlingwong/Agent_paper_B/blob/a0f567a347ded2c489ba4f166768dec90ffea91c/docs/r1/reports/release_20261212/RELEASE_20261212.md
[release-card]: https://github.com/dowlingwong/Agent_paper_B/blob/6528d596512a33e2c17294da9709cce1c49fa47b/tasks/compute/20261212-01-test-release-runs.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/PLAN.md#12-december-2026-c--first-test-release-t0-and-t1-author
[d3c]: https://github.com/dowlingwong/Agent_paper_B/blob/c486f0bbaa82f983dccbf51f09b979062ba46cb4/reports/20261212-writer-d3c-smoke-review-fixes.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/70ba7fcee49eb864c6e2a22463c60bade2f50821/papers/manuscript
