"""Run the bound Paper C A/A adapter or verify its spec without dispatch."""

from __future__ import annotations

import argparse
from collections import defaultdict
import fcntl
from itertools import zip_longest
import json
import math
import re
import signal
import socket
from pathlib import Path
import shutil

from r1.c3 import features

from . import e2_aa as aa
from . import e2_pilot as pilot
from . import e2_pilot_run as base

ATTEMPT = "20261204T0000Z-aa01"
EXECUTION = Path("/ceph/dwong/paperc_digits_e2_aa")
TARGETS = {
    "output": str(EXECUTION / ATTEMPT),
    "scratch": f"/tmp/paperc_digits_e2_aa_{ATTEMPT}",
    "sealed": f"/ceph/srv/dwong/paperb/paperc_digits_e2_aa/{ATTEMPT}",
    "admission": str(EXECUTION / f"dispatch-{ATTEMPT}" / "admission.json"),
}
AUTHORIZATION = "docs/r1/authorizations/paperc_digits_e2_aa_restore_20261204.md"
PREPARATION_ROW = "R1-PAPERC-AA-REFERENCE-A"
LAUNCH_ROW = "R1-PAPERC-AA-RESTORE-LAUNCH"
SPEC = "docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json"
A03_SPEC = "docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json"
A03_SHA = "4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088"
STAGE_DRAFT = "docs/r1/authorizations/PAPERC_DIGITS_E2_AA_RESTORE_AUTHORIZATION_DRAFT_20261203.md"
SOURCE_PINS = (
    A03_SPEC, STAGE_DRAFT, base.C1, base.G2, base.REGISTRY, base.REGISTRY_EXTENSION,
    base.ANALYSIS, base.RUNNER, base.ROUTE_MODULE, base.ROUTE_WATCH,
    "paperC/src/paperc/e2_aa.py", "paperC/src/paperc/e2_aa_run.py",
)


def render(paper: Path) -> dict:
    commit = base.git(paper, "rev-parse", "HEAD").decode().strip()
    if base.git(paper, "status", "--porcelain"):
        raise ValueError("A/A needs a clean executable checkout")
    pins = {path: aa.sha((paper / path).read_bytes()) for path in SOURCE_PINS}
    if pins[A03_SPEC] != A03_SHA:
        raise ValueError("A/A requires the exact published a03 runtime basis")
    a03 = json.loads((paper / A03_SPEC).read_bytes())
    seeds = aa.manifest((paper / base.REGISTRY).read_bytes(), (paper / base.REGISTRY_EXTENSION).read_bytes())
    return {
        "schema": "paperc_digits_e2_aa_restore/v1", "paper_commit": commit,
        "attempt_id": ATTEMPT, "paths": TARGETS, "harness_commit": base.HARNESS, "pins": pins, "manifest_sha256": aa.sha(pilot.canonical(seeds)),
        "d26_keys_sha256": aa.D26_KEYS_SHA256, "limits": aa.LIMITS, "reference_attempts": len(aa.ROOTS),
        "continuation_attempts": len(aa.ROOTS), "reference": "fresh_fixed_roster", "audit_runs": 0,
        "parent_attempt": a03["attempt_id"], "pool_prior_attempts": False,
        **{field: a03[field] for field in ("proposer", "cpu", "expected_worker", "starting_config_sha256")},
    }


def bind(paper: Path, raw: bytes) -> dict:
    if (Path(__file__).resolve().parents[3] != paper
            or any(Path(module.__file__).resolve().parents[2] != paper for module in (base.audit, features))):
        raise ValueError("A/A runner is not loaded from the executable checkout")
    spec = render(paper)
    if raw != pilot.canonical(spec):
        raise ValueError("A/A spec bytes differ from the bound checkout and stage")
    return spec


