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
from r1.c3 import d3c_tree as T


def _hex(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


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
        "pins": {name: _hex(name) for name in sorted(R.REQUIRED_PINS)},
        "node_spec_sha256": {node: _hex("spec:" + node) for node in nodes},
        "gpu_models": {node: "NVIDIA GeForce RTX 4090" for node in nodes},
        "metric_directions": {node: "maximize" for node in nodes},
        "nodes": nodes, "instance_seeds": seeds, "arms": list(O.ARMS),
        "W": 20, "llm_call_cap": 80, "memory_mode": "history", "audit_k": 10,
        "baseline_policy": baseline, "verify_seed_policy": policy,
        "fixed_verify_call_index": 3 if policy == "fixed_pair" else None,
    }
    payload.update(overrides)
    return payload


def _ledger(start: str, final: str, *, worker_runs=2, calls=2, proposals=1, outcome_kind="ok"):
    summary = {"schema": O.SUMMARY_SCHEMA, "worker_run_cap": 20, "worker_runs": worker_runs,
               "worker_runs_remaining": 20 - worker_runs, "llm_call_cap": 80, "llm_calls": calls,
               "llm_calls_remaining": 80 - calls, "proposal_cap": 80, "proposals": proposals,
               "ended_on": "llm_call_cap", "incumbent": "/synthetic/final", "best": 0.6}
    entries = [
        {"schema": O.LEDGER_SCHEMA, "step": 0, "decision": "baseline", "final_outcome": {"kind": "ok"},
         "runs": [{"run_id": "s000_baseline", "executed": True, "code_state_sha256": start}]},
        {"schema": O.LEDGER_SCHEMA, "step": 1, "decision": "kept", "final_outcome": {"kind": outcome_kind},
         "runs": [{"run_id": "s001", "executed": True, "code_state_sha256": final}]},
        {"schema": O.LEDGER_SCHEMA, "step": proposals, "decision": "campaign_summary", "summary": summary},
    ]
    return entries, summary


def _write_run(runs_root: Path, node_dir: Path, run_id: str, state: str, record_gate, *, seconds=1.0):
    work = runs_root / run_id / "work"
    shutil.copytree(node_dir, work)
    record_gate({"run_id": run_id, "executed": True, "code_state_sha256": state,
                 "code_state_raw_sha256": state, "elapsed_seconds_info_only": seconds,
                 "seeds": {"train": 71001, "split": 71001}, "outcome": {"kind": "ok", "value": 0.5}})


