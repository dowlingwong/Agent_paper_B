"""Build §4A pin files from a seed roster and a recorded environment.

The builder takes four JSON inputs: a seed roster (pilot or confirmation schema),
an environment record, the stage limits, and the durable-root record.  It derives
the campaign-arm ids from the roster and the first start's ids from its first row,
computes every file digest from the actual input files, and writes the full pin
file plus the first-pair pin file in the released JSON format.

No experiment, service, model, campaign, read or reservation is performed here.
The program is deterministic: identical inputs produce byte-identical outputs.
"""
from __future__ import annotations

import argparse
import copy
import datetime
import hashlib
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Mapping

PIN_SCHEMA = "paperb_a4_pilot_pins/v1"
ENV_SCHEMA = "paperb_a4_environment_record/v1"
ROSTER_SCHEMAS = ("paperb_a4_seed_roster/v1", "paperb_a4_confirmation_roster/v1")
ALLOWED_ARMS = ("F", "X", "L")
LIMIT_NUMBER_KEYS = (
    "pair_hours_first", "pair_hours_retry",
    "charged_runs_first", "charged_runs_retry",
    "manager_requests_first", "manager_requests_retry",
    "audit_fits", "audit_cpu_hours",
    "bounded_pair_hours_per_campaign", "manager_request_timeout_s",
)
REPO_INPUT_KEYS = ("campaign_model_source", "constants", "noise", "predeclaration", "split")


class PinBuildError(ValueError):
    """A pin build input is missing, inconsistent or unsafe."""


def _canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _strict_json(raw: bytes, what: str) -> Any:
    def pairs(items):
        out: dict[str, Any] = {}
        for key, value in items:
            if key in out:
                raise PinBuildError(f"{what}: duplicate JSON key {key!r}")
            out[key] = value
        return out

    def constant(value):
        raise PinBuildError(f"{what}: non-finite JSON constant {value!r}")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except (UnicodeDecodeError, ValueError) as exc:
        raise PinBuildError(f"{what}: invalid strict JSON: {exc}") from exc


def _read_json(path: Path, what: str) -> Any:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise PinBuildError(f"{what} unavailable: {path}: {exc}") from exc
    return _strict_json(raw, what)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    try:
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
    except OSError as exc:
        raise PinBuildError(f"cannot hash {path}: {exc}") from exc
    return h.hexdigest()


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _is_finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _tree_digest(root: Path) -> str:
    h = hashlib.sha256()
    if root.exists():
        for path in sorted(root.rglob("*")):
            if path.is_file():
                h.update(str(path.relative_to(root)).encode() + b"\0" + path.read_bytes() + b"\0")
    return h.hexdigest()


