"""Bound Paper C digits E2 development runner. The published launch note is mandatory."""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import socket
import subprocess
import sys
import time

from r1.c3 import audit, dataset, features
from r1.harness import harness_commit, import_harness

from . import e2_pilot as pilot
from .e2_route import file_identity_matches
from .guarded_first_accept import C1, HARNESS, metric, run_guarded
from .incumbent_audits import WORKER_THREAD_LIMITS

AUTHORIZATION = "docs/r1/authorizations/paperc_digits_e2_pilot_20261201.md"
AUTHORIZATION_ROW = "R1-PAPERC-E2-PILOT-LAUNCH"
REISSUE_AUTHORIZATION = "docs/r1/authorizations/paperc_digits_e2_pilot_reissue_20261202.md"
REISSUE_LAUNCH_ROW = "R1-PAPERC-E2-PILOT-REISSUE-LAUNCH"
REISSUE_PREPARATION_ROW = "R1-PAPERC-E2-REISSUE-A"
ORIGINAL_SPEC = "docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_SPEC_DRAFT_20261201.json"
ORIGINAL_SPEC_SHA256 = "4d484fc61835fb308b8e6fe5b184a8eeacb1c135cd5297922bb1dd3911c2deb4"
PRIOR_STOP = "docs/r1/reports/paperc_digits_e2_pilot_20261201/STOP_SUMMARY.json"
PRIOR_STOP_SHA256 = "bdda32445fc4f734236e4e3a2179fecd06292885340f33303b9cf156d68380d2"
REISSUE_ID = "20261201T1430Z-a02"
REISSUE_WINDOW = Path(f"/ceph/dwong/paperc_digits_e2_dispatch_{REISSUE_ID}/admission.json")
REISSUE_SCHEMA = "paperc_digits_e2_pilot/v2"
REISSUE_CAPS = {"manager_calls_total": 4387, "cpu_executions_total": 12516}
SAME_HOST_SCHEMA = "paperc_digits_e2_pilot/v3"
SAME_HOST_ID = "20261201T1430Z-a03"
SAME_HOST_WINDOW = Path(f"/ceph/dwong/paperc_digits_e2_dispatch_{SAME_HOST_ID}/admission.json")
SAME_HOST_CAPS = {"manager_calls_total": 4386, "cpu_executions_total": 12515}
SAME_HOST_AUTHORIZATION = "docs/r1/authorizations/paperc_digits_e2_pilot_a03_20261202.md"
SAME_HOST_PREPARATION_ROW = "R1-PAPERC-E2-A03-DEEPTHOUGHT2"
SAME_HOST_LAUNCH_ROW = "R1-PAPERC-E2-A03-LAUNCH"
SAME_HOST_ROUTE = "R1 deepthought2 local loopback"
A02_SPEC = "docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_REISSUE_A02_SPEC_20261202.json"
A02_SPEC_SHA256 = "a9329cb16fb3271ba09011bcbc448e638e43b05c82ba8ba497176287c682e3c2"
ROUTE_WATCH = "paperC/scripts/e2_route_watch.py"
ROUTE_MODULE = "paperC/src/paperc/e2_route.py"
REISSUE_SCHEMAS = (REISSUE_SCHEMA, SAME_HOST_SCHEMA)
ROUTE_HEARTBEAT_NS = 10_000_000_000
ROUTE_HOLD_NS = 20_000_000_000
ADMISSION_IDENTITY = ("compute_job_id", "server_pid", "server_process_started",
                      "watcher_pid", "watcher_start_ticks", "watcher_boot_id")
SAME_HOST_RUNTIME_FILES = ("gguf", "server")
SAME_HOST_ADMISSION_IDENTITY = (*ADMISSION_IDENTITY, "gguf_identity", "server_identity")
DESIGN = "paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md"
G2 = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
REGISTRY = "paperC/seeds/registry_v1.json"
REGISTRY_EXTENSION = "paperC/seeds/registry_e2_extension_v1.json"
RUNNER = "paperC/src/paperc/e2_pilot_run.py"
ANALYSIS = "paperC/src/paperc/e2_pilot.py"
CPU_HOST = "deepthought2"
LOCK = Path("/ceph/dwong/paperc_digits_e2/roster.lock")
MAX_CPU = sum((1, pilot.W, (1 + pilot.W) * pilot.K))


class WindowClosed(RuntimeError):
    """Paper B needs the slot or the live operator receipt disappeared."""


class ProtocolMismatch(ValueError):
    """The resource receipt confirms a change in a bound job or route pin."""


class BudgetExhausted(RuntimeError):
    """The next operation would exceed the signed attempt ceiling."""


