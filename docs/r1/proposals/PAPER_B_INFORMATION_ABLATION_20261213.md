# Does matching Kev's forecast to the edit improve a decision?

**Paper B · development design v1.0 · 13 December 2026 · writer/20261213-10**

Hold the search history fixed. Give one controller Kev's forecast for the proposed edit.
Give the other the same kind of forecast for a different edit from a comparable history.
How much independently measured gain does the correct match buy at a fixed price per run?

On [181 development edits](../reports/kev_decision_value_20261207/REPORT.md), replacing the
training average with an earlier Kev saved 21 runs. One edit that only Kev ran cost 7.79
task noise units including the run price. Mean utility fell by 0.0336 per edit
(start bootstrap interval −0.1035 to +0.0084). Both the prior and the information changed.
That result motivates a comparison that holds the forecasting model fixed. **The matched
effect is unknown.** Three development starts per task limit what this replay can resolve.

This proposal freezes the choices below for review. It grants no access, scoring, model run,
collection, retry or publication. Research base `bc28e7230b702b65a851fe38c546a7e01ad27e2e`
includes planning `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
[§4A](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) and the
[card and addendum](https://github.com/dowlingwong/Agent_paper_B/blob/37998202c14e3e7dbd701f58e5f73d307350d41e/tasks/local/20261213-05-information-ablation-design.md)
set the design question. [PLAN §10](../PLAN.md#10-open-decisions) controls. Keep the registered
gate, C1, D.3 families and signed readings intact. All proposed comparisons are exploratory.

## 1. Inventory before choosing matches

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
| Sweep 2 train, Gemma 4 31B-it | 850 joined. Seven-task roster has 757 material edits on 42 starts. | 850 measured comparisons. Use the 757 for fitting the two controls below. | 757 earlier Kev predictions. Full A5 training predictions unverified and unnecessary. |
| Sweep 2 dev, same proposer | 422 joined. Seven tasks have 371 G2 fit rows. After repeat exclusions the earlier roster has 181 on 21 starts. | 422 measured comparisons. The 181 have five label seeds each and a search observation. Eligible for a single execution versus skipping or discarding. | Earlier Kev covers 181. Full A5 overlap, context completeness and matched count pending. |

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
  the pair `aggregate.n_dev, suites.T0.n_dev` is (371, 205). The 181-row roster excludes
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
Return a digest of sorted keys at each step. A conflicting identity, stale hash, leakage,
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
Within a cell order the three distinct P3 starts by ID. Within each start order proposals
by SHA-256 of UTF-8 `B10-v1|` followed by the proposal ID, breaking ties by ID. Take the
minimum of the three counts from each, aligning by rank into triples. A missing start
makes the cell unsupported. Discard excess rows only from the matched estimate. Tabulate
all losses by reason, including unsupported cells and trimmed rows. No adaptive pooling.
A task is supported with at least one triple. Report the full seven-task estimate only
when every task is supported. Otherwise mark it unavailable and show the named supported
subset descriptively. With fewer than four tasks or under 50% of 181 edits retained,
flag insufficient coverage and defer general interpretation even for a favorable mean.

For each triple, rotate the **whole calibrated vectors** one or two places. Those are the
only derangements. Each recipient has two other donor starts. Use their exact equal-weight
average of *outcomes of the rule* for point estimates. Do not average vectors before
deciding. For permutation spread, make 1,000 draws with replacement using NumPy PCG64
seed 2026121311, one independent uniform orientation per triple in lexicographic cell
then rank order. Pair each draw with its complement for 2,000 permutations. Verify vector
multisets, no shared root within a donor pair, fixed H and audit hashes, and exact
agreement of the averaged contrast with enumeration. Report SD and 2.5/97.5 percentiles
of the draw estimates separately. Show effective donor starts per recipient
(1 / sum of squared shares = 2), unique vector counts, repeated edit/configuration
fractions and recipient–donor absolute gaps in credits, calls and prior keeps. Matching
also disrupts residual history. A difference alone cannot isolate edit semantics.

### What changes in each arm

Every row uses the same legal proposal, recorded history, one observation at most,
no verification, no update of later states and the same utility charge of 0.1 σ_node
per execution. There is no model refit or new temperature fit. Use the same matched
rows in all columns. Controls fitted on train use the 757-row roster only.

| Arm | Prior and temperature | Execution and retention |
|---|---|---|
| F · aligned Kev | Frozen calibrated vector on this proposal | Common index below |
| S · shuffled Kev | Same calibration, another start in the triple | Common index |
| T · training task mean | Unweighted mean of the task's training soft labels, no scaling | Common index |
| Hx · history only | Smoothed training distribution below, no scaling | Common index |
| C · task-collapsed Kev | One arithmetic mean of F vectors over all matched rows for the task, after calibration | Common index |
| A2 · registered task index | Published G2 A2 vector by task, no scaling | Same filter and index, no live repeats in replay |
| Greedy | No prior, temperature or score | Run once and keep iff H > 0 |
| Fitted LADDER | No forecast or temperature. G2 coefficient by task | Run once and keep iff H > c_d σ_node |

For Hx, group by task, mode, worker half as above, and whether any previous proposal
was kept after initialization. For group size m, use (sum of group targets + 10 T)/(m+10).
An empty group uses T. Report fallback and incomplete training prefixes. If training
features cannot be reconstructed, mark the common comparison unavailable. No current
symbol, candidate hash, prompt, observation or audit enters Hx. C uses the fixed
development cohort including its own vector. It measures within-task variation and is
unavailable prospectively. It is separate from the independently matched S control.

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

### Paired estimates and pacing control

For execution e and keep-if-run k, define a = e k and G = delta_label / σ_node.
Utility U = a G − 0.1 e. Skip has a defined zero return at a fixed state. Every scored
row has an observed comparison and an audit irrespective of which arm skips.

1. Estimate mean U(F) − U(S) including agreements. Separately report RPS(T) − RPS(F),
   RPS(S) − RPS(F), and F against Hx, C, T, A2, greedy and LADDER for applicable
   outcomes. Positive score differences in comparator-minus-F order favor F.
2. Count F-only and comparator-only executions, saved runs e(other) − e(F), both skip,
   both run, and the two keep-switch directions on **both-run** rows. Cross-tabulate
   each by negative, zero and positive G. Split net utility into retained gain and price.
   Give positive and negative contributions, raw task gains, total and changed-only means
   with denominators. Use changed = different execution or both run with different keep.
   Compute conditional means as weighted totals divided by eligible weight across both
   rotations. Zero denominator means unavailable. Show largest absolute start contribution
   and all leave-one-start-out summaries of fixed paired scores without deleting outliers.
3. **Fixed pacing.** On every matched opportunity force a single execution in both arms
   at the same observed call and worker position. No repeat or reinvestment. Report
   (k_F−k_S)G, including agreements, and the same comparison against A2. Both spend
   exactly one run. This isolates retention on the common observations. Compare with
   the freely screened utility, reporting run savings separately. A gap confined to
   screening leaves the retention mechanism unsupported. A surviving keep difference
   cannot establish a terminal effect. Do not select campaigns that reached run 20.
4. Average orientations on each row, then rows within start, starts within task, tasks
   equally. Give per-task, pooled edit-weighted and equal-task results separately. For
   descriptive uncertainty draw three starts with replacement independently inside
   each task, carrying both modes and all arms together (PCG64 2026121312, 10,000
   draws, linear percentiles 2.5 and 97.5). Freeze matches and fitted controls. Report
   undefined conditional draws and withhold that interval if any are undefined.
   This range conditions on shared donors. It misses rematching and model-selection
   variability. Section 4 checks how far its coverage can fall.

## 3. Separate post-hoc D.3 comparison to specify now

**No estimate or interval computed in this design.** The
[manuscript review](https://github.com/dowlingwong/Agent_paper_B/blob/055606072d48b83e86488d4f6ad817d297bebddd/docs/r1/reviews/MANUSCRIPT_ICML_REWRITE_TIER_D_REVIEW_20261213.md)
identified a competing explanation. On tabular, A5 − A2 was +1.163 while A2 − A0 was
−0.652 and four of A2's five call-cap stops occurred there. Across 126 starts, the
[declared A5 − A2 comparison](../reports/d3b_final_20261210/AUTHOR_TABLE.md) was
+0.231 [0.028, 0.433] with Holm p = 0.129. None of five passed correction. The
[descriptive means](../../../canon/PAPER_B_PLAN.md) for A5 and LADDER were 0.695 and
0.702. A comparison of means cannot supply the paired uncertainty.

After separate approval, use only the two published campaign tables named
`r1_d3_outcome_v2.json` in the [D.3a G7 record](../reports/d3a_g7_20261201/RECORD.md)
and [D.3b final record](../reports/d3b_final_20261210/RECORD.md), respectively
`85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` and
`81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5`.
No rerun of the locked analysis or raw audits. Require one complete row per arm and
(node, instance_seed, repetition), identical instance IDs, starting hashes, mode,
ten audit seeds and noise scales. Verify stage, rev 7 and noise pins. Expect exactly
18 pairs on each of seven tasks, repetition zero. Stop for mismatches or missing pairs.

Take (A5.y_raw − LADDER.y_raw) / σ_node on each start. Report raw and standardized
means within task and the pooled mean of the 126 standardized differences. Draw 18
paired starts with replacement inside each task independently, 20,000 times using
PCG64 2026121313, sorted task then seed. For each draw recompute all seven means and
their equal mean. Give pointwise linear percentile 95% intervals per task and pooled.
Cross-check means against released differences to rounding. Retain every task.
Label the eight intervals **post hoc, descriptive, unadjusted**. No new family,
equivalence claim or replacement of a registered reading.

For A0, A2, A5 and LADDER show by task and overall the number reaching W, calls,
runs, unused runs, simultaneous caps and each recorded termination reason. Preserve
[worker-cap precedence](../../../r1/c3/accounting.py) at simultaneous caps. Report
paired differences in spending and terminal gain together. More available calls may
change the proposals seen. No conditioning or causal adjustment on realized spending.

## 4. How informative can 21 starts be?

### Can the starts supply donors?

The [task totals](../reports/kev_decision_value_20261207/REPORT.md) put an absolute ceiling
of 171 on triple-matched edits, even before missing vectors. In a synthetic occupancy
check, allocate those 181 opportunities uniformly among three starts and four mode-by-half
cells, allowing at most ten charged positions per start, mode and half. With only local
edits the median retained count was 84 (5th–95th percentiles 69–99). All seven tasks
and at least half the edits survived in 23.175% of 20,000 draws. Splitting the five
OpenML tasks evenly across two edit classes gave 63 (48–78) and 0.080%. Monte Carlo
SE for each rate is at most 0.36 percentage points. Neither scenario measures the real
cell mix or models selection by the controller. Check actual support first. Avoid
weakening the match if the small cells make a seven-task estimate infeasible.

~~~python
import numpy as np
rng = np.random.Generator(np.random.PCG64(2026121314))
sizes = [19, 16, 29, 29, 23, 27, 38]
print("ceiling", sum(n - n % 3 for n in sizes))
for classes in (1, 2):
    kept = []
    for i, n in enumerate(sizes):
        cells = 4 * (1 if i in (0, 6) else classes)
        counts = rng.multinomial(n, [1/(3*cells)] * (3*cells), 21000)
        # Each mode, half and start has at most ten charged positions.
        ok = counts.reshape(-1, 4, cells//4, 3).sum(axis=2).max(axis=(1, 2)) <= 10
        counts = counts[ok][:20000]
        assert len(counts) == 20000
        kept.append(3 * counts.reshape(-1, cells, 3).min(axis=2).sum(axis=1))
    rows = np.sum(kept, axis=0)
    full = np.min(kept, axis=0) > 0
    print(classes, np.quantile(rows, [.05, .5, .95]), full.mean(),
          (full & (2*rows >= sum(sizes))).mean())
~~~

### Conditional precision

The equal-task interval for the earlier replay spans 0.0758. Treating its half-width
as 1.96 standard errors of 21 equally weighted starts suggests a rough start SD of
0.089. The earlier analysis weighted edits within task. The new comparison changes
both intervention and population. Use 0.09 only as a stress-test scale. No variance
of matched A5 has been observed.

Simulate 10,000 studies of the donor-averaged paired start utility in §2. Use 999
within-task bootstrap draws per study to approximate the proposed display. The support flag still applies to the sparse scenario. Gaussian
start SDs are 0.05 and 0.09. Sparse retains only three tasks. Linked adds a shared
task shock of SD 0.05 to represent dependence from common donors. Tail adds a centered
loss of 0.60 with probability 1/21 independently per start. This is roughly one
7.79-unit loss spread over 13 opportunities. These are sensitivity scenarios,
conditional on support, with no row-independent sample-size credit.

| Scenario | SD of mean | Median half-width | Null coverage | Positive at 0 | At +0.03 | At +0.05 |
|---|---:|---:|---:|---:|---:|---:|
| small | 0.0110 | 0.0169 | 0.8591 | 0.0684 | 0.8699 | 0.9977 |
| anchor | 0.0196 | 0.0305 | 0.8631 | 0.0690 | 0.4894 | 0.8233 |
| sparse | 0.0300 | 0.0445 | 0.8302 | 0.0866 | 0.3298 | 0.5641 |
| linked | 0.0273 | 0.0303 | 0.7250 | 0.1352 | 0.4843 | 0.7561 |
| tail | 0.0338 | 0.0503 | 0.7982 | 0.1716 | 0.3749 | 0.4998 |

Positive means a lower percentile above zero at the indicated true shift. Monte Carlo
SE of each fraction is at most 0.005. Sampling uncertainty in the assumed scales is
additional. Even the anchor misses zero in 13.69% of null studies. The tail produces
a false positive direction in 17.16%. **Do not use these ranges for a superiority
decision or quote the last columns as calibrated power.** The 21 starts can describe
which decisions changed. Require independent roots and a new coverage study before
any confirmatory use. No extrapolation to a live sample size.

Reproduce on the Mac with Python 3.14.5 and NumPy 2.4.6. Columns follow the table.

~~~python
import numpy as np
rng = np.random.Generator(np.random.PCG64(2026121310))
# Each draw is one study. Each input is a paired start mean after donor averaging.
for name, tasks, sd, shock, shared in [
    ("small", 7, .05, 0, 0), ("anchor", 7, .09, 0, 0),
    ("sparse", 3, .09, 0, 0), ("linked", 7, .09, 0, .05),
    ("tail", 7, .09, .60, 0)]:
    rows = []
    for _ in range(100):
        x = rng.normal(0, sd, (100, tasks, 3))
        x += rng.normal(0, shared, (100, tasks, 1))
        x -= shock * ((rng.random(x.shape) < 1/21) - 1/21)
        est = x.mean(axis=(1, 2))
        # Sample three starts per task with replacement, never individual edits.
        z = np.zeros((100, 999))
        for t in range(tasks):
            ix = rng.integers(3, size=(100, 999, 3))
            z += x[np.arange(100)[:, None, None], t, ix].mean(axis=2) / tasks
        lo, hi = np.quantile(z, [.025, .975], axis=1, method="linear")
        rows.extend(zip(est, (hi-lo)/2, (lo <= 0) & (hi >= 0),
                        lo > 0, lo + .03 > 0, lo + .05 > 0))
    a = np.array(rows)
    print(name, *(f"{v:.4f}" for v in
          [a[:,0].std(ddof=1), np.median(a[:,1]), *a[:,2:].mean(axis=0)]))
~~~

### Reading the results

Report a nonpositive task-prior improvement as failure to beat that prior on these
histories. If only T loses, the result can be explained by task or history information.
If shuffling leaves the score or actions unchanged, show donor diversity and distance
to the decision cutoffs. With no switches the matched gain is exactly zero on the
covered rows and changed-only gain is undefined. With switches but no net benefit show
both directions and losses. If one start reverses the sign, label it sensitive.
A favorable result supports at most alignment on these logged opportunities. Limited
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
Require at least two eligible starts per reachable cell and identical feature timing.
Check support on development with each recipient start held out. Report lookup misses,
distinct roots, inverse concentration, exact worker and call gaps, prior keeps, mode
balance and frequency of identical edits. Before interpreting outcomes compare context
and forecast distributions with the frozen bank, including fraction outside prior
support and standardized differences. A missing cell stops admission or the affected
stage. Flag any outside-support context or absolute standardized mean gap above 0.2
as a shift that precludes attributing the result solely to edit alignment. For a
constant bank feature any difference flags shift. No adaptive nearest neighbor. If
support fails, return a separate history-only proposal that changes the estimand.
A W = 20 donor cannot justify absolute budget matching at 40. Keep the
[separate cap design](https://github.com/dowlingwong/Agent_paper_B/blob/24dea8d209cf81d662d3fdaac9dc77304d8d93f6/docs/r1/proposals/PAPER_B_BUDGET_SCALING_20261213.md)
independent.

A possible live **pacing check**, separately priced, pairs F and M under a common
clock. Consume one call per slot for 20 slots, reserve one worker credit per slot,
execute each legal candidate once, forfeit the slot on invalid or filtered proposals,
and disable repeats. Count unused slots, actual executions and both cap flags.
This changes the policy and estimates a retention-focused comparison under synchronized
opportunities. Actual usable proposals may still differ. The exact matched-spending
check remains §2. Report both axes of spending and every cap stop by task and policy.

### Costs and operating limits

- Inventory and offline analysis require zero new training, campaigns, worker runs,
  verification, audits or GPU inference if existing projections suffice. At most 181
  dev edits × (seven fixed arms + two donor alternatives) = 1,629 row decisions.
  Cache both alternatives for the 362,000 permutation lookups at most. A CPU planning
  allowance of one core-hour per inventory and replay step is illustrative. The
  [earlier replay](../reports/kev_decision_value_20261207/REPORT.md) took two seconds
  after input assembly. Check I/O and storage separately. No vector regeneration
  or model fitting beyond the specified arithmetic summaries.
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

Recommend a **metadata check only** after fresh review. The alternative is to defer at
zero additional cost and retain the whole-policy question. Knowing whether the matched
cohort exists would prevent paying for an analysis that cannot answer the question.

Proposed Level 2 row for the coordinator to present with the reviewed version and digest:

> **R1-B-ALIGNMENT-INVENTORY** — Approve only the §1 path, count and digest inventory
> of existing authorized T0 train/dev projections, one CPU-hour reporting threshold, no GPU use.
> Require reviewed split filtering and provenance checks before access. If safe
> projections are unavailable, defer. Return the inventory and a separate decision
> on the development comparison and descriptive D.3 intervals. No scoring, new
> inference, collection, release, protected read, retry, claim change or publication.

Local should first prove split isolation, chronology, donor invariants, score parity,
permutation averaging and failure handling on synthetic fixtures. Compute should
return only the approved metadata through the coordinator. Before any later scoring,
pin the approved roster, prior hashes, environment and checker and obtain the applicable
independent review and authorization. Keep the post-hoc D.3 computation separately
reviewed. A later aggregate report should include the evidence label, pins, attrition
by reason, root and arm counts, scores, switch matrix, normalized and raw payoffs,
costs, conditional resampling ranges, permutation spread, sensitivity and unresolved
fields. Writer can then match each claim to its measured population and update the
manuscript only on a new card.
