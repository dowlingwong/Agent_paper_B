"""Desk projection for P1. No dispatch or write access to the scheduler.

A projected root is one unit. The private roster and trial records stay with
the trusted checker. Generic scheduler validation alone cannot clear P1.
"""
from dataclasses import asdict
from r1.batch import policy as batch
from .budget_pilot import TASKS, check_frozen_exclusions, digest, require, search_cells, validate_manifest
from .budget_pilot_policy import verified_usage


def project_roots(roster, pin, starts, master, registry, registry_pin, reservations):
    """Pre-freeze only: replay the original assignment before projection.

    reservations maps start keys to Compute's per-root host budgets. Neither
    audit draws nor private stream keys belong in the public child list.
    """
    validate_manifest(roster, pin, starts, master, registry, registry_pin)
    return _project(roster, reservations)


def project_frozen_roots(raw, accepted_pin, current, current_pin, reservations):
    """Trusted desk check only. No replay of assignment, no launch authority.

    Supply independently pinned canonical bytes and the latest complete
    inventory of other allocations. Keep the private map out of the ledger.
    """
    roster = check_frozen_exclusions(raw, accepted_pin, current, current_pin)
    return _project(roster, reservations)


def _project(roster, reservations):
    roots = []
    for group in roster["batches"]:
        for root in group:
            cells = search_cells(root)
            start = cells[0].start
            require(start.key in reservations, "missing reservation")
            host = reservations[start.key]
            require(set(host) == {"device_seconds", "cpu_seconds", "tokens",
                                  "reserved_charge", "currency"}, "host budget schema")
            roots.append(dict(
                root_id=start.key, task=start.node, seeds=[start.instance], arms=["F", "S"],
                budgets=dict(host, worker_runs=90, manager_calls=320),
                audit_policy=dict(required=True, paired=True, fresh_seeds=10, empty_allowed=False),
                children=[dict(arm=c.name[0], cap=c.W, action="search", repeat=0,
                               seed=start.instance) for c in cells]))
    require(len(roots) == len(reservations) == 56 and
            [r["task"] for r in roots] == [t for t in TASKS for _ in range(8)], "pilot roster")
    return roots


def check_stage(document, projected):
    """Structural check only. No inference of publication or retry authority."""
    local = batch.parse_manifest(document)
    data = local.data
    require(data["scope"]["paper"] == "B" and
            data["scope"]["stage_type"] == "paper_b_t0_budget_pilot", "wrong pilot scope")
    require(digest(data["roots"]) == digest(projected), "root or reservation drift")
    require(data["batch"] == dict(size=8, boundaries=["task"], concurrency=2), "batch policy")
    require(data["retry"] == dict(permission="one_infrastructure_retry",
            allowlist=["infrastructure_node", "infrastructure_card"],
            max_attempts=2, distinct_root_streak=2), "retry envelope")
    caps = data["accounting"]["caps"]
    require(caps.get("worker_runs") == 5040 and caps.get("manager_calls") == 17920,
            "stage search caps")
    return local


def check_completed(root, number, traces, forecasts, receipt):
    """Additional trusted check after generic validation, before accepting a unit.

    Each child checksum commits to its private JSON trace. No endpoint,
    score or per-seed result is returned to the scheduler.
    """
    usage, short = verified_usage(root, traces, number, forecasts)
    cells = search_cells(root, attempt=number)
    start = cells[0].start
    order = [batch.child_key(dict(arm=c.name[0], cap=c.W, action="search",
                                  repeat=0, seed=start.instance)) for c in cells]
    require(receipt["root_id"] == start.key and receipt["task"] == start.node
            and type(receipt["attempt"]) is int and receipt["attempt"] == number + 1
            and receipt["status"] in {"complete", "scientific_failure"}
            and receipt["order"] == order, "unit identity")
    require(receipt["start_hash"] == receipt["restore_hash"] == start.start_sha256
            and receipt["seed_sets"] == [[start.instance, *root["audits"]]] * 4,
            "restore or audit mismatch")
    require(receipt["checksums"] == {k: trace_digest(t) for k, t in zip(order, traces)},
            "child trace mismatch")
    require(receipt["resources"]["worker_runs"] == sum(u.runs for u in usage)
            and receipt["resources"]["manager_calls"] == sum(u.calls for u in usage),
            "search charge mismatch")
    return usage, short


def trace_digest(trace):
    return digest(dict(trace, trials=[asdict(t) for t in trace["trials"]]))
