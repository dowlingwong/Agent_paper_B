"""Label-free checks for the fixed digits A/A stage bindings."""

import os
from pathlib import Path
import shutil

import pytest

from paperc import e2_aa as aa
from paperc import e2_pilot as pilot

PAPER = Path(__file__).resolve().parents[2]


def registry_bytes():
    paths = ("registry_v1.json", "registry_e2_extension_v1.json")
    return [(PAPER / "paperC/seeds" / name).read_bytes() for name in paths]


def test_author_bound_seed_manifest_and_collision(monkeypatch):
    manifest = aa.manifest(*registry_bytes())
    assert [root["instance_seed"] for root in manifest["roots"]] == list(aa.ROOTS)
    assert manifest["d26_keys_sha256"] == aa.D26_KEYS_SHA256
    assert all(root["train_seed"] == root["split_seed"] and not root["audit_joint_seeds"]
               for root in manifest["roots"])
    original = pilot.d26

    def collide(campaign, trial, revision, repetition=0):
        if campaign.startswith(aa.PREFIX) and trial == 1 and revision == 0:
            return aa.DRAW_KEY
        return original(campaign, trial, revision, repetition)

    monkeypatch.setattr(pilot, "d26", collide)
    with pytest.raises(ValueError, match="A/A D26 collision"):
        aa.manifest(*registry_bytes())


def test_draw_defers_until_every_root_and_never_uses_an_extra_root():
    eligible = {seed: (1, 21, 80) for seed in aa.ROOTS}
    with pytest.raises(ValueError, match="fixed reference roster"):
        aa.draw_points({**eligible, aa.ROOTS.stop: (1,)})
    assert aa.draw_points({**eligible, aa.ROOTS.start: ()}) is None
    if aa.np.__version__ != aa.DRAW_NUMPY:
        with pytest.raises(ValueError, match="requires NumPy"):
            aa.draw_points(eligible)
        return
    first = aa.draw_points(eligible)
    assert [seed for seed, _ in first] == list(aa.ROOTS)
    assert all(trial in eligible[seed] for seed, trial in first)
    assert aa.draw_points(eligible) == first


def test_suffix_refuses_signed_zero_and_missing_step():
    from paperc.e2_aa_run import compare_suffix

    row = {"trial_id": "trial-001", "budget_index": 1, "decision": "discarded",
           "failure_category": None, "validity_status": "valid", "proposal_summary": "fixture",
           "proposal_rationale": "fixture", "current_best_before": 0.1,
           "parsed_metrics": {"val_score": 0.0}, "extra": {}}
    compare_suffix([row], [dict(row)], [], [], cut=1)
    with pytest.raises(ValueError, match="binary64 parsed_metrics"):
        compare_suffix([row], [{**row, "parsed_metrics": {"val_score": -0.0}}], [], [], cut=1)
    with pytest.raises(ValueError, match="coverage"):
        compare_suffix([row], [], [], [], cut=1)


