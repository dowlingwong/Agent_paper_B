"""D.3c C7 outcome/accounting/analysis tests. Synthetic only; no label or evaluation data."""
from __future__ import annotations

import copy
import hashlib
import json
import sys

import numpy as np
import pytest

from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O


def _h(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _compute(arm="A5", *, separate=False):
    return {"worker_seconds": 12.0, "baseline_worker_seconds": 0.0 if separate else 1.0,
            "proposer_gpu_seconds": 4.0, "sidecar_gpu_seconds": 2.0 if arm == "A5" else 0.0,
            "controller_seconds": 0.0 if arm == "A0" else 0.5, "wall_seconds": 20.0}


def _verify(step, instance_seed, declared_seeds=None):
    seeds = list(declared_seeds) if declared_seeds is not None else [
        N.verify_seed(instance_seed, step, 0), N.verify_seed(instance_seed, step, 1)]
    planned, runs, pairs = [], [], []
    for pair_index, seed in enumerate(seeds, start=1):
        records = {}
        for role, suffix in (("candidate", "c"), ("incumbent", "i")):
            run_id = f"s{step:03d}_verify_{suffix}{pair_index}"
            planned.append({"run_id": run_id, "pair_index": pair_index, "seed": seed, "role": role})
            record = {"run_id": run_id, "executed": True, "charged_worker_run": True,
                      "verify_role": role, "verify_pair": pair_index, "verify_seed": seed,
                      "seeds": {"train": seed, "split": seed},
                      "outcome": {"kind": "ok", "value": 0.6 if role == "candidate" else 0.5}}
            runs.append(record)
            records[role] = record
        pairs.append({"seed": seed, "candidate": records["candidate"], "incumbent": records["incumbent"],
                      "candidate_value": 0.6, "incumbent_value": 0.5, "delta": 0.6 - 0.5})
    return {"schema": O.VERIFY_SCHEMA, "r": 2, "seeds": seeds, "planned_runs": planned,
            "runs": runs, "pairs": pairs, "charged_worker_runs": 4, "complete": True}


def _campaign(arm, node, seed, *, policy="counted_in_w", baseline=1, executes=9, skips=69,
              verifies=1, invalid=1, keeps=3, unfundable=False, gpu="NVIDIA RTX 4090",
              metric_direction="maximize", controller_calls=1, failed=0,
              verify_seed_policy="per_call", verify_seeds=None, verify_call_index=None):
    if policy == "separate_shared_setup":
        baseline = 0
    if arm == "A0":
        controller_calls = 0
        verify_seed_policy, verify_seeds, verify_call_index = "none", None, None
    if verify_seed_policy == "fixed_pair":
        verify_call_index = 1 if verify_call_index is None else verify_call_index
        if verify_seeds is None:
            verify_seeds = [N.verify_seed(seed, verify_call_index, 0), N.verify_seed(seed, verify_call_index, 1)]
    calls = executes + skips + invalid + int(unfundable) + failed
    start = _h(f"start:{node}:{seed}")
    effective_keeps = min(keeps, executes)
    final = _h(f"executed:{arm}:{node}:{seed}:{effective_keeps}") if effective_keeps else start
    entries = []
    if policy == "counted_in_w":
        entries.append({"schema": O.LEDGER_SCHEMA, "step": 0, "decision": "baseline",
                        "final_outcome": {"kind": "ok"},
                        "runs": [{"executed": True, "code_state_sha256": start} for _ in range(baseline)]})
    verify_positions = set(range(executes - verifies + 1, executes + 1))
    failed_positions = set(range(executes + skips + invalid + 1, executes + skips + invalid + failed + 1))
    for step in range(1, calls + 1):
        entry = {"schema": O.LEDGER_SCHEMA, "step": step, "runs": []}
        if step <= executes:
            entry["decision"] = "kept" if step <= effective_keeps else "discarded"
            entry["runs"] = [{"executed": True, "code_state_sha256": _h(f"executed:{arm}:{node}:{seed}:{step}")}]
            entry["final_outcome"] = {"kind": "ok"}
            if step in verify_positions:
                entry["verify"] = _verify(step, seed, verify_seeds)
        elif step <= executes + skips:
            entry["decision"] = "skipped"
            offset = step - executes - 1
            if arm != "A0" and offset == 0:
                entry["rule_layer"] = {"rule": "rule_duplicate", "action": "skip"}
            elif arm != "A0" and offset == 1:
                pass  # value skip: no rule-layer record
            else:
                entry["rule_layer"] = {"rule": "rule_noop", "action": "skip"}
        elif step <= executes + skips + invalid:
            entry["decision"] = "invalid_proposal"
        elif step in failed_positions:
            entry["decision"] = "infrastructure_failure_final"
            entry["runs"] = [{"executed": True, "code_state_sha256": _h(f"failed:{arm}:{node}:{seed}:{step}")}]
            entry["final_outcome"] = {"kind": "infrastructure_failure"}
        else:
            entry["decision"] = "no_fundable_candidate"
        entries.append(entry)
    runs = executes + failed + 4 * verifies + (baseline if policy == "counted_in_w" else 0)
    ended = "worker_runs" if runs == O.W else ("no_fundable_candidate" if unfundable else "llm_call_cap")
    llm_calls = calls + controller_calls
    summary = {"schema": O.SUMMARY_SCHEMA, "worker_run_cap": O.W, "worker_runs": runs,
               "worker_runs_remaining": O.W - runs, "llm_call_cap": O.LLM_CALL_CAP, "llm_calls": llm_calls,
               "llm_calls_remaining": O.LLM_CALL_CAP - llm_calls, "proposal_cap": O.LLM_CALL_CAP,
               "proposals": calls, "ended_on": ended, "incumbent": "/synthetic/final", "best": 0.8}
    entries.append({"schema": O.LEDGER_SCHEMA, "step": calls, "decision": "campaign_summary", "summary": summary})
    return {"schema": O.CAMPAIGN_SCHEMA, "arm": arm, "node": node, "instance_seed": seed,
            "gpu_model": gpu, "infra_attempts": 1, "start_config_hash": start, "final_config_hash": final,
            "baseline_worker_runs": baseline, "compute": _compute(arm, separate=policy == "separate_shared_setup"),
            "summary": summary, "ledger": entries, "metric_direction": metric_direction,
            "verify_seed_policy": verify_seed_policy, "verify_seeds": verify_seeds,
            "verify_call_index": verify_call_index}


def _audit(campaign, *, delta=0.01):
    node, seed = campaign["node"], campaign["instance_seed"]
    arm_index = O.ARMS.index(campaign["arm"])
    value = delta * (arm_index + 1) + (seed - O.INSTANCE_BLOCKS[node][0]) * 0.0001 * (arm_index + 1)
    return {"schema": O.AUDIT_SCHEMA, "campaign_id": O.campaign_id(campaign["arm"], node, seed),
            "start_config_hash": campaign["start_config_hash"], "final_config_hash": campaign["final_config_hash"],
            "audit_seeds": [N.audit_seed(seed, k) for k in range(O.AUDIT_K)],
            "start_metrics": [0.5] * O.AUDIT_K, "final_metrics": [0.5 + value] * O.AUDIT_K,
            "worker_seconds": 1.0, "gpu_model": campaign["gpu_model"]}


def _sigma_source():
    return json.dumps({"schema": O.SIGMA_SOURCE_SCHEMA, "values": {node: 0.1 for node in O.NODES}},
                      sort_keys=True).encode()


def _sigma():
    return {"schema": O.SIGMA_SCHEMA, "source_sha256": hashlib.sha256(_sigma_source()).hexdigest(),
            "values": {node: 0.1 for node in O.NODES}}


def _shared_baselines(campaigns):
    rows = {}
    for campaign in campaigns:
        if campaign["arm"] != "A0":
            continue
        node, seed = campaign["node"], campaign["instance_seed"]
        rows[(node, seed)] = {"schema": O.BASELINE_SCHEMA, "node": node, "instance_seed": seed,
                              "instance_id": O.instance_id(node, seed),
                              "config_hash": campaign["start_config_hash"], "metric": 0.5,
                              "worker_runs": 1, "worker_seconds": 1.0, "gpu_model": campaign["gpu_model"]}
    return [rows[(node, seed)] for node in O.NODES
            for seed in range(O.INSTANCE_BLOCKS[node][0], O.INSTANCE_BLOCKS[node][1] + 1)]


def _design(policy="counted_in_w", verify_seed_policy="per_call"):
    campaigns, audits = [], []
    for arm in O.ARMS:
        for node in O.NODES:
            for seed in range(O.INSTANCE_BLOCKS[node][0], O.INSTANCE_BLOCKS[node][1] + 1):
                campaign = _campaign(arm, node, seed, policy=policy, verify_seed_policy=verify_seed_policy,
                                     executes=10 if arm == "A0" else 9, verifies=0 if arm == "A0" else 1)
                campaigns.append(campaign)
                audits.append(_audit(campaign))
    return campaigns, audits


def test_full_design_builds_valid_144_row_table_and_write_once(tmp_path):
    campaigns, audits = _design()
    table = O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=_sigma_source(), baseline_policy="counted_in_w")
    assert len(table["rows"]) == 144 and O.validate_table(table, sigma_source=_sigma_source()) is table
    row = table["rows"][0]
    assert row["arm"] == "A0" and row["worker_runs"] == 11 and row["ended_on"] == "llm_call_cap"
    assert row["audit_seeds"] == list(range(72001, 72011))
    out = O.write_table(table, tmp_path / "table.json", sigma_source=_sigma_source())
    with pytest.raises(FileExistsError):
        O.write_table(table, out, sigma_source=_sigma_source())
    assert O.load_table(out, sigma_source=_sigma_source()) == table


