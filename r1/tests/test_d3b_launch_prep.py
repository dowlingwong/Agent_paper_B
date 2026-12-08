"""Label-free D.3b launch checks and frozen-analysis exercises."""
import json

import pytest

from r1.c3 import d3_analysis as analysis
from r1.c3.d3 import assemble, summary
from r1.c3.d3.campaign_chunk import sha256sums
from test_d3_analysis import synthetic_table


def usage(prompt=19, completion=4):
    return {"event_type": "llm_call", "payload": {"prompt_tokens": prompt, "completion_tokens": completion}}


def test_pinned_harness_events_include_revision_usage(tmp_path):
    from r1.harness import import_harness

    import_harness()
    from autoresearch.control_plane.campaign import _emit_llm_call
    from autoresearch.manager.base import ManagerProposal
    from autoresearch.memory.event_store import CampaignEventStore

    path = tmp_path / "events.jsonl"
    for token_count in (19, 21):
        proposal = ManagerProposal(
            manager_mode="langgraph_manager",
            proposal_summary="synthetic",
            proposal_rationale="synthetic",
            target_files=(),
            objective="synthetic",
            extra={"llm_call": usage(token_count)["payload"]},
        )
        _emit_llm_call(CampaignEventStore(path), campaign_id="c", trial_id="same-trial", proposal=proposal)
    events = [json.loads(line) for line in path.read_text().splitlines()]
    assert summary.manager_token_counts(events, 2) == (40, 8)


@pytest.mark.parametrize(
    ("events", "calls", "message"),
    [
        ([usage()], 2, "1 manager usage events for 2"),
        ([usage(), usage()], 1, "2 manager usage events for 1"),
        ([usage(prompt=None)], 1, "prompt_tokens"),
        ([usage(prompt=0)], 1, "prompt_tokens"),
        ([usage(completion=0)], 1, "completion_tokens"),
        ([usage(completion=True)], 1, "completion_tokens"),
        ([usage(completion=-1)], 1, "completion_tokens"),
        ([usage(completion="4")], 1, "completion_tokens"),
        ([{"event_type": "llm_call", "payload": {"completion_tokens": 2}}], 1, "prompt_tokens"),
    ],
)
def test_missing_or_invalid_charged_manager_usage_stops(events, calls, message):
    with pytest.raises(summary.SummaryStop, match=message):
        summary.manager_token_counts(events, calls)


def test_manager_usage_ignores_sidecar():
    sidecar = {"event_type": "control_decision", "payload": {"completion_tokens": 77}}
    assert summary.manager_token_counts([usage(), sidecar], 1) == (19, 4)
    assert summary.manager_token_counts([sidecar], 0) == (0, 0)


def test_stage_b_checks_sealed_call_streams_and_sidecar_time(tmp_path):
    for arm in ("A3", "A5"):
        chunk = tmp_path / arm
        campaign = chunk / "campaigns" / "digits_mlp__s6201"
        campaign.mkdir(parents=True)
        meta = {"arm": arm, "node": "digits_mlp", "repetition": 0, "status": "complete"}
        (chunk / "chunk.json").write_text(json.dumps({**meta, "stage": "b", "instances": [campaign.name]}))
        record = {**meta, "instance_seed": 6201, "llm_calls": 1,
                  "llm_tokens_prompt": 19, "llm_tokens_completion": 4}
        (campaign / "summary.json").write_text(json.dumps(record))
        stream = [usage()]
        if arm == "A5":
            stream += [
                {"event_type": "control_decision", "payload": {"detail": {"sidecar_compute_s": 0.125}}},
                {"event_type": "control_decision", "payload": {"detail": {"keep_prior_origin": "e1_forecast"}}},
            ]
        (campaign / "events.jsonl").write_text(
            "".join(json.dumps({"campaign_id": campaign.name, **event}) + "\n" for event in stream))
        sha256sums(chunk)
    verdict = assemble.check_stage_b_fallbacks([tmp_path / "A3", tmp_path / "A5"], require_manager_usage=True)
    assert (verdict["forecasts"], verdict["sidecar_reported_compute_seconds"]) == (1, 0.125)
    a3 = tmp_path / "A3"
    a3_summary, = (a3 / "campaigns").glob("*/summary.json")
    record = json.loads(a3_summary.read_text())
    a3_summary.write_text(json.dumps({**record, "llm_tokens_completion": 0}))
    sha256sums(a3)
    with pytest.raises(assemble.AssembleStop, match="token totals disagree"):
        assemble.check_stage_b_fallbacks([a3], require_manager_usage=True)


