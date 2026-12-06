"""Desk tests for the P.4 launch split. Only synthetic rows and signer fixtures."""

import contextlib
import json
from pathlib import Path
import shutil
import subprocess
from types import SimpleNamespace

import pytest

from r1.scripts.htcondor.trackp_p4 import p4_phase2_launch as launch

from r1.tests.test_trackp_p4_phase2 import combined  # noqa: F401


BINDING = {"spec_sha256": "d" * 64, "project_signed_launch_commit": "e" * 40,
           "published_main": "f" * 40}


def test_roster_keeps_full_controls_and_suppresses_empty_suite(capsys):
    assert launch.main(["roster"]) == 0
    roster = json.loads(capsys.readouterr().out)
    assert sum(cell[0] == "full" for cell in roster["grid"]) == 72
    assert len({tuple(row) for row in roster["grid"]}) == 396
    assert all(row[2] in launch.KEV for row in roster["grid"] if row[0] != "full")
    assert roster["learning"]["full_points_below_actual_train_count"] == [250, 500, 1000, 2000]
    assert roster["downstream_stop"] == "suite:autoresearch"
    assert all(row[0] != roster["downstream_stop"] for row in roster["grid"])
    assert [launch.head_form(arm) for arm in launch.ARMS] == [
        "softmax12", "softmax12", "linear12", "linear12"]


def test_production_commands_require_isolation_before_reading_any_binding(monkeypatch, capsys):
    monkeypatch.setattr(launch, "launch_spec", lambda _: pytest.fail("opened a launch spec"))
    assert launch.main(["fit"]) == 2
    assert "Python -IB" in capsys.readouterr().err


def test_commit_verification_rejects_unsigned_and_extra_files(tmp_path):
    if not shutil.which("ssh-keygen"):
        pytest.skip("OpenSSH is unavailable")
    repo = tmp_path / "publication"
    repo.mkdir()
    git = lambda *args: launch.git(repo, *args).decode().strip()
    git("init", "-b", "main")
    git("config", "user.name", "Synthetic P4 signer")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "commit.gpgsign", "false")
    key = tmp_path / "synthetic-project-key"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
    public = repo / launch.SIGNERS
    public.parent.mkdir(parents=True)
    public.write_text("synthetic-p4 " + key.with_suffix(".pub").read_text())
    git("add", launch.SIGNERS)
    git("commit", "-m", "Published fixture code")
    parent = git("rev-parse", "HEAD")
    spec = repo / launch.SPEC_PATH
    spec.parent.mkdir(parents=True)
    spec.write_text("{}\n")
    sha = launch.digest(spec.read_bytes())
    git("add", launch.SPEC_PATH)
    git("commit", "-m", "Unsigned fixture")
    unsigned = git("rev-parse", "HEAD")
    with pytest.raises(subprocess.CalledProcessError):
        launch.verify_signed_checkout(repo, {"launcher_commit": parent}, sha, unsigned)
    git("-c", "gpg.format=ssh", "-c", f"user.signingkey={key}", "commit", "-S", "--amend", "--no-edit")
    signed = git("rev-parse", "HEAD")
    assert launch.verify_signed_checkout(repo, {"launcher_commit": parent}, sha, signed) == signed
    (repo / "extra.py").write_text("# fixture\n")
    git("add", "extra.py")
    git("-c", "gpg.format=ssh", "-c", f"user.signingkey={key}", "commit", "-S", "--amend", "--no-edit")
    with pytest.raises(launch.LaunchStop, match="add the launch spec alone"):
        launch.verify_signed_checkout(repo, {"launcher_commit": parent}, sha, git("rev-parse", "HEAD"))


def install_build(root, built, variant):
    source, manifest, _, rows = built(variant)
    group = root / variant
    shutil.copytree(source, group / "data")
    manifest["phase2"]["paper_commit"] = launch.CALLER
    path = group / "data/sft_data.json"
    path.write_text(json.dumps(manifest))
    sha = launch.digest(path.read_bytes())
    launch.write(group / "build-receipt.json", {"launch": BINDING, "manifest_sha256": sha})
    return group, manifest["phase2"]["data_spec_sha256"], sha, rows


