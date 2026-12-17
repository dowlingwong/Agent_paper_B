# Paper C · exact controls · result of the one scoring run

17 Dec 2026. Stage 20261217-c-exact-controls-stage-v2 (Science ACCEPT), PLAN row R1-PAPERC-EXACT-CONTROLS. One attempt, exit code 0, 2.28 CPU seconds. Predictions, rules and tuning were frozen before (commit 9a0a70f49). The digest was published before the reading (`DIGEST.md`). Everything below is exact arithmetic, shown rounded; every value, map row and tied action stands as a fraction in `result.json`. No interval applies: the grid is a complete census of these constructed cases and says nothing about others.

## 1. Summary

| Prespecified endpoint | Result | Holds |
|---|---|---|
| LeadingOnes: greedy is optimal at every state and horizon (qualification) | 12 of 12 configurations | yes |
| D equals the summed gaps (qualification) | 0 failures | yes |
| OneMax, all radii: greedy and planning conflict; fewer with restricted radii | 49 conflicts, mean fraction 0.05575; restricted 4, 0.00253 | yes |
| OneMax: rolling two-step planner gains over greedy | mean 0.01693 bits, 12 configurations | yes |
| OneMax: first-gap share above the share one oracle correction recovers | 1.00000 against 0.54116 | yes |
| ToySGD: predicted reversals beat always predicting none | 8 errors of 32 (5 misses, 3 false alarms) against 22 | yes |
| Q2, flagged decisions carry more gain than a blind rule with as many calls: OneMax | 0.00226 against 0.00148 (all-slot benchmark 0.00148) | yes |
| Q2, flagged decisions carry more gain than a blind rule with as many calls: ToySGD | 0.00677 against 0.00566 (all-slot benchmark 0.00566) | yes |
| Q1, first flagged decision is the best time for one planner call: OneMax | above 4 of 5 controls | no, withheld |
| Q1, first flagged decision is the best time for one planner call: ToySGD | above 5 of 5 controls | yes |
| Q1, Q2: LeadingOnes | not claimed: no flag, no gap | – |

**What fails.** The OneMax timing claim. One call at the first flagged decision gains exactly as much as one call at the first possible decision; the frozen rule asks for strictly more. It needs fewer calls (0.71 against 1.00 on average), but fewer calls was not the criterion.

**What is weaker than it sounds.**
- The first-gap share concerns the **initial** decision: its gap, divided by the total expected regret of greedy. It is exactly 1 in all six full-radius configurations, so under greedy's own visits the initial decision accounts for all of greedy's regret there. (The one restricted configuration with a loss, n = 22 and H = 12, has 0.33; it is outside the pool.) Correcting only that action and then following greedy recovers 54.116 %, because the corrected action changes the states visited later, where greedy loses again.
- On full-radius OneMax every conflict sits at one or two states just below n/2. The flag rule is a window around n/2 taken from the known structure, so Q2 there confirms a window known from the structure and discovers nothing. On about 96 % of the flagged mass greedy and the planner agree. With restricted radii the rolling planner gains nothing.
- On ToySGD harmful switches, where planning two steps ahead loses, occupy 12.5 % of all weighted slots, about 27.1 % of the flagged mass. The rolling planner loses to greedy in 6 of 32 cells and ties in 7; its mean gain comes from the others. The predicted reversals err in a quarter of the cells, against 22 real reversals, so always predicting none is a weak baseline.

## 2. Bit strings, all configurations

Gain of the rolling two-step planner over greedy and regret against the optimum, in expected final fitness.

