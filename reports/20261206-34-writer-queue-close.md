# Writer round 20261206-34

- **Task and base.** Rechecked `writer/20261206-02` and the 18 Writer cards against research `main` `9e2e32956c7094152e9820d7fa0862de76a2be7c`, coordinator queue `61d64f3d9125708c833e8826479273d1090c6f41` and Writer report base `228796c195035f24a91c7f6a4a9109357b959aed`. The queue has no new Writer card or runnable follow-up. [Queue][queue] · [Card][card] · [Delivery](20261206-02-t1-release-done.md)
- **Branch tips and review.** [The manuscript repository][manuscript] branch `writer-20261206-02-t1-release-done` is at `32cea0b559e257cb25e3a50941c364d2e7eea974`, on base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The coordinator's tier-D manuscript review is pending. Manuscript `main` and the research pin both point to the base. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd`. The claim sheet passed tier D and was published at `6631a0b3808ebc65b7f5fceadb99e031232fe122`. [Manuscript tip][tip] · [Published claim sheet][sheet]
- **Question, method, measured result and claim.** Does adding noise-aware decisions to duplicate and no-op filtering improve audited terminal gain at the same budget? D.3a paired campaigns on 126 instances across seven tasks, capped each campaign at 20 charged worker runs and 80 manager calls, and audited starting and final configurations on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The paired campaigns did not establish a gain from this component at the tested caps. The separate T1 release certifies 703 label rows under the signed campaign-divergence rule (487 train, 216 dev, zero evaluation rows). Test labels remain sealed. The independent receipt review was **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. [D.3a analysis][d3a] · [T1 receipt][receipt] · [Receipt review][receipt-review]
- **Builds and checks.** Both fresh README `latexmk` builds at `32cea0b5` exited 0. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Each log records three overfull boxes (maximum 16.61 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The manuscript diff passed `git diff --check`. The published T1 receipt and Ada preflight manifests verified 7/7 and 74/74. [Build instructions][build]
- **Next.** Writer is idle pending coordinator review or a new handoff. On acceptance the coordinator can publish the manuscript and advance `papers/manuscript`. Placeholders remain for per-node T1 collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. [Claim sheet][sheet]

## Dependencies and recorded jobs

| Work | Status and next check |
| --- | --- |
| T1 release | TASL-2 `t1-traindev-release-20261206-neg-inf-a1` (pane PID `31791`) exited 0. The release and addendum are published. [Release record][receipt] |
| A3/A1/A2 fits | Deepthought `arms-t1-fits-20261206` finished. Both fits exited 0, with 74 focused tests passing. The tier-E review was **ACCEPTED WITH MINORS** at `1395ae6a753b84204706b7303ff2d164dd9834ca` and the fits were published at `9e2e3295`. Compute owns the review addendum and the read-only confirmation of which T1 directories were transferred under m4. [Fit record][fits] · [Review][fit-review] · [Compute card][fit-card] |
| Qwen4 Exp 3 | Original attempt `qwen4_35b_a3b-33110101-a1` is a preserved STOP with zero calls, worker runs and audits. The `-r2` rerun uses the reviewed development repair. On Ada, Qwen4 at start `33110101` exited 0 and Gemma at the same start was still running in `qwen4-exp3-r2-pilot-20261206.scope` at the latest Compute checkpoint. Check that scope and the sealed paired result. [Compute checkpoint][exp3] |
| P.4 phase 2 (A5) | Ada jobs `p4p2-final-preflight-20261206` and `p4p2-final-guard-20261206` exited 0, with zero labels opened and guard coverage 14/14. The preflight was **ACCEPTED WITH MINORS** at `71fd1f1a800cfd8938447bdd60ad3555a81346ea` and published at `30980ab3`. Next is `local/20261206-13` for the reviewed launcher, exact unsigned note and reserved run ID, followed by coordinator validation and author signature. [Preflight review][ada-review] · [Local card][p4] |
| Freeze, gate and D.3b | Freeze waits for A5 and the secondary-arm artifacts, selection and calibration, the post-freeze amendment's fitter bindings, the tail-amendment entry and the host-side `arms_freeze check`. The gate requires separate test-release authority and its one authorized read. D.3b needs frozen arms, same-job smoke and separate launch authority under either gate verdict. [Queue][queue] · [Readiness sheet][readiness] |
| Other dependencies | `compute/20261206-06` C15 MINOR-1 awaits the original `synthetic-lane.log` at SHA-256 `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206`. TASL-7 NVML remains with the host owner. The earlier Compute checkpoint lists `760193.0` as a held Paper A job. Writer submitted zero jobs. [C15 card][c15] · [Previous round](20261206-33-writer-queue-close.md) |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Coordinator STATE | `85a5d9ad23fc93fb3939583f7411eaf7768d5ebe0e3547010b6baefe9ab8b66d` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| Published claim sheet | `21db4e6fb2f88d267c12a3588d00a87888589a1f769a02d2a796e98023a2df0d` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| Public T1 receipt manifest | `796310f78412a13ccb318864ff6670caac7b17374c93068b3ea50ba26a216ac5` |
| Published A3 fit manifest | `5380e5f1c642cbeeaed9b2def2751edea595710f610f5647240b816126425afc` |
| Published A3 entries | `8c2ca995395c97935669f1faff896ceff9f6447c906551c5b54a885ff55e9eed` |
| Published A1/A2 constants | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` |
| P.4 phase 2 final Ada preflight receipt | `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` |
| P.4 phase 2 final Ada preflight manifest | `eb24a85d39c2fc5a6ddcadbc19368117d49b3e6699f3e3285b8ec1e2427e677b` |
| Fresh gate non-pass preview PDF | `df90b75d5d716769b56d825c21504a4360a77e53afeeada24b627d20699c7515` |
| Fresh gate-pass preview PDF | `73f4535f74516f2f2d2da9da8fbc0b98935422c59c915a2fb773d3a7336122ee` |

**Decided alone.** Used isolated writable checkouts inside the assigned worktrees because shared Git metadata refused writes to `FETCH_HEAD`. Preserved the existing worktree changes. Rebuilt the drafts with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status is based on the committed owner checkpoints. Writer read public metadata and released aggregates only.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/61d64f3d9125708c833e8826479273d1090c6f41/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/61d64f3d9125708c833e8826479273d1090c6f41/tasks/writer/20261206-02-t1-release-done.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/9e2e32956c7094152e9820d7fa0862de76a2be7c/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/9e2e32956c7094152e9820d7fa0862de76a2be7c/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/9e2e32956c7094152e9820d7fa0862de76a2be7c/docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/9e2e32956c7094152e9820d7fa0862de76a2be7c/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[fits]: https://github.com/dowlingwong/Agent_paper_B/blob/9e2e32956c7094152e9820d7fa0862de76a2be7c/docs/r1/reports/arms_t1_20261206/REPORT.md
[fit-review]: https://github.com/dowlingwong/Agent_paper_B/blob/4384282e710652fe50184344656f51cc3724027f/docs/r1/reviews/ARMS_T1_FITS_REVIEW_20261206.md
[fit-card]: https://github.com/dowlingwong/Agent_paper_B/blob/61d64f3d9125708c833e8826479273d1090c6f41/tasks/compute/20261206-09-a3-a1-a2-fits.md
[exp3]: https://github.com/dowlingwong/Agent_paper_B/blob/0dd88d6a34eda187ddaad864b791a9e8c831b79b/reports/20261206-34-exp3-r2-progress.md
[ada-review]: https://github.com/dowlingwong/Agent_paper_B/blob/9e2e32956c7094152e9820d7fa0862de76a2be7c/docs/r1/reviews/P4_PHASE2_FINAL_PREFLIGHT_REVIEW_20261206.md
[p4]: https://github.com/dowlingwong/Agent_paper_B/blob/61d64f3d9125708c833e8826479273d1090c6f41/tasks/local/20261206-13-p4-phase2-launch-note.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/9e2e32956c7094152e9820d7fa0862de76a2be7c/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[c15]: https://github.com/dowlingwong/Agent_paper_B/blob/61d64f3d9125708c833e8826479273d1090c6f41/tasks/compute/20261206-06-c15-neg-inf-run.md
