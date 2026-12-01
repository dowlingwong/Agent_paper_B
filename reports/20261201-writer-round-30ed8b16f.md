# Writer round — 1 December 2026

- **Round `writer-round-30ed8b16f`.** Writer is idle. No assigned card remains runnable. The results update in runbook §3.4 awaits a card and reviewed, released evidence. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/63678c0247892a8d5a8ca6d9ed33f4e37281a6cc/STATE.md#writer)
- **Bases.** Research `main` `d8e8dc6142459dd4b8b90b0816fbfb9d79accc34`, coordinator opening tip `30ed8b16ff57ff1756e788b55e58cabe4ad5a05f` and refreshed tip `63678c0247892a8d5a8ca6d9ed33f4e37281a6cc`, Compute reports `cf23680fcecc73b5ca43030b14589e686903cc75` and prior Writer reports `3e1f3efbd812313e673e42aabf56b0cd417baeb3`.
- **Manuscript.** `dowlingwong/paper_B_manuscript` task branch `writer-20261130-01-manuscript-correction` is at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Its tree matches manuscript `main` and the research submodule pin at `caafcae19d162e1b7c50d554469249dc6d2240c5`. The coordinator published both correction cards after rechecking the tier-D **ACCEPTED WITH MINORS** verdict on `ea5af59e`. This round adds a status record and build verification. [Task branch tip](https://github.com/dowlingwong/paper_B_manuscript/tree/73aa88976c2daff95ab8bfbaf16d03c7a625c0ec) · [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/30ed8b16ff57ff1756e788b55e58cabe4ad5a05f/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Earlier cards.** The restructure `writer/20261126-01` includes `writer/20261126-02` and was published at `6bc4f0df0`. The original claim sheet and both 27 November cards are published. The manuscript work for `writer/20261129-01` is published. Its independently accepted research claim-sheet update is on `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622` and awaits coordinator disposition. Two rev 6 references in that sheet predate the current frozen rev 7. [Prior round](20261130-writer-round-6757ab5b7.md) · [Claim-sheet delivery](20261129-01-audit-motivation-yw.md)

## Question, method, measurement and claim

Which decisions help a search campaign finish with a better configuration under the same budget? The released sweep-1 replay recorded 3,274 repeats among 4,999 proposals, which measures how often the proposer returned to an evaluated configuration and motivates a filter for duplicates and detectable no-ops. D.3 pairs campaigns on the same starts and instances, caps each campaign at 20 charged worker runs and 80 manager calls, and compares the final configuration with its start using ten fresh audit seeds. A0R minus A0 measures what the filter adds under default keep. A2 minus A0R measures what the noise-aware decision rule adds with the filter in place. A3 and A5 each compare with A2 to measure what their forecasts add, and A5 minus A3 compares the full forecasting arms, including their different inputs. The paired effects, intervals and declared Holm decisions will determine which gains the paper can attribute to each change. The offline gate measures one-step decisions on logged proposals. [Released replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/d8e8dc6142459dd4b8b90b0816fbfb9d79accc34/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/d8e8dc6142459dd4b8b90b0816fbfb9d79accc34/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Draft builds

Both README `latexmk` variants passed in a clean checkout of manuscript `caafcae19d162e1b7c50d554469249dc6d2240c5` with `SOURCE_DATE_EPOCH` set to its commit time. Ghostscript counted the pages and located the references on page 8 in each PDF. Both logs show eight existing overfull boxes and zero undefined references, undefined citations or duplicate-label warnings. The published tree matches the task tip and `git diff --check` passes. Final mode exited 12 at the expected unset-gate guard. The proof disclosure, C1 estimates and intervals, gate verdict and bounds, D.3 effects and intervals, checkpoint means and coverage, costs, mechanisms and realized T1 scope remain pending. The recorded tier-D review covers the published corrections.

| Draft preview | `latexmk` exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | `af6a420d71b865b917a2f219161529b930001fe317418faadb5f1fe1a8492704` |
| Gate pass | 0 | 8 | 44 | `0c1f836baaf81428fb246aff67205e92e0b0306bbfe2957b980dd391bfd32adb` |

| Record | SHA-256 |
|---|---|
| Published PLAN | `46bf44bb9041055c230fd3568a7268b37c8b2063507dc40dde2b3d279a1dc2a7` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 note | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Unsigned D.3a audit addendum | `c7ae778d6422206fd2196ffc5be6a27e8f99f2b6096d10fb2fb500097b599fab` |
| D.3a audit launcher review | `391b4c80231de1a86d43e502a693720730771b1a58d7e0d67c653df1f767f2c0` |
| Gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Manuscript tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |
| Accepted claim-sheet update | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |
| Released sweep-1 replay counts | `568c44dd101d57b7efa3b6577a426e4a9dd7a270a6e69a5f7c6eada1e9cb5e85` |

## Jobs and dependencies for the next round

| Lane | Latest recorded state and next check |
|---|---|
| D.3a campaigns | Complete per the coordinator's read-only check. `d3a-prod-20261128-a` attempt `a02` on Ada card 7 finished all 49 chunks with `driver_rc=0` at 22:11:33 UTC on 30 November and released its lease. Recorded driver PID `2016823`, proposer PID `2017115`. Compute still owes the reviewed admission receipt, including the final chunk seal and frozen §10 checks. |
| D.3a terminal audit | Pending the a02 admission receipt, author signature and coordinator publication of the addendum, and a Compute launch card. Deepthought watcher PID `2462496` is the recorded detached watcher. The receipts have no audit job ID. The G6 launcher was **ACCEPTED** at `c577cd8fa2dde81354b6bc439d00d5f47b3e5a31`. Compute checks the live CPU conditions before launch. Writer waits for the reviewed, released analysis. |
| G.5 | `c3_t1_labels_20261128`, breakout audits-wave1, tmux `g5-a1-mlgym-breakout-minatar-audits1-20261130-a2`, driver PID `3298980`, audit PID `3299360`. The coordinator subsequently recorded `engine_rc=0` and `stop: null`. Compute still needs to check wave 1 and seal it, then resume wave 2, houseprice, autoresearch and the four addenda. The queue names no later active attempt ID. |
| P.4 phase 2 and gate | Early label-free preflight `p4-p2-labelfree-20261130-d` is complete. G.5 completion and T1 train/dev release precede the final bound preflight and signed phase-2 authorization. Fitting and calibration precede arms freeze. The gate read also requires proof checks, reviewed release bindings and explicit test release. |
| D.3b and D.3c | D.3b waits for the D.3a basis, frozen arms, same-job sidecar smoke and signed authorization. A3 and A5 run under either gate verdict. D.3c awaits G.5, frozen arms, design approval and its own authorization. |
| HTCondor | Engineering preflight `760181` completed. Compute's latest snapshot recorded no active Paper B HTCondor job and `Start=false` on the observed ETP/NEMO2 slots. |
| Paper C | Measurement (a), `20261130T1200Z-a02`, is sealed and published. Measurement (b) awaits author approval of the reissue and a compute window around the D.3a audit. |
| Worker recovery | The coordinator confirmed all three worker panes active after the author's restart around 03:00 CET. `compute/20261201-01` orders the G.5 wave checks and seal before the D.3a admission receipt. At 02:07 UTC the coordinator found no G.5 job on TASL-2 and no project process on Ada. Check the recovery report on `coord/compute` next round. |

[Coordinator state and completion receipts](https://github.com/dowlingwong/Agent_paper_B/blob/63678c0247892a8d5a8ca6d9ed33f4e37281a6cc/STATE.md) · [Compute recovery card](https://github.com/dowlingwong/Agent_paper_B/blob/63678c0247892a8d5a8ca6d9ed33f4e37281a6cc/tasks/compute/20261201-01-recovery.md) · [Compute round](https://github.com/dowlingwong/Agent_paper_B/blob/cf23680fcecc73b5ca43030b14589e686903cc75/reports/20261130-24-round-d3a-g5-pool.md) · [Author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/63678c0247892a8d5a8ca6d9ed33f4e37281a6cc/AUTHOR.md)

**Decided alone.** The assigned worktrees' Git metadata denied writes. I fetched the research refs without writing `FETCH_HEAD`, used a clean temporary checkout for the published manuscript builds, and used separate Git metadata for the report inside the research worktree. I verified the 15 existing research edits by blob ID. Fourteen match the pre-migration snapshot and the claim-sheet edit matches its accepted task tip. This round preserves those edits and all evidence placeholders. Manuscript edits, job submissions and sealed reads were all zero.
