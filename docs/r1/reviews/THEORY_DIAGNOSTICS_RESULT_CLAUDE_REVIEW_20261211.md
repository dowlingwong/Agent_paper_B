# Tier-E review: P1/P2 theory diagnostics result (compute/20261211-01, round 204)

Code-Commit: 4d1c36728a6c0aaf482e76a62071355be7554bb3
Verdict: ACCEPTED WITH CONDITIONS

Reviewer: independent tier-E (Claude), AI-assisted. I reviewed only committed bytes and outputs:

- the deliverable `docs/r1/reports/theory_diagnostics_20261211/` at `4d1c3672`;
- the module `r1/c3/theory_diagnostics.py` at handoff `e35fbd69`, sha256 `3ca473f3…cd601`, which matches the
  record's L22;
- card `tasks/local/20261210-04-theory-diagnostics-p1-p2.md` on `coord/coordinator`;
- handoff review `090af7aa`;
- Compute report `reports/20261211-204-theory-diagnostics.md` on `coord/compute` @ `988e3196`;
- inventory `09634f73` and my inventory review `62740942`.

I opened no label rows, test labels, evaluation values, sealed paths or credentials, and I ran nothing on data.
`shasum -c SHA256SUMS` passes for all 12 files. The attempt a and attempt b preflight JSON and Markdown are
byte-identical (`712cdaf5…`, `62484f70…`). `test_label_or_evaluation_value_read` is `false` in the run JSON.

Below, "td.py" means `r1/c3/theory_diagnostics.py` @ `e35fbd69`. "RECORD" means
`docs/r1/reports/theory_diagnostics_20261211/RECORD.md` @ `4d1c3672`.

## Summary

The run executes the declared procedure faithfully. All seven conditions of the card are implemented and
visible in the outputs. The reported numbers are what the code computes.

The P1 result is formally "adds value: false" in both sweeps. But its negative sign, with intervals that
exclude zero, is not a finding about information in outcome history. The augmented model predicts worse at
every node, by factors of up to about 22, and the equal-node mean is driven by two or three heavy-tailed nodes.
This pattern points to an estimation failure of the fixed linear recipe on sparse, heavy-tailed
standardized history columns. My inventory review did not anticipate this weakness of the fixed recipe either.

P2 is "not estimable" because of a declared support rule, not because of a defect. That rule needs both
memory-mode cells per node, and the no-memory campaigns yield too few labelled adjacent comparisons.

One required disclosure is missing: the coordinator-classified 10 Dec preflight scope incident.

Conditions for Writer use are listed at the end.

## (1) Conformance with the coordinator conditions

| Condition | Evidence | Result |
|---|---|---|
| Instance-grouped cross-fit over the 9 train+dev instances per node; train→dev only as sensitivity | td.py L1249–L1277 refuses a node without exactly 9 roots and 3 non-empty folds. The fold rule is `sha256('theory_diagnostics_p1/v1:'+instance) % 3`. Fold sizes are 1–5 per fold (sweep 1 `openml_climate` fold 1 has 1 instance). Train→dev is at L1279–L1300. | PASS. Note: one model is fit **per node** (L1250), not one per sweep with a node token as the inventory L35 said. The card's "per node" wording allows it, but the METHODS text ("over nine train+dev instances per node") does not say so plainly. |
| Resampling unit = P3 instance with both modes; no cross-sweep interval | `_bootstrap_p1` L1136–L1192 draws instances within node, takes the equal-node mean, and counts duplicate draws as distinct roots. Root values are instance means over rows of both modes (L1113–L1128). Sources are analysed separately. | PASS |
| One primary estimand, equal-node pooled over 7 primary nodes, per sweep, no combined verdict; P1 reading = lower bound > 0 | Run JSON `primary_estimand` and `reading_rule`; `_pool_p1_scored` L1235–L1247. I recomputed Sweep 1 from the per-node points: (−127.363 − 0.000184 − 3.8384 − 0.000542 − 0.02295 − 0.01273 − 10.8449) / 7 = −20.2975, which matches. | PASS |
| P2 on train+dev; within r and within − boundary with intervals | METHODS `p2.primary`; run Markdown P2 tables | PASS (estimability: see (3)) |
| Inputs pinned | td.py L104–L122: proposals `b713c423…` / `379b17ca…`, indexes `812468e2…` / `b4697c49…`, receipts `f06e37a9…` / `de95b218…`. RECORD L9–L10 gives the authority rows (R1-SWEEP1-CLASSIFY exists in PLAN). | PASS |
| Label-free preflight first; raw ledgers outside sealed paths | RECORD L31: 144/144 train/dev roots per sweep, `raw_ledger`, 0 label reads. The fallback was not triggered. | PASS |
| `sigma_node` equality at the join | td.py L807–L808 raises on mismatch; the join report has `sigma_equality_required: true`. 869/869 and 1,272/1,272 rows joined one-to-one. | PASS |
| Position = ordinal of the attempt in the ledger; tokens and standardized inputs listed | td.py L900–L935 checks the position against `budget_index`. The token templates and the standardized inputs (`cur:position`, `aug:slot<j>:delta_z`) are in the run Markdown "Methods". | PASS |
| Do not run `ni_masking.py` | Not imported anywhere in td.py. Labels come only from `traindev_labels`. | PASS |
| A4 firewall | RECORD L14–L15; AUTHORITY in td.py; the outputs are on a branch only. | PASS |

