"""Single-campaign runner for the §4A live arms (local/20261216-10, tier 2).

One entry runs one (start, arm) campaign from a frozen JSON manifest using the
released harness ``run_real_campaign`` path and the live binding.  The runner
never resumes an existing directory: every attempt writes its own fresh
directory with an ``intent.json`` before the campaign and a ``terminal.json``
afterwards.  A later attempt is accepted only from an explicit prior terminal
record of an infrastructure STOP with ``retry_allowed: true``, the same
manifest digest and the next attempt number within ``max_attempts``.

No real campaign is started by the tests: proposer, worker and sidecar are
synthetic there.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

from r1.c3 import a4_live_binding as LB
from r1.c3 import live_ablation as LA
from r1.c3.d3_sidecar import D3SidecarPrior, SidecarLost, SidecarPinMismatch
from r1.c3.features import NodeContext
from r1.c3.prior_model import FixedPrior
from r1.harness import import_harness, harness_root

HARNESS = import_harness()

from autoresearch.control_plane.campaign import run_real_campaign  # noqa: E402
from autoresearch.memory.event_store import CampaignEventStore  # noqa: E402
from autoresearch.nodes.registry import load_registered_node  # noqa: E402

SCHEMA = "paperb_a4_campaign_manifest/v1"
INTENT_SCHEMA = "paperb_a4_campaign_intent/v1"
TERMINAL_SCHEMA = "paperb_a4_campaign_terminal/v1"
_HEX64 = re.compile(r"[0-9a-f]{64}")
_MEMORY_MODES = ("append_only_summary", "none")


class RunnerError(RuntimeError):
    """Fail-closed refusal before a campaign attempt is created."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_exclusive_json(path: Path, payload: Mapping, *, mode: int = 0o600) -> None:
    raw = (json.dumps(payload, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)


def _strict_json(raw: bytes, what: str):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise RunnerError(f"{what}: duplicate JSON key {k!r}")
            out[k] = v
        return out

    def constant(value):
        raise RunnerError(f"{what}: non-finite JSON constant {value}")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except (UnicodeDecodeError, ValueError) as exc:
        raise RunnerError(f"{what}: invalid strict JSON") from exc


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _dist12(value, what: str) -> list[float]:
    if not isinstance(value, list) or len(value) != 12 or not all(_finite(x) and float(x) >= 0 for x in value):
        raise RunnerError(f"{what}: 12 finite nonnegative probabilities required")
    total = sum(float(x) for x in value)
    if abs(total - 1.0) > 1e-6:
        raise RunnerError(f"{what}: probabilities must sum to 1 within 1e-6")
    return [float(x) for x in value]


def load_manifest(path: Path | str, expected_sha256: str) -> tuple[dict, str]:
    path = Path(path)
    if not isinstance(expected_sha256, str) or not _HEX64.fullmatch(expected_sha256):
        raise RunnerError("manifest sha256 must be a full 64-hex digest")
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise RunnerError(f"manifest unavailable: {exc}") from exc
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected_sha256:
        raise RunnerError(f"manifest sha256 {actual} differs from the pinned {expected_sha256}")
    doc = _strict_json(raw, "manifest")
    validate_manifest(doc, base_dir=path.resolve().parent)
    return doc, actual


def validate_manifest(doc: Mapping, *, base_dir: Path | None = None) -> None:
    if not isinstance(doc, Mapping) or doc.get("schema") != SCHEMA:
        raise RunnerError(f"manifest schema must be {SCHEMA!r}")
    arm = doc.get("arm")
    if arm not in LB.A4_ARMS:
        raise RunnerError(f"unknown §4A arm {arm!r}")
    start = doc.get("start")
    if not isinstance(start, Mapping):
        raise RunnerError("manifest start must be a mapping")
    for key in ("campaign_id", "task", "memory_mode"):
        if not isinstance(start.get(key), str) or not start.get(key):
            raise RunnerError(f"start.{key} must be a non-empty string")
    if start["memory_mode"] not in _MEMORY_MODES:
        raise RunnerError("start.memory_mode is invalid")
    if isinstance(start.get("start_seed"), bool) or not isinstance(start.get("start_seed"), int):
        raise RunnerError("start.start_seed must be an integer")
    if not _finite(start.get("sigma_node")) or float(start["sigma_node"]) <= 0:
        raise RunnerError("start.sigma_node must be finite and positive")
    bud = doc.get("budget")
    if not isinstance(bud, Mapping):
        raise RunnerError("manifest budget must be a mapping")
    for key in ("W", "llm_cap", "verify_runs"):
        v = bud.get(key)
        if isinstance(v, bool) or not isinstance(v, int) or v < 1:
            raise RunnerError(f"budget.{key} must be a positive integer")
    if bud["verify_runs"] != 2:
        raise RunnerError("budget.verify_runs must be 2 (the four charged runs of two paired seeds)")
    max_attempts = doc.get("max_attempts", 1)
    if isinstance(max_attempts, bool) or not isinstance(max_attempts, int) or max_attempts < 1:
        raise RunnerError("max_attempts must be a positive integer")
    pins = doc.get("pins")
    if not isinstance(pins, Mapping):
        raise RunnerError("manifest pins must be a mapping")
    if arm in ("F", "X"):
        sc = pins.get("sidecar")
        if not isinstance(sc, Mapping):
            raise RunnerError(f"{arm}: pins.sidecar is required")
        if not isinstance(sc.get("url"), str) or not sc["url"]:
            raise RunnerError("sidecar.url is required")
        if not isinstance(sc.get("expected_digest"), str) or not _HEX64.fullmatch(sc["expected_digest"]):
            raise RunnerError("sidecar.expected_digest must be 64 hex")
        _dist12(sc.get("fallback_probs"), "sidecar.fallback_probs")
        xm = pins.get("x_model")
        if not isinstance(xm, Mapping):
            raise RunnerError(f"{arm}: pins.x_model is required")
        if not isinstance(xm.get("path"), str) or not xm["path"]:
            raise RunnerError("x_model.path is required")
        if not isinstance(xm.get("sha256"), str) or not _HEX64.fullmatch(xm["sha256"]):
            raise RunnerError("x_model.sha256 must be 64 hex")
        if base_dir is not None and not Path(xm["path"]).is_absolute():
            # Relative paths are resolved against the manifest directory only for existence; the
            # loader still binds the exact sha256.
            pass
    if arm == "T":
        _dist12(pins.get("task_mean_probs"), "task_mean_probs")


def check_retry_allowed(prior_terminal_path: Path | str, *, manifest_sha256: str, attempt: int,
                        max_attempts: int) -> dict:
    path = Path(prior_terminal_path)
    if not path.is_file():
        raise RunnerError(f"prior terminal record missing: {path}")
    prior = _strict_json(path.read_bytes(), "prior terminal")
    if prior.get("schema") != TERMINAL_SCHEMA:
        raise RunnerError("prior terminal has an unexpected schema")
    if attempt < 2 or attempt > max_attempts:
        raise RunnerError(f"attempt {attempt} is outside 2..{max_attempts}")
    if prior.get("manifest_sha256") != manifest_sha256:
        raise RunnerError("prior terminal manifest digest differs")
    if prior.get("attempt") != attempt - 1:
        raise RunnerError("prior terminal is not the immediately preceding attempt")
    if prior.get("status") != "INFRASTRUCTURE_STOP" or prior.get("retry_allowed") is not True:
        raise RunnerError("prior attempt was not an infrastructure STOP eligible for one retry")
    return prior


def _copy_node(task: str, node_dir: Path, *, node_spec) -> None:
    source = Path(harness_root()) / "nodes" / task
    if not source.is_dir():
        raise RunnerError(f"harness node tree missing: {source}")
    shutil.copytree(source, node_dir, ignore=shutil.ignore_patterns("__pycache__", ".autoresearch_artifacts"))


def _default_tokenizers():
    from r1.c3.train.serialize import pool_tokenizers
    return pool_tokenizers(local_files_only=True)


def run_campaign_from_manifest(manifest_path: Path | str, out_dir: Path | str, *,
                               manifest_sha256: str, attempt: int = 1,
                               prior_terminal: Path | str | None = None,
                               worker_factory: Callable[[Path, int], Any] | None = None,
                               proposer_factory: Callable[[Mapping, int, int], Any] | None = None,
                               tokenizers: Mapping | None = None,
                               node_spec: Any | None = None) -> dict:
    """Run one campaign into a fresh ``out_dir`` and return its terminal record.

    Validation and retry admission happen before the directory is created.  A
    campaign failure preserves the attempt directory and writes a terminal
    record; only an infrastructure STOP can be followed by a new attempt.
    """
    doc, msha = load_manifest(manifest_path, manifest_sha256)
    out = Path(out_dir)
    if out.exists():
        raise RunnerError(f"refusing existing campaign attempt directory {out} (never resumed)")
    if isinstance(attempt, bool) or not isinstance(attempt, int) or attempt < 1:
        raise RunnerError("attempt must be a positive integer")
    max_attempts = int(doc.get("max_attempts", 1))
    if attempt > 1:
        if prior_terminal is None:
            raise RunnerError("attempt > 1 requires --prior-terminal")
        check_retry_allowed(prior_terminal, manifest_sha256=msha, attempt=attempt, max_attempts=max_attempts)
    elif prior_terminal is not None:
        raise RunnerError("--prior-terminal is only valid for attempt > 1")

    arm = str(doc["arm"])
    start = doc["start"]
    bud = doc["budget"]
    W, llm_cap = int(bud["W"]), int(bud["llm_cap"])
    task, campaign_id = str(start["task"]), str(start["campaign_id"])
    memory_mode, start_seed = str(start["memory_mode"]), int(start["start_seed"])
    sigma_node = float(start["sigma_node"])
    pins = doc["pins"]

    spec = node_spec if node_spec is not None else load_registered_node(task, repo_root=harness_root())
    out.mkdir(parents=True, mode=0o700, exist_ok=False)
    intent = {
        "schema": INTENT_SCHEMA, "status": "RUNNING", "out_dir": str(out),
        "manifest_path": str(Path(manifest_path)), "manifest_sha256": msha,
        "attempt": attempt, "arm": arm, "campaign_id": campaign_id, "task": task,
        "start_seed": start_seed, "memory_mode": memory_mode, "sigma_node": sigma_node,
        "W": W, "llm_cap": llm_cap, "verify_runs": int(bud["verify_runs"]),
        "started_utc": _utc_now(),
    }
    _write_exclusive_json(out / "intent.json", intent)
    ledger_path = out / "ledger.jsonl"
    shadow_path = out / "shadow.jsonl"
    events_path = out / "events.jsonl"
    trials_path = out / "trials.jsonl"
    arm_obj = None
    result = None
    status, retry_allowed, error = "COMPLETE", False, None
    try:
        node_dir = out / "node"
        _copy_node(task, node_dir, node_spec=spec)
        start_files = {p: (node_dir / p).read_text(encoding="utf-8") for p in spec.editable_paths}
        ctx = NodeContext(node=task, start_files=start_files, sigma_node=sigma_node,
                          runs_total=W, memory_mode=memory_mode, trial_budget=llm_cap)
        toks = dict(tokenizers) if tokenizers is not None else _default_tokenizers()
        sidecar_prior = None
        x_predictor = None
        if arm in ("F", "X"):
            sc = pins["sidecar"]
            fallback = FixedPrior(sc["fallback_probs"], "a4_sidecar_fallback")
            sidecar_prior = D3SidecarPrior(str(sc["url"]), fallback, name="A5",
                                           expected_digest=str(sc["expected_digest"]))
            xm = pins["x_model"]
            xpath = Path(xm["path"])
            if not xpath.is_absolute():
                xpath = Path(manifest_path).resolve().parent / xpath
            x_predictor = LB.XLivePredictor(xpath, str(xm["sha256"]), node_ctx=ctx)
        if arm == "F":
            arm_obj = LB.make_f_arm(
                ctx, toks, sidecar_prior, shadow_x=x_predictor.predict,
                ledger_path=ledger_path, start_id=campaign_id, fallback=FixedPrior(pins["sidecar"]["fallback_probs"], "fallback"),
                model_pin=pins.get("model_pin"), calibration_pin=pins.get("calibration_pin"),
                shadow_log_path=shadow_path)
        elif arm == "X":
            arm_obj = LB.make_x_arm(
                ctx, toks, x_predictor.predict, ledger_path=ledger_path, start_id=campaign_id,
                shadow_prior=sidecar_prior, fallback=FixedPrior(pins["sidecar"]["fallback_probs"], "fallback"),
                model_pin=pins.get("model_pin"), calibration_pin=pins.get("calibration_pin"),
                shadow_log_path=shadow_path)
        elif arm == "T":
            arm_obj = LB.make_t_arm(
                ctx, toks, pins["task_mean_probs"], ledger_path=ledger_path, start_id=campaign_id,
                model_pin=pins.get("model_pin"), calibration_pin=pins.get("calibration_pin"))
        else:
            arm_obj = LB.make_ladder_arm(
                ctx, ledger_path=ledger_path, start_id=campaign_id, task=task,
                model_pin=pins.get("model_pin"), calibration_pin=pins.get("calibration_pin"))
        if arm == "L":
            kw = arm_obj.campaign_kwargs(d3=(W == 20 and llm_cap == 80), W=W, llm_cap=llm_cap)
        else:
            kw = arm_obj.campaign_kwargs(W=W, llm_cap=llm_cap)
        budget = kw.pop("budget", llm_cap)
        if worker_factory is not None:
            worker = worker_factory(node_dir, start_seed)
        else:
            from autoresearch.worker.local_worker import LocalWorker
            worker = LocalWorker(node_root=node_dir, artifact_dir=out / "art",
                                 train_seed=start_seed, split_seed=start_seed)
        if proposer_factory is not None:
            backend = proposer_factory(doc, start_seed, 0)
            manager_mode = str(getattr(backend, "mode", "scripted"))
        else:
            prop = doc.get("proposer")
            if not isinstance(prop, Mapping):
                raise RunnerError("manifest proposer mapping is required when no proposer factory is injected")
            from autoresearch.manager.langgraph_manager import LangGraphManager
            backend = LangGraphManager(model=str(prop["model"]), host=str(prop.get("host", "http://localhost:11434")),
                                       temperature=float(prop.get("temperature", 0.2)), repetition=0,
                                       proposal_schema=prop.get("proposal_schema"))
            manager_mode = "langgraph_manager"
        kw.update({
            "node_spec": spec, "campaign_id": campaign_id, "budget": budget,
            "manager_mode": manager_mode, "memory_mode": memory_mode,
            "records_path": trials_path, "worker": worker, "proposal_backend": backend,
            "event_store": CampaignEventStore(events_path),
        })
        result = run_real_campaign(**kw)
    except SidecarLost as exc:
        status, retry_allowed, error = "INFRASTRUCTURE_STOP", True, f"SidecarLost: {exc}"
    except SidecarPinMismatch as exc:
        status, retry_allowed, error = "STOP", False, f"SidecarPinMismatch: {exc}"
    except (ConnectionError, TimeoutError) as exc:
        status, retry_allowed, error = "INFRASTRUCTURE_STOP", True, f"{type(exc).__name__}: {exc}"
    except Exception as exc:  # noqa: BLE001 - record every failure as a terminal STOP
        status, retry_allowed, error = "STOP", False, f"{type(exc).__name__}: {exc}"
    terminal = {
        "schema": TERMINAL_SCHEMA, "status": status, "retry_allowed": bool(retry_allowed),
        "error": error, "out_dir": str(out), "manifest_path": str(Path(manifest_path)),
        "manifest_sha256": msha, "attempt": attempt, "arm": arm,
        "campaign_id": campaign_id, "task": task, "start_seed": start_seed,
        "memory_mode": memory_mode, "W": W, "llm_cap": llm_cap,
        "completed_utc": _utc_now(),
        "records_written": int(getattr(result, "records_written", 0) or 0),
        "decide_calls": int(getattr(arm_obj, "decide_calls", 0) or 0),
        "ledger_entries": int(getattr(getattr(arm_obj, "ledger", None), "count", 0) or 0),
        "shadow_records": len(getattr(arm_obj, "shadow_records", []) or []),
        "ledger_sha256": _sha256_file(ledger_path), "shadow_sha256": _sha256_file(shadow_path),
        "events_sha256": _sha256_file(events_path), "trials_sha256": _sha256_file(trials_path),
    }
    _write_exclusive_json(out / "terminal.json", terminal)
    return terminal


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--manifest", required=True, type=Path)
    ap.add_argument("--manifest-sha256", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--attempt", type=int, default=1)
    ap.add_argument("--prior-terminal", type=Path)
    args = ap.parse_args(argv)
    try:
        terminal = run_campaign_from_manifest(
            args.manifest, args.out, manifest_sha256=args.manifest_sha256,
            attempt=args.attempt, prior_terminal=args.prior_terminal)
    except (RunnerError, OSError, ValueError, KeyError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps(terminal, sort_keys=True))
    return 0 if terminal["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
