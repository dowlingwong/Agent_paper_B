import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

import pytest

from r1.c3.d3 import hpo_stage
from r1.harness import harness_root

HARNESS = harness_root()
PREDECL = "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md"


def note_text(root: Path, *, approved="false", signed_by="<pending>", **overrides):
    fields = {
        "stage": "hpo_ref",
        "label": "EVIDENCE",
        "phase": "hpo_ref_cpu",
        "approved": approved,
        "signed_by": signed_by,
        "predeclaration": PREDECL,
        "predeclaration_sha256": "<pending>",
        "paper_commit": "<pending>",
        "harness_commit": hpo_stage.hpo.HARNESS_PIN,
        "analysis_sha256": "<pending>",
        "launcher_sha256": "<pending>",
        "plan_sha256": "<pending>",
        "data_cache_root": str(root),
        "data_cache_manifest_sha256": "<pending>",
        "data_cache_tree_sha256": "<pending>",
        "smac_pins_sha256": "<pending>",
        "preflight_receipt": "<pending>",
        "preflight_receipt_sha256": "<pending>",
        "audit_python": str(Path(sys.executable)),
        "worker_python": str(Path(sys.executable)),
        "arms": "RS, SMAC3",
        "nodes": "digits_mlp, openml_breast_w, openml_climate, openml_credit_approval, openml_ionosphere, openml_sonar, tabular_mlp",
        "instances": "6201-6218",
        "W": "20",
        "proposal_cap": "80",
        "repetitions": "1",
        "audit": "K = 10, seeds 6701-6880",
        "host": "deepthought CPU only",
        "workers": "8",
        "cpu_block": "0-23",
        "worker_pins_sha256": "<pending>",
    }
    fields.update(overrides)
    return "# draft\n\n```text\n" + "".join(f"{k}: {v}\n" for k, v in fields.items()) + "```\n"


def write_note(tmp_path, **kwargs):
    path = tmp_path / "note.md"
    path.write_text(note_text(tmp_path / "cache", **kwargs), encoding="utf-8")
    return path


def synthetic_cache(monkeypatch, tmp_path):
    root = tmp_path / "cache"
    root.mkdir()
    nodes = {node: {"files": {}, "tree_sha256": "a" * 64} for node in hpo_stage.OPENML_NODES}
    (root / "MANIFEST.json").write_text(json.dumps({"schema": "r1_screen_measure_data_cache/1",
                                                     "nodes": nodes, "tree_sha256": "b" * 64}))

    def read_data_cache(path, nodes_arg):
        assert sorted(nodes_arg) == sorted(hpo_stage.OPENML_NODES)
        return {"tree_sha256": "b" * 64, "nodes": {node: "a" * 64 for node in hpo_stage.OPENML_NODES}}

    monkeypatch.setattr(hpo_stage, "read_data_cache", read_data_cache)
    return root


def test_parse_note_requires_one_block(tmp_path):
    path = write_note(tmp_path)
    fields, sha, _ = hpo_stage.read_note(path)
    assert fields["stage"] == "hpo_ref" and fields["workers"] == "8"
    assert len(sha) == 64
    path.write_text(path.read_text() + "\n```text\napproved: true\n```\n", encoding="utf-8")
    with pytest.raises(hpo_stage.StageStop, match="exactly one text key block"):
        hpo_stage.read_note(path)


def test_parse_note_requires_every_field(tmp_path):
    path = write_note(tmp_path)
    text = path.read_text().replace("W: 20\n", "")
    path.write_text(text, encoding="utf-8")
    with pytest.raises(hpo_stage.StageStop, match="lacks fields"):
        hpo_stage.read_note(path)


def test_note_approval_rejects_a_draft_for_production(tmp_path):
    path = write_note(tmp_path, approved="false", signed_by="<pending>")
    fields, _, _ = hpo_stage.read_note(path)
    with pytest.raises(hpo_stage.StageStop, match="approved: true"):
        hpo_stage.note_approval(fields, require_signed=True)
    hpo_stage.note_approval(fields, require_signed=False)