## (2) Is the P1 scale sane, and where does the interval come from?

**What −20.3 measures.** The number is not a sum. For each scored row the code computes
(z − ŷ_proposal)² − (z − ŷ_augmented)², with z = `delta_label / sigma_node` (td.py L1195–L1205). It then
averages these within each P3 instance over rows of both modes, averages instances within node, and averages
the seven nodes (L1113–L1128, L1172–L1176). So −20.3 is an equal-node mean difference in out-of-fold MSE,
in squared node-noise units.

**The interval follows the declared resampling.** It comes from 10,000 paired instance resamples within node,
PCG64 seed 20261210, with the fitted models held fixed. That is the declared procedure, so the interval
excludes fit variability by design.

**The scale is not comparable across nodes.** In Sweep 1 the proposal-model MSE per node ranges from 0.0008
(`openml_breast_w`) to 35.0 (`digits_mlp`), about five orders of magnitude. The equal-node mean of raw
squared-error differences is therefore effectively a `digits_mlp` + `tabular_mlp` (+ `openml_climate`)
estimate. In Sweep 1, `digits_mlp` alone contributes −18.2 of the −20.3. In Sweep 2, `tabular_mlp` contributes
−17.6 of the −21.2. This is the declared estimand (inventory and my conditions), so it is not a run defect.
But the pooled number must not be read as a typical node effect. Five of seven Sweep 1 node estimates have
magnitude below 4, and four are below 0.03.

**The sign reflects estimation, not information.** The augmented model has the larger loss at **every** node
in both sweeps, wdbc included. The ratios of augmented to proposal loss are:

| Sweep | Ratios |
|---|---|
| Sweep 1 | 1.2 (`breast_w`), 1.06 (`credit`), 1.4 (`ionosphere`), 1.5 (`sonar`), 3.7 (`climate`), 4.6 (`digits_mlp`), 1.45 (`tabular_mlp`), 6.0 (`wdbc`) |
| Sweep 2 | up to 22 (`tabular_mlp`), 8.7 (`climate`) |

In the train→dev sensitivity, Sweep 2 `openml_climate` reaches −33,243.

Uniform degradation of this size is not what a model gains or loses from a few informative columns. It is
what a linear model does when it extrapolates on inputs that are much larger at scoring time than in training.
The recipe makes that likely:

- one `aug:slot<j>:delta_z` column per earlier slot;
- each column standardized by its own train-only mean and SD over the few train rows where slot j exists
  (td.py L1001–L1031), so late slots have tiny support and small SDs;
- `delta_vs_best / sigma_node` is heavy-tailed, and there is no winsorizing;
- a fixed `Ridge(alpha=1.0)` on about 80 training rows per fold.

I did not run anything on data, so this is an inference from committed outputs and code, not a demonstration.
In the no-memory mode the descriptive row-weighted Sweep 1 improvement is +0.90. Again, this is not a result.

**Reading.** The declared rule gives `adds_value_beyond_estimation_error = false` for both sweeps. That is the
correct formal readout. It is a non-informative masking test: no evidence that executed results add
predictive value under this encoding and model. It does not establish (NI), as the appendix itself says. It
also does not show that outcome history "hurts", because the negative interval describes this estimator's
failure.

