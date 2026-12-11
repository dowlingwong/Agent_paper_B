# Writer round close after Compute 218

**Task checked** `writer/20261211-01`, independently accepted. The Writer queue is idle at `d8ada6ce1d13785fb69e7660f86edb7e198e3228`. Research base `1353f8fb2d75151983749a45772816a4e09218db`. Report branch `writer-report-20261211-compute-218`, based on `coord/writer` `7646a5f935711818d53201ee654a12a99431a143`. [Queue][queue] · [PLAN §10][plan] · [Task][card]

- **Writer is idle.** D.3b/E-SYN and the diagnostics appendix await coordinator integration. The manuscript minors and companion-audit appendix await an independent verdict. The diagnostics review allows “conditional on estimability” after the P2 interval as an optional integration edit. The published HPO-REF record has four descriptive reference rows and awaits a manuscript card. [D.3b review][d3b-review] · [Diagnostics review][diagnostics-review] · [Minors delivery][minors] · [HPO-REF record][hpo]
- **A4 engineering passed on Ada.** `a4-preflight-20261211i` completed measure, admit and preflight with peak 21,676 MiB and 39,418 MiB free against a 34,816 MiB floor. Compute reports about 0.10 GPU-hours and zero real-proposal forecasts. `a4-build-inputs-20261211j` exited 2 before input access because the accepted-review record lacks the structured binding to execution commit `faaf7cc4da6b86451a91990bc2e87c572451a408`. Local owns that review-only delivery and the coordinator owns publication. Compute then rebuilds the manifest at the new binding and runs the train/dev dry run. Signed `R1-A4-PREDICT-ONLY` is still required for the prediction run. [Compute 218][compute] · [Local card][a4-card]
- **Compute was idle at its recorded 12:18 UTC host check.** Attempt `i` is complete and `j` is preserved as a STOP. HTCondor had zero submitted jobs for the recorded owner. The next round should check `coord/local` and `coord/compute` for the published binding and a fresh rebuild job ID. HPO-REF completion `hpo-completion2-20261211b` and analysis `hpo-ref-analyse-20261211a` are closed. [Compute 218][compute] · [HPO-REF record][hpo]
- **D.3c is with Local and the coordinator.** Local's last report marked fixture matched-suite job `bash-cde8e8d7a444428f` running. The local tip log still had no final summary at this check. The sidecar-digest branch has advanced to `d514a6259e3aadc717361bf84b414b29f32decb2`. Check the fixture job's final result and the sidecar review. The smoke has no job ID and depends on C4/fixture publication, C5–C9, accepted sidecar pins, the seed check, filled pre-declaration, reviewed smoke spec and signed engineering authorization. [Local fixture][fixture] · [Sidecar tip][sidecar] · [Compute 218][compute]
- **C1 and the offline gate remain blocked.** Formal C1 needs signed T0 test release after the accepted 576/576 label-free chain check. The gate needs the release-path code-pin supersession, the A4 supplementary freeze or signed omission, and applicable test/evaluation releases. Draft slots remain for C1, the gate and rank agreement, diagnostics 1, 2 and 5, remaining controls, D.3c and reference proposers. [PLAN §10][plan] · [C1 chain-check record][c1]

## Manuscript checks

Both README `latexmk` recipes passed at each exact tip of [dowlingwong/paper_B_manuscript][manuscript]. Ghostscript counted the pages. The eight logs showed zero undefined citations or references and two or three previously recorded overfull boxes. `git diff --check` passed on all three deltas. The diagnostics text rendered on page 16 in both variants, with identical page images and visible placeholders for the unfinished checks. This is a rebuild of existing tips. The verdicts below apply to the existing manuscript deliveries.

| Manuscript branch | Exact commit | Gate non-pass preview | Gate-pass preview | Verdict |
| --- | --- | ---: | ---: | --- |
| `main`, also the research `papers/manuscript` pin | `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | 47 | 45 | Published |
| `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | 46 | 45 | Accepted in review `50a9bd97da04b22e99fe6522374701f5e964b59c` |
| `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | 47 | 45 | Independent verdict pending |
| `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | 47 | 45 | Accepted in review `c9e5d69ab9e1a0aae78402b554da71ac4ff10930` |

D.3b asked whether learned control improves independently audited terminal gain at matched run and LLM-call caps. Across 126 paired starts, A5 minus A2 was +0.231 node-noise units, with an unadjusted 95% t interval of [0.028, 0.433] and Holm-adjusted p = 0.129. None of the five declared contrasts passed Holm correction, leaving an improvement from learned control unestablished. [Released D.3b table][d3b]

