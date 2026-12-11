# Writer round close after Compute 212 and D.3c C4 review

for: coordinator

**Task ID** `writer/20261211-round-5f6c8b65`. Research base `1aa8a6a7c05096ba8410159537dc5dfc22b84ace`, coordinator queue `5f6c8b658e155e603bd1654a7ef9204ad0a3eafe`, and report parent `f4b57a106c1fadcf1222bb9234dc8b47e4a0d4de`. Delivery branch `writer-report-20261211-compute-212-c4`. [Queue][queue] · [Previous round][previous]

- **Writer is idle.** The new queue entry prioritizes the Local A4 fix. There is no new Writer card or direct handoff. `writer/20261211-01` remains independently **ACCEPTED** at `729bcc7f7bb554e47deebe997b4c99bd2d443e79` by `review-20261211-diagnostics-result-claude` @ `c9e5d69ab9e1a0aae78402b554da71ac4ff10930`. Keep that branch for integration. The coordinator also owns review or integration of `writer/20261210-03`, delivered at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` in the same manuscript repository. This round is a queue and build report. [Writer card][card] · [Independent review][diagnostics-review] · [Earlier appendix delivery][minors]
- **The accepted appendix checks two assumptions behind the one-step theorem using development data.** At seven nodes, adding executed-result history to the specified ridge forecaster raised held-out prediction error in both sweeps. The equal-node differences were −20.3 [−49.9, −3.8] and −21.2 [−51.0, −1.5], where a negative difference means worse predictions. The review classifies this as an estimation failure of that forecaster and leaves the no-information assumption unresolved. The residual check required both memory modes per node. Zero Sweep 1 nodes and one Sweep 2 node qualified. The sole estimate was −0.34 [−1.01, 0.73], conditional on estimability. The declared multi-node comparison remains unestimable. [Independent review][diagnostics-review]
- **HPO-REF is complete and awaits a manuscript card.** On the same 126 T0 starts and with a 20-run cap, de-duplicated random search and SMAC3 replaced the LLM proposer. Their fresh-audited terminal gains relative to the default loop were −0.209 [−0.656, +0.237] and +0.053 [−0.330, +0.436] in node-noise units, with unadjusted 95% t intervals. These are descriptive reference points. All 252 audits are sealed and the single analysis is complete. Completion job `hpo-completion2-20261211b` (PID `1100625`) is closed. [Released HPO-REF record][hpo] · [Job handoff][previous]
- **A4 remains blocked on Local's split-admissibility fix.** The Sweep 2 receipt uses P3 split v1 and the primary record uses v2. Both versions are admissible and all 144 T0 assignments agree. The two equality checks still block `build-inputs`. The fix needs independent review and publication before Compute starts a fresh Ada attempt. Prior attempts `a4-build-inputs-20261211d` (PID `2714912`) and `a4-build-inputs-20261211e` (PID `2757523`) are closed STOPs. Prediction needs separate authorization. Gate release waits on the signed G.5 code-pin supersession and the A4 supplementary freeze or signed omission. Formal C1 is bound and waits for signed T0 test release. [Local priorities][local-priority] · [Compute round close][compute] · [PLAN §10][plan]
- **D.3c C4 passed independent review after the Compute 212 capture.** Local delivered the online featurizer at `6210b29a261a793b731bc7a079ffd044fedaec33` with verdict **ACCEPTED** at `bb349135fba1ce84caebfc92d97013ad3203e680`. Publication, the smoke fixture, remaining C5–C9 units, sidecar digests, seed-namespace check, pinned declaration and engineering authorization remain pending. No smoke job ID is recorded. Compute 212's 08:15 UTC snapshot found zero active Paper B jobs in the hosts checked and zero project HTCondor jobs. Diagnostics attempt `theory-diagnostics-20261211b` (PID `1213385`) is closed. Writer submitted zero research jobs. [C4 delivery][c4] · [C4 review][c4-review] · [Compute capture][capture]

Gemma attempt 3 stays deferred. The preceding attempt `gemma-context-retry2-20261208c` (PID `2304547`) is closed. Paper C Q2 remains a Local design task. Collection awaits progress on both Paper B evidence tracks and a separately signed stage. [Queue][queue] · [Previous round][previous]

## Verification

Rebuilt both README draft modes from exact commits of [dowlingwong/paper_B_manuscript][manuscript]. All four builds exited zero. Ghostscript confirmed the page counts. There were zero undefined citations or references and three pre-existing overfull boxes (4.76, 3.84 and 16.61 pt). The diagnostics page was rendered and inspected in both modes. `FinalPaper` exited 12 with the expected gate-outcome diagnostic. `git diff --check` passed for the diagnostics delta and this report. Committed file checksums matched the manifests for Compute 212 (2/2), HPO-REF (13/13), and diagnostics (12/12 plus 1/1 for the addendum). Pending manuscript slots include formal C1, the gate and gate-dependent rank agreement, diagnostic checks 1, 2 and 5, additional synthetic controls, D.3c and reference proposers.

| Manuscript branch | Exact commit | Gate non-pass preview | Gate-pass preview |
| --- | --- | ---: | ---: |
| `main`, also the research `papers/manuscript` pin | `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | 47 | 45 |
| `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | 47 | 45 |

| Record | SHA-256 |
| --- | --- |
| PLAN / next-phase runbook | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` / `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Coordinator STATE / Writer card | `e810c9f01ecd05c51a44ac03b35f4370b754b8bb71eaeae5bc4bf266f84a918d` / `937842d660cedd25f14c0de4f1f12c483de2ee20103e3e3fdcadf9927a03c839` |
| Diagnostics manuscript review / C4 review | `8710b2b8c519a9b1eb323bc7010fd5be90190fead2c1d647a6f430aaf2ced793` / `c061afaf4eedfb9951ba02cd46ab127f40ca7e4aa174e74a3fc76c058dc6e30e` |
| Compute 212 / HPO-REF manifests | `3e2f368002a0999300e5ec904c456045a3b96b8dd533e9bbf5c97cb51d3daf44` / `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` |
| Published draft PDFs, non-pass / pass | `b1ff421b8464c649d4291bf30c96e165382fe4137c99786864162439043a0285` / `45e9d9e4bc8eafcfb0dfcc9f02b0a9da7f22f3272144c99e4055599fac2a6690` |
| Accepted diagnostics draft PDFs, non-pass / pass | `99fea9bb8fd68b81b54bd38f644dac3c44ceb005374b3ac0f4b9cee36496f62f` / `6d255c5b91bdc4617f3dc5369f79fca022ed6c12c5b3cfb80249d37658c7be12` |

**Decided alone.** The assigned Git metadata rejected fetch writes. I reused a clean research repository under Writer `.scratch/` and built exact manuscript archives in an isolated scratch directory. The 15 parked research paths were preserved. The next round should check manuscript integration, HPO-REF dispatch, the reviewed A4 fix and publication, and the remaining D.3c smoke prerequisites.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5f6c8b658e155e603bd1654a7ef9204ad0a3eafe/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/f4b57a106c1fadcf1222bb9234dc8b47e4a0d4de/reports/20261211-writer-round-compute-211.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/5f6c8b658e155e603bd1654a7ef9204ad0a3eafe/tasks/writer/20261211-01-diagnostics-wording.md
[diagnostics-review]: https://github.com/dowlingwong/Agent_paper_B/blob/1aa8a6a7c05096ba8410159537dc5dfc22b84ace/docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/2681612cf74e56eca4dea7a0fa98592ae53e6fe1/reports/20261210-03-manuscript-minors-appendix.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/a8371656/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[local-priority]: https://github.com/dowlingwong/Agent_paper_B/blob/5f6c8b658e155e603bd1654a7ef9204ad0a3eafe/tasks/local/00-PRIORITY.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/1aa260bd356051cfd55ccc5b976a432859199c60/reports/20261211-212-round-close.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/1aa260bd356051cfd55ccc5b976a432859199c60/reports/20261211-212-capture.txt
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/1aa8a6a7c05096ba8410159537dc5dfc22b84ace/docs/r1/PLAN.md#10-open-decisions
[c4]: https://github.com/dowlingwong/Agent_paper_B/blob/aa9e5d6b50ec1ea50c374ecbd67cb20bba7c4a87/reports/20261211-d3c-c4-online-features.md
[c4-review]: https://github.com/dowlingwong/Agent_paper_B/blob/bb349135fba1ce84caebfc92d97013ad3203e680/docs/r1/reviews/D3C_C4_ONLINE_FEATURES_INDEPENDENT_REVIEW_20261211.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