class WorkerDispatchStop(BaseException):
    """Carry a guard failure past the harness's handler for worker exceptions."""

    def __init__(self, failure: Exception):
        self.failure = failure


class AttemptCharges:
    """Persist each reservation before dispatch, including on an incomplete root."""

    def __init__(self, path: Path, limits: dict):
        self.path = path
        self.limits = limits
        self.counts = dict.fromkeys(("manager_calls", "start_runs", "candidate_runs", "audit_runs"), 0)
        with path.open("xb"):
            pass

    @property
    def totals(self) -> dict:
        return {**self.counts, "cpu_executions": sum(self.counts[k] for k in (
                "start_runs", "candidate_runs", "audit_runs"))}

    def reserve(self, root: str, kind: str) -> None:
        cap = "manager_calls" if kind == "manager_calls" else "cpu_executions"
        totals = self.totals
        if totals[cap] >= self.limits[f"{cap}_total"]:
            raise BudgetExhausted(f"attempt {cap} ceiling exhausted")
        record = {"root": root, "operation": kind, "charge": totals[cap] + 1}
        # If the write itself fails, the invocation stops. Keep the uncertain
        # reservation in the final in-memory accounting as spent.
        self.counts[kind] += 1
        with self.path.open("ab") as handle:
            handle.write(pilot.canonical(record))
            handle.flush()
            os.fsync(handle.fileno())

    def reconcile(self, results: list[dict]) -> dict:
        totals = self.totals
        completed = {key: sum(root["charges"][key] for root in results) for key in totals}
        partial = {key: totals[key] - completed[key] for key in totals}
        return {"claimed": totals, "completed": completed, "outside_completed_roots": partial}


class RecoverableRoute:
    """Read one monotonic watcher generation throughout route holds and calls."""

    def __init__(self, read, *, monotonic_ns=time.monotonic_ns, sleep=time.sleep):
        self.read = read
        self.monotonic_ns = monotonic_ns
        self.sleep = sleep
        self.generation = -1
        self.hold_start = None

    def _checked(self) -> dict:
        receipt = self.read()
        heartbeat = receipt.get("checked_monotonic_ns")
        generation = receipt.get("route_generation")
        state = receipt.get("route_state")
        now = self.monotonic_ns()
        if type(heartbeat) is not int or not 0 <= now - heartbeat < ROUTE_HEARTBEAT_NS:
            raise WindowClosed("stale or invalid route watcher heartbeat")
        if type(generation) is not int or generation < 0 or generation < self.generation:
            raise WindowClosed("invalid or regressed route generation")
        if state not in ("ready", "hold"):
            raise WindowClosed("the watcher did not admit or hold this route")
        if self.hold_start is not None and now - self.hold_start >= ROUTE_HOLD_NS:
            raise WindowClosed("route recovery exceeded its 20-second window")
        if state == "hold":
            started = receipt.get("route_hold_started_monotonic_ns")
            if type(started) is not int or not 0 <= heartbeat - started or now - started >= ROUTE_HOLD_NS:
                raise WindowClosed("invalid or expired route hold")
            if ((self.hold_start is not None and
                 (generation != self.generation or started != self.hold_start)) or
                    (self.hold_start is None and generation == self.generation)):
                raise WindowClosed("route hold did not preserve its generation and deadline")
            self.hold_start = started
        else:
            if self.hold_start is not None and generation != self.generation:
                raise WindowClosed("route recovered under a different generation")
            self.hold_start = None
        self.generation = generation
        return receipt

    def ready(self) -> dict:
        receipt = self._checked()
        while receipt["route_state"] == "hold":
            self.sleep(0.1)
            receipt = self._checked()
        return receipt

    def check_reply(self, generation: int) -> None:
        receipt = self._checked()
        if receipt["route_state"] != "ready" or receipt["route_generation"] != generation:
            raise WindowClosed("manager exchange crossed a route interruption")


def transport_lost(exc: Exception) -> bool:
    from autoresearch.llm.transport_retry import classify_transport_error

    if classify_transport_error(exc):
        return True
    seen = set()
    pending = [exc]
    while pending:
        current = pending.pop()
        if current is None or id(current) in seen:
            continue
        seen.add(id(current))
        if isinstance(current, TimeoutError) or any(
                "Timeout" in cls.__name__ or cls.__name__ in ("APIConnectionError", "TransportError")
                for cls in type(current).__mro__):
            return True
        pending.extend((current.__cause__, current.__context__))
    return False


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git(paper: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(paper), *args], timeout=30)


def write_json(path: Path, value: dict) -> None:
    with path.open("xb") as handle:
        handle.write(pilot.canonical(value))