class GuardedBackends:
    """Share the one-window, durable pre-dispatch checks across reference and replay."""

    def __init__(self, *, root, spec, work, artifacts, journal, window, restored=None):
        from autoresearch.manager.langgraph_manager import _prepare_context, manager_seed
        from autoresearch.worker.local_worker import LocalWorker
        from r1.headroom.e1b_collect import make_manager

        self.calls = []
        self.workers = []
        self.start = False
        self.journal = journal
        self.window = window
        self.campaign_id = root["campaign_id"]
        seed = root["instance_seed"]
        self.initial_calls = restored["llm_calls"] if restored else 0
        self.initial_runs = restored["worker_runs"] if restored else 0

        proposer = spec["proposer"]
        actual = make_manager(pilot.NODE, seed, 0, {
            "kind": "langgraph", "model": proposer["model"], "temperature": proposer["temperature"],
            "proposal_schema": proposer["proposal_schema"], "transport_max_attempts": 1})
        guard = self

        class Manager:
            deterministic = False
            schema_version = actual.schema_version

            def propose_next_trial(self, status, memory, node_spec, *,
                                   revision_feedback=None, revision_attempt=None):
                revision = int(revision_attempt or 0)
                trial = status.budget_index
                if (status.campaign_id != guard.campaign_id or not 1 <= trial <= pilot.N or not 0 <= revision <= 2
                        or guard.initial_calls + len(guard.calls) >= pilot.N):
                    raise base.ProtocolMismatch("A/A manager identity or remaining call cap differs")
                key = manager_seed(guard.campaign_id, trial, 0, revision)
                if key != root["proposer_seeds_by_trial_and_revision"][trial - 1][revision]:
                    raise base.ProtocolMismatch("A/A manager key differs from the seed manifest")
                prompt = _prepare_context({"status": status, "memory_context": memory, "node_spec": node_spec,
                                           "revision_feedback": revision_feedback})["context_text"]
                admission = guard.reserve("manager_calls")
                guard.calls.append({"trial": trial, "revision": revision, "seed": key,
                                    "prompt_sha256": aa.sha(prompt.encode())})
                try:
                    response = actual.propose_next_trial(status, memory, node_spec, revision_feedback=revision_feedback,
                                                         revision_attempt=revision_attempt)
                except Exception as exc:
                    if base.transport_lost(exc):
                        raise base.WindowClosed("A/A transport failed after a charged dispatch") from exc
                    raise
                guard.window.check_reply(admission["route_generation"])
                return response

        class Worker(LocalWorker):
            def run_trial(self, proposal, node, trial):
                try:
                    if guard.initial_runs + len(guard.workers) >= pilot.W:
                        raise base.BudgetExhausted("A/A remaining worker cap exhausted")
                    guard.reserve("candidate_runs")
                except Exception as exc:
                    raise base.WorkerDispatchStop(exc) from exc
                guard.workers.append(trial)
                return super().run_trial(proposal, node, trial)

        self.manager = Manager()
        self.worker = Worker(node_root=work, artifact_dir=artifacts, timeout_seconds=600,
                             train_seed=seed, split_seed=seed)

    def reserve(self, kind):
        self.window.ready()
        self.journal.reserve(self.campaign_id, kind)
        return self.window.ready()

    def measure_start(self, scratch, out, config, seed, worker):
        if self.start or self.initial_calls or self.initial_runs:
            raise ValueError("only a fresh reference measures a start")
        self.start = True
        return base.measure(scratch, out, config, [seed], worker, lambda: self.reserve("start_runs"))[0]


def common_prior(paper):
    from autoresearch.control_plane.action_versions import KeepPrior

    policy = pilot.prior((paper / base.G2).read_bytes())
    return policy, KeepPrior(policy["mu"], policy["tau"], policy["sigma_cmp"], source=policy["sha256"])


