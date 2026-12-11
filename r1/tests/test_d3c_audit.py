"""D.3c C6 Y-audit tests. Synthetic code trees and deterministic fake runners only."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from r1.c3 import d3c_audit as A
from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_runner as R


def _hex(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _tree(root: Path, marker: str) -> Path:
    (root / "model").mkdir(parents=True)
    (root / "train.py").write_text(f"print({marker!r})\n", encoding="utf-8")
    (root / "model" / "net.py").write_text("class Net: pass\n", encoding="utf-8")
    return root


def _campaign(tmp_path: Path, *, final_state: str | None = None, seed: int = 71013):
    node_dir = _tree(tmp_path / "node", "start")
    start, final = _hex("start"), final_state or _hex("final")
    smoke = seed in N.SMOKE_INSTANCE_SEEDS
    spec = R.LaunchSpec.from_launch(_launch_payload(smoke=smoke))
    arm = "A2" if not smoke else "A2"
    cdir = tmp_path / "campaign"

    def run(*, runs_root, record_gate):
        runs_root.mkdir(parents=True, exist_ok=True)
        for run_id, state in (("s000_baseline", start), ("s001", final)):
            work = runs_root / run_id / "work"
            import shutil
            shutil.copytree(node_dir, work)
            record_gate({"run_id": run_id, "executed": True, "code_state_sha256": state,
                         "code_state_raw_sha256": state, "elapsed_seconds_info_only": 1.0,
                         "seeds": {"train": seed, "split": seed},
                         "outcome": {"kind": "ok", "value": 0.5}})
        summary = {"schema": O.SUMMARY_SCHEMA, "worker_run_cap": 20, "worker_runs": 2,
                   "worker_runs_remaining": 18, "llm_call_cap": 80, "llm_calls": 2,
                   "llm_calls_remaining": 78, "proposal_cap": 80, "proposals": 1,
                   "ended_on": "llm_call_cap", "incumbent": "/synthetic/final", "best": 0.6}
        entries = [
            {"schema": O.LEDGER_SCHEMA, "step": 0, "decision": "baseline", "final_outcome": {"kind": "ok"},
             "runs": [{"run_id": "s000_baseline", "executed": True, "code_state_sha256": start}]},
            {"schema": O.LEDGER_SCHEMA, "step": 1, "decision": "kept", "final_outcome": {"kind": "ok"},
             "runs": [{"run_id": "s001", "executed": True, "code_state_sha256": final}]},
            {"schema": O.LEDGER_SCHEMA, "step": 1, "decision": "campaign_summary", "summary": summary},
        ]
        (runs_root / "campaign_ledger.jsonl").write_text(
            "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries), encoding="utf-8")
        (runs_root / "campaign_summary.json").write_text(json.dumps(summary), encoding="utf-8")

    R.run_campaign(spec, arm, "mlgym_fmnist", seed, cdir, campaign=run)
    return cdir


def _launch_payload(*, smoke: bool = False):
    nodes = [N.SMOKE_NODE] if smoke else list(N.NODES)
    seeds = ({N.SMOKE_NODE: list(N.SMOKE_INSTANCE_SEEDS)} if smoke else
             {node: list(range(low, high + 1)) for node, (low, high) in N.INSTANCE_BLOCKS.items()})
    return {
        "schema": R.LAUNCH_SCHEMA, "stage": R.SMOKE_STAGE if smoke else R.STAGE,
        "launch_id": "d3c-audit-smoke" if smoke else "d3c-audit-test", "attempt": 1,
        "paper_commit": "a" * 40, "harness_commit": "b" * 40,
        "pins": {name: _hex(name) for name in sorted(R.REQUIRED_PINS)},
        "node_spec_sha256": {node: _hex("spec:" + node) for node in nodes},
        "gpu_models": {node: "NVIDIA GeForce RTX 4090" for node in nodes},
        "metric_directions": {node: "maximize" for node in nodes},
        "nodes": nodes,
        "instance_seeds": seeds,
        "arms": list(O.ARMS), "W": 20, "llm_call_cap": 80, "memory_mode": "history", "audit_k": 10,
        "baseline_policy": "counted_in_w", "verify_seed_policy": "fixed_pair", "fixed_verify_call_index": 3,
    }


def _runner(calls=None):
    def run(node, tree: Path, seeds):
        if calls is not None:
            calls.append((node, str(tree), list(seeds)))
        rows = []
        for seed in seeds:
            value = 0.5 + (0.125 if "final" in str(tree) or "s001" in str(tree) else 0.0) + seed * 1e-9
            rows.append(A.Run(seed=int(seed), metric=value, run_sha256=_hex(f"{tree}:{seed}"), seconds=0.25))
        return rows

    return run


def test_audit_writes_the_exact_c7_row_and_cache_is_by_node_state_seed(tmp_path):
    cdir = _campaign(tmp_path)
    calls = []
    cache = A.Cache(tmp_path / "cache.jsonl")
    row = A.audit_campaign(cdir, tmp_path / "audit1", runner=_runner(calls), cache=cache)
    assert set(row) == set(O.AUDIT_KEYS)
    assert row["schema"] == O.AUDIT_SCHEMA and len(row["start_metrics"]) == 10
    assert row["audit_seeds"] == [N.audit_seed(71013, k) for k in range(10)]
    assert row["worker_seconds"] == pytest.approx(5.0)
    # C7 accepts exactly this row.
    O._audits_by_campaign([row])
    assert len(calls) == 2 and all(len(call[2]) == 10 for call in calls)
    calls.clear()
    second = A.audit_campaign(cdir, tmp_path / "audit2", runner=_runner(calls), cache=cache)
    assert calls == [] and second["start_metrics"] == row["start_metrics"]
    assert cache.get("mlgym_fmnist", row["start_config_hash"], row["audit_seeds"][0]) is not None


def test_identical_start_and_final_are_audited_once_by_rule(tmp_path):
    cdir = _campaign(tmp_path, final_state=_hex("start"))
    calls = []
    row = A.audit_campaign(cdir, tmp_path / "audit", runner=_runner(calls))
    assert row["start_metrics"] == row["final_metrics"] and len(calls) == 1
    assert json.loads((tmp_path / "audit" / "meta.json").read_text())["rule"] == "incumbent equals start"


def test_wrong_config_hash_and_nonfinite_metric_preserve_a_stop(tmp_path):
    cdir = _campaign(tmp_path)
    campaign = json.loads((cdir / "campaign.json").read_text())
    campaign["final_config_hash"] = _hex("other")
    (cdir / "campaign.json").write_text(json.dumps(campaign), encoding="utf-8")
    with pytest.raises(A.AuditStop, match="final snapshot"):
        A.audit_campaign(cdir, tmp_path / "audit", runner=_runner())

    cdir2 = _campaign(tmp_path / "second")
    def bad(node, tree, seeds):
        return [A.Run(seed=int(seed), metric=float("nan"), run_sha256=_hex("x"), seconds=0.0) for seed in seeds]

    with pytest.raises(A.AuditStop, match="non-finite"):
        A.audit_campaign(cdir2, tmp_path / "audit_bad", runner=bad)
    assert (tmp_path / "audit_bad" / "STOP.json").is_file()


def test_smoke_seeds_are_refused_before_any_output(tmp_path):
    cdir = _campaign(tmp_path, seed=79001)
    with pytest.raises(N.D3CNamespaceError):
        A.audit_campaign(cdir, tmp_path / "audit", runner=_runner())
    assert not (tmp_path / "audit").exists()


def test_audit_all_refuses_a_second_output_root(tmp_path):
    cdir = _campaign(tmp_path)
    root = tmp_path / "campaigns" / "A2" / "mlgym_fmnist" / cdir.name
    root.parent.mkdir(parents=True)
    import shutil
    shutil.copytree(cdir, root)
    out = tmp_path / "all"
    rows = A.audit_all(tmp_path / "campaigns", out, runner=_runner())
    assert len(rows) == 1 and (out / "SHA256SUMS").is_file()
    with pytest.raises(A.AuditStop, match="no resume"):
        A.audit_all(tmp_path / "campaigns", out, runner=_runner())


class _FakeSpec:
    name = "mlgym_fmnist"


class _FakeResult:
    def __init__(self, run_dir: Path, value: float):
        self.run_dir = Path(run_dir)
        self.outcome = type("Outcome", (), {"kind": "ok", "value": value})()
        self.elapsed = 0.5


class _FakeWorkingRunner:
    def __init__(self, spec, tree, runs_root, frozen_pin):
        self.spec, self.tree, self.runs_root, self.frozen_pin = spec, tree, runs_root, frozen_pin
        self.calls = []

    def run(self, run_id, limits, **kwargs):
        self.calls.append({"run_id": run_id, **kwargs})
        run_dir = Path(self.runs_root) / run_id
        run_dir.mkdir(parents=True)
        (run_dir / "run_record.json").write_text(json.dumps({"run_id": run_id}), encoding="utf-8")
        return _FakeResult(run_dir, 0.25 + kwargs["train_seed"] * 1e-9)


def test_harness_tree_runner_binds_seed_and_run_record(tmp_path):
    made = []

    def factory(spec, tree, runs_root, pin):
        runner = _FakeWorkingRunner(spec, tree, runs_root, pin)
        made.append(runner)
        return runner

    adapter = A.HarnessTreeRunner(spec_loader=lambda path: _FakeSpec(), runner_factory=factory,
                                  limits="limits", runs_root=tmp_path / "runs",
                                  node_spec_path=Path("spec.json"))
    rows = adapter("mlgym_fmnist", _tree(tmp_path / "tree", "final"), [101, 102])
    assert [row.seed for row in rows] == [101, 102] and len(made) == 2
    assert made[0].calls[0]["train_seed"] == 101 and made[0].calls[0]["split_seed"] == 101
    assert all(len(row.run_sha256) == 64 for row in rows)

    bad = A.HarnessTreeRunner(spec_loader=lambda path: type("S", (), {"name": "other"})(),
                              runner_factory=factory, limits="limits", runs_root=tmp_path / "runs2",
                              node_spec_path=Path("spec.json"))
    with pytest.raises(A.D3CAuditError, match="node spec names"):
        bad("mlgym_fmnist", _tree(tmp_path / "tree2", "final"), [101])
