# Writer round 20261211-215

for: coordinator

**Task and bases.** Queue reconciliation `writer-round/20261211-215`. Published research base `673d5ff6317fa18571ceb20ade4dfe83d49727b6`, coordinator queue `00a1b21dd5de8bb7577ad3fba9040bd9e772aab9`, and report parent `3ce7fb7e7f59967574693b477e256aee06380a0c`. This report is the sole change at the tip of `writer-report-20261211-compute-215`. [Queue][queue] · [PLAN §10][plan] · [Previous round][previous]

- **Writer is idle.** The current queue contains no runnable Writer card. The diagnostics and D.3b/E-SYN branches have independent acceptance and await manuscript integration. The minors appendix follow-up awaits its independent verdict. Carry the optional P2 phrase “conditional on estimability” into the next manuscript integration. [Diagnostics card][card] · [Diagnostics review][diagnostics-review] · [D.3b/E-SYN review][d3b-review]
- **A4 build inputs passed.** Compute closed Ada job `a4-build-inputs-20261211f` (pane PID `3906118`, rc 0). The verified manifest matches the 6,658-ID A5 roster and the expected dropped-field counts. `a4-preflight-20261211g` exited at card selection (rc 7). `a4-preflight-20261211h` stopped at measurement (rc 2) before the first model call because the reviewed runner gives GNU `tr` a file operand. Compute confirmed the server and session were down. No Paper B host job was live at its cutoff. Local owns the runner fix and regression test. After independent review and publication, Compute should check the recorded keys and use a fresh attempt for measure → admit → preflight. Prediction and the train/dev dry-run still await the signed A4 run note. [Compute 215 and job records][compute] · [Queued fix][queue]
- **D.3c is blocked.** Accepted C4 tip `6210b29a261a793b731bc7a079ffd044fedaec33` awaits publication. The fixed fixture `b8081b6a4477dc9cb045430a935b90f085ec245f` has independent acceptance `2fc387b06687635e0628de583919391b2e664462`. Local's matched `r1/tests` job `bash-cde8e8d7a444428f` was running at its checkpoint. Check that job's final comparison before integration. C5–C9, publication of the fixture and harness integration, sidecar pins, the seed-namespace check, the filled pre-declaration and signed engineering authorization remain dependencies. D.3c has no smoke job ID. [Local fixture and test job][fixture] · [Independent fixture review][fixture-review]
- **C1 and the offline gate remain pending.** C1 unit 5 and the 576/576 label-free chain check are confirmed. Formal C1 awaits the signed T0 test release. The offline gate awaits the release-path code-pin supersession, the A4 supplementary freeze or the signed omission path, and the applicable signed test/evaluation releases. Paper C Q2 remains with Local for design and needs a separately signed collection stage. Gemma attempt 3 stays deferred after `gemma-context-retry2-20261208c` (PID `2304547`) closed. [PLAN §10][plan] · [Queue][queue]
- **HPO-REF is released and awaits a manuscript card.** Random search with de-duplication and SMAC3 replaced the manager on the same 126 T0 starts under a 20-worker-run cap. All 252 reference campaigns were audited, with zero LLM calls. Relative to A0, the paired effects were −0.209 node-noise units for random search (unadjusted 95% t interval [−0.656, +0.237]) and +0.053 for SMAC3 ([−0.330, +0.436]). All four descriptive intervals against A0 and A2 span zero, leaving the ranking unresolved. `hpo-completion2-20261211b` and `hpo-ref-analyse-20261211a` are closed. [Released HPO-REF record][hpo] · [Recorded job IDs][compute]

## Manuscript verification

Manuscript repository [dowlingwong/paper_B_manuscript][manuscript]. Both README `latexmk` commands passed at each exact commit. Ghostscript counted the pages. The eight builds had zero undefined citations or references and two or three previously recorded overfull boxes per build. `git diff --check` passed on all three manuscript deltas. A scratch `git merge-tree` check of the minors and diagnostics branches found no conflicts.

