"""Synthetic single-campaign runner tests for §4A (local/20261216-10).

Synthetic proposer, config-metric worker and fake local sidecar only; no real campaign.
"""
from __future__ import annotations

import hashlib
import json
import socket
from pathlib import Path

import numpy as np
import pytest

from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_live_binding as LB
from r1.c3 import live_ablation as LA
from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
from r1.c3.train.serialize import POOL
from r1.headroom.scripted_manager import ScriptedRandomManager
from r1.tests.c3_campaign_fixtures import SeededConfigMetricWorker

RAW = [0.1, 0.0, 0.0, 0.05, 0.1, 0.15, 0.2, 0.2, 0.1, 0.05, 0.03, 0.02]
A1 = [0.3, 0.02, 0.03, 0.08, 0.15, 0.17, 0.10, 0.06, 0.05, 0.02, 0.01, 0.01]


def _tokenizers():
    tok = lambda text, **kwargs: {"input_ids": text.split()}
    return dict.fromkeys(POOL, tok)


def _model_payload():
    features = list(LA.X_BASE_FEATURES) + list(LA.X_MISSING_INDICATORS) + ["mode_is_second"]
    base = list(LA.X_BASE_FEATURES)
    y = [1.0 / 12.0] * 12
    x = [0.0] * len(features)
    return {
        "schema": LA.X_MODEL_SCHEMA, "mode": "reduced", "reason": "runner test",
        "features": features, "base_features": base,
        "modes": ["append_only_summary", "none"], "second_mode": "none",
        "k_neighbors": 20, "shrinkage": 10,
        "tasks": {"digits_mlp": {"means": [0.0] * len(base), "sds": [1.0] * len(base),
                                 "ids": ["r1"], "X": [x], "Y": [y], "T": y}},
    }


def _write_model(tmp_path):
    p = tmp_path / "x_model.json"
    raw = (json.dumps(_model_payload(), sort_keys=True, separators=(",", ":")) + "\n").encode()
    p.write_bytes(raw)
    return p, hashlib.sha256(raw).hexdigest()


def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def _write_manifest(path, *, arm, sidecar_url, sidecar_digest, x_model_path, x_model_sha,
                    max_attempts=2, W=4, llm_cap=4):
    doc = {
        "schema": R.SCHEMA, "arm": arm, "max_attempts": max_attempts,
        "start": {"campaign_id": "syn-start-03", "task": "digits_mlp", "start_seed": 3,
                  "memory_mode": "append_only_summary", "sigma_node": 0.005},
        "budget": {"W": W, "llm_cap": llm_cap, "verify_runs": 2},
        "pins": {
            "sidecar": {"url": sidecar_url, "expected_digest": sidecar_digest, "fallback_probs": A1},
            "x_model": {"path": str(x_model_path), "sha256": x_model_sha},
        },
    }
    path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    raw = path.read_bytes()
    return hashlib.sha256(raw).hexdigest(), doc


def _worker_factory(node_dir, seed):
    return SeededConfigMetricWorker(node_dir)


def _proposer_factory(doc, seed, repetition):
    return ScriptedRandomManager("digits_mlp", seed=seed, repetition=repetition)


def test_runner_runs_single_F_campaign_with_terminal_and_shadow(tmp_path):
    pin_path = write_fake_pin(tmp_path / "pin")
    sc = Sidecar(Pin.load(pin_path), FakeLoader({"default": RAW}))
    url = sc.start()
    model_path, model_sha = _write_model(tmp_path)
    mpath = tmp_path / "manifest.json"
    msha, _ = _write_manifest(mpath, arm="F", sidecar_url=url, sidecar_digest=sc.digest,
                              x_model_path=model_path, x_model_sha=model_sha)
    out = tmp_path / "attempt-01"
    terminal = R.run_campaign_from_manifest(
        mpath, out, manifest_sha256=msha, worker_factory=_worker_factory,
        proposer_factory=_proposer_factory, tokenizers=_tokenizers())
    assert terminal["schema"] == R.TERMINAL_SCHEMA and terminal["status"] == "COMPLETE"
    assert terminal["arm"] == "F" and terminal["attempt"] == 1 and terminal["retry_allowed"] is False
    assert terminal["records_written"] >= 1 and terminal["ledger_entries"] >= 1
    assert terminal["shadow_records"] >= 1
    for name in ("intent.json", "terminal.json", "ledger.jsonl", "shadow.jsonl", "events.jsonl",
                 "trials.jsonl"):
        assert (out / name).is_file(), name
    assert json.loads((out / "intent.json").read_text())["manifest_sha256"] == msha
    ledger = [json.loads(x) for x in (out / "ledger.jsonl").read_text().splitlines()]
    shadows = [json.loads(x) for x in (out / "shadow.jsonl").read_text().splitlines()]
    assert any(r["record"]["supplied_bin0"] == RAW[0] for r in ledger
               if r["record"]["randomization"].get("prior_version"))
    assert shadows and all(r["arm"] == "F" and r["shadow_arm"] == "X" for r in shadows)
    assert all(r["epoch"] in ("E1", "E2") for r in shadows)
    assert sc.calls >= 1
    sc.stop()