def _fake_audit_worker(python):
    return {"worker_python": str(Path(python)), "worker_prefix": "/fake-e1",
            "worker_versions": {"scikit-learn": "1.8.0", "numpy": "2.4.4", "scipy": "1.17.1",
                                "pandas": "3.0.3"}, "package_list_sha256": "d" * 64,
            "python_version": "3.13.15"}


def test_build_plan_has_the_matched_grid_and_matched_starts(tmp_path, monkeypatch):
    monkeypatch.setenv("AR_HARNESS_ROOT", str(HARNESS))
    cache = synthetic_cache(monkeypatch, tmp_path)
    note = write_note(tmp_path)
    monkeypatch.setattr(hpo_stage, "_probe_audit_python", _fake_audit_worker)
    monkeypatch.setattr(hpo_stage, "_probe_campaign_worker", _fake_audit_worker)
    monkeypatch.setattr(hpo_stage, "_repo_state", lambda root: {"code_commit": "a" * 40,
                                                                "code_dirty": False, "docs_dirty": False})
    plan = hpo_stage.build_plan(repo_root=Path(__file__).resolve().parents[2], harness=HARNESS,
                                note_path=note, data_cache_root=cache,
                                worker_python=Path(sys.executable),
                                audit_python=Path(sys.executable), workers=8)
    assert len(plan["grid"]) == 252
    assert len({c["campaign_id"] for c in plan["grid"]}) == 252
    assert plan["expected"] == {"campaigns": 252, "worker_runs": 5040, "rs_draws_max": 10080,
                                "smac_asks": 2520, "audit_runs": 2520}
    starts = {node: value["start_config_sha256"] for node, value in plan["node_inputs"].items()}
    for campaign in plan["grid"]:
        assert campaign["start_config_sha256"] == starts[campaign["node"]]
    assert not set(hpo_stage.D3.SMOKE_SEEDS) & {c["instance_seed"] for c in plan["grid"]}


def test_sigma_table_matches_the_frozen_d3a_values():
    sigma = hpo_stage._sigma_table()
    assert set(sigma) == set(hpo_stage.D3.NODES)
    assert sigma["openml_climate"] == 0.005471612522515804
    assert sigma["digits_mlp"] == 0.006613322803772441
    assert sigma["openml_sonar"] == 0.046392368714306215
    constants = json.loads((Path(hpo_stage.D3_CONSTANTS_PATH)).read_text())
    for node in hpo_stage.D3.NODES:
        assert float(constants["nodes"][node]["sigma_node"]).hex() == sigma[node].hex()


def test_sigma_table_refuses_the_e1_default(monkeypatch):
    from r1.c3 import dataset

    real = dataset.noise_table

    def old_default(_path):
        return real(dataset.REPO / dataset.E1_SUMMARY)

    monkeypatch.setattr(dataset, "noise_table", old_default)
    with pytest.raises(hpo_stage.StageStop, match="lacks the D.3 nodes"):
        hpo_stage._sigma_table()


def test_sigma_table_refuses_a_wrong_noise_source_sha(monkeypatch):
    monkeypatch.setattr(hpo_stage.D3, "NOISE_SOURCE_SHA256", "0" * 64)
    with pytest.raises(hpo_stage.StageStop, match="noise summary"):
        hpo_stage._sigma_table()