def reference(paper, spec, root, source, node, out, scratch, *, window, journal):
    from autoresearch.control_plane.action_versions import ActionVersions, KEEP_RULE_BAYES
    from autoresearch.control_plane.budget import ComputeBudget
    from autoresearch.control_plane.campaign import run_real_campaign
    from autoresearch.memory.event_store import CampaignEventStore

    out.mkdir()
    scratch.mkdir()
    start_config = {name: (source / name).read_text() for name in node.editable_paths}
    if aa.sha(pilot.canonical(start_config)) != spec["starting_config_sha256"]:
        raise ValueError("the A/A worker would start from a different configuration")
    work = scratch / "node"
    shutil.copytree(source, work, ignore=shutil.ignore_patterns(".autoresearch_artifacts", "__pycache__"))
    guard = GuardedBackends(root=root, spec=spec, work=work, artifacts=scratch / "worker",
                            journal=journal, window=window)
    policy, prior = common_prior(paper)
    start = guard.measure_start(scratch, out, start_config, root["instance_seed"], spec["expected_worker"])
    snapshots = out / "snapshots"
    ledger, events = out / "ledger.jsonl", out / "events.jsonl"

    def snapshot_hook(ctx):
        aa.capture_e2(ctx, snapshots, root=root, model_digest=spec["proposer"]["gguf_sha256"],
                      source=source, prompt_calls=guard.calls)

    try:
        # Keep the same measured start, policy and caps as the a03 guarded root.
        base.run_guarded(measure_start=lambda: start, run_campaign=run_real_campaign, node_spec=node,
            campaign_id=root["campaign_id"], worker=guard.worker, budget=pilot.N, records_path=ledger,
            manager_mode="langgraph_manager", memory_mode="append_only_summary", proposal_backend=guard.manager,
            event_store=CampaignEventStore(events), compute_budget=ComputeBudget(max_worker_runs=pilot.W,
                max_llm_calls=pilot.N), snapshot_hook=snapshot_hook, log_default_decisions=True,
            action_versions=ActionVersions.new_campaign(keep_rule=KEEP_RULE_BAYES), keep_prior=prior)
    except base.WorkerDispatchStop as exc:
        raise exc.failure from None
    rows = features.read_jsonl(ledger)
    decisions, charges = pilot.extract(rows, features.read_jsonl(events), start, policy, root)
    if charges["manager_calls"] != len(guard.calls) or charges["candidate_runs"] != len(guard.workers):
        raise ValueError("A/A live charge receipt does not agree with campaign records")
    eligible = aa.seal_eligible(out, snapshots, decisions)
    base.write_json(out / "prompt_calls.json", guard.calls)
    base.write_json(out / "terminal_config.json", {p: (work / p).read_text() for p in node.editable_paths})
    base.write_json(out / "reference.json", {"start": start, "decisions": decisions, "charges": charges})
    return eligible


def _snapshot_binding(path: Path, root: dict, reference_calls: list[dict]):
    from autoresearch.control_plane.snapshot import read_snapshot

    binding = json.loads((path / "binding.json").read_bytes())
    snapshot = read_snapshot(path)
    count = snapshot.compute_budget_state["llm_calls"]
    if (binding["seed"] != root["instance_seed"]
            or binding["snapshot_sha256"] != aa.sha((path / "manifest.json").read_bytes())
            or binding["proposal_cursor"] != reference_calls[count - 1]
            or binding["prompt_calls_sha256"] != aa.sha(pilot.canonical({"calls": reference_calls[:count]}))
            or binding["audit_position"] != 0 or binding["exploration"] is not None):
        raise ValueError("A/A snapshot binding or recorded prompt prefix differs")
    return snapshot, binding


def compare_suffix(reference_rows, restored_rows, reference_events, restored_events, *, cut):
    """Check record-level parity and the later same-policy E2 action masks."""
    if reference_rows[:cut-1] != restored_rows[:cut-1]:
        raise aa.FidelityMismatch(cut, "restored ledger prefix")
    expected, observed = reference_rows[cut-1:], restored_rows[cut-1:]
    if len(expected) != len(observed):
        raise aa.FidelityMismatch(cut + min(len(expected), len(observed)), "suffix coverage")
    for trial, (a, b) in enumerate(zip(expected, observed, strict=True), cut):
        for field in ("trial_id", "budget_index", "decision", "failure_category", "validity_status",
                      "proposal_summary", "proposal_rationale", "execution_status", "targeted_files"):
            if field not in a or field not in b or a[field] != b[field]:
                raise aa.FidelityMismatch(trial, field)
        if "parsed_metrics" not in a or "parsed_metrics" not in b:
            raise aa.FidelityMismatch(trial, "missing parsed metrics")
        metrics = [_metric_state(row) for row in (a, b)]
        if metrics[0] != metrics[1]:
            raise aa.FidelityMismatch(trial, "binary64 parsed_metrics")
        if "current_best_before" not in a or "current_best_before" not in b:
            raise aa.FidelityMismatch(trial, "missing incumbent metric")
        left, right = (row["current_best_before"] for row in (a, b))
        if left is not None and right is not None:
            left, right = aa._binary64(left), aa._binary64(right)
        if left != right:
            raise aa.FidelityMismatch(trial, "binary64 current_best_before")
        left, right = (features._row_edit(row) for row in (a, b))
        if left != right or (a["validity_status"] == "valid" and left is None):
            raise aa.FidelityMismatch(trial, "structured edit")
        prior_a, prior_b = (row["extra"].get("keep_rule") for row in (a, b))
        if prior_a != prior_b or (a["validity_status"] == "valid" and prior_a is None):
            raise aa.FidelityMismatch(trial, "keep rule")
    suffix_ids = {row["trial_id"]: row["budget_index"] for row in expected[1:]}

    def projection(events):
        selected = []
        for e in events:
            if e.get("trial_id") not in suffix_ids:
                continue
            kind, data = e["event_type"], e["payload"]
            if kind == "control_decision":
                fields = ("epoch", "action", "mask", "llm_calls")
            elif kind == "edit_novelty":
                fields = ("effective_config_sha256", "active_config_sha256",
                          "config_equals_incumbent", "active_config_equals_incumbent")
            elif kind == "llm_call":
                fields = ("seed", "parse_ok", "cache_prompt")
            else:
                continue
            trial = suffix_ids[e["trial_id"]]
            if any(field not in data for field in fields):
                raise aa.FidelityMismatch(trial, f"missing {kind} field")
            selected.append((trial, kind, {field: data[field] for field in fields}))
        return selected

    left, right = projection(reference_events), projection(restored_events)
    for a, b in zip_longest(left, right):
        if a != b:
            trial, kind, _ = a or b
            raise aa.FidelityMismatch(trial, kind)


