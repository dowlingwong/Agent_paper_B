# Tier-E review: writer/20261210-01, D.3b results and E-SYN panels in the manuscript

Code-Commit: 1beeae65d2970de3fa32d5b11189715847bbc916
Verdict: ACCEPTED

- Task card: `tasks/writer/20261210-01-d3b-esyn-manuscript.md` (Agent_paper_B `coord/coordinator`)
- Delivery: paper_B_manuscript branch `writer-20261210-01-d3b-esyn-manuscript` @ `1beeae65d2970de3fa32d5b11189715847bbc916`
  (base `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`; remote ref verified with `git ls-remote`). Writer report
  `reports/20261210-01-d3b-esyn-manuscript.md` on `coord/writer`.
- Sources of truth: Agent_paper_B main @ `76533ec8866f54e401b30939d6b1781aa793debd`.
- Reviewer: Claude (independent tier E), using fresh clones under `/private/tmp/claude-501/rev-d3b-esyn/`. Only committed bytes were checked. No credential file was read.

## Source integrity

| Record | SHA-256 (recomputed) | Status |
|---|---|---|
| `docs/r1/reports/d3b_final_20261210/SHA256SUMS` | `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1` | matches seal. `shasum -c` OK for all 6 entries |
| `d3b_final_20261210/results.json` | `a6e88397…04be0` | as cited in `generated/numbers.tex` |
| `d3b_final_20261210/analysis.json` | `91d50b8c…18989` | as cited |
| `d3b_final_20261210/AUTHOR_TABLE.md` | `db34bf84…7fab35` | as in the writer report |
| `d3a_analysis_20261201/d3_analysis_20261201.json` | `e4218377…162b3` | as cited (LADDER source) |
| `paperC/esyn/verification_value_20261129/summary.json` | `4cce14b6…ab780` | as cited in `sections/theory.tex:54` |
| `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md` | `25960536…3aeb293af` | frozen rev 7 |
| signed D.3b note | `a6_entered: false` (line 29) | A6 is absent from the family |

## Check 1: D.3b numbers against results.json and AUTHOR_TABLE.md

All D.3b numbers come from shared macros in `generated/numbers.tex:150-175` and `:265-293`, so both preview variants show identical values. I compared each displayed value with the released JSON at 3-dp display rounding (2 dp for per-campaign usage). **No mismatch was found.**

| Contrast | Estimate | 95% t CI | 95% bootstrap CI | Raw p | Holm p | Reject | Released (rounded) |
|---|---|---|---|---|---|---|---|
| A3 − A2 | +0.097 | [−0.050, +0.244] | [−0.038, +0.246] | 0.195 | 0.391 | No | identical |
| A5 − A2 | +0.231 | [+0.028, +0.433] | [+0.045, +0.436] | 0.026 | 0.129 | No | identical |
| A3 − A0 | +0.057 | [−0.110, +0.223] | [−0.100, +0.218] | 0.503 | 0.503 | No | identical |
| A5 − A0 | +0.191 | [−0.007, +0.388] | [+0.009, +0.390] | 0.058 | 0.234 | No | identical |
| A5 − A3 | +0.134 | [−0.018, +0.286] | [−0.008, +0.287] | 0.083 | 0.248 | No | identical |

(`numbers.tex:154-165`, rendered in `sections/results.tex:93-97` and the new appendix table
`sections/appendix.tex:772-784`, `tab:d3b-inference`. `reject_holm` is false and `holm_direction` is `none` for all five.)

Arm rows (main table `sections/results.tex:99-104`; appendix `tab:closed` `sections/appendix.tex:805-806`):

| Arm | Mean Y shown | Released | Runs / calls shown | Released (worker_runs/126, llm_calls/126) | Call-cap endings shown | Released `ended_on.llm_call_cap` |
|---|---|---|---|---|---|---|
| A0 | 0.505 | 0.50461 | 20.00 / 20.28 | 20.000 / 20.278 | 0 | 0 |
| A2 | 0.464 | 0.46444 | 19.84 / 26.67 | 19.841 / 26.667 | 5 | 5 |
| A3 | 0.561 | 0.56116 | 19.87 / 26.32 | 19.873 / 26.317 | 3 | 3 |
| A5 | 0.695 | 0.69536 | 19.90 / 26.15 | 19.905 / 26.151 | 3 | 3 |