def check_same_host_proposer(proposer: dict, original: dict) -> None:
    placement = {"account", "gguf_path", "gpu_uuid", "hardware", "host", "lease_path", "route",
                 "server_path", "server_sha256", "server_libraries_sha256"}
    if ({key: value for key, value in proposer.items() if key not in placement}
            != {key: value for key, value in original.items() if key not in placement}):
        raise ValueError("a03 changes a fixed proposer setting")
    if (proposer["host"] != CPU_HOST or proposer["hardware"] != "NVIDIA L40S"
            or proposer["route"] != SAME_HOST_ROUTE or not proposer["account"]
            or any(not isinstance(proposer.get(key), str) or not Path(proposer[key]).is_absolute()
                   for key in ("lease_path", "gguf_path", "server_path"))
            or not re.fullmatch(r"GPU-[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}",
                                proposer["gpu_uuid"])
            or any(not re.fullmatch(r"[a-f0-9]{64}", proposer[key])
                   for key in ("server_sha256", "server_libraries_sha256"))):
        raise ValueError("a03 requires a bound same-host L40S proposer and lease")


def bind(paper: Path, raw: bytes) -> tuple[dict, str, dict]:
    """Bind the clean executable checkout and declared inputs, even for an unsigned probe."""
    if Path(__file__).resolve().parents[3] != paper or Path(audit.__file__).resolve().parents[2] != paper:
        raise ValueError("load the Paper C runner and audit code from the same pinned checkout")
    spec = json.loads(raw)
    head = git(paper, "rev-parse", "HEAD").decode().strip()
    schema = spec.get("schema")
    reissue = schema in REISSUE_SCHEMAS
    same_host = schema == SAME_HOST_SCHEMA
    if schema not in ("paperc_digits_e2_pilot/v1", *REISSUE_SCHEMAS) or spec.get("paper_commit") != head:
        raise ValueError("spec does not bind this pilot checkout")
    if git(paper, "status", "--porcelain"):
        raise ValueError("pilot checkout has local modifications")
    if socket.gethostname().split(".")[0] != CPU_HOST or spec["cpu"]["host"] != CPU_HOST:
        raise ValueError("the reviewed route uses deepthought2")
    expected_artifacts = {DESIGN, G2, C1, REGISTRY, REGISTRY_EXTENSION, RUNNER, ANALYSIS}
    if reissue:
        expected_artifacts.update((ORIGINAL_SPEC, PRIOR_STOP))
        attempt = SAME_HOST_ID if same_host else REISSUE_ID
        if (spec["attempt_id"] != attempt or spec["artifacts"].get(PRIOR_STOP) != PRIOR_STOP_SHA256
                or spec["artifacts"].get(ORIGINAL_SPEC) != ORIGINAL_SPEC_SHA256):
            raise ValueError(f"reissue must bind the fresh {attempt[-3:]} and the reviewed a01 STOP and spec")
    if same_host:
        expected_artifacts.update((A02_SPEC, ROUTE_WATCH, ROUTE_MODULE))
        if spec["artifacts"].get(A02_SPEC) != A02_SPEC_SHA256:
            raise ValueError("a03 must bind the signed a02 spec")
    if spec["artifacts"].keys() != expected_artifacts:
        raise ValueError("pilot input pins are incomplete")
    for path, want in spec["artifacts"].items():
        if digest((paper / path).read_bytes()) != want:
            raise ValueError(f"executable bytes changed at {path}")
    limits = {"roots": len(pilot.ROOTS), "manager_calls_per_root": pilot.N,
              "candidate_runs_per_root": pilot.W, "start_runs_per_root": 1,
              "audit_seeds_per_configuration": pilot.K,
              "manager_calls_total": len(pilot.ROOTS) * pilot.N,
              "cpu_executions_total": len(pilot.ROOTS) * MAX_CPU}
    if reissue:
        limits.update(SAME_HOST_CAPS if same_host else REISSUE_CAPS)
        original = json.loads((paper / ORIGINAL_SPEC).read_bytes())
        fixed = ("cpu", "expected_worker", "harness_commit", "starting_config_sha256", "manifest_sha256")
        if same_host:
            check_same_host_proposer(spec["proposer"], original["proposer"])
        else:
            fixed += ("proposer",)
        if any(original[key] != spec[key] for key in fixed) or any(
                spec["artifacts"][key] != original["artifacts"][key]
                for key in (DESIGN, G2, C1, REGISTRY, REGISTRY_EXTENSION, ANALYSIS)):
            raise ValueError("reissue changes a fixed a01 design or runtime binding")
    if spec["limits"] != limits:
        raise ValueError("spec does not declare the stage-approved resource ceilings")
    registry = pilot.extend_registry((paper / REGISTRY).read_bytes(), (paper / REGISTRY_EXTENSION).read_bytes())
    roster = pilot.manifest(registry)
    if digest(pilot.canonical(roster)) != spec["manifest_sha256"]:
        raise ValueError("seed expansion differs from the reviewed manifest")
    return spec, head, roster


