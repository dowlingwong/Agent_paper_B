"""D.3c C5: the launcher-neutral campaign runner (ENGINEERING code).

The unit is the G1 analogue for the T1 code-diff closed loop.  It validates the
signed launch roster and its C9 seed namespaces, refuses a resumed directory,
records exactly one pre-run code-tree snapshot for every executed ledger run,
reads the harness ledger and summary back, validates the finished campaign with
the accepted C7 contract, and seals a C7-shaped campaign record.  The harness
call itself is injected, so the record/layout half can be tested without a GPU,
a model or a host.

The accepted engine interfaces are harness C1/C2/C3 (controller hook, W = 20 /
80-call caps, A0 duplicate switch) plus the per-call verify-seed provider.  C5
passes exactly those arguments.  The author selected ``counted_in_w`` and
``per_call`` in R1-D3C-POLICIES:

* ``baseline_policy``: ``counted_in_w`` (the C2 baseline is one of the 20 worker
  runs) is runnable.  ``separate_shared_setup`` still needs a reviewed harness
  baseline adaptation and is refused before any call.
* ``verify_seed_policy``: ``per_call`` passes the declared namespace provider to
  the harness; ``fixed_pair`` remains supported through the original static-pair
  path.  A0 is verify-less under either policy.

No D.3c smoke, production campaign, host lease or model call is authorised by
this module.  It opens no label, test or evaluation value.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_placement as P
from r1.c3 import d3c_tree as T
from r1.c3.analysis_guard import refuse_sealed

STAGE = "D.3c"
PRODUCTION_STAGE = "d3c_t1_descriptive"
SMOKE_STAGE = "d3c_smoke"
LAUNCH_SCHEMA = "r1_d3c_launch/v1"
RUN_SCHEMA = "r1_d3c_run/v1"
SNAPSHOT_SCHEMA = "r1_d3c_snapshot/v1"
STOP_SCHEMA = "r1_d3c_stop/v1"
WORKER_CARD_SCHEMA = "r1_d3c_worker_card/v1"
SEAL = "SHA256SUMS"
ARMS = O.ARMS
W = O.W
LLM_CALL_CAP = O.LLM_CALL_CAP
AUDIT_K = O.AUDIT_K
BASELINE_POLICIES = O.BASELINE_POLICIES
VERIFY_SEED_POLICIES = O.VERIFY_SEED_POLICIES
RECOMMENDED_BASELINE_POLICY = "counted_in_w"
RECOMMENDED_VERIFY_SEED_POLICY = "per_call"
RUNNABLE_VERIFY_SEED_POLICIES = ("fixed_pair", "per_call")
REQUIRED_LAUNCH = frozenset({
    "schema", "stage", "launch_id", "attempt", "paper_commit", "harness_commit", "pins",
    "node_spec_sha256", "gpu_models", "metric_directions", "nodes", "instance_seeds", "arms",
    "W", "llm_call_cap", "memory_mode", "audit_k", "baseline_policy", "verify_seed_policy",
    "fixed_verify_call_index", "worker",
})
OPTIONAL_LAUNCH = frozenset({"notes"})
REQUIRED_PINS = frozenset({
    "arms_frozen_record", "analysis", "smoke_receipt", "a2_constants", "a3_model", "a5_model",
    "sidecar", "worker_runtime", "dataset", "start_code",
})
SMOKE_REQUIRED_PINS = REQUIRED_PINS - {"smoke_receipt"}
_HEX = re.compile(r"[0-9a-f]{64}")
_SHA = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
_RUN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.\-]{0,127}")
_STEP = re.compile(r"^s(\d{3})")


class D3CRunnerError(ValueError):
    """A fail-closed launch or record refusal."""


class RunnerStop(RuntimeError):
    """A STOP that preserves the scene before any further charge."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_json(value: Any) -> str:
    return sha256_bytes(json.dumps(value, indent=1, sort_keys=True, allow_nan=False).encode())


def _hex64(value: Any, what: str) -> str:
    if not isinstance(value, str) or not _HEX.fullmatch(value):
        raise D3CRunnerError(f"{what} must be a lowercase sha256")
    return value


def _commit(value: Any, what: str) -> str:
    if not isinstance(value, str) or not _SHA.fullmatch(value):
        raise D3CRunnerError(f"{what} must be a git commit sha")
    return value


def _safe_dir(path: str | Path) -> Path:
    path = Path(path)
    try:
        refuse_sealed(path)
    except RuntimeError as exc:
        raise D3CRunnerError("D.3c refuses an r1_sealed path") from exc
    return path


def _safe_file(path: str | Path) -> Path:
    path = _safe_dir(path)
    if not path.is_file() or path.is_symlink():
        raise D3CRunnerError(f"D.3c input is absent or not a regular file: {path}")
    if path.stat().st_size > 64 * 1024 * 1024:
        raise D3CRunnerError("D.3c input is too large")
    return path


def _read_json(path: Path) -> Any:
    path = _safe_file(path)
    try:
        return json.loads(path.read_text())
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise D3CRunnerError(f"cannot read D.3c JSON record {path}") from exc


def _read_jsonl(path: Path) -> list[dict]:
    path = _safe_file(path)
    try:
        rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise D3CRunnerError(f"cannot read D.3c ledger {path}") from exc
    if any(not isinstance(row, dict) for row in rows):
        raise D3CRunnerError("every D.3c ledger line must be an object")
    return rows


def _executed(entry: Mapping[str, Any]) -> int:
    return sum(1 for row in entry.get("runs") or [] if isinstance(row, dict) and row.get("executed") is True)


def _last_state(entry: Mapping[str, Any]) -> str | None:
    rows = entry.get("runs")
    if isinstance(rows, list):
        for row in reversed(rows):
            if isinstance(row, dict) and row.get("executed") is True:
                value = row.get("code_state_sha256")
                return value if isinstance(value, str) else None
    return None