def _fake_campaign(node_dir: Path, start: str, final: str, *, calls_seen=None):
    def run(*, runs_root: Path, record_gate):
        runs_root.mkdir(parents=True, exist_ok=True)
        _write_run(runs_root, node_dir, "s000_baseline", start, record_gate)
        _write_run(runs_root, node_dir, "s001", final, record_gate)
        entries, summary = _ledger(start, final)
        (runs_root / "campaign_ledger.jsonl").write_text(
            "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries), encoding="utf-8")
        (runs_root / "campaign_summary.json").write_text(json.dumps(summary), encoding="utf-8")
        if calls_seen is not None:
            calls_seen.append(1)
        return entries

    return run


def test_launch_spec_accepts_the_declared_production_roster_and_checks_namespaces():
    spec = R.LaunchSpec.from_launch(_launch_payload())
    assert spec.campaign_ids()[0] == "d3c:A0:mlab_cifar10__s71001" and len(spec.campaign_ids()) == 144
    check = R.check_preconditions(spec)
    assert check["verdict"] == "PASS" and check["campaigns"] == 144


def test_launch_spec_refuses_bad_caps_roster_and_pins():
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


def test_open_policy_choices_fail_closed_before_a_campaign_starts():
    per_call = R.LaunchSpec.from_launch(_launch_payload(policy="per_call"))
    with pytest.raises(R.D3CRunnerError, match="per_call"):
        R.check_preconditions(per_call)
    separate = R.LaunchSpec.from_launch(_launch_payload(baseline="separate_shared_setup"))
    with pytest.raises(R.D3CRunnerError, match="separate_shared_setup"):
        R.check_preconditions(separate)


def test_campaign_is_recorded_sealed_and_accepted_by_c7(tmp_path):
    node_dir = _tree(tmp_path / "node")
    start, final = _hex("start"), _hex("final")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    out = tmp_path / "attempt" / "A2"
    record = R.run_campaign(spec, "A2", "mlgym_fmnist", 71013, out,
                            campaign=_fake_campaign(node_dir, start, final))
    assert record["start_config_hash"] == start and record["final_config_hash"] == final
    assert record["summary"]["worker_runs"] == 2 and record["compute"]["worker_seconds"] == 2.0
    assert (out / "campaign.json").is_file() and (out / "run.json").is_file()
    assert (out / "snapshots" / "start.json").is_file() and (out / "snapshots" / "final.json").is_file()
    assert (out / "SHA256SUMS").is_file()
    # The C7 contract accepts exactly what C5 wrote.
    account = O._account_campaign(record, "counted_in_w")
    assert account["executes"] == 1 and account["keeps"] == 1
    with pytest.raises(R.RunnerStop, match="never resume"):
        R.run_campaign(spec, "A2", "mlgym_fmnist", 71013, out,
                       campaign=_fake_campaign(node_dir, start, final))


def test_a0_record_has_no_verify_or_controller_charge(tmp_path):
    node_dir = _tree(tmp_path / "node")
    start, final = _hex("start"), _hex("final")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    record = R.run_campaign(spec, "A0", "mlgym_fmnist", 71013, tmp_path / "a0",
                            campaign=_fake_campaign(node_dir, start, final))
    assert record["verify_seed_policy"] == "none" and record["verify_seeds"] is None
    assert record["compute"]["controller_seconds"] == 0
    O._account_campaign(record, "counted_in_w")


def test_failed_campaign_preserves_a_stop_scene(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())

    def broken(*, runs_root, record_gate):
        runs_root.mkdir(parents=True, exist_ok=True)
        raise RuntimeError("worker lost")

    out = tmp_path / "broken"
    with pytest.raises(R.RunnerStop, match="worker lost"):
        R.run_campaign(spec, "A2", "mlgym_fmnist", 71013, out, campaign=broken)
    assert json.loads((out / "STOP.json").read_text())["error"].startswith("RuntimeError")
    assert (out / "SHA256SUMS").is_file()


class _FakeHarness:
    def __init__(self, node_dir: Path, start: str, final: str):
        self.node_dir = node_dir
        self.start = start
        self.final = final
        self.calls: list[dict] = []

    def run_v2_diff_campaign(self, node_spec, node_dir, runs_root, manager, limits, budget, **kwargs):
        self.calls.append({"budget": budget, **kwargs})
        runs_root.mkdir(parents=True, exist_ok=True)
        _write_run(runs_root, self.node_dir, "s000_baseline", self.start, kwargs["record_gate"])
        _write_run(runs_root, self.node_dir, "s001", self.final, kwargs["record_gate"])
        entries, summary = _ledger(self.start, self.final)
        (runs_root / "campaign_ledger.jsonl").write_text(
            "".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries), encoding="utf-8")
        (runs_root / "campaign_summary.json").write_text(json.dumps(summary), encoding="utf-8")
        return entries


