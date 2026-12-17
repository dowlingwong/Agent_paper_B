"""§4A batch driver for the variance pilot and the three-arm confirmation (local/20261216-12,
repaired by local/20261216-14 and extended by local/20261216-19).

Takes the published seed roster and the pinned manifest/runtime/limit record, writes the
per-campaign manifests (all arms of one start consecutively in the drawn order; the pilot
is 112 F/X manifests, the confirmation is N*3 F/X/L manifests with a per-arm D3 template
where the LADDER arm needs the released stage-a environment), and runs them serially on one
card pair.

Before every attempt it verifies the checkout commit and clean tree, the harness commit,
the running proposer health/process identity (pid, start time, /proc/<pid>/exe, argv) bound
to the pinned binary and model, the sidecar health digest, and the service-running memory
floor (2,048 MiB free on each card).  The proposer model/server bytes are hashed once per
server process; an unavailable service waits rather than consuming an attempt.  First
attempts and retries have separate pair-hour, charged-run and manager-request allowances;
retries are allowed once per campaign only after INFRASTRUCTURE_STOP.  Lost attempts count
their requests from the event/call ledger, or the 80-call cap with a recorded note when
unreadable.  Attempts are never re-entered: a killed attempt requires the explicit
reconciliation command, and a stopped campaign requires its terminal digest to be
acknowledged before the batch continues with the next pair.  Dry-run creates nothing.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import re
import subprocess
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.parse import urlparse

from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_pair_check as PC
from r1.c3 import a4_seed_roster as RS
from r1.c3.d3 import endpoint_guard as EG
from r1.c3.d3.summary import charged_runs_of
from r1.harness import harness_root as default_harness_root

PINS_SCHEMA = "paperb_a4_pilot_pins/v1"
PLAN_SCHEMA = "paperb_a4_pilot_plan/v1"
RESULT_SCHEMA = "paperb_a4_pilot_batch_result/v1"
RECON_SCHEMA = "paperb_a4_attempt_reconciliation/v1"
PROPOSER_MIN_FREE_MIB = 23_608
SIDECAR_MIN_FREE_MIB = 11_390
RUNNING_MIN_FREE_MIB = 2_048
MAX_CHARGED_RUNS_PER_CAMPAIGN = 20
MAX_MANAGER_REQUESTS_PER_CAMPAIGN = 80
DEFAULT_BOUNDED_PAIR_HOURS_PER_CAMPAIGN = 25.1 / 112
LIMIT_KEYS = ("pair_hours_first", "pair_hours_retry",
              "charged_runs_first", "charged_runs_retry",
              "manager_requests_first", "manager_requests_retry",
              "audit_fits", "audit_cpu_hours", "bounded_pair_hours_per_campaign")
SCIENCE_DECISION_SCHEMA = "paperb_a4_science_decision/v1"
RECONCILIATION_REASON_CODES = frozenset({
    "driver_killed", "process_lost", "host_reboot", "host_loss", "service_lost",
})


class BatchError(RuntimeError):
    """A fail-closed refusal before an attempt runs, or a bad batch/attempt binding."""


class PairHoursLimit(BatchError):
    """The remaining pair-hours allowance ended a service wait or setup."""


class ProposerUnavailable(RuntimeError):
    """The proposer service/process is not healthy right now; wait, use no attempt."""


def _canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _strict_json(raw: bytes, what: str):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise BatchError(f"{what}: duplicate JSON key")
            out[key] = value
        return out

    def constant(value):
        raise BatchError(f"{what}: non-finite JSON constant")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except (UnicodeDecodeError, ValueError) as exc:
        raise BatchError(f"{what}: invalid strict JSON") from exc


def _read_json(path: Path, what: str) -> dict:
    try:
        doc = _strict_json(Path(path).read_bytes(), what)
    except OSError as exc:
        err = BatchError(f"{what} unavailable")
        err.detail = f"{path}: {exc}"
        raise err from exc
    if not isinstance(doc, Mapping):
        raise BatchError(f"{what} must be a JSON object")
    return dict(doc)


def _is_finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _write_exclusive(path: Path, raw: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)


def _write_batch_private(out: Path, scope: str, text: Any, **fields: Any) -> str | None:
    """Append diagnostic detail to the private batch log; never printed."""
    try:
        out.mkdir(parents=True, exist_ok=True, mode=0o700)
        target = out / "private_errors.jsonl"
        row = {"scope": scope, "error": str(text), **{k: v for k, v in fields.items() if v is not None}}
        line = (json.dumps(row, sort_keys=True, allow_nan=False, default=str) + "\n").encode()
        fd = os.open(target, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            os.write(fd, line)
            os.fsync(fd)
        finally:
            os.close(fd)
        return str(target)
    except OSError:
        return None


def _write_pair_private(out: Path, campaign_id: str, record: Mapping[str, Any]) -> Path | None:
    try:
        target_dir = out / "pair-checks"
        target_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        safe = re.sub(r"[^A-Za-z0-9_.-]", "_", campaign_id) or "start"
        target = target_dir / f"{safe}.json"
        tmp = target.with_name(target.name + ".tmp")
        raw = (json.dumps(dict(record), indent=1, sort_keys=True, allow_nan=False, default=str) + "\n").encode()
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        try:
            os.write(fd, raw)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(tmp, target)
        return target
    except OSError:
        return None


def _fixed_stop_class(value: Any) -> str:
    text = str(value or "").strip()
    allowed = set(R.SCIENTIFIC_STOP_CLASSES) | set(R.OPERATIONAL_STOP_CLASSES) |         set(R.INFRASTRUCTURE_RETRY_STOP_CLASSES) | {"operational"}
    return text if text in allowed else R.DEFAULT_UNCLASSIFIED_STOP_CLASS


def _resolve_path(value: str, base_dir: Path, repo_root: Path | None = None) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    in_base = (base_dir / path)
    if in_base.exists() or repo_root is None:
        return in_base
    in_repo = Path(repo_root) / path
    return in_repo if in_repo.exists() else in_base


def _redact_error(text: Any) -> str:
    value = str(text or "")
    value = re.sub(r"(?i)\b(metric|gain|action|incumbent|reward|value)[A-Za-z0-9_]*\s*[:=]\s*[^,;\s]+",
                   "redacted", value)
    value = re.sub(r"(?i)\b(metric|gain|action|incumbent|reward|value)[A-Za-z0-9_]*\b",
                   "redacted", value)
    return value


def _admissible_match(entry: str, item: Mapping[str, Any]) -> bool:
    cid, arm = str(item["campaign_id"]), str(item["arm"])
    return entry in (cid, f"{cid}:{arm}", f"{cid}/{arm}")


def _load_roster(roster_path: Path | str) -> dict:
    path = Path(roster_path)
    doc = _read_json(path, "roster")
    schema = doc.get("schema")
    if schema == RS.SCHEMA:
        try:
            RS.check_roster(doc)
        except RS.RosterError as exc:
            err = BatchError("roster invalid")
            err.detail = str(exc)
            raise err from exc
    elif schema == CR.SCHEMA:
        try:
            CR.check_confirmation_roster(doc)
        except CR.ConfirmationRosterError as exc:
            err = BatchError("roster invalid")
            err.detail = str(exc)
            raise err from exc
    else:
        raise BatchError(f"roster schema must be {RS.SCHEMA!r} or {CR.SCHEMA!r}")
    return doc


def _template_sources(pins: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    """Resolve the D3 template for each live A4 arm.

    A single stage-b ``d3`` template remains the pilot form for F/X.  A three-arm
    confirmation adds ``d3_templates`` keyed by arm (for example L -> the released
    stage-a LADDER environment).  Both forms require one consistent runtime contract.
    """
    base = pins.get("d3")
    extra = pins.get("d3_templates")
    if base is None and extra is None:
        raise BatchError("pins d3 or d3_templates is required")
    if extra is not None and (not isinstance(extra, Mapping) or not extra):
        raise BatchError("pins d3_templates must be a non-empty mapping by arm")
    sources: dict[str, Mapping[str, Any]] = {}
    if base is not None:
        if not isinstance(base, Mapping) or base.get("schema") != "r1_d3_campaign_manifest/v1":
            raise BatchError("pins d3 must be a released r1_d3_campaign_manifest/v1 template")
        if not isinstance(base.get("route"), Mapping) or not isinstance(base.get("proposer"), Mapping):
            raise BatchError("pins d3.route and d3.proposer are required")
        base_stage = base.get("stage")
        base_arms = base.get("arms") or []
        if base_stage == "b" and "A5" in base_arms:
            sources["F"] = base
            sources["X"] = base
        elif base_stage == "a" and "LADDER" in base_arms:
            sources["L"] = base
        else:
            raise BatchError("pins d3 must be the released stage-b A5 environment for F/X "
                             "or the released stage-a LADDER environment for L")
    if extra is not None:
        for arm, template in extra.items():
            if arm not in R.LIVE_ARMS:
                raise BatchError("pins d3_templates has an unknown arm")
            if not isinstance(template, Mapping) or \
                    template.get("schema") != "r1_d3_campaign_manifest/v1":
                raise BatchError("pins d3 template must be a released r1_d3_campaign_manifest/v1 object")
            if not isinstance(template.get("route"), Mapping) or \
                    not isinstance(template.get("proposer"), Mapping):
                raise BatchError("pins d3 template requires route and proposer mappings")
            stage = template.get("stage")
            arms = template.get("arms") or []
            if arm in ("F", "X") and (stage != "b" or "A5" not in arms):
                raise BatchError("pins d3 template must be the released stage-b A5 environment")
            if arm == "L" and (stage != "a" or "LADDER" not in arms):
                raise BatchError("pins d3 template for L must be the released stage-a LADDER environment")
            sources[str(arm)] = template
    if not sources:
        raise BatchError("pins d3 or d3_templates is required")
    distinct = []
    for template in sources.values():
        if all(template is not other for other in distinct):
            distinct.append(template)
    runtime_fields = (
        ("campaign_model", lambda d: d.get("campaign_model")),
        ("harness_commit", lambda d: d.get("harness_commit")),
        ("proposer.base_url", lambda d: d.get("proposer", {}).get("base_url")),
        ("proposer.model_sha256", lambda d: d.get("proposer", {}).get("model_sha256")),
        ("route.llama_server_sha256", lambda d: d.get("route", {}).get("llama_server_sha256")),
    )
    if distinct:
        first = distinct[0]
        for template in distinct[1:]:
            for label, getter in runtime_fields:
                if getter(template) != getter(first):
                    raise BatchError(f"pins d3 templates disagree on {label}")
    return sources


def _d3_for_arm(pins: Mapping[str, Any], arm: str) -> Mapping[str, Any]:
    if arm not in R.LIVE_ARMS:
        raise BatchError("unknown live arm")
    sources = _template_sources(pins)
    if arm not in sources:
        raise BatchError("pins have no d3 template for the requested arm (released stage-a LADDER "
                         "environment required for L)")
    return sources[arm]


def _common_d3_field(pins: Mapping[str, Any], *path: str) -> Any:
    sources = _template_sources(pins)
    first = next(iter(sources.values()))
    value: Any = first
    for key in path:
        if not isinstance(value, Mapping) or key not in value:
            raise BatchError(f"pins d3 template lacks {'/'.join(path)}")
        value = value[key]
    for arm, template in sources.items():
        current: Any = template
        for key in path:
            if not isinstance(current, Mapping) or key not in current:
                raise BatchError(f"pins d3 template lacks {'/'.join(path)}")
            current = current[key]
        if current != value:
            raise BatchError(f"pins d3 templates disagree on {'/'.join(path)}")
    return value


def _roster_arm_count(roster: Mapping[str, Any] | None) -> int | None:
    """Number of distinct arms of the roster's starts, or None when unavailable."""
    if not isinstance(roster, Mapping):
        return None
    arms: set[str] = set()
    starts = roster.get("starts")
    if isinstance(starts, list):
        for start in starts:
            if isinstance(start, Mapping) and isinstance(start.get("arm_order"), list):
                arms.update(str(a) for a in start["arm_order"])
    if not arms and isinstance(roster.get("arms"), list):
        arms.update(str(a) for a in roster["arms"])
    return len(arms) or None