def _executed_run_ids(ledger: Sequence[Mapping[str, Any]]) -> set[str]:
    """Every charged run id in the ledger, including verify runs and infrastructure reruns."""
    out: set[str] = set()
    for entry in ledger:
        rows = list(entry.get("runs") or [])
        verify = entry.get("verify")
        if isinstance(verify, Mapping):
            rows.extend(verify.get("runs") or [])
        for row in rows:
            if isinstance(row, Mapping) and row.get("executed") is True and isinstance(row.get("run_id"), str):
                out.add(row["run_id"])
    return out


@dataclass(frozen=True)
class LaunchSpec:
    """One validated D.3c launch record."""

    stage: str
    launch_id: str
    attempt: int
    paper_commit: str
    harness_commit: str
    pins: Mapping[str, str]
    node_spec_sha256: Mapping[str, str]
    gpu_models: Mapping[str, str]
    metric_directions: Mapping[str, str]
    nodes: tuple[str, ...]
    instance_seeds: Mapping[str, tuple[int, ...]]
    arms: tuple[str, ...]
    W: int
    llm_call_cap: int
    memory_mode: str
    audit_k: int
    baseline_policy: str
    verify_seed_policy: str
    fixed_verify_call_index: int | None
    worker: Mapping[str, Any]
    notes: Mapping[str, Any] = field(default_factory=dict)

    @classmethod
    def from_launch(cls, payload: Any) -> "LaunchSpec":
        if not isinstance(payload, dict) or payload.get("schema") != LAUNCH_SCHEMA:
            raise D3CRunnerError(f"D.3c launch must use {LAUNCH_SCHEMA}")
        keys = set(payload)
        if keys - REQUIRED_LAUNCH - OPTIONAL_LAUNCH or REQUIRED_LAUNCH - keys:
            raise D3CRunnerError("D.3c launch has missing or unexpected fields")
        stage = payload["stage"]
        if stage not in (STAGE, PRODUCTION_STAGE, SMOKE_STAGE):
            raise D3CRunnerError(f"D.3c launch stage must be {STAGE}, {PRODUCTION_STAGE} or {SMOKE_STAGE}")
        launch_id = payload["launch_id"]
        if not isinstance(launch_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.\-]{0,127}", launch_id):
            raise D3CRunnerError("D.3c launch_id must be a stable token")
        if type(payload["attempt"]) is not int or payload["attempt"] < 1:
            raise D3CRunnerError("D.3c attempt must be a positive integer")
        paper = _commit(payload["paper_commit"], "paper_commit")
        harness = _commit(payload["harness_commit"], "harness_commit")

        pins = payload["pins"]
        required_pins = SMOKE_REQUIRED_PINS if stage == SMOKE_STAGE else REQUIRED_PINS
        if not isinstance(pins, dict) or set(pins) != set(required_pins):
            raise D3CRunnerError(f"D.3c pins must be exactly {sorted(required_pins)}")
        for name, value in pins.items():
            _hex64(value, f"pin {name}")

        if stage in (STAGE, PRODUCTION_STAGE):
            nodes = tuple(N.NODES)
            expected_instances = {node: tuple(range(low, high + 1)) for node, (low, high) in N.INSTANCE_BLOCKS.items()}
            expected_arms = O.ARMS
        else:
            nodes = (N.SMOKE_NODE,)
            expected_instances = {N.SMOKE_NODE: tuple(N.SMOKE_INSTANCE_SEEDS)}
            expected_arms = O.ARMS
        if not isinstance(payload["nodes"], list) or tuple(payload["nodes"]) != nodes:
            raise D3CRunnerError(f"D.3c launch nodes must be {list(nodes)}")
        seeds = payload["instance_seeds"]
        if not isinstance(seeds, dict) or set(seeds) != set(nodes):
            raise D3CRunnerError("D.3c launch instance_seeds must cover exactly the declared nodes")
        parsed: dict[str, tuple[int, ...]] = {}
        for node in nodes:
            values = seeds[node]
            if not isinstance(values, list) or any(type(seed) is not int for seed in values) or \
                    tuple(values) != expected_instances[node]:
                raise D3CRunnerError(f"D.3c launch instance seeds for {node} differ from the declared block")
            parsed[node] = tuple(values)
        if not isinstance(payload["arms"], list) or tuple(payload["arms"]) != expected_arms:
            raise D3CRunnerError(f"D.3c launch arms must be {list(expected_arms)}")

        for name in ("node_spec_sha256", "gpu_models", "metric_directions"):
            value = payload[name]
            if not isinstance(value, dict) or set(value) != set(nodes):
                raise D3CRunnerError(f"D.3c {name} must cover exactly the declared nodes")
        for node in nodes:
            _hex64(payload["node_spec_sha256"][node], f"node_spec_sha256[{node}]")
            model = payload["gpu_models"][node]
            if not isinstance(model, str) or not model.strip() or len(model) > 128:
                raise D3CRunnerError(f"gpu_models[{node}] must be a non-empty short string")
            if payload["metric_directions"][node] not in ("maximize", "minimize"):
                raise D3CRunnerError(f"metric_directions[{node}] must be maximize or minimize")

        if payload["W"] != W or payload["llm_call_cap"] != LLM_CALL_CAP:
            raise D3CRunnerError(f"D.3c W={W} and the {LLM_CALL_CAP}-call cap are the signed values")
        if payload["memory_mode"] != "history":
            raise D3CRunnerError("D.3c memory_mode is history (R1-D3C-SCOPE-Q1-Q8 Q5(a))")
        if payload["audit_k"] != AUDIT_K:
            raise D3CRunnerError(f"D.3c audit_k must be {AUDIT_K}")
        baseline = payload["baseline_policy"]
        if baseline not in BASELINE_POLICIES:
            raise D3CRunnerError(f"baseline_policy must be one of {BASELINE_POLICIES}")
        policy = payload["verify_seed_policy"]
        if policy not in VERIFY_SEED_POLICIES or policy == "none":
            raise D3CRunnerError("a four-arm launch needs per_call or fixed_pair verify seeds")
        index = payload["fixed_verify_call_index"]
        if policy == "fixed_pair":
            if type(index) is not int or not 1 <= index <= LLM_CALL_CAP:
                raise D3CRunnerError("fixed_pair needs a call index in 1..80")
        elif index is not None:
            raise D3CRunnerError("per_call must not declare a fixed verify call index")
        worker = payload["worker"]
        if not isinstance(worker, dict) or set(worker) != {"host", "gpu_uuid", "required_mib"}:
            raise D3CRunnerError("D.3c worker must carry exactly host, gpu_uuid and required_mib")
        if not isinstance(worker["host"], str) or not worker["host"].strip():
            raise D3CRunnerError("D.3c worker host must be a non-empty string")
        if not isinstance(worker["gpu_uuid"], str) or not re.fullmatch(
                r"(GPU|MIG)-[0-9A-Za-z][0-9A-Za-z/\-]{7,}", worker["gpu_uuid"]):
            raise D3CRunnerError("D.3c worker gpu_uuid must be a GPU UUID")
        if type(worker["required_mib"]) is not int or worker["required_mib"] < 1:
            raise D3CRunnerError("D.3c worker required_mib must be a positive integer")
        notes = payload.get("notes", {})
        if not isinstance(notes, Mapping):
            raise D3CRunnerError("D.3c notes must be an object")

        return cls(stage=stage, launch_id=launch_id, attempt=payload["attempt"], paper_commit=paper,
                   harness_commit=harness, pins=dict(pins), node_spec_sha256=dict(payload["node_spec_sha256"]),
                   gpu_models=dict(payload["gpu_models"]), metric_directions=dict(payload["metric_directions"]),
                   nodes=nodes, instance_seeds=parsed, arms=expected_arms, W=W, llm_call_cap=LLM_CALL_CAP,
                   memory_mode="history", audit_k=AUDIT_K, baseline_policy=baseline,
                   verify_seed_policy=policy, fixed_verify_call_index=index, worker=dict(worker),
                   notes=dict(notes))

    def campaign_ids(self) -> list[str]:
        return [campaign_id(self, arm, node, seed) for arm in self.arms for node in self.nodes
                for seed in self.instance_seeds[node]]

    def verify_seeds(self, instance_seed: int, step: int) -> list[int]:
        """The declared seed pair for one call (production and smoke laws)."""
        if self.verify_seed_policy == "none":
            raise D3CRunnerError("A0 has no verify seeds")
        if self.verify_seed_policy == "fixed_pair":
            assert self.fixed_verify_call_index is not None
            step = self.fixed_verify_call_index
        if self.stage == SMOKE_STAGE:
            smoke_index = N.SMOKE_INSTANCE_SEEDS.index(instance_seed)
            return [N.smoke_verify_seed(smoke_index, step, 0), N.smoke_verify_seed(smoke_index, step, 1)]
        return [N.verify_seed(instance_seed, step, 0), N.verify_seed(instance_seed, step, 1)]