def authorize(paper: Path, raw: bytes, spec: dict, head: str) -> str:
    """Verify one remotely published snapshot for all launch authority."""
    published = audit._published_bytes_ref(paper)

    def published_bytes(path):
        return git(paper, "show", f"{published}:{path}")

    if spec["schema"] == SAME_HOST_SCHEMA:
        authorization, row_id, task = SAME_HOST_AUTHORIZATION, SAME_HOST_LAUNCH_ROW, "local/20261202-07"
        preparation_row, attempt = SAME_HOST_PREPARATION_ROW, SAME_HOST_ID
    elif spec["schema"] == REISSUE_SCHEMA:
        authorization, row_id, task = REISSUE_AUTHORIZATION, REISSUE_LAUNCH_ROW, "local/20261202-02"
        preparation_row, attempt = REISSUE_PREPARATION_ROW, REISSUE_ID
    else:
        authorization, row_id, task = AUTHORIZATION, AUTHORIZATION_ROW, "local/20261201-04"
        preparation_row, attempt = None, None
    text = published_bytes(authorization)
    note = audit._key_block(text.decode())
    spec_path = note.get("spec_path", "")
    if (note.get("approved") != "true" or not note.get("signed_by") or note.get("signed_by") == "pending"
            or note.get("paper_commit") != head or note.get("task") != task
            or (attempt and note.get("attempt_id") != attempt)
            or note.get("spec_sha256") != digest(raw) or note.get("stage") != "paperc_digits_e2_relevance_pilot"
            or not re.fullmatch(r"docs/r1/proposals/[A-Z0-9_]+\.json", spec_path)
            or published_bytes(spec_path) != raw):
        raise ValueError("published authorization does not bind this exact pilot checkout and spec")
    plan_lines = published_bytes("docs/r1/PLAN.md").decode().splitlines()
    if not any(line.startswith(f"| {row_id} |") and digest(text) in line for line in plan_lines):
        raise ValueError("the separately signed pilot launch row is missing")
    if preparation_row and not any(line.startswith(f"| {preparation_row} |") for line in plan_lines):
        raise ValueError("the author decision for preparing the reissue is missing")
    review_path = note.get("review_path", "")
    if not re.fullmatch(r"docs/r1/reviews/[A-Z0-9_]+\.md", review_path):
        raise ValueError("the pilot authorization must name its independent review")
    review = published_bytes(review_path)
    binding_lines = {f"Code-Commit: {head}", f"Spec-SHA256: {digest(raw)}", "Verdict: ACCEPTED"}
    if digest(review) != note.get("review_sha256") or not binding_lines <= set(review.decode().splitlines()):
        raise ValueError("the independent review does not accept the code and spec")
    if attempt:
        preflight_path = note.get("preflight_path", "")
        if not re.fullmatch(r"docs/r1/reports/[A-Za-z0-9_]+/[A-Z0-9_]+\.md", preflight_path):
            raise ValueError("the reissue must name its accepted bound-route preflight")
        preflight = published_bytes(preflight_path)
        preflight_lines = binding_lines | {f"Attempt-ID: {attempt}"}
        if (digest(preflight) != note.get("preflight_sha256")
                or not preflight_lines <= set(preflight.decode().splitlines())):
            raise ValueError("the preflight does not accept this exact route, code and spec")
    git(paper, "merge-base", "--is-ancestor", head, published)
    for path, want in spec["artifacts"].items():
        if digest(published_bytes(path)) != want:
            raise ValueError(f"published bytes changed at {path}")
    return digest(text)


def paths(attempt: str) -> tuple[Path, Path, Path]:
    if not re.fullmatch(r"\d{8}T\d{4}Z-a\d{2}", attempt):
        raise ValueError("expected a fresh explicit attempt identifier")
    return (Path("/ceph/dwong/paperc_digits_e2") / attempt,
            Path("/tmp") / f"paperc_digits_e2_{attempt}",
            Path("/ceph/srv/dwong/paperb/paperc_digits_e2") / attempt)


def check_watcher(window: dict) -> None:
    pid = window.get("watcher_pid")
    if type(pid) is not int or pid <= 1:
        raise WindowClosed("missing live Compute resource watcher")
    proc = Path("/proc") / str(pid)
    try:
        # Linux proc(5): field 22 is the process start time. Parse after comm,
        # since the parenthesized process name may itself contain spaces.
        def stat_fields():
            return (proc / "stat").read_text().rsplit(")", 1)[1].split()

        state, *fields = stat_fields()
        started = int(fields[18])
        owner = proc.stat().st_uid
        boot_id = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except (OSError, ValueError, IndexError) as exc:
        raise WindowClosed("Compute resource watcher disappeared") from exc
    if (state in ("X", "Z", "T", "t") or owner != os.getuid() or
            started != window.get("watcher_start_ticks") or boot_id != window.get("watcher_boot_id")):
        raise WindowClosed("stale or inactive Compute resource watcher")