def test_baseline_policy_is_explicit_and_changes_only_the_baseline_charge():
    counted = _campaign("A2", "mlab_cifar10", 71001, policy="counted_in_w")
    separate = _campaign("A2", "mlab_cifar10", 71001, policy="separate_shared_setup")
    row_counted = O.build_row(counted, _audit(counted), "counted_in_w")
    row_separate = O.build_row(separate, _audit(separate), "separate_shared_setup")
    assert row_counted["worker_runs"] == row_separate["worker_runs"] + 1
    assert row_counted["baseline_worker_runs"] == 1 and row_separate["baseline_worker_runs"] == 0
    with pytest.raises(O.D3COutcomeError, match="baseline_policy"):
        O._check_policy("silent")


def test_separate_shared_baseline_is_absent_from_the_campaign_ledger():
    campaign = _campaign("A2", "mlab_cifar10", 71001, policy="separate_shared_setup")
    assert all(entry["step"] != 0 for entry in campaign["ledger"])
    row = O.build_row(campaign, _audit(campaign), "separate_shared_setup")
    assert row["baseline_worker_runs"] == 0 and row["worker_runs"] == 13


def test_full_separate_baseline_table_is_valid_and_analysable():
    campaigns, audits = _design("separate_shared_setup")
    table = O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=_sigma_source(),
                          baseline_policy="separate_shared_setup", shared_baselines=_shared_baselines(campaigns))
    assert table["rows"][36]["worker_runs"] == 13
    report = O.analyse(table, bootstrap_seed=123, boot=1000, sigma_source=_sigma_source())
    assert report["baseline_policy"] == "separate_shared_setup"
    assert report["shared_baseline_charges"]["campaigns"] == 36
    assert report["shared_baseline_charges"]["worker_runs"] == 36


