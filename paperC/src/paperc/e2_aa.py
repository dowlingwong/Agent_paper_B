"""Desk-safe design bindings and E2 snapshots for the digits A/A restore check."""

from __future__ import annotations

from dataclasses import replace
import hashlib
import math
from pathlib import Path
import struct

import numpy as np

from . import e2_pilot as pilot

ROOTS = range(54_060, 54_072)
DRAW_KEY = 60_111
DRAW_NUMPY = "2.4.4"
PREFIX = "pc-digits-e2-aa-v11"
D26_KEYS_SHA256 = "0be88c7e86075fba47efba84edc1f6a6e9f4de4d50970e65d5f9d9db77759026"
LIMITS = {
    "reference": {"manager_calls_total": 960, "cpu_executions_total": 252},
    "continuation": {"manager_calls_total": 960, "cpu_executions_total": 240},
}
VARY_VERIFY = range(20_010, 20_802)


class FidelityMismatch(ValueError):
    """First exact divergence after admission of a bound replay."""

    def __init__(self, step: int, field: str):
        self.step = step
        self.field = field
        super().__init__(f"A/A trial {step}: {field} differs")


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _contains(block, value):
    return block["lo"] <= value < block["hi"]


def _check_keys(registry, keys, a03):
    da = pilot.d3_analysis
    all_blocks = [*registry["paper_b"], *registry["paper_c"],
                  *registry["paper_c_real_reservations"].values()]
    claims = {r["value"] for r in registry["paper_c_claims"] if "value" in r}
    named = [range(bounds[0], bounds[1] + 1)
             for bounds in da.RESERVED_SEED_NAMESPACES.values() if bounds is not None]
    historical = da.sweep_instance_seed_universe().union(*da.declared_d3_seeds().values())
    if (len(set(keys)) != len(keys) or any(
        key in claims or key in historical or key in VARY_VERIFY
        or any(key in interval for interval in named)
        or any(_contains(block, key) for block in all_blocks) for key in keys
    )):
        raise ValueError("A/A D26 collision with a numeric or registered seed")
    aa = set(keys)
    a03_keys = {key for root in a03["roots"]
                for trial in root["proposer_seeds_by_trial_and_revision"] for key in trial}
    if aa & a03_keys:
        raise ValueError("A/A D26 collision with a03")
    campaigns = [
        *((f"{node}__s{seed}", rep) for node in da.NODES for seed in da.INSTANCE_SEEDS for rep in (0, 1)),
        *((f"openml_climate__s{seed}", rep) for seed in da.SMOKE_SEEDS for rep in (0, 1)),
        *((f"pc-guarded-first-{node}__s{seed}", 0)
          for node, seeds in pilot.B_ROOTS.items() for seed in seeds),
    ]
    for campaign, rep in campaigns:
        if any(pilot.d26(campaign, trial, revision, rep) in aa
               for trial in range(1, pilot.N + 1) for revision in range(3)):
            raise ValueError(f"A/A D26 collision with {campaign} repetition {rep}")


