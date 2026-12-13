# Does matching Kev's forecast to the edit improve a decision?

**Paper B · development design v1.1 · 13 December 2026 · writer/20261213-11**

Hold the search history fixed. Give one controller Kev's forecast for the proposed edit.
Give the other the same kind of forecast for a different edit from a comparable history.
How much independently measured gain does the correct match buy at a fixed price per run?

On [181 development edits](../reports/kev_decision_value_20261207/REPORT.md), replacing the
training average with an earlier Kev saved 21 runs. One edit that only Kev ran cost 7.79
task noise units including the run price. Mean utility fell by 0.0336 per edit
(start bootstrap interval −0.1035 to +0.0084). Both the prior and the information changed.
That result motivates a comparison that holds the forecasting model fixed. **The matched
effect is unknown.** Three development starts per task limit what this replay can resolve.

A forecast also carries the incumbent and history. We will substitute predictions
in exactly the same way for a second model that never sees the edit. If its loss
matches Kev's, the replay offers no evidence for a benefit specific to the edit.
The separate [D.3 comparison](#3-what-did-the-live-policies-achieve) concerns whole policies.
On 126 paired starts, Kev minus the fitted task threshold averaged −0.006 task noise
units [−0.187, +0.177] in a post-hoc analysis. That interval permits gains and losses.

This [revision](https://github.com/dowlingwong/Agent_paper_B/blob/82e9005068c98d4963e57e9e8f62d7f061f98be1/tasks/writer/20261213-11-ablation-design-v1-1.md)
responds to the [independent review](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/INFORMATION_ABLATION_DESIGN_REVIEW_20261213.md)
of `7a34f8d32cc881333a116ebac13015f6b99ce9da`. It freezes the matching rule and
context model before any new inventory counts. It grants no access, scoring, model run,
collection, retry or publication. Research main `28fdef104daaacc4d9dbd919e8ead3bf230672d2`
includes planning `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
[§4A](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) and the
[card and addendum](https://github.com/dowlingwong/Agent_paper_B/blob/37998202c14e3e7dbd701f58e5f73d307350d41e/tasks/local/20261213-05-information-ablation-design.md)
set the design question. [PLAN §10](../PLAN.md#10-open-decisions) controls. Keep the registered
gate, C1, D.3 families and signed readings intact. All proposed comparisons are exploratory.

## 1. What the existing records can support

Counts come from published summaries. A root is one P3 task and starting seed. Both memory
modes belong to that root. The same seeds recur across sweeps. Never count them twice.
The [diagnostic join](../reports/theory_diagnostics_20261211/RECORD.md) and its
[correction and access limits](../reports/theory_diagnostics_20261211/ADDENDUM_20261211.md)
document 72 train/dev roots and 144 chronological mode histories per sweep. Each task has
six train and three dev starts. The split pin is
`b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569`.

| Source and split | Proposal, ledger and execution | Released audit and usable alternative | Forecast evidence |
|---|---|---|---|
| Sweep 1 train, 7B | 593 joined proposals. Raw order and structured edits available for the join. | 593 measured comparisons. Training exposure and repeat exclusion only. | Phase 1 training source. No aligned full A5 vector roster established. |
| Sweep 1 dev | 276 joined proposals, same chronology checks | 276 measured comparisons. Selection overlap with Sweep 2 starts. | Phase 1 selection exposure. No Sweep 1 replay in this comparison. |
| Sweep 2 train, Gemma 4 31B-it | 850 joined. Seven-task roster has 757 material edits on 42 starts. | 850 measured comparisons. Use the 757 for training the controls below. | 757 earlier Kev predictions. Full A5 training predictions unverified and unnecessary. |
| Sweep 2 dev, same proposer | 422 joined. Seven tasks have 371 G2 fit rows. After repeat exclusions the earlier roster has 181 on 21 starts. | 422 measured comparisons. The 181 have five label seeds each and a search observation. Eligible for a single execution versus skipping or discarding. | Earlier Kev covers 181. A5 counts agree by task. ID overlap, context completeness and matched count pending. |

The two proposal tables have 2,526 and 2,529 train/dev entries. Respectively 1,657 and
1,257 lack joined labels. The join checks source, task, mode, start, proposal ID, budget
index, candidate and incumbent identity, structured edit, finite search increment
`delta_hat` and independently measured `delta_label` with seeds 7001–7005.
See the [aggregate](../reports/theory_diagnostics_20261211/run/theory_diagnostics_run.json)
and [join contract](../../../r1/c3/theory_diagnostics.py). Raw attempt order and charged
worker index differ. A complete prefix with exact call charges, remaining credits, prompt
cutoff and pre-action comparison noise still needs verification. There is no identified
payoff here for a never-run candidate, another verification sample, a changed incumbent
path or reinvestment of a saved run. Keep these fields missing.

### Which Kev is available?

- [Earlier transfer](../reports/qwen4_kev_exp1_20261206/REPORT.md) used the Sweep 1
  checkpoint tree `f3eef8f8ca3f199266c71f7cdede4df6da6940f82add8591e75d56cb6ad37286`
  at temperature 1. The train and dev forecast digests are
  `c8840cc4285d10cb23bcb91fd1174bd592390b7f83a863af128c1ba426d76af1` and
  `429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded`.
  [Full-roster RPS](../reports/qwen4_kev_scoring_20261206/REPORT.md) was 0.02407 versus
  0.02134 for task mean. All 21 starts overlap earlier exposure. The teacher covered 124
  edits only. Neither teacher validity nor earlier predictions select the new arms.
- Use only [full pooled A5](../reports/trackp_p4_arm_pins_20261207/full/kev-4b.json)
  (pin file SHA-256 `5b2f9da7cafd6d1a2d84185f558d4daef81a72d91d01e28aca05c45aba93a5ee`),
  seed 0, learning rate 0.0001, attempt 02, checkpoint tree
  `868413fab4b89da4670ec7f8fd34905324cb811997cf983cb94f58cb4564a4ed`.
  Its [build](../reports/p4_phase2_exports_20261207/build/launcher/full/pooled/build-receipt.json)
  has 1,904 pooled training rows and 371 validation rows after excluding 534 seen rows.
  The reported +0.147 skill is the uncalibrated selection score. Use the
  [calibrated vectors](../reports/p4_phase2_exports_20261207/calibration/full/pooled/kev-4b-lr0.0001-s0/attempt-02/calibrated/complete.json)
  after the [pinned replay](../reports/a5_four_arm_pinned_dev_20261208/RECORD.md).
  Temperature 1.0392511862253513 applies once to the 11 non-inert bins. Preserve bin 0.
- Three counts need different labels. The [G2 file](../reports/d3_g2_20261127/d3_constants.json)
  sums to 371 development A2 rows on seven T0 tasks. The 371 P.4 validation rows span
  suites. In all 72 [learning cells](../reports/p4_phase2_learning_readout_20261207/cells)
  the pair `aggregate.n_dev, suites.T0.n_dev` is (371, 205). The T0 counts in
  `suites.json` agree with the earlier roster task by task. Digits has 19, Breast-w 16,
  Climate 29, Credit approval 29, Ionosphere 23, Sonar 27 and Tabular 38. These sum to
  181. WDBC adds 24 to reach 205. The 181-row roster excludes
  WDBC and 190 train repeats, ten also seen in Phase 1. Only a verified ID join can tell
  how many have frozen forecasts. The validation data helped select and calibrate A5 and
  fit A2 and LADDER. Report development behavior even after repeat exclusions.

### Compute request for the coordinator to route after approval

Return **paths, counts and SHA-256 only**. No rows, keys, text, predictions, scores or
outcomes. These are recorded locations. Confirm existence before use. Under
R1-S2-LABELS-TRAINDEV-RELEASE use approved split-restricted readers only. Select the P3
allowlist before opening any ledger. No glob of mixed roots. No direct read of mixed
tables or raw blocks. If a safe projection is unavailable, report the gap. Exclude all
test, evaluation, C1, gate, predict-only and T1 rows. Do not regenerate missing files.

| Recorded location | Metadata to reconcile |
|---|---|
| deepthought `/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/traindev/` and `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev/` | Match RECEIPT.json and label_block.traindev.jsonl to the [Sweep 1 freeze](../authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md) and [Sweep 2 G2 inputs](../reports/d3_g2_20261127/D3_G2_CONSTANTS_FIT_20261127.md). Receipt prefixes f06e37a9 and de95b218, partition prefixes 6a6327a3 and 7487b627. |
| [Table locations](../reports/arms_a3_20261123/A3_RUN_20261123.md) under `/work/dwong/htcondor_prep_20261114/w2_3_rebuild_20261115/tables/c3_features_v3_20261115T232007Z` and `/work/dwong/s2_audit_20261122/table`. [Ledger indices](../reports/theory_diagnostics_20261211/preflight/theory_diagnostics_preflight.json) under `/work/dwong/s2_audit_20261122/paper/results/r1/` | Check approved projections and chronology against ledger tree pins 6233bdc7 and d98585b7. Keep Sweep 1 audit v2 b713c423 distinct from v3 d0048567 under R1-SWEEP1-RELEASE-COMPAT. Never derive credits from the differing fraction field. Sweep 2 proposal pin 379b17ca. Preserve a dirty checkout untouched. |
| deepthought `/ceph/dwong/qwen4_20261206/roster-decision-20261207` | [Reconstructed roster](../reports/kev_decision_value_20261207/REPORT.md) manifest `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b`. Check 757/181 counts and train/dev input and target digests. |
| Ada `/data1/zli538/paperb_p4_phase2_20261206/out/trackp-p4-p2-a5-20261206-a/full/pooled/` under `data/` and `kev-4b-lr0.0001-s0/attempt-02/calibrated/` | Verify validation manifest and provenance of an authorized T0-only projection, parent predictions.json `114ed39eced2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f`, temperature.json `51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551`. Require proposal-to-prompt-to-vector binding including row order. No positional zip without a verified mapping. |

For each sweep, split, task, mode and model count starts, proposals, prefix-valid records,
rule skips, executions, audit pairs, five-seed targets, missing fields, vector coverage,
train repeats, eligible alternatives, distinct donor starts, matched rows and empty roots.
For every §2 cell count distinct starts and rows per start before trimming, including
zeros. Check the stored prompt metadata on each train and dev row. Count history lines
total, dropped and kept (total minus dropped), missing metadata and invalid counts.
Keep the per-row counts in the authorized projection. Return only anonymous count
histograms by split and cell, totals and digests of the ordered counts and sorted keys
at each step. Include availability of the edit-masked counts defined below. Do not
tokenize anew, fit models or infer missing counts during inventory. A conflicting identity, stale hash, leakage,
duplicate ID or refusal stops the affected line. Preserve and report it. No retry.

## 2. Frozen development comparison

**Population.** Start with the 181 Sweep 2 dev IDs above. Keep the seven G2 tasks in
file order, W = 20, both modes separately for matching. No WDBC substitution. Require
the same task, root, source, mode, budget index, canonical candidate and incumbent across
all projections, one frozen A5 probability vector (12 finite nonnegative entries summing
to one within 1e−6), finite positive σ_node and pre-execution σ_cmp, and a valid legal
material edit with an established incumbent. Use the existing no-op and within-campaign
duplicate filter. Require an unambiguous prefix through the current proposal, the actual
single search comparison H = delta_hat and an independent audit as in §1. A disagreement
in provenance stops the join. Record missing coverage separately before matching. Seal
IDs, reasons, eligibility masks, context fields, model, fit and permutation hashes before
scoring. Never use gains, forecast ranks or decisions to construct support.

**Time of observation.** Reconstruct the ledger in actual attempt order, including failed
attempts. Snapshot just after receipt of the proposal, before execution. Worker credits
are 20 less prior charges, including any charged baseline. Verify against the ledger.
Count manager requests through the current proposal including invalid requests. Do not
infer counts from worker position. Only the rule filter, matching key, comparison noise lookup and
full model can see the current edit. Hide H until the simulated execution, then hide the audit until
both decisions are fixed. Require pre-action noise provenance and verify that changing
future ledger entries or audit values cannot change a feature, match or action.

**Strata and support.** Match exactly on task, proposer revision and decoding, memory
mode, edit class ([row_of](../../../r1/c3/dataset.py) maps the symbol
`model_type` to structural and all others to local), and remaining workers (1–10 or 11–20). Preserve exact counts for diagnostics.

**Primary rule.** Keep every eligible row in a cell with at least two distinct starts.
In each such cell order starts by ID, then proposals within start by SHA-256 of UTF-8
`B10-v1|` followed by proposal ID, breaking ties by ID. For recipient i exclude its
entire start. If K other starts remain and donor start j has mⱼ rows, each of its
rows gets weight 1/(K mⱼ). Enumerate all donors. Apply the rule separately to each
whole vector and then average the resulting scores, decisions and payoffs with those
weights. Keep the recipient's state, observation H, comparison noise and audit fixed.
No forecast averaging before the action in this arm. The effective number of donor
starts, 1 divided by the sum of squared start weights, is K (one or two).

For substitution variability make 2,000 draws with replacement. Use NumPy 2.4.6
`Generator(PCG64(2026121315))`, traversing recipients once in lexicographic cell,
start and proposal order as above. For each, draw `rng.random((2000, 2))`. In each
row take floor(K times column one), then floor(mⱼ times column two) as zero-based
indices. Pair each Kev draw with the identical context donor. A donor can recur.
This sampling changes vector frequencies. Report F and S execution rates by task
and overall, the shift in vector means, unique vectors, donor reuse and K by
recipient, repeated edit/configuration fractions, and weighted absolute gaps in
credits, calls, incumbent metric, prior keeps, retained and dropped history lines.
Give the SD and linear 2.5/97.5 percentiles over draws separately from uncertainty
over starts. Use enumeration for all point estimates.

**Sensitivity only.** In each cell with all three starts take the minimum row count
from each in the fixed order and align equal ranks into triples. Rotate vectors one
or two places within each triple. Average the two results exactly. For permutation
spread use PCG64 2026121311 and one `rng.integers(2, size=(1000, n_triples))` call
in cell then rank order. Add one to each entry for the offset and pair each draw
with its opposite for 2,000 permutations. Verify exact vector multisets and agreement
with enumeration. In both analyses verify no same-start matches, the same donor IDs
for both models and unchanged observation and audit hashes.

For each matching rule count empty starts, unsupported cells and losses by reason, including
trimming. A task needs at least one supported cell. Report a seven-task estimate
only with all seven tasks. Otherwise show only the named supported subset. With fewer
than four tasks or under half the 181 rows retained, flag insufficient coverage and
defer general interpretation. Never change cells after inventory or switch the primary
rule because one estimate looks better.

### What changes in each arm

Every row uses the same legal proposal, recorded history, one observation at most,
no verification, no update of later states and the same utility charge of 0.1 σ_node
per execution. Keep all existing models and temperatures fixed. Use the same matched
rows in all columns. Controls fitted on train use the 757-row roster only.

| Arm | Prior and temperature | Execution and retention |
|---|---|---|
| F · aligned Kev | Frozen calibrated vector on this proposal | Common index below |
| S · substituted Kev | Same calibration, donor from another start in the cell | Common index |
| T · training task mean | Unweighted mean of the task's training soft labels, no scaling | Common index |
| Hx · coarse history | Smoothed training distribution below, no scaling | Common index |
| X · context only | Training neighbors using pre-action state alone, no scaling | Common index |
| Xᵈ · substituted context | X vector for exactly the donor used by S | Common index |
| C · task-collapsed Kev | Arithmetic mean of calibrated F over matched task rows outside the recipient start | Common index |
| A2 · registered task index | Published G2 A2 vector by task, no scaling | Same filter and index, no live repeats in replay |
| Greedy | No prior, temperature or score | Run once and keep iff H > 0 |
| Fitted LADDER | No forecast or temperature. G2 coefficient by task | Run once and keep iff H > c_d σ_node |

For Hx, group by task, mode, worker half as above, and whether any previous proposal
was kept after initialization. For group size m, use (sum of group targets + 10 T)/(m+10).
An empty group uses T. Report fallback and incomplete training prefixes. If training
features cannot be reconstructed, mark the common comparison unavailable. No current
symbol, candidate hash, prompt, observation or audit enters Hx. Three Hx
features are constant within a cell, so Hx alone can miss history differences.
C excludes both modes of the recipient start. It uses other development forecasts
and is unavailable prospectively. Recompute it on each rule's fixed cohort.

**Context model X, frozen before inventory.** The [Kev prompt](../../../r1/c3/train/serialize.py)
includes the incumbent, its metric and a history truncated from the oldest end.
Even a dropped-line count can encode edit length because the proposal competes for
space. For X use the [state before action](../../../r1/c3/features.py) and the
serializer's history fit with the proposal block replaced by the same literal
`[MASK]` on every row. Preserve the pinned tokenizers, framing and budget. Compute
this counterfactual count only in a separately authorized replay. Keep the actual
prompt counts for diagnostics. Require X to be invariant to changing the current edit
while holding the prefix, task and budgets fixed.

**Choose one model before fitting or scoring.** Use full X if a separately approved
tokenizer replay supplies the masked dropped-line count for every training and
eligible development row. Otherwise omit only that count for the entire comparison.
Label the aligned and donor forecasts **reduced X** and **reduced Xᵈ** and report
why the count was unavailable. Keep history length, all other features, the fitting
rule, rows and donor assignments unchanged. Never substitute the actual dropped-line
count or select the model by performance. All STOP rules still apply.

- Use a CPU nearest-neighbor forecast. Fit only on the 757 Sweep 2 training rows.
  Within task use remaining worker credits, manager call count, incumbent metric,
  recorded gain since first valid metric in σ_node units, previous keep count,
  trials since last keep, the three latest finite observed increments in σ_node
  units (most recent first, across all keys), history length and masked dropped-line
  count. For keeps and trials since last keep use the featurizer's
  `keeps_so_far` and `trials_since_keep` before updating the state. Flag the latter
  as missing before the first keep. Take the lags from valid non-skipped prefix
  `delta_vs_best` values. Include the current manager charge. Encode mode by one binary indicator for the second mode in sorted
  order. For absent lags or no previous keep add a missing indicator per feature
  and fill with its task training mean, zero if always absent. Treat missing required
  provenance as a coverage failure. Exclude the current key,
  key-conditioned history, proposal flags, candidate, class, IDs, actual prompt
  length, forecast and audit from the features.
- Standardize each numeric feature within task by its observed training mean and
  population SD. Set constant or all-missing columns to zero. Leave binary indicators
  at 0/1. Order by squared Euclidean distance in float64, breaking ties by training
  proposal ID. With k = min(20, task training count), use (sum of k neighbor soft
  targets + 10 T)/(k+10). Require training support. No tuning or LLM inference.
  Seal preprocessing, training IDs, features and predictions before outcome use.
  If required inputs cannot be reconstructed, leave the comparison unavailable.
- Use the **identical substitution and triple rotation** for X and F. Report U(X) − U(Xᵈ)
  and RPS(X) − RPS(Xᵈ) alongside U(F) − U(S) and RPS(F) − RPS(S).
  Give the paired difference of these contrasts on each row. For utility a positive
  difference favors Kev alignment. For RPS a negative difference favors it. This
  diagnostic measures sensitivity to the context X captures. X may miss information
  in the full incumbent and history, so subtraction cannot identify a causal effect.

A2 and LADDER use [G2](../reports/d3_g2_20261127/D3_G2_CONSTANTS_FIT_20261127.md)
SHA-256 `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93`,
including c = (−1.3, 0.3, 2.85, −0.1, −0.05, −0.75, −0.8) in task order.
Their fitting data overlap this cohort. Greedy and LADDER see the common eligible
execution set without an additional screen. The first-valid initialization is outside
this incumbent-conditioned comparison. These rows describe decisions on logged states.
They leave the operational arms and registered comparator unchanged.

**Score and rule.** Use the [pooled-node soft target](../../../r1/c3/arms_freeze.py)
from the five-seed label mean. Apply [Track P RPS](../../../r1/c3/train/metrics.py)
to each distribution. With bin-zero probabilities p₀, y₀ and conditional non-inert
CDFs Q and R, score ½[(p₀−y₀)² + (1−y₀) Σ₁¹⁰(Qⱼ−Rⱼ)²/10]. Use the pinned numerical
conventions. Lower is better. Report score differences, never divide by a zero baseline.
Use [prior_moments](../../../r1/c3/arms.py) with the recipient's σ_node and the 0.15
standardized spread floor. For inert mass π, material mean μ, spread τ and σ = σ_cmp,
set t = −μσ²/τ², s² = τ² + σ² and z = (t−μ)/s. The [index](../../../r1/c3/rules.py)
executes iff (1−π)[μ Φ(−z) + τ² φ(z)/s] ≥ 0.1 σ_node. Keep iff H > t.
Φ and φ are the standard normal CDF and density. Reject malformed inputs. No default
vector, imputed outcome or tie-breaking coin.

### Paired estimates and keep decisions

For execution e and keep-if-run k, define a = e k and G = delta_label / σ_node.
Utility U = a G − 0.1 e. Skip has a defined zero return at a fixed state. Every scored
row has an observed comparison and an audit irrespective of which arm skips.

1. Estimate mean U(F) − U(S) including agreements. Separately report RPS(T) − RPS(F),
   RPS(S) − RPS(F), and F against X, Hx, C, T, A2, greedy and LADDER for applicable
   outcomes. Positive score differences in comparator-minus-F order favor F.
2. Count F-only and comparator-only executions, saved runs e(other) − e(F), both skip,
   both run, and the two keep-switch directions on **both-run** rows. Cross-tabulate
   each by negative, zero and positive G. Split net utility into retained gain and price.
   Give positive and negative contributions, raw task gains, total and changed-only means
   with denominators. Use changed = different execution or both run with different keep.
   Compute conditional means as weighted totals divided by eligible weight across all
   donor choices. Zero denominator means unavailable. Show largest absolute start contribution
   and all leave-one-start-out summaries of fixed paired scores without deleting outliers.
3. **Keep-only attribution (forced single execution).** On every matched row give
   both rules the same observed H. Report (k_F−k_S)G, including agreements, and the
   corresponding differences for X versus Xᵈ and F versus A2. The single run price
   cancels. Compare with freely screened utility and report savings separately.
   A gap confined to screening leaves the retention mechanism unsupported. This
   replay consumes no budget, loses no later proposals and cannot measure pacing.
4. Average over donors within row, rows within start, supported starts within task
   and tasks equally. Report task means and the pooled edit-weighted sensitivity.
   Resample the available starts within each task, retaining both modes and all arms
   together. In task order use PCG64 2026121312 once and draw
   `rng.integers(n, size=(10000, n))` for each task with n supported starts sorted
   by ID. Give linear 2.5/97.5 percentiles. Withhold conditional intervals if any
   draws are undefined and report their count. Freeze matches and fitted controls.
   Alongside this bootstrap give the equal-task paired t interval for unconditional
   contrasts. For J tasks with sample variances sⱼ² of nⱼ start means, use SE =
   √(Σ sⱼ²/nⱼ)/J and df = Σ(nⱼ−1), assuming common variance for the reference df.
   With all 21 starts df = 14. These ranges condition on shared donors, ignore
   rematching and selection and can undercover badly (§4). Keep empty starts visible.

## 3. What did the live policies achieve?

**Post hoc, descriptive, unadjusted.** The [declared comparison](../reports/d3b_final_20261210/AUTHOR_TABLE.md)
gave A5 − A2 = +0.231 [+0.028, +0.433], Holm p = 0.129. None of five passed correction.
Two questions remained. Did Kev outperform the simpler fitted threshold on the
same starts? Did running out of calls account for the large Tabular gap against A2?

### Kev versus the fitted threshold

The [D.3a G7 table](../reports/d3a_g7_20261201/r1_d3_outcome_v2.json) supplies LADDER,
A2 and A0. The [D.3b final table](../reports/d3b_final_20261210/r1_d3_outcome_v2.json)
supplies A5. The SHA-256 digests in that order are
`85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` and
`81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5`.
This cross-stage pairing follows the A5 versus A2 comparison. We checked unique
complete rows by task, instance seed, arm and repetition zero, identical instance
IDs, start hashes, mode and ten audit seeds, common σ_node, rev 7 and noise pins.
All four arms matched on all 126 starts, 18 per task. Stop on any discrepancy.

Subtract LADDER's final `y_raw` from A5's within start. Divide by the task's σ_node
before pooling. Raw differences are in each task's own units. Both intervals are
pointwise 95% ranges in task noise units.

| Task | Raw mean | A5 − LADDER | Paired start bootstrap | Paired t |
|---|---:|---:|---:|---:|
| Digits | −0.000898 | −0.136 | [−0.611, +0.304] | [−0.636, +0.365] |
| Breast-w | −0.000087 | −0.014 | [−0.042, +0.011] | [−0.043, +0.015] |
| Climate | +0.000354 | +0.065 | [−0.492, +0.627] | [−0.554, +0.684] |
| Credit approval | −0.000580 | −0.040 | [−0.229, +0.154] | [−0.254, +0.174] |
| Ionosphere | +0.004266 | +0.101 | [+0.001, +0.277] | [−0.075, +0.276] |
| Sonar | +0.000222 | +0.005 | [−0.298, +0.315] | [−0.335, +0.344] |
| Tabular | −0.000093 | −0.026 | [−0.990, +0.970] | [−1.103, +1.051] |
| Equal-task mean | — | −0.006 | [−0.187, +0.177] | [−0.195, +0.183] |

For the [bootstrap](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/information_ablation_review_20261213/posthoc_a5_ladder.py)
sort tasks lexicographically by node and pairs by ascending numeric seed within
task. Initialize NumPy 2.4.6 `Generator(PCG64(2026121313))` once. For each task
make one `rng.integers(18, size=(20000, 18))` call. Average each row of sampled
differences, then average the seven task means at the same draw index. Take linear
0.025 and 0.975 quantiles. Round once from full precision. The Tabular upper endpoint
is 0.97049155 (0.970 at three decimals, versus 0.971 in the review).
Use the [rev 7 §7](../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)
paired t formula with 17 df within task and 119 df across tasks as in §2.
Ignoring task strata gives [−0.191, +0.178] with 125 df as a separate check.

Only Ionosphere's bootstrap interval excludes zero. Six of its 18 differences
were zero and its t interval spans zero. With eight unadjusted intervals this
isolated observation is weak evidence. The pooled difference leaves both a gain
and a loss plausible. No new contrast family, equivalence or superiority claim
follows. Neither registered family changes.

### Did A2 simply run out of calls on Tabular?

The [spending and checkpoint tables](PAPER_B_INFORMATION_ABLATION_D3_20261213.md) give all four arms
and paired differences by task, including rule and value skips, logged duplicates,
calls per charged run, cap counts, unused runs and audited gain Y(w) with missing
counts at 5, 10, 15 and 20. The [cap split](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/information_ablation_review_20261213/tabular_pacing.out) and
[run-matched differences](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/information_ablation_review_20261213/run_matched_yw.out) were examined after the results.

| Tabular contrast | Final, all 18 | Four A2 cap stops, sum / 18 | Other 14, mean | Run 10, all 18 |
|---|---:|---:|---:|---:|
| A5 − A2 | +1.163 | +0.191 | +1.249 | +0.594 |
| A2 − A0 | −0.652 | −0.222 | −0.553 | −0.517 |
| A5 − LADDER | −0.026 | — | — | +0.385 |

A2 hit the call cap on four Tabular starts. Each used 80 calls with 62–68 rule
skips, the same count of flagged duplicates, and zero value skips. A2 left 16 of
360 runs unused. A5 hit the cap once and left nine unused. The four A2 stops
contributed +0.191 to the +1.163 gap. The other 14 contributed about +0.972
(14/18 times their mean). By run ten, before any cap stopped a campaign, A5
already led A2 by +0.594 and A2 trailed A0 by 0.517. Early termination alone
cannot account for the pattern. A stop is a consequence of the trajectory.
Splitting on it shows where the gap arose without identifying its cause. Different
duplicate loops, call costs and future proposals remain possible explanations.
Only a prospective intervention can test the role of forecast alignment.

## 4. How informative can 21 starts be?

### Can the starts supply donors?

The [published task sizes](../reports/kev_decision_value_20261207/REPORT.md) cap
triple coverage at 171 of 181 even before missing vectors. In the [occupancy simulation](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/information_ablation_review_20261213/support_rules.py)
allocate each task's edits uniformly over three starts and four mode-by-half cells.
Allow at most ten charged positions per start, mode and half. The second scenario
splits each OpenML cell evenly in probability between two edit classes.
The [20,000 draws per scenario](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/information_ablation_review_20261213/support_rules.out) use PCG64 2026121314.
Each entry gives median retained rows (5th–95th percentiles) and the frequency
of retaining all seven tasks and at least half the edits.

| Support rule | One class | Two classes on OpenML |
|---|---:|---:|
| All rows with another start, primary | 179 (173–181), 100% | 165 (156–172), 99.99% |
| Trimmed triples, sensitivity | 84 (69–99), 23.175% | 63 (48–78), 0.080% |

Monte Carlo SE is at most 0.36 percentage points. Keeping the pool avoids discarding
many opportunities, at the cost of possible reuse of a single donor start. These
are simulations. Actual support and the effect of selection remain unknown.

### Conditional precision

The equal-task interval for the earlier replay spans 0.0758. Treating its half-width
as 1.96 standard errors of 21 equally weighted starts suggests a rough start SD of
0.089. The earlier analysis weighted edits within task. The new comparison changes
both intervention and population. Use 0.09 only as a stress-test scale. No variance
of matched A5 has been observed.

The [review simulation](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/information_ablation_review_20261213/precision_stress.py) compares nominal 95% ranges
in 10,000 null studies per scenario (Mac Python 3.14.5, NumPy 2.4.6,
PCG64 2026121399). Each uses seven tasks and three paired start means per task,
999 within-task bootstrap draws and the §2 stratified t interval. The
[outputs](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/information_ablation_review_20261213/precision_stress.out) also show how often the lower bound is
positive after adding 0.03 to every start. Monte Carlo SE is at most 0.005.
The plug-in uses approximate centered start values reconstructed from earlier
task summaries. The earlier edit weighting prevents exact recovery.

| Scenario | SD of mean | Coverage, bootstrap / t | Positive at zero, bootstrap / t | Positive at +0.03, bootstrap / t |
|---|---:|---:|---:|---:|
| Gaussian SD 0.09 | 0.0197 | 0.8624 / 0.9474 | 0.0632 / 0.0266 | 0.4777 / 0.2915 |
| Gaussian rescaled to four edits per start | 0.0289 | 0.8604 / 0.9486 | 0.0683 / 0.0234 | 0.3027 / 0.1595 |
| Earlier replay plug-in | 0.0180 | 0.7251 / 0.8642 | 0.1840 / 0.0920 | 0.3050 / 0.2982 |
| Centered rare loss of 7.79/4 | 0.0938 | 0.6164 / 0.6344 | 0.3671 / 0.3643 | 0.3676 / 0.3676 |

At the Gaussian anchor the stratified t procedure covers 94.7% versus 86.2% for
the three-start bootstrap. The empirical bootstrap variance within a task uses
a divisor of three instead of two. Both methods can miss rare losses. In the
last row add −(7.79/4)(I−1/21) to each Gaussian start, with independent I equal
to one with probability 1/21. Four rows per start stress sparse matches. About
36% of studies have no large loss at all, (20/21)²¹. Even under the null those
studies tend to look favorable. Shared donors add uncertainty. In the
[earlier linked simulation](https://github.com/dowlingwong/Agent_paper_B/blob/7a34f8d32cc881333a116ebac13015f6b99ce9da/docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md#conditional-precision)
a common task shock of SD 0.05 reduced bootstrap coverage to 72.5%. These are
precision warnings. They cannot establish superiority or size a live trial.

### Reading the results

Report a nonpositive task-prior improvement as failure to beat that prior on these
histories. If only T loses, the result can be explained by task or history information.
If shuffling leaves the score or actions unchanged, show donor diversity and distance
to the decision cutoffs. With no switches the matched gain is exactly zero on the
covered rows and changed-only gain is undefined. With switches but no net benefit show
both directions and losses. If one start reverses the sign, label it sensitive.
A favorable mean without a large F-only loss is expected in many null samples.
If the context-only utility loss from substitution equals or exceeds F−S, report
no evidence of edit-specific utility beyond history. Likewise require a larger
RPS improvement than context alone for the corresponding prediction claim.
Even an excess supports at most alignment on these logged opportunities. Limited
coverage, missing vectors, identical donors or weak precision leave the broader question
open. Report failure and missingness without expanding the population after scoring.

## 5. A live test would ask a different question

**Outline only.** At W = 20 and 80 manager calls, would a search finish with a better
incumbent if given the aligned forecast? Compare F against donor substitution M as
primary. Include fitted LADDER as the locked simple secondary policy and T as a
reference. Use fresh paired roots on the seven tasks, Gemma 4 31B-it with thinking off,
the same initial state, legal proposals and paired exogenous seeds. Use append-only summary memory and the
same first-valid initialization as [rev 7](../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md).
Preassign balanced randomized
policy order within task. F, M and T share the live A5 filter, price, posterior and
verification option (four runs for a pair of two-seed repeats). LADDER keeps its own one-run rule.
Allow future ledgers to diverge. Log the original and supplied vector hashes, donor ID,
decision inputs and randomization before action. Blind the donor arm to the unused
forecast. Audit final versus start on ten independent paired seeds shared across arms.
Measure mean paired difference in normalized terminal gain within task then equally
across tasks. Show raw changes and spending alongside. Neither the old D.3 comparison
nor the fixed-history replay measures that difference.

The proposed bank contains only frozen, disjoint W = 20 development histories. No test,
future, same-start or concurrent donors. Freeze the bank and model digests, context
schema, strata from §2 and lookup seed stream before launch. Sample a donor start
uniformly and then a row uniformly within start, with replacement across requests.
Before admission hold each development start out in turn. Require at least two
remaining donor starts (effective count ≥2 under equal start weights) for every
held-out lookup. Also enumerate every legally reachable task, mode, edit class
and worker half for the live policy.

**Proposed fallback, to be reviewed with the live design.** If either check fails,
drop the worker-half split globally and repeat both checks once. Freeze that one lookup map for both
F and M before launch. Keep task, proposer, mode and class fixed. Report both
checks and the weaker budget match. If coverage still fails, defer the whole
comparison and propose a separate history-only intervention. Never skip a hard
case or replace a root after launch. An unexpected missing cell is a protocol
failure requiring a stage STOP with every partial root preserved.

On both live histories log a shadow lookup before action. Evaluate X on the
current state and on the same donor used for Kev. Record paired changes in
execution and, where H is observed, keep recommendations. X never chooses an
action. These checks do not supply audits for skipped proposals. Report sidecar
and CPU cost, bank reuse by start and vector, minimum effective donor count,
largest realized donor share, fraction outside support, exact worker and call
gaps, prior keeps, mode and repeated edits. Before outcome interpretation
compare live versus bank context and forecasts. Flag any outside-support
context, absolute mean difference above 0.2 bank SDs or change in a constant
feature. Such a shift or comparable changes under X leave attribution to the
edit unresolved. The primary terminal estimate remains a policy contrast.
A W = 20 donor cannot justify absolute budget matching at 40. Keep the
[separate cap design](https://github.com/dowlingwong/Agent_paper_B/blob/24dea8d209cf81d662d3fdaac9dc77304d8d93f6/docs/r1/proposals/PAPER_B_BUDGET_SCALING_20261213.md)
independent.

A possible live **pacing check**, separately priced, pairs F and M under a common
clock. Consume one call per slot for 20 slots, reserve one worker credit per slot,
execute each legal candidate once, forfeit the slot on invalid or filtered proposals,
and disable repeats. Count unused slots, actual executions and both cap flags.
This changes the policy and estimates a retention-focused comparison under synchronized
opportunities. Actual usable proposals may still differ. Section 2 asks only about retention
on the very same observations. Report both axes of spending and every cap stop by task and policy.

### Costs and operating limits

- Request at most one CPU-hour for metadata alone. The later replay would need
  separate pricing and approval. It uses no new campaigns, training runs for Kev,
  GPU inference, verification or audits. Budget a CPU neighbor fit over 757 rows,
  masked prompt lengths and at most 181 × 757 neighbor distances. For eight fixed
  arms and two substituted arms the conservative bound per analysis is
  181 × (8 + 2 × 180) = 66,608 rule evaluations before caching. Donor draws
  need at most 362,000 paired lookups per analysis. Meter CPU, I/O and storage.
  No regeneration of missing forecasts.
- For N fresh starts the four live policies require 4N campaigns, at most 80N charged
  runs, 320N calls, 160N Kev forecasts including M's shadow forecasts, and 80N audit
  fits without reuse. At 56 roots **for costing only**, that is 224 campaigns, 4,480
  runs, 17,920 calls, 8,960 forecasts and 4,480 fits. At 11.56 GPU-seconds per call
  and one per forecast, allow 57.54 + 2.49 GPU-h before overhead. The optional clock
  pair adds 112 campaigns, at most 2,240 runs, calls, forecasts and audit fits each,
  or 7.82 GPU-h before overhead. Rates follow the linked cap-design sensitivity.
  At two CPU-seconds per fit the four-arm search and audits cost 2.49 CPU-h each.
  At 10 MiB per campaign and 1 MiB per audit fit allow 6.56 GiB plus logs and scratch.
  These assumptions give no resource guarantee. The budget pilot's ceiling and
  approval do not transfer. Report historical training separately, including the
  [whole P.4 program](../reports/p4_phase2_learning_readout_20261207/README.md)
  at ≤128.0235 held device-hours. It covers many models. Marginal A5 training cost
  remains to be isolated. Measure token totals, sidecar service and device occupancy,
  initialization, isolation, lookup, storage and all failure costs before pricing.
- Before a live decision require a reviewed pilot variance and power design, measured
  empty-cell and failure rates, seed separation from B and C registries, hard limits
  and notification thresholds in a signed stage manifest. None are assigned here.
  Follow [batch policy](../runbooks/BATCH_EXECUTION.md). One indivisible start includes
  every policy and audit on the assigned hardware class. At eight starts per task
  that is seven batches of eight. At most two independent starts with proven isolation,
  one otherwise if cleared. Require A/A restoration, checks of leases and active IDs,
  reservation including 5 GiB headroom, durable intent and reconciliation. Retain all
  failures, empty roots and costs without replacement. Expect no empty paired roots
  by design. Missing children, interference, pin drift, ambiguous charges or refusal
  stop admission. No automatic retry or transition to analysis, release or a new stage.

## 6. Decision and handoff

Recommend a metadata inventory only after the same reviewer checks B1–B3.
Deferral costs nothing and leaves matching feasibility unresolved. Local should
first verify split isolation, chronology, masked-feature invariance, donor weights,
score parity and failure handling on synthetic fixtures. Compute returns approved
metadata through the coordinator. A later scoring decision needs separate pins,
environment, hashes, independent review and authorization. Keep model outputs,
matched utility, true support and fresh terminal effects pending. Report attrition,
empty roots, arm counts, scores, switch directions, raw and normalized payoffs,
costs and both sources of uncertainty if that work is approved.

The two display choices below reuse released outputs. Omitting them keeps the
existing tables but hides the paired uncertainty and timing of the gap. These
choices cost no new experiments. The coordinator records any author decisions.
Writer changes the manuscript only on a subsequent card.

### Proposed reply (NOT yet given by the author)

1. **R1-B-ALIGNMENT-INVENTORY.** “Approve only the §1 path, count and digest
   inventory of existing authorized T0 train/dev projections after review of
   B1–B3 and split safeguards. CPU only, at most one CPU-hour, no GPU.
   Include per-row prompt history-line counts and per-cell start counts under
   the §1 output limits. Freeze the donor pool as primary, triples as sensitivity
   and the context-only model before any count is returned. Defer if a safe
   projection is unavailable. No scoring, fitting, new inference, collection,
   protected read, retry, release or publication.”
2. **D.3 paired intervals.** “Record the eight A5 − LADDER bootstrap intervals
   in Paper B plan §1 as post hoc, descriptive and unadjusted after verification
   of the task-major calculation. Pooled −0.006 [−0.187, +0.177]. No new family
   or equivalence claim.”
3. **D.3 pacing.** “Add the post-hoc run-matched Y(w), rule and value skips,
   duplicate counts and calls per run to the D.3 descriptive appendix. Keep A0
   duplicates unmeasured. Pacing attribution remains open pending the live
   F-versus-M comparison.”