def test_weighted_fit_reuses_stage_s_and_writes_suite_receipt(combined, tmp_path, monkeypatch):
    torch = pytest.importorskip("torch")
    from r1.c3.train import model, p4_phase2, sft, tiny
    from r1.scripts import trackp

    group, data_sha, _, _ = install_build(tmp_path / "full", combined, "pooled")
    caller = Path(__file__).resolve().parents[2]
    args = SimpleNamespace(arm="kev-0.8b", variant="pooled", fold="full", lr=1e-5, seed=0,
                           rows=None, caller=caller, assets=tmp_path, gpu="0", attempt="01")
    spec = {"data_spec_sha256": data_sha, "sft_config_sha256":
            launch.digest((caller / launch.SFT_CONFIG).read_bytes())}
    host = {"direct": {"lock_dir": str(tmp_path), "min_free_mib": "46000"},
            "gpu": {"name": "Ada synthetic", "compute_capability": "8.9"}}

    @contextlib.contextmanager
    def lease(*args, **kwargs):
        yield {"gpu_uuid": "GPU-fixture", "held_device_hours": 0.001}

    class SyntheticForecaster(tiny.HashBagModel):
        def save(self, path):
            record = super().save(path)
            launch.write(path / model.MANIFEST, record)
            return record

    def tiny_model(args, _config):
        assert args.head_form == "softmax12"
        return SyntheticForecaster(seed=args.seed), None, None, {"kind": "synthetic"}

    real_loss = sft.stage_s_loss_fn
    calls = []

    def recording_loss(kind):
        def loss(out, rows):
            calls.append([row["loss_weight"] for row in rows])
            return real_loss(kind)(out, rows)
        return loss

    monkeypatch.setattr(launch, "model_config", lambda *args: {})
    monkeypatch.setattr(launch, "fit_lease", lease)
    monkeypatch.setattr(trackp, "_build", tiny_model)
    monkeypatch.setattr(sft, "stage_s_loss_fn", recording_loss)
    device, runtime = host, {"kind": "synthetic"}
    cell = group / launch.run_name(args.arm, args.lr, args.seed)
    launch.fit_attempt(args, spec, BINDING, group, cell, (device, runtime))
    attempt = launch.completed_attempt(cell)
    assert calls and any(min(weights) < max(weights) for weights in calls)
    assert attempt.name == "attempt-01"
    sealed, _ = p4_phase2._json(attempt / "complete.json")
    report, sha = p4_phase2._json(attempt / "suites.json")
    assert sealed["suites_sha256"] == sha
    assert report["dev_reporting"] == "uncalibrated"
    assert set(report["suites"]) == {"MLAgentBench", "T0"}
    assert report["provenance"]["calibration_sha256"] is None
    with pytest.raises(launch.LaunchStop, match="already has a completed fit"):
        launch.fit_attempt(args, spec, BINDING, group, cell, (device, runtime))


