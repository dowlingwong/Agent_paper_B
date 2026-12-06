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


def test_authorize_binds_published_note_and_threshold(tmp_path, monkeypatch):
    from r1.c3.train import p4_phase2 as data

    if not shutil.which("ssh-keygen"):
        pytest.skip("OpenSSH is unavailable")

    root = tmp_path.resolve()
    publisher, caller, launch_checkout = (root / name for name in ("publication", "caller", "launch"))
    publisher.mkdir()

    def git(root, *args):
        return launch.git(root, *args).decode().strip()

    def commit(message, *options):
        git(publisher, "add", ".")
        git(publisher, "commit", *options, "-m", message)
        return git(publisher, "rev-parse", "HEAD")

    note_path = "docs/r1/authorizations/trackp_p4_phase2_20261206.md"
    plan = publisher / "docs/r1/PLAN.md"
    plan.parent.mkdir(parents=True)
    pinned_plan = (
        "## 10. Open decisions\n\n### 6 December 2026 — Train/dev release (author)\n\n"
        "| ID | Decision |\n| --- | --- |\n"
        "| R1-T1-LABELS-UNSEAL | Synthetic train/dev release |\n"
    )
    plan.write_text(pinned_plan)
    tail_path = data.release.G5_TAILS_AMENDMENT_PATH
    (publisher / tail_path).parent.mkdir(parents=True, exist_ok=True)
    (publisher / tail_path).write_text("Synthetic tail-law amendment\n")
    (publisher / launch.READINGS).write_text("Synthetic readings amendment\n")
    label_marker = "synthetic-source-marker.json"
    (publisher / label_marker).write_text("{}\n")
    key = root / "synthetic-project-key"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
    signers = publisher / launch.SIGNERS
    signers.parent.mkdir(parents=True)
    signers.write_text("synthetic-p4 " + key.with_suffix(".pub").read_text())

    git(publisher, "init", "-b", "main")
    git(publisher, "config", "user.name", "Phase 2 fixture")
    git(publisher, "config", "user.email", "p4@example.invalid")
    git(publisher, "config", "commit.gpgsign", "false")
    git(publisher, "config", "gpg.format", "ssh")
    git(publisher, "config", "user.signingkey", str(key))
    caller_pin = commit("Pin synthetic caller authority")
    git(root, "clone", str(publisher), str(caller))
    monkeypatch.setattr(launch, "CALLER", caller_pin)
    monkeypatch.setattr(data, "AUTHORITY", ("docs/r1/PLAN.md",))
    monkeypatch.setattr(data.D, "P4_SOURCE_LABEL_BLOCK", label_marker)
    monkeypatch.setattr(data.D, "P4_SOURCE_LABEL_BLOB", git(publisher, "rev-parse", f"HEAD:{label_marker}"))
    # These earlier release prerequisites have their own tests. The note, receipt,
    # live publication, project signature and launcher binding checks are real.
    monkeypatch.setattr(data, "require_d8_confirmation", lambda: None)
    monkeypatch.setattr(data.release, "release_row", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(data.release, "split_v2_amendment", lambda *_: None)
    real_git = data._git

    def fixture_origin(checkout, *args):
        # Keep the transport local while satisfying the production origin-name guard.
        if args == ("remote", "get-url", "origin"):
            return b"https://github.com/dowlingwong/Agent_paper_B.git\n"
        return real_git(checkout, *args)

    monkeypatch.setattr(data, "_git", fixture_origin)
    data_pin = publisher / launch.DATA_SPEC
    data_pin.parent.mkdir(parents=True, exist_ok=True)
    sources = {}
    for name in data.SOURCES:
        files = ("proposals.jsonl", "build.json") if name == "g5" else ("proposals.jsonl", "build.json", "configs.json")
        sources[name] = {
            "table": str(root / "tables" / name), "release_root": str(root / "releases"),
            "table_sha256": dict.fromkeys(files, "a" * 64), "receipt_sha256": "b" * 64,
        }
    sources["sweep2"].update(index=str(root / "index.json"), index_sha256="c" * 64)
    fixture_data = {"schema": data.SPEC_SCHEMA, "paper_commit": caller_pin, "sources": sources}
    data_pin.write_text(json.dumps(fixture_data))
    data_sha = launch.digest(data_pin.read_bytes())
    parent = commit("Pin the fixture launcher data spec")

    preflight = root / "preflight.json"
    receipt = {
        **data._authority(caller, caller_pin), "schema": data.PREFLIGHT_SCHEMA,
        "label": "ENGINEERING_ONLY", "spec_sha256": data_sha, "opened_label_files": 0,
        "metadata_receipt_probes": {
            name: {"receipt_sha256": source["receipt_sha256"]}
            for name, source in fixture_data["sources"].items()
        },
    }
    preflight.write_text(json.dumps(receipt))
    preflight_sha = launch.digest(preflight.read_bytes())
    readings_sha = launch.digest((publisher / launch.READINGS).read_bytes())
    spec_path = publisher / launch.SPEC_PATH
    spec_path.parent.mkdir(parents=True)
    spec_fields = {
        "schema": "trackp_p4_phase2_launch/v1", "launcher_commit": parent,
        "paper_commit": caller_pin, "run_id": launch.RUN_ID, "harness_commit": launch.HARNESS,
        "data_spec_sha256": data_sha, "preflight_sha256": preflight_sha,
        "readings_sha256": readings_sha, "host_config_sha256": "a" * 64, "sft_config_sha256": "b" * 64,
        "stage_reporting_threshold_gpu_hours": 255,
    }
    spec_path.write_text(json.dumps(spec_fields))
    spec, spec_sha = launch.launch_spec(spec_path)
    bad_spec = root / "wrong-threshold.json"
    bad_spec.write_text(json.dumps({**spec_fields, "stage_reporting_threshold_gpu_hours": 254}))
    with pytest.raises(launch.LaunchStop, match="launch spec differs from the reviewed phase-2 schema or scope"):
        launch.launch_spec(bad_spec)
    signed = commit("Sign only the synthetic spec", "-S")
    git(root, "clone", str(publisher), str(launch_checkout))
    monkeypatch.setattr(launch, "LAUNCH_ROOT", launch_checkout)
    args = SimpleNamespace(caller=caller, preflight=preflight)

    def publish_note(threshold, *, bind_note):
        note = publisher / note_path
        note.write_text(
            "Synthetic stage note\n\n```text\napproved: true\nphase: 2\nsigned_by: fixture\n"
            f"paper_commit: {caller_pin}\ndata_spec_sha256: {data_sha}\n"
            f"T1_train_dev_receipt_sha256: {fixture_data['sources']['g5']['receipt_sha256']}\n"
            f"phase2_second_guard_preflight_sha256: {preflight_sha}\n"
            f"g5_readings_amendment_sha256: {readings_sha}\nproject_signed_launch_commit: {signed}\n"
            f"spec_sha256: {spec_sha}\nrun_id: {launch.RUN_ID}\n"
            f"stage_reporting_threshold_gpu_hours: {threshold}\n```\n"
        )
        if bind_note:
            note_sha = launch.digest(note.read_bytes())
            plan.write_text(
                pinned_plan + "\n### 6 December 2026 — P.4 phase 2 (author)\n\n"
                "| ID | Decision |\n| --- | --- |\n"
                f"| R1-P4-PHASE2-A5-LAUNCH | Use the signed P.4 phase-2 authorization `{note_path}` "
                f"(sha256 `{note_sha}`). |\n"
            )
        return commit(f"Publish fixture with threshold {threshold}")

    published = publish_note(255, bind_note=True)
    assert launch.authorize(args, spec, spec_sha) == (
        fixture_data, {"spec_sha256": spec_sha, "project_signed_launch_commit": signed,
                       "published_main": published}
    )
    publish_note(254, bind_note=False)
    with pytest.raises(data.Phase2Error, match="published phase-2 note does not bind"):
        launch.authorize(args, spec, spec_sha)
    publish_note(254, bind_note=True)
    with pytest.raises(launch.LaunchStop, match="signed note differs from the exact launch binding"):
        launch.authorize(args, spec, spec_sha)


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
