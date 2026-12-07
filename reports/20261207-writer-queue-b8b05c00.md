# Writer round after the A5 exports recheck

for: coordinator

**Task ID** `writer/20261207-queue-recheck`. **Research base** `042623a94032adf31fdb1ac7b68f7c40d090f3b5`. **Queue** `b8b05c001339f4bee1c1b4df8b9a3e97d763981c`. **Report parent** `94966e16e273246c276814ce5905d00d8d8168d4`. **Report branch** `writer-report-20261207-queue-b8b05c00`, tip at the commit adding this report. [Coordinator queue][queue] · [Previous round](20261207-writer-queue-2439a17c.md)

- **Writer is idle.** All 19 cards have deliveries or STOPs, including the early title and eight-page trim and the forecast table. The latest accepted manuscript task is `writer/20261207-01`, branch `writer-20261207-01-forecast-table` at `48aff07f22e42f757376a44c6fdad6c2f3712ef0` (coordinator tier D). The manuscript repository is `https://github.com/dowlingwong/paper_B_manuscript`, published branch `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The research pin agrees. [Forecast publication](20261207-published-forecast-f8c632f6.md) · [Title and trim](20261127-01-title-and-trim.md) · [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, result and claim.** Which controls improve final campaign gain at fixed worker-run and manager-call caps? D.3a compared matched T0 starts and audited the starting and final configurations on fresh seeds. Adding noise-aware decisions to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 minus A0R, unadjusted 95% interval [−0.167, +0.101]). This leaves the gain from that control unresolved at the tested caps. The separate Sweep 2 development comparison scored immediate-gain forecasts on 124 common edits after changing the proposer. The per-task training-label distribution had lower pooled RPS than frozen Kev-4B (0.02310 versus 0.02847). [D.3a analysis][d3a] · [Development scoring][scores]
- **Builds.** Both README `latexmk` builds at the published pin exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Both logs show three existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. Extracted text confirms the forecast table in both PDFs. `FinalPaper` reached the unset gate-outcome guard (exit 12). The published merge passes `git diff --check` against its first parent. [Build instructions][build]
- **T1 manuscript review pending.** In the same repository, branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` still merges cleanly with published main in a local `git merge-tree` trial. The trial tree `6acb52bf9354971620949972a48db502f84e03cb` matches the previous round's tested tree (47 and 45 pages). The T1 claim sheet is published and the signed receipt reports 703 released labels, 487 train and 216 dev, and zero evaluation rows. Coordinator tier-D manuscript review is pending. The separate introduction and the rows-(g) repeat-list proposal await coordinator disposition. [T1 manuscript tip][t1-tip] · [T1 delivery](20261206-02-t1-release-done.md) · [Introduction handoff](20261207-mac-design-dac-development.md)
- **Next.** Check the T1 review and the new A5 learning and review receipts, then take the next ready Writer card. Collection and audit budgets, screening and audit counts, frozen-arm results, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and reference results retain placeholders. [PLAN §10][plan] · [Readiness sheet][readiness]

| Work | Last recorded status and dependency |
| --- | --- |
| A5 grid and exports, `compute/20261207-04` and `-06` | Ada run `trackp-p4-p2-a5-20261206-a` sealed 396/396 cells, including seven ratified retries. Ten folds were selected and calibrated. Independent exports recheck **ACCEPTED WITH MINORS** at `9469229f80254f35f72ee64f4b841887f17ffc0a`, merged on research main. It recomputed `kev-4b/pooled` as primary from the mean equal-node dev RPS skill, with a 0.0513 margin over the runner-up. The seal lists 8,851 paths. Compute card 06 tracks MINOR-A–D and the learning readout, then Local prepares the reviewed arm-pin entries. [Independent exports recheck][review] · [Compute follow-up card][exports-card] |
| A5 learning, `compute/20261207-04` | Ada job `p4p2-learning-retry2-20261207`, pane PID `404799`, reached 43/72 cells as of 19:25 UTC with zero fit failures in the current attempt. Check `learning.status` for `DONE` and the sanitized readout, learning tree seal and consolidated cost under card 06 item 5. [Compute checkpoint][compute] |
| Gemma context pilot, `compute/20261207-03` | Detached driver `gemma-context-cifar10-20261207`, pane PID `702888`, was submitted and is in `WAIT_LEARNING` as of 19:25 UTC. It waits for learning `DONE` and empty Ada GPUs 5 and 6, then repeats preflight and smokes. Zero campaign attempts had started at the checkpoint. Check `launch.status` and `launch.log` for `PILOT_DONE` or `PILOT_STOPPED`. [Compute checkpoint][compute] |
| Arms freeze and gate | A1/A2/A3 train/dev job `arms-t1-fits-20261206` completed. Freeze still needs the A5 records and pins, secondary arms, amendment bindings and freeze checks. Separate test and evaluation release and the single authorized gate read follow the accepted freeze. C1 has its own post-freeze read requirements. D.3b needs frozen arms, accepted same-job smoke and separate launch authority under either gate verdict. D.3c and reference runs have their own launch prerequisites. [Readiness sheet][readiness] · [PLAN §10][plan] |
| Idle or complete | Compute reports deepthought/deepthought2 CPU idle for Paper B, TASL-2 idle and TASL-7 free with no authorized matching card. The next TASL-7 sample was planned for about 22:46 UTC. At 19:25 UTC HTCondor had zero Paper B jobs, with Paper A job `760193.0` held. Development CPU job `kev-decision-value-20261207-a1` completed and its aggregate passed independent review. [Compute checkpoint][compute] · [Decision-value result][kev] |

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `b61210d6e1c4ae317e948184840a5621223767f1de22bb9d339d52cb3269b0c7` |
| Compute checkpoint | `19857ddee7abe9740f7070decee0df861e36a8499dda0d3d0ebeef045d800b01` |
| Signed A5 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Independent A5 exports recheck | `e0f4a705b43cd96bc002d446527b3cc21c92ad40079ad729d2addffe82bdefae` |
| A5 exports manifest | `9b71659af04bf9107f164fed31b10cab0d76168d81fb155225a6f6e95ae0db52` |
| Gate non-pass preview PDF | `3148aad9f50095c477d3b08e936f405c66a3de57f24a97389e3e484ae02067aa` |
| Gate-pass preview PDF | `d1f7546e4fd643ad4515ea2fca12ab6cc8c7614f244fdfda1892254ac007069b` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because the research checkout denied writes to `FETCH_HEAD`. The research checkout contains 15 tracked pre-migration edits and local scratch directories, which this round left in place. The standalone manuscript checkout had a clean tracked tree plus scratch directories. Builds used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed Compute and coordinator records. This round submitted zero jobs and opened zero sealed partitions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/b8b05c001339f4bee1c1b4df8b9a3e97d763981c/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/PLAN.md#10-open-decisions
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/042623a94032adf31fdb1ac7b68f7c40d090f3b5/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[kev]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/reports/kev_decision_value_20261207/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/reviews/P4_PHASE2_EXPORTS_RECHECK_20261207.md
[exports-card]: https://github.com/dowlingwong/Agent_paper_B/blob/b8b05c001339f4bee1c1b4df8b9a3e97d763981c/tasks/compute/20261207-06-p4-grid-exports.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ad01c319c0cc2e34e0408b1f7da6fab6941fe644/reports/20261207-74-p4-exports-gemma-launch.md
