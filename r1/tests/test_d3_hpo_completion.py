"""Remedy-B tests: bounded worker-probe retry and HPO-REF audit completion.

These are synthetic tests.  They read no label, evaluation value or sealed production tree.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from r1.c3 import d3_analysis as D3
from r1.c3 import audit
from r1.c3.d3 import hpo_stage


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_manifest(root: Path) -> None:
    manifest = root / "SHA256SUMS"
    lines = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path != manifest:
            lines.append(f"{_sha(path)}  {path.relative_to(root).as_posix()}")
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _probe_payload(*, prefix: str = "/venv") -> dict:
    return {
        "worker_python": sys.executable,
        "worker_python_realpath": os.path.realpath(sys.executable),
        "prefix": prefix,
        "base_prefix": "/usr",
        "versions": {"scikit-learn": "1.8.0", "numpy": "2.4.4", "scipy": "1.17.1", "pandas": "3.0.3"},
        "package_list_sha256": "a" * 64,
    }


def _probe_expected() -> dict:
    return {
        "worker_python": sys.executable,
        "worker_prefix": "/venv",
        "worker_versions": {"scikit-learn": "1.8.0", "numpy": "2.4.4", "scipy": "1.17.1", "pandas": "3.0.3"},
        "package_list_sha256": "a" * 64,
    }


def test_worker_probe_retries_only_transient_failures(monkeypatch):
    calls = {"n": 0}

    def fake(*args, **kwargs):
        calls["n"] += 1
        if calls["n"] < 3:
            raise subprocess.TimeoutExpired(["python3"], 30)
        return json.dumps(_probe_payload())

    monkeypatch.setattr(audit.subprocess, "check_output", fake)
    observed = audit.worker_runtime(_probe_expected(), "python3 -c pass",
                                    {"PATH": os.environ.get("PATH", "")},
                                    attempts=3, retry_seconds=0)
    assert calls["n"] == 3
    assert observed["worker_command_python"]


def test_worker_probe_does_not_retry_an_identity_mismatch(monkeypatch):
    calls = {"n": 0}

    def fake(*args, **kwargs):
        calls["n"] += 1
        return json.dumps(_probe_payload(prefix="/wrong"))

    monkeypatch.setattr(audit.subprocess, "check_output", fake)
    with pytest.raises(ValueError, match="mismatch"):
        audit.worker_runtime(_probe_expected(), "python3 -c pass",
                             {"PATH": os.environ.get("PATH", "")},
                             attempts=3, retry_seconds=0)
    assert calls["n"] == 1


def test_worker_probe_does_not_retry_a_nonzero_interpreter(monkeypatch):
    calls = {"n": 0}

    def fake(*args, **kwargs):
        calls["n"] += 1
        raise subprocess.CalledProcessError(7, ["python3", "-c", "pass"])

    monkeypatch.setattr(audit.subprocess, "check_output", fake)
    with pytest.raises(ValueError, match="CalledProcessError"):
        audit.worker_runtime(_probe_expected(), "python3 -c pass",
                             {"PATH": os.environ.get("PATH", "")},
                             attempts=3, retry_seconds=0)
    assert calls["n"] == 1


def test_worker_probe_failure_preserves_the_cause(monkeypatch):
    calls = {"n": 0}

    def fake(*args, **kwargs):
        calls["n"] += 1
        raise OSError("Input/output error")

    monkeypatch.setattr(audit.subprocess, "check_output", fake)
    with pytest.raises(ValueError, match="after 3 attempt.*OSError: Input/output error"):
        audit.worker_runtime(_probe_expected(), "python3 -c pass",
                             {"PATH": os.environ.get("PATH", "")},
                             attempts=3, retry_seconds=0)
    assert calls["n"] == 3


def _synthetic_stage(tmp_path: Path) -> Path:
    stage = tmp_path / "stage"
    run = stage / "run"
    (run / "audits").mkdir(parents=True)
    (run / "campaigns").mkdir()
    grid = []
    records = []
    for node in D3.NODES:
        for arm in D3.ARMS_HPO:
            for seed in D3.INSTANCE_SEEDS:
                cid = f"HPO-REF__{arm}__{node}__s{seed}__r0"
                grid.append({"campaign_id": cid, "arm": arm, "node": node,
                             "instance_seed": int(seed), "repetition": 0,
                             "start_config_sha256": "f" * 64, "data_cache_sha256": None})
                campaign = run / "campaigns" / cid / "attempt"
                campaign.mkdir(parents=True)
                (campaign / "charged_runs.json").write_text(
                    json.dumps([{"success": True}] * D3.W), encoding="utf-8")
                records.append({"campaign_id": cid, "path": str(campaign),
                                "worker_successes": D3.W, "worker_failures": 0,
                                "worker_seconds": 0.0})
                if node != hpo_stage.COMPLETION_NODE:
                    audit_dir = run / "audits" / cid
                    audit_dir.mkdir()
                    (audit_dir / "outcome_row.json").write_text(
                        json.dumps({"campaign_id": cid, "proposals": 80, "worker_runs": D3.W}),
                        encoding="utf-8")
                    (audit_dir / "g7_audit.json").write_text("{}", encoding="utf-8")
                    (audit_dir / "SHA256SUMS").write_text("synthetic\n", encoding="utf-8")
    # one missing tabular audit already has an empty directory, the other 35 do not exist
    tabular = [row for row in grid if row["node"] == hpo_stage.COMPLETION_NODE]
    (run / "audits" / tabular[0]["campaign_id"]).mkdir()
    (run / "inputs").mkdir()
    (run / "inputs" / "note.md").write_text("synthetic prior note\n", encoding="utf-8")
    (run / "campaigns.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    (run / "STOP.json").write_text(json.dumps({"status": "STOP", "error": "synthetic"}), encoding="utf-8")
    plan = {
        "schema": hpo_stage.PLAN_SCHEMA, "stage": hpo_stage.STAGE,
        "code_commit": "a" * 40, "plan_sha256": "a" * 64, "predeclaration_sha256": "b" * 64,
        "repetitions": D3.REPETITIONS, "workers": hpo_stage.MAX_WORKERS,
        "cpu_block": hpo_stage.CPU_BLOCK_LABEL,
        "data_cache": {"path": "/synthetic/cache", "tree_sha256": "c" * 64,
                       "manifest_sha256": "d" * 64},
        "smac": {"pins_sha256": "e" * 64}, "analysis_sha256": "1" * 64,
        "harness_commit": "f" * 40, "audit_python": "/synthetic/audit-python",
        "worker_python": "/synthetic/worker-python", "audit_worker": {}, "worker": {},
        "grid": grid,
    }
    plan.pop("plan_sha256", None)
    plan["plan_sha256"] = hpo_stage.sha256_json(plan)
    preflight = {"verdict": "PASS", "inert": True, "worker_runs": 0, "manager_calls": 0,
                 "plan_sha256": plan["plan_sha256"], "audit_worker": {}, "worker": {}}
    (stage / "plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    (stage / "preflight.json").write_text(json.dumps(preflight, indent=2), encoding="utf-8")
    _write_manifest(run)
    return stage


def test_check_completion_finds_exactly_the_36_tabular_audits(tmp_path):
    stage = _synthetic_stage(tmp_path)
    checked = hpo_stage.check_completion(stage)
    assert checked["scene"]["campaigns"] == 252
    assert checked["scene"]["completed_audits"] == 216
    assert checked["scene"]["missing_audits"] == 36
    assert checked["scene"]["empty_audit_dirs"] == [checked["scene"]["missing_campaign_ids"][0]]
    assert all("__tabular_mlp__" in cid for cid in checked["scene"]["missing_campaign_ids"])


def test_check_completion_exercises_the_sigma_source_before_any_lease(tmp_path, monkeypatch):
    stage = _synthetic_stage(tmp_path)

    def missing_sigma():
        raise hpo_stage.StageStop("the noise summary's sha256 differs from the pinned D28 noise source")

    monkeypatch.setattr(hpo_stage, "_sigma_table", missing_sigma)
    with pytest.raises(hpo_stage.StageStop, match="noise summary"):
        hpo_stage.check_completion(stage)


def _preserve_attempt1(stage: Path) -> tuple[Path, str, str]:
    run = stage / "run"
    stop = run / hpo_stage.COMPLETION_STOP_NAME
    manifest = run / hpo_stage.COMPLETION_MANIFEST_NAME
    stop.write_bytes(b'{"status": "STOP", "attempt": 1}\n')
    manifest.write_bytes(b"attempt-1 completion manifest\n")
    preserved = stage / "completion-attempt-20261210a"
    preserved.mkdir()
    shutil.move(str(stop), str(preserved / stop.name))
    shutil.move(str(manifest), str(preserved / manifest.name))
    return preserved, _sha(preserved / stop.name), _sha(preserved / manifest.name)


def test_check_completion_verifies_moved_attempt1_receipts(tmp_path, monkeypatch):
    stage = _synthetic_stage(tmp_path)
    preserved, stop_sha, manifest_sha = _preserve_attempt1(stage)
    monkeypatch.setattr(hpo_stage, "COMPLETION_ATTEMPT1_STOP_SHA256", stop_sha)
    monkeypatch.setattr(hpo_stage, "COMPLETION_ATTEMPT1_MANIFEST_SHA256", manifest_sha)
    checked = hpo_stage.check_completion(stage, preserved_attempt=preserved)
    assert checked["scene"]["preserved_attempt"]["stop_sha256"] == stop_sha
    assert checked["scene"]["preserved_attempt"]["manifest_sha256"] == manifest_sha
    # The sealed run tree still verifies exactly; the two receipts are outside it.
    hpo_stage._verify_manifest(stage / "run", stage / "run" / "SHA256SUMS", allow_extra=False)


def test_check_completion_refuses_an_extra_file_in_the_preserved_attempt(tmp_path, monkeypatch):
    stage = _synthetic_stage(tmp_path)
    preserved, stop_sha, manifest_sha = _preserve_attempt1(stage)
    monkeypatch.setattr(hpo_stage, "COMPLETION_ATTEMPT1_STOP_SHA256", stop_sha)
    monkeypatch.setattr(hpo_stage, "COMPLETION_ATTEMPT1_MANIFEST_SHA256", manifest_sha)
    (preserved / "unexpected.txt").write_text("x", encoding="utf-8")
    with pytest.raises(hpo_stage.StageStop, match="exactly"):
        hpo_stage.check_completion(stage, preserved_attempt=preserved)


def test_check_completion_refuses_a_directory_in_the_preserved_attempt(tmp_path, monkeypatch):
    stage = _synthetic_stage(tmp_path)
    preserved, stop_sha, manifest_sha = _preserve_attempt1(stage)
    monkeypatch.setattr(hpo_stage, "COMPLETION_ATTEMPT1_STOP_SHA256", stop_sha)
    monkeypatch.setattr(hpo_stage, "COMPLETION_ATTEMPT1_MANIFEST_SHA256", manifest_sha)
    (preserved / "subdir").mkdir()
    with pytest.raises(hpo_stage.StageStop, match="only the two receipt files"):
        hpo_stage.check_completion(stage, preserved_attempt=preserved)


def test_check_completion_refuses_a_changed_preserved_attempt_receipt(tmp_path, monkeypatch):
    stage = _synthetic_stage(tmp_path)
    preserved, stop_sha, manifest_sha = _preserve_attempt1(stage)
    monkeypatch.setattr(hpo_stage, "COMPLETION_ATTEMPT1_STOP_SHA256", stop_sha)
    monkeypatch.setattr(hpo_stage, "COMPLETION_ATTEMPT1_MANIFEST_SHA256", manifest_sha)
    (preserved / hpo_stage.COMPLETION_STOP_NAME).write_bytes(b"changed\n")
    with pytest.raises(hpo_stage.StageStop, match="attempt-1 hash"):
        hpo_stage.check_completion(stage, preserved_attempt=preserved)


def test_check_completion_refuses_a_prior_completion_manifest_in_the_sealed_tree(tmp_path):
    stage = _synthetic_stage(tmp_path)
    (stage / "run" / hpo_stage.COMPLETION_MANIFEST_NAME).write_text("x", encoding="utf-8")
    with pytest.raises(hpo_stage.StageStop, match="already carries"):
        hpo_stage.check_completion(stage)


def test_full_checkout_requirement_rejects_a_sparse_checkout(monkeypatch, tmp_path):
    monkeypatch.setattr(hpo_stage, "_is_sparse_checkout", lambda root: True)
    with pytest.raises(hpo_stage.StageStop, match="sparse"):
        hpo_stage._require_full_checkout(tmp_path)


def test_full_checkout_requirement_needs_the_pinned_inputs(tmp_path, monkeypatch):
    monkeypatch.setattr(hpo_stage, "_is_sparse_checkout", lambda root: False)
    with pytest.raises(hpo_stage.StageStop, match="pinned input"):
        hpo_stage._require_full_checkout(tmp_path)


def test_check_completion_runs_the_signed_note_check_when_given(tmp_path, monkeypatch):
    stage = _synthetic_stage(tmp_path)
    seen = {"note": None}

    def fake_note(plan, preflight, stage_dir, note_path):
        seen["note"] = note_path
        return {"completion_attempt": "2"}, "f" * 64

    monkeypatch.setattr(hpo_stage, "_verify_completion_note", fake_note)
    monkeypatch.setattr(hpo_stage, "_sigma_table", lambda: {node: 0.1 for node in D3.NODES})
    note = tmp_path / "note.md"
    note.write_text("synthetic signed note\n", encoding="utf-8")
    checked = hpo_stage.check_completion(stage, note_path=note)
    assert seen["note"] == note
    assert checked["note_sha256"] == "f" * 64


def test_note_requires_plan_sha256(tmp_path):
    fields = {key: "x" for key in hpo_stage.NOTE_REQUIRED if key != "plan_sha256"}
    note = tmp_path / "note.md"
    note.write_text("# draft\n\n```text\n" + "".join(f"{k}: {v}\n" for k, v in fields.items()) + "```\n",
                    encoding="utf-8")
    with pytest.raises(hpo_stage.StageStop, match="lacks fields"):
        hpo_stage.read_note(note)


def test_check_completion_refuses_an_extra_sealed_file(tmp_path):
    stage = _synthetic_stage(tmp_path)
    (stage / "run" / "unexpected.txt").write_text("x", encoding="utf-8")
    with pytest.raises(hpo_stage.StageStop, match="unexpected file"):
        hpo_stage.check_completion(stage)


def test_complete_audits_requires_a_completion_note(tmp_path):
    stage = _synthetic_stage(tmp_path)
    with pytest.raises(hpo_stage.StageStop, match="needs --note"):
        hpo_stage.complete_audits(stage, jobs=hpo_stage.MAX_WORKERS, note_path=None)


def test_check_completion_refuses_a_missing_completed_audit(tmp_path):
    stage = _synthetic_stage(tmp_path)
    run = stage / "run"
    target = next(path for path in (run / "audits").iterdir()
                  if path.is_dir() and path.name.endswith("__digits_mlp__s6201__r0"))
    (target / "outcome_row.json").unlink()
    with pytest.raises(hpo_stage.StageStop, match="missing"):
        hpo_stage.check_completion(stage)


def test_check_completion_refuses_a_changed_completed_audit(tmp_path):
    stage = _synthetic_stage(tmp_path)
    run = stage / "run"
    target = next(path for path in (run / "audits").iterdir()
                  if path.is_dir() and path.name.endswith("__digits_mlp__s6201__r0"))
    (target / "outcome_row.json").write_text('{"campaign_id": "tampered"}', encoding="utf-8")
    with pytest.raises(hpo_stage.StageStop, match="changed"):
        hpo_stage.check_completion(stage)


def test_complete_audits_writes_36_rows_and_preserves_the_sealed_manifest(tmp_path, monkeypatch):
    stage = _synthetic_stage(tmp_path)
    run = stage / "run"
    plan = json.loads((stage / "plan.json").read_text(encoding="utf-8"))
    preflight = json.loads((stage / "preflight.json").read_text(encoding="utf-8"))
    before = json.loads(json.dumps(hpo_stage.check_completion(stage)["scene"]))
    original_manifest = (run / "SHA256SUMS").read_bytes()
    monkeypatch.setattr(hpo_stage, "_sigma_table", lambda: {node: 0.1 for node in D3.NODES})
    monkeypatch.setattr(hpo_stage.hpo, "build_table",
                        lambda rows, **kwargs: {"schema": "synthetic", "rows": rows})

    def fake_audit(campaign_dir, out_dir, **kwargs):
        out_dir.mkdir(parents=True)
        row = {"campaign_id": out_dir.name, "proposals": 80, "worker_runs": D3.W}
        (out_dir / "outcome_row.json").write_text(json.dumps(row), encoding="utf-8")
        (out_dir / "g7_audit.json").write_text("{}", encoding="utf-8")
        (out_dir / "SHA256SUMS").write_text("synthetic\n", encoding="utf-8")
        Path(kwargs["cache"]).write_text("", encoding="utf-8")
        return row

    result = hpo_stage._complete_audits_locked(
        stage, plan, preflight, {}, "b" * 64, jobs=hpo_stage.MAX_WORKERS,
        audit_runner=fake_audit, expected_scene=before)
    assert result["completed_audits"] == 36
    assert result["audits"] == 252 and result["existing_audits"] == 216
    assert (run / "completion.json").is_file()
    assert (run / "outcome_table.json").is_file()
    assert (run / "SHA256SUMS.completion").is_file()
    assert (run / hpo_stage.PRESERVED_EMPTY_AUDIT_DIR).is_dir()
    # The attempt-2 manifest bytes are unchanged and still verify; new files are additional only.
    assert (run / "SHA256SUMS").read_bytes() == original_manifest
    hpo_stage._verify_manifest(run, run / "SHA256SUMS", allow_extra=True)


def test_complete_audits_refuses_a_manifest_replaced_mid_run(tmp_path, monkeypatch):
    stage = _synthetic_stage(tmp_path)
    run = stage / "run"
    plan = json.loads((stage / "plan.json").read_text(encoding="utf-8"))
    preflight = json.loads((stage / "preflight.json").read_text(encoding="utf-8"))
    before = json.loads(json.dumps(hpo_stage.check_completion(stage)["scene"]))
    monkeypatch.setattr(hpo_stage, "_sigma_table", lambda: {node: 0.1 for node in D3.NODES})
    monkeypatch.setattr(hpo_stage.hpo, "build_table",
                        lambda rows, **kwargs: {"schema": "synthetic", "rows": rows})
    calls = {"n": 0}

    def fake_audit(campaign_dir, out_dir, **kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            (run / "SHA256SUMS").write_text("", encoding="utf-8")
        out_dir.mkdir(parents=True)
        row = {"campaign_id": out_dir.name, "proposals": 80, "worker_runs": D3.W}
        (out_dir / "outcome_row.json").write_text(json.dumps(row), encoding="utf-8")
        (out_dir / "g7_audit.json").write_text("{}", encoding="utf-8")
        (out_dir / "SHA256SUMS").write_text("synthetic\n", encoding="utf-8")
        Path(kwargs["cache"]).write_text("", encoding="utf-8")
        return row

    with pytest.raises(hpo_stage.StageStop, match="sealed SHA256SUMS file changed"):
        hpo_stage._complete_audits_locked(
            stage, plan, preflight, {}, "b" * 64, jobs=hpo_stage.MAX_WORKERS,
            audit_runner=fake_audit, expected_scene=before)
    assert (run / hpo_stage.COMPLETION_STOP_NAME).is_file()
    assert not (run / "stage.json").exists()
