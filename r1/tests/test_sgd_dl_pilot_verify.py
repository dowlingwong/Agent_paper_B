"""Tier-2 tests for the C SGD-DL pilot post-run verifier and launch wrapper.

Synthetic CPU fixtures only; no CIFAR-10, GPU, service or official test split.
"""
from __future__ import annotations

import json
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import sgd_dl_pilot_verify as V
from r1.c3 import sgd_dl_pilot_wrapper as W
from r1.c3 import sgd_dl_pilot as P


REPO = Path(__file__).resolve().parents[2]


def _d3c_state(tmp_path: Path, *, accept=False, plan=False, name="d3c.json") -> Path:
    path = tmp_path / name
    path.write_text(json.dumps({
        "schema": W.SCHEMA_ADMISSION,
        "d3c_stage_accept": accept,
        "d3c_plan_row": plan,
        "checked_utc": "2026-12-19T05:00:00Z",
        "source": "synthetic CPU fixture",
    }))
    return path


def _torch():
    return pytest.importorskip("torch")


def _tiny():
    torch = _torch()
    return torch.nn.Sequential(torch.nn.Linear(4, 8), torch.nn.ReLU(), torch.nn.Linear(8, 3))


def _fixture():
    torch = _torch()
    x = torch.linspace(-1, 1, 129 * 4).reshape(129, 4)
    y = torch.arange(129) % 3
    return x, y, x[:9], y[:9]


def _make_complete_run(tmp_path: Path, roots: int = 2):
    torch = _torch()
    from r1.c3 import sgd_dl_restore as S
    S.configure("cpu")
    out = tmp_path / f"run-{roots}"
    summary = P.execute_pilot(out, roots, _fixture(), "cpu", "cfg", factory=_tiny)
    return out, summary


def test_wrapper_d3c_admission_gate(tmp_path):
    ok, reason, state = W.check_d3c_state(_d3c_state(tmp_path))
    assert ok and reason == "ok" and state["d3c_stage_accept"] is False
    ok, reason, _ = W.check_d3c_state(_d3c_state(tmp_path, accept=True, name="a.json"))
    assert not ok and "accept=True" in reason
    ok, reason, _ = W.check_d3c_state(_d3c_state(tmp_path, plan=True, name="p.json"))
    assert not ok and "plan_row=True" in reason
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    ok, _, _ = W.check_d3c_state(bad)
    assert not ok
    missing = tmp_path / "missing.json"
    ok, _, _ = W.check_d3c_state(missing)
    assert not ok
    wrong_schema = tmp_path / "wrong.json"
    wrong_schema.write_text(json.dumps({
        "schema": "other", "d3c_stage_accept": False, "d3c_plan_row": False,
        "checked_utc": "2026-12-19T05:00:00Z"}))
    ok, _, _ = W.check_d3c_state(wrong_schema)
    assert not ok


