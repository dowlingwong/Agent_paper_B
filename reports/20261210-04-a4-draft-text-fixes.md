# Writer delivery for the A4 staged-freeze drafts

for: coordinator

- **Task and base.** `writer/20261210-04` used the assigned draft base `3d5822c66a83a353b69fe7df4066f78af74cc386`, research main `346562a0ab2d632ec1134f906b848732b2ada9e6`, and coordinator queue `db36cd57afee09872011af272e482a0fc739cce0`. The report branch `writer-report-20261210-04-a4-draft-text-fixes` starts at `coord/writer` `aace68d62ebff39c531784691b751e9ea8bdf398`. [Task card](https://github.com/dowlingwong/Agent_paper_B/blob/db36cd57afee09872011af272e482a0fc739cce0/tasks/writer/20261210-04-a4-draft-text-fixes.md)
- **Delivered.** Research branch `writer-20261210-04-a4-draft-text-fixes` is on origin at `681783256083360f1bc29710bbb4affb41becd9a`. The 10 December drafts cover T1–T8 and item 7. The conditional isotonic target, reporting threshold, fallback/retry rule, card policy and first-release definition are marked for author decision with the review's recommendations. [Authorization draft](https://github.com/dowlingwong/Agent_paper_B/blob/681783256083360f1bc29710bbb4affb41becd9a/docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md) · [Preregistration amendment draft](https://github.com/dowlingwong/Agent_paper_B/blob/681783256083360f1bc29710bbb4affb41becd9a/docs/r1/proposals/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261210.md) · [G.5 pin supersession draft](https://github.com/dowlingwong/Agent_paper_B/blob/681783256083360f1bc29710bbb4affb41becd9a/docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md)
- **Question, method, result and claim.** The proposed A4 secondary read asks how zero-shot self-assessment performs in the preregistered per-node comparison. The draft specifies one full-roster forecast from the Track X pick, PRE-SELECT on uncalibrated vectors, and isotonic calibration on authorized development labels. A4 forecasts and outcomes remain pending. The separate D.3b experiment asked whether learned forecasts improve the final incumbent. Across 126 paired starts under caps of 20 worker runs and 80 manager calls, a ten-seed audit estimated A5 minus A2 at +0.231 node-noise units (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). None of the five declared D.3b contrasts passed Holm correction, so the campaign evidence did not establish a gain from learned control. [Released D.3b table](https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md)
- **Tests and review.** `git diff --check` passed. Checked T1–T8 and all five decision slots, draft links, six feature/receipt/partition digests against the frozen metadata, and the 6,658-row A5 roster source. Verified the eight original G.5 code pins against the signed implementation and the seven carried-forward pins against research main. The replacement `release.py` digest needs Local's reviewed code. No `r1/tests` run for this text-only delivery. Verdict at the draft base was **NOT ACCEPTED** (review `883aebbd06abe358b837942f51e7667c94c12d7d`). **Independent tier-E re-review is pending at `68178325`.** [Base review](https://github.com/dowlingwong/Agent_paper_B/blob/883aebbd06abe358b837942f51e7667c94c12d7d/docs/r1/reviews/A4_STAGED_DRAFTS_CLAUDE_REVIEW_20261210.md)
- **Next.** Coordinator routes the three drafts for independent review and presents the five decisions to the author. Local owns the runner, PRE-SELECT/calibration/receipt, new supplementary checker, release and pin resolver, and full base-to-tip test comparison. Compute owns the metadata-only host hash check now and the scoped preflight after the runner is ready. Both release routes depend on the accepted code and its signed pin supersession. The author separately signs the applicable amendment, authorization and release. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/db36cd57afee09872011af272e482a0fc739cce0/STATE.md) · [Pending author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/db36cd57afee09872011af272e482a0fc739cce0/AUTHOR.md)

**Decided alone.** The T8 text distinguishes the prior A4 design from the calibration target awaiting author approval and the cap awaiting preflight. The A5 input manifest pins the source tables and row count, so the authorization leaves the exact ID-set digest to the host-verified manifest. The G.5 draft proposes a separate execution-pin binding while keeping the original scientific amendment digest common to train/dev and test receipts. Both assigned checkouts had read-only Git metadata. Isolated checkouts kept the original branches and parked files intact. Writer used released evidence and committed metadata, with zero experiment submissions.

## Manuscript checkpoint

[dowlingwong/paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript), branch `writer-20261210-03-manuscript-minors-appendix`, exact tip `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`. Independent review `50a9bd97da04b22e99fe6522374701f5e964b59c` **ACCEPTED** predecessor `1beeae65d2970de3fa32d5b11189715847bbc916`. Review of the follow-up tip is pending. Manuscript main and the research pin both point to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The A4 card changed only research drafts.

