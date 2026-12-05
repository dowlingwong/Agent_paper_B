"""Frozen seed, eligibility, and audit contracts for the digits E2 forks."""

from __future__ import annotations

from fractions import Fraction
import math
from statistics import mean, variance

from . import e2_aa as aa
from . import e2_pilot as pilot

PREFIX = "pc-digits-e2-fork"
ROOTS = range(54_072, 54_096)
# First collision-free D26 namespace for each root when allocated in seed order.
CAMPAIGN_VARIANTS = (2, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 1, 4, 2, 3, 1, 2, 1, 1, 1, 1, 3, 7, 4)
WORKER = range(56_000, 56_048)
AUDITS = range(10_560_000, 10_560_480)
DRAW_KEY = 60_112
CONTINUATION_KEY = 60_113
REPETITIONS = (2 * CONTINUATION_KEY, 2 * CONTINUATION_KEY + 1)
ACTIONS = ("keep", "discard")
LIMITS = {
    "reference": {"manager_calls_total": 1_920, "cpu_executions_total": 504},
    "fork": {"manager_calls_total": 7_680, "cpu_executions_total": 3_840},
}
TOTAL = {key: sum(phase[key] for phase in LIMITS.values()) for key in LIMITS["reference"]}
AUDIT_ROLES = ("terminal_keep", "terminal_discard", "candidate", "incumbent")


def manifest(base: bytes, addition: bytes) -> dict:
    registry = pilot.extend_registry(base, addition)
    a03 = pilot.manifest(registry)
    earlier_aa = aa.manifest(base, addition)
    reservations = registry["paper_c_real_reservations"]
    parents = {item["name"]: item for item in registry["paper_c"]}
    prior_keys = {item["value"] for item in registry["paper_c_claims"] if "value" in item}
    d3 = pilot.d3_analysis
    historical = d3.sweep_instance_seed_universe().union(*d3.declared_d3_seeds().values())
    d3_intervals = [range(bounds[0], bounds[1] + 1) for bounds in d3.RESERVED_SEED_NAMESPACES.values()
                    if bounds is not None]
    start, stop = next(item for item in registry["paper_c_claims"]
                       if item["name"] == "esyn_rng_root")["index_ranges"]["recorded"]
    nominal_audits = range(parents["paperc_audits"]["lo"] + pilot.K * start,
                           parents["paperc_audits"]["lo"] + pilot.K * stop)

    for name, key in (("digits_fork_draw_key", DRAW_KEY), ("digits_continuation_key", CONTINUATION_KEY)):
        if reservations[name] != {"lo": key, "hi": key + 1, "parent": "paperc_rng_keys"} or key in prior_keys:
            raise ValueError(f"{name} conflicts with its registry binding")
    numeric = [*ROOTS, *WORKER, *AUDITS, DRAW_KEY, CONTINUATION_KEY]
    if len(set(numeric)) != len(numeric):
        raise ValueError("fork numeric roles overlap")
    for seeds, parent, allowed in ((ROOTS, "paperc_instances", None), (WORKER, "paperc_instances", None),
                                   (AUDITS, "paperc_audits", None),
                                   ((DRAW_KEY,), "paperc_rng_keys", "digits_fork_draw_key"),
                                   ((CONTINUATION_KEY,), "paperc_rng_keys", "digits_continuation_key")):
        excluded = [*registry["paper_b"], *(p for name, p in parents.items() if name != parent),
                    *(item for name, item in reservations.items() if name != allowed)]
        for seed in seeds:
            if (not aa._contains(parents[parent], seed) or seed in historical or seed in prior_keys
                    or seed in aa.ROOTS or seed in aa.VARY_VERIFY or seed in nominal_audits
                    or any(seed in block for block in d3_intervals)
                    or any(aa._contains(block, seed) for block in excluded)):
                raise ValueError(f"fork numeric seed {seed} overlaps a registered use")

    def calls(campaign, repetition):
        return [[pilot.d26(campaign, trial, revision, repetition) for revision in range(3)]
                for trial in range(1, pilot.N + 1)]

    roots = []
    for i, (seed, variant) in enumerate(zip(ROOTS, CAMPAIGN_VARIANTS, strict=True)):
        ident = f"{PREFIX}-v{variant}-{pilot.NODE}__s{seed}"
        replicates = []
        for j, repetition in enumerate(REPETITIONS):
            offset = 2 * i + j
            worker = WORKER[offset]
            first = AUDITS.start + pilot.K * offset
            replicates.append({"repetition": repetition, "train_seed": worker, "split_seed": seed,
                               "audit_joint_seeds": list(range(first, first + pilot.K)),
                               "proposer_seeds_by_trial_and_revision": calls(ident, repetition)})
        roots.append({"node": pilot.NODE, "campaign_id": ident, "instance_seed": seed,
                      "train_seed": seed, "split_seed": seed, "repetition": 0, "exploration": None,
                      "proposer_seeds_by_trial_and_revision": calls(ident, 0), "replicates": replicates})

    def flattened(roster):
        return [key for root in roster for trial in root["proposer_seeds_by_trial_and_revision"] for key in trial]

    keys = flattened(roots) + flattened([rep for root in roots for rep in root["replicates"]])
    aa._check_keys(registry, keys, a03)
    if set(keys).intersection(flattened(earlier_aa["roots"])):
        raise ValueError("fork proposer key overlaps A/A")
    return {"schema": "paperc_e2_fork_seed_manifest/v1", "roots": roots, "draw_key": DRAW_KEY,
            "draw_numpy": aa.DRAW_NUMPY, "continuation_key": CONTINUATION_KEY,
            "registry_sha256": aa.sha(base), "extension_sha256": aa.sha(addition)}