| Configuration | Conflicts | Fraction | Regret greedy | Regret rolling | Regret static | Gain rolling − greedy | First-gap share | One-correction share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| LO:n14:full:H4 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.22763 | 0.00000 | – | – |
| LO:n14:full:H7 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.33832 | 0.00000 | – | – |
| LO:n14:full:H12 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.36688 | 0.00000 | – | – |
| LO:n14:restricted:H4 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.06318 | 0.00000 | – | – |
| LO:n14:restricted:H7 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.18256 | 0.00000 | – | – |
| LO:n14:restricted:H12 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.21190 | 0.00000 | – | – |
| LO:n22:full:H4 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.51939 | 0.00000 | – | – |
| LO:n22:full:H7 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.80453 | 0.00000 | – | – |
| LO:n22:full:H12 | 0 | 0.00000 | 0.00000 | 0.00000 | 2.04812 | 0.00000 | – | – |
| LO:n22:restricted:H4 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.17230 | 0.00000 | – | – |
| LO:n22:restricted:H7 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.53924 | 0.00000 | – | – |
| LO:n22:restricted:H12 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.82357 | 0.00000 | – | – |
| OM:n14:full:H4 | 3 | 0.05357 | 0.03734 | 0.00437 | 1.17534 | 0.03297 | 1.00000 | 0.61850 |
| OM:n14:full:H7 | 6 | 0.06122 | 0.03316 | 0.00556 | 0.96597 | 0.02760 | 1.00000 | 0.56967 |
| OM:n14:full:H12 | 11 | 0.06548 | 0.02331 | 0.00416 | 0.67235 | 0.01915 | 1.00000 | 0.56366 |
| OM:n14:restricted:H4 | 0 | 0.00000 | 0.00000 | 0.00000 | 0.93707 | 0.00000 | – | – |
| OM:n14:restricted:H7 | 0 | 0.00000 | 0.00000 | 0.00000 | 0.78874 | 0.00000 | – | – |
| OM:n14:restricted:H12 | 0 | 0.00000 | 0.00000 | 0.00000 | 0.55373 | 0.00000 | – | – |
| OM:n22:full:H4 | 3 | 0.03409 | 0.04704 | 0.00000 | 1.76251 | 0.04704 | 1.00000 | 0.60672 |
| OM:n22:full:H7 | 8 | 0.05195 | 0.04557 | 0.00279 | 1.60312 | 0.04279 | 1.00000 | 0.44971 |
| OM:n22:full:H12 | 18 | 0.06818 | 0.03878 | 0.00514 | 1.29566 | 0.03364 | 1.00000 | 0.45676 |
| OM:n22:restricted:H4 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.29964 | 0.00000 | – | – |
| OM:n22:restricted:H7 | 0 | 0.00000 | 0.00000 | 0.00000 | 1.26340 | 0.00000 | – | – |
| OM:n22:restricted:H12 | 4 | 0.01515 | 0.00034 | 0.00034 | 1.04365 | 0.00000 | 0.32759 | 0.30805 |

## 3. ToySGD, all cells

Losses after H steps from x = 1. Reversal: the optimal first rate differs from greedy's.

| Cell | Predicted | Actual | Loss greedy | Loss rolling | Loss static | Optimum |
|---|---|---|---:|---:|---:|---:|
| c3/4:Atwo:b1/7:H3 | no | no | 0.00010 | 0.00010 | 0.00011 | 0.00010 |
| c3/4:Atwo:b1/7:H5 | no | no | 0.00000 | 0.00000 | 0.00003 | 0.00000 |
| c3/4:Atwo:b2/7:H3 | no | no | 0.00559 | 0.00000 | 0.00559 | 0.00000 |
| c3/4:Atwo:b2/7:H5 | no | yes (miss) | 0.00015 | 0.00001 | 0.00015 | 0.00000 |
| c3/4:Atwo:b4/7:H3 | no | yes (miss) | 0.02007 | 0.02007 | 0.06188 | 0.00579 |
| c3/4:Atwo:b4/7:H5 | no | yes (miss) | 0.00268 | 0.00268 | 0.00093 | 0.00007 |
| c3/4:Atwo:b6/7:H3 | no | yes (miss) | 0.11842 | 0.11842 | 0.23300 | 0.00012 |
| c3/4:Atwo:b6/7:H5 | no | no | 0.01793 | 0.01793 | 0.01330 | 0.01330 |
| c3/4:Athree:b1/7:H3 | no | no | 0.00000 | 0.00000 | 0.01078 | 0.00000 |
| c3/4:Athree:b1/7:H5 | no | no | 0.00001 | 0.00001 | 0.00056 | 0.00000 |
| c3/4:Athree:b2/7:H3 | no | no | 0.00656 | 0.00003 | 0.00238 | 0.00003 |
| c3/4:Athree:b2/7:H5 | no | yes (miss) | 0.00006 | 0.00000 | 0.00035 | 0.00000 |
| c3/4:Athree:b4/7:H3 | yes | yes | 0.02192 | 0.00062 | 0.00801 | 0.00062 |
| c3/4:Athree:b4/7:H5 | yes | yes | 0.00147 | 0.00246 | 0.02274 | 0.00004 |
| c3/4:Athree:b6/7:H3 | yes | yes | 0.12494 | 0.00791 | 0.07036 | 0.00005 |
| c3/4:Athree:b6/7:H5 | yes | no (false alarm) | 0.00988 | 0.04186 | 0.16742 | 0.00513 |
| c5/4:Atwo:b1/7:H3 | yes | no (false alarm) | 0.00026 | 0.00064 | 0.00026 | 0.00026 |
| c5/4:Atwo:b1/7:H5 | yes | yes | 0.00001 | 0.00017 | 0.00002 | 0.00000 |
| c5/4:Atwo:b2/7:H3 | yes | yes | 0.00416 | 0.00342 | 0.00416 | 0.00342 |
| c5/4:Atwo:b2/7:H5 | yes | yes | 0.00026 | 0.00086 | 0.00100 | 0.00001 |
| c5/4:Atwo:b4/7:H3 | yes | yes | 0.06664 | 0.00992 | 0.06664 | 0.00992 |
| c5/4:Atwo:b4/7:H5 | yes | yes | 0.00143 | 0.00811 | 0.04441 | 0.00002 |
| c5/4:Atwo:b6/7:H3 | yes | yes | 0.33736 | 0.00433 | 0.33736 | 0.00433 |
| c5/4:Atwo:b6/7:H5 | yes | no (false alarm) | 0.32373 | 0.03771 | 0.32373 | 0.00475 |
| c5/4:Athree:b1/7:H3 | yes | yes | 0.00005 | 0.00002 | 0.00046 | 0.00002 |
| c5/4:Athree:b1/7:H5 | yes | yes | 0.00000 | 0.00000 | 0.00003 | 0.00000 |
| c5/4:Athree:b2/7:H3 | yes | yes | 0.00227 | 0.00026 | 0.01093 | 0.00026 |
| c5/4:Athree:b2/7:H5 | yes | yes | 0.00030 | 0.00005 | 0.00010 | 0.00000 |
| c5/4:Athree:b4/7:H3 | yes | yes | 0.05278 | 0.03789 | 0.10983 | 0.00049 |
| c5/4:Athree:b4/7:H5 | yes | yes | 0.00488 | 0.00006 | 0.00022 | 0.00000 |
| c5/4:Athree:b6/7:H3 | yes | yes | 0.29840 | 0.00228 | 0.40828 | 0.00228 |
| c5/4:Athree:b6/7:H5 | yes | yes | 0.12538 | 0.05035 | 0.00856 | 0.00001 |