## (3) Why P2 is "not estimable"

The cause is the declared rule, not a defect. `_p2_node_summary` (td.py L1678–L1720) averages the two memory
modes within a node. It marks the node `undefined` unless **both** the `none` and `append_only_summary` cells
are supported, meaning at least two represented roots and non-zero variance at both positions, for both
within and boundary pairs. The rule is in METHODS (`p2.estimand`), was in the accepted implementation
`b570fc3c`, and was unchanged at the reviewed handoff `e35fbd69`.

It is stricter than inventory L49, which pooled "cells with both estimates". But it is a reasonable reading of
card condition 3 (an equal-node summary), and it was accepted before the run.

The binding constraint is coverage in the no-memory mode. Each node has only 13–25 labelled no-memory rows
across 9 instances (Sweep 1 coverage table). Most no-memory proposals are duplicates or no-ops, which carry no
audit label: 1,657 of 2,526 Sweep 1 train/dev table rows are unlabelled. So adjacent labelled within-spell
pairs are rare: 0–6 roots per node in `none`. Every `append_only_summary` cell is supported in both sweeps
(7/7 nodes).

The Sweep 2 "pooled" P2 is therefore a single-node estimate (`openml_sonar`), not a seven-node summary. Its
intervals are very wide (within − boundary −0.34, [−1.01, 0.73]).

For context only: the unpooled `append_only_summary` cells point in opposite directions in the two sweeps.
Sweep 1 has within r positive at 6/7 nodes and within − boundary positive at 7/7. Sweep 2 has within r near
0 and within − boundary negative at 6/7. These cells have no intervals in the outputs, are post hoc as a
grouping, and must not be reported as the P2 result.

## (4) Disclosures

| Item | Status |
|---|---|
| Attempt a (shallow-clone setup refusal) | Disclosed (RECORD L34–L47, `attempt-a-setup-refusal/SETUP-REFUSAL.md`). Outputs preserved; the preflight is byte-identical to attempt b; the release guard refused before any label row was returned. Adequate. |
| F4 full-byte proposal-table read | Disclosed: RECORD L10, METHODS `scope`, and run JSON `proposal_table_byte_scope` ("read only for the required SHA-256 pin; non-train/dev lines are skipped by proposal id before JSON row parsing and are not retained"). Adequate. |
| 10 Dec preflight scope incident | **Missing.** The card requires it to be "listed in the diagnostics report's disclosures": 288 committed sweep-1 root ledgers, including 144 test-instance search ledgers, were globbed before the P3 filter; the coordinator classified it as a procedural scope deviation with no exposure. It appears nowhere in RECORD, the run/preflight outputs, or the Compute report 204. |
| `openml_wdbc` sensitivity | P1 is reported separately and outside the primary pool (RECORD L64–L68, L96). The P2 wdbc sensitivity listed in METHODS is not shown in RECORD's P2 section; it should be stated or marked unavailable. |
| Per-node model fitting | Not explicitly disclosed as a departure from inventory L35. Should be stated, since it shrinks training size and plausibly worsens the P1 failure mode. |
| Review status | RECORD L135–L139 correctly claims no independent review. |

## Findings

| ID | Severity | Location | Finding |
|---|---|---|---|
| R1 | Major (interpretation) | RECORD L70–L100; report 204 L1, L36–L39 | The P1 negative interval reflects an estimation failure of the fixed augmented recipe: uniform degradation at all nodes, up to about 22×, with sparse per-slot standardization and heavy-tailed inputs (td.py L1001–L1031, L900–L935). The report title "answers 'no improvement'" is acceptable. Any reading that history is uninformative or harmful, or that the result supports (NI), is not. |
| R2 | Major (disclosure) | RECORD (absent); report 204 (absent) | The 10 Dec preflight scope incident is not disclosed, although the card requires it. |
| R3 | Minor | RECORD L76–L96; run JSON `primary_estimand` | The declared equal-node mean of raw z² differences is dominated by one or two nodes, whose scales differ by about 10⁵. It must be reported with per-node values or the node-count caveat, not as a typical effect. |
| R4 | Minor | RECORD L104–L120; td.py L1678–L1720 | P2 is not estimable by the declared both-modes rule. Sweep 2's pooled value covers one node. Report it as such. |
| R5 | Minor | td.py L1249–L1250; METHODS `p1.primary` | One fit per node, a departure from inventory L35, is not explicitly disclosed. |
| R6 | Low | RECORD P2 section | The P2 `openml_wdbc` and distinct-candidate sensitivities are not summarised in RECORD. |
| R8 | Low | RECORD L65; report 204 L87 | The fold cluster counts are stated as "2–5 instances per fold". The run JSON shows `openml_climate` folds {3, 1, 5}, so one fold has a single instance. Correct the record. |
| R7 | Low | — | Any later robustness rerun (winsorized or rank-transformed history inputs, a stronger fixed penalty, a pooled-node fit) would be post hoc after seeing the results. It needs its own declaration and must be labelled exploratory. It must not replace the declared readout. |

