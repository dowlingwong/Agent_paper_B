"""External budget pilot P, engineering only. No campaign, scheduler or production entry point.

The private manifest belongs to the coordinator. Only SearchCell crosses into the
search process. The auditor receives its separate seed allocation after search.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
import re

import numpy as np

from r1.c3 import d3_analysis
from r1.c3.d3 import adapter
from autoresearch.manager.langgraph_manager import manager_seed

SCHEMA = "paper_b_budget_pilot/v1"
CELLS = ("F5", "S5", "F40", "S40")
CALLS = 80
TASKS = tuple(d3_analysis.NODES)
REGISTRIES = ("registry_v1.json", "registry_e2_extension_v1.json")


class PilotStop(ValueError):
    """Freeze the unit. No replacement or automatic retry."""


def require(condition, reason):
    if not condition:
        raise PilotStop(reason)


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def valid_hash(value):
    return isinstance(value, str) and bool(re.fullmatch("[0-9a-f]{64}", value))


def seed(value):
    require(type(value) is int and 0 <= value < 2**32, "invalid seed")
    return value


@dataclass(frozen=True)
class Start:
    node: str
    instance: int
    start_sha256: str

    @property
    def key(self):
        return f"{self.node}__s{self.instance}"


@dataclass(frozen=True)
class SearchCell:
    start: Start
    name: str
    stream: str
    verify_base: int
    attempt: int = 0

    def __post_init__(self):
        require(self.name in CELLS and self.start.node in TASKS, "unexpected pilot assignment")
        require(type(self.attempt) is int and self.attempt in (0, 1), "invalid attempt")
        seed(self.start.instance)
        seed(self.verify_base)
        seed(self.verify_base + 801)
        require(valid_hash(self.start.start_sha256) and valid_hash(self.stream), "missing start or stream pin")

    @property
    def W(self):
        return int(self.name[1:])

    @property
    def arm(self):
        return "A5" if self.name[0] == "F" else "LADDER"

    @property
    def key(self):
        return f"pilot-P-{self.start.key}-{self.name}-r{self.attempt}"

    def verify_seeds(self, index):
        require(type(index) is int and 1 <= index <= CALLS, "invalid trial")
        return (self.verify_base + 10 * index, self.verify_base + 10 * index + 1)


def _generator(master, *key):
    entropy = [master, *bytes.fromhex(digest([SCHEMA, *key]))]
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(entropy)))


def _exclusions(registry, expected_sha256):
    """External inventory includes all prior D26 draws and reservations. Never infer completeness."""
    require(digest(registry) == expected_sha256, "registry pin mismatch")
    require(type(registry) is dict and
            set(registry) == {"paper_c", "paper_b", "prior_d26", "pending", "complete"}
            and type(registry["paper_c"]) is dict
            and all(type(registry[k]) is list for k in ("paper_b", "prior_d26", "pending"))
            and registry["complete"] is True and registry["prior_d26"] and registry["paper_b"],
            "incomplete registry")
    blocked = set(map(seed, registry["prior_d26"]))
    blocked.update(d3_analysis.sweep_instance_seed_universe())
    blocked.update(*d3_analysis.declared_d3_seeds().values())
    ranges = [(6201, 6219), (6301, 6303), (6311, 6320), (6321, 6330),
              (6501, 6881), (20010, 20802)]
    ranges.extend((a, b + 1) for a, b in filter(None, d3_analysis.RESERVED_SEED_NAMESPACES.values()))
    for interval in registry["paper_b"] + registry["pending"]:
        require(type(interval) is list and len(interval) == 2, "bad half-open range")
        lo, hi = interval
        require(type(hi) is int and seed(lo) < hi <= 2**32, "bad half-open range")
        ranges.append((lo, hi))
    require(set(registry["paper_c"]) == set(REGISTRIES), "missing Paper C registry")
    for filename in REGISTRIES:
        raw = (adapter.REPO / "paperC/seeds" / filename).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == registry["paper_c"][filename], "Paper C pin drift")
        data = json.loads(raw)
        if filename == "registry_v1.json":
            blocks = data["paper_b"] + data["paper_c"]
            blocked.update(c["value"] for c in data["paper_c_claims"] if "value" in c)
        else:
            blocks = data["paper_c_real_reservations"].values()
        ranges.extend((b["lo"], b["hi"]) for b in blocks)
    return blocked, ranges


def build_manifest(starts, master, registry, registry_sha256):
    """Deterministic private roster. Reject a collision before freezing, never redraw a root."""
    blocked, ranges = _exclusions(registry, registry_sha256)

    def available(values):
        return (len(values) == len(set(values)) and blocked.isdisjoint(values)
                and all(not any(lo <= x < hi for lo, hi in ranges) for x in values))

    def reserve(values):
        require(available(values), "seed collision")
        blocked.update(values)

    seed(master)
    require(len(starts) == 56 and {s.node for s in starts} == set(TASKS), "expected 56 starts")
    reserve([master] + [seed(s.instance) for s in starts])
    batches = []
    for node in TASKS:
        group = sorted((s for s in starts if s.node == node), key=lambda s: s.instance)
        require(len(group) == 8, "eight starts per task")
        batch = []
        for i in _generator(master, "order", node).permutation(8):
            start = group[i]
            key = start.key
            require(valid_hash(start.start_sha256), "bad start digest")
            order = _generator(master, "cells", key).permutation(CELLS).tolist()
            streams = _generator(master, "caps", key).permutation(2).tolist()
            audits = _generator(master, "audits", key).integers(100_000_000, 200_000_000, size=10).tolist()
            reserve(audits)
            caps = {}
            for w, slot in zip((5, 40), streams):
                base = int(_generator(master, "verify", key, w).integers(300_000_000, 400_000_000))
                # D26 projects onto 32 bits. Select the first disjoint stream by a
                # fixed nonce rule before any calls, without changing cap assignment.
                for nonce in range(256):
                    stream = digest([SCHEMA, master, key, slot, nonce])
                    draws = [[manager_seed(stream, j, 0, rev) for rev in range(3)]
                             for j in range(1, CALLS + 1)]
                    flat = [x for trial in draws for x in trial]
                    if available(flat):
                        break
                else:
                    raise PilotStop("no disjoint proposer stream")
                reserve(flat)
                cell = SearchCell(start, f"F{w}", stream, base)
                pairs = [list(cell.verify_seeds(j)) for j in range(1, CALLS + 1)]
                reserve([x for pair in pairs for x in pair])
                caps[str(w)] = dict(slot=slot, nonce=nonce, stream=stream, manager=draws,
                                    verify_base=base, pairs=pairs)
            batch.append(dict(start=asdict(start), order=order, caps=caps, audits=audits))
        batches.append(batch)
    return dict(schema=SCHEMA, numpy=np.__version__, registry_sha256=registry_sha256,
                master=master, batches=batches)


def validate_manifest(manifest, pin, starts, master, registry, registry_sha256):
    """Pre-freeze replay only. Never search for nonces against a new inventory."""
    require(digest(manifest) == pin and manifest.get("registry_sha256") == registry_sha256,
            "pilot manifest or snapshot mismatch")
    require(pin == digest(build_manifest(starts, master, registry, registry_sha256)),
            "pilot manifest or replay mismatch")


def check_frozen_exclusions(raw, accepted_pin, current, current_pin):
    """Check new exclusions without assigning anything. Return the checked private copy.

    accepted_pin must come from independent acceptance of the exact canonical
    assignment against its original snapshot, not from the incoming bytes.
    current is the separately pinned complete exclusion inventory (not our
    own allocation). Neither pin nor completeness is authenticated here.
    """
    require(type(raw) is bytes and hashlib.sha256(raw).hexdigest() == accepted_pin,
            "frozen bytes mismatch")
    try:
        manifest = json.loads(raw)
        require(digest(manifest) == accepted_pin and manifest["schema"] == SCHEMA
                and valid_hash(manifest["registry_sha256"]), "invalid frozen assignment")
        blocked, ranges = _exclusions(current, current_pin)
        values = [seed(manifest["master"])]
        batches = manifest["batches"]
        require(len(batches) == len(TASKS), "missing frozen task")
        for task, group in zip(TASKS, batches):
            require(len(group) == 8, "missing frozen root")
            for root in group:
                require(root["start"]["node"] == task and len(root["audits"]) == 10
                        and set(root["caps"]) == {"5", "40"}, "invalid frozen root")
                values.append(seed(root["start"]["instance"]))
                values.extend(map(seed, root["audits"]))
                # Verify the streams actually used by the current harness, not
                # just a disjoint table. Never try another stream on mismatch.
                for cell in search_cells(root):
                    if cell.arm != "A5":  # S shares the same cap stream.
                        continue
                    cap = root["caps"][str(cell.W)]
                    require(len(cap["pairs"]) == len(cap["manager"]) == CALLS,
                            "missing frozen calls")
                    for j, (pair, draws) in enumerate(zip(cap["pairs"], cap["manager"]), 1):
                        require(pair == list(cell.verify_seeds(j)) and draws == [
                            manager_seed(cell.stream, j, 0, rev) for rev in range(3)
                        ], "frozen stream drift")
                        values.extend(map(seed, pair))
                        values.extend(map(seed, draws))
    except PilotStop:
        raise
    except (AttributeError, KeyError, TypeError, ValueError, OSError):
        raise PilotStop("invalid frozen assignment or exclusion inventory") from None
    require(len(values) == len(set(values)) == 45_417 and blocked.isdisjoint(values)
            and not any(lo <= x < hi for lo, hi in ranges for x in values),
            "frozen seed collision")
    return manifest


def search_cells(root, *, attempt=0):
    """Call on a validated private root, outside the search process."""
    require(sorted(root["order"]) == sorted(CELLS), "missing or repeated cell")
    start = Start(**root["start"])
    return tuple(SearchCell(start, name, root["caps"][name[1:]]["stream"],
                            root["caps"][name[1:]]["verify_base"], attempt) for name in root["order"])


class AnnouncedManager(adapter.LangGraphManager):
    """Change only the manager's view of the description. The worker spec stays frozen."""

    def __init__(self, cell):
        super().__init__(model="llamacpp/gemma4_31b", temperature=0.2, repetition=0,
                         proposal_schema="manager_proposal/v1", seed_key=cell.stream, transport_retry=None)
        self.cell = cell

    def propose_next_trial(self, status, memory_context, node_spec, *,
                           revision_feedback=None, revision_attempt=None):
        require(status.campaign_id == self.cell.key and node_spec.name == self.cell.start.node,
                "manager assignment drift")
        require(1 <= status.budget_index <= CALLS and revision_attempt in (None, 0, 1, 2), "unbound draw")
        message = f"\nCampaign budget: W = {self.cell.W} worker runs, at most 80 proposer calls."
        return super().propose_next_trial(status, memory_context,
                                          replace(node_spec, description=node_spec.description + message),
                                          revision_feedback=revision_feedback, revision_attempt=revision_attempt)