def test_zero_run_campaign_has_zero_y_and_no_audit():
    campaign = _campaign("A0", "mlab_cifar10", 71001, policy="separate_shared_setup", baseline=0,
                         executes=0, skips=80, verifies=0, invalid=0, keeps=0, controller_calls=0)
    row = O.build_row(campaign, None, "separate_shared_setup")
    assert row["worker_runs"] == row["y_raw"] == row["audit_worker_seconds"] == 0
    assert row["ended_on"] == "llm_call_cap"


def test_counted_policy_refuses_an_unexecuted_baseline():
    campaign = _campaign("A2", "mlab_cifar10", 71001, baseline=0, executes=0, skips=80,
                         verifies=0, invalid=0, keeps=0, controller_calls=0)
    with pytest.raises(O.D3COutcomeError, match="requires an executed baseline"):
        O.build_row(campaign, None, "counted_in_w")


def test_identical_start_and_final_config_must_have_zero_y():
    campaign = _campaign("A2", "mlab_cifar10", 71001, executes=0, skips=80, verifies=0,
                         invalid=0, keeps=0, controller_calls=0)
    with pytest.raises(O.D3COutcomeError, match="zero Y"):
        O.build_row(campaign, _audit(campaign), "counted_in_w")


def test_controller_calls_are_charged_without_changing_proposal_count():
    campaign = _campaign("A2", "mlab_cifar10", 71001, executes=8, skips=69, invalid=1, controller_calls=2)
    row = O.build_row(campaign, _audit(campaign), "counted_in_w")
    assert row["proposals"] == 78 and row["llm_calls"] == 80


def test_failed_proposal_is_counted_and_can_finish_a_complete_campaign():
    campaign = _campaign("A2", "mlab_cifar10", 71001, executes=9, skips=69, invalid=0,
                         failed=1, controller_calls=1)
    row = O.build_row(campaign, _audit(campaign), "counted_in_w")
    assert row["failed_proposals"] == 1 and row["llm_calls"] == 80


def test_metric_direction_must_match_the_pinned_node_spec():
    campaign = _campaign("A2", "mlab_cifar10", 71001, metric_direction="minimize")
    with pytest.raises(O.D3COutcomeError, match="pinned node specification"):
        O.build_row(campaign, _audit(campaign), "counted_in_w")


