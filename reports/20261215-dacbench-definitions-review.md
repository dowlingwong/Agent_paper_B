# Tier-E design review · DACBench definitions (design v1)

Reviewer: fresh independent design reviewer (Tier-E), 15 Dec 2026.
Object: `origin/writer-20261215-02-dacbench-definitions:docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md`, tip `402230fe3`.
Read against: PLAN R1-BC-DACBENCH (15 Dec (e)), R1-SUBMISSION-MIN, R1-STEP-ORDER, R1-PAPERC-Q2-FREEZE-STOP, R1-GATE-PRIMARY-READ-COMPLETE (origin/main); runbook §4E; `docs/r1/references/DACBench_study.md`; `docs/r1/references/dacbench_oracles.py`; writer delivery note `origin/coord/writer:reports/20261215-02-dacbench-definitions.md`.
Method: read-only via `git show`; no worktree, branch or checkout. Independent recomputation in a self-written script (`rev/check.py` in this scratchpad; it does not import the reference script), Python 3, exact `Fraction` arithmetic.

**Verdict: ACCEPT WITH CHANGES.** The kernels, the development numbers and the B/C separation are correct. Seven changes are mandatory before stage approval. Five of them are definitional and cheap. Two (M4, M5) affect the SGD-DL arm, which is still pending costing anyway.

---

## 1. Independent verification of the worked examples

All quoted numbers reproduce exactly. I did **not** compute any validation cell (B `n∈{16,32}`, C `n∈{14,22}`/`H∈{4,7,12}`, the ToySGD transfer grid). The reviewer has not seen those outcomes.

| Check | Note says | Independent result |
|---|---|---|
| LO and OM kernels vs exhaustive enumeration | n=6, all r | Match at **n=6 and n=8**, all `i<n`, all `r=1..n`. The enumeration counts uniform strings at each score × uniform r-subsets |
| B gross gains at (50,4,(1,8)) | ≈0.04000, 0.16905 | u₁=0.0399999999999994, u₈=0.1690498215937600; both equal `2(1−2^{−46})p_i(r)` exactly; ū=0.1045249 |
| B D(g) at 0.02/0.10/0.20 | 0, ≈0.030, 0 | 0, 0.0300000000000003 (= (0.10−u₁)/2 exactly), 0; decisions as stated |
| B constructed prices | — | D(low)=0, D(mid low–mean)=0.01613, D(mean)=0.03226 (=(u₈−u₁)/4, the maximum), D(high)=0 |
| C OM (10,4,2) full radii | G={10}, L₂={8}, 32/5, 488/75, gap 8/75 | Identical |
| C LO matched control n=10 | no reversal | none |
| C OM n=20 full radii | conflicts exactly 8–11 at h=10 | [8,9,10,11] at h=10; [9] at h=2,3; [9,11] at h=5; LO none |
| C n=50, A=(1,2,4,8,16), h∈{2,3,5,10,20,40} | none on either task | none on either |
| C regret identity (performance difference) | Σ step regret = V* − V^π | Holds exactly for greedy, OM n=10, H=3, uniform start (259/9600 both sides) |
| ToySGD closed form x₂ | (1−α₁)(1−α₂)−βα₁ | Matches the recursion |
| ToySGD boundary | 3/4 below 3/8, tie at 3/8, 1/4 above | 3/4 strictly better on [0,3/8) and 1/4 strictly better on (3/8,1] (exact scan at step 1/800); tie value 0.00439453125 |
| ToySGD at β=3/5 | 0.034453125 vs 0.000703125 | Identical |

Additional finding: for LO, with the jump law shared by all radii, Q_h(i,r) = V_{h−1}(i) + p_i(r)·c_h(i), where c_h(i) = E V_{h−1}(i+K) − V_{h−1}(i) ≥ 0 once V_{h−1} is nondecreasing. So argmax_r Q_h = argmax_r p_i(r) = G whenever c>0. If c=0, L_h = A ⊇ G. **A strict LO reversal and positive LO greedy regret are therefore impossible by construction.** I confirmed zero greedy regret on non-validation grids, n∈{12,18} with full radii and (1,3,6), for h≤8. See M6.

## 2. Are the settings fully defined? (Q1)

