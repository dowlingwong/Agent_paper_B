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

from r1.c3 import audit, dataset, features
from r1.harness import harness_commit, import_harness

from . import e2_pilot as pilot
from .guarded_first_accept import C1, HARNESS, metric, run_guarded
from .incumbent_audits import WORKER_THREAD_LIMITS

AUTHORIZATION = "docs/r1/authorizations/paperc_digits_e2_pilot_20261201.md"
AUTHORIZATION_ROW = "R1-PAPERC-E2-PILOT-LAUNCH"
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


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git(paper: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(paper), *args], timeout=30)


def write_json(path: Path, value: dict) -> None:
    with path.open("xb") as handle:
        handle.write(pilot.canonical(value))


def bind(paper: Path, raw: bytes) -> tuple[dict, str, dict]:
    """Bind the clean executable checkout and declared inputs, even for an unsigned probe."""
    if Path(__file__).resolve().parents[3] != paper or Path(audit.__file__).resolve().parents[2] != paper:
        raise ValueError("load the Paper C runner and audit code from the same pinned checkout")
    spec = json.loads(raw)
    head = git(paper, "rev-parse", "HEAD").decode().strip()
    if spec.get("schema") != "paperc_digits_e2_pilot/v1" or spec.get("paper_commit") != head:
        raise ValueError("spec does not bind this pilot checkout")
    if git(paper, "status", "--porcelain"):
        raise ValueError("pilot checkout has local modifications")
    if socket.gethostname().split(".")[0] != CPU_HOST or spec["cpu"]["host"] != CPU_HOST:
        raise ValueError("the reviewed route uses deepthought2")
    if spec["artifacts"].keys() != {DESIGN, G2, C1, REGISTRY, REGISTRY_EXTENSION, RUNNER, ANALYSIS}:
        raise ValueError("pilot input pins are incomplete")
    for path, want in spec["artifacts"].items():
        if digest((paper / path).read_bytes()) != want:
            raise ValueError(f"executable bytes changed at {path}")
    if spec["limits"] != {"roots": len(pilot.ROOTS), "manager_calls_per_root": pilot.N,
                          "candidate_runs_per_root": pilot.W, "start_runs_per_root": 1,
                          "audit_seeds_per_configuration": pilot.K,
                          "manager_calls_total": len(pilot.ROOTS) * pilot.N,
                          "cpu_executions_total": len(pilot.ROOTS) * MAX_CPU}:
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

    text = published_bytes(AUTHORIZATION)
    note = audit._key_block(text.decode())
    spec_path = note.get("spec_path", "")
    if (note.get("approved") != "true" or not note.get("signed_by") or note.get("signed_by") == "pending"
            or note.get("paper_commit") != head or note.get("task") != "local/20261201-04"
            or note.get("spec_sha256") != digest(raw) or note.get("stage") != "paperc_digits_e2_relevance_pilot"
            or not re.fullmatch(r"docs/r1/proposals/[A-Z0-9_]+\.json", spec_path)
            or published_bytes(spec_path) != raw):
        raise ValueError("published authorization does not bind this exact pilot checkout and spec")
    if not any(line.startswith(f"| {AUTHORIZATION_ROW} |") and digest(text) in line
               for line in published_bytes("docs/r1/PLAN.md").decode().splitlines()):
        raise ValueError("the separately signed pilot launch row is missing")
    review_path = note.get("review_path", "")
    if not re.fullmatch(r"docs/r1/reviews/[A-Z0-9_]+\.md", review_path):
        raise ValueError("the pilot authorization must name its independent review")
    review = published_bytes(review_path)
    if (digest(review) != note.get("review_sha256") or
            not {f"Code-Commit: {head}", f"Spec-SHA256: {digest(raw)}", "Verdict: ACCEPTED"}
            <= set(review.decode().splitlines())):
        raise ValueError("the independent review does not accept the code and spec")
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
    if (any(window.get(k) != v for k, v in expected.items()) or
            type(window.get("server_pid")) is not int or window["server_pid"] <= 1 or
            not window.get("server_process_started") or not window.get("compute_job_id")
            or not window.get("checked_utc")):
        raise WindowClosed("Compute has not admitted this Paper B-safe resource window")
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