def test_start_and_final_hashes_are_bound_to_ledger_states():
    campaign = _campaign("A2", "mlab_cifar10", 71001)
    bad = copy.deepcopy(campaign)
    bad["start_config_hash"] = _h("wrong-start")
    with pytest.raises(O.D3COutcomeError, match="baseline ledger state"):
        O.build_row(bad, _audit(bad), "counted_in_w")
    bad = copy.deepcopy(campaign)
    bad["final_config_hash"] = _h("wrong-final")
    with pytest.raises(O.D3COutcomeError, match="last kept ledger state"):
        O.build_row(bad, _audit(bad), "counted_in_w")


def test_shared_baseline_receipts_bind_once_per_instance():
    campaigns, audits = _design("separate_shared_setup")
    baselines = _shared_baselines(campaigns)
    table = O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=_sigma_source(),
                          baseline_policy="separate_shared_setup", shared_baselines=baselines)
    assert len(table["shared_baselines"]) == 36
    with pytest.raises(O.D3COutcomeError, match="exactly one ordered baseline"):
        O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=_sigma_source(),
                      baseline_policy="separate_shared_setup", shared_baselines=baselines[:-1])
    bad = copy.deepcopy(baselines)
    bad[0]["config_hash"] = _h("wrong-baseline")
    with pytest.raises(O.D3COutcomeError, match="shared baseline receipt does not bind"):
        O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=_sigma_source(),
                      baseline_policy="separate_shared_setup", shared_baselines=bad)
    campaign = _campaign("A2", "mlab_cifar10", 71001, policy="separate_shared_setup")
    campaign["baseline_worker_runs"] = 1
    with pytest.raises(O.D3COutcomeError, match="must not carry baseline charges"):
        O.build_row(campaign, _audit(campaign), "separate_shared_setup")


def test_sigma_source_bytes_and_values_are_pinned():
    campaigns, audits = _design()
    with pytest.raises(O.D3COutcomeError, match="source bytes differ"):
        O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=b"wrong",
                      baseline_policy="counted_in_w")
    sigma = _sigma()
    sigma["values"]["mlab_cifar10"] = 0.2
    with pytest.raises(O.D3COutcomeError, match="source values differ"):
        O.build_table(campaigns, audits, sigma_node=sigma, sigma_source=_sigma_source(),
                      baseline_policy="counted_in_w")


def test_fixed_pair_verify_policy_is_explicit_and_bound():
    campaign = _campaign("A2", "mlab_cifar10", 71001, verify_seed_policy="fixed_pair",
                         verify_seeds=[N.verify_seed(71001, 1, 0), N.verify_seed(71001, 1, 1)],
                         verify_call_index=1)
    row = O.build_row(campaign, _audit(campaign), "counted_in_w")
    assert row["verifies"] == 1
    bad = copy.deepcopy(campaign)
    bad["ledger"][9]["verify"]["seeds"] = [203, 204]
    with pytest.raises(O.D3COutcomeError, match="fixed pair"):
        O.build_row(bad, _audit(bad), "counted_in_w")
    bad = copy.deepcopy(campaign)
    bad["verify_seeds"] = [79001, 79002]
    with pytest.raises(O.D3COutcomeError, match="namespace"):
        O.build_row(bad, _audit(bad), "counted_in_w")


def test_full_fixed_pair_table_includes_verify_less_a0():
    campaigns, audits = _design(verify_seed_policy="fixed_pair")
    table = O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=_sigma_source(),
                          baseline_policy="counted_in_w")
    assert table["verify_seed_policy"] == "fixed_pair" and len(table["fixed_verify_pairs"]) == 36
    assert table["rows"][0]["arm"] == "A0" and table["rows"][0]["verify_seed_policy"] == "none"
    assert table["rows"][36]["verify_seed_policy"] == "fixed_pair"


def test_verify_cannot_attach_to_a_terminal_proposal():
    campaign = _campaign("A2", "mlab_cifar10", 71001)
    bad = copy.deepcopy(campaign)
    _make_last_proposal_executed_terminal(bad, "no_fundable_candidate")
    bad["ledger"][-2]["verify"] = bad["ledger"][9].pop("verify")
    with pytest.raises(O.D3COutcomeError, match="non-terminal"):
        O.build_row(bad, _audit(bad), "counted_in_w")