def _metric_state(row):
    values = row["parsed_metrics"] or {}
    if row["validity_status"] == "valid":
        return {key: aa._binary64(value) for key, value in values.items()}
    return {key: aa._binary64(value) for key, value in values.items()
            if type(value) in (int, float) and math.isfinite(value)}


def replay(paper, spec, root, source, reference_dir, trial, out, scratch, *, window, journal):
    reference_calls = json.loads((reference_dir / "prompt_calls.json").read_bytes())
    path = reference_dir / "snapshots" / f"trial-{trial:03d}"
    snapshot, binding = _snapshot_binding(path, root, reference_calls)
    if snapshot.manager["model_digest"] != spec["proposer"]["gguf_sha256"]:
        raise ValueError("A/A snapshot proposer bytes differ")
    recorded = json.loads((reference_dir / "reference.json").read_bytes())
    out.mkdir()
    scratch.mkdir()
    into = out / "workspace"
    guard = GuardedBackends(root=root, spec=spec, work=into, artifacts=scratch / "worker",
                            journal=journal, window=window, restored=snapshot.compute_budget_state)
    _, prior = common_prior(paper)
    window.ready()
    try:
        aa.continue_e2(snapshot, into, root=root, manager=guard.manager, worker=guard.worker, source=source,
                       mask=binding["action_mask"], first_action=recorded["decisions"][trial-1]["decision"], prior=prior)
    except base.WorkerDispatchStop as exc:
        raise exc.failure from None
    base.write_json(out / "prompt_calls.json", guard.calls)
    state = snapshot.compute_budget_state
    if guard.calls != reference_calls[state["llm_calls"]:]:
        step = next((a or b)["trial"] for a, b in zip_longest(
            reference_calls[state["llm_calls"]:], guard.calls) if a != b)
        raise aa.FidelityMismatch(step, "D26 or prompt stream")
    expected_worker = [row["trial"] for row in recorded["decisions"][trial:] if row["candidate_worker_runs"]]
    if guard.workers != expected_worker:
        raise aa.FidelityMismatch(trial, "suffix worker charge sequence")
    calls, runs = state["llm_calls"] + len(guard.calls), state["worker_runs"] + len(guard.workers)
    terminal = "candidate_run_cap" if runs == pilot.W else "manager_call_cap" if calls == pilot.N else None
    if terminal != recorded["charges"]["end"]:
        raise aa.FidelityMismatch(len(recorded["decisions"]), "terminal reason")
    compare_suffix(features.read_jsonl(reference_dir / "ledger.jsonl"),
                   features.read_jsonl(into / "branch_trials.jsonl"),
                   features.read_jsonl(reference_dir / "events.jsonl"),
                   features.read_jsonl(into / "branch_events.jsonl"), cut=trial)
    terminal_config = json.loads((reference_dir / "terminal_config.json").read_bytes())
    if {name: (into / name).read_text() for name in terminal_config} != terminal_config:
        raise aa.FidelityMismatch(len(recorded["decisions"]), "terminal configuration")
    base.write_json(out / "parity.json", {"trial": trial, "verdict": "PASS", "terminal": terminal})



