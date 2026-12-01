"""Desk-safe roster, decision extraction and analysis for the digits E2 pilot."""

from __future__ import annotations

from collections import Counter
import hashlib
import json
import math
import statistics

import numpy as np

from r1.c3 import d3_analysis, features
from r1.c3.prior_model import Forecast
from .guarded_first_accept import AUDIT_START as B_AUDIT_START, INSTANCE_SEEDS as B_ROOTS, MEASUREMENT_A_AUDITS
from .relevance import _summarise

NODE = "digits_mlp"
ROOTS = range(54_000, 54_060)
AUDITS = range(10_500_000, 10_560_000)
AUDIT_STRIDE = 1_000
BOOTSTRAP_KEY = 61_111
BANDS = (.25, .5, 1.)
W, N, K = 20, 80, 10
# Each raw trial spends at least one proposer call. This guard adds no stopping rule.
TRIAL_CAP = N
SIGMA = .006613322803772441
C1_REGRET_SIGMA_D = .137205
PILOT_RESERVATIONS = {
    "digits_e2_roots": ("paperc_instances", ROOTS.start, ROOTS.stop),
    "digits_e2_audits": ("paperc_audits", AUDITS.start, AUDITS.stop),
    "digits_e2_bootstrap": ("paperc_train_seeds", BOOTSTRAP_KEY, BOOTSTRAP_KEY + 1),
}
OTHER_REAL_RESERVATIONS = {
    "measure_b_roots": ("paperc_guarded_first_instances", min(min(s) for s in B_ROOTS.values()),
                        max(max(s) for s in B_ROOTS.values()) + 1),
    "measure_a_audits": ("paperc_audits", MEASUREMENT_A_AUDITS.start, MEASUREMENT_A_AUDITS.stop),
    "measure_b_audits": ("paperc_audits", B_AUDIT_START, B_AUDIT_START + K * sum(map(len, B_ROOTS.values()))),
    "digits_later_development": ("paperc_instances", 54_100, 56_000),
    "digits_prospective_roots": ("paperc_instances", 58_000, 59_000),
    "digits_prospective_audits": ("paperc_audits", 10_600_000, 10_610_000),
    "digits_restore_key": ("paperc_rng_keys", 60_111, 60_112),
    "digits_fork_draw_key": ("paperc_rng_keys", 60_112, 60_113),
    "digits_continuation_key": ("paperc_rng_keys", 60_113, 60_114),
}


def record_reservations() -> dict:
    return {name: {"parent": parent, "lo": lo, "hi": hi}
            for name, (parent, lo, hi) in (OTHER_REAL_RESERVATIONS | PILOT_RESERVATIONS).items()}


def _overlap(a, b) -> bool:
    return a["lo"] < b["hi"] and b["lo"] < a["hi"]


def extend_registry(base: bytes, addition: bytes) -> dict:
    data, extension = json.loads(base), json.loads(addition)
    if (data.get("schema") != "paperc_seed_registry/v1" or
            extension.get("schema") != "paperc_e2_seed_registry_extension/v1" or
            "paper_c_real_reservations" in data):
        raise ValueError("unexpected base or extension seed registry schema")
    return {**data, "paper_c_real_reservations": extension["paper_c_real_reservations"]}


def check_registry(data: dict) -> None:
    reservations = data["paper_c_real_reservations"]
    if any(reservations.get(name) != item for name, item in record_reservations().items()):
        raise ValueError("published registry lacks the exact Paper C reservations")
    parents = {b["name"]: b for b in data["paper_c"]}
    recorded = next(c for c in data["paper_c_claims"] if c["name"] == "esyn_rng_root")
    reserved = {f"Paper B {b['name']}": b for b in data["paper_b"]}
    reserved.update({f"Paper C RNG {c['name']}": {"lo": c["value"], "hi": c["value"] + 1}
                     for c in data["paper_c_claims"] if "value" in c})
    reserved.update({name: {"lo": bounds[0], "hi": bounds[1] + 1}
                     for name, bounds in d3_analysis.RESERVED_SEED_NAMESPACES.items() if bounds is not None})
    reserved["D.3 vary verify"] = {"lo": 20_010, "hi": 20_802}
    # E-SYN campaign IDs and instance labels are simulator identifiers. Its
    # nominal audit labels are nevertheless explicitly reserved here.
    audit_parent = parents["paperc_audits"]["lo"]
    start, stop = recorded["index_ranges"]["recorded"]
    reserved["E-SYN nominal audit labels"] = {"lo": audit_parent + K * start, "hi": audit_parent + K * stop}
    historical = d3_analysis.sweep_instance_seed_universe().union(*d3_analysis.declared_d3_seeds().values())
    for name in PILOT_RESERVATIONS:
        block = reservations[name]
        parent = parents[block["parent"]]
        if not parent["lo"] <= block["lo"] < block["hi"] <= parent["hi"]:
            raise ValueError(f"{name} outside its registry parent")
        others = (reserved | {f"parent {k}": v for k, v in parents.items() if k != block["parent"]}
                  | {k: v for k, v in reservations.items() if k != name})
        for other, interval in others.items():
            if _overlap(block, interval):
                raise ValueError(f"{name} overlaps {other}")
        if any(block["lo"] <= seed < block["hi"] for seed in historical):
            raise ValueError(f"{name} overlaps C(a)'s Sweep 1 roster or a declared D.3 seed")


