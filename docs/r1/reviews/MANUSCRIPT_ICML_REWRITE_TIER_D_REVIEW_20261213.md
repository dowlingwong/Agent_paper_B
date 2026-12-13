# Tier D review · Paper B ICML rewrite (writer/20261213-01)

**13 December 2026 · Independent reviewer (Claude). Verdict: CHANGES REQUIRED.** Three blocking items, all short
text edits. The numbers, figures and builds are sound. The draft follows the eight-page argument. No gate outcome
is stated. The 0/8 and 0/5 Holm results stay visible.

| Item | Value |
|---|---|
| Manuscript reviewed | `dowlingwong/paper_B_manuscript` branch `writer-20261213-01-icml-rewrite` at `8a8cc77b2fae944a3b9bdc700d324f1a2b188414` (parent `5cc66c5`), detached worktree `~/.paperb-coordinator/rev-ms-20261213`. Not modified. |
| Delivery report | `origin/coord/writer:reports/20261213-01-icml-rewrite.md`, read and checked against the sources below |
| Specification | research `origin/main` `66cd5088`: `canon/PAPER_B_PLAN.md`, runbook `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` §3 and §4C, `canon/agents/writer/SOUL.md` |
| Evidence | `docs/r1/reports/` at `66cd5088`. The figure pin `70ba7fce` is an ancestor of main. All seven bound inputs have identical bytes at both commits. |
| Not opened | Sealed, test, gate, evaluation label files and credentials. The `p4_phase2_learning_readout_20261207/seal/` directory was not opened. |

## Blocking items

**B1 · Unequal treatment of unadjusted intervals.** `sections/results.tex` l.50 (paragraph "Rules"). The text
says "The two replicate policies had negative point estimates against the default." The released values are
FIXR3 − A0 = −0.268 [−0.474, −0.061] and EGATE − A0 = −0.271 [−0.479, −0.064], each with Holm p = 0.085
(`d3a_analysis_20261201/d3_analysis_20261201.json`, `families.D.3a.contrasts`). Both unadjusted intervals exclude
zero in the adverse direction. The next paragraph reports the favourable A5 − A2 interval in full, with "excludes
zero before adjustment, but the adjusted p was 0.129". Apply one rule to both directions. *Fix:* "Fixed replication
and the sequential gate changed gain by −0.268 [−0.474, −0.061] and −0.271 [−0.479, −0.064] against the default.
These unadjusted intervals exclude zero, but both Holm-adjusted p values were 0.085."

**B2 · A practical recommendation contradicts the only campaign evidence on verification.** `sections/limitations.tex`
l.7. The text says "When false acceptance is costly, verification may be worth its loss of coverage." Both
verification policies had the lowest means of all arms (0.237 and 0.233 against 0.505 for the default). They used
7.00 and 3.00 calls per start. FIXR3 ended all 126 campaigns on `no_fundable_candidate` after 18 runs (`usage.D.3a`).
At these caps the evidence points the other way. The case where false acceptance is costly was never tested.
*Fix:* Report that at a 20-run cap, replication reduced coverage to a few proposals and had adverse point estimates
that Holm did not confirm. State that the costly-false-acceptance regime is untested. The same paragraph says "a task
margin is a useful starting point". LADDER − A0 = +0.197 [−0.019, +0.413], Holm p = 0.398, and LADDER versus Kev has no
interval. *Fix:* "a task margin is a cheap baseline that any learned controller should be compared against".

**B3 · The preregistered gate is missing from the abstract, introduction and conclusion in all three previews.**
`sections/abstract.tex`, `sections/introduction.tex` and `sections/limitations.tex` ("Conclusion") have no
conditional gate sentence. Only Results §6.3 switches. In the `DraftGatePassed` preview, a positive registered
result would therefore be absent from the abstract and the conclusion. Runbook §3 requires the abstract, results,
discussion and conclusion to agree for the pass, non-pass and STOP previews. SOUL item 3 requires the text for each
outcome to be written before the read. *Fix:* Add one `\ifGateStopped … \else\ifGatePassed … \else … \fi\fi` sentence
to the abstract and the conclusion, with placeholder macros only. Mention the registered offline test once in the
introduction's three questions, with its sensitivity (0.36 and 0.26).

