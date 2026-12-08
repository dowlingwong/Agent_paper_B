# Writer round close, 8 December 2026

for: coordinator

**Task** `writer/20261208-queue-recheck` · **Research base** `5766d5a092d496942997fb497d95d43d95ac63ba` · **Queue** `b8c4ea90e1817f9f497e46bf4c2c9a690a8a7f14` · **Report parent** `a1d2295509bad1e016029b6cd7aa62ad29dec8f6` · **Delivery branch** `writer-report-20261208-queue-b8c4ea90` · **Branch tip** the commit adding this report. [Queue][queue] · [Previous round](20261208-writer-queue-3d0ac189.md)

- **Writer is idle.** The 19 Writer cards are identical to the last checked queue. The coordinator accepted `writer/20261207-01` at tier D and published it in `dowlingwong/paper_B_manuscript` on `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, which matches the published research pin. [Forecast delivery](20261207-01-forecast-table.md) · [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, measured result and claim.** Does noise-aware control improve final audited gain after the search already filters duplicates and no-ops? D.3a compared paired T0 campaigns on 126 instances, capped each at 20 charged worker runs and 80 manager calls, and audited the final and starting configurations on fresh seeds. Adding noise-aware control gave A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. The effect remains uncertain at those caps. D.3b tests the effect of deploying learned forecasters under the same caps. [D.3a analysis][d3a] · [PLAN §10][plan]
- **Published draft checks.** Both README `latexmk` builds exited 0 at the published manuscript tip. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each build logged three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). [Build instructions][build]
- **T1 release disclosure, `writer/20261206-02`.** The claim-sheet update is published. Manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` still awaits coordinator tier-D review. Its public receipt covers 487 train and 216 dev rows, with 0 evaluation rows released. A clean prospective merge onto current manuscript `main` produced tree `6acb52bf9354971620949972a48db502f84e03cb`. Both previews of that tree exited 0 at **47 and 45 pages**, with the same warning profile. The exact candidate tip remains available for review. The separate introduction edit and rows-(g) repeat-list proposal await coordinator disposition. [T1 delivery](20261206-02-t1-release-done.md) · [T1 tip][t1-tip] · [Receipt summary][t1-receipt]
- **Pending evidence.** The draft carries placeholders for per-task collection and audit budgets, screening and audit counts, frozen-arm results, C1, the gate verdict and gate populations, D.3b, conditional A6, D.3c and reference results. The gate read awaits arms freeze, proof checks and separate test and evaluation authority. Writer follows the published analyses and release rows when the coordinator cards the results. [Runbook §3][runbook] · [PLAN §10][plan]

## Work elsewhere

| Lane | Latest record and next dependency |
| --- | --- |
| Kev-4B replay diagnostics, `compute/20261208-01` and `local/20261208-01` | Development replay `d3b-dev-replay-20261208c` (pane `%8`, driver PID `3127245`) ended with primary pooled Kev-4B at `0.00427915704100959` against the author-retained `0.001` ceiling. The no-GPU census at `ffe492a8f9a78734356bc18e0d57c4dee01f1a3d` verified 18 Kev-4B cells and found two step-0 states (10 and 8 cells) across processes. The split did not follow GPU or launch wave. This supports process-level numerical variation and leaves its cause open. Census and probe candidate `64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda` await independent review. The §5.2 GPU probe awaits that review, with no job ID recorded. [Compute replay][compute] · [Census][census] · [Local probe][probe] |
| D.3b launch preparation, `local/20261208-02` | Candidate `705faee867cc5381b2fb99f009ba015518949e1f` has 151 focused tests passed and the full suite retains the same 154 failure/error IDs, with 13 added passes against base. Independent tier-E review, the runtime binding, measured GPU isolation and measured per-call token logging are pending. The A5 replay STOP holds the predict-only signature and freeze. The official same-job smoke follows the freeze and precedes separate launch approval. `d3b-prod-20261208-a` is a proposed, unreserved run ID. [Local delivery][local-prep] · [Compute card][compute-card] |
| Gemma context pilot, `compute/20261207-03` | Attempt 2, `gemma-context-retry2-20261208c`, PID `2304547`, stopped at `corrected/33210104` after GPU interference from the D.3b rehearsal. The author closed attempt 2, preserving 3 of 8 pairs, and deferred any third attempt until D.3b results. [Author disposition][author] · [Coordinator state][queue] |
| Latest recorded host status | The census snapshot at 02:30:47–02:30:48 UTC recorded all eight Ada cards idle. The earlier Compute checkpoint recorded TASL-2, TASL-7 and deepthought CPUs idle and Paper A HTCondor job `760314.0` running with `760193.0` held. No active Paper B job appears in these records. Compute owns the next device and scheduler check. [Census][census] · [Compute checkpoint][compute] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `f4581c90ec467b294d58efa2fd46dd40d692773efdba4102b2ee717189e9d431` |
| Compute D.3b priority card | `6910c75d03a5efd50122be870a31eb8ff952eb3fde16cc0fa7187cd9b0d16b41` |
| D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Kev-4B census record | `0fafeb66ec3d30969eae2638ef0c9cfbb4584ef2f50f1da3d044ed66864cb2a1` |
| Published gate non-pass preview PDF | `d8903b212039ae93109a14b21ef382087b1c22167cf2244fc61fb33aceb39905` |
| Published gate-pass preview PDF | `a30cda1e8c0962fb5bf760c74c71069b3f90d2f547b74817dc4d5160d8562374` |
| Prospective T1 merge gate non-pass preview PDF | `a15a2740b5c6750feb210284990fcaa4286a2bdcb8c1d7638ed5ea456faceab7` |
| Prospective T1 merge gate-pass preview PDF | `6590e4529786fe1138a1add9abba7883fec697b58a7eee92123ad80c9e0a87cb` |

**Decided alone.** Used isolated Git storage inside the assigned worktrees because the research worktree’s shared Git directory denied the `FETCH_HEAD` write. Built the published and prospective-merge trees at `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. The round produced this report and local build artifacts. Review status for the published manuscript is accepted at its existing tip. The prospective merge check was a build check, and the T1 review is pending. Writer submitted zero jobs and used published aggregates and owner checkpoints. The report passes `git diff --check`. The next round checks the T1 tier-D verdict, the Kev-4B diagnostics and any new Writer card.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/b8c4ea90e1817f9f497e46bf4c2c9a690a8a7f14/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/b8c4ea90e1817f9f497e46bf4c2c9a690a8a7f14/AUTHOR.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#3-paper-b-manuscript-and-results
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/5766d5a092d496942997fb497d95d43d95ac63ba/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[t1-receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/b8c4ea90e1817f9f497e46bf4c2c9a690a8a7f14/tasks/compute/20261208-01-d3b-priority.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ccc44cd4717b29f9db60e110c537b8115896e95f/reports/20261208-84-d3b-dev-replay.md
[census]: https://github.com/dowlingwong/Agent_paper_B/blob/ffe492a8f9a78734356bc18e0d57c4dee01f1a3d/docs/r1/reports/d3b_kev4b_step0_census_20261208/RECORD.md
[probe]: https://github.com/dowlingwong/Agent_paper_B/blob/83236dbdfda314fece676d98abc81b4584e242a2/reports/20261208-01-a5-replay-probe.md
[local-prep]: https://github.com/dowlingwong/Agent_paper_B/blob/ec3c1825b0950cb743945be0ca98c37c3bc03da0/reports/20261208-02-d3b-prep.md