def test_verify_schema_and_pair_bindings_are_checked():
    campaign = _campaign("A2", "mlab_cifar10", 71001)
    bad = copy.deepcopy(campaign)
    bad["ledger"][9]["verify"]["planned_runs"][0]["pair_index"] = 2
    with pytest.raises(O.D3COutcomeError, match="planned runs do not bind"):
        O.build_row(bad, _audit(bad), "counted_in_w")
    bad = copy.deepcopy(campaign)
    bad["ledger"][9]["verify"]["seeds"][0] = 999
    with pytest.raises(O.D3COutcomeError, match="namespace"):
        O.build_row(bad, _audit(bad), "counted_in_w")
    bad = copy.deepcopy(campaign)
    bad["ledger"][9]["verify"]["pairs"][0]["candidate_value"] = 0.7
    with pytest.raises(O.D3COutcomeError, match="value does not match"):
        O.build_row(bad, _audit(bad), "counted_in_w")


def test_write_analysis_refuses_nested_confirmatory_keys(tmp_path):
    campaigns, audits = _design()
    table = O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=_sigma_source(),
                          baseline_policy="counted_in_w")
    report = O.analyse(table, bootstrap_seed=123, boot=1000, sigma_source=_sigma_source())
    report["per_node"]["mlab_cifar10"]["contrasts"]["A2-A0"]["p_holm"] = 0.5
    with pytest.raises(O.D3COutcomeError, match="confirmatory verdict"):
        O.write_analysis(report, tmp_path / "bad.json")
    report = O.analyse(table, bootstrap_seed=123, boot=1000, sigma_source=_sigma_source())
    report["per_node"]["mlab_cifar10"]["contrasts"]["A2-A0"]["p_value"] = 0.5
    with pytest.raises(O.D3COutcomeError, match="confirmatory verdict"):
        O.write_analysis(report, tmp_path / "bad.json")
    report = O.analyse(table, bootstrap_seed=123, boot=1000, sigma_source=_sigma_source())
    report["per_node"]["mlab_cifar10"]["contrasts"]["A2-A0"]["ci95_bootstrap"] = [1.0]
    with pytest.raises(O.D3COutcomeError, match="contrast is malformed"):
        O.write_analysis(report, tmp_path / "bad.json")


def test_identical_config_rejects_per_seed_cancellation():
    campaign = _campaign("A2", "mlab_cifar10", 71001, executes=0, skips=80, verifies=0,
                         invalid=0, keeps=0, controller_calls=0)
    audit = _audit(campaign)
    audit["final_metrics"] = [0.6 if index % 2 == 0 else 0.4 for index in range(O.AUDIT_K)]
    with pytest.raises(O.D3COutcomeError, match="every seed"):
        O.build_row(campaign, audit, "counted_in_w")


def _make_last_proposal_executed_terminal(campaign, decision):
    last = campaign["ledger"][-2]
    last["decision"] = decision
    last.pop("rule_layer", None)
    last["runs"] = [{"executed": True, "code_state_sha256": _h(f"terminal:{decision}:{last['step']}")}]
    last["final_outcome"] = {"kind": "ok"}
    campaign["summary"]["worker_runs"] += 1
    campaign["summary"]["worker_runs_remaining"] -= 1
    campaign["summary"]["ended_on"] = decision
    return campaign


def test_executed_terminal_decisions_are_counted_once():
    campaign = _campaign("A2", "mlab_cifar10", 71001, executes=1, skips=3, verifies=0,
                         invalid=0, keeps=1, unfundable=True, controller_calls=0)
    _make_last_proposal_executed_terminal(campaign, "no_fundable_candidate")
    row = O.build_row(campaign, _audit(campaign), "counted_in_w")
    assert row["ended_on"] == "no_fundable_candidate" and row["terminal_no_run"] == 0
    assert row["unfundable"] == 1 and row["executes"] == 2 and row["skips"] == 3

    campaign = _campaign("A2", "mlab_cifar10", 71001)
    _make_last_proposal_executed_terminal(campaign, "llm_call_cap")
    row = O.build_row(campaign, _audit(campaign), "counted_in_w")
    assert row["ended_on"] == "llm_call_cap" and row["terminal_no_run"] == 0

    campaign = _campaign("A2", "mlab_cifar10", 71001, executes=18, skips=61, verifies=0,
                         invalid=0, keeps=3, controller_calls=1)
    _make_last_proposal_executed_terminal(campaign, "worker_runs")
    row = O.build_row(campaign, _audit(campaign), "counted_in_w")
    assert row["ended_on"] == "worker_runs" and row["worker_runs"] == 20 and row["terminal_no_run"] == 0


def test_no_run_unfundable_terminal_is_refused():
    campaign = _campaign("A5", "mlgym_fmnist", 71013, executes=1, skips=3, verifies=0,
                         invalid=0, keeps=1, unfundable=True)
    with pytest.raises(O.D3COutcomeError, match="non-executed proposal"):
        O.build_row(campaign, _audit(campaign), "counted_in_w")