## Major items (fix before submission)

**M1 · Title rule (author decision).** Runbook §3 says to use *From Proposal Forecasts to Audited Search Outcomes* "if
the intervention cannot isolate information". PLAN §4(2) says to scope the title to the evidence until the matched
information ablation exists. The manuscript states "We have no matched intervention of this kind" (`method.tex`)
and "leave the contribution of edit content unresolved" (abstract). Escalate the title choice to the author. Keep
the current working title only if the aligned or shuffled ablation is authorized and expected.

**M2 · Status of the threshold proposition.** The appendix statement of `prop:app-gap` is correct. I re-derived both
the identity and the bound: $dV/dt=-f(t)\,\tau^2 s^{-2}(t-t^*)$ and $f\le1/(\sqrt{2\pi}s)$. It stays in the appendix,
as required. However:
(a) The status paragraph of `app:theory` (`appendix.tex` l.361–363) lists it among the "AI-checked" statements and
cites the 1 December review. It does not say that runbook §4C proof review, the controlled numerical checks and
the held-out test are pending (local/20261213-04). Add that sentence.
(b) The main text visualises its bound in Figure 2 and uses the offset reading ("Even tightly clustered cutoffs could
be far from a poorly chosen threshold", `theory.tex`). That reading is the weighted decomposition
$E[w]\{\mathrm{Var}_w(t)+(E_w t-c)^2\}$ from runbook §4C(1), which the appendix never states. Add it as a remark
labelled pending review. Add "pending independent review" to the Figure 2 caption.
(c) `app_results_main.tex` l.107 says Appendix C "distinguishes the earlier checks from the pending review of the
proposed extension". No such text exists in Appendix C. Correct the reference.

**M3 · Low power is absent from the main text.** Runbook §3 asks the discussion to address low power. The design
minimum detectable effect is only in the appendix: D.3a first step 0.323·sd(D), D.3b 0.308·sd(D)
(`design.D.3a/D.3b.mde_first_step_sd_units_t`). The observed A5 − A2 = +0.231 lies below the D.3b first-step
sensitivity at sd(D) = 1 σ. Add one sentence to Results or Discussion, with its assumption.

**M4 · Management history in the appendix.** The non-pass PDF contains 79 `R1-…` row IDs and dated deviation tables
("Deviations decided on 25–26 November 2026"). It also contains "AI-checked under R1-PROOF-POLICY" status prose.
Runbook §3 says "Keep management history outside the paper." Keep the deviation content, which transparency
requires. Replace IDs and dates with descriptive labels and supplementary references.
Reorder the appendices. Design, the material referenced as "Appendix K.6/K.7.1", currently follows the exams,
compute and AI-disclosure sections. The proof-status appendix (`app:theory-main`, Appendix L) currently follows Design (Appendix K), and the control-error results are Appendix M.

**M5 · Kev training cost is unreported.** PLAN asks for charged training attempts, service and audit cost.
Runbook §3 asks the discussion to contrast LADDER's tuning with Kev training and inference. The paper reports
LADDER's 44–73 development edits per task (Table 23) and Kev's 324.79 s of service. It does not report the GPU cost of
SFT, selection and calibration for the 1,904-example model. Add the cost from the training records, or mark it
unmeasured.

## Number trace (44 checked, 0 mismatched)

Paths are relative to `docs/r1/reports/` at `66cd5088` unless they begin with `docs/` or `paperC/`. "✓" means the
manuscript value equals the source after the stated rounding.

| # | Location | Manuscript | Source and value | |
|---|---|---|---|---|
| 1 | Abstract, intro, Fig 3C | LADDER 0.702, 20.23 calls | `d3a_analysis_20261201/d3_analysis_20261201.json` `usage.D.3a.LADDER` mean_y 0.70184, mean_llm_calls 20.2302 | ✓ |
| 2 | Abstract, intro, Fig 3C | Kev 0.695, 26.15 calls | `d3b_final_20261210/results.json` `arm_rows` A5 gain 0.695362, calls 3295/126 = 26.151 | ✓ |
| 3 | Abstract, setup | 126 starts, 7 tasks, 20 runs, 80 calls | `d3b_final_20261210/analysis.json` W 20, llm_call_cap 80, n_instances 126, n_nodes 7 | ✓ |
| 4 | Abstract, results, Fig 3B/4 | A5 − A2 +0.231 [+0.028, +0.433] | `results.json` estimate 0.230927, ci95_t [0.028455, 0.433399] | ✓ |
| 5 | Results | Holm p 0.129 | `results.json` p_holm 0.128720 | ✓ |
| 6 | Results | A3 − A2 +0.097 [−0.050, +0.244] | estimate 0.096723, ci95_t [−0.050369, 0.243815] | ✓ |
| 7 | Results | A5 − A0 +0.191 [−0.007, +0.388] | 0.190781, [−0.006874, 0.388440] | ✓ |
| 8 | App table | A3 − A0, A5 − A3, Holm p 0.503 / 0.248 | 0.0565 [−0.1102, 0.2233] p_holm 0.5031; 0.1342 [−0.0177, 0.2861] p_holm 0.2483 | ✓ |
| 9 | Results | A2 − A0 −0.040 [−0.183, +0.103] | D.3a JSON estimate −0.0402, se 0.0722, df 119 | ✓ |
| 10 | Results | A0R − A0 −0.007 [−0.075, 0.060] | −0.0074, se 0.0342 | ✓ |
| 11 | Results | A2 − A0R −0.033 [−0.167, 0.101] | −0.0327, se 0.0677 | ✓ |
| 12 | Results | LADDER − A2 0.237 [−0.016, 0.491] | 0.2374, se 0.1281, Holm 0.3985 | ✓ |
| 13 | Fig 3B | FIXR3, EGATE Holm 0.085 | p_holm 0.0854 (both) | ✓ |
| 14 | Fig 3B, results | 0/8 and 0/5 rejections | `reject_holm` false for all 8 (D.3a) and all 5 (D.3b); `readings.rule_gain`/`learned_gain` = none | ✓ |
| 15 | Results | Tabular +1.163, climate +0.566 | `results.json` A5 − A2 per_node tabular_mlp 1.163, openml_climate 0.566 | ✓ |
| 16 | Results | vs LADDER −0.026, +0.065 | `analysis.json` node_arm_mean_y A5 − D.3a LADDER: −0.026, +0.065 (recomputed) | ✓ |
| 17 | Results | Post hoc −0.023 / −0.017 | recomputed −0.0226 / −0.0168 | ✓ |
| 18 | Results | Leave one out +0.076…+0.282; −0.024…+0.015 | recomputed 0.0756–0.2819; −0.0243–0.0151 (also printed by `render.py`) | ✓ |
| 19 | Results | LADDER 487 duplicate executions | `secondary.D.3a.compute_and_mechanisms.LADDER` mean_duplicates_executed 3.86508 × 126 = 487 | ✓ |
| 20 | Results, Fig 3C | Kev 19.90 runs | `results.json` A5 worker_runs 2508/126 = 19.905 | ✓ |
| 21 | Results | 435 filter skips, 307 value skips | `arm_rows` A5 rule_skips 435, value_skips 307 | ✓ |
| 22 | Results | Call cap on three starts | `analysis.json` `usage.D.3b.A5.ended_on.llm_call_cap` 3 | ✓ |
| 23 | Results | 17.26 vs 14.24 distinct configurations | A5 mean_distinct_configs_executed 17.2619; LADDER 14.2381 | ✓ |
| 24 | Results | 324.79 s service | `arm_rows` A5 kev_sidecar_service_seconds 324.7906 | ✓ |
| 25 | Results | Tabular: Kev 17/18, 1.890; A2 14, 0.870 | `budget_curve` A5 tabular w20 mean 1.88963 n 17; A2 w20 0.86960 n 14 | ✓ |
| 26 | Results, app | RS −0.209 [−0.656, +0.237], SMAC3 +0.053 [−0.330, +0.436]; means 0.295 / 0.558 | `hpo_ref_final_20261211/RECORD.md` l.34–35, l.121 | ✓ |
| 27 | Results, Fig 4 | 23 run switches (22 / 1), 24 keep switches (2 / 22), 158 joint, 134 agree | `kev_decision_value_20261207/REPORT.md` l.12–18, l.72–76 | ✓ |
| 28 | Results | +1.83, −7.69 | REPORT.md l.25–26, l.73–74 (+1.829357; −7.691480) | ✓ |
| 29 | Results, Fig 4 | −0.0336 [−0.1035, +0.0084] | REPORT.md l.85 pooled −0.033620 [−0.103523, +0.008439] | ✓ |
| 30 | Table 2 | 0.02310 / 0.02795 / 0.02847 / 0.04101; 0.02134 / 0.02407 / 0.03669 | `qwen4_kev_scoring_20261206/REPORT.md` l.15–16, l.23–24 | ✓ |
| 31 | Results | Kev-4B +0.00537 [0.00136, 0.00883] | same, l.87: +0.005366 [0.001361, 0.008827] | ✓ |
| 32 | Table 2, Fig 4 | 56 invalid, 1 truncated, 124/181, 21 starts | same, l.89; `qwen4_kev_exp1_20261206/REPORT.md` l.12 | ✓ |
| 33 | Results, Fig 4 | +0.147 on 371 edits; 1,904 examples | `p4_phase2_exports_20261207/selection/full/selection.json` kev-4b/pooled 0.1472; `p4_phase2_learning_readout_20261207/README.md` l.14, l.25 | ✓ |
| 34 | App Table (dev skill) | 0.141 / 0.133 / 0.056 / 0.096 / 0.075 / 0.147 | `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` A3 preselect 0.14136 / 0.13285; selection.json 0.0559 / 0.0959 / 0.0748 / 0.1472 | ✓ |
| 35 | Results | Temperature 1.039 | `p4_phase2_exports_20261207/calibration/full/pooled/kev-4b-lr0.0001-s0/attempt-02/calibrated/temperature.json` 1.03925, fit_rows 371 | ✓ |
| 36 | Results | A4 constants 0 and 0.475 | `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` l.47–57 (p_positive 0.47502) | ✓ |
| 37 | Intro, method | Tabular cutoff −0.8; 5 of 7 negative; 121 grid −3:0.05:3 | `d3_g2_20261127/d3_constants.json` LADDER.c: −1.3, 0.3, 2.85, −0.1, −0.05, −0.75, −0.8; ladder_grid 121 values | ✓ |
| 38 | Setup | Gate power 0.36 and 0.26 (9 T0, 6 T1 test starts; 3 T1) | `docs/r1/authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md` R1-BX-D8-V3-B; `docs/r1/reports/M11_D8_PASS_20261116.md` §1 (T1 × 12 → 6 test; T1 × 6 → 3) | ✓ |
| 39 | Theory | 32 cases, prices 1/16 and 1/8, q = 3/4, 9/16 vs 3/8, late 3/8 | `paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md` l.19–37 | ✓ |
| 40 | Results | 7 of 8 settings; +0.001253 / 108; −0.001030 / 104 | `paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md` measurement (a) table (7/8 positive recorded-minus-fresh medians) | ✓ (see m6) |
| 41 | App theory | −20.3 [−49.9, −3.8]; −21.2 [−51.0, −1.5] | `theory_diagnostics_20261211/RECORD.md` l.78, l.81 | ✓ |
| 42 | App theory | −0.34 [−1.01, 0.73] | same, l.116: −0.342239 [−1.013992, 0.726346] | ✓ |
| 43 | Setup | 882 + 252 campaigns | 7 arms × 126; 2 × 126 (`usage` campaigns 126 per arm) | ✓ |
| 44 | Appendix | Offline–online closed-loop node means (A2 / A3 / A5) | `analysis.json` node_arm_mean_y, e.g. tabular 0.573 / 0.412 / 1.736 | ✓ |

## Claims against evidence

- **Visible nulls.** Kept in the text ("None of the eight comparisons passed Holm", "No comparison in the family of five
  passed"), in Figure 3B ("Rules (0/8)", "Learned (0/5)", Holm p column), and in Tables 20–21. A5 − A2 is never allowed to
  override Holm. No equivalence claim was found. A search for comparable, similar, equivalent, indistinguishable and
  sufficient found only "close descriptive means" in the Discussion. LADDER versus Kev is labelled descriptive and post hoc,
  in the introduction ("noticed … after inspecting"), the Figure 3 caption ("No paired variance") and Limits.
  B1 is the one asymmetry.
- **The abstract** is accurate but soft (m11). "Neither family … established a gain" also covers the adverse FIXR3 and
  EGATE rows. "No comparison in either family (0/8, 0/5) was rejected after Holm correction" is exact.
- **Gate.** The default build prints "Conditional draft only. No gate result has been entered." before the non-pass
  sentence. No other section implies a verdict. See B3.
- **Theory placement.** Main text: Proposition 1 (one-step rule) and Theorem 1 (reduction), unchanged from the parent.
  Appendix C contains the threshold proposition `prop:app-gap`. The main text describes its implication only qualitatively
  and says "We have yet to test whether that proxy predicts realized gains on independent edits". That is compliant. See M2
  for the status wording. The main text no longer has the one-sentence proof-status note. The Gaussian closed form in
  Proposition 1, used by every index policy, is only AI-checked. Restore a one-line pointer (m13).
- **Interpretive gap (reviewer derivation, not in the paper).** The largest learned effect is tabular, A5 − A2 = +1.163.
  On the same task A2 − A0 = −0.652 (node means 0.573 against 1.226). A2 reached run 20 on only 14 of 18 tabular starts.
  Four of A2's five call-cap terminations are therefore on tabular (budget-curve n at w = 20: tabular 14, climate 17,
  others 18). A5 − A2 on tabular partly measures recovery from A2's call-limited deficit. Kev made 307 value skips against
  196 for A2, and 775 keeps against 532. The Discussion should state this alternative explanation. It concerns forecast
  value as budget pacing, not as better keep decisions. See improvement 2.

## Structure and logic

- **Eight-page argument.** The order is §1 puzzle (concrete keep decision → LADDER vs Kev → three questions), §2 what is
  observed and charged, with audit versus record and selection bias, §3 when a forecast can change a choice, with a
  fixed price versus a cap, §4 isolating information, which states that no aligned or shuffled intervention exists, §5–6
  experiments and results across forecast, decision and terminal stages, with the comparator beside the learned result,
  and §7 discussion. Main text ends on page 7, so one page is unused. Related work is a single paragraph (`related.tex`).
  Use the spare page for positioning and M3.
- **Policy names.** Internal policy IDs (A0–A5, FIXR3, EGATE, T0, T1) remain throughout Results. Runbook §3 asks for
  descriptive names after one definition (m12). There are no chronological status paragraphs in §1–§7.
- **No conflicts between sections** beyond B2 and M2(c). The forecast table, selection skill and replay are explicitly
  separated by cohort. The text, Figure 4 and its caption all say this.
- **Discussion.** It connects to the theory: cutoff clustering, probability mass between cutoffs, cap economics. It
  connects to the evidence: the replay outlier, coverage and post hoc composition. It proposes distinguishing observations
  and motivates Paper C correctly: a locked pre-action prediction of which continuation is better, by following both
  choices from one state. It omits low power (M3), Kev training cost (M5) and the tabular call-cap account above.

## Figures

All four figures are native vector TikZ in the main text (pages 2, 4, 6 and 7 in all three previews). They are legible
in grayscale at 90 dpi.

| Figure | Generated by | Caption: estimand, population, intervals | Notes |
|---|---|---|---|
| 1 Search step | hand-written `figures/step.tex`, a schematic with no data | Observability, budgets, replay vs live, out-of-budget audit | Fine |
| 2 Threshold | `render.py`, analytic | Synthetic, μ = τ = σ = 1, π = 0, "no sampling intervals" | Re-derived curves. Bound = δ²/(8√π) matches the appendix. Asserted exact ≤ bound on 121 points. Add "t̃ = 1 is illustrative" and review status (M2, m1). |
| 3 Effects | `render.py` from D.3a/D.3b JSON | Paired, 18 per task / 126 equal-weight, t₁₇ / t₁₁₉ unadjusted, Holm | Asserts 13 contrasts = node-mean differences. A5 − LADDER shown as squares only. Panel axes lack unit labels. Leave-one-out estimates not drawn (m2). |
| 4 Stages | `render.py` | Each panel names cohort, version, comparator, denominator, unit; no connecting lines | "Keep 24/158" label overlaps the run bar. Direction split (22/1, 2/22) not shown. Caption mentions an unplotted comparison (m3, m4). |

**Regeneration.** `python3 figures/render.py <research repo>` (Python 3.14.5) followed by `git diff --exit-code -- figures`
was clean. `figures/sources.sha256` matches all seven inputs at `70ba7fce` and at `66cd5088`.

## Builds

TeX Live 2024 (pdfTeX 1.40.26), `latexmk` per README, run in my own worktree with output in the scratchpad.

| Layout | rc | Pages | Main (Discussion ends) | Overfull | Undefined refs / cites | BibTeX warnings |
|---|---|---|---|---|---|---|
| Default (non-pass) | 0 | 48 | 7 | 0 | 0 / 0 | 0 |
| `DraftGatePassed` | 0 | 47 | 7 | 0 | 0 / 0 | 0 |
| `DraftGateStopped` | 0 | 43 | 7 | 0 | 0 / 0 | 0 |

There were 81–82 underfull boxes, not reviewed individually. The page counts match the delivery report. A rebuild with
`SOURCE_DATE_EPOCH=1797120000 FORCE_SOURCE_DATE=1` produced a different PDF SHA-256 (`abb33e0f…`) from the report's
`0e169bda…`. This is probably the output path entering the PDF ID. Content and page counts agree.

Unresolved placeholders render as expected. The main text has `\COneHeadline` (C1). The pass and stop layouts add
`\GatePassingArms` and `\GateStopReason`. The AI-assistance disclosure follows the impact statement. In the source there
are 93 `\TBD{` occurrences: 38 in `numbers.tex`, the rest in the appendices plus one in `main.tex`. A final build correctly
refuses an unset gate.

## ICML readiness gaps

1. **Anonymization.** Authors are anonymous and there is no repository URL in the text. Two anonymous citations need
   checkable artifacts. `anonymouscompanion` (year "n.d.") supports the exact synthetic example, so include the
   finite example in the appendix. `anonymoustheorydiagnostics` is a "project record", so ship it as supplementary
   material. Workshop overlap and the AI-assistance disclosure are still `\TBD`.
2. **Style.** The provisional `icml2026.sty` must be replaced by the 2027 kit. The impact statement is present, placed
   after the Discussion and before the references.
3. **Process text.** See M4: 79 row IDs, dated deviation tables and reviewer-process prose.
4. **References.** All main-text citations resolve. Five `UNVERIFIED` markers remain in `refs/l6_bibliography_draft.bib`
   and one in `refs/anonymous.bib`. arXiv-only entries (e.g. `hu2026winnerscurse`, `ding2026harnessdelta`) need a final
   venue check.
5. **Typography.** Sign formatting is inconsistent between D.3a macros (`0.060]`) and D.3b macros (`+0.433]`).

## Minor items

- m1 Figure 2 caption: state that t̃ = 1 is illustrative and that the bound is pending independent review.
- m2 Figure 3: add "noise units" to the panel A and B axes. Optionally mark the leave-one-out range on panel B as ticks
  distinct from intervals.
- m3 Figure 4: move the "Keep 24/158" label off the run bar. Show the direction counts (22 skipped / 1 added; 2 / 22 keeps).
- m4 Figure 4 caption: drop the sentence about the four-model comparison's 56 invalid outputs. It belongs to Table 2,
  which already states it.
- m5 Harmonize signed interval formatting in `generated/numbers.tex`.
- m6 `results.tex` l.20: "the median recorded gain exceeded the fresh gain" should read "the median recorded-minus-fresh
  difference was positive". Confirm that 108 and 104 (post-first keeps) are the population of that median column.
- m7 `app_results_main.tex` l.107: correct the cross-reference (M2c).
- m8 Readings table (`app_design.tex` l.259–276). It matches the manuscript base but paraphrases the declared source,
  `docs/r1/proposals/GOAL_METRIC_ALIGNMENT_PROPOSAL_20261126.md` §6. For example, row 5 "the measured negative: C1 and the
  theory stand" became "The control-error audit and theory stand". Quote exactly or label it a paraphrase. Omitting row
  5's planning sentence is correct per rev 7 §7.4(4).
- m9 `limitations.tex` l.3: the heading "Why might a task margin compete?" presupposes parity. Prefer "Why might a task
  margin match the learned policy's mean here?"
- m10 Introduction: "accepts a drop of 0.3 task noise units" is a hypothetical illustration of the −0.8 cutoff. Say so.
- m11 Abstract: replace "Neither family … established a gain" with the exact 0/8, 0/5 statement and A5 − A2 adjusted p = 0.129.
- m12 Use descriptive policy names in §6 after Table 1 defines the IDs.
- m13 Restore a one-line main-text pointer that the Gaussian closed form is AI-checked and that the other parts are
  author-checked.

## Most important improvements to the scientific argument (ranked)

1. **Quantify the puzzle.** The paired campaigns exist for A5 and LADDER on the same 126 starts. Request an exploratory,
   post hoc paired A5 − LADDER interval from the released outcome table, through Local with review. Without it, "close
   means" cannot be bounded, and the opening puzzle rests on two marginal numbers. Add the design sensitivity (M3) beside it.
2. **Test the call-cap account of the main learned effect.** Use the released budget curves and mechanism counts
   (tabular A2 − A0 −0.652, A2 call-cap endings, value skips 307 vs 196, keeps 775 vs 532). Discuss whether Kev's advantage
   over A2 arises from pacing calls and runs rather than from edit-specific keep decisions. This is the distinction the
   paper's title asks about.
3. **Run the information ablation before claiming the title question.** This is the aligned versus shuffled forecast under
   the common rule (runbook §4A). Otherwise retitle (M1).
4. **Add the development threshold-dispersion diagnostic** (runbook §4C step 3, exploratory). Plot the distribution of t*_n
   from A3 and A5 development forecasts around each c_d, labelled as a real development panel next to Figure 2's synthetic
   one. Climate's c_d = +2.85 and tabular's −0.8 make per-task contrasts informative.
5. **Use the verification arms as evidence about hard caps.** FIXR3 and EGATE (7 and 3 calls, adverse unadjusted
   intervals) directly illustrate the appendix verification proposition. Using them supports "why a cap changes the
   question" with real data (see B2).
6. **Report the full cost ledger for the practitioner choice** (M5): Kev SFT, selection and calibration GPU time against
   LADDER's development audits.
7. **Use the eighth page for positioning.** Cover LLM-in-the-loop HPO and BO surrogates, learning-curve and early-stopping
   predictors, and the value of information in ranking and selection, currently only in Appendix N.

## Delivery report check

These claims were confirmed independently: branch, tip and parent; the three layouts at 7 main pages with 48/47/43 total
pages; zero overfull boxes and zero undefined references; clean figure regeneration; the seven source hashes; that the
two families reject 0/8 and 0/5; and that no gate outcome is set. Two claims were not confirmed. The PDF hashes were not
reproduced, which is path-dependent and has no content consequence. "All five interpretation rows match the base
verbatim" holds against the manuscript base, not against the declared source (m8).

## Re-check 13 Dec

**Branch `writer-20261213-03-icml-review-fixes` @ `ab203ef69097611b841d3f35bbeb6462fe64e91d` (parent `8a8cc77b`). Verdict:
ACCEPTED WITH MINORS.** Reviewed in a separate detached worktree, which was not modified.

- **B1 resolved.** `results.tex` "Rules" gives FIXR3 −0.268 [−0.474, −0.061] and the sequential gate −0.271 [−0.479, −0.064].
  It states that both unadjusted intervals exclude zero in the adverse direction and that both Holm p values are 0.085.
  This is the same treatment as A5 − A2.
- **B2 resolved.** The new paragraph "What did verification cost?" reports 7.00 and 3.00 calls, means 0.237 and 0.233
  against 0.505, and all 126 replication campaigns ending at 18 runs. It says neither result survived Holm and that
  the costly-acceptance regime was not tested. "a cheap baseline to compare against" replaces "useful starting point".
- **B3 resolved.** The abstract and conclusion each carry a three-way gate conditional, prefixed "Conditional preview
  (outcome unset)", which I checked in all three PDFs. The introduction names the registered test and gives 0.36 and
  0.26. The abstract states 0/8, 0/5 and Holm p = 0.129.
- **M2 resolved.** The `app:theory` status paragraph now says that the use across edits awaits proof review, a spot
  check, numerical checks and a held-out test. The remark "Dispersion and offset (pending review)" states
  $E[w]\{\mathrm{Var}_w(t)+(E_w t-c)^2\}$ (algebra checked) and treats zero weight separately. The Figure 2 caption says
  "illustrative static cutoff" and "pending independent review". The cross-reference now points to `app:offset`.
- **M3 resolved.** Results states that +0.231 lies below the ≈0.31 first-step minimum detectable effect and gives its
  assumption.
- **M4 resolved.** The non-pass PDF has 0 `R1-` IDs and 0 calendar dates. Appendix order is now Design (A), proof status,
  theory, proofs, results, related work, then deviations, exams, compute and disclosures.
- **M5 resolved.** 0.367 and 5.494 device-hours were recomputed from
  `p4_phase2_grid_final_20261207/captures/grid.json` (SHA-256 `b2956727…`): full/pooled/kev-4b, 9 fits, sum 5.493623;
  lr 1e-4, seed 0, attempt-02 0.366842. The 396-fit total is 116.968017.
- **Minors m1–m13 resolved.** Results now uses descriptive names only, with no A0–A5 IDs. The readings table matches
  the source §6 verbatim. Figure 3 axes are labelled. Figure 4 shows (+1, −22) and (+2, −22) without overlap. The m6
  wording is corrected. Signs are harmonized.
- **Budget-pacing paragraph.** It is stated as an alternative ("could come from … These observations cannot tell us
  whether reading the edit helped") and names the matched information ablation as the test. Its counts are correct:
  +1.163 and −0.652; four of the five call-cap endings on tabular (A2 at w = 20: tabular n 14, climate n 17); 307/196
  value skips; 775/532 keeps.
- **Nothing ahead of its evidence was found.** The new related-work paragraphs make no empirical claim.
- **Numbers.** All 44 traced values are unchanged apart from added "+" signs.
- **Figures.** Regeneration is clean and the source hashes are unchanged.
- **Builds** (TeX Live 2024): non-pass, pass and stop all rc 0, with 47/47/43 pages and **8 main pages**. The Conclusion
  is on page 8 and the impact statement on page 9. 0 overfull boxes, 0 undefined references or citations, 0 BibTeX
  warnings.

**Remaining.**
- M1: the title is the author's decision.
- The introduction's power sentence omits the "headroom ≥ 1 noise unit" condition, which only the Setup section gives.
- Readings row 3 says "A4 and A5 of §4". That refers to the source proposal's sections, not the paper's. Add a note.
- Outstanding placeholders: C1, the gate, the disclosure, the 2027 style.
