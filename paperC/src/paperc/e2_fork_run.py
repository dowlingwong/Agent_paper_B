"""Run the signed digits paired-fork component or perform inert binding checks."""

from __future__ import annotations

import argparse
from collections import Counter
import fcntl
import json
from pathlib import Path
import signal
import socket

from r1.c3 import features

from . import e2_aa as aa
from . import e2_aa_run as aa_run
from . import e2_fork as fork
from . import e2_pilot as pilot
from . import e2_pilot_run as base

ATTEMPT = "20261205T0000Z-fork01"
EXECUTION = Path("/ceph/dwong/paperc_digits_e2_fork")
PATHS = {
    "output": str(EXECUTION / ATTEMPT),
    "scratch": f"/tmp/paperc_digits_e2_fork_{ATTEMPT}",
    "sealed": f"/ceph/srv/dwong/paperb/paperc_digits_e2_fork/{ATTEMPT}",
    "admission": str(EXECUTION / f"dispatch-{ATTEMPT}" / "admission.json"),
}
STAGE = "paperc_digits_e2_paired_fork"
TASK = "local/20261205-04"
PREPARATION = "R1-PAPERC-E2-FORK-A"
LAUNCH = "R1-PAPERC-E2-FORK-LAUNCH"
AUTHORIZATION = "docs/r1/authorizations/paperc_digits_e2_fork_20261205.md"
SPEC = "docs/r1/proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json"
MANIFEST = "paperC/seeds/digits_e2_fork_manifest_20261205.json"
REVIEW = "docs/r1/reviews/PAPERC_DIGITS_E2_FORK_BINDING_REVIEW_20261205.md"
PREFLIGHT = "docs/r1/reports/paperc_digits_e2_fork_20261205/PREFLIGHT.md"
DECISION = "paperC/docs/PAPERC_DIGITS_E2_PAIRED_FORK_DECISION_DRAFT_20261205.md"
RENDER_INPUTS = (*aa_run.SOURCE_PINS, base.DESIGN, DECISION, MANIFEST,
                 "paperC/src/paperc/e2_fork.py", "paperC/src/paperc/e2_fork_run.py",
                 "r1/c3/audit.py", "r1/c3/features.py", "r1/c3/d3_analysis.py", "r1/c3/release.py",
                 "r1/headroom/e1b_collect.py", "r1/harness.py")


def load_manifest(paper):
    roster = fork.manifest((paper / base.REGISTRY).read_bytes(), (paper / base.REGISTRY_EXTENSION).read_bytes())
    if pilot.canonical(roster) != (paper / MANIFEST).read_bytes():
        raise ValueError("the checked expansion differs from the frozen seed manifest")
    return roster


def render(paper):
    if base.git(paper, "status", "--porcelain"):
        raise ValueError("fork spec rendering requires a clean executable checkout")
    pins = {path: aa.sha((paper / path).read_bytes()) for path in RENDER_INPUTS}
    if pins[aa_run.A03_SPEC] != aa_run.A03_SHA:
        raise ValueError("the published a03 runtime basis differs")
    a03 = json.loads((paper / aa_run.A03_SPEC).read_bytes())
    load_manifest(paper)
    return {
        "schema": STAGE + "/v1", "paper_commit": base.git(paper, "rev-parse", "HEAD").decode().strip(),
        "attempt_id": ATTEMPT, "paths": PATHS, "pins": pins, "manifest_sha256": pins[MANIFEST],
        "harness_commit": base.HARNESS, "limits": fork.LIMITS, "aggregate_limits": fork.TOTAL,
        "max_forks": 24, "repetitions": list(fork.REPETITIONS), "audit_k": pilot.K,
        "reference_keep_rule": "bayes_threshold/v1", "continuation_keep_rule": "default/v1",
        "controller": "always_continue", "transport_attempts": 1, "charged_retries": 0,
        "missing_pair_threshold": 0, "truncation_imbalance_threshold": 0,
        **{field: a03[field] for field in ("proposer", "cpu", "expected_worker", "starting_config_sha256")},
    }


