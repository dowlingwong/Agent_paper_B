"""Local -83: first-divergence comparison of two driver outcomes (test-only)."""
from __future__ import annotations

import json
import sys
from typing import Any

ORDER = ("decisions", "ledger", "forecast_ledger", "decision_events", "limits", "budget_guard",
         "w_final", "llm_calls", "ended_on", "controller_state", "controller_state_sha256", "trial_configs_sha256",
         "final", "snapshots", "snapshot_hashes", "history", "fallback_rule", "worker_accounting",
         "audit_eligible", "score", "segment_markers", "final_sha256_raw")


def first_diff(a: Any, b: Any, path: str = "") -> tuple[str, Any, Any] | None:
    if type(a) is not type(b):
        return path, a, b
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                return f"{path}.{k}", a.get(k, "<absent>"), b.get(k, "<absent>")
            d = first_diff(a[k], b[k], f"{path}.{k}")
            if d:
                return d
        return None
    if isinstance(a, list):
        for i, (x, y) in enumerate(zip(a, b)):
            d = first_diff(x, y, f"{path}[{i}]")
            if d:
                return d
        if len(a) != len(b):
            return f"{path}.len", len(a), len(b)
        return None
    return None if a == b else (path, a, b)


def compare(full: dict, split: dict) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in ORDER:
        d = first_diff(full.get(key), split.get(key), key)
        out[key] = None if d is None else {"path": d[0], "uninterrupted": d[1], "split": d[2]}
    return out


def main() -> None:
    a = json.load(open(sys.argv[1]))["outcome"]
    b = json.load(open(sys.argv[2]))["outcome"]
    for key, d in compare(a, b).items():
        if d:
            print(key, "->", json.dumps(d, default=str)[:900])


if __name__ == "__main__":
    main()