def test_pinned_capture_and_already_debited_first_action(tmp_path):
    from r1.harness import harness_commit, harness_root, import_harness

    if not os.environ.get("AR_HARNESS_ROOT") or harness_commit(harness_root())["commit"] != (
        "a3fedbbd44309b3fdf99d853ad841b9ec2c299e2"
    ):
        pytest.skip("set AR_HARNESS_ROOT to the Paper C harness pin")
    harness = import_harness()
    from autoresearch.control_plane import campaign
    from autoresearch.control_plane.action_versions import ActionVersions, KEEP_RULE_BAYES, KeepPrior
    from autoresearch.control_plane.budget import ComputeBudget
    from autoresearch.control_plane.snapshot import read_snapshot
    from autoresearch.manager.base import ManagerProposal
    from autoresearch.nodes.registry import load_registered_node
    from autoresearch.worker.base import WorkerResult
    from r1.c3.features import apply_edit

    root = aa.manifest(*registry_bytes())["roots"][0]
    source = harness / "nodes" / pilot.NODE
    node = load_registered_node(pilot.NODE, repo_root=harness)
    live = tmp_path / "live"
    shutil.copytree(source, live)
    versions = ActionVersions.new_campaign(keep_rule=KEEP_RULE_BAYES)
    prior = KeepPrior(0.0, 0.1, 0.01, source="fixture")

    class Manager:
        deterministic = False
        schema_version = "manager_proposal/v1"

        def __init__(self):
            self.trace = []

        def propose_next_trial(self, status, memory, node_spec, **kwargs):
            trial = status.budget_index
            self.trace.append({"trial": trial, "prompt": memory.context_text, "best": status.current_best_metric})
            edit = {"type": "python_constant", "symbol": "HIDDEN_UNITS", "path": "train.py",
                    "old": str(31 + trial), "new": str(32 + trial)}
            return ManagerProposal(manager_mode="fixture", proposal_summary=f"candidate {trial}",
                proposal_rationale="", target_files=("train.py",), objective="fixture",
                extra={"structured_edit": edit, "llm_call": {"parse_ok": True, "cache_prompt": False,
                    "seed": root["proposer_seeds_by_trial_and_revision"][trial - 1][0]}})

    class Worker:
        mode = "fixture"

        def __init__(self, path):
            self.node_root = path
            self._train_seed = self._split_seed = root["instance_seed"]
            self.trace = []

        def run_trial(self, proposal, node, trial):
            self.trace.append(trial)
            train = self.node_root / "train.py"
            train.write_text(apply_edit({"train.py": train.read_text()}, proposal.extra["structured_edit"])["train.py"])
            return WorkerResult(worker_mode=self.mode, changed_files=("train.py",), success=True,
                parsed_metrics={"val_score": .5 + trial * .003}, raw_log_ref="", patch_ref="fixture",
                git_commit_before="", git_commit_after="")

    manager, worker = Manager(), Worker(live)
    masks = {}

    def on_snapshot(ctx):
        if ctx.epoch == "E2":
            masks[ctx.budget_index] = aa.e2_mask(ctx)
        aa.capture_e2(ctx, tmp_path / "snapshots", root=root, model_digest="fixture",
                      source=source, prompt_calls=manager.trace)

    campaign.run_real_campaign(
        node_spec=node, campaign_id=root["campaign_id"], budget=pilot.N, records_path=tmp_path / "reference.jsonl",
        worker=worker, proposal_backend=manager, manager_mode="langgraph_manager", memory_mode="append_only_summary",
        compute_budget=ComputeBudget(max_worker_runs=pilot.W, max_llm_calls=pilot.N), initial_current_best=.5,
        action_versions=versions, keep_prior=prior, snapshot_hook=on_snapshot,
    )
    live_records = campaign.TrialAppendStore(tmp_path / "reference.jsonl").read_all()
    assert len(live_records) == pilot.W
    for cut in (1, pilot.W):
        restored_path = tmp_path / f"replay-{cut}"
        replay_manager, replay_worker = Manager(), Worker(restored_path)
        snapshot = read_snapshot(tmp_path / "snapshots" / f"trial-{cut:03d}")
        aa.continue_e2(snapshot, restored_path, root=root, manager=replay_manager,
                       worker=replay_worker, source=source, mask=masks[cut], first_action="kept", prior=prior)
        replay_records = campaign.TrialAppendStore(restored_path / "branch_trials.jsonl").read_all()
        assert replay_manager.trace == manager.trace[cut:]
        assert replay_worker.trace == worker.trace[cut:]
        assert [(row.trial_id, row.parsed_metrics, row.decision) for row in replay_records] == [
            (row.trial_id, row.parsed_metrics, row.decision) for row in live_records]
        assert (restored_path / "train.py").read_bytes() == (live / "train.py").read_bytes()


def test_cohort_deferral_seals_every_reference_without_replaying(tmp_path, monkeypatch):
    from paperc import e2_aa_run as runner

    roster = aa.manifest(*registry_bytes())
    spec = {"manifest_sha256": aa.sha(pilot.canonical(roster)), "limits": aa.LIMITS}
    monkeypatch.setattr(aa.np, "__version__", aa.DRAW_NUMPY)

    def fake_reference(*args, window, journal):
        root = args[2]
        window()
        journal.reserve(root["campaign_id"], "start_runs")
        return () if root["instance_seed"] == aa.ROOTS.stop - 1 else (1,)

    def forbidden(*args, **kwargs):
        pytest.fail("the runner dispatched after reference shortage")

    monkeypatch.setattr(runner, "reference", fake_reference)
    monkeypatch.setattr(runner, "replay", forbidden)
    out, scratch, sealed = (tmp_path / name for name in ("out", "scratch", "sealed"))
    assert runner.execute_cohort(PAPER, spec, None, None, out, scratch, sealed,
                                  window=lambda: {"fixture": True}) == "DEFER_REFERENCE_SHORTAGE"
    import json
    summary = json.loads((sealed / "stage_summary.json").read_text())
    assert summary["aggregate"] == {"manager_calls": 0, "cpu_executions": 12}
    assert summary["references_complete"] == list(aa.ROOTS)
    assert summary["continuations_complete"] == []
    assert (sealed / "sealed_reference/SEAL_RECEIPT.json").is_file()
    assert (sealed / "SEAL_RECEIPT.json").is_file()
    with pytest.raises(ValueError, match="roots must be new"):
        runner.execute_cohort(PAPER, spec, None, None, out, scratch, sealed, window=lambda: {})


def test_separate_phase_charge_caps(tmp_path):
    from paperc import e2_aa_run as runner

    for phase in aa.LIMITS:
        ledger = runner.base.AttemptCharges(tmp_path / phase, aa.LIMITS[phase])
        for _ in range(aa.LIMITS[phase]["manager_calls_total"]):
            ledger.reserve("fixture", "manager_calls")
        with pytest.raises(runner.base.BudgetExhausted):
            ledger.reserve("fixture", "manager_calls")
        for _ in range(aa.LIMITS[phase]["cpu_executions_total"]):
            ledger.reserve("fixture", "candidate_runs")
        with pytest.raises(runner.base.BudgetExhausted):
            ledger.reserve("fixture", "candidate_runs")
