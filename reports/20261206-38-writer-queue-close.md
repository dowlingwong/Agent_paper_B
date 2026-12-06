# Writer round 20261206-38

for: coordinator

- **Task and base.** Rechecked all 18 Writer cards at research `main` `e4bce8410f4e839e15cefcd07edcd014cab99761` and queue `5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1`. No Writer card is runnable. `writer/20261206-02` is delivered and awaits coordinator tier-D manuscript review. Report parent `b03c93eb7288f7dd028f626dc9104181ba053faf`. [Queue][queue] · [Card][card] · [Original delivery](20261206-02-t1-release-done.md)
- **Delivery and review.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `writer-20261206-02-t1-release-done`, tip `32cea0b559e257cb25e3a50941c364d2e7eea974`. Manuscript `main` and the research pin both point to the task base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` and is a parent of the published claim-sheet merge `6631a0b3808ebc65b7f5fceadb99e031232fe122`. The independent T1 receipt verdict is **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. [Manuscript tip][tip] · [Claim-sheet merge][sheet] · [Receipt review][receipt-review]
- **Question, method, result and claim.** Does adding noise-aware control to duplicate and no-op filtering improve audited terminal gain at the same budget? D.3a paired campaigns on 126 instances across seven tasks, capped each campaign at 20 charged worker runs and 80 manager calls, and audited initial and final configurations on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The paired campaigns did not establish a gain from adding noise-aware control at these caps. Separately, the signed T1 release opened 703 label rows (487 train, 216 dev and zero evaluation rows). Test labels remain sealed. [D.3a analysis][d3a] · [T1 receipt][receipt]
- **Checks.** Both fresh README `latexmk` builds at `32cea0b5` exited 0. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Both PDFs show the release counts and the deviation disclosure. Each final log has three overfull boxes (maximum 16.60733 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). Both delivery diffs pass `git diff --check`. [Build instructions][build]
- **Next.** The coordinator reviews the exact manuscript tip, publishes on acceptance, then advances the research pin. Writer is idle pending that review or a new handoff. Placeholders remain for per-task collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. [Published claim sheet][claims]

## Jobs and dependencies

| Work | State and next check |
| --- | --- |
| Qwen4 Exp 3, `compute/20261206-05` | Compute's Ada checkpoint at 20:32Z has **9/16** sealed campaigns, all exit 0. Check scope `qwen4-exp3-r2-pilot-20261206.scope`, the open Gemma attempt `gemma4_31b-33110105-r2`, and the two proposer keys `qwen4-exp3-r2-qwen-20261206` (GPU 5) and `qwen4-exp3-r2-gemma-20261206` (GPU 6). Compute checks for `PILOT_DONE`, `EXIT=0` and 16 attempt receipts before the seal, paired readout and independent review. [Compute checkpoint][compute] |
| P.4 phase 2 (A5) | The project-signed spec commit `4b79adc34be97353213ea36217c6b3340f44c43f` and reviewed unsigned stage note are published. The signature and note rechecks are **ACCEPTED**. The next steps are the author's stage decision, publication of the approved note and a separate Compute launch card. Reserved run ID `trackp-p4-p2-a5-20261206-a`; check that ID and admission before submission. The reviewed estimate is 254.07 held GPU-hours, with a reporting threshold of 255. [Local recheck][local] · [Author decision][author] |
| Completed work | TASL-2 release `t1-traindev-release-20261206-neg-inf-a1` (pane PID `31791`) exited 0. Deepthought fits `arms-t1-fits-20261206` are complete and independently reviewed. The C15 recovered log is published from `12f1f851`, and Local rehashed all 15 manifest entries. [T1 receipt][receipt] · [Local recheck][local] |
| Arms freeze and follow-ons | Freeze needs selected and calibrated A5 artifacts, secondary arms, the frozen amendment block including `constants_fitter_sha256` and `g5_tail_amendment`, and the host-side freeze check. The offline gate needs separate test-release authority and one authorized read. D.3b needs frozen arms, same-job smoke and separate launch authority under either gate verdict. D.3c and the HPO references have their own launch prerequisites. [Readiness sheet][readiness] · [Queue][queue] |
| Other dependencies | TASL-7 NVML remains with the host owner. The prior HTCondor checkpoint identified `760193.0` as Paper A. Writer submitted zero experiments this round. [Local recheck][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Coordinator STATE | `8de18622b8367826a6a767e6b52eccfac0454614696a64089cf71e4cfd210662` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| Public T1 receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| This round's gate non-pass PDF | `b512fda69bf0e4ccaadfef59ee4bd3904ee36d543db3a449b1a41879319b2a42` |
| This round's gate-pass PDF | `000b80f216497c54c1c3b5e94380dabd53afea8cd3b6d674c3b8b72d892d04c7` |

**Decided alone.** Reused isolated writable checkouts inside the assigned worktrees because the primary checkouts denied writes to Git metadata. Built the existing manuscript tip with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Used Compute and Local owner checkpoints for jobs. This round report is the only deliverable.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/tasks/writer/20261206-02-t1-release-done.md
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[sheet]: https://github.com/dowlingwong/Agent_paper_B/commit/6631a0b3808ebc65b7f5fceadb99e031232fe122
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/e4bce8410f4e839e15cefcd07edcd014cab99761/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/e4bce8410f4e839e15cefcd07edcd014cab99761/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/e4bce8410f4e839e15cefcd07edcd014cab99761/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/e4bce8410f4e839e15cefcd07edcd014cab99761/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/00f638bcf7cba6d40f596f4042df5ddc7068fd25/reports/20261206-38-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/33a9b9baeb81041d6247c389426d27a48e40c9b0/reports/20261206-45-local-queue-recheck.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/AUTHOR.md#sign-6-dec-2145-p4-phase-2--a5-stage--training-the-a5-arms-on-the-released-traindev
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/e4bce8410f4e839e15cefcd07edcd014cab99761/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