def selection(eligible: dict[int, tuple[int, ...]], reference_seal: str) -> dict:
    if set(eligible) != set(ROOTS):
        raise ValueError("eligibility must cover every fixed reference")
    for points in eligible.values():
        if (any(type(t) is not int or not 1 <= t <= pilot.N for t in points)
                or tuple(sorted(set(points))) != points):
            raise ValueError("eligible trial indices must be unique, sorted and in range")
    if aa.np.__version__ != aa.DRAW_NUMPY:
        raise ValueError(f"fork draw requires NumPy {aa.DRAW_NUMPY}")
    qualified = [seed for seed in ROOTS if eligible[seed]]
    size = min(24, len(qualified))
    rng = aa.np.random.Generator(aa.np.random.PCG64(DRAW_KEY))
    sampled = sorted(int(seed) for seed in rng.choice(qualified, size=size, replace=False)) if size else []
    selected = []
    for seed in sampled:
        probability = Fraction(size, len(qualified) * len(eligible[seed]))
        selected.append({"seed": seed, "trial": int(rng.choice(eligible[seed])),
                         "p_select": [probability.numerator, probability.denominator],
                         "selection_weight": [probability.denominator, probability.numerator],
                         "eligible_points": len(eligible[seed])})
    return {"reference_seal_sha256": reference_seal, "eligible_roots": len(qualified),
            "shortfall": 24 - size, "points": selected}


def paired_rows(rows: list[dict], point: dict, snapshot_sha: str, root: dict) -> list[dict]:
    """Require the complete four-way audit join before calculating differences."""
    repetitions = {rep["repetition"]: rep["audit_joint_seeds"] for rep in root["replicates"]}
    by_key = {(row["repetition"], row["role"]): row for row in rows}
    expected = {(rep, role) for rep in repetitions for role in AUDIT_ROLES}
    if set(by_key) != expected or len(rows) != len(expected):
        raise ValueError("audit join is missing, duplicated or foreign")
    for row in rows:
        values = row["scores"]
        if (row["seed"] != point["seed"] or row["trial"] != point["trial"]
                or row["snapshot_sha256"] != snapshot_sha or row["p_select"] != point["p_select"]
                or row["audit_seeds"] != repetitions[row["repetition"]] or len(values) != pilot.K
                or any(type(value) not in (int, float) or not math.isfinite(value) for value in values)):
            raise ValueError("audit join has unmatched identities, propensity or incomplete scores")
    summaries = []
    for rep in repetitions:
        keep, discard, candidate, incumbent = (by_key[rep, role]["scores"] for role in AUDIT_ROLES)
        q = mean(k - d for k, d in zip(keep, discard, strict=True))
        immediate = mean(c - i for c, i in zip(candidate, incumbent, strict=True))
        summaries.append({"repetition": rep, "q": q, "immediate": immediate, "d": q - immediate})
    return summaries


def variation(points: list[dict]) -> dict:
    return {field: {
        "between_roots": variance([mean(rep[field] for rep in point["replicates"]) for point in points])
        if len(points) > 1 else None,
        "within_fork": mean(variance([rep[field] for rep in point["replicates"]]) for point in points)
        if points else None,
    } for field in ("q", "immediate", "d")}
