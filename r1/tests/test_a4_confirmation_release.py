"""Synthetic tests for the single-use §4A confirmation release wrapper (local/20261218-60).

All fixtures are synthetic: a test roster, scripted synthetic audits, synthetic
attempts/exports and temporary Git remotes.  No real root, model, campaign,
audit fit, protected read or launch is used.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import a4_confirmation_analysis as CA
from r1.c3 import a4_confirmation_exports as EX
from r1.c3 import a4_confirmation_release as CR
from r1.c3 import a4_confirmation_roster as RO
from r1.c3 import a4_exposure_map as EM
from r1.c3 import a4_pilot_batch as PB
from r1.c3 import features
from r1.c3 import p3_split
from r1.c3.d3.snapshots import config_sha256
from r1.tests import test_a4_confirmation_exports as EXT

PLAN_TEXT = (
    "## 10. Open decisions\n\n"
    "### 18 December 2026 — synthetic release wrapper check\n\n"
    "| ID | Decision |\n"
    "|---|---|\n"
    "| R1-B-4A-CONFIRMATION | Synthetic test row; no authority. |\n"
)
CONSTANTS_REL = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
AUDIT_JOB = "pbc-synthetic-60-audit"


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=str(cwd), check=True, capture_output=True, text=True).stdout.strip()


def _json_bytes(obj) -> bytes:
    return (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()


def _pins_doc(root: Path, copy_root: Path, roster: dict, roster_file_sha: str,
              constants_sha: str) -> tuple[dict, dict]:
    """Build a minimal but fully valid confirmation pin pair for the synthetic root."""
    support = root / "support"
    support.mkdir(parents=True, exist_ok=True)
    x_model = support / "x_model.json"
    x_model.write_bytes(b'{"schema":"x","value":1}\n')
    donor = support / "donor.json"
    donor.write_bytes(b'{"donor":1}\n')
    folds = support / "folds.json"
    folds.write_bytes(b'{"folds":1}\n')
    model = support / "gemma.gguf"
    model.write_bytes(b"model-bytes")
    server = support / "llama-server"
    server.write_bytes(b"server-bytes")
    from r1.scripts.c3_env_replay import tree_digest
    cache_root = support / "data_cache_root"
    cache_trees = {}
    for node in ("openml_breast_w", "openml_climate", "openml_credit_approval",
                 "openml_ionosphere", "openml_sonar"):
        d = cache_root / node / "data_cache"
        d.mkdir(parents=True, exist_ok=True)
        (d / "payload.csv").write_text(f"{node}\n", encoding="utf-8")
        cache_trees[node] = tree_digest(d)
    route_env = {"python": "/opt/worker/bin/python3", "prefix": "/opt/worker",
                 "packages": {"numpy": "2.4.4", "pandas": "3.0.3",
                              "scikit-learn": "1.8.0", "scipy": "1.17.1"},
                 "package_list_sha256": "e" * 64}

    def d3_template(stage: str, arms: list[str]) -> dict:
        return {
            "schema": "r1_d3_campaign_manifest/v1", "stage": stage,
            "campaign_model": "NVIDIA L40S",
            "campaign_model_source": {"path": "docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_20261126.md",
                                      "sha256": "b" * 64},
            "proposer": {"model": "gemma4_31b", "alias": "gemma4_31b",
                         "base_url": "http://127.0.0.1:18087/v1",
                         "model_sha256": _sha(model.read_bytes()),
                         "schema": "manager_proposal/v1", "temperature": 0.2,
                         "thinking": False},
            "harness_commit": "9bb416805175149eb87b71f28d77530572aa4bce",
            "constants": {"path": CONSTANTS_REL, "sha256": constants_sha},
            "noise": {"path": "results/r1/noise/D28_REPAIR_20261027/summary.json",
                      "sha256": "c" * 64},
            "predeclaration": {"path": "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261122.md",
                               "sha256": "d" * 64},
            "split": {"path": "r1/c3/splits/c3_p3_split_v1.json", "sha256": "f" * 64},
            "W": 20, "llm_cap": 80, "trial_budget": 80,
            "memory_mode": "append_only_summary",
            "verify_runs": 2, "verify_seed_base": 20000, "verify_split_policy": "vary",
            "nodes": ["digits_mlp", "openml_breast_w", "openml_climate",
                      "openml_credit_approval", "openml_ionosphere", "openml_sonar",
                      "tabular_mlp"],
            "arms": arms,
            "data_cache_root": str(cache_root),
            "route": {"llama_server_sha256": _sha(server.read_bytes()),
                      "environment": route_env},
        }

    first = roster["starts"][0]
    first_ids = [f"{first['campaign_id']}:{arm}" for arm in first["arm_order"]]
    all_ids = [f"{start['campaign_id']}:{arm}"
               for start in roster["starts"] for arm in start["arm_order"]]
    limits = {
        "pair_hours_first": 100.0, "pair_hours_retry": 10.0,
        "charged_runs_first": 1000, "charged_runs_retry": 100,
        "manager_requests_first": 4000, "manager_requests_retry": 400,
        "audit_fits": 5000, "audit_cpu_hours": 10.0,
        "bounded_pair_hours_per_campaign": 100.0 / 336,
        "manager_request_timeout_s": 600.0, "max_attempts": 2,
    }
    doc = {
        "schema": PB.PINS_SCHEMA, "code_commit": "18d745b3a59b97f127e8bbd3045a2fde255e9e91",
        "d3": d3_template("b", ["A3", "A5"]),
        "d3_templates": {"L": d3_template("a", ["A0", "A0R", "A1", "A2", "FIXR3",
                                                "EGATE", "LADDER"])},
        "d3_templates_note": "synthetic L template",
        "audit_worker": {
            "worker_python": route_env["python"], "worker_prefix": route_env["prefix"],
            "worker_versions": dict(route_env["packages"]),
            "package_list_sha256": route_env["package_list_sha256"],
        },
        "audit_data_caches": {"root": str(cache_root), "tree_sha256": cache_trees},
        "audit_thread_vars": {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                              "OPENBLAS_NUM_THREADS": "1",
                              "NUMEXPR_NUM_THREADS": "1"},
        "a4_pins": {
            "sidecar": {"url": "http://127.0.0.1:18088", "expected_digest": "a" * 64},
            "x_model": {"path": str(x_model), "sha256": _sha(x_model.read_bytes())},
        },
        "runtime": {
            "proposer_model_path": str(model), "proposer_server_path": str(server),
            "sidecar_health_url": "http://127.0.0.1:18088/health",
            "proposer_health_url": "http://127.0.0.1:18087/health",
        },
        "memory": {
            "proposer_gpu_uuid": "GPU-proposer", "sidecar_gpu_uuid": "GPU-sidecar",
            "proposer_min_free_mib": 23608, "sidecar_min_free_mib": 11390,
            "proposer_running_min_free_mib": 2048,
            "sidecar_running_min_free_mib": 2048, "poll_seconds": 1.0,
        },
        "limits": limits,
        "bindings": {
            "x_model": {"path": str(x_model), "sha256": _sha(x_model.read_bytes())},
            "donor_counts": {"path": str(donor), "sha256": _sha(donor.read_bytes())},
            "folds": {"path": str(folds), "sha256": _sha(folds.read_bytes())},
            "seed_registry": {"path": str(root / "roster.json"),
                              "sha256": roster_file_sha},
        },
        "admissible_campaign_ids": all_ids,
        "first_pair_campaign_ids": first_ids,
        "repo_root": str(root / "src"),
        "harness_root": str(support / "harness"),
        "observed_path": str(support / "observed.json"),
        "durable_root": str(root),
        "durable_copy_root": str(copy_root),
        "allowed_durable_roots": [str(root), str(copy_root)],
        "batch_output_root": str(root / "batch-output"),
        "lease_lock_dir": str(root / "r1_locks"),
        "lease_record_dir": str(root / "lease-records"),
        "lease_scope": "synthetic release fixture",
        "cpu_affinity": "80-87", "cpu_affinity_list": list(range(80, 88)),
        "launch_wrapper": {"path": str(support / "launch_wrapper.py"),
                           "sha256": "1" * 64},
        "lease_runner": {"path": str(support / "lease_runner.py"),
                         "sha256": "2" * 64},
        "clientdeps": {"file_count": 1, "list_path": str(support / "clientdeps.sha256"),
                       "path": str(support / "clientdeps"), "sha256": "3" * 64},
    }
    first_doc = copy.deepcopy(doc)
    first_doc["admissible_campaign_ids"] = list(first_ids)
    first_doc["first_pair_campaign_ids"] = list(first_ids)
    first_doc["limits"]["audit_fits"] = 40
    assert PB.validate_pins(doc, roster=roster) is not None
    assert PB.validate_pins(first_doc, roster=roster) is not None
    return doc, first_doc


def _make_fixture(tmp_path: Path, *, copy_exists: bool = True,
                  main_plan_text: str = PLAN_TEXT) -> dict:
    roster = RO.build_confirmation_roster(112)
    audits = CA._synthetic_audits(roster, effect=0.5, variance=0.02)
    mlp_start = {"train.py": "MAX_ITER = 40\nALPHA = 1e-4\n"}
    openml_start = {
        "config.yaml": (
            "model_type: logistic_regression\nC: 0.15\nmax_depth: 5\n"
            "scaler: standard\nclass_weight: balanced\nn_estimators: 100\n"
            "learning_rate: 0.05\nimputer: most_frequent\nmax_iter: 1000\n")
    }
    mlp_edits = (
        ("kept", {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}),
        ("discarded", {"symbol": "ALPHA", "old": "1e-4", "new": "1e-5", "path": "train.py"}),
        ("skipped", {"symbol": "BATCH_SIZE", "old": "64", "new": "32", "path": "train.py"}),
    )
    openml_edits = (
        ("kept", {"symbol": "C", "old": "0.15", "new": "0.3", "path": "config.yaml"}),
        ("discarded", {"symbol": "max_depth", "old": "5", "new": "7", "path": "config.yaml"}),
        ("skipped", {"symbol": "n_estimators", "old": "100", "new": "200",
                     "path": "config.yaml"}),
    )

    def node_start(task: str) -> dict[str, str]:
        return dict(openml_start if task.startswith("openml_") else mlp_start)

    def node_edits(task: str):
        return openml_edits if task.startswith("openml_") else mlp_edits

    start_sha_by_cid = {
        start["campaign_id"]: config_sha256(node_start(start["task"]))
        for start in roster["starts"]
    }
    for row in audits["starts"]:
        key = f"{row['node']}__s{row['start_seed']}"
        row["config_sha256"] = start_sha_by_cid[key]
    for rec in audits["campaigns"]:
        rec["start_config_sha256"] = start_sha_by_cid[rec["campaign_id"]]
        rec["final_config_sha256"] = config_sha256(
            features.apply_edit(node_start(rec["node"]), node_edits(rec["node"])[0][1]))
    plan = CA._synthetic_plan(roster, audits)
    plan_by_key = {(row["campaign_id"], row["arm"]): row for row in plan["campaigns"]}

    root = (tmp_path / "root").resolve()
    copy_root = (tmp_path / "copy").resolve()
    root.mkdir(parents=True)
    support = root / "support"
    support.mkdir()
    batch_out = root / "batch-output"
    batch_out.mkdir()

    for start in roster["starts"]:
        seed_value = start["start_seed"]
        task = start["task"]
        start_cfg = node_start(task)
        edit1_kept, edit1 = node_edits(task)[0]
        _, edit2 = node_edits(task)[1]
        _, edit3 = node_edits(task)[2]
        row1 = EXT._ledger_row(1, "kept", seed=seed_value, structured_edit=edit1)
        row2 = EXT._ledger_row(2, "discarded", seed=seed_value, structured_edit=edit2)
        row3 = EXT._ledger_row(3, "skipped", seed=seed_value, worker_mode="control_plane",
                               skip_reason="prior_no_gain", structured_edit=edit3,
                               execution="failed", validity="invalid", metrics={})
        rows = [row1, row2, row3]
        final_cfg = features.apply_edit(start_cfg, edit1)
        for arm in ("F", "X", "L"):
            adir, terminal = EXT._write_attempt(
                batch_out / "fixture-attempts", roster, start, arm,
                ledger_rows=rows, ended_on="no_fundable_candidate", status="COMPLETE",
                final_config=final_cfg,
                terminal_spending={"worker_runs": 2, "manager_requests": 0,
                                   "reconciled": True})
            cdir = adir / "chunk" / "campaigns" / start["campaign_id"]
            snapshot_path = cdir / "snapshots" / "final.json"
            snapshot = json.loads(snapshot_path.read_bytes())
            snapshot["start_config"] = start_cfg
            snapshot["incumbent_config"] = final_cfg
            snapshot["config_sha256"] = config_sha256(final_cfg)
            snapshot_path.write_bytes(
                (json.dumps(snapshot, sort_keys=True) + "\n").encode())
            shadow_path = cdir / "shadow.jsonl"
            shadow_path.write_bytes(b"")
            start_sha = config_sha256(start_cfg)
            terminal["start_files_sha256"] = start_sha
            terminal["prediction_ledger_sha256"] = _sha(
                (cdir / "a4_ledger.jsonl").read_bytes())
            terminal["ledger_sha256"] = terminal["prediction_ledger_sha256"]
            terminal["shadow_sha256"] = _sha(shadow_path.read_bytes())
            terminal["final_snapshot_sha256"] = _sha(
                snapshot_path.read_bytes())
            terminal["audit_seeds"] = list(start["audit_seeds"])
            terminal["arm_order"] = list(start["arm_order"])
            terminal["repetition"] = 0
            (adir / "terminal.json").write_bytes(_json_bytes(terminal))
            plan_row = plan_by_key[(start["campaign_id"], arm)]
            plan_row["attempt"] = 1
            plan_row["terminal_status"] = "COMPLETE"
            plan_row["manifest_sha256"] = terminal["manifest_sha256"]
            plan_row["start_files_sha256"] = start_sha
            plan_row["prediction_ledger_sha256"] = terminal["prediction_ledger_sha256"]
            plan_row["shadow_sha256"] = terminal["shadow_sha256"]
            plan_row["repetition"] = 0
            plan_row["configs"][0]["config_sha256"] = start_sha
            plan_row["configs"][1]["final_snapshot_sha256"] = \
                terminal["final_snapshot_sha256"]

    plan_raw = CA._raw_json(plan)
    plan_sha = _sha(plan_raw)
    audits["plan_sha256"] = plan_sha
    audits["plan_canonical_sha256"] = hashlib.sha256(
        json.dumps(plan, sort_keys=True, separators=(",", ":"),
                   allow_nan=False).encode()).hexdigest()
    audits_raw = CA._raw_json(audits)
    audits_sha = _sha(audits_raw)
    sums = {"audit_records.json": audits_sha}
    constants = {"nodes": {task: {"sigma_node": 1.0} for task in CA.TASKS}}
    constants_raw = CA._raw_json(constants)
    constants_sha = _sha(constants_raw)
    pins = {"d3": {"constants": {"path": "constants.json", "sha256": constants_sha},
                   "nodes": list(CA.TASKS)}}
    raws = {
        "plan": plan_raw, "audits": audits_raw, "constants": constants_raw,
        "pins": CA._raw_json(pins), "roster": CA._raw_json(roster),
    }
    roster_raw = raws["roster"]
    roster_file_sha = _sha(roster_raw)

    config = {
        "schema": CA.CONFIG_SCHEMA, "bootstrap_seed": 17, "bootstrap_replicates": 4,
        "practical_margin": 0.20, "metric_bounds": None,
        "metric_bounds_source": "synthetic release fixture",
    }
    config_raw = _json_bytes(config)
    prediction_doc = {
        "schema": "paperb_a4_confirmation_prediction/v1",
        "case": "synthetic-confirmation-fixture",
        "roster_file_sha256": roster_file_sha,
        "starts_per_task": int(roster["starts_per_task"]),
        "practical_margin": 0.20,
        "prediction": "theta > 0",
        "recorded_before": "synthetic fixture only",
    }
    prediction_raw = _json_bytes(prediction_doc)

    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "--bare", "-q", str(origin)], check=True)
    seed = tmp_path / "seed"
    seed.mkdir()
    _git(seed, "init", "-q", "-b", "main")
    _git(seed, "config", "user.email", "test@example.invalid")
    _git(seed, "config", "user.name", "Test")
    plan_dir = seed / "docs" / "r1"
    plan_dir.mkdir(parents=True)
    (plan_dir / "PLAN.md").write_text(main_plan_text, encoding="utf-8")
    const_path = seed / CONSTANTS_REL
    const_path.parent.mkdir(parents=True)
    const_path.write_bytes(raws["constants"])
    _git(seed, "add", ".")
    _git(seed, "commit", "-q", "-m", "main")
    _git(seed, "remote", "add", "origin", str(origin))
    _git(seed, "push", "-q", "origin", "main")

    _git(seed, "checkout", "-q", "-b", "coord/coordinator")
    prediction_path = seed / CR.PUBLISHED_PREDICTION_PATH
    prediction_path.parent.mkdir(parents=True, exist_ok=True)
    prediction_path.write_bytes(prediction_raw)
    config_path = seed / CR.PUBLISHED_ANALYSIS_CONFIG_PATH
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_bytes(config_raw)
    _git(seed, "add", ".")
    _git(seed, "commit", "-q", "-m", "prediction and analysis config")
    prediction_commit = _git(seed, "rev-parse", "HEAD")

    forecast_rel = "reports/synthetic/forecast-digests.json"
    forecast_raw = _json_bytes({
        "schema": "paperb_a4_forecast_digests/v1", "job_id": "synthetic-release",
        "entries": [], "entry_count": 0, "note": "synthetic fixture only",
    })
    forecast_path = seed / forecast_rel
    forecast_path.parent.mkdir(parents=True, exist_ok=True)
    forecast_path.write_bytes(forecast_raw)
    _git(seed, "add", ".")
    _git(seed, "commit", "-q", "-m", "forecast digests")
    forecast_commit = _git(seed, "rev-parse", "HEAD")

    (root / "roster.json").write_bytes(roster_raw)
    (root / "forecast-digests.json").write_bytes(forecast_raw)

    audit_dir = root / "audit" / AUDIT_JOB
    out = audit_dir / "out"
    out.mkdir(parents=True)
    plan_raw = raws["plan"]
    audits_raw = raws["audits"]
    (audit_dir / "audit-plan.json").write_bytes(plan_raw)
    (out / "audit_records.json").write_bytes(audits_raw)
    sums_raw = f"{_sha(audits_raw)}  audit_records.json\n".encode()
    (out / "SHA256SUMS").write_bytes(sums_raw)
    state = {
        "schema": "paperb_a4_audit_fits_state/v1", "fits_started": 100,
        "fits_limit": 5000, "charged_cpu_seconds": 100.0,
        "whole_audit_repeat_used": False,
    }
    (out / "audit_fits_state.json").write_bytes(_json_bytes(state))
    plan_doc = json.loads(plan_raw)
    plan_canonical = hashlib.sha256(
        json.dumps(plan_doc, sort_keys=True, separators=(",", ":"),
                   allow_nan=False).encode()).hexdigest()
    seal_doc = {
        "schema": "paperb_a4_audit_seal/v1", "job_id": AUDIT_JOB,
        "created_utc": "2026-12-18T00:00:00Z",
        "audit_records_path": "out/audit_records.json",
        "audit_records_bytes": len(audits_raw),
        "audit_records_sha256": _sha(audits_raw),
        "audit_sums_path": "out/SHA256SUMS",
        "audit_sums_bytes": len(sums_raw),
        "audit_sums_sha256": _sha(sums_raw),
        "audit_plan_path": "audit-plan.json",
        "audit_plan_bytes": len(plan_raw),
        "audit_plan_sha256": _sha(plan_raw),
        "audit_plan_canonical_sha256": plan_canonical,
        "forecast_digests_commit": forecast_commit,
        "forecast_digests_path": forecast_rel,
        "forecast_digests_sha256": _sha(forecast_raw),
        "constants_path": CONSTANTS_REL,
        "constants_sha256": constants_sha,
        "note": "digests only; synthetic fixture",
    }
    seal_raw = _json_bytes(seal_doc)
    (audit_dir / "audit-seal.json").write_bytes(seal_raw)
    seal_rel = "reports/synthetic/audit-seal.json"
    seal_seed_path = seed / seal_rel
    seal_seed_path.parent.mkdir(parents=True, exist_ok=True)
    seal_seed_path.write_bytes(seal_raw)
    _git(seed, "add", ".")
    _git(seed, "commit", "-q", "-m", "audit seal")
    seal_commit = _git(seed, "rev-parse", "HEAD")
    _git(seed, "push", "-q", "origin", "coord/coordinator")
    subprocess.run(["git", "--git-dir", str(origin), "symbolic-ref", "HEAD",
                    "refs/heads/main"], check=True)
    _git(tmp_path, "clone", "-q", "-b", "main", str(origin), str(root / "src"))

    pins_full, pins_first = _pins_doc(root, copy_root, roster, roster_file_sha,
                                      constants_sha)
    pins_full_raw = _json_bytes(pins_full)
    pins_first_raw = _json_bytes(pins_first)
    (root / "pins-full.json").write_bytes(pins_full_raw)
    (root / "pins-first-pair.json").write_bytes(pins_first_raw)

    batch_doc = {
        "schema": PB.RESULT_SCHEMA, "status": "COMPLETE", "stop_reason": None,
        "pins_sha256": _sha(pins_full_raw),
        "usage": {
            "pair_hours_first": 1.0, "pair_hours_retry": 0.0,
            "charged_runs_first": 672, "charged_runs_retry": 0,
            "manager_requests_first": 0, "manager_requests_retry": 0,
            "audit_fits": 4480,
        },
    }
    (batch_out / "batch_result.json").write_bytes(_json_bytes(batch_doc))

    opportunities = EX.extract_opportunities(
        roster, [batch_out], arms=("F", "X"), plan_text=PLAN_TEXT)
    row0 = opportunities[0]
    insts = p3_split.load(p3_split.V2_PATH)["t0"]["nodes"][row0["node"]]["train"]
    input_path = tmp_path / "train_inputs.jsonl"
    input_raw = (json.dumps({
        "proposal_id": "release:t", "instance": insts[0],
        "node": row0["node"], "prompt": row0["prompt"],
    }, sort_keys=True, separators=(",", ":")) + "\n").encode()
    input_path.write_bytes(input_raw)
    map_doc = EM.build_map([("release_train", str(input_path), _sha(input_raw))])
    map_raw = _json_bytes(map_doc)
    (root / "exposure_map.json").write_bytes(map_raw)
    (root / "config.json").write_bytes(config_raw)

    CR.PUBLISHED_PREDICTION_COMMIT = prediction_commit
    CR.PUBLISHED_PREDICTION_SHA256 = _sha(prediction_raw)
    CR.PUBLISHED_ANALYSIS_CONFIG_SHA256 = _sha(config_raw)

    if copy_exists:
        shutil.copytree(root, copy_root, dirs_exist_ok=True)
    return {
        "root": root, "copy_root": copy_root, "seed": seed,
        "roster": roster, "seal_spec": f"{seal_commit}:{seal_rel}",
        "seal_sha": _sha(seal_raw),
        "roster_file_sha": roster_file_sha,
        "pins_full_sha": _sha(pins_full_raw),
        "pins_first_sha": _sha(pins_first_raw),
        "map_sha": _sha(map_raw),
        "audit_dir": audit_dir,
        "prediction_commit": prediction_commit,
        "prediction_sha": _sha(prediction_raw),
        "config_sha": _sha(config_raw),
    }


def _args(f: dict, *, root: Path | None = None, job_id: str = "release-job-1",
          config: Path | None = None, map_path: Path | None = None) -> list[str]:
    root = Path(root) if root is not None else f["root"]
    cfg = Path(config) if config is not None else root / "config.json"
    mp = Path(map_path) if map_path is not None else root / "exposure_map.json"
    return [
        "--root", str(root), "--job-id", job_id,
        "--seal-commit", f["seal_spec"],
        "--expected-roster-sha256", f["roster_file_sha"],
        "--expected-pins-full-sha256", f["pins_full_sha"],
        "--expected-pins-first-pair-sha256", f["pins_first_sha"],
        "--expected-root", str(f["root"]),
        "--expected-copy-root", str(f["copy_root"]),
        "--config", str(cfg),
        "--exposure-map", str(mp),
        "--expected-map-sha256", f["map_sha"],
    ]


def _binding_prelude(f: dict) -> str:
    return (
        "from r1.c3 import a4_confirmation_release as CR\n"
        f"CR.PUBLISHED_PREDICTION_COMMIT = {f['prediction_commit']!r}\n"
        f"CR.PUBLISHED_PREDICTION_SHA256 = {f['prediction_sha']!r}\n"
        f"CR.PUBLISHED_ANALYSIS_CONFIG_SHA256 = {f['config_sha']!r}\n"
    )


def _no_outputs(f: dict, root: Path | None = None) -> None:
    root = Path(root) if root is not None else f["root"]
    assert not (root / CR.CONSUMPTION_FILENAME).exists()
    assert not (root / CR.ANALYSIS_RESULT_REL).exists()
    assert not (root / CR.RELEASE_RECEIPT_REL).exists()
    assert not (root / CR.EXPORTS_DIR_REL).exists()


def test_seal_mismatch_refuses_before_consumption(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    audit_dir = f["audit_dir"]
    targets = [
        audit_dir / "out" / "audit_records.json",
        audit_dir / "out" / "SHA256SUMS",
        audit_dir / "audit-plan.json",
        f["root"] / "src" / CONSTANTS_REL,
        f["root"] / "forecast-digests.json",
    ]
    for path in targets:
        original = path.read_bytes()
        try:
            path.write_bytes(original + b" ")
            rc = CR.main(_args(f, job_id="seal-mismatch"))
            assert rc == 2
            out = capsys.readouterr().out
            assert "STOP: release_seal_mismatch" in out
            _no_outputs(f)
            assert not (f["copy_root"] / CR.CONSUMPTION_FILENAME).exists()
        finally:
            path.write_bytes(original)


def test_missing_plan_row_refuses_before_consumption(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    _git(f["seed"], "checkout", "-q", "main")
    (f["seed"] / "docs" / "r1" / "PLAN.md").write_text(
        "## 10. Open decisions\n\nno confirmation row\n", encoding="utf-8")
    _git(f["seed"], "add", "docs/r1/PLAN.md")
    _git(f["seed"], "commit", "-q", "-m", "remove plan row")
    _git(f["seed"], "push", "-q", "origin", "main")
    assert CR.main(_args(f, job_id="plan-missing")) == 2
    assert "STOP: release_plan_missing" in capsys.readouterr().out
    _no_outputs(f)
    assert not (f["copy_root"] / CR.CONSUMPTION_FILENAME).exists()


def test_spend_over_limit_refuses_before_consumption(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    batch_path = f["root"] / "batch-output" / "batch_result.json"
    batch_original = batch_path.read_bytes()
    batch = json.loads(batch_original)
    batch["usage"]["charged_runs_first"] = 999999
    batch_path.write_bytes(_json_bytes(batch))
    assert CR.main(_args(f, job_id="spend-batch")) == 2
    assert "STOP: release_spend_over_limit" in capsys.readouterr().out
    _no_outputs(f)
    batch_path.write_bytes(batch_original)

    state_path = f["audit_dir"] / "out" / "audit_fits_state.json"
    state_original = state_path.read_bytes()
    state = json.loads(state_original)
    state["charged_cpu_seconds"] = 999999999.0
    state_path.write_bytes(_json_bytes(state))
    assert CR.main(_args(f, job_id="spend-audit")) == 2
    assert "STOP: release_spend_over_limit" in capsys.readouterr().out
    _no_outputs(f)
    state_path.write_bytes(state_original)


def test_second_call_with_another_job_id_refused(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    assert CR.main(_args(f, job_id="first-job")) == 0
    capsys.readouterr()
    result_before = (f["root"] / CR.ANALYSIS_RESULT_REL).read_bytes()
    receipt_before = (f["root"] / CR.RELEASE_RECEIPT_REL).read_bytes()
    assert CR.main(_args(f, job_id="second-job")) == 2
    assert "STOP: release_already_consumed" in capsys.readouterr().out
    assert (f["root"] / CR.ANALYSIS_RESULT_REL).read_bytes() == result_before
    assert (f["root"] / CR.RELEASE_RECEIPT_REL).read_bytes() == receipt_before
    consume = json.loads((f["root"] / CR.CONSUMPTION_FILENAME).read_bytes())
    assert consume["job_id"] == "first-job"


def test_second_call_from_copy_root_refused(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    assert CR.main(_args(f, job_id="first-job")) == 0
    capsys.readouterr()
    assert (f["copy_root"] / CR.CONSUMPTION_FILENAME).is_file()
    assert CR.main(_args(f, root=f["copy_root"], job_id="copy-call")) == 2
    assert "STOP: release_already_consumed" in capsys.readouterr().out
    assert not (f["copy_root"] / CR.ANALYSIS_RESULT_REL).exists()
    assert not (f["copy_root"] / CR.RELEASE_RECEIPT_REL).exists()


def test_crash_after_consumption_before_receipt_refuses_afterwards(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    script = tmp_path / "crash_release.py"
    script.write_text(
        "import os, signal, sys\n"
        + _binding_prelude(f)
        + "def boom(ctx, plan_row):\n"
        "    os.kill(os.getpid(), signal.SIGKILL)\n"
        "CR._run_analysis = boom\n"
        "raise SystemExit(CR.main(sys.argv[1:]))\n",
        encoding="utf-8")
    repo_root = Path(__file__).resolve().parents[2]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo_root) + os.pathsep + env.get("PYTHONPATH", "")
    proc = subprocess.run(
        [sys.executable, str(script), *_args(f, job_id="crash-job")],
        cwd=str(repo_root), env=env, capture_output=True, text=True)
    assert proc.returncode < 0
    for root in (f["root"], f["copy_root"]):
        consume_path = root / CR.CONSUMPTION_FILENAME
        assert consume_path.is_file()
        doc = json.loads(consume_path.read_bytes())
        assert doc["job_id"] == "crash-job"
        assert doc["seal_digest"] == f["seal_sha"]
        assert doc["time_utc"] and doc["boot_id"]
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()
    assert not (f["root"] / CR.ANALYSIS_RECEIPT_REL).exists()
    assert CR.main(_args(f, job_id="after-crash")) == 2
    assert "STOP: release_already_consumed" in capsys.readouterr().out
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()


def test_copy_probe_timeout_leaves_no_record_and_retry_allowed(tmp_path, capsys, monkeypatch):
    f = _make_fixture(tmp_path)
    calls = {"analysis": False, "exports": False}

    def boom_analysis(ctx, plan_row):
        calls["analysis"] = True
        raise AssertionError("analysis must not run after copy probe failure")

    def boom_exports(ctx, plan_row):
        calls["exports"] = True
        raise AssertionError("exports must not run after copy probe failure")

    def planted_hang(target):
        time.sleep(5)

    with monkeypatch.context() as m:
        m.setattr(CR, "_run_analysis", boom_analysis)
        m.setattr(CR, "_run_exports", boom_exports)
        m.setattr(CR, "COPY_IO_TIMEOUT_SECONDS", 0.2)
        m.setattr(CR, "_probe_copy_root_once", planted_hang)
        assert CR.main(_args(f, job_id="probe-timeout")) == 2
        assert "STOP: release_copy_probe_failed" in capsys.readouterr().out
    assert calls == {"analysis": False, "exports": False}
    for r in (f["root"], f["copy_root"]):
        assert not (r / CR.CONSUMPTION_FILENAME).exists()
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()
    assert not (f["root"] / CR.RELEASE_RECEIPT_REL).exists()
    assert CR.main(_args(f, job_id="probe-retry")) == 0
    for r in (f["root"], f["copy_root"]):
        assert (r / CR.CONSUMPTION_FILENAME).is_file()


def test_copy_probe_failure_missing_copy_root_leaves_no_record(tmp_path, capsys):
    f = _make_fixture(tmp_path, copy_exists=False)
    assert CR.main(_args(f, job_id="copy-missing")) == 2
    assert "STOP: release_copy_probe_failed" in capsys.readouterr().out
    for r in (f["root"], f["copy_root"]):
        assert not (r / CR.CONSUMPTION_FILENAME).exists()
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()
    assert not (f["root"] / CR.RELEASE_RECEIPT_REL).exists()


def test_copy_write_failure_leaves_no_record_and_retry_allowed(tmp_path, capsys, monkeypatch):
    f = _make_fixture(tmp_path)
    real_write = CR._atomic_write_consumption_file
    calls = {"analysis": False, "exports": False}

    def planted_failure(target, raw):
        if Path(target) == f["copy_root"]:
            raise OSError("planted copy write failure")
        return real_write(target, raw)

    def boom_analysis(ctx, plan_row):
        calls["analysis"] = True
        raise AssertionError("analysis must not run after copy write failure")

    def boom_exports(ctx, plan_row):
        calls["exports"] = True
        raise AssertionError("exports must not run after copy write failure")

    with monkeypatch.context() as m:
        m.setattr(CR, "_atomic_write_consumption_file", planted_failure)
        m.setattr(CR, "_run_analysis", boom_analysis)
        m.setattr(CR, "_run_exports", boom_exports)
        assert CR.main(_args(f, job_id="copy-fail")) == 2
        assert "STOP: release_copy_write_failed" in capsys.readouterr().out
    assert calls == {"analysis": False, "exports": False}
    for r in (f["root"], f["copy_root"]):
        assert not (r / CR.CONSUMPTION_FILENAME).exists()
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()
    assert not (f["root"] / CR.RELEASE_RECEIPT_REL).exists()
    assert CR.main(_args(f, job_id="copy-fail-retry")) == 0
    for r in (f["root"], f["copy_root"]):
        assert (r / CR.CONSUMPTION_FILENAME).is_file()


def test_copy_write_timeout_leaves_no_record_and_retry_allowed(tmp_path, capsys, monkeypatch):
    f = _make_fixture(tmp_path)
    calls = {"analysis": False, "exports": False}

    def planted_hang(target, raw):
        time.sleep(5)

    def boom_analysis(ctx, plan_row):
        calls["analysis"] = True
        raise AssertionError("analysis must not run after copy write timeout")

    def boom_exports(ctx, plan_row):
        calls["exports"] = True
        raise AssertionError("exports must not run after copy write timeout")

    with monkeypatch.context() as m:
        m.setattr(CR, "COPY_IO_TIMEOUT_SECONDS", 0.2)
        m.setattr(CR, "_atomic_write_consumption_file", planted_hang)
        m.setattr(CR, "_run_analysis", boom_analysis)
        m.setattr(CR, "_run_exports", boom_exports)
        assert CR.main(_args(f, job_id="copy-timeout")) == 2
        assert "STOP: release_copy_write_failed" in capsys.readouterr().out
    assert calls == {"analysis": False, "exports": False}
    for r in (f["root"], f["copy_root"]):
        assert not (r / CR.CONSUMPTION_FILENAME).exists()
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()
    assert not (f["root"] / CR.RELEASE_RECEIPT_REL).exists()
    assert CR.main(_args(f, job_id="copy-timeout-retry")) == 0
    for r in (f["root"], f["copy_root"]):
        assert (r / CR.CONSUMPTION_FILENAME).is_file()


def test_kill_between_copy_and_run_records_is_consumed(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    script = tmp_path / "kill_between_records.py"
    script.write_text(
        "import os, signal, sys\n"
        + _binding_prelude(f)
        + "def boom(target, raw):\n"
        "    os.kill(os.getpid(), signal.SIGKILL)\n"
        "CR._write_run_consumption_record = boom\n"
        "raise SystemExit(CR.main(sys.argv[1:]))\n",
        encoding="utf-8")
    repo_root = Path(__file__).resolve().parents[2]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo_root) + os.pathsep + env.get("PYTHONPATH", "")
    proc = subprocess.run(
        [sys.executable, str(script), *_args(f, job_id="kill-between")],
        cwd=str(repo_root), env=env, capture_output=True, text=True)
    assert proc.returncode < 0
    assert (f["copy_root"] / CR.CONSUMPTION_FILENAME).is_file()
    assert not (f["root"] / CR.CONSUMPTION_FILENAME).exists()
    doc = json.loads((f["copy_root"] / CR.CONSUMPTION_FILENAME).read_bytes())
    assert doc["job_id"] == "kill-between"
    assert doc["seal_digest"] == f["seal_sha"]
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()
    assert not (f["root"] / CR.RELEASE_RECEIPT_REL).exists()
    assert CR.main(_args(f, job_id="after-between")) == 2
    assert "STOP: release_already_consumed" in capsys.readouterr().out
    assert CR.main(_args(f, root=f["copy_root"], job_id="copy-after-between")) == 2
    assert "STOP: release_already_consumed" in capsys.readouterr().out
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()
    assert not (f["root"] / CR.RELEASE_RECEIPT_REL).exists()


def test_stale_temp_file_alone_is_not_consumption(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    for r in (f["root"], f["copy_root"]):
        (r / f".{CR.CONSUMPTION_FILENAME}.stale.tmp").write_bytes(b"stale temp")
    assert CR.main(_args(f, job_id="stale-temp")) == 0
    for r in (f["root"], f["copy_root"]):
        assert (r / CR.CONSUMPTION_FILENAME).is_file()


def test_normal_path_release_receipt_binds_analysis_and_three_exports(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    rc = CR.main(_args(f, job_id="normal-job"))
    assert rc == 0
    printed = json.loads(capsys.readouterr().out)
    assert "primary_theta" not in json.dumps(printed)
    root = f["root"]
    for r in (root, f["copy_root"]):
        consume = json.loads((r / CR.CONSUMPTION_FILENAME).read_bytes())
        assert consume["job_id"] == "normal-job"
        assert consume["seal_digest"] == f["seal_sha"]
        assert consume["time_utc"] and consume["boot_id"]
    result = root / CR.ANALYSIS_RESULT_REL
    result_receipt = root / CR.ANALYSIS_RECEIPT_REL
    release_receipt_path = root / CR.RELEASE_RECEIPT_REL
    assert result.is_file() and result_receipt.is_file() and release_receipt_path.is_file()
    for name, filename in CR.EXPORT_FILES.items():
        path = root / CR.EXPORTS_DIR_REL / filename
        assert path.is_file(), name
        doc = json.loads(path.read_bytes())
        assert doc["schema"] == CR.EXPORT_SCHEMAS[name]
    CA.verify_bound_analysis(result, result_receipt, root=root)
    receipt = CR.verify_release_for_publication(result, release_receipt_path, root=root)
    assert receipt["schema"] == CR.RELEASE_RECEIPT_SCHEMA
    assert receipt["job_id"] == "normal-job"
    assert receipt["prediction"]["commit"] == f["prediction_commit"]
    assert receipt["prediction"]["sha256"] == f["prediction_sha"]
    assert receipt["prediction"]["analysis_config_sha256"] == f["config_sha"]
    assert receipt["ledger"]["campaigns"] == len(f["roster"]["starts"]) * 3
    assert receipt["ledger"]["plan_sha256"] == _sha(
        (f["audit_dir"] / "audit-plan.json").read_bytes())
    assert printed["release_receipt_sha256"] == _sha(release_receipt_path.read_bytes())
    assert printed["analysis_result_sha256"] == receipt["outputs"]["analysis"]["sha256"]
    assert receipt["outputs"]["analysis"]["schema"] == CA.SCHEMA
    assert set(receipt["outputs"]["exports"]) == {"accounting", "switch", "exposure"}
    for entry in receipt["inputs"]:
        path = root / entry["path"]
        assert path.is_file() and _sha(path.read_bytes()) == entry["sha256"]
    roles = {entry["role"] for entry in receipt["inputs"]}
    assert {"audit_records", "audit_sums", "audit_plan", "constants", "roster",
            "pins_full", "pins_first_pair", "forecast_digests", "analysis_config",
            "exposure_map"} <= roles
    for entry in receipt["outputs"]["exports"].values():
        path = root / entry["path"]
        assert _sha(path.read_bytes()) == entry["sha256"]
    exports = CR.publication_export_entries(result, release_receipt_path, root=root)
    assert len(exports) == 3
    assert all(category == CR.EXPORT_CATEGORY for _path, category in exports)
    assert all(path.is_file() for path, _category in exports)

    # A changed export byte is refused by the release receipt check.
    accounting = root / CR.EXPORTS_DIR_REL / "accounting.json"
    keep = accounting.read_bytes()
    accounting.write_bytes(keep[:-1] + b" ")
    with pytest.raises(CR.ConfirmationReleaseError) as ei:
        CR.verify_release_for_publication(result, release_receipt_path, root=root)
    assert ei.value.code == "release_receipt_invalid"
    accounting.write_bytes(keep)

    # A changed analysis result is refused too.
    keep_result = result.read_bytes()
    result.write_bytes(keep_result[:-1] + b" ")
    with pytest.raises(CR.ConfirmationReleaseError):
        CR.verify_release_for_publication(result, release_receipt_path, root=root)
    result.write_bytes(keep_result)


def test_roster_pins_and_config_identity_mismatch_refused(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    root = f["root"]
    roster_path = root / "roster.json"
    roster_keep = roster_path.read_bytes()
    roster_path.write_bytes(roster_keep + b" ")
    assert CR.main(_args(f, job_id="bad-roster")) == 2
    assert "STOP: release_identity_mismatch" in capsys.readouterr().out
    _no_outputs(f)
    roster_path.write_bytes(roster_keep)

    pins_path = root / "pins-full.json"
    pins_keep = pins_path.read_bytes()
    pins_path.write_bytes(pins_keep + b" ")
    assert CR.main(_args(f, job_id="bad-pins")) == 2
    assert "STOP: release_identity_mismatch" in capsys.readouterr().out
    _no_outputs(f)
    pins_path.write_bytes(pins_keep)

    args = _args(f, job_id="bad-config")
    idx = args.index("--config")
    args[idx + 1:idx + 1] = []
    args.extend(["--config-sha256", "0" * 64])
    assert CR.main(args) == 2
    assert "STOP: release_identity_mismatch" in capsys.readouterr().out
    _no_outputs(f)


def _first_attempt_dir(f: dict) -> Path:
    dirs = sorted(path for path in (f["root"] / "batch-output").rglob("attempt-*")
                  if path.is_dir())
    assert dirs
    return dirs[0]


def test_fsync_error_after_copy_link_is_consumed(tmp_path, capsys, monkeypatch):
    f = _make_fixture(tmp_path)
    real_fsync = CR._fsync_directory
    calls = {"analysis": False, "exports": False}

    def planted_fsync(target):
        if Path(target).resolve() == f["copy_root"]:
            raise OSError("planted copy directory fsync error")
        return real_fsync(target)

    def boom_analysis(ctx, plan_row):
        calls["analysis"] = True
        raise AssertionError("analysis must not run after a post-link failure")

    def boom_exports(ctx, plan_row):
        calls["exports"] = True
        raise AssertionError("exports must not run after a post-link failure")

    with monkeypatch.context() as m:
        m.setattr(CR, "_fsync_directory", planted_fsync)
        m.setattr(CR, "_run_analysis", boom_analysis)
        m.setattr(CR, "_run_exports", boom_exports)
        assert CR.main(_args(f, job_id="fsync-error")) == 2
        assert "STOP: release_already_consumed" in capsys.readouterr().out
    assert calls == {"analysis": False, "exports": False}
    record = (f["copy_root"] / CR.CONSUMPTION_FILENAME).read_bytes()
    assert json.loads(record)["job_id"] == "fsync-error"
    assert not (f["root"] / CR.CONSUMPTION_FILENAME).exists()
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()
    assert not (f["root"] / CR.RELEASE_RECEIPT_REL).exists()
    for job_id, root in (("later-root", f["root"]), ("later-copy", f["copy_root"]),
                         ("later-alias", f["copy_root"])):
        assert CR.main(_args(f, root=root, job_id=job_id)) == 2
        assert "STOP: release_already_consumed" in capsys.readouterr().out
    assert (f["copy_root"] / CR.CONSUMPTION_FILENAME).read_bytes() == record


def test_fsync_stall_after_copy_link_is_consumed(tmp_path, capsys, monkeypatch):
    f = _make_fixture(tmp_path)
    real_fsync = CR._fsync_directory
    calls = {"analysis": False, "exports": False}

    def planted_fsync(target):
        if Path(target).resolve() == f["copy_root"]:
            time.sleep(5)
        return real_fsync(target)

    def boom_analysis(ctx, plan_row):
        calls["analysis"] = True
        raise AssertionError("analysis must not run after a post-link stall")

    def boom_exports(ctx, plan_row):
        calls["exports"] = True
        raise AssertionError("exports must not run after a post-link stall")

    with monkeypatch.context() as m:
        m.setattr(CR, "COPY_IO_TIMEOUT_SECONDS", 0.2)
        m.setattr(CR, "_fsync_directory", planted_fsync)
        m.setattr(CR, "_run_analysis", boom_analysis)
        m.setattr(CR, "_run_exports", boom_exports)
        assert CR.main(_args(f, job_id="fsync-stall")) == 2
        assert "STOP: release_already_consumed" in capsys.readouterr().out
    assert calls == {"analysis": False, "exports": False}
    record = (f["copy_root"] / CR.CONSUMPTION_FILENAME).read_bytes()
    assert json.loads(record)["job_id"] == "fsync-stall"
    assert not (f["root"] / CR.CONSUMPTION_FILENAME).exists()
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()
    for job_id, root in (("after-stall-root", f["root"]),
                         ("after-stall-copy", f["copy_root"])):
        assert CR.main(_args(f, root=root, job_id=job_id)) == 2
        assert "STOP: release_already_consumed" in capsys.readouterr().out
    assert (f["copy_root"] / CR.CONSUMPTION_FILENAME).read_bytes() == record


def test_copy_link_error_before_final_record_allows_retry(
        tmp_path, capsys, monkeypatch):
    f = _make_fixture(tmp_path)
    real_link = CR.os.link
    calls = {"analysis": False, "exports": False}

    def planted_link(src, dst):
        if Path(dst).name == CR.CONSUMPTION_FILENAME and \
                Path(dst).parent.resolve() == f["copy_root"]:
            raise OSError("planted copy link error")
        return real_link(src, dst)

    def boom_analysis(ctx, plan_row):
        calls["analysis"] = True
        raise AssertionError("analysis must not run after a copy link error")

    def boom_exports(ctx, plan_row):
        calls["exports"] = True
        raise AssertionError("exports must not run after a copy link error")

    with monkeypatch.context() as m:
        m.setattr(CR.os, "link", planted_link)
        m.setattr(CR, "_run_analysis", boom_analysis)
        m.setattr(CR, "_run_exports", boom_exports)
        assert CR.main(_args(f, job_id="link-error")) == 2
        assert "STOP: release_copy_write_failed" in capsys.readouterr().out
    assert calls == {"analysis": False, "exports": False}
    for root in (f["root"], f["copy_root"]):
        assert not (root / CR.CONSUMPTION_FILENAME).exists()
    assert not (f["root"] / CR.ANALYSIS_RESULT_REL).exists()
    assert CR.main(_args(f, job_id="link-error-retry")) == 0
    for root in (f["root"], f["copy_root"]):
        assert (root / CR.CONSUMPTION_FILENAME).is_file()


def test_run_root_write_failure_after_copy_record_is_consumed(
        tmp_path, capsys, monkeypatch):
    f = _make_fixture(tmp_path)
    calls = {"analysis": False, "exports": False}

    def planted_run_failure(target, raw):
        raise CR._err("release_consume_failed", "planted run root failure")

    def boom_analysis(ctx, plan_row):
        calls["analysis"] = True
        raise AssertionError("analysis must not run after a run-root write failure")

    def boom_exports(ctx, plan_row):
        calls["exports"] = True
        raise AssertionError("exports must not run after a run-root write failure")

    with monkeypatch.context() as m:
        m.setattr(CR, "_write_run_consumption_record", planted_run_failure)
        m.setattr(CR, "_run_analysis", boom_analysis)
        m.setattr(CR, "_run_exports", boom_exports)
        assert CR.main(_args(f, job_id="run-error")) == 2
        assert "STOP: release_consume_failed" in capsys.readouterr().out
    assert calls == {"analysis": False, "exports": False}
    assert (f["copy_root"] / CR.CONSUMPTION_FILENAME).is_file()
    assert not (f["root"] / CR.CONSUMPTION_FILENAME).exists()
    for job_id, root in (("after-run-root", f["root"]),
                         ("after-run-copy", f["copy_root"])):
        assert CR.main(_args(f, root=root, job_id=job_id)) == 2
        assert "STOP: release_already_consumed" in capsys.readouterr().out


def test_ledger_missing_terminal_refuses_before_consumption(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    (_first_attempt_dir(f) / "terminal.json").unlink()
    assert CR.main(_args(f, job_id="ledger-missing")) == 2
    assert "STOP: release_ledger_mismatch" in capsys.readouterr().out
    _no_outputs(f)
    for root in (f["root"], f["copy_root"]):
        assert not (root / CR.CONSUMPTION_FILENAME).exists()


def test_ledger_attempt_changed_refuses_before_consumption(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    path = _first_attempt_dir(f) / "terminal.json"
    doc = json.loads(path.read_bytes())
    doc["attempt"] = 2
    path.write_bytes(_json_bytes(doc))
    assert CR.main(_args(f, job_id="ledger-attempt")) == 2
    assert "STOP: release_ledger_mismatch" in capsys.readouterr().out
    _no_outputs(f)
    for root in (f["root"], f["copy_root"]):
        assert not (root / CR.CONSUMPTION_FILENAME).exists()


def test_ledger_extra_campaign_refuses_before_consumption(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    source = json.loads((_first_attempt_dir(f) / "terminal.json").read_bytes())
    extra = (f["root"] / "batch-output" / "attempts" /
             "digits_mlp__s99999999" / "F" / "attempt-01")
    extra.mkdir(parents=True)
    source.update({
        "campaign_id": "digits_mlp__s99999999", "task": "digits_mlp",
        "start_seed": 99999999, "arm": "F",
    })
    (extra / "terminal.json").write_bytes(_json_bytes(source))
    assert CR.main(_args(f, job_id="ledger-extra")) == 2
    assert "STOP: release_ledger_mismatch" in capsys.readouterr().out
    _no_outputs(f)
    for root in (f["root"], f["copy_root"]):
        assert not (root / CR.CONSUMPTION_FILENAME).exists()


def test_ledger_changed_terminal_bytes_refuse_before_consumption(tmp_path, capsys):
    f = _make_fixture(tmp_path)
    path = _first_attempt_dir(f) / "terminal.json"
    path.write_bytes(path.read_bytes() + b" ")
    assert CR.main(_args(f, job_id="ledger-bytes")) == 2
    assert "STOP: release_ledger_mismatch" in capsys.readouterr().out
    _no_outputs(f)
    for root in (f["root"], f["copy_root"]):
        assert not (root / CR.CONSUMPTION_FILENAME).exists()


def test_prediction_or_config_digest_diff_refuses_before_consumption(
        tmp_path, capsys, monkeypatch):
    f = _make_fixture(tmp_path)
    original_pred = CR.PUBLISHED_PREDICTION_SHA256
    try:
        CR.PUBLISHED_PREDICTION_SHA256 = "0" * 64
        assert CR.main(_args(f, job_id="prediction-diff")) == 2
        assert "STOP: release_prediction_mismatch" in capsys.readouterr().out
        _no_outputs(f)
        for root in (f["root"], f["copy_root"]):
            assert not (root / CR.CONSUMPTION_FILENAME).exists()
    finally:
        CR.PUBLISHED_PREDICTION_SHA256 = original_pred

    config_path = f["root"] / "config.json"
    original_config = config_path.read_bytes()
    config = json.loads(original_config)
    config["metric_bounds_source"] = "changed after publication"
    config_path.write_bytes(_json_bytes(config))
    assert CR.main(_args(f, job_id="config-diff")) == 2
    assert "STOP: release_prediction_mismatch" in capsys.readouterr().out
    _no_outputs(f)
    for root in (f["root"], f["copy_root"]):
        assert not (root / CR.CONSUMPTION_FILENAME).exists()
    config_path.write_bytes(original_config)