def authorize(paper, raw, spec):
    """Build authority exclusively from current, published Git objects."""
    from r1.c3.release import author_rows

    published = base.audit._published_bytes_ref(paper)

    def published_bytes(path):
        return base.git(paper, "show", f"{published}:{path}")

    note_bytes = published_bytes(AUTHORIZATION)
    note = base.audit._key_block(note_bytes.decode())
    code, spec_sha = spec["paper_commit"], aa.sha(raw)
    expected = {"stage": STAGE, "task": TASK, "approved": "true", "attempt_id": ATTEMPT,
                "paper_commit": code, "harness_commit": spec["harness_commit"], "spec_path": SPEC,
                "spec_sha256": spec_sha, "seed_manifest_sha256": spec["manifest_sha256"],
                "review_path": REVIEW, "preflight_path": PREFLIGHT,
                "manager_calls_total": "9600", "cpu_executions_total": "4344"}
    if (any(note.get(k) != v for k, v in expected.items()) or
            note.get("signed_by", "").lower() in ("", "pending") or published_bytes(SPEC) != raw):
        raise ValueError("published launch note does not bind this exact fork attempt")
    rows = dict(author_rows(published_bytes("docs/r1/PLAN.md").decode()))
    receipt_hashes = [aa.sha(note_bytes), spec_sha]
    for name in ("review", "preflight"):
        record = published_bytes(note[f"{name}_path"])
        sha = aa.sha(record)
        fields = {"Verdict: ACCEPTED", f"Code-Commit: {code}", f"Spec-SHA256: {spec_sha}"}
        if name == "preflight":
            fields.update({f"Attempt-ID: {ATTEMPT}", "Manager-Bound: 9600", "CPU-Bound: 4344",
                           "Dispatch: false", "Paper-B-Window: ACCEPTED"})
        if not fields <= set(record.decode().splitlines()):
            raise ValueError(f"{name} does not accept this exact launch")
        receipt_hashes.append(sha)
    if PREPARATION not in rows or not all(sha in rows.get(LAUNCH, "") for sha in receipt_hashes):
        raise ValueError("the preparation row and separately signed launch binding are required")
    base.git(paper, "merge-base", "--is-ancestor", code, published)
    if any(aa.sha(published_bytes(path)) != sha for path, sha in spec["pins"].items()):
        raise ValueError("published fork inputs differ from the reviewed bytes")
    return receipt_hashes[0]