def campaign_id(spec: LaunchSpec, arm: str, node: str, instance_seed: int) -> str:
    """Stable campaign id; the engineering smoke uses its own namespace."""
    if spec.stage == SMOKE_STAGE:
        return f"d3c_smoke:{arm}:{node}__s{instance_seed}"
    return O.campaign_id(arm, node, instance_seed)


def instance_id(_spec: LaunchSpec, node: str, instance_seed: int) -> str:
    """The instance directory name (production and smoke blocks)."""
    return f"{node}__s{instance_seed}"


def check_preconditions(spec: LaunchSpec, *, registry_path: Path | str = N.REGISTRY_PATH,
                        extension_path: Path | str = N.EXTENSION_PATH) -> dict[str, Any]:
    """The value-free checks a launch must pass before a campaign directory exists."""
    names = N.check_d3c_namespaces(registry_path=registry_path, extension_path=extension_path)
    if spec.baseline_policy == "separate_shared_setup":
        raise D3CRunnerError("separate_shared_setup needs a reviewed harness baseline adaptation; "
                             "use counted_in_w (recommended)")
    return {"verdict": "PASS", "namespaces": names, "launch_id": spec.launch_id,
            "campaigns": len(spec.campaign_ids())}


@dataclass(frozen=True)
class WorkerCard:
    """One read-only worker-card observation used by the C5 lease/free-memory check."""

    host: str
    gpu_uuid: str
    memory_total_mib: int
    memory_free_mib: int
    compute_apps: tuple[Mapping[str, Any], ...]
    own_pids: tuple[int, ...]
    lease_held: bool
    timestamp: str

    @classmethod
    def from_mapping(cls, payload: Any) -> "WorkerCard":
        if not isinstance(payload, dict) or payload.get("schema") != WORKER_CARD_SCHEMA:
            raise D3CRunnerError(f"D.3c worker card must use {WORKER_CARD_SCHEMA}")
        expected = {"schema", "host", "gpu_uuid", "memory_total_mib", "memory_free_mib", "compute_apps",
                    "own_pids", "lease_held", "timestamp"}
        if set(payload) != expected:
            raise D3CRunnerError("D.3c worker card has missing or unexpected fields")
        if not isinstance(payload["host"], str) or not payload["host"].strip():
            raise D3CRunnerError("D.3c worker host must be a non-empty string")
        if not isinstance(payload["gpu_uuid"], str) or not re.fullmatch(
                r"(GPU|MIG)-[0-9A-Za-z][0-9A-Za-z/\-]{7,}", payload["gpu_uuid"]):
            raise D3CRunnerError("D.3c worker gpu_uuid must be a GPU UUID")
        if not isinstance(payload["timestamp"], str) or not payload["timestamp"]:
            raise D3CRunnerError("D.3c worker timestamp must be a non-empty string")
        for key in ("memory_total_mib", "memory_free_mib"):
            if type(payload[key]) is not int or payload[key] < 0:
                raise D3CRunnerError(f"D.3c worker {key} must be a non-negative integer")
        if payload["memory_free_mib"] > payload["memory_total_mib"]:
            raise D3CRunnerError("D.3c worker free memory exceeds total memory")
        apps = payload["compute_apps"]
        if not isinstance(apps, list) or any(not isinstance(row, dict) for row in apps):
            raise D3CRunnerError("D.3c worker compute_apps must be a list of objects")
        own = payload["own_pids"]
        if not isinstance(own, list) or any(type(pid) is not int or pid <= 0 for pid in own):
            raise D3CRunnerError("D.3c worker own_pids must be positive integers")
        if type(payload["lease_held"]) is not bool:
            raise D3CRunnerError("D.3c worker lease_held must be a boolean")
        return cls(host=payload["host"], gpu_uuid=payload["gpu_uuid"],
                   memory_total_mib=payload["memory_total_mib"], memory_free_mib=payload["memory_free_mib"],
                   compute_apps=tuple(dict(row) for row in apps), own_pids=tuple(own),
                   lease_held=payload["lease_held"], timestamp=payload["timestamp"])


