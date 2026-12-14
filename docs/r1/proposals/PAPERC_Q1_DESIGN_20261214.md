# Paper C Q1 v1.0 · Does looking one edit further improve the final classifier?

14 December 2026 · `writer/20261214-02` · **Design for review only. Defer collection.**
Research base `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`, including the
[ICML plan](../../../canon/PAPER_C_PLAN.md) at `d24a0159`. No experiment, seed assignment,
protected read, new claim or change to the [decision register](../PLAN.md#10-open-decisions).

A trained edit ties the incumbent. Keeping it may make the **next** edit more promising.
Would a controller that anticipates that opportunity finish with a better classifier than
one that prices its remaining runs but assumes its choices do not change future proposals?
Start both searches over, let each change its own history, and compare their final validation
accuracy on the same fresh seeds. Do not replay the winner's path through the other policy.

**Why not run now?** On digits, [889 of 1,200 decisions](../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md)
were near the keep threshold (60 roots; 74.08%, cluster interval 71.18–76.79%). The median
retained increment was 0.548 task noise units. These pass the relevance and stakes checks,
not a test of looking ahead. In the [24-root feasibility study](../reports/paperc_digits_e2_fork_20261206/RESULT.md)
only one sampled candidate was kept naturally. The fitted Q2 rule kept **all 15** late
candidates, just like always-keep. `R1-PAPERC-Q2-FREEZE-STOP` closes that line. No new
late forks or refit. The [oracle demonstration](paperc_icml_outline_20261213/README.md)
gained 0.000442 per decision in single-channel worlds, was unresolved with opposing
channels and lost 0.000464 in the null world. These are computed examples, not an effect
size or variance for real campaigns. Neither Q2 result satisfies the prospective real-fork
step in `R1-PAPERC-LOOKAHEAD-SCOPE`. Keep Q1 conditional on a separately reviewed resolution
of that prerequisite; do not treat this card as permission to bypass it. Q3 keeps its own
`R1-PAPERC-GONOGO` and separate test. No RL training here.

## 1. One population, one primary difference

Use `digits_mlp` only, the a03 validation task, start configuration, split law and guarded
first comparison. Draw new independent instance seeds, not new datasets. A root is the
node, instance seed and start bytes. Reuse of the fixed configuration and edit templates
limits inference to new searches from this start. Inventory template overlap across splits.
On each root reset the full initial state for each arm. Use the same Gemma 4 31B-it
(`gemma4_31b`, thinking off), decoding, memory, legal edits, immediate forecast, training
recipe, seeds by event index and device class. Permit the ledgers to diverge after choices.

* Cap each campaign at **20 charged candidate runs and 80 manager calls**, including
  revisions and invalid calls. Execute every admissible candidate once. A charged divergence
  spends a run and cannot be kept. A charged invalid parse is an outcome. Debit before the
  keep decision (E2); compare even the first success with the measured start. Stop at either
  cap, after resolving the last paid candidate. No execute/skip discretion (E1), verification,
  incumbent re-audit, extra policy calls or retrospective best-of-history selection. Charge
  one common measured start separately. No eligible E2 still gives a terminal incumbent:
  audit the unchanged start, retain zero gain and the empty-decision receipt.
* For arm `j`, `Y_ij` is mean validation accuracy of its terminal incumbent minus that of
  the start on **ten fresh paired audit seeds**. Audit after closure, invisible to all arms.
  Share a start fit only under identical hashes and seeds. Never select a model on test
  audits. The primary estimand is `E[D_i | frozen artifacts]`, `D_i = Y_iL − Y_iB` over
  fresh roots, not over edits or training runs. Publish `L−S` and `B−S` with unadjusted
  paired intervals as descriptive checks. No extra confirmatory family.

## 2. Which policies qualify?

Use the same frozen a03 immediate prediction `m` in raw accuracy units, based on information
available after measuring the candidate but before choosing. Pin its exact implementation,
units and tie handling before development. A missing required forecast stops the stage.
All policies can see the same history and remaining worker and call credits `(w,c)`.

**B, budget-aware one-step.** Fit the exogenous distribution of call outcomes on training
histories only, pooling over choices. Tabulate no-run calls, charged failures and successes
with their `m`. Under that model compute the expected remaining gain `V(w,c)` backwards:
zero if either balance is zero; otherwise average `V(w-r,c-1) + u` over calls, where `r`
is the run debit (0 or 1), and `u=max(m,0)` on success and zero otherwise. This accounts
for wasted calls and the finite opportunity cost `V(w,c)−V(w−1,c)` when `w>0`. At E2 the
run is **already spent**. Keep offers `m+V(w,c)` and discard `V(w,c)`: keep iff `m>0`.
Check this equality at every reachable budget pair. Charging only keep would manufacture
a weak comparator. The DP is strong within this exogenous additive model; it cannot show
an allocation effect with E1 fixed. The test changes the forecast of **future opportunities**.

**S, tuned static.** Keep iff `m>h_S`. On a separate 32-root development grid run all
five thresholds `0, −0.25, +0.25, −0.5, +0.5` times the frozen `σ_node`, in that tie-break
priority. Maximize mean terminal gain assessed with development-only validation replicates.
These replicates are never test audit seeds. If S equals B, retain and disclose the duplicate
rule; do not swap in another threshold. This checks whether simply shifting the cutoff suffices.

**L, two non-RL planning candidates.** Estimate the value of the *next* successful E2
opportunity, not the realized return of the entire logging policy. From each training E2
row record `(runs consumed, calls consumed, max(m_next,0))` up to and including the next
such opportunity, or a zero payoff at termination. Group by current `m>0` and `w>10`
and by current keep/discard. For a query `(w,c)`, zero any payoff whose intervening debits
exceed either balance; zero both forecasts at a terminal boundary. Use the within-cell
normalized inverse marginal action-probability weighted mean for each action. Let `C` be
keep minus discard. Compare `m + λC` with zero for `λ=1/2` and `1`, discarding ties.
This is a short planning approximation, not an identified causal continuation label:
coarse histories and censoring at the logging budget can distort `C`. The two candidates
shrink the **same** estimate differently. No test refit, new teacher, fitted fork target,
or selection among RL methods. This narrower ladder and B rather than N1 as primary
reference are proposals relative to [rev 2 §§2,7,11](../../../paperC/docs/proposals/PAPER_C_SEQUENTIAL_POLICY_PLAN_20261104.md),
not retroactive changes to a comparison.

### Development order and lock

1. Tune S as above. Then budget the [support design](../../../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md):
   600 disjoint roots, 40 per frozen base × exploration component (32 fit, 8 held out).
   Use the five SPT-2 bases N0, N1, N3, N4 and N2, each plain and with uniform legal-action
   exploration at 0.10 and 0.25. Pin the logging versions independently **before** this
   stage; N3/N4 logging rules cannot depend on the transitions about to be collected.
   Reconcile the E2-only projection and any coinciding components in review. Record the
   balanced random assignment, component, exploration draw and the history-updated marginal
   mixture propensity. Distinguish natural and randomized actions. Forced restores contribute
   **zero** support rows. The 480 fit roots supply B and L; 120 held-out roots screen support.
2. On 48 new development roots run B, S and both L candidates from scratch, regardless of
   the sign of their fitted gains. Apply `R1-PAPERC-OPE-SUPPORT` and the [19 Nov addendum](../../../paperC/docs/PLAN_ADDENDUM_20261119.md)
   §§A.5–D. Require ≥30 training decisions per legal action per visited sign × budget cell,
   stage/action coverage for backups, positive propensity for required actions and held-out
   fitted-Q evaluation ESS ≥200 decisions per policy. Report distinct roots too. Empty means
   neither logging nor **any** development policy visited it. Candidate-only visits fail.
   Report the trajectory-weight diagnostic separately. No filling a sparse early-keep cell
   with forced outcomes, post hoc merging or dropping starts.
3. Require B and S to qualify. For each L require both actions on development and a different
   choice from B on at least 8 distinct B-path roots, scored before outcomes. Also require
   that no single threshold on `m` reproduces all those shadow recommendations on the full
   B-path panel (some kept `m` ≤ some discarded `m`). This screens out always-keep and
   a pure level shift, not low precision. Among eligible L choose the largest **paired mean
   gain over S** on the same 48 roots, exact tie to `λ=1/2`, even if both lose. Publish all
   candidates, exclusions and the selection gap. No eligible L → defer; no fallback to Q2.
4. Hash policies, code, development inputs, transitions, feature cutoff, thresholds and seeds.
   Independently replay the lock. Price a disjoint 48-root **development precision** block
   with the locked three arms for variance, pairing, support drift, failure rates and costs,
   not ranking. No new candidate, threshold or claimed effect from this block. A support
   failure here stops advancement. Before test, require the full simulation below, a fixed
   affordable `n`, reviewed roster, reviewed launch commit and new authorization.

## 3. Seed separation and execution contract

**Illustrative capacity, not a roster.** In order grid, mixture, selection, precision, test,
consider separate half-open windows `[50000000 + j·500000, 50000000 + (j+1)·500000)`
for `j=0…4`. Capacity 600 roots per window. Illustrative local offset `512i` for root
`i=0…599`: slot 0 instance; 1–10 fresh validation draws; 11–31 worker/split slots;
32–271 proposer positions (80 × 3); 272–351 exploration; 352–383 order/ancillary;
384–511 unused. Leave the rest unassigned. Share matched streams by logical event,
never by wall time. Record call, revision, run, RNG cursor and realized pairing. Pin the
actual seed semantics and width; if a worker reuses the instance seed, leave spare slots
empty. Intentional A/A repeats use identical inputs, not new independent roots.

I checked [Compute's metadata](https://github.com/dowlingwong/Agent_paper_B/blob/10cd31084d729f8340d0a4b8cab2970a2d72a94f/docs/r1/reports/budget_pilot_registry_20261214/registry_metadata.json)
(SHA-256 `b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6`).
Convert each closed upper endpoint to `hi+1`, keep half-open endpoints, deduplicate the
26 + 62 descriptors. **83 intervals, zero intersections** with the entire proposed span
(`max exclusive end = 20261108`). Also zero against `[6901,6957)`, `[100000000,200000000)`
and `[300000010,400000801)` from the [pilot ruling](https://github.com/dowlingwong/Agent_paper_B/blob/f5879ec91d4e25b85e2dfb610a8db82758911196/tasks/local/20261214-01-pilot-seed-block.md).
This does **not** check actual hashed proposer draws. Slots cannot constrain a 32-bit hash.
Require a reviewed mapping into the windows or defer. Before any reservation Local and Compute
must independently enumerate and compare every effective integer and instance key against
current B/C registries, actual D26 streams, pilot private map (digest `45f42ce4…`), Track S,
D.3, B test, C(a)/(b), Q2, smoke, development and pending blocks, and one another. Keep
private inputs private. Any missing source, alias, overflow, collision or changed map stops;
no redrawing or borrowing the pilot nonce rule. Freeze separate C test registry and signed
manifest before use. This calculation neither registers nor draws a campaign seed.

Follow [BATCH_EXECUTION](../runbooks/BATCH_EXECUTION.md). Randomize arm order by independent
uniform permutation per root before dispatch. Four complete roots per batch, one serial lane;
at most two only after approved isolation. Keep all arms, start and terminal audits together.
At the first four test roots add an exact B placebo replay from the same snapshot, including
stream positions, history, scores and hashes. Require 4/4 matches, no cross-arm state and
fresh A/A engineering validation before deployment. Reconcile durable intents, IDs, leases,
charges and receipts before refill. Reserve worst-case calls, runs, tokens, storage and
all other signed limits. No retry proposed. No automatic handoff across stages, freezes,
reads or scoring. Any refusal, ambiguity, drift, leak, cap threat, unverified receipt or
restore discrepancy freezes dispatch and preserves the scene. Escalate validity to the
author. No result-driven restart. Paper B has priority.

## 4. How to read the result

Fit `D_i = α + β(start_i − mean(start)) + error_i` using the ten-seed start mean. The
intercept is exactly the paired mean; use that mean also for constant start scores. Use
marginal root SD divided by `sqrt(n)`, with no residual variance discount for estimating
the centering mean. Report a two-sided 95% paired t interval `[l,u]`, raw gains, paired
SD, audit variation and achieved pairing. Zero or undefined SD → no inferential verdict.
Predeclare **zero** incomplete roots and zero truncation imbalance: any truncation (including
an uncharged unrecovered parse), invalid audit, missing arm or placebo failure prevents
pooled inference. Report attempted counts, missing arms by stratum and range of possible
means allowing missing `D` in `[−1,1]`, never a complete-case win. Never truncate for
bad scores, ordinary budget exhaustion or charged failures.

`R1-PAPERC-DELTA` and `R1-PAPERC-EQUIV-DESIGN` bind. A quarter of the [frozen paired
scale](../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md) is
`0.006613 / 4 = 0.00165325`. Thus `δ=max(0.002,0.00165325)=0.002` raw accuracy: two more
correct classifications per thousand in expectation. The floor preserves the prior practical
standard even at low measurement noise; it is not an estimate of economic value. Show
`δ/2=0.001` as a stricter sensitivity, not an easier alternative selected for power.

* One-sided superiority at 0.025 requires `l>0`. Practical benefit beyond the floor needs
  `l>δ`. A positive effect smaller than the floor may be real but not worth deploying.
* Secondary equivalence requires both one-sided tests at 0.025 (`l>−δ` and `u<δ`) **and**
  prospective whole-pipeline power ≥0.80 at zero. Otherwise label equivalence untestable
  in advance if underpowered. Holm across nodes separately for each procedure (one node).
  Report both decisions even when both pass. No transfer to other tasks, caps or RL.
* A wholly negative interval contradicts the predicted benefit. Powered equivalence rules
  out a material advantage for this locked pair here. If neither test passes, report the
  comparison as inconclusive. If S matches or beats L in point estimate, show it prominently; a win
  over B alone cannot establish mechanism or cost advantage over a tuned threshold.

Compare first disagreement and later state occupancy, both switch directions, ties, terminal
choices and calls/runs by arm with Q2's fixed-continuation setting. Do not pool their units.
Report invalid trials by cause, repeated bad proposals and scope refusals (counts and per-call
rates, root intervals; flag >5 percentage points between arms). Retain all signs and empty
roots. Publish one row per root × policy with start and endpoint hashes, status/reason,
paired audit ID, gain, stratum visits, calls, charged runs, tokens and cost; separate the
protected values from operational receipts. Only released aggregates go to Writer.

## 5. Simulation: more roots can make a complete study less likely

**Planning assumptions, not power clearance.** The [earlier precision sheet](../../../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md)
uses forced contrasts with a single-pair SD proxy about 0.0032 and 10/48 terminal ties.
Whole searches can diverge more. Assume paired SD at zero of 0.004 or 0.008, ties 20%
or 40%, prior-stage success 90% or 65%, independent unrecovered loss per test campaign
0.02% or 0.10%, respectively. None is measured for Q1. Larger SD includes poorer pairing;
no extra credit for common seeds. The four placebo campaigns can also fail.

20,000 synthetic studies per row. **Complete** columns assume the study can be scored.
**Joint** columns count every blocked study as no decision. `S1` is superiority at +0.001,
`S2` at +0.002, `E0` equivalence at zero. `Selected` uses the noisy development winner,
not a fixed effect. Probabilities rounded to three decimals.

| Scenario | Roots | Mean half-width at 0 | Complete S1 / S2 / E0 | Joint E0 | Joint selected superiority |
|---|---:|---:|---:|---:|---:|
| Base | 96 | .00081 | .675 / .998 / .996 | .844 | .525 |
| Base | 192 | .00057 | .931 / 1.000 / 1.000 | .799 | .648 |
| Base | 384 | .00040 | .998 / 1.000 / 1.000 | .714 | .653 |
| Stress | 96 | .00161 | .220 / .675 / .368 | .180 | .107 |
| Stress | 192 | .00114 | .403 / .928 / .862 | .313 | .132 |
| Stress | 384 | .00080 | .683 / .998 / .997 | .203 | .116 |

Reproduction recipe (NumPy 2.4.6, `default_rng(8614+n)` once per size; base then stress,
40 chunks of 500 studies each). Draw all arrays in this order, independent unless shared:

1. Two fitted L-minus-B effects per study: independent normal perturbations (SD .00035)
   around `[.001,.0005]`. Add `sd*(common normal column + two independent normal columns)/sqrt(96)`
   for 48-root development errors correlated 0.5. Select the higher mean (subtracting the
   same S instead leaves the ranking unchanged). At 192 roots development overstates the
   selected effect by .000146 on average in base and .000388 in stress.
2. Draw two uniform vectors for pretest clearance and complete test, with cutoffs `gate`
   and `(1−loss)^(3n+4)`. Draw a 500 × n uniform array for structural ties (`U<p`), then
   three independent standard normal arrays `X,A,E` of that shape for standardized audited
   start, search variation and residual ten-seed audit noise. On non-ties set
   `D=b/(1−p) + sd*(.25X + sqrt(.75)A + sqrt(.1875)E)/sqrt(1−p)`; otherwise zero. Use
   the same draws for `b=0,.001,.002,−.002` and the selected true effect. This preserves
   marginal mean `b`, not constant variance away from zero. Use the centered intercept
   identity and marginal SE above, t multipliers rounded up to 1.986, 1.973, 1.967 by size.
3. Complete-study false superiority at zero was .0236–.0262; false equivalence at the
   two boundaries .0250–.0295. Coverage across cells was .947–.952. Half-margin E0 at
   192 was .863 base and .003 stress. Monte Carlo SE ≤.00354, about .0011 at .025.
   The boundary excess warrants calibration, not a significance claim.

This proxy compresses support, tuning, training and availability into scenarios. It does not
simulate actual history-dependent missingness or qualify a test. Before fixing `n`, rerun
with development-root resampling, the actual support and static grid, transition refits,
selection, locked precision check, measured common-stream covariance, audit replicates,
ties, correlated loss and all STOPs. Independently validate size at zero and both boundaries,
coverage and power with the exact estimator. Require calibrated tests and ≥.80 power at
+δ for confirmatory superiority; otherwise exploratory only. For equivalence require ≥.80
at zero including stage failures, not just among survivors. Freeze `n` and margin before
any test outcome. At 192 even the base joint estimate is too close to the floor to certify.

## 6. Resource decision

Use [feasibility pricing](../../../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md):
one serial L40S held through CPU work, 7 seconds per local proposer API call, 20 or 80
calls per campaign, 1 or 30 seconds per CPU execution. No paid external API, policy GPU
or training calls. For `k` arms reserve `11+30k` CPU executions per root (one measured
start, ten start audits, twenty candidate runs and ten endpoint audits per arm). Add 41
per placebo. If immutable start sharing fails, stop and reprice. Hours are scenarios, not
wall limits or ceilings. The observed 24-root fork job held 3.19 h for 1,388 calls and
2,822 executions; a service lease includes overhead absent from these calculations.

| Block | Roots | Campaigns incl. replay | Local calls typical / cap | CPU executions cap | Held GPU-h typical / stress |
|---|---:|---:|---:|---:|---:|
| Static tuning | 32 | 160 | 3,200 / 12,800 | 5,152 | 7.7 / 67.8 |
| Support | 600 | 600 | 12,000 / 48,000 | 24,600 | 30.2 / 298.3 |
| Selection | 48 | 192 | 3,840 / 15,360 | 6,288 | 9.2 / 82.3 |
| Precision | 48 | 144 | 2,880 / 11,520 | 4,848 | 6.9 / 62.8 |
| Test scenario | 96 | 292 | 5,840 / 23,360 | 9,860 | 14.1 / 127.6 |
| Test scenario | 192 | 580 | 11,600 / 46,400 | 19,556 | 28.0 / 253.2 |
| Test scenario | 384 | 1,156 | 23,120 / 92,480 | 38,948 | 55.8 / 504.4 |

Choose **one** test size only after review. With 192 roots the total would be 1,676
campaigns including four replays, 33,520–134,080 calls, ≤60,444 CPU executions and
82.0–764.4 held GPU-h under these assumptions. Price CPU fitting, isolation fixtures,
startup, transfer, storage and actual token limits separately before authorization. No
resources assumed. Reducing test size alone leaves the 1,096 development campaigns.

**Recommendation and proposed row for the author:** `R1-PAPERC-Q1-DESIGN — Retain the
digits E2 whole-policy contrast L versus B with S descriptive for planning only. Defer
collection. Require resolution of Q2 sequencing, supported nonconstant controllers,
independent review, calibrated whole-pipeline precision and cost, disjoint registries and
separate stage approvals. No seed reservation, protected access, launch or Q3 change.`

Alternative: keep only the synthetic demonstration and Q2 STOP, spending zero new campaign
hours and leaving real deployment unanswered. Coordinator routes fresh design review and
scope decisions. Local would supply pinned policies, validator, simulated failure tests and
analysis; Compute would verify isolation, actual service timings, capacity and seed receipts.
The coordinator must independently review and publish each applicable approval and release.
The manuscript fields for locked policies, effect, interval, eligibility and measured cost
remain **unmeasured**.
