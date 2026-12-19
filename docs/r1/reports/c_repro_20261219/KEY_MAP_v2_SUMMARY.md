# KEY_MAP v2 · pattern summary (for review)

Full file: `reports/20261219-c-repro-stage/KEY_MAP_v2.json` (this commit), SHA-256 `6bf67f1be7b04b300b2f2080ccceec9f0ca6a14c4a4543cb5134f0ae439dca2b`, 2602 entries. It supersedes KEY_MAP v1 `94701706…`, which is kept. Patterns collapse <L>, <g> and the full/observable rules; n = the number of expanded entries. Changes from v1: the ratio comparator; per-seed `c_zero_cells` / `c_zero_switch` for every level, group and seed; mixture-ordering values and booleans recomputed from the compared gains; exact sample variance recomputed from the 32 ordered gains on both sides and compared exactly; reference v3.

| Local path | Reference path | Comparator | n |
|---|---|---|---:|
| `levels/<L>/rho` | `levels/<L>/rho` | label | 5 |
| `levels/<L>/ratios_all/G_obs_over_G_full` | `levels/<L>/ratios/G_obs_over_G_full` | ratio_or_undefined | 5 |
| `levels/<L>/ratios_all/G_fit_over_G_full` | `levels/<L>/ratios/G_fit_over_G_full` | ratio_or_undefined | 5 |
| `levels/<L>/ratios_all/G_fit_over_G_obs` | `levels/<L>/ratios/G_fit_over_G_obs` | ratio_or_undefined | 5 |
| `levels/<L>/checks/cells_expected` | `checks/cells_per_level/none` | exact | 1 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/G` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/G` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/B` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/B` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/H` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/H` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/M` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/M` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/beneficial` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/counts/B` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/beneficial` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/mass/B` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/harmful` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/counts/H` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/harmful` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/mass/H` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/missed` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/counts/M` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/missed` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/mass/M` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/neutral_switch` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/counts/neutral` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/neutral_switch` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/mass/neutral` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/agreement` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/counts/agree` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/agreement` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/mass/agree` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/switch_to_keep + levels/<L>/rules/<R∈{full,observable}>/<g>/counts/switch_to_discard` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/counts/switch` | exact_sum | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/switch_to_keep + levels/<L>/rules/<R∈{full,observable}>/<g>/mass/switch_to_discard` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/mass/switch` | exact_sum | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/agreement + levels/<L>/rules/<R∈{full,observable}>/<g>/counts/missed` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/counts/other_agree` | exact_difference | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/agreement + levels/<L>/rules/<R∈{full,observable}>/<g>/mass/missed` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/mass/other_agree` | exact_difference | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/count_total` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/counts/raw` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass_total` | `checks/group_masses/<g>` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/immediate_tie` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/ties/tie_fields/immediate_ties_count` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/immediate_tie` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/ties/tie_fields/immediate_ties_mass` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/terminal_tie` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/ties/tie_fields/terminal_ties_count` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/terminal_tie` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/ties/tie_fields/terminal_ties_mass` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/c_zero_cells` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/cancellations/raw_count` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/counts/c_zero_switch` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/cancellations/switch_count` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/c_zero_switch` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/cancellations/switch_mass` | exact | 40 |
| `levels/<L>/rules/<R∈{full,observable}>/<g>/mass/c_zero_cells` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/cancellations/agree_mass + levels/<L>/rules/<R∈{full,observable}>/groups/<g>/cancellations/switch_mass` | exact_sum_reference | 40 |
| `levels/<L>/identity_residuals/<g>/full/G_minus_B_minus_H` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/identities/G_eq_B_minus_H` | exact | 20 |
| `levels/<L>/identity_residuals/<g>/full/G_full_minus_G_minus_H_minus_M` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/identities/G_full_minus_G_eq_H_plus_M` | exact | 20 |
| `levels/<L>/identity_residuals/<g>/observable/G_minus_B_minus_H` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/identities/G_eq_B_minus_H` | exact | 20 |
| `levels/<L>/identity_residuals/<g>/observable/G_full_minus_G_minus_H_minus_M` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/identities/G_full_minus_G_eq_H_plus_M` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/G` | `levels/<L>/rules/fitted/groups/<g>/G` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/B` | `levels/<L>/rules/fitted/groups/<g>/B` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/H` | `levels/<L>/rules/fitted/groups/<g>/H` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/M` | `levels/<L>/rules/fitted/groups/<g>/M` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/beneficial` | `levels/<L>/rules/fitted/groups/<g>/counts/B` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/beneficial` | `levels/<L>/rules/fitted/groups/<g>/mass/B` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/harmful` | `levels/<L>/rules/fitted/groups/<g>/counts/H` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/harmful` | `levels/<L>/rules/fitted/groups/<g>/mass/H` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/missed` | `levels/<L>/rules/fitted/groups/<g>/counts/M` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/missed` | `levels/<L>/rules/fitted/groups/<g>/mass/M` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/neutral_switch` | `levels/<L>/rules/fitted/groups/<g>/counts/neutral` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/neutral_switch` | `levels/<L>/rules/fitted/groups/<g>/mass/neutral` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/agreement` | `levels/<L>/rules/fitted/groups/<g>/counts/agree` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/agreement` | `levels/<L>/rules/fitted/groups/<g>/mass/agree` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/switch_to_keep + levels/<L>/rules/fitted/<g>/counts_mean/switch_to_discard` | `levels/<L>/rules/fitted/groups/<g>/counts/switch` | exact_sum | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/switch_to_keep + levels/<L>/rules/fitted/<g>/mass_mean/switch_to_discard` | `levels/<L>/rules/fitted/groups/<g>/mass/switch` | exact_sum | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/agreement + levels/<L>/rules/fitted/<g>/counts_mean/missed` | `levels/<L>/rules/fitted/groups/<g>/counts/other_agree` | exact_difference | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/agreement + levels/<L>/rules/fitted/<g>/mass_mean/missed` | `levels/<L>/rules/fitted/groups/<g>/mass/other_agree` | exact_difference | 20 |
| `levels/<L>/rules/fitted/<g>/count_total_mean` | `levels/<L>/rules/fitted/groups/<g>/counts/raw` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/mass_total_mean` | `checks/group_masses/<g>` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/immediate_tie` | `levels/<L>/rules/fitted/groups/<g>/ties/tie_fields/immediate_ties_count` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/immediate_tie` | `levels/<L>/rules/fitted/groups/<g>/ties/tie_fields/immediate_ties_mass` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/terminal_tie` | `levels/<L>/rules/fitted/groups/<g>/ties/tie_fields/terminal_ties_count` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/terminal_tie` | `levels/<L>/rules/fitted/groups/<g>/ties/tie_fields/terminal_ties_mass` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/c_zero_cells` | `levels/<L>/rules/fitted/groups/<g>/cancellations/raw_count` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/counts_mean/c_zero_switch` | `levels/<L>/rules/fitted/groups/<g>/cancellations/switch_count` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/c_zero_switch` | `levels/<L>/rules/fitted/groups/<g>/cancellations/switch_mass` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/mass_mean/c_zero_cells` | `levels/<L>/rules/fitted/groups/<g>/cancellations/agree_mass + levels/<L>/rules/fitted/groups/<g>/cancellations/switch_mass` | exact_sum_reference | 20 |
| `levels/<L>/identity_residuals/<g>/fitted/G_minus_B_minus_H` | `levels/<L>/rules/fitted/groups/<g>/identities/G_eq_B_minus_H` | exact | 20 |
| `levels/<L>/identity_residuals/<g>/fitted/G_full_minus_G_minus_H_minus_M` | `levels/<L>/rules/fitted/groups/<g>/identities/G_full_minus_G_eq_H_plus_M` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_G` | `levels/<L>/fitted_per_seed/by_group/<g>/G` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/mean_G` | `levels/<L>/fitted_per_seed/by_group/<g>/means/G` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_B` | `levels/<L>/fitted_per_seed/by_group/<g>/B` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/mean_B` | `levels/<L>/fitted_per_seed/by_group/<g>/means/B` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_H` | `levels/<L>/fitted_per_seed/by_group/<g>/H` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/mean_H` | `levels/<L>/fitted_per_seed/by_group/<g>/means/H` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_M` | `levels/<L>/fitted_per_seed/by_group/<g>/M` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/mean_M` | `levels/<L>/fitted_per_seed/by_group/<g>/means/M` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/beneficial` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/B` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/harmful` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/H` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/missed` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/M` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/neutral_switch` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/neutral` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/agreement` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/agree` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/switch_to_keep + levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/switch_to_discard` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/switch` | exact_sum_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/agreement + levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/missed` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/other_agree` | exact_difference_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/immediate_tie` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/immediate_ties` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/terminal_tie` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/terminal_ties` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_count_total` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/raw` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/c_zero_cells` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/c_zero_cells` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/per_seed_counts/[s]/c_zero_switch` | `levels/<L>/fitted_per_seed/by_group/<g>/counts/c_zero_switch` | exact_elementwise_32 | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/sd_squared` | `levels/<L>/fitted_per_seed/by_group/<g>/sd_squared_exact` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/sd_squared` | `levels/<L>/rules/fitted/<g>/per_seed_G` | exact_variance_recomputed_local | 20 |
| `levels/<L>/fitted_per_seed/by_group/<g>/sd_squared_exact` | `levels/<L>/fitted_per_seed/by_group/<g>/G` | exact_variance_recomputed_reference | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/mean` | `levels/<L>/fitted_per_seed/by_group/<g>/derived_interval_G/mean_rational` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/n` | `levels/<L>/fitted_per_seed/by_group/<g>/derived_interval_G/n` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/mean_12sig` | `levels/<L>/fitted_per_seed/by_group/<g>/derived_interval_G/mean` | sig9 | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/lower_12sig` | `levels/<L>/fitted_per_seed/by_group/<g>/derived_interval_G/low` | sig9 | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/upper_12sig` | `levels/<L>/fitted_per_seed/by_group/<g>/derived_interval_G/high` | sig9 | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/t_quantile_15sig` | `levels/<L>/fitted_per_seed/by_group/<g>/derived_interval_G/t_quantile_0.975_31` | sig9 | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/sd_squared` | `levels/<L>/fitted_per_seed/by_group/<g>/derived_interval_G/sd` | sqrt_then_sig9 | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/mean` | `levels/<L>/derived_intervals/<g>/mean_rational` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/n` | `levels/<L>/derived_intervals/<g>/n` | exact | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/mean_12sig` | `levels/<L>/derived_intervals/<g>/mean` | sig9 | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/lower_12sig` | `levels/<L>/derived_intervals/<g>/low` | sig9 | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/upper_12sig` | `levels/<L>/derived_intervals/<g>/high` | sig9 | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/t_quantile_15sig` | `levels/<L>/derived_intervals/<g>/t_quantile_0.975_31` | sig9 | 20 |
| `levels/<L>/rules/fitted/<g>/derived_interval_G/sd_squared` | `levels/<L>/derived_intervals/<g>/sd` | sqrt_then_sig9 | 20 |
| `levels/<L>/checks/cells_expected` | `checks/cells_per_level/weak` | exact | 1 |
| `levels/<L>/checks/cells_expected` | `checks/cells_per_level/current` | exact | 1 |
| `levels/<L>/checks/cells_expected` | `checks/cells_per_level/strong` | exact | 1 |
| `levels/<L>/checks/cells_expected` | `checks/cells_per_level/disclosure` | exact | 1 |
| `levels/<L>/checks/mixture_ordering_all/G_full` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/G` | exact | 5 |
| `levels/<L>/checks/mixture_ordering_all/G_obs` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/G` | exact | 5 |
| `levels/<L>/checks/mixture_ordering_all/G_fit_mean` | `levels/<L>/rules/fitted/groups/<g>/G` | exact | 5 |
| `levels/<L>/checks/mixture_ordering_all/G_full_ge_G_obs` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/G + levels/<L>/rules/<R∈{full,observable}>/groups/<g>/G` | boolean_recomputed | 5 |
| `levels/<L>/checks/mixture_ordering_all/G_obs_ge_max0_G_fit` | `levels/<L>/rules/<R∈{full,observable}>/groups/<g>/G + levels/<L>/rules/fitted/groups/<g>/G` | boolean_recomputed | 5 |
| `checks/cells_per_level` | `checks/cells_per_level/current` | exact | 1 |
| `checks/total_mass` | `checks/total_probability_mass` | exact | 1 |
| `checks/group_masses/<g>` | `checks/group_masses/<g>` | exact | 4 |
| `checks/h3_toy/average_world_wise_maxima` | `checks/H3_toy/average_of_worldwise_maxima_G_full` | exact | 1 |
| `checks/h3_toy/maximum_after_pooling` | `checks/H3_toy/maximise_after_pooling_G_obs` | exact | 1 |
| `checks/input_checks/fits` | `checks/fits_verified` | exact | 1 |
| `checks/input_checks/fit_digests_verified` | `checks/fit_digests_verified` | exact | 1 |
| `checks/input_checks/predictions_verified` | `checks/recommendations/lines_verified` | exact | 1 |
| `checks/n_seeds` | `levels/<L>/fitted_per_seed/n` | exact | 1 |

