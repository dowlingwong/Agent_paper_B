"""§4A variance-pilot batch driver (local/20261216-12, tier 2).

Takes the published seed roster and the pinned manifest/runtime/limit record, writes the
112 per-campaign manifests (F and X for each of the 56 starts, both arms consecutively in
the drawn order), and runs them serially on one card pair.  Before every attempt it verifies
the checkout commit and clean tree, the harness commit, the running proposer model/server
and sidecar digests, and the two free-memory floors.  It waits rather than starting below a
floor, stops cleanly before the next campaign when a hard limit is reached, permits exactly
one retry after an INFRASTRUCTURE_STOP in a fresh attempt directory, and resumes solely by
reading terminal records.  Dry-run prints the plan and creates nothing.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import subprocess
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_seed_roster as RS
from r1.harness import harness_root as default_harness_root

PINS_SCHEMA = "paperb_a4_pilot_pins/v1"
PLAN_SCHEMA = "paperb_a4_pilot_plan/v1"
RESULT_SCHEMA = "paperb_a4_pilot_batch_result/v1"
PROPOSER_MIN_FREE_MIB = 23_608
SIDECAR_MIN_FREE_MIB = 11_390
MAX_CHARGED_RUNS_PER_CAMPAIGN = 20
MAX_MANAGER_REQUESTS_PER_CAMPAIGN = 80
AUDIT_FITS_PER_CAMPAIGN = 20
LIMIT_KEYS = ("pair_hours_first", "pair_hours_retry", "manager_requests", "charged_runs", "audit_fits")


class BatchError(RuntimeError):
    """A fail-closed refusal before an attempt runs, or a bad batch/attempt binding."""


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
                raise BatchError(f"{what}: duplicate JSON key {key!r}")
            out[key] = value
        return out

    def constant(value):
        raise BatchError(f"{what}: non-finite JSON constant {value}")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except (UnicodeDecodeError, ValueError) as exc:
        raise BatchError(f"{what}: invalid strict JSON") from exc


def _read_json(path: Path, what: str) -> dict:
    try:
        doc = _strict_json(Path(path).read_bytes(), what)
    except OSError as exc:
        raise BatchError(f"{what} unavailable: {path}: {exc}") from exc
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


def _resolve_path(value: str, base_dir: Path, repo_root: Path | None = None) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    in_base = (base_dir / path)
    if in_base.exists() or repo_root is None:
        return in_base
    in_repo = Path(repo_root) / path
    return in_repo if in_repo.exists() else in_base


def _load_roster(roster_path: Path | str) -> dict:
    path = Path(roster_path)
    doc = _read_json(path, "roster")
    RS.check_roster(doc)
    return doc


def validate_pins(doc: Mapping[str, Any]) -> dict:
    if not isinstance(doc, Mapping) or doc.get("schema") != PINS_SCHEMA:
        raise BatchError(f"pins schema must be {PINS_SCHEMA!r}")
    code = doc.get("code_commit")
    if not isinstance(code, str) or len(code) != 40 or any(c not in "0123456789abcdef" for c in code):
        raise BatchError("code_commit must be a full 40-hex commit")
    d3 = doc.get("d3")
    if not isinstance(d3, Mapping) or d3.get("schema") != "r1_d3_campaign_manifest/v1":
        raise BatchError("pins d3 must be a released r1_d3_campaign_manifest/v1 template")
    if d3.get("stage") != "b" or "A5" not in (d3.get("arms") or []):
        raise BatchError("pins d3 must be the released stage-b A5 environment for F/X")
    route = d3.get("route")
    if not isinstance(route, Mapping):
        raise BatchError("pins d3.route is required")
    proposer = d3.get("proposer")
    if not isinstance(proposer, Mapping):
        raise BatchError("pins d3.proposer is required")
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
    if not isinstance(memory.get("proposer_gpu_uuid"), str) or not memory["proposer_gpu_uuid"]:
        raise BatchError("pins memory.proposer_gpu_uuid is required")
    if not isinstance(memory.get("sidecar_gpu_uuid"), str) or not memory["sidecar_gpu_uuid"]:
        raise BatchError("pins memory.sidecar_gpu_uuid is required")
    if memory["proposer_gpu_uuid"] == memory["sidecar_gpu_uuid"]:
        raise BatchError("proposer and sidecar must be on distinct cards/UUIDs")
    for key, floor in (("proposer_min_free_mib", PROPOSER_MIN_FREE_MIB),
                       ("sidecar_min_free_mib", SIDECAR_MIN_FREE_MIB)):
        value = memory.get(key)
        if not _is_finite_number(value) or float(value) < floor:
            raise BatchError(f"pins memory.{key} must be at least {floor} MiB")
    if not _is_finite_number(memory.get("poll_seconds")) or float(memory["poll_seconds"]) <= 0:
        raise BatchError("pins memory.poll_seconds must be positive")
    limits = doc.get("limits")
    if not isinstance(limits, Mapping):
        raise BatchError("pins limits is required")
    for key in LIMIT_KEYS:
        if not _is_finite_number(limits.get(key)) or float(limits[key]) < 0:
            raise BatchError(f"pins limits.{key} must be a non-negative finite number")
    max_attempts = limits.get("max_attempts", 2)
    if type(max_attempts) is not int or not 1 <= max_attempts <= 2:
        raise BatchError("pins limits.max_attempts must be 1 or 2 (at most one retry per campaign)")
    return dict(doc)


def load_pins(path: Path | str) -> tuple[dict, Path, str]:
    pins_path = Path(path).resolve()
    raw = pins_path.read_bytes()
    doc = validate_pins(_strict_json(raw, "pins"))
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
    if "observed_path" in normalized and normalized["observed_path"]:
        normalized["observed_path"] = str(
            _resolve_path(str(normalized["observed_path"]), pins_dir, repo_hint).resolve())
    return normalized, pins_dir, hashlib.sha256(raw).hexdigest()


def _manifest_doc(item: Mapping[str, Any], pins: Mapping[str, Any]) -> dict:
    doc = {
        "schema": R.SCHEMA,
        "d3": copy.deepcopy(dict(pins["d3"])),
        "a4": {
            "arm": item["arm"],
            "code_commit": pins["code_commit"],
            "start": {
                "campaign_id": item["campaign_id"], "task": item["task"],
                "start_seed": item["start_seed"], "repetition": 0,
            },
            "arm_order": list(item["arm_order"]),
            "audit_seeds": list(item["audit_seeds"]),
            "max_attempts": int(pins["limits"].get("max_attempts", 2)),
            "pins": copy.deepcopy(dict(pins["a4_pins"])),
        },
    }
    return doc


def build_plan(roster: Mapping[str, Any], pins: Mapping[str, Any], *, repo_root: Path | str) -> list[dict]:
    """Build the 112 manifest documents in drawn order (both arms of a start consecutively)."""
    RS.check_roster(roster)
    items: list[dict] = []
    for start in roster["starts"]:
        for arm in start["arm_order"]:
            item = {
                "order": len(items), "campaign_id": start["campaign_id"],
                "task": start["task"], "start_seed": start["start_seed"], "arm": arm,
                "arm_order": list(start["arm_order"]), "audit_seeds": list(start["audit_seeds"]),
            }
            doc = _manifest_doc(item, pins)
            # Released §4A manifest validation, unchanged (including the d3 block).
            info = R.validate_manifest(doc, base_dir=Path(repo_root), repo_root=repo_root)
            if info.arm != arm or info.campaign_id != start["campaign_id"] or info.task != start["task"]:
                raise BatchError("manifest validation bound a different start/arm")
            raw = (json.dumps(doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
            item.update({
                "manifest_doc": doc,
                "manifest_bytes": raw,
                "manifest_sha256": hashlib.sha256(raw).hexdigest(),
                "manifest_relpath": f"manifests/{len(items):03d}-{start['campaign_id']}-{arm}.json",
            })
            items.append(item)
    if len(items) != RS.STARTS_TOTAL * 2:
        raise BatchError(f"expected {RS.STARTS_TOTAL * 2} campaign manifests, got {len(items)}")
    return items


def _git(args: list[str], cwd: Path) -> str:
    try:
        proc = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, check=False)
    except OSError as exc:
        raise BatchError(f"cannot run git in {cwd}: {exc}") from exc
    if proc.returncode != 0:
        raise BatchError(f"git {' '.join(args)} failed in {cwd}: {proc.stderr.strip()[:300]}")
    return proc.stdout


def verify_checkout(repo_root: Path | str, expected_commit: str) -> None:
    root = Path(repo_root)
    head = _git(["rev-parse", "HEAD"], root).strip()
    if head != expected_commit:
        raise BatchError(f"checkout HEAD {head} differs from pinned code_commit {expected_commit}")
    status = _git(["status", "--porcelain=v1", "--untracked-files=all"], root)
    if status.strip():
        raise BatchError("checkout tree is not clean")


def verify_harness(harness_root: Path | str, expected_commit: str) -> None:
    root = Path(harness_root)
    head = _git(["rev-parse", "HEAD"], root).strip()
    if head != expected_commit:
        raise BatchError(f"harness HEAD {head} differs from pinned harness_commit {expected_commit}")
    status = _git(["status", "--porcelain=v1", "--untracked-files=no"], root)
    if status.strip():
        raise BatchError("harness checkout is dirty")


def _default_sidecar_probe(url: str) -> str:
    try:
        with urllib.request.urlopen(url) as response:  # noqa: S310 - pinned loopback health endpoint
            payload = _strict_json(response.read(), "sidecar health")
    except (OSError, ValueError) as exc:
        raise BatchError(f"sidecar health check failed at {url}: {exc}") from exc
    if not isinstance(payload, Mapping) or payload.get("status") != "ok" or not isinstance(payload.get("digest"), str):
        raise BatchError("sidecar health reply is not {status: ok, digest: ...}")
    return str(payload["digest"])


def verify_runtime_digests(pins: Mapping[str, Any], *, sidecar_probe: Callable[[str], str] | None = None) -> dict:
    runtime = pins["runtime"]
    d3 = pins["d3"]
    out: dict[str, str] = {}
    model_path = Path(str(runtime["proposer_model_path"]))
    if not model_path.is_file():
        raise BatchError(f"running proposer model file missing: {model_path}")
    model_sha = _sha256_file(model_path)
    if model_sha != str(d3["proposer"]["model_sha256"]):
        raise BatchError(f"proposer model sha256 {model_sha} differs from pinned {d3['proposer']['model_sha256']}")
    out["proposer_model_sha256"] = model_sha
    server_path = Path(str(runtime["proposer_server_path"]))
    if not server_path.is_file():
        raise BatchError(f"running proposer server file missing: {server_path}")
    server_sha = _sha256_file(server_path)
    if server_sha != str(d3["route"]["llama_server_sha256"]):
        raise BatchError(f"proposer server sha256 {server_sha} differs from pinned {d3['route']['llama_server_sha256']}")
    out["proposer_server_sha256"] = server_sha
    url = str(runtime["sidecar_health_url"])
    probe = sidecar_probe or _default_sidecar_probe
    digest = probe(url)
    expected = str(pins["a4_pins"]["sidecar"]["expected_digest"])
    if digest != expected:
        raise BatchError(f"running sidecar digest {digest} differs from pinned {expected}")
    out["sidecar_digest"] = digest
    return out


def _default_gpu_memory() -> dict[str, float]:
    try:
        proc = subprocess.run(
            ["nvidia-smi", "--query-gpu=uuid,memory.free", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, check=False,
        )
    except OSError as exc:
        raise BatchError(f"cannot query GPU free memory: {exc}") from exc
    if proc.returncode != 0:
        raise BatchError(f"nvidia-smi memory query failed: {proc.stderr.strip()[:300]}")
    out: dict[str, float] = {}
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) < 2:
            raise BatchError(f"malformed nvidia-smi memory row: {line!r}")
        try:
            out[parts[0]] = float(parts[1])
        except ValueError as exc:
            raise BatchError(f"non-numeric GPU free memory: {line!r}") from exc
    return out


def wait_for_memory(pins: Mapping[str, Any], *, memory_probe: Callable[[], Mapping[str, Any]] | None = None,
                    sleep: Callable[[float], None] = time.sleep,
                    on_wait: Callable[[Mapping[str, Any]], None] | None = None) -> dict:
    """Wait (without a wall-clock deadline) until both cards meet their free-memory floors."""
    cfg = pins["memory"]
    probe = memory_probe or _default_gpu_memory
    proposer_uuid = str(cfg["proposer_gpu_uuid"])
    sidecar_uuid = str(cfg["sidecar_gpu_uuid"])
    proposer_floor = float(cfg["proposer_min_free_mib"])
    sidecar_floor = float(cfg["sidecar_min_free_mib"])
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
        ok = float(proposer_free) >= proposer_floor and float(sidecar_free) >= sidecar_floor
        if ok:
            return {"proposer_free_mib": float(proposer_free), "sidecar_free_mib": float(sidecar_free),
                    "waits": waits}
        waits += 1
        if on_wait is not None:
            on_wait({"proposer_free_mib": float(proposer_free), "sidecar_free_mib": float(sidecar_free),
                     "waits": waits, "proposer_floor_mib": proposer_floor, "sidecar_floor_mib": sidecar_floor})
        sleep(poll)


def _parse_utc(text: str, what: str) -> datetime:
    if not isinstance(text, str) or not text:
        raise BatchError(f"{what} is missing")
    try:
        value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise BatchError(f"{what} is not an ISO UTC timestamp: {text!r}") from exc
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _terminal_usage(attempt_dir: Path, terminal: Mapping[str, Any]) -> dict:
    intent = _read_json(attempt_dir / "intent.json", "attempt intent")
    started = _parse_utc(intent.get("started_utc"), "intent.started_utc")
    completed = _parse_utc(terminal.get("completed_utc"), "terminal.completed_utc")
    hours = (completed - started).total_seconds() / 3600.0
    if not math.isfinite(hours) or hours < 0:
        raise BatchError("attempt duration is negative or non-finite")
    summary_path = attempt_dir / "chunk" / "summary.json"
    runs = int(terminal.get("records_written", 0) or 0)
    requests = 0
    if summary_path.is_file():
        expected = terminal.get("chunk_summary_sha256")
        actual = _sha256_file(summary_path)
        if expected is not None and actual != expected:
            raise BatchError(f"chunk summary sha256 differs in {attempt_dir}")
        summary = _read_json(summary_path, "chunk summary")
        if "worker_runs" in summary:
            runs = int(summary["worker_runs"])
        if "llm_calls" in summary:
            requests = int(summary["llm_calls"] or 0)
    fits = AUDIT_FITS_PER_CAMPAIGN if terminal.get("status") == "COMPLETE" else 0
    return {"pair_hours": hours, "charged_runs": runs, "manager_requests": requests, "audit_fits": fits}


def _limit_stop_reason(usage: Mapping[str, Any], limits: Mapping[str, Any], attempt: int) -> str | None:
    if usage["pair_hours_first"] >= float(limits["pair_hours_first"]):
        return "pair_hours_first limit reached"
    if usage["pair_hours_retry"] >= float(limits["pair_hours_retry"]):
        return "pair_hours_retry limit reached"
    if usage["manager_requests"] >= float(limits["manager_requests"]):
        return "manager_requests limit reached"
    if usage["charged_runs"] >= float(limits["charged_runs"]):
        return "charged_runs limit reached"
    if usage["audit_fits"] >= float(limits["audit_fits"]):
        return "audit_fits limit reached"
    # A campaign can spend at most 20 charged runs, 80 manager requests and 20 audit fits.
    if usage["charged_runs"] + MAX_CHARGED_RUNS_PER_CAMPAIGN > float(limits["charged_runs"]):
        return "charged_runs hard cap would be exceeded by the next campaign"
    if usage["manager_requests"] + MAX_MANAGER_REQUESTS_PER_CAMPAIGN > float(limits["manager_requests"]):
        return "manager_requests hard cap would be exceeded by the next campaign"
    if usage["audit_fits"] + AUDIT_FITS_PER_CAMPAIGN > float(limits["audit_fits"]):
        return "audit_fits hard cap would be exceeded by the next campaign"
    if attempt == 2 and usage["pair_hours_retry"] >= float(limits["pair_hours_retry"]):
        return "pair_hours_retry limit reached"
    return None


def _scan_item(item: Mapping[str, Any], out: Path, max_attempts: int) -> list[dict]:
    found: list[dict] = []
    for number in range(1, max_attempts + 1):
        adir = out / "attempts" / item["campaign_id"] / item["arm"] / f"attempt-{number:02d}"
        if not adir.exists():
            for later in range(number + 1, max_attempts + 1):
                extra = out / "attempts" / item["campaign_id"] / item["arm"] / f"attempt-{later:02d}"
                if extra.exists():
                    raise BatchError(f"{extra}: non-contiguous attempt directory")
            break
        if not adir.is_dir() or not (adir / "intent.json").is_file() or not (adir / "terminal.json").is_file():
            raise BatchError(f"{adir}: existing attempt directory is incomplete; never re-entered")
        terminal = _read_json(adir / "terminal.json", "terminal")
        if terminal.get("schema") != R.TERMINAL_SCHEMA:
            raise BatchError(f"{adir}: unexpected terminal schema")
        if terminal.get("manifest_sha256") != item["manifest_sha256"]:
            raise BatchError(f"{adir}: terminal manifest digest differs from the batch manifest")
        if terminal.get("attempt") != number:
            raise BatchError(f"{adir}: terminal attempt number differs")
        if terminal.get("arm") != item["arm"] or terminal.get("campaign_id") != item["campaign_id"]:
            raise BatchError(f"{adir}: terminal arm/campaign differs")
        status = terminal.get("status")
        if status not in ("COMPLETE", "INFRASTRUCTURE_STOP", "STOP"):
            raise BatchError(f"{adir}: unknown terminal status {status!r}")
        if found:
            prev = found[-1]["terminal"]
            if prev["status"] == "COMPLETE" or prev["status"] == "STOP":
                raise BatchError(f"{adir}: an attempt exists after a terminal {prev['status']}")
            if prev["status"] == "INFRASTRUCTURE_STOP" and prev.get("retry_allowed") is not True:
                raise BatchError(f"{adir}: retry exists after a non-retryable infrastructure stop")
        found.append({"number": number, "dir": adir, "path": adir / "terminal.json", "terminal": terminal})
        if status in ("COMPLETE", "STOP") or (status == "INFRASTRUCTURE_STOP" and terminal.get("retry_allowed") is not True):
            # Any later attempt directory would now be invalid; the next loop iteration catches it.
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


def run_batch(roster_path: Path | str, pins_path: Path | str, out_dir: Path | str, *,
              dry_run: bool = False,
              observed: Mapping[str, Any] | None = None,
              campaign_runner: Callable[..., Mapping[str, Any]] | None = None,
              memory_probe: Callable[[], Mapping[str, Any]] | None = None,
              sidecar_probe: Callable[[str], str] | None = None,
              sleep: Callable[[float], None] = time.sleep,
              repo_root: Path | str | None = None,
              harness_root: Path | str | None = None,
              on_wait: Callable[[Mapping[str, Any]], None] | None = None) -> dict:
    pins, pins_dir, pins_sha = load_pins(pins_path)
    roster = _load_roster(roster_path)
    root = Path(repo_root or pins.get("repo_root") or os.getcwd()).resolve()
    hroot = Path(harness_root or pins.get("harness_root") or default_harness_root()).resolve()
    items = build_plan(roster, pins, repo_root=root)
    plan_summary = {
        "schema": PLAN_SCHEMA,
        "dry_run": bool(dry_run),
        "roster_sha256": roster["roster_sha256"],
        "pins_sha256": pins_sha,
        "campaigns": len(items),
        "manifests": [
            {key: item[key] for key in ("order", "campaign_id", "task", "start_seed", "arm",
                                        "arm_order", "audit_seeds", "manifest_relpath", "manifest_sha256")}
            for item in items
        ],
    }
    if dry_run:
        return plan_summary

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True, mode=0o700)
    manifests_dir = out / "manifests"
    manifests_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    for item in items:
        path = out / item["manifest_relpath"]
        if path.exists():
            if path.read_bytes() != item["manifest_bytes"]:
                raise BatchError(f"existing manifest differs from the batch plan: {path}")
        else:
            _write_exclusive(path, item["manifest_bytes"])
    observed_doc = _load_observed(pins, observed)
    limits = pins["limits"]
    max_attempts = int(limits.get("max_attempts", 2))
    code_commit = str(pins["code_commit"])
    harness_commit = str(pins["d3"]["harness_commit"])
    runner = campaign_runner or R.run_campaign_from_manifest

    usage = {"pair_hours_first": 0.0, "pair_hours_retry": 0.0,
             "charged_runs": 0, "manager_requests": 0, "audit_fits": 0}
    accounted: set[str] = set()
    completed = 0
    attempts_run = 0
    stop_reason: str | None = None
    stop_status = "COMPLETE"
    last_campaign: dict | None = None

    def account(attempt_dir: Path, terminal: Mapping[str, Any]) -> None:
        key = str(attempt_dir.resolve())
        if key in accounted:
            return
        accounted.add(key)
        part = _terminal_usage(attempt_dir, terminal)
        bucket = "pair_hours_first" if terminal.get("attempt") == 1 else "pair_hours_retry"
        usage[bucket] += part["pair_hours"]
        usage["charged_runs"] += part["charged_runs"]
        usage["manager_requests"] += part["manager_requests"]
        usage["audit_fits"] += part["audit_fits"]

    def finish(status: str, reason: str | None = None) -> dict:
        return {
            "schema": RESULT_SCHEMA, "status": status, "stop_reason": reason,
            "campaigns_total": len(items), "campaigns_completed": completed,
            "attempts_run": attempts_run, "usage": dict(usage), "limits": dict(limits),
            "last_campaign": last_campaign, "manifests_dir": str(manifests_dir),
            "roster_sha256": roster["roster_sha256"], "pins_sha256": pins_sha,
        }

    for item in items:
        while True:
            try:
                existing = _scan_item(item, out, max_attempts)
            except BatchError as exc:
                return finish("STOPPED", f"attempt record refused: {exc}")
            for row in existing:
                account(row["dir"], row["terminal"])
            if existing:
                last = existing[-1]["terminal"]
                if last.get("status") == "COMPLETE":
                    completed += 1
                    last_campaign = {"campaign_id": item["campaign_id"], "arm": item["arm"],
                                     "attempt": existing[-1]["number"], "status": "COMPLETE"}
                    break
                if last.get("status") == "STOP":
                    stop_status, stop_reason = "CAMPAIGN_STOP", str(last.get("error") or "campaign STOP")
                    last_campaign = {"campaign_id": item["campaign_id"], "arm": item["arm"],
                                     "attempt": existing[-1]["number"], "status": "STOP"}
                    return finish(stop_status, stop_reason)
                if (last.get("status") == "INFRASTRUCTURE_STOP"
                        and (existing[-1]["number"] >= max_attempts or last.get("retry_allowed") is not True)):
                    stop_status = "INFRASTRUCTURE_STOP"
                    stop_reason = f"retry exhausted or not allowed: {last.get('error')}"
                    last_campaign = {"campaign_id": item["campaign_id"], "arm": item["arm"],
                                     "attempt": existing[-1]["number"], "status": "INFRASTRUCTURE_STOP"}
                    return finish(stop_status, stop_reason)

            next_attempt = len(existing) + 1
            if next_attempt > max_attempts:
                return finish("INFRASTRUCTURE_STOP", "attempt limit reached")
            reason = _limit_stop_reason(usage, limits, next_attempt)
            if reason is not None:
                return finish("LIMIT_STOP", reason)
            try:
                verify_checkout(root, code_commit)
                verify_harness(hroot, harness_commit)
                verify_runtime_digests(pins, sidecar_probe=sidecar_probe)
                wait_for_memory(pins, memory_probe=memory_probe, sleep=sleep, on_wait=on_wait)
            except (BatchError, R.RunnerError, R.A.AdapterStop, OSError, ValueError) as exc:
                return finish("STOPPED", f"precondition refused: {type(exc).__name__}: {exc}")

            manifest_path = out / item["manifest_relpath"]
            attempt_dir = out / "attempts" / item["campaign_id"] / item["arm"] / f"attempt-{next_attempt:02d}"
            if attempt_dir.exists():
                return finish("STOPPED", f"refusing existing attempt directory {attempt_dir}")
            prior_path = existing[-1]["path"] if existing else None
            try:
                result = runner(
                    manifest_path, attempt_dir, manifest_sha256=item["manifest_sha256"],
                    attempt=next_attempt, prior_terminal=prior_path,
                    observed=observed_doc, harness=hroot, repo_root=root,
                )
            except Exception as exc:  # noqa: BLE001 - preserve every failure as a batch stop
                return finish("STOPPED", f"campaign runner failed: {type(exc).__name__}: {exc}")
            attempts_run += 1
            if not (attempt_dir / "terminal.json").is_file():
                if isinstance(result, Mapping):
                    try:
                        _write_exclusive(attempt_dir / "terminal.json",
                                         (json.dumps(dict(result), indent=1, sort_keys=True) + "\n").encode())
                    except OSError as exc:
                        return finish("STOPPED", f"runner returned no terminal record: {exc}")
                else:
                    return finish("STOPPED", "runner returned no terminal record")
            # Re-scan on the next while iteration; it validates and accounts the new terminal.
    return finish("COMPLETE", None)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--roster", required=True, type=Path)
    ap.add_argument("--pins", required=True, type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--observed", type=Path)
    ap.add_argument("--repo-root", type=Path)
    ap.add_argument("--harness-root", type=Path)
    args = ap.parse_args(argv)
    if not args.dry_run and args.out is None:
        ap.error("--out is required unless --dry-run is given")
    try:
        observed = _read_json(args.observed, "observed hardware record") if args.observed else None
        result = run_batch(
            args.roster, args.pins, args.out if args.out is not None else Path("-"),
            dry_run=args.dry_run, observed=observed,
            repo_root=args.repo_root, harness_root=args.harness_root,
        )
    except (BatchError, RS.RosterError, R.RunnerError, R.A.AdapterStop, OSError, ValueError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps(result, indent=1, sort_keys=True, allow_nan=False))
    if result.get("dry_run"):
        return 0
    return 0 if result.get("status") == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
