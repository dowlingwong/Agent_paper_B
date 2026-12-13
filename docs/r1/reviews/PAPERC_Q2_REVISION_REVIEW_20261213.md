# Independent review: Paper C Q2 digits E2 revision (writer/20261213-06)

| Item | Value |
|---|---|
| Card | `tasks/local/20261213-07-paperc-q2-revision.md` on `origin/coord/coordinator` (reassigned to Writer, Design role) |
| Candidate | branch `writer-20261213-06-design-paperc-q2` @ `fdd72df7229d0ca615b1cead344a98327b72dfad` (one commit on `9e44891ca`, two files) |
| Files | `docs/r1/proposals/PAPERC_Q2_DIGITS_E2_REVISION_20261213.md` (SHA-256 `b64c8cb9…ee74`), `docs/r1/proposals/PAPERC_Q2_DIGITS_E2_PRECISION_20261213.txt` (`4883f47d…7ad`) |
| Writer report | `origin/coord/writer` `a343c3735` |
| Prior design | `40eb133df756cc69287c1c3cf7736cbe458bff2e` (10 Dec, accepted R5 `46eb22ec5`) |
| Governing spec | `origin/main` `9e44891ca`: `canon/PAPER_C_PLAN.md` §3 Q2; runbook `AUTOML_AS_DAC_NEXT_PHASE_20261126.md` §4D, §6; `BATCH_EXECUTION.md` §1; `canon/agents/design/SOUL.md` |
| Released dev evidence | `docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md`; `paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md` (the card's `docs/r1/proposals/...` path does not exist on main) |
| Reviewer | independent (not the author); scratch worktree `~/.paperb-coordinator/rev-q2-20261213` at the candidate tip |

**Data boundary.** Read only the candidate, published plans/runbooks, released aggregate reports and
reviews. No sealed captures, per-root development payloads, test data, credentials, hosts or server
runs. All simulations below are synthetic and use only the published aggregate constants.

## Verdict

**REVISE (design not accepted for a fresh stage); the recommendation to DEFER collection is
correct and endorsed.** The document is careful and largely spec-compliant, its numbers reproduce
exactly, and the reported validation failure is real. But three problems decide the next step:

1. **B1 — the ≥ 8-changed-roots gate does not guard against the always-keep confound; it is most
   easily passed by it.** Because a0 discards 23/24 (14/15 late), any a1 that keeps on late states
   "changes" ≥ 8 late roots. Under a development-calibrated model with **no** state dependence,
   the frozen depth-one a1 keeps on all 15 late roots 71% of the time and passes the gate 87% of
   the time (§2). In those cases a1 ≡ aK on the fresh population and the confirmatory sequence
   must stop at test 3 by construction, after paying for collection.
2. **B2 — the validation "failure" is a genuine finding about the planned final interval, not a
   bug in the approximation.** The equal-tailed bootstrap-t that the design adopts for inference is
   anti-conservative for this zero-inflated, symmetric, high-kurtosis root score: one-sided size
   ≈ .031–.034 and coverage ≈ .930–.944 in all four cells I checked, failing the design's own size and
   coverage criteria. The normal surrogate is closer to nominal; Student-t and the symmetric
   bootstrap-t are at nominal (§4).
3. **B3 — precision is sized only for a1 vs a0, which is not the binding comparison.** The
   attribution claim requires a1 > aK; its power depends on the a1-discard leaf and on true
   heterogeneity in terminal keep-minus-discard, which the released variance decomposition puts
   at a point estimate near zero (between-root true variance ≈ 2.6×10⁻⁷, SD ≈ .0005, versus mean
   .0011). Spec-required attrition is also not simulated (§4, §3).

None of these needs fresh data to resolve. All three are settled by a development-only desk
freeze plus a corrected precision simulation, which is what the document recommends (option A).

## 1. Frozen depth-one tree (question 1)

Specified well: five ordered features, normalized inverse-probability weights (all equal here,
p = 1/20), exhaustive weighted SSE reduction, midpoints with left ≤ midpoint, ≥ 8 distinct roots per
child, ties by feature order then smaller midpoint, constant fallback, exact rational arithmetic,
zero leaf copies a0, 24 leave-one-root-out refits, all from development roots 54072–54095 only, and
a stop if only means are available. Fit is on development only; no fresh outcome enters selection.

Findings:

- **M1 (major) — fit population versus scoring population.** The trees are fit on all 24 roots
  (early and late) but scored only on late states (0–10 credits). A split on remaining credits,
  manager calls or charged count near the early/late boundary makes a1 constant on the fresh
  population. Add a pre-collection check that a1 takes **both** actions on late development roots,
  and report the action-profile table (a1, a0, aI, aK, aD) on the 15 late roots.
- **M2 (major) — eligibility mismatch.** Fresh eligibility excludes no-op, repeated-incumbent and
  not-"effectively changed" candidates; the 24 development points were drawn from all 20 points
  without that filter, and 15/24 had exact campaign measurement ties. The freeze must apply the fresh
  eligibility rule to each development point, report how many of the 15 late roots survive, and count
  the ≥ 8 changed roots only among those.
- **m1 — a0 consistency.** The freeze must show that recomputed a0 = 1[m > 0] reproduces the
  recorded `bayes_threshold/v1` action at all 24 points (23 discards, one keep at s54090). Pin μ, τ,
  the moment conversion and the 0.15σ floor as numbers in the freeze, not only by reference.
- **m2 — redundant features.** Feature 2 (credits remaining / 20) and feature 4 (charged count) are
  affine in each other when retries are zero; the feature-order tie rule makes feature 4 dead. Harmless
  but state it, or drop feature 4.
- **m3 — LOO stability has no consequence.** "Diagnose instability without tuning" is right, but
  state in advance what instability means and what follows (e.g. the full-fit split feature is
  selected in fewer than 16/24 LOO fits, or held-out late actions differ from the full fit on more
  than 3/15 late roots ⇒ defer). Use LOO held-out (not in-sample) leaf means as effect inputs to the
  precision model to avoid winner's-curse optimism.
- **m4 — weighting estimand.** Inverse-p weights fit a visit-weighted target while the primary
  estimand is equal-root. Irrelevant at equal p; say so.

## 2. Attribution controls and the always-keep confound (question 2)

The matched immediate tree aI (same roots, weights, features, capacity, search and ties; target is
the audited immediate difference) meets the spec. The two constants aK and aD are a valid choice
under PAPER_C_PLAN ("constant-action **or** rate-matched feature-blind"). Passing both a1 > aK and
a1 > aD implies E[q · 1(a1 = discard)] < 0 and E[q · 1(a1 = keep)] > 0, which is a stricter and
cleaner state-dependence claim than a rate-matched random comparator (which tests only
Cov(a1, q) > 0). The fixed-sequence ordering and intersection-union reading are correct.

The problem is feasibility, not logic. I simulated the frozen fitting rule on 24 roots with the
released selected trials (15 late), a 15/24 tie indicator, random continuous features, and
q_i ~ N(.001114, 5.33×10⁻⁶) **independent of features** (20,000 replicates; `.rev/tree_null.py`
in the scratch worktree):

| Outcome under no true state dependence | Probability |
|---|---:|
| a1 keeps on all 15 late roots (a1 ≡ aK on the fresh population) | .713 |
| a1 discards on ≥ 4 late roots | .262 |
| a1 discards on ≥ 8 late roots | .129 |
| a1 passes "≥ 8 late roots with a1 ≠ a0" | .871 |

So the gate in PAPER_C_PLAN and runbook §4D, as operationalized here, is nearly uninformative about
the claim. **B1 fix:** before any precision or stage work, require on the late development roots
that a1 (i) takes both actions, (ii) differs from aK, aD and aI each on at least a pre-stated number
of late roots (I suggest ≥ 4 each, in addition to the ≥ 8 vs a0), and (iii) is LOO-stable under m3.
If a1 ≡ aK on late roots, report "constant preference explains the development gain" and defer or
redesign; do not collect. A rate-matched feature-blind comparator may be added descriptively, or
offered to the author as the alternative to the two constants if the IUT is judged too strict.

## 3. Sampling, receipts, A/A, repetitions, score, uncertainty (question 3)

Compliant with PAPER_C_PLAN §3 Q2, runbook §6 and BATCH §1: one uniformly selected eligible late
point per root with ≤ 10 credits, locked lists and keyed draws, p_i recorded, coverage-failure and
empty-root receipts (never counted as agreements), 12-root A/A with two restored replays, forced
keep/discard × two matched repetitions from one snapshot, ten common fresh audit seeds per
repetition, Z_i(c) = (a1 − c)·(q̄_i1 + q̄_i2)/2 with agreements zero, equal-root averaging, no
visit multipliers, repetitions never counted as roots, root = indivisible 4-root batch unit,
explicit contradiction rule (upper bound < 0) and unresolved cases. Costs reproduce
(5,772/11,324 calls; 11,508/22,796 CPU; 17.30/34.02 h; 40,320/78,720 conservative calls; 193.2/380.7
stress hours).

- **M3 (major) — attrition.** The card and PAPER_C_PLAN require attrition in the simulation. The
  design instead suspends inference on any branch loss and notes retention of all 680 branches is
  only ≈ 51% at 0.1% per-branch loss. Either (a) permit deterministic re-execution of a failed branch
  from the same snapshot and keys when the failure is infrastructural and pre-outcome, verified by an
  A/A-style hash equality (this keeps the estimator unchanged), or (b) prespecify a root-loss
  threshold with a sensitivity bound and simulate it. Option (a) needs the next point.
- **m5 — A/A tests the wrong path for the forks.** A/A replays the reference action under reference
  behavior. The paired estimate depends on forced-action branches under N0/`default/v1` being a
  deterministic function of (snapshot, action, keys). Add a small forced-branch replay with identical
  keys on a subset of the 12 A/A roots.
- **m6 — interval method.** See B2: replace the equal-tailed bootstrap-t.
- **m7 —** state the per-switch alternative (.001) against `delta_n = max(.002, .25 s̃_n)`; .001 is
  roughly the development mean of q and half the floor margin. Fine as a planning anchor, but say why.

## 4. Precision simulation (question 4)

**Reproduction.** I extracted the embedded block (SHA-256 `f7c73471…07b8`, matching the writer's
report) and reran it in a fresh process with Python 3.11.5 / NumPy 1.24.3 (anaconda base):
output is **byte-identical** to the published file (SHA-256 `4883f47d…37ad`, 459 lines; rc 0, 415.6 s elapsed with other jobs running, peak RSS 213 MiB). Every quoted number checks against the published output: center/all/96 power .837,
center/E1/96 .790, center/E1/192 .966, k = 1/4/12 at .390/.794/.997, stress (no ties, f = 2, ρ = 0,
E1) **.444 [.440, .448] at 96 and .724 [.720, .728] at 192**; 29 (96) and 2 (192) cells below .80;
size point target missed in 51 and 46 cells; 53/324 normal-vs-reduced misses (20 coverage, 33 power);
cell 52 full-minus-normal power .047 [.0236, .0704]. The calibration algebra
(b = (B − U/2)/(1 − t₀)², v = U/(1 − t₀) − t₀b) is correct for the stated tie/root/repetition model.

**Is the validation failure a bug, a modelling issue or a genuine finding?** I checked the
bootstrap-t code (quantile indexing, studentization, pairing, resample reuse); it is correct. The
misses are **systematic, not noise**: normal coverage exceeds bootstrap-t coverage in 107/108 cells,
normal power is below it in 102/108, normal size below it in 103/108. I then measured absolute
operating characteristics against the known truth with an independent implementation and RNG
(`.rev/abs_oc.py`; 6,000 experiments, B = 1,999; MC SE ≈ .002 for size):

| Cell | Method | One-sided size (nominal .025) | Null coverage | Power at .001/switch |
|---|---|---:|---:|---:|
| 52 (96, E1, t = .40, f = 2, ρ = 0) | normal z | .0257 | .946 | .622 |
| | Student-t | .0240 | .950 | .611 |
| | **bootstrap-t, equal-tailed (planned)** | **.0342** | **.930** | .669 |
| | bootstrap-t, symmetric | .0215 | .954 | .594 |
| | percentile | .0295 | .938 | .648 |
| 41 (96, E1, center) | normal z | .0257 | .949 | .797 |
| | Student-t | .0247 | .951 | .789 |
| | **bootstrap-t, equal-tailed (planned)** | **.0322** | **.937** | .820 |
| | bootstrap-t, symmetric | .0230 | .954 | .777 |
| | percentile | .0310 | .941 | .812 |
| 34 (96, E1, no ties, f = 2, ρ = 0) | normal z | .0275 | .947 | .444 |
| | Student-t | .0253 | .950 | .430 |
| | **bootstrap-t, equal-tailed (planned)** | **.0337** | **.937** | .467 |
| | bootstrap-t, symmetric | .0242 | .953 | .423 |
| | percentile | .0313 | .940 | .461 |
| 95 (192, E1, center) | normal z | .0262 | .951 | .971 |
| | Student-t | .0258 | .952 | .970 |
| | **bootstrap-t, equal-tailed (planned)** | **.0307** | **.944** | .977 |
| | bootstrap-t, symmetric | .0252 | .953 | .969 |
| | percentile | .0280 | .948 | .975 |

The bootstrap-t's extra "power" is bought with inflated size. Mechanism: the root score is a
zero-inflated scale mixture (agreements and exact ties at zero; one- and two-repetition switch
roots with different variances), so it is symmetric with large excess kurtosis. Under excess kurtosis
the sample mean and sample skewness are positively correlated; the equal-tailed bootstrap-t's skewness
correction then lifts the lower bound exactly when the mean is high, inflating one-sided error. The
validation could not see this because it compared two approximations with each other rather than
each with the known null. So: **not a bug; partly a modelling/validation-design issue (no absolute
reference); substantively a genuine finding that the planned confirmatory interval is invalid for
this score.**

Two secondary issues in the screen itself:

- The **size point criterion (≤ .025)** is ill-posed. The normal-z test has true one-sided size
  .0258–.0267 at these n (t-tail at df 84–191), which explains most of the 51/46 misses; and a
  correctly sized test fails a point-at-nominal criterion about half the time from Monte Carlo
  error alone. Rerunning the writer's grid with Student-t critical values (`.rev/grid_t.py`, same
  seed) gives mean size .0244/.0249 and coverage .951/.950; the remaining point misses (8 and 24) are
  MC noise. Use "Wilson upper ≤ .030" alone, or size ≤ .025 + 2 MC SE.
