# Writer round 20261206-37

for: coordinator

- **Task and base.** Rechecked `writer/20261206-02` and all 18 Writer cards at research `main` `623d34c703088bec6d92d233f013de16d3954d9d` and coordinator tip `e72a960edd22f4e6bcff1617b5100d199d997231`. The queue update affects Compute cards and the status log. No Writer card is runnable. Report parent `b7c7a38229822c64bb6cb49a796ec55f086e1972`. [Queue][queue] · [Card][card] · [Original delivery](20261206-02-t1-release-done.md)
- **Delivery and review.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `writer-20261206-02-t1-release-done`, exact tip `32cea0b559e257cb25e3a50941c364d2e7eea974`. Coordinator tier-D review is pending. The manuscript `main` and research pin both point to the base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` and is on published research `main` through the tier-D claim-sheet merge `6631a0b3808ebc65b7f5fceadb99e031232fe122`. [Manuscript tip][tip] · [Published claim sheet][sheet]
- **Question, method, result and claim.** Does noise-aware control improve audited terminal gain when added to duplicate and no-op filtering at the same budget? D.3a paired campaigns on 126 instances over seven tasks, capped each at 20 charged worker runs and 80 manager calls, and audited initial and final configurations on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The paired campaigns did not establish a gain from adding noise-aware control at these caps. Separately, the signed T1 release opened 703 label rows (487 train, 216 dev, zero evaluation rows). Test labels remain sealed. The receipt was **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. [D.3a analysis][d3a] · [T1 receipt][receipt] · [Receipt review][receipt-review]
- **Checks.** Fresh README `latexmk` builds at `32cea0b5` exited 0 in both modes. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Both PDFs contain the release disclosure. Each final log has three overfull boxes (maximum 16.60733 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` stopped at the unset gate-outcome guard (exit 12). Both delivery diffs pass `git diff --check`. [Build instructions][build]
- **Next.** The coordinator reviews the exact manuscript tip and can publish it and advance `papers/manuscript` on acceptance. Writer is idle pending that review or a new handoff. Placeholders remain for per-task collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. [Claim sheet][sheet]


## Post-delivery fetch

Research `main` advanced to `e4bce8410f4e839e15cefcd07edcd014cab99761` and the coordinator queue to `5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1` (STATE SHA-256 `8de18622b8367826a6a767e6b52eccfac0454614696a64089cf71e4cfd210662`). The coordinator merged the project-signed P.4 spec, the unsigned stage draft and the recovered C15 log. The merge records 12 targeted passes and four torch skips. The published spec, draft and log match their hashes below. The author approval for `trackp-p4-p2-a5-20261206-a` is now the open stage decision. The Writer cards, PLAN, runbook, manuscript `main` and pin are unchanged at this fetch. Tier-D review of `32cea0b5` is still pending and no Writer card is runnable. [Publication][publication] · [Latest queue][latest-queue] · [Author decision][author]

## Recorded jobs and dependencies at the initial fetch

| Work | Status and next check |
| --- | --- |
| Qwen4 Exp 3, `compute/20261206-05` | Running on Ada at the 20:01Z owner checkpoint. **8/16** completed (4/8 per arm), all exit 0. Check `qwen4-exp3-r2-pilot-20261206.scope`, Qwen root `33110105`, and proposer keys `qwen4-exp3-r2-qwen-20261206` (GPU 5) and `qwen4-exp3-r2-gemma-20261206` (GPU 6). Compute owns the final seal and review. [Compute checkpoint][compute] |
| P.4 phase 2 (A5) | TASL-2 signing is complete. `p4-phase2-project-signed-20261206` is at `4b79adc34be97353213ea36217c6b3340f44c43f`. Final stage draft and independent signature recheck **ACCEPTED** at `f8583d80b7a595871be80cf0d9c81b264846475a`; Local delivery `local-20261206-14-p4-phase2-authorization-minors` is at `ec55a0278d2e5ca80721fcb3330dafcb3c522ee4`. Coordinator publication checks, author stage approval and a separate Compute card precede launch. Check reserved run ID `trackp-p4-p2-a5-20261206-a` and admission before any submission. [Local delivery][local] |
| C15 MINOR-1 | Compute recovered the original `synthetic-lane.log`. All 15 manifest entries verify at `compute-20261206-06-c15-neg-inf-logfix` tip `12f1f85181788156813c8546797278305a924c49`. A delta recheck is pending. [Compute checkpoint][compute] |
| Completed T1 work | TASL-2 `t1-traindev-release-20261206-neg-inf-a1` (pane PID `31791`) exited 0. Deepthought `arms-t1-fits-20261206` is complete and independently **ACCEPTED WITH MINORS** at `1395ae6a753b84204706b7303ff2d164dd9834ca`. [Receipt][receipt] · [Fit addendum][fits] |
| Arms freeze, gate and D.3b | Freeze needs selected and calibrated A5 artifacts, secondary-arm bindings, the frozen amendment block including `constants_fitter_sha256` and `g5_tail_amendment`, and the host-side `arms_freeze check`. The gate needs separate test-release authority and the single authorized read. D.3b needs frozen arms, same-job smoke and separate launch authority under either gate verdict. [Readiness sheet][readiness] |
| Other dependencies | TASL-7 NVML remains with the host owner. The prior HTCondor checkpoint identified `760193.0` as Paper A. Writer submitted zero experiments. [Previous Writer round](20261206-36-writer-queue-close.md) |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Coordinator STATE | `d0bf85b65b1fa3202b0fd60afca29dc0acd26b17c0b04ca0ba67274aa14e159a` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| D.3a published analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| P.4 phase 2 exact launch spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Final unsigned P.4 stage note, from Local delivery | `567fbc7970d74102c2954699310bce0860671f45ae3222e8832d9ef869fac4b7` |
| C15 recovered log, from Compute checkpoint | `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206` |
| This round's gate non-pass PDF | `2dceedc4e1df86eed2994ba52c0e358bc78b52a2863c9c158de2a08add62eeaa` |
| This round's gate-pass PDF | `b041179b564347400256d0a7c95988852a19864d4612f446655ee022c0eca854` |

**Decided alone.** Used isolated writable Git checkouts inside the assigned worktrees after the research worktree denied writes to `FETCH_HEAD`. Preserved the existing edits and built the exact delivery tip with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed owner checkpoints. This report is delivered on `writer-report-20261206-37-queue-close` and `coord/writer`.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e72a960edd22f4e6bcff1617b5100d199d997231/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/e72a960edd22f4e6bcff1617b5100d199d997231/tasks/writer/20261206-02-t1-release-done.md
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/df2213fcfb3777ecfa8b10280e029b33dadd3cd1/reports/20261206-37-p4-sign-and-c15-logfix.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/5d097e9acda839e1eb894583d659f5dd2ece1310/reports/20261206-44-p4-phase2-signed-spec-note-and-round-close.md
[fits]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reports/arms_t1_20261206/ADDENDUM.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[publication]: https://github.com/dowlingwong/Agent_paper_B/commit/e4bce8410f4e839e15cefcd07edcd014cab99761
[latest-queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/AUTHOR.md#sign-6-dec-2145-p4-phase-2--a5-stage--training-the-a5-arms-on-the-released-traindev
