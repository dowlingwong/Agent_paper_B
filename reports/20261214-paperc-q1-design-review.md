# Tier-E design review · Paper C Q1 v1.0 (digits E2 whole-policy L vs B)

Reviewer: independent Tier-E (fresh, no prior exposure) · 14 Dec 2026
Object: `docs/r1/proposals/PAPERC_Q1_DESIGN_20261214.md` on `origin/writer-20261214-02-paperc-q1` @ `4b40fa83`
(only changed file vs `origin/main`). Delivery note: `origin/coord/writer:reports/20261214-02-design-paperc-q1.md`.
Governing: `canon/PAPER_C_PLAN.md` (origin/main) §2 Q1 row, §3 "Q1 and Q3", §5; `docs/r1/PLAN.md` rows
R1-PAPERC-DELTA, -EQUIV-DESIGN, -OPE-SUPPORT, -LOOKAHEAD-SCOPE, -Q2-FREEZE-STOP, -Q2-ORACLE-V3;
rev 2 plan `paperC/docs/proposals/PAPER_C_SEQUENTIAL_POLICY_PLAN_20261104.md`; fork result
`docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md`; core readout
`paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md`. Nothing modified.

## Verdict: **REVISE** — and do **not** collect now

The document is careful, honest about its limits and correctly defers collection. But its primary
contrast is degenerate in the E2-only setting it chooses, its headline power numbers are arithmetic of
assumed failure rates rather than statistical power, and the most likely outcome given the Q2 STOP
(no eligible non-threshold L) would be discovered only after ~47 GPU-h typical / ~448 GPU-h stress of
development collection. A cheap headroom go/no-go must come first, and the comparator must be fixed.

---

## 1. Estimand and primary contrast

**Well-defined, yes.** `D_i = Y_iL − Y_iB` per fresh root, ten fresh paired audit seeds, start-centred
OLS intercept equal to the paired mean, whole-campaign unit, no replay of one arm's path through the
other. Unit, pairing and charging rules are clear and match R1-PAPERC-EQUIV-DESIGN.

**Does it answer Q1? Not as stated — the reference B collapses to the immediate rule.**
The design itself derives (§2 B): at E2 the run is already spent, keep offers `m+V(w,c)`, discard
`V(w,c)`, so **B keeps iff m > 0**. With E1 fixed (every admissible candidate executed) the finite-budget
DP adds nothing to the decision. Consequences:

