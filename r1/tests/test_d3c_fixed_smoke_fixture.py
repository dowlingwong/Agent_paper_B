"""D.3c fixed smoke fixture: parse/apply/rules/E1/verify/E2 and accounting."""
from __future__ import annotations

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
ACCEPTED_C1_C3 = (
    "c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e",
    "6228840445490527768513207b5a4af0ddd88866",
    "3e25782732103c85ebf5114ec830732582b56a7f",
)
# The harness hashes Python semantic forms with ast.dump.  CPython 3.11, 3.12
# and 3.13 emit different AST text for this fixture while the raw bytes hashes
# stay fixed.  Pin the supported interpreter goldens instead of treating the
# 3.11 values as interpreter-independent.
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


def normalized_states():
    """Return the fixture goldens for this CPython minor, or fail clearly."""
    try:
        return NORMALIZED_STATES_BY_PYTHON[sys.version_info[:2]]
    except KeyError as exc:
        raise AssertionError(
            f"fixture normalized goldens are not recorded for Python {sys.version_info.major}.{sys.version_info.minor}"
        ) from exc

if not (HARNESS / "src").is_dir():
    pytest.skip(f"set AR_HARNESS_ROOT to the pinned D.3c harness: {HARNESS}", allow_module_level=True)
HARNESS_HEAD = subprocess.check_output(["git", "-C", str(HARNESS), "rev-parse", "HEAD"], text=True).strip()
if HARNESS_HEAD != EXPECTED["harness_commit"]:
    pytest.skip(
        f"D.3c fixture needs harness {EXPECTED['harness_commit']}; found {HARNESS_HEAD}",
        allow_module_level=True)
for accepted in ACCEPTED_C1_C3:
    subprocess.run(["git", "-C", str(HARNESS), "merge-base", "--is-ancestor", accepted, HARNESS_HEAD], check=True)

sys.path.insert(0, str(HARNESS / "src"))
from autoresearch.trackg import controller_v2_diff as d3c
from autoresearch.trackg.campaign_v2_diff import run_v2_diff_campaign
from autoresearch.trackg.diff_support import code_state_hashes
from autoresearch.trackg.manager_v2_diff import V2DiffManager
from autoresearch.trackg.node_template import TrackGNodeSpec
from autoresearch.trackg.runner import ResourceLimits

LIMITS = ResourceLimits(uncapped_reason="synthetic D.3c fixed smoke fixture", measured_run_seconds=10)


class ScriptedChat:
    def __init__(self, replies):
        self.replies = list(replies)
        self.payloads = []

    def __call__(self, payload):
        self.payloads.append(payload)
        return self.replies.pop(0), {"prompt_tokens": 1, "completion_tokens": 1}


class FixtureController:
    def __init__(self):
        self.e1_contexts = []
        self.e2_contexts = []

    def decide_e1(self, context):
        self.e1_contexts.append(context)
        action = "skip" if context.step == 1 else "execute"
        return d3c.D3CDecision(
            action, 0 if action == "skip" else 1,
            forecast={"mu": 0.2, "tau": 0.05, "source": "d3c-fixed-fixture"},
            controller_version="d3c-fixed-fixture-controller/v1", input_hash=context.input_hash())

    def decide_e2(self, context):
        self.e2_contexts.append(context)
        action = "verify" if context.e1.step == 2 and context.verify is None else "continue"
        return d3c.D3CDecision(
            action, 4 if action == "verify" else 0,
            controller_version="d3c-fixed-fixture-controller/v1", input_hash=context.input_hash())


class FixtureKeepRule:
    def decide(self, context):
        return d3c.D3CDecision(
            "keep", 0, controller_version="d3c-fixed-fixture-keep/v1", input_hash=context.input_hash())


