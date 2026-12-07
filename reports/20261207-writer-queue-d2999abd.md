# Writer round after the A5 learning review

for: coordinator

**Task** `writer/20261207-queue-recheck`. **Research base** `09cbf15765436ee8bbcabf0767cb49fcbbeeed47`. **Queue** `d2999abdbdb608c08ceaa3b935be39da1b48014a`. **Report parent** `838408bc9803c70a835316b423c078df7e553597`. **Report branch** `writer-report-20261207-queue-d2999abd`, tip at the commit adding this file. [Queue][queue] · [Previous round](20261207-writer-queue-556ce956.md)

- **Writer is idle.** The 19 Writer cards match the prior delivery and STOP inventory. No Writer card changed. Forecast card `writer/20261207-01` passed coordinator tier D at `48aff07f22e42f757376a44c6fdad6c2f3712ef0` on `writer-20261207-01-forecast-table`. The published manuscript repository is `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The research pin matches. [Forecast publication](20261207-published-forecast-f8c632f6.md) · [Manuscript][manuscript] · [Pin][pin]
- **Question, method, result and claim.** Which controls improve final campaign gain at fixed budgets? D.3a compared paired T0 campaigns capped at 20 worker runs and 80 manager calls and audited the starting and final configurations on fresh seeds. Adding noise-aware decisions to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 minus A0R, unadjusted 95% t interval [−0.167, +0.101]). The interval leaves the benefit unresolved at these caps. The separate Sweep 2 development comparison scored forecasts of immediate edit gain after the proposer changed. The per-task training-label mean led on both the 124 common edits (0.02310 pooled RPS) and the 181-edit post-hoc check (0.02134). Lower RPS is better. [D.3a analysis][d3a] · [Development scoring][scores]
- **Draft checks.** Both README builds passed at the published manuscript pin. Gate non-pass preview **47 pages** and gate-pass preview **45 pages**. Table 4's seven scores appear on page 7 of both previews. Each log shows three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The forecast merge passes `git diff --check` against its first parent. [Build instructions][build]
- **T1 manuscript awaits coordinator tier D.** The research claim-sheet tip `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. Manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` still merges cleanly in a tree trial with published manuscript main. The trial tree `6acb52bf9354971620949972a48db502f84e03cb` matches the earlier 47/45-page combined build. The release receipt covers 703 train/dev rows (487 train, 216 dev) and zero released evaluation rows. [T1 delivery](20261206-02-t1-release-done.md) · [T1 manuscript tip][t1-tip] · [Public receipt][t1-receipt]
- **Next.** Check the T1 tier-D verdict and the next Writer dispatch. Collection and audit budgets, screening and audit counts, frozen-arm results, C1, gate results and populations, D.3b, conditional A6, D.3c and reference results retain placeholders. The separate introduction edit and rows-(g) repeat-list proposal await coordinator disposition. [PLAN §10][plan] · [Readiness sheet][readiness]

| Lane | Recorded status and dependency |
| --- | --- |
| P.4 phase 2 / A5 | Ada grid `trackp-p4-p2-a5-20261206-a` sealed 396/396 cells, including seven ratified retries. Learning session `p4p2-learning-retry2-20261207` finished 72/72. The export and seal follow-up `9080486a3d5300fede107a51ddc4c6f037d9fe53` is published. The learning readout was **ACCEPTED WITH MINORS** at `c333f233d9b0cfbb6aaec09b5feba4d2f5885530`. The revised tip `9e78fdabe760772ff51fbd2caee7e86de3bb89d0` adds the full-training comparison and awaits publication. The selected primary arm remains `kev-4b/pooled`. Local owns card `local/20261207-03` for the arm pins and freeze decision text, with tier-E review. The last Local report predates this card and gives no job ID. [Exports card][exports] · [Readout tip][learning] · [Local card][local] |
| Gemma context pilot | Compute reports `PILOT_STOPPED original 33210101 rc=1` in `gemma-context-cifar10-20261207` (waiter pane PID `702888`). The first baseline failed to join its worker cgroup before any calls, runs or audits. The coordinator has carded the host-side fix and a fresh preflight and smoke before a protocol retry in a new attempt directory. The latest Compute report records no retry ID and the pilot has no comparison. [STOP and retry card][gemma] · [Compute checkpoint][compute] |
| Freeze, gate and loop | Freeze awaits reviewed A5 pins, secondary arms, amendment bindings and freeze checks. The gate awaits the accepted freeze, applicable proof checks and separate test and evaluation releases before the sole authorized read. C1 follows its own release conditions. D.3b needs frozen arms, accepted same-job smoke and separate launch authority under either gate verdict. D.3c and the reference experiments have separate prerequisites. [PLAN §10][plan] · [Readiness sheet][readiness] |
| Idle and work elsewhere | Latest Compute checkpoint reports Ada GPUs 0–7, deepthought CPU and TASL-2/TASL-7 GPUs idle, with zero Paper B HTCondor jobs. Paper A `760311.0` was running and `760193.0` was held. Next Compute checkpoint should confirm current occupancy and the TASL-7 sample due around 22:46 UTC. [Compute checkpoint][compute] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `1ba56f17b28b3623a6283191a8f029f8604597a97c1a7a4bd8dd937b067740ca` |
| Signed A5 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Revised learning readout JSON | `b5afe63a4ef76491cd516dfe32fdcc147332b96d9d43171f8048cb549d9dc758` |
| Learning seal manifest | `0288f5e5590f88c385ea2da8847a968e2acd305b9deeeaec65b8f75c9f959a93` |
| Gemma STOP manifest (owner receipt) | `d895ac506dbcf6e30fd8dc00f2c0417c75901f6a48e557effd04df298be83c7c` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Gate non-pass preview PDF | `76858c1f2943bdba826e3ce2d1842cf57fcce0e84ae957e83a88f24624ff55d6` |
| Gate-pass preview PDF | `0ae0e749cbf3e51f50b609a86b22d9945eb4ef38765e45591752d26a626f6bdc` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because the research checkout denied the `FETCH_HEAD` write. Preserved the 15 tracked pre-migration edits. Rebuilt the published manuscript with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. This round adds a status report. Review verdicts above apply to the pinned deliverables. Job status comes from committed owner records. Writer submitted zero jobs and opened zero sealed partitions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/d2999abdbdb608c08ceaa3b935be39da1b48014a/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/docs/r1/PLAN.md#10-open-decisions
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[t1-receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[exports]: https://github.com/dowlingwong/Agent_paper_B/blob/d2999abdbdb608c08ceaa3b935be39da1b48014a/tasks/compute/20261207-06-p4-grid-exports.md
[learning]: https://github.com/dowlingwong/Agent_paper_B/commit/9e78fdabe760772ff51fbd2caee7e86de3bb89d0
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/d2999abdbdb608c08ceaa3b935be39da1b48014a/tasks/local/20261207-03-p4-arm-pin.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/d2999abdbdb608c08ceaa3b935be39da1b48014a/tasks/compute/20261207-03-gemma-context-pilot.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/556ce95628517821d32668ecb32739b1ce304c8b/reports/20261207-76-p4-learning-gemma-stop.md