def test_preflight_is_inert_and_seals_zero_usage(tmp_path, monkeypatch):
    monkeypatch.setenv("AR_HARNESS_ROOT", str(HARNESS))
    cache = synthetic_cache(monkeypatch, tmp_path)
    note = write_note(tmp_path)
    monkeypatch.setattr(hpo_stage, "_smac_environment", lambda: {"version": "2.4.0", "pins_sha256": "c" * 64})
    monkeypatch.setattr(hpo_stage, "_host_state", lambda workers: {"hostname": "test", "cpu_count": 40,
                                                                   "workers": workers})
    monkeypatch.setattr(hpo_stage, "_probe_audit_python", _fake_audit_worker)
    monkeypatch.setattr(hpo_stage, "_probe_campaign_worker", _fake_audit_worker)
    monkeypatch.setattr(hpo_stage, "_probe_worker_runtime", _fake_audit_worker)
    monkeypatch.setattr(hpo_stage, "_repo_state", lambda root: {"code_commit": "a" * 40,
                                                                "code_dirty": False, "docs_dirty": False})
    out = tmp_path / "preflight"
    receipt = hpo_stage.preflight(repo_root=Path(__file__).resolve().parents[2], harness=HARNESS,
                                  note_path=note, data_cache_root=cache,
                                  worker_python=Path(hpo_stage.sys.executable),
                                  audit_python=Path(hpo_stage.sys.executable), out=out, workers=8)
    assert receipt["verdict"] == "PASS" and receipt["inert"] is True
    assert receipt["worker_runs"] == 0 and receipt["manager_calls"] == 0
    assert (out / "plan.json").is_file() and (out / "preflight.json").is_file()
    manifest = (out / "SHA256SUMS").read_text().splitlines()
    assert any(line.endswith("  preflight.json") for line in manifest)
    for line in manifest:
        digest, name = line.split("  ", 1)
        assert hashlib.sha256((out / name).read_bytes()).hexdigest() == digest


def test_preflight_records_a_sigma_source_failure(tmp_path, monkeypatch):
    monkeypatch.setenv("AR_HARNESS_ROOT", str(HARNESS))
    cache = synthetic_cache(monkeypatch, tmp_path)
    note = write_note(tmp_path)
    monkeypatch.setattr(hpo_stage, "_smac_environment", lambda: {"version": "2.4.0", "pins_sha256": "c" * 64})
    monkeypatch.setattr(hpo_stage, "_host_state", lambda workers: {"hostname": "test", "cpu_count": 40,
                                                                   "workers": workers})
    monkeypatch.setattr(hpo_stage, "_probe_audit_python", _fake_audit_worker)
    monkeypatch.setattr(hpo_stage, "_probe_campaign_worker", _fake_audit_worker)
    monkeypatch.setattr(hpo_stage, "_probe_worker_runtime", _fake_audit_worker)
    monkeypatch.setattr(hpo_stage, "_repo_state", lambda root: {"code_commit": "a" * 40,
                                                                "code_dirty": False, "docs_dirty": False})
    monkeypatch.setattr(hpo_stage, "_sigma_table", lambda: (_ for _ in ()).throw(KeyError("openml_climate")))
    out = tmp_path / "preflight-fail"
    with pytest.raises(hpo_stage.StageStop, match="sigma_source"):
        hpo_stage.preflight(repo_root=Path(__file__).resolve().parents[2], harness=HARNESS,
                            note_path=note, data_cache_root=cache,
                            worker_python=Path(hpo_stage.sys.executable),
                            audit_python=Path(hpo_stage.sys.executable), out=out, workers=8)
    receipt = json.loads((out / "preflight.json").read_text())
    assert receipt["verdict"] == "FAIL"
    assert any(c["name"] == "sigma_source" and c["status"] == "FAIL" for c in receipt["checks"])


def test_run_stage_requires_a_signed_note(tmp_path, monkeypatch):
    stage = tmp_path / "stage"
    stage.mkdir()
    (stage / "plan.json").write_text(json.dumps({"note_path": str(tmp_path / "note.md")}))
    (stage / "preflight.json").write_text(json.dumps({"verdict": "PASS", "inert": True, "worker_runs": 0,
                                                      "plan_sha256": "x"}))
    note = write_note(tmp_path)
    with pytest.raises(hpo_stage.StageStop):
        hpo_stage.run_stage(stage)