def test_harness_adapter_passes_c1_c2_c3_contract_and_a0_switch(tmp_path):
    node_dir = _tree(tmp_path / "node")
    start, final = _hex("start"), _hex("final")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    harness = _FakeHarness(node_dir, start, final)
    adapter = R.HarnessCampaign(harness=harness, launch=spec, node_spec="spec", node_dir=node_dir,
                                manager="manager", limits="limits",
                                controllers={"A2": "controller"}, keep_rules={"A2": "keep"},
                                unisolated_reason="synthetic")
    R.run_campaign(spec, "A0", "mlgym_fmnist", 71013, tmp_path / "h0",
                   campaign=adapter.campaign("A0", "mlgym_fmnist", 71013))
    a0 = harness.calls[-1]
    assert a0["controller"] is None and a0["keep_rule"] is None and a0["execute_duplicates"] is True
    assert a0["worker_run_cap"] == 20 and a0["llm_call_cap"] == 80 and a0["verify_seeds"] is None
    R.run_campaign(spec, "A2", "mlgym_fmnist", 71013, tmp_path / "h2",
                   campaign=adapter.campaign("A2", "mlgym_fmnist", 71013))
    a2 = harness.calls[-1]
    assert a2["controller"] == "controller" and a2["keep_rule"] == "keep"
    assert a2["execute_duplicates"] is False and a2["verify_seeds"] == spec.verify_seeds(71013, 3)
    with pytest.raises(R.RunnerStop, match="per_call"):
        per_call = R.LaunchSpec.from_launch(_launch_payload(policy="per_call"))
        R.HarnessCampaign(harness=harness, launch=per_call, node_spec="spec", node_dir=node_dir,
                          manager="manager", limits="limits", controllers={"A2": "controller"},
                          keep_rules={"A2": "keep"}, unisolated_reason="synthetic").campaign(
            "A2", "mlgym_fmnist", 71013)


def test_smoke_launch_runs_eight_campaigns_and_seals_the_root(tmp_path):
    node_dir = _tree(tmp_path / "node")
    start, final = _hex("start"), _hex("final")
    spec = R.LaunchSpec.from_launch(_launch_payload(stage=R.SMOKE_STAGE))
    assert len(spec.campaign_ids()) == 8

    def factory(arm, node, seed):
        return _fake_campaign(node_dir, start, final)

    root = tmp_path / "smoke"
    launch = R.run_launch(spec, root, factory=factory)
    assert len(launch["campaigns"]) == 8 and (root / "launch.json").is_file()
    assert (root / "SHA256SUMS").is_file()
    assert len(list(root.glob("*/*/*/campaign.json"))) == 8


def _worker_card(**overrides):
    value = {"schema": R.WORKER_CARD_SCHEMA, "host": "tasl2", "gpu_uuid": "GPU-11111111-1111-1111-1111-111111111111",
             "memory_total_mib": 24564, "memory_free_mib": 24000,
             "compute_apps": [{"gpu_uuid": "GPU-11111111-1111-1111-1111-111111111111", "pid": 10,
                               "used_memory_mib": 500}],
             "own_pids": [10], "lease_held": True, "timestamp": "2026-12-11T18:00:00Z"}
    value.update(overrides)
    return value


def test_worker_card_admission_checks_lease_memory_and_foreign_processes():
    card = R.WorkerCard.from_mapping(_worker_card())
    record = R.admit_worker_card(card, 16000)
    assert record["verdict"] == "PASS" and record["foreign"]["count"] == 0
    assert R.require_worker_admitted(record) == record
    assert R.admit_worker_card(card, 30000)["verdict"] == "FAIL"
    assert R.admit_worker_card(R.WorkerCard.from_mapping(_worker_card(lease_held=False)), 16000)["verdict"] == "FAIL"
    foreign = R.WorkerCard.from_mapping(_worker_card(
        compute_apps=[{"gpu_uuid": card.gpu_uuid, "pid": 99, "used_memory_mib": 4000}]))
    assert R.admit_worker_card(foreign, 16000)["verdict"] == "FAIL"


def test_run_campaign_refuses_a_failed_worker_admission_before_creating_the_scene(tmp_path):
    node_dir = _tree(tmp_path / "node")
    spec = R.LaunchSpec.from_launch(_launch_payload())
    failed = R.admit_worker_card(R.WorkerCard.from_mapping(_worker_card(memory_free_mib=10)), 16000)
    out = tmp_path / "not_created"
    with pytest.raises(R.RunnerStop, match="not admitted"):
        R.run_campaign(spec, "A2", "mlgym_fmnist", 71013, out,
                       campaign=_fake_campaign(node_dir, _hex("start"), _hex("final")),
                       worker_admission=failed)
    assert not out.exists()
