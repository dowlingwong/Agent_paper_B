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
from r1.c3 import d3c_tree as T


WORKER_UUID = "GPU-11111111-1111-1111-1111-111111111111"
GPU_MODEL = "NVIDIA GeForce RTX 4090"


def _hex(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _state_hasher(node, tree):
    return (Path(tree).parent / "code_state.txt").read_text()


def _run_campaign(*args, **kwargs):
    kwargs.setdefault("code_state_hasher", _state_hasher)
    return R.run_campaign(*args, **kwargs)


def _admission():
    card = R.WorkerCard.from_mapping({
        "schema": R.WORKER_CARD_SCHEMA, "host": "tasl2", "gpu_uuid": WORKER_UUID,
        "memory_total_mib": 24564, "memory_free_mib": 24000,
        "compute_apps": [{"gpu_uuid": WORKER_UUID, "pid": 10, "used_memory_mib": 500}],
        "own_pids": [10], "lease_held": True, "timestamp": "2026-12-11T18:00:00Z"})
    return R.admit_worker_card(card, 20000)


def _tree(root: Path, marker: str) -> Path:
    (root / "model").mkdir(parents=True)
    (root / "train.py").write_text(f"print({marker!r})\n", encoding="utf-8")
    (root / "model" / "net.py").write_text("class Net: pass\n", encoding="utf-8")
    return root


def _campaign(tmp_path: Path, *, final_state: str | None = None, seed: int = 71013):
    node_dir = _tree(tmp_path / "node", "start")
    start = _hex("start")
    final = final_state or _hex("final")
    smoke = seed in N.SMOKE_INSTANCE_SEEDS
    spec = R.LaunchSpec.from_launch(_launch_payload(smoke=smoke))
    cdir = tmp_path / "campaign"
    states = [_hex(f"state-{index}") for index in range(18)] + [final]

    def run(*, runs_root, record_gate):
        runs_root.mkdir(parents=True, exist_ok=True)
        for index, state in enumerate([start] + states):
            run_id = "s000_baseline" if index == 0 else f"s{index:03d}"
            code = runs_root / run_id / "code"
            import shutil
            shutil.copytree(node_dir, code)
            work = runs_root / run_id / "work"
            shutil.copytree(code, work)
            (runs_root / run_id / "code_state.txt").write_text(state, encoding="utf-8")
            (work / "checkpoint.pt").write_text("output\n", encoding="utf-8")
            record_gate({"run_id": run_id, "executed": True, "code_state_sha256": state,
                         "code_state_raw_sha256": state, "elapsed_seconds_info_only": 1.0,
                         "seeds": {"train": seed, "split": seed},
                         "outcome": {"kind": "ok", "value": 0.5}})
        summary = {"schema": O.SUMMARY_SCHEMA, "worker_run_cap": 20, "worker_runs": 20,
                   "worker_runs_remaining": 0, "llm_call_cap": 80, "llm_calls": 19,
                   "llm_calls_remaining": 61, "proposal_cap": 80, "proposals": 19,
                   "ended_on": "worker_runs", "incumbent": "/synthetic/final", "best": 0.6}
        entries = [{"schema": O.LEDGER_SCHEMA, "step": 0, "decision": "baseline",
                    "final_outcome": {"kind": "ok"},
                    "runs": [{"run_id": "s000_baseline", "executed": True, "code_state_sha256": start}]}]
        for index, state in enumerate(states, start=1):
            entries.append({"schema": O.LEDGER_SCHEMA, "step": index, "decision": "kept",
                            "final_outcome": {"kind": "ok"},
                            "runs": [{"run_id": f"s{index:03d}", "executed": True,
                                      "code_state_sha256": state}]})
        entries.append({"schema": O.LEDGER_SCHEMA, "step": 19, "decision": "campaign_summary",
                        "summary": summary})
        (runs_root / "campaign_ledger.jsonl").write_text(
            "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries), encoding="utf-8")
        (runs_root / "campaign_summary.json").write_text(json.dumps(summary), encoding="utf-8")

    _run_campaign(spec, "A2", "mlgym_fmnist", seed, cdir, campaign=run, worker_admission=_admission())
    return cdir


def _launch_payload(*, smoke: bool = False):
    nodes = [N.SMOKE_NODE] if smoke else list(N.NODES)
    seeds = ({N.SMOKE_NODE: list(N.SMOKE_INSTANCE_SEEDS)} if smoke else
             {node: list(range(low, high + 1)) for node, (low, high) in N.INSTANCE_BLOCKS.items()})
    return {
        "schema": R.LAUNCH_SCHEMA, "stage": R.SMOKE_STAGE if smoke else R.STAGE,
        "launch_id": "d3c-audit-smoke" if smoke else "d3c-audit-test", "attempt": 1,
        "paper_commit": "a" * 40, "harness_commit": "b" * 40,
        "pins": {name: _hex(name) for name in sorted(
            R.SMOKE_REQUIRED_PINS if smoke else R.REQUIRED_PINS)},
        "node_spec_sha256": {node: _hex("spec:" + node) for node in nodes},
        "gpu_models": {node: GPU_MODEL for node in nodes},
        "metric_directions": {node: "maximize" for node in nodes},
        "nodes": nodes,
        "instance_seeds": seeds,
        "arms": list(O.ARMS), "W": 20, "llm_call_cap": 80, "memory_mode": "history", "audit_k": 10,
        "baseline_policy": "counted_in_w", "verify_seed_policy": "fixed_pair", "fixed_verify_call_index": 3,
        "worker": {"host": "tasl2", "gpu_uuid": WORKER_UUID, "required_mib": 16000},
    }


def _hasher(cdir: Path):
    campaign = json.loads((cdir / "campaign.json").read_text())
    start, final = campaign["start_config_hash"], campaign["final_config_hash"]
    return lambda node, tree: start if "s000_baseline" in str(tree) else final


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
    row = A.audit_campaign(cdir, tmp_path / "audit1", runner=_runner(calls), cache=cache,
                           code_state_hasher=_hasher(cdir), expected_gpu_model=GPU_MODEL)
    assert set(row) == set(O.AUDIT_KEYS)
    assert row["schema"] == O.AUDIT_SCHEMA and len(row["start_metrics"]) == 10
    assert row["audit_seeds"] == [N.audit_seed(71013, k) for k in range(10)]
    assert row["worker_seconds"] == pytest.approx(5.0)
    # C7 accepts exactly this row.
    O._audits_by_campaign([row])
    assert len(calls) == 2 and all(len(call[2]) == 10 for call in calls)
    calls.clear()
    second = A.audit_campaign(cdir, tmp_path / "audit2", runner=_runner(calls), cache=cache,
                              code_state_hasher=_hasher(cdir), expected_gpu_model=GPU_MODEL)
    assert calls == [] and second["start_metrics"] == row["start_metrics"]
    assert cache.get("mlgym_fmnist", row["start_config_hash"], row["audit_seeds"][0]) is not None


def test_identical_start_and_final_are_audited_once_by_rule(tmp_path):
    cdir = _campaign(tmp_path, final_state=_hex("start"))
    calls = []
    row = A.audit_campaign(cdir, tmp_path / "audit", runner=_runner(calls), code_state_hasher=_hasher(cdir), expected_gpu_model=GPU_MODEL)
    assert row["start_metrics"] == row["final_metrics"] and len(calls) == 1
    assert json.loads((tmp_path / "audit" / "meta.json").read_text())["rule"] == "incumbent equals start"


def test_wrong_config_hash_and_nonfinite_metric_preserve_a_stop(tmp_path):
    cdir = _campaign(tmp_path)
    campaign = json.loads((cdir / "campaign.json").read_text())
    campaign["final_config_hash"] = _hex("other")
    (cdir / "campaign.json").write_text(json.dumps(campaign), encoding="utf-8")
    with pytest.raises(T.D3CTreeError, match="sealed file differs"):
        A.audit_campaign(cdir, tmp_path / "audit", runner=_runner(), code_state_hasher=_hasher(cdir), expected_gpu_model=GPU_MODEL)

    cdir2 = _campaign(tmp_path / "second")
    def bad(node, tree, seeds):
        return [A.Run(seed=int(seed), metric=float("nan"), run_sha256=_hex("x"), seconds=0.0) for seed in seeds]

    with pytest.raises(A.AuditStop, match="non-finite"):
        A.audit_campaign(cdir2, tmp_path / "audit_bad", runner=bad, code_state_hasher=_hasher(cdir2), expected_gpu_model=GPU_MODEL)
    assert (tmp_path / "audit_bad" / "STOP.json").is_file()


def test_smoke_seeds_are_refused_before_any_output(tmp_path):
    cdir = _campaign(tmp_path, seed=79001)
    with pytest.raises(N.D3CNamespaceError):
        A.audit_campaign(cdir, tmp_path / "audit", runner=_runner(), code_state_hasher=_hasher(cdir), expected_gpu_model=GPU_MODEL)
    assert not (tmp_path / "audit").exists()


def test_audit_all_refuses_a_second_output_root(tmp_path):
    cdir = _campaign(tmp_path)
    root = tmp_path / "campaigns" / "A2" / "mlgym_fmnist" / cdir.name
    root.parent.mkdir(parents=True)
    import shutil
    shutil.copytree(cdir, root)
    (tmp_path / "campaigns" / "launch.json").write_text(json.dumps({"schema": "test"}), encoding="utf-8")
    T.seal(tmp_path / "campaigns")
    out = tmp_path / "all"
    rows = A.audit_all(tmp_path / "campaigns", out, runner=_runner(),
                       code_state_hasher=_hasher(root), expected_gpu_model=GPU_MODEL)
    assert len(rows) == 1 and (out / "SHA256SUMS").is_file()
    with pytest.raises(A.AuditStop, match="no resume"):
        A.audit_all(tmp_path / "campaigns", out, runner=_runner(), code_state_hasher=_hasher(root), expected_gpu_model=GPU_MODEL)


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
    tree = _tree(tmp_path / "tree", "final")
    rows = adapter("mlgym_fmnist", tree, [101, 102])
    assert [row.seed for row in rows] == [101, 102] and len(made) == 2
    assert made[0].calls[0]["train_seed"] == 101 and made[0].calls[0]["split_seed"] == 101
    assert made[0].frozen_pin is None
    assert all(len(row.run_sha256) == 64 for row in rows)
    # A second tree (start vs final) must not reuse the first pass's run ids.
    second = _tree(tmp_path / "tree2", "start")
    rows2 = adapter("mlgym_fmnist", second, [101, 102])
    assert [row.seed for row in rows2] == [101, 102]
    assert len(list((tmp_path / "runs").iterdir())) == 4

    bad = A.HarnessTreeRunner(spec_loader=lambda path: type("S", (), {"name": "other"})(),
                              runner_factory=factory, limits="limits", runs_root=tmp_path / "runs2",
                              node_spec_path=Path("spec.json"))
    with pytest.raises(A.D3CAuditError, match="node spec names"):
        bad("mlgym_fmnist", _tree(tmp_path / "tree3", "final"), [101])


def test_code_state_rehash_mismatch_stops(tmp_path):
    cdir = _campaign(tmp_path)
    with pytest.raises(A.AuditStop, match="code-state"):
        A.audit_campaign(cdir, tmp_path / "audit_bad_hash", runner=_runner(),
                         code_state_hasher=lambda node, tree: "0" * 64,
                         expected_gpu_model=GPU_MODEL)


def test_expected_gpu_model_mismatch_stops_before_output(tmp_path):
    cdir = _campaign(tmp_path)
    with pytest.raises(A.AuditStop, match="GPU model"):
        A.audit_campaign(cdir, tmp_path / "audit_bad_gpu", runner=_runner(),
                         code_state_hasher=_hasher(cdir), expected_gpu_model="NVIDIA L40S")
    assert not (tmp_path / "audit_bad_gpu").exists()


def test_audit_refuses_a_sealed_campaign_path(tmp_path):
    sealed = tmp_path / "r1_sealed" / "campaign"
    sealed.mkdir(parents=True)
    with pytest.raises(A.D3CAuditError, match="r1_sealed"):
        A.audit_campaign(sealed, tmp_path / "out", runner=_runner(),
                         code_state_hasher=lambda node, tree: "0" * 64,
                         expected_gpu_model=GPU_MODEL)


def test_frozen_pin_is_passed_through_when_declared(tmp_path):
    made = []

    def factory(spec, tree, runs_root, pin):
        runner = _FakeWorkingRunner(spec, tree, runs_root, pin)
        made.append(runner)
        return runner

    adapter = A.HarnessTreeRunner(spec_loader=lambda path: _FakeSpec(), runner_factory=factory,
                                  limits="limits", runs_root=tmp_path / "runs",
                                  node_spec_path=Path("spec.json"), frozen_pin={"a.py": "f" * 64})
    adapter("mlgym_fmnist", _tree(tmp_path / "tree", "final"), [101])
    assert made[0].frozen_pin == {"a.py": "f" * 64}
    with pytest.raises(A.AuditStop, match="no reuse"):
        adapter("mlgym_fmnist", tmp_path / "tree", [101])


def test_audit_all_audits_two_arms_that_share_a_start_tree(tmp_path):
    first = _campaign(tmp_path / "one")
    second = _campaign(tmp_path / "two")
    campaign = json.loads((second / "campaign.json").read_text())
    campaign["arm"] = "A3"
    (second / "campaign.json").write_text(json.dumps(campaign), encoding="utf-8")
    T.seal(second)

    root = tmp_path / "campaigns"
    for arm, cdir in (("A2", first), ("A3", second)):
        target = root / arm / "mlgym_fmnist" / cdir.name
        target.parent.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.copytree(cdir, target)
    (root / "launch.json").write_text(json.dumps({"schema": "test"}), encoding="utf-8")
    T.seal(root)

    made = []

    def factory(spec, tree, runs_root, pin):
        runner = _FakeWorkingRunner(spec, tree, runs_root, pin)
        made.append(runner)
        return runner

    adapter = A.HarnessTreeRunner(spec_loader=lambda path: _FakeSpec(), runner_factory=factory,
                                  limits="limits", runs_root=tmp_path / "aruns",
                                  node_spec_path=Path("spec.json"))
    rows = A.audit_all(root, tmp_path / "audit", runner=adapter,
                       code_state_hasher=_hasher(first), expected_gpu_model=GPU_MODEL)
    assert len(rows) == 2 and {row["campaign_id"].split(":")[1] for row in rows} == {"A2", "A3"}
    assert len(list((tmp_path / "aruns").iterdir())) == 40


def test_identical_trees_at_different_paths_do_not_collide(tmp_path):
    made = []

    def factory(spec, tree, runs_root, pin):
        runner = _FakeWorkingRunner(spec, tree, runs_root, pin)
        made.append(runner)
        return runner

    adapter = A.HarnessTreeRunner(spec_loader=lambda path: _FakeSpec(), runner_factory=factory,
                                  limits="limits", runs_root=tmp_path / "runs",
                                  node_spec_path=Path("spec.json"))
    adapter("mlgym_fmnist", _tree(tmp_path / "a", "final"), [101])
    adapter("mlgym_fmnist", _tree(tmp_path / "b", "final"), [101])
    assert len(made) == 2
    assert made[0].calls[0]["run_id"] != made[1].calls[0]["run_id"]
