# Independent review · Paper C ICML outline and theory draft (writer/20261213-13)

| Item | Value |
|---|---|
| Reviewed branch / tip | `writer-20261213-13-paperc-outline` @ `2b1363c3e7c8f979f74161c4d07133ee87549723` (base `origin/main` `40f1ad9fd`) |
| Files | `docs/r1/proposals/paperc_icml_outline_20261213/{README.md, theory.tex, previews.tex}` |
| Delivery report | `origin/coord/writer` `0bad8300d` `reports/20261213-13-paperc-outline.md` |
| Card | `origin/coord/coordinator` `tasks/writer/20261213-13-paperc-outline.md` |
| Governing | `canon/PAPER_C_PLAN.md` §1–§5 and "ICML narrative and figures"; runbook §4D, §6, §8; E-SYN record; digits fork RESULT and its review; PLAN §10 R1-PROOF-POLICY, R1-PAPERC-GONOGO/DELTA/EQUIV-DESIGN; Q2 v2 `21f2f1cb` |
| Reviewer | independent (did not write the draft); committed bytes only; no sealed data, credentials or server runs |

**Verdict: ACCEPT WITH TWO SMALL BLOCKING FIXES (B1, B2).** All four theory statements are correct as written,
including the edge cases. No Paper C result is claimed. Every quoted E-SYN and digits number matches the released records.
The structure follows Q2 → Q1 → Q3 and keeps fixed-continuation gains, whole-policy gains, planning and RL apart. The figure plan
correctly says which figures cannot exist yet. The two blocking items are local text fixes. The main scientific weakness is a theory section
whose only non-definitional content is a one-line sign bound. It is not yet linked to the estimand that Q2 measures. §5 ranks the fixes.

Hashes of the governing inputs match the delivery report: E-SYN record `8f74064a…`, digits RESULT `5e7e467f…`,
E-SYN `summary.json` `4cce14b6…` (recorded value in the E-SYN record).

## 1. Mathematical correctness (theory.tex, README Page 2)

I derived each statement independently. I also checked them in exact rational arithmetic with
`margin_check.py` (scratch, not committed) on all 289 points of the (m, C) grid {−2, −7/4, …, 2}².

| Statement (theory.tex line) | Check | Result |
|---|---|---|
| Definitions (L13–23): I_a, Y_a^π, shared x, caps, legality, integrability | Sufficient for linearity of expectation; independence of the paired outcomes is correctly *not* assumed | Correct |
| Identity q^π = m + C^π (L28–37) | (I₁−I₀) + [(Y₁−I₁) − (Y₀−I₀)] = Y₁ − Y₀ pathwise; take E[·∣x] | Correct. It is a definition of C^π, as plan §3 says ("only defines the target") |
| Value of action a: E[Y₀∣x] + a·q^π (L48) | E[Y_a] = E[Y₀] + a(E[Y₁]−E[Y₀]) for a ∈ {0,1} | Correct |
| a_q = 1{q^π>0} maximises terminal value (L46–47) | a_q·q = max(0, q); maximiser unique except at q = 0, where the stated tie rule picks discard | Correct |
| Loss L = (a_q−a_m)q^π = \|q^π\|·1{1[m>0] ≠ 1[q^π>0]} (L50–54) | a_m = a_q ⇒ 0; (a_q,a_m) = (1,0) ⇒ q>0, L = q; (0,1) ⇒ q ≤ 0, L = −q. Always L ≥ 0 | Correct |
| Edge m = 0 | a_m = 0; L = q⁺. "An immediate tie can be costly" (L57–58) | Correct |
| Edge q^π = 0 | a_q = 0; if m>0 the actions differ but L = 0. "A terminal tie costs nothing" (L56–57) | Correct |
| Edge: tie convention | The indicator form hard-codes discard-on-tie for **both** rules. If the comparator kept on ties (m ≥ 0), the written indicator form would be wrong at 16 grid points (m = 0, q ≠ 0) although (a_q−a_m)q stays right. The draft states "Both discard on a tie", and Q2 v2's a₀ keeps iff m̂ > 0. | Correct as conditioned; keep the sentence |
| Sign of the action difference on disagreement (L55–56) | (1,0) ⇒ q>0; (0,1) ⇒ q ≤ 0, so q<0 when q ≠ 0 | Correct |
| \|C^π\| < \|m\| ⇒ same action (L61–64) | m>0: q ≥ m−\|C\| > 0; m<0: q ≤ m+\|C\| < 0. The hypothesis forces m ≠ 0 (m = 0 is vacuous); then a_m = a_q and L = 0 | Correct. State the m ≠ 0 implication explicitly |
| Equality case "need not preserve the action" (L64–66) | \|C\| = \|m\|: m>0, C = −m ⇒ q = 0, a_q = 0 ≠ a_m = 1 (L = 0); m<0, C = −m ⇒ q = 0, both discard | Correct, and the action can change only when m > 0. Worth saying |
| "A larger effect in the same direction also preserves it" (L66; README L39–40) | sign(C) = sign(m) ≠ 0 ⇒ sign(q) = sign(m) | Correct |
| README Page 2 restatement (L33–40) | Same content as the theory section | Correct, but **unlabelled** (B2) |

