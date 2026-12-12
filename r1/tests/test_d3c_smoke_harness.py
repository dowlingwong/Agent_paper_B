"""D.3c S2 launch-harness integration: live ledger-prefix controller adapter."""
from __future__ import annotations

import hashlib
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
LAUNCH_HARNESS = "100dd560a3819853aebe2d366eca581e0bd3014a"

if not (HARNESS / "src").is_dir():
    pytest.skip(f"set AR_HARNESS_ROOT to the D.3c launch harness: {HARNESS}", allow_module_level=True)
HARNESS_HEAD = subprocess.check_output(["git", "-C", str(HARNESS), "rev-parse", "HEAD"], text=True).strip()
if HARNESS_HEAD != LAUNCH_HARNESS:
    pytest.skip(f"D.3c smoke integration needs harness {LAUNCH_HARNESS}; found {HARNESS_HEAD}",
                allow_module_level=True)
sys.path.insert(0, str(HARNESS / "src"))
from autoresearch.trackg import controller_v2_diff as d3c
from autoresearch.trackg.campaign_v2_diff import run_v2_diff_campaign
from autoresearch.trackg.manager_v2_diff import V2DiffManager
from autoresearch.trackg.node_template import TrackGNodeSpec
from autoresearch.trackg.runner import ResourceLimits

from r1.c3 import d3c_smoke as S
from r1.c3.d3c_control import D3CController
from r1.c3.prior_model import Forecast


class ScriptedChat:
    def __init__(self, replies):
        self.replies = list(replies)

    def __call__(self, _payload):
        return self.replies.pop(0), {"prompt_tokens": 1, "completion_tokens": 1}


class HighGainPrior:
    version = "A2/synthetic-high-gain"
    digest = "a" * 64
    rule_layer = True
    llm_calls_per_forecast = 0

    def forecast(self, _row):
        return Forecast(probs=(0.0,) * 11 + (1.0,), version=self.version, digest=self.digest, latency_s=0.0)


def test_controller_reads_exact_live_ledger_prefix(tmp_path):
    document = json.loads((FIXTURE / "a0_proposals.json").read_text())
    document["proposals"][2]["summary"] = "second applicable edit"
    document["proposals"][2]["diff"] = document["proposals"][2]["diff"].replace(
        "+LEARNING_RATE = 0.1", "+LEARNING_RATE = 0.3")
    replies = [json.dumps({key: proposal[key] for key in ("rationale", "summary", "objective", "diff")})
               for proposal in document["proposals"]]
    spec = TrackGNodeSpec.from_mapping(json.loads((FIXTURE / "node_spec.json").read_text()))
    node = tmp_path / "node"
    shutil.copytree(FIXTURE / "node", node)
    runs = tmp_path / "runs"
    prefix_lengths = []

    def feature_builder(_record, prefix):
        prefix_lengths.append(len(prefix))
        return SimpleNamespace(cache_key="b" * 64, model_row={"node": "mlgym_fmnist", "features": {}})

    prior = HighGainPrior()
    controller = D3CController(
        prior, arm="A2", node="mlgym_fmnist", campaign_id="g5.history:mlgym_fmnist__s79001",
        spec_suite="mlgym", metric_direction="maximize", sigma_node=0.1,
        model_digest=prior.digest, ledger_path=runs / "campaign_ledger.jsonl",
        feature_builder=feature_builder)
    entries = run_v2_diff_campaign(
        spec, node, runs, V2DiffManager(ScriptedChat(replies), "synthetic"),
        ResourceLimits(uncapped_reason="synthetic D.3c controller integration", measured_run_seconds=10),
        len(replies), enable_v2_diff=True, unisolated_reason="synthetic D.3c controller integration",
        train_seed=79001, split_seed=79001, worker_run_cap=10, llm_call_cap=3,
        controller=controller, keep_rule=controller, verify_seeds=(79201, 79202))
    assert prefix_lengths == [1, 3]
    assert controller.forecasts == 2
    assert entries[2]["decision"] == "skipped" and entries[2]["rule_layer"]["rule"] == "rule_noop"
    assert entries[-1]["decision"] == "campaign_summary"


def test_fashion_mnist_constants_bind_the_reviewed_vectors():
    path = REPO / "docs/r1/reports/arms_t1_20261206/a1_a2_constants.json"
    constants = S.build_constants(path, hashlib.sha256(path.read_bytes()).hexdigest())
    assert set(constants.vectors) == {"mlgym_fmnist"}
    assert len(constants.vectors["mlgym_fmnist"]["A2"]) == 12
    assert constants.noise["mlgym_fmnist"]["sigma_node"] == 0.004375999475774913
