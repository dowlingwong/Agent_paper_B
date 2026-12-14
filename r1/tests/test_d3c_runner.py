"""D.3c C5 runner tests. Synthetic trees, fake harness and no host/GPU/label."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_runner as R

WORKER_UUID = "GPU-11111111-1111-1111-1111-111111111111"
START = hashlib.sha256(b"start").hexdigest()
FINAL = hashlib.sha256(b"final").hexdigest()


def _hex(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _state_hasher(node, tree):
    return (Path(tree).parent / "code_state.txt").read_text()


def _run_campaign(*args, **kwargs):
    kwargs.setdefault("code_state_hasher", _state_hasher)
    return R.run_campaign(*args, **kwargs)


def _run_launch(*args, **kwargs):
    kwargs.setdefault("code_state_hasher", _state_hasher)
    return R.run_launch(*args, **kwargs)


def _tree(root: Path) -> Path:
    (root / "model").mkdir(parents=True)
    (root / "train.py").write_text("print('train')\n", encoding="utf-8")
    (root / "model" / "net.py").write_text("class Net: pass\n", encoding="utf-8")
    (root / "data.csv").write_text("x,y\n1,2\n", encoding="utf-8")
    return root


def _launch_payload(*, stage=R.STAGE, policy="fixed_pair", baseline="counted_in_w", **overrides):
    nodes = list(N.NODES) if stage == R.STAGE else [N.SMOKE_NODE]
    seeds = ({node: list(range(low, high + 1)) for node, (low, high) in N.INSTANCE_BLOCKS.items()}
             if stage == R.STAGE else {N.SMOKE_NODE: list(N.SMOKE_INSTANCE_SEEDS)})
    payload = {
        "schema": R.LAUNCH_SCHEMA, "stage": stage, "launch_id": "d3c-test-a01", "attempt": 1,
        "paper_commit": "a" * 40, "harness_commit": "b" * 40,
        "pins": {name: _hex(name) for name in sorted(
            R.SMOKE_REQUIRED_PINS if stage == R.SMOKE_STAGE else R.REQUIRED_PINS)},
        "node_spec_sha256": {node: _hex("spec:" + node) for node in nodes},
        "gpu_models": {node: "NVIDIA GeForce RTX 4090" for node in nodes},
        "metric_directions": {node: "maximize" for node in nodes},
        "nodes": nodes, "instance_seeds": seeds, "arms": list(O.ARMS),
        "W": 20, "llm_call_cap": 80, "memory_mode": "history", "audit_k": 10,
        "baseline_policy": baseline, "verify_seed_policy": policy,
        "fixed_verify_call_index": 3 if policy == "fixed_pair" else None,
        "worker": {"host": "tasl2", "gpu_uuid": WORKER_UUID, "required_mib": 16000},
    }
    payload.update(overrides)
    return payload


def _worker_card(**overrides):
    value = {"schema": R.WORKER_CARD_SCHEMA, "host": "tasl2", "gpu_uuid": WORKER_UUID,
             "memory_total_mib": 24564, "memory_free_mib": 24000,
             "compute_apps": [{"gpu_uuid": WORKER_UUID, "pid": 10, "used_memory_mib": 500}],
             "own_pids": [10], "lease_held": True, "timestamp": "2026-12-11T18:00:00Z"}
    value.update(overrides)
    return value


def _admission(**overrides):
    return R.admit_worker_card(R.WorkerCard.from_mapping(_worker_card(**overrides)), 20000)


def _ledger(states: list[str], *, complete: bool = True):
    steps = len(states)
    summary = {"schema": O.SUMMARY_SCHEMA, "worker_run_cap": 20, "worker_runs": steps + 1,
               "worker_runs_remaining": 20 - steps - 1, "llm_call_cap": 80, "llm_calls": steps + 1,
               "llm_calls_remaining": 80 - steps - 1, "proposal_cap": 80, "proposals": steps,
               "ended_on": "worker_runs" if complete else "llm_call_cap",
               "incumbent": "/synthetic/final", "best": 0.6}
    entries = [
        {"schema": O.LEDGER_SCHEMA, "step": 0, "decision": "baseline", "final_outcome": {"kind": "ok"},
         "runs": [{"run_id": "s000_baseline", "executed": True, "code_state_sha256": START}]},
    ]
    for index, state in enumerate(states, start=1):
        entries.append({"schema": O.LEDGER_SCHEMA, "step": index, "decision": "kept",
                        "final_outcome": {"kind": "ok"},
                        "runs": [{"run_id": f"s{index:03d}", "executed": True, "code_state_sha256": state}]})
    entries.append({"schema": O.LEDGER_SCHEMA, "step": steps, "decision": "campaign_summary", "summary": summary})
    return entries, summary


def _states(complete: bool) -> list[str]:
    if not complete:
        return [FINAL]
    return [_hex(f"state-{index}") for index in range(18)] + [FINAL]


def _write_run(runs_root: Path, node_dir: Path, run_id: str, state: str, record_gate, *, seconds=1.0):
    code = runs_root / run_id / "code"
    shutil.copytree(node_dir, code)
    work = runs_root / run_id / "work"
    shutil.copytree(code, work)
    (runs_root / run_id / "code_state.txt").write_text(state, encoding="utf-8")
    # A run output must never enter the code-state snapshot.
    (work / "checkpoint.pt").write_text("run output\n", encoding="utf-8")
    record_gate({"run_id": run_id, "executed": True, "code_state_sha256": state,
                 "code_state_raw_sha256": state, "elapsed_seconds_info_only": seconds,
                 "seeds": {"train": 71013, "split": 71013}, "outcome": {"kind": "ok", "value": 0.5}})


def _write_campaign(runs_root: Path, node_dir: Path, record_gate, *, complete: bool = True):
    runs_root.mkdir(parents=True, exist_ok=True)
    states = _states(complete)
    _write_run(runs_root, node_dir, "s000_baseline", START, record_gate)
    for index, state in enumerate(states, start=1):
        _write_run(runs_root, node_dir, f"s{index:03d}", state, record_gate)
    entries, summary = _ledger(states, complete=complete)
    (runs_root / "campaign_ledger.jsonl").write_text(
        "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries), encoding="utf-8")
    (runs_root / "campaign_summary.json").write_text(json.dumps(summary), encoding="utf-8")
    return entries, summary


def _fake_campaign(node_dir: Path, *, complete: bool = True):
    def run(*, runs_root: Path, record_gate):
        return _write_campaign(runs_root, node_dir, record_gate, complete=complete)[0]

    return run


def test_launch_spec_accepts_the_declared_production_roster_and_checks_namespaces():
    spec = R.LaunchSpec.from_launch(_launch_payload())
    assert spec.campaign_ids()[0] == "d3c:A0:mlab_cifar10__s71001" and len(spec.campaign_ids()) == 144
    check = R.check_preconditions(spec)
    assert check["verdict"] == "PASS" and check["campaigns"] == 144


def test_launch_spec_refuses_bad_caps_roster_pins_and_worker():
    with pytest.raises(R.D3CRunnerError, match="W=20"):
        R.LaunchSpec.from_launch(_launch_payload(W=19))
    with pytest.raises(R.D3CRunnerError, match="instance seeds"):
        payload = _launch_payload()
        payload["instance_seeds"][N.NODES[0]] = [1] * 12
        R.LaunchSpec.from_launch(payload)
    with pytest.raises(R.D3CRunnerError, match="arms"):
        R.LaunchSpec.from_launch(_launch_payload(arms=["A0", "A2"]))
    with pytest.raises(R.D3CRunnerError, match="memory_mode"):
        R.LaunchSpec.from_launch(_launch_payload(memory_mode="none"))
    with pytest.raises(R.D3CRunnerError, match="pins"):
        payload = _launch_payload()
        payload["pins"].pop("analysis")
        R.LaunchSpec.from_launch(payload)
    with pytest.raises(R.D3CRunnerError, match="call index"):
        R.LaunchSpec.from_launch(_launch_payload(fixed_verify_call_index=81))
    with pytest.raises(R.D3CRunnerError, match="worker"):
        payload = _launch_payload()
        payload["worker"]["required_mib"] = 0
        R.LaunchSpec.from_launch(payload)


def test_per_call_is_runnable_and_unsupported_choices_fail_closed():
    per_call = R.LaunchSpec.from_launch(_launch_payload(policy="per_call"))
    assert R.check_preconditions(per_call)["verdict"] == "PASS"
    separate = R.LaunchSpec.from_launch(_launch_payload(baseline="separate_shared_setup"))
    with pytest.raises(R.D3CRunnerError, match="separate_shared_setup"):
        R.check_preconditions(separate)
    smoke = R.LaunchSpec.from_launch(_launch_payload(stage=R.SMOKE_STAGE))
    assert "smoke_receipt" not in smoke.pins
    with pytest.raises(R.D3CRunnerError, match="pins"):
        payload = _launch_payload()
        payload["pins"].pop("smoke_receipt")
        R.LaunchSpec.from_launch(payload)


def test_campaign_is_recorded_sealed_and_accepted_by_c7(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    out = tmp_path / "attempt" / "A2"
    record = _run_campaign(spec, "A2", "mlgym_fmnist", 71013, out,
                            campaign=_fake_campaign(node_dir), worker_admission=_admission())
    assert record["start_config_hash"] == START and record["final_config_hash"] == FINAL
    assert record["summary"]["worker_runs"] == 20 and record["compute"]["worker_seconds"] == 20.0
    assert (out / "campaign.json").is_file() and (out / "run.json").is_file()
    assert (out / "snapshots" / "start.json").is_file() and (out / "snapshots" / "final.json").is_file()
    assert (out / "SHA256SUMS").is_file()
    run = json.loads((out / "run.json").read_text())
    assert run["worker_admission"]["verdict"] == "PASS"
    # The snapshot is the pre-run code tree, not the post-run work tree.
    start_manifest = json.loads((out / "snapshots" / "start.json").read_text())
    assert start_manifest["tree_role"] == "pre_run_code"
    tree = out / "snapshots" / start_manifest["path"]
    assert not (tree / "checkpoint.pt").exists()
    # The C7 contract accepts exactly what C5 wrote and C5 validated it before sealing.
    account = O._account_campaign(record, "counted_in_w")
    assert account["executes"] == 19 and account["keeps"] == 19
    with pytest.raises(R.RunnerStop, match="never resume"):
        _run_campaign(spec, "A2", "mlgym_fmnist", 71013, out,
                       campaign=_fake_campaign(node_dir), worker_admission=_admission())


def test_a0_record_has_no_verify_or_controller_charge(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    record = _run_campaign(spec, "A0", "mlgym_fmnist", 71013, tmp_path / "a0",
                            campaign=_fake_campaign(node_dir), worker_admission=_admission())
    assert record["verify_seed_policy"] == "none" and record["verify_seeds"] is None
    assert record["compute"]["controller_seconds"] == 0
    O._account_campaign(record, "counted_in_w")


def test_missing_charged_run_snapshot_is_refused_before_sealing(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())

    def missing(*, runs_root, record_gate):
        runs_root.mkdir(parents=True, exist_ok=True)
        states = _states(True)
        _write_run(runs_root, node_dir, "s000_baseline", START, record_gate)
        for index, state in enumerate(states, start=1):
            if index == 19:
                # The ledger charges this run but the gate never saw it.
                code = runs_root / f"s{index:03d}" / "code"
                shutil.copytree(node_dir, code)
                (runs_root / f"s{index:03d}" / "work").mkdir()
            else:
                _write_run(runs_root, node_dir, f"s{index:03d}", state, record_gate)
        entries, summary = _ledger(states, complete=True)
        (runs_root / "campaign_ledger.jsonl").write_text(
            "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries), encoding="utf-8")
        (runs_root / "campaign_summary.json").write_text(json.dumps(summary), encoding="utf-8")

    out = tmp_path / "missing"
    with pytest.raises(R.RunnerStop, match="snapshot mismatch"):
        _run_campaign(spec, "A2", "mlgym_fmnist", 71013, out,
                       campaign=missing, worker_admission=_admission())
    assert (out / "STOP.json").is_file()


def test_inconsistent_summary_is_refused_by_c7_before_sealing(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())

    def bad(*, runs_root, record_gate):
        entries, summary = _write_campaign(runs_root, node_dir, record_gate)
        summary["ended_on"] = "no_fundable_candidate"
        entries[-1]["summary"] = summary
        (runs_root / "campaign_ledger.jsonl").write_text(
            "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries), encoding="utf-8")
        (runs_root / "campaign_summary.json").write_text(json.dumps(summary), encoding="utf-8")

    out = tmp_path / "bad_summary"
    with pytest.raises(R.RunnerStop, match="C7 refuses"):
        _run_campaign(spec, "A2", "mlgym_fmnist", 71013, out,
                       campaign=bad, worker_admission=_admission())
    assert (out / "STOP.json").is_file()


def test_worker_admission_is_required_and_bound_to_the_launch_card(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    with pytest.raises(R.RunnerStop, match="admission is required"):
        _run_campaign(spec, "A2", "mlgym_fmnist", 71013, tmp_path / "no_admission",
                       campaign=_fake_campaign(node_dir))
    wrong = _admission(gpu_uuid="GPU-22222222-2222-2222-2222-222222222222")
    with pytest.raises(R.RunnerStop, match="GPU UUID"):
        _run_campaign(spec, "A2", "mlgym_fmnist", 71013, tmp_path / "wrong",
                       campaign=_fake_campaign(node_dir), worker_admission=wrong)
    assert not (tmp_path / "wrong").exists()


def test_failed_campaign_preserves_a_stop_scene(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())

    def broken(*, runs_root, record_gate):
        runs_root.mkdir(parents=True, exist_ok=True)
        raise RuntimeError("worker lost")

    out = tmp_path / "broken"
    with pytest.raises(R.RunnerStop, match="worker lost"):
        _run_campaign(spec, "A2", "mlgym_fmnist", 71013, out, campaign=broken,
                       worker_admission=_admission())
    assert json.loads((out / "STOP.json").read_text())["error"].startswith("RuntimeError")
    assert (out / "SHA256SUMS").is_file()


class _FakeHarness:
    def __init__(self, node_dir: Path):
        self.node_dir = node_dir
        self.calls: list[dict] = []

    def run_v2_diff_campaign(self, node_spec, node_dir, runs_root, manager, limits, budget, **kwargs):
        self.calls.append({"budget": budget, **kwargs})
        return _write_campaign(runs_root, self.node_dir, kwargs["record_gate"])[0]


class _NodeSpec:
    raw_sha256 = _hex("spec:mlgym_fmnist")


def test_harness_adapter_passes_c1_c2_c3_contract_and_a0_switch(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    harness = _FakeHarness(node_dir)
    adapter = R.HarnessCampaign(harness=harness, launch=spec, node_spec=_NodeSpec(), node_dir=node_dir,
                                manager="manager", limits="limits",
                                controllers={"A2": "controller"}, keep_rules={"A2": "keep"},
                                unisolated_reason="synthetic")
    _run_campaign(spec, "A0", "mlgym_fmnist", 71013, tmp_path / "h0",
                   campaign=adapter.campaign("A0", "mlgym_fmnist", 71013), worker_admission=_admission())
    a0 = harness.calls[-1]
    assert a0["controller"] is None and a0["keep_rule"] is None and a0["execute_duplicates"] is True
    assert a0["worker_run_cap"] == 20 and a0["llm_call_cap"] == 80 and a0["verify_seeds"] is None
    assert a0["train_seed"] == 71013 and a0["split_seed"] == 71013
    assert "data_manifest_sha256" not in a0
    _run_campaign(spec, "A2", "mlgym_fmnist", 71013, tmp_path / "h2",
                   campaign=adapter.campaign("A2", "mlgym_fmnist", 71013), worker_admission=_admission())
    a2 = harness.calls[-1]
    assert a2["controller"] == "controller" and a2["keep_rule"] == "keep"
    assert a2["execute_duplicates"] is False and a2["verify_seeds"] == spec.verify_seeds(71013, 3)
    assert "data_manifest_sha256" not in a2
    assert "verify_seed_provider" not in a0 and "verify_seed_provider" not in a2
    per_call = R.LaunchSpec.from_launch(_launch_payload(policy="per_call"))
    assert R.check_preconditions(per_call)["verdict"] == "PASS"
    per_call_adapter = R.HarnessCampaign(
        harness=harness, launch=per_call, node_spec=_NodeSpec(), node_dir=node_dir,
        manager="manager", limits="limits", controllers={"A2": "controller"},
        keep_rules={"A2": "keep"}, unisolated_reason="synthetic")
    _run_campaign(per_call, "A2", "mlgym_fmnist", 71013, tmp_path / "h2-per-call",
                   campaign=per_call_adapter.campaign("A2", "mlgym_fmnist", 71013),
                   worker_admission=_admission())
    per_call_kwargs = harness.calls[-1]
    assert per_call_kwargs["verify_seeds"] is None
    provider = per_call_kwargs["verify_seed_provider"]
    assert callable(provider)
    assert provider(71013, 1) == per_call.verify_seeds(71013, 1)
    assert provider(71013, 80) == per_call.verify_seeds(71013, 80)
    bad_spec = type("S", (), {"raw_sha256": "0" * 64})()
    with pytest.raises(R.RunnerStop, match="node spec"):
        R.HarnessCampaign(harness=harness, launch=spec, node_spec=bad_spec, node_dir=node_dir,
                          manager="manager", limits="limits", controllers={}, keep_rules={},
                          unisolated_reason="synthetic").campaign("A0", "mlgym_fmnist", 71013)


def test_smoke_launch_runs_eight_campaigns_and_seals_the_root(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload(stage=R.SMOKE_STAGE))
    assert len(spec.campaign_ids()) == 8

    def factory(arm, node, seed):
        return _fake_campaign(node_dir, complete=False)

    root = tmp_path / "smoke"
    launch = _run_launch(spec, root, factory=factory, worker_admission=_admission())
    assert len(launch["campaigns"]) == 8 and (root / "launch.json").is_file()
    assert (root / "SHA256SUMS").is_file()
    assert len(list(root.glob("*/*/*/campaign.json"))) == 8


def test_worker_card_admission_checks_lease_memory_and_foreign_processes():
    card = R.WorkerCard.from_mapping(_worker_card())
    record = R.admit_worker_card(card, 16000)
    assert record["verdict"] == "PASS" and record["foreign"]["count"] == 0
    assert R.require_worker_admitted(record) == record
    assert R.admit_worker_card(card, 30000)["verdict"] == "FAIL"
    assert R.admit_worker_card(R.WorkerCard.from_mapping(_worker_card(lease_held=False)), 16000)["verdict"] == "FAIL"
    foreign = R.WorkerCard.from_mapping(_worker_card(
        compute_apps=[{"gpu_uuid": WORKER_UUID, "pid": 99, "used_memory_mib": 4000}]))
    assert R.admit_worker_card(foreign, 16000)["verdict"] == "FAIL"


def test_charges_cannot_override_the_derived_worker_seconds(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    with pytest.raises(R.D3CRunnerError, match="derived from the run records"):
        _run_campaign(spec, "A2", "mlgym_fmnist", 71013, tmp_path / "charges",
                       campaign=_fake_campaign(node_dir), worker_admission=_admission(),
                       charges={"worker_seconds": 0.0})
    assert not (tmp_path / "charges").exists()


def test_missing_elapsed_time_is_a_stop(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())

    def no_elapsed(*, runs_root, record_gate):
        runs_root.mkdir(parents=True, exist_ok=True)
        record_gate({"run_id": "s000_baseline", "executed": True, "code_state_sha256": START,
                     "code_state_raw_sha256": START, "seeds": {"train": 71013, "split": 71013},
                     "outcome": {"kind": "ok", "value": 0.5}})

    out = tmp_path / "no_elapsed"
    with pytest.raises(R.RunnerStop, match="elapsed_seconds_info_only"):
        _run_campaign(spec, "A2", "mlgym_fmnist", 71013, out, campaign=no_elapsed,
                       worker_admission=_admission())
    assert (out / "STOP.json").is_file()


def test_code_state_hasher_binds_the_snapshot_tree(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    with pytest.raises(R.RunnerStop, match="tree code state"):
        _run_campaign(spec, "A2", "mlgym_fmnist", 71013, tmp_path / "hashed",
                       campaign=_fake_campaign(node_dir), worker_admission=_admission(),
                       code_state_hasher=lambda node, tree: "0" * 64)


def test_sealed_launch_path_is_refused(tmp_path):
    sealed = tmp_path / "r1_sealed" / "launch.json"
    sealed.parent.mkdir(parents=True)
    sealed.write_text(json.dumps(_launch_payload()), encoding="utf-8")
    with pytest.raises(R.D3CRunnerError, match="r1_sealed"):
        R.load_launch(sealed)


def test_production_run_refuses_a_missing_code_state_hasher(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    with pytest.raises(R.D3CRunnerError, match="code-state hasher"):
        R.run_campaign(spec, "A2", "mlgym_fmnist", 71013, tmp_path / "no_hasher",
                       campaign=_fake_campaign(node_dir), worker_admission=_admission())
    assert not (tmp_path / "no_hasher").exists()


def test_forged_worker_admission_is_refused(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    forged = dict(_admission())
    forged["verdict"] = "PASS"
    forged["reasons"] = []
    forged["lease_held"] = False
    with pytest.raises(R.RunnerStop, match="does not recompute"):
        R.require_worker_admitted(forged)
    with pytest.raises(R.RunnerStop, match="does not recompute"):
        _run_campaign(spec, "A2", "mlgym_fmnist", 71013, tmp_path / "forged",
                      campaign=_fake_campaign(node_dir), worker_admission=forged)
    assert not (tmp_path / "forged").exists()


def test_verify_state_without_an_earlier_pre_run_tree_fails_closed(tmp_path):
    spec = R.LaunchSpec.from_launch(_launch_payload())
    recorder = R.SnapshotRecorder(tmp_path / "campaign", tmp_path / "runs", spec, "A2",
                                  "mlgym_fmnist", 71013)
    run_dir = tmp_path / "runs" / "s001_verify_candidate"
    (run_dir / "work").mkdir(parents=True)
    (run_dir / "work" / "checkpoint.pt").write_text("output\n", encoding="utf-8")
    with pytest.raises(R.RunnerStop, match="no earlier snapshot"):
        recorder.record({"run_id": "s001_verify_candidate", "executed": True,
                         "code_state_sha256": _hex("unseen"), "elapsed_seconds_info_only": 1.0,
                         "seeds": {"train": 71013, "split": 71013},
                         "outcome": {"kind": "ok", "value": 0.5}})


def test_harness_adapter_binds_the_dataset_manifest_pin_for_a_declared_data_link(tmp_path):
    node_dir = _tree(tmp_path / "node")
    outside = tmp_path / "outside_data"
    outside.mkdir()
    (node_dir / "data").symlink_to(outside, target_is_directory=True)
    spec = R.LaunchSpec.from_launch(_launch_payload())
    harness = _FakeHarness(node_dir)
    adapter = R.HarnessCampaign(harness=harness, launch=spec, node_spec=_NodeSpec(), node_dir=node_dir,
                                manager="manager", limits="limits",
                                controllers={"A2": "controller"}, keep_rules={"A2": "keep"},
                                unisolated_reason="synthetic")
    _run_campaign(spec, "A2", "mlgym_fmnist", 71013, tmp_path / "data-link",
                   campaign=adapter.campaign("A2", "mlgym_fmnist", 71013), worker_admission=_admission())
    assert harness.calls[-1]["data_manifest_sha256"] == spec.pins["dataset"]