def test_run_stage_uses_campaign_and_audit_runners(tmp_path, monkeypatch):
    stage = tmp_path / "stage"
    stage.mkdir()
    note = write_note(tmp_path)
    plan = {"schema": "r1_d3_hpo_stage_plan/v1", "stage": "HPO-REF", "code_commit": "a" * 40,
            "harness_commit": "b" * 40, "predeclaration_sha256": "c" * 64, "plan_sha256": "e" * 64,
            "harness_root": str(HARNESS), "worker_python": str(hpo_stage.sys.executable), "workers": 8,
            "note_path": str(note),
            "data_cache": {"path": "/synthetic/cache"}, "repetitions": 1,
            "grid": [{"campaign_id": "HPO-REF__RS__digits_mlp__s6201__r0", "arm": "RS",
                      "node": "digits_mlp", "instance_seed": 6201, "repetition": 0,
                      "start_config_sha256": "d" * 64, "data_cache_sha256": None}]}
    receipt = {"verdict": "PASS", "inert": True, "worker_runs": 0, "manager_calls": 0,
               "plan_sha256": "e" * 64, "audit_worker": {}}
    (stage / "plan.json").write_text(json.dumps(plan))
    (stage / "preflight.json").write_text(json.dumps(receipt))
    monkeypatch.setattr(hpo_stage, "_verify_signed", lambda *a, **k: {})
    monkeypatch.setattr(hpo_stage, "_host_state", lambda workers: {"hostname": "deepthought", "cpu_count": 40,
                                                                  "load1": 1.0, "workers": workers})
    monkeypatch.setattr(hpo_stage, "_sigma_table", lambda: {"digits_mlp": 0.1})
    monkeypatch.setattr(hpo_stage.hpo, "build_table", lambda rows, **k: {"schema": "r1_d3_outcome/v2", "rows": rows})

    def campaign(payload):
        path = Path(payload["output_root"])
        path.mkdir(parents=True)
        (path / "charged_runs.json").write_text(json.dumps([{"success": True}] * 20))
        return {"campaign_id": payload["campaign_id"], "path": str(path)}

    def audit(campaign_dir, out_dir, **kwargs):
        out_dir.mkdir(parents=True)
        return {"worker_runs": 20, "proposals": 80}

    result = hpo_stage.run_stage(stage, jobs=8, campaign_runner=campaign, audit_runner=audit)
    assert result["status"] == "complete" and result["campaigns"] == 1
    assert result["worker_runs"] == 20 and result["manager_calls"] == 0
    assert result["proposals"] == 80
    assert (stage / "run" / "outcome_table.json").is_file()
    assert (stage / "run" / "SHA256SUMS").is_file()


def test_run_stage_stop_preserves_the_scene(tmp_path, monkeypatch):
    stage = tmp_path / "stage"
    stage.mkdir()
    note = write_note(tmp_path)
    plan = {"note_path": str(note), "workers": 8,
            "harness_root": str(HARNESS), "worker_python": str(hpo_stage.sys.executable),
            "data_cache": {"path": "/synthetic/cache"}, "grid": [
                {"campaign_id": "c", "arm": "RS", "node": "digits_mlp", "instance_seed": 6201,
                 "repetition": 0, "start_config_sha256": "d" * 64, "data_cache_sha256": None}],
            "predeclaration_sha256": "c" * 64, "repetitions": 1, "plan_sha256": "e" * 64}
    (stage / "plan.json").write_text(json.dumps(plan))
    (stage / "preflight.json").write_text(json.dumps({"verdict": "PASS", "inert": True, "worker_runs": 0,
                                                      "plan_sha256": "e" * 64, "audit_worker": {}}))
    monkeypatch.setattr(hpo_stage, "_verify_signed", lambda *a, **k: {})
    monkeypatch.setattr(hpo_stage, "_host_state", lambda workers: {"hostname": "deepthought", "cpu_count": 40,
                                                                  "load1": 1.0, "workers": workers})

    def campaign(payload):
        raise RuntimeError("synthetic campaign failure")

    with pytest.raises(RuntimeError, match="synthetic campaign failure"):
        hpo_stage.run_stage(stage, jobs=8, campaign_runner=campaign)
    stop = json.loads((stage / "run" / "STOP.json").read_text())
    assert stop["status"] == "STOP" and "synthetic campaign failure" in stop["error"]
    assert not (stage / "run" / "stage.json").exists()


