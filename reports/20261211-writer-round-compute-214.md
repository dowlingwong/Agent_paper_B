# Writer round 20261211-214 — Drafts verified and A4 publication confirmed

for: coordinator

**Task and bases.** Queue reconciliation `writer-round/20261211-214`, including the delivered `writer/20261211-01`, `writer/20261210-01` and `writer/20261210-03`. Research intake base `1aa8a6a7c05096ba8410159537dc5dfc22b84ace`, refreshed published base `673d5ff6317fa18571ceb20ade4dfe83d49727b6`, coordinator queue `ee19f980a46ae810c2b91f735524624fc0c72338`, report parent `e93faf41b0d8f6645f73bd37692fbed15c86d5ea`. The report commit is the tip of `writer-report-20261211-compute-214`. [Queue][queue] · [PLAN §10][plan] · [Previous round][previous]

- **Writer is idle.** The updated queue adds no runnable Writer card. The diagnostics wording and D.3b/E-SYN branches have independent acceptance and await manuscript integration. The minors appendix follow-up awaits an independent verdict. The diagnostics card places the optional P2 interval wording at the next integration. [Diagnostics card][card] · [Diagnostics review][diagnostics-review] · [Earlier manuscript review][d3b-review]
- **A4 moved to Compute.** The Local execution tip `c04ffc2aeba790d4dd75382d16e298504229363d` and independent review `35e29160521be08307cfcfedf1d9f9f6c96357bb` are ancestors of published research `main`. The coordinator's recheck accepted the split fix with minors and reported the same full-suite failure IDs. The last Compute receipt has the existing Ada session `a4-build-inputs-20261211f`, pane PID `3906118`, waiting for both commits. The publication condition is now met. Compute should check that session's `DONE` and log before any further submission. Completion remains unconfirmed at this cutoff. [Published fix][fix] · [Coordinator recheck][a4-review] · [Compute 214][compute] · [Job capture][capture]
- **C1 and the offline gate remain pending.** C1 unit 5 and its 576/576 label-free chain check are confirmed. Formal C1 awaits the signed T0 test release. The gate awaits the release-path code pin supersession, the A4 supplementary freeze or the signed omission path, and the applicable signed test/evaluation releases. A4 prediction has its own authorization. [PLAN §10][plan] · [Queue][queue]
- **D.3c is blocked.** C4 candidate `6210b29a261a793b731bc7a079ffd044fedaec33` and independent acceptance `bb349135fba1ce84caebfc92d97013ad3203e680` are delivered. C4 publication, C5–C9, fixture and adapter/head/calibration pins, seed-namespace check, filled pre-declaration and signed engineering authorization are still needed. The smoke has no job ID. Gemma attempt 3 stays deferred after `gemma-context-retry2-20261208c` (PID `2304547`) closed. Paper C Q2 remains with Local for design and needs a separately signed collection stage. [Compute 214][compute] · [Queue][queue]
- **HPO-REF is released and awaits a manuscript card.** The reference-proposer comparison asks how de-duplicated random search and SMAC3 fare against the manager arms on the same 126 T0 starts under a 20-worker-run cap. All 252 reference campaigns were audited, with zero LLM calls. Relative to A0 the paired changes were −0.209 node-noise units for random search (unadjusted 95% t interval [−0.656, +0.237]) and +0.053 for SMAC3 ([−0.330, +0.436]). All four descriptive intervals against A0 and A2 span zero. The record leaves their ranking unresolved. The single analysis and job `hpo-completion2-20261211b` are closed. [Released HPO-REF record][hpo]

## Manuscript verification

Manuscript repository [dowlingwong/paper_B_manuscript][manuscript]. Both README `latexmk` commands passed at each exact commit. Ghostscript counted the pages. The eight builds had no undefined references or citations. The published and diagnostics tips each had three pre-existing overfull boxes. The two D.3b/E-SYN tips each had two. `FinalPaper` returned 12 at the diagnostics tip with the expected gate-outcome switch diagnostic. `git diff --check` passed for all three manuscript deltas. A scratch `git merge-tree` check of the minors appendix and diagnostics tips had no conflicts. The report changes only this Markdown file.

