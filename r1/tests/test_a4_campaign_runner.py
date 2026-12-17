"""Synthetic tests for the §4A runner over the released D.3b path (local/20261216-11).

Fake sidecar, scripted proposer and config-metric worker only; no real campaign, model
service, protected read or launch.  Covers card checks (a)-(e), the released recorder
acceptance, OpenML cache refusal, proposer/digest refusal, sidecar waiting events,
infrastructure-STOP retry admission and the pilot audit-plan builder.
"""
from __future__ import annotations

import hashlib
import inspect
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_live_binding as LB
from r1.c3 import live_ablation as LA
from r1.c3.d3 import adapter as A
from r1.c3.d3 import audit as G6
from r1.c3.d3.campaign_chunk import ChunkSpec
from r1.c3.d3.learned import FrozenA5Pin
from r1.c3.d3.snapshots import RecordingController, SnapshotRecorder, config_sha256
from r1.c3.d3_sidecar import D3SidecarRuleController
from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
from r1.c3.train import serialize as SER
from r1.c3.train.serialize import POOL
from r1.headroom.scripted_manager import ScriptedRandomManager
from r1.tests.c3_campaign_fixtures import HARNESS, SeededConfigMetricWorker

def _harness_has_d3b_verify_seed_base() -> bool:
    from r1.harness import import_harness
    import_harness()
    from autoresearch.control_plane.campaign import run_real_campaign
    return "verify_seed_base" in inspect.signature(run_real_campaign).parameters


if not _harness_has_d3b_verify_seed_base():
    pytest.skip("released D.3b campaign path requires harness pin 9bb416805175149eb87b71f28d77530572aa4bce "
                "(verify_seed_base); set AR_HARNESS_ROOT to the pinned D3b harness", allow_module_level=True)

RAW = [0.1, 0.0, 0.0, 0.05, 0.1, 0.15, 0.2, 0.2, 0.1, 0.05, 0.03, 0.02]
SEEDS = [3200001 + 2 * i for i in range(10)]
CONSTANTS = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
NOISE = "results/r1/noise/D28_REPAIR_20261027/summary.json"
PREDECL = "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261122.md"
SPLIT = "r1/c3/splits/c3_p3_split_v1.json"


