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
DECIDED_MODEL_SHA256 = "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75"
DECIDED_SERVER_SHA256 = "1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609"
MIN_ADMISSION_FREE_MIB = 34 * 1024
ADMISSION_SCHEMA = "r1_c3_a4_admission/v1"
ADMISSION_KEYS = {"schema", "pass", "gpu_uuid", "gpu_name", "driver", "free_memory_mib",
                  "admission_floor_mib", "signed_admission_min_free_mib", "preflight_peak_mib",
                  "preflight_measurement", "co_tenant_count", "co_tenant_memory_mib", "checked_utc"}
PREFLIGHT_MEASUREMENT_SCHEMA = "r1_c3_a4_preflight_measurement/v1"
PREFLIGHT_MEASUREMENT_KEYS = {"schema", "pass", "gpu_uuid", "peak_mib", "admission_min_free_mib",
                             "model_sha256", "server_sha256", "template_sha256", "checked_utc"}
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


def _flag_values(flags: list[str], *names: str) -> list[str]:
    values = []
    for index, flag in enumerate(flags):
        for name in names:
            if flag == name:
                if index + 1 >= len(flags):
                    raise ContractError(f"runtime {name} lacks a value")
                values.append(flags[index + 1])
            elif flag.startswith(name + "="):
                values.append(flag.split("=", 1)[1])
    return values


def _chat_template_flag(flags: list[str]) -> dict:
    values = []
    for index, flag in enumerate(flags):
        if flag == "--chat-template-kwargs":
            if index + 1 >= len(flags):
                raise ContractError("runtime --chat-template-kwargs lacks a value")
            values.append(flags[index + 1])
        elif flag.startswith("--chat-template-kwargs="):
            values.append(flag.split("=", 1)[1])
    if len(values) != 1:
        raise ContractError("runtime flags need exactly one --chat-template-kwargs")
    try:
        parsed = json.loads(values[0])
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
    if _flag_values(flags, "-m", "--model") != [out["model"]]:
        raise ContractError("runtime flags must bind the exact model path with one -m/--model")
    if _flag_values(flags, "--host", "--hostname") != ["127.0.0.1"]:
        raise ContractError("runtime flags must bind the loopback host exactly once")
    ports = _flag_values(flags, "--port")
    if len(ports) != 1 or not ports[0].isdigit() or not 0 < int(ports[0]) < 65536:
        raise ContractError("runtime flags must bind one valid loopback port")
    for name, expected in (("-c", "32768"), ("-ngl", "999"), ("-np", "1")):
        values = _flag_values(flags, name)
        if values != [expected]:
            raise ContractError(f"runtime flags lack exactly one signed {name} {expected}")
    for short, long in (("-ctk", "--cache-type-k"), ("-ctv", "--cache-type-v")):
        values = _flag_values(flags, short, long)
        if values != ["q8_0"]:
            raise ContractError(f"runtime flags lack exactly one signed {short}/{long} q8_0")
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


def _measured_floor(peak: float) -> int:
    return max(MIN_ADMISSION_FREE_MIB, math.ceil(float(peak) + 4 * 1024))


def _admission_floor(runtime: Mapping[str, Any], peak: float) -> int:
    return max(int(runtime["admission_min_free_mib"]), _measured_floor(peak))


