"""Tier-2 tests for the SGD-DL development-pilot logic (local/20261219-78).

Synthetic tiny-model CPU fixtures only; no CIFAR-10 files, GPU, services or
official test split are touched.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from r1.c3 import sgd_dl_pilot as P


def _torch():
    return pytest.importorskip("torch")


def _restore():
    from r1.c3 import sgd_dl_restore as S
    return S


def _tiny():
    torch = _torch()
    return torch.nn.Sequential(torch.nn.Linear(4, 8), torch.nn.ReLU(), torch.nn.Linear(8, 3))


def _fixture():
    torch = _torch()
    x = torch.linspace(-1, 1, 129 * 4).reshape(129, 4)
    y = torch.arange(129) % 3
    return x, y, x[:9], y[:9]


def test_plan_balanced_seeds_and_stage_request_inputs():
    plan = P.plan_roots(64)
    assert plan["n_roots"] == 64 and plan["split"] == "fit"
    assert plan["prefix_counts"] == {"0.001": 32, "0.01": 32}
    assert [r["root"] for r in plan["roots"]] == list(range(64))
    for row in plan["roots"]:
        assert row["prefix"] == (0.001 if row["root"] % 2 == 0 else 0.01)
        vals = [row["seeds"]["init"], *row["seeds"]["orders"]]
        assert len(vals) == 11 and len(set(vals)) == 11
        assert all(0 <= v < 2**63 for v in vals)
    collision = plan["seed_collision"]
    assert collision["verdict"] == "PASS" and collision["registries_checked"] >= 100
    assert collision["leadingones_ledger"]["checked"] is False
    assert collision["leadingones_ledger"]["required_before_approval"] is True
    digest = plan["seed_plan_sha256"]
    assert digest == P.plan_roots(64)["seed_plan_sha256"]
    assert digest != P.plan_roots(62)["seed_plan_sha256"]
    with pytest.raises(ValueError):
        P.plan_roots(63)
    with pytest.raises(ValueError):
        P.plan_roots(65)
    with pytest.raises(ValueError):
        P.plan_roots(0)
    stage = P.build_stage_request_inputs(64, guard_gpu_hours=0.01)
    assert stage["schema"] == P.SCHEMA_STAGE_INPUTS
    assert stage["purpose"] == "development_pilot_only"
    assert stage["data"]["split"]["official_test"] == "denied_never_loaded"
    assert stage["analysis_plan"]["no_heldout_evaluation"] is True
    assert stage["code"]["restoration_commit"] == P.RESTORATION_COMMIT
    assert stage["code"]["restoration_source_sha256"] == P.RESTORATION_SOURCE_SHA256
    assert stage["plan"]["n_roots"] == 64 and stage["plan"]["prefix_counts"] == {"0.001": 32, "0.01": 32}
    cost = stage["cost_estimate"]
    assert cost["planned_epoch_units"] == 64 * 20
    assert abs(cost["estimated_gpu_hours_total"] - 0.2287776256) < 1e-9
    assert abs(cost["estimated_gpu_hours_total_with_guard"] - 0.2387776256) < 1e-9
    assert cost["fits_remaining_after_77"] is True
    assert stage["caps_and_rules"]["allocation_cap_gpu_hours"] == 2.25
    assert stage["caps_and_rules"]["remaining_after_77_gpu_hours"] == P.REMAINING_AFTER_77_GPU_H


def test_guard_alone_blocks_admission():
    base = P.estimated_cost(64)
    assert base["fits_remaining_after_77"] is True
    guard = P.REMAINING_AFTER_77_GPU_H - base["estimated_gpu_hours_total"] + 0.01
    blocked = P.estimated_cost(64, guard=guard)
    assert blocked["estimated_gpu_hours_total_with_guard"] > P.REMAINING_AFTER_77_GPU_H
    assert blocked["fits_remaining_after_77"] is False
    assert P.build_stage_request_inputs(64, guard_gpu_hours=guard)[
        "cost_estimate"]["fits_remaining_after_77"] is False
    with pytest.raises(ValueError):
        P.estimated_cost(64, guard=-0.1)


def test_seed_keys_and_leadingones_membership_helper():
    key = "dac-v11/C/sgd/fit/0/7/0/initialization/0"
    expected = int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big") & ((1 << 63) - 1)
    assert P.seed(7, "initialization", 0) == expected
    assert P.seeds(0, split="fit") != P.seeds(0, split="engineering")
    target = P.seeds(0, split="fit")["init"]
    with pytest.raises(ValueError):
        P.check_leadingones_ledger([target], ledger_values=[1, target, 2])
    report = P.check_leadingones_ledger([target], ledger_values=[1, 2, 3])
    assert report["verdict"] == "PASS" and report["collisions"] == []
    # Actual ledger identity is bound when generated from the published generator.
    assert P.LEADINGONES_LEDGER_RECORDS == 8021776
    assert hashlib.sha256(bytes([0])).hexdigest() != P.LEADINGONES_LEDGER_SHA256


def test_design_row_and_pilot_summary_support_rank_failures():
    records = []
    for root in range(6):
        p = root % 2
        z = float(root) + 0.5 * p
        actions = {}
        for idx, rate in enumerate(P.RATES):
            e6 = 1.0 + 0.05 * idx + 0.07 * root + 0.02 * p
            term = 0.9 + 0.04 * idx + 0.05 * root + 0.01 * p
            actions[str(idx)] = {
                "action": idx, "rate": rate, "status": "COMPLETE", "failure": None,
                "epoch6_loss": e6, "terminal_loss": term, "epoch6_raw": e6,
                "terminal_raw": term, "epochs_run": 5,
            }
        records.append({
            "schema": P.SCHEMA_ROOT, "split": "fit", "root": root,
            "prefix": P.RATES[root % 2], "p": p, "status": "ELIGIBLE",
            "eligible": True, "features": {"p": p, "z": z}, "actions": actions,
            "planned_epoch_units": 20, "actual_epoch_units": 20,
        })
    row = P.design_row(0, 1.0, 0.01)
    assert len(row) == 9 and row[0] == 1.0 and row[3] == 1.0 and row[6] == 0.0
    summary = P.summarize_pilot(records, 6)
    assert summary["planned_roots"] == 6 and summary["returned_roots"] == 6
    assert summary["missing_roots"] == [] and summary["eligible_roots"] == 6
    assert summary["prefix_eligible"] == {"0.001": 3, "0.01": 3}
    assert summary["design_rows"] == 18 and summary["design_columns"] == 9
    assert summary["design_full_rank"] is True and summary["design_rank"] == 9
    assert summary["eligible_ge_18_per_prefix"] is False
    assert summary["model_fit_eligible"] is False
    assert summary["heldout_evaluation"] is False
    assert summary["official_test"] == "never_loaded"
    partial = P.summarize_pilot(records[:-1], 6)
    assert partial["missing_roots"] == [5]


def test_execute_root_eligible_and_restore_verification(tmp_path):
    torch = _torch()
    S = _restore()
    S.configure("cpu")
    rec = P.execute_root(tmp_path / "root-0", 0, _fixture(), "cpu", "cfg", factory=_tiny)
    assert rec["schema"] == P.SCHEMA_ROOT and rec["status"] == "ELIGIBLE"
    assert rec["eligible"] is True and rec["prefix"] == 0.001
    assert set(rec["actions"]) == {"0", "1", "2"}
    assert rec["actual_epoch_units"] == 20 and rec["planned_epoch_units"] == 20
    for idx in range(3):
        doc = rec["actions"][str(idx)]
        assert doc["status"] == "COMPLETE" and doc["failure"] is None
        assert doc["rate"] == P.RATES[idx] and doc["epochs_run"] == 5
        assert doc["epoch6_loss"] > 0 and doc["terminal_loss"] > 0
        for epoch in range(6, 11):
            assert (tmp_path / "root-0" / f"action-{idx}" / f"epoch-{epoch}.json").is_file()
    for epoch in range(1, 6):
        assert (tmp_path / "root-0" / f"prefix-{epoch}.json").is_file()
    assert (tmp_path / "root-0" / "root_record.json").is_file()
    assert (tmp_path / "root-0" / "complete.json").is_file()
    receipt = json.loads((tmp_path / "root-0" / "manifest.json").read_text())
    state = S.read_checkpoint(tmp_path / "root-0", receipt)
    assert state["meta"]["split"] == "fit"
    # Wrong split is refused by the development restore gate.
    with pytest.raises(ValueError):
        P.restore_pilot(state, _tiny, "cpu", receipt, split="evaluation")
    with pytest.raises(FileExistsError):
        P.execute_root(tmp_path / "root-0", 0, _fixture(), "cpu", "cfg", factory=_tiny)


def test_prefix_failure_empty_root_and_branch_failure_keeps_earlier_target(tmp_path, monkeypatch):
    torch = _torch()
    S = _restore()
    S.configure("cpu")
    data = _fixture()
    bad = (data[0].clone(), data[1], data[2], data[3])
    bad[0][0, 0] = float("nan")
    empty = P.execute_root(tmp_path / "empty", 0, bad, "cpu", "cfg", factory=_tiny)
    assert empty["status"] == "EMPTY_PREFIX_FAILURE" and empty["eligible"] is False
    assert empty["actions"] == {} and empty["prefix_epoch_units"] == 1
    assert empty["prefix_failure"]["trigger"] == "nonfinite_training_loss"
    summary = P.summarize_pilot([empty], 2)
    assert summary["missing_roots"] == [1]
    assert summary["prefix_empty"]["0.001"] == 1 and summary["eligible_roots"] == 0
    assert summary["divergence_count"] == 1 and summary["design_full_rank"] is False
    # Inject a branch failure after epoch 6 for the first action only.
    real_epoch = P.scientific_epoch
    calls = {"n": 0}

    def inject(*args):
        trace, failure = real_epoch(*args)
        idx = calls["n"]
        calls["n"] += 1
        if idx == 6:  # prefix epochs 0-4, action 0 epoch 6 at 5, epoch 7 at 6
            fail = {"trigger": "injected_failure", "epoch": 7, "rate": 0.01,
                    "batch_index": None, "detail": "test"}
            return {"epoch": 7, "rate": 0.01, "failed": True, "train": None,
                    "val": None, "failure": fail}, fail
        return trace, failure

    monkeypatch.setattr(P, "scientific_epoch", inject)
    rec = P.execute_root(tmp_path / "branchfail", 1, _fixture(), "cpu", "cfg", factory=_tiny)
    a0 = rec["actions"]["0"]
    assert a0["status"] == "FAILED" and a0["failure"]["epoch"] == 7
    assert a0["epoch6_loss"] == a0["epoch6_raw"]
    assert a0["terminal_loss"] == P.DIVERGENCE_CEILING
    assert a0["epochs_run"] == 2
    assert rec["actions"]["1"]["status"] == "COMPLETE"
    assert rec["actions"]["2"]["status"] == "COMPLETE"
    assert rec["actual_epoch_units"] == 17


def test_execute_pilot_and_plan_cli(tmp_path):
    torch = _torch()
    S = _restore()
    S.configure("cpu")
    summary = P.execute_pilot(tmp_path / "pilot", 2, _fixture(), "cpu", "cfg", factory=_tiny)
    assert summary["planned_roots"] == 2 and summary["eligible_roots"] == 2
    assert summary["design_full_rank"] is False
    assert (tmp_path / "pilot" / "summary.json").is_file()
    assert (tmp_path / "pilot" / "COMPLETE.json").is_file()
    out = tmp_path / "request.json"
    assert P.main(["plan", "--roots", "4", "--out", str(out)]) == 0
    doc = json.loads(out.read_text())
    assert doc["plan"]["n_roots"] == 4 and doc["plan"]["prefix_counts"] == {"0.001": 2, "0.01": 2}


def test_full_cli_run_synthetic_cpu_and_second_run_refused(tmp_path, monkeypatch):
    torch = _torch()
    S = _restore()
    S.configure("cpu")
    x = torch.randint(0, 256, (20, 3, 32, 32), dtype=torch.uint8,
                      generator=torch.Generator().manual_seed(17))
    y = torch.arange(10, dtype=torch.long).repeat(2)
    real_loader = S.load_training

    def fake_training(directory, split="train"):
        if split != "train":
            return real_loader(directory, split)
        return (x[:10], y[:10], x[10:], y[10:]), {"synthetic": True}

    monkeypatch.setattr(S, "load_training", fake_training)
    out = tmp_path / "pilot-cli"
    argv = ["run", "--device", "cpu", "--train-dir", str(tmp_path),
            "--out", str(out), "--commit", "0" * 40, "--roots", "2"]
    assert P.main(argv) == 0
    assert (out / "COMPLETE.json").is_file()
    assert (out / "summary.json").is_file()
    assert (out / "config.json").is_file()
    rec = json.loads((out / "root-0" / "root_record.json").read_text())
    assert rec["status"] == "ELIGIBLE" and len(rec["actions"]) == 3
    assert rec["actual_epoch_units"] == 20
    before = {str(p.relative_to(out)): p.read_bytes()
              for p in sorted(out.rglob("*")) if p.is_file()}
    with pytest.raises(FileExistsError):
        P.main(argv)
    after = {str(p.relative_to(out)): p.read_bytes()
             for p in sorted(out.rglob("*")) if p.is_file()}
    assert before == after
