# When does the controller need the offer, and when does it need the future?

Design v1 · 15 December 2026 · writer/20261215-02 · **For independent review only**

[PLAN §10](../PLAN.md#10-open-decisions) R1-BC-DACBENCH and [runbook §4E](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#e-dacbench-controls-and-transfer)
at `2184bb167c768a9cc9df2f49f9a688c1a9b8c6c5` define the scope. This note fixes a candidate
protocol for review. The examples below are known development checks from the [study](../references/DACBench_study.md)
and [reference script](../references/dacbench_oracles.py). New grids, predictors, sample allocations
and the transfer configuration are recommendations. No new outcomes have been collected. No stage,
protected access, signature, retry, resource change or publication follows from this draft.

| Question | What changes at the decision | Quantity that answers it | Development check |
|---|---|---|---|
| B · Is this offer worth reading? | Reveal an offered radius at each common price | Extra net fitness per offer | At score 4 of 50 the same forecasts buy about 0.030 at price 0.10 and zero at 0.02 and 0.20. |
| C · Does a longer horizon change which move to make? | Choose the radius for one step or for the remaining mutations | Optimal action sets, regret and deployed terminal score | With two steps at score 4 of 10, OneMax loses 8/75 by taking the greedy first move. LeadingOnes has no such conflict. |
| C · Can momentum reverse the first choice? | Optimize next loss or terminal loss | Difference in best attainable loss by first rate | The two-step scalar example ties at momentum 3/8. |
| C · Can we predict a useful switch in network training? | Predict next-epoch or final validation loss before branching | Mean paired terminal loss saved under one continuation | **Pending** restore, cost, support, review and a separate stage decision. |

## One bit-string implementation

Local supplies one versioned kernel for both papers. Record the same source digest in both manifests.
The environment holds a string of length $n$. LeadingOnes (LO) counts the consecutive ones from the
left. OneMax (OM), our extension, counts every one. A mutation flips a uniform subset of exactly $r$
distinct indices. Accept scores at least as high as the incumbent. Equality can replace the hidden string
but gives zero gain. Log initialization as one evaluation outside the mutation budget. At score $n$
freeze the score, with no further calls. At zero remaining steps return the current score.

The observation is the objective name, $n$, score $i$, ordered distinct legal radii $A$ and remaining
steps $h$, plus B's public offer law and price where applicable. A zero-based index $a$ means $A[a]$.
Reject invalid inputs before stepping. Hide bits, masks, rejected candidates, seeds, future draws,
reference tables and optimal labels. C sees only the next incumbent score after a mutation.
Start C from independent fair bits. Thus LO has mass $2^{-(i+1)}$ for $i<n$ and $2^{-n}$ at $n$.
OM has mass $\binom ni/2^n$. Conditioning on a score for a forced check means uniform strings at that
score. Giving the controller a suffix or initializing every suffix to zero changes the problem.

* **LO.** Preserve the prefix and flip the first zero. The success probability is
  $p_i(r)=\binom{n-i-1}{r-1}/\binom nr$. With $d=n-i$, conditional jump $k$ has mass
  $2^{-k}$ for $1\le k<d$ and $2^{1-d}$ at $d$. Failure stays at $i$. Flipping a fixed subset
  of independent fair suffix bits preserves their joint law. A successful jump exposes only the new
  prefix and its stopping zero. This is why the hidden tail can be averaged out under this observation rule.
* **OM.** For $m$ zeros flipped, add $\binom{n-i}{m}\binom{i}{r-m}/\binom nr$ to the mass at
  $i+\max(0,2m-r)$. Sum collisions. Impossible binomial terms vanish. Both kernels use a point mass at $n$ there.

**Acceptance before use.** Independently count all 64 length-six strings and every subset for
$r=1,\ldots,6$, grouping by incoming score and retained score. Match each row and both initial
laws exactly, including zero support, normalization, nonnegativity and absorption. Check a permuted
radius list, invalid indices, no replacement, equality, last-bit jumps, initialization, one mutation
and budget exhaustion. Replay identical seeds. Verify both interfaces use the same row for the same
state and radius. Compare rational numbers exactly throughout the CPU references. Keep native reward,
uncapped mutation count and capped terminal score in separate fields.

## B · LeadingOnes with an offered move

One independent trial ($h=1$) starts at $1^i0$ followed by fresh fair bits. Draw a radius uniformly from the
two listed radii, independently of the suffix. The informed controller sees it. The context controller
knows only its distribution. Neither chooses a radius. Execute once for price $g$ in raw fitness units
or skip for zero. Reveal the exact candidate score after execution. Keep the improvement
$\Delta=\max(0,\mathrm{score}_{candidate}-i)$. A saved run expires. For scoring generate the same
potential gain even on a double skip, and keep it outside the decision interface. Charge the simulation
separately from the controller's spending.

The exact forecasts are $u_r=2(1-2^{-(n-i)})p_i(r)$ and $\bar u=E_r u_r$. Freeze each before varying
price. Execute iff the forecast exceeds $g$. Skip ties. The predicted extra value per offer is
$D(g)=E_r[(u_r-g)_+]-(\bar u-g)_+$. Below both forecasts everyone executes. Above both everyone
skips. Only strict straddling gives positive value. A switch on a boundary can have zero expected value.

* **Development.** At $(n,i,A)=(50,4,(1,8))$ require gross gains about 0.04000 and 0.16905.
  At prices (0.02, 0.10, 0.20) require (both execute, informed executes only 8 while context executes
  both, both skip) and $D$ within $10^{-5}$ of (0, 0.030, 0). Check each exact $u_r$ and $\bar u$
  as prices too. Never round a decision input. Recompute $D$ independently by summing the two
  policies' net rewards over the shared row. A disagreement blocks the screen.
* **Proposed split.** Fit on $n\in\{10,20,50\}$ with $(1,4),(1,8)$ and reserve
  $n\in\{16,32\}$ with $(1,3),(2,7)$ for evaluation. Cross each with every $i=0,\ldots,n-1$.
  Use 512 independent offers per cell per split. In each cell apply the same three fixed prices
  plus the low, mean and high exact gross values and the midpoint between low and mean.
  Mark these last four as constructed boundary diagnostics. Keep duplicated tags when values coincide.
  The two forecasts have no price input. Hash them once and verify reuse across all seven tags.
* **Learned comparison.** On the same development offers fit separate ridge regressions of $\Delta$
  with inputs $(1/n,i/n,A[0]/n,A[1]/n,z)$. Set $z=r/n$ or always zero.
  Use all monomials through degree three, intercept unpenalized, mean squared error plus $10^{-6}$
  times squared nonconstant coefficients, no standardization. Clip to $[0,n-i]$. Same training budget
  and rule in both arms. First score the exact forecasts, then these fixed fits. Require masking,
  identical scores after hidden-radius permutations in context, and no leakage from price or outcomes.

For each price and cell report squared prediction error, execute fraction, both switch directions,
mean charge $ga$, and the paired mean of $(a_r-a_c)(\Delta-g)$ including zero for agreements.
Show both policies' gaps to their exact counterparts. Average offers within score, then scores within
$(n,A)$, then configurations equally. Predict lower informed error and positive learned gain at the
constructed interior price in nondegenerate cells. Report all cells including degenerate ones. A lower
error with no useful switches fails the decision prediction. A negative payoff counts against it.
A positive exact result alone establishes the value of screening in this model. No noisy keep decision,
future proposal, reinvestment or audited campaign gain is identified.

## C · Choosing a radius under matched horizons

At each nonterminal step choose one radius. There is no offer, skip, price subtraction or extra
observation. Each action spends one mutation even when rejected. Match $n,A,H$, initial bits and
random streams across LO and OM. The score function changes. Give all policies the same observation
and the analytic transition model, with optimal labels reserved for the scorer. For each nonterminal
score and $h=1,\ldots,H$ compute

$$
V_0(i)=i,\qquad Q_h^*(i,r)=\sum_j P(j\mid i,r)V_{h-1}(j),\qquad
V_h(i)=\max_{r\in A} Q_h^*(i,r),\qquad V_h(n)=n.
$$

Let $G$ and $L_h$ be the complete maximizing sets at one and $h$ steps. A strict reversal means
$G\cap L_h=\varnothing$. Keep partial overlaps and exact ties. Report regret $V_h(i)-Q_h^*(i,r)$
for every first choice, including each tied greedy choice. Break deployment ties by smallest radius.
The map asks what a first move costs with optimal play afterwards. For deployment rerun the chosen
policy at every step and score final fitness and paired gain over the start.

**Acceptance and prediction.** Recompute the one-step expected gains from the rows and check the
Bellman equations including $h=1$ and the optimum. For full radii at $(10,4,2)$ OM must prefer 10
with one step left and 8 with two, with two-step values $32/5$ and $488/75$
respectively. Require gap $8/75$ and no matched LO reversal. For full radii at $n=20,h=10$ require
strict conflicts exactly at 8–11 on OM and none on LO. At $n=50,A=(1,2,4,8,16)$ require none on
either task at $h=2,3,5,10,20,40$. A wrong known answer stops qualification.

For validation cross $n\in\{14,22\}$ with full radii or $(1,2,5,9)$ and $H\in\{4,7,12\}$.
Use all scores and all remaining budgets, storing each complete instance together. Predict that LO's
greedy radii stay optimal because the conditional jump law is common to all radii. Any positive
greedy regret challenges that prediction. Predict at least one strict OM conflict on the full grids
and a smaller fraction of conflicts on the restricted grids. Score both predictions even if neither
task has a conflict. For each grid count each $(i,h)$ once for $i<n$, including ties and zero regret,
and average fractions equally by $(n,A,H)$. Report terminal absorption separately.

**Policy comparison.** Use 512 paired uniform starts per configuration. Fit on the development sizes
10, 20 and 50 at the six development horizons above. Use full radii at 10 and 20 and the five listed
radii at 50. For each objective tune a static radius among 1 and 2 by highest mean raw terminal gain
over equally weighted development configurations from uniform starts (exact propagation). These are the two radii legal on every grid. Also compare
exact greedy, learned greedy, a frozen two-step planner maximizing $Q^*_{\min(2,h)}$ computed from
the model, and full dynamic programming. For learned greedy fit the same ridge recipe as B per
objective to immediate increment on 512 independent development mutations per $(n,i,r)$ with
$i<n$, using $(1/n,i/n,r/n)$, then maximize over legal radii. Give exact greedy and the two-step
planner identical immediate expectations. Attribute their difference to horizon. Report learned
error and training cost separately.

Fix each fitted policy before evaluating any validation start. Use binary64 for learned fits,
round predicted gains and losses to 12 decimal places (nearest, ties to even) before comparing,
and require agreement of the rounded values and actions on replay. Preserve unrounded observations.

Record per-policy visit mass by step including absorption, probability of ever seeing a strict
conflict, mean regret per actual decision and total regret per start. Check by exact propagation that
the expected sum of step regrets equals the optimal expected terminal score minus that policy's
expected terminal score. Keep forced-state maps separate from natural starts. A reversal confined to
rare states can leave negligible deployed gain. Report the paired two-step minus greedy gain even if
zero or negative. No RL comparison follows.

## C · Modified ToySGD

Use the deterministic scalar $f(x)=cx^2/2$, $c>0$, $x_0=1$, $v_0=0$. Both controllers see
$(x,v,c,\beta,A,h)$ and the same dynamics. The gradient starts at $cx_0$. Spend one update per
chosen raw rate $\alpha\in A$, with no other price or skip. Apply
$v'=\beta v+\alpha cx$ and $x'=x-v'$. Keep $\beta$ fixed and minimize raw loss after exactly
$H$ updates. No random seed is needed. Retain all minimizing actions, breaking deployment ties
by smallest rate. Enumerate all $|A|^H$ sequences, group by first action, and also check the
minimum recursively from each reachable prefix. Keep ties and dominated actions in the output.

**Development acceptance.** Set $c=1$, $A=(1/4,3/4)$, $H=2$. The first step gives
$(x_1,v_1)=(1-\alpha_1,\alpha_1)$, so 3/4 minimizes immediate loss for every momentum.
Check all four sequences against
$x_2=(1-\alpha_1)(1-\alpha_2)-\beta\alpha_1$. For each first rate take the smaller of the two
squared residuals before comparing first rates. Verify the lower envelopes at endpoints, each
pairwise intersection and one rational interior point per interval on $[0,1]$. Require 3/4 below
$3/8$, both at equality and 1/4 above. At $3/5$ require best losses 0.034453125 after 3/4 and
0.000703125 after 1/4. Reversing the sign, skipping the initial gradient or using cumulative rewards
invalidates this check.

**Proposed transfer test.** Cross $c\in\{3/4,5/4\}$, $A\in\{(1/5,4/5),(1/6,1/2,5/6)\}$,
$\beta\in\{1/7,2/7,4/7,6/7\}$ and $H\in\{3,5\}$. Hold the initial gradient fixed within each
momentum comparison. Before enumeration save the greedy set and the first-action set minimizing
two-step loss with the specified derivative. Predict a strict terminal reversal when these sets
are disjoint. This short lookahead should make fewer reversal classification errors than predicting
no switch. Equal or higher error fails that prediction. Count misses and false alarms and give
terminal regret of each recommended first rate under optimal continuation. Compare complete greedy
and rolling two-step policies to the exhaustive optimum and a tuned constant-rate schedule.
Tune the latter once per rate grid by lowest average terminal loss at $c=1,H=2$ and
$\beta\in\{1/10,3/8,3/5\}$ on development only. Weight validation cells equally. Report the
full finite grid without sampling intervals. Recompute the boundary for each setting. Scaling
$x_0$ alone supplies no transfer test.

## C · SGD-DL checkpoint forks

**Proposed configuration for Compute to cost.** Use a modified epoch wrapper. Split CIFAR-10's
official training records in canonical file order, first 45,000 for training and last 5,000 for
validation. Reserve the entire official test split for a separately authorized final assessment.
Never load it in this wrapper. Record file, ordering and split digests before admission. Use RGB
values divided by 255, no augmentation, batches of 128 including the last partial batch, and one
shuffle per training epoch. Use two consecutive blocks of 3×3 convolution (stride 1, padding 1,
32 then 64 channels, bias), ReLU and 2×2 max pooling (stride 2), then flatten and a 10-logit
linear head. Use the pinned framework's seeded default layer initialization. Use full-precision
deterministic FP32 training with mean cross entropy, no dropout, mixed precision, TF32 or scheduler.
Validation always averages unrounded per-example cross entropy over all 5,000 in fixed order.

Choose momentum SGD with $b_0=0$, $b'=0.9b+\nabla L_{batch}$ and $w'=w-\eta b'$ per batch.
No dampening, decay or Nesterov step. The buffer stores gradients. ToySGD stores rate-scaled updates.
Do not transfer its threshold. Fix legal epoch rates to (0.001, 0.01, 0.05). Use 0.01 for the first
five epochs of every root. Save one checkpoint after epoch 5 before drawing epoch 6. Fork all three
rates for epoch 6, then use the same fixed continuation $\pi$ at 0.01 through epoch 10. Horizon
five includes the intervention. Each epoch costs one epoch, with no price term in the endpoint.
A complete root costs five shared epochs plus three times five branch epochs, 20 in total for one
paired repetition. Charge validation, checkpoint I/O, pilot, tuning, A/A replay, failures and any
authorized retries separately. Each branch has the same five-epoch cap.

**Before branching.** Both predictors see only the candidate rate, remaining epochs, last two training
and validation losses, current parameter and momentum-buffer Euclidean norms and previous rate.
No ID, future order, other branch, post-choice loss or test information enters. Fit two ridge predictors
on development roots only, using the same inputs, degree, penalty and intercept as B, standardizing
continuous inputs by training means and population SDs (constant columns to zero). Use raw loss
targets without clipping, one row per rate with equal root weight. Change only the target, epoch 6
versus epoch 10 validation loss. Each chooses its smallest predicted loss, ties to lower rate.
Include the single constant first rate minimizing mean epoch 10 validation loss on development
roots under $\pi$, ties to lower rate. Freeze models, input transforms, this rate and the prediction
file schema before evaluation. Commit per-root features, forecasts and recommendations by digest
before any fork outcomes. A best observed branch chosen afterwards is optimistic.

**Restoration gate.** Save weights and buffers, train/eval modes, optimizer groups and counters,
epoch, sampler position, ordered batches, augmentation and scheduler state (explicitly disabled),
all Python, NumPy, loader and device RNG states, precision flags, code, package and device pins.
Use a single-process loader. On two distinct engineering roots replay each of the three actions
twice from fresh restores against an uninterrupted trace for that action. Require identical pre-action
state, per-batch indices, counters, tensor bytes and loss traces through epoch 10 on the pinned stack
(zero tolerance, all cases). Verify unchanged sibling state and test-loader denial. Divergence stops
qualification. Record the first mismatch. Reconcile this configuration with compute/20261215-11
before signing. A different task or cost basis needs a reviewed revision before use.

**Prediction and possible failure.** On new training starts estimate candidate values under $\pi$
by paired forks. Score $Z=L_{10}(a_{immediate},\pi)-L_{10}(a_{lookahead},\pi)$ on validation,
positive for loss saved. Include zero for agreements, bad switches with their signs, and the same
comparison against the constant reference. Report switch directions, next-epoch errors, conditional
payoff and the unconditional root mean. Predict positive mean savings over immediate choice. A wholly
positive 95% interval supports this comparison, a wholly negative one contradicts it and overlap
with zero leaves it unresolved. No switches means no observed benefit. If a constant action explains
the result, withhold state-specific attribution. These are estimates for these rates under $\pi$.
They establish neither a global optimum nor a whole-policy improvement.

## Pairing, evidence and handoff

1. **Seed allocation.** Exact maps and sequences have no random draws. For sampled units use a
   UTF-8 key `dac-v1/paper/study/split/cell/root/repeat/stream/step`, substituting B or C,
   screen, horizon or sgd, engineering, fit, evaluation or interval, canonical cell number, zero-based
   root, repeat (0 here), stream and zero-based step. Number cells from zero in the listed Cartesian
   order, rightmost index fastest. Use decimal integers without padding. Take the first eight SHA-256
   bytes big endian masked to 63 bits. Pin runtime and PRNG versions and record actual library seeds,
   including any narrowing. Reject collisions across unrelated uses and against both registries,
   protected data and B D.3 assignments before approval. Never redraw after outcomes.
2. **Coupling.** B uses distinct suffix, offer and mask streams per trial. All prices and both arms
   reuse the trial. C starts use bits and a position permutation per step, taking its first $r$ entries.
   Omit objective and policy from paired start keys. For C training mutations index cells by objective,
   length, score and radius and use independent conditional string and mask streams. SGD uses separate
   initialization and epoch-order streams shared by sibling branches, with independent roots across
   splits. No model selection on evaluation. Include scoring seeds and implementation hashes in the
   reviewed manifest. If using bootstrap intervals use stream bootstrap and the resample index as step.
3. **Uncertainty and coverage.** For sampled comparisons report paired means and 95% percentile
   intervals from 10,000 resamples of whole independent roots within each cell, sharing indices
   across paired outputs. Recompute the stated weighted summaries in each draw. These are descriptive
   intervals conditional on the fixed fits and grids. No pooling across studies or claim of multiplicity
   control. Show planned, complete, empty, failed, blocked and retried roots, child counts and reasons.
   Expect no empty roots under fixed checkpoints. An ineligible root has zero forks and an explicit
   receipt. Never substitute a root, impute a missing pair as agreement or drop a scientific failure.
   Block interpretation on incomplete required pairs pending the signed missingness rule.
4. **Before execution.** Local qualifies adapters and CPU fixtures first. Freeze predictions before
   opening validation tables. Keep validation cells out of tests, including any adapter fixtures. Compute costs storage, timing, memory and replay. SGD development and
   evaluation counts, precision target, host, cap, failure handling and launch pins remain **pending**.
   Size from a separately approved pilot using root variance, switch support, attrition and affordable
   precision. Defer if inadequate. Attach each complete offer across prices, full instance table or
   training root with all rates to one indivisible unit. Apply [batch rules](../runbooks/BATCH_EXECUTION.md)
   only to eligible authorized stages. Reserve costs before dispatch and reconcile IDs, leases and
   receipts. No automatic retry or transition is granted here. Freeze on leakage, pin drift, uncertain
   jobs, failed checks or missing receipts. Preserve every attempt and escalate to the coordinator.
5. **Record and review.** For each stage store a manifest and report under `docs/r1/reports/` with
   case IDs, exact inputs and digests, code and policy versions, predictions, actions, coverage,
   signed payoffs, checks, uncertainty and actual costs. Keep engineering checks distinct from
   evidence. Require fresh independent design and launch reviews, coordinator approval under
   R1-COORDINATOR-EXPERIMENT-AUTHORITY, signed notes, launch pins and strict checks. Protected reads
   require separate authority under R1-COORDINATOR-PROTECTED-AUTHORITY. No closed read reopens.

### What goes into each paper

B retains R1-SUBMISSION-MIN as amended by R1-STEP-ORDER and R1-PROOF-POLICY. Preserve C1's two
sweep audits, C2 theory, the single C3 gate **non-pass** and T0 closed-loop comparisons with all
eight D.3a and five D.3b contrasts and their original adjustments and readings. Keep D.3c descriptive.
The screen supplements the edit-information ablation, noisy threshold check and fresh-seed audited
terminal gain at matched caps. It cannot replace them. Keep autoresearch as the application check.
C uses the matched controls and a local Q2 transfer test. R1-PAPERC-Q2-FREEZE-STOP keeps late digits
E2 closed. Q1 needs fresh whole campaigns. Q3 retains R1-PAPERC-GONOGO and its eligible-node rules.
No new CPU or SGD result opens it. Give B priority on shared resources. Cite shared results once.

### Source map for adapter review

At DACBench commit `90898823d21afc7c3675b2488cfeb1f20df6e9c4`,
[Theory](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/theory.py#L594-L616)
maps indices to radii. Use its mutation convention with explicit capped fitness.
[ToySGD](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/toysgd.py#L87-L140)
uses log actions and resets the gradient to zero. Replace the default polynomial, reset,
encoding and reward as specified above. The
[SGD reset](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/sgd.py#L257-L268)
constructs AdamW and the [terminal path](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/sgd.py#L210-L222)
uses the test loader. Replace both explicitly. Check actual optimizer type, update and loader calls
before using the wrapper. Source inspection alone does not qualify an adapter.
