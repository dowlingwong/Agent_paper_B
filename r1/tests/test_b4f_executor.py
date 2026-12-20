"""Tier-2 CPU fixture for the §4F campaign and audit executors (compute -75 add. 34).

One cleared synthetic start runs through B4FUnitRunner -> b4f_executor.arm_executor
-> released D.3 run_chunk/run_real_campaign -> b4f_executor.audit_executor ->
b4f_analysis.validate_audits/analyze.  Fake sidecar servers, a scripted proposer
and a config-metric worker are used; no real model, data, GPU, lease or launch.
The fixture includes one divergent search run and one non-finite audit gain.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import time
from collections.abc import Mapping
from pathlib import Path

import pytest

from r1.c3 import a4_campaign_runner as R4
from r1.c3 import b4f_analysis as BA
from r1.c3 import b4f_contracts as C
from r1.c3 import b4f_executor as E
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_pins as BP
from r1.c3 import b4f_roster as R
from r1.c3 import b4f_runner as BR
from r1.c3.d3 import adapter as A
from r1.c3.d3 import audit as G6
from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
from r1.c3.train.serialize import POOL
from r1.headroom.scripted_manager import ScriptedRandomManager
from r1.tests.c3_campaign_fixtures import (
    HARNESS, SeededConfigMetricWorker, apply_edit, config_metric,
)
from autoresearch.worker.base import WorkerResult

REPO = Path(__file__).resolve().parents[2]
RAW = [0.1, 0.0, 0.0, 0.05, 0.1, 0.15, 0.2, 0.2, 0.1, 0.05, 0.03, 0.02]
CONSTANTS = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
NOISE = "results/r1/noise/D28_REPAIR_20261027/summary.json"
PREDECL = "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261122.md"
SPLIT = "r1/c3/splits/c3_p3_split_v1.json"
SIGMA = {task: 0.5 for task in R.TASKS}


def _sha_file(path: Path | str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _tokenizers():
    tok = lambda text, **kwargs: {"input_ids": text.split()}
    return dict.fromkeys(POOL, tok)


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


def _arm_pins(k_sha: str, p_sha: str) -> dict:
    return {
        "K": {"name": "Kev-Decision", "selector": "Kev-Decision", "learning_rate": 1e-4,
              "model": {"path": "/tmp/kev_decision-refit", "sha256": k_sha}},
        "P": {"name": "Kev-Pred", "selector": "Kev-Pred", "learning_rate": 3e-5,
              "model": {"path": "/tmp/kev_pred-refit", "sha256": p_sha}},
        "L": {"name": "fitted LADDER", "selector": "fitted LADDER",
              "constants": {"path": CONSTANTS, "sha256": R.LADDER_CONSTANTS_SHA256},
              "rule": R.LADDER_RULE},
        "X": {"name": "History-only", "selector": "History-only",
              "model": {"path": "/tmp/x_model.json", "sha256": R.X_MODEL_SHA256},
              "rule": R.X_RULE},
    }


def _manager_factory(_manifest, seed, repetition):
    return ScriptedRandomManager("digits_mlp", seed=seed, repetition=repetition)


def _worker_factory(node_dir: Path, seed: int):
    arm = "?"
    parts = Path(node_dir).parts
    if "search" in parts:
        index = parts.index("search")
        if index + 1 < len(parts):
            arm = parts[index + 1]

    class FixtureWorker(SeededConfigMetricWorker):
        def __init__(self, root):
            super().__init__(root)
            self.diverged = False

        @staticmethod
        def _remap(result, node_spec):
            metric_name = getattr(node_spec, "metric_name", None) or "val_score"
            metrics = dict(result.parsed_metrics or {})
            if metric_name not in metrics and "val_score" in metrics:
                metrics[metric_name] = metrics.pop("val_score")
                result = type(result)(
                    worker_mode=result.worker_mode, changed_files=result.changed_files,
                    success=result.success, parsed_metrics=metrics,
                    raw_log_ref=result.raw_log_ref, patch_ref=result.patch_ref,
                    git_commit_before=result.git_commit_before,
                    git_commit_after=result.git_commit_after,
                    failure_message=result.failure_message, extra=result.extra)
            return result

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
            if arm == "X":
                # Give the history-only arm a unique sealed configuration marker so the
                # fixture can target its final audit with a non-finite gain.
                if "B4F_FIXTURE_X_AUDIT_TARGET" not in text:
                    target = Path(self.node_root) / rel
                    target.write_text(text + "\n# B4F_FIXTURE_X_AUDIT_TARGET\n")
            return WorkerResult(
                worker_mode=self.mode, changed_files=(rel,), success=True,
                parsed_metrics={metric_name: config_metric(text, self.scale)},
                raw_log_ref="fake.log", patch_ref="fake.diff",
                git_commit_before="b", git_commit_after="a")

        def run_trial_at_seed(self, proposal, node_spec, budget_index, *, train_seed,
                              split_seed=None):
            self.runs += 1
            rel, text, metric_name = self._apply(proposal, node_spec)
            h = int(hashlib.sha256(
                f"{text}|{train_seed}|{split_seed}".encode()).hexdigest()[:8], 16)
            metric = round(config_metric(text, self.scale)
                           + self.scale * ((h % 9) - 4) / 8.0, 6)
            return WorkerResult(
                worker_mode=self.mode, changed_files=(), success=True,
                parsed_metrics={metric_name: metric}, raw_log_ref="fake.log",
                patch_ref="", git_commit_before="b", git_commit_after="b")

    return FixtureWorker(node_dir)


@pytest.fixture()
def sidecars(tmp_path):
    servers = []
    urls = {}
    digests = {}
    for arm, base in (("K", "fake-base-k@0"), ("P", "fake-base-p@0")):
        pin = Pin.load(write_fake_pin(tmp_path / f"pin-{arm}", base=base))
        server = Sidecar(pin, FakeLoader({"default": RAW}))
        urls[arm] = server.start()
        digests[arm] = server.digest
        servers.append(server)
    try:
        yield urls, digests
    finally:
        for server in servers:
            try:
                server.stop()
            except Exception:
                pass


def _audit_runner_factory(events: dict):
    calls = {"index": 0}

    def runner(node, files, seeds):
        rows = []
        for seed in seeds:
            index = calls["index"]
            calls["index"] += 1
            events["fits"].append({"index": index, "node": node,
                                   "config_sha256": hashlib.sha256(
                                       json.dumps(files, sort_keys=True).encode()).hexdigest(),
                                   "seed": int(seed)})
            digest = hashlib.sha256(
                (json.dumps(files, sort_keys=True) + f"|{seed}|{node}").encode()).hexdigest()
            metric = 1.0 + (int(digest[:8], 16) % 1000) / 100000.0
            if any("B4F_FIXTURE_X_AUDIT_TARGET" in str(value)
                   for value in files.values()):
                metric = float("nan")
            rows.append(G6.Run(seed=int(seed), metric=metric, run_sha256=digest, cached=False))
        return rows

    return runner


@pytest.mark.parametrize("task_name", ["digits_mlp", "openml_climate", "openml_climate:undeclared",
                                       "openml_climate:d3_root"])
def test_b4f_executor_end_to_end_fixture_start(tmp_path, sidecars, task_name):
    # Addendum 80 R6 cache mode after ":"; a bare OpenML task (also from test_b4f_endpoint) runs
    # with a declared cache file.
    task_name, _, cache = task_name.partition(":")
    cache = cache or ("declared" if task_name.startswith("openml_") else None)
    urls, digests = sidecars
    roster = R.build_roster(n=14)
    roster_row = next(row for row in roster["starts"] if row["task"] == task_name)
    assert roster_row["task"] == task_name
    if task_name == "digits_mlp":
        assert roster_row["order"] == 0
    else:
        assert task_name.startswith("openml_") and roster_row["order"] > 0
    unit_id = roster_row["campaign_id"]
    attempt_id = f"{unit_id}__a01"
    pins = _arm_pins(digests["K"], digests["P"])
    routing = C.policy_routing_table(pins)
    events = {"fits": []}

    def manager_factory(_manifest, seed, repetition):
        return ScriptedRandomManager(task_name, seed=seed, repetition=repetition)
    config = {
        "schema": E.EXECUTOR_SCHEMA,
        "roster_row": roster_row,
        "arm_pins": pins,
        "proposer_manifest": {
            "proposer": dict(C.EXPECTED_PROPOSER_SETTINGS),
            "arms": {arm: {
                "proposer": dict(C.EXPECTED_PROPOSER_SETTINGS),
                "state_reset": {
                    "state_id": f"{unit_id}:{arm}",
                    "cache_id": f"{unit_id}:{arm}:cache",
                    "fresh_service_state": True,
                    "shared_conversation": False,
                    "shared_cache": False,
                    "fresh_start": arm == roster_row["arm_order"][0],
                    "reset_before_arm": True,
                    "reset_after_previous_arm": True,
                },
            } for arm in roster_row["arm_order"]},
        },
        "d3_manifest": _d3_doc(),
        "observed": _observed(),
        "harness_root": str(HARNESS),
        "apply_env": False,
        "sidecar": {"urls": urls, "poll_s": 0.001},
        "manager_factory": manager_factory,
        "worker_factory": _worker_factory,
        "tokenizers": _tokenizers(),
        "x_supply": lambda _view, _row: {"vector": RAW, "version": "fixture-X/v1",
                                          "digest": R.X_MODEL_SHA256},
        "audit_runner": _audit_runner_factory(events),
        "audit_environment_probe": lambda: {"ok": True},
        "base_dir": str(REPO),
    }
    # Addendum 80 R6 / 82 C7: an OpenML task needs the complete declared sklearn cache (four files)
    # in the verified harness tree, and the map digest bound in the config. The clean test harness
    # has none, so four ignored files (the pin's data_cache/.gitignore is "*") are planted for the
    # run, declared by their digests, and removed afterwards.
    planted = None
    if cache in ("declared", "d3_root"):
        planted = HARNESS / "nodes" / task_name / "data_cache" / "openml"
        declared = {}
        for rel in ("openml.org/api/v1/json/data/1467.gz", "openml.org/api/v1/json/data/features/1467.gz",
                    "openml.org/api/v1/json/data/qualities/1467.gz",
                    "openml.org/data/v1/download/1586232/climate-model-simulation-crashes.arff.gz"):
            f = planted / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(f"b4f r6 fixture {rel}\n".encode())
            declared[f.relative_to(HARNESS).as_posix()] = hashlib.sha256(f.read_bytes()).hexdigest()
        config["harness_data_cache_sha256"] = declared
        config["harness_data_cache_map_sha256"] = E.data_cache_map_sha256(declared)
    if cache == "d3_root":
        config["d3_manifest"] = dict(_d3_doc(), data_cache_root=str(tmp_path / "cache_root"))
    # Pre-settle the one-time K/P refit consumption receipts matching the routing table.
    refit_state = tmp_path / "refit.json"
    refit_guard = G.B4FRefitGuard(refit_state)
    for arm in ("K", "P"):
        refit_guard.admit(arm, 100.0, projected_gpu_h=0.1,
                          recipe_sha256="a" * 64, inputs_sha256="b" * 64)
        refit_guard.settle(arm, actual_gpu_h=0.1, status="complete",
                           weights_sha256=pins[arm]["model"]["sha256"])
    receipts = {arm: refit_guard.terminal_receipt(arm) for arm in ("K", "P")}
    published = {arm: {"sha256": pins[arm]["model"]["sha256"], "published": True}
                 for arm in ("K", "P")}
    weight_inputs = {"arm_pins": pins, "refit_receipts": receipts,
                     "routing_table": routing, "published_digests": published}
    calls = []

    def release_primary(unit, reason):
        calls.append(("primary", unit, reason))
        return {"released": True, "channel": "primary"}

    def release_fallback(unit, reason):
        calls.append(("fallback", unit, reason))
        return {"released": True, "channel": "fallback"}

    attempt_root = tmp_path / "launch" / unit_id / attempt_id
    runner = BR.B4FUnitRunner(
        unit_id=unit_id, attempt_id=attempt_id, host="c03-001-175.gridka.de",
        card="GPU-fixture-0001", attempt_root=attempt_root,
        launch_root=tmp_path / "launch", roster_row=roster_row,
        budget_state_path=tmp_path / "budget.json",
        storage_state_path=tmp_path / "storage.json",
        refit_state_path=refit_state, audit_state_path=tmp_path / "audit.json",
        weight_gate_state_path=tmp_path / "weight_gate.json",
        weight_gate_inputs=weight_inputs,
        release_primary=release_primary, release_fallback=release_fallback,
        arm_executor=E.arm_executor, audit_executor=E.audit_executor,
        executor_config=config, deadman_poll_interval_s=0.05)
    runner.admit(host_free_bytes={"c03-001-175.gridka.de": 20 * G.GIB},
                 host_free_entries={"c03-001-175.gridka.de": 2_000_000},
                 now=time.monotonic(), acquired_at=time.monotonic())
    try:
        if cache in ("undeclared", "d3_root"):
            match = ("no declared data-cache file" if cache == "undeclared"
                     else "data_cache_root .* must be null")
            with pytest.raises(BR.B4FRunnerError, match=match):
                runner.execute()
            assert not list((attempt_root / "search").rglob("history.jsonl"))  # no worker ran
            return
        terminal = runner.execute()
    finally:
        if planted is not None:
            shutil.rmtree(planted)
    assert terminal["status"] == "complete", terminal
    assert terminal["completed_arms"] == [
        f"b4f:{arm}:{unit_id}" for arm in roster_row["arm_order"]]
    if cache == "declared":
        p_harness = json.loads((attempt_root / "search" / "P" / attempt_id / "terminal.json")
                               .read_text())["harness"]
        assert p_harness["data_cache_files"] == 4
    # Audit stops at the non-finite X gain: start 10 + K 10 + P 10 + L 10 + X 1 = 41 fits
    # (cached hits are still charged fits but do not call the audit runner again).
    assert runner.audit_guard.state["fits_used"] == 41
    assert runner.audit_guard.terminal_receipt(attempt_id)["fits"] == 41
    assert len(events["fits"]) >= 30
    # Search records: one divergent run in P, still charged and never retried/adopted.
    p_term = json.loads((attempt_root / "search" / "P" / attempt_id / "terminal.json").read_text())
    assert p_term["status"] == "COMPLETE"
    expected_metric = "val_auc" if task_name.startswith("openml_") else "val_score"
    assert p_term["metric_name"] == expected_metric
    assert p_term["divergent_runs"] >= 1 and p_term["retry_attempted"] is False
    # Addendum 78 N4: the arm terminal records the pin's tree id and the verified-file count.
    assert p_term["harness"]["commit"] == E.B4F_HARNESS_COMMIT
    assert p_term["harness"]["tree"] == E.B4F_HARNESS_TREE
    assert p_term["harness"]["verified_files"] == 506
    assert p_term["harness"]["bytecode_rule"] == E.B4F_BYTECODE_RULE
    history = [json.loads(line) for line in
               (attempt_root / "search" / "P" / attempt_id / "history.jsonl").read_text().splitlines()
               if line.strip()]
    divergent = [row for row in history
                 if (row.get("final_outcome") or {}).get("kind") == "divergent"]
    assert divergent and divergent[0]["decision"] == "failed_invalid"
    ledger = [json.loads(line) for line in
              (attempt_root / "search" / "P" / attempt_id / "chunk" / "campaigns" /
               unit_id / "ledger.jsonl").read_text().splitlines() if line.strip()]
    assert any(row.get("decision") == "failed_invalid" for row in ledger)
    # Audit records: X hit the non-finite audit gain; it is recorded as a missing endpoint.
    audits_path = attempt_root / "audits" / f"audits-{attempt_id}.json"
    audits_doc = json.loads(audits_path.read_text())
    start_rec = audits_doc["starts"][0]
    assert start_rec["campaign_id"] == unit_id
    assert start_rec["task"] == task_name
    assert start_rec["audit_seeds"] == roster_row["audit_seeds"]
    # Addendum 78 R5: the audit root passed the hardened check and is the arm root.
    for audit_harness in (start_rec["harness"], audits_doc["executor"]["harness"]):
        assert audit_harness["root"] == p_term["harness"]["root"]
        assert audit_harness["commit"] == E.B4F_HARNESS_COMMIT
        assert audit_harness["tree"] == E.B4F_HARNESS_TREE
        assert audit_harness["source"] == "executor_config.harness_root"
        assert audit_harness["runner"] == "injected"
    assert isinstance(start_rec.get("traces"), Mapping)
    assert set(start_rec["traces"]) >= {"K", "P"}
    assert isinstance(start_rec["traces"]["K"], list)
    assert isinstance(start_rec["traces"]["P"], list)
    for arm in ("K", "P", "L"):
        assert start_rec["arms"][arm]["status"] == "COMPLETE"
        assert len(start_rec["arms"][arm]["audit_raw_gains"]) == 10
        assert all(isinstance(x, (int, float)) for x in start_rec["arms"][arm]["audit_raw_gains"])
    assert start_rec["arms"]["X"]["status"] == "FAILED"
    assert "AuditStop" in start_rec["arms"]["X"]["missing_reason"]
    assert "audit_raw_gains" not in start_rec["arms"]["X"]
    # b4f_analysis consumes the produced schema: our X endpoint becomes MISSING_ENDPOINT.
    full_audits = {"schema": BA.AUDITS_SCHEMA, "starts": []}
    for row in roster["starts"]:
        if row["campaign_id"] == unit_id:
            full_audits["starts"].append(start_rec)
        else:
            full_audits["starts"].append({
                "campaign_id": row["campaign_id"], "task": row["task"],
                "start_seed": row["start_seed"], "audit_seeds": row["audit_seeds"],
                "arms": {arm: {"status": "MISSING", "missing_reason": "not_run_in_fixture"}
                         for arm in R.ARMS},
            })
    scales = R.load_task_scales(REPO / CONSTANTS, expected_sha256=R.LADDER_CONSTANTS_SHA256)
    analysis = BA.analyze(full_audits, roster, BP.FROZEN_SCORING_CONFIG,
                          {"sigma_node": scales["sigma_node"]}, settlements={unit_id: terminal})
    assert analysis["status"] == "MISSING_PRIMARY"
    missing = analysis["missingness"]["records"]
    assert any(m["campaign_id"] == unit_id and m["arm"] == "X" for m in missing)
    assert unit_id in analysis["first_actionable_disagreements"]
    # Refit guard and audit consumption records exist.
    assert Path(refit_state).is_file()
    assert (tmp_path / "audit.json").is_file()
    assert (tmp_path / "audit_digits_mlp__s11300001__a01.consumption.json").is_file() or any(
        tmp_path.glob("*audit*consumption.json"))


def test_fallback_rule_events_have_denominator_threshold_and_missing_endpoint(tmp_path):
    events = tmp_path / "events.jsonl"
    rows = [
        {"event_type": "control_decision",
         "payload": {"detail": {"sidecar_compute_s": 0.01}}},
        {"event_type": "control_decision",
         "payload": {"detail": {"fallback": "prior_unavailable: ValueError"}}},
        {"event_type": "prior_unavailable",
         "payload": {"reason": "prior_unavailable: ValueError", "error": "ValueError('HTTP 500')"}},
    ]
    events.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    rule = E._evaluate_fallback_rule(events, "b4f:K:openml_climate__s11300005")
    assert rule["action"] == "STOP" and rule["endpoint_status"] == "MISSING"
    assert rule["scored"] is False and rule["retry_allowed"] is False
    assert rule["sidecar_calls_attempted"] == 2
    assert rule["fallback_calls"] == 1
    assert rule["non_context_overflow_errors"] == 1
    assert "sidecar_fallback_share_over_1pct" in rule["reasons"]
    assert "non_context_overflow_sidecar_error" in rule["reasons"]

    # A context-overflow-only fallback is still counted in the denominator/share
    # but is not a non-context-overflow sidecar error.
    ctx_events = tmp_path / "ctx_events.jsonl"
    ctx_rows = [
        {"event_type": "control_decision", "payload": {"detail": {"sidecar_compute_s": 0.01}}},
        {"event_type": "control_decision",
         "payload": {"detail": {"fallback": "prior_unavailable: ContextOverflow"}}},
        {"event_type": "prior_unavailable",
         "payload": {"reason": "prior_unavailable: ContextOverflow",
                     "error": "ContextOverflow('exceed_context_size_error')"}},
    ]
    ctx_events.write_text("".join(json.dumps(r) + "\n" for r in ctx_rows), encoding="utf-8")
    ctx_rule = E._evaluate_fallback_rule(ctx_events, "b4f:K:openml_climate__s11300005")
    assert ctx_rule["non_context_overflow_errors"] == 0
    assert ctx_rule["fallback_calls"] == 1 and ctx_rule["sidecar_calls_attempted"] == 2
    assert ctx_rule["action"] == "STOP"


def test_audit_executor_environment_refusal_is_zero_fit_and_retryable(tmp_path):
    from r1.c3 import b4f_consumers as CS
    from r1.c3 import d3c_audit_isolation as AI

    row = {"campaign_id": "openml_climate__s11300005",
           "task": "openml_climate", "start_seed": 11300005, "order": 4,
           "arm_order": ["L", "K", "P", "X"],
           "audit_seeds": list(range(11400001, 11400011))}
    attempt_id = f"{row['campaign_id']}__a01"
    attempt_root = tmp_path / "attempt"
    attempt_root.mkdir()
    policy = AI.PathPolicy(permitted_read_roots=[attempt_root, tmp_path],
                           permitted_write_roots=[attempt_root, tmp_path])
    consumers = CS.B4FConsumerBoundary(
        admission_unit_id=row["campaign_id"], attempt_id=attempt_id,
        unit_root=attempt_root, policy=policy)
    consumers.prepare_roots()
    charged = []
    cfg = {"schema": E.EXECUTOR_SCHEMA, "roster_row": row,
           "audit_runner": lambda *_a, **_k: (_ for _ in ()).throw(
               AssertionError("runner must not be called on environment refusal")),
           "audit_environment_probe": lambda: {"ok": False,
                                               "reason": "fixture interpreter missing"}}
    with pytest.raises(G.B4FEnvironmentRefusal):
        E.audit_executor(
            unit_id=row["campaign_id"], attempt_id=attempt_id,
            attempt_root=attempt_root, consumers=consumers,
            audit_fit=lambda **kw: charged.append(dict(kw)), limits=None,
            executor_config=cfg)
    assert charged == []
    assert (attempt_root / "audits" /
            f"environment-refusal-{attempt_id}.json").is_file()


def test_runner_settles_environment_refusal_zero_fit_and_allows_single_retry(tmp_path):
    row = {"campaign_id": "openml_climate__s11300005",
           "task": "openml_climate", "start_seed": 11300005, "order": 4,
           "arm_order": ["L", "K", "P", "X"],
           "audit_seeds": list(range(11400001, 11400011))}
    unit_id = row["campaign_id"]
    attempt_id = f"{unit_id}__a01"
    audit_state = tmp_path / "audit.json"

    def refuse_audit(**kwargs):
        raise G.B4FEnvironmentRefusal("fixture interpreter missing")

    runner = BR.B4FUnitRunner(
        unit_id=unit_id, attempt_id=attempt_id, host="c03-001-175.gridka.de",
        card="GPU-test-0001", attempt_root=tmp_path / "attempt",
        launch_root=tmp_path, roster_row=row,
        budget_state_path=tmp_path / "budget.json",
        storage_state_path=tmp_path / "storage.json",
        audit_state_path=audit_state,
        release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None, audit_executor=refuse_audit,
        executor_config={"schema": E.EXECUTOR_SCHEMA,
                         "proposer_manifest": {"proposer": {}},
                         "audit_environment_probe": lambda: {"ok": True}},
        deadman_poll_interval_s=0.05)
    runner.admit(host_free_bytes={"c03-001-175.gridka.de": 20 * G.GIB},
                 host_free_entries={"c03-001-175.gridka.de": 2_000_000},
                 now=time.monotonic(), acquired_at=time.monotonic())
    with pytest.raises(BR.B4FRunnerError):
        runner.execute()
    assert runner.audit_guard.state["fits_used"] == 0
    assert runner.audit_guard.state["units"][attempt_id]["status"] == "environment_refusal"
    assert runner.audit_guard.terminal_receipt(attempt_id)["status"] == "environment_refusal"
    assert runner.audit_guard.terminal_receipt(attempt_id)["fits"] == 0
    reloaded = G.B4FAuditGuard(audit_state)
    retry = reloaded.admit_unit(f"{unit_id}__a02", 1000.0, seeds=row["audit_seeds"])
    assert retry["admit"] is True


def test_proposer_manifest_required_for_launch_unit():
    with pytest.raises(BR.B4FRunnerError, match="proposer_manifest"):
        BR.B4FUnitRunner._require_proposer_manifest({"schema": E.EXECUTOR_SCHEMA})
    BR.B4FUnitRunner._require_proposer_manifest(
        {"schema": E.EXECUTOR_SCHEMA, "proposer_manifest": {"proposer": {}}})


def test_production_environment_probe_bound_produces_zero_fit_refusal(tmp_path, monkeypatch):
    from r1.c3 import b4f_consumers as CS
    from r1.c3 import d3c_audit_isolation as AI

    monkeypatch.setenv("B4F_AUDIT_PYTHON", sys.executable)
    monkeypatch.setenv("B4F_AUDIT_HARNESS_ROOT", str(REPO))
    monkeypatch.setenv("B4F_AUDIT_REQUIRED_MODULES", "json")
    ok = E.production_audit_environment_probe()
    assert ok["schema"] == E.AUDIT_ENVIRONMENT_PROBE_SCHEMA and ok["ok"] is True
    monkeypatch.setenv("B4F_AUDIT_PYTHON", str(tmp_path / "missing-python"))
    row = {"campaign_id": "openml_climate__s11300005",
           "task": "openml_climate", "start_seed": 11300005, "order": 4,
           "arm_order": ["L", "K", "P", "X"],
           "audit_seeds": list(range(11400001, 11400011))}
    attempt_id = f"{row['campaign_id']}__a01"
    attempt_root = tmp_path / "attempt"
    attempt_root.mkdir()
    policy = AI.PathPolicy(permitted_read_roots=[attempt_root, tmp_path],
                           permitted_write_roots=[attempt_root, tmp_path])
    consumers = CS.B4FConsumerBoundary(
        admission_unit_id=row["campaign_id"], attempt_id=attempt_id,
        unit_root=attempt_root, policy=policy)
    consumers.prepare_roots()
    charged = []
    cfg = {
        "schema": E.EXECUTOR_SCHEMA, "roster_row": row,
        "audit_runner": lambda *_a, **_k: (_ for _ in ()).throw(
            AssertionError("runner must not be called on environment refusal")),
        "audit_environment_probe": E.PRODUCTION_AUDIT_ENVIRONMENT_PROBE,
    }
    with pytest.raises(G.B4FEnvironmentRefusal, match="python"):
        E.audit_executor(
            unit_id=row["campaign_id"], attempt_id=attempt_id,
            attempt_root=attempt_root, consumers=consumers,
            audit_fit=lambda **kw: charged.append(dict(kw)), limits=None,
            executor_config=cfg)
    assert charged == []
    refusal = json.loads((attempt_root / "audits" /
                          f"environment-refusal-{attempt_id}.json").read_text())
    assert refusal["fits_started"] == 0 and refusal["label_read"] is False
    assert "python" in refusal["reason"]


def test_runner_production_probe_settles_zero_fit_environment_refusal(tmp_path, monkeypatch):
    monkeypatch.setenv("B4F_AUDIT_PYTHON", str(tmp_path / "missing-python"))
    monkeypatch.setenv("B4F_AUDIT_HARNESS_ROOT", str(REPO))
    monkeypatch.setenv("B4F_AUDIT_REQUIRED_MODULES", "json")
    row = {"campaign_id": "openml_climate__s11300005",
           "task": "openml_climate", "start_seed": 11300005, "order": 1,
           "arm_order": ["P", "K", "X", "L"],
           "audit_seeds": list(range(11400001, 11400011))}
    unit_id = row["campaign_id"]
    attempt_id = f"{unit_id}__a01"
    audit_state = tmp_path / "audit.json"
    cfg = {
        "schema": E.EXECUTOR_SCHEMA, "roster_row": row,
        "proposer_manifest": {"proposer": {}},
        "audit_runner": lambda *_a, **_k: [],
        "audit_environment_probe": E.PRODUCTION_AUDIT_ENVIRONMENT_PROBE,
    }
    runner = BR.B4FUnitRunner(
        unit_id=unit_id, attempt_id=attempt_id, host="c03-001-175.gridka.de",
        card="GPU-test-0001", attempt_root=tmp_path / "attempt",
        launch_root=tmp_path, roster_row=row,
        budget_state_path=tmp_path / "budget.json",
        storage_state_path=tmp_path / "storage.json",
        audit_state_path=audit_state,
        release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None, audit_executor=E.audit_executor,
        executor_config=cfg, deadman_poll_interval_s=0.05)
    runner.admit(host_free_bytes={"c03-001-175.gridka.de": 20 * G.GIB},
                 host_free_entries={"c03-001-175.gridka.de": 2_000_000},
                 now=time.monotonic(), acquired_at=time.monotonic())
    with pytest.raises(BR.B4FRunnerError):
        runner.execute()
    assert runner.audit_guard.state["fits_used"] == 0
    assert runner.audit_guard.state["units"][attempt_id]["status"] == "environment_refusal"
    assert runner.audit_guard.terminal_receipt(attempt_id)["fits"] == 0
    refusal = tmp_path / "attempt" / "audits" / f"environment-refusal-{attempt_id}.json"
    assert json.loads(refusal.read_text())["fits_started"] == 0


def test_runner_requires_executor_config_and_environment_probe(tmp_path):
    row = {"campaign_id": "digits_mlp__s11300001",
           "order": 1, "arm_order": ["P", "K", "X", "L"],
           "audit_seeds": list(range(11400001, 11400011))}
    common = dict(
        unit_id="digits_mlp__s11300001", attempt_id="digits_mlp__s11300001__a01",
        host="c03-001-175.gridka.de", card="GPU-test-0001",
        attempt_root=tmp_path / "attempt", launch_root=tmp_path,
        roster_row=row, budget_state_path=tmp_path / "budget.json",
        storage_state_path=tmp_path / "storage.json",
        release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        deadman_poll_interval_s=0.05)
    with pytest.raises(BR.B4FRunnerError, match="environment"):
        BR.B4FUnitRunner(
            **common, arm_executor=lambda **kw: None, audit_executor=lambda **kw: None,
            executor_config={"schema": E.EXECUTOR_SCHEMA,
                             "proposer_manifest": {"proposer": {}},
                             "audit_runner": lambda *_a, **_k: []})
    arms = []
    runner = BR.B4FUnitRunner(
        **common, arm_executor=lambda **kw: arms.append(kw),
        audit_executor=lambda **kw: None, executor_config=None)
    runner.admit(host_free_bytes={"c03-001-175.gridka.de": 20 * G.GIB},
                 host_free_entries={"c03-001-175.gridka.de": 2_000_000},
                 now=time.monotonic(), acquired_at=time.monotonic())
    with pytest.raises(BR.B4FRunnerError, match="executor_config"):
        runner.execute()
    assert arms == []
    with pytest.raises(BR.B4FRunnerError, match="executor_config"):
        runner.admit_audit_unit(now=time.monotonic())