def reset_cell(cell, directory, constants, *, learned=None, harness=None, data_cache_root=None):
    """Build fresh run_real_campaign kwargs. No launch, resume or evidence approval here."""
    root = Path(harness or adapter.harness_root())
    node, instance = cell.start.node, cell.start.instance
    spec = adapter.load_registered_node(node, repo_root=root)
    directory = Path(directory) / cell.key
    directory.mkdir(exist_ok=False)
    node_dir = adapter.prepare_node_dir(node, directory / "node", spec=spec, harness=root,
                                        data_cache_root=data_cache_root)
    context = replace(adapter.node_context(node, node_dir, spec, constants), runs_total=cell.W)
    require(adapter.config_sha256(context.start_files) == cell.start.start_sha256, "start restoration failed")
    controller = adapter.build_controller(cell.arm, context, constants, learned=learned)
    if cell.arm == "LADDER":
        # Retain LADDER's keep carrier, action versions and skip display. Do
        # not change the D.3 controller's signed W argument or use d3=False.
        kwargs = controller.campaign_kwargs()
        kwargs.update(adapter.c3_budgets(cell.W, CALLS, CALLS))
    else:
        kwargs = controller.campaign_kwargs(W=cell.W, llm_cap=CALLS, trials=CALLS)
        kwargs["controller"] = VerificationLog(controller)
    kwargs.update(node_spec=spec, campaign_id=cell.key, memory_mode=adapter.MEMORY_MODE,
                  manager_mode="langgraph_manager", proposal_backend=AnnouncedManager(cell),
                  worker=adapter.LocalWorker(node_root=node_dir, artifact_dir=directory / "art",
                                             train_seed=instance, split_seed=instance),
                  verify_runs=2, verify_seed_base=cell.verify_base,
                  event_store=adapter._event_store(directory / "events.jsonl"),
                  records_path=directory / "ledger.jsonl")
    return kwargs


