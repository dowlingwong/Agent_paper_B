"""Build §4F pin files from the roster, frozen arm pins, locked refits and roots.

Tier-2 preparation for ``local/20261219-74``.  The builder reuses the released
§4A pin-format helpers (strict JSON, path confinement, digest checks, exclusive
writes) without modifying any §4A file, and adds the §4F four-arm contract:

* arms K (Kev-Decision), P (Kev-Pred), L (fitted LADDER), X (History-only);
* full pins for all 4N campaigns and a first-start pin for the first four
  campaigns (outcome-blind technical checkpoint);
* the two locked refit configurations and source-only lineage bound by digest;
* task scales and scoring rules frozen in the pin document;
* storage projections from the released formula and the §4F caps.

No experiment, fit, service, launch, read or reservation is performed here.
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
from typing import Any, Mapping, Sequence

from r1.c3 import a4_pin_builder as A4P
from r1.c3 import b4f_roster as R

PIN_SCHEMA = "paperb_b4f_pins/v1"
ENV_SCHEMA = "paperb_b4f_environment_record/v1"
ENV_REQUIRED = (
    "code_commit", "runtime", "memory", "cpu_affinity", "cpu_affinity_list",
    "lease_scope", "arm_pins", "storage_rates",
)
ROOT_REQUIRED = (
    "durable_root", "batch_output_root", "repo_root", "harness_root",
    "observed_path", "lease_lock_dir", "lease_record_dir",
    "launch_wrapper_path", "lease_runner_path", "audit_data_cache_root",
    "clientdeps",
)
LIMIT_REQUIRED = (
    "gpu_hours_engineering", "gpu_hours_refits", "gpu_hours_campaigns",
    "audit_cpu_hours", "charged_runs", "manager_requests", "audit_fits",
    "max_attempts", "manager_request_timeout_s",
)
FROZEN_SCORING_CONFIG = {
    "primary_contrast": ["K", "P"],
    "reference_arms": ["L", "X"],
    "audit_k": R.AUDIT_K,
    "practical_margin": R.PRACTICAL_MARGIN,
    "alpha": R.ALPHA,
    "descriptive_only": True,
    "equivalence_claim": False,
    "oriented": "final_minus_start",
    "divide_once_by_sigma_node": True,
    "paired_audit_seeds_per_start": R.AUDIT_K,
}


class PinBuildError(A4P.PinBuildError):
    """A §4F pin build input is missing, inconsistent or unsafe."""


def _read_json(path: Path, what: str) -> Any:
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise PinBuildError(f"{what} unavailable: {path}: {exc}") from exc
    return A4P._strict_json(raw, what)


def _validate_environment(env: Mapping[str, Any], *, inspect_repo: Path | None,
                          repo_root: Path, durable_root: Path,
                          inspect_root: Path | None) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    for key in ENV_REQUIRED:
        if key not in env:
            raise PinBuildError(f"environment.{key} is required")
    code_commit = A4P._require_str(env.get("code_commit"), "environment.code_commit")
    if len(code_commit) != 40 or any(c not in "0123456789abcdef" for c in code_commit):
        raise PinBuildError("environment.code_commit must be a full 40-hex commit")
    if not isinstance(env["cpu_affinity_list"], list) or not env["cpu_affinity_list"]:
        raise PinBuildError("environment.cpu_affinity_list must be a non-empty list")
    A4P._require_str(env["cpu_affinity"], "environment.cpu_affinity")
    A4P._require_str(env["lease_scope"], "environment.lease_scope")
    for key in ("runtime", "memory"):
        A4P._require_mapping(env[key], f"environment.{key}")
    try:
        policy_report = R.check_policy_identities(env["arm_pins"], require_released_hashes=True)
    except R.RosterError as exc:
        raise PinBuildError(str(exc)) from exc

    def resolve_file(pin: Mapping[str, Any], what: str) -> dict[str, Any]:
        logical = A4P._require_str(pin.get("path"), f"{what}.path")
        declared = A4P._require_str(pin.get("sha256"), f"{what}.sha256")
        if len(declared) != 64:
            raise PinBuildError(f"{what}.sha256 must be a full SHA-256")
        path = Path(logical)
        if path.is_absolute():
            try:
                rel = path.relative_to(durable_root)
            except ValueError as exc:
                raise PinBuildError(
                    f"{what} absolute path {path} is outside durable root {durable_root}") from exc
            local = (inspect_root / rel) if inspect_root is not None else path
        else:
            local = A4P._local_repo_path(logical, inspect_repo, repo_root, what)
        if not local.is_file():
            raise PinBuildError(f"{what}: file not found: {local}")
        actual = A4P._sha256_file(local)
        if actual != declared:
            raise PinBuildError(f"{what}: recorded sha256 {declared} differs from computed {actual}")
        return {"path": logical, "sha256": actual}

    verified_arms: dict[str, Any] = {}
    for arm in ("K", "P"):
        doc = copy.deepcopy(dict(env["arm_pins"][arm]))
        doc["model"] = resolve_file(doc["model"], f"environment.arm_pins.{arm}.model")
        verified_arms[arm] = doc
    for arm, key in (("L", "constants"), ("X", "model")):
        doc = copy.deepcopy(dict(env["arm_pins"][arm]))
        doc[key] = resolve_file(doc[key], f"environment.arm_pins.{arm}.{key}")
        verified_arms[arm] = doc
    # Re-check identities on the verified file digests (defensive against a race).
    try:
        policy_report = R.check_policy_identities(verified_arms, require_released_hashes=True)
    except R.RosterError as exc:
        raise PinBuildError(str(exc)) from exc
    ladder_local = verified_arms["L"]["constants"]["path"]
    if Path(ladder_local).is_absolute():
        ladder_local_path = Path(ladder_local)
    else:
        ladder_local_path = A4P._local_repo_path(ladder_local, inspect_repo, repo_root, "arm_pins.L.constants")
    try:
        scales = R.load_task_scales(ladder_local_path, expected_sha256=R.LADDER_CONSTANTS_SHA256)
    except R.RosterError as exc:
        raise PinBuildError(str(exc)) from exc
    scoring = R.check_scoring_rules(FROZEN_SCORING_CONFIG)
    return verified_arms, policy_report, {"scales": scales, "scoring": scoring}


def _validate_limits(raw: Any, n: int) -> tuple[dict[str, Any], dict[str, Any]]:
    if not isinstance(raw, Mapping):
        raise PinBuildError("limits must be a JSON object")
    for key in LIMIT_REQUIRED:
        if key not in raw:
            raise PinBuildError(f"limits.{key} is required")
    limits = copy.deepcopy(dict(raw))
    for key in LIMIT_REQUIRED:
        value = limits[key]
        if key == "max_attempts":
            if type(value) is not int or not 1 <= value <= 2:
                raise PinBuildError("limits.max_attempts must be 1 or 2")
        elif key == "audit_fits":
            if type(value) is not int or value < 0:
                raise PinBuildError("limits.audit_fits must be a non-negative integer")
        elif not A4P._is_finite_number(value) or float(value) < 0:
            raise PinBuildError(f"limits.{key} must be a non-negative finite number")
    campaigns_total = 4 * n
    if float(limits["gpu_hours_engineering"]) > R.CAP_GPU_HOURS_ENGINEERING + 1e-12:
        raise PinBuildError("limits.gpu_hours_engineering exceeds the 2 GPU-h cap")
    if float(limits["gpu_hours_refits"]) > R.CAP_GPU_HOURS_REFITS + 1e-12:
        raise PinBuildError("limits.gpu_hours_refits exceeds the 2 GPU-h cap")
    if float(limits["gpu_hours_campaigns"]) > R.CAP_GPU_HOURS_CAMPAIGNS + 1e-12:
        raise PinBuildError("limits.gpu_hours_campaigns exceeds the 260 GPU-h cap")
    if float(limits["audit_cpu_hours"]) > R.CAP_AUDIT_CPU_HOURS + 1e-12:
        raise PinBuildError("limits.audit_cpu_hours exceeds the 48 CPU-h cap")
    if limits["audit_fits"] != R.AUDIT_FITS_PER_START * n:
        raise PinBuildError(
            f"limits.audit_fits must equal 50 per start = {R.AUDIT_FITS_PER_START * n} for N={n}")
    if limits["audit_fits"] > R.AUDIT_FITS_PER_START * R.MAX_STARTS:
        raise PinBuildError("limits.audit_fits exceeds the 18,200 ceiling")
    if float(limits["charged_runs"]) > R.CAP_RUNS_PER_CAMPAIGN * campaigns_total:
        raise PinBuildError("limits.charged_runs exceeds 20 runs per campaign")
    if float(limits["manager_requests"]) > R.CAP_MANAGER_CALLS_PER_CAMPAIGN * campaigns_total:
        raise PinBuildError("limits.manager_requests exceeds 80 calls per campaign")
    if float(limits["manager_request_timeout_s"]) <= 0:
        raise PinBuildError("limits.manager_request_timeout_s must be positive")
    first = copy.deepcopy(limits)
    first["audit_fits"] = R.AUDIT_FITS_PER_START
    first["charged_runs"] = min(float(limits["charged_runs"]), float(R.CAP_RUNS_PER_CAMPAIGN * 4))
    first["manager_requests"] = min(
        float(limits["manager_requests"]), float(R.CAP_MANAGER_CALLS_PER_CAMPAIGN * 4))
    return limits, first


def _storage_doc(roots: Mapping[str, Any], full_limits: Mapping[str, Any],
                 first_limits: Mapping[str, Any], n: int,
                 rates: Mapping[str, Any], inspect_root: Path | None) -> dict[str, Any]:
    durable_root = A4P._require_str(roots.get("durable_root"), "roots.durable_root")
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
    checked_utc = A4P._require_str(storage_snapshot.get("checked_utc"), "roots.storage.checked_utc")
    free_bytes = storage_snapshot.get("free_bytes")
    free_entries = storage_snapshot.get("free_entries")
    if type(free_bytes) is not int or free_bytes < 0:
        raise PinBuildError("roots.storage.free_bytes must be a non-negative integer")
    if type(free_entries) is not int or free_entries < 0:
        raise PinBuildError("roots.storage.free_entries must be a non-negative integer")
    filesystem = storage_snapshot.get("filesystem", "local disk")
    if not isinstance(filesystem, str) or not filesystem:
        raise PinBuildError("roots.storage.filesystem must be a non-empty string")
    per_campaign = A4P._require_mapping(rates.get("per_campaign"), "environment.storage_rates.per_campaign")
    fit_source = A4P._require_mapping(rates.get("per_audit_fit_source"),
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

    campaigns_total = 4 * n
    full = projection(campaigns_total, int(full_limits["audit_fits"]))
    first = projection(4, int(first_limits["audit_fits"]))
    if free_bytes < full["required_free_bytes_twice"] or free_entries < full["required_free_entries_twice"]:
        raise PinBuildError("storage free bytes/entries are below twice the full §4F projection")
    if free_bytes < first["required_free_bytes_twice"] or free_entries < first["required_free_entries_twice"]:
        raise PinBuildError("storage free bytes/entries are below twice the first-start projection")
    note = roots.get("storage_note") or (
        f"All durable writes, pins, inputs, arm models, data cache, output, locks and "
        f"receipts are under {durable_root}; worker env, pydeps and harness artefacts are "
        f"read in place from /ceph; nothing under /ceph/dwong is written.")
    if not isinstance(note, str) or not note:
        raise PinBuildError("roots.storage_note must be a non-empty string when provided")
    return {
        "schema": "paperb_b4f_storage/v1",
        "checked_utc": checked_utc,
        "filesystem": filesystem,
        "root": durable_root,
        "free_bytes": free_bytes,
        "free_entries": free_entries,
        "per_campaign": {"bytes": cp_bytes, "entries": cp_entries},
        "per_audit_fit_source": {
            "total_fits": fit_total, "total_bytes": fit_bytes, "total_entries": fit_entries,
            "accounting": (
                "10 shared start audit fits per start + 10 final audit fits per campaign; "
                f"full plan {int(full_limits['audit_fits'])}={10}*({n}+{campaigns_total}); "
                f"first start {int(first_limits['audit_fits'])}={10}*(1+4)"),
        },
        "full_projection": full,
        "first_start_projection": first,
        "start_check": {
            "multiplier": 2,
            "prints": ["free_bytes", "free_entries"],
            "rule": "free_bytes >= 2*remaining_need_bytes and free_entries >= 2*remaining_need_entries",
            "script": f"{durable_root}/b4f_start_check.py",
            "when": "before the first start and before every resume",
        },
        "note": note,
    }


def build_pins(roster_path: Path, environment_path: Path, refits_path: Path,
               limits_path: Path, roots_path: Path, *,
               stage_record_path: Path | None = None) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Return the full and first-start §4F pin documents plus a compact summary."""
    roster_file_sha = A4P._sha256_file(roster_path)
    roster = _read_json(roster_path, "roster")
    try:
        roster_report = R.check_roster(roster)
    except R.RosterError as exc:
        raise PinBuildError(str(exc)) from exc
    stage_record = _read_json(stage_record_path, "stage_record") if stage_record_path is not None else None
    try:
        stage_binding = R.check_stage_record_binding(roster, stage_record)
    except R.RosterError as exc:
        raise PinBuildError(str(exc)) from exc
    if roster_file_sha != R.FROZEN_ROSTER_FILE_SHA256:
        raise PinBuildError(
            f"roster file sha256 {roster_file_sha} differs from the frozen stage roster file "
            f"{R.FROZEN_ROSTER_FILE_SHA256}")
    n = roster_report["n"]
    if "qualified_c_gpu_hours" not in roster or "n_formula" not in roster:
        raise PinBuildError(
            "roster must freeze the qualified cost c and the N formula before root pins are built")
    campaigns_total = 4 * n
    first_ids = [f"{roster['starts'][0]['campaign_id']}:{arm}"
                 for arm in roster["starts"][0]["arm_order"]]
    admissible_ids = [f"{row['campaign_id']}:{arm}"
                      for row in roster["starts"] for arm in row["arm_order"]]

    refits_file_sha = A4P._sha256_file(refits_path)
    refits = _read_json(refits_path, "refits")
    try:
        refit_report = R.validate_locked_refits(refits)
    except R.RosterError as exc:
        raise PinBuildError(str(exc)) from exc

    env = _read_json(environment_path, "environment")
    if not isinstance(env, Mapping):
        raise PinBuildError("environment must be a JSON object")
    if env.get("schema") != ENV_SCHEMA:
        raise PinBuildError(f"environment.schema must be {ENV_SCHEMA!r}")

    roots = _read_json(roots_path, "roots")
    if not isinstance(roots, Mapping):
        raise PinBuildError("roots must be a JSON object")
    for key in ROOT_REQUIRED:
        if key not in roots:
            raise PinBuildError(f"roots.{key} is required")
    durable_root = Path(A4P._require_str(roots["durable_root"], "roots.durable_root"))
    inspect_root = roots.get("inspect_root")
    inspect_root_path = Path(inspect_root) if isinstance(inspect_root, str) and inspect_root else None
    inspect_repo = roots.get("inspect_repo")
    inspect_repo_path = Path(inspect_repo) if isinstance(inspect_repo, str) and inspect_repo else None
    repo_root = Path(A4P._require_str(roots["repo_root"], "roots.repo_root"))
    if inspect_root_path is not None and not inspect_root_path.is_dir():
        raise PinBuildError(f"roots.inspect_root is not a directory: {inspect_root_path}")
    if inspect_repo_path is not None and not inspect_repo_path.is_dir():
        raise PinBuildError(f"roots.inspect_repo is not a directory: {inspect_repo_path}")

    arm_pins, policy_report, frozen = _validate_environment(
        env, inspect_repo=inspect_repo_path, repo_root=repo_root,
        durable_root=durable_root, inspect_root=inspect_root_path)
    limits_raw = _read_json(limits_path, "limits")
    full_limits, first_limits = _validate_limits(limits_raw, n)

    def root_file(logical_key: str) -> tuple[Path, str]:
        logical = Path(A4P._require_str(roots[logical_key], f"roots.{logical_key}"))
        local = A4P._local_root_path(str(logical), durable_root, inspect_root_path,
                                     f"roots.{logical_key}")
        if not local.is_file():
            raise PinBuildError(f"roots.{logical_key}: file not found: {local}")
        return logical, A4P._sha256_file(local)

    wrapper_logical, wrapper_digest = root_file("launch_wrapper_path")
    lease_logical, lease_digest = root_file("lease_runner_path")
    clientdeps = A4P._require_mapping(roots["clientdeps"], "roots.clientdeps")
    for key in ("path", "list_path"):
        A4P._require_str(clientdeps.get(key), f"roots.clientdeps.{key}")
    list_logical = Path(str(clientdeps["list_path"]))
    list_local = A4P._local_root_path(str(list_logical), durable_root, inspect_root_path,
                                      "roots.clientdeps.list_path")
    if not list_local.is_file():
        raise PinBuildError(f"roots.clientdeps.list_path: file not found: {list_local}")
    list_raw = list_local.read_bytes()
    list_digest = A4P._sha256_bytes(list_raw)
    file_count = len([line for line in list_raw.decode("utf-8", errors="strict").splitlines()
                      if line.strip()])
    if file_count <= 0:
        raise PinBuildError("roots.clientdeps.list_path is empty")
    audit_cache_root = A4P._require_str(roots["audit_data_cache_root"], "roots.audit_data_cache_root")
    storage_doc = _storage_doc(roots, full_limits, first_limits, n,
                               env["storage_rates"], inspect_root_path)
    scoring = frozen["scoring"]
    scales = frozen["scales"]

    bindings = {
        "roster": {"path": str(roster_path), "sha256": roster_file_sha,
                   "roster_sha256": roster["roster_sha256"]},
        "locked_refits": {"path": str(refits_path), "sha256": refits_file_sha},
        "environment": {"path": str(environment_path), "sha256": A4P._sha256_file(environment_path)},
        "limits": {"path": str(limits_path), "sha256": A4P._sha256_file(limits_path)},
        "ladder_constants": dict(arm_pins["L"]["constants"]),
        "x_model": dict(arm_pins["X"]["model"]),
        "kev_decision_model": dict(arm_pins["K"]["model"]),
        "kev_pred_model": dict(arm_pins["P"]["model"]),
        "launch_wrapper": {"path": str(wrapper_logical), "sha256": wrapper_digest},
        "lease_runner": {"path": str(lease_logical), "sha256": lease_digest},
    }

    def make_doc(admissible: list[str], limits: Mapping[str, Any]) -> dict[str, Any]:
        return {
            "schema": PIN_SCHEMA,
            "code_commit": env["code_commit"],
            "arms": arm_pins,
            "policy_identities": policy_report["identity_sha256"],
            "locked_refits": refit_report["configs"],
            "refit_lineage": refit_report["lineage"],
            "task_scales": scales,
            "scoring_rules": scoring,
            "stage_record_binding": copy.deepcopy(stage_binding),
            "runtime": copy.deepcopy(dict(env["runtime"])),
            "memory": copy.deepcopy(dict(env["memory"])),
            "cpu_affinity": env["cpu_affinity"],
            "cpu_affinity_list": copy.deepcopy(list(env["cpu_affinity_list"])),
            "lease_scope": env["lease_scope"],
            "limits": copy.deepcopy(dict(limits)),
            "bindings": copy.deepcopy(bindings),
            "admissible_campaign_ids": list(admissible),
            "first_start_campaign_ids": list(first_ids),
            "repo_root": str(repo_root),
            "harness_root": A4P._require_str(roots["harness_root"], "roots.harness_root"),
            "observed_path": A4P._require_str(roots["observed_path"], "roots.observed_path"),
            "durable_root": str(durable_root),
            "batch_output_root": A4P._require_str(roots["batch_output_root"], "roots.batch_output_root"),
            "lease_lock_dir": A4P._require_str(roots["lease_lock_dir"], "roots.lease_lock_dir"),
            "lease_record_dir": A4P._require_str(roots["lease_record_dir"], "roots.lease_record_dir"),
            "audit_data_cache_root": audit_cache_root,
            "clientdeps": {
                "file_count": file_count,
                "list_path": str(list_logical),
                "path": A4P._require_str(clientdeps["path"], "roots.clientdeps.path"),
                "sha256": list_digest,
            },
            "durable_root_storage": copy.deepcopy(storage_doc),
            "storage": copy.deepcopy(storage_doc),
        }

    full_doc = make_doc(admissible_ids, full_limits)
    first_doc = make_doc(first_ids, first_limits)
    summary = {
        "schema": "paperb_b4f_pin_build_summary/v1",
        "roster_sha256": roster["roster_sha256"],
        "roster_file_sha256": roster_file_sha,
        "stage_binding": stage_binding,
        "refits_sha256": refits_file_sha,
        "n": n,
        "campaigns": campaigns_total,
        "arms": list(R.ARMS),
        "admissible_count": len(admissible_ids),
        "first_start_campaign_ids": first_ids,
        "pins_full_sha256": A4P._sha256_bytes(
            (json.dumps(full_doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")),
        "pins_first_start_sha256": A4P._sha256_bytes(
            (json.dumps(first_doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")),
        "bindings": bindings,
        "limits_full": full_limits,
        "limits_first_start": first_limits,
    }
    return full_doc, first_doc, summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--roster", type=Path, required=True)
    parser.add_argument("--environment", type=Path, required=True)
    parser.add_argument("--refits", type=Path, required=True)
    parser.add_argument("--limits", type=Path, required=True)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--stage-record", type=Path, default=None)
    parser.add_argument("--out-full", type=Path, required=True)
    parser.add_argument("--out-first-start", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        A4P._check_outputs_new(args.out_full, args.out_first_start)
        full_doc, first_doc, summary = build_pins(
            args.roster, args.environment, args.refits, args.limits, args.roots,
            stage_record_path=args.stage_record)
        full_sha = A4P._write_exclusive(args.out_full, full_doc)
        first_sha = A4P._write_exclusive(args.out_first_start, first_doc)
    except (A4P.PinBuildError, OSError, ValueError) as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    summary["out_full"] = str(args.out_full)
    summary["out_first_start"] = str(args.out_first_start)
    summary["written_sha256"] = {"pins_full": full_sha, "pins_first_start": first_sha}
    print(json.dumps(summary, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
