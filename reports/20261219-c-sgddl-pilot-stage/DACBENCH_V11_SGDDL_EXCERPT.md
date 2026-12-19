<!-- Verbatim excerpt of docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md at research main b76b79b61, lines 249–335 (§ C · SGD-DL checkpoint forks). -->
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