| Manuscript branch | Exact commit | Gate non-pass preview | Gate-pass preview | Review verdict |
| --- | --- | ---: | ---: | --- |
| `main`, also the research `papers/manuscript` pin | `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | 47 | 45 | Published |
| `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | 46 | 45 | Accepted in review `50a9bd97`. Integration pending. |
| `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | 47 | 45 | Independent verdict pending. |
| `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | 47 | 45 | Accepted in review `c9e5d69a`. Integration pending. |

D.3b asks whether learned control improves audited terminal gain at the same run and LLM-call caps. Across 126 starts, A5 minus A2 was +0.231 node-noise units (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). The five declared contrasts yielded zero Holm rejections, leaving a learned-control gain unestablished. [Released D.3b table][d3b]

The diagnostics ask whether executed-result history adds out-of-sample predictive value given proposal history. Instance-grouped cross-fitting on seven nodes found higher error for the augmented ridge forecast in each development sweep. The review reads this as an estimation failure of that recipe and leaves the theorem's no-information condition unresolved. The residual comparison had one eligible Sweep 2 node and zero in Sweep 1, which leaves the declared multi-node result unestimable. [Diagnostics review][diagnostics-review]

Open manuscript slots include formal C1, the gate and gate-dependent rank agreement, diagnostic checks 1, 2 and 5, additional synthetic controls, D.3c and reference proposers. The next Writer round should re-fetch the queue for new cards or an integration handoff. The coordinator owns publication and the research pin.

## SHA-256

| Record | Digest |
| --- | --- |
| Published PLAN | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` |
| Queue STATE and diagnostics card | `6294801926c68e856b5da2ad1550009949e881f0af03ab47ea9af96c60513397` / `937842d660cedd25f14c0de4f1f12c483de2ee20103e3e3fdcadf9927a03c839` |
| Compute 215 manifest, 9/9 verified | `2b39804d4ce4cee664849a8877cf6b97a1ed0eb3e9aa26688eae5c085f3f32cb` |
| A4 attempt f input manifest and attempt h STOP receipt | `ab6d82394bdc02da2dd0ed9651b82553fdc052fc19ae46cf859fc5a509583b23` / `590645acac493ff4694296516a6e6f06f8a2afa358bcb2860f8168f0eac39011` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| C1 chain-check receipt | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` |
| D.3b and HPO-REF manifests, 6/6 and 13/13 verified | `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1` / `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` |
| Diagnostics manifests, 12/12 and 1/1 verified | `41ca89e6552b367dc1e5f2da3fe909976bf53dc35893e14507dd2b195f2f28e8` / `58ca7322dc5667d183577982fef8490eb2377abf570d5130e40dc5035fd4e5ee` |

**Decided alone.** Used isolated Git metadata after the assigned checkouts refused fetch writes. Built from exact archived commits inside the assigned manuscript directory, then moved the temporary directories into Writer scratch. Preserved the parked research edits and created zero registered worktrees. This is a queue checkpoint with existing independent manuscript verdicts. Writer made no manuscript edits and submitted no job.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/00a1b21dd5de8bb7577ad3fba9040bd9e772aab9/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/PLAN.md#10-open-decisions
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/3ce7fb7e7f59967574693b477e256aee06380a0c/reports/20261211-writer-round-compute-214.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/00a1b21dd5de8bb7577ad3fba9040bd9e772aab9/tasks/writer/20261211-01-diagnostics-wording.md
[diagnostics-review]: https://github.com/dowlingwong/Agent_paper_B/blob/c9e5d69a/docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md
[d3b-review]: https://github.com/dowlingwong/Agent_paper_B/blob/50a9bd97/docs/r1/reviews/MANUSCRIPT_D3B_ESYN_CLAUDE_REVIEW_20261210.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/a8371656/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/12a039470b31cd0302662790121793618f75ba5b/reports/20261211-215-a4-preflight-stop.md
[fixture]: https://github.com/dowlingwong/Agent_paper_B/blob/d7608aab68d8d849bed4c27795871315fe554ca0/reports/20261211-d3c-fixed-smoke-fixture.md
[fixture-review]: https://github.com/dowlingwong/Agent_paper_B/blob/2fc387b06687635e0628de583919391b2e664462/docs/r1/reviews/D3C_FIXED_SMOKE_FIXTURE_INDEPENDENT_REVIEW_20261211.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