def _arm_count_word(n: int) -> str:
    return {2: "two", 3: "three"}.get(n, str(n))


def validate_pins(doc: Mapping[str, Any], *, roster: Mapping[str, Any] | None = None) -> dict:
    if not isinstance(doc, Mapping) or doc.get("schema") != PINS_SCHEMA:
        raise BatchError(f"pins schema must be {PINS_SCHEMA!r}")
    code = doc.get("code_commit")
    if not isinstance(code, str) or len(code) != 40 or any(c not in "0123456789abcdef" for c in code):
        raise BatchError("code_commit must be a full 40-hex commit")
    sources = _template_sources(doc)
    base_d3 = doc.get("d3") if isinstance(doc.get("d3"), Mapping) else next(iter(sources.values()))
    route = base_d3.get("route") if isinstance(base_d3.get("route"), Mapping) else {}
    route_env = route.get("environment")
    audit_nodes = [str(n) for n in base_d3.get("nodes") or [] if str(n).startswith("openml_")]
    from r1.c3 import a4_audit_runner as AR
    try:
        AR.validate_audit_environment(
            audit_worker=doc.get("audit_worker"),
            audit_data_caches=doc.get("audit_data_caches"),
            audit_thread_vars=(doc.get("audit_thread_vars")
                               or doc.get("audit_thread_env")),
            route_environment=route_env,
            data_cache_root=base_d3.get("data_cache_root"),
            tasks=audit_nodes, check_cache_files=False)
    except AR.AuditRunError as exc:
        raise BatchError(str(exc)) from exc
    a4_pins = doc.get("a4_pins")
    if not isinstance(a4_pins, Mapping):
        raise BatchError("pins a4_pins is required")
    for key in ("sidecar", "x_model"):
        if not isinstance(a4_pins.get(key), Mapping):
            raise BatchError(f"pins a4_pins.{key} is required")
    runtime = doc.get("runtime")
    if not isinstance(runtime, Mapping):
        raise BatchError("pins runtime is required")
    for key in ("proposer_model_path", "proposer_server_path"):
        if not isinstance(runtime.get(key), str) or not runtime[key]:
            raise BatchError(f"pins runtime.{key} is required")
    memory = doc.get("memory")
    if not isinstance(memory, Mapping):
        raise BatchError("pins memory is required")
    for key in ("proposer_gpu_uuid", "sidecar_gpu_uuid"):
        if not isinstance(memory.get(key), str) or not memory[key]:
            raise BatchError(f"pins memory.{key} is required")
    if memory["proposer_gpu_uuid"] == memory["sidecar_gpu_uuid"]:
        raise BatchError("proposer and sidecar must be on distinct cards/UUIDs")
    # Service-start floors (only for the service-start operation); the between-campaign
    # running floors are separate and must be at least 2,048 MiB.
    for key, floor in (("proposer_min_free_mib", PROPOSER_MIN_FREE_MIB),
                       ("sidecar_min_free_mib", SIDECAR_MIN_FREE_MIB)):
        value = memory.get(key)
        if not _is_finite_number(value) or float(value) < floor:
            raise BatchError(f"pins memory.{key} (service-start floor) must be at least {floor} MiB")
    for key in ("proposer_running_min_free_mib", "sidecar_running_min_free_mib"):
        value = memory.get(key, RUNNING_MIN_FREE_MIB)
        if not _is_finite_number(value) or float(value) < RUNNING_MIN_FREE_MIB:
            raise BatchError(f"pins memory.{key} must be at least {RUNNING_MIN_FREE_MIB} MiB")
    if not _is_finite_number(memory.get("poll_seconds")) or float(memory["poll_seconds"]) <= 0:
        raise BatchError("pins memory.poll_seconds must be positive")
    limits = doc.get("limits")
    if not isinstance(limits, Mapping):
        raise BatchError("pins limits is required")
    for key in LIMIT_KEYS:
        if not _is_finite_number(limits.get(key)) or float(limits[key]) < 0:
            raise BatchError(f"pins limits.{key} must be a non-negative finite number")
    if float(limits["bounded_pair_hours_per_campaign"]) <= 0:
        raise BatchError("pins limits.bounded_pair_hours_per_campaign must be positive")
    max_attempts = limits.get("max_attempts", 2)
    if type(max_attempts) is not int or not 1 <= max_attempts <= 2:
        raise BatchError("pins limits.max_attempts must be 1 or 2 (at most one retry per campaign)")
    if "audit_cpu_hours" not in limits:
        raise BatchError("pins limits.audit_cpu_hours is required")
    admissible = doc.get("admissible_campaign_ids")
    if admissible is None:
        admissible = doc.get("campaign_ids")
    if (not isinstance(admissible, list) or not admissible
            or any(not isinstance(x, str) or not x for x in admissible)
            or len(set(admissible)) != len(admissible)):
        raise BatchError("pins admissible_campaign_ids must be a non-empty list of distinct campaign ids")
    n_arms = _roster_arm_count(roster)
    first_pair = doc.get("first_pair_campaign_ids")
    if first_pair is not None:
        if not isinstance(first_pair, list) or not first_pair \
                or len(set(first_pair)) != len(first_pair) \
                or any(x not in admissible for x in first_pair):
            raise BatchError("pins first_pair_campaign_ids must name distinct admissible campaign ids")
        if n_arms is not None and len(first_pair) != n_arms:
            raise BatchError(
                "pins first_pair_campaign_ids must name exactly "
                f"{_arm_count_word(n_arms)} admissible campaign ids (one per arm)")
        if n_arms is None and len(first_pair) < 2:
            raise BatchError("pins first_pair_campaign_ids must name at least two admissible campaign ids")
    elif float(limits["audit_fits"]) <= 40:
        if n_arms is not None and len(admissible) != n_arms:
            raise BatchError(
                "a first-pair pin file must name exactly "
                f"{_arm_count_word(n_arms)} admissible campaign ids (one per arm)")
        if n_arms is None and len(admissible) < 2:
            raise BatchError("a first-pair pin file must name at least two admissible campaign ids")
    if "bindings" not in doc or not isinstance(doc.get("bindings"), Mapping):
        raise BatchError("pins bindings mapping is required")
    R.validate_bindings({"bindings": doc["bindings"]}, arm="F", pins=a4_pins)
    return dict(doc)


def load_pins(path: Path | str, *, roster: Mapping[str, Any] | None = None
              ) -> tuple[dict, Path, str]:
    pins_path = Path(path).resolve()
    try:
        raw = pins_path.read_bytes()
    except OSError as exc:
        err = BatchError("pins unavailable")
        err.detail = f"{pins_path}: {exc}"
        raise err from exc
    doc = validate_pins(_strict_json(raw, "pins"), roster=roster)
    pins_dir = pins_path.parent
    normalized = copy.deepcopy(doc)
    repo_hint = Path(str(normalized["repo_root"])) if normalized.get("repo_root") else None
    runtime = dict(normalized["runtime"])
    runtime["proposer_model_path"] = str(
        _resolve_path(runtime["proposer_model_path"], pins_dir, repo_hint).resolve())
    runtime["proposer_server_path"] = str(
        _resolve_path(runtime["proposer_server_path"], pins_dir, repo_hint).resolve())
    sidecar_url = str(normalized["a4_pins"]["sidecar"].get("url") or "")
    health = runtime.get("sidecar_health_url")
    if not isinstance(health, str) or not health:
        health = sidecar_url.rstrip("/") + "/health"
    runtime["sidecar_health_url"] = health
    normalized["runtime"] = runtime
    x_model = dict(normalized["a4_pins"]["x_model"])
    if isinstance(x_model.get("path"), str) and x_model["path"]:
        x_model["path"] = str(_resolve_path(x_model["path"], pins_dir, repo_hint).resolve())
    normalized["a4_pins"]["x_model"] = x_model
    bindings = copy.deepcopy(dict(normalized.get("bindings") or {}))
    for entry in bindings.values():
        if isinstance(entry, Mapping) and isinstance(entry.get("path"), str) and entry["path"]:
            entry["path"] = str(_resolve_path(entry["path"], pins_dir, repo_hint).resolve())
    normalized["bindings"] = bindings
    if "observed_path" in normalized and normalized["observed_path"]:
        normalized["observed_path"] = str(
            _resolve_path(str(normalized["observed_path"]), pins_dir, repo_hint).resolve())
    return normalized, pins_dir, hashlib.sha256(raw).hexdigest()