def test_grid_selects_uncalibrated_then_calibrates_seed_zero(combined, tmp_path, monkeypatch):
    pytest.importorskip("torch")
    from r1.c3.arms_freeze import tree_sha256
    from r1.c3.train import model, p4_phase2

    root = tmp_path / "full"
    monkeypatch.setattr(launch, "ARMS", launch.KEV)
    spec = None
    for variant, arm, rate, seed in launch.grid("full"):
        group = root / variant
        if not group.exists():
            _, data_sha, _, _ = install_build(root, combined, variant)
            spec = {"data_spec_sha256": data_sha}
        manifest, sha = launch.data_binding(group / "data", spec, BINDING, variant, "full")
        rows = p4_phase2._data_rows(group / "data", manifest)
        attempt = group / launch.run_name(arm, rate, seed) / "attempt-01"
        best = attempt / "stage_s/best"
        best.mkdir(parents=True)
        weights = best / "weights.bin"
        weights.write_bytes(b"synthetic checkpoint bytes")
        launch.write(best / model.MANIFEST, {"files": {"weights.bin": launch.digest(weights.read_bytes())}})
        probabilities = {row["proposal_id"]: row["y"] if rate == 3e-5 else [1 / 12] * 12
                         for row in rows if row["split"] == "val"}
        probs = {"arm": arm, "variant": variant, "fold": "full", "lr": rate, "seed": seed,
                 "checkpoint_sha256": launch.checkpoint_digest(attempt), "data_sha256": sha,
                 "selection_sha256": None, "calibration_sha256": None, "probabilities": probabilities}
        launch.write(attempt / "predictions.json", probs)
        pred_sha = launch.digest((attempt / "predictions.json").read_bytes())
        out = p4_phase2.suite_report(group / "data", sha, attempt / "predictions.json", pred_sha)
        launch.write(attempt / "suites.json", out)
        suite_sha = launch.digest((attempt / "suites.json").read_bytes())
        launch.write(attempt / "complete.json", {"launch": BINDING, "prediction_sha256": pred_sha,
                                                "suites_sha256": suite_sha,
                                                "best_tree_sha256": tree_sha256(best)})
    launch.select(spec, BINDING, root, "full")
    selection = json.loads((root / "selection.json").read_bytes())
    assert selection["primary_kev"] == "kev-0.8b/sweep2_only"
    chosen = selection["candidates"][selection["primary_kev"]]
    assert chosen["lr"] == 3e-5 and chosen["seed"] == 0
    launch.calibrate(spec, BINDING, root, "full", "kev-0.8b")
    cal = root / "sweep2_only" / launch.run_name("kev-0.8b", 3e-5, 0) / "attempt-01/calibrated"
    report = json.loads((cal / "suites.json").read_bytes())
    assert report["dev_reporting"] == "calibrated"
    assert report["provenance"]["selection_sha256"] == launch.digest((root / "selection.json").read_bytes())


def test_primary_tie_winner_is_always_in_calibration_roster():
    scores = {"kev-4b/pooled": 1.0, "kev-0.8b/pooled": 1.0 - 0.6e-9,
              "kev-0.8b/sweep2_only": 1.0 - 1.1e-9, "kev-4b/sweep2_only": 0.9}
    selected, by_arm = launch.choose_arms({
        name: {"score": score, "pool": name.split("/")[1],
               "base_params": 4.0 if name.startswith("kev-4b") else 0.8} for name, score in scores.items()
    })
    assert selected == by_arm["kev-0.8b"] == "kev-0.8b/pooled"


def test_lease_records_shared_oom_as_infrastructure(tmp_path, monkeypatch):
    torch = pytest.importorskip("torch")
    from r1.c3.train import run
    from r1.scripts.htcondor.trackp_p4 import p4_direct

    config = {"direct": {"lock_dir": str(tmp_path), "min_free_mib": "46000"},
              "gpu": {"name": "Ada synthetic", "compute_capability": "8.9"}}
    card = {"uuid": "GPU-fixture", "name": "Ada synthetic", "compute_capability": "8.9",
            "memory_free_mib": 47500}
    occupancy = iter(({"count": 1, "memory_mib": 300}, {"count": 0, "memory_mib": 0}))

    @contextlib.contextmanager
    def lease(*args, **kwargs):
        assert kwargs["lock_path"] == tmp_path / "gpu3.lock"
        assert not kwargs["check_processes"]
        yield {}

    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    monkeypatch.setattr(run, "gpu_lease", lease)
    monkeypatch.setattr(run, "_leased_card", lambda *_: (3, card["uuid"]))
    monkeypatch.setattr(run, "_check_cuda_card", lambda *_: None)
    monkeypatch.setattr(run, "foreign_compute_processes", lambda *_: next(occupancy))
    monkeypatch.setattr(p4_direct, "query_card", lambda *_: card)
    with pytest.raises(torch.OutOfMemoryError):
        with launch.fit_lease(config, "3", tmp_path):
            raise torch.OutOfMemoryError("synthetic OOM")
    receipt = json.loads((tmp_path / "lease-receipt.json").read_text())
    assert receipt["held_device_hours"] >= 0
    assert receipt["other_processes_start"]["count"] == 1
    assert receipt["stop_class"] == "infrastructure"
