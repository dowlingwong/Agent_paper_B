# Writer round — C15 specification review and draft verification

- **Task and base.** Writer is idle with all 16 cards accounted for, including `writer/20261126-02` in the `writer/20261126-01` delivery. The subsequent T1 disclosure handoff under `local/20261203-02` is published. Research base `247a59b728a681a89a6d8f4361f7a922ec0b818c`, queue `2b4475a23f4c0d940f3b89a98054386e65a33947`, report base `d077397fe02cb3b79c12c0d0073cc9ec36524c0a`. The commit adding this report is the tip of `writer-report-20261203-c15-review-495cd7ad`. [Queue][queue] · [Previous round][previous]
- **C15 dependency.** `local/20261203-05` is on `local-20261203-05-p11-c15-rehearsal-spec` at `495cd7ad57e08af03a559fe5726ccb7d165dfcfe`. Independent Tier E verdict **ACCEPTED** on package `fa155bef77802204772a9bb3f8831d93eba9a6eb`. The coordinator can now take the exact binding to the author and publish the reviewed spec. Compute's synthetic lane waits on approval and publication. The real metadata lane also needs the final Forest Cover disposition, and the execution record needs its own accepted review before first use. [Specification][spec] · [Independent review][c15review] · [Author decisions][author]
- **Manuscript and checks.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1`, matches the research `papers/manuscript` gitlink. Both `latexmk` builds passed. The gate non-pass preview has **46 pages**, the gate-pass preview **44 pages**, and references start on page 8 in both. Inspected pages 6, 8, 18 and 37/36 for the contrast, references, conditional roster and deviations. Both logs show three existing overfull boxes (largest 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` reached the unresolved-gate guard (exit 12). The coordinator's prior Tier D review covers this revision. The builds verify the published revision and the Writer queue has no new manuscript unit for review. [Manuscript][manuscript] · [Research pin][pin] · [Publication status][queue]
- **Question, method, result and claim.** At the same budget, does adding noise-aware screening, a keep threshold and verification to the filtering baseline improve the final configuration? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls. A ten-fresh-seed terminal audit measured gain over each campaign's start. A2 minus A0R was −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101]). Holm rejected zero of the eight declared contrasts. D.3a establishes no statistically demonstrated gain for that control package at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Next Writer action.** Check the signed Forest Cover decision and the associated Writer card or handoff. Keep the realised T1 label and gate populations, C1, offline gate, D.3b, A6, D.3c and reference-proposer outcomes pending until their respective releases. [Author decisions][author] · [Claim sheet][claims]

## Jobs and dependencies

- **Compute snapshot at 18:48–18:50 UTC.** No active Paper B or Paper C compute job. Forest Cover's `c3_t1_labels_20261128_addendum_4/campaigns-wave1/attempt-1` is sealed after the timing STOP. Runner PID `2027032` and proposer/server PIDs `3736190`/`3736340` are gone. D.3a watcher PID `2462496` is idle awaiting GO. HTCondor `760193` is held for Paper A. The journal has zero dangling intents and zero duplicate submitted keys. Pool watch remains recurring. [Compute round 24][compute]
- **T1 release blocked.** Seven original nodes plus Titanic have receipts for the eligible primary roster. Next are the signed Forest Cover disposition, C15 coverage, frozen tails amendment, exact-package Tier E review, then the author's `R1-T1-LABELS-UNSEAL` row and Compute's release receipt. The receipt unblocks A3 and P.4 phase 2 for A5, followed by arms freeze. C1 and the offline gate have separate read conditions. D.3b needs arms freeze, accepted same-job smoke and separate launch authority under either gate outcome. [Release checklist][checklist] · [PLAN §10][plan]
- **Paper C waits on the author.** E2 attempt `20261201T1430Z-a03`, journal key `e2-a03-runner-20261203`, sealed after 60 roots. The published Tier E **ACCEPTED** preparation STOP for `local/20261203-04` records that a03 saved no pre-decision snapshots. The reference-scope decision is pending. [Local report][local] · [Author decisions][author]

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `fc295214a8b0622e1b082478f277c1c3846d828000aec75a9e3a3f22a818ef4b` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| C15 review-bound spec | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| C15 Tier E review | `bac8ab833e105c65f141e7d9bb173d2e081387d302ee6388cfa7c5715a38cd3c` |
| Gate non-pass preview PDF | `1273ec6402ad277ece5834c900e95cc4616bac4a83511d67d6b7abd9177b5001` |
| Gate-pass preview PDF | `225373045b5f505538c17d705c3d964b45562ba6839fbaa8e87adc08644da5df` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees because the research worktree's shared Git metadata rejected the `FETCH_HEAD` write. Existing local edits were preserved. Rendered with Ghostscript, counted pages with pypdf and used Compute's recorded observations for job status. Zero job submissions and zero sealed payload reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/2b4475a23f4c0d940f3b89a98054386e65a33947/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/2b4475a23f4c0d940f3b89a98054386e65a33947/AUTHOR.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/d077397fe02cb3b79c12c0d0073cc9ec36524c0a/reports/20261203-writer-round-addenda-seals-247a59b7.md
[spec]: https://github.com/dowlingwong/Agent_paper_B/blob/495cd7ad57e08af03a559fe5726ccb7d165dfcfe/docs/r1/proposals/g5_p11_c15_20261203/SPEC.md
[c15review]: https://github.com/dowlingwong/Agent_paper_B/blob/495cd7ad57e08af03a559fe5726ccb7d165dfcfe/docs/r1/reviews/G5_P11_C15_REHEARSAL_SPEC_REVIEW_20261203.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/247a59b728a681a89a6d8f4361f7a922ec0b818c/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/8d86ded2d5ba52c53d922c309576195b3e0640e1/reports/20261203-24-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/45fee1e651bf376d9e16fe50696eacda48e9b588/reports/20261203-24-paperc-aa-restore-preparation-stop.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/PLAN.md#10-open-decisions
