# Writer round 20261206-33

- **Task and base.** Rechecked `writer/20261206-02` and all 18 Writer cards against research `main` `5f69f8fc2a9bff5be72bddfc3577c44440f563b5`, coordinator queue `321393d888941983c9a5221f6c7e12d23a8870c0` and Writer report base `52a4306826014b11bab22869d0682f53ce1e0e49`. All cards have delivery records, including the combined report for `writer/20261126-01` and `-02`. The newer Local and Compute records carry no new Writer handoff. [Queue][queue] · [Card][card] · [Delivery](20261206-02-t1-release-done.md)
- **Branch tips and review.** In [the manuscript repository][manuscript], `writer-20261206-02-t1-release-done` is at `32cea0b559e257cb25e3a50941c364d2e7eea974`, based on `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The coordinator's tier-D manuscript review is pending. Manuscript `main` and the research pin both point to the base. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd`. The claim sheet passed tier D and was published at `6631a0b3808ebc65b7f5fceadb99e031232fe122`. [Manuscript tip][tip] · [Published claim sheet][sheet]
- **Question, method, result and claim.** Does adding noise-aware decisions to duplicate and no-op filtering improve audited terminal gain at the same budget? D.3a paired campaigns on 126 instances across seven tasks, capped each campaign at 20 charged worker runs and 80 manager calls, and audited the final and starting configurations on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The paired campaigns did not establish a gain from this component at the tested caps. The separate T1 release certifies 703 label rows under the signed campaign-divergence rule (487 train, 216 dev, zero evaluation rows). Test labels remain sealed. The independent receipt review was **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5` and its addendum is published. [D.3a analysis][d3a] · [Receipt][receipt] · [Receipt review][receipt-review]
- **Builds and checks.** Fresh README `latexmk` builds at `32cea0b5` both exited 0. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Each log records three overfull boxes (maximum 16.61 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). Manuscript `git diff --check` passed. The published T1 receipt and development-scoring manifests verified 7/7 and 8/8. [Build instructions][build]
- **Next.** Writer is idle pending coordinator review or a new handoff. After acceptance the coordinator can publish the manuscript and advance `papers/manuscript`. Placeholders remain for per-node T1 collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. The Qwen4/Kev scoring record supports development interpretation. [Claim sheet][sheet] · [Development scoring][scores]

## Dependencies and recorded jobs

| Work | Status and next check |
| --- | --- |
| T1 release | TASL-2 `t1-traindev-release-20261206-neg-inf-a1` (pane PID `31791`) exited 0. The release and addendum are published. [Release record][receipt] |
| A3/A1/A2 fits | `compute/20261206-09` finished on deepthought in `arms-t1-fits-20261206` at 17:55:33Z. Both commands exited 0 and 74 focused tests passed. Check independent review at Compute tip `1395ae6a753b84204706b7303ff2d164dd9834ca` before publication or binding the fits into the freeze. [Compute fit record][fits] |
| Qwen4 Exp 3 | Original Ada attempt `qwen4_35b_a3b-33110101-a1` is a preserved STOP with zero calls, worker runs and audits. The STOP record and reviewed development repair are published in `282b8574`. Compute's newer task-branch report records the rerun progressing under tmux/systemd scope `qwen4-exp3-r2-pilot-20261206`. Check that scope and the exact campaign attempt ID and receipt from Compute. [STOP record][exp3] · [Rerun checkpoint][fits] |
| P.4 phase 2 (A5) | `compute/20261206-10` follows Ada capacity allocation for Exp 3. The desk package was accepted at tier E and published at `5f69f8fc`. Check the Ada metadata-only preflight receipt, reviewed production launcher, exact project-signed launch spec and author signature. The fetched records name no preflight attempt. [Compute card][ada] · [Local checkpoint][local] |
| Freeze, gate and D.3b | Freeze waits for reviewed A3/A1/A2 and A5 artifacts, selection, calibration and exact bindings. The gate requires separate test-release authority and its one authorized read. D.3b requires frozen arms, same-job smoke and separate launch authority under either gate verdict. [Queue][queue] · [Readiness sheet][readiness] |
| Other dependencies | `compute/20261206-06` C15 MINOR-1 awaits the original `synthetic-lane.log` at SHA-256 `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206` or author disposition. TASL-7 NVML remains with the host owner. The older Compute checkpoint identifies `760193.0` as a held Paper A job. Writer submitted zero jobs. [Compute checkpoint][exp3] · [Local checkpoint][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Coordinator STATE | `d1799829a50aa9d84940d6f5442307b5ee8d41c74b00caf4ae0a277eb3af57a3` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| Published claim sheet | `21db4e6fb2f88d267c12a3588d00a87888589a1f769a02d2a796e98023a2df0d` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| Published T1 receipt manifest | `796310f78412a13ccb318864ff6670caac7b17374c93068b3ea50ba26a216ac5` |
| Independent T1 receipt review | `69332395cf623f7159b98da9249969e1fb901e18631cd5ff85378e753618f208` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Compute fit manifest pending review | `5380e5f1c642cbeeaed9b2def2751edea595710f610f5647240b816126425afc` |
| Published P.4 phase 2 data spec | `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb` |
| Fresh gate non-pass preview PDF | `9882faa2e009b2bd2151e47c1292447d00c266026fb85dad66cde6d33d536740` |
| Fresh gate-pass preview PDF | `425523e27a1f757800d2a3dcab09b1e844a38626261ec058914ae0c728e775c3` |

**Decided alone.** Reused the isolated writable checkouts because the assigned Git metadata refused writes to `FETCH_HEAD`. Preserved the existing worktree changes. Rebuilt the drafts with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status is based on the committed owner checkpoints. Writer read public metadata and released aggregates only.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/321393d888941983c9a5221f6c7e12d23a8870c0/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/321393d888941983c9a5221f6c7e12d23a8870c0/tasks/writer/20261206-02-t1-release-done.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/5f69f8fc2a9bff5be72bddfc3577c44440f563b5/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/5f69f8fc2a9bff5be72bddfc3577c44440f563b5/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/5f69f8fc2a9bff5be72bddfc3577c44440f563b5/docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/5f69f8fc2a9bff5be72bddfc3577c44440f563b5/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/5f69f8fc2a9bff5be72bddfc3577c44440f563b5/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[fits]: https://github.com/dowlingwong/Agent_paper_B/blob/1395ae6a753b84204706b7303ff2d164dd9834ca/docs/r1/reports/arms_t1_20261206/REPORT.md
[exp3]: https://github.com/dowlingwong/Agent_paper_B/blob/a4d1a3b6b2b710c3cb222f18b1b1083a97407016/reports/20261206-31-exp3-log-recovery.md
[ada]: https://github.com/dowlingwong/Agent_paper_B/blob/321393d888941983c9a5221f6c7e12d23a8870c0/tasks/compute/20261206-10-p4-phase2-ada-preflight.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/3ddea917ad314fbdfc04269d63c3567a9496a3bb/reports/20261206-41-local-round-fit-and-rerun-reconciliation.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/5f69f8fc2a9bff5be72bddfc3577c44440f563b5/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
