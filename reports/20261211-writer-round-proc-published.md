# Writer round close after the A4 /proc fix publication

**Task checked:** `writer/20261211-01`, independently accepted. No Writer card is runnable at queue tip `86f3da2f250f0ffc949d8717599cb617ce12c54c`. The research base is `1353f8fb2d75151983749a45772816a4e09218db`. This checkpoint is on `writer-report-20261211-proc-published`, based on `coord/writer` `ea06ed9cc2ff647add0e94b22a61dc02b7536baa`. [Queue][queue] · [PLAN §10][plan] · [Writer card][card]

- **Writer idle.** D.3b/E-SYN and the diagnostics appendix await coordinator integration. The minors and companion-audit appendix await independent review. The diagnostics review allows the coordinator to add “conditional on estimability” to the P2 interval during integration. HPO-REF is released and awaits a manuscript card. [D.3b review][d3b-review] · [Diagnostics review][diagnostics-review] · [Minors delivery][minors] · [HPO-REF record][hpo]
- **A4 engineering cleared for Compute.** The coordinator published candidate `faaf7cc4da6b86451a91990bc2e87c572451a408` and review-only `ecf829ccf` in `1353f8fb2`. The independent recheck accepted with minors after two Linux focused runs passed 94/94 and the coordinator dispositioned the single extra full-suite failure ID as an existing flaky assertion reproduced on base and tip. Local's valid matched tip job `bash-579dc6c0bef84315` and base rerun `bash-6b438c41eb7d4379` are complete. [Published merge][publication] · [Coordinator recheck][a4-review] · [Local report][local-a4]
- **Compute idle at the recorded checks.** Compute 217 found no live Paper B host job at 11:19–11:27 UTC. `a4-build-inputs-20261211f` completed with 6,658 IDs. `a4-preflight-20261211h` stopped before a model call. Local's newer handoff says attempt `i` had yet to be created. Check `coord/compute` for its ID and receipts. Compute owns measure, admit, preflight and the train/dev dry run. The prediction run requires its own signed authorization. HPO-REF completion `hpo-completion2-20261211b` and the single analysis `hpo-ref-analyse-20261211a` are closed. [Compute 217][compute] · [Compute card][compute-card] · [Local handoff][local-a4]
- **D.3c work elsewhere.** The latest fixture report records independently accepted fixture and C4 units and Local matched-suite job `bash-cde8e8d7a444428f` running at that checkpoint. Check its result and the Local sidecar-digest unit next. The smoke still depends on integration, the remaining code and sidecar pins, seed check, reviewed smoke spec, filled pre-declaration and signed engineering authorization. There is no smoke job ID. [Local fixture][fixture]
- **Evidence gates.** Formal C1 needs signed T0 test release after the accepted 576/576 label-free chain check. The offline gate needs the release-path code-pin supersession, the supplementary A4 freeze or signed omission, and applicable test/evaluation releases. The manuscript retains slots for C1, the gate and rank agreement, diagnostics 1, 2 and 5, remaining controls, D.3c and reference proposers. [PLAN §10][plan] · [Prior checkpoint][prior]

## Draft builds and review verdicts

Both README `latexmk` recipes passed at all four exact tips of [dowlingwong/paper_B_manuscript][manuscript]. Ghostscript counted the pages. All eight logs had zero undefined citations or references and two or three previously recorded overfull boxes. `git diff --check` passed on all three manuscript deltas. The published HPO-REF, Compute 217 and Local A4 manifests verified against their committed files, at 13/13, 4/4 and 9/9 respectively.

| Manuscript branch | Exact commit | Gate non-pass preview | Gate-pass preview | Verdict |
| --- | --- | ---: | ---: | --- |
| `main` and research `papers/manuscript` pin | `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | 47 | 45 | Published |
| `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | 46 | 45 | Accepted in review `50a9bd97da04b22e99fe6522374701f5e964b59c` |
| `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | 47 | 45 | Independent verdict pending |
| `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | 47 | 45 | Accepted in review `c9e5d69ab9e1a0aae78402b554da71ac4ff10930` |

