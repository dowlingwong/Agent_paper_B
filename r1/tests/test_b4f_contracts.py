"""Tier-2 tests for §4F Local-owned execution contracts (local/20261219-74 add. 5)."""
from __future__ import annotations

import copy
import hashlib
import pytest

from r1.c3 import b4f_contracts as C
from r1.c3 import b4f_roster as R

CONSTANTS_REL = "docs/r1/reports/d3_g2_20261127/d3_constants.json"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _refits():
    digest = "a" * 64
    config = lambda lr, name, selector, criterion: {
        "name": name, "selector": selector, "learning_rate": lr,
        "criterion": criterion, "base_model": "kev-4b-base-frozen",
        "recipe": {"family": "kev-4b-direct-sft", "frozen": "l1-m1-recipe"},
        "selection_record": {"path": "reports/20261217-l1-m1-reading/RECORD.md", "sha256": digest},
        "locked": True,
    }
    return {
        "schema": R.LOCKED_REFITS_SCHEMA,
        "configs": {
            "K": config(1e-4, "Kev-Decision", "Kev-Decision", "one_step_utility_at_price_0.1"),
            "P": config(3e-5, "Kev-Pred", "Kev-Pred", "mean_rps"),
        },
        "lineage": {
            "source_only": True,
            "source_groups": ["sweep2-dev-sft-roots", "sweep2-dev-calibration-roots"],
            "excluded_groups": ["4a-pilot-starts", "4a-confirmation-starts", "4f-starts-audits"],
            "evaluation_inputs_excluded": ["c1-test", "gate-test", "confirmation-audits"],
            "target_groups": ["4f-starts-audits"],
            "overlap_count": 0,
        },
    }


def _arm_pins(k_sha="1" * 64, p_sha="2" * 64):
    return {
        "K": {"name": "Kev-Decision", "selector": "Kev-Decision", "learning_rate": 1e-4,
              "model": {"path": "/tmp/kev_decision.json", "sha256": k_sha}},
        "P": {"name": "Kev-Pred", "selector": "Kev-Pred", "learning_rate": 3e-5,
              "model": {"path": "/tmp/kev_pred.json", "sha256": p_sha}},
        "L": {"name": "fitted LADDER", "selector": "fitted LADDER",
              "constants": {"path": CONSTANTS_REL, "sha256": R.LADDER_CONSTANTS_SHA256},
              "rule": R.LADDER_RULE},
        "X": {"name": "History-only", "selector": "History-only",
              "model": {"path": "/tmp/x_model.json", "sha256": R.X_MODEL_SHA256},
              "rule": R.X_RULE},
    }


def _sources():
    return [
        {"family": "4a_pilot", "name": "a4_pilot_roster", "commit": "1" * 40,
         "path": "r1/c3/a4_seed_roster.py", "sha256": "a" * 64, "entries": 56},
        {"family": "4a_confirmation", "name": "a4_confirmation",
         "commit": "2" * 40, "path": "r1/c3/a4_confirmation_roster.py",
         "sha256": "b" * 64, "entries": 427},
        {"family": "d3", "name": "d3_registry", "commit": "3" * 40,
         "path": "r1/c3/d3_analysis.py", "sha256": "c" * 64},
        {"family": "d3c", "name": "d3c_registry", "commit": "4" * 40,
         "path": "paperC/seeds/registry_v1.json", "sha256": "d" * 64},
        {"family": "prior_development", "name": "l1_m1_development",
         "commit": "5" * 40, "path": "docs/r1/proposals/PAPER_B_ICML_EVIDENCE_HANDOFF_20261216.md",
         "sha256": "e" * 64},
    ]


def test_registry_inventory_digest():
    inv = C.registry_inventory()
    assert inv["count"] == 110
    assert inv["sha256"] == C.PUBLISHED_REGISTRY_INVENTORY_SHA256
    assert "D3 declared audit" in inv["names"]