- With Student-t and that size rule, **192 roots pass 52/54 cells for a1 vs a0**; only the two
  "no ties, f = 2, ρ = 0" cells fail (.766 all-eligible, .719 E1). 96 roots still fail 33/54 on
  power. "Neither scenario clears" is therefore driven at 192 by the size artifact plus one stress
  corner, not by a broad power deficit. This does not change the recommendation because of B1/B3.

**Correct precision method (recommended).**

1. Use **Student-t** (df = eligible roots − 1) or the **symmetric bootstrap-t** as the confirmatory
   interval for every comparison; simulate that exact procedure directly, no surrogate.
2. Validate against the known truth: absolute size at δ = 0, coverage, and power, with ≥ 5,000
   experiments per decision cell (MC SE ≤ .0023 for size, ≤ .006 for power near .8). Drop the
   surrogate-vs-surrogate equivalence family.
3. Simulate the **full sequence jointly** on the same synthetic roots: draw each fresh late state's
   action profile (a1, a0, aI, aK, aD) from the frozen late-development profile counts with
   Dirichlet(counts + 1) uncertainty; give q a mean that depends on the a1 leaf (δ_keep, δ_discard)
   with δ values taken from LOO held-out leaf means and from a no-heterogeneity null; report
   P(all four lower bounds > 0), per-test power, and the FWER at the global null.
