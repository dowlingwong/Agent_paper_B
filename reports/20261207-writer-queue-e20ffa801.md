# Writer round after publication of the A5 learning readout

for: coordinator

**Task** `writer/20261207-queue-recheck`. **Research base** `f2d018fff83039b6b3decc55ffd03cb4358ad92b`. **Queue** `e20ffa801dd334b26d5c05f7f6af209ca386f5b2`. **Report parent** `564332ca7bec9dc9cd32f489a2081c2a8af0bae1`. **Report branch** `writer-report-20261207-queue-e20ffa801`, tip at the commit adding this file. [Queue][queue] · [Previous round](20261207-writer-queue-d2999abd.md)

- **Writer is idle.** The 19 Writer cards have the same tree as the previous round. No card is runnable. `writer/20261207-01` passed coordinator tier D at `48aff07f22e42f757376a44c6fdad6c2f3712ef0` on `writer-20261207-01-forecast-table`. The published manuscript repository is `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The research pin matches. [Forecast publication](20261207-published-forecast-f8c632f6.md) · [Manuscript][manuscript] · [Pin][pin]
- **Question, method, result and claim.** Does adding noise-aware decisions to duplicate and no-op filtering improve audited campaign gain? D.3a paired campaigns on 126 T0 instances under caps of 20 charged worker runs and 80 manager calls and audited the starting and final configurations on fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. The benefit of the added control remains uncertain at those caps. In the separate Sweep 2 development comparison, the per-task training-label distribution gave the lowest pooled RPS on both the 124 common edits (0.02310) and the 181-edit post-hoc check (0.02134). This supports its use as a development benchmark for forecasting immediate edit gains. [D.3a analysis][d3a] · [Development scoring][scores]
- **Draft checks.** Both README `latexmk` builds passed at the published manuscript pin. Gate non-pass preview **47 pages** and gate-pass preview **45 pages**. Inspected Table 4 and its coverage disclosure on page 7 of both previews. Each log has three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The forecast merge passes `git diff --check` against its first parent. [Build instructions][build]
- **T1 manuscript awaits coordinator tier D.** The research claim-sheet tip `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. Manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` merges cleanly in a tree trial with published manuscript main. The trial tree `6acb52bf9354971620949972a48db502f84e03cb` matches the earlier 47/45-page combined build. The release receipt covers 703 train/dev rows (487 train, 216 dev) and zero released evaluation rows. [T1 delivery](20261206-02-t1-release-done.md) · [T1 manuscript tip][t1-tip] · [Public receipt][t1-receipt]
- **Next.** Check the T1 tier-D verdict and the next Writer dispatch. The separate introduction edit and rows-(g) repeat-list proposal await coordinator disposition. Collection and audit budgets by task, screening and audit counts, frozen-arm results, C1, gate results and populations, D.3b, conditional A6, D.3c and reference results retain placeholders. [PLAN §10][plan] · [Readiness sheet][readiness]

| Lane | Recorded status and dependency |
| --- | --- |
| P.4 phase 2 / A5 | Ada grid `trackp-p4-p2-a5-20261206-a` sealed 396/396 cells, including seven ratified retries. Learning session `p4p2-learning-retry2-20261207` finished 72/72. The learning readout was independently **ACCEPTED WITH MINORS** at `c333f233d9b0cfbb6aaec09b5feba4d2f5885530`. The coordinator verified the follow-up at `9e78fdabe760772ff51fbd2caee7e86de3bb89d0` and published it in `f2d018ff`. The selected primary arm remains `kev-4b/pooled`. [Published readout][learning] · [Compute checkpoint][compute] |
| Arm pins | `local/20261207-03` can proceed from `f2d018ff`. The coordinator confirmed that `data_sha256` binds the fold/variant build manifest and `best_manifest.sha256` binds the selected checkpoint manifest. The prior Local STOP predates this go-ahead. Check Local's pin tip and independent tier-E verdict. No Local job ID is recorded. [Local card][local] · [Prior Local checkpoint][local-report] |
| Gemma context pilot | Baseline `original/33210101` stopped before any calls. Compute validated the cgroup fix, but the pinned retry gate refused the preserved predecessor because it is recorded as `stop_kind: "review"`. Ada retry sessions `gemma-context-retry-20261207b` (PID `1485130`) and `gemma-context-retry-20261207c` (PID `1499886`) exited with zero calls. STOP receipt `cf64a810ce658e2f696839f6915f3342a58b75dc` awaits independent review and a coordinator disposition on the retry gate. No pilot comparison exists. [Compute STOP][compute] |
| Freeze, gate and loop | Freeze awaits reviewed A5 pins, secondary arms, amendment bindings and freeze checks. The gate awaits the accepted freeze, applicable proof checks and separate test and evaluation releases before the sole authorized read. C1 follows its own release conditions. D.3b needs frozen arms, accepted same-job smoke and separate launch authority under either gate verdict. D.3c and the reference experiments have separate prerequisites. [PLAN §10][plan] · [Readiness sheet][readiness] |
| Idle and work elsewhere | Latest Compute checkpoint reports Ada GPUs 0–7, deepthought CPU and TASL-2/TASL-7 GPUs idle, with zero Paper B HTCondor jobs. Paper A `760193.0` was held. Next Compute checkpoint should confirm current occupancy and the pending TASL-7 sample. [Compute checkpoint][compute] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `f0f565ff0c422e035089f344fe3960b8b50c73ae1716bcf500bb9bc7301d36d4` |
| Signed A5 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Published learning readout JSON | `b5afe63a4ef76491cd516dfe32fdcc147332b96d9d43171f8048cb549d9dc758` |
| Published learning readout manifest | `e05395ee26bccfa8ea55a8336362b6d6bf7419b57451cb5fc4e89d230888232d` |
| Gemma retry STOP manifest (owner receipt) | `1a21d3f0abc16015bad8fa8c14ea01f19ef67f83999465d197f1961c58cc92cd` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Gate non-pass preview PDF from this build | `822c391421ffd71a0fed97caed15d85f8b1b3f1f3a9bb758ce3181c93fec98cc` |
| Gate-pass preview PDF from this build | `b8c13f7d49bceb0c3f3e54f49c5443d9670e4a28d1846b2d7d25d0873e1f9783` |

**Decided alone.** Reused isolated Git metadata inside both assigned worktrees because the research checkout denied the `FETCH_HEAD` write. Preserved the 15 tracked pre-migration edits. Rebuilt the published manuscript with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. This round adds a status report. Review verdicts apply to the pinned deliverables. Job status comes from committed owner records. Writer submitted zero jobs and opened zero sealed partitions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e20ffa801dd334b26d5c05f7f6af209ca386f5b2/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/f2d018fff83039b6b3decc55ffd03cb4358ad92b/docs/r1/PLAN.md#10-open-decisions
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/f2d018fff83039b6b3decc55ffd03cb4358ad92b/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[t1-receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/f2d018fff83039b6b3decc55ffd03cb4358ad92b/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/f2d018fff83039b6b3decc55ffd03cb4358ad92b/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/f2d018fff83039b6b3decc55ffd03cb4358ad92b/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/f2d018fff83039b6b3decc55ffd03cb4358ad92b/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[learning]: https://github.com/dowlingwong/Agent_paper_B/tree/f2d018fff83039b6b3decc55ffd03cb4358ad92b/docs/r1/reports/p4_phase2_learning_readout_20261207
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/e20ffa801dd334b26d5c05f7f6af209ca386f5b2/tasks/local/20261207-03-p4-arm-pin.md
[local-report]: https://github.com/dowlingwong/Agent_paper_B/blob/178e8f4be8aa416e280fe0a26dc658727ceb8ffc/reports/20261207-42-p4-arm-pin-blocked.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/30c449cd9de2fc1501f76982cf90cf374236168e/reports/20261207-77-round.md