@pytest.mark.parametrize("mutate,match", [
    (lambda c: c["summary"].update(worker_run_cap=19), "caps differ"),
    (lambda c: c.update(baseline_worker_runs=2), "baseline worker-run"),
    (lambda c: c["ledger"].pop(), "one baseline and one exact final summary"),
    (lambda c: c["ledger"][2].update(step=1), "steps are not exactly"),
    (lambda c: c["ledger"][9]["verify"].update(charged_worker_runs=3), "malformed or incomplete"),
    (lambda c: c["summary"].update(ended_on="worker_runs"), "ended_on differs"),
])
def test_campaign_refusals(mutate, match):
    campaign = _campaign("A2", "mlab_cifar10", 71001)
    mutate(campaign)
    with pytest.raises(O.D3COutcomeError, match=match):
        O.build_row(campaign, _audit(campaign), "counted_in_w")


def test_outcome_kind_and_config_hash_are_bound_to_run_records():
    campaign = _campaign("A2", "mlab_cifar10", 71001)
    bad = copy.deepcopy(campaign)
    bad["ledger"][0]["final_outcome"]["code_state_sha256"] = bad["start_config_hash"]
    with pytest.raises(O.D3COutcomeError, match="outside the run record"):
        O.build_row(bad, _audit(bad), "counted_in_w")
    bad = copy.deepcopy(campaign)
    bad["ledger"][1]["final_outcome"]["kind"] = "divergent"
    with pytest.raises(O.D3COutcomeError, match="incompatible"):
        O.build_row(bad, _audit(bad), "counted_in_w")
    bad = copy.deepcopy(campaign)
    bad["ledger"][0]["final_outcome"]["kind"] = "divergent"
    with pytest.raises(O.D3COutcomeError, match="incompatible"):
        O.build_row(bad, _audit(bad), "counted_in_w")
    failed = _campaign("A2", "mlab_cifar10", 71001, executes=9, skips=69, invalid=0,
                       failed=1, controller_calls=1)
    failed["ledger"][-2]["final_outcome"]["kind"] = "ok"
    with pytest.raises(O.D3COutcomeError, match="incompatible"):
        O.build_row(failed, _audit(failed), "counted_in_w")


def test_proposal_decisions_are_strictly_partitioned():
    campaign = _campaign("A2", "mlab_cifar10", 71001)
    bad = copy.deepcopy(campaign)
    bad["ledger"][10]["runs"] = [{"executed": True}]
    bad["ledger"][10]["final_outcome"] = {"kind": "ok"}
    with pytest.raises(O.D3COutcomeError, match="incompatible"):
        O.build_row(bad, _audit(bad), "counted_in_w")
    bad = copy.deepcopy(campaign)
    bad["ledger"][10]["decision"] = "unknown_no_run"
    with pytest.raises(O.D3COutcomeError, match="non-executed proposal"):
        O.build_row(bad, _audit(bad), "counted_in_w")
    bad = copy.deepcopy(campaign)
    bad["ledger"][9]["final_outcome"]["kind"] = "divergent"
    with pytest.raises(O.D3COutcomeError, match="incompatible"):
        O.build_row(bad, _audit(bad), "counted_in_w")


def test_final_summary_must_be_last_and_baseline_first():
    campaign = _campaign("A2", "mlab_cifar10", 71001)
    campaign["ledger"][1], campaign["ledger"][-1] = campaign["ledger"][-1], campaign["ledger"][1]
    with pytest.raises(O.D3COutcomeError, match="one baseline and one exact final summary"):
        O.build_row(campaign, _audit(campaign), "counted_in_w")


def test_below_both_caps_and_over_budget_refuse():
    campaign = _campaign("A2", "mlab_cifar10", 71001, executes=1, skips=3, verifies=0, invalid=1)
    with pytest.raises(O.D3COutcomeError, match="has not ended"):
        O.build_row(campaign, _audit(campaign), "counted_in_w")
    with pytest.raises(O.D3COutcomeError, match="over W"):
        O._check_ended_on({"campaign_id": "synthetic", "worker_runs": 21, "llm_calls": 0,
                           "ended_on": "worker_runs", "arm": "A0"})