def _manifest_doc(item: Mapping[str, Any], pins: Mapping[str, Any]) -> dict:
    return {
        "schema": R.SCHEMA,
        "d3": copy.deepcopy(dict(_d3_for_arm(pins, item["arm"]))),
        "a4": {
            "arm": item["arm"], "code_commit": pins["code_commit"],
            "start": {"campaign_id": item["campaign_id"], "task": item["task"],
                      "start_seed": item["start_seed"], "repetition": 0},
            "arm_order": list(item["arm_order"]), "audit_seeds": list(item["audit_seeds"]),
            "max_attempts": int(pins["limits"].get("max_attempts", 2)),
            "pins": copy.deepcopy(dict(pins["a4_pins"])),
            "bindings": copy.deepcopy(dict(pins["bindings"])),
        },
    }


def build_plan(roster: Mapping[str, Any], pins: Mapping[str, Any], *, repo_root: Path | str) -> list[dict]:
    """Build the admitted manifest documents in drawn order (all arms of a start consecutively)."""
    schema = roster.get("schema")
    if schema == RS.SCHEMA:
        try:
            RS.check_roster(roster)
        except RS.RosterError as exc:
            err = BatchError("roster invalid")
            err.detail = str(exc)
            raise err from exc
    elif schema == CR.SCHEMA:
        try:
            CR.check_confirmation_roster(roster)
        except CR.ConfirmationRosterError as exc:
            err = BatchError("roster invalid")
            err.detail = str(exc)
            raise err from exc
    else:
        raise BatchError("unsupported roster schema")
    admissible = pins.get("admissible_campaign_ids") or pins.get("campaign_ids")
    if not isinstance(admissible, list) or not admissible:
        raise BatchError("pins admissible_campaign_ids are required")
    matched_entries: set[str] = set()
    items: list[dict] = []
    for start in roster["starts"]:
        for arm in start["arm_order"]:
            candidate = {"campaign_id": start["campaign_id"], "arm": arm}
            entries = [entry for entry in admissible if _admissible_match(entry, candidate)]
            if not entries:
                continue
            matched_entries.update(entries)
            item = {
                "order": len(items), "campaign_id": start["campaign_id"],
                "task": start["task"], "start_seed": start["start_seed"], "arm": arm,
                "arm_order": list(start["arm_order"]), "audit_seeds": list(start["audit_seeds"]),
            }
            doc = _manifest_doc(item, pins)
            info = R.validate_manifest(doc, base_dir=Path(repo_root), repo_root=repo_root)
            if info.arm != arm or info.campaign_id != start["campaign_id"] or info.task != start["task"]:
                raise BatchError("manifest validation bound a different start/arm")
            raw = (json.dumps(doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
            item.update({
                "manifest_doc": doc, "manifest_bytes": raw,
                "manifest_sha256": hashlib.sha256(raw).hexdigest(),
                "manifest_relpath": f"manifests/{len(items):03d}-{start['campaign_id']}-{arm}.json",
            })
            items.append(item)
    unknown = sorted(set(admissible) - matched_entries)
    if unknown:
        raise BatchError("pins name campaign ids outside the roster")
    if not items:
        raise BatchError("pins admit no campaign from the roster")
    max_items = sum(len(start["arm_order"]) for start in roster["starts"])
    if len(items) > max_items:
        raise BatchError("more admitted campaign manifests than the roster defines")
    return items


def _git(args: list[str], cwd: Path) -> str:
    try:
        proc = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, check=False)
    except OSError as exc:
        raise BatchError("cannot run git") from exc
    if proc.returncode != 0:
        raise BatchError("git command failed")
    return proc.stdout


def verify_checkout(repo_root: Path | str, expected_commit: str) -> None:
    root = Path(repo_root)
    head = _git(["rev-parse", "HEAD"], root).strip()
    if head != expected_commit:
        raise BatchError("checkout HEAD differs from pinned code_commit")
    if _git(["status", "--porcelain=v1", "--untracked-files=all"], root).strip():
        raise BatchError("checkout tree is not clean")


def verify_harness(harness_root: Path | str, expected_commit: str) -> None:
    root = Path(harness_root)
    head = _git(["rev-parse", "HEAD"], root).strip()
    if head != expected_commit:
        raise BatchError("harness HEAD differs from pinned harness_commit")
    if _git(["status", "--porcelain=v1", "--untracked-files=no"], root).strip():
        raise BatchError("harness checkout is dirty")


def _default_sidecar_probe(url: str) -> str:
    try:
        with urllib.request.urlopen(url) as response:  # noqa: S310 - pinned loopback health endpoint
            payload = _strict_json(response.read(), "sidecar health")
    except (OSError, ValueError) as exc:
        raise BatchError("sidecar health check failed") from exc
    if not isinstance(payload, Mapping) or payload.get("status") != "ok" or not isinstance(payload.get("digest"), str):
        raise BatchError("sidecar health reply is not {status: ok, digest: ...}")
    return str(payload["digest"])


def _proposer_health_url(pins: Mapping[str, Any]) -> str:
    runtime = pins["runtime"]
    if isinstance(runtime.get("proposer_health_url"), str) and runtime["proposer_health_url"]:
        url = runtime["proposer_health_url"]
    else:
        base = str(_common_d3_field(pins, "proposer", "base_url") or "")
        parsed = urlparse(base)
        path = parsed.path.rstrip("/")
        if path.endswith("/v1"):
            path = path[:-3]
        url = f"{parsed.scheme}://{parsed.netloc}{path}/health"
    parsed = urlparse(url)
    if parsed.hostname not in ("127.0.0.1", "localhost", "::1") or parsed.scheme != "http":
        raise BatchError("proposer health URL must be loopback http")
    return url


def _default_proposer_health(url: str) -> bool:
    try:
        with urllib.request.urlopen(url) as response:  # noqa: S310 - pinned loopback health endpoint
            if response.status != 200:
                return False
            payload = _strict_json(response.read(), "proposer health")
    except (OSError, ValueError):
        return False
    return isinstance(payload, Mapping) and payload.get("status") == "ok"


def _proc_stat(pid: int) -> dict | None:
    try:
        text = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
    except OSError:
        return None
    try:
        rest = text[text.rindex(")") + 2:].split()
        state = rest[0]
        start_time = int(rest[19])
    except (ValueError, IndexError):
        return None
    return {"state": state, "start_time": start_time}


def _proc_start_time(pid: int) -> int | None:
    info = _proc_stat(pid)
    return None if info is None else info["start_time"]


def _default_process_probe(pins: Mapping[str, Any]) -> dict:
    url = _proposer_health_url(pins)
    parsed = urlparse(url)
    port = parsed.port or 80
    try:
        text = subprocess.run(["ss", "-ltnp", f"sport = :{port}"], capture_output=True, text=True,
                              timeout=5, check=False).stdout
        pids = EG.parse_ss_listeners(text, port)
    except (OSError, subprocess.SubprocessError, EG.EndpointStop) as exc:
        raise ProposerUnavailable("cannot identify proposer listener") from exc
    if len(pids) != 1:
        raise ProposerUnavailable("expected one proposer listener")
    pid = int(pids[0])
    stat = _proc_stat(pid)
    if stat is None or stat["state"] == "Z":
        raise ProposerUnavailable("proposer process is not running")
    try:
        exe = os.readlink(f"/proc/{pid}/exe")
        raw_argv = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
    except OSError as exc:
        raise ProposerUnavailable("cannot read proposer process") from exc
    argv = [part.decode("utf-8", errors="surrogateescape") for part in raw_argv if part]
    if not argv:
        raise ProposerUnavailable("proposer process has an empty argv")
    return {"pid": pid, "start_time": stat["start_time"], "exe": exe, "argv": argv}


def verify_proposer_process(pins: Mapping[str, Any], *, health_probe: Callable[[str], Any] | None = None,
                            process_probe: Callable[[Mapping[str, Any]], Mapping[str, Any]] | None = None,
                            digest_cache: dict | None = None) -> dict:
    """Check health + running pid/start/exe/argv, then hash binaries once per process identity."""
    url = _proposer_health_url(pins)
    health = health_probe or _default_proposer_health
    try:
        ok = health(url)
    except Exception as exc:  # noqa: BLE001 - any health-probe failure is temporary unavailability
        raise ProposerUnavailable("proposer health probe failed") from exc
    if not ok:
        raise ProposerUnavailable("proposer /health is not ready")
    probe = process_probe or _default_process_probe
    try:
        info = probe(pins)
    except ProposerUnavailable:
        raise
    except Exception as exc:  # noqa: BLE001 - process disappearance / /proc read race -> wait
        raise ProposerUnavailable("proposer process probe failed") from exc
    if not isinstance(info, Mapping):
        raise ProposerUnavailable("proposer process probe returned no mapping")
    pid = info.get("pid")
    start = info.get("start_time")
    exe = info.get("exe")
    argv = info.get("argv")
    if type(pid) is not int or pid <= 0 or type(start) is not int or not isinstance(exe, str) \
            or not isinstance(argv, (list, tuple)) or not argv:
        raise ProposerUnavailable("proposer process identity is incomplete (pid/start_time/exe/argv)")
    server_path = Path(str(pins["runtime"]["proposer_server_path"])).resolve()
    model_path = Path(str(pins["runtime"]["proposer_model_path"])).resolve()
    if Path(exe).resolve() != server_path:
        raise ProposerUnavailable("proposer /proc exe is not the pinned server")
    argv = [str(x) for x in argv]
    try:
        argv0 = Path(argv[0]).resolve()
    except OSError:
        argv0 = Path(argv[0])
    if argv0 != server_path:
        raise ProposerUnavailable("proposer argv[0] is not the pinned server")
    model_arg = None
    for index, token in enumerate(argv):
        if token in ("-m", "--model"):
            if index + 1 < len(argv):
                model_arg = argv[index + 1]
            break
        if token.startswith("--model="):
            model_arg = token.split("=", 1)[1]
            break
    if model_arg is None or Path(model_arg).resolve() != model_path:
        raise ProposerUnavailable("proposer argv model is not the pinned model")
    identity = (pid, start)
    cache = digest_cache if digest_cache is not None else {}
    cached = identity in cache
    if cached:
        hashes = cache[identity]
    else:
        if not model_path.is_file():
            raise BatchError("pinned proposer model file missing")
        if not server_path.is_file():
            raise BatchError("pinned proposer server file missing")
        model_sha = _sha256_file(model_path)
        server_sha = _sha256_file(server_path)
        if model_sha != str(_common_d3_field(pins, "proposer", "model_sha256")):
            raise BatchError("proposer model sha256 differs from pinned")
        if server_sha != str(_common_d3_field(pins, "route", "llama_server_sha256")):
            raise BatchError("proposer server sha256 differs from pinned")
        hashes = {"model_sha256": model_sha, "server_sha256": server_sha}
        cache[identity] = hashes
    return {"pid": pid, "start_time": start, "exe": str(exe), "argv": argv,
            "model_sha256": hashes["model_sha256"], "server_sha256": hashes["server_sha256"],
            "hashes_cached": cached}


def verify_runtime_digests(pins: Mapping[str, Any], *, sidecar_probe: Callable[[str], str] | None = None,
                           health_probe: Callable[[str], Any] | None = None,
                           process_probe: Callable[[Mapping[str, Any]], Mapping[str, Any]] | None = None,
                           digest_cache: dict | None = None) -> dict:
    proposer = verify_proposer_process(pins, health_probe=health_probe, process_probe=process_probe,
                                       digest_cache=digest_cache)
    url = str(pins["runtime"]["sidecar_health_url"])
    probe = sidecar_probe or _default_sidecar_probe
    try:
        digest = probe(url)
    except BatchError:
        raise
    except Exception as exc:  # noqa: BLE001 - sidecar health failure is a hard pin/health STOP here
        raise BatchError("sidecar health check failed") from exc
    expected = str(pins["a4_pins"]["sidecar"]["expected_digest"])
    if digest != expected:
        raise BatchError("running sidecar digest differs from pinned")
    return {"proposer": proposer, "sidecar_digest": digest}


def _default_gpu_memory() -> dict[str, float]:
    try:
        proc = subprocess.run(
            ["nvidia-smi", "--query-gpu=uuid,memory.free", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, check=False,
        )
    except OSError as exc:
        raise BatchError("cannot query GPU free memory") from exc
    if proc.returncode != 0:
        raise BatchError("nvidia-smi memory query failed")
    out: dict[str, float] = {}
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) < 2:
            raise BatchError("malformed nvidia-smi memory row")
        try:
            out[parts[0]] = float(parts[1])
        except ValueError as exc:
            raise BatchError("non-numeric GPU free memory") from exc
    return out


def wait_for_memory(pins: Mapping[str, Any], *, memory_probe: Callable[[], Mapping[str, Any]] | None = None,
                    sleep: Callable[[float], None] = time.sleep,
                    on_wait: Callable[[Mapping[str, Any]], None] | None = None) -> dict:
    """Wait until both cards keep the running-service floor (2,048 MiB) free."""
    cfg = pins["memory"]
    probe = memory_probe or _default_gpu_memory
    proposer_uuid = str(cfg["proposer_gpu_uuid"])
    sidecar_uuid = str(cfg["sidecar_gpu_uuid"])
    proposer_floor = float(cfg.get("proposer_running_min_free_mib", RUNNING_MIN_FREE_MIB))
    sidecar_floor = float(cfg.get("sidecar_running_min_free_mib", RUNNING_MIN_FREE_MIB))
    poll = float(cfg["poll_seconds"])
    waits = 0
    while True:
        readings = probe()
        if not isinstance(readings, Mapping):
            raise BatchError("GPU memory probe must return a uuid->MiB mapping")
        if proposer_uuid not in readings or sidecar_uuid not in readings:
            raise BatchError("GPU memory probe lacks a pinned card UUID")
        proposer_free = readings[proposer_uuid]
        sidecar_free = readings[sidecar_uuid]
        if not _is_finite_number(proposer_free) or not _is_finite_number(sidecar_free):
            raise BatchError("GPU free-memory readings must be finite numbers")
        if float(proposer_free) >= proposer_floor and float(sidecar_free) >= sidecar_floor:
            return {"proposer_free_mib": float(proposer_free), "sidecar_free_mib": float(sidecar_free),
                    "waits": waits, "proposer_floor_mib": proposer_floor, "sidecar_floor_mib": sidecar_floor}
        waits += 1
        if on_wait is not None:
            on_wait({"phase": "memory", "proposer_free_mib": float(proposer_free),
                     "sidecar_free_mib": float(sidecar_free), "waits": waits})
        sleep(poll)


def _parse_utc(text: str, what: str) -> datetime:
    if not isinstance(text, str) or not text:
        raise BatchError(f"{what} is missing")
    try:
        value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise BatchError(f"{what} is not an ISO UTC timestamp") from exc
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _jsonl_objects(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        if not isinstance(obj, dict):
            raise ValueError("line is not a JSON object")
        out.append(obj)
    return out


def _campaign_dirs(attempt_dir: Path, campaign_id: str | None) -> list[Path]:
    base = attempt_dir / "chunk" / "campaigns"
    if campaign_id:
        exact = base / str(campaign_id)
        if exact.is_dir():
            return [exact]
    if base.is_dir():
        return sorted(p for p in base.iterdir() if p.is_dir())
    return []


def _count_runs(campaign_dirs: list[Path], terminal: Mapping[str, Any]) -> tuple[int, str]:
    for filename in ("runs.jsonl", "ledger.jsonl"):
        files = [d / filename for d in campaign_dirs if (d / filename).is_file()]
        if not files:
            continue
        total = 0
        try:
            for path in files:
                for obj in _jsonl_objects(path):
                    record = obj.get("record", obj)
                    if not isinstance(record, dict):
                        raise ValueError("record is not an object")
                    total += int(charged_runs_of(record))
            return total, f"lost:{filename}"
        except Exception:  # noqa: BLE001 - fall back to recorded terminal count
            continue
    return int(terminal.get("records_written", 0) or 0), "terminal.records_written"


def _count_requests(campaign_dirs: list[Path]) -> tuple[int, str]:
    event_files = [d / "events.jsonl" for d in campaign_dirs if (d / "events.jsonl").is_file()]
    if event_files:
        total = 0
        try:
            for path in event_files:
                total += R._event_request_count(list(_jsonl_objects(path)))
            return total, "events.llm_call"
        except Exception:  # noqa: BLE001 - try the call ledger next
            pass
    ledger_files = [d / "a4_ledger.jsonl" for d in campaign_dirs if (d / "a4_ledger.jsonl").is_file()]
    if ledger_files:
        try:
            used = 0
            seen = False
            for path in ledger_files:
                for obj in _jsonl_objects(path):
                    record = obj.get("record", obj)
                    if not isinstance(record, dict):
                        raise ValueError("ledger record is not an object")
                    charges = record.get("charges") or {}
                    value = charges.get("llm_calls_used")
                    if type(value) is int:
                        used = max(used, value)
                        seen = True
            if seen:
                return used, "a4_ledger.llm_calls_used"
        except Exception:  # noqa: BLE001 - fall through to the cap
            pass
    return MAX_MANAGER_REQUESTS_PER_CAMPAIGN, "cap_unreadable"


def _attempt_usage(attempt_dir: Path, terminal: Mapping[str, Any], *, usage_notes: list[dict]) -> dict:
    intent = _read_json(attempt_dir / "intent.json", "attempt intent")
    started = _parse_utc(intent.get("started_utc"), "intent.started_utc")
    completed = _parse_utc(terminal.get("completed_utc"), "terminal.completed_utc")
    hours = (completed - started).total_seconds() / 3600.0
    if not math.isfinite(hours) or hours < 0:
        raise BatchError("attempt duration is negative or non-finite")
    summary_path = attempt_dir / "chunk" / "summary.json"
    if summary_path.is_file():
        expected = terminal.get("chunk_summary_sha256")
        actual = _sha256_file(summary_path)
        if expected is not None and actual != expected:
            raise BatchError("chunk summary sha256 differs")
        summary = _read_json(summary_path, "chunk summary")
        runs = int(summary.get("worker_runs", terminal.get("records_written", 0)) or 0)
        runs_source = "summary.worker_runs"
        cdirs = _campaign_dirs(
            attempt_dir, str(intent.get("campaign_id") or terminal.get("campaign_id") or ""))
        if any((d / "events.jsonl").is_file() for d in cdirs):
            requests, requests_source = _count_requests(cdirs)
        else:
            requests = int(summary.get("llm_calls", 0) or 0)
            requests_source = "summary.llm_calls"
    else:
        cdirs = _campaign_dirs(attempt_dir, str(intent.get("campaign_id") or terminal.get("campaign_id") or ""))
        runs, runs_source = _count_runs(cdirs, terminal)
        requests, requests_source = _count_requests(cdirs)
        if requests_source == "cap_unreadable":
            note = {"reason": "event/call ledger unreadable; charged manager-request cap",
                    "manager_requests": requests, "source": requests_source}
            usage_notes.append(note)
    return {"pair_hours": hours, "charged_runs": runs, "manager_requests": requests,
            "runs_source": runs_source, "requests_source": requests_source}


def _root_attempt_hours(out: Path) -> tuple[float, float, int]:
    """Wall-clock hours of existing attempts under a batch root, split by attempt number."""
    attempts_root = Path(out) / "attempts"
    if not attempts_root.is_dir():
        return 0.0, 0.0, 0
    first_hours = 0.0
    retry_hours = 0.0
    count = 0
    for adir in sorted(p for p in attempts_root.rglob("*")
                       if p.is_dir() and re.fullmatch(r"attempt-\d+", p.name)):
        count += 1
        number = int(adir.name.split("-", 1)[1])
        intent_path = adir / "intent.json"
        if not intent_path.is_file():
            continue
        try:
            intent = _read_json(intent_path, "attempt intent")
            started = _parse_utc(intent.get("started_utc"), "intent.started_utc")
            terminal_path = adir / "terminal.json"
            recon_path = _reconciliation_path(adir)
            if terminal_path.is_file():
                terminal = _read_json(terminal_path, "terminal")
                completed = _parse_utc(terminal.get("completed_utc"), "terminal.completed_utc")
            elif recon_path.is_file():
                recon = _read_json(recon_path, "reconciliation record")
                completed = _parse_utc(recon.get("utc"), "reconciliation.utc")
            else:
                continue
        except (BatchError, ValueError, TypeError):
            continue
        hours = (completed - started).total_seconds() / 3600.0
        if not math.isfinite(hours) or hours < 0:
            continue
        if number == 1:
            first_hours += hours
        else:
            retry_hours += hours
    return first_hours, retry_hours, count


def _limit_stop_reason(usage: Mapping[str, Any], limits: Mapping[str, Any], attempt: int,
                       *, next_audit_fits: int = 20) -> str | None:
    bound = float(limits["bounded_pair_hours_per_campaign"])
    if attempt == 1 and usage["pair_hours_first"] >= float(limits["pair_hours_first"]):
        return "pair_hours_first hard cap reached"
    if attempt > 1 and usage["pair_hours_retry"] >= float(limits["pair_hours_retry"]):
        return "pair_hours_retry hard cap reached"
    if attempt == 1:
        if usage["pair_hours_first"] + bound > float(limits["pair_hours_first"]):
            return "pair_hours_first limit would be passed by the bounded next campaign"
        if usage["charged_runs_first"] + MAX_CHARGED_RUNS_PER_CAMPAIGN > float(limits["charged_runs_first"]):
            return "charged_runs_first hard cap would be exceeded by the next campaign"
        if usage["manager_requests_first"] + MAX_MANAGER_REQUESTS_PER_CAMPAIGN > float(limits["manager_requests_first"]):
            return "manager_requests_first hard cap would be exceeded by the next campaign"
    else:
        if usage["pair_hours_retry"] + bound > float(limits["pair_hours_retry"]):
            return "pair_hours_retry limit would be passed by the bounded next retry"
        if usage["charged_runs_retry"] + MAX_CHARGED_RUNS_PER_CAMPAIGN > float(limits["charged_runs_retry"]):
            return "charged_runs_retry hard cap would be exceeded by the next retry"
        if usage["manager_requests_retry"] + MAX_MANAGER_REQUESTS_PER_CAMPAIGN > float(limits["manager_requests_retry"]):
            return "manager_requests_retry hard cap would be exceeded by the next retry"
    if usage["audit_fits"] + next_audit_fits > float(limits["audit_fits"]):
        return "audit_fits hard cap would be exceeded by the next campaign"
    return None


def _reconciliation_path(attempt_dir: Path) -> Path:
    return attempt_dir.parent / f"{attempt_dir.name}.reconciliation.json"


def _file_digests(root: Path) -> dict[str, str]:
    out = {}
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        out[path.relative_to(root).as_posix()] = _sha256_file(path)
    return out


def _last_event(attempt_dir: Path) -> dict | None:
    candidates = sorted(attempt_dir.rglob("events.jsonl"))
    for name in ("a4_ledger.jsonl", "ledger.jsonl"):
        candidates.extend(sorted(attempt_dir.rglob(name)))
    for path in candidates:
        try:
            lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        except OSError:
            continue
        if not lines:
            continue
        raw = lines[-1]
        try:
            event = json.loads(raw)
            if isinstance(event, dict):
                event = {"event_type": event.get("event_type")}
            else:
                event = {"event_type": None}
        except ValueError:
            event = {"event_type": None}
        return {"path": path.relative_to(attempt_dir).as_posix(), "event": event}
    return None


def _default_process_info(pid: int) -> dict:
    stat = _proc_stat(pid)
    if stat is not None:
        return {"alive": stat["state"] != "Z", "start_time": stat["start_time"]}
    if Path("/proc").is_dir():
        # Linux without this pid in /proc: gone.
        return {"alive": False, "start_time": None}
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return {"alive": False, "start_time": None}
    except PermissionError:
        return {"alive": True, "start_time": None}
    return {"alive": True, "start_time": None}


def reconcile_attempt(attempt_dir: Path | str, reason: str, *,
                      process_info: Callable[[int], Mapping[str, Any]] | None = None) -> dict:
    """Explicitly reconcile a killed attempt (intent without terminal); never automatic.

    The reason must be a code from RECONCILIATION_REASON_CODES (free text is never
    stored).  The launcher job id is read from the intent; a missing id is refused.
    Spending is reconciled from the attempt records only; an unknown count leaves
    retry_allowed false.
    """
    adir = Path(attempt_dir).resolve()
    if not adir.is_dir():
        raise BatchError("attempt directory missing")
    if not isinstance(reason, str) or reason not in RECONCILIATION_REASON_CODES:
        raise BatchError("reconciliation reason must be an allowed code")
    intent_path = adir / "intent.json"
    if not intent_path.is_file():
        raise BatchError("intent.json missing")
    if (adir / "terminal.json").exists():
        raise BatchError("terminal.json already exists; reconciliation applies only to a killed attempt")
    recon_path = _reconciliation_path(adir)
    if recon_path.exists():
        raise BatchError("reconciliation record already exists")
    intent = _read_json(intent_path, "attempt intent")
    job_id = intent.get("job_id")
    if not isinstance(job_id, str) or not job_id.strip():
        raise BatchError("intent.json has no launcher job_id; a made-up id is never written")
    pid = intent.get("pid")
    if type(pid) is not int or pid <= 0:
        raise BatchError("intent.json has no recorded process pid; cannot prove the process is gone")
    probe = process_info or _default_process_info
    try:
        observed = probe(pid)
    except Exception as exc:  # noqa: BLE001 - cannot verify gone -> refuse
        raise BatchError("cannot check recorded process") from exc
    if not isinstance(observed, Mapping) or "alive" not in observed:
        raise BatchError("process check returned no alive flag")
    if observed.get("alive") is not False:
        raise BatchError("recorded process is still alive or uncertain; refusing reconciliation")
    recorded_start = intent.get("process_start_time")
    observed_start = observed.get("start_time")
    if recorded_start is not None and observed_start is not None and recorded_start != observed_start:
        # pid reused by a different process: the recorded process is gone.
        pass
    elif recorded_start is not None and Path("/proc").is_dir() and observed_start == recorded_start:
        raise BatchError("recorded process is still running; refusing reconciliation")
    cid = intent.get("campaign_id")
    cdirs = _campaign_dirs(adir, str(cid) if cid is not None else None)
    cdir = cdirs[0] if len(cdirs) == 1 else None
    spending, exposure = R.measure_spending_and_exposure(cdir, adir / "chunk" / "summary.json")
    reconciled = bool(spending.get("reconciled"))
    record = {
        "schema": RECON_SCHEMA,
        "utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "attempt_dir": str(adir),
        "attempt": intent.get("attempt"),
        "manifest_sha256": intent.get("manifest_sha256"),
        "campaign_id": intent.get("campaign_id"),
        "arm": intent.get("arm"),
        "reason": reason,
        "reason_code": reason,
        "status": "INFRASTRUCTURE_STOP", "retry_allowed": reconciled,
        "stop_class": "service_lost",
        "error": "InfrastructureStop",
        "job_id": job_id.strip(),
        "spending_reconciled": reconciled,
        "spending": spending,
        "exposure": exposure,
        "scientific_exposure": exposure.get("scientific_exposure"),
        "scientific_access": exposure.get("scientific_access"),
        "process": {"pid": pid, "recorded_start_time": recorded_start,
                    "observed_start_time": observed_start, "alive": False},
        "intent_sha256": _sha256_file(intent_path),
        "file_digests": _file_digests(adir),
        "last_event": _last_event(adir),
        "counts_as": "lost_attempt",
        "automatic": False,
    }
    raw = (json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    _write_exclusive(recon_path, raw)
    return record


def _validate_reconciliation(recon_path: Path, adir: Path, item: Mapping[str, Any], number: int) -> dict:
    recon = _read_json(recon_path, "reconciliation record")
    if recon.get("schema") != RECON_SCHEMA:
        raise BatchError("unexpected reconciliation schema")
    if recon.get("reason") not in RECONCILIATION_REASON_CODES:
        raise BatchError("reconciliation reason is not an allowed code")
    if not isinstance(recon.get("job_id"), str) or not recon["job_id"].strip():
        raise BatchError("reconciliation has no launcher job id")
    if Path(str(recon.get("attempt_dir") or "")).resolve() != adir.resolve():
        raise BatchError("reconciliation names a different attempt directory")
    intent_path = adir / "intent.json"
    if recon.get("intent_sha256") != _sha256_file(intent_path):
        raise BatchError("intent digest differs")
    if recon.get("manifest_sha256") != item["manifest_sha256"]:
        raise BatchError("manifest digest differs from the batch manifest")
    if recon.get("campaign_id") != item["campaign_id"] or recon.get("arm") != item["arm"]:
        raise BatchError("campaign/arm differs")
    if recon.get("attempt") != number:
        raise BatchError("attempt number differs")
    if not isinstance(recon.get("process"), Mapping) or recon["process"].get("alive") is not False:
        raise BatchError("reconciliation does not record the process gone")
    recorded = recon.get("file_digests")
    current = _file_digests(adir)
    if not isinstance(recorded, Mapping) or dict(recorded) != current:
        raise BatchError("attempt directory files changed after reconciliation")
    return recon


def _scan_item(item: Mapping[str, Any], out: Path, max_attempts: int) -> list[dict]:
    found: list[dict] = []
    for number in range(1, max_attempts + 1):
        adir = out / "attempts" / item["campaign_id"] / item["arm"] / f"attempt-{number:02d}"
        if not adir.exists():
            for later in range(number + 1, max_attempts + 1):
                extra = out / "attempts" / item["campaign_id"] / item["arm"] / f"attempt-{later:02d}"
                if extra.exists():
                    raise BatchError("non-contiguous attempt directory")
            break
        if not adir.is_dir():
            raise BatchError("attempt path is not a directory")
        intent_path = adir / "intent.json"
        terminal_path = adir / "terminal.json"
        recon_path = _reconciliation_path(adir)
        if not intent_path.is_file():
            raise BatchError("existing attempt directory has no intent.json; never re-entered")
        if terminal_path.is_file():
            if recon_path.exists():
                raise BatchError("both terminal and reconciliation records exist")
            terminal = _read_json(terminal_path, "terminal")
            if terminal.get("schema") != R.TERMINAL_SCHEMA:
                raise BatchError("unexpected terminal schema")
            if terminal.get("manifest_sha256") != item["manifest_sha256"]:
                raise BatchError("terminal manifest digest differs from the batch manifest")
            if terminal.get("attempt") != number:
                raise BatchError("terminal attempt number differs")
            if terminal.get("arm") != item["arm"] or terminal.get("campaign_id") != item["campaign_id"]:
                raise BatchError("terminal arm/campaign differs")
            status = terminal.get("status")
            if status not in ("COMPLETE", "INFRASTRUCTURE_STOP", "STOP", "BUDGET_STOP"):
                raise BatchError("unknown terminal status")
            row = {"number": number, "dir": adir, "path": terminal_path, "terminal": terminal,
                   "reconciled": False}
        elif recon_path.is_file():
            recon = _validate_reconciliation(recon_path, adir, item, number)
            terminal = {
                "schema": R.TERMINAL_SCHEMA, "status": "INFRASTRUCTURE_STOP",
                "retry_allowed": bool(recon.get("retry_allowed")),
                "stop_class": recon.get("stop_class") or "service_lost",
                "error": "InfrastructureStop",
                "out_dir": str(adir),
                "manifest_sha256": item["manifest_sha256"], "attempt": number,
                "arm": item["arm"], "campaign_id": item["campaign_id"],
                "job_id": recon.get("job_id"),
                "spending_reconciled": bool(recon.get("spending_reconciled")),
                "spending": recon.get("spending"),
                "exposure": recon.get("exposure"),
                "scientific_exposure": recon.get("scientific_exposure"),
                "scientific_access": recon.get("scientific_access"),
                "completed_utc": recon["utc"], "_reconciled": True,
            }
            row = {"number": number, "dir": adir, "path": recon_path, "terminal": terminal,
                   "reconciled": True}
        else:
            raise BatchError("incomplete attempt directory; never re-entered without the explicit reconciliation command")
        if found:
            prev = found[-1]["terminal"]
            if prev["status"] in ("COMPLETE", "STOP"):
                raise BatchError("an attempt exists after a terminal status")
            if prev["status"] == "INFRASTRUCTURE_STOP" and prev.get("retry_allowed") is not True:
                raise BatchError("retry exists after a non-retryable infrastructure stop")
        found.append(row)
        if row["terminal"]["status"] in ("COMPLETE", "STOP") or \
                row["terminal"].get("retry_allowed") is not True:
            continue
    return found


def _load_observed(pins: Mapping[str, Any], observed: Mapping[str, Any] | None) -> Mapping[str, Any]:
    if observed is not None:
        if not isinstance(observed, Mapping):
            raise BatchError("observed hardware record must be a mapping")
        return dict(observed)
    path = pins.get("observed_path")
    if not path:
        raise BatchError("pins observed_path or an explicit observed record is required to run")
    return _read_json(Path(str(path)), "observed hardware record")


def _write_batch_result(out: Path, result: Mapping[str, Any]) -> None:
    try:
        target = out / "batch_result.json"
        tmp = out / "batch_result.json.tmp"
        raw = (json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        tmp.write_bytes(raw)
        os.replace(tmp, target)
    except OSError:
        pass  # a result write failure must not hide the terminal/budget record


def run_batch(roster_path: Path | str, pins_path: Path | str, out_dir: Path | str, *,
              dry_run: bool = False,
              observed: Mapping[str, Any] | None = None,
              campaign_runner: Callable[..., Mapping[str, Any]] | None = None,
              memory_probe: Callable[[], Mapping[str, Any]] | None = None,
              sidecar_probe: Callable[[str], str] | None = None,
              health_probe: Callable[[str], Any] | None = None,
              process_probe: Callable[[Mapping[str, Any]], Mapping[str, Any]] | None = None,
              sleep: Callable[[float], None] = time.sleep,
              repo_root: Path | str | None = None,
              harness_root: Path | str | None = None,
              on_wait: Callable[[Mapping[str, Any]], None] | None = None,
              acknowledge_stop_digests: list[str] | tuple[str, ...] | None = None,
              science_decisions: list[Path | str | Mapping[str, Any]] | None = None,
              job_id: str | None = None,
              clock: Callable[[], float] | None = None,
              pair_hours_before: float | None = None) -> dict:
    roster = _load_roster(roster_path)
    pins, pins_dir, pins_sha = load_pins(pins_path, roster=roster)
    root = Path(repo_root or pins.get("repo_root") or os.getcwd()).resolve()
    hroot = Path(harness_root or pins.get("harness_root") or default_harness_root()).resolve()
    items = build_plan(roster, pins, repo_root=root)
    plan_summary = {
        "schema": PLAN_SCHEMA, "dry_run": bool(dry_run),
        "roster_sha256": roster["roster_sha256"], "pins_sha256": pins_sha,
        "campaigns": len(items),
        "manifests": [
            {key: item[key] for key in ("order", "campaign_id", "task", "start_seed", "arm",
                                        "arm_order", "audit_seeds", "manifest_relpath", "manifest_sha256")}
            for item in items
        ],
    }
    if dry_run:
        return plan_summary

    if not isinstance(job_id, str) or not job_id.strip():
        raise BatchError("launcher job_id is required; the batch does not start without it")
    job_id = job_id.strip()
    acks: set[str] = set()
    for digest in acknowledge_stop_digests or ():
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise BatchError("acknowledged stop digest must be a full 64-hex sha256")
        acks.add(digest)
    decisions: dict[str, dict] = {}
    decision_records: list[dict] = []
    for item_dec in science_decisions or []:
        if isinstance(item_dec, Mapping):
            dec = dict(item_dec)
            dec_sha = hashlib.sha256(_canonical_bytes(dec)).hexdigest()
        else:
            path_dec = Path(item_dec)
            raw_dec = path_dec.read_bytes()
            dec_sha = hashlib.sha256(raw_dec).hexdigest()
            dec = _strict_json(raw_dec, "science decision")
        if not isinstance(dec, Mapping) or dec.get("schema") != SCIENCE_DECISION_SCHEMA:
            raise BatchError("science decision must use schema paperb_a4_science_decision/v1")
        terminal_digest = dec.get("terminal_sha256")
        if not isinstance(terminal_digest, str) or len(terminal_digest) != 64:
            raise BatchError("science decision must name a full terminal_sha256")
        if dec.get("decision") not in ("CONTINUE", "STOP", "HOLD"):
            raise BatchError("science decision must be CONTINUE, STOP or HOLD")
        decisions[terminal_digest] = {**dict(dec), "_decision_sha256": dec_sha}
        decision_records.append({"terminal_sha256": terminal_digest, "decision": dec.get("decision"),
                                 "decision_sha256": dec_sha})

    out = Path(out_dir)
    if pair_hours_before is not None:
        if not _is_finite_number(pair_hours_before) or float(pair_hours_before) < 0:
            raise BatchError("pair_hours_before must be non-negative and finite")
        pair_hours_before_value: float | None = float(pair_hours_before)
    else:
        pair_hours_before_value = None
    earlier_first_hours, earlier_retry_hours, prior_attempt_count = _root_attempt_hours(out)
    if prior_attempt_count and pair_hours_before_value is None:
        raise BatchError("batch root already holds attempts; pair_hours_before is required")
    pair_hours_before_used = 0.0 if pair_hours_before_value is None else pair_hours_before_value
    initial_first_bucket = max(pair_hours_before_used - earlier_retry_hours, earlier_first_hours)

    clock_now = clock or time.monotonic
    pair_last = clock_now()
    pair_bucket = "first"
    usage = {"pair_hours_first": initial_first_bucket, "pair_hours_retry": earlier_retry_hours,
             "charged_runs_first": 0, "charged_runs_retry": 0,
             "manager_requests_first": 0, "manager_requests_retry": 0, "audit_fits": 0}

    out.mkdir(parents=True, exist_ok=True, mode=0o700)
    manifests_dir = out / "manifests"
    manifests_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    for item in items:
        path = out / item["manifest_relpath"]
        if path.exists():
            if path.read_bytes() != item["manifest_bytes"]:
                raise BatchError("existing manifest differs from the batch plan")
        else:
            _write_exclusive(path, item["manifest_bytes"])
    observed_doc = _load_observed(pins, observed)
    limits = pins["limits"]
    max_attempts = int(limits.get("max_attempts", 2))
    code_commit = str(pins["code_commit"])
    harness_commit = str(_common_d3_field(pins, "harness_commit"))
    runner = campaign_runner or R.run_campaign_from_manifest
    poll = float(pins["memory"]["poll_seconds"])

    accounted: set[str] = set()
    usage_notes: list[dict] = []
    acknowledged_stops: list[dict] = []
    completed = 0
    campaigns_stopped = 0
    attempts_run = 0
    last_campaign: dict | None = None
    digest_cache: dict = {}
    service_wait = {"waits": 0}
    latest_status: dict[tuple[str, str], str] = {}
    latest_rows: dict[tuple[str, str], dict] = {}
    pair_checks: dict[str, dict] = {}
    item_names: dict[tuple[str, str], tuple[str, int]] = {
        (str(it["campaign_id"]), str(it["arm"])): (str(it["task"]), int(it["start_seed"]))
        for it in items
    }
    items_by_key: dict[tuple[str, str], dict] = {
        (str(it["campaign_id"]), str(it["arm"])): it for it in items
    }
    roster_starts: dict[str, dict] = {
        str(st["campaign_id"]): st for st in roster["starts"]
    }

    def add_pair_elapsed() -> None:
        nonlocal pair_last
        now = clock_now()
        delta = max(0.0, now - pair_last) / 3600.0
        usage[f"pair_hours_{pair_bucket}"] += delta
        pair_last = now

    def set_pair_bucket(bucket: str) -> None:
        nonlocal pair_bucket
        if bucket != pair_bucket:
            add_pair_elapsed()
            pair_bucket = bucket

    def _completed_sets() -> tuple[set[tuple[str, str]], set[tuple[str, int]]]:
        complete_keys = {key for key, status in latest_status.items() if status == "COMPLETE"}
        starts = {item_names[key] for key in complete_keys if key in item_names}
        return complete_keys, starts

    def recompute_audit_fits() -> None:
        complete_keys, starts = _completed_sets()
        usage["audit_fits"] = int(R.AUDIT_K * (len(starts) + len(complete_keys)))

    def next_audit_fit_increment(item: Mapping[str, Any]) -> int:
        _complete_keys, starts = _completed_sets()
        increment = R.AUDIT_K
        if (str(item["task"]), int(item["start_seed"])) not in starts:
            increment += R.AUDIT_K
        return increment

    def account(attempt_dir: Path, terminal: Mapping[str, Any], *,
                item: Mapping[str, Any] | None = None,
                pair_hours_already_counted: bool = False) -> None:
        key = str(attempt_dir.resolve())
        if key in accounted:
            return
        accounted.add(key)
        part = _attempt_usage(attempt_dir, terminal, usage_notes=usage_notes)
        suffix = "first" if int(terminal.get("attempt") or 1) == 1 else "retry"
        if not pair_hours_already_counted:
            usage[f"pair_hours_{suffix}"] += part["pair_hours"]
        usage[f"charged_runs_{suffix}"] += part["charged_runs"]
        usage[f"manager_requests_{suffix}"] += part["manager_requests"]
        if item is not None:
            ckey = (str(item["campaign_id"]), str(item["arm"]))
        else:
            ckey = (str(terminal.get("campaign_id") or ""), str(terminal.get("arm") or ""))
        if ckey in item_names:
            latest_status[ckey] = str(terminal.get("status") or "")
            recompute_audit_fits()

    def run_start_pair_check(item: Mapping[str, Any], max_attempts: int) -> str | None:
        start = roster_starts.get(str(item["campaign_id"]))
        if not isinstance(start, Mapping):
            return None
        arms = [str(a) for a in start.get("arm_order") or []]
        needed = [a for a in ("F", "X", "L") if a in arms]
        if len(needed) < 2:
            return None
        rows = {}
        for arm in needed:
            row = latest_rows.get((str(item["campaign_id"]), arm))
            if row is None:
                return None
            terminal = row.get("terminal") or {}
            status = str(terminal.get("status") or "")
            if status not in ("COMPLETE", "STOP", "INFRASTRUCTURE_STOP", "BUDGET_STOP"):
                return None
            if status == "INFRASTRUCTURE_STOP" and terminal.get("retry_allowed") is True \
                    and int(row.get("number") or 0) < max_attempts:
                return None
            rows[arm] = row
        attempts = tuple(int(rows[a].get("number") or 0) for a in needed)
        key = str(item["campaign_id"])
        if key in pair_checks and pair_checks[key].get("_attempts") == attempts:
            return pair_checks[key].get("status")
        manifests = {}
        for arm in needed:
            entry = items_by_key.get((str(item["campaign_id"]), arm))
            if entry is None or not isinstance(entry.get("manifest_doc"), Mapping):
                return None
            manifests[arm] = entry["manifest_doc"]
        try:
            checked = PC.check_pair(start, manifests,
                                    {arm: Path(rows[arm]["dir"]) for arm in needed},
                                    {arm: rows[arm].get("terminal") for arm in needed})
        except PC.PairCheckError as exc:
            checked = {"public": {"schema": PC.SCHEMA, "campaign_id": key,
                                  "task": str(start.get("task")),
                                  "start_seed": int(start.get("start_seed")),
                                  "arms": needed, "status": exc.code},
                       "private": {"schema": PC.PRIVATE_SCHEMA, "row": None,
                                   "kind": "check_error", "field": exc.code,
                                   "detail": exc.detail}}
        public = dict(checked["public"])
        private = dict(checked["private"])
        private_arms = list(public.get("arms") or needed)
        private.update({"campaign_id": key, "task": str(start.get("task")),
                        "start_seed": int(start.get("start_seed")), "arms": private_arms,
                        "status": public.get("status")})
        _write_pair_private(out, key, private)
        public["_attempts"] = attempts
        pair_checks[key] = public
        if public.get("status") != "pass":
            _write_batch_private(out, "pair_check", f"status={public.get('status')}",
                                 campaign_id=key, row=private.get("row"),
                                 kind=private.get("kind"))
        return public.get("status")

    def finish(status: str, reason: str | None = None) -> dict:
        for entry in pair_checks.values():
            entry.pop("_attempts", None)
        add_pair_elapsed()
        recompute_audit_fits()
        result = {
            "schema": RESULT_SCHEMA, "status": status, "stop_reason": reason,
            "campaigns_total": len(items), "campaigns_completed": completed,
            "campaigns_stopped": campaigns_stopped,
            "attempts_run": attempts_run, "usage": dict(usage),
            "limits": {k: limits[k] for k in (*LIMIT_KEYS, "max_attempts", "manager_request_timeout_s")
                       if k in limits},
            "usage_notes": list(usage_notes), "acknowledged_stops": list(acknowledged_stops),
            "science_decisions": list(decision_records),
            "admissible_campaign_ids": list(pins.get("admissible_campaign_ids") or pins.get("campaign_ids") or []),
            "last_campaign": last_campaign,
            "pair_checks": [dict(pair_checks[key]) for key in sorted(pair_checks)],
            "roster_sha256": roster["roster_sha256"], "pins_sha256": pins_sha,
            "service_waits": service_wait["waits"],
            "launcher_job_id": job_id,
            "pair_hours_before": pair_hours_before_used,
            "pair_hours_state": {
                "clock": "time.monotonic" if clock is None else "injected",
                "pair_hours_before": pair_hours_before_used,
                "prior_first_attempt_hours": earlier_first_hours,
                "prior_retry_attempt_hours": earlier_retry_hours,
                "first_bucket_start_hours": initial_first_bucket,
                "bucket": pair_bucket,
                "source": "wall clock from taking the pair through setup, service waits, "
                          "requests, runs, cleanup and release",
            },
        }
        _write_batch_result(out, result)
        return result

    def pair_sleep(seconds: float) -> None:
        add_pair_elapsed()
        limit = float(limits.get(f"pair_hours_{pair_bucket}", limits.get("pair_hours_first", 0)))
        remaining_s = (limit - float(usage[f"pair_hours_{pair_bucket}"])) * 3600.0
        if remaining_s <= 0:
            raise PairHoursLimit("pair-hours allowance ended during service wait")
        sleep(min(float(seconds), remaining_s))
        add_pair_elapsed()
        if float(usage[f"pair_hours_{pair_bucket}"]) >= limit - 1e-12:
            raise PairHoursLimit("pair-hours allowance ended during service wait")

    def wait_ready() -> dict:
        while True:
            try:
                runtime_info = verify_runtime_digests(
                    pins, sidecar_probe=sidecar_probe, health_probe=health_probe,
                    process_probe=process_probe, digest_cache=digest_cache)
            except ProposerUnavailable as exc:
                service_wait["waits"] += 1
                if on_wait is not None:
                    on_wait({"phase": "proposer", "reason": str(exc), "waits": service_wait["waits"]})
                pair_sleep(poll)
                continue
            mem = wait_for_memory(pins, memory_probe=memory_probe, sleep=pair_sleep, on_wait=on_wait)
            try:
                runtime_info = verify_runtime_digests(
                    pins, sidecar_probe=sidecar_probe, health_probe=health_probe,
                    process_probe=process_probe, digest_cache=digest_cache)
            except ProposerUnavailable as exc:
                service_wait["waits"] += 1
                if on_wait is not None:
                    on_wait({"phase": "proposer", "reason": str(exc), "waits": service_wait["waits"]})
                pair_sleep(poll)
                continue
            return {"runtime": runtime_info, "memory": mem}

    for item in items:
        while True:
            try:
                existing = _scan_item(item, out, max_attempts)
            except BatchError as exc:
                _write_batch_private(out, "attempt_scan", str(exc), campaign_id=item["campaign_id"],
                                     arm=item["arm"])
                code = "reconciliation" if "reconciliation" in str(exc) else "attempt_record_refused"
                return finish("STOPPED", code)
            for row in existing:
                account(row["dir"], row["terminal"], item=item, pair_hours_already_counted=True)
            if existing:
                last_row = existing[-1]
                latest_rows[(str(item["campaign_id"]), str(item["arm"]))] = last_row
                last = last_row["terminal"]
                if last.get("status") == "COMPLETE":
                    completed += 1
                    last_campaign = {"campaign_id": item["campaign_id"], "arm": item["arm"],
                                     "attempt": last_row["number"], "status": "COMPLETE"}
                    break
                if last.get("status") == "BUDGET_STOP":
                    last_campaign = {"campaign_id": item["campaign_id"], "arm": item["arm"],
                                     "attempt": last_row["number"], "status": "BUDGET_STOP"}
                    return finish("LIMIT_STOP", "synchronous budget STOP; records kept")
                if last.get("status") in ("STOP", "INFRASTRUCTURE_STOP") and (
                        last.get("status") == "STOP"
                        or last_row["number"] >= max_attempts or last.get("retry_allowed") is not True):
                    stopped_path = last_row["path"]
                    digest = _sha256_file(stopped_path)
                    stop_class = last.get("stop_class") or R.classify_stop_class(last.get("error"))
                    if not isinstance(stop_class, str) or not stop_class:
                        stop_class = R.DEFAULT_UNCLASSIFIED_STOP_CLASS
                    scientific = stop_class not in R.OPERATIONAL_STOP_CLASSES
                    decision = decisions.get(digest)
                    if scientific:
                        if decision is None or decision.get("decision") != "CONTINUE":
                            last_campaign = {"campaign_id": item["campaign_id"], "arm": item["arm"],
                                             "attempt": last_row["number"], "status": "STOP"}
                            _write_batch_private(out, "campaign_stop", str(last.get("error") or ""),
                                                 campaign_id=item["campaign_id"], arm=item["arm"],
                                                 stop_class=stop_class)
                            return finish("SCIENCE_STOP",
                                          f"science_stop:{_fixed_stop_class(stop_class)}")
                    else:
                        marker = out / "acknowledged_stops" / f"{digest}.json"
                        if digest not in acks and not marker.is_file():
                            stop_status = ("INFRASTRUCTURE_STOP" if last.get("status") == "INFRASTRUCTURE_STOP"
                                           else "CAMPAIGN_STOP")
                            last_campaign = {"campaign_id": item["campaign_id"], "arm": item["arm"],
                                             "attempt": last_row["number"], "status": last.get("status")}
                            _write_batch_private(out, "campaign_stop", str(last.get("error") or ""),
                                                 campaign_id=item["campaign_id"], arm=item["arm"],
                                                 stop_class=stop_class)
                            return finish(stop_status, "campaign_stop")
                        if not marker.is_file():
                            marker_doc = {
                                "schema": "paperb_a4_acknowledged_stop/v1", "terminal_sha256": digest,
                                "terminal_path": str(stopped_path), "campaign_id": item["campaign_id"],
                                "arm": item["arm"], "attempt": last_row["number"],
                                "utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                            }
                            _write_exclusive(marker, (json.dumps(marker_doc, indent=1, sort_keys=True) + "\n").encode())
                    campaigns_stopped += 1
                    ack_entry = {"terminal_sha256": digest, "campaign_id": item["campaign_id"],
                                 "arm": item["arm"], "attempt": last_row["number"],
                                 "stop_class": _fixed_stop_class(stop_class)}
                    if decision is not None:
                        ack_entry["science_decision_sha256"] = decision.get("_decision_sha256")
                    acknowledged_stops.append(ack_entry)
                    last_campaign = {"campaign_id": item["campaign_id"], "arm": item["arm"],
                                     "attempt": last_row["number"], "status": "STOP_ACKNOWLEDGED"}
                    break

            next_attempt = len(existing) + 1
            if next_attempt > max_attempts:
                return finish("INFRASTRUCTURE_STOP", "attempt limit reached")
            suffix = "first" if next_attempt == 1 else "retry"
            set_pair_bucket(suffix)
            add_pair_elapsed()
            next_inc = next_audit_fit_increment(item)
            reason = _limit_stop_reason(usage, limits, next_attempt, next_audit_fits=next_inc)
            if reason is not None:
                return finish("LIMIT_STOP", reason)
            try:
                verify_checkout(root, code_commit)
                verify_harness(hroot, harness_commit)
                ready = wait_ready()
            except PairHoursLimit as exc:
                return finish("LIMIT_STOP", str(exc))
            except (BatchError, R.RunnerError, R.A.AdapterStop, OSError, ValueError) as exc:
                _write_batch_private(out, "precondition", f"{type(exc).__name__}: {exc}",
                                     campaign_id=item["campaign_id"], arm=item["arm"])
                return finish("STOPPED", "precondition_refused")
            add_pair_elapsed()
            next_inc = next_audit_fit_increment(item)
            reason = _limit_stop_reason(usage, limits, next_attempt, next_audit_fits=next_inc)
            if reason is not None:
                return finish("LIMIT_STOP", reason)
            # A wait may have lasted; check the static checkout/harness once more before starting.
            try:
                verify_checkout(root, code_commit)
                verify_harness(hroot, harness_commit)
            except (BatchError, R.RunnerError, R.A.AdapterStop, OSError, ValueError) as exc:
                _write_batch_private(out, "precondition", f"{type(exc).__name__}: {exc}",
                                     campaign_id=item["campaign_id"], arm=item["arm"])
                return finish("STOPPED", "precondition_refused")
            add_pair_elapsed()

            manifest_path = out / item["manifest_relpath"]
            attempt_dir = out / "attempts" / item["campaign_id"] / item["arm"] / f"attempt-{next_attempt:02d}"
            if attempt_dir.exists():
                return finish("STOPPED", "attempt_directory_exists")
            prior_path = existing[-1]["path"] if existing else None
            if prior_path is not None and next_attempt > 1:
                try:
                    R.check_retry_allowed(prior_path, manifest_sha256=item["manifest_sha256"],
                                          attempt=next_attempt, max_attempts=max_attempts)
                except R.RunnerError as exc:
                    _write_batch_private(out, "retry_admission", f"{type(exc).__name__}: {exc}",
                                         campaign_id=item["campaign_id"], arm=item["arm"])
                    return finish("STOPPED", "retry_admission_refused")
            limit_suffix = float(limits.get(f"pair_hours_{suffix}", limits.get("pair_hours_first", 0)))
            remaining_hours = max(0.0, limit_suffix - float(usage[f"pair_hours_{suffix}"]))
            pair_deadline = time.monotonic() + remaining_hours * 3600.0
            try:
                result = runner(
                    manifest_path, attempt_dir, manifest_sha256=item["manifest_sha256"],
                    attempt=next_attempt, prior_terminal=prior_path,
                    observed=observed_doc, harness=hroot, repo_root=root,
                    job_id=job_id, limits=dict(limits), prior_usage=dict(usage),
                    pair_deadline=pair_deadline,
                )
            except Exception as exc:  # noqa: BLE001 - preserve every failure as a batch stop
                _write_batch_private(out, "campaign_runner", f"{type(exc).__name__}: {exc}",
                                     campaign_id=item["campaign_id"], arm=item["arm"])
                return finish("STOPPED", "campaign_runner_failed")
            attempts_run += 1
            if not (attempt_dir / "terminal.json").is_file():
                if isinstance(result, Mapping):
                    try:
                        _write_exclusive(attempt_dir / "terminal.json",
                                         (json.dumps(dict(result), indent=1, sort_keys=True) + "\n").encode())
                    except OSError as exc:
                        _write_batch_private(out, "terminal_write", str(exc),
                                             campaign_id=item["campaign_id"], arm=item["arm"])
                        return finish("STOPPED", "runner_returned_no_terminal_record")
                else:
                    return finish("STOPPED", "runner returned no terminal record")
            add_pair_elapsed()
            try:
                terminal_doc = _read_json(attempt_dir / "terminal.json", "terminal")
            except BatchError:
                terminal_doc = dict(result) if isinstance(result, Mapping) else None
            if terminal_doc is not None:
                account(attempt_dir, terminal_doc, item=item, pair_hours_already_counted=True)
                latest_rows[(str(item["campaign_id"]), str(item["arm"]))] = {
                    "number": next_attempt, "dir": attempt_dir,
                    "path": attempt_dir / "terminal.json", "terminal": terminal_doc}
        pair_status = run_start_pair_check(item, max_attempts)
        if pair_status is not None and pair_status != "pass":
            last_campaign = {"campaign_id": item["campaign_id"], "arm": item["arm"],
                             "attempt": int(latest_rows.get((str(item["campaign_id"]),
                                                             str(item["arm"])), {}).get("number") or 0),
                             "status": "SCIENCE_STOP"}
            return finish("SCIENCE_STOP", f"pair_check:{pair_status}")
    return finish("COMPLETE", None)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--roster", type=Path)
    ap.add_argument("--pins", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--observed", type=Path)
    ap.add_argument("--job-id", help="launcher job id (required unless --dry-run)")
    ap.add_argument("--repo-root", type=Path)
    ap.add_argument("--harness-root", type=Path)
    ap.add_argument("--acknowledge-stop", action="append", default=[],
                    help="terminal sha256 to acknowledge so the batch continues with the next pair")
    ap.add_argument("--science-decision", action="append", default=[], type=Path,
                    help="Science decision JSON bound to a scientific terminal digest")
    ap.add_argument("--reconcile-attempt", type=Path,
                    help="explicitly reconcile a killed attempt (intent without terminal)")
    ap.add_argument("--reason", help="reason recorded in a reconciliation record")
    ap.add_argument("--pair-hours-before", type=float,
                    help="wall-clock pair-hours used on this batch root before this call")
    args = ap.parse_args(argv)
    def _private_cli(text: str) -> None:
        out_path = args.out
        if out_path is None:
            return
        try:
            if out_path.is_dir():
                _write_batch_private(out_path, "cli", text)
            else:
                out_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                target = out_path.parent / (out_path.name + ".private_errors.jsonl")
                row = {"scope": "cli", "error": text}
                fd = os.open(target, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
                try:
                    os.write(fd, (json.dumps(row, sort_keys=True) + "\n").encode())
                    os.fsync(fd)
                finally:
                    os.close(fd)
        except OSError:
            pass

    if args.reconcile_attempt is not None:
        if not args.reason:
            ap.error("--reconcile-attempt requires --reason")
        try:
            record = reconcile_attempt(args.reconcile_attempt, args.reason)
        except (BatchError, OSError, ValueError) as exc:
            _private_cli(f"{type(exc).__name__}: {exc}")
            print("STOP: batch_error")
            return 2
        public = {k: record.get(k) for k in ("schema", "attempt", "reason", "status",
                                             "retry_allowed", "stop_class", "error",
                                             "spending_reconciled")}
        print(json.dumps(public, indent=1, sort_keys=True, allow_nan=False))
        return 0
    if args.roster is None or args.pins is None:
        ap.error("--roster and --pins are required")
    if not args.dry_run and args.out is None:
        ap.error("--out is required unless --dry-run is given")
    if not args.dry_run and not args.job_id:
        ap.error("--job-id is required unless --dry-run is given")
    try:
        observed = _read_json(args.observed, "observed hardware record") if args.observed else None
        result = run_batch(
            args.roster, args.pins, args.out if args.out is not None else Path("-"),
            dry_run=args.dry_run, observed=observed,
            repo_root=args.repo_root, harness_root=args.harness_root,
            acknowledge_stop_digests=args.acknowledge_stop,
            science_decisions=args.science_decision, job_id=args.job_id,
            pair_hours_before=args.pair_hours_before,
        )
    except (BatchError, RS.RosterError, R.RunnerError, R.A.AdapterStop, OSError, ValueError) as exc:
        _private_cli(f"{type(exc).__name__}: {exc}")
        print("STOP: batch_error")
        return 2
    print(json.dumps(result, indent=1, sort_keys=True, allow_nan=False))
    if result.get("dry_run"):
        return 0
    return 0 if result.get("status") == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
