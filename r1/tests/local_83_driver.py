"""Local -83 matched-test driver: one §4F arm campaign, uninterrupted or split at decision boundaries.

Test-only, CPU only.  Each invocation is one fresh Python process (``python -m
r1.tests.local_83_driver <args.json>``).  The campaign is composed by the production §4F factory
``b4f_executor._make_factory`` (routing, limits, budget guard, arm objects, counting worker,
recording controller, G1 recorder) and run by the pinned harness ``run_real_campaign`` exactly as
``run_chunk`` calls it.  Replaced parts (labelled in every outcome):

* proposer: ``ScriptedRandomManager`` (counter-based RNG; Compute's own executor fixture);
* worker: the Compute executor fixture worker (config metric + seeded verify);
* K/P sidecar: an in-process deterministic prior (the sandbox forbids local sockets);
* X supply: Compute's fixture lambda (fixed vector);
* consumer path policy: the runner default (attempt root only);
* ``run_chunk``'s chunk-level records are not written; the run_chunk finalisation of the campaign
  (ended_on, parity, ``write_final_live``) is reproduced verbatim;
* the pause is taken through the I1 harness candidate's ``boundary_observer`` (add. 7): after
  the whole decision is durably committed and before any work of the next one, verified by the
  harness and again by ``b4f_checkpoint.BoundaryObserver``.  No frame is read (batches 1-3 read
  the ``run_real_campaign`` frame at ``trial_started``; that is removed).
"""
from __future__ import annotations

import base64
import dataclasses
import hashlib
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Mapping

from r1.harness import import_harness

HARNESS = import_harness()

import numpy as np  # noqa: E402

from r1.c3 import a4_campaign_runner as R4  # noqa: E402
from r1.c3 import b4f_checkpoint as CK  # noqa: E402
from r1.c3 import b4f_consumers as CS  # noqa: E402
from r1.c3 import b4f_contracts as C  # noqa: E402
from r1.c3 import b4f_executor as E  # noqa: E402
from r1.c3 import b4f_guards as G  # noqa: E402
from r1.c3 import b4f_roster as R  # noqa: E402
from r1.c3 import b4f_runner as BR  # noqa: E402
from r1.c3 import b4f_state as T  # noqa: E402
from r1.c3 import d3c_audit_isolation as AI  # noqa: E402
from r1.c3.d3 import adapter as A  # noqa: E402
from r1.c3.d3 import snapshots as S  # noqa: E402
from r1.c3.d3.campaign_chunk import ChunkSpec  # noqa: E402
from r1.c3.d3_sidecar import Forecast  # noqa: E402
from r1.headroom.scripted_manager import ScriptedRandomManager  # noqa: E402
from autoresearch.control_plane import campaign as HC  # noqa: E402
from autoresearch.worker.base import WorkerResult  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
RAW = [0.1, 0.0, 0.0, 0.05, 0.1, 0.15, 0.2, 0.2, 0.1, 0.05, 0.03, 0.02]
CONSTANTS = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
NOISE = "results/r1/noise/D28_REPAIR_20261027/summary.json"
PREDECL = "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261122.md"
SPLIT = "r1/c3/splits/c3_p3_split_v1.json"
K_SHA, P_SHA = "1" * 64, "2" * 64
REPLACED_PARTS = [
    "proposer=ScriptedRandomManager (counter-based RNG)",
    "worker=Compute executor fixture worker (config metric + seeded verify)",
    "K/P sidecar=in-process deterministic prior (no sockets in the sandbox)",
    "X supply=fixed fixture vector",
    "run_chunk chunk-level records not written (campaign finalisation reproduced)",
    "harness=I1 candidate (boundary_observer); not the pinned 9bb4168",
    "reconcile: unknown_remote_jobs observed as [] by declaration (the CPU driver has no remote lane)",
]
# Wall-clock fields only; each is listed in the report.  None feeds a decision in the pinned path.
TIMING_KEYS = frozenset({"timestamp", "timestamp_start", "timestamp_end", "event_id", "elapsed_seconds",
                         "worker_seconds", "elapsed_ns", "completed_utc", "written_utc",
                         "wall_clock_seconds", "timestamp_utc"})


# ----------------------------------------------------------------------------- fixtures

