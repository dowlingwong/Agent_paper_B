# Paper C Q1 v1.2 · Does looking one edit ahead beat tuning a keep threshold?

14 December 2026 · `writer/20261214-02` · **Design only. Do not collect.** Revision of
[v1.1](https://github.com/dowlingwong/Agent_paper_B/commit/a3c3dde448c433782e63677f735d78f4917c49e3)
after [Tier E re-review](https://github.com/dowlingwong/Agent_paper_B/blob/938e7eab3ea43accba0940c6707b835131a11794/reports/20261214-paperc-q1-design-review.md).
The [ICML plan](../../../canon/PAPER_C_PLAN.md) at `d24a0159` and [published decisions](../PLAN.md#10-open-decisions)
remain in force. No seed allocation, launch, protected access, retry, release or change to a frozen analysis.

A candidate ties the incumbent. Keeping it might make the next edit more valuable. Or the
search might simply discard too many ties. Give a fixed threshold every chance to fix that
second problem, including the option to keep every eligible edit. Then restart each policy
from the same point and compare their final validation gains on fresh splits.

**Recommendation · defer Q1, including its first live screen (G1).** On 24 development
forks, always keeping won every leave-one-out refit. Choosing the better observed action
in hindsight gained only 0.000279 in accuracy over always keeping under the same subsequent
policy (§2). This suggests the proposed screen would stop at the most permissive rule.
We still lack evidence about how often a different incumbent leads to a better next edit.
If the author wants whole-campaign measurements now, consider only the standalone descriptive
study below. It ends after at most 32 paired starts, whatever the result.

**Proposed primary contrast L minus S\*, pending author amendment of canon §2.** L anticipates the
next opportunity. S\* uses one cutoff tuned on development campaigns. Select and test L
against the same S\*. The budget-aware one-step rule B is secondary. After paying to run
the candidate, keeping and discarding leave identical budgets. Under B's exogenous model
both choices have the same future value `V(w,c)`. Comparing `m + V` with `V` is exactly
`m > 0`, already on the static grid. No fitted dynamic program can improve that E2 decision
under this model. The execute decision (E1) stays fixed throughout.

**Two scope decisions remain open for the author.** The current alternative is L versus B,
with a tuned static secondary. If retained, select against B too and return for redesign
and review. A win could just reflect a better cutoff. Do not switch analyses after seeing
results. Independently, `R1-PAPERC-LOOKAHEAD-SCOPE` orders Q2 before Q1. The digits Q2
rule kept all 15 late candidates, exactly like always-keep. `R1-PAPERC-Q2-FREEZE-STOP`
closed that line. Neither that STOP nor the [computed oracle examples](paperc_icml_outline_20261213/README.md)
satisfy the prospective real-fork prerequisite. Keep the late-fork line closed and retain
the Q2-before-Q1 order. Drop any title promising predictable beneficial switches.
The Q3 training gate under `R1-PAPERC-GONOGO` stays in force.

## 1. What is measured and held fixed?

One root combines the handwritten digit task (`digits_mlp`), a fresh instance seed and the fixed start. Use the [a03 specification](PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json)
for start `213559b9…`, Gemma 4 31B-it Q4_K_M `2959c1b0…`, thinking off, temperature 0.2,
single edits, append-only summary and worker recipe. Reset each arm, including memory and
cursors. Share immutable inputs, paired random streams and device class. Let later histories diverge.

* Measure the start once, separately. Allow **20 charged candidate runs and 80 manager
  calls** per campaign. Count revisions and invalid calls. Execute every admissible edit
  once. Charge failed runs. Never keep them. Compare the first success with the measured
  start. At E2, after both debits, choose only for a finite, valid, effectively changed
  candidate with both actions legal. Forced discards, repeats and no-ops are not choices.
  Resolve the last paid edit even at a cap. No verification, re-audit for control, policy
  calls or retrospective selection. Audit the last incumbent. No eligible decision means
  the start remains, zero gain, an empty-decision receipt and no replacement.
* **Audit split check.** [Search](../../../paperC/src/paperc/e2_pilot_run.py#L487-L490)
  fixes training and split seeds to the instance. [Audit](../../../paperC/src/paperc/e2_pilot_run.py#L427-L438)
  calls [run_config](../../../r1/c3/audit.py#L363-L370) with each fresh seed for **both**.
  The [pinned benchmark](https://github.com/dowlingwong/autoresearch_harness/blob/a3fedbbd44309b3fdf99d853ad841b9ec2c299e2/nodes/digits_mlp/benchmark.py#L41-L56)
  stratifies 1,797 images into 1,078 training, **359 validation** and 360 internal test
  images. The benchmark also computes an internal test metric. Require a reviewed
  validation-only output path before any run and keep that metric out of logs, policy
  inputs and analysis. Require different split seeds and validation-index sets from search, verified by
  hashes. Because both draws use the **same pool**, images may overlap.
  Claim only fresh-split validation performance. A truly untouched
  image cohort would require another design and approval.
* After the search ends, refit start and endpoints on **ten** common fresh joint seeds per root,
  invisible to search. `Y_ij` is mean validation accuracy for arm j's final configuration
  minus the start mean. Share start audits only with identical bindings. Estimate the
  expectation of `D_i = Y_iL − Y_iS*` over fresh roots conditional on frozen policies.
  Each root contributes one difference regardless of the ten audit seeds. Report
  template overlap, audit variability, pairing and actual costs.

**Immediate forecast.** At a03 commit `b4f14a2b0b2c6ab23d5545302c7355848d5ceb3f`, use the
[prior and posterior](../../../paperC/src/paperc/e2_pilot.py#L139-L151),
[Forecast.moments](../../../r1/c3/prior_model.py) and [G2 constants](../reports/d3_g2_20261127/d3_constants.json)
(SHA-256 `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93`).
Use `nodes.digits_mlp.A1`, zero inert mass, `tau_floor_z=.15`, `σ = σ_cmp = σ_node =
0.006613322803772441`. For candidate minus recorded incumbent validation accuracy `d`,
use `m = μ + τ²/(τ²+σ²) × (d−μ)` in raw units, binary64 in source order. Keep full precision.
A measured tie (`d=0`) can have a nonzero forecast. A strict cutoff discards equality.
Log inputs, forecast, code hashes and recommendations before acting. Missing or nonfinite
required inputs stop the stage. The a03 extractor checks **B** actions only. A new reviewed
adapter must replay each specified rule.

## 2. How much can the keep decision change?

G0 uses existing development evidence. The descriptive study is the only new option
proposed for consideration now. G1 as a Q1 gate and all later stages are deferred.
Each stage would require separate review and approval. No automatic transition.

**G0 · desk evidence, no new runs.** [Local's reviewed check](https://github.com/dowlingwong/Agent_paper_B/blob/7be0d5cbd25801066674a7d38d3583c0c1455d8d/docs/r1/reports/paperc_q1_desk_20261214/README.md)
finds no binding call cap in 60 a03 roots, 24 fork references or 96 branches. At the
24 sampled decisions, the best five-point cutoff kept 18 versus B's one. Adding always-keep
made it the winner in all 24 leave-one-out refits. Even choosing the better observed action
in hindsight added just **0.000279** over always-keep on these pairs under fixed N0
continuation. This is not a bound on a new campaign. The [889/1,200 near-threshold decisions](../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md)
show how often edits were close to the cutoff. The a03 summary lacks root-level paired
start and endpoint audits, so `SD(Y_B)` remains **unmeasured**. Do not infer it from quantiles or forced forks.
With equal arm SD `s`, paired SD would be `s√(2−2ρ)`, e.g. `0.71s–1.41s` for correlation
0.75 to 0. Measuring that spread requires complete paired campaigns.

### Optional descriptive keep-threshold study

Does keeping more edits, including measured ties, change the final gain on digits?
Compare the same six fixed rules on each of 32 fresh development starts. Keep iff
`m > h`, with `h/σ = 0, −0.25, +0.25, −0.5, +0.5, −∞` in tie priority.
The first rule is B and the last always keeps. Use §1, the §3 G1 assignment and checks
and the G1 cost row in §6. Use a distinct stage ID for the descriptive study.
Eight batches of four paired roots give 192 campaigns, up to 15,360 local calls and
6,112 CPU executions before recovery. Typical held time is 9.2 GPU-hours.

Report all six mean gains and their root-level SDs, all 15 paired mean differences with SDs,
correlations where defined, zero differences, failures and actual costs. For each pair,
count roots with no divergence and record the first differing decision on the common
history, its direction, whether the measurement tied and the remaining budgets.
Show how often each rule keeps measured ties on its own paths. Later proposals may
differ, so a gain cannot be attributed to keeping ties alone. Require 32 complete roots
for the comparison. Apply the loss rule in §§3–4. Report missingness even if stopped.

Close after this block. No lookahead arm, Q1 verdict, tuning for later use, support
collection or test follows. Do not count these roots toward any future gate or test.
Author agreement on scope, independent review and a signed stage are still required.

### Deferred Q1 path

**G1 · screen before support.** Only if Q1 is reopened under the published order or
an explicit amendment, use 32 fresh paired starts and the six rules above. If the
descriptive study ran, require a new disjoint manifest and seed namespace first.
Verify all 32 paired roots and their audits. Any incomplete root blocks the screen.
Rank by mean audited development gain. Report every paired SD, `SD(Y_B)`, correlation,
zero mass, first divergence, both switch directions, remaining budgets and failures.
Evaluate both stop rules on the completed block before deciding whether to proceed.

1. Compute the best grid mean minus the always-keep mean. If the gap is **at most
   δ/2 = 0.001**, including ties and an outright always-keep win, **stop before G2**.
   A fixed preference for keeping could explain the apparent opportunity. Close this
   digits E2 design. The proposed redesign moves the choice to **E1**, before training,
   where skipping saves a worker credit. Hold E2 fixed at B. First screen how often
   the predicted value of execution falls within 0.5σ of the declared price
   `g = 0.1σ` under `R1-PAPERC-RELEVANCE` and
   [§A.2](../../../paperC/docs/PLAN_ADDENDUM_20261119.md). Require a share ≥10% and
   a 95% root-cluster lower limit ≥5%. Report the 0.25σ and 1σ bands too.
   Require a new scope decision and reviewed design first. Do not repurpose
   G1 roots or relax the E2 cutoff.
2. Let `R` be the largest minus smallest arm mean. For each non-B rule j,
   form the 32 paired differences from B with mean `d_j` and sample SD `s_j`.
   Use `U_j = d_j + t(.99,31) × s_j/√32` (one-sided Bonferroni across five).
   If the paired SD is zero, `U_j` is that rule's observed constant difference.
   Set `U = max(0, U_1, …, U_5)`. If `R < 0.001` **and** `U < 0.002`, stop for
   limited headroom on this grid. This heuristic can miss a useful dynamic rule.

Rule 2 always implies rule 1 because the gap to always-keep cannot exceed `R`.
Report both reasons when they apply. Rule 2 distinguishes a narrow spread across
the entire grid from a competitive always-keep rule on a grid with large differences.

Report costs in every case. Only if neither rule fires, rerun the §5 scenarios with
each observed paired SD and tie fraction before a separate support decision. Replace .6 with the non-tie
fraction in both denominators and report a degenerate pair as unsized. No favorable
subset, extension or smaller margin. The static pairs cannot supply the future L variance.
Freeze the G1 winner `S0` for logging only. An inconclusive screen is not evidence for L.

**G2 · train and check support.** Follow the [15-component design](../../../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md)
and `R1-PAPERC-OPE-SUPPORT`. On 600 new roots use 40 per component (32 fit, eight held
out), balanced random assignment before search. Freeze these E2-only logger versions
`q1-log/1.1` now. E1 is always execute-if-valid. Use post-debit balances `(w,c)`.

| Base | Keep on an eligible row iff |
|---|---|
| N0 | `d > 0` (raw default, logging only) |
| N1 | `m > h_S0` |
| N3 | `m > −0.5σ × (w/20 − (c+1)/80)`, a fixed [Track S dynamic member](../../../paperC/src/paperc/policies.py#L171-L201), zero intercept and centering, current call counted |
| N4 | `m > 0` by the exogenous budget cancellation above |
| N2 | `m > 0` by the immediate rule |

Cross each with `ε=0,0.10,0.25`. With probability ε choose uniformly between legal actions,
otherwise use the base. Keep N2/N4 and any coincident N1 as separate randomized assignments,
not evidence of policy diversity. Start marginal weights at 1/15, average component action
probabilities and update weights by the likelihood of the realized action after each choice,
renormalizing within the root. Use actual legal masks. Log assignment, draws, stage, mixture
propensity, counts and distinct roots by natural versus randomized action. No forced restore
contributes a row.

Fit two L candidates on the **480 fit roots only**. For every eligible decision record
calls and runs to the next eligible decision and its `max(m_next,0)`. Use zero if the campaign
ends first. Group by `m>0`, `w>10` and current action. For a query use zero payoff when
the intervening debits exceed either balance. Within each action cell take the weighted
mean with weights reciprocal to the logged marginal action probabilities. Let `C` be
keep minus discard, zero at a terminal balance. L keeps iff `m > h_L = −λC`, for
`λ=1/2` or `1`. This approximates one more opportunity, not the causal value of the
entire continuation. Coarse histories and budget censoring can distort it.

Require ≥30 fit decisions per legal action in every visited sign × budget cell, positive
required propensities, stage/action coverage for recursive backups and held-out fitted-Q
screen ESS ≥200 decisions per policy on the **120 separate roots**. Report trajectory ESS
separately. Empty means visited by neither behavior nor any candidate on development.
Recheck after each later development block. Candidate-only visits fail. Never pool cells or use
forced labels. Off-policy scores cannot establish a deployment effect. Unsupported required
controls block advancement. Exclude unsupported L before ranking. Defer if neither qualifies.

**G3 · same contrast for selection and test.** On 48 disjoint development roots run all
six static rules and each surviving L. The cost table assumes both survive.
Do not replace a disqualified candidate. Freeze S\* by the
largest mean gain across **all 80** grid roots (G1 + G3, same tie order). This gives the static rule 480 campaigns. L has 480 training histories
plus its development comparison. Disclose the different training objectives and all costs.
Record each surviving L recommendation on every eligible G3 static path before seeing
audits. Apply all three checks on the resulting 48-root S\* panel.

* L must use both actions and disagree with S\* on ≥8 distinct roots.
* L must disagree on ≥8 distinct roots even with its best single cutoff. Minimize the number of
  roots with **any** mismatch over `−∞` and each distinct observed `m` (the maximum gives
  all-discard). This includes thresholds outside the tuning grid.
* Require an absolute early/late mean cutoff difference ≥`0.10σ` in at least one common sign
  cell with ≥8 roots in each half. Use nonterminal rows, averaging within root then across
  roots in each half. This minimum is two fifths of a grid step, not floating-point noise.

Rank survivors by paired mean `L−S*` on the 48 G3 roots, ties to half weight. **Stop if
the best difference is ≤0.** Report all scores and exclusions. The same 48 roots contribute
to the 80 used to tune S\*. Selecting the highest static mean favors rules that did
unusually well on these roots. This biases each fixed L's development difference
downward and can trigger an early stop. Choosing the better L can bias its score
upward. Neither effect licenses a correction after selection. Reserve claims for a
fresh test. Freeze the [matched-level guard](../../../paperC/docs/proposals/PAPER_C_SEQUENTIAL_POLICY_PLAN_20261104.md#L70-L71)
M at one static cutoff equal to the arithmetic mean of all `h_L` actually used on the chosen
L's eligible G3 visits, including terminal choices. Never estimate it on test. An empty
panel fails. Record per-root counts and compare the test-time cutoff distribution to this
frozen level. This adapts rev 2's guard to Q1. The two-candidate E2 set is narrower than
rev 2's round-B ladder. No claim about the strongest possible planner.

**G4 · precision after selection.** Hash and independently replay the lock, including
training inputs, features, rules, seeds, code and ties. On 48 more development roots run
L, S\*, B and M, even if controls coincide. Check support drift, variance, pairing, ties,
failures and costs. No reranking. A failed support check blocks the test.
Document the signed relevance, stakes and restore checks before advancing. Require calibrated whole-pipeline sizing, affordable
fixed `n`, reviewed manifest, launch and separate approval before a fresh four-arm test.

## 3. Seed and execution contract

Illustrative capacity only, no roster. Retain the v1.1 random keys and logger
versions unchanged in this text revision. Index G1, G2, G3, G4 and test by `j=0…4`. Use
half-open windows of width 500,000 from 50,000,000. Root `i=0…599` has base
`s=50000000+500000j+512i`. Slot 0 identifies the instance. Use `s` as **both** train and split
seed for start and every search run, not a new draw per trial. Slots 1–10 are `s+k` for
joint training and split audit k shared across configurations and arms. All are unsigned
32-bit without wraparound. Slots 11–31 and 384–511 unused.

* The logical random key is `(pc-q1-v11, digits_mlp, j, i, slot)`. For proposal trial
  `t=1…80`, revision `r=0…2`, slot `32+3(t−1)+r`, take the [D26](../../../paperC/src/paperc/e2_pilot.py#L102-L104)
  first four SHA-256 bytes big-endian, unsigned, of UTF-8
  `pc-q1-v11-j{j}-digits_mlp__s{s}|{t}|0|{r}` with unpadded decimal substitutions.
  Same string across arms, separate execution IDs. Stop at 80 calls including revisions.
  Record request and effective seed. Refuse unverified coercion or randomized sentinel.
* For slots 272–351 (exploration by trial), 352 (arm order) and 353 (G2 assignment), hash
  `pc-q1-v11|digits_mlp|{j}|{i}|{slot}` identically but use the full digest. First and
  second unsigned big-endian 64-bit words divided by `2^64` give activation and uniform binary choice
  (keep below half). Interpret slot 352’s full digest as an unsigned big-endian
  integer seed for NumPy 2.4.6 `Generator(PCG64(seed)).permutation`. G1 uses grid priority, G3 uses that grid followed by
  eligible Ls in increasing λ, and G4 and test use L, S\*, B, M. Append any placebo last.
  Sort G2 roots by slot 353 digest then index, allocating consecutive
  groups of 40 in table then ε order, first 32 fit. Other slots unused.
* Reject duplicate logical keys except declared paired reuse, **any** cross-root or
  cross-study instance/audit overlap, conflicting reservations, missing coverage or map
  drift. Distinct D26 keys can truncate to the same 32-bit number. Log counts, shared
  streams and dependence sensitivity. That equality alone requires no redraw or rejection.
  This is a proposed Q1 rule only. It does not relax the pilot's or any signed registry's
  checks. An incompatible validator blocks launch pending reviewed resolution.

[Registry snapshot](https://github.com/dowlingwong/Agent_paper_B/blob/10cd31084d729f8340d0a4b8cab2970a2d72a94f/docs/r1/reports/budget_pilot_registry_20261214/registry_metadata.json)
`b850cb40…` contains 88 descriptors covering 83 distinct intervals after inclusive-end
conversion. None intersects `[50000000,52500000)`. Also disjoint from the [pilot](https://github.com/dowlingwong/Agent_paper_B/blob/f5879ec91d4e25b85e2dfb610a8db82758911196/tasks/local/20261214-01-pilot-seed-block.md)
`[6901,6957)`, `[100000000,200000000)` and `[300000010,400000801)`. This is **not**
clearance. Local and Compute must independently reconcile expanded keys and effective
streams against live B/C registries, D.3, B test, Track S, C(a)/(b), Q2, pilot private
map, actual D26, smoke and pending blocks. Keep private material private and register C
separately. Intentional placebo and authorized recovery reuse the same inputs.

Under [BATCH_EXECUTION](../runbooks/BATCH_EXECUTION.md) use four complete roots per batch,
one serial lane and at most two after isolation clearance. Include all arms and audits. Add
one exact B replay on each of the first four test roots. Require 4/4 identical histories,
stream positions, scores and hashes, plus independent A/A isolation before deployment.
Durable fenced intents, ownership, leases, charges, worst-case reserves and verified
receipts precede refill. No automatic freeze, scoring, analysis or cross-stage handoff.
Stop on refusal, ambiguous job, scope or pin mismatch, leak, spill, cap threat, invalid
audit, missing receipt or placebo mismatch. Preserve attempts. Validity goes to the author.

**Proposed loss rule for review.** Only under an explicit stage allowance, a blinded
operator may re-execute a whole paired unit once after independently verified host eviction
or device loss. Require confirmed termination, reconciled jobs and charges, no outcome
access or selective salvage, identical command, keys, order and pins, new attempt directory
and sufficient reserves. The lost attempt buys no extra scientific observations or policy
credits. Charge **all** physical costs including failed work. Stop on second failure of a
unit or before retrying a second consecutive distinct failed root in manifest order, even
across batches. Never retry refusals, operator errors, unknown submissions, scientific
failures or unfavorable outcomes. No recovery of a closed stage.

## 4. Inference and what could refute the claim

Use the [19 November addendum](../../../paperC/docs/PLAN_ADDENDUM_20261119.md) §§A.3–D.
Budget exhaustion and charged invalid parses are outcomes. Require complete development
blocks. A verified recovery under §3 leaves one complete root. **One unrecovered
campaign or required audit makes the assigned root incomplete. Stop the stage.**
For a test loss, declare all Q1 claims inconclusive, including superiority and
equivalence. Require zero incomplete roots and zero between-arm imbalance in
unrecovered losses. Report all attempts, assigned and complete counts,
truncations by arm, reason and state cluster, and costs. Preserve any stricter protocol
STOP. Never replace a root, impute zero or decide on the remaining pairs.

For example, if L is missing and S\* has final accuracy `a`, the shared start cancels
and `D` lies in `[−a,1−a]`. One such unknown spans `1/n` in the assigned mean.
At 192 roots this is 0.00521, over 2.5 times the 0.002 margin. Even a narrow interval
on the other 191 pairs cannot recover the missing comparison.

**Proposed pre-declaration for complete tests.** Regress D on an intercept and the
ten-seed start accuracy centered at its sample mean. Use the OLS intercept, equal to
the paired mean, with an intercept-only fit for constant starts. Across fresh starts
the center itself varies. For both decisions and all power simulations use the
marginal root standard error `s_D/√n`, where `s_D² = Σ(D_i − mean(D))²/(n−1)`.
Use `[l,u] = mean(D) ± t(.975,n−1) × s_D/√n`. Show the residual OLS standard error
where defined as a diagnostic only. Zero or undefined paired variance yields no verdict.
This convention is fixed in the proposal below. The calibration failure in §5 blocks
its use for a confirmatory test.
Under `R1-PAPERC-DELTA` and `R1-PAPERC-EQUIV-DESIGN`, the [frozen paired noise
scale](../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md) of 0.006613 gives
`δ=max(0.002,0.25×0.006613)=0.002`. The floor preserves the agreed minimum improvement even when
noise is low. It is below one validation example
per fit (`1/359`) but above one count averaged over ten fits (`1/3590`). Show δ/2 as a
stricter sensitivity. Never choose the margin or n after observing test results.

Primary superiority requires `l>0`. Secondary equivalence requires `l>−δ` and `u<δ`
(two one-sided tests, TOST). Use one-sided α=.025 with Holm separately across nodes (one). Equivalence requires prospective full-pipeline
power ≥.80 at zero. Otherwise declare it untestable **before** test. Report both decisions
even if both pass. Show L−B, S\*−B and L−M with unadjusted descriptive paired intervals.

| Observation | Permitted reading |
|---|---|
| Q2 STOP, G1 futility, failed support or no eligible L | Report the particular failure. A development failure leaves the value of planning unresolved. |
| Descriptive study only | Report how the six static policies performed. No evidence comparing L with any rule. |
| Any incomplete test root after permitted recovery | Stop. All Q1 claims are inconclusive. |
| Development S\* ≥ L | Stop before test. Report the failed development comparison. |
| Test `u<0` | L did worse than the tuned threshold. This contradicts the predicted direction even if the difference is practically small. |
| Powered `l>−δ` and `u<δ` | No material advantage either way for this locked pair, start law and caps. Other planners remain untested. |
| `0<l≤δ` | Positive validation gain. The lower limit does not clear the floor. May also be equivalent. |
| `l>δ` | Material gain for this policy. If M matches or beats L, a level change remains an explanation. Even a favorable descriptive L−M is not a causal channel test. |
| Interval includes zero without powered equivalence, or inference is uncalibrated | Inconclusive or untestable as applicable. A win over B alone does not answer the proposed primary question. |

Report first divergence, occupancy, switches in both directions, ties, binding cap, unused
credits and repeated bad proposals, invalid trials by cause and scope refusals per call with
root intervals (flag between-arm differences >5 percentage points). Never pool Q2 forks
with Q1. Retain root × arm IDs, start and endpoint hashes, status, stratum counts, audit
keys, calls, debits, tokens and costs. Keep outcomes separate from scheduler receipts.

## 5. Power conditional on reaching the test

**Planning simulation only. Calibration failed.** The [forced-pair proxy](../../../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md)
near .0032 does not measure whole-policy SD. Use **.008 central**, .012 stress at zero
mean and 40% ties. Equivalence for one locked pair is a realistic target. At 192 roots the central complete-test probability of detecting
+.001 is only .407. Even at +.003 the chance of clearing the .002 floor is .374.

| Paired SD | n | Superiority at +.001 / +.002 | Practical at +.003 | TOST at 0 | With test loss, superiority +.002 / TOST 0 |
|---|---:|---:|---:|---:|---:|
| .008 | 96 | .221 / .666 | .194 | .360 | .651 / .352 |
| .008 | 192 | .407 / .930 | .374 | .861 | .889 / .823 |
| .008 | 384 | .685 / .998 | .651 | .996 | .913 / .911 |
| .012 | 96 | .121 / .357 | .109 | .003 | .349 / .003 |
| .012 | 192 | .207 / .627 | .194 | .266 | .599 / .255 |
| .012 | 384 | .368 / .898 | .353 | .805 | .822 / .736 |

Reproduce with NumPy 2.4.6. Reset `default_rng(61400+n)` per row. In each of 40 chunks
of 500 studies draw a `(500,n)` uniform array U then an independent standard normal array X.
Use `D = 1[U≥p] × (b/.6 + X × SD/√.6)` for `p=.4` and `b=0,.001,.002,.003`. Apply §4
with sample SD (`ddof=1`), t multipliers rounded up to 1.986, 1.973, 1.967 respectively.
Reuse draws across effects. Monte Carlo SE ≤.00354 (about .0011 at .025).

* **Ties and calibration.** Hold nonzero draws fixed as p rises. For `n=192`, SD input
  .008 and `b=.002`, at p=.4/.7/.9 true gains become .002/.001/.00033 and superiority
  probabilities .930/.666/.255. Separately probe each **true boundary** by replacing
  `b/.6` with `±.002/(1−p)`. False equivalence at the positive/negative boundaries is
  .0295/.0292, .0367/.0390 and .0548/.0559. At 90% ties positive-boundary coverage falls
  to .935. At central p=.4 false superiority at zero is .0253 and half-margin TOST power
  .0024. **Do not certify nominal size or equivalence.** Sparse large switches can make
  a t interval misleading even when apparent zero-effect power is high.
* **In-test loss only.** Illustrate independent infrastructure risk `q=.001` per campaign
  and other truncation `e=.00005` per eventual campaign. A root has `k=5` campaigns on
  the first four roots, else four. With `h=1−(1−q)^k`, start at `(A,B)=(1,0)` and update
  simultaneously to `((A+B)(1−h), A h(1−h))`, tracking clean versus recovered last root.
  This excludes consecutive losses and failed replays. Multiply terminal `A+B` by
  `(1−e)^(4n+4)`. Any unrecovered loss counts as a non-decision, as in §4.
  The projection assumes reserves cover allowed retries. At 192 this factor
  is .956. At `q=.005,e=.00025` it is .711 and central projected TOST falls to .612.
  No assumed probability of clearing G0–G4 enters power.
* **Sensitivity to development selection.** Hold S\* fixed and both Ls eligible. Reset
  `default_rng(96140+n)` with the same chunking. Draw true paired effects around
  `[.001,.0005]` with `.00035` times a `(500,2)` standard normal. Add `.008/√96` times
  a common `(500,1)` plus independent `(500,2)` standard normal for G3 error. Choose the
  higher estimate only if positive. Draw U then X as above for every study using that
  winner's true effect as b. At n=192, .879 clear **this screen alone**. Among those,
  mean selection optimism is .000624 and complete-test superiority power .380 (.363
  including the test-loss factor). Holding S\* fixed omits the downward bias from
  grid selection on shared roots. This scenario isolates L selection only.

Before any n is fixed, require independent calibration with actual development-root
resampling, grid tuning, transition fits, eligibility, selection, pairing, ten-seed audits,
correlated failures, recovery and the one-loss stop. Report pretest attrition separately,
then size, coverage and power among studies reaching test including test losses. Resolve
boundary inflation by a reviewed calibrated procedure and repeat simulations **before**
test or defer. We propose ≥.80 power at +δ for confirmatory superiority and apply the separate
equivalence rule above. No size in this sheet is approved.

## 6. Cost and decision

Apply [feasibility pricing](../../../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md)
to one L40S held serially at 7 s per local proposer call. Typical and stress scenarios
use 20 and 80 calls per campaign and 1 and 30 s per CPU execution, respectively.
Both use maximum CPU counts. No external paid API, policy GPU or
extra training calls. For k policies allow `11+30k` executions per root, including the measured start,
ten start audits, twenty candidates and ten endpoint audits per arm. Add 41 per placebo.
The [fork study](../reports/paperc_digits_e2_fork_20261206/RESULT.md) held 3.19 hours for
1,388 calls and 2,822 executions. The projections below are not observed costs or caps.

| Stage | Roots | Campaigns incl. placebo | Local calls typical / cap | CPU cap | Held GPU-h typical / stress |
|---|---:|---:|---:|---:|---:|
| G1 six static | 32 | 192 | 3,840 / 15,360 | 6,112 | 9.2 / 80.8 |
| G2 support | 600 | 600 | 12,000 / 48,000 | 24,600 | 30.2 / 298.3 |
| G3 six static + two L | 48 | 384 | 7,680 / 30,720 | 12,048 | 18.3 / 160.1 |
| G4 locked precision | 48 | 192 | 3,840 / 15,360 | 6,288 | 9.2 / 82.3 |
| Test option | 96 | 388 | 7,760 / 31,040 | 12,740 | 18.6 / 166.5 |
| Test option | 192 | 772 | 15,440 / 61,760 | 25,316 | 37.1 / 331.1 |
| Test option | 384 | 1,540 | 30,800 / 123,200 | 50,468 | 73.9 / 660.1 |

Including development, the 192-root test scenario requires 920 distinct roots, 2,140 campaigns including four replays, 42,800
or at most 171,200 calls, ≤74,364 CPU executions, 103.9/952.6 GPU-hours **before**
recovery and overhead. Reserve up to another full unit per eligible retry (conservative
upper envelope of twice the counts), plus startup, fitting, isolation, tokens, storage and
transfer, in the signed limits. No available slot or spending authority assumed. Paper B first.

**Proposed scope rows for author review**

* `R1-PAPERC-Q1-REFERENCE — For digits E2 with E1 fixed, amend canon §2 to select and test
  L against the development-tuned static S* including always-keep. Retain the exogenous
  budget-aware B (h=0) and the matched-level cutoff as secondary controls.`
* `R1-PAPERC-Q1-ORDER — Keep Q2 closed on late digits forks and retain the existing
  sequence. Defer Q1 including G1 as a gate. If requested, consider only the separate
  descriptive six-rule study on 32 fresh development roots. It cannot satisfy a Q1
  prerequisite or advance to another stage. No collection, reservation, release or
  Q3 change by this row.`

**Proposed inference clause for the pre-declaration**

* `R1-PAPERC-Q1-INFERENCE — For any future digits Q1 design, keep the centered-start
  OLS intercept and use the marginal paired sample SD divided by √n for both tests
  and their power simulations. Report the residual SE only as a diagnostic. One
  incomplete test root after authorized recovery precludes all Q1 claims. Require
  independent calibration before sizing. This proposal grants no test authority.`

Deferring the real comparison entirely costs no new campaign time. The coordinator
routes independent review and scope decisions. Local supplies validated policy, seed,
recovery and statistical checks. Compute verifies capacity, isolation and costs. Each
stage still needs reviewed pins and coordinator approval under the published rows. Only
released aggregates go to Writer. Locked policies, measured effect, interval and actual
cost stay **unmeasured**.
