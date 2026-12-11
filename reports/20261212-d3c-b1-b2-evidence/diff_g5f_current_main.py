"""Differential check: current published main vs D3C-B1 candidate.

The only permitted differences are the two intentionally restored G.5 STOP
message texts required by D3C-B1. Synthetic G.5-shaped ledgers only.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
from pathlib import Path

ROOT = Path("/Users/wongdowling/Documents/agent_paper_B-workers/local")
HELPER = ROOT / ".scratch/d3c-b1-b2-report-20261212/reports/20261212-d3c-b1-b2-evidence/diff_g5f.py"
BASE = ROOT / ".local-round/round-main-88821f86/sweep2/t1_tasl/g5_features.py"
TIP = ROOT / ".scratch/d3c-bundle-b1-b2-20261212/sweep2/t1_tasl/g5_features.py"
OUT = ROOT / ".scratch/d3c-b1-b2-report-20261212/reports/20261212-d3c-b1-b2-evidence/diff-g5f-current-main-result.json"
N = 30_000
SEED = 20261212


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


helper = load("d3c_b1_fuzz_helper", HELPER)
base = load("g5_features_current_main", BASE)
tip = load("g5_features_b1_candidate", TIP)
assert base.FEATURIZER == tip.FEATURIZER
assert base.FEATURES_V3 == tip.FEATURES_V3
assert base.T1_NODE_INFO == tip.T1_NODE_INFO
assert base.describe() == tip.describe()


def expected_text_restoration(left, right) -> bool:
    if not (isinstance(left, tuple) and isinstance(right, tuple) and len(left) == len(right) == 3):
        return False
    if left[0] != "error" or right[0] != "error" or left[1] != right[1]:
        return False
    old, new = left[2], right[2]
    if old == "the baseline line has no text code state or no finite value" and \
            new == "the baseline line has no code state or no finite value":
        return True
    if old.startswith("ledger step ") and old.endswith(" ran without a text code state") and \
            new == old.replace("without a text code state", "without a code state"):
        return True
    return False


def main():
    rng = random.Random(SEED)
    counts = {"ok": 0, "error": 0}
    expected = 0
    unexpected = []
    digest = hashlib.sha256()
    for index in range(N):
        ledger = helper.make_ledger(rng)
        kwargs = {"node": "mlab_imdb", "spec_suite": "mlagentbench", "sign": 1.0,
                  "sigma_node": 0.05, "budget_w": rng.choice([5, 20, 20, 20]),
                  "w_semantics": "manager_calls", "memory_mode": rng.choice(["history", "none"])}
        left = helper.outcome(base, ledger, kwargs)
        right = helper.outcome(tip, ledger, kwargs)
        if not helper.same(left, right):
            if expected_text_restoration(left, right):
                expected += 1
            else:
                unexpected.append({"index": index, "base": left, "tip": right, "ledger": ledger, "kwargs": kwargs})
                if len(unexpected) >= 3:
                    break
        counts[left[0]] += 1
        digest.update(json.dumps(left, sort_keys=True, default=str).encode())
    result = {"schema": "d3c_b1_g5_current_main_differential_fuzz/v1", "seed": SEED, "cases": N,
              "base_commit": "88821f8647346cc7f120683336a62dd9d918a5cc", "base": str(BASE),
              "tip_commit": "dbad0b6c53e65af6117ef05d4be2ca89773c0406", "tip": str(TIP),
              "counts": counts, "expected_stop_text_restorations": expected,
              "base_outcome_stream_sha256": digest.hexdigest(), "unexpected_mismatches": unexpected,
              "verdict": "EQUIVALENT_MODULO_RESTORED_STOP_TEXTS" if not unexpected and sum(counts.values()) == N
                         else "UNEXPECTED_DIFFERENCE"}
    OUT.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "unexpected_mismatches"}, sort_keys=True))
    if unexpected:
        print(json.dumps(unexpected[0], indent=1, sort_keys=True))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