def continue_branch(paper, spec, root, replicate, action, saved, binding, source, out, scratch,
                    *, window, journal):
    from autoresearch.control_plane import campaign
    from autoresearch.control_plane.action_versions import ActionVersions
    from autoresearch.control_plane.snapshot import resume_campaign
    from autoresearch.manager.langgraph_manager import _prepare_context, manager_seed
    from autoresearch.memory.event_store import CampaignEventStore
    from autoresearch.memory.similarity import compute_repeated_bad_stats
    from autoresearch.worker.local_worker import LocalWorker
    from r1.headroom.e1b_collect import make_manager

    trial = saved.budget_index
    state = saved.compute_budget_state
    if (action not in fork.ACTIONS or saved.epoch != "E2" or saved.campaign_id != root["campaign_id"]
            or saved.train_seed != root["train_seed"] or saved.split_seed != root["split_seed"]
            or Path(saved.node_source_root) != source.resolve(strict=True)
            or saved.budget_total != pilot.N or saved.budget_consumed != trial - 1
            or len(saved.ledger_prefix) != trial - 1 or saved.seen_effective_hashes is None
            or saved.seen_active_hashes is None or saved.provisional is None or saved.proposal is None
            or saved.manager["model_digest"] != spec["proposer"]["gguf_sha256"]
            or state["max_worker_runs"] != pilot.W or state["max_llm_calls"] != pilot.N):
        raise ValueError("fork snapshot differs from the admitted E2 reference")

    out.mkdir()
    scratch.mkdir()
    into = out / "workspace"
    proposer = spec["proposer"]
    rep = replicate["repetition"]
    ident = f"{root['campaign_id']}-t{trial:03d}-r{rep}-{action}"
    delegate = make_manager(pilot.NODE, root["instance_seed"], rep, {
        "kind": "langgraph", "model": proposer["model"], "temperature": proposer["temperature"],
        "proposal_schema": proposer["proposal_schema"], "transport_max_attempts": 1})
    calls, workers = [], []

    def reserve(kind):
        window.ready()
        journal.reserve(ident, kind)
        return window.ready()

    class Manager:
        deterministic = False
        schema_version = delegate.schema_version

        def propose_next_trial(self, status, memory, node_spec, *, revision_feedback=None,
                               revision_attempt=None):
            index, revision = status.budget_index, int(revision_attempt or 0)
            if (status.campaign_id != root["campaign_id"] or not trial < index <= pilot.N
                    or not 0 <= revision <= 2 or state["llm_calls"] + len(calls) >= pilot.N):
                raise base.ProtocolMismatch("fork manager cursor exceeds the admitted branch budget")
            key = manager_seed(root["campaign_id"], index, rep, revision)
            if key != replicate["proposer_seeds_by_trial_and_revision"][index - 1][revision]:
                raise base.ProtocolMismatch("fork proposer key differs from the manifest")
            context = {"status": status, "memory_context": memory, "node_spec": node_spec,
                       "revision_feedback": revision_feedback}
            prompt = _prepare_context(context)["context_text"]
            admission = reserve("manager_calls")
            calls.append({"trial": index, "revision": revision, "seed": key,
                          "prompt_sha256": aa.sha(prompt.encode())})
            try:
                reply = delegate.propose_next_trial(status, memory, node_spec,
                    revision_feedback=revision_feedback, revision_attempt=revision_attempt)
            except Exception as exc:
                if base.transport_lost(exc):
                    raise base.WindowClosed("transport loss after a charged fork dispatch") from exc
                raise
            window.check_reply(admission["route_generation"])
            telemetry = reply.extra.get("llm_call", {})
            if telemetry.get("seed") != key or telemetry.get("cache_prompt") is not False:
                raise base.ProtocolMismatch("fork manager reply lacks expected seed/cache telemetry")
            return reply

    class Worker(LocalWorker):
        def run_trial(self, proposal, node, index):
            try:
                if not trial < index <= pilot.N or state["worker_runs"] + len(workers) >= pilot.W:
                    raise base.ProtocolMismatch("fork worker cursor exceeds the admitted branch budget")
                reserve("candidate_runs")
            except Exception as exc:
                raise base.WorkerDispatchStop(exc) from None
            workers.append(index)
            return super().run_trial(proposal, node, index)

    worker = Worker(node_root=into, artifact_dir=scratch / "worker", timeout_seconds=600,
                    train_seed=replicate["train_seed"], split_seed=replicate["split_seed"])
    _, prior = aa_run.common_prior(paper)
    try:
        resume = resume_campaign(saved, into, arm=action, horizon=0, worker=worker,
                                 manager=Manager(), keep_prior=prior)
        restored, first = resume.restored, resume.first_record
        if (restored.compute_budget.worker_runs != state["worker_runs"]
                or restored.compute_budget.llm_calls != state["llm_calls"] or calls or workers
                or first.decision.value != {"keep": "kept", "discard": "discarded"}[action]
                or not binding["action_mask"]["continue"]):
            raise ValueError("fork intervention changed the inherited debits or first action")
        first_config = saved.editable_files if action == "keep" else saved.incumbent_files
        if {path: (into / path).read_bytes() for path in first_config} != first_config:
            raise ValueError("fork intervention restored the wrong editable tree")
        best = (first.parsed_metrics[restored.node_spec.metric_name]
                if action == "keep" else restored.current_best)
        campaign.run_real_campaign(
            node_spec=restored.node_spec, campaign_id=saved.campaign_id, budget=pilot.N,
            records_path=restored.records_path, event_store=CampaignEventStore(restored.events_path),
            worker=restored.worker, proposal_backend=restored.manager, manager_mode=saved.manager_mode,
            memory_mode=saved.memory_mode, compute_budget=restored.compute_budget,
            action_versions=ActionVersions.new_campaign(), initial_current_best=best,
            initial_incumbent_stack=restored.incumbent_stack,
            initial_seen_effective_hashes=saved.seen_effective_hashes,
            initial_seen_active_hashes=saved.seen_active_hashes,
            verify_runs=saved.verify_runs, verify_split_policy=saved.verify_split_policy,
            log_default_decisions=True, skip_display=saved.skip_display)
    except base.WorkerDispatchStop as exc:
        raise exc.failure from None
    finally:
        base.write_json(out / "prompt_calls.json", calls)
        base.write_json(out / "worker_cursor.json", workers)

    rows = features.read_jsonl(restored.records_path)
    events = features.read_jsonl(restored.events_path)
    suffix = rows[trial:]
    logged_calls = [(event["trial_id"], event["payload"]["seed"]) for event in events
                    if event["event_type"] == "llm_call"]
    expected_calls = [(f"{root['campaign_id']}-trial-{entry['trial']:03d}", entry["seed"]) for entry in calls]
    completed = [event["payload"]["records_written"] for event in events
                 if event["event_type"] == "campaign_completed"]
    if (len(rows) < trial or [row["budget_index"] for row in rows] != list(range(1, len(rows) + 1))
            or logged_calls != expected_calls or completed != [len(suffix)]
            or [row["budget_index"] for row in suffix if features.row_worker_runs(row)] != workers
            or any(features.row_worker_runs(row) not in (0, 1) for row in suffix)):
        raise ValueError("fork suffix ledger, events and charged dispatches disagree")
    runs, count = state["worker_runs"] + len(workers), state["llm_calls"] + len(calls)
    terminal = "candidate_run_cap" if runs == pilot.W else "manager_call_cap" if count == pilot.N else None
    if terminal is None:
        raise ValueError("fork ended without a declared budget termination")
    suffix_ids = {row["trial_id"] for row in suffix}
    flagged = compute_repeated_bad_stats(campaign.TrialAppendStore(restored.records_path).read_all()).flagged_trial_ids
    repeated_bad = sum(trial_id in suffix_ids for trial_id in flagged)
    failed = Counter(row.get("failure_category") or "unspecified" for row in suffix
                     if row["decision"] == "failed_invalid")
    scope_rejections = sum(row.get("failure_category") == "invalid_edit_scope" for row in suffix)
    config = {name: (into / name).read_text() for name in restored.node_spec.editable_paths}
    base.write_json(out / "terminal_config.json", config)
    receipt = {"id": ident, "action": action, "repetition": rep, "terminal": terminal,
               "snapshot_sha256": binding["snapshot_sha256"], "prefix_budget": state,
               "suffix_trials": len(suffix), "calls": len(calls), "runs": len(workers),
               "proposer_cursor": [[c["trial"], c["revision"], c["seed"]] for c in calls],
               "worker_cursor": [[t, replicate["train_seed"], replicate["split_seed"]] for t in workers],
               "diagnostics": {"node": pilot.NODE, "denominator": len(suffix),
                   "failed_invalid_count": dict(failed),
                   "failed_invalid_rate": {category: n / len(suffix) for category, n in failed.items()},
                   "repeated_bad_count": repeated_bad,
                   "repeated_bad_rate": repeated_bad / len(suffix) if suffix else None,
                   "scope_rejection_count": scope_rejections,
                   "scope_rejection_rate": scope_rejections / len(suffix) if suffix else None}}
    base.write_json(out / "branch.json", receipt)
    return config, receipt