4. Include attrition (M3) and the two-direction switch case, as the document already promises.
5. Keep the all-cell grid but make sample-size adoption conditional on the binding test (a1 > aK),
   not on a1 > a0.

## 5. Recommendation and next step (question 5)

**"Defer collection" is right**, and for a stronger reason than the document gives: under the
current freeze rule the likeliest development outcome (a1 ≡ aK on late states) makes the confirmatory
attribution impossible regardless of n. The cheapest decisive step is development-only.

**Minimal next step (no server, no fresh data, no collection):**

1. Author authorizes a reviewed, read-only export of per-root development summaries for the 24
   development roots s54072–s54095 (five features, recorded natural action, per-repetition immediate
   and terminal paired means, tie flags, p_i, hashes) from the sealed fork record.
2. Local performs the desk freeze exactly as specified plus M1/M2/m1/m3: the late action-profile
   table, the fresh-eligibility recount, a0 reproduction and LOO.
3. Gate: ≥ 8 late eligible roots with a1 ≠ a0 **and** a1 takes both actions on late roots with ≥ 4
   late disagreements against each of aK, aD and aI. If not met, report and choose B (defer Q2) or a
   prospective redesign; no precision rerun is needed.
4. Only if met: rerun precision per §4 (Student-t or symmetric bootstrap-t; full sequence; attrition)
   and route a fresh review before any stage request.

**Author decision needed — permitted development freeze (option A, amended).**

Proposed reply (NOT yet given): "Approve Q2 option A, amended: authorize a reviewed read-only export
of per-root development summaries for the 24 digits E2 development roots (s54072–s54095) and a desk
freeze of a1, aI, aK, aD on development only. Require the late action-profile table, the fresh-eligibility
recount and LOO stability, and treat a1 identical to always-keep on late roots as a stop. Replace the
bootstrap-t with Student-t or symmetric bootstrap-t and size the full attribution sequence before any
re-review. No fresh cohort, launch, resource reservation or change to Q1 or the RL go/no-go."

## 6. Findings by severity

| ID | Severity | Finding | Fix |
|---|---|---|---|
| B1 | Blocking for collection | ≥ 8-changed gate passed by always-keep (P ≈ .87 under no heterogeneity; a1 ≡ aK ≈ .71) | Late action-profile gate vs aK, aD, aI (§2) |
| B2 | Blocking for collection | Planned equal-tailed bootstrap-t anti-conservative (size .031–.034, coverage .930–.944) | Student-t or symmetric bootstrap-t, validated against truth |
| B3 | Blocking for collection | Precision sized only for a1 vs a0; binding a1 > aK unsized; attrition omitted | Joint full-sequence simulation (§4) |
| M1 | Major | Fit on 24 (early+late), scored on late only | Require both actions on late roots |
| M2 | Major | Fresh eligibility filter not applied to development rows | Recount under fresh rule |
| M3 | Major | Any branch loss suspends inference (≈ 51% retention at 0.1%/branch) | Deterministic pre-outcome re-execution or prespecified loss rule, simulated |
| m1–m7 | Minor | a0 reproduction and pinned constants; redundant feature; LOO consequence; weight estimand; forced-branch A/A; interval; effect-size anchor | As above |

None of the findings require the writer's numbers to change: all reported figures reproduce.

## 7. Reproduction of this review

