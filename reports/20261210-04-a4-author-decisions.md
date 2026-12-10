# A4 staged-freeze drafts with the author's decisions

for: coordinator

- **Task and base.** `writer/20261210-04`, follow-up from draft tip `d75b69fbf6242fad2eb9b1595eef2ea3228164db`, published research main `f09d73f19b1470de4467d15b4cf90609a0993201`, coordinator queue `3e2133b1f9274914cce46b98957b291e1dee2a84`, and writer report parent `be44909612079dd48d1e13dbcc6ddd1745c76c3c`. [Task card](https://github.com/dowlingwong/Agent_paper_B/blob/3e2133b1f9274914cce46b98957b291e1dee2a84/tasks/writer/20261210-04-a4-draft-text-fixes.md)
- **Delivered.** Research branch `writer-20261210-04-a4-author-decisions` at `28adcf515eabb74ede48a872953d5f507d19d746`. The two unsigned drafts now cite R1-A4-DECISIONS and contain the reviewed wording for the first release, conditional calibration target, prediction-pass fallback and retry rules, 8 held device-hour reporting threshold, and Ada memory floor. The amendment includes both recheck wording edits. The companion G.5 supersession carries S1–S3, including the complete effective pin set and the sequencing rule for train/dev readers. [Draft changes](https://github.com/dowlingwong/Agent_paper_B/commit/28adcf515eabb74ede48a872953d5f507d19d746) · [Published decision](https://github.com/dowlingwong/Agent_paper_B/blob/f09d73f19b1470de4467d15b4cf90609a0993201/docs/r1/PLAN.md#10-december-2026-a--hpo-ref-stage-approval-and-a4-staged-freeze-decisions-author)
- **Question, method, result and claim.** A4 asks how well a zero-shot self-assessment predicts the immediate gain of a proposed edit in the preregistered per-node comparison. The draft specifies a 6,658-proposal roster, a first score of uncalibrated forecasts on eligible development edits, and two isotonic maps fitted on receipted development labels. The A4 result is pending. The separate D.3b experiment compared learned control at matched caps of 20 worker runs and 80 manager calls across 126 paired starts, with ten fresh seeds per terminal audit. A5 minus A2 was +0.231 node-noise units (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, so the campaign experiment did not establish a learned-control gain. [Released D.3b result](https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md)
- **Checks and review.** `git diff --check` passed. Matched D1–D5 to the exact independent recheck wording and the published row. Verified both amendment wording edits, the draft links and unsigned status, the remaining launch placeholders, the 17-key supersession template, and all eight original G.5 code pins against the signed implementation and published main. The two-file change is documentation only. The full `r1/tests` comparison is part of Local's executable delivery. The prior independent tier-E verdict was **ACCEPTED WITH MINORS** at `681783256083360f1bc29710bbb4affb41becd9a`. The independent verdict at `28adcf51` is pending. [Independent recheck](https://github.com/dowlingwong/Agent_paper_B/blob/510f1a3ac5c33f243bfbf6bd8f0a118f8f02afde/docs/r1/reviews/A4_STAGED_DRAFTS_CLAUDE_RECHECK_20261210.md)
- **Next.** Coordinator routes the short tier-E recheck and then brings the amendment to the author for signature. In parallel, Local prepares and reviews the executable and release paths, and Compute owns the metadata-only host hash receipt and authorized preflight. The unsigned run authorization still needs the exact roster digest, preflight cap and measured memory floor, code and review commits, input manifest, signed amendment digest and run ID. The G.5 supersession needs the reviewed implementation and checker digests, its own tier-E acceptance and author signature. Test/evaluation release and the single gate read have their separate prerequisites. [Local card](https://github.com/dowlingwong/Agent_paper_B/blob/3e2133b1f9274914cce46b98957b291e1dee2a84/tasks/local/20261210-01-a4-gate-release-path.md)

**Decided alone.** I linked to the exact published PLAN commit so that the decision reference resolves from the older draft branch. The sandbox denied Git metadata writes in the assigned checkouts, so I fetched and committed in isolated checkouts inside the allotted worktrees. Writer submitted zero jobs and used committed metadata and released aggregates. A4 prediction and test data were outside this round's inputs.

## Manuscript checkpoint

[dowlingwong/paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript), branch `writer-20261210-03-manuscript-minors-appendix`, exact tip `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`. Manuscript main and the research submodule pin point to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The A4 edits are in the research repository. The manuscript follow-up still awaits coordinator review at `1adf1b30`. The predecessor `1beeae65d2970de3fa32d5b11189715847bbc916` was **ACCEPTED** at `50a9bd97da04b22e99fe6522374701f5e964b59c`. [Manuscript delivery](20261210-03-manuscript-minors-appendix.md)

Rebuilt both README `latexmk` previews at the exact manuscript tip. The gate non-pass preview passed at **47 pages** and the gate-pass preview passed at **45 pages**. Ghostscript counted the pages. Inspected full-document contact sheets for both. Both final preview logs have the two recorded overfull boxes (3.84 pt and 16.61 pt) and zero undefined references or citations. The `FinalPaper` check exited 12 with the expected unset gate-outcome diagnostic. Pending slots cover the gate and rank agreement, C1, planned diagnostics, D.3c and reference-proposer results.

## Queue and job records after the task push

| Lane | State and next dependency |
| --- | --- |
| Writer | Cards 01–03 have deliveries. Card 04's author-decision follow-up is delivered. The refreshed queue has no further runnable Writer card. Check the A4 short recheck, manuscript follow-up review, evidence releases and new assignments. |
| A4/gate and C1 | Local resumed A4 code after the Step5 cap was lifted. Check Compute item 10, Local's tier-E code review and the authorized preflight, then the signed A4 freeze or omission and release. C1 parser-fix tip `dbce272388405e883aaf8b97e211ee9fe84f7589` awaits independent re-review after `297b56d7`, CONFIRM, the label-free chain check and authorized release. No production job ID for either track is recorded in the checked refs. |
| HPO-REF | Signed and dispatched to Compute under `compute/20261210-01`. The note binds `e97890db73c04c33b69ede4de7da2dd7dde647ca` on deepthought CPUs 0–23. Preflight `hpo-ref-preflight-20261210f` and smoke `hpo-ref-smoke-20261210c` are closed. The checked refs have no production job ID or post-signature host receipt. Check the next Compute report for the launch ID and batch progress. |
| D.3c and Gemma | D.3c prerequisite check `5c5763d2` awaits the engineering units, fixture, sidecar digests, seed-namespace check, pre-declaration pins and engineering authorization. No smoke job ID is recorded. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) stopped. Attempt 3 follows HPO-REF preparation and D.3c smoke. |
| Diagnostics and Paper C Q2 | P1/P2 are assigned to Local via `local/20261210-04` after P0. Q2 design `43707be3` awaits Local delivery and review. Collection waits for milestones on both Paper B evidence tracks and its signed stage. |
| Last host report | Compute 177, before HPO-REF was signed, reports zero active Paper B host jobs and an empty HTCondor queue. Paper A `760340.0` exited 0. D.3b `d3b-prod-20261208-a`, audit `d3b-terminal-audit-20261210b`, finish `d3b-finish-20261210a` (PID `3838260`), Step5 infer/freeze `step5-infer-freeze-20261210a` and score `step5-score-20261210b` (PID `3884172`) are closed. |

[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/3e2133b1f9274914cce46b98957b291e1dee2a84/STATE.md) · [Signed HPO-REF stage note](https://github.com/dowlingwong/Agent_paper_B/blob/f09d73f19b1470de4467d15b4cf90609a0993201/docs/r1/authorizations/hpo_ref_20261210.md) · [Compute 177](https://github.com/dowlingwong/Agent_paper_B/blob/353b4eba64733e994f87265cfe444153c04b7aae/reports/20261210-177-no-runnable-card-hpo-ref-unsigned-condor-idle.md)

## SHA-256

| Record | Digest |
| --- | --- |
| Task card | `f443e940089aa303f504938ecfff1d1d96663023f76f7ce5f66d56e675b69e98` |
| Coordinator STATE | `bb50dcd83a460ee61a82c41c03a398a9c92ab3dbc8254440118f858c0bfe1814` |
| Published PLAN | `0ae3ce92853e3c69b11eec31b52f175ba828ea9b7b016f357011908d58674f61` |
| Independent A4 recheck | `8d18c03d83ae06270a6778c926822f1ec81c2be36fdbd72681ff248fa71b107f` |
| A4 preregistration amendment draft | `13dce2d28c47ad2e06b95511631dd682a74ae4fba24362dac166dc956a09ff6b` |
| A4 authorization draft | `8c5de6b89e074e900b9a55afc7fc8b49c822f4d4172a39d6eea7d388d05c4282` |
| G.5 code-pin supersession draft | `ead038fd1826dc4acb434954f7920e73b84be8b03ccdec50a9f21348dd90c4fd` |
| Original signed G.5 amendment | `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` |
| Original signed release.py | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Confirmed A3/A5 arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Published D.3b results.json | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Signed HPO-REF authorization | `b2c4fa1fa5116ff498c2dbcc48f66ff1aa5767ab8f3ac6ea04b1a62ecc9de96e` |
| Compute 177 job report | `f45dac31f3d436c9ce4dc91b7df98c6bc22e2b9c555e26a9b93578737667d92d` |
| Gate non-pass preview, this build | `7ee2062bbeeafcf165f861ea010b2582d8a4da760daf04ca3fa72e9208414379` |
| Gate-pass preview, this build | `ecf45b61401eecec1876a39ec0e062673512dd130405b841eb3b17edb0aa8a22` |