class VerificationLog:
    """Keep the original E2 action. Record counterfactual KG requests below four credits."""

    def __init__(self, policy):
        self.policy = policy

    def __getattr__(self, name):
        return getattr(self.policy, name)

    def decide(self, view, mask):
        if view.epoch != "E2":
            return self.policy.decide(view, mask)
        left = view.budget["worker_runs_remaining"]
        require(type(left) is int and left >= 0, "missing worker balance")
        decision = self.policy.decide(view, dict(mask, verify=mask["verify"] and left >= 4))
        if left < 4 and getattr(view.provisional, "delta_vs_best", None) is not None:
            # _verify_decision reads the cached plan only. No second forecast or worker call.
            funded = replace(view, budget=dict(view.budget, worker_runs_remaining=4))
            action, _ = self.policy._verify_decision(funded, dict(mask, verify=True))
            decision = replace(decision, detail={**decision.detail, "unfunded_verify": action == "verify"})
        return decision


@dataclass(frozen=True)
class Trial:
    """Values-free trace of one trial. False is a charged scientific failure."""
    draws: tuple[int, ...]
    status: str
    kept: bool = False
    requested: bool = False
    verification: tuple[tuple[str, int, bool], ...] = ()
    kept_sha256: str | None = None


def reconcile(cell, trials):
    """Reconstruct counts from ordered traces, independently of campaign counters."""
    calls = runs = failed = unfunded = verified = 0
    terminal = cell.start.start_sha256
    incumbent = False
    for index, row in enumerate(trials, 1):
        require(runs < cell.W and calls < CALLS, "action after exhaustion")
        require(type(row.kept) is bool and type(row.requested) is bool, "invalid decision flag")
        require(1 <= len(row.draws) <= 3 and calls + len(row.draws) <= CALLS, "invalid call count")
        expected = tuple(manager_seed(cell.stream, index, 0, rev) for rev in range(len(row.draws)))
        require(tuple(map(seed, row.draws)) == expected, "wrong proposer stream or revision")
        calls += len(row.draws)
        require(row.status in {"invalid", "skip", "duplicate", "failure", "valid"}, "unknown trial status")
        skipped = row.status in {"invalid", "skip"} or (row.status == "duplicate" and cell.arm == "A5")
        require(not (row.status == "skip" and cell.arm == "LADDER"), "S cannot screen")
        runs += int(not skipped)
        failed += int(row.status == "failure")
        valid = not skipped and row.status != "failure"
        require(valid or not row.kept, "kept non-result")
        require(not valid or incumbent or row.kept, "first valid result must be kept")
        require(not row.requested or (valid and incumbent and cell.arm == "A5"), "invalid verification request")
        if row.requested and cell.W - runs >= 4:
            expected_pairs = [(role, s) for role in ("candidate", "incumbent") for s in cell.verify_seeds(index)]
            require([(role, seed(s)) for role, s, ok in row.verification] == expected_pairs,
                    "missing or mispaired verification")
            require(all(type(ok) is bool for _, _, ok in row.verification), "unknown verify outcome")
            runs += 4
            verified += 1
            failed += sum(not ok for _, _, ok in row.verification)
        else:
            require(not row.verification, "unfunded or unrequested verification")
            unfunded += int(row.requested)
        require(valid_hash(row.kept_sha256) if row.kept else row.kept_sha256 is None,
                "keep digest mismatch")
        if row.kept:
            terminal = row.kept_sha256
            incumbent = True
    require(runs == cell.W or calls == CALLS, "incomplete campaign")
    return dict(cell=cell.key, terminal=terminal, worker_runs=runs, llm_calls=calls, failed=failed, verified=verified,
                unfunded=unfunded, filled=runs == cell.W, capped=calls == CALLS,
                ended_on="worker_runs" if runs == cell.W else "llm_call_cap")


def check_root(root, receipts, *, attempt=0):
    """Verify all four ordered cell traces and both endpoints before accepting one unit."""
    require(len(receipts) == 4, "incomplete root")
    costs = []
    for cell, receipt in zip(search_cells(root, attempt=attempt), receipts):
        counts = reconcile(cell, receipt["trials"])
        require(digest(counts) == digest(receipt["counts"]), "charge or cell identity mismatch")
        require(receipt["start"] == cell.start.start_sha256 and receipt["terminal"] == counts["terminal"],
                "endpoint mismatch")
        expected = [(endpoint, s) for endpoint in ("start", "terminal") for s in root["audits"]]
        actual = [(r["endpoint"], seed(r["seed"])) for r in receipt["audit"]]
        require(actual == expected and len(actual) == 20 and len(set(actual)) == 20, "audit pairing")
        for r in receipt["audit"]:
            require(r["cell"] == cell.key and r["config"] == receipt[r["endpoint"]]
                    and valid_hash(r["run_sha256"]) and r["valid"] is True, "audit binding")
        costs.append(counts)
    return costs
