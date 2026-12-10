"""Shared wire contracts for the A4 runner, checker and synthetic fixtures.

This module is deliberately dependency-free.  It contains no repository, host,
label or prediction access: only strict validation of values already supplied by
a caller.  The runner and the final checker must use these same functions so a
manifest accepted by one cannot be rejected by the other.
"""
from __future__ import annotations

import json
import math
import re
from datetime import datetime
from typing import Any, Mapping

RUNTIME_SCHEMA = "r1_c3_a4_runtime/v1"
MIN_ADMISSION_FREE_MIB = 34 * 1024
RUNTIME_CORE_KEYS = {
    "model", "model_sha256", "server_sha256", "template_path", "template_sha256",
    "admission_min_free_mib", "flags", "request",
}
RUNTIME_KEYS = {"schema", *RUNTIME_CORE_KEYS}
REQUEST_KEYS = {"cache_prompt", "temperature", "seed", "max_tokens", "chat_template_kwargs"}

PREFLIGHT_SCHEMA = "r1_c3_a4_preflight/v1"
PRESEAL_SCHEMA = "r1_c3_a4_preseal/v1"

STOP_SCHEMA = "r1_c3_a4_stop/v1"
STOP_KEYS = {
    "schema", "pass", "run_id", "attempt", "prior_infrastructure_stop", "kind", "reason",
    "retry_allowed", "sealed_utc",
}

PRESELECT_SCHEMA = "r1_c3_a4_preselect/v1"
LEFT_OUT_REASONS = frozenset({"no labelled dev row", "no train base rate", "base-rate RPS is 0"})

FALLBACK_REASONS = ("parse_failed", "truncated", "reasoning")
SIGNED_FALLBACK_REASONS = ",".join(FALLBACK_REASONS)

REVIEW_SCHEMA = "r1_c3_independent_review_binding/v1"
ACCEPTED_VERDICTS = frozenset({"ACCEPTED", "ACCEPTED WITH MINORS"})

HEX = re.compile(r"[0-9a-f]{64}")
UTC = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
NODE = re.compile(r"[a-z0-9_]+")


class ContractError(ValueError):
    """A shared A4 wire contract was violated."""


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _copy_json(value: Any, what: str) -> Any:
    try:
        return json.loads(json.dumps(value, allow_nan=False))
    except (TypeError, ValueError) as exc:
        raise ContractError(f"{what}: not strict JSON") from exc


def strict_json(data: bytes, what: str) -> Any:
    """Parse strict UTF-8 JSON, refusing duplicate keys and non-finite constants."""
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError(f"duplicate key {key}")
            out[key] = value
        return out

    def constant(value):
        raise ValueError(f"non-finite constant {value}")

    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except (UnicodeError, ValueError) as exc:
        raise ContractError(f"{what}: invalid strict JSON") from exc


def _chat_template_flag(flags: list[str]) -> dict:
    value = None
    for index, flag in enumerate(flags):
        if flag == "--chat-template-kwargs":
            if index + 1 >= len(flags):
                raise ContractError("runtime --chat-template-kwargs lacks a value")
            value = flags[index + 1]
            break
        if flag.startswith("--chat-template-kwargs="):
            value = flag.split("=", 1)[1]
            break
    if value is None:
        raise ContractError("runtime flags lack --chat-template-kwargs")
    try:
        parsed = json.loads(value)
    except ValueError as exc:
        raise ContractError("runtime chat-template flags are malformed") from exc
    if not isinstance(parsed, dict) or parsed != {"enable_thinking": False}:
        raise ContractError("runtime chat-template flags do not disable thinking")
    return parsed


def validate_runtime(runtime: Mapping[str, Any], *, wire: bool = False) -> dict:
    """Return the validated schema-less runtime core.

    ``wire=True`` requires the checkpoint's ``schema`` member.  A schema-less
    input manifest is accepted only with ``wire=False``.  Both forms validate
    every field against this one implementation.
    """
    if not isinstance(runtime, Mapping):
        raise ContractError("runtime manifest must be an object")
    supplied = dict(runtime)
    if "schema" in supplied:
        if supplied.pop("schema") != RUNTIME_SCHEMA:
            raise ContractError("runtime schema differs from the shared A4 runtime schema")
    elif wire:
        raise ContractError("runtime checkpoint lacks its schema")
    if set(supplied) != RUNTIME_CORE_KEYS:
        raise ContractError("runtime manifest keys differ from the shared A4 runtime schema")
    out = _copy_json(supplied, "runtime manifest")
    if not isinstance(out["model"], str) or not out["model"] or \
            not isinstance(out["template_path"], str) or not out["template_path"] or "\x00" in out["template_path"]:
        raise ContractError("runtime model or template source path is malformed")
    if any(not isinstance(out[key], str) or not HEX.fullmatch(out[key])
           for key in ("model_sha256", "server_sha256", "template_sha256")):
        raise ContractError("runtime model, server or template digest is malformed")
    if not _is_int(out["admission_min_free_mib"]) or out["admission_min_free_mib"] < MIN_ADMISSION_FREE_MIB:
        raise ContractError("runtime signed Ada admission floor is below 34 GiB")
    flags = out["flags"]
    if not isinstance(flags, list) or any(not isinstance(flag, str) or not flag for flag in flags):
        raise ContractError("runtime flags must be a string list")
    for name, expected in (("-c", "32768"), ("-ngl", "999"), ("-np", "1")):
        if name not in flags or flags.index(name) + 1 >= len(flags) or flags[flags.index(name) + 1] != expected:
            raise ContractError(f"runtime flags lack the signed {name} {expected}")
    if "--jinja" not in flags:
        raise ContractError("runtime flags lack --jinja")
    _chat_template_flag(flags)
    request = out["request"]
    if not isinstance(request, dict) or set(request) != REQUEST_KEYS:
        raise ContractError("runtime request lacks the pinned A4 settings")
    if request["cache_prompt"] is not False or not _finite_number(request["temperature"]) or \
            request["temperature"] != 0 or not _is_int(request["seed"]) or request["seed"] != 0 or \
            not _is_int(request["max_tokens"]) or request["max_tokens"] <= 0 or \
            request["chat_template_kwargs"] != {"enable_thinking": False}:
        raise ContractError("runtime request differs from thinking-off/cache-off/seed-0/temperature-0")
    return out


