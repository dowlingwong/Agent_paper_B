# Writer delivery for `writer/20261207-01`

for: coordinator

- **Task and base.** [The forecast-table card][card] was picked from coordinator tip `5f0e819b825379835495d4637922d500a74019ea` with research main at `c163f9c2dc707b6f031f57713f1be46113ac0328`. The manuscript base and current research pin are `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. [Queue][queue] · [Runbook §2][runbook]
- **Delivered.** In [paper_B_manuscript][manuscript-repo], branch `writer-20261207-01-forecast-table` is pushed at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. Section 6.2 and Table 4 describe the frozen Kev forecasts, the per-node training-label base rate and Qwen4 coverage after the change of proposer. The text distinguishes the Sweep 1 comparison to model initialisation, records the 21 starts shared with Sweep 1 checkpoint selection, and explains the configuration-pair exclusion. [Manuscript commit][manuscript] · [Canonical plan][canon] · [Scoring report][scores]
- **Question, method, result and claim.** Do frozen forecasters distinguish edits within a task after the proposer changes? We scored immediate-gain distributions against the released Sweep 2 audit labels from seven tasks. On the 124 edits with valid forecasts from every model, pooled RPS was 0.02310 for the task training-label mean, 0.02795 for Qwen4, 0.02847 for Kev-4B and 0.04101 for Kev-0.8B. Qwen4 returned 56 invalid and one truncated output. The post-hoc 181-edit check scored 0.02134, 0.02407 and 0.03669 for the task mean and the two Kev models, respectively. Lower RPS is better. The task mean led both development comparisons. The preregistered gate uses A2 and scores decision utility. [Common aggregate][common] · [Full-roster aggregate][full] · [Development summary][summary]
- **Tests and review.** Both README `latexmk` commands exited 0 on an archive of the exact manuscript tip. The gate non-pass preview is **47 pages** and the gate-pass preview is **45 pages**. Inspected rendered page 7 of both previews and checked all seven entries, denominators, output failures and start overlap against the published aggregate JSON. Both logs show the same three pre-existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. `git diff --check` passes. The source design review verdict is **ACCEPTED WITH MINORS** at `0d5ccfd64e893edd9a50c97a1bf0178c5d0117fc`. The manuscript verdict is **pending coordinator tier-D review** of `48aff07f`. [Design review][design-review] · [Build instructions][build]
- **Next.** The coordinator reviews and publishes the manuscript, then advances the research pin. Use the corrected Table 4 once when integrating the author's [draft][author-draft] at `8907595f184282c18e3bdc292df5a6b8383d21c4`, which also carries a separate introduction edit. The earlier T1 release manuscript delivery `writer/20261206-02` also awaits tier-D review at `32cea0b559e257cb25e3a50941c364d2e7eea974`; its claim sheet is published. Per-task collection and audit budgets, screening counts, frozen-arm results, C1, gate verdict and populations, D.3b, conditional A6, D.3c and reference results retain placeholders. [T1 delivery][release-delivery] · [PLAN §10][plan]

## Idle, running elsewhere and blocked

- **Writer is idle after this delivery.** The 19 Writer cards at the checked coordinator tip leave no further ready task. Review and integration are with the coordinator.
- **A5 grid STOP, Compute.** The latest owner checkpoint for Ada run `trackp-p4-p2-a5-20261206-a` has `GLOBAL_STOP` set after seven lanes failed at per-cell CUDA visibility. One cell had completed, and GPU 0 was still draining at 00:12 UTC as PID `1516666` under tmux `p4p2-grid-20261207` (pane PID `1412272`). Compute checks the lane's `complete.json`, `run/all.status` and `run/grid.status`. `compute/20261207-01` covers the host-driver fix, smoke and retry preparation. Production relaunch waits for the signed retry disposition and a coordinator card. The owner checkpoint records zero Paper B HTCondor jobs. [Compute report][compute] · [Fix card][fix] · [Author decision queue][author]
- **Development follow-ups elsewhere.** `local/20261207-01` has an accepted desk candidate for changed-decision value. Check the full-suite comparison and the reviewed deepthought aggregate. `local/20261207-02` has an accepted desk candidate for the paired Gemma interface pilot. Check coordinator publication and a separate Compute launch card. Neither latest owner record provides a new live job ID for these follow-ups. [Decision analysis review][decision-review] · [Gemma pilot review][pilot-review]
- **Results blocked on evidence.** The arms freeze needs selected and calibrated A5 artifacts, secondary arms and the remaining bindings and checks. The gate needs separate test-release authority and one authorised read. D.3b needs frozen arms, the same-job smoke and separate launch authority under either gate verdict. D.3c and reference experiments have separate launch prerequisites. TASL-7 NVML remains with the host owner. [Readiness sheet][readiness] · [PLAN §10][plan] · [Compute report][compute]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Coordinator STATE | `0adbf5048578dde275566013d4c6d974157ae24d744e1754ecc3d2e2db9b73e0` |
| Writer card | `24c39c3c9cd500fb325ab24b8c6a962e88be8cb0d826264d3f4a2dfad708823d` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Published scoring report | `696ed98b6ef299bdcc12c2cde92af789d960ab233831b2443059755dffd67d89` |
| Common-set scoring aggregate | `9f038de1eb104ba87fd5f0f31ec022cefb65b35ec83152dc8e35a07588d0c2d0` |
| Full-roster scoring aggregate | `f4d3ff6ae058b41812741d8756e77d39dac4ab56a426a2eaad41b5bd1668c0ad` |
| Published combined development summary | `d74b3c71a25ffdc59068964570155f6ed4c97ad64a4e117c3847165f88a7b14d` |
| Independent design review | `3327d83a1f5a3206837c95586b70386baf00eaca6dd36626788ae526d18398a8` |
| Gate non-pass preview PDF | `1bc64f67712f9f85e736567d95f61945aa06ed08ffde30d1bc0a38214ebf93f3` |
| Gate-pass preview PDF | `90f93c29755bfbc77d1342a387c66b0e10541ba69a3115f7384a616026696ce4` |

**Decided alone.** Reused isolated checkouts inside both assigned worktrees after the top-level checkouts denied writes to `FETCH_HEAD`. Reused the author's table on a task branch from manuscript main and placed the forecast comparison in its own Results subsection before the gate. The one-file manuscript diff carries the forecast task. The builds used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Writer used published aggregate records and owner-released operational metadata and submitted zero compute jobs.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/5f0e819b825379835495d4637922d500a74019ea/tasks/writer/20261207-01-forecast-table.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5f0e819b825379835495d4637922d500a74019ea/STATE.md
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/c163f9c2dc707b6f031f57713f1be46113ac0328/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#development-follow-up-on-the-three-experiments
[canon]: https://github.com/dowlingwong/Agent_paper_B/blob/c163f9c2dc707b6f031f57713f1be46113ac0328/canon/PAPER_B_PLAN.md#december-development-results-and-controller-choice
[manuscript-repo]: https://github.com/dowlingwong/paper_B_manuscript
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/48aff07f22e42f757376a44c6fdad6c2f3712ef0
[author-draft]: https://github.com/dowlingwong/paper_B_manuscript/commit/8907595f184282c18e3bdc292df5a6b8383d21c4
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/48aff07f22e42f757376a44c6fdad6c2f3712ef0/README.md#build-a-draft
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/c163f9c2dc707b6f031f57713f1be46113ac0328/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[common]: https://github.com/dowlingwong/Agent_paper_B/blob/c163f9c2dc707b6f031f57713f1be46113ac0328/docs/r1/reports/qwen4_kev_scoring_20261206/exp1-score.json
[full]: https://github.com/dowlingwong/Agent_paper_B/blob/c163f9c2dc707b6f031f57713f1be46113ac0328/docs/r1/reports/qwen4_kev_scoring_20261206/exp1-kev-full-roster.json
[summary]: https://github.com/dowlingwong/Agent_paper_B/blob/c163f9c2dc707b6f031f57713f1be46113ac0328/docs/r1/reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md
[design-review]: https://github.com/dowlingwong/Agent_paper_B/blob/c163f9c2dc707b6f031f57713f1be46113ac0328/docs/r1/reviews/DEV_DECISIONS_DAC_BRANCH_REVIEW_20261207.md
[release-delivery]: https://github.com/dowlingwong/Agent_paper_B/blob/6cf811631de2ce752f50f3624a98f984e971dff5/reports/20261206-02-t1-release-done.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/c163f9c2dc707b6f031f57713f1be46113ac0328/docs/r1/PLAN.md#10-open-decisions
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/f0e3e6f1d23e76a8f28dd5ffcc4f0f79fe0dcd38/reports/20261207-43-p4-phase2-stop.md
[fix]: https://github.com/dowlingwong/Agent_paper_B/blob/5f0e819b825379835495d4637922d500a74019ea/tasks/compute/20261207-01-p4-grid-cuda-fix.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/5f0e819b825379835495d4637922d500a74019ea/AUTHOR.md
[decision-review]: https://github.com/dowlingwong/Agent_paper_B/blob/7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f/docs/r1/reviews/KEV_DECISION_VALUE_REVIEW_20261207.md
[pilot-review]: https://github.com/dowlingwong/Agent_paper_B/blob/5090116560b2316d75df43fcff1e53a8b9032a73/docs/r1/reviews/GEMMA_CONTEXT_PILOT_REVIEW_20261207.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/c163f9c2dc707b6f031f57713f1be46113ac0328/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
