"""Synthetic C5 -> real per-call harness -> C7 compatibility test."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).with_name("fixtures") / "d3c_fixed_smoke"
HARNESS = Path(os.environ.get("AR_HARNESS_ROOT", REPO.parent / "autoresearch_harness"))
PER_CALL_HARNESS = "dca9a3966db110e9ffb7693dd8e21c8f6b6de9f9"

if not (HARNESS / "src").is_dir():
    pytest.skip(f"set AR_HARNESS_ROOT to the per-call D.3c harness: {HARNESS}", allow_module_level=True)
HARNESS_HEAD = subprocess.check_output(["git", "-C", str(HARNESS), "rev-parse", "HEAD"], text=True).strip()
if subprocess.run(["git", "-C", str(HARNESS), "merge-base", "--is-ancestor", PER_CALL_HARNESS, HARNESS_HEAD]).returncode:
    pytest.skip(f"D.3c per-call integration needs harness descendant {PER_CALL_HARNESS}; found {HARNESS_HEAD}",
                allow_module_level=True)

sys.path.insert(0, str(HARNESS / "src"))
from autoresearch.trackg import controller_v2_diff as d3c
from autoresearch.trackg.campaign_v2_diff import run_v2_diff_campaign
from autoresearch.trackg.diff_support import code_state_hashes
from autoresearch.trackg.manager_v2_diff import V2DiffManager
from autoresearch.trackg.node_template import TrackGNodeSpec
from autoresearch.trackg.runner import ResourceLimits

from r1.c3 import d3c_namespaces as N
from r1.c3 import d3c_outcome as O
from r1.c3 import d3c_runner as R
from r1.tests.test_d3c_runner import _admission, _launch_payload

LIMITS = ResourceLimits(uncapped_reason="synthetic D.3c per-call integration", measured_run_seconds=10)
DIFF = "--- a/train.py\n+++ b/train.py\n@@ -5,1 +5,1 @@\n-LEARNING_RATE = 0.1\n+LEARNING_RATE = 0.3\n"


class ScriptedChat:
    def __init__(self, count):
        self.replies = [json.dumps({"rationale": "r", "summary": "synthetic", "objective": "o", "diff": DIFF})
                        for _ in range(count)]

    def __call__(self, _payload):
        return self.replies.pop(0), {"prompt_tokens": 1, "completion_tokens": 1}


class VerifyOnceThenSkip:
    def __init__(self):
        self.e2_contexts = []

    def decide_e1(self, context):
        action = "execute" if context.step == 1 else "skip"
        return d3c.D3CDecision(
            action, 1 if action == "execute" else 0,
            forecast={"mu": 0.2, "tau": 0.05, "source": "d3c-per-call-integration"},
            controller_version="d3c-per-call-integration/v1", input_hash=context.input_hash())

    def decide_e2(self, context):
        self.e2_contexts.append(context)
        action = "verify" if context.e1.step == 1 and context.verify is None else "continue"
        return d3c.D3CDecision(
            action, 4 if action == "verify" else 0,
            controller_version="d3c-per-call-integration/v1", input_hash=context.input_hash())


class Discard:
    def decide(self, context):
        return d3c.D3CDecision(
            "discard", 0, controller_version="d3c-per-call-integration-keep/v1",
            input_hash=context.input_hash())


def test_c5_provider_real_harness_and_c7_accounting(tmp_path):
    node_spec = TrackGNodeSpec.from_mapping(json.loads((FIXTURE / "node_spec.json").read_text(encoding="utf-8")))
    node = tmp_path / "node"
    shutil.copytree(FIXTURE / "node", node)
    seed = N.INSTANCE_BLOCKS[N.SMOKE_NODE][0]
    payload = _launch_payload(stage=R.STAGE, policy="per_call")
    payload["node_spec_sha256"] = {node: node_spec.raw_sha256 for node in N.NODES}
    launch = R.LaunchSpec.from_launch(payload)
    controller = VerifyOnceThenSkip()
    adapter = R.HarnessCampaign(
        harness=SimpleNamespace(run_v2_diff_campaign=run_v2_diff_campaign), launch=launch,
        node_spec=node_spec, node_dir=node, manager=V2DiffManager(ScriptedChat(80), "fixture"),
        limits=LIMITS, controllers={"A2": controller}, keep_rules={"A2": Discard()},
        unisolated_reason="synthetic D.3c per-call integration")
    def state_hasher(_node, tree):
        return code_state_hashes(tree, node_spec.to_base_node_spec())[0]

    record = R.run_campaign(
        launch, "A2", N.SMOKE_NODE, seed, tmp_path / "campaign",
        campaign=adapter.campaign("A2", N.SMOKE_NODE, seed), worker_admission=_admission(),
        code_state_hasher=state_hasher)
    account = O._account_campaign(record, baseline_policy="counted_in_w")
    verify = next(entry["verify"] for entry in record["ledger"] if entry.get("verify") is not None)

    assert record["verify_seed_policy"] == "per_call"
    assert record["verify_seeds"] is None and record["verify_call_index"] is None
    assert verify["seeds"] == launch.verify_seeds(seed, 1) == [
        N.verify_seed(seed, 1, 0), N.verify_seed(seed, 1, 1)]
    assert set(verify) == {"schema", "r", "seeds", "planned_runs", "runs", "pairs",
                           "charged_worker_runs", "complete"}
    assert account["verifies"] == 1 and account["verify_worker_runs"] == 4
    assert account["worker_runs"] == 6 and account["llm_calls"] == 80 and account["proposals"] == 80
    assert account["executes"] == 1 and account["skips"] == 79
