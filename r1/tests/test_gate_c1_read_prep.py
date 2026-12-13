"""Synthetic-only guard checks for the single gate read and full C1 preparation.

These tests open no real table, label, evaluation, receipt or evidence directory. They exercise the
production refusal boundaries with temporary files and stubs, including the C1 dependency-code and
sweep-2 replay-builder drift that blocks a full C1 run from current main under the signed historical
chain receipt.
"""
from __future__ import annotations

import hashlib
import json
import subprocess

import pytest

from r1.c3 import c1_rates as C
from r1.c3 import release as R


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _binding(tmp_path, *, receipts=None, chain_check=None) -> C.Binding:
    return C.Binding(
        path=tmp_path / "binding.json",
        sha256="a" * 64,
        paper_root=tmp_path,
        release_root=tmp_path / "release",
        noise_summary=None,
        sources={},
        receipts=receipts or {"sweep1": {}, "sweep2": {}},
        chain_check=chain_check,
    )


def test_partition_reader_refuses_missing_receipt_before_any_partition(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "require_d8_confirmation", lambda: None)
    with pytest.raises(R.ReleaseStop, match="no release receipt"):
        R.open_partition(tmp_path / "missing", expect_source="sweep1", expect_stage="traindev")


def test_partition_reader_refuses_wrong_receipt_hash_before_json_or_partition(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "require_d8_confirmation", lambda: None)
    part = tmp_path / "release" / "sweep1" / "traindev"
    part.mkdir(parents=True)
    (part / "RECEIPT.json").write_text("{}\n", encoding="utf-8")
    with pytest.raises(R.ReleaseStop, match="not the pinned receipt"):
        R.open_partition(
            part,
            expect_source="sweep1",
            expect_stage="traindev",
            receipt_sha256="0" * 64,
        )


def test_c1_full_refuses_missing_pinned_receipt_before_open_partition(tmp_path, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("open_partition must not run without a pinned receipt")

    monkeypatch.setattr(R, "open_partition", forbid)
    with pytest.raises(C.C1Refusal, match="pinned receipt is required"):
        C._load_partitions(_binding(tmp_path), "sweep1", "full", "a" * 64)


def test_c1_full_refuses_wrong_receipt_hash_before_open_partition(tmp_path, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("open_partition must not run before the receipt hash check")

    monkeypatch.setattr(R, "open_partition", forbid)
    part = tmp_path / "release" / "sweep1" / "traindev"
    part.mkdir(parents=True)
    receipt = part / "RECEIPT.json"
    receipt.write_text("{}\n", encoding="utf-8")
    binding = _binding(
        tmp_path,
        receipts={
            "sweep1": {"traindev": {"path": str(receipt), "sha256": "0" * 64}},
            "sweep2": {},
        },
    )
    with pytest.raises(C.C1Refusal, match="receipt sha256 mismatch"):
        C._load_partitions(binding, "sweep1", "full", "a" * 64)


def test_c1_output_directory_is_single_write(tmp_path):
    out = tmp_path / "c1"
    first = C._write_outputs(out, "c1_rates.json", {"synthetic": True})
    assert first["sha256"] == _sha((out / "c1_rates.json").read_bytes())
    with pytest.raises(C.C1Refusal, match="output directory already exists"):
        C._write_outputs(out, "c1_rates.json", {"synthetic": True})


def test_c1_chain_receipt_refuses_execution_dependency_code_drift(tmp_path, monkeypatch):
    original = C._code_bindings()
    receipt = {
        "schema": C.CHAIN_SCHEMA,
        "pass": True,
        "mode": "exact",
        "label_values_read": False,
        "evaluation_values_read": False,
        "code_sha256": C._code_sha256(),
        "amendment_sha256": C.AMENDMENT_SHA256,
        "code_bindings": original,
        "input_bindings": {},
        "campaigns": [],
        "counts": {},
    }
    path = tmp_path / "chain_check.json"
    path.write_text(json.dumps(receipt, sort_keys=True) + "\n", encoding="utf-8")
    binding = _binding(tmp_path, chain_check={"path": str(path), "sha256": _sha(path.read_bytes())})
    drifted = dict(original)
    drifted["release"] = "0" * 64
    monkeypatch.setattr(C, "_code_bindings", lambda: drifted)
    with pytest.raises(C.C1Refusal, match="dependency code bindings differ"):
        C._load_chain_receipt(binding, {})


@pytest.mark.parametrize("drift", [False, True])
def test_c1_sweep2_builder_guard_requires_receipt_code_bytes(tmp_path, monkeypatch, drift):
    paper = tmp_path / "paper"
    code = paper / "r1" / "c3"
    code.mkdir(parents=True)
    (code / "dataset.py").write_bytes(b"signed synthetic dataset\n")
    (code / "features.py").write_bytes(b"signed synthetic features\n")
    subprocess.run(["git", "-C", str(paper), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(paper), "add", "-A"], check=True)
    subprocess.run(
        ["git", "-C", str(paper), "-c", "user.name=synthetic", "-c",
         "user.email=synthetic@example.invalid", "commit", "-q", "-m", "synthetic builder"],
        check=True,
    )
    commit = subprocess.run(
        ["git", "-C", str(paper), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()

    module = tmp_path / "module"
    module.mkdir()
    (module / "dataset.py").write_bytes(b"drifted synthetic dataset\n" if drift else b"signed synthetic dataset\n")
    (module / "features.py").write_bytes(b"signed synthetic features\n")
    monkeypatch.setattr(C, "__file__", str(module / "c1_rates.py"))
    receipt = {"release_commit": commit}
    if drift:
        with pytest.raises(C.C1Refusal, match="dataset.py differs from the receipt's release-code commit"):
            C._assert_sweep2_builder(receipt, paper)
    else:
        C._assert_sweep2_builder(receipt, paper)