def test_frozen_analysis_reproduces_d3a_and_reports_paired_d3b():
    d3a = synthetic_table(seed=8)
    d3b = synthetic_table(stage="D.3b", seed=9)
    effects = {"A0": 0.0, "A2": 1.0, "A3": 2.0, "A5": 3.0}
    for table in (d3a, d3b):
        for row in table["rows"]:
            if row["arm"] not in effects:
                continue
            sigma = table["sigma_node"][row["node"]]
            y = sigma * (row["instance_seed"] - 6200 + effects[row["arm"]])
            row["y_raw"] = y
            row["y_raw_w"] = {str(w): y if w == analysis.W else y * w / analysis.W for w in analysis.BUDGET_POINTS}

    original = analysis.analyse(d3a, d3b_not_run="not_started")
    combined = analysis.analyse(d3a, d3b, a6_declared=False)
    assert combined["families"]["D.3a"] == original["families"]["D.3a"]
    learned = combined["families"]["D.3b"]
    assert learned["a6_entered"] is False
    assert {row["contrast"]: row["estimate"] for row in learned["contrasts"]} == pytest.approx(
        {"A3 - A2": 1, "A5 - A2": 2, "A3 - A0": 2, "A5 - A0": 3, "A5 - A3": 1})
    for contrast in learned["contrasts"]:
        assert contrast["ci95_t"] == pytest.approx([contrast["estimate"]] * 2)
        assert contrast["ci95_bootstrap"] == pytest.approx([contrast["estimate"]] * 2)
    a5 = combined["secondary"]["D.3b"]["compute_and_mechanisms"]["A5"]
    assert a5["campaigns"] == 126
    assert (a5["mean_worker_runs"], a5["mean_rule_skips"], a5["mean_value_skips"],
            a5["mean_keeps"], a5["mean_distinct_configs_executed"]) == (20, 3, 1, 2, 17)
    assert a5["mean_llm_tokens_prompt"] == pytest.approx(1000 * a5["mean_llm_calls"])
    assert a5["mean_llm_tokens_completion"] == pytest.approx(100 * a5["mean_llm_calls"])


def test_d3b_gpu_visibility_and_process_tree_are_pinned(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from r1.c3.d3 import job_gpu

    gpu = "GPU-12345678-1234-1234-1234-123456789abc"
    other = "GPU-12345678-1234-1234-1234-abcdefabcdef"
    lease = str(tmp_path / "gpu7.lock")
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "0,1,2,3")
    monkeypatch.setattr(job_gpu, "check_ssh_lease_fd", lambda path, fd: None)
    probe = SimpleNamespace(lease_gpu_uuid=lambda path: gpu)
    assert job_gpu.leased_environment(lease, gpu, probe=probe)["CUDA_VISIBLE_DEVICES"] == gpu
    with pytest.raises(job_gpu.LaunchStop, match="live UUID"):
        job_gpu.leased_environment(lease, other, probe=probe)

    tree = job_gpu.job_pids("10 1\n11 10\n12 10\n13 12\n14 13\n77 1\n", 10)
    apps = [{"pid": 11, "gpu_uuid": gpu}, {"pid": 12, "gpu_uuid": gpu},
            {"pid": 77, "gpu_uuid": gpu}]
    assert job_gpu.check_gpu_processes(apps, tree, gpu, [11, 12]) == [11, 12]
    with pytest.raises(job_gpu.LaunchStop, match="another card.*14"):
        job_gpu.check_gpu_processes(apps + [{"pid": 14, "gpu_uuid": other}], tree, gpu, [11, 12])
    with pytest.raises(job_gpu.LaunchStop, match="another card.*11"):
        job_gpu.check_gpu_processes(apps + [{"pid": 11, "gpu_uuid": other}], tree, gpu, [11])
    with pytest.raises(job_gpu.LaunchStop, match="outside.*job tree"):
        job_gpu.check_gpu_processes(apps, tree, gpu, [77])
    with pytest.raises(job_gpu.LaunchStop, match="no compute context"):
        job_gpu.check_gpu_processes(apps, tree, gpu, [13])