def admit_worker_card(card: WorkerCard, required_mib: int, *, max_foreign_processes: int = 0) -> dict[str, Any]:
    """The R1-CARD-SHARE worker admission: lease held, memory fits, no foreign process."""
    if type(required_mib) is not int or required_mib < 1:
        raise D3CRunnerError("D.3c worker required_mib must be positive")
    if type(max_foreign_processes) is not int or max_foreign_processes < 0:
        raise D3CRunnerError("D.3c max_foreign_processes must be non-negative")
    _own, foreign = P.card_processes(card.compute_apps, card.own_pids, card.gpu_uuid)
    summary = P.foreign_summary(foreign)
    reasons: list[str] = []
    if not card.lease_held:
        reasons.append("the per-card lease is not held")
    if summary["count"] > max_foreign_processes:
        reasons.append(f"foreign process count {summary['count']} > {max_foreign_processes}")
    if summary["unknown_memory_count"]:
        reasons.append("a foreign process has unknown memory (fail closed)")
    if card.memory_total_mib < required_mib:
        reasons.append(f"card total {card.memory_total_mib} MiB < required {required_mib} MiB")
    if card.memory_free_mib < required_mib:
        reasons.append(f"free memory {card.memory_free_mib} MiB < required {required_mib} MiB")
    return {"schema": WORKER_CARD_SCHEMA, "verdict": "PASS" if not reasons else "FAIL", "reasons": reasons,
            "required_mib": required_mib, "free_mib": card.memory_free_mib,
            "total_mib": card.memory_total_mib, "foreign": summary,
            "max_foreign_processes": max_foreign_processes,
            "host": card.host, "gpu_uuid": card.gpu_uuid, "timestamp": card.timestamp,
            "lease_held": card.lease_held}


def require_worker_admitted(record: Mapping[str, Any]) -> dict[str, Any]:
    """Re-derive the admission from its stored observation; never trust a PASS label."""
    if not isinstance(record, Mapping) or record.get("schema") != WORKER_CARD_SCHEMA:
        raise RunnerStop("D.3c worker card is not an admission record")
    required, total, free = record.get("required_mib"), record.get("total_mib"), record.get("free_mib")
    if type(required) is not int or required < 1 or type(total) is not int or type(free) is not int or \
            total < 0 or free < 0 or free > total:
        raise RunnerStop("D.3c worker admission memory fields are malformed")
    lease, foreign = record.get("lease_held"), record.get("foreign")
    max_foreign = record.get("max_foreign_processes", 0)
    if type(lease) is not bool or type(max_foreign) is not int or max_foreign < 0 or \
            not isinstance(foreign, Mapping):
        raise RunnerStop("D.3c worker admission lease/foreign fields are malformed")
    count, unknown = foreign.get("count"), foreign.get("unknown_memory_count")
    if type(count) is not int or count < 0 or type(unknown) is not int or unknown < 0 or unknown > count:
        raise RunnerStop("D.3c worker admission foreign summary is malformed")
    reasons: list[str] = []
    if not lease:
        reasons.append("the per-card lease is not held")
    if count > max_foreign:
        reasons.append(f"foreign process count {count} > {max_foreign}")
    if unknown:
        reasons.append("a foreign process has unknown memory (fail closed)")
    if total < required:
        reasons.append(f"card total {total} MiB < required {required} MiB")
    if free < required:
        reasons.append(f"free memory {free} MiB < required {required} MiB")
    verdict = "PASS" if not reasons else "FAIL"
    if record.get("verdict") != verdict or record.get("reasons") != reasons:
        raise RunnerStop("D.3c worker admission does not recompute to its own verdict")
    if verdict != "PASS":
        raise RunnerStop(f"D.3c worker card is not admitted: {reasons}")
    return dict(record)