def manifest(base: bytes, addition: bytes) -> dict:
    registry = pilot.extend_registry(base, addition)
    a03 = pilot.manifest(registry)
    reservations = registry["paper_c_real_reservations"]
    if reservations["digits_restore_key"] != {
        "lo": DRAW_KEY, "hi": DRAW_KEY + 1, "parent": "paperc_rng_keys"
    }:
        raise ValueError("A/A selection key differs from the registry")
    parents = {block["name"]: block for block in registry["paper_c"]}
    prior_claims = {claim["value"] for claim in registry["paper_c_claims"] if "value" in claim}
    historical = pilot.d3_analysis.sweep_instance_seed_universe().union(
        *pilot.d3_analysis.declared_d3_seeds().values()
    )
    for seed in ROOTS:
        if (not _contains(parents["paperc_instances"], seed)
                or seed in prior_claims or seed in historical
                or any(_contains(b, seed) for b in (*registry["paper_b"], *reservations.values()))
                or any(name != "paperc_instances" and _contains(b, seed) for name, b in parents.items())):
            raise ValueError(f"A/A reference seed {seed} overlaps a reservation")
    roots = []
    for seed in ROOTS:
        campaign = f"{PREFIX}-{pilot.NODE}__s{seed}"
        proposer = [[pilot.d26(campaign, trial, revision) for revision in range(3)]
                    for trial in range(1, pilot.N + 1)]
        roots.append({"node": pilot.NODE, "campaign_id": campaign, "instance_seed": seed,
                      "train_seed": seed, "split_seed": seed, "repetition": 0,
                      "proposer_seeds_by_trial_and_revision": proposer,
                      "audit_joint_seeds": [], "exploration": None})
    keys = [key for root in roots for trial in root["proposer_seeds_by_trial_and_revision"] for key in trial]
    _check_keys(registry, keys, a03)
    if sha(pilot.canonical({"keys": keys})) != D26_KEYS_SHA256:
        raise ValueError("A/A ordered D26 digest differs from the author-approved binding")
    return {"schema": "paperc_e2_aa_seed_manifest/v1", "roots": roots, "draw_key": DRAW_KEY,
            "draw_numpy": DRAW_NUMPY, "d26_keys_sha256": D26_KEYS_SHA256,
            "registry_sha256": sha(base), "extension_sha256": sha(addition)}


def draw_points(eligible: dict[int, tuple[int, ...]]) -> list[tuple[int, int]] | None:
    if set(eligible) != set(ROOTS):
        raise ValueError("A/A eligibility must account for the complete fixed reference roster")
    for trials in eligible.values():
        if tuple(sorted(set(trials))) != trials or any(type(t) is not int or not 1 <= t <= pilot.N for t in trials):
            raise ValueError("A/A eligible trials must be unique, sorted and in range")
    qualified = [seed for seed in ROOTS if eligible[seed]]
    if len(qualified) < len(ROOTS):
        return None
    if np.__version__ != DRAW_NUMPY:
        raise ValueError(f"A/A draw requires NumPy {DRAW_NUMPY}")
    rng = np.random.Generator(np.random.PCG64(DRAW_KEY))
    selected = sorted(int(seed) for seed in rng.choice(qualified, size=len(ROOTS), replace=False))
    return [(seed, int(rng.choice(eligible[seed]))) for seed in selected]