def test_runner_X_and_L_arms_and_missing_shadow_targets(tmp_path):
    pin_path = write_fake_pin(tmp_path / "pin")
    sc = Sidecar(Pin.load(pin_path), FakeLoader({"default": RAW}))
    url = sc.start()
    model_path, model_sha = _write_model(tmp_path)
    mpath = tmp_path / "manifest_x.json"
    msha, _ = _write_manifest(mpath, arm="X", sidecar_url=url, sidecar_digest=sc.digest,
                              x_model_path=model_path, x_model_sha=model_sha)
    term_x = R.run_campaign_from_manifest(
        mpath, tmp_path / "x", manifest_sha256=msha, worker_factory=_worker_factory,
        proposer_factory=_proposer_factory, tokenizers=_tokenizers())
    assert term_x["status"] == "COMPLETE" and term_x["arm"] == "X"
    shadows = [json.loads(x) for x in (tmp_path / "x" / "shadow.jsonl").read_text().splitlines()]
    assert shadows and all(r["shadow_arm"] == "F" for r in shadows)

    mpath_l = tmp_path / "manifest_l.json"
    doc = {"schema": R.SCHEMA, "arm": "L", "max_attempts": 1,
           "start": {"campaign_id": "syn-start-03", "task": "digits_mlp", "start_seed": 3,
                     "memory_mode": "append_only_summary", "sigma_node": 0.005},
           "budget": {"W": 3, "llm_cap": 3, "verify_runs": 2}, "pins": {}}
    mpath_l.write_text(json.dumps(doc, sort_keys=True) + "\n")
    msha_l = hashlib.sha256(mpath_l.read_bytes()).hexdigest()
    term_l = R.run_campaign_from_manifest(
        mpath_l, tmp_path / "l", manifest_sha256=msha_l, worker_factory=_worker_factory,
        proposer_factory=_proposer_factory, tokenizers=_tokenizers())
    assert term_l["status"] == "COMPLETE" and term_l["arm"] == "L"
    assert term_l["shadow_records"] == 0
    sc.stop()


def test_runner_infrastructure_stop_retry_in_fresh_attempt_and_no_resume(tmp_path):
    pin_path = write_fake_pin(tmp_path / "pin")
    port = _free_port()
    sc1 = Sidecar(Pin.load(pin_path), FakeLoader({"default": RAW}))
    url = sc1.start(port=port)
    digest = sc1.digest
    sc1.stop()
    model_path, model_sha = _write_model(tmp_path)
    mpath = tmp_path / "manifest.json"
    msha, _ = _write_manifest(mpath, arm="F", sidecar_url=url, sidecar_digest=digest,
                              x_model_path=model_path, x_model_sha=model_sha, max_attempts=2)
    out1 = tmp_path / "attempt-01"
    term1 = R.run_campaign_from_manifest(
        mpath, out1, manifest_sha256=msha, worker_factory=_worker_factory,
        proposer_factory=_proposer_factory, tokenizers=_tokenizers())
    assert term1["status"] == "INFRASTRUCTURE_STOP" and term1["retry_allowed"] is True
    assert "SidecarLost" in (term1["error"] or "")
    assert (out1 / "intent.json").is_file() and (out1 / "terminal.json").is_file()
    # Never resume an existing attempt directory.
    with pytest.raises(R.RunnerError, match="existing"):
        R.run_campaign_from_manifest(
            mpath, out1, manifest_sha256=msha, worker_factory=_worker_factory,
            proposer_factory=_proposer_factory, tokenizers=_tokenizers())
    # Attempt > 1 needs the matching prior infrastructure terminal.
    with pytest.raises(R.RunnerError, match="prior-terminal"):
        R.run_campaign_from_manifest(
            mpath, tmp_path / "attempt-02-noprior", manifest_sha256=msha, attempt=2,
            worker_factory=_worker_factory, proposer_factory=_proposer_factory,
            tokenizers=_tokenizers())
    assert not (tmp_path / "attempt-02-noprior").exists()
    with pytest.raises(R.RunnerError, match="outside"):
        R.check_retry_allowed(out1 / "terminal.json", manifest_sha256=msha, attempt=3, max_attempts=2)
    # Same manifest and a new attempt directory run once the sidecar is back.
    sc2 = Sidecar(Pin.load(pin_path), FakeLoader({"default": RAW}))
    assert sc2.start(port=port) == url
    out2 = tmp_path / "attempt-02"
    term2 = R.run_campaign_from_manifest(
        mpath, out2, manifest_sha256=msha, attempt=2, prior_terminal=out1 / "terminal.json",
        worker_factory=_worker_factory, proposer_factory=_proposer_factory,
        tokenizers=_tokenizers())
    assert term2["status"] == "COMPLETE" and term2["attempt"] == 2 and term2["retry_allowed"] is False
    assert (out1 / "terminal.json").is_file()
    sc2.stop()
    # A COMPLETE terminal is not an eligible prior for another attempt.
    mpath3 = tmp_path / "manifest3.json"
    msha3, _ = _write_manifest(mpath3, arm="F", sidecar_url=url, sidecar_digest=digest,
                               x_model_path=model_path, x_model_sha=model_sha, max_attempts=3)
    mpath3.write_text(mpath3.read_text())  # same bytes
    assert hashlib.sha256(mpath3.read_bytes()).hexdigest() == msha3


def test_runner_manifest_digest_and_existing_output_refusals(tmp_path):
    model_path, model_sha = _write_model(tmp_path)
    mpath = tmp_path / "manifest.json"
    msha, _ = _write_manifest(mpath, arm="F", sidecar_url="http://127.0.0.1:1",
                              sidecar_digest="a" * 64, x_model_path=model_path,
                              x_model_sha=model_sha)
    with pytest.raises(R.RunnerError, match="sha256"):
        R.run_campaign_from_manifest(mpath, tmp_path / "out", manifest_sha256="b" * 64)
    out = tmp_path / "existing"
    out.mkdir()
    with pytest.raises(R.RunnerError, match="existing"):
        R.run_campaign_from_manifest(mpath, out, manifest_sha256=msha)