def test_d3b_cpu_affinity_requires_the_manifest_lease_and_thread_environment(tmp_path, monkeypatch):
    from r1.c3.d3 import job_gpu

    lease = tmp_path / "cpus-64-79.lock"
    other = tmp_path / "other.lock"
    route = {"cpu_affinity": "64-79", "cpu_lease_path": str(lease)}
    for key in job_gpu.THREAD_VARS:
        monkeypatch.delenv(key, raising=False)
    cpus = set(range(64, 80))
    monkeypatch.setattr(job_gpu.os, "sched_getaffinity", lambda pid: cpus, raising=False)
    with lease.open("x") as fd:
        assert job_gpu.check_cpu_binding(route, lease_fd=fd.fileno()) == "64-79"
        with pytest.raises(job_gpu.LaunchStop, match="matches|matching lease"):
            job_gpu.check_cpu_binding({**route, "cpu_affinity": "65-80"}, lease_fd=fd.fileno())
        with other.open("x") as wrong:
            with pytest.raises(job_gpu.LaunchStop, match="descriptor differs"):
                job_gpu.check_cpu_binding(route, lease_fd=wrong.fileno())
        monkeypatch.setenv("OMP_NUM_THREADS", "1")
        with pytest.raises(job_gpu.LaunchStop, match="thread environment"):
            job_gpu.check_cpu_binding(route, lease_fd=fd.fileno())
        monkeypatch.delenv("OMP_NUM_THREADS")
        cpus.discard(79)
        with pytest.raises(job_gpu.LaunchStop, match="taskset"):
            job_gpu.check_cpu_binding(route, lease_fd=fd.fileno())


@pytest.mark.parametrize("assignment", ["", "other", "leased\0CUDA_VISIBLE_DEVICES=leased"])
def test_d3b_job_checks_environment_even_for_cpu_only_processes(tmp_path, assignment):
    from r1.c3.d3 import job_gpu

    for pid, value in ((10, b"CUDA_VISIBLE_DEVICES=leased\0"), (11, b"CUDA_VISIBLE_DEVICES=leased\0"),
                       (12, f"CUDA_VISIBLE_DEVICES={assignment}\0".encode())):
        path = tmp_path / str(pid)
        path.mkdir()
        (path / "environ").write_bytes(value)
    job_gpu.check_process_environments({10, 11, 99}, "leased", required_pids={10, 11}, proc=tmp_path)
    with pytest.raises(job_gpu.LaunchStop, match="PID 12 lacks"):
        job_gpu.check_process_environments({10, 11, 12}, "leased", required_pids={10, 11}, proc=tmp_path)
    with pytest.raises(job_gpu.LaunchStop, match="PID 99 exited"):
        job_gpu.check_process_environments({10, 99}, "leased", required_pids={10, 99}, proc=tmp_path)


def test_deployment_prior_requires_exact_checkpoint_and_calibration_pins():
    import hashlib
    from types import SimpleNamespace
    from r1.c3.d3 import learned

    digest = "a" * 64
    pin = {"sha256": digest}
    a3 = {"checkpoint": pin, "calibration": pin}
    a5 = {"adapter_file_sha256": digest, "heads_file_sha256": digest, "best_manifest_sha256": digest,
          "calibration": pin, "p4_arm_pin": pin, "host_config_sha256": digest}
    deployment = {"a3": a3, "a5": a5}
    combined = hashlib.sha256(bytes.fromhex(digest) * 2).hexdigest()
    learned.check_deployment_prior(deployment, "A3", SimpleNamespace(digest=combined))
    a5_files = {name: pin for name in ("adapter", "head", "manifest", "calibration", "p4_arm_pin", "host_config")}
    learned.check_deployment_prior(deployment, "A5", SimpleNamespace(files=a5_files))
    with pytest.raises(learned.PinError, match="A3 booster and calibration"):
        learned.check_deployment_prior(deployment, "A3", SimpleNamespace(digest=digest))
    with pytest.raises(learned.PinError, match="separate booster and calibration"):
        repartitioned = {"checkpoint": {"sha256": ""}, "calibration": {"sha256": digest * 2}}
        learned.check_deployment_prior({"a3": repartitioned}, "A3", SimpleNamespace(digest=combined))
    with pytest.raises(learned.PinError, match="A5 head"):
        learned.check_deployment_prior(deployment, "A5", SimpleNamespace(files={**a5_files, "head": {"sha256": "b" * 64}}))