def runtime_guard(spec: dict, receipt: Path) -> dict:
    from autoresearch.llm.providers import llamacpp_cache_prompt

    cpu, proposer = spec["cpu"], spec["proposer"]
    affinity = set(os.sched_getaffinity(0))
    if (len(affinity) != cpu["affinity_size"] or not 11 <= len(affinity) < 64 or cpu["workers"] != 1
            or os.getloadavg()[0] > cpu["load_ceiling"]):
        raise WindowClosed("deepthought2 affinity, reserve or load ceiling failed")
    if (sys.executable != spec["expected_worker"]["worker_python"] or
            any(os.environ.get(key) != value for key, value in WORKER_THREAD_LIMITS.items()) or
            shutil.which("python3") != spec["expected_worker"]["worker_python"]):
        raise ValueError("Python runtime or one-thread caps differ from the binding")
    if os.environ.get("LLAMACPP_BASE_URL") != proposer["base_url"] or llamacpp_cache_prompt():
        raise ValueError("wrong loopback proposer endpoint or cache_prompt must be false")
    try:
        window = json.loads(receipt.read_bytes())
    except (OSError, ValueError) as exc:
        raise WindowClosed("the Compute admission receipt is unavailable") from exc
    expected = {"attempt_id": spec["attempt_id"], "cpu_host": CPU_HOST, "paper_b_clear": True,
                "affinity": sorted(affinity), "proposer_host": proposer["host"], "route": proposer["route"],
                "proposer_account": proposer["account"], "remote_port": proposer["remote_port"],
                "gpu_uuid": proposer["gpu_uuid"], "lease_path": proposer["lease_path"],
                "gguf_sha256": proposer["gguf_sha256"], "server_sha256": proposer["server_sha256"],
                "base_url": proposer["base_url"], "server_settings": proposer["server_settings"],
                "server_libraries_sha256": proposer["server_libraries_sha256"]}
    same_host = spec.get("schema") == SAME_HOST_SCHEMA
    if same_host:
        if window.get("server_host") != os.uname().nodename or "supervisor_state_path" in window:
            raise ProtocolMismatch("a03 requires the local proposer and watcher on this host")
    if spec.get("schema") in REISSUE_SCHEMAS:
        mismatches = [key for key, value in expected.items()
                      if key not in ("paper_b_clear", "affinity") and key in window and window[key] != value]
        if mismatches:
            raise ProtocolMismatch("the reissue admission receipt changed " + ", ".join(sorted(mismatches)))
        if window.get("route_state") == "revoked" or window.get("paper_b_clear") is False:
            if window.get("revocation_kind") == "protocol":
                raise ProtocolMismatch("the watcher confirmed a bound identity or pin changed")
            raise WindowClosed("the watcher revoked this resource window")
        if "revocation_kind" in window:
            raise WindowClosed("the watcher receipt carries inconsistent revocation state")
    if (any(window.get(k) != v for k, v in expected.items()) or
            type(window.get("server_pid")) is not int or window["server_pid"] <= 1 or
            not window.get("server_process_started") or not window.get("compute_job_id")
            or not window.get("checked_utc")):
        raise WindowClosed("Compute has not admitted this Paper B-safe resource window")
    if same_host:
        for name in SAME_HOST_RUNTIME_FILES:
            path = proposer[f"{name}_path"]
            identity = window.get(f"{name}_identity")
            if (window.get(f"{name}_path") != path or not isinstance(identity, dict)
                    or set(identity) != {"size", "mtime_ns", "inode"}
                    or any(type(value) is not int or value <= 0 for value in identity.values())
                    or not file_identity_matches(path, identity)):
                raise ProtocolMismatch(f"a03 requires the pinned {name} file identity")
    check_watcher(window)
    return window


def measure(scratch: Path, out: Path, config: dict, seeds: list, worker: dict, window) -> list:
    rows = []
    journal = out / f"audit-{features.files_hash(config)}-{seeds[0]}.jsonl"
    for seed in seeds:
        window()
        result = audit.run_config(pilot.NODE, config, [seed], str(scratch), stop_on_failure=True,
                                  stop_on_invalid=True, preserve_node_outputs=True, journal=str(journal),
                                  journal_identity={"expected_worker": worker, "config": features.files_hash(config)})
        if len(result) != 1 or result[0]["seed"] != seed or not result[0]["success"] or result[0]["changed_files"]:
            raise ValueError("invalid or incomplete fresh-joint-seed audit")
        rows.append(metric(result[0]["metric"], "validation"))
    return rows


