# Threshold-gap real-data and prospective-prediction spec — draft

approved: false

**Task.** `local/20261213-04`, runbook §4C items 3–4.  
**Data boundary.** Authorized Sweep 1/2 train/dev only. No test, gate, C1, evaluation or sealed material.

## 1. Inventory first

Before fitting, inventory by split and model hash:

- proposal identity, edit class, proposer/version and pre-action ledger features;
- frozen forecast vector $(\pi,\mu,\tau)$ and its model/checkpoint/temperature pins;
- execution decision, observed increment, audit seeds and audited increment;
- the A2/static threshold, LADDER operational threshold where the observation differs;
- valid counterfactual fields and explicit reasons when a required outcome is missing.

Freeze a common eligible executed population. Missing runs are never scored as zero.

## 2. Development fit and locked analysis

- Fit all quantities on training data or by out-of-fold predictions grouped by root. No test root enters a fit,
  cutpoint or selection decision.
- Lock the candidate forecast, A2/static reference, eligible executed population, unit (proposal nested in
  start/task), cutpoints, proxy model and analysis before the held-out read.
- Use only pre-execution features to forecast a proxy for potential loss. Compare a raw weighted-dispersion
  proxy, an offset-aware proxy and a deliberately over-smoothed/null proxy.
- Report forecast quality and coverage beside the proxy; a fitted upper bound is not an oracle guarantee.

## 3. Held-out prediction test

On independent held-out roots, compare predeclared high-minus-low proxy strata for realized gain

\[
(a_{\rm full}-a_{\rm static})\,\Delta_{\rm audit},
\]

including agreements as zero. Report:

- root-level paired estimates with start resampling within task and equal task weights;
- switch frequency, positive and negative switches, raw signed payoffs and saved runs;
- forecast quality, eligible/executed/audited coverage and explicit missingness;
- sensitivity to threshold offset, dominant task, proxy smoothing and alternative predeclared cutpoints.

The positive gradient is an empirical hypothesis. The upper bound alone does not imply it.

## 4. What would contradict the prediction

The prediction is contradicted for the tested regime if the predeclared high-minus-low interval is wholly
nonpositive, if the gradient disappears under the offset/dominant-task sensitivity, or if changed actions
have no positive signed payoff. An imprecise interval is unresolved, not supportive.

## 5. Data availability, precision and cost

The check uses existing released train/dev tables and frozen A3/A5 forecasts; no new collection is proposed.
A root-level simulation must pre-specify plausible effect sizes, proxy noise, switch sparsity, task
heterogeneity and missingness. Use its interval width and sign-error probability to decide whether the
held-out check is informative. CPU-only analysis; no model run or host job is authorized by this draft.

## 6. Interpretation limit

If only development data are available, use grouped cross-fitting and label the result exploratory. A
transfer claim requires independent tasks. Do not use a fitted bound for screening, reinvestment or whole
campaigns, and do not promote the proposition to the main text without independent proof review and the
coordinator spot check.