class SnapshotRecorder:
    """Record one pre-run code-tree snapshot for every charged run.

    The harness calls :meth:`record` through ``record_gate``.  For a baseline or
    proposal run the runner keeps the pre-run copy at ``run_dir/code``; that
    exact tree is copied, so no run output (checkpoints, logs) can enter it.
    The accepted harness keeps no pre-run copy for verify runs; a verify run
    executes a code state that an earlier charged run already snapshotted, so
    the exact earlier pre-run tree is reused and the reuse is recorded.  A
    verify state without such a snapshot fails closed instead of falling back
    to the post-run ``work`` tree.  A production (``STAGE``) campaign requires
    a ``code_state_hasher`` so the snapshot bytes are re-derived, not copied
    on trust from the harness record.
    """

    def __init__(self, campaign_dir: Path, runs_root: Path, spec: LaunchSpec, arm: str, node: str,
                 instance_seed: int, code_state_hasher: Callable[[str, Path], str] | None = None,
                 tree_copier: Callable[[Path, Path], tuple[str, dict[str, Any]]] = T.copy_tree) -> None:
        self.campaign_dir = Path(campaign_dir)
        self.runs_root = Path(runs_root)
        self.spec = spec
        self.arm = arm
        self.node = node
        self.instance_seed = instance_seed
        self.code_state_hasher = code_state_hasher
        self.tree_copier = tree_copier
        self.snapshots = self.campaign_dir / "snapshots"
        self.snapshots.mkdir(parents=True, exist_ok=True)
        self.rows: dict[str, dict[str, Any]] = {}
        self._write_index()

    def _write_index(self) -> None:
        payload = {"schema": SNAPSHOT_SCHEMA, "arm": self.arm, "node": self.node,
                   "instance_seed": self.instance_seed, "runs": self.rows}
        path = self.snapshots / "index.json"
        tmp = self.snapshots / "index.json.tmp"
        tmp.write_text(json.dumps(payload, indent=1, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        os.replace(tmp, path)

    def record(self, record: Mapping[str, Any]) -> None:
        """``record_gate`` callback: one executed run, one snapshot."""
        if not isinstance(record, Mapping) or record.get("executed") is not True:
            return
        run_id = record.get("run_id")
        if not isinstance(run_id, str) or not _RUN_ID.fullmatch(run_id):
            raise RunnerStop(f"D.3c record gate saw an invalid run id {run_id!r}")
        if run_id in self.rows:
            raise RunnerStop(f"D.3c run {run_id} was recorded twice")
        code_state = record.get("code_state_sha256")
        _hex64(code_state, f"{run_id} code_state_sha256")
        elapsed = record.get("elapsed_seconds_info_only")
        if elapsed is None:
            raise RunnerStop(f"D.3c run {run_id} has no elapsed_seconds_info_only")
        code = self.runs_root / run_id / "code"
        reused_from = None
        if code.is_dir() and not code.is_symlink():
            tree, tree_role = code, "pre_run_code"
        else:
            source = next((row for row in self.rows.values()
                           if row["code_state_sha256"] == code_state
                           and row["tree_role"] == "pre_run_code"), None)
            if source is None:
                raise RunnerStop(f"D.3c run {run_id} has no pre-run code tree and no earlier "
                                 f"snapshot of code state {code_state}")
            tree, tree_role = self.snapshots / source["path"], "pre_run_code"
            reused_from = source["run_id"]
        if self.code_state_hasher is not None and reused_from is None:
            got = self.code_state_hasher(self.node, tree)
            if got != code_state:
                raise RunnerStop(f"D.3c run {run_id} tree code state {got} differs from the "
                                 f"harness record {code_state}")
        target = self.snapshots / "runs" / run_id
        tree_sha, tree_manifest = self.tree_copier(tree, target)
        match = _STEP.match(run_id)
        step = int(match.group(1)) if match else 0
        meta = {
            "schema": SNAPSHOT_SCHEMA, "run_id": run_id, "step": step,
            "kind": "verify" if "_verify_" in run_id else ("baseline" if step == 0 else "proposal"),
            "tree_role": tree_role,
            "code_state_sha256": code_state,
            "code_state_raw_sha256": record.get("code_state_raw_sha256"),
            "tree_sha256": tree_sha, "manifest": tree_manifest,
            "elapsed_seconds": _number(elapsed, f"{run_id} elapsed"),
            "seeds": record.get("seeds"), "outcome": record.get("outcome"),
        }
        if reused_from is not None:
            meta["reused_from_run_id"] = reused_from
        T.write_json_once(self.snapshots / "runs" / f"{run_id}.json", meta)
        self.rows[run_id] = {"run_id": run_id, "step": step, "kind": meta["kind"],
                             "tree_role": tree_role, "code_state_sha256": code_state,
                             "tree_sha256": tree_sha, "elapsed_seconds": meta["elapsed_seconds"],
                             "path": f"runs/{run_id}"}
        if reused_from is not None:
            self.rows[run_id]["reused_from_run_id"] = reused_from
        self._write_index()

    def finalize(self, ledger: Sequence[Mapping[str, Any]], summary: Mapping[str, Any]) -> tuple[dict, dict]:
        """Bind start/final snapshots to the ledger and write ``start.json``/``final.json``."""
        baseline = [entry for entry in ledger if entry.get("step") == 0 and entry.get("decision") == "baseline"]
        if self.spec.baseline_policy == "counted_in_w":
            if len(baseline) != 1 or _executed(baseline[0]) < 1:
                raise RunnerStop("counted_in_w needs exactly one executed baseline entry")
            start_state = _last_state(baseline[0])
            start_run = [row for row in baseline[0].get("runs") or []
                         if isinstance(row, dict) and row.get("executed") is True][-1].get("run_id")
        else:
            raise RunnerStop("separate_shared_setup is refused at C5 until its harness adaptation exists")
        if start_state is None or start_run not in self.rows:
            raise RunnerStop("the baseline code state has no recorded snapshot")
        if self.rows[start_run].get("tree_role") != "pre_run_code":
            raise RunnerStop("the baseline snapshot is not the pre-run code tree")
        kept = [entry for entry in ledger if entry.get("decision") == "kept"]
        if kept:
            final_state = _last_state(kept[-1])
            final_run = [row for row in kept[-1].get("runs") or []
                         if isinstance(row, dict) and row.get("executed") is True][-1].get("run_id")
            final_step = int(kept[-1]["step"])
        else:
            final_state, final_run, final_step = start_state, start_run, 0
        if final_state is None or final_run not in self.rows:
            raise RunnerStop("the final code state has no recorded snapshot")
        if self.rows[final_run].get("tree_role") != "pre_run_code":
            raise RunnerStop("the final snapshot is not the pre-run code tree")
        if self.rows[start_run]["code_state_sha256"] != start_state or \
                self.rows[final_run]["code_state_sha256"] != final_state:
            raise RunnerStop("snapshot code state differs from the ledger")
        start = {"schema": SNAPSHOT_SCHEMA, "role": "start", "step": 0, "run_id": start_run,
                 "tree_role": "pre_run_code", "code_state_sha256": start_state,
                 "tree_sha256": self.rows[start_run]["tree_sha256"], "path": self.rows[start_run]["path"]}
        final = {"schema": SNAPSHOT_SCHEMA, "role": "final", "step": final_step, "run_id": final_run,
                 "tree_role": "pre_run_code", "code_state_sha256": final_state,
                 "tree_sha256": self.rows[final_run]["tree_sha256"], "path": self.rows[final_run]["path"]}
        T.write_json_once(self.snapshots / "start.json", start)
        T.write_json_once(self.snapshots / "final.json", final)
        return start, final


def _number(value: Any, what: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or \
            not math.isfinite(float(value)) or float(value) < 0:
        if value is None:
            return 0.0
        raise D3CRunnerError(f"{what} must be a finite non-negative number")
    return float(value)


def _charges(value: Mapping[str, Any] | None, *, arm: str, derived: Mapping[str, float]) -> dict[str, float]:
    base = {key: derived.get(key, 0.0) for key in O.COMPUTE_KEYS}
    if value is not None:
        if not isinstance(value, Mapping) or set(value) - set(O.COMPUTE_KEYS):
            raise D3CRunnerError("D.3c charges must be a subset of the six compute fields")
        for key, item in value.items():
            number = _number(item, f"charge {key}")
            if key in ("worker_seconds", "baseline_worker_seconds") and number != base[key]:
                raise D3CRunnerError(f"{key} is derived from the run records and cannot be overridden")
            base[key] = number
    if arm != "A5" and base["sidecar_gpu_seconds"] != 0:
        raise D3CRunnerError("only A5 may charge sidecar GPU time")
    if arm == "A0" and base["controller_seconds"] != 0:
        raise D3CRunnerError("A0 has no controller charge")
    return base


def build_campaign_record(spec: LaunchSpec, arm: str, node: str, instance_seed: int, *,
                          ledger: Sequence[Mapping[str, Any]], summary: Mapping[str, Any],
                          recorder: SnapshotRecorder, charges: Mapping[str, Any] | None = None,
                          infra_attempts: int = 1, wall_seconds: float | None = None) -> dict[str, Any]:
    """Build the exact C7 ``r1_d3c_campaign_input/v1`` object from a sealed run."""
    if arm not in ARMS or node not in spec.nodes or instance_seed not in spec.instance_seeds[node]:
        raise D3CRunnerError("campaign is outside the declared launch roster")
    if not isinstance(summary, Mapping) or summary.get("schema") != O.SUMMARY_SCHEMA:
        raise D3CRunnerError("D.3c campaign summary has the wrong schema")
    if summary.get("worker_run_cap") != W or summary.get("llm_call_cap") != LLM_CALL_CAP:
        raise D3CRunnerError("D.3c campaign summary caps differ from W and the call cap")
    if not all(isinstance(entry, Mapping) and entry.get("schema") == O.LEDGER_SCHEMA for entry in ledger):
        raise D3CRunnerError("D.3c ledger entry schema is invalid")
    if not ledger or ledger[-1].get("decision") != "campaign_summary" or ledger[-1].get("summary") != summary:
        raise D3CRunnerError("D.3c ledger does not end in its exact campaign summary")
    if type(infra_attempts) is not int or infra_attempts < 1:
        raise D3CRunnerError("infra_attempts must be a positive integer")
    charged = _executed_run_ids(ledger)
    snapshotted = set(recorder.rows)
    if charged != snapshotted:
        missing = sorted(charged - snapshotted)
        extra = sorted(snapshotted - charged)
        raise RunnerStop(f"charged-run snapshot mismatch: missing={missing[:5]} extra={extra[:5]}")
    if len(charged) != summary["worker_runs"]:
        raise RunnerStop(f"charged-run count {len(charged)} differs from summary worker_runs "
                         f"{summary['worker_runs']}")
    start, final = recorder.finalize(ledger, summary)
    baseline = [entry for entry in ledger if entry.get("step") == 0 and entry.get("decision") == "baseline"]
    baseline_runs = _executed(baseline[0]) if baseline else 0
    if spec.baseline_policy == "counted_in_w" and baseline_runs != 1:
        raise D3CRunnerError("counted_in_w needs one executed baseline run")
    elapsed = {run_id: row.get("elapsed_seconds", 0.0) for run_id, row in recorder.rows.items()}
    worker_seconds = math.fsum(float(value) for value in elapsed.values())
    baseline_seconds = math.fsum(float(recorder.rows[run_id].get("elapsed_seconds", 0.0))
                                 for run_id, row in recorder.rows.items() if row.get("kind") == "baseline")
    derived = {"worker_seconds": worker_seconds, "baseline_worker_seconds": baseline_seconds,
               "proposer_gpu_seconds": 0.0, "sidecar_gpu_seconds": 0.0, "controller_seconds": 0.0,
               "wall_seconds": _number(wall_seconds, "wall_seconds") if wall_seconds is not None else 0.0}
    campaign = {
        "schema": O.CAMPAIGN_SCHEMA, "arm": arm, "node": node, "instance_seed": instance_seed,
        "gpu_model": spec.gpu_models[node], "infra_attempts": infra_attempts,
        "start_config_hash": start["code_state_sha256"], "final_config_hash": final["code_state_sha256"],
        "baseline_worker_runs": baseline_runs, "compute": _charges(charges, arm=arm, derived=derived),
        "summary": dict(summary), "ledger": [dict(entry) for entry in ledger],
        "metric_direction": spec.metric_directions[node],
        "verify_seed_policy": "none" if arm == "A0" else spec.verify_seed_policy,
        "verify_seeds": None, "verify_call_index": None,
    }
    if arm != "A0" and spec.verify_seed_policy == "fixed_pair":
        campaign["verify_seeds"] = spec.verify_seeds(instance_seed, 1)
        campaign["verify_call_index"] = spec.fixed_verify_call_index
    return campaign


def _check_worker_binding(spec: LaunchSpec, worker_admission: Mapping[str, Any] | None) -> dict[str, Any]:
    if worker_admission is None:
        raise RunnerStop("a worker-card admission is required before a campaign starts")
    record = require_worker_admitted(worker_admission)
    if record.get("host") != spec.worker["host"]:
        raise RunnerStop(f"worker admission host {record.get('host')!r} differs from {spec.worker['host']!r}")
    if record.get("gpu_uuid") != spec.worker["gpu_uuid"]:
        raise RunnerStop("worker admission GPU UUID differs from the launch's worker card")
    if int(record.get("required_mib", 0)) < spec.worker["required_mib"]:
        raise RunnerStop("worker admission reserved less memory than the launch declares")
    return record


def run_campaign(spec: LaunchSpec, arm: str, node: str, instance_seed: int, out_dir: str | Path, *,
                 campaign: Callable[..., Any], charges: Mapping[str, Any] | None = None,
                 infra_attempts: int = 1, worker_admission: Mapping[str, Any] | None = None,
                 prechecked: bool = False,
                 code_state_hasher: Callable[[str, Path], str] | None = None,
                 tree_copier: Callable[[Path, Path], tuple[str, dict[str, Any]]] = T.copy_tree) -> dict[str, Any]:
    """Run and seal one campaign in an absent directory (no resume).

    A production (``STAGE``) campaign needs ``code_state_hasher``; omitting it
    fails closed before the scene exists.
    """
    admission = _check_worker_binding(spec, worker_admission)
    if code_state_hasher is None and spec.stage in (STAGE, PRODUCTION_STAGE):
        raise D3CRunnerError("a production snapshot needs a code-state hasher; refusing a fail-open tree")
    if charges is not None and set(charges) & {"worker_seconds", "baseline_worker_seconds"}:
        raise D3CRunnerError("worker seconds are derived from the run records and cannot be overridden")
    if not prechecked:
        check_preconditions(spec)
    out = _safe_dir(out_dir)
    if out.exists() or out.is_symlink():
        raise RunnerStop(f"D.3c campaign directory exists; attempts never resume: {out}")
    if arm not in ARMS or node not in spec.nodes or instance_seed not in spec.instance_seeds[node]:
        raise D3CRunnerError("campaign is outside the declared launch roster")
    if spec.baseline_policy != "counted_in_w":
        raise RunnerStop("separate_shared_setup needs its reviewed harness adaptation")
    out.mkdir(parents=True, exist_ok=False)
    runs_root = out / "runs"
    recorder = SnapshotRecorder(out, runs_root, spec, arm, node, instance_seed,
                                code_state_hasher=code_state_hasher, tree_copier=tree_copier)
    started = time.monotonic()
    try:
        campaign(runs_root=runs_root, record_gate=recorder.record)
        ledger = _read_jsonl(runs_root / "campaign_ledger.jsonl")
        summary = _read_json(runs_root / "campaign_summary.json")
        record = build_campaign_record(spec, arm, node, instance_seed, ledger=ledger, summary=summary,
                                       recorder=recorder, charges=charges, infra_attempts=infra_attempts,
                                       wall_seconds=time.monotonic() - started)
        run = {"schema": RUN_SCHEMA, "stage": spec.stage, "launch_id": spec.launch_id, "attempt": spec.attempt,
               "arm": arm, "node": node, "instance_seed": instance_seed,
               "paper_commit": spec.paper_commit, "harness_commit": spec.harness_commit,
               "pins": dict(spec.pins), "campaign": campaign_id(spec, arm, node, instance_seed),
               "start_config_hash": record["start_config_hash"], "final_config_hash": record["final_config_hash"],
               "memory_mode": spec.memory_mode, "W": W, "llm_call_cap": LLM_CALL_CAP,
               "baseline_policy": spec.baseline_policy, "verify_seed_policy": record["verify_seed_policy"]}
        run["worker_admission"] = dict(admission)
        if spec.stage in (STAGE, PRODUCTION_STAGE):
            # C7 validates the production roster; the eight-campaign smoke block is
            # outside that roster and is checked structurally by this runner only.
            try:
                account = O._account_campaign(record, spec.baseline_policy)
                O._check_ended_on(account)
            except O.D3COutcomeError as exc:
                raise RunnerStop(f"C7 refuses the campaign before sealing: {exc}") from exc
        T.write_json_once(out / "run.json", run)
        T.write_json_once(out / "campaign.json", record)
        T.seal(out, sums_name=SEAL)
        return record
    except BaseException as exc:
        stop = {"schema": STOP_SCHEMA, "stage": spec.stage, "launch_id": spec.launch_id, "arm": arm,
                "node": node, "instance_seed": instance_seed, "error": f"{type(exc).__name__}: {exc}"[:2000],
                "ledger_present": (runs_root / "campaign_ledger.jsonl").is_file()}
        try:
            T.write_json_once(out / "STOP.json", stop)
            T.seal(out, sums_name=SEAL)
        except Exception:
            pass
        if isinstance(exc, (RunnerStop, D3CRunnerError)):
            raise
        raise RunnerStop(f"{type(exc).__name__}: {exc}") from exc


def run_launch(spec: LaunchSpec, out_root: str | Path, *,
               factory: Callable[[str, str, int], Callable[..., Any]],
               charges: Mapping[str, Any] | None = None, infra_attempts: int = 1,
               worker_admission: Mapping[str, Any] | None = None,
               code_state_hasher: Callable[[str, Path], str] | None = None,
               tree_copier: Callable[[Path, Path], tuple[str, dict[str, Any]]] = T.copy_tree) -> dict[str, Any]:
    """Run every declared campaign in roster order under one absent attempt root.

    A production (``STAGE``) launch needs ``code_state_hasher``; omitting it
    fails closed before the attempt root exists.
    """
    check_preconditions(spec)
    admission = _check_worker_binding(spec, worker_admission)
    if code_state_hasher is None and spec.stage in (STAGE, PRODUCTION_STAGE):
        raise D3CRunnerError("a production snapshot needs a code-state hasher; refusing a fail-open tree")
    if charges is not None and set(charges) & {"worker_seconds", "baseline_worker_seconds"}:
        raise D3CRunnerError("worker seconds are derived from the run records and cannot be overridden")
    root = _safe_dir(out_root)
    if root.exists() or root.is_symlink():
        raise RunnerStop(f"D.3c attempt root exists; attempts never resume: {root}")
    root.mkdir(parents=True, exist_ok=False)
    done: list[str] = []
    try:
        for arm in spec.arms:
            for node in spec.nodes:
                for seed in spec.instance_seeds[node]:
                    cid = campaign_id(spec, arm, node, seed)
                    target = root / arm / node / instance_id(spec, node, seed)
                    run_campaign(spec, arm, node, seed, target, campaign=factory(arm, node, seed),
                                 charges=charges, infra_attempts=infra_attempts,
                                 worker_admission=admission, prechecked=True,
                                 code_state_hasher=code_state_hasher, tree_copier=tree_copier)
                    done.append(cid)
    except BaseException as exc:
        stop = {"schema": STOP_SCHEMA, "stage": spec.stage, "launch_id": spec.launch_id,
                "campaigns_done": done, "error": f"{type(exc).__name__}: {exc}"[:2000]}
        try:
            T.write_json_once(root / "STOP.json", stop)
            T.seal(root, sums_name=SEAL)
        except Exception:
            pass
        if isinstance(exc, (RunnerStop, D3CRunnerError)):
            raise
        raise RunnerStop(f"{type(exc).__name__}: {exc}") from exc
    launch = {"schema": RUN_SCHEMA, "stage": spec.stage, "launch_id": spec.launch_id, "attempt": spec.attempt,
              "paper_commit": spec.paper_commit, "harness_commit": spec.harness_commit, "pins": dict(spec.pins),
              "campaigns": done, "baseline_policy": spec.baseline_policy,
              "verify_seed_policy": spec.verify_seed_policy, "W": W, "llm_call_cap": LLM_CALL_CAP}
    T.write_json_once(root / "launch.json", launch)
    T.seal(root, sums_name=SEAL)
    return launch


@dataclass(frozen=True)
class HarnessCampaign:
    """Call the accepted harness C1-C3 engine with exactly the C5 launch policy."""

    harness: Any
    launch: LaunchSpec
    node_spec: Any
    node_dir: Path
    manager: Any
    limits: Any
    controllers: Mapping[str, Any]
    keep_rules: Mapping[str, Any]
    unisolated_reason: str
    interpreter: str = "python3"
    runner_factory: Any = None
    max_infra_reruns: int | None = None
    stop_on_record: Callable[[Mapping[str, Any]], bool] | None = None

    def campaign(self, arm: str, node: str, instance_seed: int) -> Callable[..., Any]:
        if arm not in self.launch.arms:
            raise D3CRunnerError(f"unknown arm {arm!r}")
        raw = getattr(self.node_spec, "raw_sha256", None)
        if raw is not None and raw != self.launch.node_spec_sha256[node]:
            raise RunnerStop(f"node spec {node} sha256 differs from the launch pin")

        def run(*, runs_root: Path, record_gate: Callable[[Mapping[str, Any]], None]) -> Any:
            controller = None if arm == "A0" else self.controllers.get(arm)
            keep_rule = None if arm == "A0" else self.keep_rules.get(arm)
            if self.stop_on_record is not None:
                original_gate = record_gate
                def checked_gate(record: Mapping[str, Any]) -> None:
                    original_gate(record)
                    if self.stop_on_record(record):
                        raise RunnerStop("D.3c smoke stop condition observed after the charged run record")
                record_gate = checked_gate
            verify_seeds = None
            if arm != "A0" and self.launch.verify_seed_policy == "fixed_pair":
                assert self.launch.fixed_verify_call_index is not None
                verify_seeds = self.launch.verify_seeds(instance_seed, self.launch.fixed_verify_call_index)
            kwargs: dict[str, Any] = {
                "enable_v2_diff": True, "controller": controller, "keep_rule": keep_rule,
                "verify_seeds": verify_seeds, "worker_run_cap": self.launch.W,
                "llm_call_cap": self.launch.llm_call_cap, "execute_duplicates": arm == "A0",
                "record_gate": record_gate, "unisolated_reason": self.unisolated_reason,
                "interpreter": self.interpreter, "train_seed": instance_seed, "split_seed": instance_seed,
            }
            if (Path(self.node_dir) / "data").is_symlink():
                kwargs["data_manifest_sha256"] = self.launch.pins["dataset"]
            if arm != "A0" and self.launch.verify_seed_policy == "per_call":
                kwargs["verify_seed_provider"] = self.launch.verify_seeds
            if self.runner_factory is not None:
                kwargs["runner_factory"] = self.runner_factory
            if self.max_infra_reruns is not None:
                kwargs["max_infra_reruns"] = self.max_infra_reruns
            return self.harness.run_v2_diff_campaign(
                self.node_spec, self.node_dir, runs_root, self.manager, self.limits,
                self.launch.llm_call_cap, **kwargs)

        return run


def load_launch(path: str | Path) -> LaunchSpec:
    payload = _read_json(Path(path))
    return LaunchSpec.from_launch(payload)


__all__ = [
    "ARMS", "AUDIT_K", "BASELINE_POLICIES", "D3CRunnerError", "HarnessCampaign", "LAUNCH_SCHEMA",
    "LLM_CALL_CAP", "LaunchSpec", "PRODUCTION_STAGE", "RECOMMENDED_BASELINE_POLICY",
    "RECOMMENDED_VERIFY_SEED_POLICY", "RUNNABLE_VERIFY_SEED_POLICIES", "RUN_SCHEMA", "RunnerStop",
    "SNAPSHOT_SCHEMA", "SMOKE_REQUIRED_PINS", "SnapshotRecorder", "STOP_SCHEMA", "VERIFY_SEED_POLICIES",
    "W", "WORKER_CARD_SCHEMA",
    "WorkerCard", "admit_worker_card", "build_campaign_record", "campaign_id", "check_preconditions",
    "instance_id", "load_launch", "require_worker_admitted", "run_campaign", "run_launch", "sha256_json",
]