Kev sidecar (`sections/results.tex:126`): the text gives "324.79 seconds of Kev service time summed over its campaigns". The released value is 324.79061948601156, and `aggregation` confirms the service columns are sums over 126 campaigns. The text says "Kev GPU time was *unmeasured*", and the released value is the string `unmeasured`. **Correct.** The appendix compute column "GPU seconds" is proposer GPU time (`mean_proposer_gpu_seconds` 212.33 and 228.00), and the caption says so (`appendix.tex:868`). It is therefore not mistaken for sidecar GPU time.

The secondary tables were also checked against `analysis.json` and match: budget curve rows (all 56 cells: a scripted diff of mean (n) is identical), runs-to-match rows (A3 `10, none*, 15, 5, 20, none, none`; A5 `10, 15*, 20, 5, none, 15, none`; `*` = `complete: false` on tabular), mechanism rows (513/0/4.07/2.07/9.84 (124); 435/0/3.45/2.44/12.07 (124)), compute rows (22.59 s, 37279/3649 tokens, 212.33, 0.21302; 24.93 s, 36618/3632, 228.00, 2.62393), and per-node closed-loop Y for A2/A3/A5 in `tab:app-agree`. The U columns and rank agreement remain `\Cell`.

## Check 2: reading follows the declared D.3b Holm family

- The headline macro (`numbers.tex:115`) gives both A2 contrasts with "unadjusted 95% t intervals". It then states "None of the five D.3b contrasts passed Holm correction. Neither learned arm demonstrated a gain over A2 at these caps." This matches rev 7 §7.4 item 2 and `analysis.json` `readings` (`learned_gain: none`, `rule_gain: none`, row 5 for pass, fail and stop).
- `main.tex:55` sets `\LoopOutcomeSettrue\RuleGainfalse\LearnedGainfalse`, in agreement with `readings`. With `RuleGain` false, the headline at `results.tex:56` is gate-independent, so both previews give the same closed-loop reading. Row 5 (`\LoopDThreeAHeadlineRow`=5) applies for every gate verdict, as rev 7 §7.4 item 4 requires.
- The draft makes no "A5 improves" or "learned gain" claim. `results.tex:115` says "The A5 interval against A2 excludes zero before adjustment" right after the Holm p values (0.391 and 0.129). This is a true statement, it is qualified, and it is consistent with §7.3, where intervals are unadjusted and descriptive. I accept it.
- Per-arm mean Y appears without an interval in both tables, as rev 7 §7.3 requires ("Per arm: … mean Y (descriptive)").
- The 1 December qualification (`results.tex:65`) is reworded but keeps R1-D3A-READING-B's substance: row 5 applies under any gate result, and there is no equivalence or bottleneck claim. The declared row-5 wording in `tab:readings` is untouched by this diff.
- A6 exclusion is reported in `setup.tex:34`, `limitations.tex:31` and `results.tex:115`, consistent with `a6_entered: false`.

## Check 3: LADDER in the main table

`sections/results.tex:104` adds `LADDER & 20.00 / 20.23 & 0.702` inside the main decomposition table (`tab:decomp`). The caption at `:74` labels it "shown alongside A5 for descriptive context". The released D.3a analysis (`e4218377…`) gives `usage.D.3a.LADDER`: `mean_worker_runs` 20.0, `mean_llm_calls` 20.23015873, `mean_y_sigma_units` 0.70184049. **Matches** (0.702 / 20.00 / 20.23). LADDER carries no star or verdict in this table. This satisfies runbook §3 item 2.

## Check 4: E-SYN panels

`sections/theory.tex:57-64` (source comment at `:54-56`) places a `samepage` block with paragraph "A finite verification experiment" immediately after `\end{theorem}` of the fixed-price reduction (`:52`), before "Why we measure the campaign directly". `theory.tex` contains no gate conditionals. In both rendered PDFs the panel opens the left column of page 4 (lines 165-178), directly after the theorem text that ends page 3. Attribution: "Paper~C's E-SYN study \citep{anonymouscompanion}". Numbers against `summary.json` (`4cce14b6…`) and `ESYN_VERIFICATION_VALUE_20261129.md`:

- (a) Settings `nf-ni-price-1-16` and `nf-ni-price-1-8` each have `paired_seeds` 32, `all_decisions_agree` 32 and mean paired difference 0. The manuscript says "At run prices 1/16 and 1/8, both policies made exactly the same decisions on all 32 paired cases at each price." **Matches.**
- (b) Setting `informative` (q = 3/4, cost 1, `before_safe`, run cap 3) gives sequential 9/16 and one-step 3/8. Setting `delay-after-target` gives 3/8 for both (difference 0, 32/32 agree). The manuscript says "three run credits … one run … accuracy 3/4 … before the next decision, the planner earns 9/16 and the one-step reference earns 3/8. When it arrives after the final choice, both earn 3/8. These are exact means in the constructed world." **Matches**, and it is framed as a constructed example, in line with PLAN "When one-step decisions suffice" and runbook §3 item 7.

## Check 5: builds and remaining slots

Rebuilt locally from the exact commit with TeX Live `latexmk` and the README commands (`TZ=UTC`, `SOURCE_DATE_EPOCH=1796860800`, `FORCE_SOURCE_DATE=1`):

| Variant | rc | Pages (Ghostscript) | LaTeX warnings | Overfull boxes |
|---|---|---|---|---|
| gate non-pass preview | 0 | **46** | 0 | 2 (3.84 pt, 16.61 pt, appendix, pre-existing) |
| gate-pass preview (`\def\DraftGatePassed{}`) | 0 | **45** | 0 | same 2 |

This reproduces the writer's report. My PDF hashes (`d7806288…`, `523627e3…`) differ from the writer's, which I attribute to the TeX distribution. I did not treat this as a finding because page counts, logs and rendered text agree. `git diff --check 0e910ea..1beeae6` is clean. The gate macros (`\GateVerdict` = `\TBD{gate verdict}`, the gate IQM/PoI cells in `tab:gate` and `tab:ladder`) and all `\COne*` macros are still `\TBD{…}`. The diff does not touch them, and the rendered PDFs show `[TBD: …]` in each gate and C1 slot. The offline–online U columns and rank agreement remain `\Cell`.

## Check 6: no test/evaluation result, gate verdict or C1 value asserted

The diff touches no gate, C1 or test-read macro. The gate-scenario text in `results.tex:39-41` and `limitations.tex:22-30` is the pre-existing preview mechanism, flagged by the "[TBD: The gate is unread. This draft previews …]" banner. The abstract keeps `\GateVerdict` and a TBD. The introduction's gate bullet keeps its TBD. **No assertion found.**

## Findings

No BLOCKING or MAJOR findings.

1. **MINOR: D.3b design sensitivity lacks its stated assumption.** `sections/results.tex:115` says "the detectable difference at 80% power was 0.308 times the within-node standard deviation of a paired difference (the $t$ reference)". Rev 7 §7.3 defines sd(D) as *assumed* equal across nodes, with "no source", and allows the figure only "as the design's sensitivity, not as a result". R1-D3A-READING-B (3) required the analogous D.3a sentence to say "assumed common within-node SD …, two-sided t reference", and `app_design.tex:227` does so. Suggested wording: "…was 0.308 times the assumed common within-node standard deviation of paired campaign differences (two-sided $t$ reference; a design figure, not a result)." The value 0.308 = `mde_first_step_sd_units_t` 0.30846 is correct. Rev 7's prose prints "(0.309)", but the released file governs.
2. **MINOR: main-table caption does not cover the new arm block.** The caption at `sections/results.tex:74` begins "Each row is a paired difference … with its unadjusted 95% t interval". The new rows at `:99-104` are per-arm means with runs/calls and no interval. Add one clause, e.g. "The lower block gives per-arm means without intervals (descriptive). LADDER is a D.3a arm."
3. **NIT: internal labels in reader-facing text.** `sections/theory.tex:59` uses "Paper~C's E-SYN study", and `sections/results.tex:126` uses "Kev service time" without tying Kev to A5's forecast sidecar in that paragraph. Attribution is correct and required. Consider "the companion manuscript's synthetic verification study" and "A5's forecast sidecar (Kev)".
4. **NIT: inconsistent sign formatting in the main table.** This is pre-existing and outside this card. D.3a macros mix `0.060` and `+0.103` (`generated/numbers.tex:132` vs `:135`), while the new D.3b macros always sign. Harmonize when D.3a macros are next touched.

Observation (not a finding against this card): runbook §3 item 7 also asks for the stratified recorded-versus-fresh Sweep 1 summary and the digits E2 forks in the audit appendix. The writer card scoped only the two theorem panels, so those items remain open for a later card.

FINAL VERDICT: ACCEPTED @ 1beeae65d2970de3fa32d5b11189715847bbc916
