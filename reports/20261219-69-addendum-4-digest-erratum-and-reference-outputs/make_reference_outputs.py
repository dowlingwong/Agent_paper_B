#!/usr/bin/env python3
"""compute/20261219-69 addendum 4: build reference_outputs.json (schema
paperc_repro_v1) by mapping existing result fields only.

This script performs no scientific computation: every value is copied from the
published results_69_add3.json and results_67_add1.json files after their
SHA-256 checks.  It states the missing SPEC fields explicitly instead of
computing them.
"""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path

STATE = Path(os.environ["PAPERB_COMPUTE_STATE"])
VERIFY = STATE / "work-rbc-69-add4-verify"
OUT = STATE / "work-rbc-69-add4"
P69 = VERIFY / "reports_20261219-69-addendum-3-signal-reliability-design/results_69_add3.json"
P67 = VERIFY / "reports_20261219-67-addendum-1-science-revise/results_67_add1.json"
H69 = "b5d610944c6022031bb0f8e49f4ce58ad0e50f38f437d0325567af3953367ac3"
H67 = "0a71752018c4ac5ea7cde153396aeafa5069835dfcdcea0931381b20496d8b85"
C69 = "4be2b285d8bdebba630ef3f05ad1eabc82ecb00a"
C67 = "bcb77d28c9f309046dacc70a3740bd62bc26b464"
LEVEL_ORDER = ["none", "weak", "current", "strong", "disclosure"]
RULES = ["full", "observable", "fitted"]
GROUPS = ["all", "single", "opposing", "null"]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ratio_or_undefined(v):
    # results_69_add3 stores None when the denominator <= 0; SPEC asks the
    # string "undefined" without changing the value.
    return "undefined" if v is None else v