def _sha_file(path: Path | str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _tokenizers():
    tok = lambda text, **kwargs: {"input_ids": text.split()}
    return dict.fromkeys(POOL, tok)


def _model_payload() -> dict:
    features = list(LA.X_BASE_FEATURES) + list(LA.X_MISSING_INDICATORS) + ["mode_is_second"]
    base = list(LA.X_BASE_FEATURES)
    y = [1.0 / 12.0] * 12
    return {
        "schema": LA.X_MODEL_SCHEMA, "mode": "reduced", "reason": "runner test",
        "features": features, "base_features": base,
        "modes": ["append_only_summary", "none"], "second_mode": "none",
        "k_neighbors": 20, "shrinkage": 10,
        "tasks": {"digits_mlp": {"means": [0.0] * len(base), "sds": [1.0] * len(base),
                                 "ids": ["r1"], "X": [[0.0] * len(features)], "Y": [y], "T": y}},
    }


def _write_x_model(tmp_path: Path) -> tuple[Path, str]:
    path = tmp_path / "x_model.json"
    raw = (json.dumps(_model_payload(), sort_keys=True, separators=(",", ":")) + "\n").encode()
    path.write_bytes(raw)
    return path, hashlib.sha256(raw).hexdigest()


def _d3_doc(*, stage: str = "b", arms: list[str] | None = None, data_cache_root=None) -> dict:
    if arms is None:
        arms = ["A3", "A5"] if stage == "b" else list(A.D3A_ARMS)
    doc = {
        "schema": A.SCHEMA, "stage": stage, "campaign_model": "NVIDIA GeForce RTX 4090",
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
        "nodes": list(A.D3_NODES), "arms": list(arms),
        "route": {"llama_server_sha256": "1" * 64},
    }
    if data_cache_root is not None:
        doc["data_cache_root"] = str(data_cache_root)
    return doc


REPO = Path(A.REPO)


def _manifest_doc(arm: str, *, sidecar_url: str = "http://127.0.0.1:18087",
                  sidecar_digest: str = "a" * 64, x_model_path: Path | str = "",
                  x_model_sha: str = "b" * 64, task: str = "digits_mlp", seed: int = 3,
                  arm_order: list[str] | None = None, audit_seeds: list[int] | None = None,
                  max_attempts: int = 2, data_cache_root=None) -> dict:
    stage = "a" if arm == "L" else "b"
    arms = list(A.D3A_ARMS) if stage == "a" else ["A3", "A5"]
    d3 = _d3_doc(stage=stage, arms=arms, data_cache_root=data_cache_root)
    pins: dict = {}
    if arm in ("F", "X"):
        pins = {
            "sidecar": {"url": sidecar_url, "expected_digest": sidecar_digest},
            "x_model": {"path": str(x_model_path), "sha256": x_model_sha},
        }
    def _entry(path: Path, digest: str | None = None) -> dict:
        return {"path": str(path), "sha256": digest or _sha_file(path)}

    if arm in ("F", "X"):
        x_binding = _entry(Path(x_model_path) if x_model_path else REPO / CONSTANTS, str(x_model_sha))
    else:
        x_binding = _entry(REPO / CONSTANTS)
    return {
        "schema": R.SCHEMA, "d3": d3,
        "a4": {
            "arm": arm, "code_commit": "c" * 40,
            "start": {"campaign_id": f"{task}__s{seed}", "task": task,
                      "start_seed": seed, "repetition": 0},
            "arm_order": list(arm_order or [arm]),
            "audit_seeds": list(audit_seeds or SEEDS), "max_attempts": max_attempts,
            "pins": pins,
            "bindings": {
                "x_model": x_binding,
                "donor_counts": _entry(REPO / NOISE),
                "folds": _entry(REPO / SPLIT),
                "seed_registry": _entry(REPO / PREDECL),
            },
        },
    }


def _write_manifest(path: Path, doc: dict) -> str:
    path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return _sha_file(path)


def _observed(d3_doc: dict) -> dict:
    return {"model": d3_doc["campaign_model"], "proposer_model": d3_doc["proposer"]["model"],
            "memory_check": "pass", "lease": True, "gpu_uuid": "GPU-test", "driver": "test",
            "memory_total": 24564, "memory_free": 24000, "other_processes_start": 0,
            "other_processes_end": 0, "request": "test", "scope": "test",
            "environment_freeze": "test", "host_class": "test", "lease_path": "/tmp/test.lock",
            "chunk_start_utc": "2026-12-16T00:00:00Z"}


def _run(tmp_path: Path, name: str, doc: dict, *, attempt: int = 1, prior_terminal=None,
         apply_env: bool = False, observed=None, manifest_path: Path | None = None,
         expected_sha: str | None = None, job_id: str | None = None, **kwargs) -> dict:
    mpath = manifest_path or (tmp_path / f"manifest-{name}.json")
    sha = _write_manifest(mpath, doc) if manifest_path is None else _sha_file(mpath)
    return R.run_campaign_from_manifest(
        mpath, tmp_path / f"out-{name}", manifest_sha256=expected_sha or sha,
        attempt=attempt, prior_terminal=prior_terminal, job_id=job_id or f"launcher-job-{name}",
        observed=observed if observed is not None else _observed(doc["d3"]),
        worker_factory=kwargs.pop("worker_factory", lambda node, seed: SeededConfigMetricWorker(node)),
        manager_factory=kwargs.pop(
            "manager_factory",
            lambda m, seed, rep: ScriptedRandomManager("digits_mlp", seed=seed, repetition=rep)),
        tokenizers=kwargs.pop("tokenizers", _tokenizers()), harness=HARNESS,
        apply_env=apply_env, **kwargs)


@pytest.fixture()
def sidecar(tmp_path):
    pin = Pin.load(write_fake_pin(tmp_path / "pin"))
    sc = Sidecar(pin, FakeLoader({"default": RAW}))
    url = sc.start()
    try:
        yield sc, url
    finally:
        try:
            sc.stop()
        except Exception:
            pass


def _assert_manifest_refused(tmp_path: Path, doc: dict, exc_type, match: str | None = None):
    path = tmp_path / "bad-manifest.json"
    sha = _write_manifest(path, doc)
    with pytest.raises(exc_type, match=match):
        R.run_campaign_from_manifest(
            path, tmp_path / "refused-out", manifest_sha256=sha, job_id="launcher-refused",
            observed=_observed(doc["d3"]), harness=HARNESS, apply_env=False,
            worker_factory=lambda n, s: SeededConfigMetricWorker(n),
            manager_factory=lambda m, s, r: ScriptedRandomManager("digits_mlp", seed=s, repetition=r),
            tokenizers=_tokenizers())
    assert not (tmp_path / "refused-out").exists()


# --------------------------------------------------------------------------- (a)

def test_released_A5_factory_and_new_F_arm_kwargs_match_except_controller_and_paths(
        tmp_path, sidecar, monkeypatch):
    sc, url = sidecar
    model_path, model_sha = _write_x_model(tmp_path)
    base = tmp_path / "base"
    base.mkdir()
    (base / "config.json").write_text("{}\n")
    pin = FrozenA5Pin("A5", "fake@rev",
                      {"adapter": {"path": str(base / "config.json"), "sha256": "d" * 64}},
                      {"family": "kev", "base_path": str(base)})
    d3_doc = _d3_doc(stage="b", arms=["A3", "A5"])
    a4_doc = _manifest_doc("F", sidecar_url=url, sidecar_digest=pin.digest,
                           x_model_path=model_path, x_model_sha=model_sha)
    a4_doc["d3"] = d3_doc
    seed = 3
    calls = []
    import r1.c3.d3_verify_namespaces as VN
    monkeypatch.setattr(VN, "check_verify_namespaces", lambda base: calls.append(base))
    monkeypatch.setattr(SER, "pool_tokenizers", lambda **kwargs: _tokenizers())

    class DummyWorker:
        mode = "dummy_worker"

        def __init__(self, seed):
            self.train_seed = self.split_seed = int(seed)

    manager = object()

    def manager_factory(manifest, seed, repetition):
        return manager

    def worker_factory(node_dir, seed):
        return DummyWorker(seed)

    # Released D3b A5 factory.
    d3_manifest = A.load_manifest(d3_doc)
    constants = A.load_constants(d3_manifest)
    released = A.make_campaign_factory(
        d3_manifest, constants, harness=HARNESS, apply_env=False,
        manager_factory=manager_factory, worker_factory=worker_factory,
        learned={"A5": A.LearnedArm("A5", pin, sidecar_url=url)})
    spec_a5 = ChunkSpec(stage="b", arm="A5", node="digits_mlp", repetition=0,
                        instance_seeds=(seed,), W=20, llm_cap=80, launcher="direct", host="local",
                        campaign_model_source=dict(d3_doc["campaign_model_source"]))
    rec_a5 = SnapshotRecorder(out_dir=tmp_path / "a5" / "campaign", stage="b", arm="A5",
                              node="digits_mlp", repetition=0, instance_id="digits_mlp__s3")
    kw_a5, _ = released(spec_a5, seed, Path(rec_a5.out_dir), rec_a5)

    # New F arm over the same released helpers.
    info = R.validate_manifest(a4_doc, base_dir=tmp_path)
    assert info.d3.arms == ("A3", "A5")
    factory_f = R.make_a4_campaign_factory(
        info, constants, harness=HARNESS, apply_env=False,
        manager_factory=manager_factory, worker_factory=worker_factory, tokenizers=_tokenizers())
    spec_f = ChunkSpec(stage=R.STAGE, arm="F", node="digits_mlp", repetition=0,
                       instance_seeds=(seed,), W=20, llm_cap=80, launcher="direct", host="local",
                       campaign_model_source=dict(d3_doc["campaign_model_source"]))
    rec_f = SnapshotRecorder(out_dir=tmp_path / "f" / "campaign", stage=R.STAGE, arm="F",
                             node="digits_mlp", repetition=0, instance_id="digits_mlp__s3")
    kw_f, _ = factory_f(spec_f, seed, Path(rec_f.out_dir), rec_f)

    assert calls == [20000, 20000]
    assert set(kw_a5) == set(kw_f)
    for key in ("budget", "manager_mode", "memory_mode", "campaign_id", "verify_runs",
                "verify_seed_base", "action_versions", "skip_display", "proposal_backend"):
        assert kw_a5[key] == kw_f[key], key
    assert kw_f["verify_runs"] == 2 and kw_f["verify_seed_base"] == 20000
    assert kw_a5["node_spec"] == kw_f["node_spec"]

    # Controller wrapper is the only semantic difference: released A5 controller vs the
    # LiveA4Arm wrapper around the same released D3SidecarRuleController configuration.
    inner_a5 = kw_a5["controller"]._inner
    inner_f = kw_f["controller"]._inner
    assert isinstance(kw_a5["controller"], RecordingController)
    assert isinstance(kw_f["controller"], RecordingController)
    assert type(inner_a5) is D3SidecarRuleController
    assert isinstance(inner_f, LB.LiveA4Arm)
    assert type(inner_f.controller) is D3SidecarRuleController
    for attr in ("g", "sigma_node", "sigma_cmp", "verify_runs", "split_policy", "version"):
        assert getattr(inner_a5, attr, None) == getattr(inner_f.controller, attr, None), attr
    assert inner_a5.fallback.version == inner_f.controller.fallback.version
    assert inner_a5.prior.version == inner_f.controller.prior.version
    assert inner_a5.prior.digest == inner_f.controller.prior.digest

    # Path-bearing fields differ only by the two campaign directories; wrapper callbacks
    # belong to the controller wrapper.
    assert Path(kw_a5["records_path"]).name == Path(kw_f["records_path"]).name == "ledger.jsonl"
    for kw, rec, cdir in ((kw_a5, rec_a5, tmp_path / "a5" / "campaign"),
                          (kw_f, rec_f, tmp_path / "f" / "campaign")):
        assert kw["snapshot_hook"] is rec
        assert Path(kw["records_path"]) == cdir / "ledger.jsonl"
        assert kw["event_store"].path == cdir / "events.jsonl"
        assert kw["worker"]._inner.mode == "dummy_worker"
        assert kw["worker"]._inner.train_seed == seed
        assert kw["compute_budget"].max_worker_runs == 20
        assert kw["compute_budget"].max_llm_calls == 80
        assert callable(kw["keep_prior"])
    assert kw_a5["worker"]._inner.train_seed == kw_f["worker"]._inner.train_seed == seed
    assert kw_a5["proposal_backend"] is manager and kw_f["proposal_backend"] is manager


# --------------------------------------------------------------------------- (b),(e)

def test_F_X_L_final_snapshots_are_accepted_by_released_audit_reader(tmp_path, sidecar):
    sc, url = sidecar
    model_path, model_sha = _write_x_model(tmp_path)
    for arm in ("F", "X", "L"):
        doc = _manifest_doc(arm, sidecar_url=url, sidecar_digest=sc.digest,
                            x_model_path=model_path, x_model_sha=model_sha)
        term = _run(tmp_path, arm, doc)
        assert term["status"] == "COMPLETE", (arm, term["error"])
        assert term["retry_allowed"] is False and term["error"] is None
        assert term["binding"]["code_commit"] == "c" * 40
        assert term["binding"]["harness_commit"] == A.HARNESS_PIN
        assert term["binding"]["constants_sha256"] == _sha_file(REPO / CONSTANTS)
        assert term["binding"]["proposer_model_sha256"] == "a" * 64
        assert term["binding"]["server_sha256"] == "1" * 64
        assert term["binding"]["start_seed"] == 3 and term["binding"]["arm_order"] == [arm]
        if arm in ("F", "X"):
            assert term["binding"]["sidecar_digest"] == sc.digest
            assert term["binding"]["x_model_sha256"] == model_sha
        cdir = Path(term["campaign_dir"])
        assert (cdir / "SHA256SUMS").is_file() and (cdir / "keeps").is_dir()
        assert (Path(term["chunk_dir"]) / "summary.json").is_file()
        assert (Path(term["chunk_dir"]) / "chunk.json").is_file()
        final_path = cdir / "snapshots" / "final.json"
        snap = G6.load_snapshot(final_path, arm=arm, node="digits_mlp", repetition=0,
                                instance_id="digits_mlp__s3")
        assert snap["stage"] == R.STAGE and snap["arm"] == arm and snap["w"] == 20
        assert snap["ended_on"] == "worker_runs"
        assert term["final_snapshot_sha256"] == _sha_file(final_path)
        assert term["records_written"] == 20
        if arm in ("F", "X"):
            assert term["shadow_records"] >= 1
        else:
            assert term["shadow_records"] == 0


def test_F_and_X_of_one_start_share_start_files_split_and_proposer_seed_stream(
        tmp_path, sidecar, monkeypatch):
    sc, url = sidecar
    model_path, model_sha = _write_x_model(tmp_path)
    workers: list = []
    managers: list = []

    class RecordingWorker(SeededConfigMetricWorker):
        def __init__(self, node_root=None, artifact_dir=None, train_seed=None, split_seed=None):
            super().__init__(node_root)
            self.train_seed, self.split_seed = train_seed, split_seed
            self.start_sha = hashlib.sha256((Path(node_root) / "train.py").read_bytes()).hexdigest()
            workers.append(self)

    import autoresearch.worker.local_worker as LW
    monkeypatch.setattr(LW, "LocalWorker", RecordingWorker)

    def manager_factory(manifest, seed, repetition):
        managers.append({"seed": seed, "repetition": repetition,
                         "proposer_id": manifest.proposer_id(),
                         "base_url": manifest.proposer_base_url})
        return ScriptedRandomManager("digits_mlp", seed=seed, repetition=repetition)

    doc_f = _manifest_doc("F", sidecar_url=url, sidecar_digest=sc.digest,
                          x_model_path=model_path, x_model_sha=model_sha,
                          seed=7123, arm_order=["F", "X"])
    doc_x = _manifest_doc("X", sidecar_url=url, sidecar_digest=sc.digest,
                          x_model_path=model_path, x_model_sha=model_sha,
                          seed=7123, arm_order=["F", "X"])
    term_f = _run(tmp_path, "F-e", doc_f, manager_factory=manager_factory, worker_factory=None)
    term_x = _run(tmp_path, "X-e", doc_x, manager_factory=manager_factory, worker_factory=None)
    # _run defaults worker_factory when None is passed; call explicitly without it instead.
    assert term_f["status"] == "COMPLETE" and term_x["status"] == "COMPLETE"
    # The first two records are the earlier test's? No: monkeypatch active only here.
    assert len(workers) >= 2
    wf, wx = workers[-2], workers[-1]
    assert wf.train_seed == wx.train_seed == wf.split_seed == wx.split_seed == 7123
    assert wf.start_sha == wx.start_sha
    assert len(managers) >= 2
    mf, mx = managers[-2], managers[-1]
    assert mf == mx and mf["seed"] == 7123 and mf["repetition"] == 0
    assert mf["proposer_id"] == "llamacpp/gemma4_31b"
    assert mf["base_url"] == "http://127.0.0.1:18087/v1"
    sf = json.loads((Path(term_f["campaign_dir"]) / "snapshots" / "final.json").read_text())
    sx = json.loads((Path(term_x["campaign_dir"]) / "snapshots" / "final.json").read_text())
    assert sf["start_config"] == sx["start_config"]
    assert config_sha256(sf["start_config"]) == config_sha256(sx["start_config"])
    assert term_f["campaign_id"] == term_x["campaign_id"] == "digits_mlp__s7123"


# --------------------------------------------------------------------------- (c),(d)

def test_openml_node_without_cache_refuses_before_directory_created(tmp_path):
    doc = _manifest_doc("L", task="openml_breast_w", seed=3, arm_order=["L"])
    doc["d3"].pop("data_cache_root", None)
    info = R.validate_manifest(doc, base_dir=tmp_path)
    assert info.task == "openml_breast_w"
    path = tmp_path / "manifest-openml.json"
    sha = _write_manifest(path, doc)
    out = tmp_path / "refused-openml"
    with pytest.raises(A.AdapterStop, match="data_cache"):
        R.run_campaign_from_manifest(
            path, out, manifest_sha256=sha, job_id="launcher-openml",
            observed=_observed(doc["d3"]),
            harness=HARNESS, apply_env=False,
            worker_factory=lambda n, s: SeededConfigMetricWorker(n),
            manager_factory=lambda m, s, r: ScriptedRandomManager("digits_mlp", seed=s, repetition=r),
            tokenizers=_tokenizers())
    assert not out.exists()
    assert not (out / "chunk").exists()


def test_wrong_proposer_address_or_digest_refuses(tmp_path, monkeypatch):
    base = _manifest_doc("L")
    bad = json.loads(json.dumps(base))
    bad["d3"]["proposer"]["base_url"] = "http://127.0.0.1:11434/v1"
    _assert_manifest_refused(tmp_path, bad, R.RunnerError, "Ollama")
    bad = json.loads(json.dumps(base))
    bad["d3"]["proposer"]["base_url"] = "http://example.com:18087/v1"
    _assert_manifest_refused(tmp_path, bad, R.RunnerError, "loopback")
    bad = json.loads(json.dumps(base))
    bad["d3"]["proposer"]["model_sha256"] = "0" * 63
    _assert_manifest_refused(tmp_path, bad, A.AdapterStop)
    bad = json.loads(json.dumps(base))
    bad["d3"]["route"]["llama_server_sha256"] = "not-a-digest"
    _assert_manifest_refused(tmp_path, bad, R.RunnerError, "llama_server_sha256")
    # Manifest digest that does not match the manifest bytes.
    path = tmp_path / "good-manifest.json"
    sha = _write_manifest(path, base)
    out = tmp_path / "digest-refused"
    with pytest.raises(R.RunnerError, match="sha256"):
        R.run_campaign_from_manifest(path, out, manifest_sha256="f" * 64,
                                     job_id="launcher-digest",
                                     observed=_observed(base["d3"]), harness=HARNESS,
                                     apply_env=False)
    assert not out.exists()
    # Contradictory LLAMACPP_BASE_URL is refused by the released apply_proposer_environment.
    monkeypatch.setenv("LLAMACPP_BASE_URL", "http://127.0.0.1:19999/v1")
    with pytest.raises(A.AdapterStop, match="LLAMACPP_BASE_URL"):
        R.run_campaign_from_manifest(path, out, manifest_sha256=sha,
                                     job_id="launcher-env",
                                     observed=_observed(base["d3"]), harness=HARNESS,
                                     apply_env=True)
    assert not out.exists()
    # Wrong X model bytes against the pinned digest.
    model_path, model_sha = _write_x_model(tmp_path)
    fdoc = _manifest_doc("F", sidecar_url="http://127.0.0.1:18087",
                         sidecar_digest="a" * 64, x_model_path=model_path,
                         x_model_sha="0" * 64)
    _assert_manifest_refused(tmp_path, fdoc, R.RunnerError, "X model sha256")


# --------------------------------------------------------------------------- sidecar events and STOPs

def test_sidecar_waiting_events_are_recorded_in_events_jsonl(tmp_path, monkeypatch):
    pin = Pin.load(write_fake_pin(tmp_path / "pin-delay"))
    sc = Sidecar(pin, FakeLoader({"default": RAW}), delay_s=0.005)
    url = sc.start()
    try:
        model_path, model_sha = _write_x_model(tmp_path)
        doc = _manifest_doc("F", sidecar_url=url, sidecar_digest=sc.digest,
                            x_model_path=model_path, x_model_sha=model_sha)
        monkeypatch.setattr(R, "SIDECAR_POLL_S", 0.001)
        term = _run(tmp_path, "wait", doc)
        assert term["status"] == "COMPLETE", term["error"]
        events = [json.loads(line) for line in
                  (Path(term["campaign_dir"]) / "events.jsonl").read_text().splitlines()
                  if line.strip()]
        waiting = [e for e in events if e.get("event_type") == "sidecar_waiting"]
        assert waiting, "the released sidecar progress callback must emit sidecar_waiting"
        assert all(e["campaign_id"] == term["campaign_id"] for e in waiting)
        assert all((e.get("payload") or {}).get("event") == "sidecar_waiting" for e in waiting)
        assert {int((e.get("payload") or {}).get("budget_index")) for e in waiting}
    finally:
        try:
            sc.stop()
        except Exception:
            pass


def test_sidecar_pin_mismatch_is_a_stop_not_retryable(tmp_path, sidecar):
    sc, url = sidecar
    model_path, model_sha = _write_x_model(tmp_path)
    doc = _manifest_doc("F", sidecar_url=url, sidecar_digest="0" * 64,
                        x_model_path=model_path, x_model_sha=model_sha, max_attempts=2)
    term = _run(tmp_path, "pin", doc)
    assert term["status"] == "STOP" and term["retry_allowed"] is False
    assert "SidecarPinMismatch" in (term["error"] or "")
    assert (Path(term["out_dir"]) / "intent.json").is_file()
    assert (Path(term["out_dir"]) / "terminal.json").is_file()
    out2 = tmp_path / "out-pin-2"
    with pytest.raises(R.RunnerError, match="infrastructure stop class|infrastructure STOP"):
        R.run_campaign_from_manifest(
            tmp_path / "manifest-pin.json", out2,
            manifest_sha256=_sha_file(tmp_path / "manifest-pin.json"), attempt=2,
            prior_terminal=Path(term["out_dir"]) / "terminal.json",
            job_id="launcher-pin-2",
            observed=_observed(doc["d3"]), harness=HARNESS, apply_env=False,
            worker_factory=lambda n, s: SeededConfigMetricWorker(n),
            manager_factory=lambda m, s, r: ScriptedRandomManager("digits_mlp", seed=s, repetition=r),
            tokenizers=_tokenizers())
    assert not out2.exists()


def test_infrastructure_stop_retries_in_fresh_attempt_only(tmp_path):
    pin_path = write_fake_pin(tmp_path / "pin")
    pin = Pin.load(pin_path)
    sock = __import__("socket").socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    sc1 = Sidecar(pin, FakeLoader({"default": RAW}))
    url = sc1.start(port=port)
    digest = sc1.digest
    sc1.stop()
    model_path, model_sha = _write_x_model(tmp_path)
    doc = _manifest_doc("F", sidecar_url=url, sidecar_digest=digest,
                        x_model_path=model_path, x_model_sha=model_sha, max_attempts=2)
    term1 = _run(tmp_path, "retry", doc)
    assert term1["status"] == "INFRASTRUCTURE_STOP" and term1["retry_allowed"] is True
    assert "SidecarLost" in (term1["error"] or "")
    out1 = Path(term1["out_dir"])
    assert (out1 / "intent.json").is_file() and (out1 / "terminal.json").is_file()
    # Never resume an existing attempt directory.
    with pytest.raises(R.RunnerError, match="existing"):
        R.run_campaign_from_manifest(
            tmp_path / "manifest-retry.json", out1,
            manifest_sha256=_sha_file(tmp_path / "manifest-retry.json"),
            job_id="launcher-retry-existing",
            observed=_observed(doc["d3"]), harness=HARNESS, apply_env=False,
            worker_factory=lambda n, s: SeededConfigMetricWorker(n),
            manager_factory=lambda m, s, r: ScriptedRandomManager("digits_mlp", seed=s, repetition=r),
            tokenizers=_tokenizers())
    # Attempt > 1 requires the matching prior infrastructure terminal.
    out2 = tmp_path / "out-retry-2"
    with pytest.raises(R.RunnerError, match="prior-terminal"):
        R.run_campaign_from_manifest(
            tmp_path / "manifest-retry.json", out2,
            manifest_sha256=_sha_file(tmp_path / "manifest-retry.json"), attempt=2,
            job_id="launcher-retry-2",
            observed=_observed(doc["d3"]), harness=HARNESS, apply_env=False,
            worker_factory=lambda n, s: SeededConfigMetricWorker(n),
            manager_factory=lambda m, s, r: ScriptedRandomManager("digits_mlp", seed=s, repetition=r),
            tokenizers=_tokenizers())
    assert not out2.exists()
    with pytest.raises(R.RunnerError, match="outside"):
        R.check_retry_allowed(out1 / "terminal.json",
                              manifest_sha256=_sha_file(tmp_path / "manifest-retry.json"),
                              attempt=3, max_attempts=2)
    # Same manifest and a new attempt directory once the sidecar is back.
    sc2 = Sidecar(pin, FakeLoader({"default": RAW}))
    assert sc2.start(port=port) == url
    try:
        term2 = _run(tmp_path, "retry-2", doc, attempt=2,
                     prior_terminal=out1 / "terminal.json",
                     manifest_path=tmp_path / "manifest-retry.json")
        assert term2["status"] == "COMPLETE" and term2["attempt"] == 2
        assert (out1 / "terminal.json").is_file()
        with pytest.raises(R.RunnerError, match="infrastructure stop class|infrastructure STOP"):
            R.check_retry_allowed(Path(term2["out_dir"]) / "terminal.json",
                                  manifest_sha256=_sha_file(tmp_path / "manifest-retry.json"),
                                  attempt=3, max_attempts=3)
    finally:
        try:
            sc2.stop()
        except Exception:
            pass


def test_attempt_and_manifest_validation_refusals(tmp_path):
    doc = _manifest_doc("L", max_attempts=1)
    path = tmp_path / "manifest-one.json"
    sha = _write_manifest(path, doc)
    out = tmp_path / "attempt-2"
    with pytest.raises(R.RunnerError, match="exceeds"):
        R.run_campaign_from_manifest(path, out, manifest_sha256=sha, attempt=2,
                                     prior_terminal=tmp_path / "missing.json",
                                     job_id="launcher-one", observed=_observed(doc["d3"]),
                                     harness=HARNESS, apply_env=False)
    assert not out.exists()
    bad = _manifest_doc("L", audit_seeds=SEEDS[:-1])
    with pytest.raises(R.RunnerError, match="audit_seeds"):
        R.validate_manifest(bad, base_dir=tmp_path)
    bad = _manifest_doc("L", arm_order=["F", "X"])
    with pytest.raises(R.RunnerError, match="arm_order"):
        R.validate_manifest(bad, base_dir=tmp_path)
    bad = _manifest_doc("F", sidecar_url="http://example.com:18087")
    with pytest.raises(R.RunnerError, match="loopback"):
        R.validate_manifest(bad, base_dir=tmp_path)


# --------------------------------------------------------------------------- pilot audit plan

def test_pilot_audit_plan_reads_seeds_verbatim_and_covers_start_and_final(tmp_path, sidecar):
    sc, url = sidecar
    model_path, model_sha = _write_x_model(tmp_path)
    weird_seeds = [910001, 910009, 910017, 910025, 910033, 910041, 910049, 910057,
                   910065, 910073]
    terms = {}
    for arm in ("F", "X"):
        doc = _manifest_doc(arm, sidecar_url=url, sidecar_digest=sc.digest,
                            x_model_path=model_path, x_model_sha=model_sha,
                            seed=7333, arm_order=["F", "X"], audit_seeds=weird_seeds)
        terms[arm] = _run(tmp_path, arm, doc)
        assert terms[arm]["status"] == "COMPLETE", terms[arm]["error"]
    plan = AP.build_pilot_audit_plan([Path(terms["F"]["campaign_dir"]),
                                      Path(terms["X"]["campaign_dir"])])
    assert plan["schema"] == AP.SCHEMA and plan["k"] == 10 and plan["campaign_count"] == 2
    assert [row["arm"] for row in plan["campaigns"]] == ["F", "X"]
    for row in plan["campaigns"]:
        assert row["audit_seeds"] == weird_seeds  # exactly the manifest list, not computed
        assert [c["role"] for c in row["configs"]] == ["start", "final"]
        assert all(c["seeds"] == weird_seeds for c in row["configs"])
        assert row["configs"][0]["config_sha256"] == config_sha256(row["configs"][0]["config"])
        assert row["configs"][1]["config_sha256"] == config_sha256(row["configs"][1]["config"])
    # Both arms of one start share start configuration and audit seeds.
    assert plan["campaigns"][0]["configs"][0]["config_sha256"] == \
        plan["campaigns"][1]["configs"][0]["config_sha256"]
    # Output is stable and can be selected by a CLI caller.
    out = tmp_path / "plan.json"
    assert AP.main(["--campaigns", terms["F"]["campaign_dir"], terms["X"]["campaign_dir"],
                    "--out", str(out)]) == 0
    assert json.loads(out.read_text())["campaign_count"] == 2
    assert AP.main(["--campaigns", terms["F"]["campaign_dir"], "--out", str(out)]) == 2


def test_pilot_audit_plan_refuses_mismatched_arm_seeds_and_incomplete_campaign(tmp_path, sidecar):
    sc, url = sidecar
    model_path, model_sha = _write_x_model(tmp_path)
    doc_f = _manifest_doc("F", sidecar_url=url, sidecar_digest=sc.digest,
                          x_model_path=model_path, x_model_sha=model_sha,
                          seed=7444, arm_order=["F", "X"], audit_seeds=SEEDS)
    doc_x = _manifest_doc("X", sidecar_url=url, sidecar_digest=sc.digest,
                          x_model_path=model_path, x_model_sha=model_sha,
                          seed=7444, arm_order=["F", "X"],
                          audit_seeds=[s + 100 for s in SEEDS])
    tf = _run(tmp_path, "pf", doc_f)
    tx = _run(tmp_path, "px", doc_x)
    assert tf["status"] == tx["status"] == "COMPLETE"
    with pytest.raises(AP.AuditPlanError, match="different audit seeds"):
        AP.build_pilot_audit_plan([Path(tf["campaign_dir"]), Path(tx["campaign_dir"])])
    # A valid incumbent of a campaign that ended early is audited (local/20261216-17);
    # a non-finished attempt without a sealed final snapshot is refused.
    bad_dir = tmp_path / "fake-attempt"
    bad_dir.mkdir()
    attempt = Path(tf["out_dir"])
    (bad_dir / "intent.json").write_text((attempt / "intent.json").read_text())
    term = json.loads((attempt / "terminal.json").read_text())
    term["status"] = "STOP"
    (bad_dir / "terminal.json").write_text(json.dumps(term))
    early_plan = AP.build_pilot_audit_plan([bad_dir])
    assert early_plan["campaign_count"] == 1
    no_final = tmp_path / "fake-attempt-no-final"
    no_final.mkdir()
    (no_final / "intent.json").write_text((attempt / "intent.json").read_text())
    term2 = json.loads((attempt / "terminal.json").read_text())
    term2["status"] = "STOP"
    term2["campaign_dir"] = str(no_final)
    (no_final / "terminal.json").write_text(json.dumps(term2))
    with pytest.raises(AP.AuditPlanError, match="final.json"):
        AP.build_pilot_audit_plan([no_final])
    # A manifest digest tampered after the run is refused by the plan builder.
    mpath = Path(tf["manifest_path"])
    original = mpath.read_bytes()
    try:
        mpath.write_text(original.decode() + " ")
        with pytest.raises((AP.AuditPlanError, R.RunnerError)):
            AP.build_pilot_audit_plan([Path(tf["campaign_dir"])])
    finally:
        mpath.write_bytes(original)


# --------------------------------------------------------------------------- proposer loss

class _SyntheticAPIConnectionError(Exception):
    """Named like the OpenAI client's own connection class, not builtin ConnectionError."""


class _SyntheticAPITimeoutError(Exception):
    """Named like the OpenAI client's own timeout class, not builtin TimeoutError."""


class _SyntheticInternalServerError(Exception):
    def __init__(self, status_code: int = 500):
        self.status_code = int(status_code)
        super().__init__(f"HTTP {status_code}")


def test_proposer_transport_classifier_covers_openai_classes_and_5xx():
    assert R.classify_proposer_transport_loss(_SyntheticAPIConnectionError("gone")) == "APIConnectionError"
    assert R.classify_proposer_transport_loss(_SyntheticAPITimeoutError("slow")) == "APITimeoutError"
    assert R.classify_proposer_transport_loss(_SyntheticInternalServerError(500)) == "server_5xx"
    assert R.classify_proposer_transport_loss(ValueError("invalid JSON reply")) is None
    assert R.classify_proposer_transport_loss(_SyntheticInternalServerError(404)) is None
    try:
        raise _SyntheticAPIConnectionError("wrapped")
    except Exception as exc:
        assert R.classify_proposer_transport_loss(RuntimeError("outer") if False else exc) == "APIConnectionError"
    exc = ValueError("retry gave up")
    exc.llm_call_attempts = [{"error_class": "server_5xx"}]
    assert R.classify_proposer_transport_loss(exc) == "server_5xx"


def _local_proposer_failure_test(tmp_path, mode: str):
    import http.client
    import socket
    import threading
    import time
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import urlparse

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            if mode == "http500":
                length = int(self.headers.get("Content-Length", "0") or 0)
                if length:
                    self.rfile.read(length)
                self.send_response(500)
                self.send_header("Content-Length", "0")
                self.end_headers()
            else:
                # Server goes away without a reply.
                self.close_connection = True
                try:
                    self.connection.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
        def log_message(self, *args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}/v1"

    class Manager:
        mode = "local_proposer_failure_test"

        def propose_next_trial(self, status, memory_context, node_spec):
            parsed = urlparse(base)
            conn = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=5)
            try:
                conn.request("POST", parsed.path.rstrip("/") + "/chat/completions",
                             body=b"{}", headers={"Content-Type": "application/json"})
                response = conn.getresponse()
                response.read()
                if response.status != 200:
                    raise _SyntheticInternalServerError(response.status)
                raise AssertionError("the failure stand-in must not return 200")
            except _SyntheticInternalServerError:
                raise
            except (OSError, http.client.HTTPException) as exc:
                raise _SyntheticAPIConnectionError(str(exc)) from exc
            finally:
                conn.close()

    doc = _manifest_doc("L", task="digits_mlp", seed=7711, arm_order=["L"])
    try:
        terminal = _run(tmp_path, f"loss-{mode}", doc, manager_factory=lambda m, s, r: Manager())
    finally:
        server.shutdown()
        server.server_close()
        time.sleep(0.01)
    return terminal