def test_excluded_source_manifest_requires_every_family_and_digest_formats():
    good = C.validate_excluded_sources(_sources())
    assert good["digest_only"] is True
    assert good["families"] == sorted(C.REQUIRED_EXPOSURE_FAMILIES)
    assert len(good["manifest_sha256"]) == 64
    missing = [s for s in _sources() if s["family"] != "d3c"]
    with pytest.raises(C.ContractError):
        C.validate_excluded_sources(missing)
    bad_commit = copy.deepcopy(_sources())
    bad_commit[0]["commit"] = "short"
    with pytest.raises(C.ContractError):
        C.validate_excluded_sources(bad_commit)
    bad_sha = copy.deepcopy(_sources())
    bad_sha[0]["sha256"] = "xyz"
    with pytest.raises(C.ContractError):
        C.validate_excluded_sources(bad_sha)
    sealed = copy.deepcopy(_sources())
    sealed[0]["path"] = "docs/sealed/test_labels.json"
    with pytest.raises(C.ContractError):
        C.validate_excluded_sources(sealed)
    dup = _sources() + [copy.deepcopy(_sources()[0])]
    with pytest.raises(C.ContractError):
        C.validate_excluded_sources(dup)


def test_actual_exposure_and_configuration_disjointness_at_n364():
    stage = R.build_stage_roster()
    configs = {row["campaign_id"]: _sha("cfg:" + row["campaign_id"])
               for row in stage["starts"]}
    exposures = {row["campaign_id"]: ["exp:" + row["campaign_id"]]
                 for row in stage["starts"]}
    report = C.check_actual_exposure_disjointness(
        stage, configs, exposures, excluded_sources=_sources(),
        excluded_config_hashes=[_sha("excluded-config")],
        excluded_exposures=["prior-development-exposure"])
    assert report["verdict"] == "PASS"
    assert report["registry_inventory"]["count"] == 110
    assert report["protected_read"] is False
    assert report["sources_checked_by_digest_only"] is True
    assert report["configuration_exposure"]["unique_configurations"] == 364
    cid0 = stage["starts"][0]["campaign_id"]
    with pytest.raises(R.RosterError):
        C.check_actual_exposure_disjointness(
            stage, configs, exposures, excluded_sources=_sources(),
            excluded_config_hashes=[configs[cid0]])
    with pytest.raises(R.RosterError):
        C.check_actual_exposure_disjointness(
            stage, configs, exposures={cid0: ["prior-development-exposure"]},
            excluded_sources=_sources(), excluded_exposures=["prior-development-exposure"])


def test_source_only_refit_inputs_and_recipe_binding():
    refits = _refits()
    recipe_sha = R.validate_locked_refits(refits)["configs"]["K"]["recipe_sha256"]
    inputs = [{"name": "l1-dev-fold-0", "commit": "6" * 40,
               "path": "reports/20261217-l1-m1-reading/RECORD.md",
               "sha256": "f" * 64, "split": "l1_development"}]
    manifest = {arm: {"recipe_sha256": recipe_sha, "inputs": copy.deepcopy(inputs),
                      "excluded_groups": ["test", "gate", "4a-confirmation"]}
                for arm in ("K", "P")}
    bound = C.bind_source_only_refit_inputs(refits, manifest)
    assert bound["verdict"] == "PASS" and bound["source_only"] is True
    assert bound["inputs_count"] == 1 and len(bound["inputs_sha256"]) == 64
    bad = copy.deepcopy(manifest)
    bad["K"]["recipe_sha256"] = "0" * 64
    with pytest.raises(R.RosterError):
        C.bind_source_only_refit_inputs(refits, bad)
    bad = copy.deepcopy(manifest)
    bad["P"]["inputs"] = []
    with pytest.raises(C.ContractError):
        C.bind_source_only_refit_inputs(refits, bad)
    bad = copy.deepcopy(manifest)
    bad["K"]["inputs"][0]["split"] = "test"
    with pytest.raises(C.ContractError):
        C.bind_source_only_refit_inputs(refits, bad)
    bad = copy.deepcopy(manifest)
    bad["K"]["excluded_groups"] = ["l1-dev-fold-0"]
    with pytest.raises(C.ContractError):
        C.bind_source_only_refit_inputs(refits, bad)