## Header (verbatim)

```json
{
 "key_map": "paperc_repro_v1 KEY_MAP v2",
 "written_by": "Coordinator, 19 Dec 2026, from keys and definitions only (no Local outputs exist; reference values not used to choose the map)",
 "spec": {
  "path": "reports/20261219-c-repro-stage/SPEC.md (coord/coordinator)",
  "sha256": "6dc80eef6ce2c537eb604a9592037b0667c590b2695f585fa8bb686022b9d04f"
 },
 "local": {
  "branch": "local-20261219-73-paperc-independent-reproduction",
  "commit": "2e916b4eb65b140f416ee8fc8f373808ed7e918f",
  "schema_path": "reports/20261219-73-output-schema.json",
  "schema_sha256": "e3668ce2b7b23cf2b324ae541ebcfdbb09a21b172a84406032b46cc10eda855d",
  "code_sha256": "3cd9653103af6356746ed9640ce8187835123f88fd1a4a293c12d0a27a429132"
 },
 "reference": {
  "branch": "coord/compute",
  "commit": "cd0a61fca4420f83c1176d4094c4efedfce8eaa1",
  "path": "reports/20261219-69-addendum-7-reference-v3/reference_outputs_v3.json",
  "sha256": "f63dbb305a3e1ce9006678ea4ccc5e21f9c808d5b334217f98361b41797148cd",
  "script_sha256": "d7fbf5c582f48da0def82e9847234da5662b747396c93a1c5faa325ace96fe4d"
 },
 "supersedes": {
  "KEY_MAP_v1_sha256": "94701706b62a1617bc1165e7b3da9019c59c8fae0b86cb646f54136c79737788",
  "reference_v2_sha256": "d272ce3d4469125264d8b04e6bfd638965f478b0fbddb77b7d5cd1a77ab75868",
  "reason": "Science REVISE 20261219-c-repro-stage items 2 and 3"
 },
 "paths": "'/'-separated JSON keys from the document root. In Local paths, 'per_seed_counts/[s]/<cat>' means the 32-element sequence over seeds s = 0..31 of that key; in reference paths an array of 32 values.",
 "comparators": {
  "exact": "both values parsed as exact Fractions (Local integer, 'p/q' or integer-valued string; reference 'p/q' or integer) and equal",
  "exact_sum": "sum of the listed Local values equals the reference value exactly",
  "exact_difference": "first listed Local value minus the second equals the reference value exactly",
  "exact_sum_reference": "Local value equals the sum of the listed reference values exactly",
  "exact_elementwise_32 / exact_sum_elementwise_32 / exact_difference_elementwise_32": "the same rule applied to each of the 32 seeds in order; both sides must have exactly 32 elements",
  "sig9": "both decimal strings rounded half-even to 9 significant digits are equal (SPEC \u00a75 for derived intervals)",
  "sqrt_then_sig9": "sqrt of the Local exact sd_squared and the reference sd, each rounded to 9 significant digits, are equal",
  "ratio_or_undefined": "if the denominator gain (exact, from the compared fields on each side) is <= 0, both sides must be the string 'undefined'; otherwise both must be rationals and exactly equal (the reference and Local denominators are themselves compared exactly elsewhere)",
  "exact_variance_recomputed_local / exact_variance_recomputed_reference": "the exact rational sample variance with divisor 31 of the 32 ordered per-seed G values on that side, computed before any decimal rounding, equals that side's stored sd_squared; the two sides' sd_squared are also compared exactly",
  "boolean_recomputed": "the Local boolean equals the stated inequality evaluated exactly on the compared reference gains (which are compared exactly to Local's)",
  "label": "string equality after the listed equivalences (Local 'disclosure' = reference 'reveal_profile_t'); rationals compared exactly"
 },
 "category_definitions_checked": "Both codes use the discard-on-zero immediate rule (keep iff m > 0), signed gain (a - b)\u00b7q_t, beneficial z > 0, harmful z < 0, neutral switch z = 0, missed = agreement with (1[q_t>0] - b)\u00b7q_t > 0, immediate tie m = 0, terminal tie q_t = 0, cancellation cells C_t = 0. Reference 'switch' = Local switch_to_keep + switch_to_discard; reference 'other_agree' = Local agreement - missed. Ties do not depend on the cue, so the reference count-share tie mass equals the probability mass.",
 "failure_rule": "Any entry whose path is missing on either side, whose type cannot be parsed, or whose values differ fails the comparison (SPEC v2 \u00a77.5). Every entry is evaluated and every result published; no exclusion.",
 "local_fields_not_compared": {
  "reason": "outside the SPEC v2 \u00a77.3 compared set or duplicates; published with the outputs, not compared",
  "fields": [
   "weights/*",
   "spec_sha256",
   "schema",
   "inputs/*",
   "checks/t_quantile_975_15sig (compared via each derived interval)",
   "checks/input_checks/* other than fits, fit_digests_verified, predictions_verified",
   "levels/*/rules/*/*/{counts,mass}/{switch_to_keep,switch_to_discard} individually (compared as their sum)",
   "levels/*/rules/*/*/{counts,mass}/{beneficial_to_keep,beneficial_to_discard,harmful_to_keep,harmful_to_discard,neutral_to_keep,neutral_to_discard,reversal}",
   "levels/*/rules/fitted/*/{counts_sum,mass_sum,count_total_sum,mass_total_sum,per_seed_count_total duplicates}",
   "levels/*/rules/fitted/*/per_seed_counts/[s]/<direction-split categories, reversal>",
   "levels/*/checks/* other than cells_expected and mixture_ordering_all (Local internal consistency checks)"
  ]
 },
 "reference_fields_not_compared": {
  "reason": "metadata, float legacy copies, or duplicates of compared fields",
  "fields": [
   "task, note, sources, supersedes, completion, field_mapping, missing_spec_fields, reference_version, observable_rule, spec, schema",
   "cancellation_worlds/* (cell list metadata)",
   "levels/*/extra_stored_fields/*",
   "levels/*/fitted_per_seed/{B,G_fit,H,M,mean,learner_uncertainty_as_stored,derived_intervals_by_group,seed_indices}",
   "levels/*/rules/*/groups/*/{G_full,G_full_minus_G,H_plus_M,loss_source_fields,identities/mass_sum_check}",
   "levels/*/rules/*/groups/*/ties/{loss_accounting_tie_counts,tie_fields/rule_switch_mass,tie_fields/tie_rule}",
   "levels/*/rules/*/groups/*/cancellations/* other than raw_count, switch_count, switch_mass, agree_mass",
   "levels/*/fitted_per_seed/by_group/*/counts/{immediate_ties,terminal_ties} beyond those mapped; levels/*/checks/*; checks/* other than those mapped"
  ]
 },
 "n_entries": 2602
}
```
