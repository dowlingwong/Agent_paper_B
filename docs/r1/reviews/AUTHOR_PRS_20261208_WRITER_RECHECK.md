# Writer recheck of the 8 December author PRs

Task `writer/20261208-01`, recheck dispatched at queue tip `1beee87482b14d38000ee78b38d277993c987712`.
Research authority and delivery base `fec06921da345e3e9d134838a31018bba1e38655`. The two verdicts are
for the coordinator. Both author branches were reviewed read-only.

| PR | Branch and exact reviewed head | Comparison base | Writer verdict |
| --- | --- | --- | --- |
| [Agent_paper_B #1][plan-pr] | `codex/paper-bc-plans-dec08` @ `095c9cf10a5924c81e13e81f4042ec8007d69663` | `36a0f22d9a47f0f84bd707288dd1b41ca124aaec` | **Accepted with minors** for the operational status refresh and unit 5 omission wording below |
| [paper_B_manuscript #1][ms-pr] | `codex/paper-b-evidence-dec08` @ `6fca5ee54031f90608b3db8a058df7db15f97796` | `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | **Accepted** for the two evidence disclosures |

## Agent_paper_B #1

Rechecked the [Writer findings][first] and all ten [coordinator wording requests][coord].

| Coordinator item | Finding at the revised tip |
| --- | --- |
| 1. E-INT confirmation seeds | **Resolved.** `canon/PAPER_C_PLAN.md:138` correctly reports the split at 61006 and the A+B and B failures at 61007. The two-seed replication criterion failed. [Plan][c-eint] · [Cap-check record][eint] |
| 2. D.3b status | **Authority resolved, status refresh requested.** `canon/PAPER_B_PLAN.md:133` and the runbook at lines 31–35 name the signed launch and audit authority. Add that production started. Compute report 118 supersedes the running snapshot in the card. Attempt 02 sealed A3/digits chunk 01 (18/18); the A5 worker stopped before the first campaign in chunk 02 because the inherited tokenizer cache path lacked the frozen snapshots. The coordinator's classification and wrapper review precede any fresh attempt 03. The audited effect remains pending. [Plan][b-state] · [Runbook][run-state] · [Signed rows][authority] · [Compute report 118][compute] |
| 3. Declaration revision | **Resolved.** `canon/PAPER_B_PLAN.md:164` names rev 7 for both D.3a and D.3b. [Plan][b-rev7] · [Frozen-read record][d3a] · [Signed note][d3b] |
| 4–5. Test release and gate order | **Resolved with one wording minor.** `canon/PAPER_B_PLAN.md:153–159` and the runbook at lines 70–76 put the A4 supplement or omission, post-freeze bindings, separate signed release, proof/read conditions and single B.7 read in sequence. Both digests are bound if A4 is included, with the supplementary digest verified procedurally. Clarify that the pre-release chain check is the check for the bound unit 5 C1 path. If its SHA is unbound, A§12 item 22 requires recording the omission and the unit stays unrun. The current adjacent imperatives can make the check sound mandatory even on that omission path. [Plan][b-gate] · [Runbook][run-gate] · [Signed staged-freeze row][authority] · [Chain check][chain] · [Omission rule][omission] |
| 6. FIXR3/EGATE tokens | **Resolved.** `canon/PAPER_B_PLAN.md:132` discloses missing per-call token records. Both nominal intervals exclude zero. Both Holm-adjusted p-values are 0.08535. The declared eight-contrast family has zero rejections. [Plan][b-state] · [D.3a record][d3a] · [Token review][tokens] |
| 7. Paper C authority | **Resolved.** `canon/PAPER_C_PLAN.md:5–7` requires a reviewed declaration and author-signed stage for Q1. Design and precision work are the current authority. [Plan][c-scope] · [Signed design-only row][c-authority] |
| 8. Proposed Q1 comparator | **Resolved.** `canon/PAPER_C_PLAN.md:33–39`, runbook lines 39–41, and the 4 November plan at lines 5 and 72 distinguish the proposed budget-aware one-step comparison from the historical proposal. Tuned static is proposed as a reference. [Plan][c-q1] · [Runbook][run-state] · [Historical proposal][old-c] |
| 9. Q2 real forks | **Resolved.** `canon/PAPER_C_PLAN.md:66–79` and runbook lines 255–259 make the extension an author decision and require a new signed stage for collection. Q3 remains conditional on its existing go/no-go. [Plan][c-q2] · [Runbook][run-q2] · [Signed design-only row][c-authority] |
| 10. Gemma live pilot | **Resolved.** Runbook lines 126–138 carry the GPU interference, 6/16 cells, 3/8 complete pairs, absence of a paired readout and post-D.3b decision on attempt 3. [Runbook][run-gemma] · [Corrected STOP][gemma] |

The plan PR changes four documentation files. A read-only merge-tree check against the published research
base was clean. The signed PLAN §10 rows and signed notes supply the execution authority.

## paper_B_manuscript #1

**E-SYN boundary.** `sections/theory.tex:54–57` now states that the theorem gives one-step optimality
at fixed price when NF and NI hold and execute and skip stay feasible. The fixed-price control measures
agreement between implementations with shared tie-breaking, including the skip at the higher price:
32/32 pairs at 1/16 and 32/32 at 1/8 with a nonbinding four-credit cap and an uninformative signal.
The hard-cap example gives both policies three run credits and three calls. A credit buys a signal
with accuracy 3/4. The cap couples the current and later evaluations and timely delivery gives the
controller information about a later outcome. The one-step expected terminal gain is 3/8. The planner
gets 9/16 with delivery before D, an exact difference of 3/16, and 3/8 with delivery after E. The
runbook also correctly gives +1/8 for delivery before E. The evidence supports a timing effect in the
finite model. D.3 uses fresh-seed terminal audits to measure deployed campaign effects. The manuscript,
B plan and runbook agree on the scope. [Theory][ms-theory] · [Plan][b-example] · [Runbook][run-esyn] · [Exact readout][esyn]

**Sweep 1 retained-edit audit.** `sections/app_design.tex:114–131` and `generated/numbers.tex:22–36`
now identify the four tasks, 18 historical roots per task and both memory modes, spanning P3 train,
development and test assignments. Each of the 72 task/root pairs uses a separate ten-seed validation
block shared across both modes. The signed audit left B.2 label/evaluation partitions sealed for this
run. The separate Paper B release contains 593 training labels, 276 development labels and zero
evaluation values. The audit recorded 144 terminal-versus-start contrasts and 452 retained edges.
The table reports 308 post-first edges after excluding the 144 unconditional first keeps. Attempt a02
completed 4,960 successful seed runs across 496 distinct root/configuration jobs. All eight displayed
counts and medians match the released aggregate to the shown precision. With summary memory, the
median recorded-minus-fresh increment is +0.001253 on 108 digits edits and −0.001030 on 104 tabular
MLP edits. The paired remeasurement shows why the search score needs an independent audit of the selected
incumbent. Discarded edits and controller effects need separate comparisons. B plan lines 65–76 agree.
[Appendix][ms-audit] · [Macros][ms-numbers] · [Plan][b-audit] · [Signed audit scope][audit-note] · [Audit review][audit-review] · [Release receipt][release]

## Checks

- All three committed E-SYN tests passed, including rederiving paired exact gains and decisions from
  320 public synthetic pairs. An independent check matched 13 macros, eight audit cells and three
  E-SYN delivery contrasts. All 40 placeholder lines in `generated/numbers.tex` match published
  manuscript main. Pending items include C1, the gate, D.3b, conditional A6, D.3c and HPO-REF.
- Both PR diffs pass `git diff --check`. Both hypothetical Git merge trees against published main
  were clean. GitHub's PR metadata and the Git PR ref both resolved the plans head. For the manuscript
  the metadata connector returned 404 and the head and merge refs were checked directly with Git.
- Both README `latexmk` previews passed for each manuscript snapshot. Ghostscript counted the pages.
  Final TeX logs had zero LaTeX or package warnings and three overfull boxes in each build
  (maximum 16.61 pt, the same warnings as manuscript main). Builds used `TZ=UTC`,
  `SOURCE_DATE_EPOCH=1796688000` and `FORCE_SOURCE_DATE=1`. Gate-pass is a preview layout.

| Manuscript snapshot | Gate non-pass preview | Gate-pass preview |
| --- | --- | --- |
| PR at `6fca5ee54031f90608b3db8a058df7db15f97796` | **PASS, 47 pages** · `06de7b067aaa5219ccf3d768ba3d7d35f59c15ca8e60623835e24bc1c61998ca` | **PASS, 45 pages** · `0a5c3aa3419e4e00bde66e1b11e1b6593016c935f48f6c9d35e894191f6f6792` |
| Published at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | **PASS, 47 pages** · `1e4642734e2626e85cda16bfdb9f3d344dbf0117893818616d41c6d7b943de05` | **PASS, 45 pages** · `0625b064b795663a61a651699013b8cc24c1b92bf1dfcbfb4727c8bfc302f565` |

| Verified published artifact | SHA-256 |
| --- | --- |
| E-SYN summary | `4cce14b6e871cae47041b9307ed9ceee558cd890333881ac97d03b90b92ab780` |
| Sweep 1 retained-audit aggregate | `3fe8cb4f96c2e4541856de2a75fff8fd93dd1d009cfc963a1d285b7aa780585d` |
| Sweep 1 train/dev release receipt | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` |
| C3 A3/A5 arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| D.3b audit review at the gate path | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |

[plan-pr]: https://github.com/dowlingwong/Agent_paper_B/pull/1
[ms-pr]: https://github.com/dowlingwong/paper_B_manuscript/pull/1
[first]: AUTHOR_PRS_20261208_WRITER_REVIEW.md
[coord]: AUTHOR_PRS_20261208_COORDINATOR_CHECK.md#suggested-wording-fixes-for-the-author
[b-state]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/canon/PAPER_B_PLAN.md#L125-L137
[b-gate]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/canon/PAPER_B_PLAN.md#L153-L159
[b-rev7]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/canon/PAPER_B_PLAN.md#L161-L168
[b-example]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/canon/PAPER_B_PLAN.md#L78-L89
[b-audit]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/canon/PAPER_B_PLAN.md#L65-L76
[c-scope]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/canon/PAPER_C_PLAN.md#L5-L8
[c-q1]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/canon/PAPER_C_PLAN.md#L33-L39
[c-q2]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/canon/PAPER_C_PLAN.md#L66-L85
[c-eint]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/canon/PAPER_C_PLAN.md#L134-L139
[run-state]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#L31-L43
[run-gate]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#L70-L76
[run-gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#L126-L138
[run-q2]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#L255-L262
[run-esyn]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#L331-L339
[old-c]: https://github.com/dowlingwong/Agent_paper_B/blob/095c9cf10a5924c81e13e81f4042ec8007d69663/paperC/docs/proposals/PAPER_C_SEQUENTIAL_POLICY_PLAN_20261104.md#L5
[authority]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/PLAN.md#L1925-L1965
[c-authority]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/PLAN.md#L1901-L1905
[d3b]: ../authorizations/d3b_20261208.md
[d3a]: ../reports/d3a_analysis_20261201/RECORD.md
[chain]: ../authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md#L493-L500
[omission]: ../authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md#L768-L775
[tokens]: AUTHOR_PRS_20261208_COORDINATOR_CHECK.md#L55-L62
[eint]: ../reports/paperc_eint_cap_check_20261130/RECORD.md#L54-L73
[gemma]: ../reports/gemma_context_stop_20261208/RECORD.md#L132-L139
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/f43e0f2c2278cdbaaf9cf52fde9aee0092e924f7/reports/20261208-118-round.md
[esyn]: ../../../paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md#L17-L54
[ms-theory]: https://github.com/dowlingwong/paper_B_manuscript/blob/6fca5ee54031f90608b3db8a058df7db15f97796/sections/theory.tex#L38-L60
[ms-audit]: https://github.com/dowlingwong/paper_B_manuscript/blob/6fca5ee54031f90608b3db8a058df7db15f97796/sections/app_design.tex#L114-L134
[ms-numbers]: https://github.com/dowlingwong/paper_B_manuscript/blob/6fca5ee54031f90608b3db8a058df7db15f97796/generated/numbers.tex#L12-L36
[audit-note]: ../authorizations/paperc_measure_a_20261130.md#L22-L55
[audit-review]: ../reports/paperc_measure_a_a02_20261130/REVIEW.md#L60-L79
[release]: ../reports/release_20261122/SWEEP1_TRAINDEV_RELEASE_20261123.md#L24-L36