def run_root(paper, node, source, root, spec, out, scratch, window) -> dict:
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
    worker = LocalWorker(node_root=work, artifact_dir=scratch / "worker", timeout_seconds=600,
                         train_seed=seed, split_seed=seed)
    policy = pilot.prior((paper / G2).read_bytes())
    prior = KeepPrior(policy["mu"], policy["tau"], policy["sigma_cmp"], source=policy["sha256"])
    ledger, events = out / "ledger.jsonl", out / "events.jsonl"
    proposer = spec["proposer"]
    manager = make_manager(pilot.NODE, seed, 0, {"kind": "langgraph", "model": proposer["model"],
        "temperature": proposer["temperature"], "proposal_schema": proposer["proposal_schema"]})
    used_calls = 0

    class WindowedManager:
        deterministic = False
        schema_version = manager.schema_version

        def propose_next_trial(self, status, memory_context, node_spec, *,
                               revision_feedback=None, revision_attempt=None):
            nonlocal used_calls
            window()
            if used_calls >= pilot.N:
                raise ValueError("per-root manager ceiling exhausted")
            used_calls += 1
            return manager.propose_next_trial(status, memory_context, node_spec,
                                             revision_feedback=revision_feedback,
                                             revision_attempt=revision_attempt)

    def check_worker_window(ctx):
        if ctx.epoch == "E1":
            window()

    start, _ = run_guarded(
        measure_start=lambda: measure(scratch, out, start_files, [seed], worker_spec, window)[0],
        run_campaign=run_real_campaign, node_spec=node, campaign_id=campaign,
        worker=worker, budget=pilot.TRIAL_CAP, records_path=ledger,
        manager_mode="langgraph_manager", memory_mode="append_only_summary",
        proposal_backend=WindowedManager(), event_store=CampaignEventStore(events),
        compute_budget=ComputeBudget(max_worker_runs=pilot.W, max_llm_calls=pilot.N),
        snapshot_hook=check_worker_window, log_default_decisions=True,
        action_versions=ActionVersions.new_campaign(keep_rule=KEEP_RULE_BAYES), keep_prior=prior)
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
            audited[key] = measure(scratch, out, config, audit_keys, worker_spec, window)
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
    out, scratch, target = paths(spec["attempt_id"])
    window_path = window_path.resolve(strict=True)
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

    def request_yield(signum, frame):
        nonlocal yielding
        yielding = True

    def window():
        if yielding:
            raise WindowClosed("Compute requested the resource window close")
        receipt = runtime_guard(spec, window_path)
        if admitted is not None and any(receipt.get(k) != admitted[k] for k in (
                "compute_job_id", "server_pid", "server_process_started", "watcher_pid",
                "watcher_start_ticks", "watcher_boot_id")):
            raise WindowClosed("the admitted Compute job, proposer or watcher changed")
        return receipt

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
        try:
            scratch.mkdir()
            (out / "spec.json").write_bytes(raw)
            write_json(out / "authorization.json", {"sha256": authorization_sha})
            write_json(out / "manifest.json", roster)
            write_json(out / "admission.json", admitted)
            for root in roster["roots"]:
                ident = root["campaign_id"]
                results.append(run_root(paper, node, source, root, spec,
                                        out / ident, scratch / ident, window))
            write_json(out / "summary.json", pilot.summarize(results))
        except BaseException as exc:
            write_json(out / "STOP.json", {"class": type(exc).__name__, "message": str(exc),
                "scratch": str(scratch), "disposition": "relevance unevaluated",
                "completed_roots": [r["seed"] for r in results], "planned_roots": len(roster["roots"]),
                "started_roots": sorted(p.name for p in out.glob("pc-digits-e2-*") if p.is_dir())})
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