def test_resolve_note_uses_the_run_override(tmp_path):
    plan = {"note_path": "docs/r1/authorizations/bound.md"}
    assert hpo_stage._resolve_note(plan) == Path(__file__).resolve().parents[2] / "docs/r1/authorizations/bound.md"
    override = tmp_path / "signed.md"
    assert hpo_stage._resolve_note(plan, override) == override


def test_output_check_rejects_an_output_inside_the_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    out = repo / "out"
    with pytest.raises(hpo_stage.StageStop, match="inside the checkout"):
        hpo_stage._output_check(out, repo)


def test_docs_or_tests_only():
    assert hpo_stage._docs_or_tests_only(["docs/r1/a.md", "r1/tests/test_a.py"])
    assert not hpo_stage._docs_or_tests_only(["r1/c3/d3/hpo_runner.py"])
    assert not hpo_stage._docs_or_tests_only(["canon/README.md"])


def test_changed_paths_and_the_docs_only_rule(tmp_path):
    import subprocess

    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.name", "t"], cwd=repo, check=True)
    (repo / "code.py").write_text("x\n")
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-qm", "base"], cwd=repo, check=True)
    base = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    (repo / "docs").mkdir()
    (repo / "docs" / "a.md").write_text("doc\n")
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-qm", "docs"], cwd=repo, check=True)
    assert hpo_stage._docs_or_tests_only(hpo_stage._changed_paths(repo, base))
    (repo / "code.py").write_text("changed\n")
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-qm", "code"], cwd=repo, check=True)
    changed = hpo_stage._changed_paths(repo, base)
    assert "code.py" in changed and not hpo_stage._docs_or_tests_only(changed)


def test_probe_audit_python_rejects_a_wrong_pin(monkeypatch):
    monkeypatch.setattr(hpo_stage, "_probe_worker_runtime", lambda python: {
        "worker_python": "/fake/python3", "worker_prefix": "/fake", "base_prefix": "/fake-base",
        "worker_versions": {"scikit-learn": "1.6.1", "numpy": "2.4.4", "scipy": "1.18.1",
                            "pandas": "2.2.2"},
        "package_list_sha256": "d" * 64, "python_version": "3.13.15"})
    with pytest.raises(hpo_stage.StageStop, match="frozen section 7.2 e1 basis"):
        hpo_stage._probe_audit_python(Path("/fake/python3"))


def test_note_requires_the_audit_and_worker_paths(tmp_path):
    path = write_note(tmp_path)
    text = path.read_text()
    path.write_text(text.replace(f"audit_python: {sys.executable}\n", ""), encoding="utf-8")
    with pytest.raises(hpo_stage.StageStop, match="lacks fields"):
        hpo_stage.read_note(path)


def test_worker_probe_resolves_the_path_python3(monkeypatch, tmp_path):
    """N1: the audit observes ``python3`` from PATH; the probe must record that identity."""
    bindir = tmp_path / "bin"
    bindir.mkdir()
    (bindir / "python").symlink_to(sys.executable)
    (bindir / "python3").symlink_to(sys.executable)
    seen = {}

    def fake_output(command, **kwargs):
        seen["command"] = list(command)
        return json.dumps({
            "worker_python": str(bindir / "python3"),
            "worker_python_realpath": str(Path(sys.executable).resolve()),
            "prefix": str(tmp_path / "venv"),
            "base_prefix": str(tmp_path / "base"),
            "version": "3.13.15",
            "versions": {"scikit-learn": "1.8.0", "numpy": "2.4.4", "scipy": "1.17.1",
                         "pandas": "3.0.3"},
            "package_list_sha256": "d" * 64,
        })

    monkeypatch.setattr(hpo_stage.subprocess, "check_output", fake_output)
    probe = hpo_stage._probe_worker_runtime(bindir / "python")
    assert Path(seen["command"][0]) == bindir / "python3"
    assert probe["worker_python"] == str(bindir / "python3")