def main() -> None:
    assert sha(P69) == H69, "results_69_add3.json hash mismatch"
    assert sha(P67) == H67, "results_67_add1.json hash mismatch"
    d69 = json.loads(P69.read_text())
    d67 = json.loads(P67.read_text())
    levels_by_name = {lv["level"]: lv for lv in d69["levels"]}
    assert set(levels_by_name) == set(LEVEL_ORDER)

    out = {
        "schema": "paperc_repro_v1",
        "task": "compute/20261219-69 addendum 4",
        "note": "Reference outputs mapped from existing result files only; "
                "no value was recomputed. Exact rationals are p/q strings; "
                "undefined ratios are the string 'undefined'.",
        "sources": {
            "main": "66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91",
            "results_69_add3.json": {
                "commit": C69,
                "path": "reports/20261219-69-addendum-3-signal-reliability-design/results_69_add3.json",
                "sha256": H69,
            },
            "results_67_add1.json": {
                "commit": C67,
                "path": "reports/20261219-67-addendum-1-science-revise/results_67_add1.json",
                "sha256": H67,
            },
        },
        "levels": {},
        "checks": {},
        "observable_rule": {
            "verdict": "exactly SPEC §3",
            "source": "design_69_add3.py",
            "sha256": "e60b7d46dfe2c0bb4da0daeb91d00887cbd4c6cbd274dd1e5781e99c48de1144",
            "rule": "observable keeps iff E[q_t | x] > 0, where the expectation "
                    "averages over all 37 worlds with weights proportional to "
                    "(1/37)*P_t(x) (cue likelihoods), at the same budget and "
                    "margin; no hidden t, profile or group enters.",
            "code_path": [
                "posterior_for_rho(rho): weights[ti][xi] = dist_rho(t_ti, rho)[xi] = P_t(x), "
                "Z = sum_{ti=0..36} weights[ti][xi], post[ti] = weights[ti][xi] / Z "
                "(uniform 1/37 prior cancels).",
                "ec = sum_{ti=0..36} post[ti] * C[ti][bi] = E[C_t | x] at the same budget; "
                "q_t = m + C_t so E[q_t | x] = m + ec.",
                "boundary_k(ec) counts margins m in reversed MARGINS with m + ec > 0 and "
                "margin_summary selects keep iff m + threshold > 0 strictly (discard on zero). "
                "MARGINS = tuple(F(j,192) for j in range(-8,9)), ascending.",
                "No profile/group identifier enters the posterior or action: tgroups is used "
                "only after the action for the group breakdown; the loop covers all 37 worlds.",
                "Disclosure branch sets observable = full_stats because SPEC §3 gives the "
                "profile t to the oracle/observable rule there.",
            ],
            "bounds": {
                "all_37_worlds_in_posterior": True,
                "uses_cue_likelihood_only": True,
                "no_hidden_t_in_action": True,
                "discard_on_zero_strict_gt": True,
            },
        },
        "field_mapping": {
            "level.rho": "results_69_add3.json levels[L].rho",
            "rules[rule].groups[group].G": "levels[L].loss_<rule>.<group>.G_gain",
            "rules[rule].groups[group].B": "levels[L].loss_<rule>.<group>.B_gain",
            "rules[rule].groups[group].H": "levels[L].loss_<rule>.<group>.H_gain",
            "rules[rule].groups[group].M": "levels[L].loss_<rule>.<group>.M_gain",
            "counts.B": "loss.<group>.B_count",
            "counts.H": "loss.<group>.H_count",
            "counts.M": "loss.<group>.missed_count",
            "counts.neutral": "loss.<group>.neutral_count",
            "counts.other_agree": "loss.<group>.other_agree_count",
            "counts.agree": "loss.<group>.agree_count",
            "counts.switch": "loss.<group>.switch_count",
            "counts.raw": "loss.<group>.raw_count",
            "mass.B": "loss.<group>.B_mass",
            "mass.H": "loss.<group>.H_mass",
            "mass.M": "loss.<group>.missed_mass",
            "mass.neutral": "loss.<group>.neutral_mass",
            "mass.other_agree": "loss.<group>.other_agree_mass",
            "mass.agree": "loss.<group>.agree_mass",
            "mass.switch": "loss.<group>.switch_mass",
            "G_full": "loss.<group>.G_full_gain",
            "G_full_minus_G": "loss.<group>.G_full_minus_G",
            "H_plus_M": "loss.<group>.H_plus_M",
            "identities.G_eq_B_minus_H": "loss.<group>.identity_G_eq_B_minus_H",
            "identities.G_full_minus_G_eq_H_plus_M": "loss.<group>.identity_Gfull_minus_G_eq_H_plus_M",
            "identities.mass_sum_check": "loss.<group>.mass_sum_check",
            "ratios.G_obs_over_G_full": "levels[L].ratios.G_obs_G_full",
            "ratios.G_fit_over_G_full": "levels[L].ratios.G_fit_G_full",
            "ratios.G_fit_over_G_obs": "levels[L].ratios.G_fit_G_obs (null -> 'undefined')",
            "fitted_per_seed.G_fit": "levels[L].learner_uncertainty.per_seed_G_fit",
            "fitted_per_seed.B": "levels[L].learner_uncertainty.per_seed_B",
            "fitted_per_seed.H": "levels[L].learner_uncertainty.per_seed_H",
            "fitted_per_seed.M": "levels[L].learner_uncertainty.per_seed_M",
            "fitted_per_seed.mean": "levels[L].learner_uncertainty.{G_fit,B,H,M}.mean",
            "fitted_per_seed.stats": "levels[L].learner_uncertainty (as stored)",
            "cancellations (current only)": "results_67_add1.json loss_accounting.<rule>.<group>.cancellation; loss_accounting.cancellation_worlds",
            "ties (current only)": "results_67_add1.json ties.<rule>.<group>; loss_accounting.<rule>.<group>.immediate_tie_count/terminal_tie_count where present",
            "checks.cells_per_level": "levels[L].loss_full.all.raw_count",
            "checks.total_probability_mass/group_masses": "results_67_add1.json provenance.weighted_coverage",
            "checks.fit_digests_verified/recommendations": "results_67_add1.json provenance.prediction_verification",
            "checks.H3_toy": "results_67_add1.json h3_detail.average_of_worldwise_maxima_G_full / maximise_after_pooling_G_obs",
            "checks.results_69_add3_checks": "results_69_add3.json checks",
        },
        "missing_spec_fields": [
            {
                "field": "ties per level/rule/group",
                "levels": ["none", "weak", "strong", "disclosure"],
                "status": "missing in results_69_add3.json",
                "detail": "Explicit immediate (m=0) and terminal (q_t=0) tie counts/masses are not stored in results_69_add3.json. They are stored for the current level only in results_67_add1.json ties and loss_accounting.*.immediate_tie_count/terminal_tie_count. Neutral switch counts/masses (z=0 switches) are present at every level.",
            },
            {
                "field": "cancellations (C_t=0 cells) per level/rule/group",
                "levels": ["none", "weak", "strong", "disclosure"],
                "status": "missing in results_69_add3.json",
                "detail": "A per-rule/group cancellation sub-breakdown (counts/mass) exists only at the current level in results_67_add1.json loss_accounting.<rule>.<group>.cancellation, with loss_accounting.cancellation_worlds listing the 40 C=0 profile-budget cells. groups.<group>.observable.cancellation_switch is null for every level in results_69_add3.json. Not recomputed here.",
            },
            {
                "field": "fitted per-seed values by group",
                "levels": ["all", "single", "opposing", "null"],
                "status": "missing in results_69_add3.json",
                "detail": "Per-seed G_fit/B/H/M exist for the mixture ('all') only in learner_uncertainty.per_seed_{G_fit,B,H,M}; per-group fitted values are 32-seed averages, not per-seed vectors. Per-seed per-group values were not computed.",
            },
            {
                "field": "fitted counts as integer per rule/group",
                "levels": ["all levels"],
                "status": "partial: 32-seed averaged fractional counts in results_69_add3.json",
                "detail": "loss_fitted.*_count fields are averages over the 32 released training seeds (fractional rationals), not per-seed integer counts. Per-seed grouped count vectors are not stored and were not recomputed.",
            },
            {
                "field": "derived interval with t_{0.975,31} to 15 significant digits and 12-significant-digit reporting",
                "levels": ["all levels"],
                "status": "partial: existing stored fields use multiplier 2.04 and floating values",
                "detail": "results_69_add3.json learner_uncertainty stores n, exact rational mean/variance, float sd, half_width, low, high, min, max, signs and a scalar multiplier 2.04 (not an explicit 15-significant-digit t quantile). The interval is not recomputed here; values are reported as stored.",
            },
            {
                "field": "128 fit digests verified and 272,000 recommendations matching predictions.jsonl per level",
                "levels": ["all levels"],
                "status": "not per-level in results_69_add3.json",
                "detail": "Stored only as current-law provenance in results_67_add1.json provenance.prediction_verification (fit_digests_verified=128, expected=272000, lines_verified=272000, mismatches=0). No per-level recommendation-digest verification was computed in -69 and none is recomputed here.",
            },
            {
                "field": "total mass 1 and group masses per level",
                "levels": ["all levels"],
                "status": "not stored per level in results_69_add3.json",
                "detail": "loss.<group>.mass_sum_check is stored per rule/group (all 0/1); total_probability_mass=1/1 and group masses all=1/1, single=12/37, opposing=24/37, null=1/37 are stored in results_67_add1.json provenance.weighted_coverage.",
            },
            {
                "field": "explicit cells_per_level check field",
                "levels": ["all levels"],
                "status": "mapped from existing raw_count; no dedicated check key",
                "detail": "results_69_add3.json checks has no cells_per_level key; each level's raw_count under every rule/group is 314500/1, mapped here as cells_per_level.",
            },
            {
                "field": "H3 toy per level",
                "levels": ["all levels"],
                "status": "single stored H3 toy check (not per level)",
                "detail": "results_67_add1.json h3_detail stores average_of_worldwise_maxima_G_full=7/60 and maximise_after_pooling_G_obs=0/1; results_69_add3.json has no per-level H3 field.",
            },
        ],
    }

    # cancellation and tie maps from results_67_add1 (current level only)
    canc = {}
    ties = {}
    tie_loss_fields = {}
    for rule in RULES:
        canc[rule] = {}
        ties[rule] = {}
        tie_loss_fields[rule] = {}
        for g in GROUPS:
            lg = d67["loss_accounting"][rule][g]
            canc[rule][g] = lg.get("cancellation")
            ties[rule][g] = d67["ties"][rule][g]
            present = {k: lg[k] for k in ("immediate_tie_count", "terminal_tie_count") if k in lg}
            tie_loss_fields[rule][g] = present

    missing_for_noncurrent = [
        "ties per rule/group not stored for this level in results_69_add3.json",
        "cancellation (C_t=0) per rule/group not stored for this level in results_69_add3.json",
        "per-seed per-group fitted values not stored (only overall per-seed vectors and 32-seed group averages)",
    ]

    for name in LEVEL_ORDER:
        lv = levels_by_name[name]
        rules_out = {}
        for rule in RULES:
            groups_out = {}
            src = lv["loss_" + rule]
            for g in GROUPS:
                loss = src[g]
                groups_out[g] = {
                    "G": loss["G_gain"],
                    "B": loss["B_gain"],
                    "H": loss["H_gain"],
                    "M": loss["M_gain"],
                    "counts": {
                        "B": loss["B_count"],
                        "H": loss["H_count"],
                        "M": loss["missed_count"],
                        "neutral": loss["neutral_count"],
                        "other_agree": loss["other_agree_count"],
                        "agree": loss["agree_count"],
                        "switch": loss["switch_count"],
                        "raw": loss["raw_count"],
                    },
                    "mass": {
                        "B": loss["B_mass"],
                        "H": loss["H_mass"],
                        "M": loss["missed_mass"],
                        "neutral": loss["neutral_mass"],
                        "other_agree": loss["other_agree_mass"],
                        "agree": loss["agree_mass"],
                        "switch": loss["switch_mass"],
                    },
                    "G_full": loss["G_full_gain"],
                    "G_full_minus_G": loss["G_full_minus_G"],
                    "H_plus_M": loss["H_plus_M"],
                    "identities": {
                        "G_eq_B_minus_H": loss["identity_G_eq_B_minus_H"],
                        "G_full_minus_G_eq_H_plus_M": loss["identity_Gfull_minus_G_eq_H_plus_M"],
                        "mass_sum_check": loss["mass_sum_check"],
                    },
                    "cancellations": canc[rule][g] if name == "current" else None,
                    "ties": (
                        {"tie_fields": ties[rule][g],
                         "loss_accounting_tie_counts": tie_loss_fields[rule][g]}
                        if name == "current" else None
                    ),
                    "loss_source_fields": loss,
                }
            rules_out[rule] = {"groups": groups_out}

        lu = lv["learner_uncertainty"]
        lv_out = {
            "rho": lv["rho"] if lv["rho"] is not None else "reveal_profile_t",
            "rules": rules_out,
            "ratios": {
                "G_obs_over_G_full": ratio_or_undefined(lv["ratios"]["G_obs_G_full"]),
                "G_fit_over_G_full": ratio_or_undefined(lv["ratios"]["G_fit_G_full"]),
                "G_fit_over_G_obs": ratio_or_undefined(lv["ratios"]["G_fit_G_obs"]),
            },
            "fitted_per_seed": {
                "n": lu["n"],
                "seed_indices": lu["seed_indices"],
                "G_fit": lu["per_seed_G_fit"],
                "B": lu["per_seed_B"],
                "H": lu["per_seed_H"],
                "M": lu["per_seed_M"],
                "mean": {
                    "G_fit": lu["G_fit"]["mean"],
                    "B": lu["B"]["mean"],
                    "H": lu["H"]["mean"],
                    "M": lu["M"]["mean"],
                },
                "learner_uncertainty_as_stored": lu,
            },
            "checks": {
                "cells_per_level": lv["loss_full"]["all"]["raw_count"],
                "cells_per_level_source": "levels[L].loss_full.all.raw_count (no dedicated check field in results_69_add3.json)",
                "identities_all_zero_at_level": d69["checks"]["identities_all_zero"],
            },
            "extra_stored_fields": {
                "G_full": lv["G_full"],
                "G_obs": lv["G_obs"],
                "G_fit": lv["G_fit"],
                "G_obs_float": lv["G_obs_float"],
                "G_fit_float": lv["G_fit_float"],
                "cpu_s": lv["cpu_s"],
                "pilot_one_profile_cpu_s": lv["pilot_one_profile_cpu_s"],
                "learner_label": lv["learner_label"],
                "groups": lv["groups"],
            },
            "missing_spec_fields": (
                missing_for_noncurrent if name != "current"
                else ["per-seed per-group fitted values not stored (only overall per-seed vectors and 32-seed group averages)"] + [
                    "ties and cancellations are populated here from results_67_add1.json (current level), not from results_69_add3.json",
                    "derived interval with exact 15-significant-digit t quantile and 12-significant-digit reporting is stored only with multiplier 2.04 as floats; not recomputed",
                ]
            ),
        }
        if name == "current":
            lv_out["cancellation_worlds"] = d67["loss_accounting"]["cancellation_worlds"]
        out["levels"][name] = lv_out

    prov = d67["provenance"]
    out["checks"] = {
        "cells_per_level": {
            name: levels_by_name[name]["loss_full"]["all"]["raw_count"]
            for name in LEVEL_ORDER
        },
        "cells_per_level_source": "mapped from levels[L].loss_full.all.raw_count (314500/1 at every level and rule/group)",
        "total_probability_mass": prov["weighted_coverage"]["total_probability_mass"],
        "group_masses": prov["weighted_coverage"]["group_mass"],
        "fit_digests_verified": prov["prediction_verification"]["fit_digests_verified"],
        "fits_verified": prov["prediction_verification"]["fits_verified"],
        "recommendations": {
            "expected": prov["prediction_verification"]["expected"],
            "lines_verified": prov["prediction_verification"]["lines_verified"],
            "mismatches": prov["prediction_verification"]["mismatches"],
            "lock_sha256": prov["prediction_verification"]["lock_sha256"],
            "lock_manifest_matches": prov["prediction_verification"]["lock_manifest_matches"],
        },
        "identities_all_zero": d69["checks"]["identities_all_zero"],
        "H3_toy": {
            "average_of_worldwise_maxima_G_full": d67["h3_detail"]["average_of_worldwise_maxima_G_full"],
            "maximise_after_pooling_G_obs": d67["h3_detail"]["maximise_after_pooling_G_obs"],
            "instance": d67["h3_detail"]["instance"],
        },
        "results_69_add3_checks": d69["checks"],
        "source": "current-law checks from results_67_add1.json provenance/h3_detail; level results checks from results_69_add3.json",
    }

    (OUT / "reference_outputs.json").write_text(json.dumps(out, indent=1, sort_keys=False) + "\n")
    print(json.dumps({
        "reference_outputs_sha256": sha(OUT / "reference_outputs.json"),
        "levels": LEVEL_ORDER,
        "rules": RULES,
        "groups": GROUPS,
        "missing_spec_fields": len(out["missing_spec_fields"]),
    }, indent=1))


if __name__ == "__main__":
    main()