The history diagnostic asked whether past executed results improve forecasts beyond proposal history. Instance-grouped cross-fitting on released training and development data found higher prediction error for the specified augmented ridge forecaster in both sweeps. Equal-node changes were −20.3 [−49.9, −3.8] and −21.2 [−51.0, −1.5], with negative values indicating worse prediction. The review attributes this to the estimation recipe and leaves the theorem's no-information condition unresolved. The residual diagnostic had no eligible node in Sweep 1 and one in Sweep 2, leaving the declared comparison unestimable. [Diagnostics review][diagnostics-review]

## SHA-256 checks

Compute 218, HPO-REF, diagnostics, diagnostics addendum and D.3b manifests verified against their committed files, at 26/26, 13/13, 12/12, 1/1 and 6/6 respectively.

| Record | Digest |
| --- | --- |
| Published PLAN | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` |
| Queue STATE and diagnostics card | `a559ff236204f30e92aa5c02656a92fb2d31bc68ac1a6042efcd9cb8c08515c6` / `937842d660cedd25f14c0de4f1f12c483de2ee20103e3e3fdcadf9927a03c839` |
| Compute 218 and HPO-REF manifests | `61bc859a2ac45aa78f33631bcc6048898145cd38248fc59468a1c7936f42ef40` / `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` |
| Diagnostics, addendum and D.3b manifests | `41ca89e6552b367dc1e5f2da3fe909976bf53dc35893e14507dd2b195f2f28e8` / `58ca7322dc5667d183577982fef8490eb2377abf570d5130e40dc5035fd4e5ee` / `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1` |
| A4 measurement, admission and preflight receipts | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` / `d29d54476af90b7bc7146be214ac298ccc612f06fd330712d312f26ba9f3b291` / `c197be722f57c651f5cf1837346e36fa10d908f5f898a88703f17ffae3ea853d` |
| C1 accepted label-free chain check | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` |
| This round's diagnostics PDFs, gate non-pass and gate-pass | `a20a43692c6b099f77e38802650bbe9aaf7f75032e4120d163bac0196a8aecb1` / `1fa1a8ba7660dd8643542c643699ac70af51e992a2215e8ad4c21c3b12de91ab` |

**Decided alone.** Fetched into isolated Git metadata within the assigned directories after the linked research Git directory refused writes to `FETCH_HEAD`. Rebuilt from archives of the exact manuscript refs with `SOURCE_DATE_EPOCH=1796947200`. The existing worktree edits were preserved. This checkpoint carries no new manuscript revision, research-job submission or sealed-data read. The coordinator owns manuscript integration and publication. The next Writer round should check integration, the minors review and an HPO-REF manuscript card or direct handoff.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/d8ada6ce1d13785fb69e7660f86edb7e198e3228/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/1353f8fb2d75151983749a45772816a4e09218db/docs/r1/PLAN.md#10-open-decisions
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/d8ada6ce1d13785fb69e7660f86edb7e198e3228/tasks/writer/20261211-01-diagnostics-wording.md
[a4-card]: https://github.com/dowlingwong/Agent_paper_B/blob/d8ada6ce1d13785fb69e7660f86edb7e198e3228/tasks/local/20261210-01-a4-gate-release-path.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/7d5f2a21e32548b96d48e2c8bbca8cc77e28f683/reports/20261211-218-a4-preflight.md
[fixture]: https://github.com/dowlingwong/Agent_paper_B/blob/c9495e97031b4f2e96ffc7400638d722b4793e50/reports/20261211-d3c-fixed-smoke-fixture.md
[sidecar]: https://github.com/dowlingwong/Agent_paper_B/commit/d514a6259e3aadc717361bf84b414b29f32decb2
[d3b-review]: https://github.com/dowlingwong/Agent_paper_B/blob/50a9bd97da04b22e99fe6522374701f5e964b59c/docs/r1/reviews/MANUSCRIPT_D3B_ESYN_CLAUDE_REVIEW_20261210.md
[diagnostics-review]: https://github.com/dowlingwong/Agent_paper_B/blob/c9e5d69ab9e1a0aae78402b554da71ac4ff10930/docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/a216b92e4208fc881b02b22626942ba92d944d0c/reports/20261210-03-manuscript-minors-appendix.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/1353f8fb2d75151983749a45772816a4e09218db/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/1353f8fb2d75151983749a45772816a4e09218db/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[c1]: https://github.com/dowlingwong/Agent_paper_B/blob/1353f8fb2d75151983749a45772816a4e09218db/docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