def run_pair(paper, spec, root, point, reference, source, out, scratch, *, window, journal):
    out.mkdir()
    scratch.mkdir()
    trial = point["trial"]
    calls = json.loads((reference / "prompt_calls.json").read_bytes())
    saved, binding = aa_run._snapshot_binding(reference / "snapshots" / f"trial-{trial:03d}", root, calls)
    observations = json.loads((reference / "reference.json").read_bytes())["decisions"]
    record = observations[trial - 1]
    masks = [event["payload"]["mask"] for event in features.read_jsonl(reference / "events.jsonl")
             if event["trial_id"] == f"{root['campaign_id']}-trial-{trial:03d}"
             and event["event_type"] == "control_decision" and event["payload"]["epoch"] == "E2"]
    if (record["trial"] != trial or record["legal_actions"] != list(fork.ACTIONS) or record["exclusion"] is not None
            or record["m_hat"] is None or masks != [binding["action_mask"]]
            or record["candidate_runs_remaining"] != pilot.W - saved.compute_budget_state["worker_runs"]
            or record["manager_calls_remaining"] != pilot.N - saved.compute_budget_state["llm_calls"]):
        raise ValueError("the sampled snapshot does not match the sealed eligible decision")
    p_keep = int(record["m_hat"] > 0)
    if record["decision"] != ("kept" if p_keep else "discarded"):
        raise ValueError("reference decision and logged policy propensity differ")
    provenance = {
        **point, "snapshot_sha256": binding["snapshot_sha256"], "action_mask": binding["action_mask"],
        "legal_actions": list(fork.ACTIONS), "reference_propensity": {"keep": p_keep, "discard": 1 - p_keep},
        "forced_actions_count_as_behavior_support": False,
        "stratum": [bool(p_keep), record["candidate_runs_remaining"] > pilot.W / 2],
        "pre_action": record,
    }
    base.write_json(out / "point.json", provenance)
    candidate = {path: value.decode() for path, value in saved.editable_files.items()}
    incumbent = {path: value.decode() for path, value in saved.incumbent_files.items()}
    audit_rows, pairs = [], []
    for rep in root["replicates"]:
        tag = f"rep-{rep['repetition']}"
        configs, receipts = {}, {}
        for action in fork.ACTIONS:
            config, receipt = continue_branch(paper, spec, root, rep, action, saved, binding, source,
                out / f"{tag}-{action}", scratch / f"{tag}-{action}", window=window, journal=journal)
            configs[f"terminal_{action}"] = config
            receipts[action] = receipt
        keep, discard = (receipts[action] for action in fork.ACTIONS)
        if (keep["snapshot_sha256"] != discard["snapshot_sha256"] or keep["prefix_budget"] != discard["prefix_budget"]
                or keep["repetition"] != discard["repetition"] or keep["id"] == discard["id"]):
            raise ValueError("continuation pair differs on its pre-decision state or replicate")
        pairs.append({"repetition": rep["repetition"], "branches": receipts,
                      "proposer_cursor_diverged": keep["proposer_cursor"] != discard["proposer_cursor"],
                      "worker_cursor_diverged": keep["worker_cursor"] != discard["worker_cursor"],
                      "zero_suffix": keep["suffix_trials"] == discard["suffix_trials"] == 0})
        base.write_json(out / f"{tag}-pair.json", pairs[-1])
        configs.update(candidate=candidate, incumbent=incumbent)
        audit_dir, audit_work = out / f"{tag}-audit", scratch / f"{tag}-audit"
        audit_dir.mkdir()
        audit_work.mkdir()
        audited = {}
        seeds = rep["audit_joint_seeds"]
        for role in fork.AUDIT_ROLES:
            config = configs[role]
            key = features.files_hash(config)
            reused = key in audited
            if not reused:
                def admit_audit():
                    window.ready()
                    journal.reserve(f"{root['campaign_id']}-t{trial:03d}-{tag}-{role}", "audit_runs")
                    window.ready()
                audited[key] = base.measure(audit_work, audit_dir, config, seeds, spec["expected_worker"], admit_audit)
            audit_rows.append({**point, "snapshot_sha256": binding["snapshot_sha256"], "role": role,
                               "repetition": rep["repetition"], "audit_seeds": seeds, "config_sha256": key,
                               "reused": reused, "scores": audited[key]})
    base.write_json(out / "audit_join.json", audit_rows)
    values = fork.paired_rows(audit_rows, point, binding["snapshot_sha256"], root)
    return {**provenance, "replicates": values, "pairs": pairs}