- B ≡ the a0/immediate rule ≡ S at `h_S = 0` (a point of S's own grid). The "strong budget-aware
  one-step controller" of PAPER_C_PLAN §2 is, in this design, the *untuned* immediate threshold. The
  DP fit on 480 support roots is not needed to define B at all (only to "check the equality").
- In the fork feasibility data every one of 96 branches ended at the candidate-run cap with calls to
  spare (RESULT.md §3). The call balance `c` is non-binding, so `V(w,c)` is effectively `V(w)` and
  the budget dimension B prices is irrelevant to its choices.
- Therefore L − B mixes (i) any threshold *level* shift (keep more/fewer near-ties) and (ii) genuine
  state/budget-dependent continuation value. The Q2 STOP says the development signal is exactly (i):
  the fitted rule = always-keep on 15/15 late roots, and the outline README itself names the
  alternative "Perhaps that reference discards measurement ties too readily."
- The design selects L on **paired gain over S** (step 3) but tests **L − B**. Selection criterion and
  confirmatory contrast should be the same contrast.
- Rev 2 (§Q1 row, line 70) made the **tuned static rule N1** the Q1 reference and kept a
  **matched-level guard** for the continuation question. v1.0 demotes the tuned rule to "descriptive"
  and drops the guard — a weakening of the comparator relative to the earlier reviewed plan, even if
  the 12 Dec canon §2 wording invites it.

**Required:** make the primary contrast L − S* where S* is the dev-tuned static rule (whose grid
includes B, so S* is the strongest one-step rule available at E2), or L − max(B,S) chosen on development
by a pre-declared rule (which equals S* here). Report L − B as secondary. Because canon §2 names the
budget-aware reference as primary, this needs an explicit author amendment noting that at E2 with E1
fixed the budget-aware reference reduces to `h = 0`.

## 2. Development-only selection; leakage and forking paths

Test-set leakage: none found. S is tuned on development-only validation replicates; L fit on 480
support roots, screened on 120 held-out, selected on 48 roots; precision block excluded from ranking;
test is fresh. Selection overstatement (0.000146 base / 0.000388 stress) is acknowledged and does not
bias a fresh-root test.

Forking-path risks that remain **open in the text** and must be closed in the design, not "in review":
- "Pin its [m's] exact implementation, units and tie handling before development" — the forecast every
  arm uses is not yet pinned.
- "Pin the logging versions independently before this stage" (N3/N4 logging rules).
- "Reconcile the E2-only projection and any coinciding components in review."
- Seed semantics and width ("Pin the actual seed semantics").
Each is a degree of freedom available after design approval.

Eligibility screen is too weak to separate lookahead from a level shift. L's only non-threshold content
is the `w > 10` split (plus censoring of payoffs). The screen passes if *one* kept `m` ≤ *one* discarded
`m` on the B-path panel and L differs from **B** on ≥ 8 roots. A rule that is 95% a level shift passes.
Require instead: (a) disagreement with **S*** (not B) on ≥ 8 distinct roots; (b) ≥ k (e.g. 8) roots where
L disagrees with the best-fitting single threshold on the panel; (c) the two budget-half thresholds
`−λC(sign, w>10)` differ by a pre-declared amount. Otherwise "no eligible L".

"Run L to test even if both lose to S on development" spends the test block on a policy development
already rates below the comparator. A pre-declared development futility gate (e.g. proceed only if dev
L − S* > 0) does not bias the fresh test and should be added; report the gate outcome either way.

## 3. Comparators and tuning budgets

- **B:** zero effective tuning (rule fixed by algebra). Fine as a secondary, not as the primary.
- **S:** 5 thresholds × 32 roots (160 campaigns), tie-break toward 0. With per-root D SD of order
  0.004–0.008, differences between neighbouring thresholds over 32 roots (SE ≈ 0.0007–0.0014) are
  around or below the 0.002 margin; tie-break to 0 means S will often default to B. Meanwhile L draws on
  600 support roots plus a 48-root selection. Asymmetric. Fix: tune S also by off-policy evaluation on the
  same 480 support roots (same data L uses), or on a larger grid run, and include `always-keep` (h = −∞)
  as a grid point because Q2 points there.
- **Missing control:** a static rule at L's realised mean threshold (rev 2's matched-level guard). Without
  it a win over S* could still be partly level.

## 4. Sample size and power simulation

**The headline 0.799 / 0.313 are not power.** I reproduced them analytically:
joint = gate × (1 − loss)^(3n+4) × complete-study power.
Base 192: 0.9 × 0.9998^580 = 0.801 × 1.000 ≈ 0.799. Stress 192: 0.65 × 0.999^580 = 0.364 × 0.862 ≈ 0.313.
Base 384: 0.9 × 0.9998^1156 = 0.714. All joint columns are reproduced this way. So the joint numbers
encode (a) an invented 90%/65% "prior-stage success" and (b) the design's rule that **any single
lost campaign blocks pooled inference**. "More roots can make a complete study less likely" is a
property of that brittle rule, not of the statistics.

- Counting development-stage failure as an equivalence-power failure conflates feasibility with power.
  R1-PAPERC-DELTA asks for TOST power ≥ 0.80 at the planned n; report it conditional on reaching the test,
  with in-test loss included, and report stage-feasibility risk separately.
- Replace the zero-truncation rule with a pre-declared, blinded, uncharged deterministic re-execution of
  infrastructure losses (same inputs, decided before any outcome read — this is not a result-driven
  retry), plus a tolerance k and bounded-imputation sensitivity with bounds tighter than [−1,1]
  (e.g. the feasible range of audited accuracy gains).