@pytest.mark.parametrize("mutate,match", [
    (lambda a: a.update(audit_seeds=[1] * 10), "seeds differ"),
    (lambda a: a["final_metrics"].__setitem__(0, float("nan")), "finite"),
    (lambda a: a.update(start_config_hash="b" * 64), "configuration/GPU"),
    (lambda a: a.update(worker_seconds=-1), "worker_seconds/GPU"),
    (lambda a: a.update(gpu_model="NVIDIA H200"), "configuration/GPU"),
    (lambda a: a.update(campaign_id="d3c:A0:mlab_cifar10__s71002"), "another campaign"),
])
def test_audit_refusals(mutate, match):
    campaign = _campaign("A2", "mlab_cifar10", 71001)
    audit = _audit(campaign)
    mutate(audit)
    with pytest.raises(O.D3COutcomeError, match=match):
        O.build_row(campaign, audit, "counted_in_w")


def test_duplicate_orphan_missing_and_off_roster_tables_refuse():
    campaigns, audits = _design()
    with pytest.raises(O.D3COutcomeError, match="duplicate campaign"):
        O.build_table(campaigns + [campaigns[0]], audits, sigma_node=_sigma(), sigma_source=_sigma_source(), baseline_policy="counted_in_w")
    with pytest.raises(O.D3COutcomeError, match="no campaign input"):
        O.build_table(campaigns[:-1], audits, sigma_node=_sigma(), sigma_source=_sigma_source(), baseline_policy="counted_in_w")
    with pytest.raises(O.D3COutcomeError, match="exactly 144"):
        O.build_table(campaigns[:-1], audits[:-1], sigma_node=_sigma(), sigma_source=_sigma_source(), baseline_policy="counted_in_w")
    table = O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=_sigma_source(), baseline_policy="counted_in_w")
    table["rows"][0]["instance_seed"] = 79001
    with pytest.raises(O.D3COutcomeError, match="off-roster"):
        O.validate_table(table, sigma_source=_sigma_source())


def test_loaded_table_refuses_accounting_and_gpu_tampering():
    campaigns, audits = _design()
    table = O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=_sigma_source(), baseline_policy="counted_in_w")
    bad = copy.deepcopy(table)
    bad["rows"][0]["worker_runs"] += 1
    with pytest.raises(O.D3COutcomeError, match="baseline policy"):
        O.validate_table(bad, sigma_source=_sigma_source())
    bad = copy.deepcopy(table)
    bad["rows"][1]["gpu_model"] = "NVIDIA H200"
    with pytest.raises(O.D3COutcomeError, match="share one GPU model"):
        O.validate_table(bad, sigma_source=_sigma_source())
    bad = copy.deepcopy(table)
    bad["rows"][0]["instance_id"] = "mlab_cifar10__s71002"
    with pytest.raises(O.D3COutcomeError, match="identity is invalid"):
        O.validate_table(bad, sigma_source=_sigma_source())
    bad = copy.deepcopy(table)
    bad["rows"][0]["sidecar_gpu_seconds"] = 1.0
    with pytest.raises(O.D3COutcomeError, match="only A5"):
        O.validate_table(bad, sigma_source=_sigma_source())
    bad = copy.deepcopy(table)
    bad["rows"][36]["duplicates_executed"] = 1
    with pytest.raises(O.D3COutcomeError, match="controlled D.3c arms"):
        O.validate_table(bad, sigma_source=_sigma_source())


def test_analysis_is_descriptive_paired_deterministic_and_complete():
    campaigns, audits = _design()
    table = O.build_table(campaigns, audits, sigma_node=_sigma(), sigma_source=_sigma_source(), baseline_policy="counted_in_w")
    report = O.analyse(table, bootstrap_seed=123, boot=1000, sigma_source=_sigma_source())
    assert report["schema"] == O.ANALYSIS_SCHEMA and report["baseline_policy"] == "counted_in_w"
    assert "verdict" not in report and "p_holm" not in report
    node = "mlab_cifar10"
    diffs = []
    for seed in range(71001, 71013):
        a2 = next(row for row in table["rows"] if row["arm"] == "A2" and row["node"] == node and
                  row["instance_seed"] == seed)
        a0 = next(row for row in table["rows"] if row["arm"] == "A0" and row["node"] == node and
                  row["instance_seed"] == seed)
        diffs.append((a2["y_raw"] - a0["y_raw"]) / 0.1)
    cell = report["per_node"][node]["contrasts"]["A2-A0"]
    assert cell["estimate"] == pytest.approx(float(np.mean(diffs)))
    assert cell["n"] == 12 and len(cell["ci95_bootstrap"]) == 2
    assert all(key not in cell for key in ("p_two_sided", "p_holm", "reject_holm", "t"))
    assert report["coverage"][node]["complete_pairs"]["A2-A0"] == 12
    assert report == O.analyse(table, bootstrap_seed=123, boot=1000, sigma_source=_sigma_source())
    assert report["per_node"][node]["contrasts"]["A2-A0"]["ci95_bootstrap"] != \
        O.analyse(table, bootstrap_seed=124, boot=1000, sigma_source=_sigma_source())["per_node"][node]["contrasts"]["A2-A0"]["ci95_bootstrap"]
    assert report["charges"]["A0"]["baseline_worker_seconds"] == 36.0