def test_x_information_restrictions():
    pins = _arm_pins()
    report = C.validate_x_information_restrictions(pins["X"])
    assert report["verdict"] == "PASS"
    assert report["restrictions"]["uses_current_edit"] is False
    bad = copy.deepcopy(pins["X"])
    bad["model"]["sha256"] = "9" * 64
    with pytest.raises(R.RosterError):
        C.validate_x_information_restrictions(bad)
    bad = copy.deepcopy(pins["X"])
    bad["rule"] = "uses_current_edit"
    with pytest.raises(R.RosterError):
        C.validate_x_information_restrictions(bad)
    restrictions = copy.deepcopy(C.X_INFORMATION_RESTRICTIONS)
    restrictions["uses_current_edit"] = True
    with pytest.raises(C.ContractError):
        C.validate_x_information_restrictions(pins["X"], restrictions)


def test_proposer_matching_and_arm_state_reset():
    roster_row = {"campaign_id": "digits_mlp__s11300001", "arm_order": ["P", "K", "X", "L"]}
    arms = {}
    for index, arm in enumerate(roster_row["arm_order"]):
        reset = {
            "state_id": f"fresh-state-{arm}", "cache_id": f"fresh-cache-{arm}",
            "fresh_service_state": True, "shared_conversation": False,
            "shared_cache": False,
        }
        if index == 0:
            reset["fresh_start"] = True
        else:
            reset["reset_before_arm"] = True
            reset["reset_after_previous_arm"] = True
        arms[arm] = {"proposer": copy.deepcopy(C.EXPECTED_PROPOSER_SETTINGS),
                     "state_reset": reset}
    manifest = {"proposer": copy.deepcopy(C.EXPECTED_PROPOSER_SETTINGS), "arms": arms}
    report = C.validate_proposer_and_state_reset(manifest, roster_row)
    assert report["verdict"] == "PASS" and report["arm_order"] == ["P", "K", "X", "L"]
    bad = copy.deepcopy(manifest)
    bad["proposer"]["thinking"] = True
    with pytest.raises(C.ContractError):
        C.validate_proposer_and_state_reset(bad, roster_row)
    bad = copy.deepcopy(manifest)
    bad["arms"]["K"]["state_reset"].pop("reset_before_arm")
    with pytest.raises(C.ContractError):
        C.validate_proposer_and_state_reset(bad, roster_row)
    bad = copy.deepcopy(manifest)
    bad["arms"]["K"]["state_reset"]["state_id"] = "fresh-state-P"
    with pytest.raises(C.ContractError):
        C.validate_proposer_and_state_reset(bad, roster_row)
    bad = copy.deepcopy(manifest)
    bad["arms"]["K"]["state_reset"]["shared_cache"] = True
    with pytest.raises(C.ContractError):
        C.validate_proposer_and_state_reset(bad, roster_row)
    bad = copy.deepcopy(manifest)
    bad["arms"]["K"]["proposer"]["llama_server_sha256"] = "0" * 64
    with pytest.raises(C.ContractError):
        C.validate_proposer_and_state_reset(bad, roster_row)


def test_policy_routing_table_and_digest_checked_load():
    pins = _arm_pins()
    table = C.policy_routing_table(pins)
    routes = table["routing"]
    assert set(routes) == set(R.ARMS)
    assert routes["K"]["channel"] == "kev_sidecar"
    assert routes["P"]["channel"] == "kev_sidecar"
    assert routes["K"]["deployed_model"]["sha256"] == "1" * 64
    assert routes["P"]["deployed_model"]["sha256"] == "2" * 64
    assert routes["L"]["channel"] == "local_ladder_rule"
    assert routes["L"]["deployed_constants"]["sha256"] == R.LADDER_CONSTANTS_SHA256
    assert routes["L"]["sidecar_required"] is False
    assert routes["X"]["channel"] == "history_only_model"
    assert routes["X"]["deployed_model"]["sha256"] == R.X_MODEL_SHA256
    assert routes["X"]["information_restrictions"]["uses_current_edit"] is False
    route = C.resolve_arm_policy("K", arm_pins=pins, refit_models={"K": "1" * 64})
    assert route["policy_id"] == "Kev-Decision"
    with pytest.raises(R.RosterError):
        C.resolve_arm_policy("P", arm_pins=pins, refit_models={"P": "9" * 64})
    bad_pins = _arm_pins(k_sha="3" * 64, p_sha="3" * 64)
    with pytest.raises(R.RosterError):
        C.policy_routing_table(bad_pins)