- **SD assumptions look optimistic.** Base SD 0.004 comes from a *fixed-continuation forced-pair* proxy
  (0.0032). Whole-campaign arms that diverge at the first disagreement decorrelate: D SD ≈
  sqrt(2(1−ρ))·SD(Y). Fork data give between-root variance of the immediate difference 7.2e-5
  (SD ≈ 0.0085) and within-fork replicate variance of q 1.0e-5, larger than its between-root variance
  5.3e-6. The stress value 0.008 is a plausible *central* case. Measure SD(Y_B) across roots from the
  existing 60-root a03 pilot before choosing n.
- The tie parameter is cosmetic in the recipe: D on non-ties is scaled by 1/(1−p) mean and
  1/sqrt(1−p) SD, so marginal mean and SD are held fixed and ties do not affect power. In reality L ≈ B
  on most roots (Q2: a0 natural keep 1/24) → zero-inflated, heavy-tailed D; check t-interval calibration
  with tie mass 70–90% and/or use a sign-flip permutation interval.
- **Primary test coherence.** Superiority at α = 0.025 (l > 0) primary, TOST secondary; "practical" needs
  l > δ. Coherent with R1-PAPERC-DELTA. But the simulated true effects (.001 / .0005) are below δ, so
  practical superiority is essentially unreachable (power for l > δ at true δ is ~0.5 by construction).
  Under the base SD, equivalence at δ = 0.002 is trivially powered (complete E0 ≈ 1.0 even at n = 96).
  The design is effectively an **equivalence study of one locked heuristic** — whose negative reading
  ("not materially better for this locked pair") says little about lookahead in general. State this
  plainly in the pre-declaration and pick n for the claim you can make.
- Selected-superiority joint 0.648 at 192 is also gate-limited; complete-study value is not shown.
  Report it.

## 5. Margin and metric

- δ = max(0.002, 0.25 × 0.006613) = 0.002 is correctly derived from binding rows; δ/2 sensitivity is
  pre-declared and not chosen for power. Fine. Typical digits terminal gain ≈ +0.0137 (core readout),
  so δ ≈ 15% of typical improvement — defensible.
- **Metric concern:** Y is *validation* accuracy on fresh training seeds. If the audit validation split
  is the one the search used for keep decisions, fresh seeds remove seed luck but not adaptive
  overfitting to the validation set. A rule that keeps more ties (Q2 direction) could win on validation
  partly by overfitting it. Confirm the split, and add a held-out-split outcome at least as secondary;
  otherwise phrase claims as "validation fit", not "better classifier". Also state validation size:
  0.002 may be below one example per model on digits (averaged over 10 seeds it is measurable, but the
  "two per thousand" gloss is misleading if n_val ≈ 360).
- The start-centred regression gives no variance credit (marginal SD used). Point estimate is unchanged,
  so harmless, but note the deviation from the OLS SE implied by R1-PAPERC-EQUIV-DESIGN.

## 6. Seed namespace and collisions

Window layout (5 × 500,000 above 50,000,000; 512 slots per root; 600 roots) is sound and the interval
check against the 83 registry intervals and the pilot bounds is correctly done (I did not recheck the
metadata file). Two problems:
- **The "any collision stops" rule is near-certain to trigger** if applied to effective 32-bit hashed
  draws, which the design admits slots cannot constrain. Within-study alone, 33,520–134,080 proposer
  draws give ≈ 0.13–2.1 expected 32-bit birthday collisions (n²/2³³), and many more against the other
  registries. Define collision at the **logical key** (namespace, block, root, slot) and use a
  namespace-keyed hash; reserve the hard STOP for instance-seed and audit-seed (data/initialisation)
  overlap, where it matters scientifically.
- Seed semantics must be pinned in this design (does the worker reuse the instance seed; what the
  proposer hash input is) before any review of a roster.

## 7. Cost and pilot-first

