"""§4F execution-contract bindings for Local -74 addendum 5 (tier 2).

Supplies the Local-owned contracts required by Science's §4F stage ruling:
* digest-only exposure/configuration disjointness against §4A, D.3, D.3c and
  prior development sources (no protected reads);
* source-only refit input/recipe binding;
* frozen policy identities, X information restrictions and policy routing;
* matched proposer settings and arm-to-arm state reset;
* the per-campaign fallback denominator / counting interval / STOP rule;
* the shared-baseline separate start/attempt identity (schema
  ``b4f_shared_baseline_identity/v1``), joined only at scoring and refused by
  search, refit, audit and history consumers.

No experiment, fit, launch, read, reservation or protected access is performed.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
from typing import Any, Iterable, Mapping, Sequence

from r1.c3 import b4f_roster as R

SCHEMA = "paperb_b4f_contracts/v1"
PUBLISHED_REGISTRY_COUNT = 110
PUBLISHED_REGISTRY_INVENTORY_SHA256 = (
    "930c4164699c6b705ad900f810e65fc54543b2ad86afcc7f7b0eaf0d1a414a1b"
)
REQUIRED_EXPOSURE_FAMILIES = ("4a_pilot", "4a_confirmation", "d3", "d3c", "prior_development")
_HEX40 = re.compile(r"^[0-9a-f]{40}$")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_FORBIDDEN_PATH_TOKENS = ("sealed", "test_labels", "test_partition", "test_batch",
                          "eval_set", "evaluation_set", "heldout", "held_out")
_REFIT_SPLITS = ("l1_development", "development", "source_only_development")

EXPECTED_PROPOSER_SETTINGS = {
    "proposer": "gemma4_31b",
    "thinking": False,
    "image": ("ghcr.io/dowlingwong/r1-htc-gpu@sha256:"
              "49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949"),
    "llama_cpp_commit": "620d2225cc436ab0b001e3200e590e3b286ef9ab",
    "llama_server_sha256": "5ceec2eb60dce54a651d49361a076e5d3d051cf8fa87af8b0f4f801afb25185e",
    "libggml_cuda_sha256": "56bdbdc3bcfa109e57406af682c991ea4b1250d946a0ab95e6fc8135ac79859a",
    "charged_runs_per_campaign": 20,
    "manager_calls_per_campaign": 80,
    "forecasts_per_campaign": 80,
}

X_INFORMATION_RESTRICTIONS = {
    "uses_current_edit": False,
    "uses_proposal_sha256": False,
    "uses_edit_features": False,
    "uses_history_context": True,
    "uses_future_proposal": False,
    "forecast_sidecar": False,
    "verification_allowed": True,
    "rule_layer": R.X_RULE,
    "matched_caps": {"runs": 20, "manager_calls": 80, "forecasts": 0},
    "model_sha256": R.X_MODEL_SHA256,
}

ARM_POLICY_ROUTING = {
    "K": {
        "policy_id": "Kev-Decision",
        "selector": "Kev-Decision",
        "channel": "kev_sidecar",
        "criterion": R.KEV_DECISION_CRITERION,
        "learning_rate": R.KEV_DECISION_LR,
        "model_source": "refit_K",
        "sidecar_required": True,
        "forecast_allowed": True,
        "verification_allowed": True,
        "uses_current_edit": True,
        "uses_history_context": True,
    },
    "P": {
        "policy_id": "Kev-Pred",
        "selector": "Kev-Pred",
        "channel": "kev_sidecar",
        "criterion": R.KEV_PRED_CRITERION,
        "learning_rate": R.KEV_PRED_LR,
        "model_source": "refit_P",
        "sidecar_required": True,
        "forecast_allowed": True,
        "verification_allowed": True,
        "uses_current_edit": True,
        "uses_history_context": True,
    },
    "L": {
        "policy_id": "fitted LADDER",
        "selector": "fitted LADDER",
        "channel": "local_ladder_rule",
        "criterion": "fitted_task_threshold_every_valid_proposal_once",
        "learning_rate": None,
        "constants_source": "ladder_constants",
        "sidecar_required": False,
        "forecast_allowed": False,
        "verification_allowed": False,
        "uses_current_edit": True,
        "uses_history_context": True,
    },
    "X": {
        "policy_id": "History-only",
        "selector": "History-only",
        "channel": "history_only_model",
        "criterion": "same_rule_layer_verification_caps_no_current_edit",
        "learning_rate": None,
        "model_source": "history_model",
        "sidecar_required": False,
        "forecast_allowed": False,
        "verification_allowed": True,
        "uses_current_edit": False,
        "uses_history_context": True,
    },
}

BASELINE_SCHEMA = "b4f_shared_baseline_identity/v1"
BASELINE_KEY_PREFIX = "b4f:baseline_shared:"
BASELINE_FITS_PER_START = 10
BASELINE_JOIN = "scoring_only"


class ContractError(R.RosterError):
    """A §4F Local-owned contract check failed."""


def _canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _sha256(obj: Any) -> str:
    raw = obj if isinstance(obj, (bytes, bytearray)) else _canonical(obj)
    return hashlib.sha256(raw).hexdigest()


def _require(ok: bool, message: str) -> bool:
    if not ok:
        raise ContractError(message)
    return True


def _safe_relative_path(value: Any, what: str) -> str:
    _require(isinstance(value, str) and bool(value), f"{what} must be a non-empty relative path")
    path = str(value)
    _require(not path.startswith("/") and ".." not in path.split("/"),
             f"{what} must be a relative path without parent traversal")
    low = path.casefold()
    _require(not any(tok in low for tok in _FORBIDDEN_PATH_TOKENS),
             f"{what} must not name sealed/test/eval material")
    return path


def registry_inventory() -> dict[str, Any]:
    """Digest of the 110 published seed-registry namespaces (metadata only)."""
    entries = R.RS._registry_entries()
    items = sorted(
        ({"name": e["name"], "kind": e["kind"], "summary": e["summary"]} for e in entries),
        key=lambda x: x["name"],
    )
    digest = _sha256(items)
    _require(len(items) == PUBLISHED_REGISTRY_COUNT,
             f"published registry count changed: {len(items)}")
    _require(digest == PUBLISHED_REGISTRY_INVENTORY_SHA256,
             "published registry inventory digest changed")
    return {"count": len(items), "sha256": digest, "names": [x["name"] for x in items]}


def validate_excluded_sources(sources: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Validate digest-only source references covering all required families."""
    _require(isinstance(sources, Sequence) and not isinstance(sources, (str, bytes)),
             "excluded_sources must be a list")
    records = []
    seen: set[tuple[str, str]] = set()
    families: set[str] = set()
    for index, raw in enumerate(sources):
        _require(isinstance(raw, Mapping), f"excluded_sources[{index}] must be an object")
        family = raw.get("family")
        _require(family in REQUIRED_EXPOSURE_FAMILIES,
                 f"excluded_sources[{index}].family must be one of {REQUIRED_EXPOSURE_FAMILIES}")
        name = raw.get("name")
        _require(isinstance(name, str) and bool(name.strip()),
                 f"excluded_sources[{index}].name must be non-empty")
        commit = raw.get("commit")
        _require(isinstance(commit, str) and bool(_HEX40.fullmatch(commit)),
                 f"excluded_sources[{index}].commit must be a full 40-hex commit")
        path = _safe_relative_path(raw.get("path"), f"excluded_sources[{index}].path")
        sha = raw.get("sha256")
        _require(isinstance(sha, str) and bool(_HEX64.fullmatch(sha)),
                 f"excluded_sources[{index}].sha256 must be a full 64-hex digest")
        entries = raw.get("entries")
        if entries is not None:
            _require(type(entries) is int and entries >= 0,
                     f"excluded_sources[{index}].entries must be a non-negative integer")
        key = (family, name)
        _require(key not in seen, f"duplicate excluded source record: {family}/{name}")
        seen.add(key)
        families.add(family)
        record = {"family": family, "name": name, "commit": commit, "path": path,
                  "sha256": sha}
        if entries is not None:
            record["entries"] = int(entries)
        records.append(record)
    missing = [f for f in REQUIRED_EXPOSURE_FAMILIES if f not in families]
    _require(not missing, f"excluded source families missing: {missing}")
    records.sort(key=lambda x: (x["family"], x["name"]))
    return {
        "sources": records,
        "families": sorted(families),
        "manifest_sha256": _sha256(records),
        "digest_only": True,
    }


