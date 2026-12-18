"""Single-use release wrapper for the frozen §4A confirmation analysis.

This module wraps the frozen ``a4_confirmation_analysis`` CLI and the three
confirmation export producers without changing the estimator.  Before any sealed
audit record is parsed it:

1. fetches the published audit seal from ``origin/coord/coordinator`` at
   ``COMMIT:PATH`` and mechanically matches the seal digests to the files on the
   root (audit records, ``SHA256SUMS``, audit plan, constants, roster and
   forecast digests);
2. verifies the release PLAN row on ``origin/main``, the stage identities
   (roster digest, full and first-pair pin digests, durable root and copy root),
   spend against the pin limits, and that no analysis allowance was consumed;
3. before consuming anything, checks the published prospective prediction and
   analysis-config digests and mechanically verifies the finalized campaign
   attempt ledger (every admitted campaign id has its final attempt, retries
   included, with a canonical terminal matching the seal-bound audit plan);
4. probes the copy-root directory in a bounded child, then writes durable
   atomic consumption records (job id, seal digest, time, boot id) to the copy
   root first and the run root second, fsyncing both and failing closed if the
   copy probe or copy write fails before any record exists; a linked record is
   never removed;
5. runs the frozen analysis CLI once with ``--receipt`` and then the three
   export producers (accounting, switch, exposure), binding all four outputs,
   the published prediction and analysis-config digests, the finalized ledger and
   every permitted input into one release receipt checked by the publication
   list.

Public refusals carry fixed codes only; sealed record values never appear in a
message or log.  No launch, model, campaign, audit fit or protected read is
authorised by this module.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import hashlib
import io
import json
import math
import os
import re
import select
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_campaign_runner as CAMP
from r1.c3 import a4_confirmation_analysis as CA
from r1.c3 import a4_confirmation_exports as EX
from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_exposure_map as EM
from r1.c3 import a4_pilot_batch as PB

RELEASE_RECEIPT_SCHEMA = "paperb_a4_confirmation_release_receipt/v1"
CONSUMPTION_SCHEMA = "paperb_a4_confirmation_analysis_consumption/v1"
AUDIT_SEAL_SCHEMA = "paperb_a4_audit_seal/v1"
AUDIT_FITS_STATE_SCHEMA = "paperb_a4_audit_fits_state/v1"
FORECAST_DIGESTS_SCHEMA = "paperb_a4_forecast_digests/v1"
PREDICTION_SCHEMA = "paperb_a4_confirmation_prediction/v1"
PUBLISHED_PREDICTION_COMMIT = "1bbee0283460019945cc895eeb10e99774976af1"
PUBLISHED_PREDICTION_PATH = "reports/20261218-4a-confirmation-stage-v2/prediction.json"
PUBLISHED_PREDICTION_SHA256 = "43072b059d8dd20cfc4fba04992dd0a2677cbc02e20e4e3039bf2737b603750b"
PUBLISHED_ANALYSIS_CONFIG_PATH = "reports/20261218-4a-confirmation-stage-v2/analysis-config.json"
PUBLISHED_ANALYSIS_CONFIG_SHA256 = "87d2db995358f1121cf2fed181d46e6d915b27c242608be729f29adb507c38c2"
CONSUMPTION_FILENAME = "confirmation-analysis-consumed.json"
COPY_IO_TIMEOUT_SECONDS = 30.0
ANALYSIS_RESULT_REL = "confirmation-analysis.json"
ANALYSIS_RECEIPT_REL = "confirmation-analysis-receipt.json"
RELEASE_RECEIPT_REL = "confirmation-release-receipt.json"
EXPORTS_DIR_REL = "confirmation-exports"
EXPORT_FILES = {
    "accounting": "accounting.json",
    "switch": "switch.json",
    "exposure": "exposure.json",
}
EXPORT_SCHEMAS = {
    "accounting": EX.ACCOUNTING_SCHEMA,
    "switch": EX.SWITCH_SCHEMA,
    "exposure": EX.EXPOSURE_SCHEMA,
}
ANALYSIS_CATEGORY = "released-confirmation-analysis"
EXPORT_CATEGORY = "released-confirmation-export"
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_HEX40 = re.compile(r"^[0-9a-f]{40}$")
_JOB_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

REFUSAL_CODES = frozenset({
    "release_already_consumed",
    "release_analysis_failed",
    "release_args_invalid",
    "release_audit_dir_invalid",
    "release_copy_probe_failed",
    "release_copy_write_failed",
    "release_consume_failed",
    "release_export_failed",
    "release_identity_mismatch",
    "release_input_invalid",
    "release_ledger_mismatch",
    "release_limit_stop_present",
    "release_output_exists",
    "release_plan_invalid",
    "release_plan_missing",
    "release_prediction_mismatch",
    "release_receipt_invalid",
    "release_root_mismatch",
    "release_seal_invalid",
    "release_seal_mismatch",
    "release_seal_read_failed",
    "release_spend_invalid",
    "release_spend_over_limit",
})


class ConfirmationReleaseError(ValueError):
    """A fail-closed release refusal with a fixed public code."""

    def __init__(self, code: str, detail: str = ""):
        self.code = str(code) if str(code) in REFUSAL_CODES else "release_input_invalid"
        self.detail = str(detail)
        super().__init__(self.code)


def _err(code: str, detail: str = "") -> ConfirmationReleaseError:
    return ConfirmationReleaseError(code, detail)


def _hex64(value: Any) -> bool:
    return isinstance(value, str) and bool(_HEX64.fullmatch(value))


def _commit40(value: Any) -> bool:
    return isinstance(value, str) and bool(_HEX40.fullmatch(value))


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _boot_id() -> str:
    proc = Path("/proc/sys/kernel/random/boot_id")
    try:
        if proc.is_file():
            value = proc.read_text(encoding="utf-8").strip()
            if value:
                return value
    except OSError:
        pass
    for key in ("kern.bootsessionuuid", "kern.boottime"):
        try:
            value = subprocess.check_output(
                ["sysctl", "-n", key], text=True, stderr=subprocess.DEVNULL).strip()
            if value:
                return value
        except (OSError, subprocess.CalledProcessError):
            continue
    return "unknown-boot-id"


def _strict_json(raw: bytes, what: str) -> Any:
    def pairs(items):
        out: dict[str, Any] = {}
        for key, value in items:
            if key in out:
                raise _err("release_input_invalid", f"{what}: duplicate JSON key {key!r}")
            out[key] = value
        return out

    def constant(value):
        raise _err("release_input_invalid", f"{what}: non-finite constant {value!r}")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except ConfirmationReleaseError:
        raise
    except (UnicodeDecodeError, ValueError) as exc:
        raise _err("release_input_invalid", f"{what}: invalid JSON: {exc}") from exc


def _canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _indented_json_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def _safe_rel(rel: Any, what: str) -> str:
    if not isinstance(rel, str) or not rel or rel.startswith("/") or "\\" in rel:
        raise _err("release_seal_invalid", f"{what} path is not a clean relative path")
    if any(part in ("", ".", "..") for part in rel.split("/")):
        raise _err("release_seal_invalid", f"{what} path is not a clean relative path")
    return rel


def _norm_text(path: Any) -> str:
    return os.path.normpath(str(path))


def _inside(root: Path, path: Path, code: str = "release_identity_mismatch") -> Path:
    try:
        resolved = path.resolve()
    except OSError as exc:
        raise _err(code, str(exc)) from exc
    if resolved != root and root not in resolved.parents:
        raise _err(code, "path escapes the root")
    return resolved


def _rel_to_root(root: Path, path: Path) -> str:
    resolved = _inside(root, path, "release_input_invalid")
    return resolved.relative_to(root).as_posix()


def _require_regular(path: Path, code: str) -> bytes:
    try:
        if path.is_symlink() or not path.is_file():
            raise _err(code, "missing or unsafe file")
        return path.read_bytes()
    except ConfirmationReleaseError:
        raise
    except OSError as exc:
        raise _err(code, str(exc)) from exc


# --------------------------------------------------------------------------- published git refs

def _git(repo_root: Path, args: Sequence[str], *, binary: bool = False,
         code: str = "release_input_invalid"):
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_root), *args], capture_output=True,
            text=not binary)
    except OSError as exc:
        raise _err(code, str(exc)) from exc
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace") if binary else (proc.stderr or "")
        raise _err(code, detail.strip())
    return proc.stdout if binary else (proc.stdout or "")


def _fetch_branch(repo_root: Path, branch: str, code: str) -> str:
    if not (Path(repo_root) / ".git").exists() and not (Path(repo_root) / "HEAD").exists():
        raise _err(code, "repository not found")
    ref = f"refs/remotes/origin/{branch}"
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_root), "fetch", "--no-tags", "origin",
             f"refs/heads/{branch}:{ref}"],
            capture_output=True, text=True)
    except OSError as exc:
        raise _err(code, str(exc)) from exc
    if proc.returncode != 0:
        raise _err(code, (proc.stderr or "").strip())
    return ref


def _read_blob_at(repo_root: Path, commit: str, rel: str, ref: str, code: str) -> bytes:
    if not _commit40(commit):
        raise _err(code, "commit is not full 40-hex")
    safe = _safe_rel(rel, "published path")
    try:
        resolved = _git(repo_root, ["rev-parse", "--verify", f"{commit}^{{commit}}"],
                        code=code).strip()
        if resolved != commit:
            raise _err(code, "commit resolved to a different object")
        ancestor = subprocess.run(
            ["git", "-C", str(repo_root), "merge-base", "--is-ancestor", commit, ref],
            capture_output=True, text=True)
        if ancestor.returncode != 0:
            raise _err(code, "commit is not contained in the published branch")
        kind = _git(repo_root, ["cat-file", "-t", f"{commit}:{safe}"], code=code).strip()
        if kind != "blob":
            raise _err(code, "published path is not a file")
        return _git(repo_root, ["show", f"{commit}:{safe}"], binary=True, code=code)
    except ConfirmationReleaseError:
        raise
    except subprocess.CalledProcessError as exc:
        raise _err(code, str(exc)) from exc


def _split_published_spec(spec: Any, option: str) -> tuple[str, str]:
    if not isinstance(spec, str) or ":" not in spec:
        raise _err("release_args_invalid", f"--{option} must be COMMIT:PATH")
    commit, _, rel = spec.partition(":")
    if not _commit40(commit):
        raise _err("release_args_invalid", f"--{option} COMMIT must be a full 40-hex commit")
    return commit, _safe_rel(rel, f"--{option} path")


def _validate_seal_doc(doc: Any) -> dict[str, Any]:
    if not isinstance(doc, Mapping) or doc.get("schema") != AUDIT_SEAL_SCHEMA:
        raise _err("release_seal_invalid", "seal schema differs")
    for key in ("audit_records_sha256", "audit_sums_sha256", "audit_plan_sha256",
                "constants_sha256", "forecast_digests_sha256"):
        if not _hex64(doc.get(key)):
            raise _err("release_seal_invalid", f"seal {key} is missing or invalid")
    if doc.get("audit_plan_canonical_sha256") is not None and \
            not _hex64(doc.get("audit_plan_canonical_sha256")):
        raise _err("release_seal_invalid", "seal plan canonical digest is invalid")
    if doc.get("roster_sha256") is not None and not _hex64(doc.get("roster_sha256")):
        raise _err("release_seal_invalid", "seal roster digest is invalid")
    job_id = doc.get("job_id")
    if not isinstance(job_id, str) or not _JOB_ID.fullmatch(job_id):
        raise _err("release_seal_invalid", "seal job id is invalid")
    for key in ("audit_records_path", "audit_sums_path", "audit_plan_path", "constants_path"):
        _safe_rel(doc.get(key), f"seal {key}")
    for key in ("audit_records_bytes", "audit_sums_bytes", "audit_plan_bytes"):
        if key in doc:
            value = doc[key]
            if type(value) is not int or value < 0:
                raise _err("release_seal_invalid", f"seal {key} is invalid")
    if ("forecast_digests_commit" in doc) != ("forecast_digests_path" in doc):
        raise _err("release_seal_invalid", "seal forecast digest binding is incomplete")
    if "forecast_digests_commit" in doc:
        if not _commit40(doc.get("forecast_digests_commit")):
            raise _err("release_seal_invalid", "seal forecast digest commit is invalid")
        _safe_rel(doc.get("forecast_digests_path"), "seal forecast_digests_path")
    return dict(doc)


def _read_published_audit_seal(repo_root: Path, spec: str
                               ) -> tuple[dict[str, Any], str, str, str]:
    commit, rel = _split_published_spec(spec, "seal-commit")
    ref = _fetch_branch(repo_root, "coord/coordinator", "release_seal_read_failed")
    raw = _read_blob_at(repo_root, commit, rel, ref, "release_seal_read_failed")
    digest = _sha256_bytes(raw)
    try:
        doc = _strict_json(raw, "published audit seal")
    except ConfirmationReleaseError as exc:
        raise _err("release_seal_invalid", exc.detail) from exc
    return _validate_seal_doc(doc), digest, commit, rel


def _read_published_plan_row(repo_root: Path) -> dict[str, Any]:
    ref = _fetch_branch(repo_root, "main", "release_plan_invalid")
    commit = _git(repo_root, ["rev-parse", "--verify", ref], code="release_plan_invalid").strip()
    if not _commit40(commit):
        raise _err("release_plan_invalid", "origin/main head is not a full commit")
    try:
        raw = _git(repo_root, ["show", f"{commit}:docs/r1/PLAN.md"],
                   binary=True, code="release_plan_invalid")
    except ConfirmationReleaseError as exc:
        raise _err("release_plan_invalid", exc.detail) from exc
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise _err("release_plan_invalid", "PLAN is not UTF-8") from exc
    try:
        row = CA.check_stage_plan_row_text(text)
    except CA.ConfirmationAnalysisError as exc:
        code = ("release_plan_missing"
                if exc.code == "plan_row_exactly_one_required" else "release_plan_invalid")
        raise _err(code, exc.detail) from exc
    out = dict(row)
    out["head"] = commit
    out["plan_sha256"] = _sha256_bytes(raw)
    out["source"] = "origin/main"
    return out


# --------------------------------------------------------------------------- step 1: seal to inputs

def _check_seal_against_root(*, root: Path, repo_root: Path, seal: Mapping[str, Any],
                             seal_sha: str, seal_commit: str, seal_rel: str,
                             expected_roster_sha256: str) -> dict[str, Any]:
    job_id = str(seal["job_id"])
    audit_dir = root / "audit" / job_id
    if audit_dir.is_symlink() or not audit_dir.is_dir():
        raise _err("release_audit_dir_invalid", "audit job directory is missing")
    if _inside(root, audit_dir) != audit_dir.resolve():
        raise _err("release_audit_dir_invalid", "audit job directory escapes the root")
    root_seal = audit_dir / "audit-seal.json"
    root_seal_raw = _require_regular(root_seal, "release_seal_mismatch")
    if _sha256_bytes(root_seal_raw) != seal_sha:
        raise _err("release_seal_mismatch", "root audit seal differs from the published seal")

    def audit_file(rel_key: str, digest_key: str, bytes_key: str) -> tuple[Path, str, int]:
        rel = _safe_rel(seal[rel_key], rel_key)
        path = audit_dir / rel
        resolved = _inside(root, path, "release_seal_mismatch")
        if resolved != path.resolve() or audit_dir.resolve() not in resolved.parents:
            raise _err("release_seal_mismatch", f"{rel_key} escapes the audit job directory")
        raw = _require_regular(path, "release_seal_mismatch")
        actual = _sha256_bytes(raw)
        if actual != seal[digest_key]:
            raise _err("release_seal_mismatch", f"{rel_key} differs from the seal")
        if bytes_key in seal and len(raw) != int(seal[bytes_key]):
            raise _err("release_seal_mismatch", f"{rel_key} size differs from the seal")
        return resolved, actual, len(raw)

    audits_path, audits_sha, audits_bytes = audit_file(
        "audit_records_path", "audit_records_sha256", "audit_records_bytes")
    sums_path, sums_sha, sums_bytes = audit_file(
        "audit_sums_path", "audit_sums_sha256", "audit_sums_bytes")
    plan_path, plan_sha, plan_bytes = audit_file(
        "audit_plan_path", "audit_plan_sha256", "audit_plan_bytes")

    # The seal's canonical plan digest is part of the published seal.
    if seal.get("audit_plan_canonical_sha256") is not None:
        try:
            plan_doc = _strict_json(plan_path.read_bytes(), "audit plan")
        except ConfirmationReleaseError as exc:
            raise _err("release_seal_mismatch", exc.detail) from exc
        canonical = _sha256_bytes(_canonical_bytes(plan_doc))
        if canonical != seal["audit_plan_canonical_sha256"]:
            raise _err("release_seal_mismatch", "audit plan canonical digest differs from the seal")

    constants_rel = _safe_rel(seal["constants_path"], "constants_path")
    constants_path = None
    for candidate in (root / "src" / constants_rel, root / constants_rel):
        if candidate.is_file() and not candidate.is_symlink():
            constants_path = candidate
            break
    if constants_path is None:
        raise _err("release_seal_mismatch", "constants file is missing on the root")
    constants_resolved = _inside(root, constants_path, "release_seal_mismatch")
    constants_raw = _require_regular(constants_path, "release_seal_mismatch")
    constants_sha = _sha256_bytes(constants_raw)
    if constants_sha != seal["constants_sha256"]:
        raise _err("release_seal_mismatch", "constants differ from the seal")

    forecast_path = root / "forecast-digests.json"
    forecast_raw = _require_regular(forecast_path, "release_seal_mismatch")
    forecast_sha = _sha256_bytes(forecast_raw)
    if forecast_sha != seal["forecast_digests_sha256"]:
        raise _err("release_seal_mismatch", "forecast digests differ from the seal")
    try:
        forecast_doc = _strict_json(forecast_raw, "forecast digests")
    except ConfirmationReleaseError as exc:
        raise _err("release_seal_mismatch", exc.detail) from exc
    if not isinstance(forecast_doc, Mapping) or \
            forecast_doc.get("schema") != FORECAST_DIGESTS_SCHEMA:
        raise _err("release_seal_mismatch", "forecast digests schema differs")
    if "forecast_digests_commit" in seal:
        published = _read_blob_at(
            repo_root, str(seal["forecast_digests_commit"]),
            str(seal["forecast_digests_path"]),
            "refs/remotes/origin/coord/coordinator", "release_seal_mismatch")
        if _sha256_bytes(published) != seal["forecast_digests_sha256"]:
            raise _err("release_seal_mismatch",
                       "published forecast digests differ from the seal")

    roster_path = root / "roster.json"
    roster_raw = _require_regular(roster_path, "release_seal_mismatch")
    roster_file_sha = _sha256_bytes(roster_raw)
    if expected_roster_sha256 and roster_file_sha != expected_roster_sha256:
        raise _err("release_identity_mismatch", "roster file digest differs from the stage")
    if seal.get("roster_sha256") is not None:
        try:
            roster_doc = _strict_json(roster_raw, "roster")
        except ConfirmationReleaseError as exc:
            raise _err("release_seal_mismatch", exc.detail) from exc
        canonical_roster = roster_doc.get("roster_sha256") if isinstance(roster_doc, Mapping) else None
        if seal["roster_sha256"] not in (roster_file_sha, canonical_roster):
            raise _err("release_seal_mismatch", "roster differs from the seal")

    return {
        "audit_dir": audit_dir.resolve(),
        "root_seal_path": root_seal.resolve(),
        "root_seal_sha": seal_sha,
        "audits_path": audits_path,
        "audits_sha": audits_sha,
        "audits_bytes": audits_bytes,
        "audit_sums_path": sums_path,
        "audit_sums_sha": sums_sha,
        "audit_sums_bytes": sums_bytes,
        "audit_plan_path": plan_path,
        "audit_plan_sha": plan_sha,
        "audit_plan_bytes": plan_bytes,
        "constants_path": constants_resolved,
        "constants_sha": constants_sha,
        "forecast_path": forecast_path.resolve(),
        "forecast_sha": forecast_sha,
        "roster_path": roster_path.resolve(),
        "roster_file_sha": roster_file_sha,
    }


# --------------------------------------------------------------------------- step 2: release identities and spend

def _verify_release(*, root: Path, repo_root: Path, seal: Mapping[str, Any],
                    seal_sha: str, seal_commit: str, seal_rel: str,
                    seal_inputs: Mapping[str, Any], roots: Sequence[Path],
                    expected_roster_sha256: str,
                    expected_pins_full_sha256: str,
                    expected_pins_first_pair_sha256: str,
                    expected_root: str, expected_copy_root: str,
                    config_path: Path, config_sha256: str | None,
                    exposure_map_path: Path, expected_map_sha256: str
                    ) -> dict[str, Any]:
    for value, label in ((expected_roster_sha256, "roster"),
                         (expected_pins_full_sha256, "pins-full"),
                         (expected_pins_first_pair_sha256, "pins-first-pair"),
                         (expected_map_sha256, "exposure-map")):
        if not _hex64(value):
            raise _err("release_args_invalid", f"--expected-{label}-sha256 is invalid")
    if config_sha256 is not None and not _hex64(config_sha256):
        raise _err("release_args_invalid", "--config-sha256 is invalid")
    if not isinstance(expected_root, str) or not expected_root or \
            not isinstance(expected_copy_root, str) or not expected_copy_root:
        raise _err("release_args_invalid", "expected roots are required")

    try:
        roster_raw = (root / "roster.json").read_bytes()
        roster = _strict_json(roster_raw, "roster")
        roster_report = CR.check_confirmation_roster(roster)
    except ConfirmationReleaseError:
        raise
    except (OSError, CR.ConfirmationRosterError) as exc:
        raise _err("release_identity_mismatch", str(exc)) from exc
    roster_file_sha = _sha256_bytes(roster_raw)
    if roster_file_sha != expected_roster_sha256 or \
            seal_inputs.get("roster_file_sha") != roster_file_sha:
        raise _err("release_identity_mismatch", "roster file digest differs")

    pins_full_path = root / "pins-full.json"
    pins_first_path = root / "pins-first-pair.json"
    try:
        pins_full_raw = _require_regular(pins_full_path, "release_identity_mismatch")
        pins_first_raw = _require_regular(pins_first_path, "release_identity_mismatch")
    except ConfirmationReleaseError:
        raise
    pins_full_sha = _sha256_bytes(pins_full_raw)
    pins_first_sha = _sha256_bytes(pins_first_raw)
    if pins_full_sha != expected_pins_full_sha256:
        raise _err("release_identity_mismatch", "pins-full file digest differs from the stage")
    if pins_first_sha != expected_pins_first_pair_sha256:
        raise _err("release_identity_mismatch", "pins-first-pair file digest differs from the stage")
    try:
        pins_full = PB.validate_pins(_strict_json(pins_full_raw, "pins-full"), roster=roster)
        pins_first = PB.validate_pins(_strict_json(pins_first_raw, "pins-first-pair"),
                                      roster=roster)
    except (PB.BatchError, ConfirmationReleaseError, ValueError, TypeError, KeyError) as exc:
        raise _err("release_identity_mismatch", str(exc)) from exc

    expected_root_n = _norm_text(expected_root)
    expected_copy_n = _norm_text(expected_copy_root)
    for pins, label in ((pins_full, "pins-full"), (pins_first, "pins-first-pair")):
        if _norm_text(pins.get("durable_root")) != expected_root_n:
            raise _err("release_identity_mismatch", f"{label} durable_root differs")
        if _norm_text(pins.get("durable_copy_root")) != expected_copy_n:
            raise _err("release_identity_mismatch", f"{label} durable_copy_root differs")
        allowed = pins.get("allowed_durable_roots")
        if allowed is not None:
            if not isinstance(allowed, list) or \
                    {_norm_text(x) for x in allowed if isinstance(x, str)} != \
                    {expected_root_n, expected_copy_n}:
                raise _err("release_identity_mismatch", f"{label} allowed roots differ")
        constants_pin = ((pins.get("d3") or {}).get("constants") or {})
        if not isinstance(constants_pin, Mapping) or \
                constants_pin.get("sha256") != seal["constants_sha256"]:
            raise _err("release_identity_mismatch", f"{label} constants digest differs from seal")
        if _norm_text(constants_pin.get("path")) != _norm_text(seal["constants_path"]):
            raise _err("release_identity_mismatch", f"{label} constants path differs from seal")
        bindings = pins.get("bindings") or {}
        seed = bindings.get("seed_registry") if isinstance(bindings, Mapping) else None
        if not isinstance(seed, Mapping) or seed.get("sha256") != expected_roster_sha256:
            raise _err("release_identity_mismatch", f"{label} roster binding differs")
    if pins_full.get("code_commit") != pins_first.get("code_commit"):
        raise _err("release_identity_mismatch", "pin code commits differ")
    if pins_full.get("bindings") != pins_first.get("bindings"):
        raise _err("release_identity_mismatch", "pin bindings differ")
    first = roster["starts"][0]
    first_ids = [f"{first['campaign_id']}:{arm}" for arm in first["arm_order"]]
    all_ids = [f"{start['campaign_id']}:{arm}"
               for start in roster["starts"] for arm in start["arm_order"]]
    if pins_full.get("first_pair_campaign_ids") != first_ids or \
            pins_first.get("first_pair_campaign_ids") != first_ids or \
            pins_first.get("admissible_campaign_ids") != first_ids:
        raise _err("release_identity_mismatch", "first-start pin identities differ")
    admissible = pins_full.get("admissible_campaign_ids")
    if not isinstance(admissible, list) or len(admissible) != len(all_ids) or \
            set(admissible) != set(all_ids):
        raise _err("release_identity_mismatch", "full pin roster identities differ")

    plan_row = _read_published_plan_row(repo_root)
    if plan_row.get("id") != CA.PLAN_ROW_ID or plan_row.get("present") is not True:
        raise _err("release_plan_missing", "confirmation PLAN row is missing")

    config_resolved = _inside(root, Path(config_path), "release_identity_mismatch")
    config_raw = _require_regular(config_resolved, "release_identity_mismatch")
    config_sha = _sha256_bytes(config_raw)
    if config_sha256 is not None and config_sha != config_sha256:
        raise _err("release_identity_mismatch", "analysis config digest differs")
    try:
        config = _strict_json(config_raw, "analysis config")
        CA.validate_config(config)
    except (CA.ConfirmationAnalysisError, ConfirmationReleaseError, ValueError, TypeError) as exc:
        raise _err("release_input_invalid", str(exc)) from exc

    map_resolved = _inside(root, Path(exposure_map_path), "release_identity_mismatch")
    map_raw = _require_regular(map_resolved, "release_identity_mismatch")
    map_sha = _sha256_bytes(map_raw)
    if map_sha != expected_map_sha256:
        raise _err("release_identity_mismatch", "exposure map digest differs")
    try:
        map_doc = _strict_json(map_raw, "exposure map")
        EM._map_sets(map_doc)
    except (EM.ExposureMapError, ConfirmationReleaseError, ValueError, TypeError) as exc:
        raise _err("release_input_invalid", str(exc)) from exc

    roots_checked = [Path(p) for p in roots]
    for r in roots_checked:
        if os.path.lexists(r / "pair-hours-limit.json"):
            raise _err("release_limit_stop_present", "pair-hours limit record exists")
        if os.path.lexists(r / CONSUMPTION_FILENAME):
            raise _err("release_already_consumed", "analysis consumption record exists")
    for rel in (ANALYSIS_RESULT_REL, ANALYSIS_RECEIPT_REL, RELEASE_RECEIPT_REL,
                *(f"{EXPORTS_DIR_REL}/{name}" for name in EXPORT_FILES.values())):
        if os.path.lexists(root / rel):
            raise _err("release_output_exists", "an analysis output or receipt already exists")

    batch_path = root / "batch-output" / "batch_result.json"
    try:
        batch_raw = _require_regular(batch_path, "release_spend_invalid")
        batch_doc = _strict_json(batch_raw, "batch result")
    except ConfirmationReleaseError as exc:
        raise _err("release_spend_invalid", exc.detail) from exc
    if not isinstance(batch_doc, Mapping) or batch_doc.get("schema") != PB.RESULT_SCHEMA:
        raise _err("release_spend_invalid", "batch result schema differs")
    if batch_doc.get("pins_sha256") != expected_pins_full_sha256:
        raise _err("release_identity_mismatch", "batch result pins digest differs")
    usage = batch_doc.get("usage")
    limits = pins_full["limits"]
    if not isinstance(usage, Mapping):
        raise _err("release_spend_invalid", "batch usage is missing")
    checks = (
        ("pair_hours_first", "pair_hours_first"),
        ("pair_hours_retry", "pair_hours_retry"),
        ("charged_runs_first", "charged_runs_first"),
        ("charged_runs_retry", "charged_runs_retry"),
        ("manager_requests_first", "manager_requests_first"),
        ("manager_requests_retry", "manager_requests_retry"),
        ("audit_fits", "audit_fits"),
    )
    clean_usage: dict[str, float] = {}
    for usage_key, limit_key in checks:
        value = usage.get(usage_key)
        if not isinstance(value, (int, float)) or isinstance(value, bool) or \
                not math.isfinite(float(value)) or float(value) < 0:
            raise _err("release_spend_invalid", f"batch usage {usage_key} is invalid")
        limit = limits.get(limit_key)
        if not isinstance(limit, (int, float)) or isinstance(limit, bool) or \
                not math.isfinite(float(limit)) or float(limit) < 0:
            raise _err("release_spend_invalid", f"pins limit {limit_key} is invalid")
        if float(value) > float(limit) + 1e-9:
            raise _err("release_spend_over_limit", f"batch usage {usage_key} exceeds its limit")
        clean_usage[usage_key] = float(value)

    state_path = Path(seal_inputs["audit_dir"]) / "out" / "audit_fits_state.json"
    try:
        state_raw = _require_regular(state_path, "release_spend_invalid")
        state_doc = _strict_json(state_raw, "audit fits state")
    except ConfirmationReleaseError as exc:
        raise _err("release_spend_invalid", exc.detail) from exc
    if not isinstance(state_doc, Mapping) or \
            state_doc.get("schema") != AUDIT_FITS_STATE_SCHEMA:
        raise _err("release_spend_invalid", "audit fits state schema differs")
    fits_started = state_doc.get("fits_started")
    charged_cpu = state_doc.get("charged_cpu_seconds")
    if type(fits_started) is not int or fits_started < 0:
        raise _err("release_spend_invalid", "audit fits used is invalid")
    if not isinstance(charged_cpu, (int, float)) or isinstance(charged_cpu, bool) or \
            not math.isfinite(float(charged_cpu)) or float(charged_cpu) < 0:
        raise _err("release_spend_invalid", "audit CPU seconds is invalid")
    if state_doc.get("whole_audit_repeat_used") not in (None, False):
        raise _err("release_limit_stop_present", "an audit repeat was recorded")
    if state_doc.get("fits_limit") is not None and \
            state_doc.get("fits_limit") != int(limits["audit_fits"]):
        raise _err("release_identity_mismatch", "audit state fits limit differs from pins")
    if int(fits_started) > int(limits["audit_fits"]):
        raise _err("release_spend_over_limit", "audit fits exceed the pin limit")
    if float(charged_cpu) > float(limits["audit_cpu_hours"]) * 3600.0 + 1e-6:
        raise _err("release_spend_over_limit", "audit CPU exceeds the pin limit")

    return {
        "roster": roster,
        "roster_report": roster_report,
        "roster_file_sha": roster_file_sha,
        "pins_full": pins_full,
        "pins_first": pins_first,
        "pins_full_path": pins_full_path.resolve(),
        "pins_full_sha": pins_full_sha,
        "pins_first_path": pins_first_path.resolve(),
        "pins_first_sha": pins_first_sha,
        "plan_row": plan_row,
        "config_path": config_resolved,
        "config_sha": config_sha,
        "map_path": map_resolved,
        "map_sha": map_sha,
        "batch_path": batch_path.resolve(),
        "batch_sha": _sha256_bytes(batch_raw),
        "batch_usage": clean_usage,
        "audit_state_path": state_path.resolve(),
        "audit_state_sha": _sha256_bytes(state_raw),
        "audit_state": {
            "fits_started": int(fits_started),
            "charged_cpu_seconds": float(charged_cpu),
        },
        "expected_root": expected_root,
        "expected_copy_root": expected_copy_root,
        "seal_inputs": dict(seal_inputs),
        "seal": dict(seal),
        "seal_sha": seal_sha,
        "seal_commit": seal_commit,
        "seal_rel": seal_rel,
    }


# --------------------------------------------------------------------------- prediction and finalized ledger

def _read_published_binding(repo_root: Path, rel: str, expected_sha: str,
                            label: str) -> tuple[dict[str, Any], str]:
    ref = _fetch_branch(repo_root, "coord/coordinator", "release_prediction_mismatch")
    raw = _read_blob_at(repo_root, PUBLISHED_PREDICTION_COMMIT, rel, ref,
                        "release_prediction_mismatch")
    actual = _sha256_bytes(raw)
    if actual != expected_sha:
        raise _err("release_prediction_mismatch", f"published {label} digest differs")
    try:
        doc = _strict_json(raw, f"published {label}")
    except ConfirmationReleaseError as exc:
        raise _err("release_prediction_mismatch", exc.detail) from exc
    if not isinstance(doc, Mapping):
        raise _err("release_prediction_mismatch", f"published {label} is not an object")
    return dict(doc), actual


def _verify_prediction_bindings(ctx: Mapping[str, Any]) -> dict[str, Any]:
    repo = Path(ctx["repo_root"])
    pred_doc, pred_sha = _read_published_binding(
        repo, PUBLISHED_PREDICTION_PATH, PUBLISHED_PREDICTION_SHA256, "prediction")
    if pred_doc.get("schema") != PREDICTION_SCHEMA:
        raise _err("release_prediction_mismatch", "published prediction schema differs")
    if pred_doc.get("roster_file_sha256") != ctx["roster_file_sha"]:
        raise _err("release_prediction_mismatch", "published prediction roster digest differs")
    cfg_doc, cfg_sha = _read_published_binding(
        repo, PUBLISHED_ANALYSIS_CONFIG_PATH, PUBLISHED_ANALYSIS_CONFIG_SHA256,
        "analysis config")
    if cfg_sha != ctx["config_sha"]:
        raise _err("release_prediction_mismatch",
                   "root analysis config differs from the published config")
    try:
        CA.validate_config(cfg_doc)
    except (CA.ConfirmationAnalysisError, ValueError, TypeError) as exc:
        raise _err("release_prediction_mismatch", str(exc)) from exc
    return {
        "commit": PUBLISHED_PREDICTION_COMMIT,
        "path": PUBLISHED_PREDICTION_PATH,
        "sha256": pred_sha,
        "analysis_config_path": PUBLISHED_ANALYSIS_CONFIG_PATH,
        "analysis_config_sha256": cfg_sha,
    }


def _plan_entry(row: Any, expected_audit_seeds: Mapping[str, list[int]]
                ) -> tuple[tuple[str, str], dict[str, Any]]:
    if not isinstance(row, Mapping):
        raise _err("release_ledger_mismatch", "audit plan entry is not an object")
    cid = row.get("campaign_id")
    arm = row.get("arm")
    node = row.get("node")
    seed = row.get("start_seed")
    attempt = row.get("attempt")
    status = row.get("terminal_status")
    if not isinstance(cid, str) or arm not in ("F", "X", "L") or \
            not isinstance(node, str) or type(seed) is not int or \
            type(attempt) is not int or attempt < 1:
        raise _err("release_ledger_mismatch", "audit plan entry identity is invalid")
    if cid != f"{node}__s{seed}":
        raise _err("release_ledger_mismatch", "audit plan entry campaign id differs")
    if status not in ("COMPLETE", "STOP", "INFRASTRUCTURE_STOP", "BUDGET_STOP"):
        raise _err("release_ledger_mismatch", "audit plan terminal status is invalid")
    for field in ("manifest_sha256", "start_files_sha256",
                  "prediction_ledger_sha256", "shadow_sha256"):
        if not _hex64(row.get(field)):
            raise _err("release_ledger_mismatch", f"audit plan {field} is invalid")
    configs = row.get("configs")
    if not isinstance(configs, list) or len(configs) != 2:
        raise _err("release_ledger_mismatch", "audit plan configs are incomplete")
    by_role = {}
    for entry in configs:
        if not isinstance(entry, Mapping) or entry.get("role") not in ("start", "final"):
            raise _err("release_ledger_mismatch", "audit plan config role is invalid")
        if entry["role"] in by_role:
            raise _err("release_ledger_mismatch", "duplicate audit plan config role")
        by_role[entry["role"]] = entry
    if set(by_role) != {"start", "final"}:
        raise _err("release_ledger_mismatch", "audit plan config roles are incomplete")
    final_entry = by_role["final"]
    if not _hex64(final_entry.get("config_sha256")) or \
            not _hex64(final_entry.get("final_snapshot_sha256")):
        raise _err("release_ledger_mismatch", "audit plan final configuration digest is invalid")
    start_sha = by_role["start"].get("config_sha256")
    if not _hex64(start_sha) or start_sha != row.get("start_files_sha256"):
        raise _err("release_ledger_mismatch", "audit plan start configuration digest differs")
    seeds = row.get("audit_seeds")
    if not isinstance(seeds, list) or len(seeds) != AP.K or \
            [int(s) if type(s) is int else s for s in seeds] != \
            expected_audit_seeds.get(cid):
        raise _err("release_ledger_mismatch", "audit plan audit seeds differ from the roster")
    key = (cid, str(arm))
    return key, {
        "campaign_id": cid, "arm": str(arm), "node": node, "start_seed": seed,
        "attempt": attempt, "status": status,
        "manifest_sha256": row["manifest_sha256"],
        "start_files_sha256": row["start_files_sha256"],
        "prediction_ledger_sha256": row["prediction_ledger_sha256"],
        "shadow_sha256": row["shadow_sha256"],
        "final_config_sha256": final_entry["config_sha256"],
        "final_snapshot_sha256": final_entry["final_snapshot_sha256"],
        "repetition": row.get("repetition"),
    }


def _verify_final_ledger(ctx: Mapping[str, Any]) -> dict[str, Any]:
    root = Path(ctx["root"])
    plan_path = Path(ctx["seal_inputs"]["audit_plan_path"])
    try:
        plan_raw = _require_regular(plan_path, "release_ledger_mismatch")
        plan = _strict_json(plan_raw, "audit plan")
    except ConfirmationReleaseError as exc:
        raise _err("release_ledger_mismatch", exc.detail) from exc
    if not isinstance(plan, Mapping) or plan.get("schema") != AP.SCHEMA or \
            plan.get("k") != AP.K:
        raise _err("release_ledger_mismatch", "audit plan schema differs")
    rows = plan.get("campaigns")
    if not isinstance(rows, list) or not rows or plan.get("campaign_count") != len(rows):
        raise _err("release_ledger_mismatch", "audit plan campaign count differs")

    roster = ctx["roster"]
    expected_keys = {
        (str(start["campaign_id"]), str(arm))
        for start in roster["starts"] for arm in (start.get("arm_order") or [])
    }
    expected_seeds = {
        str(start["campaign_id"]): [int(s) for s in start["audit_seeds"]]
        for start in roster["starts"]
    }
    plan_entries: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        key, entry = _plan_entry(row, expected_seeds)
        if key in plan_entries:
            raise _err("release_ledger_mismatch", "duplicate audit plan campaign entry")
        plan_entries[key] = entry
    if set(plan_entries) != expected_keys:
        raise _err("release_ledger_mismatch", "audit plan campaign set differs from the roster")

    batch_out = root / "batch-output"
    if batch_out.is_symlink() or not batch_out.is_dir():
        raise _err("release_ledger_mismatch", "batch-output directory is missing")
    attempt_dirs = sorted(
        path for path in batch_out.rglob("attempt-*")
        if path.is_dir() and re.fullmatch(r"attempt-\d+", path.name))
    if not attempt_dirs:
        raise _err("release_ledger_mismatch", "no finalized campaign attempts found")

    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for attempt_dir in attempt_dirs:
        if attempt_dir.is_symlink():
            raise _err("release_ledger_mismatch", "attempt directory is unsafe")
        number = int(attempt_dir.name.split("-", 1)[1])
        terminal_path = attempt_dir / "terminal.json"
        try:
            terminal_raw = _require_regular(terminal_path, "release_ledger_mismatch")
            terminal = _strict_json(terminal_raw, "campaign terminal")
        except ConfirmationReleaseError as exc:
            raise _err("release_ledger_mismatch", exc.detail) from exc
        if not isinstance(terminal, Mapping) or \
                terminal.get("schema") != CAMP.TERMINAL_SCHEMA:
            raise _err("release_ledger_mismatch", "campaign terminal schema differs")
        if terminal_raw != _indented_json_bytes(terminal):
            raise _err("release_ledger_mismatch", "campaign terminal bytes differ")
        cid = terminal.get("campaign_id")
        arm = terminal.get("arm")
        task = terminal.get("task")
        seed = terminal.get("start_seed")
        term_number = terminal.get("attempt")
        if not isinstance(cid, str) or arm not in ("F", "X", "L") or \
                task not in CA.TASKS or type(seed) is not int or \
                type(term_number) is not int or term_number != number:
            raise _err("release_ledger_mismatch", "campaign terminal identity is invalid")
        if attempt_dir.parent.name != arm or attempt_dir.parent.parent.name != cid:
            raise _err("release_ledger_mismatch", "campaign attempt path differs from its terminal")
        groups.setdefault((cid, str(arm)), []).append({
            "number": number, "dir": attempt_dir,
            "terminal": dict(terminal), "raw_sha256": _sha256_bytes(terminal_raw),
        })

    extra = set(groups) - expected_keys
    if extra:
        raise _err("release_ledger_mismatch", "attempts exist outside the admitted roster")
    missing = expected_keys - set(groups)
    if missing:
        raise _err("release_ledger_mismatch", "an admitted campaign has no final attempt")

    final_entries = []
    total_attempts = 0
    max_attempts = int(ctx["pins_full"]["limits"].get("max_attempts", 2))
    for key in sorted(expected_keys):
        entries = sorted(groups[key], key=lambda item: item["number"])
        numbers = [entry["number"] for entry in entries]
        if len(numbers) != len(set(numbers)) or numbers != list(range(1, numbers[-1] + 1)):
            raise _err("release_ledger_mismatch", "campaign attempt history is not contiguous")
        if len(numbers) > max_attempts:
            raise _err("release_ledger_mismatch", "campaign attempts exceed the pin limit")
        plan_entry = plan_entries[key]
        final_entry = entries[-1]
        terminal = final_entry["terminal"]
        if numbers[-1] != plan_entry["attempt"]:
            raise _err("release_ledger_mismatch", "final attempt number differs from the audit plan")
        checks = (
            ("status", "status"),
            ("task", "node"),
            ("start_seed", "start_seed"),
            ("manifest_sha256", "manifest_sha256"),
            ("start_files_sha256", "start_files_sha256"),
            ("prediction_ledger_sha256", "prediction_ledger_sha256"),
            ("shadow_sha256", "shadow_sha256"),
            ("final_snapshot_sha256", "final_snapshot_sha256"),
        )
        for term_key, plan_key in checks:
            if terminal.get(term_key) != plan_entry[plan_key]:
                raise _err("release_ledger_mismatch",
                           f"final terminal {term_key} differs from the audit plan")
        if plan_entry["repetition"] is not None and \
                terminal.get("repetition") != plan_entry["repetition"]:
            raise _err("release_ledger_mismatch", "final terminal repetition differs from the plan")
        for entry in entries[:-1]:
            prior = entry["terminal"]
            if prior.get("status") != "INFRASTRUCTURE_STOP" or \
                    prior.get("retry_allowed") is not True:
                raise _err("release_ledger_mismatch", "superseded attempt is not a retryable stop")
        campaign_dir = final_entry["dir"] / "chunk" / "campaigns" / key[0]
        snapshot_path = campaign_dir / "snapshots" / "final.json"
        try:
            snapshot_raw = _require_regular(snapshot_path, "release_ledger_mismatch")
        except ConfirmationReleaseError as exc:
            raise _err("release_ledger_mismatch", exc.detail) from exc
        if _sha256_bytes(snapshot_raw) != plan_entry["final_snapshot_sha256"]:
            raise _err("release_ledger_mismatch",
                       "final snapshot differs from the audit plan digest")
        try:
            snapshot_doc = _strict_json(snapshot_raw, "final snapshot")
        except ConfirmationReleaseError as exc:
            raise _err("release_ledger_mismatch", exc.detail) from exc
        if not isinstance(snapshot_doc, Mapping) or \
                snapshot_doc.get("config_sha256") != plan_entry["final_config_sha256"]:
            raise _err("release_ledger_mismatch",
                       "final snapshot configuration differs from the audit plan")
        final_entries.append({
            "campaign_id": key[0], "arm": key[1],
            "attempt": numbers[-1], "terminal_sha256": final_entry["raw_sha256"],
        })
        total_attempts += len(entries)

    return {
        "plan_sha256": ctx["seal_inputs"]["audit_plan_sha"],
        "campaigns": len(final_entries),
        "attempts": total_attempts,
        "final_attempts_sha256": _sha256_bytes(_canonical_bytes(final_entries)),
    }


# --------------------------------------------------------------------------- step 3: durable consumption

class _ConsumptionExists(Exception):
    """The final consumption name already exists (link would overwrite nothing)."""


def _write_all(fd: int, raw: bytes) -> None:
    view = memoryview(raw)
    while view:
        n = os.write(fd, view)
        if n <= 0:
            raise OSError("short write")
        view = view[n:]


def _fsync_directory(target: Path) -> None:
    dir_fd = os.open(target, os.O_RDONLY)
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)


def _child_call(function, args: Sequence[Any], timeout_s: float) -> dict[str, Any]:
    """Run one filesystem operation in a forked child, bounded by timeout_s.

    The child inherits the current process state (including tests' planted
    hangs or failures) and reports a small JSON status over a pipe.  On timeout
    the child is killed; no operation continues in the parent.
    """
    read_fd, write_fd = os.pipe()
    sys.stdout.flush()
    sys.stderr.flush()
    pid = os.fork()
    if pid == 0:
        os.close(read_fd)
        try:
            try:
                result = function(*args)
                payload = {"status": "ok", "result": result}
            except _ConsumptionExists:
                payload = {"status": "exists"}
            except OSError as exc:
                payload = {"status": "error", "type": type(exc).__name__,
                           "detail": str(exc)}
            except BaseException as exc:  # noqa: BLE001 - child reports fail closed
                payload = {"status": "error", "type": type(exc).__name__,
                           "detail": str(exc)}
            try:
                _write_all(write_fd, json.dumps(payload).encode("utf-8"))
            finally:
                os.close(write_fd)
        finally:
            os._exit(0)
    os.close(write_fd)
    deadline = time.monotonic() + float(timeout_s)
    chunks: list[bytes] = []
    timed_out = False
    try:
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                timed_out = True
                break
            ready, _, _ = select.select([read_fd], [], [], remaining)
            if not ready:
                timed_out = True
                break
            chunk = os.read(read_fd, 65536)
            if not chunk:
                break
            chunks.append(chunk)
    finally:
        os.close(read_fd)
    if timed_out:
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            os.waitpid(pid, 0)
        except OSError:
            pass
        return {"status": "timeout"}
    try:
        os.waitpid(pid, 0)
    except OSError:
        pass
    data = b"".join(chunks)
    if not data:
        return {"status": "error", "detail": "empty child result"}
    try:
        parsed = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return {"status": "error", "detail": "malformed child result"}
    return parsed if isinstance(parsed, dict) else {
        "status": "error", "detail": "malformed child result"}


def _probe_copy_root_once(target: Path) -> None:
    """Create, write, fsync and unlink one probe file in the copy root."""
    if not target.is_dir():
        raise OSError("copy root is not a directory")
    probe = target / (f".{CONSUMPTION_FILENAME}.probe.{os.getpid()}."
                      f"{os.urandom(8).hex()}.tmp")
    fd = os.open(probe, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        try:
            _write_all(fd, b"confirmation-release-probe\n")
            os.fsync(fd)
        finally:
            os.close(fd)
        os.unlink(probe)
    except BaseException:
        try:
            os.unlink(probe)
        except OSError:
            pass
        raise


def _atomic_write_consumption_file(target: Path, raw: bytes) -> str:
    """Write the final consumption name atomically via temp file and link."""
    if not target.is_dir():
        raise OSError("consumption root is not a directory")
    final = target / CONSUMPTION_FILENAME
    tmp = target / (f".{CONSUMPTION_FILENAME}.{os.getpid()}."
                    f"{os.urandom(8).hex()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        try:
            _write_all(fd, raw)
            os.fsync(fd)
        finally:
            os.close(fd)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    linked = False
    try:
        try:
            os.link(tmp, final)
            linked = True
        except FileExistsError as exc:
            raise _ConsumptionExists() from exc
        try:
            _fsync_directory(target)
        except OSError:
            raise
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass
    return _sha256_bytes(raw)


def _verify_consumption_final(target: Path, raw: bytes) -> str:
    final = target / CONSUMPTION_FILENAME
    if final.is_symlink() or not final.is_file():
        raise OSError("consumption record missing")
    actual = final.read_bytes()
    if actual != raw:
        raise OSError("consumption record differs")
    return _sha256_bytes(actual)


def _write_and_verify_copy_record(target: Path, raw: bytes) -> str:
    """Run entirely inside the bounded copy-root child."""
    _atomic_write_consumption_file(target, raw)
    return _verify_consumption_final(target, raw)


def _final_name_presence(target: Path) -> tuple[bool, bool]:
    """Return (checked, exists) for the final consumption name, bounded."""
    outcome = _child_call(
        lambda p: os.path.lexists(p / CONSUMPTION_FILENAME), (target,),
        COPY_IO_TIMEOUT_SECONDS)
    if isinstance(outcome, dict) and outcome.get("status") == "ok" and \
            isinstance(outcome.get("result"), bool):
        return True, bool(outcome["result"])
    return False, False


def _write_run_consumption_record(target: Path, raw: bytes) -> str:
    """Write the run-root record after the copy-root record already exists."""
    try:
        _atomic_write_consumption_file(target, raw)
        return _verify_consumption_final(target, raw)
    except _ConsumptionExists as exc:
        raise _err("release_already_consumed",
                   "analysis consumption record exists") from exc
    except OSError as exc:
        raise _err("release_consume_failed", str(exc)) from exc


def _write_copy_record_bounded(target: Path, raw: bytes) -> str:
    outcome = _child_call(_write_and_verify_copy_record, (target, raw),
                          COPY_IO_TIMEOUT_SECONDS)
    status = outcome.get("status") if isinstance(outcome, dict) else "error"
    if status == "ok":
        result = outcome.get("result")
        if not _hex64(result):
            raise _err("release_copy_write_failed", "copy record digest invalid")
        return str(result)
    if status == "exists":
        raise _err("release_already_consumed", "analysis consumption record exists")
    checked, exists = _final_name_presence(target)
    if not checked:
        raise _err("release_already_consumed",
                   "analysis consumption record cannot be checked")
    if exists:
        raise _err("release_already_consumed", "analysis consumption record exists")
    if status == "timeout":
        raise _err("release_copy_write_failed",
                   "copy record write timed out before any final link")
    detail = outcome.get("detail", "") if isinstance(outcome, dict) else ""
    raise _err("release_copy_write_failed", detail or "copy record write failed")


def _consume(ctx: Mapping[str, Any], job_id: str, roots: Sequence[Path]) -> dict[str, Any]:
    if not isinstance(job_id, str) or not job_id.strip() or len(job_id) > 200 or \
            any(ord(ch) < 32 for ch in job_id):
        raise _err("release_args_invalid", "job id is invalid")
    job_id = job_id.strip()
    time_utc = _utc()
    boot_id = _boot_id()
    seal_sha = str(ctx["seal_sha"])
    copy_target = Path(ctx["copy_root_res"])
    run_target = Path(ctx["run_root_res"])
    targets = [copy_target]
    if run_target != copy_target:
        targets.append(run_target)
    for target in targets:
        if os.path.lexists(target / CONSUMPTION_FILENAME):
            raise _err("release_already_consumed",
                       "analysis consumption record exists")

    probe = _child_call(_probe_copy_root_once, (copy_target,),
                        COPY_IO_TIMEOUT_SECONDS)
    probe_status = probe.get("status") if isinstance(probe, dict) else "error"
    if probe_status != "ok":
        detail = probe.get("detail", "") if isinstance(probe, dict) else ""
        raise _err("release_copy_probe_failed", detail or probe_status)
    if os.path.lexists(copy_target / CONSUMPTION_FILENAME) or \
            any(os.path.lexists(t / CONSUMPTION_FILENAME) for t in targets):
        raise _err("release_already_consumed", "analysis consumption record exists")

    def record_raw(target: Path) -> bytes:
        return (json.dumps({
            "schema": CONSUMPTION_SCHEMA,
            "job_id": job_id,
            "seal_digest": seal_sha,
            "seal_commit": ctx["seal_commit"],
            "seal_path": ctx["seal_rel"],
            "time_utc": time_utc,
            "boot_id": boot_id,
            "root": str(target),
        }, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")

    records = []
    raw_copy = record_raw(copy_target)
    copy_digest = _write_copy_record_bounded(copy_target, raw_copy)
    records.append({"root": str(copy_target), "relative": CONSUMPTION_FILENAME,
                    "sha256": copy_digest})

    if run_target != copy_target:
        raw_run = record_raw(run_target)
        run_digest = _write_run_consumption_record(run_target, raw_run)
        records.append({"root": str(run_target), "relative": CONSUMPTION_FILENAME,
                        "sha256": run_digest})

    return {
        "schema": CONSUMPTION_SCHEMA,
        "job_id": job_id,
        "seal_digest": seal_sha,
        "time_utc": time_utc,
        "boot_id": boot_id,
        "records": records,
    }


# --------------------------------------------------------------------------- step 4: analysis and exports

@contextlib.contextmanager
def _plan_row_guard(plan_row: Mapping[str, Any]):
    original = CA.require_stage_plan_row
    frozen = dict(plan_row)

    def _guard(*_args, **_kwargs):
        return dict(frozen)

    CA.require_stage_plan_row = _guard
    try:
        yield
    finally:
        CA.require_stage_plan_row = original


def _stop_code(output: str) -> str:
    for line in output.splitlines():
        if line.startswith("STOP: "):
            return line[len("STOP: "):].strip()
    return "unknown"


def _invoke_captured(function, argv: Sequence[str]) -> tuple[int, str]:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer), contextlib.redirect_stderr(buffer):
        rc = int(function(argv))
    return rc, buffer.getvalue()


def _run_analysis(ctx: Mapping[str, Any], plan_row: Mapping[str, Any]) -> dict[str, Any]:
    root = Path(ctx["root"])
    seal_inputs = ctx["seal_inputs"]
    result_path = root / ANALYSIS_RESULT_REL
    receipt_path = root / ANALYSIS_RECEIPT_REL
    if os.path.lexists(result_path) or os.path.lexists(receipt_path):
        raise _err("release_output_exists", "an analysis output or receipt exists")
    argv = [
        "--audits", str(seal_inputs["audits_path"]),
        "--audit-sums", str(seal_inputs["audit_sums_path"]),
        "--roster", str(seal_inputs["roster_path"]),
        "--config", str(ctx["config_path"]),
        "--plan", str(seal_inputs["audit_plan_path"]),
        "--plan-sha256", str(seal_inputs["audit_plan_sha"]),
        "--constants", str(seal_inputs["constants_path"]),
        "--constants-sha256", str(seal_inputs["constants_sha"]),
        "--pins", str(ctx["pins_full_path"]),
        "--out", str(result_path),
        "--receipt", str(receipt_path),
        "--repo-root", str(root / "src"),
    ]
    with _plan_row_guard(plan_row):
        rc, output = _invoke_captured(CA.main, argv)
    if rc != 0:
        raise _err("release_analysis_failed", _stop_code(output))
    try:
        receipt_doc = CA.verify_bound_analysis(result_path, receipt_path, root=root)
    except CA.ConfirmationAnalysisError as exc:
        raise _err("release_receipt_invalid", exc.detail or exc.code) from exc
    if receipt_doc.get("audit_records_sha256") != seal_inputs["audits_sha"] or \
            receipt_doc.get("plan_sha256") != seal_inputs["audit_plan_sha"] or \
            receipt_doc.get("constants_sha256") != seal_inputs["constants_sha"] or \
            receipt_doc.get("roster_sha256") != ctx["roster"]["roster_sha256"]:
        raise _err("release_receipt_invalid", "analysis receipt bindings differ from the release")
    row = receipt_doc.get("stage_plan_row") or {}
    if row.get("id") != CA.PLAN_ROW_ID or \
            row.get("decision_sha256") != plan_row.get("decision_sha256"):
        raise _err("release_receipt_invalid", "analysis receipt PLAN row differs")
    result_raw = _require_regular(result_path, "release_receipt_invalid")
    result_doc = _strict_json(result_raw, "analysis result")
    if not isinstance(result_doc, Mapping) or result_doc.get("schema") != CA.SCHEMA:
        raise _err("release_receipt_invalid", "analysis result schema differs")
    return {
        "result_path": result_path.resolve(),
        "result_sha": _sha256_bytes(result_raw),
        "schema": CA.SCHEMA,
        "receipt_path": receipt_path.resolve(),
        "receipt_sha": _sha256_bytes(receipt_path.read_bytes()),
    }


def _run_exports(ctx: Mapping[str, Any], plan_row: Mapping[str, Any]
                 ) -> dict[str, dict[str, Any]]:
    root = Path(ctx["root"])
    roster_path = ctx["seal_inputs"]["roster_path"]
    attempts = root / "batch-output"
    outputs: dict[str, dict[str, Any]] = {}
    for name in ("accounting", "switch", "exposure"):
        out_path = root / EXPORTS_DIR_REL / EXPORT_FILES[name]
        if os.path.lexists(out_path):
            raise _err("release_output_exists", f"{name} export exists")
        argv = [name, "--roster", str(roster_path), "--attempts", str(attempts),
                "--repo-root", str(root / "src"), "--out", str(out_path)]
        if name == "exposure":
            argv.extend(["--map", str(ctx["map_path"]),
                         "--expected-map-sha256", str(ctx["map_sha"])])
        with _plan_row_guard(plan_row):
            rc, output = _invoke_captured(EX.main, argv)
        if rc != 0:
            raise _err("release_export_failed", f"{name}:{_stop_code(output)}")
        raw = _require_regular(out_path, "release_export_failed")
        doc = _strict_json(raw, f"{name} export")
        if not isinstance(doc, Mapping) or doc.get("schema") != EXPORT_SCHEMAS[name]:
            raise _err("release_export_failed", f"{name} export schema differs")
        outputs[name] = {
            "path": out_path.resolve().relative_to(root).as_posix(),
            "schema": EXPORT_SCHEMAS[name],
            "sha256": _sha256_bytes(raw),
        }
    return outputs


def _write_release_receipt(ctx: Mapping[str, Any], job_id: str,
                           analysis_out: Mapping[str, Any],
                           exports_out: Mapping[str, Mapping[str, Any]],
                           consumption: Mapping[str, Any]) -> tuple[Path, str, dict[str, Any]]:
    root = Path(ctx["root"])
    seal = ctx["seal"]
    seal_inputs = ctx["seal_inputs"]

    def input_entry(role: str, path: Path, digest: str, *, bytes_value: int | None = None) -> dict[str, Any]:
        entry: dict[str, Any] = {"role": role, "path": _rel_to_root(root, path),
                                 "sha256": digest}
        if bytes_value is not None:
            entry["bytes"] = int(bytes_value)
        return entry

    inputs = [
        input_entry("audit_seal_root", Path(seal_inputs["root_seal_path"]),
                    seal_inputs["root_seal_sha"]),
        input_entry("audit_records", Path(seal_inputs["audits_path"]),
                    seal_inputs["audits_sha"], bytes_value=seal_inputs["audits_bytes"]),
        input_entry("audit_sums", Path(seal_inputs["audit_sums_path"]),
                    seal_inputs["audit_sums_sha"], bytes_value=seal_inputs["audit_sums_bytes"]),
        input_entry("audit_plan", Path(seal_inputs["audit_plan_path"]),
                    seal_inputs["audit_plan_sha"], bytes_value=seal_inputs["audit_plan_bytes"]),
        input_entry("constants", Path(seal_inputs["constants_path"]),
                    seal_inputs["constants_sha"]),
        input_entry("roster", Path(seal_inputs["roster_path"]),
                    seal_inputs["roster_file_sha"]),
        input_entry("pins_full", Path(ctx["pins_full_path"]), ctx["pins_full_sha"]),
        input_entry("pins_first_pair", Path(ctx["pins_first_path"]), ctx["pins_first_sha"]),
        input_entry("forecast_digests", Path(seal_inputs["forecast_path"]),
                    seal_inputs["forecast_sha"]),
        input_entry("analysis_config", Path(ctx["config_path"]), ctx["config_sha"]),
        input_entry("exposure_map", Path(ctx["map_path"]), ctx["map_sha"]),
        input_entry("batch_result", Path(ctx["batch_path"]), ctx["batch_sha"]),
        input_entry("audit_fits_state", Path(ctx["audit_state_path"]),
                    ctx["audit_state_sha"]),
    ]
    receipt = {
        "schema": RELEASE_RECEIPT_SCHEMA,
        "job_id": job_id,
        "created_utc": _utc(),
        "root": str(root),
        "copy_root": str(ctx["copy_root_res"]),
        "seal": {
            "schema": seal["schema"],
            "job_id": seal["job_id"],
            "commit": ctx["seal_commit"],
            "path": ctx["seal_rel"],
            "sha256": ctx["seal_sha"],
            "audit_records_sha256": seal["audit_records_sha256"],
            "audit_sums_sha256": seal["audit_sums_sha256"],
            "audit_plan_sha256": seal["audit_plan_sha256"],
            "audit_plan_canonical_sha256": seal.get("audit_plan_canonical_sha256"),
            "constants_sha256": seal["constants_sha256"],
            "forecast_digests_sha256": seal["forecast_digests_sha256"],
        },
        "stage": {
            "plan_row": dict(ctx["plan_row"]),
            "plan_commit": ctx["plan_row"]["head"],
            "plan_sha256": ctx["plan_row"]["plan_sha256"],
            "roster_file_sha256": ctx["roster_file_sha"],
            "roster_sha256": ctx["roster"]["roster_sha256"],
            "pins_full_sha256": ctx["pins_full_sha"],
            "pins_first_pair_sha256": ctx["pins_first_sha"],
            "root": ctx["expected_root"],
            "copy_root": ctx["expected_copy_root"],
            "code_commit": ctx["pins_full"]["code_commit"],
        },
        "consumption": {
            "schema": CONSUMPTION_SCHEMA,
            "job_id": job_id,
            "seal_digest": ctx["seal_sha"],
            "time_utc": consumption["time_utc"],
            "boot_id": consumption["boot_id"],
            "records": list(consumption["records"]),
        },
        "prediction": dict(ctx["prediction_binding"]),
        "ledger": dict(ctx["ledger_summary"]),
        "inputs": inputs,
        "outputs": {
            "analysis": {
                "path": analysis_out["result_path"].relative_to(root).as_posix(),
                "schema": analysis_out["schema"],
                "sha256": analysis_out["result_sha"],
                "receipt_path": analysis_out["receipt_path"].relative_to(root).as_posix(),
                "receipt_sha256": analysis_out["receipt_sha"],
            },
            "exports": {
                name: {
                    "path": exports_out[name]["path"],
                    "schema": exports_out[name]["schema"],
                    "sha256": exports_out[name]["sha256"],
                }
                for name in ("accounting", "switch", "exposure")
            },
        },
        "spend": {
            "batch_usage": dict(ctx["batch_usage"]),
            "audit_fits_started": ctx["audit_state"]["fits_started"],
            "audit_charged_cpu_seconds": ctx["audit_state"]["charged_cpu_seconds"],
        },
    }
    raw = (json.dumps(receipt, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    out = root / RELEASE_RECEIPT_REL
    try:
        fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise _err("release_output_exists", "release receipt exists") from exc
    except OSError as exc:
        raise _err("release_receipt_invalid", str(exc)) from exc
    try:
        view = memoryview(raw)
        while view:
            n = os.write(fd, view)
            if n <= 0:
                raise OSError("short release receipt write")
            view = view[n:]
        os.fsync(fd)
    finally:
        os.close(fd)
    return out.resolve(), _sha256_bytes(raw), receipt


# --------------------------------------------------------------------------- verification for publication

def _receipt_output_path(root: Path, rel: Any, what: str,
                         code: str = "release_receipt_invalid") -> Path:
    if not isinstance(rel, str) or not rel:
        raise _err(code, f"{what} path is missing")
    try:
        safe = _safe_rel(rel, what)
    except ConfirmationReleaseError as exc:
        raise _err(code, exc.detail) from exc
    path = _inside(root, root / safe, code)
    if path.is_symlink() or not path.is_file():
        raise _err(code, f"{what} is missing or unsafe")
    return path


def verify_release_for_publication(result_path: Path | str,
                                   release_receipt_path: Path | str,
                                   root: Path | str) -> dict[str, Any]:
    """Verify one release receipt binds the analysis result and three exports."""
    root_res = Path(root).resolve()
    result = Path(result_path)
    receipt_p = Path(release_receipt_path)
    if result.is_symlink() or receipt_p.is_symlink():
        raise _err("release_receipt_invalid", "symlink in result or release receipt")
    try:
        result_res = _inside(root_res, result, "release_receipt_invalid")
        receipt_res = _inside(root_res, receipt_p, "release_receipt_invalid")
        receipt = _strict_json(receipt_res.read_bytes(), "release receipt")
    except (OSError, ConfirmationReleaseError) as exc:
        raise _err("release_receipt_invalid", str(exc)) from exc
    if not isinstance(receipt, Mapping) or receipt.get("schema") != RELEASE_RECEIPT_SCHEMA:
        raise _err("release_receipt_invalid", "release receipt schema differs")
    if not isinstance(receipt.get("job_id"), str) or not receipt["job_id"].strip():
        raise _err("release_receipt_invalid", "release receipt job id is missing")
    declared_roots = []
    for key in ("root", "copy_root"):
        value = receipt.get(key)
        if isinstance(value, str) and value:
            declared_roots.append(Path(value).resolve(strict=False))
    if root_res not in declared_roots:
        raise _err("release_receipt_invalid", "release receipt root differs")
    seal = receipt.get("seal")
    stage = receipt.get("stage")
    if not isinstance(seal, Mapping) or not isinstance(stage, Mapping):
        raise _err("release_receipt_invalid", "release receipt seal/stage missing")
    if not _hex64(seal.get("sha256")) or \
            not _hex64(seal.get("audit_records_sha256")) or \
            not _hex64(seal.get("audit_sums_sha256")) or \
            not _hex64(seal.get("audit_plan_sha256")) or \
            not _hex64(seal.get("constants_sha256")) or \
            not _hex64(seal.get("forecast_digests_sha256")):
        raise _err("release_receipt_invalid", "release receipt seal digests are invalid")
    plan_row = stage.get("plan_row")
    if not isinstance(plan_row, Mapping) or plan_row.get("id") != CA.PLAN_ROW_ID or \
            plan_row.get("present") is not True or not _hex64(plan_row.get("decision_sha256")):
        raise _err("release_receipt_invalid", "release receipt PLAN row is invalid")
    for key in ("roster_file_sha256", "roster_sha256", "pins_full_sha256",
                "pins_first_pair_sha256"):
        if not _hex64(stage.get(key)):
            raise _err("release_receipt_invalid", f"release receipt {key} is invalid")

    prediction = receipt.get("prediction")
    if not isinstance(prediction, Mapping) or \
            not _commit40(prediction.get("commit")) or \
            not _hex64(prediction.get("sha256")) or \
            not _hex64(prediction.get("analysis_config_sha256")) or \
            not isinstance(prediction.get("path"), str) or not prediction["path"] or \
            not isinstance(prediction.get("analysis_config_path"), str) or \
            not prediction["analysis_config_path"]:
        raise _err("release_receipt_invalid", "release receipt prediction binding is invalid")
    ledger = receipt.get("ledger")
    if not isinstance(ledger, Mapping) or \
            not _hex64(ledger.get("plan_sha256")) or \
            ledger.get("plan_sha256") != seal.get("audit_plan_sha256") or \
            not _hex64(ledger.get("final_attempts_sha256")) or \
            type(ledger.get("campaigns")) is not int or ledger["campaigns"] <= 0 or \
            type(ledger.get("attempts")) is not int or ledger["attempts"] < ledger["campaigns"]:
        raise _err("release_receipt_invalid", "release receipt ledger binding is invalid")

    consumption = receipt.get("consumption")
    if not isinstance(consumption, Mapping) or \
            consumption.get("schema") != CONSUMPTION_SCHEMA or \
            consumption.get("seal_digest") != seal.get("sha256") or \
            consumption.get("job_id") != receipt.get("job_id"):
        raise _err("release_receipt_invalid", "release receipt consumption is invalid")
    consume_path = root_res / CONSUMPTION_FILENAME
    consume_raw = _require_regular(consume_path, "release_receipt_invalid")
    consume_sha = _sha256_bytes(consume_raw)
    records = consumption.get("records")
    if not isinstance(records, list) or not records or not any(
            isinstance(rec, Mapping) and rec.get("sha256") == consume_sha and
            Path(str(rec.get("root", ""))).resolve(strict=False) == root_res
            for rec in records):
        raise _err("release_receipt_invalid", "consumption record differs from release receipt")

    inputs = receipt.get("inputs")
    if not isinstance(inputs, list) or not inputs:
        raise _err("release_receipt_invalid", "release receipt inputs are missing")
    roles = set()
    role_digests: dict[str, str] = {}
    for entry in inputs:
        if not isinstance(entry, Mapping):
            raise _err("release_receipt_invalid", "release receipt input is invalid")
        role = entry.get("role")
        if not isinstance(role, str) or not role or not _hex64(entry.get("sha256")) or \
                not isinstance(entry.get("path"), str) or not entry["path"]:
            raise _err("release_receipt_invalid", "release receipt input is invalid")
        try:
            safe_input = _safe_rel(entry["path"], "release receipt input")
        except ConfirmationReleaseError as exc:
            raise _err("release_receipt_invalid", exc.detail) from exc
        _rel_to_root(root_res, root_res / safe_input)
        roles.add(role)
        role_digests[role] = entry["sha256"]
    required_roles = {"audit_records", "audit_sums", "audit_plan", "constants", "roster",
                      "pins_full", "pins_first_pair", "forecast_digests",
                      "analysis_config", "exposure_map"}
    if not required_roles.issubset(roles):
        raise _err("release_receipt_invalid", "release receipt omits a required input")
    if role_digests.get("analysis_config") != prediction["analysis_config_sha256"]:
        raise _err("release_receipt_invalid",
                   "release receipt analysis config digest differs from prediction binding")

    outputs = receipt.get("outputs")
    if not isinstance(outputs, Mapping):
        raise _err("release_receipt_invalid", "release receipt outputs are missing")
    analysis = outputs.get("analysis")
    if not isinstance(analysis, Mapping) or analysis.get("schema") != CA.SCHEMA or \
            not _hex64(analysis.get("sha256")) or not _hex64(analysis.get("receipt_sha256")):
        raise _err("release_receipt_invalid", "analysis output binding is invalid")
    analysis_path = _receipt_output_path(root_res, analysis.get("path"), "analysis")
    if analysis_path.resolve() != result_res:
        raise _err("release_receipt_invalid", "analysis result path differs")
    analysis_raw = _require_regular(analysis_path, "release_receipt_invalid")
    if _sha256_bytes(analysis_raw) != analysis["sha256"]:
        raise _err("release_receipt_invalid", "analysis result digest differs")
    analysis_doc = _strict_json(analysis_raw, "analysis result")
    if not isinstance(analysis_doc, Mapping) or analysis_doc.get("schema") != CA.SCHEMA:
        raise _err("release_receipt_invalid", "analysis result schema differs")
    analysis_receipt_path = _receipt_output_path(
        root_res, analysis.get("receipt_path"), "analysis receipt")
    analysis_receipt_raw = _require_regular(analysis_receipt_path, "release_receipt_invalid")
    if _sha256_bytes(analysis_receipt_raw) != analysis["receipt_sha256"]:
        raise _err("release_receipt_invalid", "analysis receipt digest differs")
    try:
        bound = CA.verify_bound_analysis(analysis_path, analysis_receipt_path, root=root_res)
    except CA.ConfirmationAnalysisError as exc:
        raise _err("release_receipt_invalid", exc.detail or exc.code) from exc
    if bound.get("audit_records_sha256") != seal["audit_records_sha256"] or \
            bound.get("plan_sha256") != seal["audit_plan_sha256"] or \
            bound.get("constants_sha256") != seal["constants_sha256"] or \
            bound.get("roster_sha256") != stage["roster_sha256"]:
        raise _err("release_receipt_invalid", "analysis receipt bindings differ from release")
    bound_row = bound.get("stage_plan_row") or {}
    if bound_row.get("id") != CA.PLAN_ROW_ID or \
            bound_row.get("decision_sha256") != plan_row.get("decision_sha256"):
        raise _err("release_receipt_invalid", "analysis receipt PLAN row differs")

    exports = outputs.get("exports")
    if not isinstance(exports, Mapping) or set(exports) != set(EXPORT_FILES):
        raise _err("release_receipt_invalid", "export output bindings are missing")
    for name in ("accounting", "switch", "exposure"):
        entry = exports.get(name)
        if not isinstance(entry, Mapping) or entry.get("schema") != EXPORT_SCHEMAS[name] or \
                not _hex64(entry.get("sha256")):
            raise _err("release_receipt_invalid", f"{name} export binding is invalid")
        path = _receipt_output_path(root_res, entry.get("path"), f"{name} export")
        raw = _require_regular(path, "release_receipt_invalid")
        if _sha256_bytes(raw) != entry["sha256"]:
            raise _err("release_receipt_invalid", f"{name} export digest differs")
        doc = _strict_json(raw, f"{name} export")
        if not isinstance(doc, Mapping) or doc.get("schema") != EXPORT_SCHEMAS[name]:
            raise _err("release_receipt_invalid", f"{name} export schema differs")
    return dict(receipt)


def publication_export_entries(result_path: Path | str, release_receipt_path: Path | str,
                               root: Path | str) -> list[tuple[Path, str]]:
    """Return the verified confirmation export paths and publication categories."""
    receipt = verify_release_for_publication(result_path, release_receipt_path, root)
    root_res = Path(root).resolve()
    entries = []
    for name in ("accounting", "switch", "exposure"):
        rel = receipt["outputs"]["exports"][name]["path"]
        entries.append((root_res / rel, EXPORT_CATEGORY))
    return entries


# --------------------------------------------------------------------------- public entry points

def _resolve_roots(root_arg: Path | str, expected_root: str, expected_copy_root: str
                   ) -> tuple[Path, Path, Path, list[Path]]:
    root = Path(root_arg)
    if not root.is_dir():
        raise _err("release_root_mismatch", "release root is not a directory")
    root_res = root.resolve()
    if not isinstance(expected_root, str) or not expected_root or \
            not isinstance(expected_copy_root, str) or not expected_copy_root:
        raise _err("release_args_invalid", "expected roots are required")
    run_res = Path(expected_root).resolve(strict=False)
    copy_res = Path(expected_copy_root).resolve(strict=False)
    if root_res not in (run_res, copy_res):
        raise _err("release_root_mismatch", "root is not the stage run root or copy root")
    roots: list[Path] = []
    for path in (run_res, copy_res):
        if path not in roots:
            roots.append(path)
    return root_res, run_res, copy_res, roots


def run_release(*, root: Path | str, job_id: str, seal_commit: str,
                expected_roster_sha256: str, expected_pins_full_sha256: str,
                expected_pins_first_pair_sha256: str,
                expected_root: str, expected_copy_root: str,
                config: Path | str, exposure_map: Path | str,
                expected_map_sha256: str, config_sha256: str | None = None,
                repo_root: Path | str | None = None) -> dict[str, Any]:
    root_res, run_res, copy_res, roots = _resolve_roots(
        root, expected_root, expected_copy_root)
    repo = Path(repo_root).resolve() if repo_root is not None else root_res / "src"
    if not repo.is_dir():
        raise _err("release_input_invalid", "repository not found")
    seal_doc, seal_sha, seal_commit_clean, seal_rel = _read_published_audit_seal(
        repo, seal_commit)
    seal_inputs = _check_seal_against_root(
        root=root_res, repo_root=repo, seal=seal_doc, seal_sha=seal_sha,
        seal_commit=seal_commit_clean, seal_rel=seal_rel,
        expected_roster_sha256=expected_roster_sha256)
    ctx = _verify_release(
        root=root_res, repo_root=repo, seal=seal_doc, seal_sha=seal_sha,
        seal_commit=seal_commit_clean, seal_rel=seal_rel,
        seal_inputs=seal_inputs, roots=roots,
        expected_roster_sha256=expected_roster_sha256,
        expected_pins_full_sha256=expected_pins_full_sha256,
        expected_pins_first_pair_sha256=expected_pins_first_pair_sha256,
        expected_root=expected_root, expected_copy_root=expected_copy_root,
        config_path=Path(config), config_sha256=config_sha256,
        exposure_map_path=Path(exposure_map), expected_map_sha256=expected_map_sha256)
    ctx.update({
        "root": root_res,
        "copy_root_res": copy_res,
        "run_root_res": run_res,
        "repo_root": repo,
    })
    ctx["prediction_binding"] = _verify_prediction_bindings(ctx)
    ctx["ledger_summary"] = _verify_final_ledger(ctx)
    consumption = _consume(ctx, job_id, roots)
    ctx["consumption"] = consumption
    analysis_out = _run_analysis(ctx, ctx["plan_row"])
    exports_out = _run_exports(ctx, ctx["plan_row"])
    receipt_path, receipt_sha, receipt = _write_release_receipt(
        ctx, job_id, analysis_out, exports_out, consumption)
    return {
        "job_id": job_id,
        "release_receipt": str(receipt_path),
        "release_receipt_sha256": receipt_sha,
        "analysis_result": str(root_res / ANALYSIS_RESULT_REL),
        "analysis_result_sha256": analysis_out["result_sha"],
        "exports": {name: exports_out[name]["sha256"]
                    for name in ("accounting", "switch", "exposure")},
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--job-id", required=True)
    ap.add_argument("--seal-commit", required=True, metavar="COMMIT:PATH")
    ap.add_argument("--expected-roster-sha256", required=True)
    ap.add_argument("--expected-pins-full-sha256", required=True)
    ap.add_argument("--expected-pins-first-pair-sha256", required=True)
    ap.add_argument("--expected-root", required=True)
    ap.add_argument("--expected-copy-root", required=True)
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--config-sha256")
    ap.add_argument("--exposure-map", required=True, type=Path)
    ap.add_argument("--expected-map-sha256", required=True)
    ap.add_argument("--repo-root", type=Path)
    args = ap.parse_args(list(argv) if argv is not None else None)
    try:
        summary = run_release(
            root=args.root, job_id=args.job_id, seal_commit=args.seal_commit,
            expected_roster_sha256=args.expected_roster_sha256,
            expected_pins_full_sha256=args.expected_pins_full_sha256,
            expected_pins_first_pair_sha256=args.expected_pins_first_pair_sha256,
            expected_root=args.expected_root,
            expected_copy_root=args.expected_copy_root,
            config=args.config, exposure_map=args.exposure_map,
            expected_map_sha256=args.expected_map_sha256,
            config_sha256=args.config_sha256, repo_root=args.repo_root)
    except ConfirmationReleaseError as exc:
        print(f"STOP: {exc.code}")
        return 2
    except Exception:  # noqa: BLE001 - fail closed without disclosing sealed detail
        print("STOP: release_input_invalid")
        return 2
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