**Proof-status labels.** theory.tex marks all five paragraphs "proof review pending (R1-PROOF-POLICY)": definitions, identity,
loss formula, sign condition and empirical interpretation. README L33 says to use the theory only after proof clearance. README
L35–40, however, restate the identity, the loss and the sign condition in plain prose with no status mark (B2). Under R1-PROOF-POLICY
these statements still need (a) the independent AI proof-check rating and (b) the coordinator's recorded re-derivation plus edge case.
This review is neither; it is a manuscript-level check. The m = 0, q = 0 and \|C\| = \|m\| cases above are offered as edge cases for (b).

**Precision gaps (not errors).**
- *Which quality.* The plan defines m as the "true" keep-minus-discard gain. theory.tex says "quality of the incumbent". It should say that
  I_a and Y_a^π are expected held-out (audit-distribution) accuracies, not the controller's measured score. Otherwise m and m̂ can be
  conflated, and the Q2 estimand (audited means over ten seeds) is not visibly the theory's quantity.
- *Outcome scale.* The paper's outcome is improvement over the start. Both copies share the start, so the difference is unchanged. One
  sentence should say so.
- *Single intervention.* a_q is the best action **for a one-step deviation followed by π**, not an optimal policy. The draft says "for this
  single intervention" (L46). Keep that qualifier wherever a_q is called "better" or "oracle" (README L37 says "immediate oracle").

## 2. Claims versus evidence

**No Paper C result is asserted.** Page 1's "will improve" is labelled a prediction for fresh forks. Pages 5–7 are conditional on design
and authorization. Every Q1/Q3 quantity is marked **Pending**. `\PCQTwoReading` defaults to `\PCQTwoPending`. The Q1 adjustment
(OLS intercept on centred audited start, addendum 19 Nov) and the Q3 rules (τ̂_d ≥ 0.5δ_n, N6 Horvitz–Thompson, α = 0.025 each with
Holm over passing nodes, TOST power ≥ 0.80) trace to R1-PAPERC-GONOGO, R1-PAPERC-DELTA, R1-PAPERC-EQUIV-DESIGN and G4. Nothing new was introduced.

**E-SYN numbers (README Page 3), checked against the record and the released `summary.json`:**

| Quoted | Record / summary.json | Match |
|---|---|---|
| One run, before D: 3/8 → 9/16, +3/16 | `informative`: one_step 3/8, sequential 9/16, diff 3/16 | Yes |
| One run, before E: 1/2, +1/8 | `Delivery before E` 1/2, +1/8 | Yes |
| One run, after E: 3/8, 0 | 3/8, 0, all 32 agree | Yes |
| "Two runs, before D": 3/8, 0 | `cost-2` (verification_cost 2): 3/8, 0 | Yes. Relabel "verification costs two runs" (M5) |
| q = 1/2, 9/16: nothing; 5/8: +1/16; 1: +7/16 | 3/8, 3/8, 7/16, 13/16 vs 3/8 | Yes |
| −9/8 on 4, 0 on 16, +7/8 on 12 | `paired_gain_difference_counts` {−9/8: 4, 0: 16, 7/8: 12}; (12·7/8 − 4·9/8)/32 = 3/16 | Yes |
| NF/NI: identical decisions on all 32 seeds at 1/16 and 1/8 | `all_decisions_agree` 32 for both | Yes |
| Three runs, three calls; C always kept | run_cap 3, manager_call_cap 3; changes at C are verification requests | Yes |

The draft correctly calls this exact and development-only, with no sampling interval. It also says the intervention is verification, not keep.