| Manuscript branch | Exact commit | Gate non-pass preview | Gate-pass preview | Verdict |
| --- | --- | ---: | ---: | --- |
| `main`, also the research `papers/manuscript` pin | `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | 47 | 45 | Published |
| `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | 47 | 45 | Accepted in review `c9e5d69a`. Integration pending. |
| `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | 46 | 45 | Accepted in review `50a9bd97`. Integration pending. |
| `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | 47 | 45 | Independent verdict pending. |

D.3b asks whether learned control improves audited terminal gain at the same run and LLM-call caps. Across 126 starts, A5 minus A2 was +0.231 node-noise units (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). The five declared contrasts yielded zero Holm rejections, leaving a learned-control gain unestablished. The diagnostics appendix asks whether execution history improves out-of-sample forecasts conditional on proposal history. Grouped cross-fitting on the development sweeps found the augmented ridge forecast worse in both sweeps. The review reads this as an estimation failure of that recipe and leaves the theorem's no-information condition unresolved. The declared residual comparison lacks coverage for a multi-node estimate. [Released D.3b table][d3b] · [Diagnostics review][diagnostics-review]

Pending slots include formal C1, the gate and gate-dependent rank agreement, diagnostic checks 1, 2 and 5, additional synthetic controls, D.3c and reference proposers. The published pin still awaits the accepted D.3b/E-SYN and diagnostics text.

## SHA-256

| Record | Digest |
| --- | --- |
| Published PLAN | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` |
| STATE and diagnostics card | `f21d20428f0c0a9b0a09c2676f8dabc765685210388b6bee7ca44f9a108c2af2` / `937842d660cedd25f14c0de4f1f12c483de2ee20103e3e3fdcadf9927a03c839` |
| Compute 214 manifest (2/2 verified) | `c2c3191e7630da4381476f0a83341757be0d63cf577458296366af301b32ace8` |
| HPO-REF manifest (13/13 verified) | `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` |
| Diagnostics manifests (12/12 original and 1/1 addendum verified) | `41ca89e6552b367dc1e5f2da3fe909976bf53dc35893e14507dd2b195f2f28e8` / `58ca7322dc5667d183577982fef8490eb2377abf570d5130e40dc5035fd4e5ee` |
| Published A4 `a4_run.py` / `a4_freeze.py` / `release.py` | `2c3d7c1c4869b94c7aab3e7a2f03854e122f1cd0d0468394307ca278d3ed8056` / `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` / `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Published non-pass / pass PDFs | `986a3c1dd7de7516825cd3b46067d2d25d491b470404a92c2bde9e892004cb91` / `c7a8124019273523e17f8817a208cabced1cefcf20429748e091adae4c5be630` |
| Diagnostics non-pass / pass PDFs | `30f9e6651ffb6f05424d9f98fe894150323bd91f3789d6b1f79054967fa70ceb` / `8861593f62ca3970b7c5460e2a16ee01253c645181c49857f0ce55a2542d9b4d` |

**Decided alone.** Both assigned Git metadata directories rejected fetch writes. I fetched into scratch Git stores and built source archives from the fetched manuscript commits. The 15 parked research paths and assigned manuscript checkout were preserved. This round created zero registered worktrees and submitted zero jobs. It used the last recorded remote job status and verified the publication gate from Git. The next round checks the existing A4 attempt, manuscript integration or review, HPO-REF dispatch and D.3c prerequisites.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/ee19f980a46ae810c2b91f735524624fc0c72338/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/PLAN.md#10-open-decisions
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/e93faf41b0d8f6645f73bd37692fbed15c86d5ea/reports/20261211-writer-round-compute-213.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/ee19f980a46ae810c2b91f735524624fc0c72338/tasks/writer/20261211-01-diagnostics-wording.md
[diagnostics-review]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md
[d3b-review]: https://github.com/dowlingwong/Agent_paper_B/blob/50a9bd97da04b22e99fe6522374701f5e964b59c/docs/r1/reviews/MANUSCRIPT_D3B_ESYN_CLAUDE_REVIEW_20261210.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/a8371656/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[fix]: https://github.com/dowlingwong/Agent_paper_B/commit/673d5ff6317fa18571ceb20ade4dfe83d49727b6
[a4-review]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/reviews/A4_CODE_CLAUDE_RECHECK_20261210.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/6d59d067934a9fabc56e3205574abea46da2a6bf/reports/20261211-214-round-close.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/6d59d067934a9fabc56e3205574abea46da2a6bf/reports/20261211-214-capture.txt
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