def execute_cohort(paper, spec, source, node, out, scratch, target, *, window, authority):
    if not authority or aa.np.__version__ != aa.DRAW_NUMPY:
        raise ValueError("fork execution needs launch authority and the bound draw runtime")
    paths = (out, scratch, target)
    if (any(p.exists() or p.is_symlink() or p.parent.resolve(strict=True) != p.parent for p in paths)
            or any(a.is_relative_to(b) for a in paths for b in paths if a is not b)):
        raise ValueError("fork attempt roots must be new, canonical and disjoint")
    roster = load_manifest(paper)
    if aa.sha(pilot.canonical(roster)) != spec["manifest_sha256"] or spec["limits"] != fork.LIMITS:
        raise ValueError("fork scope differs from the checked seed manifest or ceilings")
    admission = window.ready()
    out.mkdir()
    phase, selected, active = "reference", None, None
    references, results, journals = {}, [], {}
    status = "STOP"
    try:
        scratch.mkdir()
        base.write_json(out / "spec.json", spec)
        base.write_json(out / "seed_manifest.json", roster)
        base.write_json(out / "admission.json", admission)
        base.write_json(out / "authorization.json", {"sha256": authority})
        ref_dir = out / "reference"
        ref_dir.mkdir()
        journals[phase] = base.AttemptCharges(ref_dir / "charges.jsonl", fork.LIMITS[phase])
        for root in roster["roots"]:
            active = {"seed": root["instance_seed"]}
            name = root["campaign_id"]
            references[root["instance_seed"]] = aa_run.reference(paper, spec, root, source, node,
                ref_dir / name, scratch / name, window=window, journal=journals[phase])
        base.write_json(ref_dir / "eligibility.json", references)
        seal_dir = out / "sealed_reference"
        reference_seal = aa_run.seal_verified(ref_dir, seal_dir)
        eligible = {int(key): tuple(value) for key, value in
                    json.loads((seal_dir / "eligibility.json").read_bytes()).items()}
        selected = fork.selection(eligible, reference_seal)
        selection_path = out / "selection.json"
        base.write_json(selection_path, selected)
        phase = "fork"
        pair_dir = out / "forks"
        pair_dir.mkdir()
        journals[phase] = base.AttemptCharges(pair_dir / "charges.jsonl", fork.LIMITS[phase])
        by_seed = {root["instance_seed"]: root for root in roster["roots"]}
        for active in selected["points"]:
            if (aa_run.verify_seal(seal_dir) != reference_seal
                    or selection_path.read_bytes() != pilot.canonical(fork.selection(eligible, reference_seal))):
                raise ValueError("sealed eligibility or selection propensity failed replay")
            root = by_seed[active["seed"]]
            name = root["campaign_id"]
            results.append(run_pair(paper, spec, root, active, seal_dir / name, source,
                                    pair_dir / name, scratch / f"paired-{name}",
                                    window=window, journal=journals[phase]))
        if len(results) != len(selected["points"]):
            raise ValueError("unrecovered missing fork pair")
        status = "COMPLETE" if results else "EMPTY_ROSTER"
        strata = Counter(tuple(row["stratum"]) for row in results)
        base.write_json(out / "paired_readout.json", {"points": results, "variation": fork.variation(results),
            "missing_pairs": 0, "between_action_truncation_imbalance": 0,
            "stratum_coverage": [{"stratum": stratum, "completed_pairs": 2 * count,
                                 "truncated_keep": 0, "truncated_discard": 0}
                                for stratum, count in sorted(strata.items())]})
    except BaseException as exc:
        status = "STOP"
        base.write_json(out / "STOP.json", {"phase": phase, "identity": active, "class": type(exc).__name__,
                                          "detail": str(exc), "pooled_contrasts_suspended": True})
        raise
    finally:
        totals = {phase: journal.totals for phase, journal in journals.items()}
        aggregate = {field: sum(row[field] for row in totals.values())
                     for field in ("manager_calls", "cpu_executions")}
        base.write_json(out / "stage_summary.json", {"status": status, "references": sorted(references),
            "selected": None if selected is None else selected["points"],
            "completed": [{key: result[key] for key in ("seed", "trial")} for result in results],
            "charges": totals, "aggregate": aggregate, "pooled_contrasts_suspended": status == "STOP"})
        aa_run.seal_verified(out, target)
    return status


