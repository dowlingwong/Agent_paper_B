from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import c1_rates
from r1.scripts import c1_chain_check_run as run


def _binding(tmp_path: Path) -> SimpleNamespace:
    return SimpleNamespace(
        sha256="b" * 64,
        sources={
            "sweep1": {"table_dir": tmp_path / "s1"},
            "sweep2": {"table_dir": tmp_path / "s2"},
        },
        receipts={
            "sweep1": {"traindev": {"path": tmp_path / "r1.json", "sha256": run.RECEIPT_PINS["sweep1"]}},
            "sweep2": {"traindev": {"path": tmp_path / "r2.json", "sha256": run.RECEIPT_PINS["sweep2"]}},
        },
    )


def _patch_hashes(monkeypatch, binding):
    pins = {
        Path(c1_rates.__file__): "d" * 64,
        Path(run.__file__): "e" * 64,
        binding.sources["sweep1"]["table_dir"] / "proposals.jsonl": run.PROPOSAL_PINS["sweep1"],
        binding.sources["sweep2"]["table_dir"] / "proposals.jsonl": run.PROPOSAL_PINS["sweep2"],
        binding.receipts["sweep1"]["traindev"]["path"]: run.RECEIPT_PINS["sweep1"],
        binding.receipts["sweep2"]["traindev"]["path"]: run.RECEIPT_PINS["sweep2"],
    }
    monkeypatch.setattr(run, "_sha", lambda path: pins[Path(path)])


def test_verify_inputs_checks_tables_and_receipts(monkeypatch, tmp_path):
    binding = _binding(tmp_path)
    _patch_hashes(monkeypatch, binding)

    def receipt(path, what):
        source = "sweep1" if path.name == "r1.json" else "sweep2"
        return {"inputs": {"proposals_sha256": run.PROPOSAL_PINS[source]}}

    monkeypatch.setattr(c1_rates, "_read_json", receipt)
    record = run.verify_inputs(binding)
    assert record["proposal_tables"]["sweep1"]["sha256"] == run.PROPOSAL_PINS["sweep1"]
    assert record["traindev_receipts"]["sweep2"]["sha256"] == run.RECEIPT_PINS["sweep2"]
    assert record["label_values_read"] is False
    assert record["evaluation_values_read"] is False


def test_wrong_table_pin_refuses_before_chain_check(monkeypatch, tmp_path):
    binding = _binding(tmp_path)
    monkeypatch.setattr(run, "_sha", lambda path: "0" * 64)
    with pytest.raises(c1_rates.C1Refusal, match="A§7.1"):
        run.verify_inputs(binding)


def test_receipt_must_bind_the_same_proposal_table(monkeypatch, tmp_path):
    binding = _binding(tmp_path)
    _patch_hashes(monkeypatch, binding)
    monkeypatch.setattr(c1_rates, "_read_json", lambda path, what: {"inputs": {"proposals_sha256": "0" * 64}})
    with pytest.raises(c1_rates.C1Refusal, match="does not bind"):
        run.verify_inputs(binding)


def test_main_verifies_before_writing_and_records_valid_failure(monkeypatch, tmp_path):
    binding = _binding(tmp_path)
    out = tmp_path / "out"
    events = []

    monkeypatch.setattr(c1_rates, "load_binding", lambda path: binding)
    monkeypatch.setattr(
        run,
        "verify_inputs",
        lambda value: events.append("verify") or {
            "schema": "synthetic",
            "label_values_read": False,
            "evaluation_values_read": False,
        },
    )

    def chain(argv):
        events.append("chain")
        out.mkdir()
        (out / "chain_check.json").write_text('{"pass": false}\n')
        (out / "SHA256SUMS").write_text("synthetic\n")
        return 2

    monkeypatch.setattr(c1_rates, "main", chain)
    monkeypatch.setattr(run, "_sha", lambda path: "c" * 64)
    assert run.main(["--binding", str(tmp_path / "binding.json"), "--out-dir", str(out)]) == 2
    assert events == ["verify", "chain"]
    record = json.loads((out / "run_record.json").read_text())
    assert record["return_code"] == 2
    assert record["chain_check"]["sha256"] == "c" * 64
    assert record["label_values_read"] is False
    assert record["evaluation_values_read"] is False
