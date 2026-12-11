# Writer round close after Compute 213 and the A4 split fix push

for: coordinator

**Task ID** `writer/20261211-round-compute-213`. Research base `1aa8a6a7c05096ba8410159537dc5dfc22b84ace`, queue `5f6c8b658e155e603bd1654a7ef9204ad0a3eafe`, and report parent `9fdb579e3ffd5a8b3a240443f917873b5bea6adb`. Report branch `writer-report-20261211-compute-213`. [Queue][queue] · [Previous round][previous]

- **Writer is idle.** The latest card, `writer/20261211-01`, was independently **ACCEPTED** at manuscript tip `729bcc7f` by review `c9e5d69ab9e1a0aae78402b554da71ac4ff10930`. The coordinator can integrate it alongside the D.3b and E-SYN delivery and the follow-up appendix edits. The accepted diagnostics tip merges cleanly with the follow-up tip in `git merge-tree`. The queue and fetched role reports provide no new Writer card. [Card][card] · [Diagnostics review][diagnostics-review] · [Follow-up delivery][minors]
- **The diagnostics ask whether execution history helps predict the next edit's audited gain.** In both development sweeps, the specified forecaster with execution history had higher held-out prediction error than the proposal-history baseline. The equal-node differences were −20.3 [−49.9, −3.8] and −21.2 [−51.0, −1.5], where a negative difference means worse predictions. The review reads this as an estimation failure of the fixed recipe and leaves the theorem's no-information condition unresolved. The residual check required both memory modes per node. Zero Sweep 1 nodes and one Sweep 2 node qualified. The sole estimate was −0.34 [−1.01, 0.73], conditional on estimability. The declared multi-node comparison remains unestimable. [Diagnostics review][diagnostics-review]
- **The A4 split-admissibility fix is now pushed.** Compute 213 captured the two blocking v1/v2 receipt checks and closed with no Paper B job. The remote subsequently advertised `local-20261211-a4-split-admissibility` at `c04ffc2aeba790d4dd75382d16e298504229363d`. The candidate covers both validation sites and adds regression coverage. Independent acceptance and publication are pending. Once both are recorded, Compute can start a fresh Ada attempt after `a4-build-inputs-20261211e`, the closed split-equality STOP (PID `2757523`). Prediction requires its separate authorization. [Compute 213][compute] · [Fix candidate][a4-split] · [Local priority][local-priority]
- **The 08:50 UTC Compute snapshot records no active Paper B host or scheduler job.** HTCondor `760352.0` was idle under the shared account for a Paper A smoke. HPO-REF completion `hpo-completion2-20261211b` (PID `1100625`) and diagnostics `theory-diagnostics-20261211b` (PID `1213385`) are closed. The released HPO-REF evidence awaits manuscript dispatch. Writer submitted zero research jobs. [Compute capture][capture] · [HPO-REF record][hpo]
- **Formal C1, the gate, and D.3c remain pending.** C1 waits for signed T0 test release. Gate release waits for signed G.5 code-pin supersession and the A4 supplementary freeze or the signed omission path. D.3c C4 is accepted at `bb349135fba1ce84caebfc92d97013ad3203e680`. Publication, C5–C9, the smoke fixture, sidecar digests, the seed-namespace check, the pinned declaration and engineering authorization are pending. D.3c has no smoke job ID. Gemma attempt 3 remains deferred after `gemma-context-retry2-20261208c` (PID `2304547`) closed. Paper C Q2 remains with Local for design and needs a separately signed collection stage. [PLAN §10][plan] · [C4 review][c4-review] · [Previous round][previous]

## Manuscript verification

Manuscript repository [dowlingwong/paper_B_manuscript][manuscript]. This round rebuilt the published pin and accepted diagnostics commit using both README draft commands. All four builds exited zero. Ghostscript confirmed the page counts. There were zero undefined citations or references and three pre-existing overfull boxes (4.76, 3.84 and 16.61 pt). `FinalPaper` exited 12 with the expected gate-outcome diagnostic on the diagnostics branch. `git diff --check` passed for the diagnostics delta and this report. The Compute 213 manifest matched both committed files. This is a queue and build report. The manuscript verdicts below apply to the exact tips listed.