def run_root(paper, node, source, root, spec, out, scratch, window, *,
             route: RecoverableRoute | None = None, charges_log: AttemptCharges | None = None) -> dict:
    from autoresearch.control_plane.action_versions import ActionVersions, KEEP_RULE_BAYES, KeepPrior
    from autoresearch.control_plane.budget import ComputeBudget
    from autoresearch.control_plane.campaign import run_real_campaign
    from autoresearch.manager.langgraph_manager import manager_seed
    from autoresearch.memory.event_store import CampaignEventStore
    from autoresearch.worker.local_worker import LocalWorker
    from autoresearch.worker.seeds import seed_environment
    from r1.headroom.e1b_collect import make_manager

    seed, campaign = root["instance_seed"], root["campaign_id"]
    keys = root["proposer_seeds_by_trial_and_revision"]
    if any([manager_seed(campaign, i, 0, j) for j in range(len(values))] != values
           for i, values in enumerate(keys, 1)):
        raise ValueError("seed manifest differs from the pinned harness implementation")
    out.mkdir()
    scratch.mkdir()
    worker_spec = spec["expected_worker"]
    write_json(out / "worker_runtime.json", audit.worker_runtime(
        worker_spec, node.run_command, seed_environment(seed, seed)))
    start_files = {name: (source / name).read_text() for name in node.editable_paths}
    if digest(pilot.canonical(start_files)) != spec["starting_config_sha256"]:
        raise ValueError("the pinned digits starting configuration differs")
    write_json(out / "starting_config.json", start_files)
    work = scratch / "node"
    shutil.copytree(source, work, ignore=shutil.ignore_patterns(".autoresearch_artifacts", "__pycache__"))
    def dispatch(kind):
        admission = window()
        if charges_log is None:
            return admission
        charges_log.reserve(campaign, kind)
        # A hold or revocation can arrive while the durable write is in flight.
        # Recheck at the dispatch boundary and retain the reservation if refused.
        return window()

    class BudgetedWorker(LocalWorker):
        def run_trial(self, *args, **kwargs):
            try:
                dispatch("candidate_runs")
            except Exception as exc:
                # The harness converts normal run_trial exceptions into worker outcomes.
                raise WorkerDispatchStop(exc) from exc
            return super().run_trial(*args, **kwargs)

    worker_type = BudgetedWorker if charges_log is not None else LocalWorker
    worker = worker_type(node_root=work, artifact_dir=scratch / "worker", timeout_seconds=600,
                         train_seed=seed, split_seed=seed)
    policy = pilot.prior((paper / G2).read_bytes())
    prior = KeepPrior(policy["mu"], policy["tau"], policy["sigma_cmp"], source=policy["sha256"])
    ledger, events = out / "ledger.jsonl", out / "events.jsonl"
    proposer = spec["proposer"]
    manager = make_manager(pilot.NODE, seed, 0, {"kind": "langgraph", "model": proposer["model"],
        "temperature": proposer["temperature"], "proposal_schema": proposer["proposal_schema"],
        "transport_max_attempts": 1})
    used_calls = 0

    class WindowedManager:
        deterministic = False
        schema_version = manager.schema_version

        def propose_next_trial(self, status, memory_context, node_spec, *,
                               revision_feedback=None, revision_attempt=None):
            nonlocal used_calls
            if used_calls >= pilot.N:
                raise ValueError("per-root manager ceiling exhausted")
            admission = dispatch("manager_calls")
            used_calls += 1
            try:
                proposal = manager.propose_next_trial(status, memory_context, node_spec,
                                                      revision_feedback=revision_feedback,
                                                      revision_attempt=revision_attempt)
            except Exception as exc:
                if route is not None and transport_lost(exc):
                    raise WindowClosed("manager transport failed after dispatch") from exc
                raise
            if route is not None:
                route.check_reply(admission["route_generation"])
            return proposal

    def check_worker_window(ctx):
        if ctx.epoch == "E1":
            window()

    try:
        start, _ = run_guarded(
            measure_start=lambda: measure(scratch, out, start_files, [seed], worker_spec,
                                          lambda: dispatch("start_runs"))[0],
            run_campaign=run_real_campaign, node_spec=node, campaign_id=campaign,
            worker=worker, budget=pilot.TRIAL_CAP, records_path=ledger,
            manager_mode="langgraph_manager", memory_mode="append_only_summary",
            proposal_backend=WindowedManager(), event_store=CampaignEventStore(events),
            compute_budget=ComputeBudget(max_worker_runs=pilot.W, max_llm_calls=pilot.N),
            snapshot_hook=check_worker_window if charges_log is None else None, log_default_decisions=True,
            action_versions=ActionVersions.new_campaign(keep_rule=KEEP_RULE_BAYES), keep_prior=prior)
    except WorkerDispatchStop as exc:
        raise exc.failure from None
    rows = features.read_jsonl(ledger)
    decisions, charges = pilot.extract(rows, features.read_jsonl(events), start, policy, root)
    if charges["manager_calls"] != used_calls:
        raise ValueError("manager event charges do not match the pre-call guard")
    write_json(out / "decisions.json", {"records": decisions, "charges": charges})
    audited, edges = {}, []
    current = start_files
    remaining_cpu = MAX_CPU - 1 - charges["candidate_runs"]
    audit_keys = root["audit_joint_seeds"]

    def fresh(config):
        nonlocal remaining_cpu
        key = features.files_hash(config)
        if key not in audited:
            if remaining_cpu < len(audit_keys) or len(audited) >= 1 + pilot.W:
                raise ValueError("per-root fresh audit ceiling exhausted")
            remaining_cpu -= len(audit_keys)
            audited[key] = measure(scratch, out, config, audit_keys, worker_spec,
                                   lambda: dispatch("audit_runs"))
        return audited[key]

    previous = fresh(start_files)
    for row, decision in zip(rows, decisions, strict=True):
        if decision["decision"] == "kept":
            before = features.files_hash(current)
            current = features.apply_edit(current, features._row_edit(row))
            candidate = fresh(current)
            edges.append({"trial": decision["trial"], "incumbent": before,
                          "candidate": features.files_hash(current), **audit.paired(candidate, previous)})
            previous = candidate
    if {name: (work / name).read_text() for name in node.editable_paths} != current:
        raise ValueError("retained edit replay differs from terminal workspace")
    write_json(out / "terminal_config.json", current)
    charges.update(start_runs=1, audit_runs=len(audited) * pilot.K,
                   cpu_executions=MAX_CPU - remaining_cpu)
    result = {"node": pilot.NODE, "seed": seed, "start_config": spec["starting_config_sha256"],
              "sigma_d": dataset.noise_table(paper / C1)[pilot.NODE]["sigma_node"],
              "charges": charges, "trials": decisions, "kept": edges}
    write_json(out / "result.json", result)
    return result