Arithmetic checks out: 1,676 campaigns; 33,520 / 134,080 calls; CPU caps per block; typical GPU-h
reproduce from 7 s/call + 1 s/exec (the 24-root fork predicts 3.48 h vs 3.19 h observed — reasonable).
The development stages (1,096 campaigns, 47 typical / 448 stress GPU-h for tuning + support + selection)
dominate and are spent before the probable STOP point (no eligible L). The 30 s/exec stress figure looks
pessimistic, but the typical case is still ~3.4 serial L40S days for n = 192 — material against Paper B
priority.

**Pilot-first is clearly warranted** (see §9).

## 8. STOP rules and falsification

STOPs are plentiful and mostly well specified (support failure, no eligible L, placebo 4/4, any
truncation, drift). Gaps:
- No **headroom/futility** STOP before the expensive support block.
- No development futility gate before test (see §2).
- No pre-declared **outcome → Paper C claim** table. Needed now that Q2 on real data has stopped:
  (a) no eligible L → "with these features lookahead reduces to threshold choice on digits E2";
  (b) S* ≥ L → "threshold shifting suffices"; (c) powered equivalence → "no material advantage for
  this locked pair under these caps"; (d) superiority with l > 0 but l < δ; (e) l > δ. The plan's own
  narrative rule ("If Q2 fails ... remove any title suggesting predictable beneficial switches") should
  be applied to the title now.
- Governance: R1-PAPERC-LOOKAHEAD-SCOPE orders Q2 → Q1 with a prospective real-fork step; the digits
  real-fork line is closed by R1-PAPERC-Q2-FREEZE-STOP. The design correctly makes Q1 conditional, but
  this cannot be resolved by review — it needs an author decision (amend the sequence or accept that
  Q1 runs without the Q2 prerequisite).

## 9. Should Q1 run now?

**No.** Reasons: (i) the scope prerequisite is unmet and requires an author decision; (ii) the
development evidence already in hand (Q2: always-keep; 23/24 natural discards; within-fork continuation
noise exceeding between-root signal; repeated-bad proposal rate 0.908, which weakens the
proposer-feedback channel that E2 lookahead relies on) makes "no eligible non-threshold L" the most
likely outcome of step 3; (iii) with E1 fixed and the call cap non-binding, the allocation channel is
removed by construction, so only proposer-feedback and measurement-ratchet channels remain; (iv) Paper B
priority.

**Recommended redesign as a staged go/no-go:**
- **G0 (desk, zero compute):** from the existing a03 60-root pilot, estimate SD(Y) of the h = 0 policy
  and the implied D-SD range; rerun the §5 sim with those values and power conditional on reaching test.
- **G1 (headroom pilot, ≈ the planned static-tuning block, ~8–10 GPU-h typical):** 32–48 fresh
  development roots × {h = 0 (=B), ±0.25σ, ±0.5σ, always-keep}. Measure whole-policy paired SD, tie
  mass, divergence point, failure rates. Pre-declared futility: if the spread of mean terminal gains
  across all these rules is < δ/2 and the upper CI of best-vs-B is < δ, stop digits E2 Q1 as "no
  headroom for E2 keep/discard control under these caps" (descriptive). If always-keep is best, the
  likely L is a level shift → redesign (different decision type/regime, e.g. binding call cap or E1
  with its own relevance screen) rather than collect the 600-root support block.
- Only on G1 GO: support block, selection, precision, test, with the §1–§6 fixes.

## Mandatory changes (ranked)

1. **Primary comparator:** L vs dev-tuned static S* (grid includes B and always-keep); align selection
   and test contrasts; add the matched-level guard; L − B secondary; author amendment of canon §2 noting
   B ≡ h = 0 at E2.
2. **Insert G0/G1 headroom go/no-go with pre-declared futility** before the support block; add a
   development futility gate before test.
3. **Power section:** separate feasibility from power; replace zero-truncation with blinded uncharged
   re-execution + tolerance + bounded sensitivity; recalibrate SD from the a03 pilot (treat 0.008 as
   central); drop or fix the cosmetic tie parameter; check calibration under heavy zero inflation;
   state that the realistic deliverable is equivalence for one locked heuristic.
4. **Strengthen L eligibility** against level shift (disagree with S* on ≥ 8 roots; ≥ k disagreements
   with the best single threshold; budget-half thresholds actually differ).
