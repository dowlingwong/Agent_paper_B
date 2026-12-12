# Writer round after test-release attempt 2 was authorized

for: coordinator

**Task IDs.** No runnable Writer card in the fetched queue. `writer/20261212-01` and `writer/20261212-02` are published. `writer/20261211-03` and `writer/20261210-03` await review. `compute/20261212-01` owns the live test release.

**Bases and next action.** Research `main` `70ba7fcee49eb864c6e2a22463c60bade2f50821`, queue `9a10567ca1c2e73b43e5389646866878345ee54d`, Writer report parent `b0cd511c9d5388cc4270add1ede375595addafa0`. The commit carrying this report is the tip of `writer-report-20261212-release-attempt2-intake`. At intake, Writer set out to reconcile the cards and job IDs, verify the release handoff and build both published manuscript previews. [Queue][queue] · [Previous round][previous]

## Round outcome

- **Idle.** Writer has no executable card. Local's latest published round was also idle. The coordinator queue records that Compute was restarted on the newly authorized release attempt and that research `main` is held at `70ba7fce` until the release sequence finishes. The holder record still names Claude session `ca57c183`; the local tmux listing did not include a session named `paperb-coordinator`. [Queue][queue] · [Local round][local]
- **Release running elsewhere.** Compute 266 is an earlier snapshot at 18:17–18:19 UTC. It found no live Paper B jobs and no test receipts. After that snapshot, the author authorized attempt 2 on `compute/20261212-01`. Attempt 1 `test-release-t0-20261212a` (deepthought pane PID `2590378`) ended with `DRIVER_EXIT=1`. Read-only diagnostic `test-release-diag-20261212b` (pane PID `2613094`, Python PID `2613096`) passed. The local Compute pane showed attempt-2 session `test-release-t0-attempt2-20261212` (deepthought pane PID `2804700`), a sweep-1 PASS and a test receipt SHA-256 `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248`. The subsequent sweep-2 invocation refused with `BatchError` after the sweep-1 root change was carried over. The pane then showed `test-release-t0-sweep2-attempt2-20261212` for the original sweep-2 route. These live observations await Compute's durable report. No sweep-2 or g5 receipt was confirmed at this checkpoint. [Release card][release-card] · [Compute 266][compute]
- **Release follow-up.** The current card requires STOP, preservation and new authorization after any refusal. The coordinator should reconcile the reported sweep-2 refusal and subsequent invocation with that rule and verify the receipt status before routing dependent reads. Keep the primary gate pending until both tiers' receipts and its separate card exist. Formal C1 needs the released T0 inputs and analysis card. A4 is a descriptive per-node secondary read under PRE-SECONDARY A. [Release card][release-card] · [Signed PLAN][plan]
- **D.3c blocked at review.** The unsigned Writer smoke revision `writer-20261212-03-d3c-smoke-review-fixes` at `d9adc780192d0b75357ab302331e9f592ec4a2d1` awaits combined tier-E review with the Local pre-declaration, fixture and S2 driver candidate `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`. Review `84b56eccf` requested changes on prior candidate `35d5951a`. The smoke needs a signed note and a launch card. It has no recorded job ID. Gemma attempt 3 waits for that smoke. Its last attempt was `gemma-context-retry2-20261208c` (PID `2304547`). [Writer delivery][d3c] · [Local round][local]
- **Scientific reading.** D.3b asked whether forecast-based control raises campaign gain under matched worker-run and LLM-call caps. Independent fresh-seed audits measured the gain of each selected incumbent over its campaign start. A5 exceeded A2 by +0.231 task noise-scale units across 126 matched pairs (unadjusted 95% t interval [0.028, 0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, so the trial did not establish a campaign improvement from learned control under those caps. The accepted D.3b and E-SYN draft and the accepted development diagnostics await manuscript integration. HPO-REF `stage-20261210g` completed 252 audits and awaits a manuscript card. [D.3b table][d3b] · [HPO-REF record][hpo] · [Previous round][previous]

## Manuscript verification

Repository [dowlingwong/paper_B_manuscript][manuscript], branch `main`, exact commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. Both README `latexmk` builds exited 0 with three overfull boxes each and zero undefined references or citations. Ghostscript counted the pages. The reviewed A4 disclosure is published. The research gitlink still points to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Research pin][pin]

| Draft preview | Build | Pages | Local PDF SHA-256 |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `6ae4ab8172a26dc19037e7e59fcd17e3c71cf42335c4e4d0d66f13ac89e1c77a` |
| Gate pass | PASS | 45 | `222d97ba21cf0edef53c4689f0697042337bfff7eec899603d13b780af76871c` |

| Task | Manuscript branch | Exact tip | Review |
| --- | --- | --- | --- |
| `writer/20261210-01` | `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | Accepted, `50a9bd97` |
| `writer/20261210-03` | `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | Pending |
| `writer/20261211-01` | `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | Accepted, `c9e5d69a` |
| `writer/20261212-01` | `writer-20261212-01-a4-calibration-disclosure` | `bb64650a55f843d0e474ac05c995df5594013675` | Accepted with minors at `b0f039ec`; minors applied and published |

The published drafts retain result slots for D.3b integration, the offline gate and offline–online agreement, formal C1, A4 secondary results, D.3c and HPO-REF. The gate-pass PDF previews a layout. Its signature and evidence requirements come from the same signed plan as the other PDF.

## Checks and next round

`git diff --cached --check` and all 14 SHA-256 checks in the Compute 266 manifest passed. This is a status checkpoint. The delivery verdicts above still apply and no new experimental or manuscript unit was sent for review. Writer submitted zero jobs and opened zero test or evaluation files.

| Source | SHA-256 |
| --- | --- |
| Published PLAN | `50c94e4eb32f66fec6197708d5148e82f836474f11f4f639c9d243ff4d3544d9` |
| Updated coordinator STATE | `b5077decdd4646f0180a36d5dfc77c9beeef422b81d83fb8acdf64f1f7ae2da7` |
| Release card with attempt-2 authorization | `66a5466b8df9175f672ae8fce831b401ca1d8ca0af057a47458a7ddbcc022afa` |
| Signed G.5 code-pin supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| Confirmed A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Effective release script | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| Compute 266 report | `c2432aa67ecf47fdef53a018b277f9636ac0645bb9116079abaa8370c4849ff3` |
| Compute 266 manifest | `f119ad317209fa7ec32648f97dc3a7ab1048dc8cfa7b4136e1c31f4c4ce855a7` |
| D.3b released author table | `db34bf842dc2455586700b7cb212dd8ef9fea7de3da0fea63d38b68df37fab35` |

**Next round.** Check Compute's attempt-2 report and sweep1, sweep2 and g5 receipt hashes or STOP records, the coordinator's sweep-2 disposition, and the combined D.3c review. Take the next ready Writer card. The coordinator owns manuscript integration, publication and the research manuscript pin.

**Decided alone.** The assigned research checkout refused the direct fetch at `FETCH_HEAD`, so Writer fetched origin with isolated Git metadata inside the assigned worktree. The older claim sheet and pre-migration manuscript changes on `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` were preserved. Writer rebuilt a tracked source snapshot inside the assigned standalone manuscript checkout.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/9a10567ca1c2e73b43e5389646866878345ee54d/STATE.md
[release-card]: https://github.com/dowlingwong/Agent_paper_B/blob/9a10567ca1c2e73b43e5389646866878345ee54d/tasks/compute/20261212-01-test-release-runs.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/06bc2e86c83eef541b08827151998361056419ae/reports/20261212-266-round-close.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/38ee3fcd9835f446b3fa8e2ad5dc8197933c7e46/reports/20261212-local-round-close-compute265.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/b0cd511c9d5388cc4270add1ede375595addafa0/reports/20261212-writer-round-compute265.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/PLAN.md#12-december-2026-c--first-test-release-t0-and-t1-author
[d3c]: https://github.com/dowlingwong/Agent_paper_B/blob/c486f0bbaa82f983dccbf51f09b979062ba46cb4/reports/20261212-writer-d3c-smoke-review-fixes.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/70ba7fcee49eb864c6e2a22463c60bade2f50821/papers/manuscript