def test_closed_local_proposer_server_is_infrastructure_stop(tmp_path):
    terminal = _local_proposer_failure_test(tmp_path, "closed")
    assert terminal["status"] == "INFRASTRUCTURE_STOP" and terminal["retry_allowed"] is True
    assert "ProposerTransportLoss" in (terminal["error"] or "")


def test_http_500_proposer_reply_is_transport_server_loss(tmp_path):
    # Released D.3b contract: the pinned harness classifies HTTP 5xx as server_5xx
    # transport/server-loss (not an invalid proposal); rev 7 §3.1 makes a proposer
    # server loss an infrastructure failure.  A reply that arrives (HTTP 200) and is
    # invalid stays the harness's charged invalid request (parse_failed), not this path.
    terminal = _local_proposer_failure_test(tmp_path, "http500")
    assert terminal["status"] == "INFRASTRUCTURE_STOP" and terminal["retry_allowed"] is True
    assert "ProposerTransportLoss(server_5xx)" in (terminal["error"] or "")


def _pid_gone(pid: int) -> bool:
    for _ in range(100):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        except PermissionError:
            return False
        time.sleep(0.01)
    return False


def test_search_limit_wrapper_hard_deadline_both_methods_and_process_group(tmp_path):
    class LateSuccess:
        def run_trial(self, *a, **k):
            time.sleep(0.12)
            return "late-ok"

        def run_trial_at_seed(self, *a, **k):
            time.sleep(0.12)
            return "late-ok"

    class LateException:
        def run_trial(self, *a, **k):
            time.sleep(0.12)
            raise RuntimeError("late failure")

        def run_trial_at_seed(self, *a, **k):
            time.sleep(0.12)
            raise RuntimeError("late failure")

    class EndlessChild:
        def __init__(self, pid_file: Path):
            self.pid_file = pid_file
            self.child_pid = None

        def _run(self):
            proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
            self.pid_file.write_text(str(proc.pid) + "\n")
            time.sleep(30)
            return "never"

        def run_trial(self, *a, **k):
            return self._run()

        def run_trial_at_seed(self, *a, **k):
            return self._run()

    class FastMessageWorker:
        def __init__(self):
            self._timeout = 3600.0

        def run_trial(self, *a, **k):
            from autoresearch.worker.base import WorkerResult
            return WorkerResult(worker_mode="fast", changed_files=(), success=False,
                                parsed_metrics={}, raw_log_ref="", patch_ref="",
                                git_commit_before="b", git_commit_after="b",
                                failure_message="run_command timed out after 600.0s")

        def run_trial_at_seed(self, *a, **k):
            return self.run_trial(*a, **k)

    for method in ("run_trial", "run_trial_at_seed"):
        for worker in (LateSuccess(), LateException()):
            wrapped = R._SearchLimitWorker(worker, limit_s=0.04)
            with pytest.raises(R.WorkerLimitHit):
                getattr(wrapped, method)(None, None, 0)
        pid_file = tmp_path / f"child-{method}.pid"
        wrapped = R._SearchLimitWorker(EndlessChild(pid_file), limit_s=0.08)
        with pytest.raises(R.WorkerLimitHit):
            getattr(wrapped, method)(None, None, 0)
        pid = int(pid_file.read_text().strip())
        assert _pid_gone(pid), f"process group child {pid} survived the limit hit"
    # A fast worker whose message says timeout is not a limit hit, and no private
    # attribute is modified or trusted.
    fast = FastMessageWorker()
    wrapped = R._SearchLimitWorker(fast, limit_s=0.5)
    result = wrapped.run_trial(None, None, 0)
    assert result.failure_message.startswith("run_command timed out")
    assert fast._timeout == 3600.0
    # The 600 s default is read from the module at construction time.
    assert R._SearchLimitWorker(fast)._limit_s == R.SEARCH_RUN_LIMIT_S