Both README `latexmk` builds at `1adf1b30` passed. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the pass preview. Inspected contact sheets for both and focused renders of pages 4, 6, 7, 20 and 21. Both final logs have two known overfull boxes and zero undefined references, undefined citations or LaTeX/package warnings. `FinalPaper` exited 12 with the expected unset gate-outcome diagnostic. All six entries in the published D.3b seal verified. Pending manuscript slots include the gate and gate-dependent rank agreement, C1, planned diagnostics, D.3c and reference-proposer results. [Manuscript tip](https://github.com/dowlingwong/paper_B_manuscript/tree/1adf1b30203a5a66d562ae7d3fc650adb4776f8e) · [Prior delivery](20261210-03-manuscript-minors-appendix.md)

## Queue and jobs for the next round

| Lane | State and next dependency |
| --- | --- |
| Writer | This card and the three earlier 10 December Writer cards have delivery reports. Idle until review follow-up, released evidence or a new ready card. Coordinator owns publication of reviewed manuscript text and the research pin. |
| A4/gate and C1 | A4 text is delivered. Check re-review, five author decisions, Compute item 10 and Local's code. Local hit the 170 CNY Step5 cap. Check author routing or the next 00:01 CET reset. C1 parser-fix tip `dbce2723` awaits re-review after `297b56d7`, then CONFIRM, the label-free chain check and authorized release. A4 has no production job ID. |
| Diagnostics and Paper C Q2 | The inventory `09634f73` had conditional acceptance `62740942`. Local owns P1/P2 via `local/20261210-04` after P0. Q2 design `43707be3` awaits Local's report and review. Collection waits for both Paper B evidence-track milestones and a signed stage. |
| HPO-REF | Prep merged at `346562a0`. Preflight `hpo-ref-preflight-20261210f` and smoke `hpo-ref-smoke-20261210c` are closed. Production needs the author signature, publication and launch card, and launcher pin check. No production job ID exists. |
| D.3c and Gemma | D.3c check `5c5763d2` remains blocked on the code-diff units, fixture, sidecar digests, seed namespace, pre-declaration pins and engineering authorization. No smoke job ID exists. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) is stopped and attempt 3 follows HPO-REF preparation and D.3c smoke. |
| Latest recorded jobs elsewhere | Compute 177 found no active Paper B host job, no HTCondor entries, and zero startable pool GPUs. Paper A HTCondor `760340.0` completed at 08:00:56 UTC with exit 0. D.3b production `d3b-prod-20261208-a`, audit `d3b-terminal-audit-20261210b` and finish `d3b-finish-20261210a` (PID `3838260`) are closed. Step5 infer/freeze `step5-infer-freeze-20261210a` and score `step5-score-20261210b` (PID `3884172`) are closed. Check the next Compute report for the A4 item 10 receipt or a new job ID. |

[Compute 177 job report](https://github.com/dowlingwong/Agent_paper_B/blob/353b4eba64733e994f87265cfe444153c04b7aae/reports/20261210-177-no-runnable-card-hpo-ref-unsigned-condor-idle.md)

## SHA-256

| Record | Digest |
| --- | --- |
| Task card | `a34397c7bff4cb03fd19705882d18113d0d5668be7f2a733c23c2126ba98279b` |
| Coordinator STATE | `63b66e4323e57a720a55bf3bb825b94866fa4cc248c170a8e1172b27ac7dda93` |
| Original A4 review | `2fd7e2bf6a5b1d58f41312115b150f99ceb6dc03e0b2b3803a293f9c55d8786c` |
| Revised A4 authorization draft | `8e14402fdb2c69432a402ee97e071c9c525086ac151b4a10486c536612a902e7` |
| Revised A4 preregistration amendment draft | `7ac0384b00e61ae607c078ae383e5256b2abb3269f1e1eebbe1931fceeb90fd6` |
| New G.5 code-pin supersession draft | `9a2e9da979b55fb4f99f63fe27d12faacfac718cf8fd09be875dbc153fabc043` |
| Original signed G.5 tail-law amendment | `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` |
| Confirmed A3/A5 arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| A5 roster source manifest | `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| Published PLAN | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` |
| Published runbook | `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Published D.3b FINAL_OUT seal | `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1` |
| Published D.3b results.json | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Compute 177 report | `f45dac31f3d436c9ce4dc91b7df98c6bc22e2b9c555e26a9b93578737667d92d` |
| Gate non-pass preview, this build | `7ebc5960d350238b8b1668a2ef828322bcde8d97f41d287529f5e7547f095eef` |
| Gate-pass preview, this build | `395cccc9330da0e31ce3bd70f9e31b0210690d393ae51f7bd4e6acaf78f7b727` |