def _sha_file(path: Path | str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _d3_doc() -> dict:
    return {
        "schema": A.SCHEMA, "stage": "b", "campaign_model": "NVIDIA A100-PCIE-40GB",
        "campaign_model_source": {
            "path": "docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_20261126.md",
            "sha256": "b" * 64},
        "proposer": {"model": "gemma4_31b", "alias": "gemma4_31b",
                     "base_url": "http://127.0.0.1:18087/v1", "model_sha256": "a" * 64,
                     "schema": "manager_proposal/v1", "temperature": 0.2, "thinking": False},
        "harness_commit": A.HARNESS_PIN,
        "constants": {"path": CONSTANTS, "sha256": _sha_file(REPO / CONSTANTS)},
        "noise": {"path": NOISE, "sha256": _sha_file(REPO / NOISE)},
        "predeclaration": {"path": PREDECL, "sha256": _sha_file(REPO / PREDECL)},
        "split": {"path": SPLIT, "sha256": _sha_file(REPO / SPLIT)},
        "W": 20, "llm_cap": 80, "trial_budget": 80, "memory_mode": "append_only_summary",
        "verify_runs": 2, "verify_seed_base": 20000, "verify_split_policy": "vary",
        "nodes": list(A.D3_NODES), "arms": ["A3", "A5"],
        "route": {"llama_server_sha256": "1" * 64},
    }


def _observed() -> dict:
    return {"model": "NVIDIA A100-PCIE-40GB", "proposer_model": "gemma4_31b",
            "memory_check": "pass", "lease": True, "gpu_uuid": "GPU-test", "driver": "test",
            "memory_total": 40960, "memory_free": 39000, "other_processes_start": 0,
            "other_processes_end": 0, "request": "test", "scope": "test",
            "environment_freeze": "test", "host_class": "test", "lease_path": "/tmp/test.lock",
            "chunk_start_utc": "2026-12-19T00:00:00Z"}


def _arm_pins() -> dict:
    return {
        "K": {"name": "Kev-Decision", "selector": "Kev-Decision", "learning_rate": 1e-4,
              "model": {"path": "/tmp/kev_decision-refit", "sha256": K_SHA}},
        "P": {"name": "Kev-Pred", "selector": "Kev-Pred", "learning_rate": 3e-5,
              "model": {"path": "/tmp/kev_pred-refit", "sha256": P_SHA}},
        "L": {"name": "fitted LADDER", "selector": "fitted LADDER",
              "constants": {"path": CONSTANTS, "sha256": R.LADDER_CONSTANTS_SHA256},
              "rule": R.LADDER_RULE},
        "X": {"name": "History-only", "selector": "History-only",
              "model": {"path": "/tmp/x_model.json", "sha256": R.X_MODEL_SHA256},
              "rule": R.X_RULE},
    }


def _tokenizers():
    tok = lambda text, **kwargs: {"input_ids": text.split()}  # noqa: E731
    from r1.c3.train.serialize import POOL
    return dict.fromkeys(POOL, tok)


class InProcessPrior:
    """Deterministic stand-in for ``D3SidecarPrior`` (same constructor, same Forecast type).

    The forecast depends only on the row (hash) and the arm digest, never on a call counter, so it
    is reconstructible after a restart; ``forecasts`` mirrors the released counter.
    """

    def __init__(self, url, fallback, *, name, expected_digest, poll_s=0.02, on_progress=None, **_k):
        self.url, self.fallback, self.name = url, fallback, name
        self.digest = expected_digest
        self.version = f"{name}/sidecar_d3/v2"
        self.forecasts = self.fallbacks = self.wait_polls = 0
        self.on_progress = on_progress
        self.llm_calls_per_forecast = 0

    def forecast(self, row, *, on_progress=None):
        self.forecasts += 1
        h = hashlib.sha256((json.dumps(row, sort_keys=True, default=str) + self.digest).encode()).digest()
        bump = (h[0] % 7) / 100.0
        vec = np.asarray(RAW, float) + np.asarray([bump] + [0.0] * 11)
        vec = vec / vec.sum()
        return Forecast(probs=tuple(float(x) for x in vec), version=self.version, digest=self.digest,
                        latency_s=0.0, llm_calls=0, fallback=None)


def _worker_factory_for(arm: str, slow: float, oom_at: int | None = None):
    from r1.tests.c3_campaign_fixtures import SeededConfigMetricWorker, apply_edit, config_metric

    class FixtureWorker(SeededConfigMetricWorker):
        def __init__(self, root):
            super().__init__(root)
            self.diverged = False

        @staticmethod
        def _editable(node_spec):
            editable = getattr(node_spec, "editable_paths", None) or ("train.py",)
            return str(editable[0])

        def _apply(self, proposal, node_spec):
            rel = self._editable(node_spec)
            path = Path(self.node_root) / rel
            files = {rel: path.read_text()}
            edit = (proposal.extra or {}).get("structured_edit")
            if edit:
                files = apply_edit(files, edit)
                path.write_text(files[rel])
            metric_name = getattr(node_spec, "metric_name", None) or "val_score"
            return rel, files[rel], metric_name

        def run_trial(self, proposal, node_spec, budget_index):
            if slow:
                time.sleep(slow)
            if oom_at is not None and int(budget_index) == int(oom_at):
                # batch 3: the Compute timing-fixture OOM (test_b4f_timing_fixtures.py:98-105), a charged
                # failed search run at a fixed budget index, identical in every process
                from autoresearch.memory.schemas import FailureCategory
                return WorkerResult(
                    worker_mode="fixture_oom_worker", changed_files=(), success=False,
                    parsed_metrics={}, raw_log_ref="", patch_ref="",
                    git_commit_before="b", git_commit_after="b",
                    failure_message="torch.OutOfMemoryError: CUDA out of memory (injected)",
                    extra={"failure_category": FailureCategory.RUNTIME_ERROR.value})
            if arm == "P" and not self.diverged:
                self.diverged = True
                from autoresearch.memory.schemas import FailureCategory
                return WorkerResult(
                    worker_mode="fixture_divergent_worker", changed_files=(), success=False,
                    parsed_metrics={}, raw_log_ref="", patch_ref="",
                    git_commit_before="b", git_commit_after="b",
                    failure_message="synthetic divergent search run",
                    extra={"failure_category": FailureCategory.RUNTIME_ERROR.value})
            self.runs += 1
            rel, text, metric_name = self._apply(proposal, node_spec)
            return WorkerResult(
                worker_mode=self.mode, changed_files=(rel,), success=True,
                parsed_metrics={metric_name: config_metric(text, self.scale)},
                raw_log_ref="fake.log", patch_ref="fake.diff",
                git_commit_before="b", git_commit_after="a")

        def run_trial_at_seed(self, proposal, node_spec, budget_index, *, train_seed, split_seed=None):
            if slow:
                time.sleep(slow)
            self.runs += 1
            rel, text, metric_name = self._apply(proposal, node_spec)
            h = int(hashlib.sha256(f"{text}|{train_seed}|{split_seed}".encode()).hexdigest()[:8], 16)
            metric = round(config_metric(text, self.scale) + self.scale * ((h % 9) - 4) / 8.0, 6)
            return WorkerResult(
                worker_mode=self.mode, changed_files=(), success=True,
                parsed_metrics={metric_name: metric}, raw_log_ref="fake.log",
                patch_ref="", git_commit_before="b", git_commit_after="b")

    return lambda node_dir, seed: FixtureWorker(node_dir)


# ----------------------------------------------------------------------------- composition

class InjectedLoss(BaseException):
    """Simulated process death inside a decision (in-flight loss)."""


class LossStore:
    """Event store proxy used only to inject an in-flight loss (it never pauses and reads no frame)."""

    def __init__(self, inner, *, lose_at: tuple[int, str] | None):
        self.inner = inner
        self.path = inner.path
        self.lose_at = lose_at

    def append(self, event):
        if (self.lose_at is not None and event.event_type == self.lose_at[1]
                and str(event.trial_id or "").endswith(f"-trial-{self.lose_at[0]:03d}")):
            self.inner.append(event)
            raise InjectedLoss(f"process lost after {self.lose_at[1]} of decision {self.lose_at[0]}")
        return self.inner.append(event)

    def read_all(self):
        return self.inner.read_all()


def _caller_outstanding(kwargs):
    """Caller-side effects that must be closed at a boundary (I1 'no effects outstanding')."""
    def check(_state):
        problems = []
        mgr = kwargs.get("proposal_backend")
        for obj in (_inner_chain(mgr) if mgr is not None else []):
            res = getattr(obj, "send_reservation", None)
            if res is not None and int(getattr(res, "open_sends", 0) or 0):
                problems.append(f"{res.open_sends} open proposer send(s)")
        return problems
    return check


def _b(data: bytes | None) -> str | None:
    return None if data is None else base64.b64encode(data).decode("ascii")


def _ub(text: str | None) -> bytes | None:
    return None if text is None else base64.b64decode(text)


def _stack_entry(entry) -> dict[str, Any]:
    files = dict(entry.snapshot.contents) if entry.snapshot is not None else None
    return {"files": None if files is None else {k: _b(v) for k, v in sorted(files.items())},
            "current_best_before": entry.current_best_before, "metric": entry.metric,
            "verified": bool(entry.verified)}


def _budget_dict(budget) -> dict[str, Any]:
    return {k: getattr(budget, k) for k in ("max_worker_runs", "max_worker_seconds", "max_llm_calls",
                                            "worker_runs", "worker_seconds", "llm_calls")}


def compose(args: Mapping[str, Any], cdir: Path, unit_root: Path, *, guard_prior: Mapping | None):
    arm, task = args["arm"], args.get("task", "digits_mlp")
    roster = R.build_roster(n=14)
    row = next(r for r in roster["starts"] if r["task"] == task)
    unit_id = row["campaign_id"]
    attempt_id = f"{unit_id}__a01"
    if arm in ("K", "P"):
        E.D3SidecarPrior = InProcessPrior  # replaced part: no sockets in the sandbox
    cfg = {
        "schema": E.EXECUTOR_SCHEMA, "roster_row": row, "arm_pins": _arm_pins(),
        "d3_manifest": _d3_doc(), "observed": _observed(), "harness_root": str(HARNESS),
        "apply_env": False, "sidecar": {"urls": {"K": "http://in-process/K", "P": "http://in-process/P"},
                                        "poll_s": 0.001},
        "manager_factory": lambda _m, seed, rep: ScriptedRandomManager(task, seed=seed, repetition=rep),
        "worker_factory": _worker_factory_for(arm, float(args.get("slow_s", 0.0)), args.get("oom_at")),
        "tokenizers": _tokenizers(),
        "x_supply": lambda _view, _row: {"vector": RAW, "version": "fixture-X/v1",
                                          "digest": R.X_MODEL_SHA256},
        "base_dir": str(REPO),
    }
    bound = BR.bind_executor_config(cfg, strict=False, require_manifest=False, require_probe=False)
    cfg = bound.executor_config
    harness = Path(cfg["harness_root"])
    d3_manifest = E._load_d3_manifest(cfg, harness)
    constants = A.load_constants(d3_manifest)
    routing_full, routes = E._routing(cfg, None)
    unit_root.mkdir(parents=True, exist_ok=True)
    policy = AI.PathPolicy(permitted_read_roots=[unit_root], permitted_write_roots=[unit_root])
    consumers = CS.B4FConsumerBoundary(admission_unit_id=unit_id, attempt_id=attempt_id,
                                       unit_root=unit_root, policy=policy)
    consumers.prepare_roots()
    campaign_id = consumers.campaign_id(arm)
    limits = G.B4FCampaignLimits(campaign_id)
    guard_limits = {"charged_runs": 20, "manager_requests": 80, "charged_runs_first": 20,
                    "manager_requests_first": 80,
                    "manager_request_timeout_s": R4.MANAGER_REQUEST_TIMEOUT_S}
    guard = R4.BudgetGuard(dict(guard_limits), 1, dict(guard_prior) if guard_prior else None)
    capture: list[Any] = []
    runtime_state: dict[str, Any] = {}
    factory = E._make_factory(
        cfg=cfg, bound=bound, d3_manifest=d3_manifest, constants=constants, arm=arm, task=task,
        harness=harness, consumers=consumers, limits=limits, guard=guard, routing=routes,
        capture=capture, runtime_state=runtime_state,
        manager_factory=bound.executor_hook("manager_factory"),
        worker_factory=bound.executor_hook("worker_factory"), tokenizers=cfg["tokenizers"])
    spec = ChunkSpec(stage=E.B4F_STAGE, arm=arm, node=task, repetition=0,
                     instance_seeds=(int(row["start_seed"]),), W=20, llm_cap=80,
                     launcher="direct", host="local",
                     campaign_model_source=dict(d3_manifest.raw["campaign_model_source"]),
                     notes={"b4f_executor": True, "unit_id": unit_id, "attempt_id": attempt_id})
    seed = int(row["start_seed"])
    inst = spec.instance_id(seed)
    recorder = S.SnapshotRecorder(out_dir=cdir, stage=spec.stage, arm=spec.arm, node=spec.node,
                                  repetition=spec.repetition, instance_id=inst)
    return {
        "arm": arm, "task": task, "row": row, "unit_id": unit_id, "attempt_id": attempt_id,
        "campaign_id": campaign_id, "cfg": cfg, "routes": routes, "routing_full": routing_full,
        "consumers": consumers, "limits": limits, "guard": guard, "capture": capture,
        "runtime_state": runtime_state, "factory": factory, "spec": spec, "seed": seed,
        "inst": inst, "recorder": recorder, "cdir": cdir, "harness": harness,
    }


def _inner_chain(obj):
    out = [obj]
    while True:
        nxt = getattr(obj, "__dict__", {}).get("_inner")
        if nxt is None:
            return out
        out.append(nxt)
        obj = nxt


def _fixture_worker(kwargs):
    for o in _inner_chain(kwargs["worker"]):
        if type(o).__name__ == "FixtureWorker":
            return o
    raise RuntimeError("fixture worker not found")


def _arm_obj(kwargs):
    ctrl = kwargs["controller"]
    return getattr(ctrl, "_inner", ctrl)


# ----------------------------------------------------------------------------- state capture

def _jsonable(value):
    if isinstance(value, np.ndarray):
        return {"__nd__": value.tolist()}
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, Mapping):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {"__dc__": type(value).__name__, **{f.name: _jsonable(getattr(value, f.name))
                                                    for f in dataclasses.fields(value)}}
    if isinstance(value, float) and not math.isfinite(value):
        return {"__float__": repr(value)}
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return {"__repr__": repr(value)}