def seal(out: Path, target: Path) -> None:
    """Copy the output tree once and write the seal receipt last."""
    files = sorted(out.rglob("*"))
    if any(p.is_symlink() or not (p.is_file() or p.is_dir()) for p in files):
        raise ValueError("the pilot output contains a non-regular entry")
    shutil.copytree(out, target)
    checksums = {}
    for src in files:
        if src.is_file():
            rel = src.relative_to(out)
            actual = digest(src.read_bytes())
            if digest((target / rel).read_bytes()) != actual:
                raise ValueError(f"seal copy failed for {rel}")
            checksums[str(rel)] = actual
    write_json(target / "SEAL_RECEIPT.json", {"sha256": checksums})


def run(paper: Path, raw: bytes, window_path: Path, *, preflight=False) -> dict | None:
    spec, head, roster = bind(paper, raw)
    authorization_sha = None if preflight else authorize(paper, raw, spec, head)
    schema = spec.get("schema")
    reissue = schema in REISSUE_SCHEMAS
    out, scratch, target = paths(spec["attempt_id"])
    window_path = window_path.resolve(strict=True)
    bound_window = SAME_HOST_WINDOW if schema == SAME_HOST_SCHEMA else REISSUE_WINDOW
    if reissue and window_path != bound_window:
        raise ValueError("the reissue admission receipt must use its bound path")
    for path in (out, scratch, target):
        if path.parent.resolve(strict=True) != path.parent or path.exists() or path.is_symlink():
            raise ValueError(f"unused canonical run root required: {path}")
        if window_path.is_relative_to(path):
            raise ValueError("the operator receipt must live outside attempt trees")
    if (spec["harness_commit"] != HARNESS or spec["proposer"]["thinking"] is not False
            or spec["proposer"]["model"] != "llamacpp/gemma4_31b"
            or spec["proposer"]["proposal_schema"] != "manager_proposal/v1"):
        raise ValueError("wrong pilot harness or proposer binding")
    harness = import_harness()
    pin = harness_commit(harness)
    if (pin["commit"] != HARNESS or pin["dirty"] or git(harness, "status", "--porcelain")
            or git(harness, "ls-files", "--others", "--ignored", "--exclude-standard", "--",
                   "src", "nodes/digits_mlp", "configs/nodes")):
        raise ValueError("pilot requires the clean reviewed harness with no injected runtime files")
    from autoresearch.nodes.registry import load_registered_node
    from autoresearch.worker.seeds import seed_environment

    node = load_registered_node(pilot.NODE, repo_root=harness)
    source = harness / "nodes" / pilot.NODE
    if node.metric_name != "val_score" or node.metric_direction != "maximize":
        raise ValueError("digits validation metric differs from the pilot design")

    yielding = False
    admitted = None
    admission_keys = SAME_HOST_ADMISSION_IDENTITY if schema == SAME_HOST_SCHEMA else ADMISSION_IDENTITY

    def request_yield(signum, frame):
        nonlocal yielding
        yielding = True

    def read_window():
        nonlocal admitted
        if yielding:
            raise WindowClosed("Compute requested the resource window close")
        receipt = runtime_guard(spec, window_path)
        if admitted is None:
            admitted = receipt
        elif any(receipt[k] != admitted[k] for k in admission_keys):
            error = ProtocolMismatch if reissue else WindowClosed
            raise error("the admitted Compute job, proposer or watcher changed")
        return receipt

    route = RecoverableRoute(read_window) if reissue else None
    window = route.ready if route is not None else read_window
    if preflight:
        receipt = window()
        seed = pilot.ROOTS.start
        worker = audit.worker_runtime(spec["expected_worker"], node.run_command,
                                      seed_environment(seed, seed))
        starting = {p: (source / p).read_text() for p in node.editable_paths}
        if digest(pilot.canonical(starting)) != spec["starting_config_sha256"]:
            raise ValueError("the pinned digits starting configuration differs")
        return {"spec_sha256": digest(raw), "code_commit": head, "worker_runtime": worker,
                "admission": receipt, "manifest_sha256": spec["manifest_sha256"]}

    with LOCK.open("a") as lockfile:
        fcntl.flock(lockfile, fcntl.LOCK_EX | fcntl.LOCK_NB)
        admitted = window()
        if target.exists() or target.is_symlink():
            raise FileExistsError(target)
        # mkdir is a permanent claim on the whole fixed roster. A stopped
        # invocation cannot reset the counters or re-use its signed paths.
        out.mkdir()
        previous_handler = signal.signal(signal.SIGTERM, request_yield)
        results = []
        charges_log = None
        try:
            if reissue:
                charges_log = AttemptCharges(out / "charges.jsonl", spec["limits"])
            scratch.mkdir()
            (out / "spec.json").write_bytes(raw)
            write_json(out / "authorization.json", {"sha256": authorization_sha})
            write_json(out / "manifest.json", roster)
            write_json(out / "admission.json", admitted)
            for root in roster["roots"]:
                ident = root["campaign_id"]
                if reissue:
                    window()
                    result = run_root(paper, node, source, root, spec, out / ident, scratch / ident,
                                      window, route=route, charges_log=charges_log)
                else:
                    result = run_root(paper, node, source, root, spec, out / ident, scratch / ident, window)
                results.append(result)
            if charges_log is not None:
                accounting = charges_log.reconcile(results)
                if any(accounting["outside_completed_roots"].values()):
                    raise ValueError("attempt charge journal disagrees with completed roots")
                write_json(out / "charge_accounting.json", accounting)
            write_json(out / "summary.json", pilot.summarize(results))
        except BaseException as exc:
            stopped = {"class": type(exc).__name__, "message": str(exc),
                "scratch": str(scratch), "disposition": "relevance unevaluated",
                "completed_roots": [r["seed"] for r in results], "planned_roots": len(roster["roots"]),
                "started_roots": sorted(p.name for p in out.glob("pc-digits-e2-*") if p.is_dir())}
            if charges_log is not None:
                stopped["charge_accounting"] = charges_log.reconcile(results)
                stopped["charges_journal_sha256"] = digest(charges_log.path.read_bytes())
                completed = set(stopped["completed_roots"])
                started = set(stopped["started_roots"])
                stopped["root_coverage"] = {
                    str(root["instance_seed"]): (
                        "complete" if root["instance_seed"] in completed else
                        "partial" if root["campaign_id"] in started else "not_started")
                    for root in roster["roots"]
                }
            write_json(out / "STOP.json", stopped)
            raise
        finally:
            signal.signal(signal.SIGTERM, previous_handler)
            seal(out, target)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--paper", type=Path, required=True)
    cli.add_argument("--spec", type=Path, required=True)
    cli.add_argument("--window", type=Path, required=True)
    cli.add_argument("--preflight", action="store_true", help="verify draft or signed runtime bindings without creating a run")
    args = cli.parse_args(argv)
    record = run(args.paper.resolve(strict=True), args.spec.read_bytes(), args.window, preflight=args.preflight)
    if record is not None:
        print(json.dumps(record, sort_keys=True))


if __name__ == "__main__":
    main()
