"""Three-arm §4A confirmation integration: batch, audit plan and audit runner (local/20261216-19).

Uses the scripted manager and config-metric worker on the released D.3b harness; no real
campaign, model service, audit fit, protected read or launch is performed.
"""
from __future__ import annotations

import copy
import hashlib
import inspect
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_pilot_batch as PB
from r1.c3.d3 import adapter as A
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256


def _harness_has_d3b_verify_seed_base() -> bool:
    from r1.harness import import_harness
    import_harness()
    from autoresearch.control_plane.campaign import run_real_campaign
    return "verify_seed_base" in inspect.signature(run_real_campaign).parameters


if not _harness_has_d3b_verify_seed_base():
    pytest.skip("released D.3b campaign path requires harness pin 9bb416805175149eb87b71f28d77530572aa4bce; "
                "set AR_HARNESS_ROOT to the pinned D3b harness", allow_module_level=True)

CONSTANTS = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
NOISE = "results/r1/noise/D28_REPAIR_20261027/summary.json"
PREDECL = "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261122.md"
SPLIT = "r1/c3/splits/c3_p3_split_v1.json"
REPO = Path(A.REPO)


def _sha(path: Path | str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _tokenizers():
    from r1.c3.train.serialize import POOL
    tok = lambda text, **kwargs: {"input_ids": text.split()}
    return dict.fromkeys(POOL, tok)


def _model_payload() -> dict:
    from r1.c3 import live_ablation as LA
    features = list(LA.X_BASE_FEATURES) + list(LA.X_MISSING_INDICATORS) + ["mode_is_second"]
    base = list(LA.X_BASE_FEATURES)
    y = [1.0 / 12.0] * 12
    return {
        "schema": LA.X_MODEL_SCHEMA, "mode": "reduced", "reason": "three-arm test",
        "features": features, "base_features": base,
        "modes": ["append_only_summary", "none"], "second_mode": "none",
        "k_neighbors": 20, "shrinkage": 10,
        "tasks": {"digits_mlp": {"means": [0.0] * len(base), "sds": [1.0] * len(base),
                                 "ids": ["r1"], "X": [[0.0] * len(features)], "Y": [y], "T": y}},
    }


def _d3_template(stage: str) -> dict:
    arms = list(A.D3A_ARMS) if stage == "a" else ["A3", "A5"]
    return {
        "schema": A.SCHEMA, "stage": stage, "campaign_model": "NVIDIA L40S",
        "campaign_model_source": {
            "path": "docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_20261126.md",
            "sha256": "b" * 64},
        "proposer": {"model": "gemma4_31b", "alias": "gemma4_31b",
                     "base_url": "http://127.0.0.1:18087/v1", "model_sha256": "a" * 64,
                     "schema": "manager_proposal/v1", "temperature": 0.2, "thinking": False},
        "harness_commit": A.HARNESS_PIN,
        "constants": {"path": CONSTANTS, "sha256": _sha(REPO / CONSTANTS)},
        "noise": {"path": NOISE, "sha256": _sha(REPO / NOISE)},
        "predeclaration": {"path": PREDECL, "sha256": _sha(REPO / PREDECL)},
        "split": {"path": SPLIT, "sha256": _sha(REPO / SPLIT)},
        "W": 20, "llm_cap": 80, "trial_budget": 80, "memory_mode": "append_only_summary",
        "verify_runs": 2, "verify_seed_base": 20000, "verify_split_policy": "vary",
        "nodes": list(A.D3_NODES), "arms": arms,
        "route": {"llama_server_sha256": "1" * 64},
    }


def _observed(d3: dict) -> dict:
    return {"model": d3["campaign_model"], "proposer_model": d3["proposer"]["model"],
            "memory_check": "pass", "lease": True, "gpu_uuid": "GPU-test", "driver": "test",
            "memory_total": 24564, "memory_free": 24000, "other_processes_start": 0,
            "other_processes_end": 0, "request": "test", "scope": "test",
            "environment_freeze": "test", "host_class": "test", "lease_path": "/tmp/test.lock",
            "chunk_start_utc": "2026-12-16T00:00:00Z"}


def _write_pins(tmp_path: Path, *, sidecar, roster: dict) -> tuple[Path, dict]:
    x_model = tmp_path / "x_model.json"
    raw = (json.dumps(_model_payload(), sort_keys=True, separators=(",", ":")) + "\n").encode()
    x_model.write_bytes(raw)
    donor = tmp_path / "donor.json"
    donor.write_text('{"donor": 1}\n')
    folds = tmp_path / "folds.json"
    folds.write_text('{"folds": 1}\n')
    seeds = tmp_path / "seeds.json"
    seeds.write_text('{"seeds": 1}\n')
    model = tmp_path / "gemma.gguf"
    model.write_bytes(b"model-bytes")
    server = tmp_path / "llama-server"
    server.write_bytes(b"server-bytes")
    first = roster["starts"][0]
    from r1.scripts.c3_env_replay import tree_digest
    cache_root = tmp_path / "data_cache_root"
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
    d3 = _d3_template("b")
    d3["route"]["environment"] = route_env
    d3["data_cache_root"] = str(cache_root)
    pins = {
        "schema": PB.PINS_SCHEMA, "code_commit": "c" * 40,
        "d3": d3,
        "d3_templates": {"L": _d3_template("a")},
        "audit_worker": {
            "worker_python": route_env["python"], "worker_prefix": route_env["prefix"],
            "worker_versions": dict(route_env["packages"]),
            "package_list_sha256": route_env["package_list_sha256"],
        },
        "audit_data_caches": {"root": str(cache_root), "tree_sha256": cache_trees},
        "audit_thread_vars": {
            "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1",
        },
        "a4_pins": {
            "sidecar": {"url": sidecar[1], "expected_digest": sidecar[0].digest},
            "x_model": {"path": str(x_model), "sha256": _sha(x_model)},
        },
        "runtime": {
            "proposer_model_path": str(model), "proposer_server_path": str(server),
            "sidecar_health_url": sidecar[1].rstrip("/") + "/health",
            "proposer_health_url": "http://127.0.0.1:18087/health",
        },
        "memory": {
            "proposer_gpu_uuid": "GPU-proposer", "sidecar_gpu_uuid": "GPU-sidecar",
            "proposer_min_free_mib": 23608, "sidecar_min_free_mib": 11390,
            "proposer_running_min_free_mib": 2048, "sidecar_running_min_free_mib": 2048,
            "poll_seconds": 0.01,
        },
        "limits": {
            "pair_hours_first": 10.0, "pair_hours_retry": 1.0,
            "charged_runs_first": 60, "charged_runs_retry": 20,
            "manager_requests_first": 240, "manager_requests_retry": 80,
            "audit_fits": 2240, "audit_cpu_hours": 4.3,
            "bounded_pair_hours_per_campaign": 10.0 / 336, "max_attempts": 2,
        },
        "bindings": {
            "x_model": {"path": str(x_model), "sha256": _sha(x_model)},
            "donor_counts": {"path": str(donor), "sha256": _sha(donor)},
            "folds": {"path": str(folds), "sha256": _sha(folds)},
            "seed_registry": {"path": str(seeds), "sha256": _sha(seeds)},
        },
        "admissible_campaign_ids": [
            f"{first['campaign_id']}:{arm}" for arm in first["arm_order"]],
        "repo_root": str(REPO),
        "harness_root": str(tmp_path / "harness"),
        "observed_path": str(tmp_path / "observed.json"),
    }
    (tmp_path / "observed.json").write_text(json.dumps(_observed(d3)) + "\n")
    pins_path = tmp_path / "pins.json"
    pins_path.write_text(json.dumps(pins, indent=1, sort_keys=True) + "\n")
    return pins_path, pins


def _fake_audit_runner(calls, *, calls_path=None):
    def runner(node, files, seeds):
        digest = config_sha256(files)
        calls.append((node, digest, tuple(seeds)))
        if calls_path is not None:
            with Path(calls_path).open("a", encoding="utf-8") as fh:
                fh.write(json.dumps([node, digest, list(seeds)]) + "\n")
        base = 1.0 + int(digest[:4], 16) / 65536.0
        return [G6.Run(seed=int(seed), metric=base + 0.001 * int(seed),
                       run_sha256=hashlib.sha256(f"{digest}:{seed}".encode()).hexdigest())
                for seed in seeds]
    return runner


def test_three_arms_one_start_through_batch_audit_plan_and_audit_runner(tmp_path, monkeypatch):
    from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
    from r1.headroom.scripted_manager import ScriptedRandomManager
    from r1.tests.c3_campaign_fixtures import HARNESS, SeededConfigMetricWorker
    import r1.tests.test_a4_campaign_runner as CT

    pin = Pin.load(write_fake_pin(tmp_path / "pin-three"))
    sidecar = Sidecar(pin, FakeLoader({"default": CT.RAW}))
    url = sidecar.start()
    try:
        roster = CR.build_confirmation_roster(112)
        first = roster["starts"][0]
        assert len(first["arm_order"]) == 3 and sorted(first["arm_order"]) == ["F", "L", "X"]
        roster_path = tmp_path / "confirmation-roster.json"
        roster_path.write_text(json.dumps(roster, indent=1, sort_keys=True) + "\n")
        pins_path, pins = _write_pins(tmp_path, sidecar=(pin, url), roster=roster)

        monkeypatch.setattr(PB, "verify_checkout", lambda root, commit: None)
        monkeypatch.setattr(PB, "verify_harness", lambda root, commit: None)
        monkeypatch.setattr(PB, "verify_runtime_digests",
                            lambda p, **kw: {"proposer": {"pid": 1}, "sidecar_digest": "a" * 64})
        monkeypatch.setattr(PB, "wait_for_memory",
                            lambda p, **kw: {"proposer_free_mib": 25000.0,
                                             "sidecar_free_mib": 15000.0, "waits": 0})
        monkeypatch.setattr(R, "SEARCH_RUN_LIMIT_S", 3600.0)

        def runner(manifest_path, attempt_dir, **kw):
            kw.pop("harness", None)
            kw.pop("repo_root", None)
            return R.run_campaign_from_manifest(
                manifest_path, attempt_dir,
                worker_factory=lambda node, seed: SeededConfigMetricWorker(node),
                manager_factory=lambda m, s, r: ScriptedRandomManager("digits_mlp", seed=s, repetition=r),
                tokenizers=_tokenizers(), harness=HARNESS, apply_env=False, **kw)

        out = tmp_path / "batch-three"
        result = PB.run_batch(
            roster_path, pins_path, out, job_id="launcher-three-1",
            observed=_observed(pins["d3"]), campaign_runner=runner)
        assert result["status"] == "COMPLETE", result
        assert result["campaigns_total"] == 3 and result["campaigns_completed"] == 3
        assert result["attempts_run"] == 3
        manifests = sorted((out / "manifests").glob("*.json"))
        assert len(manifests) == 3
        docs = [json.loads(path.read_text()) for path in manifests]
        assert [doc["a4"]["arm"] for doc in docs] == first["arm_order"]
        assert all(doc["a4"]["arm_order"] == first["arm_order"] for doc in docs)
        assert all(doc["a4"]["audit_seeds"] == first["audit_seeds"] for doc in docs)
        assert all(doc["a4"]["start"] == docs[0]["a4"]["start"] for doc in docs)
        for doc in docs:
            info = R.validate_manifest(doc, base_dir=REPO, repo_root=REPO)
            if info.arm == "L":
                assert info.d3.stage == "a" and "LADDER" in info.d3.arms
            else:
                assert info.d3.stage == "b" and "A5" in info.d3.arms

        attempt_dirs = [out / "attempts" / first["campaign_id"] / arm / "attempt-01"
                        for arm in first["arm_order"]]
        terminals = [json.loads((path / "terminal.json").read_text()) for path in attempt_dirs]
        assert all(t["status"] == "COMPLETE" for t in terminals)

        plan = AP.build_pilot_audit_plan([Path(t["campaign_dir"]) for t in terminals])
        assert plan["campaign_count"] == 3
        assert [row["arm"] for row in plan["campaigns"]] == first["arm_order"]
        assert {row["arm"] for row in plan["campaigns"]} == {"F", "X", "L"}
        assert all(row["audit_seeds"] == first["audit_seeds"] for row in plan["campaigns"])
        start_shas = {row["configs"][0]["config_sha256"] for row in plan["campaigns"]}
        start_files = {row["start_files_sha256"] for row in plan["campaigns"]}
        assert len(start_shas) == 1 and start_shas == start_files
        assert len({row["configs"][0]["config_sha256"] for row in plan["campaigns"]}) == 1
        assert all(row["configs"][0]["seeds"] == first["audit_seeds"]
                   for row in plan["campaigns"])
        assert all(row["configs"][1]["seeds"] == first["audit_seeds"]
                   for row in plan["campaigns"])
        assert len({row["bindings"]["x_model"]["sha256"] for row in plan["campaigns"]}) == 1

        calls = []
        calls_path = tmp_path / "audit-three-calls.jsonl"
        from r1.scripts.c3_env_replay import tree_digest
        cache_root = tmp_path / "audit-cache"
        cache_dir = cache_root / "openml_breast_w" / "data_cache"
        cache_dir.mkdir(parents=True)
        (cache_dir / "payload.csv").write_text("data\n", encoding="utf-8")
        route_env = {"python": "/opt/worker/bin/python3", "prefix": "/opt/worker",
                     "packages": {"numpy": "2.4.4", "pandas": "3.0.3",
                                  "scikit-learn": "1.8.0", "scipy": "1.17.1"}}
        audit_worker = {"worker_python": route_env["python"],
                        "worker_prefix": route_env["prefix"],
                        "worker_versions": dict(route_env["packages"]),
                        "package_list_sha256": "e" * 64}
        records = AR.run_audit_plan(
            plan, tmp_path / "audit-three", sigma_by_task={"digits_mlp": 0.5},
            runner=_fake_audit_runner(calls, calls_path=calls_path),
            audit_worker=audit_worker, route_environment=route_env,
            audit_data_caches={"root": str(cache_root),
                               "tree_sha256": {"openml_breast_w": tree_digest(cache_dir)}},
            audit_thread_vars={"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                               "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"})
        assert records["status"] == "COMPLETE"
        assert len(records["starts"]) == 1 and len(records["campaigns"]) == 3
        assert [row["arm"] for row in records["campaigns"]] == first["arm_order"]
        assert all(row["status"] == "COMPLETE" and len(row["runs"]) == 10
                   for row in records["campaigns"])
        start_cfg_sha = plan["campaigns"][0]["configs"][0]["config_sha256"]
        call_rows = [json.loads(line) for line in calls_path.read_text().splitlines() if line.strip()]
        start_calls = [c for c in call_rows if c[1] == start_cfg_sha]
        assert len(start_calls) == 10  # one shared start audit, not one per arm
    finally:
        try:
            sidecar.stop()
        except Exception:
            pass


def test_card33_confirmation_first_start_pins_and_three_arm_batch_pair_check(
        tmp_path, monkeypatch):
    import r1.tests.test_a4_pilot_batch as PT

    roster = CR.build_confirmation_roster(112)
    roster_path = tmp_path / "confirmation-roster.json"
    roster_path.write_text(json.dumps(roster, indent=1, sort_keys=True) + "\n")
    first = roster["starts"][0]
    admitted = [f"{first['campaign_id']}:{arm}" for arm in first["arm_order"]]
    sidecar = SimpleNamespace(digest="a" * 64)
    pins_path, pins = _write_pins(tmp_path, sidecar=(sidecar, "http://127.0.0.1:1"),
                                  roster=roster)

    # First-start pins follow the roster: three ids for three arms.
    assert PB.validate_pins(pins, roster=roster) == pins
    with pytest.raises(PB.BatchError, match="three"):
        PB.validate_pins(dict(pins, first_pair_campaign_ids=admitted[:2]), roster=roster)
    ok = dict(pins, first_pair_campaign_ids=admitted)
    assert PB.validate_pins(ok, roster=roster) == ok
    low = copy.deepcopy(pins)
    low["limits"]["audit_fits"] = 40
    assert PB.validate_pins(low, roster=roster) == low
    low2 = copy.deepcopy(low)
    low2["admissible_campaign_ids"] = admitted[:2]
    with pytest.raises(PB.BatchError, match="three"):
        PB.validate_pins(low2, roster=roster)

    # Three-arm batch pair check covers F/X, F/L and X/L and reports the three arms.
    PT._patch_preconditions(monkeypatch)
    out = tmp_path / "batch-three-fake"
    result = PB.run_batch(
        roster_path, pins_path, out, job_id="fake-three-1",
        observed=_observed(pins["d3"]),
        campaign_runner=PT._fake_runner_factory(), clock=lambda: 0.0)
    assert result["status"] == "COMPLETE", result
    assert result["campaigns_total"] == 3 and result["campaigns_completed"] == 3
    assert result["pair_checks"][0]["arms"] == ["F", "X", "L"]
    assert result["pair_checks"][0]["status"] == "pass"

    # An L-only mismatch stops the start even though F and X agree.
    base_runner = PT._fake_runner_factory()

    def bad_runner(manifest_path, attempt_dir, **kw):
        terminal = base_runner(manifest_path, attempt_dir, **kw)
        doc = json.loads(Path(manifest_path).read_text())
        if doc["a4"]["arm"] == "L":
            cdir = (Path(attempt_dir) / "chunk" / "campaigns"
                    / doc["a4"]["start"]["campaign_id"])
            path = cdir / "a4_ledger.jsonl"
            rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
            rows[0]["record"]["prefix_sha256"] = "e" * 64
            path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
        return terminal

    out2 = tmp_path / "batch-three-bad"
    result2 = PB.run_batch(
        roster_path, pins_path, out2, job_id="fake-three-2",
        observed=_observed(pins["d3"]), campaign_runner=bad_runner, clock=lambda: 0.0)
    assert result2["status"] == "SCIENCE_STOP"
    assert result2["stop_reason"] == "pair_check:history_mismatch"
    assert result2["campaigns_completed"] == 3
    assert result2["pair_checks"][0]["arms"] == ["F", "X", "L"]

    # An L retry is included in the cached attempts key: its second attempt is checked.
    stop_runner = PT._fake_runner_factory(
        lambda **kw: ("INFRASTRUCTURE_STOP", "SidecarLost: simulated"))
    ok_runner = PT._fake_runner_factory()

    def retry_runner(manifest_path, attempt_dir, **kw):
        doc = json.loads(Path(manifest_path).read_text())
        if doc["a4"]["arm"] == "L" and int(kw["attempt"]) == 1:
            return stop_runner(manifest_path, attempt_dir, **kw)
        terminal = ok_runner(manifest_path, attempt_dir, **kw)
        if doc["a4"]["arm"] == "L":
            cdir = (Path(attempt_dir) / "chunk" / "campaigns"
                    / doc["a4"]["start"]["campaign_id"])
            path = cdir / "a4_ledger.jsonl"
            rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
            rows[0]["record"]["prefix_sha256"] = "e" * 64
            path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
        return terminal

    out3 = tmp_path / "batch-three-retry"
    result3 = PB.run_batch(
        roster_path, pins_path, out3, job_id="fake-three-3",
        observed=_observed(pins["d3"]), campaign_runner=retry_runner, clock=lambda: 0.0)
    assert result3["status"] == "SCIENCE_STOP"
    assert result3["stop_reason"] == "pair_check:history_mismatch"


def test_batch_rejects_template_stage_mismatch_and_confirmation_requires_three_arms(tmp_path, monkeypatch):
    roster = CR.build_confirmation_roster(112)
    pins_doc = {
        "schema": PB.PINS_SCHEMA, "code_commit": "c" * 40,
        "d3": _d3_template("b"),
        "a4_pins": {"sidecar": {"url": "http://127.0.0.1:1", "expected_digest": "a" * 64},
                    "x_model": {"path": str(tmp_path / "x.json"), "sha256": "b" * 64}},
        "runtime": {"proposer_model_path": str(tmp_path / "m"), "proposer_server_path": str(tmp_path / "s")},
        "memory": {"proposer_gpu_uuid": "a", "sidecar_gpu_uuid": "b",
                   "proposer_min_free_mib": 23608, "sidecar_min_free_mib": 11390,
                   "poll_seconds": 0.01},
        "limits": {"pair_hours_first": 1.0, "pair_hours_retry": 1.0,
                   "charged_runs_first": 20, "charged_runs_retry": 20,
                   "manager_requests_first": 80, "manager_requests_retry": 80,
                   "audit_fits": 20, "audit_cpu_hours": 4.3,
                   "bounded_pair_hours_per_campaign": 0.1, "max_attempts": 1},
        "bindings": {},
        "admissible_campaign_ids": [f"{roster['starts'][0]['campaign_id']}:F"],
    }
    with pytest.raises(PB.BatchError, match="LADDER"):
        PB._template_sources(dict(pins_doc, d3_templates={"L": _d3_template("b")}))
    bad = dict(pins_doc, d3_templates={"L": _d3_template("a")})
    bad["d3_templates"]["L"] = dict(bad["d3_templates"]["L"],
                                     proposer=dict(bad["d3_templates"]["L"]["proposer"],
                                                   base_url="http://127.0.0.1:9999/v1"))
    with pytest.raises(PB.BatchError, match="disagree"):
        PB._template_sources(bad)
    # A single stage-b template cannot build the L arm of a confirmation roster.
    with pytest.raises(PB.BatchError, match="LADDER"):
        PB.build_plan(roster, dict(pins_doc, admissible_campaign_ids=[
            f"{roster['starts'][0]['campaign_id']}:L"]), repo_root=REPO)