def test_campaign_worker_requires_the_d3_package_basis(monkeypatch):
    def wrong(python):
        return {"worker_python": "/fake/python3", "worker_prefix": "/fake", "base_prefix": "/fake-base",
                "worker_versions": {"scikit-learn": "1.5.1", "numpy": "2.4.4", "scipy": "1.17.1",
                                    "pandas": "3.0.3"}, "package_list_sha256": "d" * 64,
                "python_version": "3.13.15"}

    monkeypatch.setattr(hpo_stage, "_probe_worker_runtime", wrong)
    with pytest.raises(hpo_stage.StageStop, match="campaign worker differs"):
        hpo_stage._probe_campaign_worker(Path("/fake/python3"))


def test_cpu_lock_is_exclusive(tmp_path):
    pytest.importorskip("fcntl")
    with hpo_stage._cpu_lock(tmp_path):
        with pytest.raises(hpo_stage.StageStop, match="leased by another job"):
            with hpo_stage._cpu_lock(tmp_path):
                pass


def test_engineering_smoke_records_the_real_path_shape(tmp_path, monkeypatch):
    out = tmp_path / "smoke"
    cache = synthetic_cache(monkeypatch, tmp_path)
    monkeypatch.setattr(hpo_stage, "_apply_cpu_block", lambda: None)
    monkeypatch.setattr(hpo_stage, "_set_thread_caps", lambda: None)
    monkeypatch.setattr(hpo_stage, "_probe_campaign_worker", _fake_audit_worker)
    monkeypatch.setattr(hpo_stage, "_probe_audit_python", _fake_audit_worker)
    monkeypatch.setattr(hpo_stage, "_host_state", lambda workers: {"hostname": "test", "cpu_count": 40,
                                                                   "workers": workers})
    monkeypatch.setattr(hpo_stage, "_repo_state", lambda root: {"code_commit": "a" * 40,
                                                                "code_dirty": False, "docs_dirty": False})
    # A bin directory whose python3 differs from the caller's PATH.  The in-process audit
    # runner starts nodes as ``python3``; the smoke must lead PATH with the probed worker.
    bindir = tmp_path / "audit-bin"
    bindir.mkdir()
    (bindir / "python").symlink_to(sys.executable)
    (bindir / "python3").symlink_to(sys.executable)
    original_path = os.environ.get("PATH", "")
    seen = {}

    def campaign(payload):
        path = Path(payload["output_root"])
        path.mkdir(parents=True)
        (path / "charged_runs.json").write_text(json.dumps(
            [{"success": True, "seconds": 1.0}] * 20 + [{"success": False, "seconds": 0.5}]))
        return {"campaign_id": payload["campaign_id"], "path": str(path)}

    def audit(campaign_dir, out_dir, **kwargs):
        seen["python3"] = shutil.which("python3")
        return [object()] * len(kwargs["seeds"])

    try:
        smoke = hpo_stage.engineering_smoke(repo_root=Path(__file__).resolve().parents[2], harness=HARNESS,
                                            data_cache_root=cache, worker_python=Path(sys.executable),
                                            audit_python=bindir / "python", out=out,
                                            campaign_runner=campaign, audit_runner=audit)
    finally:
        os.environ["PATH"] = original_path
    assert smoke["status"] == "PASS" and len(smoke["campaigns"]) == 8
    assert all(c["worker_runs"] == 21 and c["worker_successes"] == 20 for c in smoke["campaigns"])
    assert seen["python3"] == str(bindir / "python3")
    assert smoke["projection"]["projected_total_hours"] > 0
    assert (out / "smoke.json").is_file() and (out / "SHA256SUMS").is_file()