def _binary64(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("A/A requires a finite metric")
    return struct.pack(">d", value).hex()


def e2_mask(ctx):
    from autoresearch.control_plane import campaign

    action, mask = campaign._controller_hook(
        controller=ctx.controller, log_default_decisions=False, event_store=None,
        campaign_id=ctx.campaign_id, trial_id=ctx.trial_id, epoch="E2",
        budget_index=ctx.budget_index, ledger_prefix=list(ctx.ledger_prefix),
        current_best=ctx.current_best, incumbent_stack_depth=len(ctx.incumbent_stack),
        proposal=ctx.proposal, provisional=ctx.provisional, budget_state=ctx.budget_state,
        compute_budget=ctx.compute_budget, node_spec=ctx.node_spec,
        seed_injection_supported=campaign._supports_seed_injection(ctx.worker),
        verify_runs=ctx.verify_runs, worker_runs_remaining=ctx.compute_budget.remaining()["worker_runs_remaining"],
    )
    if action.action != "continue" or action.llm_calls or not mask["continue"]:
        raise ValueError("A/A requires the fixed call-free E2 controller")
    return mask


def capture_e2(ctx, out: Path, *, root: dict, model_digest: str,
               source: Path, prompt_calls: list[dict]) -> None:
    """Persist the pinned harness snapshot at the live, already debited E2 boundary."""
    from autoresearch.control_plane.snapshot import capture_snapshot, write_snapshot

    if ctx.epoch != "E2":
        return
    if ctx.campaign_id != root["campaign_id"] or ctx.budget_index != len(ctx.ledger_prefix) + 1:
        raise ValueError("A/A snapshot has a foreign campaign or noncontiguous cursor")
    snapshot = capture_snapshot(ctx, model_digest=model_digest)
    if (snapshot.train_seed != root["train_seed"] or snapshot.split_seed != root["split_seed"]
            or snapshot.budget_total != pilot.N or snapshot.budget_consumed != ctx.budget_index - 1
            or snapshot.compute_budget_state["max_worker_runs"] != pilot.W
            or snapshot.compute_budget_state["max_llm_calls"] != pilot.N
            or snapshot.proposal is None or snapshot.provisional is None):
        raise ValueError("A/A snapshot does not match the fixed worker, budget or pending proposal")
    if len(prompt_calls) != snapshot.compute_budget_state["llm_calls"]:
        raise ValueError("A/A snapshot manager cursor differs from the pre-call guard")
    if any(entry["trial"] > ctx.budget_index for entry in prompt_calls):
        raise ValueError("A/A snapshot includes a future manager call")
    # Restore copies immutable non-editable files from the pinned node source.
    # The captured editable files and declared branch-state bytes overlay it.
    snapshot = replace(snapshot, node_source_root=str(source.resolve(strict=True)))
    out.mkdir(exist_ok=True)
    target = out / f"trial-{ctx.budget_index:03d}"
    target.mkdir()
    snapshot_path = write_snapshot(snapshot, target)
    metadata = {"snapshot_sha256": sha(snapshot_path.read_bytes()), "seed": root["instance_seed"],
                "proposal_cursor": prompt_calls[-1], "prompt_calls_sha256": sha(pilot.canonical({"calls": prompt_calls})),
                "action_mask": e2_mask(ctx), "exploration": None, "audit_position": 0}
    with (target / "binding.json").open("xb") as handle:
        handle.write(pilot.canonical(metadata))


def seal_eligible(reference_out: Path, snapshots: Path, decisions: list[dict]) -> tuple[int, ...]:
    """Bind the extraction rule to capture coverage before any continuation."""
    from autoresearch.control_plane.snapshot import read_snapshot

    trials = []
    for decision in decisions:
        if (decision["exit_stage"] == "E2" and decision["exclusion"] is None
                and decision["m_hat"] is not None and decision["legal_actions"] == ["keep", "discard"]):
            trial = decision["trial"]
            snapshot = read_snapshot(snapshots / f"trial-{trial:03d}")
            if (snapshot.epoch != "E2" or snapshot.budget_index != trial
                    or snapshot.provisional.decision.value != decision["decision"]
                    or _binary64(snapshot.provisional.parsed_metrics["val_score"]) != _binary64(decision["candidate"])):
                raise ValueError(f"A/A snapshot trial {trial} differs from the committed reference")
            trials.append(trial)
    with (reference_out / "eligible_trials.json").open("xb") as handle:
        handle.write(pilot.canonical({"eligible_trials": trials}))
    return tuple(trials)


def continue_e2(snapshot, into: Path, *, root: dict, manager, worker, source: Path,
                mask: dict, first_action: str, prior, snapshot_hook=None):
    """Continue the fixed A/A policy with the actual campaign loop and guarded backends."""
    from autoresearch.control_plane import campaign
    from autoresearch.control_plane.action_versions import ActionVersions, KEEP_RULE_BAYES
    from autoresearch.control_plane.budget import BudgetState
    from autoresearch.control_plane.snapshot import restore_snapshot
    from autoresearch.control_plane.campaign import SnapshotContext
    from autoresearch.memory.event_store import CampaignEventStore

    trial = snapshot.budget_index
    versions = ActionVersions.new_campaign(keep_rule=KEEP_RULE_BAYES)
    if (snapshot.epoch != "E2" or snapshot.campaign_id != root["campaign_id"]
            or snapshot.train_seed != root["train_seed"] or snapshot.split_seed != root["split_seed"]
            or snapshot.budget_total != pilot.N or snapshot.budget_consumed != trial - 1
            or len(snapshot.ledger_prefix) != trial - 1
            or snapshot.seen_effective_hashes is None or snapshot.seen_active_hashes is None
            or snapshot.action_versions != versions.to_dict()
            or snapshot.manager_mode != "langgraph_manager" or snapshot.memory_mode != "append_only_summary"
            or snapshot.controller_version != campaign.ContinueController.version
            or Path(snapshot.node_source_root) != source.resolve(strict=True)
            or campaign._worker_node_root(worker) != into or into.exists() or into.is_symlink()):
        raise ValueError("A/A resume state differs from the fixed capture or destination")
    first = snapshot.provisional
    if (first is None or snapshot.proposal is None or first_action not in ("kept", "discarded")
            or first.decision.value != first_action or not first.extra.get("keep_rule", {}).get("applied")):
        raise ValueError("A/A continuation lacks the reference's first legal action")
    restored = restore_snapshot(snapshot, into, worker=worker, manager=manager)
    context = SnapshotContext(
        epoch="E2", budget_index=trial, campaign_id=snapshot.campaign_id, trial_id=first.trial_id,
        node_spec=restored.node_spec, worker=worker, proposal=snapshot.proposal, provisional=first,
        worker_result=snapshot.worker_result, incumbent_snapshot=None, ledger_prefix=list(snapshot.ledger_prefix),
        current_best=restored.current_best, incumbent_stack=restored.incumbent_stack,
        budget_state=BudgetState(total_trials=pilot.N, consumed_trials=trial - 1),
        compute_budget=restored.compute_budget, controller=campaign.ContinueController(), manager=manager,
        memory_mode=snapshot.memory_mode, manager_mode=snapshot.manager_mode, t_min=snapshot.t_min,
        verify_runs=snapshot.verify_runs, verify_split_policy=snapshot.verify_split_policy,
    )
    if e2_mask(context) != mask:
        raise FidelityMismatch(trial, "E2 action mask")
    admitted, _ = campaign._apply_keep_rule(first, node_spec=restored.node_spec, prior=prior)
    if admitted.decision != first.decision:
        raise FidelityMismatch(trial, "first action or keep prior")
    # A default continue commits the already measured provisional record. A
    # generic forced fork adds branch metadata, which this same-policy replay
    # does not put into the manager-visible ledger.
    campaign.TrialAppendStore(restored.records_path).append_many([first])
    incumbent = campaign._EditableStateSnapshot(root=into, contents=dict(snapshot.incumbent_files))
    best = restored.current_best
    if first_action == "kept":
        best = first.parsed_metrics[restored.node_spec.metric_name]
        restored.incumbent_stack.append(campaign._IncumbentEntry(
            snapshot=incumbent, current_best_before=first.current_best_before,
            metric=first.parsed_metrics[restored.node_spec.metric_name], verified=False))
    else:
        campaign._restore_editable_state(incumbent)
    return campaign.run_real_campaign(
        node_spec=restored.node_spec, campaign_id=snapshot.campaign_id, budget=pilot.N,
        records_path=restored.records_path, event_store=CampaignEventStore(restored.events_path),
        worker=worker, proposal_backend=manager, manager_mode=snapshot.manager_mode,
        memory_mode=snapshot.memory_mode, compute_budget=restored.compute_budget,
        action_versions=versions, keep_prior=prior, initial_current_best=best,
        initial_incumbent_stack=restored.incumbent_stack,
        initial_seen_effective_hashes=snapshot.seen_effective_hashes,
        initial_seen_active_hashes=snapshot.seen_active_hashes,
        verify_runs=snapshot.verify_runs, verify_split_policy=snapshot.verify_split_policy,
        log_default_decisions=True, snapshot_hook=snapshot_hook, skip_display=snapshot.skip_display,
    )
