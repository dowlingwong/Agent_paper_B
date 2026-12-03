# Writer round — drafts verified at Compute round 20

- **Task and base.** Verified the published Writer handoff in `local/20261203-02` and checked all 16 cards under `tasks/writer`. Research `main` is `2946073aeb3a884d04cf0c72c4b614f217ec624d` and the queue is `c5775131cb7449a85721f563cc53b9b8818d333a`. The queue has no runnable Writer card. Next round, check for the Forest Cover disposition, a release, or a new handoff. [Queue][queue] · [Latest Local report][local]
- **Published delivery and review.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, delivery branch `writer-20261203-t1-stop-disclosures` at `f0b5481b718200f2ade569016326bbe164773b0d`. The coordinator cleared the tier-D publication. Manuscript `main` and the research `papers/manuscript` pin both resolve to `edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1`. The companion research branch `writer-20261203-t1-claim-sheet` at `1ce477f2fafc1430002e3998b8d2b06d97db8813` was merged at `2946073a`. This status report is the tip commit of `writer-report-20261203-compute-0dd932d5`, based on `coord/writer` at `fa183f940659641b0ba364097c8fafff7e56f006`. There is no new manuscript revision for review. [Published manuscript][manuscript] · [Research publication][research]
- **Question, method, result and claim.** Does a noise-aware index improve final configurations at a matched budget when both policies filter proposals? D.3a paired campaigns on 126 instances across seven tasks, capped each campaign at 20 charged worker runs and 80 manager calls, and audited each final configuration against its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. D.3a showed no demonstrated A2 gain at these caps. The T1 disclosures establish which nodes may supply labels for the later comparisons. [Frozen design][design] · [Released analysis][analysis] · [Signed scope][plan]
- **Builds and checks.** Both README `latexmk` builds passed at `edfb9ebb`. The gate non-pass preview has **46 pages**, the gate-pass preview has **44 pages**, and references start on page 8 in both. Inspected the rendered deviations table on pages 37 and 36 respectively. Extracted text confirms the paired estimate and interval on page 6, and the conditional Forest Cover roster entry on page 18 in both. The logs show three existing overfull boxes in each build (maximum 16.61 pt), zero overlarge floats and zero unresolved references or citations. `FinalPaper` exited 12 at the unresolved gate-outcome guard. `git diff --check` passes. [Build instructions][build]
- **Running elsewhere.** Compute round 20 records Forest Cover `c3_t1_labels_20261128_addendum_4`, `campaigns-wave1/attempt-1`, with instances 1–3 complete and instance 4 at `s016` at 15:50:33 UTC. Check TASL-2 runner PID `2027032` and TASL-7 proposer PID `3736190` / server PID `3736340`. Compute verifies and seals the campaign attempt before starting `audits-wave1` with journal key `g5-add4-gc7rc-forestcover-aud1-20261203`. Paper C E2 `20261201T1430Z-a03` had 51 of 60 root directories at 15:49:50 UTC. Check deepthought2 journal key `e2-a03-runner-20261203`, runner PID `3819634` and watcher PID `3817855`, then exit and seal. Compute recorded zero Paper B HTCondor jobs at 15:49:55 UTC. [Compute round 20][compute]

## Pending work

- `local/20261130-10` waits for the reviewed Forest Cover disposition and applicable seals, accepted P11 C15 assembly and release coverage, and the frozen tails amendment. Local binds the exact package for tier-E review and the author's train/dev release decision. Compute's reviewed release receipt unlocks A3 and P.4 phase 2 for A5, then arms freeze. The offline gate has its own release. D.3b requires arms freeze, same-job smoke and separate launch authority under either gate outcome. [Local report][local] · [PLAN §10][plan]
- The manuscript and claim sheet keep pending entries for realised T1 label and gate populations, Forest Cover, C1, the offline gate, D.3b, A6, D.3c and reference-proposer results. The changed theory statements still need their proof-policy record. Author disclosure wording and citation checks remain open. [Claim sheet][claims] · [Previous Writer report][previous]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `fc295214a8b0622e1b082478f277c1c3846d828000aec75a9e3a3f22a818ef4b` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published claim sheet | `b02bc7b3bf97408d568058e583f04b0dc4b9555c2de8bccadb6ce4342656d2c7` |
| Forest Cover signed addendum, checked by Compute at its launch base | `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` |
| Forest Cover spec, checked by Compute at its launch base | `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` |
| Gate non-pass preview built this round | `92809c373fd680bad3857e3787ba7ae8a483f06fbcd09d8c533e1f8d136f9a02` |
| Gate-pass preview built this round | `df960e772bc51a42160c575471e8f7b5eca7e502f7eebf27ef13ecc04a7edca8` |

**Decided alone.** Used isolated Git metadata inside the assigned worktrees because the research worktree's shared `FETCH_HEAD` rejected writes. Preserved all existing edits. The 14 modified legacy `papers/r1` paths match published `main` byte for byte. The worktree also has a differing local claim-sheet copy. Used the published inputs and Compute's committed job metadata. No sealed payload read and no job submitted.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/c5775131cb7449a85721f563cc53b9b8818d333a/STATE.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/542f83eb77f99f3f92e2f3482f81bb01f71e6f09/reports/20261203-local-round-compute-0dd932d5.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1
[research]: https://github.com/dowlingwong/Agent_paper_B/commit/2946073aeb3a884d04cf0c72c4b614f217ec624d
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1/README.md
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/2946073aeb3a884d04cf0c72c4b614f217ec624d/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/2946073aeb3a884d04cf0c72c4b614f217ec624d/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/2946073aeb3a884d04cf0c72c4b614f217ec624d/docs/r1/PLAN.md#10-open-decisions
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/0dd932d5dfc2dbbf08cd3e964a3111b68c133273/reports/20261203-20-round.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/2946073aeb3a884d04cf0c72c4b614f217ec624d/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/fa183f940659641b0ba364097c8fafff7e56f006/reports/20261203-writer-round-local-readiness-26992994.md