def _require_mapping(value: Any, what: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise PinBuildError(f"{what} must be a JSON object")
    return value


def _require_str(value: Any, what: str) -> str:
    if not isinstance(value, str) or not value:
        raise PinBuildError(f"{what} must be a non-empty string")
    return value


def _require_path_below(path: Path, base: Path, what: str) -> Path:
    try:
        return path.relative_to(base)
    except ValueError as exc:
        raise PinBuildError(f"{what} {path} is not under the durable root {base}") from exc


def _load_roster(path: Path) -> dict[str, Any]:
    doc = _read_json(path, "roster")
    if not isinstance(doc, Mapping):
        raise PinBuildError("roster must be a JSON object")
    if doc.get("schema") not in ROSTER_SCHEMAS:
        raise PinBuildError(f"roster schema must be one of {ROSTER_SCHEMAS}")
    declared = doc.get("roster_sha256")
    if declared is not None:
        body = {k: v for k, v in doc.items() if k != "roster_sha256"}
        if _sha256_bytes(_canonical_bytes(body)) != declared:
            raise PinBuildError("roster_sha256 differs from the canonical roster body")
    starts = doc.get("starts")
    if not isinstance(starts, list) or not starts:
        raise PinBuildError("roster.starts must be a non-empty list")
    seen_campaigns: set[str] = set()
    arm_set: set[str] | None = None
    for index, row in enumerate(starts):
        if not isinstance(row, Mapping):
            raise PinBuildError(f"roster.starts[{index}] must be an object")
        campaign_id = _require_str(row.get("campaign_id"), f"roster.starts[{index}].campaign_id")
        if campaign_id in seen_campaigns:
            raise PinBuildError(f"roster campaign_id repeated: {campaign_id}")
        seen_campaigns.add(campaign_id)
        arms = row.get("arm_order")
        if not isinstance(arms, list) or not arms:
            raise PinBuildError(f"roster.starts[{index}].arm_order must be a non-empty list")
        if any(not isinstance(a, str) or a not in ALLOWED_ARMS for a in arms):
            raise PinBuildError(
                f"roster.starts[{index}].arm_order must use arms from {ALLOWED_ARMS}")
        if len(set(arms)) != len(arms):
            raise PinBuildError(f"roster.starts[{index}].arm_order repeats an arm")
        if arm_set is None:
            arm_set = set(arms)
        elif set(arms) != arm_set:
            raise PinBuildError("every roster start must contain the same arms")
    return dict(doc)


def _roster_ids(roster: Mapping[str, Any]) -> tuple[list[str], list[str], int, list[str]]:
    starts = roster["starts"]
    arm_order_first = [str(a) for a in starts[0]["arm_order"]]
    arms: list[str] = []
    for arm in arm_order_first:
        if arm not in arms:
            arms.append(arm)
    ids: list[str] = []
    for row in starts:
        campaign_id = str(row["campaign_id"])
        for arm in row["arm_order"]:
            ids.append(f"{campaign_id}:{arm}")
    if len(ids) != len(set(ids)):
        raise PinBuildError("roster yields duplicate campaign-arm ids")
    first_pair = [f"{starts[0]['campaign_id']}:{arm}" for arm in arm_order_first]
    return ids, first_pair, len(starts), arms


def _check_outputs_new(out_full: Path, out_first: Path) -> None:
    if out_full == out_first:
        raise PinBuildError("output paths must differ")
    for path in (out_full, out_first):
        if path.exists() or path.is_symlink():
            raise PinBuildError(f"refusing existing output {path}")


def _write_exclusive(path: Path, doc: Mapping[str, Any]) -> str:
    raw = (json.dumps(doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError as exc:
        raise PinBuildError(f"refusing existing output {path}") from exc
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    return _sha256_bytes(raw)


def _local_root_path(logical: str, durable_root: Path, inspect_root: Path | None, what: str) -> Path:
    logical_path = Path(logical)
    rel = _require_path_below(logical_path, Path(durable_root), what)
    if inspect_root is not None:
        return Path(inspect_root) / rel
    return logical_path


def _local_repo_path(logical: str, inspect_repo: Path | None, repo_root: Path, what: str) -> Path:
    path = Path(logical)
    if path.is_absolute():
        return path
    base = Path(inspect_repo) if inspect_repo is not None else Path(repo_root)
    return base / path


def _hash_repo_entry(entry: Any, inspect_repo: Path | None, repo_root: Path, what: str) -> dict[str, Any]:
    if isinstance(entry, str):
        entry_doc: dict[str, Any] = {"path": entry}
    elif isinstance(entry, Mapping):
        entry_doc = copy.deepcopy(dict(entry))
    else:
        raise PinBuildError(f"{what} must be a repository path or an object with path")
    rel = _require_str(entry_doc.get("path"), f"{what}.path")
    path = _local_repo_path(rel, inspect_repo, repo_root, what)
    if not path.is_file():
        raise PinBuildError(f"{what}: repository input not found: {path}")
    computed = _sha256_file(path)
    declared = entry_doc.get("sha256")
    if declared is not None and declared != computed:
        raise PinBuildError(
            f"{what}: recorded sha256 {declared} differs from computed {computed}")
    entry_doc["sha256"] = computed
    return entry_doc


def _prepare_d3(template: Any, env: Mapping[str, Any], roots: Mapping[str, Any],
                inspect_repo: Path | None, repo_root: Path, audit_cache_root: str,
                what: str) -> dict[str, Any]:
    if not isinstance(template, Mapping):
        raise PinBuildError(f"{what} must be an object")
    d3 = copy.deepcopy(dict(template))
    for key in REPO_INPUT_KEYS:
        if key not in d3:
            raise PinBuildError(f"{what}.{key} is required")
        d3[key] = _hash_repo_entry(d3[key], inspect_repo, repo_root, f"{what}.{key}")
    if "data_cache_root" in d3 and d3["data_cache_root"] != audit_cache_root:
        raise PinBuildError(f"{what}.data_cache_root differs from roots.audit_data_cache_root")
    d3["data_cache_root"] = audit_cache_root
    route = d3.get("route")
    if not isinstance(route, Mapping):
        raise PinBuildError(f"{what}.route must be an object")
    if route.get("cpu_affinity") != env.get("cpu_affinity"):
        raise PinBuildError(f"{what}.route.cpu_affinity differs from environment.cpu_affinity")
    env_record = route.get("environment")
    if isinstance(env_record, Mapping) and "harness_commit" in env_record:
        if d3.get("harness_commit") != env_record.get("harness_commit"):
            raise PinBuildError(f"{what}: route environment harness_commit differs from harness_commit")
    return d3


def _validate_limits(raw: Any, campaigns_total: int, campaigns_first: int,
                     starts_total: int, ceiling_per_campaign: int,
                     per_start_fits: int, per_final_fits: int
                     ) -> tuple[dict[str, Any], dict[str, Any]]:
    if not isinstance(raw, Mapping):
        raise PinBuildError("limits must be a JSON object")
    limits = copy.deepcopy(dict(raw))
    for key in LIMIT_NUMBER_KEYS:
        if key == "bounded_pair_hours_per_campaign" and key not in limits:
            continue
        value = limits.get(key)
        if not _is_finite_number(value) or float(value) < 0:
            raise PinBuildError(f"limits.{key} must be a non-negative finite number")
    if "bounded_pair_hours_per_campaign" not in limits:
        if float(limits["pair_hours_first"]) <= 0:
            raise PinBuildError("limits.pair_hours_first must be positive")
        limits["bounded_pair_hours_per_campaign"] = float(limits["pair_hours_first"]) / campaigns_total
    if float(limits["bounded_pair_hours_per_campaign"]) <= 0:
        raise PinBuildError("limits.bounded_pair_hours_per_campaign must be positive")
    if float(limits["pair_hours_first"]) > 0:
        expected = float(limits["pair_hours_first"]) / campaigns_total
        if not math.isclose(float(limits["bounded_pair_hours_per_campaign"]), expected,
                            rel_tol=1e-12, abs_tol=1e-15):
            raise PinBuildError(
                "limits.bounded_pair_hours_per_campaign must equal pair_hours_first / campaigns")
    if "max_attempts" not in limits:
        limits["max_attempts"] = 2
    if type(limits["max_attempts"]) is not int or not 1 <= limits["max_attempts"] <= 2:
        raise PinBuildError("limits.max_attempts must be 1 or 2")
    if "manager_request_timeout_s" not in limits:
        raise PinBuildError("limits.manager_request_timeout_s is required")
    if float(limits["manager_request_timeout_s"]) <= 0:
        raise PinBuildError("limits.manager_request_timeout_s must be positive")
    ceiling_total = ceiling_per_campaign * campaigns_total
    plan_total = per_start_fits * starts_total + per_final_fits * campaigns_total
    fits = int(limits["audit_fits"])
    if fits == ceiling_total:
        first_fits = ceiling_per_campaign * campaigns_first
    elif fits == plan_total:
        first_fits = per_start_fits + per_final_fits * campaigns_first
    else:
        raise PinBuildError(
            f"limits.audit_fits must equal the audit-fit ceiling {ceiling_total} "
            f"or the planned audit fits {plan_total} for {campaigns_total} campaigns")
    first_limits = copy.deepcopy(limits)
    first_limits["audit_fits"] = first_fits
    return limits, first_limits


def _storage_doc(roots: Mapping[str, Any], limits: Mapping[str, Any],
                 first_limits: Mapping[str, Any],
                 campaigns_total: int, campaigns_first: int,
                 starts_total: int, base_limits: Mapping[str, Any],
                 accounting: Mapping[str, int], rates: Mapping[str, Any],
                 inspect_root: Path | None) -> dict[str, Any]:
    durable_root = _require_str(roots.get("durable_root"), "roots.durable_root")
    storage_snapshot = roots.get("storage")
    if storage_snapshot is None:
        base = Path(inspect_root) if inspect_root is not None else Path(durable_root)
        try:
            st = os.statvfs(base)
        except OSError as exc:
            raise PinBuildError(f"cannot measure storage on {base}: {exc}") from exc
        storage_snapshot = {
            "checked_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "free_bytes": int(st.f_bavail) * int(st.f_frsize),
            "free_entries": int(st.f_favail),
            "filesystem": roots.get("filesystem", "local disk"),
        }
    if not isinstance(storage_snapshot, Mapping):
        raise PinBuildError("roots.storage must be an object when provided")
    checked_utc = _require_str(storage_snapshot.get("checked_utc"), "roots.storage.checked_utc")
    free_bytes = storage_snapshot.get("free_bytes")
    free_entries = storage_snapshot.get("free_entries")
    if type(free_bytes) is not int or free_bytes < 0:
        raise PinBuildError("roots.storage.free_bytes must be a non-negative integer")
    if type(free_entries) is not int or free_entries < 0:
        raise PinBuildError("roots.storage.free_entries must be a non-negative integer")
    filesystem = storage_snapshot.get("filesystem", "local disk")
    if not isinstance(filesystem, str) or not filesystem:
        raise PinBuildError("roots.storage.filesystem must be a non-empty string")

    per_campaign = _require_mapping(rates.get("per_campaign"), "environment.storage_rates.per_campaign")
    fit_source = _require_mapping(rates.get("per_audit_fit_source"),
                                  "environment.storage_rates.per_audit_fit_source")
    cp_bytes = per_campaign.get("bytes")
    cp_entries = per_campaign.get("entries")
    fit_total = fit_source.get("total_fits")
    fit_bytes = fit_source.get("total_bytes")
    fit_entries = fit_source.get("total_entries")
    for label, value in (("per_campaign.bytes", cp_bytes), ("per_campaign.entries", cp_entries),
                         ("per_audit_fit_source.total_fits", fit_total),
                         ("per_audit_fit_source.total_bytes", fit_bytes),
                         ("per_audit_fit_source.total_entries", fit_entries)):
        if type(value) is not int or value <= 0:
            raise PinBuildError(f"environment.storage_rates.{label} must be a positive integer")

    per_start = accounting.get("per_start_fits")
    per_final = accounting.get("per_campaign_final_fits")
    per_ceiling = accounting.get("per_campaign_ceiling")
    for label, value in (("per_start_fits", per_start),
                         ("per_campaign_final_fits", per_final),
                         ("per_campaign_ceiling", per_ceiling)):
        if type(value) is not int or value <= 0:
            raise PinBuildError(f"environment.audit_fit_accounting.{label} must be a positive integer")

    def projection(campaigns: int, audit_fits: int) -> dict[str, int]:
        need_bytes = campaigns * cp_bytes + math.ceil(audit_fits * fit_bytes / fit_total)
        need_entries = campaigns * cp_entries + math.ceil(audit_fits * fit_entries / fit_total)
        return {
            "audit_fits": audit_fits,
            "bytes": need_bytes,
            "campaigns": campaigns,
            "entries": need_entries,
            "required_free_bytes_twice": 2 * need_bytes,
            "required_free_entries_twice": 2 * need_entries,
        }

    full_fits = int(limits["audit_fits"])
    first_fits = int(first_limits["audit_fits"])
    plan_fits = per_start * starts_total + per_final * campaigns_total
    first_plan_fits = per_start + per_final * campaigns_first
    ceiling_total = per_ceiling * campaigns_total
    first_ceiling = per_ceiling * campaigns_first
    accounting_text = (
        f"{per_start} fits per shared start configuration + {per_final} fits per campaign final "
        f"configuration; plan {plan_fits}={per_start}*({starts_total}+{campaigns_total}) and "
        f"{first_plan_fits}={per_start}*(1+{campaigns_first}); ceiling {ceiling_total}/{first_ceiling}"
    )
    note = roots.get("storage_note") or (
        f"All durable writes, pins, inputs, sidecar base model, data cache, output, locks and "
        f"receipts are under {durable_root}; worker env, pydeps, harness and frozen sidecar "
        f"artefacts are read in place from /ceph; nothing under /ceph/dwong is written."
    )
    if not isinstance(note, str) or not note:
        raise PinBuildError("roots.storage_note must be a non-empty string when provided")
    return {
        "checked_utc": checked_utc,
        "command_free_bytes": (
            f'python3 -c \'import os; s=os.statvfs("{durable_root}"); '
            f'print(s.f_bavail*s.f_frsize)\''),
        "command_free_entries": (
            f'python3 -c \'import os; s=os.statvfs("{durable_root}"); print(s.f_favail)\''),
        "filesystem": filesystem,
        "first_pair_projection": projection(campaigns_first, first_fits),
        "free_bytes": free_bytes,
        "free_entries": free_entries,
        "full_projection": projection(campaigns_total, full_fits),
        "note": note,
        "per_audit_fit_source": {
            "accounting": accounting_text,
            "total_bytes": fit_bytes,
            "total_entries": fit_entries,
            "total_fits": fit_total,
        },
        "per_campaign": {"bytes": cp_bytes, "entries": cp_entries},
        "root": durable_root,
        "schema": "paperb_a4_storage/v1",
        "start_check": {
            "multiplier": 2,
            "prints": ["free_bytes", "free_entries"],
            "rule": "free_bytes >= 2*remaining_need_bytes and free_entries >= 2*remaining_need_entries",
            "script": f"{durable_root}/a4_start_check.py",
            "when": "before the first start and before every resume",
        },
    }


def build_pins(roster_path: Path, environment_path: Path, limits_path: Path,
               roots_path: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Return the full and first-pair pin documents plus a compact summary."""
    roster_sha = _sha256_file(roster_path)
    roster = _load_roster(roster_path)
    ids, first_ids, starts_total, arms = _roster_ids(roster)
    campaigns_total = len(ids)
    campaigns_first = len(first_ids)

    env = _read_json(environment_path, "environment")
    if not isinstance(env, Mapping):
        raise PinBuildError("environment must be a JSON object")
    if env.get("schema") != ENV_SCHEMA:
        raise PinBuildError(f"environment.schema must be {ENV_SCHEMA!r}")
    code_commit = _require_str(env.get("code_commit"), "environment.code_commit")
    if len(code_commit) != 40 or any(c not in "0123456789abcdef" for c in code_commit):
        raise PinBuildError("environment.code_commit must be a full 40-hex commit")
    for key in ("cpu_affinity", "cpu_affinity_list", "lease_scope", "memory", "runtime",
                "a4_pins", "audit_worker", "audit_thread_vars", "d3",
                "storage_rates", "audit_fit_accounting"):
        if key not in env:
            raise PinBuildError(f"environment.{key} is required")
    if not isinstance(env["cpu_affinity_list"], list) or not env["cpu_affinity_list"]:
        raise PinBuildError("environment.cpu_affinity_list must be a non-empty list")
    a4_env = _require_mapping(env["a4_pins"], "environment.a4_pins")
    sidecar = a4_env.get("sidecar")
    if not isinstance(sidecar, Mapping):
        raise PinBuildError("environment.a4_pins.sidecar must be an object")
    for key in ("expected_digest", "url"):
        _require_str(sidecar.get(key), f"environment.a4_pins.sidecar.{key}")

    roots = _read_json(roots_path, "roots")
    if not isinstance(roots, Mapping):
        raise PinBuildError("roots must be a JSON object")
    required_root_keys = (
        "durable_root", "batch_output_root", "repo_root", "harness_root",
        "observed_path", "lease_lock_dir", "lease_record_dir",
        "x_model_path", "roster_path", "donor_counts_path", "folds_path",
        "launch_wrapper_path", "lease_runner_path", "audit_data_cache_root",
        "clientdeps",
    )
    for key in required_root_keys:
        if key not in roots:
            raise PinBuildError(f"roots.{key} is required")
    durable_root = Path(_require_str(roots["durable_root"], "roots.durable_root"))
    inspect_root = roots.get("inspect_root")
    inspect_root_path = Path(inspect_root) if isinstance(inspect_root, str) and inspect_root else None
    inspect_repo = roots.get("inspect_repo")
    inspect_repo_path = Path(inspect_repo) if isinstance(inspect_repo, str) and inspect_repo else None
    repo_root = Path(_require_str(roots["repo_root"], "roots.repo_root"))
    if inspect_root_path is not None and not inspect_root_path.is_dir():
        raise PinBuildError(f"roots.inspect_root is not a directory: {inspect_root_path}")
    if inspect_repo_path is not None and not inspect_repo_path.is_dir():
        raise PinBuildError(f"roots.inspect_repo is not a directory: {inspect_repo_path}")

    limits_raw = _read_json(limits_path, "limits")
    accounting = _require_mapping(env["audit_fit_accounting"], "environment.audit_fit_accounting")
    ceiling = accounting.get("per_campaign_ceiling")
    per_start_fits = accounting.get("per_start_fits")
    per_final_fits = accounting.get("per_campaign_final_fits")
    for label, value in (("per_campaign_ceiling", ceiling),
                         ("per_start_fits", per_start_fits),
                         ("per_campaign_final_fits", per_final_fits)):
        if type(value) is not int or value <= 0:
            raise PinBuildError(
                f"environment.audit_fit_accounting.{label} must be a positive integer")
    full_limits, first_limits = _validate_limits(
        limits_raw, campaigns_total, campaigns_first, starts_total,
        ceiling, per_start_fits, per_final_fits)

    def root_file(logical_key: str) -> tuple[Path, Path, str]:
        logical = Path(_require_str(roots[logical_key], f"roots.{logical_key}"))
        local = _local_root_path(str(logical), durable_root, inspect_root_path,
                                 f"roots.{logical_key}")
        if not local.is_file():
            raise PinBuildError(f"roots.{logical_key}: file not found: {local}")
        return logical, local, _sha256_file(local)

    roster_logical, roster_local, roster_digest = root_file("roster_path")
    if roster_local.resolve() != roster_path.resolve():
        # The roster hashed into seed_registry must be the exact roster input.
        if _sha256_file(roster_local) != roster_sha:
            raise PinBuildError("roots.roster_path differs from the roster input file")
    x_logical, x_local, x_digest = root_file("x_model_path")
    donor_logical, donor_local, donor_digest = root_file("donor_counts_path")
    folds_logical, folds_local, folds_digest = root_file("folds_path")
    wrapper_logical, wrapper_local, wrapper_digest = root_file("launch_wrapper_path")
    lease_logical, lease_local, lease_digest = root_file("lease_runner_path")

    clientdeps = _require_mapping(roots["clientdeps"], "roots.clientdeps")
    for key in ("path", "list_path"):
        _require_str(clientdeps.get(key), f"roots.clientdeps.{key}")
    list_logical = Path(str(clientdeps["list_path"]))
    list_local = _local_root_path(str(list_logical), durable_root, inspect_root_path,
                                  "roots.clientdeps.list_path")
    if not list_local.is_file():
        raise PinBuildError(f"roots.clientdeps.list_path: file not found: {list_local}")
    list_raw = list_local.read_bytes()
    list_digest = _sha256_bytes(list_raw)
    file_count = len([line for line in list_raw.decode("utf-8", errors="strict").splitlines()
                      if line.strip()])
    if file_count <= 0:
        raise PinBuildError("roots.clientdeps.list_path is empty")

    audit_cache_root = _require_str(roots["audit_data_cache_root"], "roots.audit_data_cache_root")
    d3_env = env["d3"]
    d3_doc = _prepare_d3(d3_env, env, roots, inspect_repo_path, repo_root,
                         audit_cache_root, "environment.d3")
    d3_templates_doc = None
    if "d3_templates" in env and env["d3_templates"] is not None:
        templates_raw = _require_mapping(env["d3_templates"], "environment.d3_templates")
        d3_templates_doc = {}
        for arm, template in templates_raw.items():
            if arm not in ALLOWED_ARMS:
                raise PinBuildError(f"environment.d3_templates has unknown arm {arm!r}")
            d3_templates_doc[str(arm)] = _prepare_d3(
                template, env, roots, inspect_repo_path, repo_root,
                audit_cache_root, f"environment.d3_templates.{arm}")
    if "L" in arms and (not d3_templates_doc or "L" not in d3_templates_doc):
        raise PinBuildError(
            "roster contains arm L but environment.d3_templates lacks the released L template")
    if d3_templates_doc is not None and not d3_templates_doc:
        d3_templates_doc = None

    openml_nodes = [str(node) for node in d3_doc.get("nodes") or [] if str(node).startswith("openml_")]
    env_caches = env.get("audit_data_caches")
    env_trees: dict[str, str] = {}
    if isinstance(env_caches, Mapping) and isinstance(env_caches.get("tree_sha256"), Mapping):
        env_trees = {str(k): str(v) for k, v in env_caches["tree_sha256"].items()}
    trees: dict[str, str] = {}
    cache_rel = _require_path_below(Path(audit_cache_root), durable_root,
                                    "roots.audit_data_cache_root")
    cache_inspect_base = (inspect_root_path / cache_rel) if inspect_root_path is not None else Path(audit_cache_root)
    for node in openml_nodes:
        candidate = cache_inspect_base / node / "data_cache"
        computed = _tree_digest(candidate) if candidate.is_dir() and any(candidate.rglob("*")) else None
        expected = env_trees.get(node)
        if computed is not None and expected is not None and computed != expected:
            raise PinBuildError(
                f"audit data cache digest for {node} differs: computed {computed}, recorded {expected}")
        digest = computed if computed is not None else expected
        if digest is None:
            raise PinBuildError(
                f"no audit data cache digest for {node}: provide cache files or environment record")
        trees[node] = digest
    for node, digest in env_trees.items():
        if node in trees and trees[node] != digest:
            raise PinBuildError(f"audit data cache digest mismatch for {node}")
        trees.setdefault(node, digest)

    storage_doc = _storage_doc(roots, full_limits, first_limits, campaigns_total, campaigns_first,
                               starts_total, limits_raw, accounting, env["storage_rates"],
                               inspect_root_path)

    def make_doc(admissible_ids: list[str], limits: Mapping[str, Any]) -> dict[str, Any]:
        doc: dict[str, Any] = {
            "schema": PIN_SCHEMA,
            "code_commit": code_commit,
            "d3": d3_doc,
            "audit_worker": copy.deepcopy(dict(_require_mapping(env["audit_worker"], "environment.audit_worker"))),
            "audit_data_caches": {"root": audit_cache_root, "tree_sha256": dict(trees)},
            "audit_thread_vars": copy.deepcopy(dict(_require_mapping(env["audit_thread_vars"], "environment.audit_thread_vars"))),
            "a4_pins": {
                "sidecar": copy.deepcopy(dict(sidecar)),
                "x_model": {"path": str(x_logical), "sha256": x_digest},
            },
            "runtime": copy.deepcopy(dict(_require_mapping(env["runtime"], "environment.runtime"))),
            "memory": copy.deepcopy(dict(_require_mapping(env["memory"], "environment.memory"))),
            "limits": copy.deepcopy(dict(limits)),
            "bindings": {
                "donor_counts": {"path": str(donor_logical), "sha256": donor_digest},
                "folds": {"path": str(folds_logical), "sha256": folds_digest},
                "seed_registry": {"path": str(roster_logical), "sha256": roster_digest},
                "x_model": {"path": str(x_logical), "sha256": x_digest},
            },
            "admissible_campaign_ids": list(admissible_ids),
            "first_pair_campaign_ids": list(first_ids),
            "repo_root": str(repo_root),
            "harness_root": str(_require_str(roots["harness_root"], "roots.harness_root")),
            "observed_path": str(_require_str(roots["observed_path"], "roots.observed_path")),
            "durable_root": str(durable_root),
            "batch_output_root": str(_require_str(roots["batch_output_root"], "roots.batch_output_root")),
            "lease_lock_dir": str(_require_str(roots["lease_lock_dir"], "roots.lease_lock_dir")),
            "lease_record_dir": str(_require_str(roots["lease_record_dir"], "roots.lease_record_dir")),
            "lease_scope": _require_str(env["lease_scope"], "environment.lease_scope"),
            "cpu_affinity": _require_str(env["cpu_affinity"], "environment.cpu_affinity"),
            "cpu_affinity_list": copy.deepcopy(list(env["cpu_affinity_list"])),
            "launch_wrapper": {"path": str(wrapper_logical), "sha256": wrapper_digest},
            "lease_runner": {"path": str(lease_logical), "sha256": lease_digest},
            "clientdeps": {
                "file_count": file_count,
                "list_path": str(list_logical),
                "path": _require_str(clientdeps["path"], "roots.clientdeps.path"),
                "sha256": list_digest,
            },
            "durable_root_storage": copy.deepcopy(storage_doc),
            "storage": copy.deepcopy(storage_doc),
        }
        if d3_templates_doc is not None:
            doc["d3_templates"] = copy.deepcopy(d3_templates_doc)
        for key in ("durable_copy_root", "allowed_durable_roots", "durable_roots"):
            if key in roots:
                value = roots[key]
                if key == "durable_copy_root":
                    doc[key] = _require_str(value, "roots.durable_copy_root")
                else:
                    if not isinstance(value, list) or any(not isinstance(v, str) or not v for v in value):
                        raise PinBuildError(f"roots.{key} must be a list of non-empty strings")
                    doc[key] = list(value)
        return doc

    full_doc = make_doc(ids, full_limits)
    first_doc = make_doc(first_ids, first_limits)
    summary = {
        "schema": "paperb_a4_pin_build_summary/v1",
        "roster_sha256": roster_sha,
        "roster_schema": roster.get("schema"),
        "starts": starts_total,
        "arms": arms,
        "admissible_count": campaigns_total,
        "first_pair_campaign_ids": first_ids,
        "pins_full_sha256": _sha256_bytes(
            (json.dumps(full_doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")),
        "pins_first_pair_sha256": _sha256_bytes(
            (json.dumps(first_doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")),
        "bindings": full_doc["bindings"],
        "launch_wrapper_sha256": wrapper_digest,
        "lease_runner_sha256": lease_digest,
        "limits_full": full_limits,
        "limits_first_pair": first_limits,
    }
    return full_doc, first_doc, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roster", type=Path, required=True)
    parser.add_argument("--environment", type=Path, required=True)
    parser.add_argument("--limits", type=Path, required=True)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--out-full", type=Path, required=True)
    parser.add_argument("--out-first-pair", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        _check_outputs_new(args.out_full, args.out_first_pair)
        full_doc, first_doc, summary = build_pins(
            args.roster, args.environment, args.limits, args.roots)
        full_sha = _write_exclusive(args.out_full, full_doc)
        first_sha = _write_exclusive(args.out_first_pair, first_doc)
    except PinBuildError as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    summary["out_full"] = str(args.out_full)
    summary["out_first_pair"] = str(args.out_first_pair)
    summary["written_sha256"] = {"pins_full": full_sha, "pins_first_pair": first_sha}
    print(json.dumps(summary, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