def campaign_id(seed: int) -> str:
    return f"pc-digits-e2-{NODE}__s{seed}"


def d26(campaign: str, trial: int, revision: int, repetition: int = 0) -> int:
    key = f"{campaign}|{trial}|{repetition}|{revision}"
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:4], "big")


def manifest(data: dict) -> dict:
    check_registry(data)
    if data["paper_c_campaign_prefix"] != "pc-":
        raise ValueError("campaign namespace changed")
    roots = []
    used = set()
    for i, seed in enumerate(ROOTS):
        ident = campaign_id(seed)
        proposals = [[d26(ident, trial, rev) for rev in range(3)] for trial in range(1, TRIAL_CAP + 1)]
        for trial_keys in proposals:
            for key in trial_keys:
                if key in used:
                    raise ValueError("duplicate D26 proposer key in the pilot")
                used.add(key)
        first = AUDITS.start + i * AUDIT_STRIDE
        roots.append({"node": NODE, "campaign_id": ident, "instance_seed": seed,
                      "train_seed": seed, "split_seed": seed, "audit_joint_seeds": list(range(first, first + K)),
                      "proposer_seeds_by_trial_and_revision": proposals, "exploration": None})
    d3 = ((f"{node}__s{seed}", rep) for node in d3_analysis.NODES
          for seed in d3_analysis.INSTANCE_SEEDS for rep in (0, 1))
    smoke = (("openml_climate__s" + str(seed), rep) for seed in d3_analysis.SMOKE_SEEDS for rep in (0, 1))
    b = ((f"pc-guarded-first-{node}__s{seed}", 0) for node, seeds in B_ROOTS.items() for seed in seeds)
    for ident, rep in (*d3, *smoke, *b):
        if any(d26(ident, trial, rev, rep) in used for trial in range(1, N + 1) for rev in range(3)):
            raise ValueError(f"pilot D26 proposer key collides with {ident} repetition {rep}")
    return {"roots": roots, "bootstrap_key": BOOTSTRAP_KEY, "audit_stride": AUDIT_STRIDE}