| Setting | State / obs | Budget / horizon | Actions | Information | Price | Seeds | Gaps |
|---|---|---|---|---|---|---|---|
| Shared kernel | complete (objective, n, i, A, h; hidden bits) | init evaluation outside budget; absorb at n | index→A[a], validated | explicit hidden list | n/a | n/a | none material |
| B screen | complete | h=1, saved run expires | execute/skip; skip ties | r vs uniform law over A | 3 fixed + 4 constructed | keyed | "cell" (is i part of the cell index?), "nondegenerate", which "constructed interior price" is primary, pass rule (M2) |
| C bit-string | complete | H matched across LO/OM; one mutation per action | r∈A | same for all policies | none | keyed; objective omitted from start keys | the cell numbering must also exclude objective/policy (state it explicitly) |
| ToySGD | complete (x,v,c,β,A,h) | exactly H updates | α∈A | deterministic | none | none needed | "Hold the initial gradient fixed within each momentum comparison" and "Recompute the boundary for each setting" undefined (M7) |
| SGD-DL | mostly complete (data split, net, optimizer, rates, checkpoint, horizon, epoch cost) | 5 shared + 3×5 branch epochs | 3 rates at epoch 6 | defined feature list | none | init + order streams | training-loss feature definition (running batch mean vs post-epoch pass); divergence/NaN outcome value (M5); pilot counts pending, as disclosed |

## 3. Separation of B and C and fit to each paper's claim (Q2)

The separation is clean. B has h=1 and no radius choice, and a saved run expires, so the horizon cannot enter B. C has no offer, skip or price, so information value cannot enter C. B tests "proposal information is worth reading only when the price separates the offers", and it says plainly that this supplements, not replaces, the edit-information ablation, the noisy threshold check and audited terminal gain. C tests "continuation effects change the preferred action, and that matters only where visited". It uses a matched objective swap, a regret map, visitation and deployment. Both match R1-BC-DACBENCH and runbook §4E.

Two caveats:
- **B:** with exact forecasts, B's informed-error advantage and D(g)≥0 are identities. The empirical content lies entirely in the learned comparison. That comparison is confounded as currently specified (M1).
- **C:** the LO arm is a negative control by construction (theorem above), not a falsifiable prediction. The falsifiable content is the OM predictions and the deployed gains. The SGD-DL arm, as configured, likely cannot test state-dependent switching (M4).

## 4. Acceptance checks (Q4)

The kernel acceptance is adequate for the formulas: exhaustive n=6, initial laws, absorption, exact rationals, and the interface checks listed. Gaps:
- The enumeration must drive the **production step function with injected masks**, not a re-implementation. The mask sampler itself (uniform r-subset without replacement) needs its own check: exhaustive sampler enumeration for small n, or a pre-declared goodness-of-fit test at n=50 through the DACBench-mapped adapter. As written, "count all 64 strings" can be satisfied by a test that never touches the sampling path. (Recommended; R1)
- Add one larger exhaustive n (8 is cheap; I ran it) to catch n-dependent index errors. (Recommended; R2)
- The C regret identity, Bellman checks and the ToySGD envelope checks are good. Add the LO zero-greedy-regret invariant as an assertion (M6).

## 5. Tuning on outcomes, confounds, omitted failure modes (Q5)

**M1 (B, confound).** In the fit split every action list has A[0]=1, so the feature A[0]/n ≡ 1/n is exactly collinear. The held-out list (2,7) moves A[0]/n off the training support in a direction never varied. The learned *context* forecast depends on A to recover E_r u_r, so its error on (2,7) reflects feature-support extrapolation, not a lack of radius information. This biases the learned informed-minus-context gap. Fix by either:
- adding a fit list with A[0]≠1 (for example (2,6) or (3,8)), or
- defining the learned context forecast as the plug-in mean of the learned informed forecast over the known uniform offer law, which matches "knows only its distribution".

**M2 (B and C, pass rules undefined).** B predicts "lower informed error and positive learned gain at the constructed interior price in nondegenerate cells", but it does not say:
- which interior price is primary (mean or midpoint),
- what "nondegenerate" means (proposed: u_low < u_high strictly with the price strictly between them),
- at what aggregation level the prediction is judged (per cell or the weighted summary),
- whether it is judged by point estimate or by interval.

The OM "smaller fraction on restricted grids" also needs strict-versus-weak inequality stated. SGD-DL has an interval rule. B and the C policy comparison need the same kind of rule.

**M3 (B and C, uncertainty source).** Every frozen B and C policy is a deterministic function of the observed state. So expected net gain per cell, and expected terminal score per configuration, can be computed **exactly** from the kernel (u_r for B; propagation for C, which the note already does for the regret identity). The 512 sampled evaluation offers or starts only add Monte Carlo noise. The bootstrap "conditional on the fixed fits" then measures that avoidable noise and omits the real uncertainty: which training sample the learned fit saw. Make the exact expectations primary, keep sampled replay as an implementation check, and quantify learned-fit uncertainty by refitting on K independent training-seed streams (pre-declared K). Report the spread across refits.

**M6 (C, timing and labelling).** The C validation maps and the ToySGD transfer grid are exact, take seconds to compute, and anyone can open them before "freezing". Require the prediction file (OM conflict predictions, ToySGD greedy and two-step sets) to be committed by digest **before** any party computes the validation maps, and record the commit order in the manifest. Relabel the LO "prediction" as a proven invariant (negative control). Any positive LO greedy regret is an implementation fault that blocks, not a scientific failure.