def test_search_limit_hit_raises_as_infrastructure_stop_not_training_failure(tmp_path, monkeypatch):
    doc = _manifest_doc("L", max_attempts=2)

    class HangingWorker:
        mode = "hanging_worker"

        def __init__(self, node):
            self._node_root = node

        def run_trial(self, proposal, node_spec, budget_index):
            time.sleep(0.3)
            return None

        def run_trial_at_seed(self, proposal, node_spec, budget_index, **kw):
            return self.run_trial(proposal, node_spec, budget_index)

    monkeypatch.setattr(R, "SEARCH_RUN_LIMIT_S", 0.08)
    term = _run(tmp_path, "limit", doc, worker_factory=lambda n, s: HangingWorker(n))
    assert term["status"] == "INFRASTRUCTURE_STOP"
    assert term["retry_allowed"] is False and term["stop_class"] == "limit_hit"
    assert term["error"] == "WorkerLimitHit"
    assert Path(term["private_error_path"]).is_file()
    # Not retried automatically.
    with pytest.raises(R.RunnerError, match="infrastructure stop class|infrastructure STOP|verified infrastructure"):
        R.check_retry_allowed(Path(term["out_dir"]) / "terminal.json",
                              manifest_sha256=term["manifest_sha256"], attempt=2,
                              max_attempts=2)


