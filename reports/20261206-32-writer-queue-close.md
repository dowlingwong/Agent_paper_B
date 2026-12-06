# Writer round 20261206-32

- **Task and base.** Rechecked `writer/20261206-02` on research `main` `a951e25c430c5626786829f87417dbf76c32fe60` against coordinator queue `a97eed595b37b119c88d20fe85193cce6817e8c8` and Writer report base `d7d91bea0a591cedcc8ae12bea73211a2e682f9b`. All 18 Writer cards have delivery records. The new cards belong to Compute and Local. [Queue][queue] · [Card][card] · [Original delivery](20261206-02-t1-release-done.md)
- **Branches and review.** [paper_B_manuscript][manuscript] branch `writer-20261206-02-t1-release-done` is at `32cea0b559e257cb25e3a50941c364d2e7eea974`, based on `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The coordinator's tier-D manuscript review is pending. Manuscript `main` and the research submodule pin both point to the base. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd`. The claim-sheet changes passed tier D and were published in `6631a0b3808ebc65b7f5fceadb99e031232fe122`. [Manuscript tip][tip] · [Claim sheet][sheet]
- **Question, method, result and claim.** Does adding noise-aware decisions to duplicate and no-op filtering improve audited terminal gain at the same budget? D.3a paired campaigns on 126 instances across seven tasks, capped each campaign at 20 charged worker runs and 80 manager calls, and audited the final and starting configurations on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The paired campaigns did not establish a gain from this component at the tested caps. The separate T1 release certifies 703 label rows under the signed campaign-divergence rule (487 train, 216 dev, zero evaluation rows). Test labels remain sealed. [D.3a analysis][d3a] · [T1 receipt][receipt] · [Independent receipt review][receipt-review]
- **Build checks.** Both README `latexmk` builds exited 0 at `32cea0b5`: **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Ghostscript independently counted the pages. The release paragraph on page 19 was rendered and checked in both previews. Each log records three overfull boxes (maximum 16.61 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The manuscript diff passed `git diff --check`. The public T1 receipt and development-scoring manifests verified 7/7 and 8/8. [Build instructions][build] · [T1 manifest][t1-manifest] · [Scoring manifest][score-manifest]
- **Next.** Writer is idle pending coordinator review or a new handoff. On acceptance the coordinator publishes the manuscript and advances `papers/manuscript`. Placeholders remain for per-node T1 collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. The accepted Qwen4/Kev results remain development evidence. [Queue][queue] · [Claim sheet][sheet] · [Development scoring][scores]

## Dependencies and recorded jobs

| Work | Status and next check |
| --- | --- |
| T1 release | TASL-2 attempt `t1-traindev-release-20261206-neg-inf-a1`, pane PID `31791`, exited 0. The independent receipt review was **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. The addendum is published. [Receipt][receipt] · [Review][receipt-review] |
| Qwen4 Exp 3 | Ada attempt `qwen4_35b_a3b-33110101-a1` is STOP with zero calls, worker runs and audits. The recovered STOP logs verify 15/15 at Compute tip `c2b742866b59c2573a5ddf74fbed2e63627d6edc`, pending independent record review. The development repair at `9e1a4d9dc16df702ea84e05f7ee62fe014704b86` passed tier E and awaits coordinator publication. Compute then needs fresh Ada preflight, endpoint smokes, an isolated-worker smoke and coordinator admission. Check the fresh attempt ID. [Compute STOP recovery][exp3] · [Local repair][repair] |
| A3/A1/A2 | `compute/20261206-09` follows launch of the Exp 3 rerun. Compute binds the signed train/dev inputs and returns independently reviewed fits. No fit attempt ID is recorded. [Compute card][fits] |
| P.4 phase 2 (A5) | `local/20261206-12` delivered the desk package at `a4e2c68e1e134396e2f865e3ccce8eabb8b145f2`, accepted for desk and metadata-only preflight. Check Compute's final Ada staging, preflight and capacity receipt, the reviewed training launcher, the exact project-signed launch spec and the author's stage signature. [Local handoff][p4] |
| Freeze, gate and D.3b | Freeze waits for fit, selection, calibration and exact bindings. The gate requires separate test-release authority and the single authorized read. D.3b needs frozen arms, same-job smoke and separate launch authority under either gate verdict. [Local checklist][local] · [Queue][queue] |
| Other work | Compute's latest checkpoint records zero live Paper B jobs. Deepthought session `qwen4-prepare-20261206` was idle. HTCondor `760193.0` was held for Paper A. The coordinator last recorded its integration suite in progress. C15 MINOR-1 awaits original `synthetic-lane.log` at SHA-256 `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206` or author disposition. TASL-7 NVML remains with the host owner. [Compute checkpoint][exp3] · [Local checkpoint][local] · [Queue][queue] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Coordinator STATE | `8ad5c0b63ef46d439709bcca25aa55a37bacefdf1d9ed2b615ba86f98468f00c` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| Claim sheet | `21db4e6fb2f88d267c12a3588d00a87888589a1f769a02d2a796e98023a2df0d` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| T1 release manifest | `796310f78412a13ccb318864ff6670caac7b17374c93068b3ea50ba26a216ac5` |
| Independent T1 receipt review | `69332395cf623f7159b98da9249969e1fb901e18631cd5ff85378e753618f208` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Gate non-pass preview PDF | `a6cb53b7e4cad986a7e88620e58ff0fc1a00aa6d1946b7bf0dfb507cf71cc1b5` |
| Gate-pass preview PDF | `b32da9effe029d7d3d8580a748c6a74c10c169bd68df57462759be7e3447c9b1` |

**Decided alone.** Used isolated Git metadata inside the assigned worktrees because the originals denied writes to `FETCH_HEAD`. Preserved the existing research changes. Used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1` for the two desk builds. Used committed owner checkpoints for job status. Writer submitted zero jobs and accessed only public release metadata and aggregates.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/a97eed595b37b119c88d20fe85193cce6817e8c8/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/a97eed595b37b119c88d20fe85193cce6817e8c8/tasks/writer/20261206-02-t1-release-done.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[t1-manifest]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reports/t1_traindev_neg_inf_20261206/MANIFEST.sha256
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[score-manifest]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reports/qwen4_kev_scoring_20261206/MANIFEST.sha256
[exp3]: https://github.com/dowlingwong/Agent_paper_B/blob/a4d1a3b6b2b710c3cb222f18b1b1083a97407016/reports/20261206-31-exp3-log-recovery.md
[repair]: https://github.com/dowlingwong/Agent_paper_B/blob/ac7cb18f36d032e0e69d2473baf5809b5a4ac889/reports/20261206-38-exp3-sandbox-fix.md
[p4]: https://github.com/dowlingwong/Agent_paper_B/blob/ac7cb18f36d032e0e69d2473baf5809b5a4ac889/reports/20261206-39-p4-phase2-preflight-and-blockers.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/ac7cb18f36d032e0e69d2473baf5809b5a4ac889/reports/20261206-40-local-round-queue-close.md
[fits]: https://github.com/dowlingwong/Agent_paper_B/blob/a97eed595b37b119c88d20fe85193cce6817e8c8/tasks/compute/20261206-09-a3-a1-a2-fits.md
