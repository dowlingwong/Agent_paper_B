"""D.3c online T1 features, prompt and deterministic model-input cache key.

The harness C1 E1 context carries the complete prior ledger prefix and the
current proposal's pre-execution diff provenance.  This module turns those
JSON facts into the same ``g5_t1_features/1`` row and ``trackp_prompt_t1/1``
prompt that the offline table path builds.  It imports no harness module and
reads no file, label, evaluation value or current/later outcome.

The accepted D.3c draft uses ``history`` memory and an 80-manager-call feature
horizon.  The separate 20-worker-run budget is intentionally not used as the
``budget_frac_left`` denominator; calls 21--80 are the declared transfer beyond
the frozen G.5 20-call training horizon.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from r1.c3.train import serialize as S
from r1.c3.train import serialize_t1 as S1
from r1.c3.train.types import MAX_TOKENS, DecisionPrompt

G5F = S1.G5F
D3C_CALL_CAP = 80
D3C_MEMORY_MODE = "history"
CACHE_SCHEMA = "d3c_t1_cache/v1"
# Same decisions as g5_assemble.TABLED; a test pins equality.  Other ledger
# decisions remain visible to the featurizer's invalid counter but get no
# history line, exactly as the offline table path.
TABLED = G5F.TABLED


class D3CFeatureError(ValueError):
    """A fail-closed refusal of the online T1 feature/prompt contract."""


@dataclass(frozen=True)
class OnlineT1Proposal:
    """One pre-execution T1 proposal ready for A2/A3/A5 and the sidecar."""

    row: dict[str, Any]
    history_rows: tuple[dict[str, Any], ...]
    feature_info: dict[str, Any]
    prompt: DecisionPrompt
    features_bytes: bytes
    prompt_bytes: bytes
    model_row: dict[str, Any]
    model_input_bytes: bytes
    cache_key: str


def _sign(metric_direction: str) -> float:
    if metric_direction == "maximize":
        return 1.0
    if metric_direction == "minimize":
        return -1.0
    raise D3CFeatureError(f"unknown metric direction {metric_direction!r}")


def _finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def strict_features_bytes(features: Mapping[str, Any]) -> bytes:
    """Canonical strict feature-object bytes (sorted keys, NaN -> null)."""
    if set(features) != set(G5F.FEATURES_V3):
        raise D3CFeatureError("features do not carry the exact v3 field set")
    clean = {key: None if isinstance(value, float) and math.isnan(value) else value
             for key, value in features.items()}
    return json.dumps(clean, sort_keys=True, allow_nan=False).encode("utf-8")


def prompt_bytes(prompt: DecisionPrompt) -> bytes:
    """Canonical model-visible prompt content, excluding meta/group/paths."""
    return json.dumps({"state": prompt.state, "proposal": prompt.proposal},
                      sort_keys=True, separators=(",", ":")).encode("utf-8")


def _sidecar_request_bytes(row: Mapping[str, Any]) -> bytes:
    """The existing ``POST /forecast`` body, pinned to ``d3_sidecar._body``.

    Keep the HTTP contract's ``default=str`` NaN representation; this is not
    the strict ``null`` feature-table representation.  The frozen prior and
    sidecar modules stay byte-unchanged.
    """
    return json.dumps({"row": {"node": row["node"], "features": row["features"],
                               **({"edit": row["edit"]} if row.get("edit") is not None else {}),
                               **({"prompt": row["prompt"]} if row.get("prompt") is not None else {})}},
                      sort_keys=True, default=str).encode("utf-8")


def t1_cache_key(*, features_bytes: bytes, prompt_bytes_: bytes, diff_sha256: str,
                 model_digest: str, budget_w: int = D3C_CALL_CAP) -> str:
    """Bind the frozen model, horizon, features, rendered input and diff."""
    if not re.fullmatch(r"[0-9a-f]{64}", str(model_digest)):
        raise D3CFeatureError("model_digest must be a 64-hex pin digest")
    if not re.fullmatch(r"[0-9a-f]{64}", str(diff_sha256)):
        raise D3CFeatureError("diff_sha256 must be a 64-hex digest")
    if type(budget_w) is not int or budget_w < 1:
        raise D3CFeatureError("budget_w must be a positive integer")
    payload = {"schema": CACHE_SCHEMA, "budget_w": budget_w, "model_digest": model_digest,
               "diff_sha256": diff_sha256,
               "features_sha256": hashlib.sha256(features_bytes).hexdigest(),
               "prompt_sha256": hashlib.sha256(prompt_bytes_).hexdigest()}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def model_input_cache_key(row: Mapping[str, Any], prompt: DecisionPrompt, *, model_digest: str) -> str:
    """Convenience wrapper for an already rendered T1 row/prompt."""
    return t1_cache_key(features_bytes=strict_features_bytes(row["features"]),
                        prompt_bytes_=prompt_bytes(prompt), diff_sha256=row[S1.DIFF_SHA_FIELD],
                        model_digest=model_digest, budget_w=D3C_CALL_CAP)


def history_rows_from_prefix(prefix: Sequence[Mapping[str, Any]], *, campaign_id: str,
                             sign: float) -> tuple[dict[str, Any], ...]:
    """Offline-compatible history rows from complete prior ledger entries.

    Only tabled decisions produce a history line.  Controlled rule skips are
    projected to the corresponding frozen ``not_run_*`` decision; a
    prior-value skip has no frozen history representation and is omitted.  The
    delta is oriented so positive is better, matching
    ``g5_assemble.node_rows``.  Divergent rows use the strict-JSON string
    sentinel; ``serialize_t1.history_line_t1`` renders them without reading a
    numeric delta.
    """
    if not isinstance(campaign_id, str) or not campaign_id:
        raise D3CFeatureError("campaign_id must be a non-empty string")
    if sign not in (1.0, -1.0):
        raise D3CFeatureError("sign must be +1 or -1")
    rows, best = [], None
    for expected_step, entry in enumerate(prefix):
        if not isinstance(entry, Mapping) or entry.get("step") != expected_step:
            raise D3CFeatureError("ledger prefix steps must be contiguous from zero")
        if expected_step == 0:
            if entry.get("decision") != "baseline":
                raise D3CFeatureError("ledger prefix does not start with a baseline")
            best = entry.get("best_after")
            if not _finite(best):
                raise D3CFeatureError("baseline has no finite best_after")
            continue
        best_before, best = best, entry.get("best_after")
        if not _finite(best):
            raise D3CFeatureError(f"step {expected_step} has no finite best_after")
        decision = entry.get("decision")
        if decision == "skipped":
            rule = (entry.get("rule_layer") or {}).get("rule")
            if rule == "rule_noop":
                decision = "not_run_inert"
            elif rule == "rule_duplicate":
                decision = "not_run_duplicate"
            else:
                continue
        if decision not in TABLED:
            continue
        if decision in ("kept", "discarded"):
            value = (entry.get("final_outcome") or {}).get("value")
            if not _finite(value) or not _finite(best_before):
                raise D3CFeatureError(f"step {expected_step} has no finite campaign delta")
            delta = sign * (float(value) - float(best_before))
        elif decision == "discarded_divergent":
            delta = "-Infinity"
        else:
            delta = 0.0
        rows.append({"proposal_id": f"{campaign_id}:t{expected_step:03d}",
                     "budget_index": expected_step, "decision": decision, "delta_hat": delta})
    return tuple(rows)


def _check_status_flags(features: Mapping[str, Any], diff_status: str | None) -> None:
    if diff_status not in {"applied", "inert", "duplicate", "refused"}:
        raise D3CFeatureError(f"unknown diff status {diff_status!r}")
    if diff_status == "refused":
        raise D3CFeatureError("a refused diff cannot carry a candidate feature row")
    if diff_status == "inert" and features["active_equals_incumbent"] != 1.0:
        raise D3CFeatureError("inert diff status disagrees with active_equals_incumbent")
    if diff_status == "duplicate" and (features["active_seen_before"] != 1.0 or
                                        features["active_equals_incumbent"] != 0.0):
        raise D3CFeatureError("duplicate diff status disagrees with the D9 code-state flags")
    if diff_status == "applied" and (features["active_equals_incumbent"] != 0.0 or
                                     features["active_seen_before"] != 0.0):
        raise D3CFeatureError("applied diff status disagrees with the D9 code-state flags")


def build_online_t1(prefix: Sequence[Mapping[str, Any]], *, campaign_id: str, node: str, spec_suite: str,
                    metric_direction: str, sigma_node: float, step: int, proposal_diff: str,
                    provenance: Mapping[str, Any], model_digest: str, diff_status: str | None = None,
                    memory_mode: str = D3C_MEMORY_MODE, tokenizers: Mapping[str, Any] | None = None,
                    max_tokens: int = MAX_TOKENS) -> OnlineT1Proposal | None:
    """Build the D.3c E1 feature row, history, prompt and cache key.

    ``prefix`` is the harness E1 ``ledger_prefix``: exactly steps ``0..step-1``.
    ``provenance`` is the current ``diff_application.provenance``.
    ``proposal_diff`` is the original manager text, while candidate states come
    from the apply-check provenance of the recounted copy.  A proposal without
    a candidate code state returns ``None``; a candidate without the raw code
    state required by D9 B is a refusal.  No current decision, outcome, metric
    or later entry is accepted or read.
    """
    if type(step) is not int or not 1 <= step <= D3C_CALL_CAP:
        raise D3CFeatureError(f"step must be in 1..{D3C_CALL_CAP}")
    if memory_mode != D3C_MEMORY_MODE:
        raise D3CFeatureError(f"D.3c uses {D3C_MEMORY_MODE!r} memory, not {memory_mode!r}")
    if not _finite(sigma_node) or float(sigma_node) <= 0:
        raise D3CFeatureError("sigma_node must be positive and finite")
    if any(not isinstance(entry, Mapping) for entry in prefix) or \
            [entry.get("step") for entry in prefix] != list(range(step)):
        raise D3CFeatureError("ledger prefix must contain exactly steps 0..step-1")
    sign = _sign(metric_direction)
    if not isinstance(provenance, Mapping):
        raise D3CFeatureError("diff provenance must be an object")
    history = history_rows_from_prefix(prefix, campaign_id=campaign_id, sign=sign)
    try:
        prefix_info = G5F.validate_prefix(
            list(prefix), node=node, spec_suite=spec_suite, sign=sign,
            sigma_node=float(sigma_node), budget_w=D3C_CALL_CAP, memory_mode=memory_mode)
    except G5F.FeatureError as exc:
        raise D3CFeatureError(str(exc)) from exc
    if prefix_info["raw_state_missing"]:
        raise D3CFeatureError("D.3c D9 B requires complete raw states in the prior ledger")
    candidate = provenance.get("code_state_sha256")
    candidate_raw = provenance.get("code_state_raw_sha256")
    if candidate is None or candidate == "":
        if diff_status not in (None, "refused"):
            raise D3CFeatureError("a non-refused diff has no candidate code state")
        return None
    if not isinstance(candidate, str):
        raise D3CFeatureError("candidate code state must be text")
    if not isinstance(candidate_raw, str) or not candidate_raw:
        raise D3CFeatureError("D.3c D9 B requires the candidate raw code state")
    try:
        features, info = G5F.featurize_next(
            list(prefix), {"step": step, "cand": candidate, "cand_raw": candidate_raw},
            node=node, spec_suite=spec_suite, sign=sign, sigma_node=float(sigma_node),
            budget_w=D3C_CALL_CAP, memory_mode=memory_mode)
        if info["raw_state_missing"]:
            raise D3CFeatureError("D.3c D9 B requires complete raw states in the prior ledger")
        _check_status_flags(features, diff_status)
        diff_sha = S1.diff_sha256(proposal_diff)
        proposal_id = f"{campaign_id}:t{step:03d}"
        row = {"proposal_id": proposal_id, "node": node, "memory_mode": memory_mode,
               "budget_index": step, "sigma_node": float(sigma_node), "features": features,
               S1.DIFF_FIELD: proposal_diff, S1.DIFF_SHA_FIELD: diff_sha}
        node_info = {"metric_direction": metric_direction,
                     "gate_suite": G5F.gate_suite(spec_suite), "sigma_node": float(sigma_node)}
        prompt = S1.t1_prompt(row, history, node_info, budget_w=D3C_CALL_CAP, tokenizers=tokenizers,
                              diff=proposal_diff, diff_sha256_expected=diff_sha, group=proposal_id,
                              max_tokens=max_tokens)
        model_row = {"node": node, "features": features,
                     "prompt": {"state": prompt.state, "proposal": prompt.proposal}}
        return OnlineT1Proposal(
            row=row, history_rows=history, feature_info=info, prompt=prompt,
            features_bytes=strict_features_bytes(features), prompt_bytes=prompt_bytes(prompt),
            model_row=model_row, model_input_bytes=_sidecar_request_bytes(model_row),
            cache_key=t1_cache_key(features_bytes=strict_features_bytes(features),
                                   prompt_bytes_=prompt_bytes(prompt), diff_sha256=diff_sha,
                                   model_digest=model_digest, budget_w=D3C_CALL_CAP))
    except D3CFeatureError:
        raise
    except (G5F.FeatureError, S1.T1PromptError, S.PromptTooLong) as exc:
        raise D3CFeatureError(str(exc)) from exc


def build_online_t1_from_record(record: Mapping[str, Any], *, instance_seed: int, node: str,
                                spec_suite: str, sigma_node: float, model_digest: str,
                                tokenizers: Mapping[str, Any] | None = None,
                                max_tokens: int = MAX_TOKENS) -> OnlineT1Proposal | None:
    """Thin adapter for ``E1Context.to_record()`` with no harness import.

    The harness record carries no campaign or instance identifier, so
    ``instance_seed`` is the runner's required external identity binding.
    """
    if not isinstance(record, Mapping) or record.get("epoch") != "E1":
        raise D3CFeatureError("an E1 context record is required")
    if type(instance_seed) is not int or instance_seed < 0:
        raise D3CFeatureError("instance_seed must be a non-negative integer")
    step = record.get("step")
    if type(step) is not int:
        raise D3CFeatureError("E1 step must be an integer")
    prefix = record.get("ledger_prefix")
    if not isinstance(prefix, (list, tuple)) or not prefix:
        raise D3CFeatureError("E1 record has no complete ledger prefix")
    if any(not isinstance(entry, Mapping) for entry in prefix) or \
            [entry.get("step") for entry in prefix] != list(range(step)):
        raise D3CFeatureError("E1 ledger prefix must contain exactly steps 0..step-1")
    node_record = record.get("node")
    if not isinstance(node_record, Mapping) or node_record.get("name") != node:
        raise D3CFeatureError("E1 node differs from the bound D.3c node")
    budget = record.get("budget")
    if not isinstance(budget, Mapping) or budget.get("proposal_cap") != D3C_CALL_CAP or \
            budget.get("proposal_calls_used") != step or budget.get("llm_call_cap") != D3C_CALL_CAP:
        raise D3CFeatureError("E1 budget does not bind the D.3c 80-call horizon")
    if record.get("best") != prefix[-1].get("best_after"):
        raise D3CFeatureError("E1 best differs from the finalized ledger prefix")
    proposal = record.get("proposal")
    application = record.get("diff_application")
    if not isinstance(proposal, Mapping) or not isinstance(application, Mapping):
        raise D3CFeatureError("E1 record lacks proposal or diff application state")
    proposal_diff = proposal.get("diff")
    if not isinstance(proposal_diff, str):
        raise D3CFeatureError("E1 proposal diff must be text")
    diff_status = application.get("status")
    if diff_status not in {"applied", "inert", "duplicate", "refused"}:
        raise D3CFeatureError("E1 diff application status is missing or unknown")
    return build_online_t1(
        prefix, campaign_id=f"g5.history:{node}__s{instance_seed}", node=node, spec_suite=spec_suite,
        metric_direction=node_record.get("metric_direction"), sigma_node=sigma_node, step=step,
        proposal_diff=proposal_diff, provenance=application.get("provenance"),
        model_digest=model_digest, diff_status=diff_status, tokenizers=tokenizers,
        max_tokens=max_tokens)