def test_pair_deadline_ends_campaign_before_operation_exceeding_remaining_allowance(tmp_path):
    doc = _manifest_doc("L", max_attempts=2)
    term = _run(
        tmp_path, "deadline", doc,
        limits={"charged_runs_first": 20, "charged_runs_retry": 20,
                "manager_requests_first": 80, "manager_requests_retry": 80,
                "pair_hours_first": 25.1, "pair_hours_retry": 2.5},
        prior_usage={"charged_runs_first": 0, "manager_requests_first": 0,
                     "pair_hours_first": 0.0},
        pair_deadline=time.monotonic() + 1.0,
    )
    assert term["status"] == "BUDGET_STOP" and term["stop_class"] == "budget_stop"
    assert term["spending"]["worker_runs"] == 0


def test_synchronous_budget_stop_and_manifest_bindings_required(tmp_path):
    doc = _manifest_doc("L", max_attempts=2)
    doc["a4"]["limits"] = {"charged_runs_first": 0, "manager_requests_first": 0,
                           "pair_hours_first": 25.1}
    term = _run(tmp_path, "budget", doc)
    assert term["status"] == "BUDGET_STOP" and term["stop_class"] == "budget_stop"
    assert (Path(term["out_dir"]) / "intent.json").is_file()
    missing = _manifest_doc("L")
    missing["a4"].pop("bindings")
    with pytest.raises(R.RunnerError, match="bindings"):
        R.validate_manifest(missing, base_dir=tmp_path, repo_root=REPO)
    bad = _manifest_doc("F", x_model_path=tmp_path / "x.json", x_model_sha="b" * 64)
    bad["a4"]["bindings"]["x_model"]["sha256"] = "c" * 64
    with pytest.raises(R.RunnerError, match="x_model"):
        R.validate_manifest(bad, base_dir=tmp_path, repo_root=REPO)