Other omissions (recommended):
- **R3 · B ridge numerics.** With no standardization and λ=10⁻⁶ on 56 cubic monomials, the fit is ill-conditioned (1/n has only three support values, so 1, 1/n, 1/n², 1/n³ are rank 3). Pin the solver, report the condition number, and state the 12-decimal rounding rule for B too. Currently B says "never round a decision input" while C rounds learned gains to 12 decimals, so the two sections conflict for learned forecasts.
- **R4 · ToySGD.** Curvature c only rescales the effective rate (αc). The c-axis is therefore not independent of the rate-grid axis. Say so, or replace it with a non-quadratic or 2-D transfer axis.
- **R5 · Constructed prices.** These use oracle values. They are fine as labelled diagnostics. The learned arms' "interior price" result should be read as conditional on oracle price placement.

## 6. SGD-DL specific

**M4 (state variation).** Every root uses the same prefix (0.01 for five epochs) and a single checkpoint, and remaining epochs and previous rate are constant. Roots then differ only by seed, so the "state" barely varies. Both predictors and the constant reference are likely to collapse to constant rates. That is the same failure that stopped digits E2 Q2 (R1-PAPERC-Q2-FREEZE-STOP: decision-time features gave no state-dependent rule). Either:
- create genuine state variation by design (for example, draw the prefix rate from A per root, or fork at two checkpoint epochs, with these factors in the seed key), or
- declare in advance that the SGD-DL arm tests only "immediate-optimal constant rate vs lookahead-optimal constant rate" and makes no state-specific claim.

**M4b (capacity).** Cubic monomials of about 7 non-constant inputs give about 120 terms. With λ=10⁻⁶ and a pilot-sized development set, likely fewer rows than terms, this is near-interpolation. Pre-declare a degree (1 or 2) or a row-to-term minimum, set before the pilot.

**M5 (divergence).** A rate of 0.05 with momentum 0.9 and no warm-up may produce non-finite or exploding loss. Pre-declare the outcome value for a diverged branch: a scientific outcome, not an infrastructure failure, with a stated finite cap or rank-based handling. Also say how Z and the bootstrap treat it.

## 7. Consistency with R1-SUBMISSION-MIN and the existing contrasts (Q6)

These are consistent:
- C1, C2, the single C3 gate non-pass (confirmed in R1-GATE-PRIMARY-READ-COMPLETE), and the D.3a/D.3b contrasts and readings are preserved.
- D.3c stays descriptive.
- Autoresearch stays the application check.
- Digits Q2 stays closed.
- Q3 keeps R1-PAPERC-GONOGO.
- One shared LO kernel with a recorded digest meets "share one LeadingOnes implementation".

I did not verify the counts "eight D.3a and five D.3b contrasts" against PLAN text; the coordinator should confirm them.

**M7 (ordering and definitions).**
- Under R1-SUBMISSION-MIN and R1-STEP-ORDER (2)(c), the B screen is optional work. State explicitly that it enters the submission only if complete and reviewed, and never delays parts (1)–(4), D.3b included. "Give B priority on shared resources" is ambiguous (Paper B over Paper C, or the submission over DACBench?); replace it with that statement.
- Define the ToySGD "boundary" for the transfer test. The mandate names a momentum boundary, but the grid only classifies four β values. Compute the exact switching points in β∈[0,1] per (c,A,H) by exact piecewise-polynomial root isolation, report all of them (there may be several), and compare the two-step-predicted switching points with the true ones.
- Define the "initial gradient fixed" phrase.

## 8. Mandatory changes (ranked)

1. **M1:** remove the A[0]≡1 collinearity, or use the plug-in context forecast, in B's learned comparison.
2. **M4/M4b:** give SGD-DL genuine pre-action state variation or downgrade its claim to constant-vs-constant. Cap predictor capacity relative to the development rows.
3. **M3:** make exact expected values primary for the deterministic B/C policies. Estimate learned-fit uncertainty by refits across training streams.
4. **M2:** pre-declare the B and C pass/fail rules: primary price, "nondegenerate", aggregation level, interval rule, strict/weak inequalities.
5. **M6:** digest-commit C and ToySGD predictions before anyone computes the validation maps. Relabel LO no-reversal as a proven invariant whose violation blocks.
6. **M5:** pre-declare the outcome value and handling for diverged SGD-DL branches.
7. **M7:** state optional-work ordering under R1-STEP-ORDER (2)(c). Define the ToySGD boundary computation and the "initial gradient fixed" phrase. Unify the rounding rule across B and C (R3).

Recommended: R1 adapter-path and sampler check, R2 n=8 enumeration, R3 ridge numerics, R4 c-axis redundancy, R5 oracle-price labelling.