5. **Seeds:** define collisions at the logical key; pin seed semantics now; hard STOP only for
   instance/audit-seed overlap.
6. **Close open pins** (m implementation and ties, N3/N4 logging versions, E2-only projection) inside
   the design.
7. **Metric:** confirm audit split vs search split; add held-out-split secondary or restrict the claim
   wording; state validation size.
8. **Outcome → claim table** and title consequence of the Q2 STOP; route the LOOKAHEAD-SCOPE question
   to the author.

---

# Re-review · v1.1 (`origin/writer-20261214-02-paperc-q1-v11` @ `a3c3dde4`, parent `4b40fa83`)

Inputs read: design v1.1 (385 lines); delivery note `25fea954`
(`reports/20261214-02-design-paperc-q1-v11.md`); Local desk check `origin/local-20261214-02-q1-desk` @
`7be0d5cb` `docs/r1/reports/paperc_q1_desk_20261214/README.md`. Spot-checked the audit-split claim in
`paperC/src/paperc/e2_pilot_run.py` (search worker `train_seed=split_seed=seed`; `measure()` audits one
fresh seed per call). I also spot-checked the §5 power arithmetic: superiority .930 and TOST .861 at
SD .008, n 192, and the loss-adjusted values .889/.823 = ×.956. Nothing modified.

## Verdict on v1.1: **ACCEPT WITH CHANGES** (design text). Collection remains deferred on the two open author decisions.

## Item-by-item

| # | v1.0 request | v1.1 status |
|---|---|---|
| 1 | Primary L vs dev-tuned S\*; same contrast for selection and test; matched-level guard; B secondary | **Correctly deferred.** Proposed as `R1-PAPERC-Q1-REFERENCE` pending author amendment of canon §2. The grid includes B (h=0) and always-keep. Selection and test both use L−S\*. Guard M is frozen on G3 at the mean `h_L`. The alternative (L vs B) is stated together with "select against B too and return for redesign", which blocks a quiet mismatch. Good. |
| 2 | Headroom go/no-go before support; dev futility gate before test | **Resolved.** G0 (desk) and G1 (32 roots × 6 rules, 9.2 GPU-h typical) are pre-declared with two STOP rules. G3 says "Stop if the best difference is ≤0". There is no automatic transition between stages. |
| 3 | Power ≠ feasibility; brittle zero-truncation; SD recalibration; ties; calibration | **Mostly resolved.** No G0–G4 clearance probability enters power. SD .008 is now central and .012 stress. The tie model now holds nonzero draws fixed. Calibration failure is stated honestly (false equivalence .055 at 90% ties). There is a blinded one-shot recovery rule and a tolerance of one truncation. **Residual problem:** see N1 below. |
| 4 | Stronger L eligibility vs level shift | **Resolved.** L must disagree with S\* on ≥8 roots and with its own best single cutoff on ≥8 roots (over −∞ and every observed m). It also needs an early/late cutoff difference ≥0.10σ in a common sign cell with ≥8 roots per half. |
| 5 | Seeds: logical-key collisions, pinned semantics | **Resolved.** Logical key is `(pc-q1-v11, digits_mlp, j, i, slot)`. The D26 string and big-endian truncation are pinned. 32-bit equality is logged, not rejected. A hard reject applies to instance or audit overlap. `s` serves as both train and split seed for search, and audit seeds are `s+1..s+10`. Live-registry reconciliation is still correctly left to Local and Compute. |
| 6 | Close open pins | **Resolved.** The m formula, constants SHA, a03 commit and tie semantics (strict cutoff; a measured tie can still have a nonzero forecast) are pinned. Logger versions are frozen as `q1-log/1.1`, including the N3 formula. E1 is execute-if-valid. |
| 7 | Metric / split | **Resolved.** Validation has 359 images, and fresh split seeds are used for audits. The overlap of the image pool is disclosed. The claim is limited to "fresh-split validation". The internal test metric is kept out of logs, policy and analysis. Granularity is stated (1/359 per fit, 1/3590 averaged over 10 fits). |
| 8 | Outcome→claim table; title; LOOKAHEAD-SCOPE | **Resolved / correctly deferred.** The table in §4 covers G-stage failure, dev S\*≥L, u<0, powered TOST, 0<l≤δ, l>δ with M caveat, and inconclusive. The title promise is dropped. `R1-PAPERC-Q1-ORDER` is proposed for the author. |