def validate_measurement(receipt: Any, *, gpu_uuid: str, runtime: Mapping[str, Any],
                         preflight_peak_mib: Any) -> float:
    """Validate the values-free preflight measurement that fixes the admission floor."""
    if not isinstance(receipt, dict) or set(receipt) != PREFLIGHT_MEASUREMENT_KEYS or \
            receipt.get("schema") != PREFLIGHT_MEASUREMENT_SCHEMA or receipt.get("pass") is not True or \
            receipt.get("gpu_uuid") != gpu_uuid:
        raise ContractError("measured preflight receipt is malformed or names another card")
    peak = receipt.get("peak_mib")
    if not _finite_number(peak) or peak < 0:
        raise ContractError("measured preflight peak is invalid")
    measured_floor = _measured_floor(float(peak))
    if receipt.get("admission_min_free_mib") != measured_floor or \
            runtime["admission_min_free_mib"] < measured_floor:
        raise ContractError("signed admission floor is below max(34 GiB, measured peak + 4 GiB)")
    if any(receipt.get(key) != runtime[key] for key in ("model_sha256", "server_sha256", "template_sha256")):
        raise ContractError("measured preflight receipt names another runtime build")
    if not _finite_number(preflight_peak_mib) or float(preflight_peak_mib) != float(peak):
        raise ContractError("--preflight-peak-mib differs from the measured preflight receipt")
    utc_datetime(receipt.get("checked_utc"))
    return float(peak)


def validate_admission(receipt: Any, *, gpu_uuid: str, runtime: Mapping[str, Any],
                       preflight_peak_mib: Any, measurement_pin: Mapping[str, Any]) -> dict:
    """Validate one pre-load admission receipt and its measured-peak binding."""
    if not isinstance(receipt, dict) or set(receipt) != ADMISSION_KEYS or \
            receipt.get("schema") != ADMISSION_SCHEMA or receipt.get("pass") is not True or \
            receipt.get("gpu_uuid") != gpu_uuid:
        raise ContractError("A4 admission receipt is malformed or names another card")
    if not isinstance(measurement_pin, Mapping) or set(measurement_pin) != {"path", "sha256"} or \
            not isinstance(measurement_pin.get("path"), str) or not measurement_pin["path"] or \
            not isinstance(measurement_pin.get("sha256"), str) or not HEX.fullmatch(measurement_pin["sha256"]):
        raise ContractError("A4 admission receipt lacks a valid preflight measurement pin")
    peak = receipt.get("preflight_peak_mib")
    if not _finite_number(peak) or peak < 0 or not _finite_number(preflight_peak_mib) or \
            float(preflight_peak_mib) != float(peak):
        raise ContractError("A4 admission peak differs from the measured preflight peak")
    floor = _admission_floor(runtime, float(peak))
    if receipt.get("admission_floor_mib") != floor or \
            receipt.get("signed_admission_min_free_mib") != runtime["admission_min_free_mib"] or \
            runtime["admission_min_free_mib"] < _measured_floor(float(peak)) or \
            receipt.get("preflight_measurement") != dict(measurement_pin):
        raise ContractError("A4 admission receipt does not bind the measured peak and signed floor")
    if not _finite_number(receipt.get("free_memory_mib")) or receipt["free_memory_mib"] < floor:
        raise ContractError("A4 admission receipt violates the signed Ada admission floor")
    if not _is_int(receipt.get("co_tenant_count")) or receipt["co_tenant_count"] < 0 or \
            not _finite_number(receipt.get("co_tenant_memory_mib")) or receipt["co_tenant_memory_mib"] < 0:
        raise ContractError("A4 admission receipt has invalid co-tenant evidence")
    utc_datetime(receipt.get("checked_utc"))
    return _copy_json(dict(receipt), "A4 admission receipt")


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


def review_binding(data: bytes) -> dict:
    """Parse one accepted structured review binding and its final verdict."""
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
    if binding.get("verdict") not in ACCEPTED_VERDICTS:
        raise ContractError("independent review binding is not accepted")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines or not re.fullmatch(r"FINAL VERDICT: ACCEPTED(?: WITH MINORS)?(?: @ .+)?", lines[-1]):
        raise ContractError("independent review has no final accepted verdict")
    return binding


def accepted_review_binding(data: bytes, expected: Mapping[str, Any]) -> dict:
    """Verify a final accepted verdict plus one exact structured review binding."""
    binding = review_binding(data)
    if set(binding) != {"schema", "verdict", *expected} or any(binding.get(key) != value for key, value in expected.items()):
        raise ContractError("independent review is stale or binds another object")
    return binding
