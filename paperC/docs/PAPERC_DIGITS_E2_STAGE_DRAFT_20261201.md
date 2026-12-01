---
stage: paperc_digits_spt1_e2_development
approved: false
task: local/20261201-03
---

# Paper C digits-only SPT-1 E2 development stage

R1-PAPERC-CORE-OPTION1 authorizes a reviewed design under R1-STAGE-APPROVAL. This draft proposes a
`digits_mlp` relevance pilot at `h = 0`, followed by a conditional restore and paired-fork feasibility
check. Each collection needs the author's stage authorization. Keep `tabular_mlp`,
`openml_credit_approval` and `openml_ionosphere` descriptive. E1 control, candidate re-measurement,
incumbent re-audit as a decision, controlled final selection and RL require their own designs and
go/no-go checks. E-INT retains its calibration disposition. Paper B has resource priority.
[Author decision and governing rows](../../docs/r1/PLAN.md#10-open-decisions) ·
[Core decision memo](reports/PAPERC_CORE_DECISION_DRAFT_20261201.md)

## 1. Pilot setting and relevance decision

Propose 60 independent roots at the same declared starting configuration and paired train/split seed
within each root. Use the proposer of record, `gemma4_31b` with thinking off, the structured single-edit
proposal schema, and append-only memory. Bind the B11 harness to `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`
under R1-PAPERC-HARNESS-PIN-SET. The execution note will bind the guarded-first hook, starting config,
environment and route. Proposal checks and failure policy are fixed across all trajectories.
Each root gets a measured start before its first decision. Proposed caps are 20 charged candidate runs
and 80 manager calls. Report the single initial start evaluation separately and apply the same start
procedure and charge to every root or compared policy. E1 follows a fixed execute-if-valid policy.
At eligible E2 decisions the pilot keeps iff `m_hat > 0`. The final configuration is the last
accepted incumbent. The root ends at a binding cap or a declared terminal condition.

**Eligible decision.** Count each root E2 decision at which a valid, finite, effectively changed candidate
has been observed against a recorded incumbent on the campaign seed and both keep and discard are legal.
Include a guarded first trial when it meets these conditions and include an eligible final-budget decision.
Precondition failures, invalid or divergent measurements, incumbent repeats and effective no-ops,
and other forced decisions are recorded with their exclusion reasons. A forecast missing from an otherwise
eligible decision is a coverage failure. Log every proposal disposition and the stage at which it exited.
Use the realized root trajectories as the denominator, excluding all fork, audit and replay observations.

**Immediate forecast.** Use the frozen per-node C3 constant prior from the released G2 `nodes.digits_mlp.A1`
vector. It has zero inert mass for digits and takes no history features, so it can also score the guarded
first trial. Convert the vector to raw-unit `mu, tau` with pinned C3 moment conversion and the 0.15
`sigma_node` floor. With the observed paired increment `d_hat`, log
`m_hat = mu + tau² / (tau² + sigma_cmp²) * (d_hat - mu)`. Use the frozen G2 digits comparison scale,
`sigma_cmp = 0.006613322803772441`, and the declared digits `sigma_node` of the same value.
Keep the forecast, raw comparison, versions and hashes in the decision record. This prior comes from
released Sweep 2 development data. The stage uses neither D.3 campaign outcomes to fit it nor audit values
in the campaign state.
[G2 constants](../../docs/r1/reports/d3_g2_20261127/d3_constants.json) ·
[Moment conversion](../../r1/c3/prior_model.py) · [Units](PLAN_ADDENDUM_20261119.md#a0-definitions-frozen-in-the-spt-1-pre-declaration-unless-stated)

**Estimator.** For each band `b` in {0.25, 0.5, 1.0}, divide the number of eligible decisions satisfying
`|m_hat - 0| ≤ b sigma_node` by all eligible decisions. Pool decision counts and use a two-sided
95% campaign-instance-cluster interval. The campaign key is node, instance seed and starting config.
Use the existing `paperc.relevance` CR1/Wilson procedure, including its sparse-cluster effective sample
size and its t quantile with clusters minus one degrees of freedom. Report the numerator, denominator,
cluster count and interval for each band. Also report root completion, roots with zero eligible decisions,
eligible E2 coverage by trial and remaining budget, each exclusion reason, missing forecasts and
truncation. Log caps and realized charges by root. The 0.25 and 1.0 bands are sensitivities.

**Stakes.** Audit the preceding incumbent and each retained candidate by C(a)'s K = 10 paired fresh-joint-seed
validation method, reusing a root's audit seeds across its distinct configurations. Report the pooled median
of paired increments in `sigma_d`, coverage and a campaign-cluster bootstrap 95% interval with 9,999
resamples of complete roots, including zero-edge roots in the resampling frame. An undefined resampled median is reported with the
number of affected draws and the interval is marked unavailable. Report the post-first-only
median as a sensitivity. The floor is median retained increment ≥ 0.5 `sigma_d` **or** frozen C1 decision
regret ≥ 0.1 `sigma_d`; digits' frozen C1 value is 0.137205 `sigma_d`. C(b)'s guarded audit median
0.800248 `sigma_d` is motivation from earlier development. The stage publishes its own retained audit
coverage. C1 regret and the relevance band use their respective declared noise units.
[C(a) procedure](PAPERC_MEASURE_A_RUNBOOK_20261127.md) · [Coverage and stakes basis](reports/PAPERC_CORE_DECISION_DRAFT_20261201.md)

**Disposition.** Advance to a permitted feasibility check only if the 0.5-band point estimate is at least
10%, its 95% lower bound is at least 5%, the stakes condition holds, and planned coverage is complete.
If a complete and valid pilot has a 95% upper bound below 10%, or misses both stakes floors, stop this
line and report the evidence and coverage. If the threshold remains unresolved after the fixed roster,
the interval is absent or too wide to decide, or coverage is incomplete, report **relevance unevaluated**
and defer. No additional roots are selected in response to the interim estimate. A protocol or restore
STOP goes to the coordinator with the scene preserved. A relevance pass is a development check of
decision prevalence and stakes.

## 2. Conditional paired-fork feasibility

**Snapshot and restore.** Capture the state after the candidate result and before the keep/discard action.
Bind the live workspace and separate incumbent/candidate trees, editable config hashes, current and pending
measurements, ledger prefix, proposer prompt/memory, guard and terminal state, policy state, action mask,
spent and remaining run and call counters, and all RNG positions (proposer sampling and revision/call
cursor, worker train and split seeds, behavior/epsilon draws, and audit cursor). A restored keep updates the
incumbent to the captured candidate; a restored discard keeps the captured incumbent. Both log their own
actions and update proposer memory through the same code. The fork itself charges no second run or call at the
intervention. Both branches start in new restored workspaces and inherit the identical debited prefix.
Record pre-decision state digest and branch outputs under unique IDs.

Propose 12 A/A points, one eligible point per distinct root selected from the complete eligible roster
using the reserved independent design stream, before inspecting any continuation outcomes. Replay the
root's action and behavior with its original RNG positions through termination. Require 12/12 matches of
edit, action, keep decision, budget and next-incumbent sequence, and bitwise key metric parity on the
pinned deterministic CPU layout. Record the first divergent step and mismatch type. Too few replay points
defers the fork check. A mismatch is an R1-PAPERC-RESTORE STOP, and fork data and downstream go/no-go
remain unevaluated for this node pending author disposition.
[Restore contract](PLAN_ADDENDUM_20261119.md#b-fork-restore-fidelity-b11-spt-0)

**Keep/discard pairs.** After a relevance and A/A pass, propose at most 24 forks drawn uniformly without
replacement from roots with an eligible point, with one eligible point sampled uniformly within each
chosen root. Publish the exact sampled roster and each `p_select`, which is
`min(24,M)/M / m_i` for `M` eligible roots and `m_i` eligible points on root `i`. For each point,
apply both legal actions with two predeclared continuation replicates under the frozen N0/default
continuation. Share proposer and worker stream keys between branches within each replicate, preserve
the same budget counters, and log pairing and any seed-cursor divergence. Separate replicate streams
are derived from the saved positions using reviewed deterministic namespaces. Allow the proposer to
react to the restored branch history. Report full paths, caps and endings, legal action and behavior
probabilities, chosen action, policy and seed digests, snapshot success, terminal configuration and
complete paired K = 10 audits. Verify budget and propensity replay and check all output joins before
reading any contrast.

Report the paired terminal audit difference `q = Y_keep - Y_discard`, the audit difference of the
candidate versus the pre-E2 incumbent, and the difference `d` of `q` minus that immediate increment.
Use common fresh validation seeds for each pair and its immediate audit. Log covariates, audit reuse,
selection weights, observed action support, continuations completed and between-root and within-fork
variation. These forks are a feasibility and precision diagnostic. The separate R1-PAPERC-GONOGO
procedure uses N1 and N0 with two replicates each and needs its own declared inputs and review before any
RL go/no-go read. Truncation reasons and proportions are recorded by branch and state stratum. W or N exhaustion is
termination. Bind the pinned harness's parse-failure charges, retry rules, and the truncation
imbalance threshold before launch. The proposed feasibility threshold is zero unrecovered missing
pairs and zero between-branch truncation imbalance per occupied stratum after allowed retries.
An unmatched peer, unrecoverable audit, imbalance beyond the threshold, or protocol STOP suspends
the affected pooled contrasts pending author disposition. Preserve all attempts and report coverage.
Report failed-invalid rates by failure category, repeated-bad proposal rates, and scope rejections
by branch and node as descriptive governance diagnostics. The launch note pre-declares the level
at which differences are flagged.

**Support for a later Q1 proposal.** Use the four E2 strata from `m_hat > 0` crossed with more than
half the worker budget remaining. In later authorized training data keep the declared 15 behavior
components (five base policies, plain and epsilon 0.10/0.25), with component and epsilon draws logged.
Require at least 30 training observations for each legal action in each applicable stratum and FQE
ESS ≥ 200 per candidate. An unvisited stratum is empty only when neither behavior nor candidate
development trajectories reach it. A candidate-only stratum or a shortfall is insufficient data.
Report forced fork interventions separately from naturally logged behavior-policy observations.
Forced actions do not count toward the stated behavior training and ESS targets. The 24-fork
probe cannot certify those targets. If the required support does not fit the cost model, defer
the digits Q1 proposal.
[Support, estimand and truncation rules](PLAN_ADDENDUM_20261119.md#a5-ope-clusters-and-support-on-real-nodes-plan-61)

## 3. Seed and resource proposal

The following half-open blocks are proposed reservations, subject to the reviewed launch registry and
seed expansion. No prospective test seeds are used at this stage.

| Use | Proposed block |
|---|---|
| SPT-1 roots, campaign worker seeds | `[54000, 54060)` |
| Later development fitting and policy selection roots, separate approval | `[54100, 56000)`, with disjoint internal blocks bound before use |
| Prospective paired Q1 roots, separate approval | `[58000, 59000)` |
| SPT-1 analysis and design RNG keys | `60111` restore draw, `60112` fork draw, `60113` continuation keys, `61111` bootstrap |
| SPT-1 fresh joint audits | `[10500000, 10560000)`, 1,000 per root, distinct K = 10 subblocks for root audits and each fork replicate |
| Prospective Q1 fresh joint audits, separate approval | `[10600000, 10610000)`, 10 per paired root |

The launch manifest must enumerate expanded proposer, worker, split, exploration and audit keys by
purpose. Within-stage shared keys are allowed only for declared pairings, replay or repeated audit
configurations. Use the Paper C campaign prefix and keep the same proposer key across matched branches.
The launch checker must prove disjointness across development and prospective test, with measurement
(a)'s Sweep 1 roots and audit block beginning 10,900,000, measurement (b)'s `[62000,62012)` and
`[10901000,10901120)`, Paper B D.3's full declared deployment, smoke, replicate, audit and verify
namespaces, and all other registered uses. Bind exact registry, inputs, generated manifest and checker
hashes before launch. The operator should run an overlap test on a deliberately colliding fixture.
[Registry](../seeds/registry_v1.json) · [Paper B D.3 rev 7 §4](../../docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md#4-instances-and-seeds--declared-blocks-settled-by-r1-d3-choices-2-disjoint-from-every-namespace-in-the-repository)

| Proposed work | Manager calls, upper bound | CPU executions, upper bound |
|---|---:|---:|
| 60 relevance roots, measured starts and up to 21 audited configs per root | 4,800 | 13,860 |
| 12 A/A continuations | 960 | 240 |
| 24 points × 2 actions × 2 replicates, with terminal plus immediate audits | 7,680 | 3,840 |
| Total successful scope | 13,440 | 17,940 |

The fork CPU bound is 1,920 continuation runs and 1,920 audit executions, allowing 10 per terminal plus
10 each for candidate and incumbent per matched replicate. Reusing the audited start, repeated audit
configs and the charged prefix can lower spend. Planning at 7 proposer-seconds per call gives up to
9.3 serial proposer-hours for the pilot and 26.1 for the complete scope. The 7-second assumption is a
rounded planning proxy from the published D.3a A0/A2 proposer-seconds per manager call (6.35/6.59);
hardware and workload differences need an in-campaign receipt. At 30 CPU-seconds per execution the
full scope costs about 149.5 CPU-core-hours before scheduling overhead, with the per-worker T0 bound
of 600 seconds. These are planning quantities. Compute reports observed occupancy, timings, startup,
CPU and proposer charges, retries, and projected balance without displacing Paper B. The launch note
binds a one-thread worker, affinity and reserve, and an eligible proposer lease. It also binds the
technical preflight with the actual runner, hooks, failure classifications, runtime, manifests, path
guards and seal checks. Request new scope before exceeding the proposed collection limits.
[Published planning proxy](../../docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json)

## 4. Conditional Q1 design

Freeze the strongest eligible action-dependent non-RL sequential controller on separate development
campaigns. Proposed candidates are N3 members that model the effect of keep/discard on later search and
N6 supervised policy improvement from supported fork transitions. Select by highest paired mean raw
terminal gain over a tuned static N1 on the locked development selection block, with ties going to
the preordered simpler controller (N3 before N6, then a fixed candidate ID). Use equal and fixed
tuning and validation resources. Freeze selection and training digests before any test read.

Use an N4-style budget-aware one-step reference. Fit a development-only reference law of future
proposals and arrival/invalid rates conditional on time and remaining runs and calls, with the same
law after keep and discard. Price future opportunities using finite-budget dynamic programming over
those resources. Hold the E1 rule and final selection common. The E2 action itself spends neither
resource, and future value in the exogenous model is shared across the two legal actions at the
same remaining budget. Its E2 difference is therefore the common immediate forecast, so the policy
keeps iff `m_hat > 0`. Keep tuned static N1 as a reference. Both Q1 policies receive the same decision-time
fields, immediate forecast, actions, proposer and worker seed streams, and hard run and call caps.
Do not add verification or alter the E1 rule to make the comparator's budget prices bind.

Use fresh paired campaign instances. Audit each start and final configuration with ten fresh joint
validation seeds shared within the policy pair. Estimate the raw paired difference of terminal-minus-start
audited gain by the intercept from OLS on centered audited start. For digits,
`delta_n = max(0.002, 0.25 × 0.006613322803772441) = 0.002`, with sensitivity at 0.001.
At affordable fixed pair count, use SPT-1 variance and cost receipts and whole-pipeline simulation
of training, tuning, selection and testing, including truncation and the same estimator. The Q1
pre-declaration must give the missingness and precision procedure. Use one-sided superiority at
alpha = 0.025 (propose at least 0.80 power at `delta_n`) and TOST at alpha = 0.025 per side for the
declared equivalence margin. If zero-effect TOST power is below 0.80, declare equivalence untestable
before any test read. A sufficiently powered superiority proposal may still proceed. No
confirmatory inference comes from these pilot roots.
[Margin and power rules](PLAN_ADDENDUM_20261119.md#a3-equivalence-design-plan-113-and-r1-paperc-delta) ·
[Paper C plan](../../canon/PAPER_C_PLAN.md)

**Before any Q1 proposal.** Require the relevance and stakes pass, accepted restore fidelity,
sufficient support for the shortlisted controllers, stable paired audit and run accounting, available
Paper B-safe capacity, and an affordable fixed n with the declared precision. A resolvable feasibility
or precision shortfall can go back to the author as a bounded development proposal. Otherwise stop
or defer Q1 with the blocker and coverage. Successful development qualifies only a conditional Q1
proposal. A separate confirmatory design and launch authorization bind n, the specific frozen policies,
budget, hypotheses, thresholds, seeds and data release.

## 5. Stage decision

The coordinator takes the reviewed design to the author to decide the two proposed collection
components and their cost ceiling. Before any collection, B11 implementation, exact runner and
runtime pins, resource window, binding checks, and sealing procedure require accepted review and
a signed launch authorization. Advance the paired-fork component only after the recorded relevance
and restore checks and the authorized release of that component. No real-node collection is in
scope for the current design task.
