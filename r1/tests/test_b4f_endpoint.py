"""Regression cases for compute -75 addendum 45. Only scripted fixtures."""
import json
from dataclasses import replace
from pathlib import Path

import pytest

from r1.c3 import b4f_executor as E, b4f_analysis as BA
from r1.c3.d3.snapshots import SnapshotRecorder
from r1.tests import test_b4f_executor as fixture
from r1.tests.test_b4f_executor import sidecars


@pytest.mark.parametrize("task", ["digits_mlp", "openml_climate"])
def test_invalid_stop_and_unusable_metrics(tmp_path, sidecars, task, monkeypatch):
    original = SnapshotRecorder.__call__
    factory = fixture._worker_factory
    execute = fixture.BR.B4FUnitRunner.execute

    def fail(self, ctx):
        if self.arm == "K" and self.count >= 2 and ctx.epoch == "E0":
            raise RuntimeError("synthetic invalid stop")
        return original(self, ctx)

    def workers(node_dir, seed):
        worker = factory(node_dir, seed)
        if "L" in Path(node_dir).parts:
            run = worker.run_trial

            def invalid(proposal, node_spec, budget_index):
                result = run(proposal, node_spec, budget_index)
                metrics = {} if task == "digits_mlp" else {node_spec.metric_name: float("inf")}
                return replace(result, success=True, parsed_metrics=metrics)

            worker.run_trial = invalid
        return worker

    class Checked(Exception):
        pass

    def check(self, **kw):
        result = execute(self, **kw)
        assert result["status"] == "interrupted"
        attempt = self.attempt_id
        root = self.attempt_root
        start = json.loads((root / "audits" / f"audits-{attempt}.json").read_text())["starts"][0]
        arms = start["arms"]
        assert arms["K"]["status"] == "MISSING_ENDPOINT"
        assert arms["K"]["search_status"] == "STOP"
        assert "audit_raw_gains" not in arms["K"]
        assert BA.authenticated_endpoint(arms["P"], self.unit_id, "P", attempt, start=start, settlement=result)
        assert not BA.authenticated_endpoint(dict(arms["P"], search_status="STOP"),
                                             self.unit_id, "P", attempt, start=start, settlement=result)
        for arm in ("K", "L"):
            folder = root / "search" / arm / attempt
            term = json.loads((folder / "terminal.json").read_text())
            snap = json.loads(Path(term["final_snapshot"]).read_text())
            if arm == "K":
                assert snap["ended_on"] == "stop" and not term["cap_stop"]
                continue
            history = [json.loads(line) for line in (folder / "history.jsonl").read_text().splitlines()]
            assert history and all(row["decision"] == "failed_invalid" for row in history)
            assert all(row["final_outcome"]["kind"] == "divergent" for row in history)
            assert snap["incumbent_config"] == snap["start_config"]
        raise Checked

    monkeypatch.setattr(SnapshotRecorder, "__call__", fail)
    monkeypatch.setattr(fixture, "_worker_factory", workers)
    monkeypatch.setattr(fixture.BR.B4FUnitRunner, "execute", check)
    with pytest.raises(Checked):
        fixture.test_b4f_executor_end_to_end_fixture_start(tmp_path, sidecars, task)


def test_refuse_kept_and_zero_keep_drift(tmp_path):
    path = tmp_path / "ledger"
    for metrics in ({}, {"val_score": float("inf")}):
        path.write_text(json.dumps(dict(decision="kept", parsed_metrics=metrics)))
        with pytest.raises(E.B4FExecutorError, match="KEPT"):
            E._arm_terminal_entries(path, campaign_id="c", attempt_id="a", metric_name="val_score")
    with pytest.raises(E.B4FExecutorError, match="KEPT"):
        E._validate_final({}, [{"decision": "kept"}])
    with pytest.raises(E.B4FExecutorError, match="zero-keep"):
        E._validate_final({"start_config": {"a": "x"}, "incumbent_config": {"a": "y"}}, [])
