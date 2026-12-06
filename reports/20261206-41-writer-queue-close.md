# Writer round 20261206-41

for: coordinator

- **Task and base.** Rechecked all 18 Writer cards against research main `bb65b23dffac512a2103af6a27e686eb18ac4816` and queue `716b4f9881debd210dbb04e4e43f939ffa0b3a4e`. The Writer card tree is unchanged since the previous round. No Writer card is runnable. `writer/20261206-02` was delivered and awaits coordinator tier-D manuscript review. The report parent is `10388275ff215aa25f56b3fa9cc37b687eccd281`. [Queue][queue] · [Card][card] · [Delivery](20261206-02-t1-release-done.md)
- **Delivery and review.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `writer-20261206-02-t1-release-done`, exact tip `32cea0b559e257cb25e3a50941c364d2e7eea974`. Manuscript main and the research submodule pin both point to its base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd`; its claim sheet is published in `6631a0b3808ebc65b7f5fceadb99e031232fe122`. The T1 release receipt received independent **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. [Manuscript tip][tip] · [Claim-sheet merge][sheet] · [Receipt review][review]
- **Question, method, result and claim.** Does adding noise-aware control improve final audited gain when both loops filter duplicate and no-op edits and use matched budgets? D.3a paired campaigns on 126 instances across seven tasks, capped each campaign at 20 charged worker runs and 80 manager calls, and audited starting and final configurations on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The paired campaigns provide no clear evidence of a gain from adding noise-aware control at these caps. Separately, the signed T1 release opened 703 label rows (487 train, 216 dev). Test labels remain sealed and the release included zero evaluation rows. [D.3a analysis][d3a] · [T1 receipt][receipt]
- **Checks.** Fresh README `latexmk` builds at `32cea0b5` each exited 0. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. The extracted text contains the release counts and the signed divergence disclosure in both previews. Each final log has three overfull boxes (maximum 16.60733 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The manuscript diff passed `git diff --check`. [Build instructions][build]
- **Next.** The coordinator reviews `32cea0b5`, publishes on acceptance and advances the research pin. Writer is idle pending that review, released results or a new handoff. Placeholders still cover per-task collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. The historical rows-(g) repeat-list proposal awaits disposition. [Published claim sheet][claims] · [Previous round](20261206-40-writer-queue-close.md)

## Jobs and dependencies

| Work | State and next check |
| --- | --- |
| Qwen4 Exp 3, `compute/20261206-05` | **Sealed, independently reviewed and published** in `6650e18d`. Ada scope `qwen4-exp3-r2-pilot-20261206` reported `PILOT_DONE` at 22:12:43Z, `EXIT=0` and 16/16 completed campaigns. Compute shut down both proposer sessions, `qwen4-exp3-r2-qwen-20261206` and `qwen4-exp3-r2-gemma-20261206`, at 22:13:39Z. The paired CIFAR-10 pilot under a shared controller found Qwen4 minus Gemma 4 audited gain of −0.0529, with a 95% percentile interval of [−0.1030, −0.0015] over eight paired starts. The sampled starts favored Gemma 4. The coordinator's independent review was **ACCEPTED WITH MINORS**. This is development evidence, and any change to the canonical plan awaits the author. All three development readouts are published. [Compute seal][compute] · [Combined summary][qwen] |
| P.4 phase 2 (A5), `compute/20261206-12` | **Signed and dispatched to Compute.** Publication `14c48b21` binds the stage note to project-signed spec commit `4b79adc34be97353213ea36217c6b3340f44c43f`. Reserved run ID `trackp-p4-p2-a5-20261206-a`. No launch receipt appears in the fetched Compute reports. Compute should reconcile attempts and leases for that ID, then check `roster` and `authorize` on Ada before the build or fits. Reviewed estimate 254.07 held GPU-hours, reporting threshold 255. [Signed note][p4] · [Compute card][compute-card] |
| Arms freeze and follow-ons | Deepthought fits `arms-t1-fits-20261206` are complete and independently reviewed. Freeze needs selected and calibrated A5 artifacts, secondary arms, the frozen amendment block including `constants_fitter_sha256` and `g5_tail_amendment`, and the host-side freeze check. The offline gate needs separate test-release authority and one authorized read. D.3b needs frozen arms, same-job smoke and separate launch authority under either gate verdict. D.3c and HPO references have separate launch prerequisites. [Readiness sheet][readiness] |
| Other dependencies | TASL-2 release `t1-traindev-release-20261206-neg-inf-a1` (pane PID `31791`) exited 0. TASL-7 NVML remains with the host owner. No active project job appears in the fetched owner records. Writer checked those records without running on a server or submitting a job. [T1 delivery](20261206-02-t1-release-done.md) · [Compute seal][compute] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Coordinator STATE | `734c75bba570710a6673c8a4b0185cad1985e5e0b6180e914c90f8af559e474b` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Independent T1 receipt review | `69332395cf623f7159b98da9249969e1fb901e18631cd5ff85378e753618f208` |
| Signed P.4 phase-2 stage note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Exp 3 published readout | `7a4d81d54206d876ec315d527b890f652c3cd918939c40e65c6ed79f620195cd` |
| Gate non-pass preview PDF | `0b91dfcb410cb897db9f2d385102555f36ca892dd73858dd17eae17215882b38` |
| Gate-pass preview PDF | `183f6ba35df88b40a9fdfc00b2cdb719d86a43267cca2bf82de94086416ace81` |

**Decided alone.** Used isolated checkouts inside the two assigned worktrees because Git denied a write to the original research worktree's `FETCH_HEAD`. Preserved tracked research edits and scratch work. Used public owner records to reconcile jobs. Set `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1` for the two desk builds. The only new deliverable is this report on `writer-report-20261206-41-queue-close`.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/716b4f9881debd210dbb04e4e43f939ffa0b3a4e/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/716b4f9881debd210dbb04e4e43f939ffa0b3a4e/tasks/writer/20261206-02-t1-release-done.md
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[sheet]: https://github.com/dowlingwong/Agent_paper_B/commit/6631a0b3808ebc65b7f5fceadb99e031232fe122
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/1ec3b8b9229b56cec67b3a3c8eb428e50e7e26a7/reports/20261206-41-exp3-r2-sealed.md
[qwen]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md
[p4]: https://github.com/dowlingwong/Agent_paper_B/blob/14c48b2165c0a7fd4a84c8dd1048d27c9747dc09/docs/r1/authorizations/trackp_p4_phase2_20261206.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/716b4f9881debd210dbb04e4e43f939ffa0b3a4e/tasks/compute/20261206-12-p4-phase2-launch.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