**Digits numbers (Page 4), checked against RESULT `5e7e467f…`, the 06 Dec review and Q2 v2:** 24 roots, 48 pairs, 96 branches; +0.000168
immediate and +0.001114 terminal (equal-weight grand means); one natural keep (s54090 trial 10, a late point); 15/24 measured ties;
12/48 immediate and 10/48 terminal audit ties across all ten seeds; 15 late points among the 24 selected trials, which I recounted
from the RESULT trial list (trial ≥ 10); always-keep would change 14 of the 15. **All match.** The labelling is adequate ("development study",
"describe forced choices", "no estimate of the payoff"). Use the record's own word "feasibility" once on Page 4 (M4).

**One factual inconsistency in the opening (B1).** README L13–14 posits "10 of 20 candidate runs and **10 of 80 proposal calls** remain".
In the released digits record every candidate run consumed exactly one manager call: 480 calls for 480 reference runs, and 908 for 908 fork
runs. All 96 branches stopped at `candidate_run_cap` and none at `manager_call_cap`. After 10 charged runs the state is therefore 70 of 80 calls, not 10.
The illustrative state is unreachable under the cited caps. It also implies a binding call budget, which digits never had.

## 3. Structure

- **Order Q2 → Q1 → Q3.** Pages 4–5 cover Q2, Page 6 Q1 and Page 7 Q3. The page-1 example and the page-2 margin come before any observed
  fork, as the ICML narrative requires. This is satisfied.
- **Fixed-continuation vs whole-policy.** This is stated at Page 1 L27–28, Page 6 L141 ("may steer the proposer into unfamiliar states"),
  Page 8 "State shift", theory L75–76 and previews (support text scopes the claim to "this decision"). Satisfied.
- **Planning vs RL.** Page 7 compares frozen trajectory RL with the strongest non-RL sequential method (planning, DAgger, bandits) at
  matched budgets, gated by SPT-1. Page 8 says "Reserve any RL recommendation for Q3". Satisfied.
- **Q2 previews written before data.** All macros carry bracketed `pending` placeholders, and the default is pending. The support,
  contradiction and unresolved rules match plan §3 and v2 (lower > 0; upper < 0; interval touches or crosses 0). The support text correctly
  defers "useful switches" to the four-way win. Two gaps:
  (i) `\PCQTwoMeasure` has no placeholders for switch **direction**, conditional payoff per direction or harmful-switch count. Plan §3
  requires "changed fraction and direction, conditional payoff" (M2).
  (ii) The writer's added `\PCQTwoUnavailable` category is reasonable but conflicts in wording with v2 L196–198. v2 classes "no changes or
  unavailable inference" as *unresolved*. Reconcile one way or the other. Also add a distinct preview for the most likely development
  outcome, the v2 STOP "a₁ equals always-keep on late roots". It is a scientific reading: the continuation-trained rule found no
  state-dependence beyond a constant keep preference. It is not an operational failure (I3).

## 4. Figure plan

| Figure | Feasible now? | Comment |
|---|---|---|
| 1 · oracle map (m × C^π) | **Schematic only** | Correct as planned. Draw the reversal wedges between m = 0 and C = −m and mark the m>0, C = −m zero-loss tie line. Add loss contours: on a reversal L = \|C\| − \|m\| (§5 I1). **Remove or re-scope the E-SYN "timing inset".** E-SYN's action is a verification request, and its +3/16 is a *whole-policy* difference between two controllers. They differ at C, D and E (changed counts 32/16/16). It is not a q^π contrast under one fixed continuation. Placing it on an m × C^π map invites a category error unless the mapping is defined (I2). Real state points need the plan §3 step-2 oracle worlds, which the outline omits (I2). |
| 2 · paired-fork diagram | Yes, as a design diagram labelled "proposed" | Correct. Show that calls are 1:1 with runs in digits (B1) so the two budget bars are not misread as independent. |
| 3 · root-level oriented gains incl. zero mass | **Cannot exist** | It requires fresh locked actions plus paired audits, and none exist. The draft says the feasibility means cannot supply it, which is correct. Plot per direction (M2). |
| 4 · Q1 policy comparison | **Cannot exist** | It requires Q1 campaigns, audits and costs. Keep the Q2 and Paper B estimates off this panel, as stated. |

## 5. Blocking items and ranked improvements

### Blocking (fix before the outline is accepted)

- **B1 · README L13–14 (Page 1).** Replace "10 of 80 proposal calls remain" with "70 of 80 proposal calls remain". One manager call is
  charged per run in the released digits record, and calls never bound. Add "in the development searches every run used one proposal
  call, so the run cap binds". Or pick a remaining-run count and its matching call count.