def test_verifier_classifies_complete_and_empty_and_interrupted(tmp_path, monkeypatch):
    _torch()
    from r1.c3 import sgd_dl_restore as S
    from r1.c3 import sgd_dl_pilot as pilot
    S.configure("cpu")
    # Root 0 fails its first prefix epoch (valid empty root); root 1 completes.
    real_epoch = pilot.scientific_epoch
    calls = {"n": 0}

    def injected(model, opt, data, order, device, number, rate):
        calls["n"] += 1
        if calls["n"] == 1:
            failure = {"trigger": "nonfinite_training_loss", "epoch": number, "rate": rate,
                       "batch_index": 0, "detail": "synthetic_empty_root"}
            trace = {"epoch": number, "rate": rate, "epoch_number": number, "failed": True,
                     "failure": failure, "train": None, "val": None, "val_sha": None,
                     "batches": [], "losses": []}
            return trace, failure
        return real_epoch(model, opt, data, order, device, number, rate)

    monkeypatch.setattr(pilot, "scientific_epoch", injected)
    out = tmp_path / "mixed"
    P.execute_pilot(out, 2, _fixture(), "cpu", "cfg", factory=_tiny)
    result = V.classify(out, 2)
    assert result["classification_ok"] and result["planned_roots"] == 2
    assert result["complete_eligible_roots"] == [1]
    assert result["complete_empty_roots"] == [0]
    assert result["interrupted_roots"] == [] and result["unstarted_roots"] == []
    assert result["trace_manifest_entries"] > 0
    # Tamper the eligible root: truncated root_record -> interrupted, unscored.
    copy = tmp_path / "truncated"
    shutil.copytree(out, copy)
    rec = copy / "root-1" / "root_record.json"
    raw = rec.read_bytes()
    rec.write_bytes(raw[: len(raw) // 3])
    res = V.classify(copy, 2)
    assert not res["complete_roots"] or res["complete_roots"] == [0]
    assert res["interrupted_roots"] == [1]
    detail = next(d for d in res["interrupted_details"] if d["root"] == 1)
    assert detail["scored"] is False and detail["status"] == "interrupted"
    assert any("root_record" in r for r in detail["reasons"])
    # No root directories -> all unstarted.
    copy2 = tmp_path / "unstarted"
    copy2.mkdir()
    res2 = V.classify(copy2, 2)
    assert res2["unstarted_roots"] == [0, 1] and res2["classification_ok"]
    # Two interrupted directories are flagged.
    copy3 = tmp_path / "two_interrupted"
    copy3.mkdir()
    for i in range(2):
        d = copy3 / f"root-{i}"
        d.mkdir()
        (d / "root_record.json").write_text("{truncated")
    res3 = V.classify(copy3, 2)
    assert res3["interrupted_roots"] == [0, 1]
    assert not res3["classification_ok"]
    assert any("more_than_one_interrupted" in e for e in res3["errors"])


def test_verifier_tamper_checkpoint_and_extra_files_and_stop_wrapper(tmp_path):
    _torch()
    out, _ = _make_complete_run(tmp_path, roots=2)
    # Valid complete run.
    res = V.classify(out, 2)
    assert res["classification_ok"] and res["complete_roots"] == [0, 1]
    assert res["interrupted_roots"] == [] and res["unstarted_roots"] == []
    assert res["trace_manifest_sha256"] == V.classify(out, 2)["trace_manifest_sha256"]
    # Tamper a listed trace's order fingerprint -> interrupted.
    c1 = tmp_path / "tamper_trace"
    shutil.copytree(out, c1)
    tf = c1 / "root-0" / "action-0" / "epoch-6.json"
    doc = json.loads(tf.read_text())
    doc["trace"]["order"] = "0" * 64
    tf.write_text(json.dumps(doc, sort_keys=True, separators=(",", ":")))
    r1 = V.classify(c1, 2)
    assert r1["interrupted_roots"] == [0]
    assert any("action_trace_order_not_suffix_fingerprint" in x
               for x in r1["interrupted_details"][0]["reasons"])
    # Tamper checkpoint blob -> SHA-256 mismatch.
    c2 = tmp_path / "tamper_checkpoint"
    shutil.copytree(out, c2)
    cp = c2 / "root-0" / "checkpoint.pt"
    cp.write_bytes(cp.read_bytes() + b"x")
    r2 = V.classify(c2, 2)
    assert r2["interrupted_roots"] == [0]
    assert any("checkpoint_blob_sha256_mismatch" in x for x in r2["interrupted_details"][0]["reasons"])
    # Extra epoch file -> interrupted.
    c3 = tmp_path / "extra_epoch"
    shutil.copytree(out, c3)
    (c3 / "root-0" / "action-0" / "epoch-11.json").write_text("{}")
    r3 = V.classify(c3, 2)
    assert r3["interrupted_roots"] == [0]
    assert any("action_unexpected_files" in x for x in r3["interrupted_details"][0]["reasons"])
    # STOP_WRAPPER.json validation and expected-stop-wrapper check.
    sw = out / "STOP_WRAPPER.json"
    sw.write_text(json.dumps({
        "schema": W.SCHEMA_STOP_WRAPPER, "status": "STOP_WRAPPER", "signal": "SIGKILL",
        "signal_number": 9, "time": "2026-12-19T05:00:00Z", "trigger": "watchdog_kill",
        "last_root_dir": str(out / "root-1"), "last_root": "root-1", "last_root_id": 1,
    }))
    r4 = V.classify(out, 2, expected_stop_wrapper=True)
    assert r4["classification_ok"] and r4["stop_wrapper"]["signal"] == "SIGKILL"
    assert r4["complete_roots"] == [0, 1]
    sw.write_text(json.dumps({"signal": "SIGKILL"}))
    r5 = V.classify(out, 2)
    assert not r5["classification_ok"]
    assert any("STOP_WRAPPER_time_missing" in e for e in r5["errors"])


def test_wrapper_refuses_on_admission_and_existing_out(tmp_path):
    _torch()
    out = tmp_path / "out"
    train = tmp_path / "train"
    train.mkdir()
    head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    base = [sys.executable, "-B", str(REPO / "r1" / "c3" / "sgd_dl_pilot_wrapper.py"),
            "--repo", str(REPO), "--out", str(out), "--roots", "2",
            "--train-dir", str(train), "--device", "cpu", "--commit", head]
    state_a = _d3c_state(tmp_path, accept=True, name="accept.json")
    rc = subprocess.run(base + ["--d3c-state", str(state_a)], capture_output=True, text=True)
    assert rc.returncode == 3 and "REFUSED" in rc.stdout and not out.exists()
    state_ok = _d3c_state(tmp_path, name="ok.json")
    out.mkdir()
    rc2 = subprocess.run(base + ["--d3c-state", str(state_ok)], capture_output=True, text=True)
    assert rc2.returncode == 3 and "out_dir_exists" in rc2.stdout


def test_wrapper_writes_stop_wrapper_on_stop_request(tmp_path):
    _torch()
    out = tmp_path / "out"
    train = tmp_path / "train"
    train.mkdir()
    receipt = tmp_path / "receipt"
    stop_req = tmp_path / "stop.request"
    head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    state = _d3c_state(tmp_path, name="ok2.json")
    cmd = [sys.executable, "-c",
           f"import pathlib, time; pathlib.Path({str(out)!r}).mkdir(); time.sleep(30)"]
    args = [sys.executable, "-B", str(REPO / "r1" / "c3" / "sgd_dl_pilot_wrapper.py"),
            "--repo", str(REPO), "--out", str(out), "--roots", "2",
            "--train-dir", str(train), "--device", "cpu", "--commit", head,
            "--d3c-state", str(state), "--receipt-dir", str(receipt),
            "--stop-request-file", str(stop_req),
            "--command-json", json.dumps(cmd)]
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    child_file = receipt / "child.pid"
    for _ in range(200):
        if child_file.is_file():
            break
        time.sleep(0.02)
    assert child_file.is_file()
    stop_req.write_text("stop\n")
    stdout, stderr = proc.communicate(timeout=20)
    assert proc.returncode != 0
    sw = out / "STOP_WRAPPER.json"
    assert sw.is_file()
    doc = json.loads(sw.read_text())
    assert doc["schema"] == W.SCHEMA_STOP_WRAPPER and doc["signal"] == "SIGKILL"
    assert doc["time"] and "last_root_dir" in doc
    assert not (out / "STOP.json").exists()
    assert (receipt / "STOP_WRAPPER.json").is_file()
