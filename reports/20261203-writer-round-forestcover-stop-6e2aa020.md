# Writer round after the Forest Cover timing STOP

- **Task and base.** Writer verification round for `compute/20261203-04`, following the published `local/20261203-02` manuscript handoff. Research `main` was `6e2aa020ce5bff133695f36609474f1962dfa7a3`, coordinator queue `74e590d9001d089e695a14cd7b02a2949f863c37`, and report base `98b76d4bcfdb8343d1ac56c9fe3c2fb996ebfa6e`. The 16 Writer cards have prior deliveries or published outcomes. No new Writer card is ready. This file is the tip commit of `writer-report-20261203-forestcover-stop-6e2aa020`. [Queue][queue] · [Previous Writer report][previous]
- **STOP and verdict.** Forest Cover's only `campaigns-wave1/attempt-1` exceeded the declared median runtime basis and stopped at 16:22:40 UTC. The attempt, node and proposer are sealed, and the leases were released. No audits ran and this attempt yields no label table. Forest Cover is a separate descriptive 1GC task under R1-G5-S9. The independent STOP review was **ACCEPTED**, with F1–F3 applied at `7c6b5657b` in merge `0e3073630`. The author still owns the disposition. [STOP record][stop] · [Independent review][stop-review] · [Author decision][author]
- **Manuscript and review.** Rebuilt `https://github.com/dowlingwong/paper_B_manuscript` at published `main` commit `edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1`, which matches the research `papers/manuscript` pin. The latest manuscript delivery was `writer-20261203-t1-stop-disclosures` at `f0b5481b718200f2ade569016326bbe164773b0d` with coordinator tier-D clearance. There are no manuscript edits in this verification round. Both README `latexmk` builds passed. The gate non-pass preview has **46 pages**, the gate-pass preview has **44 pages**, and references start on page 8 in both. Inspected the deviations table on pages 37 and 36 respectively. The Forest Cover entry is still conditional on page 18 of both previews. Each log has three existing overfull boxes (maximum 16.61 pt), with zero overlarge floats or unresolved references or citations. `FinalPaper` exited 12 with `Gate-outcome switch not set`. `git diff --check` passed. [Manuscript][manuscript] · [Build instructions][build] · [Published handoff][handoff]
- **Question, method, result and claim.** Does the noise-aware index policy improve the final configuration at a matched budget when both policies filter proposals? D.3a paired campaigns on 126 instances across seven tasks, capped each campaign at 20 charged worker runs and 80 manager calls, and audited each final configuration against its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. D.3a showed no demonstrated A2 gain at these caps. The Forest Cover STOP concerns the evidence available for later T1 reporting. [Frozen design][design] · [Released D.3a analysis][analysis]
- **Recorded jobs.** The published seals supersede the two running snapshots in Compute round 20. Forest Cover `c3_t1_labels_20261128_addendum_4`, `campaigns-wave1/attempt-1`, closed its TASL-2 runner PID `2027032` and TASL-7 proposer PID `3736190` / server PID `3736340`. Paper C E2 `20261201T1430Z-a03`, journal `e2-a03-runner-20261203`, deepthought2 runner PID `3819634` / watcher PID `3817855`, exited successfully at 16:20:41 UTC and sealed all 60 roots. Local delivered the readout memo with independent tier-E acceptance, pending coordinator publication at this snapshot. Neither tracked attempt is active. The last pool snapshot recorded zero Paper B HTCondor jobs at 15:49:55 UTC. [Compute round 20][compute] · [E2 completion][e2] · [Local handoff][local]

## Pending work

- **Writer idle.** Check for the signed Forest Cover disposition and a Writer handoff for the deviations table, scope wording and claim sheet. Keep the realised T1 label and gate populations, Forest Cover, C1, offline gate, D.3b, A6, D.3c and reference-proposer results pending in the published files. The changed theory statements still need their proof-policy record. [Claim sheet][claims] · [PLAN §10][plan]
- **T1 release blocked.** Seven sealed original nodes plus Titanic form the eligible primary roster. `local/20261130-10` needs the Forest Cover disposition and applicable seal bindings, accepted P11 C15 assembly and release coverage, the frozen tails amendment and exact-package tier-E review before the author's release decision. Compute's reviewed train/dev receipt unlocks A3 and P.4 phase 2 for A5, then arms freeze. The offline gate has its own release. D.3b needs arms freeze, same-job smoke and separate launch authority under either gate outcome. [Release checklist][checklist] · [Author decision][author]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `fc295214a8b0622e1b082478f277c1c3846d828000aec75a9e3a3f22a818ef4b` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published claim sheet | `b02bc7b3bf97408d568058e583f04b0dc4b9555c2de8bccadb6ce4342656d2c7` |
| Forest Cover signed addendum | `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` |
| Forest Cover spec | `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` |
| Forest Cover published STOP record | `b56049efcc3929eaac13d42a80f06cd2f46d9b0a87126e24e62ef0aecc3f073c` |
| Forest Cover independent review | `d1f96718e7e5f39029cd697ea93b3d7451e4a44a84558b5a49534f318527a36c` |
| Forest Cover attempt seal receipt | `0a37a110797eee2831175e96875f9d5f86e9f6ea18dc32e00f5800847d00edbe` |
| Forest Cover node seal receipt | `2d38e782f7a86447eabb554fc3812746dc3df102cc2ed103d7d12472e1ff118c` |
| Forest Cover proposer seal receipt | `f953638eb2710e31c9e51532c48fc0f81645f61c2b85f83b5c5458e41f1d769d` |
| Gate non-pass preview built this round | `09909b6c49e214db9970dd53c8c2db5385f839692a5ad6fee13b1e79cbb350ef` |
| Gate-pass preview built this round | `43f913e3f6283a80a0df4d33e3475010275c9538fb704109bec70993d99f22e6` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because the research worktree's shared `FETCH_HEAD` rejected writes. The assigned worktrees' existing edits were preserved. Used Ghostscript to render the deviations pages and pypdf to verify counts and text. Checked job closures against published execution metadata. No sealed payload read and no experiment submitted.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/74e590d9001d089e695a14cd7b02a2949f863c37/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/74e590d9001d089e695a14cd7b02a2949f863c37/AUTHOR.md#decision-needed-3-dec-1755-g5-addendum-4-forest-cover--timing-stop-the-last-g5-node
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/98b76d4bcfdb8343d1ac56c9fe3c2fb996ebfa6e/reports/20261203-writer-round-compute-0dd932d5.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/reports/g5_addendum_4_forestcover_stop_20261203/RECORD.md
[stop-review]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/reviews/G5_ADDENDUM_4_FORESTCOVER_STOP_REVIEW_20261203.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1/README.md
[handoff]: https://github.com/dowlingwong/Agent_paper_B/commit/2946073aeb3a884d04cf0c72c4b614f217ec624d
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/0dd932d5dfc2dbbf08cd3e964a3111b68c133273/reports/20261203-20-round.md
[e2]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/reports/e2_a03_result_20261203/RECORD.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/93b4cc3f25d9fbf88d8aade8fe70aef8c3d1cf28/reports/20261203-23-paperc-e2-a03-readout.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/PLAN.md#10-open-decisions
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