def test_fallback_rule_denominator_interval_and_endpoint_consequences():
    rule = C.B4FFallbackRule
    ok = rule.evaluate("digits_mlp__s11300001:K", sidecar_calls_attempted=100,
                       fallback_calls=1)
    assert ok["action"] == "continue" and ok["endpoint_status"] == "PRESENT"
    assert ok["fallback_share"] == 0.01 and ok["threshold"] == 0.01
    assert ok["counting_interval"] == "per_campaign"
    assert ok["denominator_definition"] == rule.DENOMINATOR
    stop = rule.evaluate("digits_mlp__s11300001:K", sidecar_calls_attempted=100,
                         fallback_calls=2)
    assert stop["action"] == "STOP" and stop["endpoint_status"] == "MISSING"
    assert stop["scored"] is False and stop["retry_allowed"] is False
    no_calls = rule.evaluate("digits_mlp__s11300001:L", sidecar_calls_attempted=0,
                             fallback_calls=0)
    assert no_calls["action"] == "continue" and no_calls["fallback_share"] == 0.0
    error = rule.evaluate("digits_mlp__s11300001:P", sidecar_calls_attempted=100,
                          fallback_calls=0, non_context_overflow_errors=1)
    assert error["action"] == "STOP" and error["endpoint_status"] == "MISSING"
    proposer = rule.evaluate("digits_mlp__s11300001:P", sidecar_calls_attempted=100,
                             fallback_calls=0, proposer_errors=1)
    assert proposer["action"] == "STOP"
    with pytest.raises(C.ContractError):
        rule.evaluate("x", sidecar_calls_attempted=1, fallback_calls=2)
    with pytest.raises(C.ContractError):
        rule.evaluate("x", sidecar_calls_attempted=-1, fallback_calls=0)


def test_shared_baseline_identity_separate_identity_and_scoring_only_join():
    stage = R.build_stage_roster()
    row = stage["starts"][0]
    identity = C.build_shared_baseline_identity(row)
    validated = C.validate_shared_baseline_identity(identity)
    assert validated["fits_per_start"] == 10
    assert validated["audit_seeds"] == row["audit_seeds"]
    assert validated["separate_start_identity"] == "b4f:baseline_shared:digits_mlp__s11300001"
    assert validated["separate_attempt_identity"] == \
        "b4f:baseline_shared:digits_mlp__s11300001__a00"
    assert identity["arm_campaign_output"] is False
    assert identity["search_readable"] is False and identity["refit_readable"] is False
    assert identity["audit_readable_by_arm"] is False
    # Compute launch-binding interface fields (B4FBaselineIdentity).
    assert identity["schema"] == "b4f_shared_baseline_identity/v1"
    assert identity["separate_start_identity"] and identity["separate_attempt_identity"]
    assert len(identity["sha256"]) == 64
    joined = C.join_baseline_for_scoring(identity, expected_sha256=identity["sha256"])
    assert joined["joined_at"] == "scoring_only"
    for consumer in ("search", "refit", "audit", "history"):
        with pytest.raises(C.ContractError):
            C.assert_not_baseline_key(identity["separate_start_identity"], consumer)
        with pytest.raises(C.ContractError):
            C.join_baseline_for_scoring(identity, consumer=consumer)
    C.assert_not_baseline_key(identity["separate_start_identity"], "scoring")
    C.assert_not_baseline_key("b4f:K:digits_mlp__s11300001", "search")
    with pytest.raises(C.ContractError):
        C.validate_shared_baseline_identity(identity, expected_sha256="0" * 64)
    bad = copy.deepcopy(identity)
    bad["sha256"] = "0" * 64
    with pytest.raises(C.ContractError):
        C.validate_shared_baseline_identity(bad)
    bad = copy.deepcopy(identity)
    bad["audit_seeds"][1] = bad["audit_seeds"][0]
    with pytest.raises(C.ContractError):
        C.validate_shared_baseline_identity(bad)
    bad = copy.deepcopy(identity)
    bad["search_readable"] = True
    with pytest.raises(C.ContractError):
        C.validate_shared_baseline_identity(bad)
    all_baselines = C.build_start_baseline_map(stage)
    assert len(all_baselines) == 364
    assert len({x["separate_start_identity"] for x in all_baselines.values()}) == 364
    assert len({x["sha256"] for x in all_baselines.values()}) == 364