# --------------------------------------------------------------------------- local/20261216-18 planted cases

def test_card18_launcher_job_id_exposure_and_reconciled_spending(tmp_path):
    doc = _manifest_doc("L", max_attempts=2)
    term = _run(tmp_path, "card18-identity", doc, job_id="launcher-real-job-17")
    assert term["status"] == "COMPLETE"
    assert term["job_id"] == "launcher-real-job-17"
    assert term["manifest_sha256"][:16] not in term["job_id"]
    assert term["spending_reconciled"] is True
    spending = term["spending"]
    assert spending["reconciled"] is True
    assert spending["worker_runs"] == 20
    # Scripted deterministic manager makes no charged LLM request; 60 controller decisions are not requests.
    assert term["decide_calls"] >= 60
    assert spending["manager_requests"] == 0
    assert spending["manager_requests"] != term["decide_calls"]
    for field in ("worker_runs", "manager_requests"):
        counts = spending["counts"][field]
        assert len(counts) >= 2 and len(set(counts.values())) == 1
    exp = term["exposure"]
    assert exp["known"] is True and exp["prompts_sent"] == 0 and exp["model_replies"] == 0
    assert exp["worker_results"] == 20 and exp["scientific_access"] is True
    ledger = Path(term["campaign_dir"]) / "a4_ledger.jsonl"
    assert term["prediction_ledger_sha256"] == _sha_file(ledger)
    assert term["forecast_ledger_sha256"] == _sha_file(ledger)
    # No launcher id: the campaign does not start.
    path = tmp_path / "manifest-no-job.json"
    sha = _write_manifest(path, _manifest_doc("L", max_attempts=2))
    out = tmp_path / "no-job-out"
    with pytest.raises(R.RunnerError, match="job_id"):
        R.run_campaign_from_manifest(path, out, manifest_sha256=sha,
                                     observed=_observed(_manifest_doc("L")["d3"]),
                                     harness=HARNESS, apply_env=False,
                                     worker_factory=lambda n, s: SeededConfigMetricWorker(n),
                                     manager_factory=lambda m, s, r: ScriptedRandomManager(
                                         "digits_mlp", seed=s, repetition=r),
                                     tokenizers=_tokenizers())
    assert not out.exists()
    # Unreadable records make spending unreconciled and exposure unknown, never zero/true literals.
    spending_unknown, exposure_unknown = R.measure_spending_and_exposure(
        tmp_path / "missing-campaign", tmp_path / "missing-summary.json")
    assert spending_unknown["reconciled"] is False and exposure_unknown["known"] is False
    assert exposure_unknown["prompts_sent"] == "unknown"
    assert exposure_unknown["scientific_exposure"] == "unknown"


def test_card18_input_bindings_files_and_sealed_output_hashes(tmp_path, sidecar):
    sc, url = sidecar
    model_path, model_sha = _write_x_model(tmp_path)
    terms = {}
    for arm in ("F", "X"):
        doc = _manifest_doc(arm, sidecar_url=url, sidecar_digest=sc.digest,
                            x_model_path=model_path, x_model_sha=model_sha,
                            seed=7333, arm_order=["F", "X"])
        terms[arm] = _run(tmp_path, f"bind-{arm}", doc)
        assert terms[arm]["status"] == "COMPLETE", terms[arm]["error"]
        term = terms[arm]
        cdir = Path(term["campaign_dir"])
        assert term["prediction_ledger_sha256"] == _sha_file(cdir / "a4_ledger.jsonl")
        assert term["shadow_sha256"] == _sha_file(cdir / "shadow.jsonl")
        assert set(term["bindings"]) == set(R.BINDING_FIELDS)
        for field, entry in term["bindings"].items():
            assert entry["sha256"] == _sha_file(entry["path"])
        snapshot = json.loads((cdir / "snapshots" / "final.json").read_text())
        assert term["start_files_sha256"] == config_sha256(snapshot["start_config"])
    assert terms["F"]["start_files_sha256"] == terms["X"]["start_files_sha256"]
    # A changed input binding file refuses before the attempt directory exists.
    bad_doc = _manifest_doc("F", sidecar_url=url, sidecar_digest=sc.digest,
                            x_model_path=model_path, x_model_sha=model_sha, seed=7444)
    donor = tmp_path / "donor-late.json"
    donor.write_text("{}\n")
    bad_doc["a4"]["bindings"]["donor_counts"] = {"path": str(donor), "sha256": _sha_file(donor)}
    mpath = tmp_path / "manifest-donor.json"
    sha = _write_manifest(mpath, bad_doc)
    donor.write_text('{"changed": true}\n')
    refused = tmp_path / "donor-refused"
    with pytest.raises(R.RunnerError, match="input binding file donor_counts sha256"):
        R.run_campaign_from_manifest(
            mpath, refused, manifest_sha256=sha, job_id="launcher-donor",
            observed=_observed(bad_doc["d3"]), harness=HARNESS, apply_env=False,
            worker_factory=lambda n, s: SeededConfigMetricWorker(n),
            manager_factory=lambda m, s, r: ScriptedRandomManager("digits_mlp", seed=s, repetition=r),
            tokenizers=_tokenizers())
    assert not refused.exists()
    # The audit plan carries the sealed output digests and refuses a changed file before any fit.
    plan = AP.build_pilot_audit_plan([Path(terms["F"]["campaign_dir"]),
                                      Path(terms["X"]["campaign_dir"])])
    for row in plan["campaigns"]:
        cdir = Path(row["campaign_dir"])
        assert row["prediction_ledger_sha256"] == _sha_file(cdir / "a4_ledger.jsonl")
        assert row["shadow_sha256"] == _sha_file(cdir / "shadow.jsonl")
        assert row["start_files_sha256"] == row["configs"][0]["config_sha256"]


