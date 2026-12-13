# writer/20261213-01 — When Does Better Prediction Improve Automated Research?

for: coordinator

## 13 December 2026 · Delivered for Tier D review

- [Manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `writer-20261213-01-icml-rewrite`, verified [8a8cc77b2fae944a3b9bdc700d324f1a2b188414](https://github.com/dowlingwong/paper_B_manuscript/commit/8a8cc77b2fae944a3b9bdc700d324f1a2b188414), parent `5cc66c5d75a6381114224577c01fffe8a0a6966e`.
- Does predicting an edit help search? On 126 paired starts, the task margin averaged 0.702 with 20.23 calls and Kev averaged 0.695 with 26.15 calls. These means are descriptive. Neither establishes superiority or equivalence.
- With the decision rule fixed, Kev minus the task forecast was +0.231 noise units [0.028, 0.433] on fresh terminal audits. The unadjusted interval excludes zero, but Holm p = 0.129. The two families rejected 0/8 and 0/5. The contribution of edit content remains unresolved.
- All three conditional layouts passed with seven main pages and four vector figures. No gate outcome was set. No test, evaluation, sealed or gate values were accessed. No job was launched.
- **Review verdict** — Writer checks passed. Coordinator Tier D review is pending under R1-PROCESS-TIERS. No self-acceptance. The new threshold proposition remains in the appendix pending local/20261213-04, proof review and coordinator checks.

[Card](https://github.com/dowlingwong/Agent_paper_B/blob/10c9834e262b673335b6ee30a1b7406a73516064/tasks/writer/20261213-01-icml-rewrite.md) · [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/10c9834e262b673335b6ee30a1b7406a73516064/STATE.md) · [Design only](https://github.com/dowlingwong/Agent_paper_B/tree/d24a0159efe51d4ca382e2299a9fb592050d93fa) · [Published evidence and authority](https://github.com/dowlingwong/Agent_paper_B/tree/70ba7fcee49eb864c6e2a22463c60bade2f50821). Research report branch `writer-report-20261213-01` starts at `15fe2ed21541e4bd5f82c57c90c5e099210e8a76`. Its tip is the commit adding this report to `coord/writer`.

## Builds and checks

| Layout | Result | Main | Total | PDF SHA-256 |
|---|---|---:|---:|---|
| Non-pass (default) | PASS | 7 | 48 | `0e169bda5976a44b28303f903c0b119019e8e5bf01b77102ceb480fa75e3291b` |
| Pass (DraftGatePassed) | PASS | 7 | 47 | `25ffb42200ae9d208a6ba96ad5ad3e070876ac09cea41071881dcd79b011a136` |
| Statistical stop (DraftGateStopped) | PASS | 7 | 43 | `ad0162571b664fbc606a1a3fb3191cc966e9f770b276104b24c7019ca0e416c8` |

README latexmk commands with TeX Live 2024, SOURCE_DATE_EPOCH=1797120000 and FORCE_SOURCE_DATE=1. Ghostscript independently counted pages. Discussion ends on 7, impact and references start on 8. Zero unresolved references, undefined citations, overfull boxes or undeclared todo commands. Rendered grayscale figures, all three conditional paragraphs and selected appendix tables. The final-build guard correctly failed on the unset gate. The ICML 2026 style is provisional.

Figure regeneration with Python against the published commit produced no diff. Verified 13 contrasts against seven within-task means each, the five learned comparisons against results.json, the two non-rejection counts, all 121 synthetic grid points and the seven leave-one-out calculations. Per-task intervals use the released paired SD and t(17). Aggregate intervals use the released paired t(119). No paired SD was available for A5 minus LADDER, so only squares appear. All five interpretation rows match the base verbatim with the row-5 qualification alongside. Git diff --check passed. Changes are manuscript sources, typesetting and aggregate-only figure generation. No research implementation or analysis pipeline changed.

## Reconciliation

None of the seven input tips is an ancestor of manuscript main. The reviewed A4 wording at `bb64650a` is already there. Its development disclosure now appears even in the stop layout.

| Input | Treatment |
|---|---|
| codex/icml-positioning-dec12 `68858d76772a4b067129dde6beb10a8811e4199d` | Kept title, question, related-work distinctions, signed margins, appendix readings, dispersion caveat and editorial fixes. Rewrote the provisional introduction and results around the released evidence. Dropped hypothetical closed-loop headlines because both stages have reported. |
| writer-20261210-01-d3b-esyn-manuscript `1beeae65d2970de3fa32d5b11189715847bbc916` | Carried forward the accepted five comparisons, campaign, checkpoint, compute and mechanism tables, closed-loop switches and exact synthetic controls. Removed superseded missing-result language. |
| writer-20261210-03-manuscript-minors-appendix `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | The tip itself had no independent verdict. Used the clarified design SD, anonymous attribution and service terminology. Independently matched the eight retained-edit cells to the published companion aggregate. Omitted the separate fork feasibility paragraph because the present question concerns immediate information and the fork study belongs to Paper C. |
| writer-20261211-01-diagnostics-wording `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | Used accepted wording and intervals for checks 3 and 4, including estimation failure and non-estimability. Preserved pending checks 1, 2 and 5. |
| codex/paper-b-evidence-dec08 `6fca5ee54031f90608b3db8a058df7db15f97796` | Status only, two unique commits. No import. |
| codex/dev-decisions-dac-20261207 `8907595f184282c18e3bdc292df5a6b8383d21c4` | Status only, one unique commit. No import. |
| writer-20261206-02-t1-release-done `32cea0b559e257cb25e3a50941c364d2e7eea974` | Status only, one unique commit. No import. |

## Number sources

Paths below are relative to the published research commit `70ba7fcee49eb864c6e2a22463c60bade2f50821`. Inherited unchanged tables retain their existing source comments. The [vector input manifest](https://github.com/dowlingwong/paper_B_manuscript/blob/8a8cc77b2fae944a3b9bdc700d324f1a2b188414/figures/sources.sha256) binds the seven aggregate inputs. The following map also covers the new prose and supporting tables.

| Measurement | Released reference and derivation |
|---|---|
| 7 tasks, 18 starts each, 20 runs, 80 calls, 10 paired seeds, 882 + 252 campaigns, sensitivity multipliers and readings | docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md §§7.3–7.5, PLAN §10 R1-D3A-READING-B and the design fields of both reports below. Count starts once. |
| Task scales, 121-point grid, five negative margins, tabular cutoff −0.8, fit counts | docs/r1/reports/d3_g2_20261127/{D3_G2_CONSTANTS_FIT_20261127.md,d3_constants.json}. The −0.3 example is hypothetical. Multiply within-task differences by the unrounded sigma_node for raw units. |
| Figures 3–4, all campaign effects, adjusted p, costs, checkpoints and sensitivity | docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json and docs/r1/reports/d3b_final_20261210/{analysis.json,results.json,AUTHOR_TABLE.md}. Use families, usage, secondary and arm_rows. The two-task omission and seven single omissions are post hoc differences of released task means. See docs/r1/reports/D3A_MECHANISM_COVERAGE_20261201.md for missing flags and token counters. |
| HPO, all four unadjusted contrasts, CPU charges, checkpoints and runs to match | docs/r1/reports/hpo_ref_final_20261211/{RECORD.md,report.json} and docs/r1/reviews/HPO_REF_FINAL_RECORD_REVIEW_20261211.md (final ACCEPTED). |
| Early models, 124/181 coverage, 56 invalid and one truncated, task RPS, +0.00537 paired interval and overlap | docs/r1/reports/qwen4_kev_exp1_20261206/REPORT.md and docs/r1/reports/qwen4_kev_scoring_20261206/{REPORT.md,exp1-score.json}. The full-roster comparison is exploratory. |
| 21 starts, 23 run switches, 24/158 keep switches, 134 agreements, net −21 runs, −7.69 outlier, +1.83 savings contribution, −0.0336 utility interval | docs/r1/reports/kev_decision_value_20261207/{REPORT.md,kev-decision-value.json}, totals_by_direction and pooled. The 2,000 draws resample starts. |
| Later skill +0.147 on 371 edits, 1,904 pooled examples, six development variants, rank 16, learning rates, seed 0, temperature 1.03925 | docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md (full preselect), docs/r1/reports/p4_phase2_learning_readout_20261207/README.md, docs/r1/reports/p4_phase2_exports_20261207/{selection/full/selection.json,calibration/full/pooled/kev-4b-lr0.0001-s0/attempt-02/calibrated/temperature.json}, r1/c3/train/{model,metrics,p4_phase2}.py. Average skills equally across tasks before temperature fitting. |
| Self-assessment constants 0 and 0.475 | docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md and docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_CLAUDE_REVIEW_20261212.md §1. |
| Splits, five plus five audit seeds, price, thresholds, simulated 0.36 and 0.26 at effect 0.3 | docs/r1/authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md, docs/r1/reports/M11_D8_PASS_20261116.md and PLAN R1-BX-D8-V3-B. These are design quantities only. |
| 32 synthetic cases per price, three credits, 3/4 signal, 3/8 and 9/16, 144 terminal and 452 retained comparisons | paperC/docs/reports/{ESYN_VERIFICATION_VALUE_20261129.md,PAPERC_CORE_DECISION_DRAFT_20261201.md}, measurement (a) for the latter. Figure 2 separately evaluates the appendix Gaussian identity at unit parameters and zero inert mass. |
| Development diagnostics, coverage and uncertainty | docs/r1/reports/theory_diagnostics_20261211/{RECORD.md,ADDENDUM_20261211.md} and the permitted wording in docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md. |

## Remaining dependencies

- Conditional fields cover the primary gate or stop reason, eligible populations, bounds, secondary comparisons including held-out A4, agreement, formal C1 rates, controls and denominators, T1 coverage and descriptive D.3c, dispersion proxy and outstanding diagnostics. Other declared fields include proof sign-off, noise and exam summaries, run and audit cost details, anonymous artifacts, deviations, overlap and disclosure. No submission recommendation.
- [Compute 274](https://github.com/dowlingwong/Agent_paper_B/blob/4ea0b695f1d1b125d5e82d2ecdc517bccb0a0535/reports/20261213-01-post-migration-reconcile.md) found all 85 intents terminal. No active Paper B job. HTCondor 760362 belongs to Paper A. Release attempt 2 PIDs 2804700, 2811435 and 329370 ended. The author ruling and coordinator record publication at c8d4a6e8 remain prerequisites. No retry.
- Local owns gate wrapper recovery (20261213-01), C1 rebind work (-03) and threshold review (-04). The combined D.3c review at `90b3197ee5ab9eef916e6974d17680e4edc0c978` says CHANGES REQUIRED. Check coordinator routing for X1 (Local) and X2 (Writer or Local), then re-review, smoke signature and dispatch. No gate, C1 or D.3c job ID was recorded.
- Decided alone: used isolated clones under the assigned roots to avoid touching parked work, placed reproducible TikZ sources in the manuscript and kept previews local. The shared Git metadata was unwritable. After the manuscript push the queue remained at 10c9834e, with no further Writer card. Coordinator owns review, publication and research pin. Re-fetch for any additional dispatch after delivery.