def verify_seal(target: Path) -> str:
    receipt = target / "SEAL_RECEIPT.json"
    raw = receipt.read_bytes()
    sealed = json.loads(raw)["sha256"]
    paths = sorted(target.rglob("*"))
    if any(path.is_symlink() or not (path.is_dir() or path.is_file()) for path in paths):
        raise ValueError("A/A seal contains a non-regular entry")
    observed = {path.relative_to(target).as_posix(): aa.sha(path.read_bytes())
                for path in paths if path.is_file() and path != receipt}
    if observed != sealed:
        raise ValueError("A/A seal failed exact coverage or digest verification")
    return aa.sha(raw)


def seal_verified(out: Path, target: Path) -> str:
    base.seal(out, target)
    return verify_seal(target)


class PhaseCharges(base.AttemptCharges):
    """Report durable reservations for complete and incomplete work separately."""

    def __init__(self, path, limits):
        super().__init__(path, limits)
        self.by_root = defaultdict(lambda: defaultdict(int))

    def reserve(self, root, kind):
        previous = self.counts[kind]
        try:
            super().reserve(root, kind)
        finally:
            self.by_root[root][kind] += self.counts[kind] - previous

    def coverage(self, complete_roots):
        return {root: {"complete": root in complete_roots, "manager_calls": charges["manager_calls"],
                       "start_runs": charges["start_runs"], "candidate_runs": charges["candidate_runs"],
                       "cpu_executions": charges["start_runs"] + charges["candidate_runs"]}
                for root, charges in self.by_root.items()}


def execute_cohort(paper, spec, source, node, out, scratch, target, *, window, authority=None):
    """Run the declared cohort after dispatch admission by the signed operator path."""
    admission = window.ready()
    if aa.np.__version__ != aa.DRAW_NUMPY:
        raise ValueError(f"A/A requires the bound NumPy {aa.DRAW_NUMPY} before any dispatch")
    for path in (out, scratch, target):
        if path.exists() or path.is_symlink():
            raise ValueError("A/A attempt roots must be new")
    for a, b in ((out, scratch), (out, target), (scratch, target)):
        if a.is_relative_to(b) or b.is_relative_to(a):
            raise ValueError("A/A attempt roots must be distinct and non-nesting")
    roster = aa.manifest((paper / base.REGISTRY).read_bytes(), (paper / base.REGISTRY_EXTENSION).read_bytes())
    if aa.sha(pilot.canonical(roster)) != spec["manifest_sha256"] or spec["limits"] != aa.LIMITS:
        raise ValueError("A/A roster or phase ceilings differ from the bound spec")
    out.mkdir()
    phase, active_seed, active_trial = "reference", None, None
    references, continuations, outcome = {}, [], None
    charges = {}
    try:
        scratch.mkdir()
        (out / "spec.json").write_bytes(pilot.canonical(spec))
        base.write_json(out / "seed_manifest.json", roster)
        base.write_json(out / "admission.json", admission)
        base.write_json(out / "authorization.json", {"sha256": authority})
        live = out / "reference"
        live.mkdir()
        charges[phase] = PhaseCharges(live / "charges.jsonl", aa.LIMITS[phase])
        for root in roster["roots"]:
            active_seed = root["instance_seed"]
            references[active_seed] = reference(
                paper, spec, root, source, node, live / root["campaign_id"], scratch / root["campaign_id"],
                window=window, journal=charges[phase])
        base.write_json(live / "eligibility.json", {str(key): value for key, value in references.items()})
        reference_seal = seal_verified(live, out / "sealed_reference")
        points = aa.draw_points(references)
        base.write_json(out / "selection.json", {"reference_seal_sha256": reference_seal, "points": points})
        if points is None:
            outcome = "DEFER_REFERENCE_SHORTAGE"
        else:
            phase = "continuation"
            continuation = out / phase
            continuation.mkdir()
            charges[phase] = PhaseCharges(continuation / "charges.jsonl", aa.LIMITS[phase])
            by_seed = {root["instance_seed"]: root for root in roster["roots"]}
            for active_seed, active_trial in points:
                root = by_seed[active_seed]
                name = root["campaign_id"]
                if verify_seal(out / "sealed_reference") != reference_seal:
                    raise ValueError("A/A reference receipt changed after selection")
                replay(paper, spec, root, source, out / "sealed_reference" / name, active_trial,
                       continuation / name, scratch / f"replay-{name}", window=window, journal=charges[phase])
                continuations.append([active_seed, active_trial])
            if len(continuations) != len(aa.ROOTS):
                raise ValueError("A/A comparison requires every reference root")
            outcome = "PASS"
    except BaseException as exc:
        outcome = "FIDELITY_STOP" if isinstance(exc, aa.FidelityMismatch) else "RESTORE_UNEVALUATED"
        base.write_json(out / "STOP.json", {"phase": phase, "seed": active_seed, "trial": active_trial,
            "step": getattr(exc, "step", None), "mismatch": getattr(exc, "field", None),
            "class": type(exc).__name__, "detail": str(exc), "status": outcome})
        raise
    finally:
        sums = {"manager_calls": 0, "cpu_executions": 0}
        for journal in charges.values():
            for kind in sums:
                sums[kind] += journal.totals[kind]
        complete = {"reference": set(references), "continuation": {seed for seed, _ in continuations}}
        base.write_json(out / "stage_summary.json", {"verdict": outcome or "STOP",
            "references_complete": sorted(references), "continuations_complete": continuations,
            "charges": {phase: journal.totals for phase, journal in charges.items()}, "aggregate": sums,
            "root_charges": {phase: journal.coverage({r["campaign_id"] for r in roster["roots"]
                             if r["instance_seed"] in complete[phase]})
                             for phase, journal in charges.items()}})
        seal_verified(out, target)
    return outcome