def verify_fixture_digests():
    for line in (FIXTURE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, relative = line.split("  ", 1)
        path = FIXTURE / relative
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, relative


def pin_fixture_modes(root):
    """Pin the modes that the golden complete-tree hashes were generated from.

    The harness tree digest includes each entry's mode.  The fixture goldens
    correspond to 0600 files and 0755 directories, while a normal 022 checkout
    produces 0644 files.  Normalize only the temporary copy so the reviewed
    golden bytes stay independent of the checkout's file modes.
    """
    for path in [root, *root.rglob("*")]:
        if path.is_symlink():
            continue
        path.chmod(0o755 if path.is_dir() else 0o600)


def run_fixture(tmp_path, scenario, *, controller=None, keep_rule=None, execute_duplicates=False):
    verify_fixture_digests()
    spec = TrackGNodeSpec.from_mapping(json.loads((FIXTURE / "node_spec.json").read_text(encoding="utf-8")))
    node = tmp_path / "node"
    shutil.copytree(FIXTURE / "node", node)
    pin_fixture_modes(node)
    document = json.loads((FIXTURE / EXPECTED[scenario]["proposals_file"]).read_text(encoding="utf-8"))
    replies = [json.dumps({key: proposal[key] for key in ("rationale", "summary", "objective", "diff")})
               for proposal in document["proposals"]]
    chat = ScriptedChat(replies)
    entries = run_v2_diff_campaign(
        spec, node, tmp_path / "runs", V2DiffManager(chat, "d3c-fixed-fixture"), LIMITS, len(replies),
        enable_v2_diff=True, unisolated_reason="synthetic D.3c fixed smoke fixture",
        train_seed=BASELINE["train_seed"], split_seed=BASELINE["split_seed"],
        worker_run_cap=EXPECTED[scenario]["worker_runs"] + 1,
        llm_call_cap=EXPECTED[scenario]["llm_calls"],
        controller=controller, keep_rule=keep_rule,
        verify_seeds=tuple(EXPECTED[scenario]["verify_seeds"]) if controller is not None else None,
        execute_duplicates=execute_duplicates)
    ledger = [json.loads(line) for line in (tmp_path / "runs" / "campaign_ledger.jsonl").read_text().splitlines()]
    summary = json.loads((tmp_path / "runs" / "campaign_summary.json").read_text())
    assert ledger == entries
    assert len(chat.payloads) == EXPECTED[scenario]["llm_calls"]
    return entries, summary


def assert_baseline(entry):
    run = entry["runs"][0]
    assert entry["decision"] == "baseline"
    assert entry["best_after"] == pytest.approx(BASELINE["value"])
    assert entry["final_outcome"]["value"] == pytest.approx(BASELINE["value"])
    assert run["executed"] is True
    assert run["code_state_sha256"] == normalized_states()["start"]
    assert run["code_state_raw_sha256"] == BASELINE["start_code_state_raw_sha256"]
    assert run["seeds"] == {"train": BASELINE["train_seed"], "split": BASELINE["split_seed"]}
    if "incumbent_tree_sha256" in entry:
        assert entry["incumbent_tree_sha256"] == BASELINE["start_tree_sha256"]


@pytest.mark.parametrize("source_file_mode", [0o600, 0o644])
def test_fixture_mode_normalization_matches_golden_tree(tmp_path, source_file_mode):
    """D3C-B2: both checkout umasks normalize to the reviewed golden tree digest."""
    node = tmp_path / "node"
    shutil.copytree(FIXTURE / "node", node)
    for path in [node, *node.rglob("*")]:
        if path.is_symlink():
            continue
        path.chmod(0o755 if path.is_dir() else source_file_mode)
    before = d3c.pin_tree(node).sha256
    pin_fixture_modes(node)
    after = d3c.pin_tree(node).sha256
    assert after == EXPECTED["states"]["start"]["tree_sha256"]
    assert (before == after) is (source_file_mode == 0o600)


def test_normalized_start_golden_tracks_python_ast_version():
    """D3C-B2: raw bytes are stable; ast.dump's normalized hash is versioned."""
    spec = TrackGNodeSpec.from_mapping(json.loads((FIXTURE / "node_spec.json").read_text(encoding="utf-8")))
    normalized, raw = code_state_hashes(FIXTURE / "node", spec.to_base_node_spec())
    assert raw == BASELINE["start_code_state_raw_sha256"]
    assert normalized == normalized_states()["start"]


def test_a0_executes_applicable_duplicate_and_accounts_noop(tmp_path):
    expected = EXPECTED["a0"]
    entries, summary = run_fixture(tmp_path, "a0", execute_duplicates=True)

    assert [entry["decision"] for entry in entries] == expected["decisions"]
    assert_baseline(entries[0])
    steps = entries[1:-1]
    assert [step["runs"][0]["diff"]["status"] for step in steps] == expected["diff_statuses"]
    assert [step.get("rule_layer", {}).get("action") for step in steps] == expected["rule_actions"]
    assert steps[0]["runs"][0]["code_state_raw_sha256"] == EXPECTED["states"]["lr_0_2"]["code_state_raw_sha256"]
    assert steps[1]["runs"][0]["executed"] is False
    assert steps[2]["runs"][0]["executed"] is True
    assert steps[2]["runs"][0]["diff"]["duplicate_executed"] is True
    assert steps[2]["runs"][0]["code_state_raw_sha256"] == BASELINE["start_code_state_raw_sha256"]
    assert steps[2]["rule_layer"]["duplicate_of"] == "s000_baseline"
    assert summary["worker_runs"] == expected["worker_runs"]
    assert summary["llm_calls"] == expected["llm_calls"]
    assert summary["ended_on"] == expected["ended_on"]
    assert summary["best"] == pytest.approx(expected["best"])


def test_controlled_fixture_exercises_e1_skip_verify_e2_and_duplicate_skip(tmp_path):
    expected = EXPECTED["controlled"]
    controller = FixtureController()
    entries, summary = run_fixture(
        tmp_path, "controlled", controller=controller, keep_rule=FixtureKeepRule())

    assert [entry["decision"] for entry in entries] == expected["decisions"]
    assert_baseline(entries[0])
    steps = entries[1:-1]
    assert [step["diff_application"]["status"] for step in steps] == expected["diff_statuses"]
    assert [step["control"]["e1"]["action"] for step in steps] == expected["e1_actions"]
    assert [step.get("rule_layer", {}).get("action") for step in steps] == expected["rule_actions"]
    assert [step["e1_candidate_tree_sha256"] for step in steps] == [
        EXPECTED["states"]["lr_0_2"]["tree_sha256"],
        EXPECTED["states"]["lr_0_3"]["tree_sha256"],
        EXPECTED["states"]["lr_0_3"]["tree_sha256"],
    ]
    assert steps[2]["diff_application"]["provenance"]["code_state_raw_sha256"] == \
        BASELINE["start_code_state_raw_sha256"]
    assert steps[0]["runs"] == []
    assert steps[1]["control"]["e2"][0]["action"] == "verify"
    assert steps[1]["control"]["e2"][1]["action"] == "continue"
    assert steps[1]["control"]["keep"]["action"] == "keep"
    verify = steps[1]["verify"]
    assert verify["r"] == 2 and verify["seeds"] == expected["verify_seeds"]
    assert verify["charged_worker_runs"] == 4 and verify["complete"] is True
    assert len(verify["pairs"]) == len(expected["verify_pairs"])
    for pair, expected_pair in zip(verify["pairs"], expected["verify_pairs"]):
        assert (pair["candidate_value"], pair["incumbent_value"], pair["delta"]) == \
            pytest.approx(expected_pair)
    assert steps[2]["runs"][0]["executed"] is False
    assert steps[2]["rule_layer"]["duplicate_of"] == "s000_baseline"
    assert len(controller.e2_contexts) == 2
    assert summary["worker_runs"] == expected["worker_runs"]
    assert summary["llm_calls"] == expected["llm_calls"]
    assert summary["ended_on"] == expected["ended_on"]
    assert summary["best"] == pytest.approx(expected["best"])