## New issues introduced or remaining in v1.1 (required changes)

- **N1. The missing-data envelope makes the "one tolerated truncation" largely nominal.** A missing D varies
  over `[−a, 1−a]`, a range of width 1. At n = 192 that moves the mean by up to 1/192 ≈ 0.0052, which is more than 2.5δ.
  Because every claim must hold across the envelope, a single truncation will in practice make TOST
  impossible and require a retained lower limit ≳ 0.005 for superiority. Either state plainly that
  one truncation ≈ inconclusive (and drop the tolerance language), or pre-declare tighter, defensible
  bounds before any data. For example, use the range of fresh-audit terminal gains achievable from this start, fixed from
  development blocks.
- **N2. G1 rule 1 depends only on the point estimate.** "Always-keep joint or sole best" on 32 noisy roots can miss
  the case where always-keep is a hair behind −0.5σ. Then the run proceeds to a 600-root support block although the
  static optimum is plainly at the keep-more boundary. Add: also stop if always-keep is within δ/2 of the best
  mean, or if the best rule is −0.5σ and always-keep's paired difference from it has an upper limit below δ.
  Also define the redesign that rule 1 triggers *before* G1 runs, so that a STOP leads somewhere.
- **N3. Rule 2 wording.** "For this screen only use the observed constant at zero SD" is ambiguous.
  State it as: if a paired SD is zero, U for that rule is its observed constant difference.
- **N4. S\* optimism on G3 (disclose).** S\* is chosen on all 80 roots, including the 48 G3 roots on which L−S\*
  is ranked. S\*'s winner's curse therefore biases dev L−S\* downward, which makes "Stop if ≤0" fire more easily.
  This is conservative and acceptable, but state it.
- **N5. Variance convention is still "needs review".** Using the marginal SD for the decision while R1-PAPERC-EQUIV-DESIGN names
  the OLS intercept estimator is conservative. Resolve it explicitly in the author row or the pre-declaration, not at launch.
- Cost grew to 2,140 campaigns / 103.9–952.6 GPU-h including development (G3 now 8 arms). Development before the test is
  ≈ 67 GPU-h typical. This is acceptable only because G1 and the G3 futility gate front-load the stops.

## Does the desk check already suggest futility? Go/no-go for G1

The desk check cannot evaluate rule 2: it has no whole-campaign paths and no SD(Y). It does, however, make
**rule 1 the most likely G1 outcome**:
- on the 24 fork pairs the tuned cutoff moves to the boundary (−0.5σ keeps 18/24 vs B 1/24). With always-keep
  added, S = always-keep in 24/24 leave-one-out refits.
- choosing the better action in hindsight beats always-keep by only 0.000279 per decision, and the best
  five-point cutoff by 0.000859.
- on a03, B and always-keep disagree on 900–1,139 of 1,200 logged states, while S(−0.5σ) and always-keep disagree on only 60–299.
These are fixed-continuation, single-switch, development proxies. They do not bound a whole campaign.
Even so, together with the Q2 STOP (fitted rule ≡ always-keep), they point to the same conclusion: the visible lever is willingness to
keep, not state-dependent lookahead.

**Recommendation: NO-GO for G1 as a Q1 gate now.** Its most probable result is a STOP under rule 1, which
the existing evidence already anticipates. Both author decisions are still open, and Paper B has priority. If the author wants
whole-campaign numbers anyway, approve G1 only as an explicitly **descriptive** keep-threshold study:
always-keep vs B vs grid, with measured SD(Y), pairing, ties and divergence. Its value would be the paper's descriptive
"keep more ties" finding and the variance input for any redesign. Approve it only after N1–N3 are fixed and the post-STOP
redesign is named.