def check_actual_exposure_disjointness(
        roster: Mapping[str, Any], start_configs: Mapping[str, Any],
        exposures: Mapping[str, Iterable[str]] | None, *,
        excluded_sources: Sequence[Mapping[str, Any]],
        excluded_config_hashes: Iterable[str] = (),
        excluded_exposures: Iterable[str] = ()) -> dict[str, Any]:
    """Verify configuration/exposure disjointness against digest-only sources."""
    roster_report = R.check_roster(roster)
    inventory = registry_inventory()
    sources = validate_excluded_sources(excluded_sources)
    config_report = R.check_configuration_exposure_disjointness(
        roster, start_configs, excluded_config_hashes=excluded_config_hashes,
        exposures=exposures, excluded_exposures=excluded_exposures)
    return {
        "schema": SCHEMA, "verdict": "PASS",
        "roster_sha256": roster_report["roster_sha256"],
        "registry_inventory": inventory,
        "excluded_sources": sources,
        "configuration_exposure": config_report,
        "protected_read": False,
        "sources_checked_by_digest_only": True,
    }


def bind_source_only_refit_inputs(
        refits: Mapping[str, Any], inputs_manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Bind source-only refit inputs/recipe for the locked K and P refits."""
    refit_report = R.validate_locked_refits(refits)
    _require(isinstance(inputs_manifest, Mapping), "inputs_manifest must be an object")
    _require(set(inputs_manifest) == {"K", "P"},
             "inputs_manifest must contain exactly K and P")
    per_arm = {}
    for arm in ("K", "P"):
        raw = inputs_manifest[arm]
        _require(isinstance(raw, Mapping), f"inputs_manifest.{arm} must be an object")
        recipe_sha = raw.get("recipe_sha256")
        _require(isinstance(recipe_sha, str) and bool(_HEX64.fullmatch(recipe_sha)),
                 f"inputs_manifest.{arm}.recipe_sha256 must be a full 64-hex digest")
        _require(recipe_sha == refit_report["configs"][arm]["recipe_sha256"],
                 f"inputs_manifest.{arm}.recipe_sha256 differs from the locked refit recipe")
        inputs = raw.get("inputs")
        _require(isinstance(inputs, list) and bool(inputs),
                 f"inputs_manifest.{arm}.inputs must be a non-empty list")
        normalized = []
        for index, item in enumerate(inputs):
            _require(isinstance(item, Mapping),
                     f"inputs_manifest.{arm}.inputs[{index}] must be an object")
            name = item.get("name")
            _require(isinstance(name, str) and bool(name.strip()),
                     f"inputs_manifest.{arm}.inputs[{index}].name must be non-empty")
            commit = item.get("commit")
            _require(isinstance(commit, str) and bool(_HEX40.fullmatch(commit)),
                     f"inputs_manifest.{arm}.inputs[{index}].commit must be 40-hex")
            path = _safe_relative_path(item.get("path"),
                                       f"inputs_manifest.{arm}.inputs[{index}].path")
            sha = item.get("sha256")
            _require(isinstance(sha, str) and bool(_HEX64.fullmatch(sha)),
                     f"inputs_manifest.{arm}.inputs[{index}].sha256 must be 64-hex")
            split = item.get("split")
            _require(split in _REFIT_SPLITS,
                     f"inputs_manifest.{arm}.inputs[{index}].split must be source-only development")
            normalized.append({"name": name, "commit": commit, "path": path,
                               "sha256": sha, "split": split})
        normalized.sort(key=lambda x: (x["name"], x["path"], x["sha256"]))
        _require(len({x["name"] for x in normalized}) == len(normalized),
                 f"inputs_manifest.{arm}.inputs names must be unique")
        excluded = raw.get("excluded_groups")
        _require(isinstance(excluded, list) and bool(excluded) and
                 all(isinstance(x, str) and x for x in excluded),
                 f"inputs_manifest.{arm}.excluded_groups must be a non-empty string list")
        names = {x["name"] for x in normalized}
        _require(not (names & set(excluded)),
                 f"inputs_manifest.{arm} source inputs overlap excluded groups")
        per_arm[arm] = {
            "recipe_sha256": recipe_sha,
            "inputs": normalized,
            "inputs_sha256": _sha256(normalized),
            "excluded_groups": sorted(set(excluded)),
        }
    _require(per_arm["K"]["recipe_sha256"] == per_arm["P"]["recipe_sha256"],
             "K and P must share the locked recipe")
    _require(per_arm["K"]["inputs_sha256"] == per_arm["P"]["inputs_sha256"],
             "K and P must share the same source-only inputs")
    return {
        "schema": "paperb_b4f_refit_input_binding/v1",
        "verdict": "PASS",
        "source_only": True,
        "recipe_sha256": per_arm["K"]["recipe_sha256"],
        "inputs_sha256": per_arm["K"]["inputs_sha256"],
        "inputs_count": len(per_arm["K"]["inputs"]),
        "arms": per_arm,
    }


def validate_x_information_restrictions(
        arm_pin: Mapping[str, Any],
        restrictions: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Bind the History-only X information restrictions and model identity."""
    _require(isinstance(arm_pin, Mapping), "X arm_pin must be an object")
    _require(arm_pin.get("name") == R.ARM_NAMES["X"] and
             arm_pin.get("selector") == R.ARM_SELECTORS["X"],
             "X arm pin name/selector differs from History-only")
    _require(arm_pin.get("rule") == R.X_RULE, "X rule differs from the frozen no-current-edit rule")
    model = arm_pin.get("model")
    _require(isinstance(model, Mapping) and model.get("sha256") == R.X_MODEL_SHA256,
             "X model digest differs from the frozen reduced-context model")
    candidate = X_INFORMATION_RESTRICTIONS if restrictions is None else restrictions
    _require(isinstance(candidate, Mapping), "X restrictions must be an object")
    _require(dict(candidate) == X_INFORMATION_RESTRICTIONS,
             "X information restrictions differ from the frozen restrictions")
    for field in ("uses_current_edit", "uses_proposal_sha256", "uses_edit_features",
                  "uses_future_proposal", "forecast_sidecar"):
        _require(candidate.get(field) is False, f"X must not access {field}")
    _require(candidate.get("uses_history_context") is True,
             "X must use history context only")
    return {"verdict": "PASS", "model_sha256": R.X_MODEL_SHA256,
            "restrictions": copy.deepcopy(X_INFORMATION_RESTRICTIONS)}


def validate_proposer_and_state_reset(
        manifest: Mapping[str, Any],
        roster_row: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Require matched proposer settings across arms and a fresh state per arm."""
    _require(isinstance(manifest, Mapping), "proposer manifest must be an object")
    proposer = manifest.get("proposer")
    _require(isinstance(proposer, Mapping), "proposer manifest.proposer must be an object")
    _require(dict(proposer) == EXPECTED_PROPOSER_SETTINGS,
             "proposer settings differ from the frozen matched proposer pins")
    arms = manifest.get("arms")
    _require(isinstance(arms, Mapping) and set(arms) == set(R.ARMS),
             "proposer manifest.arms must contain exactly K, P, L, X")
    order = list(roster_row.get("arm_order") or R.ARMS) if roster_row else list(R.ARMS)
    _require(sorted(order) == sorted(R.ARMS), "roster arm_order must be a K/P/L/X permutation")
    _require(set(order) == set(arms), "arm reset entries must match roster arm_order")
    state_ids: set[str] = set()
    cache_ids: set[str] = set()
    resets = {}
    for index, arm in enumerate(order):
        doc = arms[arm]
        _require(isinstance(doc, Mapping), f"arms.{arm} must be an object")
        arm_proposer = doc.get("proposer")
        _require(isinstance(arm_proposer, Mapping) and
                 dict(arm_proposer) == EXPECTED_PROPOSER_SETTINGS,
                 f"arms.{arm}.proposer differs from the matched proposer settings")
        reset = doc.get("state_reset")
        _require(isinstance(reset, Mapping), f"arms.{arm}.state_reset must be an object")
        state_id = reset.get("state_id")
        cache_id = reset.get("cache_id")
        _require(isinstance(state_id, str) and bool(state_id),
                 f"arms.{arm}.state_reset.state_id must be non-empty")
        _require(isinstance(cache_id, str) and bool(cache_id),
                 f"arms.{arm}.state_reset.cache_id must be non-empty")
        _require(state_id not in state_ids, f"arms.{arm} reuses an earlier arm state_id")
        _require(cache_id not in cache_ids, f"arms.{arm} reuses an earlier arm cache_id")
        state_ids.add(state_id)
        cache_ids.add(cache_id)
        _require(reset.get("fresh_service_state") is True,
                 f"arms.{arm} does not start from a fresh service state")
        _require(reset.get("shared_conversation") is False and
                 reset.get("shared_cache") is False,
                 f"arms.{arm} shares conversation or cache with another arm")
        if index == 0:
            _require(reset.get("fresh_start") is True,
                     f"first arm {arm} must start with fresh state")
        else:
            _require(reset.get("reset_before_arm") is True and
                     reset.get("reset_after_previous_arm") is True,
                     f"arms.{arm} lacks the state reset between arms")
        resets[arm] = {"state_id": state_id, "cache_id": cache_id,
                       "reset_before_arm": bool(reset.get("reset_before_arm", index == 0)),
                       "fresh_service_state": True, "shared_conversation": False,
                       "shared_cache": False}
    return {"schema": "paperb_b4f_proposer_reset/v1", "verdict": "PASS",
            "arm_order": order, "proposer": copy.deepcopy(EXPECTED_PROPOSER_SETTINGS),
            "resets": resets}


def resolve_arm_policy(arm: str, *, arm_pins: Mapping[str, Any],
                       refit_models: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Return the exact policy/model/rule each arm actually calls."""
    _require(arm in R.ARMS, f"unknown §4F arm {arm!r}")
    policy_report = R.check_policy_identities(arm_pins)
    route = copy.deepcopy(ARM_POLICY_ROUTING[arm])
    pins = policy_report["arms"][arm]
    route["arm"] = arm
    route["name"] = pins["name"]
    route["selector"] = pins["selector"]
    route["identity_sha256"] = policy_report["identity_sha256"][arm]
    if arm in ("K", "P"):
        route["channel"] = "kev_sidecar"
        route["deployed_model"] = copy.deepcopy(pins["model"])
        _require(pins["model"]["sha256"] != arm_pins[("P" if arm == "K" else "K")]["model"]["sha256"],
                 "K and P deployed models must have distinct digests")
        if refit_models is not None:
            expected = refit_models.get(arm)
            expected_sha = expected.get("sha256") if isinstance(expected, Mapping) else expected
            _require(expected_sha == pins["model"]["sha256"],
                     f"arm {arm} refit model digest differs from the loaded pin")
        route["information_restrictions"] = {
            "uses_current_edit": True, "uses_history_context": True,
            "forecast_sidecar": True, "verification_allowed": True,
        }
    elif arm == "L":
        route["channel"] = "local_ladder_rule"
        route["deployed_constants"] = copy.deepcopy(pins["constants"])
        _require(pins["constants"]["sha256"] == R.LADDER_CONSTANTS_SHA256,
                 "L LADDER constants digest differs from the frozen constants")
        route["information_restrictions"] = {
            "uses_current_edit": True, "uses_history_context": True,
            "forecast_sidecar": False, "verification_allowed": False,
        }
    else:
        validate_x_information_restrictions(arm_pins["X"])
        route["channel"] = "history_only_model"
        route["deployed_model"] = copy.deepcopy(pins["model"])
        _require(pins["model"]["sha256"] == R.X_MODEL_SHA256,
                 "X deployed model digest differs from the frozen history model")
        route["information_restrictions"] = copy.deepcopy(
            {k: X_INFORMATION_RESTRICTIONS[k] for k in
             ("uses_current_edit", "uses_history_context", "forecast_sidecar",
              "uses_proposal_sha256", "uses_edit_features", "verification_allowed")})
    return route


def policy_routing_table(arm_pins: Mapping[str, Any], *,
                         refit_models: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return {
        "schema": "paperb_b4f_policy_routing/v1",
        "routing": {arm: resolve_arm_policy(arm, arm_pins=arm_pins, refit_models=refit_models)
                    for arm in R.ARMS},
    }


class B4FFallbackRule:
    """Frozen fallback rule: per-campaign sidecar denominator, >1 % STOPs endpoint."""

    SCHEMA = "paperb_b4f_fallback_rule/v1"
    THRESHOLD = 0.01
    COUNTING_INTERVAL = "per_campaign"
    DENOMINATOR = (
        "sidecar_forecast_requests_attempted_for_the_campaign_"
        "including_non_200_and_fallback_calls"
    )

    @classmethod
    def evaluate(cls, campaign_id: str, *, sidecar_calls_attempted: int,
                 fallback_calls: int, non_context_overflow_errors: int = 0,
                 proposer_errors: int = 0) -> dict[str, Any]:
        for name, value in (("sidecar_calls_attempted", sidecar_calls_attempted),
                            ("fallback_calls", fallback_calls),
                            ("non_context_overflow_errors", non_context_overflow_errors),
                            ("proposer_errors", proposer_errors)):
            _require(type(value) is int and value >= 0,
                     f"{name} must be a non-negative integer")
        _require(isinstance(campaign_id, str) and bool(campaign_id),
                 "campaign_id must be non-empty")
        _require(fallback_calls <= sidecar_calls_attempted,
                 "fallback_calls cannot exceed sidecar_calls_attempted")
        denominator = int(sidecar_calls_attempted)
        share = (float(fallback_calls) / float(denominator)) if denominator else 0.0
        over_threshold = bool(denominator and share > cls.THRESHOLD)
        stop = bool(over_threshold or non_context_overflow_errors > 0 or proposer_errors > 0)
        reasons = []
        if over_threshold:
            reasons.append("sidecar_fallback_share_over_1pct")
        if non_context_overflow_errors > 0:
            reasons.append("non_context_overflow_sidecar_error")
        if proposer_errors > 0:
            reasons.append("proposer_non_200_or_error")
        return {
            "schema": cls.SCHEMA,
            "campaign_id": campaign_id,
            "denominator": denominator,
            "denominator_definition": cls.DENOMINATOR,
            "counting_interval": cls.COUNTING_INTERVAL,
            "numerator_fallback_calls": int(fallback_calls),
            "fallback_share": share,
            "threshold": cls.THRESHOLD,
            "over_threshold": over_threshold,
            "action": "STOP" if stop else "continue",
            "endpoint_status": "MISSING" if stop else "PRESENT",
            "scored": not stop,
            "retry_allowed": False,
            "reasons": reasons,
        }


def build_shared_baseline_identity(roster_row: Mapping[str, Any]) -> dict[str, Any]:
    """Build the separate start/attempt identity for one start's 10 shared baseline fits."""
    _require(isinstance(roster_row, Mapping), "roster_row must be an object")
    unit_id = roster_row.get("campaign_id")
    _require(isinstance(unit_id, str) and bool(unit_id), "roster_row.campaign_id is required")
    seeds = roster_row.get("audit_seeds")
    _require(isinstance(seeds, list) and len(seeds) == BASELINE_FITS_PER_START and
             all(type(s) is int and s > 0 for s in seeds) and len(set(seeds)) == len(seeds),
             f"shared baseline requires exactly {BASELINE_FITS_PER_START} distinct audit seeds")
    body = {
        "schema": BASELINE_SCHEMA,
        "scope": "shared_start_configuration_fits",
        "admission_unit_id": unit_id,
        "separate_start_identity": f"{BASELINE_KEY_PREFIX}{unit_id}",
        "separate_attempt_identity": f"{BASELINE_KEY_PREFIX}{unit_id}__a00",
        "fits_per_start": BASELINE_FITS_PER_START,
        "audit_seeds": list(seeds),
        "arm_campaigns": list(R.ARMS),
        "arm_campaign_output": False,
        "join": BASELINE_JOIN,
        "search_readable": False,
        "refit_readable": False,
        "audit_readable_by_arm": False,
    }
    doc = dict(body)
    doc["sha256"] = _sha256(body)
    return doc


def validate_shared_baseline_identity(
        identity: Mapping[str, Any], *, expected_sha256: str | None = None) -> dict[str, Any]:
    _require(isinstance(identity, Mapping), "baseline identity must be an object")
    _require(identity.get("schema") == BASELINE_SCHEMA,
             "baseline identity schema differs")
    _require(identity.get("arm_campaign_output") is False,
             "baseline identity must not be an arm campaign output")
    _require(identity.get("join") == BASELINE_JOIN,
             "baseline identity must be joined only at scoring")
    _require(identity.get("search_readable") is False and
             identity.get("refit_readable") is False and
             identity.get("audit_readable_by_arm") is False,
             "baseline identity must not be readable by search, refit or an arm audit")
    for key in ("separate_start_identity", "separate_attempt_identity"):
        value = identity.get(key)
        _require(isinstance(value, str) and value.startswith(BASELINE_KEY_PREFIX),
                 f"baseline {key} must use the baseline key namespace")
    _require(is_baseline_key(identity["separate_start_identity"]),
             "baseline start identity is not in the baseline namespace")
    _require(identity.get("fits_per_start") == BASELINE_FITS_PER_START,
             f"baseline fits_per_start must be {BASELINE_FITS_PER_START}")
    seeds = identity.get("audit_seeds")
    _require(isinstance(seeds, list) and len(seeds) == BASELINE_FITS_PER_START and
             all(type(s) is int and s > 0 for s in seeds) and len(set(seeds)) == len(seeds),
             "baseline identity must carry ten distinct positive audit seeds")
    body = {k: v for k, v in identity.items() if k != "sha256"}
    digest = identity.get("sha256")
    _require(isinstance(digest, str) and bool(_HEX64.fullmatch(digest)),
             "baseline identity sha256 must be 64-hex")
    _require(digest == _sha256(body), "baseline identity sha256 differs from its canonical body")
    if expected_sha256 is not None:
        _require(digest == expected_sha256,
                 "baseline identity digest differs from the bound expectation")
    return dict(identity)


def build_start_baseline_map(roster: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    R.check_roster(roster)
    return {row["campaign_id"]: build_shared_baseline_identity(row)
            for row in roster["starts"]}


def is_baseline_key(key: Any) -> bool:
    return isinstance(key, str) and key.startswith(BASELINE_KEY_PREFIX)


def assert_not_baseline_key(key: Any, consumer: str) -> None:
    """Baseline keys are never search/refit/audit/history keys."""
    _require(consumer in {"search", "refit", "audit", "history", "scoring"},
             f"unknown consumer {consumer!r}")
    if consumer == "scoring":
        return
    _require(not is_baseline_key(key),
             f"shared baseline key is refused by the {consumer} consumer: {key}")


def join_baseline_for_scoring(
        identity: Mapping[str, Any], *, consumer: str = "scoring",
        expected_sha256: str | None = None) -> dict[str, Any]:
    _require(consumer == "scoring", "shared baseline fits may be joined only at scoring")
    validated = validate_shared_baseline_identity(identity, expected_sha256=expected_sha256)
    out = dict(validated)
    out["joined_at"] = BASELINE_JOIN
    return out
