# When does the controller need the offer, and when does it need the future?

Design v1.1 · 15 December 2026 · writer/20261215-02 · **For independent review only**

[PLAN §10](../PLAN.md#10-open-decisions) R1-BC-DACBENCH and [runbook §4E](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#e-dacbench-controls-and-transfer)
at `0a295f7b3fd0f3f314762244eb18935f8afd8eea` define the scope. This note fixes a candidate
protocol for review. The examples below are known development checks from the [study](../references/DACBench_study.md)
and [reference script](../references/dacbench_oracles.py). New grids, predictors, sample allocations
and the transfer configuration are recommendations. No new outcomes have been collected. No stage,
protected access, signature, retry, resource change or publication follows from this draft.

| Question | What changes at the decision | Quantity that answers it | Development check |
|---|---|---|---|
| B · Is this offer worth reading? | Reveal an offered radius at each common price | Extra net fitness per offer | At score 4 of 50 the same forecasts buy about 0.030 at price 0.10 and zero at 0.02 and 0.20. |
| C · Does a longer horizon change which move to make? | Choose the radius for one step or for the remaining mutations | Optimal action sets, regret and deployed terminal score | With two steps at score 4 of 10, OneMax loses 8/75 by taking the greedy first move. LeadingOnes has no such conflict. |
| C · Can momentum reverse the first choice? | Optimize next loss or terminal loss | Difference in best attainable loss by first rate | The two-step scalar example ties at momentum 3/8. |
| C · Can we predict a useful switch in network training? | Predict next-epoch or final validation loss before branching | Mean paired capped loss saved under one continuation | **Pending** restore, cost, support, review and a separate stage decision. |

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

**Acceptance before use.** For $n=6,8$, independently enumerate every string and every nonempty
subset. Inject each mask into the production adapter's actual step. Group by incoming score and
retained score, checking the candidate and accepted bits too. Independently drive the production
sampler through every possible bounded draw for these sizes. For a partial Fisher–Yates shuffle
each ordered draw has probability $1/[n(n-1)\cdots(n-r+1)]$. Require total mass
$1/\binom nr$ for every unordered mask and no illegal masks. Check every radius, both initial laws,
normalization, nonnegativity, zero support and absorption exactly. Check a permuted list, invalid
indices, ties, last-bit jumps, initialization, one mutation, exhaustion and seeded replay. Both
interfaces must give the same row for the same state and radius. Any mismatch blocks use.
Keep native reward, uncapped mutation count and capped terminal score in separate fields.

### Freeze before validation

Before **anyone** computes a validation map, publish a prediction-only commit and record its full
SHA and the SHA-256 of each prediction file in a reviewed manifest. Include the grids, keys, weights,
code and solver pins, fit digests and decision rules. Commit B's price-independent predictions for
each fit and offer, C's OM conflict forecasts and deployment hypotheses, and ToySGD's greedy and
two-step sets, predicted boundaries and reversal flags. The predictor may use the stated one-
and two-step formulas only on held-out instances. For OM commit the two aggregate
conflict predictions below, without generating state labels. No full-horizon solver, validation outcome, visitation calculation
or validation fixture enters prediction. Generate B's exact price tags only at scoring.
The coordinator verifies publication and ordering before releasing the scoring step under the approved
note. The scoring commit must descend from the freeze and verify its bytes. Record both
commits, receipt times and first computation in the manifest. Prior exposure, changed bytes or
unverifiable order blocks independent validation. Preserve the affected case as disclosed development
work pending review. This proposal supplies no validation maps or authority to generate them.

### Fitting and scoring the bit-string policies

Use 32 independent training streams per study. Within each refit share training examples between
matched rules. Fit by binary64 least squares on the design divided by the square root of the row
count, with the response scaled likewise. Append rows for the square root of the ridge penalty,
excluding the intercept, with zero responses. Use LAPACK DGELSD with relative cutoff $10^{-14}$,
a pinned build and one thread. Report rank and spectral condition number before and after augmentation
(infinity for deficient rank). Require full augmented rank. Archive raw predictions. Clip predicted
increments to $[0,n-i]$, then round learned decision scores once to 12 decimal places, nearest with
ties to even. Compare these decimals as rationals. Preserve exact prices, kernels, values and ties
without rounding. Replays must reproduce rounded scores and decisions.

For each frozen policy compute the **exact expectation** on the fixed evaluation grid. A sampled
replay checks the implementation only. Compare actions and transitions path by path to an independent
replay with the same draws. Never require a sample mean to equal its expectation. For each learned
contrast report all 32 exact summaries, their mean, sample SD and a 95% percentile interval for the
mean over training streams. Resample 32 entire refits with replacement 10,000 times, preserving all
paired outputs and grid weights. Use sorted replicates 250 and 9,750 (one-based). This describes
training variation conditional on the grid. It cannot establish transfer to other grids.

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
  as prices too. Keep exact decision inputs rational. Recompute $D$ independently by summing the two
  policies' net rewards over the shared row. A disagreement blocks the screen.
* **Proposed split.** Fit on $n\in\{10,20,50\}$ with $(1,4),(1,8)$ and reserve
  $n\in\{16,32\}$ with $(1,3),(2,7)$ for evaluation. Cross each with every $i=0,\ldots,n-1$.
  A cell is $(n,A,i)$. Use 512 independent training offers per fit cell per refit and 512
  common replay offers per evaluation cell. Cross the three fixed prices with each cell. Also tag
  the low, mean and high exact gross values and the midpoint between low and mean. Keep duplicate
  tags. All four constructed prices use oracle knowledge. They test what happens given that placement.
* **Learned comparison.** Fit a single ridge regression of $\Delta$ on $(1/n,i/n,r/n)$, all
  monomials through degree three, intercept unpenalized, mean squared error plus $10^{-6}$ times
  squared nonconstant coefficients, no standardization. The context forecast averages the two
  clipped, unrounded predictions with equal weights. The informed forecast takes the clipped
  prediction at the offered radius. Apply the common rounding rule to each final forecast. This
  isolates access to the draw and removes the list-position covariate. Check invariance of context
  to the hidden draw and list permutation, masking and forecast digest reuse across all seven prices.

For each cell and price, average over the two offers and their full retained-increment laws. Report
expected squared error against $\Delta$, execution fraction, both switch directions, charge $ga$,
each gap to the exact rule and $(a_r-a_c)(\Delta-g)$ including zero for agreements. Also log these
quantities for replay. Weight scores equally within $(n,A)$, then configurations equally.

**Primary prediction.** Use the exact mean price $g=\bar u$ where $u_{low}<g<u_{high}$. Apply
the weights above after restricting to these scores. An empty configuration makes the primary test
unavailable. Publish counts and unrestricted summaries too. The prediction passes only if the
lower interval endpoints for **both** context minus informed squared error and informed minus
context net payoff exceed zero. An upper endpoint at or below zero contradicts that part.
Otherwise a component spanning zero is inconclusive. Report each component. All other tags are diagnostic.
A better forecast can fail to improve decisions. Even a positive result here concerns screening
at oracle-placed prices. It cannot establish noisy retention, reinvestment or audited campaign gain.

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
Store all scores and budgets together. LO is a **negative control**. Let $T$ average a value
over the conditional successful jump, with $T V(n)=V(n)$. Initially $T V_0\ge V_0$. If
$T V_{h-1}\ge V_{h-1}$, every action mixes these two values with success weight $p_i(r)$.
Hence $V_{h-1}\le V_h\le T V_{h-1}\le T V_h$, since averaging preserves order. Induction
shows that every greedy radius remains optimal, including when all actions tie. Assert $G\subseteq L_h$
and zero regret for every exact greedy choice. Any violation blocks the implementation.

**OM predictions.** For full radii predict at least one strict conflict across the validation grids.
Predict that the restricted fraction is strictly smaller than the full fraction. For each $(n,A,H)$
divide the number of strict conflicts by $nH$, including every $i<n$ and $1\le h\le H$ once,
ties included. Average the six fractions equally within each action family. Require both exact
inequalities for the joint prediction. A tie fails the strict reduction. Report both tests and all
maps even if there are no conflicts. Report absorption separately.

**Policy comparison.** Use exact uniform-start propagation. Reserve 512 paired starts per configuration
for replay. Fit on the development sizes 10, 20 and 50 at the six development horizons above. Use full radii at 10 and 20 and the five listed
radii at 50. For each objective tune a static radius among 1 and 2 by highest mean raw terminal gain
over equally weighted development configurations from uniform starts (exact propagation).
These are the two radii legal on every grid. Also compare exact greedy, learned greedy, a frozen two-step planner maximizing $Q^*_{\min(2,h)}$ computed from
the model, and full dynamic programming. For learned greedy fit the same ridge recipe as B per
objective to immediate increment on 512 independent development mutations per $(n,i,r)$ with
$i<n$, using $(1/n,i/n,r/n)$, then maximize over legal radii. Give exact greedy and the two-step
planner identical immediate expectations. Attribute their difference to horizon. Report learned
error and training cost separately.

For OM predict a strictly positive equal-weight mean terminal gain of rolling two-step over
exact greedy across all twelve $(n,A,H)$ configurations. Zero or negative fails this prediction
even if the conflict prediction passes. This comparison and the map use exact values without
sampling intervals. LO must have zero gap. Static, learned-greedy and ceiling comparisons are
descriptive. Show the learned-greedy gap to exact greedy across refits separately for each task.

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
momentum comparison by keeping $x_0=1$, $v_0=0$ and $c$ fixed as $\beta$ varies. The initial
gradient is always $c$ in that comparison. Changing $c$ rescales the effective rate $c\alpha$.
Do not count curvature and rate changes as independent mechanisms.

For each $(c,A,H)$ define the boundary as **all** points in $[0,1]$ where the set of minimizing
first rates changes, including isolated ties and endpoint changes. Before validation compute the
greedy and two-step predictions from $x_1=1-c\alpha_1$ and
$x_2=(1-c\alpha_1)(1-c\alpha_2)-\beta c\alpha_1$. Commit both sets on the four sampled
momenta and throughout the interval, including ties. Predict a strict reversal wherever they are
disjoint. After the freeze, propagate the recurrence symbolically for every length-$H$ sequence.
For each horizon isolate all real roots of pairwise terminal-loss differences on $[0,1]$ using
exact rational polynomials and Sturm isolation. Keep identically equal curves tied. Merge equal
algebraic roots, include 0 and 1, and determine minimizing first sets by exact signs at each point
and one rational sample per open interval. Discard intersections that leave the minimizing set
unchanged. Report predicted and actual boundaries, exact matches, misses and extra points.

On the 32 equally weighted discrete cells, require strictly fewer reversal classification errors
than always predicting no reversal. Equal or higher error fails. Report misses, false alarms and
terminal regret of each recommended first rate under optimal continuation. Compare complete greedy
and rolling two-step policies to the exhaustive optimum and a constant-rate schedule tuned once
per grid by minimum mean loss at $c=1,H=2$, $\beta\in\{1/10,3/8,3/5\}$ on development only.
Break ties by lower rate. Report the full grid without sampling intervals.

## C · SGD-DL checkpoint forks

**Proposed configuration.** Use a modified epoch wrapper. Split CIFAR-10's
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
Do not transfer its threshold. Fix legal epoch rates to (0.001, 0.01, 0.05). Use one of two prefix rates,
0.001 or 0.01, throughout epochs 1–5. Assign equal numbers of independent starts to each within
every split before training, one prefix per root. Even root IDs take 0.001 and odd IDs take 0.01.
This varies the training history without choosing checkpoints based on losses. Measure variation
within each prefix as well. Save one checkpoint after epoch 5 before consuming epoch 6. Fork all
three rates for epoch 6, then use a fixed continuation $\pi$ at 0.01 through epoch 10. Horizon five
includes the intervention. Each epoch costs one epoch, with no price in the endpoint. Validate once
per epoch. One complete root costs five shared epochs plus three times five branch epochs, 20 in
total with 20 validation passes. Record actual costs including checkpoint I/O, tuning, pilot,
restores, failures and authorized retries separately. Each branch has the same five-epoch cap.

**Before branching.** Record the last two training and validation losses, current parameter and
momentum-buffer norms, previous rate and remaining epochs. Training loss is the example-weighted
mean of batch losses before each update in that epoch. Use only prefix indicator $p$ (one for
0.01), epoch-5 validation loss $z$ and candidate rate for prediction. Standardize $z$ by the
mean and population SD across eligible development roots, using zero if constant. For each target
fit a single ridge regression with nine columns. Use $(1,p,z)$ and its products with each of the
two rate indicators for 0.01 and 0.05, with 0.001 the reference. These interactions allow the
ranking to vary with state. Use the same binary64 solver and penalty as B, penalizing everything
except the common intercept. Weight eligible development roots equally and rates equally within
root. Require at least 18 eligible development roots per prefix and full unpenalized design rank
before freezing either model. A smaller timing pilot cannot qualify a fit.

Change only the target, scored validation loss at epoch 6 versus epoch 10. Compare predictions
without clipping after the same 12-place rounding. Choose the minimum, ties to lower rate.
Include a constant first rate minimizing mean scored terminal loss on eligible development roots
under $\pi$ and a separate constant within each prefix, with the same tie rule. Freeze the fits,
transforms, constants and schema before evaluation. Commit features, forecasts and recommendations
for each eligible evaluation root by digest before any of its fork outcomes. No root ID, future order,
other branch, post-choice loss or test information enters. Choosing the best realized fork afterwards
would bias the estimate.

**Divergence.** Use a fixed ceiling of 20 nats per example for scoring. Preserve finite raw losses.
The first nonfinite batch or per-example loss, gradient, weight or optimizer buffer, or an epoch
mean training or validation loss at least 20, ends that trajectory as a scientific failure. Record
the trigger and charge all work. Assign 20 at that epoch and all later endpoints. A branch failing
after epoch 6 keeps its earlier target. Score failed branches in both fitting and evaluation. A
failure in the common prefix leaves no eligible checkpoint. Record an empty root, count it against
coverage and keep it outside the conditional fork estimand. Never replace it. Report divergence
by prefix, rate and epoch. Infrastructure interruptions or restoration mismatches have no loss
assignment. Preserve them under the stage STOP rules.

**Restoration gate.** Save weights and buffers, train/eval modes, optimizer groups and counters,
epoch, sampler position, ordered batches, augmentation and scheduler state (explicitly disabled),
all Python, NumPy, loader and device RNG states, precision flags, code, package and device pins.
Use a single-process loader and store explicit ordered batch indices for every remaining epoch.
Follow [Compute's restore specification](https://github.com/dowlingwong/Agent_paper_B/blob/b0dd4717d9a3431796057688306cc233ae451b72/reports/20261215-11-sgd-dl-costing.md)
with one engineering root per prefix. For each of three actions compare two fresh restores to
an uninterrupted trace from the live checkpoint. Require identical pre-action state, per-batch
indices, counters, tensor bytes and loss traces through epoch 10, unchanged sibling state and
test-loader denial. Stop qualification at the first mismatch or incomplete trace. This costs
$2(5+3\times3\times5)=100$ scheduled epoch units with shared live prefixes. Confirm the new
prefix allocation and scoring with Compute before signing. Timings remain unmeasured.

**Prediction and possible failure.** On eligible roots let $L$ be the scored terminal validation
loss. Score $Z=L(a_{immediate},\pi)-L(a_{lookahead},\pi)$, positive for savings. Agreements
contribute zero, including two choices of the same failed branch. A failed lookahead choice
against a successful immediate choice contributes $L(a_{immediate},\pi)-20$. Retain both-failed
pairs and all adverse switches. Report each prefix mean and their equally weighted mean. Resample
whole eligible roots within prefix at their observed counts, keeping all actions, failures and
comparators together. Recompute the equal-prefix mean in each of 10,000 draws and use the same
percentile indices as above. If either prefix has no eligible roots, withhold the comparison.
An incomplete required fork blocks it. Report planned and eligible counts separately.

Predict a positive mean saving over immediate choice. A lower 95% endpoint above zero supports
this prediction, an upper endpoint below zero contradicts it and overlap with zero leaves it
unresolved. No switches means zero observed benefit. Report next-epoch errors, both switch
directions, conditional switch payoffs and the same paired savings against both constant rules.
Withhold a within-prefix state claim unless recommendations vary within prefix and the lower
endpoints against both constant controls also exceed zero. These comparisons concern the tested
choices under $\pi$ at eligible checkpoints. Whole-policy improvement still requires deployment.

## Pairing, evidence and handoff

1. **Seed allocation.** Exact maps and sequences have no random draws. For sampled units use a
   UTF-8 key `dac-v11/paper/study/split/cell/root/repeat/stream/step`, substituting B or C,
   screen, horizon or sgd, engineering, fit, evaluation or interval, canonical cell number, zero-based
   root, repeat, stream and zero-based step. Use repeats 0–31 for bit-string refits, zero
   otherwise. Use root for the within-cell trial index and zero for unused numeric fields.
   Number cells from zero in the listed Cartesian order, rightmost index fastest. Use decimal integers without padding. Take the first eight SHA-256
   bytes big endian masked to 63 bits. Pin runtime and PRNG versions and record actual library seeds,
   including any narrowing. Reject collisions across unrelated uses and against both registries,
   protected data and B D.3 assignments before approval. Never redraw after outcomes.
2. **Coupling.** B numbers cells by $(n,A,i)$ in the listed order and ascending score.
   B uses distinct suffix, offer and mask streams per trial. All prices and both arms
   reuse the trial. C starts use bits and a position permutation per step, taking its first $r$ entries.
   Number C replay cells by $(n,A,H)$ only. Omit objective and policy from both the number
   and key. For C training mutations use independent conditional string and mask streams.
   Order cells by objective (LO then OM), then ascending length, score and radius.
   SGD uses a single cell per split, root parity as above and separate
   initialization and epoch-order streams shared by sibling branches, with independent roots across
   splits. No model selection on evaluation. Include scoring seeds and implementation hashes in the
   reviewed manifest. For intervals use stream bootstrap and the resample
   index as step. Use one draw vector per refit sample or independent vectors per SGD prefix
   (cell 0 or 1 for interval keys).
3. **Uncertainty and coverage.** Keep refit variation, exact grid quantities and conditional
   checkpoint intervals separate. No pooling across studies or claim of multiplicity control.
   Show planned, complete, empty, failed, blocked and retried roots, child counts and reasons.
   Expect empty roots only for failed prefixes under this design. Record zero forks there.
   Never substitute roots, impute missing pairs as agreements or drop scientific failures.
   Block interpretation on incomplete required pairs pending the signed missingness rule.
4. **Before execution.** Local qualifies adapters and CPU fixtures first. Freeze predictions before
   opening validation tables. Keep validation cells out of tests, including adapter fixtures.
   Compute costs storage, timing, memory and replay. SGD development and
   evaluation counts, precision target, host, cap, infrastructure rules and launch pins remain **pending**.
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
No new CPU or SGD result opens it. Under R1-STEP-ORDER (2)(c) the B screen is optional.
Include it only if complete and reviewed when parts (1)–(4) are ready. Never delay those parts,
including D.3b. Cite shared results once.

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