def _unjson(value):
    if isinstance(value, Mapping):
        if "__nd__" in value:
            return np.asarray(value["__nd__"], float)
        if "__float__" in value:
            return float(value["__float__"])
        if "__dc__" in value:
            return {k: _unjson(v) for k, v in value.items() if k != "__dc__"}
        return {k: _unjson(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_unjson(v) for v in value]
    return value


def _plan(p: Mapping[str, Any]):
    from r1.c3.control import _Plan
    from r1.c3.prior_model import Forecast as PF
    fc = p.get("forecast")
    if fc is not None:
        fc = dict(fc)
        probs = fc.pop("probs")
        probs = probs.tolist() if isinstance(probs, np.ndarray) else probs
        fc = PF(probs=tuple(float(x) for x in probs), **fc)
    return _Plan(**{**p, "forecast": fc})


ARM_FIELDS = ("decide_calls", "ledger_seals", "shadow_records", "_meta_by_budget", "_pending_e2",
              "_decision_events")
CONTROLLER_FIELDS = ("log", "_plans", "_pending", "revisions_requested")
RECORDER_FIELDS = ("count", "start_config", "_controller_calls", "_controller_state_at_hook",
                   "_written", "_pre_written", "_final_written", "_pending", "_post_decision_state",
                   "_trial_configs", "controller_stopped")


def capture_state(comp, kwargs, loop: Mapping[str, Any]) -> dict[str, Any]:
    arm_obj = _arm_obj(kwargs)
    inner = arm_obj.controller
    prior = getattr(arm_obj, "prior", None)
    rec = comp["recorder"]
    worker = _fixture_worker(kwargs)
    limited = comp["runtime_state"].get("limited_worker")
    guard = comp["guard"]
    return {
        "loop": dict(loop),
        "controller": {
            "arm_object": {f: _jsonable(getattr(arm_obj, f)) for f in ARM_FIELDS},
            "inner": {f: _jsonable(getattr(inner, f)) for f in CONTROLLER_FIELDS if hasattr(inner, f)},
            "inner_class": type(inner).__name__,
            "prior": None if prior is None else {
                "class": type(prior).__name__,
                "counters": {k: int(getattr(prior, k)) for k in ("forecast_calls", "forecasts", "fallbacks")
                             if isinstance(getattr(prior, k, None), int)},
                "inner_counters": {k: int(getattr(getattr(prior, "inner", None), k)) for k in
                                   ("forecasts", "fallbacks", "wait_polls")
                                   if isinstance(getattr(getattr(prior, "inner", None), k, None), int)},
            },
            "controller_state_sha256": S.controller_state_sha256(inner),
        },
        "recorder": {
            **{f: _jsonable(getattr(rec, f)) for f in RECORDER_FIELDS},
            "_trial": _jsonable(rec._trial),
            "_last_budget": None if rec._last_budget is None else _budget_dict(rec._last_budget),
        },
        "limits": {"counts": dict(comp["limits"].counts), "audit_fits": comp["limits"].audit_fits},
        "budget_guard": {"charged_runs": guard.runs, "manager_requests": guard.requests,
                         "pair_hours": guard.elapsed_hours()},
        "manager": {"class": "ScriptedRandomManager", "seed": comp["seed"], "repetition": 0,
                    "state": "stateless: rng = default_rng([seed, repetition, budget_index])"},
        "worker": {"runs": int(worker.runs), "diverged": bool(worker.diverged), "scale": worker.scale,
                   "invocations": list(getattr(limited, "invocations", []) or [])},
        "random_streams": {"proposer": "counter-based (seed, repetition, budget_index)",
                           "verify_seed_base": int(kwargs.get("verify_seed_base", 0)),
                           "worker": "sha256(config|train_seed|split_seed)"},
        "pending_ids": {"pending_guards": [], "in_flight_sends": 0, "next_decision_started": False},
        "charges": {"compute_budget": {k: v for k, v in loop["compute_budget"].items()
                                       if k in ("worker_runs", "llm_calls")},
                    "limits": dict(comp["limits"].counts)},
        "audit": {"started": False, "fits_used": 0},
        "stop": {"terminal": False, "reason": None},
        "bundle": export_bundle(comp, kwargs, loop) if "next_index" in loop else None,
    }


SKIP_RESTORE: set[str] = set()


def args_skip(name: str, field: str | None = None) -> bool:
    """Negative tests drop restored state to show which comparison catches it: a whole group (``recorder``)
    or one field (``recorder._written``, batch 2)."""
    return name in SKIP_RESTORE or (field is not None and f"{name}.{field}" in SKIP_RESTORE)


# Batch 2 (add. 4 item 4): every restored item, by the name the per-field drop test uses.
RESTORED_FIELDS = (
    [f"arm_object.{f}" for f in ARM_FIELDS] + [f"controller_inner.{f}" for f in CONTROLLER_FIELDS]
    + ["prior.counters", "prior.inner_counters"]
    + [f"recorder.{f}" for f in RECORDER_FIELDS] + ["recorder._trial", "recorder._last_budget"]
    + ["limits.counts", "limits.audit_fits", "worker.runs", "worker.diverged", "invocations.all"]
    + ["loop.current_best", "loop.incumbent_stack", "loop.seen_effective_hashes", "loop.seen_active_hashes",
       "loop.compute_budget"]
    + ["files.ledger", "files.events", "files.a4_ledger", "files.shadow", "files.snapshots", "files.node"])


def _field_value(state: Mapping[str, Any], field: str) -> Any:
    group, name = field.split(".", 1)
    if group == "arm_object":
        return state["controller"]["arm_object"].get(name)
    if group == "controller_inner":
        return state["controller"]["inner"].get(name)
    if group == "prior":
        return (state["controller"].get("prior") or {}).get(name)
    if group == "recorder":
        return state["recorder"].get(name)
    if group == "limits":
        return state["limits"].get(name)
    if group == "worker":
        return state["worker"].get(name)
    if group == "invocations":
        return state["worker"].get("invocations")
    if group == "loop":
        return state["loop"].get(name)
    raise KeyError(field)


def dropped_value_report(comp, kwargs, doc) -> dict[str, Any]:
    """For each dropped item: does the value the checkpoint held differ from what this fresh process built?"""
    out: dict[str, Any] = {}
    fresh_loop = {"current_best": "<harness default>", "incumbent_stack": "<harness default>",
                  "seen_effective_hashes": "<harness default>", "seen_active_hashes": "<harness default>",
                  "compute_budget": _budget_dict(kwargs["compute_budget"])}
    fresh = capture_state(comp, kwargs, fresh_loop)
    for field in sorted(SKIP_RESTORE):
        if "." not in field:
            continue
        group, name = field.split(".", 1)
        if group == "files":
            keys = [k for k in doc["files"] if k.split("/", 1)[0] == name]
            nonempty = [k for k in keys if CK.blob_bytes(doc, k)]
            out[field] = {"checkpoint_files": len(keys), "nonempty": len(nonempty)}
            continue
        lost = _field_value(doc["state"], field)
        built = _field_value(fresh, field)
        if group == "loop" and name != "compute_budget":
            out[field] = {"lost": str(lost)[:200], "fresh": "harness default (not given to run_real_campaign)"}
            continue
        if group == "loop":
            lost = {k: v for k, v in lost.items() if k != "worker_seconds"}
            built = {k: v for k, v in built.items() if k != "worker_seconds"}
        out[field] = {"lost_differs_from_fresh": lost != built, "lost": str(lost)[:200], "fresh": str(built)[:200]}
    return out


def restore_state(comp, kwargs, state: Mapping[str, Any]) -> None:
    arm_obj = _arm_obj(kwargs)
    inner = arm_obj.controller
    for f, v in state["controller"]["arm_object"].items():
        if args_skip("arm_object"):
            break
        if args_skip("arm_object", f):
            continue
        value = _unjson(v)
        if f == "_meta_by_budget":
            value = {int(k): vv for k, vv in value.items()}
        setattr(arm_obj, f, value)
    for f, v in state["controller"]["inner"].items():
        if args_skip("controller_inner"):
            break
        if args_skip("controller_inner", f):
            continue
        value = _unjson(v)
        if f == "_plans":
            value = {int(k): _plan(p) for k, p in value.items()}
        setattr(inner, f, value)
    prior = getattr(arm_obj, "prior", None)
    if prior is not None and state["controller"]["prior"]:
        if not args_skip("prior", "counters"):
            for k, v in state["controller"]["prior"]["counters"].items():
                setattr(prior, k, int(v))
        target = getattr(prior, "inner", None)
        if not args_skip("prior", "inner_counters"):
            for k, v in state["controller"]["prior"]["inner_counters"].items():
                setattr(target, k, int(v))
    rec = comp["recorder"]
    rs = state["recorder"]
    for f in ([] if args_skip("recorder") else RECORDER_FIELDS):
        if args_skip("recorder", f):
            continue
        value = _unjson(rs[f])
        if f in ("_written", "_pre_written"):
            value = {int(k): v for k, v in value.items()}
        setattr(rec, f, value)
    if not args_skip("recorder", "_trial") and not args_skip("recorder"):
        rec._trial = None if rs["_trial"] is None else S._TrialState(**_unjson(rs["_trial"]))
    if rs["_last_budget"] is not None and not args_skip("recorder") and not args_skip("recorder", "_last_budget"):
        rec._last_budget = S.ParityBudget(**rs["_last_budget"], recorder=rec)
    if not args_skip("limits"):
        # no restore API (interface point)
        if not args_skip("limits", "counts"):
            comp["limits"].counts = dict(state["limits"]["counts"])
        if not args_skip("limits", "audit_fits"):
            comp["limits"].audit_fits = int(state["limits"]["audit_fits"])
    worker = _fixture_worker(kwargs)
    if not args_skip("worker", "runs"):
        worker.runs = int(state["worker"]["runs"])
    if not args_skip("worker", "diverged"):
        worker.diverged = bool(state["worker"]["diverged"])
    if not args_skip("invocations") and not args_skip("invocations", "all"):
        # The independent worker meter (add. 68 item 2) lives only in memory.
        comp["runtime_state"]["limited_worker"].invocations = [dict(i) for i in state["worker"]["invocations"]]


# ----------------------------------------------------------------------------- I3 bundle (add. 7)

def _meter(comp):
    return getattr(comp["runtime_state"].get("budgeted_manager"), "_meter", None)


def _option_b_mgr(kwargs):
    mgr = kwargs.get("proposal_backend")
    for obj in (_inner_chain(mgr) if mgr is not None else []):
        if hasattr(obj, "send_reservation") and hasattr(obj, "proposal_calls"):
            return obj
    return None


def export_bundle(comp, kwargs, loop: Mapping[str, Any]) -> dict[str, Any]:
    arm_obj = _arm_obj(kwargs)
    prior = getattr(arm_obj, "prior", None)
    meter = _meter(comp)
    optb = _option_b_mgr(kwargs)
    states = {
        "arm_controller": T.export_arm_controller(arm_obj),
        "snapshot_recorder": T.export_snapshot_recorder(comp["recorder"]),
        "campaign_limits": T.export_campaign_limits(comp["limits"]),
        "limited_worker": T.export_limited_worker(comp["runtime_state"]["limited_worker"]),
        "budget_guard": T.export_budget_guard(comp["guard"]),
        "request_meter": None if meter is None else T.export_request_meter(meter),
        "option_b": None if optb is None else T.export_option_b(optb),
        "sidecar_prior": None if prior is None or type(prior).__name__ == "_NoShadowPrior"
        else T.export_sidecar_prior(prior),
        "random_positions": T.export_random_positions(
            start_seed=comp["seed"], repetition=0, next_index=int(loop["next_index"]),
            verify_seed_base=int(kwargs.get("verify_seed_base", 0)),
            meter_last_seed=None if meter is None else meter.last_seed),
    }
    for k in ARGS_DROP_KINDS:
        states[k] = None  # negative test: a kind missing at export must refuse at restore
    return T.bundle(states) if not ARGS_DROP_KINDS else _unchecked_bundle(states)


def _unchecked_bundle(states):
    body = {"schema": T.BUNDLE_SCHEMA, "versions": dict(T.KINDS), "states": dict(states)}
    return {**body, "sha256": CK.sha256_json(body)}


ARGS_DROP_KINDS: list[str] = []


def restore_bundle(comp, kwargs, doc) -> dict[str, Any]:
    """Q2/I3 restore: open (versions, digests, required kinds), reconcile against the durable
    records, then restore every object; any failure refuses before another decision."""
    states = T.open_bundle(doc["state"].get("bundle"))
    loop = doc["state"]["loop"]
    ledger = [json.loads(x) for x in (CK.blob_bytes(doc, "ledger") or b"").decode().splitlines() if x.strip()]
    events = [json.loads(x) for x in (CK.blob_bytes(doc, "events") or b"").decode().splitlines() if x.strip()]
    rec = T.reconcile(states, ledger_rows=ledger, events=events, boundary_budget=loop["compute_budget"])
    arm_obj = _arm_obj(kwargs)
    T.restore_arm_controller(arm_obj, states["arm_controller"])
    T.restore_snapshot_recorder(comp["recorder"], states["snapshot_recorder"])
    T.restore_campaign_limits(comp["limits"], states["campaign_limits"])
    T.restore_limited_worker(comp["runtime_state"]["limited_worker"], states["limited_worker"])
    T.restore_budget_guard(comp["guard"], states["budget_guard"])
    meter = _meter(comp)
    if (states.get("request_meter") is None) != (meter is None):
        raise CK.CheckpointStop("state_missing", "request meter presence differs from the arm stack")
    if meter is not None:
        T.restore_request_meter(meter, states["request_meter"])
    optb = _option_b_mgr(kwargs)
    if (states.get("option_b") is None) != (optb is None):
        raise CK.CheckpointStop("state_missing", "option-(b) state presence differs from the arm stack")
    if optb is not None:
        T.restore_option_b(optb, states["option_b"])
    prior = getattr(arm_obj, "prior", None)
    has_prior = prior is not None and type(prior).__name__ != "_NoShadowPrior"
    if (states.get("sidecar_prior") is None) == has_prior:
        raise CK.CheckpointStop("state_missing", "sidecar prior presence differs from the arm")
    if has_prior:
        T.restore_sidecar_prior(prior, states["sidecar_prior"])
    T.check_random_positions(states["random_positions"], start_seed=comp["seed"], repetition=0,
                             next_index=int(loop["next_index"]),
                             verify_seed_base=int(kwargs.get("verify_seed_base", 0)))
    return rec


# ----------------------------------------------------------------------------- files

def campaign_files(cdir: Path) -> dict[str, Path]:
    files = {"ledger": cdir / "ledger.jsonl", "events": cdir / "events.jsonl",
             "a4_ledger": cdir / "a4_ledger.jsonl", "shadow": cdir / "shadow.jsonl"}
    for sub in ("node", "snapshots"):
        base = cdir / sub
        if base.is_dir():
            for p in sorted(base.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts:
                    files[f"{sub}/{p.relative_to(base).as_posix()}"] = p
    return files


def restore_files(doc, cdir: Path, *, phase: str) -> None:
    for key in doc["files"]:
        if phase == "pre" and key.startswith("node/"):
            continue
        if phase == "node" and not key.startswith("node/"):
            continue
        if args_skip("files", key.split("/", 1)[0]):
            continue  # batch 2 negative test: this restored file family is dropped
        data = CK.blob_bytes(doc, key)
        target = cdir / key if "/" in key else cdir / {"ledger": "ledger.jsonl", "events": "events.jsonl",
                                                       "a4_ledger": "a4_ledger.jsonl",
                                                       "shadow": "shadow.jsonl"}[key]
        if data is None:
            if target.exists():
                target.unlink()
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    if phase == "node" and not args_skip("files", "node"):
        wanted = {k[len("node/"):] for k in doc["files"] if k.startswith("node/")}
        for p in sorted((cdir / "node").rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.relative_to(cdir / "node").as_posix() not in wanted:
                p.unlink()


# ----------------------------------------------------------------------------- live world (add. 10 M1)

LIVE_SCHEMA = "local83_live_campaign/v0-proto"


def write_live(ckpt_root: Path, cdir: Path, *, writer: str, checkpoint_sha256: str | None) -> None:
    """Name the campaign directory that is live for this start, so the next resume can observe it on disk."""
    CK.atomic_replace(Path(ckpt_root) / "LIVE", CK.canonical({
        "schema": LIVE_SCHEMA, "cdir": str(cdir), "writer": writer, "pid": os.getpid(),
        "after_checkpoint_sha256": checkpoint_sha256}) + b"\n")


def observe_world(ckpt_root: Path, doc, claim) -> dict[str, Any]:
    """Every reconcile observation, from disk.  What cannot be observed is left out (reconcile refuses)."""
    obs: dict[str, Any] = dict(CK.observe_checkpoint_root(ckpt_root, doc, claim))
    live_path = Path(ckpt_root) / "LIVE"
    try:
        live = json.loads(live_path.read_text(encoding="utf-8"))
        live_cdir = Path(live["cdir"])
    except (OSError, ValueError, KeyError, TypeError):
        return obs  # the live campaign is unknown: ledger and guards unobserved
    obs.update(CK.observe_ledger(live_cdir / "ledger.jsonl"))
    if live_cdir.is_dir():
        obs["pending_guards"] = sorted(str(p) for p in {HC._pending_guard_path(live_cdir / "ledger.jsonl"),
                                                        *live_cdir.glob("*_pending.json")} if p.exists())
    obs["unknown_remote_jobs"] = []  # replaced part: no remote lane exists in the CPU driver (REPLACED_PARTS)
    obs["live_cdir"] = str(live_cdir)
    return obs


# ----------------------------------------------------------------------------- outcome

# ``input_hash`` hashes the harness ControlView, whose budget block carries worker_seconds_used
# (wall clock, controller.py:101 + budget.py:116 at 9bb4168); it differs between any two runs.
TIMING_DERIVED_KEYS = {"input_hash"}
KEEP_TIMING_DERIVED = False


def _norm(value, roots: list[str]):
    if isinstance(value, Mapping):
        drop = TIMING_KEYS if KEEP_TIMING_DERIVED else TIMING_KEYS | TIMING_DERIVED_KEYS
        return {k: _norm(v, roots) for k, v in value.items() if k not in drop}
    if isinstance(value, list):
        return [_norm(v, roots) for v in value]
    if isinstance(value, str):
        for root in roots:
            value = value.replace(root, "<ROOT>")
        return value
    return value


def _jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def fixture_score(final_files: Mapping[str, Any], start_files: Mapping[str, Any], seeds, node) -> dict:
    """Compute a fixture score: the mean over the audit seeds of the gain of the final config over the start config.

    The function mirrors Compute's executor-fixture audit runner.  It is NOT the §4F audit, and it
    is deterministic in (config, seed, node).
    """
    def metric(files, seed):
        digest = hashlib.sha256((json.dumps(files, sort_keys=True) + f"|{seed}|{node}").encode()).hexdigest()
        return 1.0 + (int(digest[:8], 16) % 1000) / 100000.0
    gains = [metric(final_files, s) - metric(start_files, s) for s in seeds]
    return {"gains": gains, "score": sum(gains) / len(gains), "kind": "fixture (not the §4F audit)"}


def finalize(comp, kwargs, roots: list[str]) -> dict[str, Any]:
    rec = comp["recorder"]
    arm = comp["arm"]
    cdir = comp["cdir"]
    ended_on = "stop" if rec.controller_stopped else A._ended_on(rec, "LADDER" if arm == "L" else "A5")
    w_final = rec.count
    if rec._last_budget is not None and rec._last_budget.worker_runs != w_final:
        raise RuntimeError("charged-run parity failed at the end of a campaign")
    final_sha = rec.write_final_live(w_final=w_final, ended_on=ended_on, worker=kwargs["worker"],
                                     node_spec=kwargs["node_spec"], ledger_path=kwargs["records_path"])
    final = json.loads((cdir / "snapshots" / "final.json").read_text())
    events = _jsonl(cdir / "events.jsonl")
    segment_kinds = ("campaign_started", "campaign_completed", "campaign_paused")
    markers = [e["event_type"] for e in events if e["event_type"] in segment_kinds]
    decision_events = [_norm({k: e[k] for k in ("trial_id", "event_type", "payload")}, roots)
                       for e in events if e["event_type"] not in segment_kinds]
    metric_name = E._task_metric_name(comp["task"], comp["harness"])
    history = E._arm_terminal_entries(cdir / "ledger.jsonl", campaign_id=comp["campaign_id"],
                                      attempt_id=comp["attempt_id"], metric_name=metric_name)
    fallback = E._evaluate_fallback_rule(cdir / "events.jsonl", comp["campaign_id"])
    accounting = E._worker_accounting(cdir / "events.jsonl", comp["runtime_state"], comp["limits"])
    start_files = rec.start_config or {}
    score = fixture_score(final.get("incumbent_config") or final.get("config") or {}, start_files,
                          comp["row"]["audit_seeds"], comp["task"])
    ledger = [_norm(r, roots) for r in _jsonl(cdir / "ledger.jsonl")]
    return {
        "arm": arm, "replaced_parts": REPLACED_PARTS,
        "ledger": ledger,
        "decisions": [{"budget_index": r.get("budget_index"), "decision": r.get("decision"),
                       "proposal": r.get("proposal_summary"), "control": (r.get("extra") or {}).get("control"),
                       "metrics": r.get("parsed_metrics"), "keep": r.get("decision") == "kept"} for r in ledger],
        "forecast_ledger": _jsonl(cdir / "a4_ledger.jsonl"),
        "decision_events": decision_events,
        "segment_markers": markers,
        "final": _norm(final, roots),
        "final_sha256_raw": final_sha,
        "snapshot_hashes": rec.snapshot_hashes(),
        "snapshots": {p.name: _norm(json.loads(p.read_text()), roots)
                      for p in sorted((cdir / "snapshots").glob("*.json"))},
        "trial_configs_sha256": CK.sha256_json(rec.trial_configs()),
        "ended_on": ended_on, "w_final": w_final,
        "llm_calls": int(getattr(rec._last_budget, "llm_calls", 0) or 0),
        "limits": dict(comp["limits"].counts),
        "budget_guard": {"runs": comp["guard"].runs, "requests": comp["guard"].requests},
        "controller_state_sha256": S.controller_state_sha256(_arm_obj(kwargs).controller),
        "controller_state": _norm(json.loads(json.dumps(S._jsonable(S.controller_state(_arm_obj(kwargs).controller)),
                                                        default=str)), roots),
        "history": [_norm(h, roots) for h in history],
        "fallback_rule": _norm(fallback, roots),
        "worker_accounting": _norm(accounting, roots),
        "audit_eligible": bool(final.get("ended_on") in E.CAP_STOP_ENDED_ON or ended_on in A.ENDED_ON),
        "score": score,
    }


# ----------------------------------------------------------------------------- modes

def _binding(comp) -> dict[str, Any]:
    return {
        "start_id": comp["inst"], "unit_id": comp["unit_id"], "attempt_id": comp["attempt_id"],
        "arm": comp["arm"], "arm_order": list(comp["row"]["arm_order"]),
        "arm_index": list(comp["row"]["arm_order"]).index(comp["arm"]),
        "task": comp["task"], "start_seed": comp["seed"],
        "code_versions": {"executor_sha256": _sha_file(E.__file__), "harness_pin": A.HARNESS_PIN,
                          "checkpoint_sha256": _sha_file(CK.__file__),
                          "campaign_py_sha256": _sha_file(HC.__file__)},
        "model_pin": dict(comp["routes"][comp["arm"]]),
        "input_digests": {"roster_row": CK.sha256_json(comp["row"]),
                          "routing_table": CK.sha256_json(comp["routing_full"]),
                          "d3_manifest": CK.sha256_json(_d3_doc())},
        "artifact_digests": {"constants": _sha_file(REPO / CONSTANTS)},
    }


def run(args: Mapping[str, Any]) -> dict[str, Any]:
    global KEEP_TIMING_DERIVED
    SKIP_RESTORE.update(args.get("skip_restore", []))
    ARGS_DROP_KINDS[:] = list(args.get("drop_kinds", []))
    reconciled = None
    reconciled_rec = None
    KEEP_TIMING_DERIVED = bool(args.get("keep_timing_derived"))
    mode = args["mode"]
    root = Path(args["root"])
    ckpt_root = Path(args["ckpt_root"]) if args.get("ckpt_root") else None
    unit_root = root / "unit"
    cdir = unit_root / "search" / str(args["arm"]) / "campaign"  # inside the unit root, as in production
    t0 = time.monotonic_ns()
    doc = None
    guard_prior = None
    claim = None
    if mode == "resume":
        doc = CK.load_checkpoint(ckpt_root)
        guard_prior = doc["state"]["budget_guard"]
    comp = compose(args, cdir, unit_root, guard_prior=guard_prior)
    binding = _binding(comp)
    if mode == "segment" and ckpt_root is not None:
        ckpt_root.mkdir(parents=True, exist_ok=True)
        write_live(ckpt_root, cdir, writer="segment", checkpoint_sha256=None)
    if mode == "resume":
        claim = CK.ResumeClaim(ckpt_root, doc, claimant=f"pid-{os.getpid()}:{args.get('claimant', 'resume')}",
                               expected_binding_sha256=CK.sha256_json(binding))
        # add. 10 M1/D7: reconcile against the world as it is on disk, never against nothing.
        observed = observe_world(ckpt_root, doc, claim)
        observed.update(args.get("observed") or {})  # a test may replace an observation, never add absence
        for key in args.get("unobserve", []):
            observed.pop(key, None)  # negative test: an observation that could not be made
        reconciled_rec = CK.reconcile_once(claim, observed=observed)
        write_live(ckpt_root, cdir, writer="resume", checkpoint_sha256=doc["checkpoint_sha256"])
        if not args.get("skip_paused_file_check"):
            CK.verify_paused_files(doc, CK.blob_bytes(doc, "ledger"), CK.blob_bytes(doc, "events"))
        restore_files(doc, cdir, phase="pre")
    kwargs, _ = comp["factory"](comp["spec"], comp["seed"], cdir, comp["recorder"])
    dropped_report = None
    if mode == "resume":
        restore_files(doc, cdir, phase="node")
        if SKIP_RESTORE:
            dropped_report = dropped_value_report(comp, kwargs, doc)
        if SKIP_RESTORE or args.get("legacy_restore"):
            restore_state(comp, kwargs, doc["state"])  # batch 2 drop tests: show which comparison catches it
        else:
            reconciled = restore_bundle(comp, kwargs, doc)  # add. 7: Q2/I3 codecs
            worker = _fixture_worker(kwargs)  # replaced part (fixture worker), not a §4F object
            worker.runs = int(doc["state"]["worker"]["runs"])
            worker.diverged = bool(doc["state"]["worker"]["diverged"])
        loop = doc["state"]["loop"]
        node_dir = cdir / "node"
        if not args_skip("loop", "current_best"):
            kwargs["initial_current_best"] = loop["current_best"]
        if not args_skip("loop", "incumbent_stack"):
            CK.verify_stack_contents(loop, [None if e["files"] is None else
                                            {k: _ub(v) for k, v in e["files"].items()}
                                            for e in loop["incumbent_stack"]])
            kwargs["initial_incumbent_stack"] = [
                HC._IncumbentEntry(
                    snapshot=None if e["files"] is None else HC._EditableStateSnapshot(
                        root=node_dir, contents={k: _ub(v) for k, v in e["files"].items()}),
                    current_best_before=e["current_best_before"], metric=e["metric"], verified=e["verified"])
                for e in loop["incumbent_stack"]]
        if not args_skip("loop", "seen_effective_hashes"):
            kwargs["initial_seen_effective_hashes"] = tuple(loop["seen_effective_hashes"])
        if not args_skip("loop", "seen_active_hashes"):
            kwargs["initial_seen_active_hashes"] = tuple(loop["seen_active_hashes"])
        if not args_skip("loop", "compute_budget"):
            kwargs["compute_budget"] = S.ParityBudget(**loop["compute_budget"], recorder=comp["recorder"])
        CK.carry_allowances(doc, {"limits": {"counts": dict(comp["limits"].counts),
                                             "audit_fits": comp["limits"].audit_fits},
                                  "budget_guard": {"charged_runs": comp["guard"].runs,
                                                   "manager_requests": comp["guard"].requests,
                                                   "pair_hours": comp["guard"].elapsed_hours()},
                                  "charges": doc["state"]["charges"]})
    pause_at = set(int(i) for i in args.get("pause_at", []))
    lose = args.get("lose_at")
    deadline = (time.monotonic() + float(args["deadline_s"])) if args.get("deadline_s") is not None else None
    unproxied = bool(args.get("unproxied"))  # add. 10 D8: the production path with no instrumentation at all
    if unproxied and (mode != "full" or pause_at or lose is not None or deadline is not None):
        raise CK.CheckpointStop("unproxied_misuse", "the unproxied control is an uninterrupted full run only")
    if not unproxied:
        kwargs["event_store"] = LossStore(kwargs["event_store"],
                                          lose_at=None if lose is None else (int(lose[0]), str(lose[1])))
    trigger = CK.ProspectiveTrigger(pause_at=tuple(sorted(pause_at)))
    observer = CK.BoundaryObserver(trigger, pause_exc=HC.CampaignPause, deadline_monotonic=deadline,
                                   outstanding=_caller_outstanding(kwargs), stack_codec=_stack_entry)
    if not args.get("no_observer") and not unproxied:
        kwargs["boundary_observer"] = observer
    t_ready = time.monotonic_ns()
    status, paused, error = "complete", None, None
    try:
        result = HC.run_real_campaign(**kwargs)
        if result.paused:
            status, paused = "paused", int(result.pause["next_budget_index"])
            if observer.paused is None or observer.paused[0] != paused:
                raise CK.CheckpointStop("pause_mismatch", "harness pause is not the observer's request")
    except InjectedLoss as exc:
        status, error = "lost", str(exc)
    except CK.CheckpointStop:
        raise
    except Exception as exc:  # noqa: BLE001 - recorded, compared as an outcome
        status, error = "error", f"{type(exc).__name__}: {exc}"
    t_run = time.monotonic_ns()
    out: dict[str, Any] = {"mode": mode, "status": status, "paused_at": paused, "error": error,
                           "observed_boundaries": {str(k): v for k, v in observer.observed.items()},
                           "segment_seconds": {"setup": (t_ready - t0) / 1e9, "run": (t_run - t_ready) / 1e9},
                           "restored_from": None if doc is None else doc["checkpoint_sha256"],
                           "dropped_report": dropped_report, "reconciled": reconciled,
                           "reconcile": reconciled_rec, "unproxied": unproxied,
                           "instrumented": {"event_store": type(kwargs["event_store"]).__name__,
                                            "boundary_observer": "boundary_observer" in kwargs}}
    roots = [str(root)] + [str(r) for r in args.get("prior_roots", [])]
    if status == "paused":
        files = campaign_files(cdir)
        rows = _jsonl(cdir / "ledger.jsonl")
        events = _jsonl(cdir / "events.jsonl")
        boundary = CK.check_boundary(
            next_index=paused, ledger_rows=rows, events=events,
            pending_guard_paths=[HC._pending_guard_path(Path(kwargs["records_path"]))],
            in_flight_sends=0, live_worker_children=0, audit_in_progress=False,
            forecast_ledger_count=_arm_obj(kwargs).ledger.count)
        state = capture_state(comp, kwargs, observer.observed[paused])
        if args.get("mark_terminal_stop"):
            state["stop"] = {"terminal": True, "reason": "fixture terminal STOP (e.g. digest_or_pin_drift)"}
        segment = 0 if doc is None else int(doc["segment"]) + 1
        t_ck = time.monotonic_ns()
        new = CK.write_checkpoint(ckpt_root, segment=segment, binding=binding, state=state, files=files,
                                  boundary=boundary, trigger=trigger,
                                  previous_digest=None if doc is None else doc["checkpoint_sha256"],
                                  inject_fault=args.get("inject_fault"))
        t_rel = time.monotonic_ns()
        CK.record_release(ckpt_root, new, owned={"worker_children": True, "pending_guard": True,
                                                 "in_flight_sends": True, "lease(fixture: none held)": True},
                          release_started_ns=t_rel, release_ended_ns=time.monotonic_ns(),
                          cost={"card_seconds": 0.0})
        out["checkpoint"] = {"sha256": new["checkpoint_sha256"], "segment": segment,
                             "write_seconds": (t_rel - t_ck) / 1e9,
                             "bytes": sum(m.get("bytes", 0) for m in new["files"].values())}
        out["paused_state"] = state["loop"]
    elif status == "complete":
        out["outcome"] = finalize(comp, kwargs, roots)
    return out


def main(argv: list[str]) -> int:
    args = json.loads(Path(argv[1]).read_text())
    try:
        out = run(args)
    except CK.CheckpointStop as exc:
        out = {"mode": args["mode"], "status": "refused", "reason": exc.reason, "detail": exc.detail}
    Path(args["out"]).write_text(json.dumps(out, sort_keys=True, indent=1, default=str) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