def runtime_wire(runtime: Mapping[str, Any]) -> dict:
    return {"schema": RUNTIME_SCHEMA, **validate_runtime(runtime)}


def validate_fallback_reason(reason: Any, allowed=FALLBACK_REASONS) -> str:
    if not isinstance(reason, str) or reason not in frozenset(allowed):
        raise ContractError("fallback reason is outside the signed allowlist")
    return reason


def utc_datetime(value: Any) -> datetime:
    if not isinstance(value, str) or not UTC.fullmatch(value):
        raise ContractError("invalid UTC timestamp")
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ContractError("invalid UTC timestamp") from exc


def validate_prior_stop(stop: Mapping[str, Any], run_id: str) -> dict:
    """Require the complete preserved attempt-1 infrastructure STOP contract."""
    if not isinstance(run_id, str) or not run_id:
        raise ContractError("a non-empty run_id is required")
    if not isinstance(stop, Mapping) or set(stop) != STOP_KEYS or stop.get("schema") != STOP_SCHEMA or \
            stop.get("pass") is not False or stop.get("run_id") != run_id or \
            not _is_int(stop.get("attempt")) or stop.get("attempt") != 1 or \
            stop.get("prior_infrastructure_stop") is not False or stop.get("kind") != "infrastructure" or \
            stop.get("retry_allowed") is not True or not isinstance(stop.get("reason"), str) or not stop["reason"]:
        raise ContractError("attempt 2 requires a preserved attempt-1 infrastructure STOP")
    utc_datetime(stop.get("sealed_utc"))
    return _copy_json(dict(stop), "prior STOP")


def validate_preselect(obj: Mapping[str, Any], *, expected_nodes: set[str] | None = None) -> dict:
    """Validate the committed one-candidate PRE-SELECT record and its detail."""
    if not isinstance(obj, Mapping) or set(obj) != {"schema", "choice", "dev_values", "per_node", "left_out"} or \
            obj.get("schema") != PRESELECT_SCHEMA or obj.get("choice") != "A4":
        raise ContractError("PRE-SELECT has the wrong schema or choice")
    values = obj.get("dev_values")
    if not isinstance(values, dict) or set(values) != {"A4"} or not _finite_number(values["A4"]):
        raise ContractError("PRE-SELECT dev value is not finite")
    per_node, left_out = obj.get("per_node"), obj.get("left_out")
    if not isinstance(per_node, dict) or not per_node or not isinstance(left_out, dict):
        raise ContractError("PRE-SELECT detail must contain per-node scores and exclusions")
    for node, value in per_node.items():
        if not isinstance(node, str) or not NODE.fullmatch(node) or not _finite_number(value):
            raise ContractError("PRE-SELECT per-node key or score is malformed")
    for node, reason in left_out.items():
        if not isinstance(node, str) or not NODE.fullmatch(node) or reason not in LEFT_OUT_REASONS:
            raise ContractError("PRE-SELECT exclusion key or reason is malformed")
    if set(per_node) & set(left_out):
        raise ContractError("PRE-SELECT node is both scored and excluded")
    if expected_nodes is not None and set(per_node) | set(left_out) != set(expected_nodes):
        raise ContractError("PRE-SELECT detail does not cover the signed node set exactly")
    expected_score = sum(float(per_node[node]) for node in sorted(per_node)) / len(per_node)
    if not math.isclose(float(values["A4"]), expected_score, rel_tol=0.0, abs_tol=1e-12):
        raise ContractError("PRE-SELECT score differs from the mean of its per-node scores")
    return _copy_json(dict(obj), "PRE-SELECT")


def accepted_review_binding(data: bytes, expected: Mapping[str, Any]) -> dict:
    """Verify a final accepted verdict plus one exact structured review binding."""
    try:
        text = data.decode("utf-8")
    except UnicodeError as exc:
        raise ContractError("independent review is not UTF-8") from exc
    bindings = []
    for match in re.finditer(r"^```json\s*\n(.*?)\n```\s*$", text, flags=re.S | re.M):
        try:
            obj = strict_json(match.group(1).encode("utf-8"), "independent review binding")
        except ContractError:
            continue
        if isinstance(obj, dict) and obj.get("schema") == REVIEW_SCHEMA:
            bindings.append(obj)
    if len(bindings) != 1:
        raise ContractError("independent review needs exactly one structured binding")
    binding = bindings[0]
    if set(binding) != {"schema", "verdict", *expected} or any(binding.get(key) != value for key, value in expected.items()):
        raise ContractError("independent review is stale or binds another object")
    if binding.get("verdict") not in ACCEPTED_VERDICTS:
        raise ContractError("independent review binding is not accepted")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines or not re.fullmatch(r"FINAL VERDICT: ACCEPTED(?: WITH MINORS)?(?: @ .+)?", lines[-1]):
        raise ContractError("independent review has no final accepted verdict")
    return binding