def canonical(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def prior(constants: bytes) -> dict:
    row = json.loads(constants)["nodes"][NODE]
    digest = hashlib.sha256(constants).hexdigest()
    fit = Forecast(tuple(row["A1"]), "G2/digits/A1", digest, 0)
    pi, mu, tau = fit.moments(SIGMA, tau_floor_z=.15)
    if pi != 0 or row["sigma_node"] != SIGMA:
        raise ValueError("G2 digits prior or comparison scale differs")
    return {"version": fit.version, "sha256": digest, "mu": mu, "tau": tau, "sigma_cmp": SIGMA}


def posterior(delta: float, policy: dict) -> float:
    mu, tau, sigma = (policy[k] for k in ("mu", "tau", "sigma_cmp"))
    return mu + tau**2 / (tau**2 + sigma**2) * (delta - mu)


def extract(rows: list[dict], events: list[dict], start: float, policy: dict, root: dict) -> tuple[list, dict]:
    """Join all root trials to pre-action observations. Keep invalid rows in coverage."""
    chunks = {}
    endings = []
    campaign = root["campaign_id"]
    for event in events:
        if event["campaign_id"] != campaign:
            raise ValueError("foreign campaign event")
        kind, payload, ident = event["event_type"], event["payload"], event.get("trial_id")
        if kind == "campaign_completed":
            endings.append(payload["records_written"])
        if ident is not None:
            chunks.setdefault(ident, {}).setdefault(kind, []).append(payload)
    if endings != [len(rows)] or set(chunks) != {r["trial_id"] for r in rows}:
        raise ValueError("missing, duplicate or unjoined trial events")
    observed, runs, calls = [], 0, 0
    incumbent = start
    for i, row in enumerate(rows, 1):
        ident = f"{campaign}-trial-{i:03d}"
        if (row["trial_id"] != ident or row["budget_index"] != i or
                row["current_best_before"] != incumbent or row["campaign_id"] != campaign):
            raise ValueError("guarded-first ledger continuity or incumbent mismatch")
        trail = chunks[ident]
        requests = trail.get("llm_call", [])
        keys = root["proposer_seeds_by_trial_and_revision"][i - 1]
        if (not 1 <= len(requests) <= len(keys)
                or [p.get("seed") for p in requests] != keys[:len(requests)]
                or any(p.get("cache_prompt") is not False for p in requests)):
            raise ValueError("missing or inconsistent D26 call telemetry")
        used = features.row_worker_runs(row)
        if used not in (0, 1):
            raise ValueError("unexpected worker charge")
        runs += used
        calls += len(requests)
        decision = row["decision"]
        raw_value = (row.get("parsed_metrics") or {}).get("val_score")
        value = raw_value if type(raw_value) in (float, int) and math.isfinite(raw_value) else None
        record = {"trial": i, "decision": decision, "candidate_runs_remaining": W - runs,
                  "manager_calls_remaining": N - calls, "incumbent": incumbent, "candidate": value,
                  "proposal_calls": len(requests), "candidate_worker_runs": used}
        failure = row.get("failure_category")
        if requests[-1].get("parse_ok") is False:
            if decision in ("kept", "discarded"):
                raise ValueError("unparsed proposal reached a legal E2 decision")
            record.update(exclusion="proposal_parse_failure", exit_stage="proposal", m_hat=None)
        elif decision == "skipped" or str(row.get("worker_mode", "")).endswith("_precheck"):
            reason = ((row.get("extra") or {}).get("control") or {}).get("reason") or failure
            record.update(exclusion=f"precondition:{reason or decision}", exit_stage="E1", m_hat=None)
        elif decision == "failed_invalid":
            record.update(exclusion=f"invalid:{failure or 'unspecified'}", exit_stage="worker", m_hat=None)
        elif decision in ("kept", "discarded"):
            novelty = trail.get("edit_novelty", [])
            e2 = [e for e in trail.get("control_decision", []) if e["epoch"] == "E2"]
            if len(novelty) != 1 or len(e2) != 1 or not used or value is None:
                raise ValueError("valid comparison lacks a finite candidate, novelty or E2 context")
            flags, mask = novelty[0], e2[0]["mask"]
            if e2[0]["action"] != "continue" or e2[0]["llm_calls"]:
                raise ValueError("unexpected controller action at E2")
            exclusion = ("incumbent_repeat" if flags["config_equals_incumbent"] else
                         "effective_noop" if flags["active_config_equals_incumbent"] else None)
            if not mask.get("continue"):
                raise ValueError("fixed E2 control flow was unavailable")
            delta = value - incumbent
            meta = (row.get("extra") or {}).get("keep_rule") or {}
            m_hat = posterior(delta, policy) if meta.get("applied") is True else None
            expected_prior = {"mu": policy["mu"], "tau": policy["tau"],
                              "sigma": policy["sigma_cmp"], "source": policy["sha256"]}
            if m_hat is not None and (meta.get("version") != "bayes_threshold/v1"
                                      or any(meta.get("prior", {}).get(k) != v for k, v in expected_prior.items())
                                      or meta["delta_hat"] != delta
                                      or decision != ("kept" if m_hat > 0 else "discarded")):
                raise ValueError("logged action does not match the pinned E2 posterior")
            if exclusion and decision == "kept":
                raise ValueError("an effectively unchanged candidate became the incumbent")
            record.update(delta_hat=delta, m_hat=m_hat, exclusion=exclusion, exit_stage="E2",
                          legal_actions=["keep", "discard"] if exclusion is None else ["discard"],
                          forecast=policy, effective_config_sha256=flags["effective_config_sha256"])
            if decision == "kept":
                incumbent = value
        else:
            raise ValueError(f"unexpected trial disposition: {decision}")
        observed.append(record)
    if not (0 <= runs <= W and 1 <= calls <= N and len(rows) <= TRIAL_CAP):
        raise ValueError("unexpected trial, worker or call charges")
    if runs == W:
        end = "candidate_run_cap"
    elif calls == N:
        end = "manager_call_cap"
    else:
        raise ValueError("root ended without a declared terminal condition")
    return observed, {"candidate_runs": runs, "manager_calls": calls, "end": end}


def _median_bootstrap(by_root: list[list[float]]) -> dict:
    rng = np.random.default_rng(BOOTSTRAP_KEY)
    draws = []
    undefined = 0
    for indices in rng.integers(len(by_root), size=(9_999, len(by_root))):
        values = [value for i in indices for value in by_root[i]]
        if values:
            draws.append(statistics.median(values))
        else:
            undefined += 1
    values = [x for edges in by_root for x in edges]
    return {"median": statistics.median(values) if values else None,
            "interval": np.quantile(draws, [.025, .975]).tolist() if not undefined else None,
            "undefined_draws": undefined, "draw_count": 9_999,
            "roots_in_frame": len(by_root), "edges": len(values)}


def summarize(records: list[dict], expected=ROOTS) -> dict:
    """Summarize complete independent pilot roots, including roots with zero eligible E2s."""
    seen, forecasts, clusters, roots, all_stakes = set(), [], [], [], []
    exclusions, trials, remaining, truncation = Counter(), Counter(), Counter(), Counter()
    missing_trial, missing_remaining = Counter(), Counter()
    coverage, missing, retained, audited = 0, 0, 0, 0
    starts = set()
    for root in sorted(records, key=lambda x: x["seed"]):
        seed = root["seed"]
        if seed in seen or root["node"] != NODE or seed not in expected:
            raise ValueError("duplicate, foreign or out-of-roster root")
        starts.add(root["start_config"])
        seen.add(seed)
        root_stakes, eligible = [], 0
        edges = {e["trial"]: e for e in root["kept"]}
        if len(edges) != len(root["kept"]):
            raise ValueError("duplicate retained audit edge")
        for trial in root["trials"]:
            i = trial["trial"]
            if trial["exclusion"] is not None:
                exclusions[trial["exclusion"]] += 1
                continue
            eligible += 1
            coverage += 1
            trials[i] += 1
            remaining[trial["candidate_runs_remaining"]] += 1
            m = trial["m_hat"]
            if m is None or not math.isfinite(m):
                missing += 1
                missing_trial[i] += 1
                missing_remaining[trial["candidate_runs_remaining"]] += 1
            else:
                forecasts.append(m / SIGMA)
                clusters.append((NODE, seed, root["start_config"]))
            if trial["decision"] == "kept":
                retained += 1
                edge = edges.pop(i, {})
                delta = edge.get("delta_audit")
                if edge.get("k") == K and delta is not None and math.isfinite(delta):
                    audited += 1
                    root_stakes.append((i, delta / root["sigma_d"]))
        if edges:
            raise ValueError("unjoined audit edges")
        all_stakes.append(root_stakes)
        roots.append({"seed": seed, "eligible": eligible, **root["charges"]})
        truncation[root["charges"]["end"]] += 1
    if len(starts) > 1:
        raise ValueError("pilot roots did not share a starting configuration")
    is_complete = seen == set(expected) and not missing and retained == audited
    # Missing forecasts remain in the denominator; neither their unknown band
    # membership nor the result of a complete-case fit may decide disposition.
    est = _summarise(forecasts, np.ones(len(forecasts)), clusters, BANDS).to_dict()
    est["n_eligible"] = coverage
    est["eligible_clusters"] = sum(bool(r["eligible"]) for r in roots)
    if missing:
        est["shares"] = dict.fromkeys(est["shares"])
        est["intervals"] = dict.fromkeys(est["intervals"])
        est["se"] = dict.fromkeys(est["se"])
        est["status"] = "forecast coverage incomplete"
    stake = _median_bootstrap([[d for _, d in e] for e in all_stakes]) if all_stakes else None
    post_first = [d for e in all_stakes for i, d in e if i > 1]
    stake_pass = C1_REGRET_SIGMA_D >= .1 or (stake and stake["median"] is not None and stake["median"] >= .5)
    point, interval = est["shares"]["0.5"], est["intervals"]["0.5"]
    disposition = "relevance unevaluated"
    if is_complete and interval is not None:
        if interval[1] < .10 or not stake_pass:
            disposition = "stop"
        elif point >= .10 and interval[0] >= .05:
            disposition = "relevance pass"
    return {"disposition": disposition, "root_coverage": [len(seen), len(expected)],
            "roots": roots, "zero_eligible_roots": sum(not r["eligible"] for r in roots),
            "coverage_complete": is_complete, "bands": est, "missing_forecasts": missing,
            "eligible_by_trial": dict(trials), "eligible_by_runs_remaining": dict(remaining),
            "missing_forecasts_by_trial": dict(missing_trial),
            "missing_forecasts_by_runs_remaining": dict(missing_remaining),
            "root_end_counts": dict(truncation), "exclusions": dict(exclusions),
            "stakes": stake, "post_first_median_sigma_d": statistics.median(post_first) if post_first else None,
            "stakes_coverage": [audited, retained], "frozen_c1_regret_sigma_d": C1_REGRET_SIGMA_D}