def authorize(paper: Path, raw: bytes, spec: dict) -> str:
    """Check the separately signed, published launch authority before any dispatch."""
    published = base.audit._published_bytes_ref(paper)

    def published_bytes(path):
        return base.git(paper, "show", f"{published}:{path}")

    note_bytes = published_bytes(AUTHORIZATION)
    note = base.audit._key_block(note_bytes.decode())
    code, spec_sha = spec["paper_commit"], aa.sha(raw)
    required = {"stage": "paperc_digits_e2_aa_restore", "task": "local/20261204-02",
                "approved": "true", "attempt_id": ATTEMPT, "paper_commit": code,
                "harness_commit": spec["harness_commit"], "spec_path": SPEC, "spec_sha256": spec_sha,
                "seed_manifest_sha256": spec["manifest_sha256"]}
    if (any(note.get(k) != v for k, v in required.items())
            or note.get("signed_by", "").lower() in ("", "pending") or published_bytes(SPEC) != raw):
        raise ValueError("the published A/A launch note does not bind the exact run")
    note_sha = aa.sha(note_bytes)
    from r1.c3.release import author_rows

    author_entries = dict(author_rows(published_bytes("docs/r1/PLAN.md").decode()))
    if (PREPARATION_ROW not in author_entries or note_sha not in author_entries.get(LAUNCH_ROW, "")
            or spec_sha not in author_entries.get(LAUNCH_ROW, "")):
        raise ValueError("A/A needs its separate author launch row and exact note/spec hashes")
    expected = {f"Code-Commit: {code}", f"Spec-SHA256: {spec_sha}", "Verdict: ACCEPTED"}
    for kind, grammar in (("review", r"docs/r1/reviews/[A-Z0-9_]+\.md"),
                          ("preflight", r"docs/r1/reports/[A-Za-z0-9_]+/[A-Z0-9_]+\.md")):
        path = note.get(f"{kind}_path", "")
        if not re.fullmatch(grammar, path):
            raise ValueError(f"A/A requires a committed {kind} path")
        record = published_bytes(path)
        fields = expected | ({f"Attempt-ID: {ATTEMPT}"} if kind == "preflight" else set())
        if aa.sha(record) != note.get(f"{kind}_sha256") or not fields <= set(record.decode().splitlines()):
            raise ValueError(f"A/A {kind} does not accept the exact launch binding")
    base.git(paper, "merge-base", "--is-ancestor", code, published)
    if any(aa.sha(published_bytes(path)) != digest for path, digest in spec["pins"].items()):
        raise ValueError("a published A/A input differs from its reviewed bytes")
    return note_sha


