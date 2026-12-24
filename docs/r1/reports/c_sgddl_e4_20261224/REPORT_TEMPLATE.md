# E4 · result of the SGD-DL stage (template, fixed before any validation computation)

Case `quality-e4-stage-r3`, PLAN row `R1-C-SGDDL-E4`. Fields in ⟨ ⟩ are filled from the report of the runner after the seal is opened. No field, line or table is added, dropped or reordered because of a result. A null, adverse, inconclusive or incomplete result is published in this form.

## 1. What was run
- Commit ⟨commit⟩, design digest ⟨sha⟩, freeze digest ⟨sha⟩, lock digest ⟨sha⟩, terminal record ⟨sha⟩, times of all five.
- Blindness: ⟨confirmatory | descriptive, blindness not established⟩, sessions ⟨n⟩, breaches ⟨list⟩.
- Continuations: ⟨each with time, reason and restarted root⟩.

| Set | Planned | Skipped IDs | Claimed | Complete | Empty | Interrupted | Missing | Unstarted | Units planned | Units run |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Engineering, D1, D2, D3, H2, H1 (one row each; H2 and H1 also per stratum) | | | | | | | | | | |

## 2. Primary contrasts
| | Q2 = L10(a_I) − L10(a_T) | Q1 = L12(static) − L12(Kev) |
|---|---|---|
| Minimum effect of interest | 0.028546700 | 0.009515567 |
| Mean and nominal 97.5% interval | ⟨⟩ | ⟨⟩ |
| Line reached by the nominal interval, "nominal, descriptive" | ⟨⟩ | ⟨⟩ |
| k−, k+, U(k−, n), U(k+, n) | ⟨⟩ | ⟨⟩ |
| Interval without differential failures, 98.75% | ⟨⟩ | ⟨⟩ |
| Sensitivity interval | ⟨⟩ | ⟨⟩ |
| **Line that may be stated** | ⟨⟩ | ⟨⟩ |

Lines, first match applies: 1 lower bound above the minimum effect: a benefit of at least the size of interest. 2 whole interval inside ± the minimum effect: no effect of the size of interest, with the sign. 3 lower bound above 0: a benefit, its relevant size is not established. 4 upper bound below 0: an adverse result. 5 otherwise: inconclusive; then only observed mean, nominal interval and failure counts are given, without a claim of benefit, equivalence or harm.

Predictions made before the run: the mean of D2 is positive over 192 roots, six cells with equal weight; the mean of D1 is positive over 128 roots, two prefixes with equal weight.

## 3. Failures and endpoints
- Divergences by trigger and policy ⟨table⟩; capped development targets ⟨n⟩; roots in each trigger regression per checkpoint and prefix ⟨table⟩.
- Endpoints per policy with a failed branch at 20 (loss) and 10% (accuracy) ⟨table⟩; raw endpoints without failed branches ⟨separate table⟩.

## 4. Secondary contrasts (95% intervals, unadjusted, descriptive)
- Q2: accuracy; loss at epoch c+1 given up by a_T; regret of both rules; share of roots whose best rate differs between epochs c+1 and 10; terminal predictor against the prefix-only rule; both transfer pairs; per checkpoint, per prefix, per cell; eligible roots only.
- Q1: Kev against N, C3, the random call and the single static schedule, in loss and accuracy; gap to the best arm; distribution of call times; per prefix; eligible roots only.
- How often a_I equals a_T, and how often Kev equals the static schedule.

## 5. Frozen objects
All coefficients, the prefix-only rule, the static schedules, the environment and the digests of the inputs ⟨tables⟩.

## 6. Resources
GPU-h and CPU-h reconciled over all attempts, with the E4 tests and the matched full suite on lines of their own; remaining balances of 5.5 GPU-h and 4.0 CPU-h.

## 7. What this cannot show
A benefit of reading the state; a benefit of a sequence of decisions; savings in compute; the value of more than one call; which part of the trigger causes a gain; anything about Kev as used in Paper B; transfer to new images, networks, data sets or rates; official test performance. With the sample sizes of this stage, equivalence cannot be concluded.

## 8. Independent recomputation and ruling
Agreement of every reported field with the recomputation from raw records ⟨yes | list of differences⟩. Verdict of Science ⟨case, decision⟩.