## Conditions

1. **R2.** Compute or the coordinator adds the 10 Dec scope-incident disclosure, with the coordinator's
   classification, to the diagnostics record before any Writer use. A docs-only addendum is sufficient.
2. **R1, R3, R4, R5.** Writer uses only the wording below.
3. Outputs stay firewalled from A4 as recorded.

## What Writer may state

All statements are descriptive, on released development (P3 train + dev) data, with no confirmatory reading.

- **Masking check.** "A pre-specified ridge forecaster given past executed results in addition to the
  proposal history did not predict the audited increment better out of sample than the same forecaster
  given the proposal history alone, in either sweep. This was measured by three-fold instance-grouped
  cross-fitting over 9 instances per node, seven nodes. The equal-node mean change in squared error, in
  node-noise units, was −20.3 for Sweep 1 (95% instance-bootstrap interval −49.9 to −3.8) and −21.2 for
  Sweep 2 (−51.0 to −1.5); negative values mean the augmented forecaster was worse. It was worse at every
  node, and the means are driven by two or three nodes with heavy-tailed increments. We read this as an
  estimation failure of the augmented linear forecaster. The check therefore provides no evidence against
  (NI) under this encoding and does not establish (NI)."
- **Residual check.** "The within-spell residual comparison was not estimable under the declared rule, which
  requires both memory modes per node. Labelled adjacent comparisons are rare in no-memory campaigns. In
  Sweep 1 no node qualified. In Sweep 2 only one node qualified, giving a within-minus-boundary difference
  of −0.34 (95% interval −1.01 to 0.73)."
- Status lines: checks 1, 2 and 5 are pending; the remaining appendix result slots stay open.

## What must not be claimed

- That (NI) or (NF) holds, is supported, or is "consistent with the data" on the strength of P1.
- That executed-result history is uninformative, or that it harms prediction.
- That residuals are or are not correlated within incumbent spells, or that shared error is absent.
- A seven-node P2 summary, or the unpooled append-only cell pattern as a result.
- The train→dev or unseen-pair magnitudes (for example −4,797) as effect sizes.
- Any use in A4 design, selection or materials before the A4 freeze or signed omission.
- Any "test", "confirm" or "significant" language.

FINAL VERDICT: ACCEPTED WITH CONDITIONS @ 4d1c36728a6c0aaf482e76a62071355be7554bb3

## Addendum (11 Dec 2026): Compute record addendum and Writer appendix text

Scope. This is a follow-up check of the two items below.

(a) The Compute docs-only addendum: branch `compute-20261211-addendum-205` @
`af46ec21fa3b79d5385d07a7ee58ddf186b46cae`, with report `coord-compute-report-20261211-205` @ `fc4f66c0`.

(b) The Writer appendix change: manuscript `dowlingwong/paper_B_manuscript`, branch
`writer-20261211-01-diagnostics-wording` @ `729bcc7f7bb554e47deebe997b4c99bd2d443e79`, based on manuscript
main `0e910ea0`, as named in the Writer report `writer-report-20261211-01-diagnostics-wording` @ `23717e8b`.

As before, I read committed bytes only and opened no label, test or evaluation data.

### (a) Compute record addendum @ af46ec21

The branch adds exactly two files to `4d1c3672`: `ADDENDUM_20261211.md` and `SHA256SUMS.addendum`. The
addendum's sha256 `169e3429…81da` matches its manifest. The original record files are unchanged.