def test_card18_budget_guard_reserves_worst_case_and_batch_style_limits(tmp_path):
    with pytest.raises(R.BudgetStop, match="pair_hours"):
        R.BudgetGuard({"pair_hours_first": 0.1, "charged_runs_first": 10,
                       "manager_requests_first": 10}, 1).check("worker_run")
    with pytest.raises(R.BudgetStop, match="pair_hours"):
        R.BudgetGuard({"pair_hours_first": 0.1, "charged_runs_first": 10,
                       "manager_requests_first": 10}, 1).check("manager_request")
    guard = R.BudgetGuard({"pair_hours_first": 0.2, "charged_runs_first": 10,
                           "manager_requests_first": 10}, 1)
    assert guard._reserve_hours("worker_run") == pytest.approx(R.SEARCH_RUN_LIMIT_S / 3600.0)
    assert guard._reserve_hours("manager_request") == pytest.approx(R.MANAGER_REQUEST_TIMEOUT_S / 3600.0)
    guard.check("worker_run")
    guard.charge("worker_run", 0.001)
    # Limits and prior use pass outside the manifest bytes; a zero run bound stops before the run.
    doc = _manifest_doc("L", max_attempts=2)
    assert "limits" not in doc["a4"] and "usage" not in doc["a4"]
    term = _run(tmp_path, "card18-budget", doc,
                limits={"charged_runs_first": 0, "charged_runs_retry": 0,
                        "manager_requests_first": 80, "manager_requests_retry": 80,
                        "pair_hours_first": 25.1, "pair_hours_retry": 2.5},
                prior_usage={"charged_runs_first": 0, "manager_requests_first": 0,
                             "pair_hours_first": 0.0})
    assert term["status"] == "BUDGET_STOP" and term["stop_class"] == "budget_stop"
    assert term["spending"]["worker_runs"] == 0 and term["spending"]["manager_requests"] == 0
    assert all(len(v) >= 2 for v in term["spending"]["counts"].values())
    assert term["spending_reconciled"] == term["spending"]["reconciled"]


def test_card18_unknown_stop_is_scientific_on_real_runner(tmp_path):
    class KeyErrorManager:
        mode = "keyerror_manager"
        deterministic = True

        def propose_next_trial(self, status, memory_context, node_spec):
            raise KeyError("mapping")

    class InputMismatchManager:
        mode = "input_mismatch_manager"
        deterministic = True

        def propose_next_trial(self, status, memory_context, node_spec):
            raise R.ScienceStop("input_mismatch", "F and X action inputs not equal before step 2")

    key_term = _run(tmp_path, "card18-keyerror", _manifest_doc("L", max_attempts=2),
                    manager_factory=lambda m, s, r: KeyErrorManager())
    assert key_term["status"] == "STOP"
    assert key_term["stop_class"] == R.DEFAULT_UNCLASSIFIED_STOP_CLASS
    assert key_term["stop_class"] not in R.OPERATIONAL_STOP_CLASSES
    assert key_term["stop_class"] != "digest_or_pin_drift"
    assert isinstance(key_term["error"], str) and "KeyError" in key_term["error"]
    mismatch = _run(tmp_path, "card18-mismatch", _manifest_doc("L", max_attempts=2),
                    manager_factory=lambda m, s, r: InputMismatchManager())
    assert mismatch["status"] == "STOP" and mismatch["stop_class"] == "input_mismatch"
    assert mismatch["stop_class"] not in R.OPERATIONAL_STOP_CLASSES


def test_card18_early_final_snapshots_limit_budget_and_lost_service(tmp_path, sidecar, monkeypatch):
    sc, url = sidecar
    model_path, model_sha = _write_x_model(tmp_path)
    from autoresearch.worker.base import WorkerResult

    class LimitAfterOne(SeededConfigMetricWorker):
        def __init__(self, node):
            super().__init__(node)
            self.calls = 0

        def _run(self, proposal, node_spec, budget_index):
            self.calls += 1
            if self.calls > 1:
                time.sleep(0.4)
                return super().run_trial(proposal, node_spec, budget_index)
            return super().run_trial(proposal, node_spec, budget_index)

        def run_trial(self, proposal, node_spec, budget_index):
            return self._run(proposal, node_spec, budget_index)

        def run_trial_at_seed(self, proposal, node_spec, budget_index, **kw):
            return self._run(proposal, node_spec, budget_index)

    base = _manifest_doc("F", sidecar_url=url, sidecar_digest=sc.digest,
                         x_model_path=model_path, x_model_sha=model_sha, seed=7555,
                         arm_order=["F", "X"], max_attempts=2)
    # Limit hit: valid early incumbent snapshot (wall clock measured by the wrapper).
    with monkeypatch.context() as mp:
        mp.setattr(R, "SEARCH_RUN_LIMIT_S", 0.08)
        limit_term = _run(tmp_path, "early-limit", base,
                          worker_factory=lambda n, s: LimitAfterOne(n))
    assert limit_term["status"] == "INFRASTRUCTURE_STOP" and limit_term["stop_class"] == "limit_hit"
    limit_final = Path(limit_term["campaign_dir"]) / "snapshots" / "final.json"
    assert limit_final.is_file()
    snap = G6.load_snapshot(limit_final, arm="F", node="digits_mlp", repetition=0,
                            instance_id="digits_mlp__s7555")
    assert snap["final"] is True and snap["ended_on"] == "stop"
    assert snap["incumbent_config"] and snap["start_config"]
    # Budget STOP: valid early incumbent snapshot.
    budget_term = _run(tmp_path, "early-budget", base,
                       limits={"charged_runs_first": 1, "charged_runs_retry": 1,
                               "manager_requests_first": 80, "manager_requests_retry": 80,
                               "pair_hours_first": 25.1, "pair_hours_retry": 2.5},
                       prior_usage={"charged_runs_first": 0, "manager_requests_first": 0,
                                    "pair_hours_first": 0.0})
    assert budget_term["status"] == "BUDGET_STOP"
    budget_final = Path(budget_term["campaign_dir"]) / "snapshots" / "final.json"
    assert budget_final.is_file()
    G6.load_snapshot(budget_final, arm="F", node="digits_mlp", repetition=0,
                     instance_id="digits_mlp__s7555")
    # Lost service after one trial: valid early incumbent snapshot.
    class LoseAfterOneManager:
        mode = "lose_after_one"
        deterministic = True

        def __init__(self, inner):
            self.inner, self.calls = inner, 0

        def propose_next_trial(self, status, memory_context, node_spec):
            self.calls += 1
            if self.calls > 1:
                from r1.c3.d3_sidecar import SidecarLost
                raise SidecarLost("synthetic service loss")
            return self.inner.propose_next_trial(status, memory_context, node_spec)

    lost_term = _run(tmp_path, "early-lost", base,
                     manager_factory=lambda m, s, r: LoseAfterOneManager(
                         ScriptedRandomManager("digits_mlp", seed=s, repetition=r)))
    assert lost_term["status"] == "INFRASTRUCTURE_STOP" and lost_term["stop_class"] == "service_lost"
    lost_final = Path(lost_term["campaign_dir"]) / "snapshots" / "final.json"
    assert lost_final.is_file()
    snap_lost = G6.load_snapshot(lost_final, arm="F", node="digits_mlp", repetition=0,
                                 instance_id="digits_mlp__s7555")
    assert snap_lost["final"] is True and snap_lost["ended_on"] == "stop"
    assert snap_lost["incumbent_config"] != snap_lost["start_config"] or snap_lost["w"] == 0


