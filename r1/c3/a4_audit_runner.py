"""§4A audit runner over the released audit code (local/20261216-12, tier 2).

Reads the audit plan built by ``a4_audit_plan`` and runs each start configuration once
per start (shared by the F/X/L arms), then each campaign's final configuration, on the ten
paired audit seeds with the released ``r1.c3.d3.audit.audit_config`` / cache code on CPU.
Writes audit records only (per-seed metrics, deltas, y_raw/Y, cache flags and failures); it
does not summarize variance or interpret outcomes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import resource
import subprocess
from collections import OrderedDict
from pathlib import Path
from typing import Any, Callable, Mapping

from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_campaign_runner as R
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256
from r1.harness import harness_root as default_harness_root

SCHEMA = "paperb_a4_audit_run/v1"
K = AP.K
DEFAULT_AUDIT_CPU_HOURS = 4.3
DEFAULT_AUDIT_FITS_LIMIT = 2240
AUDIT_FIT_BOUND_CPU_S = 600.0
AUDIT_FITS_STATE_SCHEMA = "paperb_a4_audit_fits_state/v1"
BINDING_FIELDS = ("x_model", "donor_counts", "folds", "seed_registry")
BINDING_COMMON = BINDING_FIELDS


class AuditBudgetStop(RuntimeError):
    """Synchronous audit CPU budget STOP."""


def _children_cpu_seconds() -> float:
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return float(usage.ru_utime + usage.ru_stime)


class AuditRunError(ValueError):
    """A plan, constants or audit-record refusal."""


def _canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _read_json(path: Path, what: str) -> dict:
    try:
        doc = R._strict_json(Path(path).read_bytes(), what)
    except OSError as exc:
        raise AuditRunError(f"{what} unavailable: {path}: {exc}") from exc
    except R.RunnerError as exc:
        raise AuditRunError(str(exc)) from exc
    if not isinstance(doc, Mapping):
        raise AuditRunError(f"{what} must be a JSON object")
    return dict(doc)


def _is_finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _plan_configs(row: Mapping[str, Any]) -> tuple[Mapping[str, Any], Mapping[str, Any]]:
    configs = row.get("configs")
    if not isinstance(configs, list) or len(configs) != 2:
        raise AuditRunError("each plan campaign must carry start and final configs")
    by_role = {}
    for entry in configs:
        if not isinstance(entry, Mapping) or entry.get("role") not in ("start", "final"):
            raise AuditRunError("plan config roles must be start and final")
        if entry["role"] in by_role:
            raise AuditRunError("duplicate plan config role")
        by_role[entry["role"]] = entry
    if set(by_role) != {"start", "final"}:
        raise AuditRunError("plan campaign lacks start or final config")
    for entry in by_role.values():
        if not isinstance(entry.get("config"), Mapping) or not entry["config"]:
            raise AuditRunError("plan config must be a non-empty file map")
        if entry.get("config_sha256") != config_sha256(entry["config"]):
            raise AuditRunError("plan config_sha256 differs from its configuration")
        if not isinstance(entry.get("seeds"), list) or len(entry["seeds"]) != K:
            raise AuditRunError("plan config must carry the ten audit seeds")
    return by_role["start"], by_role["final"]


def validate_plan(plan: Mapping[str, Any]) -> dict:
    if not isinstance(plan, Mapping) or plan.get("schema") != AP.SCHEMA:
        raise AuditRunError(f"plan schema must be {AP.SCHEMA!r}")
    if plan.get("k") != K:
        raise AuditRunError(f"plan must use K={K}")
    campaigns = plan.get("campaigns")
    if not isinstance(campaigns, list) or not campaigns:
        raise AuditRunError("plan has no campaigns")
    seen: set[tuple[str, str]] = set()
    groups: dict[tuple[str, int], dict[str, Any]] = {}
    common_bindings: dict[str, str] | None = None
    for row in campaigns:
        if not isinstance(row, Mapping):
            raise AuditRunError("plan campaign row is not an object")
        for key in ("campaign_dir", "attempt_dir", "manifest_path", "manifest_sha256", "attempt",
                    "stage", "arm", "node", "start_seed", "repetition", "campaign_id",
                    "audit_seeds", "bindings", "prediction_ledger_sha256", "shadow_sha256",
                    "start_files_sha256"):
            if key not in row:
                raise AuditRunError(f"plan campaign row lacks {key!r}")
        if row["arm"] not in R.LIVE_ARMS:
            raise AuditRunError(f"plan arm must be one of {R.LIVE_ARMS}, got {row['arm']!r}")
        if row["stage"] != R.STAGE:
            raise AuditRunError(f"plan stage must be {R.STAGE!r}")
        if type(row["start_seed"]) is not int or row["start_seed"] <= 0:
            raise AuditRunError("plan start_seed must be a positive integer")
        seeds = row["audit_seeds"]
        if (not isinstance(seeds, list) or len(seeds) != K
                or any(type(seed) is not int or seed <= 0 for seed in seeds)
                or len(set(seeds)) != K):
            raise AuditRunError("plan audit_seeds must be ten distinct positive integers")
        for digest_field in ("prediction_ledger_sha256", "shadow_sha256", "start_files_sha256"):
            value = row.get(digest_field)
            if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
                raise AuditRunError(f"plan {digest_field} must be a full 64-hex digest")
        bindings = row.get("bindings")
        if not isinstance(bindings, Mapping):
            raise AuditRunError("plan campaign row lacks the required binding files")
        canon = {}
        for field in BINDING_FIELDS:
            val = bindings.get(field)
            if not isinstance(val, Mapping):
                raise AuditRunError(f"plan binding {field} must be {{path, sha256}}")
            path = val.get("path")
            digest = val.get("sha256")
            if not isinstance(path, str) or not path:
                raise AuditRunError(f"plan binding {field} needs a path")
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise AuditRunError(f"plan binding {field} must be a full 64-hex digest")
            canon[field] = digest
        if common_bindings is None:
            common_bindings = {k: canon[k] for k in BINDING_COMMON}
        elif any(canon[k] != common_bindings[k] for k in BINDING_COMMON):
            raise AuditRunError("plan campaign bindings differ across the batch")
        key = (str(row["campaign_id"]), str(row["arm"]))
        if key in seen:
            raise AuditRunError(f"duplicate plan campaign {key}")
        seen.add(key)
        start_cfg, final_cfg = _plan_configs(row)
        if start_cfg["seeds"] != seeds or final_cfg["seeds"] != seeds:
            raise AuditRunError("plan config seeds differ from the campaign audit_seeds")
        if start_cfg["config_sha256"] != row["start_files_sha256"]:
            raise AuditRunError("plan start-files digest differs from the start configuration")
        group_key = (str(row["node"]), int(row["start_seed"]))
        summary = {"audit_seeds": list(seeds), "start_sha": start_cfg["config_sha256"],
                   "start_files_sha256": row["start_files_sha256"]}
        old = groups.get(group_key)
        if old is None:
            groups[group_key] = summary
        elif old != summary:
            raise AuditRunError(f"{group_key}: arms of one start differ in seeds or start config "
                             f"(or start files digest)")
    return dict(plan)


def verify_harness(harness_root: Path | str, expected_commit: str) -> dict:
    """Verify the harness checkout commit and cleanliness against its pin; record the result."""
    if not isinstance(expected_commit, str) or len(expected_commit) != 40 \
            or any(c not in "0123456789abcdef" for c in expected_commit):
        raise AuditRunError("harness_commit must be a full 40-hex commit pin")
    root = Path(harness_root).resolve()
    if not root.is_dir():
        raise AuditRunError(f"harness root missing: {root}")
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root), capture_output=True,
                              text=True, check=True).stdout.strip()
        status = subprocess.run(["git", "status", "--porcelain=v1", "--untracked-files=all"],
                                cwd=str(root), capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise AuditRunError(f"cannot verify harness checkout {root}: {exc}") from exc
    if head != expected_commit:
        raise AuditRunError(f"harness HEAD {head} differs from pinned harness_commit {expected_commit}")
    if status.strip():
        raise AuditRunError(f"harness checkout is dirty: {root}")
    return {"root": str(root), "commit": head, "clean": True, "pin": expected_commit}


def planned_audit_fits(plan_doc: Mapping[str, Any]) -> int:
    """Fits a complete audit plan starts: shared start config once per start, final per campaign."""
    campaigns = plan_doc.get("campaigns")
    if not isinstance(campaigns, list) or not campaigns:
        raise AuditRunError("plan has no campaigns")
    groups = {(str(row["node"]), int(row["start_seed"])) for row in campaigns}
    return int(K * (len(groups) + len(campaigns)))


def _write_fit_state(out: Path, *, used: int, limit: int | None) -> None:
    payload = {
        "schema": AUDIT_FITS_STATE_SCHEMA,
        "fits_started": int(used),
        "fits_limit": None if limit is None else int(limit),
    }
    raw = (json.dumps(payload, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    target = out / "audit_fits_state.json"
    tmp = out / "audit_fits_state.json.tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, target)


def check_audit_admission(plan_doc: Mapping[str, Any], *,
                          audit_fits_limit: int,
                          audit_fits_started: int,
                          audit_cpu_hours_limit: float,
                          audit_cpu_seconds_used: float,
                          repeat_cpu_seconds_bound: float | None = None,
                          prior_audit_zero_exposure: bool = False,
                          cpu_admission_retry: bool = False,
                          cpu_admission_retry_used: bool = False,
                          operation_bound_cpu_minutes: float | None = None,
                          operation_key: str | None = None) -> dict:
    """Admit a first or repeated audit run against the remaining fit and CPU allowances.

    A repeat after an interruption needs enough remaining fits for the complete plan and a
    positive CPU-seconds bound covered by the remaining CPU allowance.  A zero-exposure CPU
    admission retry (R1-BC-CPU-ADMISSION-RETRY) is distinguished by measured zero exposure,
    one unused allowance, an operation key and an operation bound of at most 15 CPU minutes.
    """
    if type(audit_fits_limit) is not int or audit_fits_limit <= 0:
        raise AuditRunError("audit_fits_limit must be a positive integer")
    if type(audit_fits_started) is not int or audit_fits_started < 0:
        raise AuditRunError("audit_fits_started must be a non-negative integer")
    if not _is_finite_number(audit_cpu_hours_limit) or float(audit_cpu_hours_limit) <= 0:
        raise AuditRunError("audit_cpu_hours_limit must be positive and finite")
    if not _is_finite_number(audit_cpu_seconds_used) or float(audit_cpu_seconds_used) < 0:
        raise AuditRunError("audit_cpu_seconds_used must be non-negative and finite")
    required_fits = planned_audit_fits(plan_doc)
    remaining_fits = int(audit_fits_limit) - int(audit_fits_started)
    remaining_cpu_seconds = float(audit_cpu_hours_limit) * 3600.0 - float(audit_cpu_seconds_used)
    if remaining_cpu_seconds < 0:
        raise AuditRunError("audit CPU allowance is already exhausted")
    is_repeat = bool(audit_fits_started > 0 or float(audit_cpu_seconds_used) > 0 or cpu_admission_retry)
    if not is_repeat:
        if remaining_fits < required_fits:
            raise AuditRunError(
                f"audit initial admission refused: remaining fits {remaining_fits} below required {required_fits}")
        return {
            "kind": "initial",
            "required_fits": required_fits,
            "prior_fits_started": int(audit_fits_started),
            "remaining_fits": remaining_fits,
            "remaining_cpu_seconds": remaining_cpu_seconds,
            "repeat_cpu_seconds_bound": None,
        }
    if cpu_admission_retry:
        if not prior_audit_zero_exposure or audit_fits_started != 0 \
                or float(audit_cpu_seconds_used) != 0.0:
            raise AuditRunError("CPU admission retry lacks measured zero exposure")
        if cpu_admission_retry_used is True:
            raise AuditRunError("CPU admission retry allowance is already used")
        if not isinstance(operation_key, str) or not operation_key.strip():
            raise AuditRunError("CPU admission retry lacks its operation key")
        if not _is_finite_number(operation_bound_cpu_minutes) \
                or float(operation_bound_cpu_minutes) <= 0 \
                or float(operation_bound_cpu_minutes) > 15.0:
            raise AuditRunError("CPU admission retry operation bound must be in (0, 15] CPU minutes")
        bound_seconds = float(operation_bound_cpu_minutes) * 60.0
        if remaining_fits < required_fits:
            raise AuditRunError(
                f"audit CPU admission retry refused: remaining fits {remaining_fits} below required {required_fits}")
        if remaining_cpu_seconds + 1e-9 < bound_seconds:
            raise AuditRunError(
                "audit CPU admission retry refused: remaining CPU seconds below the operation bound")
        return {
            "kind": "cpu_admission_retry",
            "required_fits": required_fits,
            "prior_fits_started": int(audit_fits_started),
            "remaining_fits": remaining_fits,
            "remaining_cpu_seconds": remaining_cpu_seconds,
            "repeat_cpu_seconds_bound": bound_seconds,
            "operation_key": operation_key.strip(),
        }
    if not _is_finite_number(repeat_cpu_seconds_bound) or float(repeat_cpu_seconds_bound) <= 0:
        raise AuditRunError("audit repeat refused: a positive required CPU-seconds bound is missing")
    bound_seconds = float(repeat_cpu_seconds_bound)
    if remaining_fits < required_fits:
        raise AuditRunError(
            f"audit repeat refused: remaining fits {remaining_fits} below required {required_fits}")
    if remaining_cpu_seconds + 1e-9 < bound_seconds:
        raise AuditRunError(
            "audit repeat refused: remaining CPU seconds below the required bound")
    return {
        "kind": "interrupted_repeat",
        "required_fits": required_fits,
        "prior_fits_started": int(audit_fits_started),
        "remaining_fits": remaining_fits,
        "remaining_cpu_seconds": remaining_cpu_seconds,
        "repeat_cpu_seconds_bound": bound_seconds,
    }


def load_plan(path: Path | str, *, plan_sha256: str | None = None) -> tuple[dict, str]:
    path = Path(path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise AuditRunError(f"plan unavailable: {path}: {exc}") from exc
    actual = hashlib.sha256(raw).hexdigest()
    if plan_sha256 is not None and actual != plan_sha256:
        raise AuditRunError(f"plan sha256 {actual} differs from the pinned {plan_sha256}")
    try:
        doc = R._strict_json(raw, "audit plan")
    except R.RunnerError as exc:
        raise AuditRunError(str(exc)) from exc
    if not isinstance(doc, Mapping):
        raise AuditRunError("plan must be a JSON object")
    validate_plan(doc)
    return dict(doc), actual


def sigma_from_constants(constants: Mapping[str, Any], tasks: list[str] | tuple[str, ...]) -> dict[str, float]:
    nodes = constants.get("nodes")
    if not isinstance(nodes, Mapping):
        raise AuditRunError("constants file lacks nodes")
    out: dict[str, float] = {}
    for task in tasks:
        node = nodes.get(task)
        if not isinstance(node, Mapping):
            raise AuditRunError(f"constants file lacks node {task!r}")
        value = None
        if isinstance(node.get("noise"), Mapping):
            value = node["noise"].get("sigma_node")
        if value is None:
            value = node.get("sigma_node")
        if not _is_finite_number(value) or float(value) <= 0:
            raise AuditRunError(f"{task}: sigma_node must be a positive finite number")
        out[task] = float(value)
    return out


def load_sigma(constants_path: Path | str, *, tasks: list[str] | tuple[str, ...],
               expected_sha256: str | None = None) -> tuple[dict[str, float], str]:
    path = Path(constants_path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise AuditRunError(f"constants file unavailable: {path}: {exc}") from exc
    actual = hashlib.sha256(raw).hexdigest()
    if expected_sha256 is not None and actual != expected_sha256:
        raise AuditRunError(f"constants sha256 {actual} differs from the pinned {expected_sha256}")
    try:
        doc = R._strict_json(raw, "constants")
    except R.RunnerError as exc:
        raise AuditRunError(str(exc)) from exc
    if not isinstance(doc, Mapping):
        raise AuditRunError("constants file must be a JSON object")
    return sigma_from_constants(doc, tasks), actual


def _runs_record(runs: Mapping[int, G6.Run], seeds: list[int]) -> list[dict]:
    out = []
    for seed in seeds:
        run = runs[seed]
        out.append({"seed": int(seed), "metric": float(run.metric),
                    "run_sha256": str(run.run_sha256), "cached": bool(run.cached)})
    return out


def _write_sums(root: Path) -> None:
    entries = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.name in ("SHA256SUMS", "SHA256SUMS.tmp"):
            continue
        entries[path.relative_to(root).as_posix()] = _sha256_file(path)
    (root / "SHA256SUMS").write_text(
        "".join(f"{digest}  {rel}\n" for rel, digest in sorted(entries.items())), encoding="utf-8")


def _verify_plan_files(plan_doc: Mapping[str, Any]) -> None:
    """Hash the sealed output files and input binding files again before the first fit."""
    for row in plan_doc["campaigns"]:
        cdir = Path(str(row["campaign_dir"]))
        ledger = cdir / "a4_ledger.jsonl"
        shadow = cdir / "shadow.jsonl"
        if not ledger.is_file() or not shadow.is_file():
            raise AuditRunError(f"{cdir}: sealed a4_ledger.jsonl and shadow.jsonl are required")
        if hashlib.sha256(ledger.read_bytes()).hexdigest() != row["prediction_ledger_sha256"]:
            raise AuditRunError(f"{cdir}: a4_ledger.jsonl differs from the plan digest")
        if hashlib.sha256(shadow.read_bytes()).hexdigest() != row["shadow_sha256"]:
            raise AuditRunError(f"{cdir}: shadow.jsonl differs from the plan digest")
        if config_sha256(dict(row["configs"][0]["config"])) != row["start_files_sha256"]:
            raise AuditRunError(f"{cdir}: start files differ from the plan digest")
        for field in BINDING_FIELDS:
            entry = row["bindings"][field]
            path = Path(str(entry["path"]))
            if not path.is_file():
                raise AuditRunError(f"input binding file {field} missing: {path}")
            if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
                raise AuditRunError(f"input binding file {field} differs from the plan digest")


def _private_error(out: Path, *, scope: str, error_text: str, **fields: Any) -> None:
    target = out / "private_errors.jsonl"
    row = {"scope": scope, "error": str(error_text),
           **{k: v for k, v in fields.items() if v is not None}}
    line = (json.dumps(row, sort_keys=True, allow_nan=False) + "\n").encode()
    fd = os.open(target, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, line)
        os.fsync(fd)
    finally:
        os.close(fd)


def run_audit_plan(plan: Mapping[str, Any] | Path | str, out_dir: Path | str, *,
                   sigma_by_task: Mapping[str, float] | None = None,
                   constants_path: Path | str | None = None,
                   constants_sha256: str | None = None,
                   runner: G6.Runner | None = None,
                   runner_factory: Callable[[Path], G6.Runner] | None = None,
                   scratch_dir: Path | str | None = None,
                   plan_sha256: str | None = None,
                   harness_root: Path | str | None = None,
                   harness_commit: str | None = None,
                   audit_cpu_hours_limit: float | None = None,
                   audit_cpu_seconds_used: float = 0.0,
                   audit_fits_limit: int | None = None,
                   audit_fits_started: int = 0,
                   repeat_cpu_seconds_bound: float | None = None,
                   prior_audit_zero_exposure: bool = False,
                   cpu_admission_retry: bool = False,
                   cpu_admission_retry_used: bool = False,
                   operation_bound_cpu_minutes: float | None = None,
                   operation_key: str | None = None) -> dict:
    """Execute the pilot audit plan on CPU and write records; no variance summary is computed."""
    harness_record = None
    if harness_commit is not None:
        hroot = Path(harness_root) if harness_root is not None else default_harness_root()
        harness_record = verify_harness(hroot, harness_commit)
    elif runner is None:
        raise AuditRunError("the released audit runner needs --harness-root and --harness-commit pins")
    elif harness_root is not None:
        raise AuditRunError("--harness-root requires --harness-commit for verification")
    plan_path_sha = None
    if isinstance(plan, (str, Path)):
        plan_doc, plan_path_sha = load_plan(plan, plan_sha256=plan_sha256)
    else:
        plan_doc = validate_plan(plan)
        if plan_sha256 is not None and plan_sha256 != hashlib.sha256(_canonical_bytes(plan_doc)).hexdigest():
            raise AuditRunError("plan_sha256 differs from the canonical plan")
    digest = plan_path_sha or hashlib.sha256(_canonical_bytes(plan_doc)).hexdigest()
    _verify_plan_files(plan_doc)
    tasks = sorted({str(row["node"]) for row in plan_doc["campaigns"]})
    if sigma_by_task is None:
        if constants_path is None:
            raise AuditRunError("provide sigma_by_task or constants_path")
        sigma_by_task, _ = load_sigma(constants_path, tasks=tasks, expected_sha256=constants_sha256)
    sigma = {task: float(sigma_by_task[task]) for task in tasks if task in sigma_by_task}
    if set(sigma) != set(tasks) or any(not math.isfinite(v) or v <= 0 for v in sigma.values()):
        raise AuditRunError("sigma_by_task must give a positive finite sigma for every plan task")

    plan_limits = plan_doc.get("limits") if isinstance(plan_doc.get("limits"), Mapping) else {}
    if audit_cpu_hours_limit is None:
        audit_cpu_hours_limit = float(plan_limits.get("audit_cpu_hours", DEFAULT_AUDIT_CPU_HOURS))
    if audit_fits_limit is None:
        plan_fits = plan_limits.get("audit_fits")
        audit_fits_limit = int(plan_fits) if plan_fits is not None else DEFAULT_AUDIT_FITS_LIMIT
    audit_cpu_limit = float(audit_cpu_hours_limit)
    audit_cpu_used = float(audit_cpu_seconds_used)
    admission = check_audit_admission(
        plan_doc, audit_fits_limit=audit_fits_limit,
        audit_fits_started=audit_fits_started,
        audit_cpu_hours_limit=audit_cpu_limit,
        audit_cpu_seconds_used=audit_cpu_used,
        repeat_cpu_seconds_bound=repeat_cpu_seconds_bound,
        prior_audit_zero_exposure=prior_audit_zero_exposure,
        cpu_admission_retry=cpu_admission_retry,
        cpu_admission_retry_used=cpu_admission_retry_used,
        operation_bound_cpu_minutes=operation_bound_cpu_minutes,
        operation_key=operation_key,
    )
    audit_fits_used = int(audit_fits_started)
    fits_limit = int(audit_fits_limit)

    out = Path(out_dir)
    if out.exists():
        raise AuditRunError(f"refusing existing audit output directory {out}")
    out.mkdir(parents=True, mode=0o700)
    _write_fit_state(out, used=audit_fits_used, limit=fits_limit)
    scratch = Path(scratch_dir) if scratch_dir is not None else out.parent / (out.name + "-scratch")
    if runner is None:
        if runner_factory is not None:
            runner = runner_factory(scratch)
        else:
            scratch.mkdir(parents=True, exist_ok=False, mode=0o700)
            runner = G6.harness_runner(scratch)
    cache = G6.Cache(out / "cache.jsonl")
    budget_stopped = False
    fits_stopped = False
    cpu_stopped = False

    def _audit_call(fn, *args, **kwargs):
        nonlocal audit_cpu_used, audit_fits_used, budget_stopped, fits_stopped, cpu_stopped
        if audit_fits_used >= fits_limit:
            budget_stopped = True
            fits_stopped = True
            raise AuditBudgetStop("audit fit hard ceiling reached")
        if audit_cpu_limit <= 0 or (audit_cpu_used + AUDIT_FIT_BOUND_CPU_S) / 3600.0 > audit_cpu_limit + 1e-12:
            budget_stopped = True
            cpu_stopped = True
            raise AuditBudgetStop("audit CPU-hour hard ceiling reached")
        audit_fits_used += 1
        _write_fit_state(out, used=audit_fits_used, limit=fits_limit)
        before = _children_cpu_seconds()
        try:
            return fn(*args, **kwargs)
        finally:
            delta = max(0.0, _children_cpu_seconds() - before)
            audit_cpu_used += delta

    def _audit_config_fits(node: str, config: Mapping[str, Any], seeds: list[int]):
        out_runs: dict[int, Any] = {}
        for seed in seeds:
            one = _audit_call(G6.audit_config, node, config, (int(seed),), runner, cache)
            out_runs[int(seed)] = one[int(seed)]
        return out_runs

    rows = list(plan_doc["campaigns"])
    groups: "OrderedDict[tuple[str, int], list[Mapping[str, Any]]]" = OrderedDict()
    for row in rows:
        groups.setdefault((str(row["node"]), int(row["start_seed"])), []).append(row)

    failures: list[dict[str, Any]] = []
    starts: list[dict[str, Any]] = []
    campaign_records: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        campaign_records[(str(row["campaign_id"]), str(row["arm"]))] = {
            "campaign_id": str(row["campaign_id"]), "arm": str(row["arm"]),
            "node": str(row["node"]), "start_seed": int(row["start_seed"]),
            "campaign_dir": str(row["campaign_dir"]), "audit_seeds": list(row["audit_seeds"]),
            "status": "MISSING", "error": None,
        }

    for (node, start_seed), group_rows in groups.items():
        if budget_stopped:
            for row in group_rows:
                rec = campaign_records[(str(row["campaign_id"]), str(row["arm"]))]
                rec.update({"status": "MISSING", "error": "AuditBudgetStop"})
            continue
        first = group_rows[0]
        start_cfg, _ = _plan_configs(first)
        seeds = [int(s) for s in first["audit_seeds"]]
        start_config = dict(start_cfg["config"])
        start_sha = config_sha256(start_config)
        try:
            start_runs = _audit_config_fits(node, start_config, seeds)
            start_record = {
                "node": node, "start_seed": start_seed, "config_sha256": start_sha,
                "audit_seeds": seeds, "status": "COMPLETE",
                "runs": _runs_record(start_runs, seeds),
            }
            starts.append(start_record)
        except Exception as exc:  # noqa: BLE001 - record the failed start audit and continue
            full_text = f"{type(exc).__name__}: {exc}"
            if isinstance(exc, AuditBudgetStop):
                budget_stopped = True
                error = "AuditBudgetStop"
            else:
                error = type(exc).__name__
            _private_error(out, scope="start", error_text=full_text, node=node, start_seed=start_seed)
            failures.append({"scope": "start", "node": node, "start_seed": start_seed, "error": error})
            starts.append({"node": node, "start_seed": start_seed, "config_sha256": start_sha,
                           "audit_seeds": seeds, "status": "FAILED", "error": error, "runs": []})
            for row in group_rows:
                rec = campaign_records[(str(row["campaign_id"]), str(row["arm"]))]
                rec["status"] = "FAILED"
                rec["error"] = error
            continue
        for row in group_rows:
            rec = campaign_records[(str(row["campaign_id"]), str(row["arm"]))]
            if budget_stopped:
                rec.update({"status": "MISSING", "error": "AuditBudgetStop"})
                continue
            try:
                _, final_cfg = _plan_configs(row)
                final_config = dict(final_cfg["config"])
                final_sha = config_sha256(final_config)
                final_runs = _audit_config_fits(node, final_config, seeds)
                deltas = [final_runs[s].metric - start_runs[s].metric for s in seeds]
                y_raw = math.fsum(deltas) / len(seeds)
                y = y_raw / float(sigma[node])
                if not math.isfinite(y_raw) or not math.isfinite(y):
                    raise AuditRunError("non-finite y_raw/Y")
                runs = []
                for s in seeds:
                    fin, st = final_runs[s], start_runs[s]
                    runs.append({
                        "seed": int(s),
                        "final": {"metric": float(fin.metric), "run_sha256": str(fin.run_sha256),
                                  "cached": bool(fin.cached)},
                        "start": {"metric": float(st.metric), "run_sha256": str(st.run_sha256),
                                  "cached": bool(st.cached)},
                        "delta": float(fin.metric - st.metric),
                    })
                rec.update({
                    "status": "COMPLETE", "error": None,
                    "start_config_sha256": start_sha, "final_config_sha256": final_sha,
                    "sigma_node": float(sigma[node]), "k": K, "y_raw": float(y_raw), "Y": float(y),
                    "runs": runs,
                    "record_sha256": hashlib.sha256(_canonical_bytes({
                        "campaign_id": rec["campaign_id"], "arm": rec["arm"], "node": node,
                        "start_seed": start_seed, "audit_seeds": seeds, "y_raw": float(y_raw),
                        "Y": float(y), "runs": runs,
                    })).hexdigest(),
                })
            except Exception as exc:  # noqa: BLE001 - preserve this missing audit record
                full_text = f"{type(exc).__name__}: {exc}"
                if isinstance(exc, AuditBudgetStop):
                    budget_stopped = True
                    error = "AuditBudgetStop"
                else:
                    error = type(exc).__name__
                _private_error(out, scope="campaign", error_text=full_text,
                               campaign_id=rec["campaign_id"], arm=rec["arm"],
                               node=node, start_seed=start_seed)
                rec.update({"status": "FAILED", "error": error})
                failures.append({"scope": "campaign", "campaign_id": rec["campaign_id"],
                                 "arm": rec["arm"], "node": node, "start_seed": start_seed,
                                 "error": error})

    campaigns = [campaign_records[(str(row["campaign_id"]), str(row["arm"]))] for row in rows]
    status = ("COMPLETE" if not failures and all(c["status"] == "COMPLETE" for c in campaigns)
              else "BUDGET_STOP" if budget_stopped else "INCOMPLETE")
    first_bindings = dict(plan_doc["campaigns"][0]["bindings"])
    records = {
        "schema": SCHEMA, "status": status, "plan_sha256": digest,
        "plan_canonical_sha256": hashlib.sha256(_canonical_bytes(plan_doc)).hexdigest(),
        "harness": harness_record,
        "bindings": first_bindings,
        "bindings_note": "input files (X model, donor counts, folds, seed registry) re-hashed before "
                         "audit; sealed a4_ledger.jsonl and shadow.jsonl re-hashed from campaign dirs; "
                         "equal start-file digest per start",
        "audit_cpu": {"used_child_cpu_seconds": round(audit_cpu_used, 6),
                      "limit_hours": audit_cpu_limit, "stop": bool(cpu_stopped),
                      "source": "resource.getrusage(RUSAGE_CHILDREN) child user+system time"},
        "audit_fits": {
            "started_this_run": int(audit_fits_used - int(audit_fits_started)),
            "prior_started": int(audit_fits_started),
            "used": int(audit_fits_used),
            "limit": int(fits_limit),
            "planned": int(admission["required_fits"]),
            "stop": bool(fits_stopped),
            "admission": admission,
            "source": "fits started as counted before each audit_config call; state file "
                      "audit_fits_state.json is updated before each fit so interrupted fits count",
        },
        "k": K, "sigma": sigma, "starts": starts, "campaigns": campaigns, "failures": failures,
    }
    target = out / "audit_records.json"
    raw = (json.dumps(records, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    _write_sums(out)
    return records


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plan", required=True, type=Path)
    ap.add_argument("--plan-sha256")
    ap.add_argument("--constants", required=True, type=Path)
    ap.add_argument("--constants-sha256")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--scratch", type=Path)
    ap.add_argument("--harness-root", type=Path)
    ap.add_argument("--harness-commit", required=True)
    ap.add_argument("--audit-fits-limit", type=int)
    ap.add_argument("--audit-fits-started", type=int, default=0)
    ap.add_argument("--repeat-cpu-seconds-bound", type=float)
    ap.add_argument("--prior-audit-zero-exposure", action="store_true")
    ap.add_argument("--cpu-admission-retry", action="store_true")
    ap.add_argument("--cpu-admission-retry-used", action="store_true")
    ap.add_argument("--operation-bound-cpu-minutes", type=float)
    ap.add_argument("--operation-key")
    args = ap.parse_args(argv)
    try:
        records = run_audit_plan(
            args.plan, args.out, constants_path=args.constants,
            constants_sha256=args.constants_sha256, plan_sha256=args.plan_sha256,
            scratch_dir=args.scratch, harness_root=args.harness_root,
            harness_commit=args.harness_commit,
            audit_fits_limit=args.audit_fits_limit,
            audit_fits_started=args.audit_fits_started,
            repeat_cpu_seconds_bound=args.repeat_cpu_seconds_bound,
            prior_audit_zero_exposure=args.prior_audit_zero_exposure,
            cpu_admission_retry=args.cpu_admission_retry,
            cpu_admission_retry_used=args.cpu_admission_retry_used,
            operation_bound_cpu_minutes=args.operation_bound_cpu_minutes,
            operation_key=args.operation_key,
        )
    except (AuditRunError, R.RunnerError, G6.AuditStop, OSError, ValueError) as exc:
        print(f"STOP: {exc}")
        return 2
    path = Path(args.out) / "audit_records.json"
    digest = _sha256_file(path)
    print(json.dumps({
        "out": str(args.out), "records_sha256": digest, "status": records["status"],
        "starts": len(records["starts"]), "campaigns": len(records["campaigns"]),
        "failures": len(records["failures"]),
        "harness_commit": None if records.get("harness") is None else records["harness"]["commit"],
        "harness_clean": None if records.get("harness") is None else records["harness"]["clean"],
    }, sort_keys=True))
    return 0 if records["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