| Finding | Addressed? | Evidence |
|---|---|---|
| R1 | Yes | L33–L44: "not evidence that ... history is uninformative or harmful", "does not establish (NI)", read as an estimation failure of the fixed recipe. |
| R2 | Yes | L17–L31: the 10 Dec incident (288 sweep-1 root ledgers, 144 of them test-instance, globbed before the P3 filter; counts and hashes only, nothing retained). The coordinator's classification is quoted. The addendum states that the recorded run opened only the 144 train/dev roots. The cited test `test_preflight_never_opens_test_instance_ledger_paths` exists at `e35fbd69` (`r1/tests/test_c3_theory_diagnostics.py` L123). |
| R3 | Yes | L46–L57: the dominant-node table (−18.2 of −20.3; −17.6 of −21.2). "Five of seven below 4, four below 0.03." Sensitivity magnitudes are not effect sizes. |
| R4 | Yes | L59–L65: P2 is a single-node estimate; the append-only cell pattern is post hoc and not the result. |
| R5 | Yes | L67–L71: per-node fitting is disclosed. |
| R6 | Yes | L73–L85. I checked the numbers against the run JSON: wdbc append-only within 0.157399 (52 pairs, 9 roots) / −0.178630 (66, 9); boundary 0.281078 (9, 7) / 0.186847 (11, 5); none-mode reasons; distinct-candidate pooled points 0.272194 (7 cells) and −0.008313 (8 cells). All match. |
| R7 | Yes | L94–L98 |
| R8 | Yes | L87–L92: fold sizes 1–5, `openml_climate` {3, 1, 5}. |

Text fix (Low, not blocking). L41 says "one sensitivity column per earlier slot". It should read "one
standardized history column per earlier slot". "Sensitivity" is the wrong word there.

### (b) Writer appendix @ 729bcc7f

The diff against manuscript main touches `sections/appendix.tex` L499–L518, `generated/numbers.tex` (11
macros, with a source comment citing `af46ec21`) and `refs/anonymous.bib` (an anonymized `@misc`).

The wording follows the "What Writer may state" text in substance:

- It names the data as released training and development data.
- It states the pre-specified ridge comparison, with per-node fits, three-fold instance-grouped
  cross-fitting, 9 instances and 7 nodes (this adds the R5 disclosure).
- The values and intervals −20.3 [−49.9, −3.8] and −21.2 [−51.0, −1.5] are in squared node-noise units, and
  "negative = higher error for the augmented forecaster" is stated.
- It says the error was higher at every node and that a few heavy-tailed nodes drove the pooled means.
- It reads the result as "an estimation failure of the augmented linear forecaster" and says it gives "no
  evidence against (NI) under this encoding and leaves (NI) unresolved".
- It reports P2 as not estimable under the both-modes rule: no Sweep 1 node, and one Sweep 2 node at −0.34
  [−1.01, 0.73].
- Checks 1, 2 and 5 keep a pending slot.
- The list item "Masking test" is renamed "Masking check", which removes test language.

None of the "must not be claimed" items appear. There is no (NI) or (NF) support, no "uninformative" or
"harmful" claim, no shared-error claim, no seven-node P2, no sensitivity magnitudes, no A4 use, and no
test, confirm or significant language. All macro values match RECORD and the addendum.

Builds. I ran the README commands at `729bcc7f` with local TeX Live and `latexmk`:

| Variant | Result | Pages (Ghostscript) | Undefined references | Overfull boxes |
|---|---|---|---|---|
| Gate non-pass | rc 0 | 47 | 0 | 3 |
| Gate pass (`\DraftGatePassed`) | rc 0 | 45 | 0 | 3 |

This matches the Writer report. In both PDFs the extracted text shows the paragraph, the citation
"(Anonymous, 2026)", −20.3 [−49.9, −3.8], [−51.0, −1.5] and −0.34 [−1.01, 0.73].

Optional text fix (not required). After "(95% interval [−1.01, 0.73])" one could add "conditional on
estimability". 2.75% of the bootstrap replicates were undefined.

ADDENDUM VERDICT: ACCEPTED @ af46ec21fa3b79d5385d07a7ee58ddf186b46cae
MANUSCRIPT VERDICT: ACCEPTED @ 729bcc7f7bb554e47deebe997b4c99bd2d443e79