def run(paper, raw, *, preflight=False):
    if (Path(__file__).resolve().parents[3] != paper
            or any(Path(module.__file__).resolve().parents[2] != paper for module in (base.audit, features))):
        raise ValueError("fork runner must be loaded from the bound checkout")
    spec = render(paper)
    if raw != pilot.canonical(spec):
        raise ValueError("fork spec does not bind the exact executable checkout")
    authority = None if preflight else authorize(paper, raw, spec)
    if socket.gethostname().split(".")[0] != base.CPU_HOST:
        raise ValueError("the proposed runtime is bound to deepthought2")
    harness = base.import_harness()
    if (base.harness_commit(harness)["commit"] != base.HARNESS or base.git(harness, "status", "--porcelain")
            or base.git(harness, "ls-files", "--others", "--ignored", "--exclude-standard", "--",
                        "src", "nodes/digits_mlp", "configs/nodes")):
        raise ValueError("fork runner requires the clean reviewed harness source")
    from autoresearch.nodes.registry import load_registered_node
    from autoresearch.worker.seeds import seed_environment

    node = load_registered_node(pilot.NODE, repo_root=harness)
    source = harness / "nodes" / pilot.NODE
    start = {name: (source / name).read_text() for name in node.editable_paths}
    if (node.metric_name != "val_score" or node.metric_direction != "maximize"
            or aa.np.__version__ != aa.DRAW_NUMPY or aa.sha(pilot.canonical(start)) != spec["starting_config_sha256"]):
        raise ValueError("fork launcher received a different metric, start or draw runtime")
    worker = base.audit.worker_runtime(spec["expected_worker"], node.run_command,
                                      seed_environment(fork.ROOTS.start, fork.ROOTS.start))
    paths = {name: Path(value) for name, value in spec["paths"].items()}
    if any(path.parent.resolve(strict=True) != path.parent for path in paths.values()):
        raise ValueError("attempt and admission paths must be canonical")
    identity, yielding = None, False

    def request_yield(signum, frame):
        nonlocal yielding
        yielding = True

    def read_window():
        nonlocal identity
        if yielding:
            raise base.WindowClosed("Compute requested the Paper B resource window")
        receipt = base.runtime_guard({**spec, "schema": base.SAME_HOST_SCHEMA}, paths["admission"])
        current = {name: receipt[name] for name in base.SAME_HOST_ADMISSION_IDENTITY}
        if identity is None:
            identity = current
        if identity != current or receipt["affinity"] != list(range(63)):
            raise base.ProtocolMismatch("fork admission identity or CPU affinity differs")
        return receipt

    window = base.RecoverableRoute(read_window)
    if preflight:
        if any(paths[key].exists() or paths[key].is_symlink() for key in ("output", "scratch", "sealed")):
            raise ValueError("fork preflight found a used attempt path")
        return {"paper_commit": spec["paper_commit"], "spec_sha256": aa.sha(raw), "attempt_id": ATTEMPT,
                "manifest_sha256": spec["manifest_sha256"], "worker_runtime": worker,
                "admission": window.ready(), "dispatch": False}
    with (EXECUTION / "roster.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        handler = signal.signal(signal.SIGTERM, request_yield)
        try:
            return execute_cohort(paper, spec, source, node, paths["output"], paths["scratch"],
                                  paths["sealed"], window=window, authority=authority)
        finally:
            signal.signal(signal.SIGTERM, handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--render", action="store_true")
    action.add_argument("--preflight", type=Path)
    action.add_argument("--execute", type=Path)
    args = parser.parse_args()
    paper = Path(__file__).resolve().parents[3]
    if args.render:
        print(pilot.canonical(render(paper)).decode(), end="")
    else:
        preflight = args.preflight is not None
        result = run(paper, (args.preflight or args.execute).read_bytes(), preflight=preflight)
        print(pilot.canonical({"result": result}).decode(), end="")


if __name__ == "__main__":
    main()
