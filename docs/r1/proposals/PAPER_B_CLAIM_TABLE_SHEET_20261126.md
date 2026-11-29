**AI-assisted (Claude, writer, 26 Nov 2026). PROPOSAL, task `writer/20261126-03`. It decides nothing.** The claims,
contrasts and estimands are those of PLAN §10 (R1-ALIGN-OUTCOME, R1-D3B-UNCONDITIONAL, R1-D3-DECOMP, R1-D3-OUTCOMES2,
R1-D3-HPO-REF, R1-D3-ORDER, R1-STEP-ORDER (2)(c), (2)(d) and (3)). Where this sheet words a claim, the wording is a draft for the author.
A point that would change a claim, an estimand, an arm or a contrast is listed in §5 and goes to the author through
the design agent and the coordinator.

# Paper B: revised outline and claim-to-table sheet

Manuscript base for writer/20261129-01 is [paper_B_manuscript @ c2a7de34](https://github.com/dowlingwong/paper_B_manuscript/tree/c2a7de3456a88605ae3ac6284b33dbe3498c8ae5).
The table labels below follow the task draft in that repository. Result cells use placeholders until the applicable
release. The two cited studies motivate the design. Hu and Tang found selection-score inflation in repeated LLM
instruction search, which motivates the independent fresh-seed audit. Ding et al. attributed part of harness-search
gains to overfitting and extra test-time compute, which motivates matching the worker-run and manager-call caps.
[D.3 revision 6, §7](../authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md#7-outcome-audit-and-contrasts) ·
[Hu and Tang](https://arxiv.org/abs/2610.09239) · [Ding et al.](https://arxiv.org/abs/2610.22466)

## 1. The line from question to claim

| | |
|---|---|
| Question | At a matched budget of worker runs and manager calls, which control decisions raise the fresh-seed audited gain of a campaign, and by how much? |
| Method | Each arm controls fresh campaigns on the same instances with up to 20 charged worker runs and 80 manager calls. A0, A0R, A1 and A2 separate the rule layer from the one-step rule. A3 and A5 each replace A2's constant forecast with a learned one. |
| Primary measurement | $Y$ is the final incumbent's improvement over the start on ten fresh audit seeds in units of σ_node. Use the incumbent at the actual end of each campaign, including early finishes. Test paired differences with two-sided Holm within each declared family. |
| Secondary measurement | At 5, 10, 15 and 20 charged worker runs, $Y(w)$ is the gain of the incumbent at that checkpoint under the same audit. Table `tab:budget` reports the mean and count for each arm and node over campaigns that reached $w$. Earlier finishes count toward `missing_w` at each unreached checkpoint. |
| Claim | Each paired difference and interval measures what the rule layer, one-step rule or learned forecast adds. The declared Holm decisions determine which gains the paper can attribute to those changes. |
| Separate claim | The preregistered offline gate tests A3 and A5 against A2 on logged proposals at a declared run price. D.3b uses the frozen learned arms under every gate verdict. |

## 2. Revised outline with page targets

Pages are those of the draft build with the gate not passed (43 pages in total at `e360d425`; after the trim of 27 Nov the main text ends on page 8, which meets the target; the per-section "Draft pages" column below was measured before the trim at `6b72e27c`, about 8.7 pages; 23 Nov build: about 20 pages). The limit of the 2026 style is eight pages of main text.

| § | Section | Content | Draft pages | Target |
|---|---|---|---|---|
| — | Abstract | question, design, outcome, two results | 0.15 | 0.15 |
| 1 | Introduction | the loop; two ways to lose budget; the question; the measurement; contributions in the order closed loop, gate, C1, theory | 1.0 | 0.9 |
| 2 | Problem formulation | governed loop (E1, E2), observation model, the outcome Y, the priced objective, three levels of evidence | 0.9 | 0.8 |
| 3 | The one-step rule and its scope | Proposition (one-step index), (NF), (NI), Theorem (reduction), why the campaign is measured | 1.1 | 1.0 |
| 4 | Method | rule layer, forecast, rule, table of arms | 0.9 | 0.8 |
| 5 | Experimental design | nodes, sweeps and audits; the closed loop; the offline gate; declared readings (table) | 1.6 | 1.5 |
| 6 | Results | headline; decomposition table; learned arms; checkpoint coverage; gate table; agreement; control errors | 2.2 | 2.0 |
| 7 | Related work | three paragraphs; full text in the appendix | 0.4 | 0.4 |
| 8 | Limitations | closed loop, gate, theory, nodes and labels, open points | 0.45 | 0.4 |
| | **Main text** | | **about 8.7** | **about 8.0** |
| A–J | Appendix (as before) | deviations (now six tables), scope, further theory, proofs, further results, exams, compute, disclosures | | |
| new | Design details | DAC mapping, proxy caveat, C1 definitions, node qualification, T1 node set and pilot, sweeps, audit protocol, arms, the gate in full, closed-loop design values, hardware and timing | | |
| new | Theory moved from the main text | status note, remarks, selection bias of the record, (NF) conditions, failure examples, scope | | |
| new | Full reports | C1 in full, the ladder and gate in full for both outcomes, secondary analyses | | |
| new | Extended related work | the 23 Nov text | | |

The targets take about 0.2 page from §6 and about 0.5 page from the other sections, 0.05 to 0.1 page each. In §6:
(1) the draft prints three candidate headline readings where the final build prints one (about 0.15 page); (2) the
long placeholder notes become shorter prose. If more is needed: (3) the checkpoint means and counts go in the appendix; (4) the control-error subsection can shrink to three sentences. Elsewhere the saving is
line-level tightening. None of this changes a claim.

## 3. Claim-to-table sheet

Evidence levels: **DEV** development (training and development instances; selects and calibrates; supports no claim),
**GATE** the preregistered offline gate, **LOOP** the closed loop D.3, **LOG** logged sweeps scored against audits
(C1), **PROOF** a mathematical statement. "Step" is the step of `canon/PAPER_B_PLAN.md` §4 whose completion fills the
macros. The audit and budget controls named below apply as follows.

| Control | Audit and budget |
|---|---|
| D.3 terminal | Independent ten-seed audit of the final incumbent and start, with the same seeds within each pair and gain scaled by σ_node. Seven primary T0 nodes, paired starts and instances, 20 charged runs and 80 manager calls per arm. Replicates consume runs and skips consume calls. Table `tab:closed` reports actual use. |
| D.3 checkpoint | Same audit and caps as D.3 terminal. Audit the checkpoint incumbent, use each arm/node's reached campaigns for the mean and count, and keep unreached values missing. Different campaigns may reach different checkpoints. |
| D.3 reference | Same T0 instances, starts, run cap and terminal audit. Random search and SMAC3 replace the manager and follow their declared proposal accounting. |
| D.3c | Fresh-seed terminal audit on disjoint T1 campaigns. Use the matched budgets and compute reporting in its own approved declaration when available. |
| Offline gate | Frozen logged test instances, evaluation-block audits and a common price of 0.1 σ_node per run. The one-step utility is scored on proposals already logged. |
| Sweep audit | Score the default loop's logged decisions against fresh-seed audited increments. Keep the observed run accounting and disclose the eligible instances and audit-seed blocks, including a partial release if applicable. |
| Development | Use authorized train/dev instances and audit blocks for selection and calibration. Use committed pilot and noise-floor records for design figures. |

### 3.1 Closed loop (headline; R1-ALIGN-OUTCOME)

| # | Claim as the paper words it | Contrast | Table or figure | Level | Macros | Filled after | Audit and budget control |
|---|---|---|---|---|---|---|---|
| L1 | What the rule layer adds under the default keep rule | A0R − A0 | `tab:decomp` row 1; `tab:closed` | LOOP, confirmatory (D.3a family) | `\LoopDAZeroRvAZero`, `\LoopYAZero`, `\LoopYAZeroR` | step 9, D.3a (needs steps 6–8) | D.3 terminal |
| L2 | What the one-step rule adds once the rule layer is in place | A2 − A0R | `tab:decomp` row 2 | LOOP, confirmatory (D.3a) | `\LoopDATwovAZeroR`; mean in `tab:closed`: `\LoopYATwo` | step 9, D.3a | D.3 terminal |
| L3 | The one-step rule without the rule layer; both together | A1 − A0; A2 − A0 | `tab:decomp` rows 3–4 | LOOP, confirmatory (D.3a) | `\LoopDAOnevAZero`, `\LoopDATwovAZero`; mean in `tab:closed`: `\LoopYAOne` | step 9, D.3a | D.3 terminal |
| L4 | What a learned forecast adds to the rule-based arm | A3 − A2; A5 − A2 (also A3 − A0, A5 − A0) | `tab:decomp` rows 5–6; `tab:closed` | LOOP, confirmatory (D.3b family) | `\LoopDAThreevATwo`, `\LoopDAFivevATwo`, `\LoopDAThreevAZero`, `\LoopDAFivevAZero`, `\LoopYAThree`, `\LoopYAFive` | step 9, D.3b (needs step 5's arms-frozen record; not the gate verdict) | D.3 terminal |
| L5 | The two full forecasting arms against each other (model and input differ) | A5 − A3 | `tab:decomp` row 7 | LOOP, confirmatory (D.3b) | `\LoopDAFivevAThree` | step 9, D.3b | D.3 terminal |
| L6 | Three rules from the literature at the same budget, charged for their runs | FIXR3, EGATE, LADDER − A0; LADDER − A2 | `tab:closed` | LOOP, confirmatory (D.3a) | `\LoopYFixR`, `\LoopYEGate`, `\LoopYLadder`, `\LoopDFixRvAZero`, `\LoopDEGatevAZero`, `\LoopDLaddervAZero`, `\LoopDLaddervATwo` | step 9, D.3a | D.3 terminal |
| L7 | Audited progress, coverage, compute use and mechanism counts | none (descriptive) | §6.1 prose (the macros); `tab:budget` (per-arm/per-node checkpoint means and counts), `tab:app-mech` (cost and mechanism counts) | LOOP, descriptive (R1-D3-OUTCOMES2 (a)–(d)) | `\LoopBudgetPending`, `\LoopRunsToMatch`, `\LoopDupShareAZero`, `\LoopRuleSkips`, `\LoopValueSkips` | step 9 and the Y(w) audits | D.3 checkpoint. Use actual spend and mechanism counts. |
| L8 | Classical configuration methods as the proposer | none (descriptive rows) | `tab:closed`, last block, with checkpoint means and counts if released | LOOP, descriptive, optional | `\LoopYRandom`, `\LoopYSmac` | the HPO reference unit; enters only if complete (R1-STEP-ORDER (2)(c)) | D.3 reference |
| L9 | Code-level edits: A0, A2, A3, A5 on three T1 nodes | A2, A3, A5 against A0, paired, descriptive, no test | §6.1 prose (the macro); `tab:app-tone` | LOOP, descriptive, optional | `\LoopTOneSummary` | step 9, D.3c (needs step 4 for the labels, step 5 for the frozen A3 and A5, and its scoping memo, pre-declaration and authorisation note, R1-D3-ORDER) | D.3c |
| L10 | Decision-focused fine-tuning, only if it was trained after a gate that passes (R1-D3-MIN, unchanged) | A6 − A5 | `tab:closed` (conditional A6 row to add if entered); appendix `app:closed` | LOOP, D.3b family if A6 enters | none | step 9, D.3b, after A6's own frozen record and signed D.3b note | D.3 terminal if the signed note includes A6 |
| L11 | Design values of the closed loop | — | §5.2 and `tab:closed` | committed design values, checked against the signed pre-declaration | `\LoopW`, `\LoopCalls`, `\LoopInstances`, `\LoopAuditK` | step 7 | D.3 terminal, declared design |
| L0 | The headline sentence (one of five readings) | set by L3, L4 and G1 | §6 "Headline"; `tab:readings` | LOOP + GATE | `\LoopHeadline`; switches `\ifRuleGain`, `\ifLearnedGain`, `\ifGatePassed` | steps 5 and 9 | D.3 terminal and offline gate |

### 3.2 Offline gate (the one-step claim; R1-SWEEP2-PREREG, unchanged)

| # | Claim | Contrast | Table or figure | Level | Macros | Filled after | Audit and budget control |
|---|---|---|---|---|---|---|---|
| G1 | A learned per-proposal forecast improves one-step decisions on logged proposals against A2 | A3 and A5 against A2: IQM of gap closed, PoI; Holm, one read | `tab:gate` (main); `tab:ladder` (appendix) | GATE, confirmatory | `\GateVerdict`, `\GatePassingArms`, `\GateHolmFirst`, `\GateIQMAThree`, `\GatePoIAThree`, `\GateIQMAFive`, `\GatePoIAFive`, `\GateReadDate`, `\GateEligibleNodes`, `\GateExcludedNodes`, `\GateDupLeftOut`, `\TOneNodesUsed` | step 5 (the one read) | Offline gate |
| G2 | The ladder and the secondary analyses | none (descriptive) | `tab:ladder`, `tab:sens`, `tab:loso`, `tab:app-gate-nodes`, `tab:app-secondary`, `tab:app-lono`, `tab:app-sweep1` | GATE, descriptive | table cells (`\Cell`); also `fig:ladder` | step 10 (test release, post-freeze reads). `tab:app-secondary` still carries a placeholder on whether its test reads are inside the preregistered scope, and a TabPFN column whose information-matched form is cut (R1-SUBMISSION-CUTS); both are checked before the read | Offline gate, applicable secondary release |
| G3 | If the gate does not pass: how far per-proposal thresholds spread around A2's | none (an estimate, not a bound on learning) | `tab:app-dispersion` | GATE, descriptive | `\DispBoundAThree`, `\DispBoundAFive` | step 10 | Frozen thresholds on the released test proposal features |
| G4 | The gate's power, as simulated | — | §5.3 | committed fact | `\GatePowerMain`, `\GatePowerSmallTOne`, `\GatePowerEffect` | filled | Design simulation under the declared gate size and price |

### 3.3 The two levels together

| # | Claim | Contrast | Table | Level | Macros | Filled after | Audit and budget control |
|---|---|---|---|---|---|---|---|
| X1 | Whether the arms order the same way offline and in the loop | none (rank agreement) | §6.3 prose (the macro); `tab:app-agree` (cells) | GATE + LOOP, descriptive (R1-D3-OUTCOMES2 (e)) | `\LoopRankAgreement` | steps 9 and 10 | Offline gate and D.3 terminal |
| X2 | Whether learning matters more with code-level edits | A5 − A3 and A5 − A2 by tier | `tab:app-tier` | GATE, descriptive (R1-D3-OUTCOMES2 (f)) | table cells | step 10 | Offline gate, stratified by edit tier |

### 3.4 Supporting evidence and theory

| # | Claim | Table | Level | Macros | Filled after | Audit and budget control |
|---|---|---|---|---|---|---|
| C1 | Control errors of the default loop against audited increments: false keeps, missed keeps, record bias, wasted runs; two proposers. Supporting, not a first measurement (R1-C1-POSITION) | §6.4; `tab:c1`, `fig:c1`, `tab:app-dup` (appendix) | LOG, descriptive, definitions signed before any rate is computed (R1-POSTFREEZE-READS) | `\COneHeadline`, `\COneFalseKeepSOne/STwo`, `\COneFalseKeepRange`, `\COneMissedKeepSOne/STwo`, `\COneRecordBiasSOne/STwo`, `\COneWastedSOne/STwo`, `\COneDupSOne/STwo`; `\COneHeadline` is in the introduction and `\SweepTwoAuditCounts` in the design appendix | step 10; the partial form if the T0 test release row does not exist when the paper is assembled | Sweep audit |
| C1c | The audit can see a known effect (positive control) | `tab:app-controls` | accepted noise-floor runs, descriptive, optional (R1-CONTROLS-ROW; R1-STEP-ORDER (2)(c)) | `\COnePositiveControl` | merge of the reviewed controls unit | Paired fresh-seed audit of a prespecified effect |
| T1 | The one-step rule under a run price | Proposition `prop:onestep` | PROOF (source author-checked; closed form AI-checked) | — | disclosure wording is the author's | Fixed run price and the stated observation model |
| T2 | When the rule is optimal for the campaign | Theorem `thm:reduction` | PROOF (source author-checked) | — | one comparison of the manuscript wording with its source is still open | Fixed run price with the stated noise and independence assumptions |
| T3 | Why the campaign is measured: reused incumbent score, ledger-reading proposer, hard budget | §3 scope; appendix: `prop:bias`, `prop:failures` | PROOF, in the appendix: `prop:bias` and `prop:failures`(a) AI-checked under R1-PROOF-POLICY; `prop:failures`(b) AI-checked as worded, with an author-checked source | `\CRNThresholdShiftDigits` | the T5 correction round on `main` | Observation model and the hard campaign caps |
| D1 | Forecast skill that selected each learned arm | `tab:app-devskill` | DEV | table cells | step 5 (arms-frozen record) | Development |
| N1 | Noise floors and the screening funnel | `app:nodes` (design appendix) | committed records | `\NoiseFloorTable` | step 1 (expansion nodes; the eight nodes' floors are sealed) | Development |

Unused in the text after the restructure: `\ResultOfflineGate`, `\ResultNoiseFloor` (kept from the skeleton).

Correction round, 26 Nov 2026: the eighteen MINOR findings and the notes of
`docs/r1/reviews/PAPER_B_CLAIM_TABLE_SHEET_REVIEW_20261126.md` (ACCEPT WITH MINOR) are applied in this file.

## 4. Arm contrasts and what each one identifies

| Contrast | Identifies | Does not identify |
|---|---|---|
| A0R − A0 | the rule layer (skip duplicates and detectable no-ops) under the default keep rule | anything about noise-aware decisions |
| A2 − A0R | the one-step rule with one constant forecast per node, once duplicates are removed | which of the two thresholds acts. If the screen with a constant forecast makes no value skip at g = 0.1 σ_node (the proposal's §2 M2 reports this for the Track S pilot, R1-TRACKS-STOP4-END; engineering data, not a result), this is the keep threshold alone; the mechanism counts say so |
| A3 − A2, A5 − A2 | a per-proposal forecast in place of the constant forecast, same rule and rule layer | the cause of a difference between A3 and A5 |
| A5 − A3 | the difference between the two full forecasting arms | model family against input: A5 reads the proposal text (on T1 an excerpt of the diff) and A3 does not |
| A1 − A0 | the one-step rule without de-duplication | — |
| A2 − A0 | rule layer and one-step rule together. This contrast sets `\ifRuleGain` and so the headline reading | which of the two parts the gain comes from; that is A0R − A0 and A2 − A0R |
| (A2 − A0R) − (A1 − A0) | the interaction of rule layer and one-step rule | **not a declared contrast.** The paper does not report it unless the pre-declaration adds it |

## 5. For the author to confirm or decide

Items 1, 2, 2a, 2b, 7 and 8 are settled by R1-D3-PREDECL-R4. Other items remain for review.

1. **Rule and learned gains.** In each two-sided family, Holm must reject a contrast with a positive estimate. Rule
   gain uses A2 − A0. Learned gain uses A3 − A2 or A5 − A2.
2. **The fifth reading.** The venue recommendation stays in the plan. The manuscript states that A2 showed no
   demonstrated gain, reports any harm and gives any separate learned gain over A2 with its interval.
2a. **Rule layer alone.** If A2 gains over A0 and A0R gains over A0, with no favourable rejection of A2 − A0R,
   the manuscript credits de-duplication and states that the one-step rule adds no demonstrated gain.
2b. **Statistical gate STOP.** The manuscript records the reason without a gate verdict and reads the closed-loop
   contrasts on their own.
3. **The contribution order and wording** in the introduction (the order follows R1-ALIGN-OUTCOME; only the wording
   is open): closed-loop decomposition; offline test of the
   one-step claim; control errors as supporting evidence; the rule and its scope.
4. **The abstract** (drafted; it was a placeholder before) and the **title** (27 Nov: option 1 is set in `main.tex`, on the coordinator's record that the author chose it). Options, in `main.tex` as a comment:
   (1) *Which Control Decisions Pay? A Matched-Budget Decomposition of a Governed Autoresearch Loop*;
   (2) *What Noise-Aware Control Buys an Autoresearch Loop at a Fixed Budget*;
   (3) *De-duplication, Noise-Aware Keeps and Learned Forecasts: Auditing the Control of Autoresearch Loops*;
   (4) the present title. Recommendation: (1), since the present title names the framing and not the question.
5. **The section title "The One-Step Rule and Its Scope"** and the move of the selection-bias proposition and the
   failure examples to the appendix. The main text keeps two statements, both with an author-checked source.
6. **How the proof status is disclosed** (R1-PROOF-POLICY fixes what must be said; the wording is open; the note is now at the start of the theory appendix).
7. **Offline–online agreement.** Per node for A2, A3 and A5. A0 and A1 can join if the post-freeze test rows exist.
8. **D.3 design sensitivity.** Appendix design details give the detectable differences at the first Holm step under
   the signed design assumptions.
9. **The disclosure row on incidental terminal output from sealed files** (R1-P4-TESTPLAN-DECISIONS, P4-INCID A) is
   worded from the runner report. That it is cited is decided (P4-INCID A); confirm the wording.
10. **Committed facts used in the text:** 3,274 duplicates among 4,999 replayed proposals of sweep 1 (introduction),
    and the T1 pilot's 126 of 180 proposals run, 0.62 to 0.82 per node (appendix; an engineering pilot, cited as a
    pilot). Confirm that the pilot may be quoted. External-source audit (writer/20261127-01, R1-C1-POSITION):

    | Figure in the earlier draft | Primary source inspected | Disposition |
    |---|---|---|
    | 49.9% of exact-neutral candidates kept | [Jalaian and Dasari, NeurIPS workshop abstract](https://neurips.cc/virtual/2026/156529). The abstract attributes the rate to best-of-one replay on repeated runs of a distillation and quantisation pipeline. | Removed from the introduction and related-work appendix. [OpenReview PDF](https://openreview.net/pdf?id=ST7MiylIdO) returned a verification challenge; a PDF page and sentence could not be verified. |
    | 2.7 times the meaningful-effect threshold | [Grover, NeurIPS workshop abstract](https://neurips.cc/virtual/2026/157611). The ratio refers to the expected apparent gain from selecting the best of 32 nanoGPT runs. | Removed from both sections. [OpenReview PDF](https://openreview.net/pdf?id=x3lY2QO0Xe) returned a verification challenge; a PDF page and sentence could not be verified. |

    The manuscript retains qualitative findings supported by the abstracts. The bibliography gives the author names from the same event pages.

### Decisions of 27 November

- R1-D3-PREDECL-R4 resolves items 1, 2a, 2b, 7 and 8 above. Revision 4 §7.4 defines favourable rejections, attribution to the rule layer, and a statistical gate STOP. A learned gain in row 5 is reported with its interval. An unfavourable rejection is reported as harm. The matching method and reading templates are in papers/r1. The sensitivity figures (0.319 and 0.304 times the assumed within-node standard deviation of the paired difference) describe the design at Holm's first step with 80% power.
- R1-G5-S9 separates the MLGym expansion tasks in the arms and gate from the separately reported 1GC tasks. R1-G5-TAILS and R1-G5-P11 set the pre-label tail choices and the timing of host checks. R1-D3-VERIFY-SEED requires a disjoint verify-seed block. Realised populations, effect sizes and the frozen-declaration bindings remain open.

## 6. For the design agent and the coordinator

- The author settled the contrast families, readings, reference-rule settings, repeat charging and detectable
  difference in revision 4. Frozen revision 6 defines the outcome. The applicable launch bindings and result releases remain pending.
- The outcome-table unit of the D.3 chain should write the macros of §3.1 by name into `generated/numbers.tex`, block (b2).
- For `tab:budget`, use `secondary[stage].budget_curve[arm][node][w]` from the applicable released analysis.
  The fields `mean` and `n` fill each cell in that order. An absent mean with zero coverage is shown as a blank
  mean and count 0. A campaign ending before a checkpoint has a null entry in `y_raw_w` and increments the
  summary's `missing_w` count. The primary $Y$ uses the final incumbent at the actual stopping point. Read the checkpoint table as
  progress under the declared caps. If A6 enters under the signed D.3b note or the optional HPO reference is
  complete and reviewed, extend its results accordingly.
- If the screening measurement adds a further rule arm (the "seventh" of R1-D3-CHOICES (1); the eighth since A0R), `tab:arms`, `tab:closed`, the family in
  §3.1 and this sheet change together.
