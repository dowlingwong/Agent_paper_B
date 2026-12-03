# Writer round with Compute checkpoint 26

- **Task and base.** No runnable Writer card or new Writer STOP. The 16 cards are accounted for through the existing deliveries, and the T1 disclosure handoff under `local/20261203-02` is published. Research base `cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e`, queue `51628a060c9444e54ce050495acb1ef92c1d80d8`, report base `8389239f61ef47b8bdd7de80ae2c6b79bd0a872e`. The commit adding this report is the tip of `writer-report-20261203-compute-26-635b27a7`. [Queue][queue] · [Previous round][previous]
- **Manuscript verification.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1`, matching `papers/manuscript`. Both README `latexmk` builds passed. The non-pass preview has **46 pages**, the pass preview **44 pages**, and references start on page 8 in both. Each log has three existing overfull boxes (maximum 16.61 pt) and zero undefined references or citations, multiply defined labels, or oversized floats. `FinalPaper` stopped at the unset gate-outcome guard (exit 12). `git diff --check` passed. The coordinator's prior Tier D review covers the published revision. This round has no manuscript change requiring review. [Manuscript][manuscript] · [Research pin][pin] · [Publication record][queue]
- **Question, method, result and claim.** At the same budget, does the A2 controller improve the final configuration over the default loop A0? D.3a paired campaigns on 126 instances across seven tasks, capped each campaign at 20 charged worker runs and 80 manager calls, and measured the final configuration's gain over its own start on ten fresh seeds. A2 minus A0 was −0.040 task-noise units (unadjusted 95% t interval [−0.183, +0.103]). Holm rejected zero of eight declared contrasts. D.3a did not demonstrate an A2 gain at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Idle and running elsewhere.** Compute's 19:56–19:57 UTC check found zero active Paper B or C evidence jobs and zero Paper B HTCondor requests. The D.3a watcher PID `2462496` is idle with its exact `GO` file absent. Paper A route smoke `760193.0` is held. G.5 Forest Cover `campaigns-wave1/attempt-1` is sealed after the timing STOP. Paper C E2 a03 is sealed at 60 roots under journal key `e2-a03-runner-20261203`. The journal has zero dangling intents or duplicate submission keys. [Compute checkpoint 26][compute]
- **Blocked and next.** The published C15 rehearsal spec has an independent Tier E **ACCEPTED** verdict at `fa155bef77802204772a9bb3f8831d93eba9a6eb`. Compute confirmed the staged package still needs the exact `R1-G5-P11-C15-REHEARSAL` author row and execution card. The metadata lane also needs the Forest Cover disposition, which is the next manuscript disclosure dependency. The T1 release waits on accepted C15 execution coverage, the frozen tails amendment, exact-package review, signed `R1-T1-LABELS-UNSEAL`, and a train/dev receipt. The realised T1 label/gate rosters, C1, offline gate, D.3b, A6, D.3c and reference-proposer results remain pending under their separate release conditions. Paper C A/A restore waits on the author's reference-scope decision. [Author decisions][author] · [Release checklist][release] · [Claim sheet][claims] · [C15 review][review]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `fc295214a8b0622e1b082478f277c1c3846d828000aec75a9e3a3f22a818ef4b` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published C15 specification | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| C15 Tier E review | `bac8ab833e105c65f141e7d9bb173d2e081387d302ee6388cfa7c5715a38cd3c` |
| Non-pass build PDF | `0edfc8145acade04674d9c9eb80608ee76d67842a568a5cef15ef7dbad45798b` |
| Pass build PDF | `25e87cac4fd46b7638e1a6e45b3a719afda9850cacc126782be525664beb1b47` |

**Decided alone.** Used isolated checkouts inside the assigned worktrees because their Git metadata refused the fetch write. Preserved the existing edits to the pre-migration research files and used Compute's read-only operational record for job status. Zero job submissions or sealed payload reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/51628a060c9444e54ce050495acb1ef92c1d80d8/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/51628a060c9444e54ce050495acb1ef92c1d80d8/AUTHOR.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/8389239f61ef47b8bdd7de80ae2c6b79bd0a872e/reports/20261203-writer-round-c15-publication-cdeb0bcb.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/635b27a7ae7c626b2104578ed66522d78cdfd0bc/reports/20261203-26-round.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/reviews/G5_P11_C15_REHEARSAL_SPEC_REVIEW_20261203.md