- **B2 · README L33–40 (Page 2).** Prefix the restated identity, loss and sign condition with "*Proof review pending (R1-PROOF-POLICY).*",
  matching theory.tex, and change "the immediate oracle" (L37) to "the immediate rule with known m". The card requires every theory
  statement to carry the mark wherever it appears.

### Improvements to the scientific argument, ranked

1. **I1 · Make the theory say something the experiment measures.** Today the only non-definitional result is a one-line sign bound. A
   reviewer will call it trivial. Add two short statements, each marked pending R1-PROOF-POLICY. I checked both on the grid above.
   (a) *Tight loss.* For any x, L^π = (\|C^π\| − \|m\|)⁺ on a reversal and 0 otherwise. Hence L^π ≤ (\|C^π\| − \|m\|)⁺, with equality
   whenever the actions differ. This turns "a large C alone need not reverse" into a quantitative bound and gives Figure 1 its
   contours. (b) *Estimand bridge.* For any two x-measurable rules a, c, define L^π(a) = (a_q − a)q^π. Then
   (a − c)q^π = L^π(c) − L^π(a). With actions locked before outcomes and audits independent of selection,
   E[Z_i(c)] = E[(a_{1i} − c_i) D̄_i] is the reduction in expected reversal loss from c to a₁ at the sampled decisions. This is the missing link
   between §3's loss and Page 5's score. It also explains why the a_K and a_D wins are informative.
2. **I2 · Restore plan §3 step 2: an exact E2 keep/discard oracle world.** The plan lists three steps: the NF/NI reduction, oracle worlds
   that vary information arrival, ledger-dependent proposals and edit interactions, and fresh real forks. The outline covers the first and the
   third. E-SYN is about verification timing and compares whole policies, so it cannot populate the m × C map or test the prediction under
   controlled conditions. A small finite world with keep/discard and ledger-dependent proposals would give exact m, C^π, reversal sets and
   oracle loss. It is cheap desk work with no server. It would be the paper's only exact test of "predictable reversals" before digits. If it is
   not added, define the E-SYN mapping explicitly or keep E-SYN out of Figure 1.
3. **I3 · Bridge Q2 to Q1 through policy improvement.** a_q under π = N0 is a one-step rollout improvement of N0. With x the full observable
   history and exact q^{N0}, the standard policy-improvement argument says deploying a_q at *every* decision is weakly better than N0. Q1 can
   therefore fail only through estimation error off the Q2 support (early decisions, states the new policy visits) or because Q1's comparator
   is the stronger budget-aware one-step rule, not N0. Stating this (pending proof review) sharpens Page 8's "state shift" into a testable
   decomposition. It suggests reporting "a₁ everywhere vs N0" descriptively alongside the primary Q1 contrast, subject to author/plan approval.
4. **I4 · Name the most likely outcome.** Development has 1/24 natural keeps, a positive mean terminal difference and 15/24 measured ties.
   v2's own null simulation shows the tree always keeps on late roots in 71.3% of fits. The modal result is therefore a₁ = always-keep → STOP.
   The outline should preview it as a substantive reading ("continuation information reduced to a constant keep preference at these
   decisions") and say what the paper becomes in that case (title change per plan, E-SYN/oracle-world mechanism paper plus negative Q2).
5. **I5 · Budget features are search progress in digits.** Remaining runs, remaining calls and trial index are affine in one another,
   because there is one debit and one call per trial (v2 L109–110 notes this for runs and trial index). Any "budget-dependent" switch therefore
   cannot be separated from incumbent maturity. Say so under Page 8 "Forecast error / state shift". Do not describe a digits split as evidence of
   budget-awareness.
6. **Minor.** M2: add direction, per-direction payoff and harmful-switch placeholders to `\PCQTwoMeasure`. M3: state in theory.tex that
   I_a and Y_a^π are audit-expected accuracies and that the start cancels. M4: say "feasibility" once on Page 4. M5: relabel E-SYN row
   "Two runs" as "Verification costs two runs" and add "verification cost" to the column header. M6: note at L62 that the hypothesis
   implies m ≠ 0. Note at L64 that equality changes the action only when m > 0.

## 6. Scope of this review

Documentation review only. I read committed bytes on `origin/*` and the released E-SYN `summary.json`. I read no sealed payload,
credentials or test labels and ran nothing on a server. This review does not satisfy R1-PROOF-POLICY (a) or (b) for any statement.
