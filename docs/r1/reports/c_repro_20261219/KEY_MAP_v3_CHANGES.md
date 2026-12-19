# KEY_MAP v3 · changes from v2

Full file `reports/20261219-c-repro-stage/KEY_MAP_v3.json` (this commit), SHA-256 `aa63a9b4bedebd384311a761dc329cc8fe5b94f0e9ae75f825d539b4199a2b41`, 2623 entries. It is v2 (`6bf67f1b…`, kept; its summary `KEY_MAP_v2_SUMMARY.md` still describes the other 2,602 entries) plus the 21 entries below. A `must_hold` entry fails the reproduction if the inequality is false, even when both sides agree.

| Local path | Reference / gain paths | Comparator | Rule |
|---|---|---|---|
| `—` | `levels/none/rules/full/groups/all/G ; levels/none/rules/observable/groups/all/G` | must_hold | G_full >= G_obs, evaluated exactly on the compared gains (reference values; equal to Local by the exact comparisons) |
| `—` | `levels/none/rules/observable/groups/all/G ; levels/none/rules/fitted/groups/all/G` | must_hold | G_obs >= max(0, G_fit), evaluated exactly on the compared gains |
| `levels/none/checks/mixture_ordering_all/G_full_ge_G_obs` | `—` | must_be_true |  |
| `levels/none/checks/mixture_ordering_all/G_obs_ge_max0_G_fit` | `—` | must_be_true |  |
| `—` | `levels/weak/rules/full/groups/all/G ; levels/weak/rules/observable/groups/all/G` | must_hold | G_full >= G_obs, evaluated exactly on the compared gains (reference values; equal to Local by the exact comparisons) |
| `—` | `levels/weak/rules/observable/groups/all/G ; levels/weak/rules/fitted/groups/all/G` | must_hold | G_obs >= max(0, G_fit), evaluated exactly on the compared gains |
| `levels/weak/checks/mixture_ordering_all/G_full_ge_G_obs` | `—` | must_be_true |  |
| `levels/weak/checks/mixture_ordering_all/G_obs_ge_max0_G_fit` | `—` | must_be_true |  |
| `—` | `levels/current/rules/full/groups/all/G ; levels/current/rules/observable/groups/all/G` | must_hold | G_full >= G_obs, evaluated exactly on the compared gains (reference values; equal to Local by the exact comparisons) |
| `—` | `levels/current/rules/observable/groups/all/G ; levels/current/rules/fitted/groups/all/G` | must_hold | G_obs >= max(0, G_fit), evaluated exactly on the compared gains |
| `levels/current/checks/mixture_ordering_all/G_full_ge_G_obs` | `—` | must_be_true |  |
| `levels/current/checks/mixture_ordering_all/G_obs_ge_max0_G_fit` | `—` | must_be_true |  |
| `—` | `levels/strong/rules/full/groups/all/G ; levels/strong/rules/observable/groups/all/G` | must_hold | G_full >= G_obs, evaluated exactly on the compared gains (reference values; equal to Local by the exact comparisons) |
| `—` | `levels/strong/rules/observable/groups/all/G ; levels/strong/rules/fitted/groups/all/G` | must_hold | G_obs >= max(0, G_fit), evaluated exactly on the compared gains |
| `levels/strong/checks/mixture_ordering_all/G_full_ge_G_obs` | `—` | must_be_true |  |
| `levels/strong/checks/mixture_ordering_all/G_obs_ge_max0_G_fit` | `—` | must_be_true |  |
| `—` | `levels/disclosure/rules/full/groups/all/G ; levels/disclosure/rules/observable/groups/all/G` | must_hold | G_full >= G_obs, evaluated exactly on the compared gains (reference values; equal to Local by the exact comparisons) |
| `—` | `levels/disclosure/rules/observable/groups/all/G ; levels/disclosure/rules/fitted/groups/all/G` | must_hold | G_obs >= max(0, G_fit), evaluated exactly on the compared gains |
| `levels/disclosure/checks/mixture_ordering_all/G_full_ge_G_obs` | `—` | must_be_true |  |
| `levels/disclosure/checks/mixture_ordering_all/G_obs_ge_max0_G_fit` | `—` | must_be_true |  |
| `—` | `levels/none/rules/observable/groups/all/G ; levels/weak/rules/observable/groups/all/G ; levels/current/rules/observable/groups/all/G ; levels/strong/rules/observable/groups/all/G ; levels/disclosure/rules/observable/groups/all/G` | must_hold | G_obs nondecreasing in the order none <= weak <= current <= strong <= disclosure, evaluated exactly on the compared gains |

## Header (verbatim)

```json
{
 "key_map": "paperc_repro_v1 KEY_MAP v3",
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
  "KEY_MAP_v2_sha256": "6bf67f1be7b04b300b2f2080ccceec9f0ca6a14c4a4543cb5134f0ae439dca2b",
  "KEY_MAP_v1_sha256": "94701706b62a1617bc1165e7b3da9019c59c8fae0b86cb646f54136c79737788",
  "reference_v2_sha256": "d272ce3d4469125264d8b04e6bfd638965f478b0fbddb77b7d5cd1a77ab75868",
  "reason": "Science REVISE 20261219-c-repro-stage items 2-3 (v2) and 20261219-c-repro-stage-r2 item 2 (v3)"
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
  "must_hold": "the stated inequality, evaluated exactly on the compared gains, is true; a false value fails the reproduction even if both sides agree",
  "must_be_true": "the Local boolean is true",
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
 "n_entries": 2623
}
```