D.3b asks whether learned control improves independently audited terminal gain at matched run and LLM-call caps. Across 126 paired starts, A5 minus A2 was +0.231 node-noise units (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, leaving an improvement from learned control unestablished. [Released D.3b table][d3b]

The history diagnostic asks whether past executed results improve forecasts beyond proposal history. Instance-grouped cross-fitting found higher prediction error for the specified augmented ridge forecaster in both development sweeps. The review attributes this to the estimation recipe and leaves the theorem's no-information condition unresolved. The residual check had zero eligible nodes in Sweep 1 and one in Sweep 2, leaving the declared multi-node comparison unestimable. [Diagnostics review][diagnostics-review]

## SHA-256 checks

| Record | Digest |
| --- | --- |
| Published PLAN | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` |
| Queue STATE and diagnostics card | `d6578b72683948c5eb89a0407ed3454e9c547e6cfa770c5bb1f9b44451206db2` / `937842d660cedd25f14c0de4f1f12c483de2ee20103e3e3fdcadf9927a03c839` |
| HPO-REF and Local A4 manifests | `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` / `abda457bb59dc1fc029a0336fbcaaa00514d85a4ec4868da590271352a599eae` |
| Accepted A4 input manifest, as published in the Local and Compute records | `ab6d82394bdc02da2dd0ed9651b82553fdc052fc19ae46cf859fc5a509583b23` |
| Accepted diagnostics rebuild PDFs, gate non-pass and gate-pass | `b7e90b421204a99ffcbb652fd613faf987ae5a17606010d3b677168a8ac379a5` / `a9158c42ece351ebc30be4206818b8bdee1088e6b3df21235765687130a68e5b` |

**Decided alone.** Used isolated Git metadata within the two assigned directories because the linked research Git directory refused the fetch write. Rebuilt from exact remote commits using archived source trees and `SOURCE_DATE_EPOCH=1796947200`. Preserved the 15 tracked research edits and created zero registered worktrees. This checkpoint carries no manuscript edits, research-job submissions or sealed-data reads. The next Writer round should check for coordinator integration, the minors review and a reference-table card or an authorized results handoff. The coordinator owns publication to `main`.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/86f3da2f250f0ffc949d8717599cb617ce12c54c/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/1353f8fb2d75151983749a45772816a4e09218db/docs/r1/PLAN.md#10-open-decisions
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/86f3da2f250f0ffc949d8717599cb617ce12c54c/tasks/writer/20261211-01-diagnostics-wording.md
[publication]: https://github.com/dowlingwong/Agent_paper_B/commit/1353f8fb2d75151983749a45772816a4e09218db
[a4-review]: https://github.com/dowlingwong/Agent_paper_B/blob/1353f8fb2d75151983749a45772816a4e09218db/docs/r1/reviews/A4_CODE_CLAUDE_RECHECK_20261210.md
[local-a4]: https://github.com/dowlingwong/Agent_paper_B/blob/d80b671f59cfe370bdcf940215e6a8fd4ed62564/reports/20261211-a4-proc-read-fix.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/48e3130aeb18b6758ff486cf0d01b684014b6849/reports/20261211-217-a4-proc-fix-linux-check-pool.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/86f3da2f250f0ffc949d8717599cb617ce12c54c/tasks/compute/20261210-01-hpo-ref-prep.md
[fixture]: https://github.com/dowlingwong/Agent_paper_B/blob/c9495e97031b4f2e96ffc7400638d722b4793e50/reports/20261211-d3c-fixed-smoke-fixture.md
[d3b-review]: https://github.com/dowlingwong/Agent_paper_B/blob/50a9bd97da04b22e99fe6522374701f5e964b59c/docs/r1/reviews/MANUSCRIPT_D3B_ESYN_CLAUDE_REVIEW_20261210.md
[diagnostics-review]: https://github.com/dowlingwong/Agent_paper_B/blob/c9e5d69ab9e1a0aae78402b554da71ac4ff10930/docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/a216b92e4208fc881b02b22626942ba92d944d0c/reports/20261210-03-manuscript-minors-appendix.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/1353f8fb2d75151983749a45772816a4e09218db/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/1353f8fb2d75151983749a45772816a4e09218db/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/ea06ed9cc2ff647add0e94b22a61dc02b7536baa/reports/20261211-writer-round-compute-217.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