def run(paper: Path, raw: bytes, *, preflight=False) -> str | dict:
    spec = bind(paper, raw)
    authority = None if preflight else authorize(paper, raw, spec)
    if socket.gethostname().split(".")[0] != base.CPU_HOST:
        raise ValueError("A/A launch is bound to the reviewed deepthought2 worker")
    harness = base.import_harness()
    if (base.harness_commit(harness)["commit"] != base.HARNESS or base.git(harness, "status", "--porcelain")
            or base.git(harness, "ls-files", "--others", "--ignored", "--exclude-standard", "--",
                        "src", "nodes/digits_mlp", "configs/nodes")):
        raise ValueError("A/A requires the clean reviewed harness source")
    from autoresearch.nodes.registry import load_registered_node
    from autoresearch.worker.seeds import seed_environment

    node = load_registered_node(pilot.NODE, repo_root=harness)
    if node.metric_name != "val_score" or node.metric_direction != "maximize":
        raise ValueError("A/A requires the pinned digits validation metric")
    seed = aa.ROOTS.start
    worker = base.audit.worker_runtime(spec["expected_worker"], node.run_command, seed_environment(seed, seed))
    source = harness / "nodes" / pilot.NODE
    start = {name: (source / name).read_text() for name in node.editable_paths}
    if aa.np.__version__ != aa.DRAW_NUMPY or aa.sha(pilot.canonical(start)) != spec["starting_config_sha256"]:
        raise ValueError("A/A runtime NumPy or starting configuration differs")
    path = {key: Path(value) for key, value in spec["paths"].items()}
    if any(p.parent.resolve(strict=True) != p.parent for p in path.values()):
        raise ValueError("A/A attempt and admission roots must be canonical")
    identity, yielding = None, False

    def request_yield(signum, frame):
        nonlocal yielding
        yielding = True

    def read_window():
        nonlocal identity
        if yielding:
            raise base.WindowClosed("Compute requested the Paper B resource window")
        receipt = base.runtime_guard({**spec, "schema": base.SAME_HOST_SCHEMA}, path["admission"])
        current = {key: receipt[key] for key in base.SAME_HOST_ADMISSION_IDENTITY}
        if identity is None:
            identity = current
        elif identity != current:
            raise base.ProtocolMismatch("A/A admission identity differs from the original window")
        if receipt["affinity"] != list(range(63)):
            raise base.ProtocolMismatch("A/A requires the reviewed CPU affinity 0–62")
        return receipt

    window = base.RecoverableRoute(read_window)
    if preflight:
        if any(path[k].exists() or path[k].is_symlink() for k in ("output", "scratch", "sealed")):
            raise ValueError("A/A preflight found a used attempt path")
        return {"paper_commit": spec["paper_commit"], "spec_sha256": aa.sha(raw), "attempt_id": ATTEMPT,
                "manifest_sha256": spec["manifest_sha256"], "worker_runtime": worker,
                "admission": window.ready(), "dispatch": False}

    with (EXECUTION / "roster.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        handler = signal.signal(signal.SIGTERM, request_yield)
        try:
            return execute_cohort(paper, spec, source, node,
                                  path["output"], path["scratch"], path["sealed"], window=window, authority=authority)
        finally:
            signal.signal(signal.SIGTERM, handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper", type=Path, required=True)
    spec = parser.add_mutually_exclusive_group(required=True)
    spec.add_argument("--render", action="store_true")
    spec.add_argument("--check-spec", type=Path)
    spec.add_argument("--run-signed", type=Path)
    spec.add_argument("--preflight", type=Path)
    args = parser.parse_args()
    paper = args.paper.resolve(strict=True)
    if args.render:
        print(pilot.canonical(render(paper)).decode(), end="")
    elif args.check_spec:
        bound = bind(paper, args.check_spec.read_bytes())
        print(pilot.canonical({"paper_commit": bound["paper_commit"],
                               "manifest_sha256": bound["manifest_sha256"], "dispatch": False}).decode(), end="")
    elif args.preflight:
        print(pilot.canonical(run(paper, args.preflight.read_bytes(), preflight=True)).decode(), end="")
    else:
        print(run(paper, args.run_signed.read_bytes()))


if __name__ == "__main__":
    main()