Means: greedy 0.04837, rolling 0.01150, static 0.05980, optimum 0.00159. Mean regret of the first action: greedy 0.03202, two-step 0.00702. Cells with tied optimal first rates: 0.

## 4. Timing controls (Q1)

Each rule may call the two-step planner once; greedy acts otherwise. Rolling has no limit and is the reference. Equal weights.

| Rule | OneMax gain | calls | state shift | ToySGD gain | calls | state shift |
|---|---:|---:|---:|---:|---:|---:|
| greedy | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| first_flagged | 0.01048 | 0.71416 | 0.00881 | 0.01305 | 0.93750 | 0.08995 |
| first_eligible | 0.01048 | 0.99997 | 0.00881 | 0.01200 | 1.00000 | 0.08560 |
| fixed_middle | 0.00000 | 0.99944 | 0.00000 | -0.00067 | 1.00000 | 0.03463 |
| uniform_clock | 0.00226 | 0.99866 | 0.00205 | 0.00550 | 1.00000 | 0.04714 |
| immediate_margin | 0.00000 | 0.76986 | 0.00000 | 0.00036 | 0.90625 | 0.00863 |
| rolling_l | 0.01693 | 6.65287 | 0.01412 | 0.03686 | 3.00000 | 0.16394 |

## 5. Localization (Q2)

| Quantity | OneMax | ToySGD |
|---|---:|---:|
| Gain where flagged | 0.00226 | 0.00677 |
| Blind rule, same calls, active decisions (criterion) | 0.00148 | 0.00566 |
| Blind rule over all slots | 0.00148 | 0.00566 |
| Gain of acting at every decision time, flagged or not | 0.00226 | 0.00550 |
| Flagged mass | 0.41121 | 0.46094 |
| Active mass without flag | 0.58745 | 0.53906 |
| Flagged, both policies agree | 0.39459 | 0.16406 |
| Flagged, planning loses | 0.00000 | 0.12500 |
| Not flagged, planning would win | 0.00000 | 0.00000 |

## 6. Limits

Constructed cases with known dynamics. No sampling, no interval, no population, no live search, no statement about Kev. The partial passes make no joint claim. Continuous ToySGD boundaries are not computed. Paper B does not depend on this. Science verdict of 17 Dec 2026: ACCEPT, support **limited** ([verdict](https://github.com/dowlingwong/Agent_paper_B/blob/b5f01d374342ff4224f033e940fd72581ce18acc/reports/20261217-paperc-exact-controls-stage-v2/SCIENCE_RESULT_VERDICT.md)); it binds the wording.

**Correction, 17 Dec 2026.** The first version of this report (3ca9c1ae0) explained the first-gap share as the first nonzero gap on a path. The code and the design mean the gap at the initial decision. The text of section 1 was corrected and its cautions strengthened as the verdict asks; no number changed.
