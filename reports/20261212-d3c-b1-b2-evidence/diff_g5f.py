"""Differential check: published-main G.5 featurizer vs D3C-B1 task tip.

Synthetic G.5-shaped ledgers only; no project labels, sealed paths or hosts.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import random
from pathlib import Path

BASE = Path("/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/orient-current-main/sweep2/t1_tasl/g5_features.py")
TIP = Path("/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-bundle-b1-b2-20261212/sweep2/t1_tasl/g5_features.py")
OUT = Path("/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-b1-diff-fuzz-result.json")
N = 30_000
SEED = 20261212


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def same(left, right) -> bool:
    if isinstance(left, float) and isinstance(right, float) and math.isnan(left) and math.isnan(right):
        return True
    if isinstance(left, dict) and isinstance(right, dict):
        return list(left) == list(right) and all(same(left[key], right[key]) for key in left)
    if isinstance(left, (list, tuple)) and isinstance(right, (list, tuple)):
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    return left == right


def outcome(module, ledger, kwargs):
    try:
        value = module.featurize_ledger(ledger, **kwargs)
        return ("ok", value)
    except Exception as exc:  # noqa: BLE001 - differential check records the exact refusal
        return ("error", type(exc).__name__, str(exc))


def make_ledger(rng: random.Random):
    baseline_state = rng.choice(["B", "base", "0" * 64])
    baseline_raw = rng.choice([baseline_state + "r", "1" * 64, None])
    best = rng.choice([0.4, 0.5, 0.7])
    ledger = [{"schema": "trackg_v2_diff_campaign_ledger/v1", "step": 0, "decision": "baseline",
               "runs": [{"executed": True, "code_state_sha256": baseline_state,
                         "code_state_raw_sha256": baseline_raw}],
               "final_outcome": {"kind": "ok", "value": best}, "best_after": best}]
    incumbent = baseline_state
    evaluated = {baseline_state}
    decisions = ["kept", "discarded", "discarded_divergent", "not_run_inert", "not_run_duplicate",
                 "invalid_proposal", "not_run_refused", "infrastructure_failure_final"]
    steps = rng.randint(1, 20)
    for step in range(1, steps + 1):
        decision = rng.choice(decisions)
        state = rng.choice([incumbent, f"C{step}", rng.choice(sorted(evaluated))])
        raw = rng.choice([state + "r", "2" * 64, None])
        entry = {"schema": "trackg_v2_diff_campaign_ledger/v1", "step": step,
                 "decision": decision, "manager_call": {"usage": {}}, "runs": []}
        if decision in {"kept", "discarded", "discarded_divergent", "infrastructure_failure_final"}:
            entry["runs"] = [{"executed": True, "code_state_sha256": state,
                              "code_state_raw_sha256": raw,
                              "diff": {"code_state_sha256": state, "code_state_raw_sha256": raw}}]
            evaluated.add(state)
            if decision == "kept":
                incumbent = state
                best = min(0.99, best + 0.01)
        elif decision in {"not_run_inert", "not_run_duplicate"}:
            entry["runs"] = [{"executed": False, "diff": {"code_state_sha256": state,
                                                              "code_state_raw_sha256": raw}}]
        elif decision == "not_run_refused":
            entry["runs"] = [{"executed": False, "diff": {"code_state_sha256": None}}]
        elif rng.random() < 0.5:
            entry["runs"] = []
        if rng.random() < 0.03:
            entry["best_after"] = float("nan")
        else:
            entry["best_after"] = best
        ledger.append(entry)
    if rng.random() < 0.03 and len(ledger) > 2:
        del ledger[rng.randint(1, len(ledger) - 1)]
    return ledger


def main():
    base = load("g5_features_base", BASE)
    tip = load("g5_features_tip", TIP)
    assert base.FEATURIZER == tip.FEATURIZER
    assert base.FEATURES_V3 == tip.FEATURES_V3
    assert base.T1_NODE_INFO == tip.T1_NODE_INFO
    assert base.describe() == tip.describe()
    rng = random.Random(SEED)
    counts = {"ok": 0, "error": 0}
    mismatches = []
    digest = hashlib.sha256()
    for index in range(N):
        ledger = make_ledger(rng)
        kwargs = {"node": "mlab_imdb", "spec_suite": "mlagentbench", "sign": 1.0,
                  "sigma_node": 0.05, "budget_w": rng.choice([5, 20, 20, 20]),
                  "w_semantics": "manager_calls", "memory_mode": rng.choice(["history", "none"])}
        left = outcome(base, ledger, kwargs)
        right = outcome(tip, ledger, kwargs)
        if not same(left, right):
            mismatches.append({"index": index, "base": left, "tip": right, "ledger": ledger, "kwargs": kwargs})
            if len(mismatches) >= 3:
                break
        counts[left[0]] += 1
        digest.update(json.dumps(left, sort_keys=True, default=str).encode())
    result = {"schema": "d3c_b1_g5_differential_fuzz/v1", "seed": SEED, "cases": N,
              "base": str(BASE), "tip": str(TIP), "counts": counts,
              "outcome_stream_sha256": digest.hexdigest(), "mismatches": mismatches,
              "verdict": "IDENTICAL" if not mismatches and sum(counts.values()) == N else "DIFFERENT"}
    OUT.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "mismatches"}, sort_keys=True))
    if mismatches:
        print(json.dumps(mismatches[0], indent=1, sort_keys=True))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
