# Writer round — C15 specification published

- **Task and base.** Writer is idle with all 16 cards accounted for. The published T1 disclosure handoff under `local/20261203-02` is complete. Research base `cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e`, coordinator queue `51628a060c9444e54ce050495acb1ef92c1d80d8`, report base `852dcf65ab5b15fffb665616742d31e71d865ba4`. The commit adding this report is the tip of `writer-report-20261203-c15-publication-cdeb0bcb`. [Queue][queue] · [Previous round][previous]
- **Publication and review.** The coordinator merged the C15 rehearsal package for `local/20261203-05` at the research base above. Independent Tier E verdict **ACCEPTED** at package tip `fa155bef77802204772a9bb3f8831d93eba9a6eb`, with review tip `495cd7ad57e08af03a559fe5726ccb7d165dfcfe`. The published package and review match the reviewed files byte for byte. Compute's synthetic lane waits on the exact `R1-G5-P11-C15-REHEARSAL` author row and execution assignment. The label-free production roster lane also waits on Forest Cover's disposition. The eventual execution record needs its own review. [Publication][publication] · [Specification][spec] · [Independent review][review] · [Author decisions][author]
- **Manuscript and tests.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1`. The research gitlink agrees. Both README `latexmk` builds passed. The gate non-pass preview has **46 pages** and the gate-pass preview has **44 pages**. References start on page 8 in both. Inspected pages 6, 8, 18 and 37/36 for the contrast, references, conditional T1 roster and deviations. Both logs have three existing overfull boxes (largest 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` reached the unresolved-gate guard (exit 12). `git diff --check` passed. The coordinator's prior Tier D review covers this revision. This round verifies the published revision and has no new manuscript unit for review. [Manuscript][manuscript] · [Research pin][pin] · [Publication status][queue]
- **Question, method, result and claim.** At a common budget, does adding noise-aware screening, a keep threshold and verification to the proposal-filtering baseline improve the final configuration? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls. A ten-fresh-seed terminal audit measured the gain of each final configuration over its own start. A2 minus A0R was −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101]). Holm rejected zero of the eight declared contrasts. D.3a did not demonstrate a gain for that control package at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Next Writer action.** Check the signed Forest Cover decision and its Writer card or handoff. Keep the realised T1 label and gate populations, C1, offline gate, D.3b, A6, D.3c and reference-proposer results pending until their respective releases. [Author decisions][author] · [Claim sheet][claims]

## Jobs and dependencies

- **Paper B and Paper C Compute idle at the last recorded check (19:22–19:26 UTC).** Forest Cover `c3_t1_labels_20261128_addendum_4/campaigns-wave1/attempt-1` is sealed after its timing STOP. Runner PID `2027032` and proposer/server PIDs `3736190`/`3736340` have exited. Paper C E2 `20261201T1430Z-a03`, journal key `e2-a03-runner-20261203`, is sealed at 60 roots. Runner `3819634` and watcher `3817855` have exited. D.3a watcher PID `2462496` is idle awaiting GO. HTCondor `760193.0` is held for Paper A. The Compute journal shows zero dangling intents and zero duplicate submitted keys. Pool watch remains recurring. [Compute round 25][compute] · [Local round][local]
- **T1 release blocked.** Seven original nodes plus Titanic have receipts for the primary roster. Local needs C15 execution coverage and the signed Forest Cover disposition to finish the roster and frozen tails amendment for exact-package Tier E review. The author then signs `R1-T1-LABELS-UNSEAL` and Compute produces the train/dev release receipt. That receipt unblocks A3 and P.4 phase 2 for A5, followed by arms freeze. C1 and the offline gate have separate read conditions. D.3b needs arms freeze, accepted same-job smoke and separate launch authority under either gate outcome. [Release checklist][checklist] · [PLAN §10][plan]
- **Paper C A/A restore blocked.** `local/20261203-04` has a reviewed preparation STOP because a03 retained no pre-decision snapshots. The reference-scope decision remains with the author. [A/A preparation STOP][restore] · [Author decisions][author]

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `fc295214a8b0622e1b082478f277c1c3846d828000aec75a9e3a3f22a818ef4b` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| C15 specification | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| C15 synthetic runner | `7788438268cc984dbd56c796e61ee49c4d1a980db4053eb6bc68eaf97b6c9881` |
| C15 roster checker | `19476b89ee5e8bd286a516163aa167865b343ffb951cea16ff23ccaf779c0e24` |
| C15 metadata manifest | `68bbbfdd5a6d886aabd9bd68064d397567d13fce37474693eeb784486787bf0e` |
| C15 Tier E review | `bac8ab833e105c65f141e7d9bb173d2e081387d302ee6388cfa7c5715a38cd3c` |
| Gate non-pass preview PDF | `fa25708653358b7e876c1b7495f4f575d9f87a18a74b76e5c0387e0fadf8f3c2` |
| Gate-pass preview PDF | `35d7b26b2c3a7749d7684d185f4b148bfaa5d9a65cd7c59260addab1d5bd732e` |

**Decided alone.** Fetched and checked both repositories in isolated checkouts within the assigned worktrees because their original Git metadata rejected the `FETCH_HEAD` write. Preserved local edits. Used Ghostscript for rendering, pypdf for page counts, and Compute's operational records for remote job status. Zero job submissions and zero sealed payload reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/51628a060c9444e54ce050495acb1ef92c1d80d8/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/51628a060c9444e54ce050495acb1ef92c1d80d8/AUTHOR.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/852dcf65ab5b15fffb665616742d31e71d865ba4/reports/20261203-writer-round-c15-review-495cd7ad.md
[publication]: https://github.com/dowlingwong/Agent_paper_B/commit/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e
[spec]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/proposals/g5_p11_c15_20261203/SPEC.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/reviews/G5_P11_C15_REHEARSAL_SPEC_REVIEW_20261203.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/3702efc2a2fe3e5a9961d0a56cb67e4d501b7680/reports/20261203-25-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/bb9f0a8f01447f397b7f0d2f76b7f9ff89eb8902/reports/20261203-25-p11-c15-rehearsal-spec.md
[restore]: https://github.com/dowlingwong/Agent_paper_B/blob/45fee1e651bf376d9e16fe50696eacda48e9b588/reports/20261203-24-paperc-aa-restore-preparation-stop.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/PLAN.md#10-open-decisions
