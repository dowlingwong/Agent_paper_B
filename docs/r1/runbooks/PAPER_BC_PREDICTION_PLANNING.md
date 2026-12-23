# B+C joint candidate · Prediction × Planning

22 December 2026 · [Joint plan](../../../canon/PAPER_BC_PLAN.md) · [PLAN §10](../PLAN.md#10-open-decisions) · [Existing work order](AUTOML_AS_DAC_NEXT_PHASE_20261126.md) · [Scientific authority](../../../canon/SCIENTIFIC_AUTHORITY.md)

**Current state — AUTHORIZED FOR STAGE REVIEW (23 Dec 2026 · R1-BC-QUALITY-EXPANSION-DEC23 [E3] & R1-BC-QUALITY-X2-X1-DEC23 [X1]).** Under the author's 23 December decisions, prepare and submit pinned Tier 3 stage records to Science for: (a) `E3` (`<= 18 GPU-h`, `<= 7 CPU-h`): the same-backbone `Kev-4B-NoEdit` SFT/calibration control (~3 GPU-h) and the 140-root paired `2×2` single-fork E2 test (20 fresh roots/task, 280 branches, 10-seed audits, ~13 GPU-h); and (b) `X1` (`<= 65 GPU-h`, `<= 15 CPU-h`, scheduled after `X2`): the full end-to-end `2×2` closed-loop policy deployment (`00, 10, 01, 11` from step 0 through `W = 20`, 80 calls with independent evolving histories across 7 T0 tasks × 24 fresh disjoint starts = 672 campaigns + 10-seed terminal audits). Protect `deepthought2` and `R1-B-4A-REPEAT-1878` first. Preserve both standalone B and C manuscripts, C's author-review state and Paper D's separation. No outcome exposure before Science stage `ACCEPT`.

## 1. Evidence ledger before drafting

Writer records source revision, exact population, split, unit, estimator, uncertainty, cost, exclusions, release authority and allowed wording for every table row. Use immutable copies or references. Preserve adverse results, deviations and all original corrections. Count shared roots once. Distinguish development, confirmation and proposed work visually.

| Source | Main-text job | Prohibited inference |
|---|---|---|
| [B training and transfer](../../../canon/PAPER_B_PLAN.md), Sweep 1/2, Kev SFT | Separate prediction on unseen starts from unseen edits. Show prior and history controls, overlap and calibration | Pooling different checkpoints, populations or teacher coverage into one improvement |
| [B replay](../reports/kev_decision_value_20261207/REPORT.md), C1, D.3a/b | Show decisions changed, costs saved and paired terminal uncertainty. Keep multiplicity and original non-pass | Treating saved runs as a terminal gain or an inconclusive test as equivalence |
| B §4A and §4F | Use only independently released reads. §4A compares deployed systems. §4F varies the model-selection objective | Treating those arms as cells in the new factorial design or attributing a policy difference solely to proposal content |
| [C exact controls](../reports/paperc_exact_controls_20261217/score/REPORT.md) | LeadingOnes as a control, OneMax tie with immediate calling, modified ToySGD timing contrast. Show calls used and task-specific units | Transferring an exact result to real search, or equating timing one planner call with repeated planning |
| C digits and SGD-DL | Explain the all-keep development behavior and 37/64 retrospective disagreements. The 192 rows come from 64 roots | Claiming prospective selector performance, or reopening stopped digits collection |
| New experiment below | Direct test of information × planning on the same population | Explaining historical B results causally or claiming a learned RL advantage |

## 2. First experiment to add

**Prioritize a paired 2×2 at one eligible keep/discard fork (E2).** The candidate has run and both actions are legal. Both policies see its measured score. Before execution (E1) the score is unavailable and run/skip changes budget. Keep E1 separate. At E2 the run is already charged. Require a remaining decision after this one so future opportunity is possible.

The primary target is the effect of *access to proposal content* on the value of one planning intervention. Better forecast quality is a measured outcome. Do not assign the label “strong” by construction. The horizon factor operationalizes a particular frozen planner. It cannot identify the effect of every possible planning algorithm.

| Cell | Information available to controller | Action rule |
|---|---|---|
| 00 | History, task, measured score, incumbent, time and remaining budget | Keep if estimated immediate margin is positive |
| 10 | Same plus current proposed edit | Same one-step rule |
| 01 | Same inputs as 00 | Keep if estimated immediate margin plus estimated continuation difference is positive |
| 11 | Same inputs as 10 | Same planning rule as 01 |

Use discard at exact ties across cells. This rule belongs only to the new candidate. Freeze the same proposer, execution history, scoring scale, candidate pool, model capacity, training splits, calibration, action legality, budgets and stopping rules. Remove edit aliases from history-only inputs, including filenames, IDs, cached embeddings, tool traces and planner features. Check by substituting the edit at fixed public inputs. Cells 00/01 must be invariant. Treat an invalid edit substitution as an engineering fixture only.

**Proposed low-cost planner.** Fit a common immediate model and continuation estimator on separate development roots using paired masked and visible inputs. Freeze both before evaluation. For each information condition cache one immediate estimate shared by both horizon arms. The planner adds a prediction of the difference in subsequent gains under a common continuation, trained from development forks only. Restrict its inputs to the assigned view. No oracle futures, realized terminal labels or new simulator calls at decision time. Use the same frozen base and account for training, added inference and calls. Report as a learned estimate of lookahead value. A rollout planner is a distinct, separately costed sensitivity study.

## 3. Collection and implementation order

| Step | Owner | Deliverable and release condition |
|---|---|---|
| J0 | Coordinator + Writer | Record both manuscript versions and hashes, approved evidence ledger and isolated candidate location. No edits to either source |
| J1 | Science | Check the sign argument, signed counterexample, estimands, tie cases, units and leakage risks. Return proof status and falsifiable predictions |
| J2 | Local | Design exact and failure fixtures. Compute estimates incremental CPU/GPU, storage, time and achievable precision. Return a costed design before requesting execution |
| J3 | Local, after development clearance | Exact arithmetic on ToySGD and OneMax. Check a no-continuation case, a reversal and an irrelevant information case. Use LeadingOnes where applicable |
| J4 | Compute + Science, after data and resource clearance | Check restore and action support on new development roots. Use SGD-DL only if both factors can be manipulated independently. Freeze the real-search comparison |
| J5 | Compute, after independent stage release | Collect four recommendations and two branches per eligible fresh search root. Submit immutable paired records to Science |
| J6 | Science + Writer | Independently reproduce the primary table and cost ledger. Draft a joint candidate separately and decide whether a whole-policy extension is justified |

These are proposed responsibilities. Existing B work retains priority. Record explicit approval and resource bounds before each new execution stage. Reuse an existing signed result when sufficient. Never re-run a frozen study to fill a missing cell.

### Cheap controls and task choice

Exact controls test the identity and implementation. When ToySGD or OneMax lacks a meaningful edit view, use a declared abstract information mask and label it synthetic. If the task lacks binary E2 actions, use its native action values only as a mechanism illustration. Do not pool it into the real E2 estimate. In SGD-DL, epoch choice or a hidden future loss cannot stand in for proposal content. If no valid information intervention exists, skip that factorial pilot and retain the observational diagnostic. The principal comparison needs fresh eligible autoresearch roots with actual proposals.

### Minimal real-search design

1. Split complete root lineages into training, calibration, sizing and final evaluation before fitting. Check task, seed, prefix and edit reuse. Report same-edit coverage and unseen-edit strata separately. Exclude all protected B/C/D inputs. Keep the same task mixture for all four cells.
2. Generate an unmodified prefix under one frozen logging policy. Select the first eligible E2 within a prespecified window using only visible history. Record every screened root, including ineligible roots and reasons. The primary population is eligible roots. Do not select on future disagreement or outcome.
3. Produce and hash all four recommendations before revealing either continuation. Record immediate forecast, planning correction, estimated margins, actions, versions, input masks, budget and cost. No recommendation may inspect a branch audit.
4. Verify A/A replay of state, RNG and budgets. Fork keep and discard under one identical continuation policy with no memory of which controller recommended the action. Match exogenous random streams where valid, preserve endogenous history changes, and use fresh independent audit seeds isolated from model selection. Measure immediate and terminal scores. If restoration fails, quarantine the pair and investigate. Label effects as restored-process effects unless live validity is supported.
5. For each cell assign its recommended action's observed branch outcome. Two branches suffice only with identical downstream state conditional on the action, no hidden planner side effects, and equal remaining search allowances. If planning consumes search budget or changes memory, collect separate matched paths or stop. Log actual extra compute and compare net value at a prespecified price separately.
6. If all four rules agree, retain the root with zero action contrast. Never drop flat groups, add roots selectively or use the most favorable continuation. Keep a complete attempt and missingness ledger.

For N eligible roots and K paired continuation replicates this costs 4N recommendations and 2NK continuation runs plus prefixes, A/A checks, training and audits. Estimate each component separately. For a full-policy claim, run four entire policies from fresh paired starts under equal caps with their own evolving histories. That costs 4N campaigns per replicate. A single-fork comparison cannot establish end-to-end equivalence.

## 4. Analysis to freeze before outcomes

Orient all scores so larger is better. Define Y_ih as terminal audited improvement over the common starting incumbent for information i and horizon h. Average matched audit seeds and replicates inside root first. Let u_ih be the keep indicator. For the shared fork, Y_ih = Y_discard + u_ih (Y_keep − Y_discard).

| Contrast | Per-root calculation | Interpretation |
|---|---|---|
| **Primary interaction** | (Y11 − Y10) − (Y01 − Y00) | Change in planning benefit when the edit is visible |
| Information at each horizon | Y10 − Y00 and Y11 − Y01 | Value of edit access at a fixed rule |
| Planning in each view | Y01 − Y00 and Y11 − Y10 | Value of continuation correction at fixed information |
| Average information and planning effects | Average the two corresponding simple effects separately | Balanced factorial main effects |

Verify the primary contrast independently as (u11 − u10 − u01 + u00) × (Y_keep − Y_discard). A positive interaction means a larger planning contrast under edit access. Both planning effects could still be negative. A zero interaction can coexist with large main effects. Show all four means, both planning effects and uncertainty before interpreting complementarity.

**Worked check, synthetic only.** If discard scores 0.40 and keep scores 0.60, with actions (00,10,01,11) = (0,1,1,1), planning gains are +0.20 and 0. The interaction is −0.20. Both information and planning help relative to 00, yet their joint gain is less than additive.

**Diagnostics.** Evaluate matched immediate forecasts against both audited immediate branches with the prespecified proper score. Use RPS only for common ordered bins. Report calibration, decisions changed, improvement versus harm, margin distribution, calls and absolute task-unit effects. A possible reversal in noisy outcomes is not a proven sign change in expectations. Use replicated audits and report unresolved signs. Keep post hoc subgroups exploratory.

**Precision and decision rules proposed for Science review**

- Target a fixed task set. For multiple tasks use an equal-task mean of within-task paired contrasts divided by positive task scales fixed on independent development data. Also report raw units separately. Freeze scale, fallback for zero variance, task weights and eligible population before collection. No claim of unseen-task generalization from a fixed task set.
- Estimate uncertainty by resampling independent root lineages within task, keeping all cells and replicates together. Cluster shared ancestors at the highest independent unit. Report a two-sided 95% interval for the single primary interaction. Freeze bootstrap settings, minimum independent cluster count and small-sample fallback. Adjust the four secondary simple-effect tests together using Holm at 0.05. Treat additional analyses as descriptive.
- Use disjoint development data to estimate the standard deviation s of the **paired interaction**. For one homogeneous population an initial sizing check is N ≈ (2.80 s / δ)² for 80% power at two-sided 5% against a meaningful interaction δ. Validate the full stratified design by simulation including eligibility, attrition and ties. Predeclare N, meaningful margins, maximum cost and stopping rule. Do not copy §4A's margin, use the number of branches as N or size on final outcomes.
- The title's sufficiency claim needs its own test. Define the maximum worthwhile planning gain ε from cost and domain utility before evaluation. For the prespecified information view require a multiplicity-controlled upper confidence bound for planning gain below ε at matched caps. For equivalence require the entire appropriate interval inside [−ε,+ε]. State the tested planner, population and horizon. A null interaction alone answers neither question.
- For timeouts, OOM or interference, preserve original attempts. Mark contaminated timing ineligible for speed claims. If decisions or budgets changed, apply the same prespecified paired-block rule in all cells. Allow only authorized infrastructure retries after reconciliation, never outcome-driven replacements. For bounded outcomes show worst-case missing-pair bounds. If bounds overturn the inference or no defensible bound exists, withhold the confirmatory claim.

## 5. Writing and merge decision

Draft in a separate candidate tree. Freeze a source-to-claim map and original hashes first. Build the whole candidate and inspect figures, references, page flow, tables and appendix cross-links. Do not overwrite, rebase or archive either independent draft. Preserve both even after internal review.

| Main exhibit | Reader's question | Material |
|---|---|---|
| Figure 1 | Why can the right immediate action be wrong later? | One keep/discard example, observed information and two continuation paths |
| Table 1 | Which link in the forecast-to-outcome chain has evidence? | B, with distinct denominators, released comparisons and costs |
| Figure 2 | When does continuation change the ranking? | C's exact contrasts, signs and limits of prospective timing |
| Figure 3 and Table 2 | Does information alter planning benefit? | New paired cell means, uncertainty, interaction, effective N, exclusions and cost |
| Appendix | Could selection or implementation explain the pattern? | Proofs, training, calibration, overlap, audit, restore checks, missingness and sensitivity |

Do not fill an unavailable exhibit with estimates from another stage. Use the working title only if the scope of “enough” is defended. Otherwise prefer *Proposal Information and Planning in Automated Research*.

**Decision memo.** Science states what the data support. Writer presents the joint outline beside each independent abstract. Coordinator records incremental resources and unresolved evidence gaps. The author chooses among the following paths.

- **Joint candidate preferred** when the crossed comparison isolates both factors, terminal evidence is precise enough to discriminate meaningful alternatives, and the argument stands without claiming that synthetic controls explain earlier campaigns. An informative null is eligible.
- **Narrow the candidate** to the local decision if the paired fork is reliable but full campaigns are unavailable. Remove claims about replacing planning across the search.
- **Keep B and C separate** if visibility leaks, continuation differs across cells without a valid replacement design, empirical support is purely synthetic, precision is inadequate, or the two studies still require unrelated conclusions.

Any later submission choice needs a separate decision and an overlap check. This runbook changes no publication state.