def test_card18_superseded_attempt_never_enters_audit_plan(tmp_path, sidecar):
    sc, url = sidecar
    model_path, model_sha = _write_x_model(tmp_path)
    doc = _manifest_doc("F", sidecar_url=url, sidecar_digest=sc.digest,
                        x_model_path=model_path, x_model_sha=model_sha, seed=7666,
                        arm_order=["F", "X"], max_attempts=2)
    mpath = tmp_path / "manifest-supersede.json"
    sha = _write_manifest(mpath, doc)
    base_observed = _observed(doc["d3"])

    class LoseFirstManager:
        mode = "lose_first"
        deterministic = True

        def propose_next_trial(self, status, memory_context, node_spec):
            from r1.c3.d3_sidecar import SidecarLost
            raise SidecarLost("synthetic first-attempt loss")

    cid, arm = "digits_mlp__s7666", "F"
    a1 = tmp_path / "attempts" / cid / arm / "attempt-01"
    a2 = tmp_path / "attempts" / cid / arm / "attempt-02"
    term1 = R.run_campaign_from_manifest(
        mpath, a1, manifest_sha256=sha, job_id="launcher-supersede-1",
        observed=base_observed, harness=HARNESS, apply_env=False,
        worker_factory=lambda n, s: SeededConfigMetricWorker(n),
        manager_factory=lambda m, s, r: LoseFirstManager(), tokenizers=_tokenizers())
    assert term1["status"] == "INFRASTRUCTURE_STOP" and term1["stop_class"] == "service_lost"
    assert (Path(term1["campaign_dir"]) / "snapshots" / "final.json").is_file()
    term2 = R.run_campaign_from_manifest(
        mpath, a2, manifest_sha256=sha, attempt=2, prior_terminal=a1 / "terminal.json",
        job_id="launcher-supersede-2", observed=base_observed, harness=HARNESS,
        apply_env=False, worker_factory=lambda n, s: SeededConfigMetricWorker(n),
        manager_factory=lambda m, s, r: ScriptedRandomManager("digits_mlp", seed=s, repetition=r),
        tokenizers=_tokenizers())
    assert term2["status"] == "COMPLETE"
    plan = AP.build_pilot_audit_plan([Path(term2["campaign_dir"])])
    assert plan["campaign_count"] == 1 and plan["campaigns"][0]["attempt"] == 2
    with pytest.raises(AP.AuditPlanError, match="superseded"):
        AP.build_pilot_audit_plan([Path(term1["campaign_dir"])])
    with pytest.raises(AP.AuditPlanError, match="superseded"):
        AP.build_pilot_audit_plan([Path(term1["campaign_dir"]), Path(term2["campaign_dir"])])

def _budgeted_guard():
    return R.BudgetGuard({"charged_runs_first": 5, "manager_requests_first": 5,
                          "pair_hours_first": 1.0}, 1)


def test_card24_deadline_parent_delayed_past_limit_is_charged_limit_hit(monkeypatch):
    class Fast:
        def run_trial(self, *a, **k):
            return "fast-ok"

        def run_trial_at_seed(self, *a, **k):
            return "fast-ok"

    orig_waitpid = R.os.waitpid
    delayed = {"done": False}

    def slow_waitpid(pid, options):
        if options == os.WNOHANG and not delayed["done"]:
            delayed["done"] = True
            time.sleep(0.06)
        return orig_waitpid(pid, options)

    guard = _budgeted_guard()
    wrapped = R._BudgetedWorker(R._SearchLimitWorker(Fast(), limit_s=0.02), guard)
    with monkeypatch.context() as mp:
        mp.setattr(R.os, "waitpid", slow_waitpid)
        with pytest.raises(R.WorkerLimitHit):
            wrapped.run_trial(None, None, 0)
    assert guard.runs == 1


def test_card24_deadline_surviving_grandchild_is_killed_and_scientific_stop(tmp_path):
    pid_file = tmp_path / "grandchild.pid"

    class GrandchildWorker:
        def run_trial(self, *a, **k):
            proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
            pid_file.write_text(str(proc.pid) + "\n")
            return "returned-with-live-group"

        def run_trial_at_seed(self, *a, **k):
            return self.run_trial(*a, **k)

    guard = _budgeted_guard()
    wrapped = R._BudgetedWorker(R._SearchLimitWorker(GrandchildWorker(), limit_s=0.5), guard)
    with pytest.raises(R.ScienceStop) as ei:
        wrapped.run_trial(None, None, 0)
    assert ei.value.stop_class == R.DEFAULT_UNCLASSIFIED_STOP_CLASS
    assert guard.runs == 1
    pid = int(pid_file.read_text().strip())
    assert _pid_gone(pid), f"surviving grandchild {pid} was not killed"


def test_card24_deadline_failing_setsid_does_not_run_and_charged(monkeypatch):
    called = {"n": 0}

    class CounterWorker:
        def run_trial(self, *a, **k):
            called["n"] += 1
            return "ran"

        def run_trial_at_seed(self, *a, **k):
            return self.run_trial(*a, **k)

    guard = _budgeted_guard()
    wrapped = R._BudgetedWorker(R._SearchLimitWorker(CounterWorker(), limit_s=0.5), guard)
    with monkeypatch.context() as mp:
        def fail_setsid():
            raise OSError("synthetic setsid failure")
        mp.setattr(R.os, "setsid", fail_setsid)
        with pytest.raises(R.WorkerLimitHit):
            wrapped.run_trial(None, None, 0)
    assert called["n"] == 0
    assert guard.runs == 1


def test_card24_deadline_failing_kill_is_stop_and_charged(tmp_path, monkeypatch):
    pid_file = tmp_path / "kill-child.pid"

    class Sleeper:
        def run_trial(self, *a, **k):
            pid_file.write_text(str(os.getpid()) + "\n")
            time.sleep(0.4)
            return "late"

        def run_trial_at_seed(self, *a, **k):
            return self.run_trial(*a, **k)

    guard = _budgeted_guard()
    wrapped = R._BudgetedWorker(R._SearchLimitWorker(Sleeper(), limit_s=0.05), guard)
    def fail_kill(*a, **k):
        raise PermissionError("synthetic kill failure")
    try:
        with monkeypatch.context() as mp:
            mp.setattr(R.os, "killpg", fail_kill)
            mp.setattr(R.os, "kill", fail_kill)
            with pytest.raises((R.WorkerLimitHit, R.ScienceStop)):
                wrapped.run_trial(None, None, 0)
    finally:
        pid = int(pid_file.read_text().strip())
        try:
            os.killpg(pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            os.waitpid(pid, 0)
        except OSError:
            pass
    assert guard.runs == 1


@pytest.mark.parametrize("fault", ["stalled", "lost"])
def test_v5_handshake_is_bounded_charged_and_leaves_no_child(tmp_path, monkeypatch, fault):
    """The wait for the child's own group counts against the original deadline."""
    pid_file = tmp_path / "child.pid"
    ran = tmp_path / "ran"

    class Worker:
        def run_trial(self, *a, **k):
            ran.write_text("x")
            return "ran"

        def run_trial_at_seed(self, *a, **k):
            return self.run_trial(*a, **k)

    def setsid():
        pid_file.write_text(str(os.getpid()))
        if fault == "stalled":
            time.sleep(30)
        os._exit(3)

    guard = _budgeted_guard()
    wrapped = R._BudgetedWorker(R._SearchLimitWorker(Worker(), limit_s=0.5), guard)
    with monkeypatch.context() as mp:
        mp.setattr(R.os, "setsid", setsid)
        began = time.monotonic()
        with pytest.raises(R.WorkerLimitHit):
            wrapped.run_trial(None, None, 0)
        took = time.monotonic() - began
    assert took < 2.0 and guard.runs == 1 and not ran.exists()
    assert _pid_gone(int(pid_file.read_text()))
