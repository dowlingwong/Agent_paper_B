"""D.3c S3 final fixture receipt on the bound launch harness.

The general fixture suite keeps its reviewed 0af0a49c goldens.  This module is
the no-skip launch-harness receipt: with AR_HARNESS_ROOT at the bound launch
harness it proves that the static verify path is unchanged and that two funded
per-call verifies use distinct seed pairs.  It uses only the synthetic fixture
and writes no label, test or evaluation data.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).with_name("fixtures") / "d3c_fixed_smoke"
HARNESS = Path(os.environ.get("AR_HARNESS_ROOT", REPO.parent / "autoresearch_harness"))
EXPECTED = json.loads((FIXTURE / "expected.json").read_text(encoding="utf-8"))
BASELINE = json.loads((FIXTURE / "baseline_receipt.json").read_text(encoding="utf-8"))
NORMALIZED_STATES_BY_PYTHON = {
    (3, 11): {
        "start": "0758f713222a99244fe96000d8a2de93fc7c9ce5fb37e1c67828e7ff9da130e5",
        "lr_0_2": "0665ad64be5c66d48bccbfb30e7802fc1c2b6ce8f75b4929ad5047fc8c15feb4",
        "lr_0_3": "45fe45fcfbb21150e828e487e983d1171222ed3822cd1e21a455ef203d31f81d",
    },
    (3, 12): {
        "start": "6dab2c2554b889f08c1398890eb40837fe4b2251091f77587fc4e859cf6ae368",
        "lr_0_2": "a5ce1d8e79be321c01a514bda8be65ab373b4d94c31ed6136db8a1bd112769ff",
        "lr_0_3": "8797aa3d26ffcbae273e0196bc8cfe6120be683a89fef98719a4219d4e9f4cf2",
    },
    (3, 13): {
        "start": "65a3ac43482e74279fb9330126dbc8e5d29c787744ba42dd4075062bb1b53cd1",
        "lr_0_2": "babaadd7324679d9bffb8714be3e9839f343241b23d42724f3b1eee50fe7f287",
        "lr_0_3": "1c5d63841decd0ff879b29570dd9cf2c3a3cded90e63e054047525696a6b037e",
    },
}

if not (HARNESS / "src").is_dir():
    pytest.skip(f"set AR_HARNESS_ROOT to the D.3c launch harness: {HARNESS}", allow_module_level=True)
HARNESS_HEAD = subprocess.check_output(["git", "-C", str(HARNESS), "rev-parse", "HEAD"], text=True).strip()
BOUND_HARNESS = os.environ.get("D3C_LAUNCH_HARNESS")
if BOUND_HARNESS is not None and HARNESS_HEAD != BOUND_HARNESS:
    raise AssertionError(f"bound launch harness is {BOUND_HARNESS}; found {HARNESS_HEAD}")
for accepted in ("c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e",
                 "6228840445490527768513207b5a4af0ddd88866",
                 "3e25782732103c85ebf5114ec830732582b56a7f"):
    subprocess.run(["git", "-C", str(HARNESS), "merge-base", "--is-ancestor", accepted, HARNESS_HEAD], check=True)

sys.path.insert(0, str(HARNESS / "src"))
from autoresearch.trackg import controller_v2_diff as d3c
from autoresearch.trackg.campaign_v2_diff import run_v2_diff_campaign
from autoresearch.trackg.diff_support import code_state_hashes
from autoresearch.trackg.manager_v2_diff import V2DiffManager
from autoresearch.trackg.node_template import TrackGNodeSpec
from autoresearch.trackg.runner import ResourceLimits

from r1.c3 import d3c_namespaces as namespaces

LIMITS = ResourceLimits(uncapped_reason="synthetic D.3c final fixture receipt", measured_run_seconds=10)


class ScriptedChat:
    def __init__(self, replies):
        self.replies = list(replies)
        self.payloads = []

    def __call__(self, payload):
        self.payloads.append(payload)
        return self.replies.pop(0), {"prompt_tokens": 1, "completion_tokens": 1}


class FixtureController:
    def __init__(self, verify_steps):
        self.verify_steps = set(verify_steps)

    def decide_e1(self, context):
        action = "skip" if context.step == 1 else "execute"
        return d3c.D3CDecision(
            action, 0 if action == "skip" else 1,
            forecast={"mu": 0.2, "tau": 0.05, "source": "d3c-final-fixture"},
            controller_version="d3c-final-fixture-controller/v1", input_hash=context.input_hash())

    def decide_e2(self, context):
        action = "verify" if context.e1.step in self.verify_steps and context.verify is None else "continue"
        return d3c.D3CDecision(
            action, 4 if action == "verify" else 0,
            controller_version="d3c-final-fixture-controller/v1", input_hash=context.input_hash())


class FixtureKeepRule:
    def decide(self, context):
        return d3c.D3CDecision(
            "keep", 0, controller_version="d3c-final-fixture-keep/v1", input_hash=context.input_hash())


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_fixture_digests():
    for line in (FIXTURE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, relative = line.split("  ", 1)
        assert _sha(FIXTURE / relative) == digest, relative


def _pin_fixture_modes(root: Path):
    for path in [root, *root.rglob("*")]:
        if not path.is_symlink():
            path.chmod(0o755 if path.is_dir() else 0o600)


def _run(tmp_path: Path, document: dict, *, verify_steps, verify_seeds=None,
         verify_seed_provider=None, worker_run_cap: int, train_seed: int | None = None):
    _verify_fixture_digests()
    spec = TrackGNodeSpec.from_mapping(json.loads((FIXTURE / "node_spec.json").read_text(encoding="utf-8")))
    node = tmp_path / "node"
    shutil.copytree(FIXTURE / "node", node)
    _pin_fixture_modes(node)
    replies = [json.dumps({key: proposal[key] for key in ("rationale", "summary", "objective", "diff")})
               for proposal in document["proposals"]]
    chat = ScriptedChat(replies)
    entries = run_v2_diff_campaign(
        spec, node, tmp_path / "runs", V2DiffManager(chat, "d3c-final-fixture"), LIMITS, len(replies),
        enable_v2_diff=True, unisolated_reason="synthetic D.3c final fixture receipt",
        train_seed=BASELINE["train_seed"] if train_seed is None else train_seed,
        split_seed=BASELINE["split_seed"],
        worker_run_cap=worker_run_cap, llm_call_cap=len(replies),
        controller=FixtureController(verify_steps), keep_rule=FixtureKeepRule(),
        verify_seeds=verify_seeds, verify_seed_provider=verify_seed_provider)
    ledger = [json.loads(line) for line in (tmp_path / "runs" / "campaign_ledger.jsonl").read_text().splitlines()]
    summary = json.loads((tmp_path / "runs" / "campaign_summary.json").read_text())
    assert ledger == entries
    assert len(chat.payloads) == len(replies)
    return entries, summary


def _write_evidence(name: str, entries: list[dict], summary: dict, extra: dict | None = None):
    root = os.environ.get("D3C_FINAL_FIXTURE_EVIDENCE")
    if not root:
        return
    out = Path(root)
    out.mkdir(parents=True, exist_ok=True)
    payload = {"schema": "d3c_final_fixture_evidence/v1", "harness_commit": HARNESS_HEAD,
               "ledger": entries, "summary": summary, **(extra or {})}
    (out / f"{name}.json").write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")


def test_static_verify_path_matches_the_reviewed_fixture(tmp_path):
    document = json.loads((FIXTURE / EXPECTED["controlled"]["proposals_file"]).read_text(encoding="utf-8"))
    entries, summary = _run(tmp_path, document, verify_steps={2}, verify_seeds=(201, 202), worker_run_cap=7)
    expected = EXPECTED["controlled"]
    assert [entry["decision"] for entry in entries] == expected["decisions"]
    assert entries[2]["control"]["e2"][0]["action"] == "verify"
    assert entries[2]["control"]["e2"][1]["action"] == "continue"
    assert entries[2]["verify"]["seeds"] == expected["verify_seeds"]
    assert entries[2]["verify"]["charged_worker_runs"] == 4
    for pair, expected_pair in zip(entries[2]["verify"]["pairs"], expected["verify_pairs"]):
        assert (pair["candidate_value"], pair["incumbent_value"], pair["delta"]) == pytest.approx(expected_pair)
    assert summary["worker_runs"] == expected["worker_runs"] == 6
    assert summary["llm_calls"] == expected["llm_calls"] == 3
    assert summary["ended_on"] == expected["ended_on"] == "llm_call_cap"
    normalized, raw = code_state_hashes(FIXTURE / "node", TrackGNodeSpec.from_mapping(
        json.loads((FIXTURE / "node_spec.json").read_text(encoding="utf-8"))).to_base_node_spec())
    assert raw == BASELINE["start_code_state_raw_sha256"]
    assert normalized == NORMALIZED_STATES_BY_PYTHON[sys.version_info[:2]]["start"]
    _write_evidence("static", entries, summary, {"verify_seeds": expected["verify_seeds"]})


def test_two_funded_per_call_verifies_use_distinct_pairs(tmp_path):
    document = copy.deepcopy(json.loads((FIXTURE / EXPECTED["controlled"]["proposals_file"]).read_text(encoding="utf-8")))
    document["proposals"][2]["summary"] = "second funded verify"
    document["proposals"][2]["rationale"] = "a novel applicable candidate after the first keep"
    document["proposals"][2]["objective"] = "exercise a second per-call verify pair"
    document["proposals"][2]["diff"] = document["proposals"][2]["diff"].replace(
        "+LEARNING_RATE = 0.1", "+LEARNING_RATE = 0.4")
    calls = []

    def provider(instance_seed, call_index):
        calls.append({"instance_seed": instance_seed, "call_index": call_index})
        return (namespaces.smoke_verify_seed(0, call_index, 0), namespaces.smoke_verify_seed(0, call_index, 1))

    entries, summary = _run(tmp_path, document, verify_steps={2, 3}, verify_seed_provider=provider,
                            worker_run_cap=12, train_seed=namespaces.SMOKE_INSTANCE_SEEDS[0])
    verifies = [entries[2]["verify"], entries[3]["verify"]]
    assert calls == [{"instance_seed": namespaces.SMOKE_INSTANCE_SEEDS[0], "call_index": 2},
                     {"instance_seed": namespaces.SMOKE_INSTANCE_SEEDS[0], "call_index": 3}]
    assert [verify["seeds"] for verify in verifies] == [[79203, 79204], [79205, 79206]]
    assert set(verifies[0]["seeds"]).isdisjoint(verifies[1]["seeds"])
    assert all(verify["r"] == 2 and verify["charged_worker_runs"] == 4 and verify["complete"] is True
               for verify in verifies)
    assert summary["worker_runs"] == 11
    assert summary["llm_calls"] == 3
    assert summary["ended_on"] == "llm_call_cap"
    _write_evidence("per-call", entries, summary, {"provider_calls": calls,
                                                   "verify_seeds": [verify["seeds"] for verify in verifies]})