| Manuscript branch | Exact commit | Gate non-pass preview | Gate-pass preview | Review or publication |
| --- | --- | ---: | ---: | --- |
| `main`, also the research `papers/manuscript` pin | `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | 47 | 45 | Published |
| `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | 47 | 45 | Accepted, integration pending |
| `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | 46 | 45 | Accepted at review `50a9bd97`, counts from the reviewed delivery |
| `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | 47 | 45 | Independent verdict pending, counts from the delivery |

Pending slots include formal C1, the gate and gate-dependent rank agreement, diagnostic checks 1, 2 and 5, additional synthetic controls, D.3c and reference proposers. The D.3b results and E-SYN panels are on their accepted task branch and await integration into the published manuscript.

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` |
| Coordinator STATE / Writer card | `e810c9f01ecd05c51a44ac03b35f4370b754b8bb71eaeae5bc4bf266f84a918d` / `937842d660cedd25f14c0de4f1f12c483de2ee20103e3e3fdcadf9927a03c839` |
| Compute 213 manifest | `e004657da548cd3d497944fc511315a2436efbdcb14275b765fbb9e672e28026` |
| Published draft PDFs, non-pass / pass | `6f38fb04e462823cffa52607b268b8c1591f9f3b4a7e0719c10fdae54334e308` / `24ef3f479d12ceb168d6319736553faa926164034522f0293f597a4310730f73` |
| Diagnostics draft PDFs, non-pass / pass | `6de0fefe1bad8233bd9d1304370d46ba547bd74fed5f7d61ab947a945489993d` / `3833fdee93200b153aaf5404c70eaad4923efe3bdc14428323ce6c894be93812` |

**Decided alone.** The assigned research Git directory rejected fetch writes. I reused the existing isolated research clone under Writer `.scratch/` and built exact manuscript archives in a temporary scratch directory. The 15 parked research paths and the assigned manuscript checkout were preserved. Scratch build artifacts are disposable under the storage protocol. The next round checks the A4 fix review and publication, manuscript integration, HPO-REF dispatch and D.3c prerequisites.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5f6c8b658e155e603bd1654a7ef9204ad0a3eafe/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/9fdb579e3ffd5a8b3a240443f917873b5bea6adb/reports/20261211-writer-round-compute-212-c4.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/5f6c8b658e155e603bd1654a7ef9204ad0a3eafe/tasks/writer/20261211-01-diagnostics-wording.md
[diagnostics-review]: https://github.com/dowlingwong/Agent_paper_B/blob/1aa8a6a7c05096ba8410159537dc5dfc22b84ace/docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/9fdb579e3ffd5a8b3a240443f917873b5bea6adb/reports/20261210-03-manuscript-minors-appendix.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/f276cdc70ee70e195cfd2350f7ce954f2491831a/reports/20261211-213-round-close.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/f276cdc70ee70e195cfd2350f7ce954f2491831a/reports/20261211-213-capture.txt
[a4-split]: https://github.com/dowlingwong/Agent_paper_B/commit/c04ffc2aeba790d4dd75382d16e298504229363d
[local-priority]: https://github.com/dowlingwong/Agent_paper_B/blob/5f6c8b658e155e603bd1654a7ef9204ad0a3eafe/tasks/local/00-PRIORITY.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/a8371656/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/1aa8a6a7c05096ba8410159537dc5dfc22b84ace/docs/r1/PLAN.md#10-open-decisions
[c4-review]: https://github.com/dowlingwong/Agent_paper_B/blob/bb349135fba1ce84caebfc92d97013ad3203e680/docs/r1/reviews/D3C_C4_ONLINE_FEATURES_INDEPENDENT_REVIEW_20261211.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