Scratch worktree `~/.paperb-coordinator/rev-q2-20261213` (detached at `fdd72df72`), directory `.rev/`:
`sim.py` (extracted embedded block), `out.txt` (rerun), `abs_oc.py` / `abs_a.txt` / `abs_b.txt`
(absolute operating characteristics; seeds 11 and 12), `tree_null.py` (seed 20261213), `grid_t.py` /
`grid_t.txt` (Student-t grid, writer's seed). All synthetic; anaconda base Python 3.11.5, NumPy 1.24.3,
SciPy for t quantiles.

## Re-check 13 Dec (v2)

| Item | Value |
|---|---|
| Candidate | branch `writer-20261213-08-paperc-q2-v2` @ `21f2f1cb784a596a87741a2741cac9baaca48931` (one commit on `fdd72df72`, adds two files; `git diff --check` clean; all relative links resolve) |
| Files | `docs/r1/proposals/PAPERC_Q2_DIGITS_E2_V2_20261213.md` (`47aa6481…dab6`), `…_V2_20261213.txt` (`d7eb56aa…e479`) |
| Writer report | `origin/coord/writer` `200dea886` (`reports/20261213-08-paperc-q2-v2.md`) |
| Data boundary | unchanged: candidate, published reports and synthetic runs only; no export, sealed capture or host |

**Verdict: ACCEPTED for the development-only step (option A: reviewed read-only export and desk freeze).
Collection stays deferred and is still not accepted.** v2 does not request a stage. All three blocking
items and the three majors are resolved for the purpose of the desk freeze. The remaining items below
must be fixed before the post-freeze precision rerun, not before the export.

**Reproduction.** I extracted the embedded block (SHA-256 `f85b0b9f…2016`, matching the report) and ran it
with Python 3.11.5, NumPy 1.24.3, SciPy 1.11.1 and one BLAS thread. The output is **byte-identical**
(`d7eb56aa…e479`, header plus 876 rows; 29.9 s, 135 MiB peak RSS). Every quoted figure checks against
the output:
- per-test 192-root no-loss detection .9937/.8653/.8623/.9921; sequence .9937/.8613/.7598/.7560;
- joint detection .3519/.7560/.9669/.9992 without loss and .2540/.3848/.2425/.0676 with loss; stress
  .0821/.2928/.6684/.9382;
- flat dev-like effect: 0/10,000 experiments beat aK at every n; weak and strong effects .1368 and .9976;
- pass counts 1/12/40/36 of 54 cells.

A separate explicit-root implementation of cell 189 (10,000 experiments, own RNG, per-root Student-t)
gives sequence power .9931/.8593/.7615/.7574 and marginal null size .022–.025. This agrees with the
grouped-moment shortcut within Monte Carlo error. The G2 digits A1 moments recompute exactly with
`r1.c3.labels.moments`: μ = −0.00016994067669144936, τ = 0.008295351405661953, floor 0.000991998420565866.

| Item | Status | Evidence in v2 |
|---|---|---|
| B1 late action gate | **Resolved** | STOP if a1 ≡ aK on late roots. Requires both actions, ≥ 8 vs a0 and ≥ 4 each vs aI, aK, aD (`support()`), and ≥ 4 eligible late roots per leaf. A split that only separates early from late fails. |
| B2 interval and size rule | **Resolved for the interval; criterion residual r1** | Paired Student-t is simulated directly with no surrogate. No-loss mean null size is .024–.025 for all four contrasts. The point cutoff at .025 is dropped in favour of Wilson upper ≤ .030. |
| B3 joint sizing | **Resolved as a method** | The full a0 → aI → aK → aD sequence is sized jointly on the same roots. Profiles come from Dirichlet(counts + 1); both switch directions are included. `loo_inputs` takes held-out effects and never in-sample leaves. Loss is simulated at .001 per branch. The fixture effects (±.001) are explicitly hypothetical, and real inputs come only after the freeze. |
| M1 fit vs score population | **Resolved** | Early rows are auxiliary, with late support required per leaf and disclosed. Feasibility uses only late, held-out predictions. |
| M2 fresh eligibility on dev rows | **Resolved** | The same filter applies to every dev point, with the 24 → 15 → surviving flow and tie counts recounted. |
| M3 partial branch loss | **Resolved as specified; residual r2** | Loss is simulated. An optional missingness code, with a [−1, 1] completion envelope that is valid without assuming missing at random, needs explicit approval. Without it, any loss stops. |
| m1 a0 reproduction, pinned constants | Resolved | Numbers pinned. Recompute against `bayes_threshold/v1` at all 24 points; any mismatch stops. |
| m2, m3, m4, m5, m7 | Resolved | Covered: redundant feature disclosed; LOO rule (≥ 16/24 split stability, ≤ 3 late changes, ≥ 4 held-out per action); weight estimand; forced-path A/A on two roots with identical keys; margin anchor. |

**Remaining items (non-blocking for the export and freeze; fix before the post-freeze rerun):**

- **r1, size screen still dominated by Monte Carlo noise.** Without loss, mean null sizes are nominal
  (.024–.025), yet most null-cell failures come only from a pointwise Wilson upper > .030 on one of five
  rates: 14/17 cells at 96, 19/23 at 192, 12/12 at 384 and 18/18 at 768. At R = 10,000 a correctly sized
  test fails this per cell about a third of the time, so the "all checks pass" counts (12/40/36) understate
  feasibility. Before the rerun, predefine either R ≥ 50,000 for null rows or a rule that fails a cell
  only on evidence of excess (for example a Bonferroni-simultaneous Wilson lower limit above .025).
- **r2, loss makes a cohort fragile, not just less powerful.** With [−1, 1] completions, one lost switch
  root swamps an effect of about .001. Joint power with loss falls as n grows (.3848 at 192, .0676 at 768),
  and zero cells pass with loss. In practice a stage needs zero branch loss, which happens with probability
  about .51 at 192 roots and .001 per branch. At stage time, offer the author a deterministic re-execution
  of an infrastructure-lost branch from the same snapshot and keys. It is not outcome-dependent, and the
  new forced-path A/A can verify it bitwise. This is not needed for the freeze.
- **r3, likely outcome.** The dev-like flat effect never beats always-keep, and the dev between-root
  heterogeneity is about 2.6 × 10⁻⁷. The freeze will most likely STOP at the action gate or at the
  held-out discard-mean check. That is the intended cheap early exit and is disclosed.

**Author separation.** Correct. Only the reviewed read-only per-root export for s54072–s54095 and the
development desk freeze need the author. Freeze, gate, LOO and the resized simulation are Local/desk work.
Collection, a cohort, resources and a stage remain separate later decisions. Fresh collection is still
deferred.

**Recorded AUTHOR reply text.** It still fits: read-only dev export plus desk freeze, late action-table
STOP, Student-t or symmetric bootstrap-t, full-sequence sizing before re-review, and no fresh cohort. v2
commits to Student-t, which is covered by that wording. Optionally add "late eligibility recount and
leave-one-out stability" and "including branch loss" to match v2's own proposed reply and draft row
R1-PAPERC-Q2-DEV-FREEZE.

Re-check artifacts: scratch worktree `~/.paperb-coordinator/rev-q2-20261213` (now detached at `21f2f1cb7`),
`.rev2/sim2.py`, `.rev2/out2.txt`, `.rev2/explicit.py`.

## Freeze review 13 Dec

| Item | Value |
|---|---|
| Authority | PLAN §10 13 Dec (e) **R1-PAPERC-Q2-DEV-FREEZE** (author), on `origin/main` |
| Export | `origin/coord/compute` `91170840f` (`reports/20261213-11-q2-dev-export/`, export branch tip `d103076a5`) |
| Freeze | `origin/writer-20261213-16-q2-freeze` @ `e52bb5aaff9d954c578d3b107f35a5009fa1cfb5` (parent `e0fce5356`, the export check, came before fitting); reports `9ce9f92ac` and `819dbbd9a` on `origin/coord/writer` |
| Data boundary | Development only. I used the export and re-ran the exporter against the released record directory on `main` `9ba9d52de`. No test, evaluation, host or credential access. |

**Verdict: the STOP is genuine and robust. Accept the export and the freeze.** On the late development
states, a1 is identical to always-keep. No legal split, LOO refit or leaf size produces a late discard
group. Defer Q2 digits E2 collection; no joint sizing is needed.

### 1. Export
- All seven `SHA256SUMS` entries verify.
- Re-running the committed `q2_dev_export.py` (Python 3.11.5, `--rev 9ba9d52de`) reproduces `roots`,
  `actions`, `targets` and `branches` **byte for byte**. `summary.json` differs only in `exported_utc`.
- The exporter `git archive`s only `docs/r1/reports/paperc_digits_e2_fork_20261206`, which holds the
  released capture copies already on `main`. It verifies the capture manifest first and reads no test or
  evaluation path.
- Counts are 24 roots / 48 repetitions / 96 branches, 15 late, one natural keep (s54090), and ties
  15/12/10. These match RESULT.md and the fork review. Selection p = 1/20 for all roots.
- Every field v2 needs is present: H, tie, validity, novelty, effective-change, legal actions, budgets,
  forecast constants, natural action, five features, per-repetition q and immediate, tie flags, hashes.
- **Minor:** the capture manifest has **113** entries (113/113 OK; sha `569adf8e…`), not the 110 stated
  in the Compute report. The Writer flagged this; the report text should be corrected.

### 2. Freeze followed v2
My recomputation uses exact rationals from the serialized decimals and the v2 rules: five ordered
features, equal normalized weights, ≥ 8 roots per child, strict-improvement ties by feature order then
midpoint, positive keep / negative discard / zero copies a0. It reproduces the Writer's freeze exactly:
- **Eligibility:** all 24 roots pass the fresh filter, so 15 late roots remain. Recomputed a0 matches
  the recorded action and `m_hat` on 24/24.
- **a1** splits on exact measurement tie at 1/2. Leaf means are +0.002383 (9 non-tie roots) and
  +0.000353 (15 tie roots). **Both are positive, so a1 keeps everywhere.**
- **aI** splits on m/σ at −0.138769, discarding on the left (8 roots) and keeping on the right (16 roots).
- **Late profile (a1, a0, aI):** 100: 4, 101: 10, 111: 1. Differences between a1 and a0/aI/aK/aD are
  14/4/**0**/15.
- **LOO:** a1 keeps its split feature in 22/24 fits and keeps 15/15 held-out late roots. aI keeps its
  feature in only 14/24 (< 16), so the immediate control also fails the stability rule.

No rule, threshold or population was changed after fitting. The identical recomputation under the
pre-registered v2 rules confirms there was no tuning.

### 3. Robustness (descriptive, not a rescue)
- In all 24 LOO refits, a1 never discards a late root.
- Of all 50 candidate a1 splits at **any** leaf size, exactly one has a negative leaf. That leaf is a
  single early root (m/σ ≤ −2.199) and the split is illegal under the leaf minimum.
- Only 1 of 15 late roots has a negative two-repetition mean q (−0.00167). Three are exact zeros and the
  late mean is +0.000901.
- No alternative leaf minimum, late-only fit or feature choice could yield a supported discard group.
  None should be tried post hoc.

### 4. What the STOP means for Paper C
Honest wording, suggested:

> "On 24 development roots (15 late E2 states), a depth-one tree trained on terminal keep-minus-discard
> outcomes predicted *keep* at every late state and was identical to always-keep, including under all
> leave-one-out refits. The development data therefore give no state-dependent switch to test, and a
> fresh paired experiment of this design could not attribute any gain to continuation predictions.
> The descriptive pattern is a near-uniform, small terminal advantage of keeping (14 of 15 late roots
> non-negative) against a reference rule that discards measurement ties. This points to a global
> preference or threshold calibration, not state-dependent lookahead."

What the STOP does **not** show:
- It is not evidence that the immediate rule is sufficient. a0 discards where keeping looked weakly
  better, and the matched immediate tree aI also keeps on 11/15 late roots.
- It is not evidence that continuation value is absent in general. With 24 roots and root-level
  SD ≈ 0.0023, heterogeneity of the needed size (≈ 0.001) is not detectable.

The supportable classification is **"no predictable sign change from these features on this decision
(insufficient support for a state-dependent rule)"**. It should not be reported as "immediate rule
sufficient" or "continuation irrelevant".

### 5. Next step
- **Close the digits E2 late Q2 real-fork line as a development STOP.** No collection, joint sizing,
  loss simulation or redesign on these roots.
- **Record the always-keep vs a0 contrast as descriptive only.** It is a threshold or global-preference
  question, closer to Paper B calibration than to looking ahead.
- **Cheap alternative worth designing:** PAPER_C_PLAN §3 steps 1–2. These are oracle and synthetic
  worlds with exact finite-budget DP, where switch regions and their predictability are known by
  construction. It is CPU-only desk work and tests the prediction where it can actually fail.
- **Not cheap:** any new real-task Q2 (earlier states, E1, or a task with real heterogeneity). It needs
  its own support study, costing and approval, and should come after the oracle results show a regime
  where switches are predictable.
- **Author:** a short PLAN row recording the STOP, the wording above and "Q1/Q3 unchanged" is
  sufficient. No new approval is needed to stop.

Re-check artifacts: `~/.paperb-coordinator/rev-q2-20261213/.rev3/` (`freeze_check.py`, `rerun/`, verified
`export/`).

## Oracle worlds review 13 Dec

| Item | Value |
|---|---|
| Authority | PLAN §10 13 Dec (h) **R1-PAPERC-Q2-FREEZE-STOP** on `main` (next Q2 work: PAPER_C_PLAN §3 steps 1–2) |
| Candidate | `writer-20261213-19-paperc-oracle-worlds` @ `5204fe4f93c28e13cb33b852acb08fd714d73504` (parent `309f714d4`; `git diff --check` clean). Files: `docs/r1/proposals/paperc_icml_outline_20261213/ORACLE.md` (`23343103…062a`), `README.md` (`8f668ef2…d4c`), `previews.tex` (`69e5230d…204`) |
| Writer report | `origin/coord/writer` `bac9d7f42` (`reports/20261213-19-paperc-oracle-worlds.md`) |
| Check | Independent exact Fraction implementation: `~/.paperb-coordinator/rev-q2-20261213/.rev4/oracle_check.py` |

**Verdict: ACCEPT WITH ONE REQUIRED CHANGE before Local implements it.** The oracle definitions and the
DP are correct; I derived them independently and they match exactly. Each world isolates one channel.
The STOP wording matches my reading, and the plan does not overclaim relative to Q1/Q3. However, the
"scientific criterion" is **fixed analytically before any run** and cannot fail except through an
implementation bug. It must be framed as an exact verification, or given a genuinely uncertain
component.

### 1. Hard-cap DP (§1), derived exactly
Setup: V(0,n) = V(w,0) = 0, v uniform on {−1, 1, 3}/16, r(v) = max(0, v), and
V(w,n) = E max{V(w,n−1), r(v) + V(w−1,n−1)}.

| w \ n | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 0 | 1/12 | 17/144 | 61/432 | 203/1296 |
| 2 | 0 | 1/12 | 1/6 | 47/216 | 55/216 |
| 3 | 0 | 1/12 | 1/6 | 1/4 | 101/324 |

The run price λ(w,n) = V(w,n−1) − V(w−1,n−1) gives λ(1,1) = 0, λ(1,2) = 1/12 and λ(2,2) = 0, which
matches the stated sanity cases. A +1/16 edit is skipped at (1,2). On all 20 states, a brute-force
decision tree (maximize after each visible proposal) and the priced horizon-one rule (execute iff
r(v) > λ) both equal V exactly. In this exogenous NF/NI world the priced rule *is* optimal, which is the
intended reduction. I did not re-derive the fixed-price E-SYN atoms; that part relies on the released
E-SYN checks.

### 2. E2 worlds (§2): definitions and channel isolation
I enumerated all 3,808 states × 16 atoms × 2 branches with the stated coupling (u < 8p; the 8p values
are integers for every strength). Results:
- **q = m + d·b·g·s/2 holds exactly on every state** (0 mismatches).
- Every terminal quality lies in [0, 1].
- All controls (I-late, I-useless, L-common, X-common) and all exhausted budgets give C = 0.

Each world varies one channel:
- **I** changes only when the signal arrives. The edit and its gain are identical on both models.
- **L** changes only the proposal law.
- **X** changes only the edit's effect on the retained model.

The common random atoms make the paired harm distributions well defined.

### 3. Are the pass criteria frozen, and could they fail? (required change)
The criteria are frozen before running. But the primary criterion is "mean gain versus immediate > 0 in
each of I, L, X on the 204 locked states", and given the frozen design it is a closed-form quantity.

The coarse rule keeps iff m + d·b·1[active]/16 > 0. The predictor is told the direction d and that a
channel is active. Its magnitude 1/16 corresponds to s = 1/2, and the scored strengths are 1/4 and 3/4.
The exact mean gain is **1/136 in each of I, L and X, identically**, because h is matched across
channels by construction. The pieces are:

| Strength | d = −1 | d = +1 | Sum |
|---|---:|---:|---:|
| s = 1/4 (h = 2/64) | −1/32 | +1/32 | **0** |
| s = 3/4 (h = 6/64) | +7/32 | +9/32 | 1/2 |

The orientation asymmetry comes from the strict-inequality tie convention. So a run can only reproduce
1/136. The three channels cannot differ, and "a nonpositive channel contradicts the prediction" can
happen only through a bug.

**Required change.** Choose (a) or (b):

(a) Rename the criterion an **analytic verification**. Freeze the exact expected outputs in the formula
key (1/136 per channel; 0 at s = 1/4; the per-orientation sums; missed and harmful counts) and require
exact equality. Drop "primary prediction" and "contradicts" language for these worlds.

(b) Add a component whose outcome is not known in advance, then freeze the criterion on it. Options:
- a predictor whose magnitude, or direction, must be estimated from training worlds (strengths 1/2 and 1)
  and is scored on held-out worlds without the d or active flags;
- worlds where two channels act in opposite directions;
- noisy observable cues instead of the true direction flag.

(a) is sufficient for PAPER_C_PLAN §3 step 2, which asks to "precompute where the continuation can
change the sign". The falsifiable test remains step 3.

### 4. Top improvements (non-blocking)
1. **Make the budget axis non-trivial.** Only (w,n) = (1,1) is active, so "vary the budget" reduces to
   on/off. Add states with w,n ≥ 2 and use the §1 DP as the common continuation. This connects §1 to
   §2 and shows how h and the switch region shrink or grow with remaining budget.
2. **Report the magnitude-misspecification curve.** Show gain, harmful switches and missed opportunities
   as functions of ĥ/h. The s = 1/4 result already shows that overstating the continuation magnitude by
   2× erases the gain on this grid. This is the most useful lesson for real tasks.
3. **Break the matched-effect symmetry descriptively.** Show atom-level harm distributions per channel.
   I has negative kept gains (gθ with θ = −1); L and X do not. Otherwise the three panels look identical.
4. **Disclose the strict tie convention** (m = 0 discards, q = 0 discards) as the source of orientation
   asymmetry.

### 5. STOP wording and claims
README "Why the digits study stopped" and Page 1 match the reading in R1-PAPERC-Q2-FREEZE-STOP:
- no predicted sign change from these features;
- insufficient support for a state-dependent rule;
- a too-strict tie threshold as an alternative explanation;
- neither "immediate rule sufficient" nor "later search irrelevant".

The table numbers match the freeze (keeps 15/1/11/15/0; differences 0/14/4/0/15; 11 positive, 3 zero and
1 negative late roots). Q1 and Q3 stay separate, ORACLE.md states that a pass covers "only the behavior of
this rule under the supplied cues and finite laws", and no oracle number enters the outline before a
reviewed release. No overclaim found.

## Oracle worlds re-check 13 Dec (v2)

| Item | Value |
|---|---|
| Candidate | `writer-20261213-22-paperc-oracle-worlds-v2` @ `5fc713fa00cf4ee6f7905f8a5279cebd41d0eca4` (parent `5204fe4f9`; `git diff --check` clean). Files: `ORACLE.md` (`75438c8b…d7f6`), new `PREDICTION.md` (`61c4b3d6…9d0`), `README.md` (`8312583c…5605`) |
| Writer report | `origin/coord/writer` `454e7a4ce` (`reports/20261213-22-*`) |
| Checks | `~/.paperb-coordinator/rev-q2-20261213/.rev4/` (`table_check.py`, `pred_check.py`, `pred_pop.py`) |

**Verdict:**
- **Exact verification (ORACLE.md): ACCEPT.**
- **Prediction protocol (PREDICTION.md): ACCEPT WITH ONE REQUIRED CHANGE before Local implements it.**
  The genuine test can fail. Under the frozen rule, however, its joint verdict is decided mostly by the
  cue seed.

### 1. Exact verification (ORACLE.md)
- **Frozen answer table reproduced exactly.** For strength 1/4: useful/neutral/harmful/missed 1/1/2/0
  (sum −1/32) and 2/1/1/0 (+1/32). For strength 3/4: 4/0/0/1 (+7/32) and 4/0/0/2 (+9/32). Per channel
  that gives 16 switches, 52 agreements, 3 harmful and 3 missed, with mean gain 0 (weak), 1/68 (strong)
  and 1/136 (all).
- **Framing is now correct.** Equality is required, it is labelled "analytic benchmark", and the text says
  "reproduction cannot establish predictive skill".
- **Strict-tie asymmetry is disclosed correctly.**
- **Ratio sweep** (0, 1/2, 2/3, 1, 3/2, 2, 3) has checks for zero regret at ratio 1 and zero switches at
  ratio 0. **Per-channel harm histograms** are added. Both are as requested.

### 2. Budget axis with DP continuation, derived exactly
Prices at (1,1), (2,2), (2,3), (2,4) are 0, 0, 7/144, 11/144. For example,
λ(2,3) = V(2,2) − V(1,2) = 1/6 − 17/144 = 7/144, and λ(2,4) = 47/216 − 61/432 = 11/144.

I brute-forced the favoured-minus-unfavoured advantage on all 16 atoms × 3^(n−1) ordinary-proposal tapes.
The special proposal pays one call and executes iff the positive part of its posterior exceeds λ(w,n);
both branches then follow the §1 DP. The result equals the stated formulas exactly for all
4 budgets × 4 strengths × 3 channels (48 cases):
- h_I = [g s − λ]₊ / 2
- h_L = s [g − λ]₊ / 2
- h_X = [g s − λ]₊ / 2

The "strength 1/4 clears 7/144 but not 11/144" remark is also correct: g s = 9/144. The cue thresholds
are integers (256p = 128 + 96t, i.e. 152/176/200/224).

### 3. Can the genuine test fail? Yes, but mostly by chance
I implemented the protocol in floating point:
- training magnitudes {1/2, 1} and test magnitudes {1/4, 3/4}, one active channel or two opposing,
  four budgets, eight cue draws;
- cues are the mean of four ±1 signs with P(+1) = (1 + 3t/4)/2;
- per-budget ridge (XᵀX + I)β = Xᵀy on the labels C;
- the rule a = 1[m + xᵀβ > 0] on m = j/192, scored by (a − 1[m > 0])·q.

Across 400 independent cue seeds:

| Group | Mean | Range over seeds | P(mean > 0) |
|---|---:|---:|---:|
| All 1,184 worlds | +0.000126 | −0.000065 … +0.000252 | .985 |
| Single channel (384) | +0.000442 | +0.000117 … +0.000725 | 1.000 |
| **Opposing (768)** | **−0.000007** | −0.000180 … +0.000119 | **.468** |
| Null (32) | −0.000458 | always negative | 0 |
| **Joint pass** | | | **.468** |

The population version (exact expectation over test cues, β from expected moments) gives:

| Quantity | Value |
|---|---|
| All | +0.000129 |
| Single | +0.000457 |
| Opposing | **−0.000010** |
| Null | −0.000478 |
| β, budgets (1,1) and (2,2) | about 0.0117 per cue |
| β, budget (2,4) | 0.0077 / 0.0100 / 0.0077 |

So the test can fail, and the single-channel and null results are effectively determined. The opposing
group has an expected effect of about zero, slightly negative, against a draw-to-draw SD of about
7 × 10⁻⁵. Its strict-positivity verdict, and with it the joint verdict, is close to a coin flip set by the
committed seed. A single committed draw would make the headline result mostly seed noise.

**Required change before implementation.**
1. Replace the eight test-cue draws by **exact enumeration of the test-cue law**: 5³ = 125 cue vectors
   per profile and budget, with binomial weights. This is cheap, because the continuation gain is reused
   by key.
2. Fit β on **K ≥ 32 independently committed training seed sets**.
3. Freeze the verdict for each group on the mean over the K replicates. A group passes only if the lower
   limit of a pre-stated interval across replicates (for example a t interval over the K means) is above
   zero. A group is "no improvement" if the interval covers zero, and "harm" if the upper limit is below
   zero. Report the per-seed distribution.
4. Publish the population expectations above (or the Writer's own exact computation) as the **pre-stated
   prediction**. The run then tests whether a finite-sample learned rule reaches the population answer.
   It should not be presented as an open question when the design already implies the sign.

Scientifically, the likely finding is informative and should be stated as such: a linear cue rule
learned from training magnitudes transfers when one mechanism acts, but gives no gain when two mechanisms
compete. That is consistent with the digits STOP.

### 4. Other items (non-blocking)
- Null worlds always lose (noisy cues trigger harmful switches). Keeping them inside "all" is fine and
  honest. Report the null group separately, as v2 already does.
- The phrase "If the cues cancel in training, the fitted rule can reproduce immediate everywhere" does
  not describe this roster: the population β is clearly nonzero. Drop it or qualify it.
- Ridge penalty 1 against XᵀX of about 10² per budget gives negligible shrinkage, which is fine. State
  that it only guarantees invertibility.

### 5. What Local needs before implementing
- The revised PREDICTION.md decision rule (§3 above) and its pins.
- Seed commitments for the K training sets.
- The frozen exact-answer table and the 48 h-formula cases above as unit fixtures. The reviewer scripts in
  `.rev4/` can serve as an independent oracle for those fixtures. They are not production code.
- Design and launch review, coordinator authorization and an execution card, as v2 already states.

## Prediction re-check 13 Dec (v3)

| Item | Value |
|---|---|
| Candidate | `writer-20261213-23-oracle-prediction-rule` @ `6f5709704e1e515bb222da9c2df09eeb783cfb31` (parent `5fc713fa0`; `git diff --check` clean). `PREDICTION.md` `9a2441fe…c6a3`; `training-seeds-v3.txt` `0f8f25b2…0e75`; `README.md` `224575dd…cc1b`; `ORACLE.md` unchanged (`75438c8b…d7f6`) |
| Writer report | `origin/coord/writer` `5c8a3e2aa` (`reports/20261213-23-*`) |
| Check | `~/.paperb-coordinator/rev-q2-20261213/.rev4/v3_check.py` |

**Verdict: ACCEPT the prediction protocol (v3) for implementation**, subject to the usual design and launch
pins, coordinator authorization and execution card. Every item required in the v2 re-check is met:

| Requirement | Status |
|---|---|
| Exact test-cue law | All 125 triples are used in lexicographic order with product-binomial weights P_t(r), and x = r/2 − 1. Positive weights summing to one are checked; uniform weights are rejected. There is no test seed. |
| ≥ 32 committed training seed sets | 32 lowercase 64-hex seeds, each LF-terminated, all unique; file SHA-256 matches. Fixed order, no extra replicates. |
| Interval across replicates | One gain per seed and group. Student interval with multiplier 2.04 (t₀.₉₇₅,₃₁ = 2.0395) and exact comparison 32d² vs (51/25)²s². Three-way verdict (improvement / no improvement established / harm). Joint pass requires improvement in all, single and opposing. |
| Population predictions stated in advance | +0.000129 / +0.000457 / −0.000010 / −0.000478, with "we predict joint failure". It also notes that the expectation of a fitted decision need not equal the decision at expected moments. |
| Criteria frozen and able to fail | Yes. No tuning, resampling or second test. An adverse result is retained. |

**Is the verdict still seed luck? No.** I implemented v3 independently: per-seed ridge fits on 8 draws per
profile and budget, exact enumeration over the 125-cue law on the test side, and the 2.04 interval. Over
150 simulated 32-seed studies:

| Group | Verdict frequency | Typical per-seed SD | Half-width |
|---|---|---:|---:|
| All | improvement 150/150 | 1.8×10⁻⁵ | 6.6×10⁻⁶ |
| Single | improvement 150/150 | 9.7×10⁻⁶ | 3.5×10⁻⁶ |
| Opposing | no improvement 113/150, harm 37/150, improvement 0/150 | 2.4×10⁻⁵ | 8.8×10⁻⁶ |
| Null | harm 150/150 | 5.1×10⁻⁵ | 1.8×10⁻⁵ |
| **Joint pass** | **0/150** (95% upper bound ≈ 2%) | | |

Per-seed opposing gains average −5.8×10⁻⁶ and are positive for 40% of seeds. The replicate mean is
therefore close to, but smaller in magnitude than, the population benchmark (−1.0×10⁻⁵), as the document
anticipates. The joint verdict (fail) is now stable across seed sets. The v2 coin flip came from sampled
test cues, and it is gone.

**Non-blocking notes for the readout:**
1. **The opposing sub-label is seed-sensitive.** "No improvement established" occurs about 75% of the time
   and "harm" about 25%, so only "no improvement with competing mechanisms" is a stable statement.
   Pre-state that a "harm" label for the opposing group should be reported but not headlined.
2. **The outcome is computable in advance**, as in any fully specified synthetic world. My simulation
   already gives the expected result: clear gain with one mechanism, none with two opposing, loss on the
   null control. The run's value is an independently implemented, committed confirmation plus the
   diagnostic tables. Present it in the paper as a computed demonstration of when cue-based lookahead
   helps, not as an empirical discovery.
3. **Arithmetic checks out:** 272,000 locked recommendations = 32 × 4 × 125 × 17, and
   10,064,000 = 272,000 × 37. The group identity 37·D_all = 12·D_single + 24·D_opp + D_null holds by
   equal profile weighting.

**What Local needs:**
- Pins for `PREDICTION.md` v3, `ORACLE.md` and the seed file, plus code and manifest.
- The accepted exact-control equality (ORACLE.md) passed first.
- Fixtures listed in v3 §Local handoff: endpoint ties, zero variance, a missing seed, uniform-weight
  rejection, and direct sign enumeration.
- The reviewer scripts in `.rev4/` as an independent cross-check of the four group means for one seed.
  These are not production code.
- Coordinator authorization and a separate execution card.

## Launch acceptance 13 Dec

| Item | Value |
|---|---|
| Launch commit | `local-20261213-19-oracle-prediction-v3` @ **`671ef24ee1f169925c27ea5de9afc9e417683716`** (on exact branch `ec4807d2b`, base `db57e6ef3`; 3 commits, 9 files, +1,328, code/tests/manifest only) |
| Manifest | `paperC/docs/oracle_v3_manifest.json` SHA-256 `763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b` |
| Local report | `origin/coord/local` `643616d89` (`reports/20261213-19-oracle-worlds-exact.md`) |
| Scratch | worktrees `~/.paperb-coordinator/rev-q2-20261213-launch` (tip) and `-launchbase` (`db57e6ef3`); checks in `.rev4/` (`xcheck_launch.py`, `suite_*.log`) |

**Verdict: ACCEPT the exact launch commit `671ef24ee`** for the coordinator-signed, CPU-only synthetic
study. I ran no study phase, drew no production cue, and used no committed seed.

| Requirement | Finding |
|---|---|
| Frozen answer table and 48 formula cases as exact-fraction fixtures | `test_oracle_exact.py` covers the frozen useful/neutral/harmful/missed table including 7/32 and 9/32, the 1/68 and 1/136 means, prices 0, 0, 7/144, 11/144, all 48 priced cases against paired tapes, and 20 decision-tree states. All use `Fraction` equality. |
| Exact-control equality gated before scoring | `controls` must reproduce the 204-state fixture pin `4719a1a3…`, 60,928 pairs, 3,808 states and 48 formula cases. `lock` and `score` refuse unless the controls output is committed exactly once, unaltered and equal to these checks. `score` additionally replays every locked prediction from the committed fits before opening the test key. |
| 125 cue vectors exact | `CUES = product(range(5), repeat=3)`. Weights are the exact product-binomial law, with `check_weights` requiring 125 positive weights that sum to 1 and equal the law. Uniform weights are rejected. |
| 32 committed seeds | The seed file is read via `git show 6f5709704:…`. Its SHA-256 (`0f8f25b2…`), format, uniqueness and count are checked. The sign hash string and 128 + 96t threshold match v3. |
| Interval 2.04 | `classify` compares 32d² with (51/25)²s² exactly. Ties resolve to "no improvement established". Joint pass requires improvement in all, single and opposing. The mixture identity is checked per seed. |
| Pre-stated predictions | `FORECAST` = +129/10⁶, +457/10⁶, −10/10⁶, −478/10⁶. The manifest carries these and `expect_joint_failure: true`. |
| Leak isolation | `decide()` sees only β, m, w, n and three cues, all as rationals. `lock` uses training profiles only. The test key is computed only in `score`. |
| No real data | The new modules perform no file, network or subprocess I/O. The driver reads only the manifest, the design files at the pinned commit and its own committed outputs. |
| Outputs and SHA256SUMS | Each phase writes to a new directory `paperC/docs/reports/oracle_v3/<phase>` with exclusive create, then a seal. The next phase verifies the committed seal. |
| Manifest reproducible | `encode(manifest())` equals the committed manifest byte for byte under anaconda Python 3.11.5. The interpreter hash is therefore that binary or an identical copy. Design commit `6f5709704` is present locally. |

**Independent cross-check.** I used a fixture β (the population β from my v2/v3 checks, not a committed
seed). Local's exact path — `recommendation` → `summarize` over all 37 test profiles × 4 budgets ×
125 cues × 17 margins — matches my independent `.rev4/v3_check.py` formulas for all four groups to
≤ 1.1×10⁻¹⁹:

| Group | Mean gain |
|---|---:|
| All | +1.29217×10⁻⁴ |
| Single | +4.57321×10⁻⁴ |
| Opposing | −9.5469×10⁻⁶ |
| Null | −4.77697×10⁻⁴ |

This also confirms the pre-stated population predictions.

**Tests.** Ran with `PYTHONPATH=paperC/src:.` and `AR_HARNESS_ROOT=harnessa3`, ignoring the two torch
modules.

| Run | Result |
|---|---|
| Focused (`test_oracle_exact.py`, `test_cue_v3.py`) | 22 passed |
| Paper C suite, base `db57e6ef3` | 424 passed, 5 failed, 1 skipped |
| Paper C suite, tip `671ef24ee` | 446 passed, 5 failed, 1 skipped |

The +22 are the new tests. The failure and skip node-ID sets are identical between base and tip:
- `test_learners_p8` ×2
- `test_ope_p7[lightgbm]`
- `test_realloop_skeleton[socket]`
- `test_statistics_p9`
- skip: `openai` not installed

There are no new failures. The tip worktree stayed clean.

**PLAN row.** Use it verbatim. `authorization()` requires exactly this single line on `origin/main`, so
any edit would break the launch check:

```markdown
| R1-PAPERC-Q2-ORACLE-V3 | Approved (coordinator, under R1-COORDINATOR-EXPERIMENT-AUTHORITY). One Mac CPU synthetic controls, lock and score sequence for manifest 763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b. No retry, real data or downstream stage. |
```

**For the execution card (not in code, non-blocking):**
- Run each phase from a clean checkout of `671ef24ee` with `origin/main` containing the row.
- Commit each phase's output and SHA256SUMS before starting the next phase.
- Headline the opposing group as "no improvement with competing mechanisms". Report a "harm" label for
  that group but do not headline it, because it is seed-sensitive (about 25% in the reviewer's
  simulation).
- Present the result as a computed demonstration that confirms pre-stated values, not as a discovery.

## Result review 13 Dec

| Item | Value |
|---|---|
| Authority | PLAN §10 13 Dec (m) **R1-PAPERC-Q2-ORACLE-V3**. The row on `origin/main` matches the launch code's verbatim check. |
| Run | `local-20261213-21-oracle-execution` @ `77c47b984a996604268db855a7981b8955e84ede`. Chain: `671ef24ee` (launch) → `966e4d2f4` controls → `d977b5e3d` lock → `77c47b984` score. |
| Local report | `origin/coord/local` `755dc43d4` (`reports/20261213-21-*`) |
| Reproduction | Scratch clone `~/.paperb-coordinator/rev-q2-20261213-repro` with local commits only, never pushed. Independent check `.rev4/result_xcheck.py`. |

**Verdict: VALID. No anomaly.**

**Run matches launch and manifest.**
- Each of the three run commits adds files only under `paperC/docs/reports/oracle_v3/<phase>/`; no code
  changed.
- The controls commit is the parent of the lock commit, which is the parent of the score commit.
- The launch driver enforces that controls pass and are committed before lock or score, and replays every
  locked prediction before scoring.
- Output files are `.gitignore`d (`*.jsonl`) and were force-added, as my reproduction also had to do.
  This is harmless.

**Byte-identical reproduction.** From a clean clone of `671ef24ee`, I ran the three manifest commands
once each (anaconda Python 3.11.5), committing between phases:

| Phase | Seal | Notes |
|---|---|---|
| controls | `7a7ade2f…` | |
| lock | `52653e5b…` | 272,000 predictions |
| score | `67e1869f…` | |

All three equal Local's. The output tree has **no diff** against `77c47b984`, and `verdict.json` is
`dc886910…`.

**Independent recomputation from the committed seeds.** This uses my own SHA-256 cue hashing, float
ridge and exact 125-cue scoring, not Local's code. The 32 per-seed gains match `verdict.json` in every
group to ≤ 2.2×10⁻¹⁹.

**Outcome against the frozen predictions.** Intervals are mean ± 2.04·s/√32 over the 32 training
samples.

| Group | Mean gain over immediate | Interval | Seeds −/0/+ | Verdict | Pre-stated |
|---|---:|---|---|---|---:|
| All (37 profiles) | +0.000127520 | [+0.000120479, +0.000134561] | 0/0/32 | improvement | +0.000129 |
| Single channel | +0.000442088 | [+0.000439179, +0.000444996] | 0/0/32 | improvement | +0.000457 |
| Opposing channels | −0.000005137 | [−0.000014780, +0.000004506] | 21/0/11 | **no improvement established** | −0.000010 |
| Null control | −0.000463515 | [−0.000484526, −0.000442504] | 32/0/0 | harm | −0.000478 |
| **Joint pass** | | | | **false**, as predicted | |

Every frozen expectation held: single-channel improvement, null harm, opposing "no improvement", and
joint failure. As anticipated, the finite-sample means are slightly smaller in magnitude than the
population benchmarks. Local's report notes a post-run side check that first used 2601/2500 for 2.04².
The study itself uses 51/25, the stored results are unaffected, and no phase was reopened.

**Readout wording.** Local's report is acceptable: it calls the study a "computed synthetic
demonstration", headlines the opposing group as "no improvement established", and reports null harm
separately. Suggested paragraph for the Paper C outline:

> In exact synthetic worlds where the value of later search is known by construction, a coarse
> continuation effect can reverse an immediate keep/discard choice. A linear rule fitted to noisy cues in
> training worlds recovers part of that value in held-out worlds when one mechanism acts: mean gain over
> the immediate rule is +0.00044 per decision, with replicate interval [0.00044, 0.00045], and all 32
> training samples are positive. When two mechanisms pull in opposite directions, the same rule gives no
> established improvement (−0.000005, interval [−0.000015, +0.000005]). When no mechanism acts it loses
> (−0.00046), because noisy cues trigger harmful switches. These values match calculations stated before
> the run. The study is a computed demonstration of when cue-based lookahead can help and when competing
> mechanisms erase it, not an empirical discovery. It says nothing about real search histories, deployed
> policies (Q1) or learning methods (Q3), and it leaves the digits STOP unchanged.