def test_cli_build_and_analyse_round_trip(tmp_path):
    campaigns, audits = _design()
    campaigns_path = tmp_path / "campaigns.json"
    audits_path = tmp_path / "y_audits.jsonl"
    sigma_path = tmp_path / "sigma.json"
    sigma_source_path = tmp_path / "sigma_source.json"
    table_path = tmp_path / "table.json"
    analysis_path = tmp_path / "analysis.json"
    campaigns_path.write_text(json.dumps({"schema": O.CAMPAIGNS_SCHEMA, "campaigns": campaigns}))
    audits_path.write_text("".join(json.dumps(row) + "\n" for row in audits))
    sigma_path.write_text(json.dumps(_sigma()))
    sigma_source_path.write_bytes(_sigma_source())
    argv = ["build", "--campaigns", str(campaigns_path), "--audits", str(audits_path),
            "--sigma-node", str(sigma_path), "--sigma-source", str(sigma_source_path),
            "--baseline-policy", "counted_in_w", "--out", str(table_path)]
    assert O.main(argv) == 0
    assert O.main(argv) == 2
    assert O.main(["analyse", "--table", str(table_path), "--sigma-source", str(sigma_source_path),
                   "--bootstrap-seed", "123", "--boot", "1000", "--out", str(analysis_path)]) == 0
    assert json.loads(analysis_path.read_text())["stage"] == O.STAGE


def test_path_guard_refuses_label_eval_split_and_sealed_names(tmp_path):
    for name in ("labels.json", "evaluation.json", "split.json", "r1_sealed.json"):
        with pytest.raises(O.D3COutcomeError):
            O._safe_path(tmp_path / name)


def test_accepted_harness_fixture_accounting_matches_c7(tmp_path):
    fixture = pytest.importorskip("test_d3c_fixed_smoke_fixture")
    expected = fixture.EXPECTED
    entries, summary = fixture.run_fixture(tmp_path, "a0", execute_duplicates=True)
    # C7 binds campaign metadata to the actual harness ledger state.  The
    # normalized Python code-state hash is interpreter-specific (ast.dump),
    # so the fixture test pins its per-version goldens while this accounting
    # test uses the records produced by the same pinned harness run.
    normalized = fixture.NORMALIZED_STATES_BY_PYTHON[sys.version_info[:2]]
    start_config_hash = entries[0]["runs"][0]["code_state_sha256"]
    final_config_hash = next(entry["runs"][0]["code_state_sha256"] for entry in reversed(entries)
                             if entry["decision"] == "kept")
    assert start_config_hash == normalized["start"]
    assert final_config_hash == normalized["lr_0_2"]
    campaign = {"schema": O.CAMPAIGN_SCHEMA, "arm": "A0", "node": "mlgym_fmnist", "instance_seed": 71013,
                "gpu_model": "NVIDIA RTX 4090", "infra_attempts": 1,
                "start_config_hash": start_config_hash,
                "final_config_hash": final_config_hash,
                "baseline_worker_runs": 1, "compute": _compute("A0"), "summary": summary, "ledger": entries,
                "metric_direction": "maximize", "verify_seed_policy": "none", "verify_seeds": None,
                "verify_call_index": None}
    account = O._account_campaign(campaign, "counted_in_w", production=False)
    assert (account["worker_runs"], account["executes"], account["skips"], account["verifies"]) == (3, 2, 1, 0)

    controlled_root = tmp_path / "controlled"
    controlled_root.mkdir()
    entries, summary = fixture.run_fixture(controlled_root, "controlled",
                                           controller=fixture.FixtureController(), keep_rule=fixture.FixtureKeepRule())
    assert entries[0]["runs"][0]["code_state_sha256"] == start_config_hash
    controlled_final_hash = next(entry["runs"][0]["code_state_sha256"] for entry in reversed(entries)
                                 if entry["decision"] == "kept")
    assert controlled_final_hash == normalized["lr_0_3"]
    campaign.update(arm="A2", final_config_hash=controlled_final_hash,
                    summary=summary, ledger=entries, verify_seed_policy="per_call",
                    verify_seeds=None, verify_call_index=None)
    account = O._account_campaign(campaign, "counted_in_w", production=False)
    assert (account["worker_runs"], account["executes"], account["skips"], account["verifies"]) == (6, 1, 2, 1)
