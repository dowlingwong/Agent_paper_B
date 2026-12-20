"""Local -83 batch 2, add. 4 item 3 and add. 5 (Science clock-map ruling, item K).

Trace ``worker_seconds_used`` and ``input_hash`` through the production arm controller (K first, then P, L, X)
under controlled timing perturbations, in repeated uninterrupted, zero-pause and fresh-process split runs.

A value is **decision-effective** if it is (part of) what the arm decides with or what the proposer or the
sidecar receives: the controller's decision (action, scores, detail, LLM calls, events, version), the legality
mask, the view payload with the clock fields removed, every row sent to the prior and every forecast, every
proposer input (status, memory context, extra arguments) and proposal, and the normalised outcome (ledger,
forecast ledger, decision events without wall-clock fields, controller state, G1 snapshots, history,
fallback rule, worker accounting, eligibility, fixture score).  Each must match **exactly** at every
corresponding decision.  The clock fields themselves (``budget.worker_seconds_used``,
``budget.worker_seconds_remaining``) and the ``input_hash`` that digests them are kept raw and reported.

CPU only; development evidence.  Replaced parts as in batch 1 (scripted proposer, fixture worker, in-process
prior, fixture X supply).  The perturbation acts only on the clock the harness charges worker seconds from
(``autoresearch.control_plane.campaign.time.perf_counter``); ``slow_s`` is a real sleep in each worker run.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pytest

from r1.tests.local_83_compare import compare

REPO = Path(__file__).resolve().parents[2]
RESULTS = Path(os.environ["LOCAL83_RESULTS"]) if os.environ.get("LOCAL83_RESULTS") else None
ALLOWED = {"segment_markers", "final_sha256_raw", "snapshot_hashes"}
CLOCK_KEYS = ("worker_seconds_used", "worker_seconds_remaining")
PERTURB = {
    "none": {},
    "skew": {"perturb": {"scale": 1000.0, "jitter": 0.5}},
    "jitter": {"perturb": {"jitter": 2.0, "offset": 12345.0}},
    "slow": {"slow_s": 0.05},
}


def ktrace(tmp: Path, name: str, args: dict) -> dict:
    tmp.mkdir(parents=True, exist_ok=True)
    args = dict(args, out=str(tmp / f"{name}.out.json"))
    path = tmp / f"{name}.args.json"
    path.write_text(json.dumps(args))
    started = time.monotonic()
    proc = subprocess.run([sys.executable, "-B", "-m", "r1.tests.local_83_ktrace", str(path)],
                          cwd=REPO, capture_output=True, text=True, env=dict(os.environ), timeout=600)
    assert proc.returncode == 0, proc.stderr[-4000:]
    out = json.loads((tmp / f"{name}.out.json").read_text())
    out["process_wall_s"] = time.monotonic() - started
    return out


def full(tmp: Path, arm: str, pert: str, tag: str = "") -> dict:
    name = f"full-{arm}-{pert}{tag}"
    out = ktrace(tmp, name, {"mode": "full", "arm": arm, "root": str(tmp / name), **PERTURB[pert]})
    assert out["status"] == "complete", out.get("error")
    return out


def split(tmp: Path, arm: str, pauses: list[int], perts: list[str]) -> dict:
    """Fresh-process split; segment n runs under perturbation ``perts[n]`` (the last one repeats)."""
    ckpt = tmp / f"ckpt-{arm}"
    roots: list[str] = []
    segs: list[dict] = []
    remaining = sorted(pauses)
    n = 0
    mode = "segment"
    while True:
        pert = perts[min(n, len(perts) - 1)]
        root = tmp / f"seg{n}-{arm}"
        out = ktrace(tmp, f"seg{n}-{arm}", {"mode": mode, "arm": arm, "root": str(root), "ckpt_root": str(ckpt),
                                            "pause_at": remaining[:1], "prior_roots": list(roots),
                                            **PERTURB[pert]})
        segs.append(out)
        roots.append(str(root))
        remaining = remaining[1:]
        n += 1
        mode = "resume"
        if out["status"] != "paused":
            break
    assert segs[-1]["status"] == "complete", segs[-1].get("error") or segs[-1].get("reason")
    trace = {k: [x for s in segs for x in s["trace"][k]] for k in ("controller", "prior", "proposer")}
    return {"segments": segs, "final": segs[-1], "trace": trace}


# ----------------------------------------------------------------------------- comparison

def all_diffs(a: Any, b: Any, path: str = "") -> list[tuple[str, Any, Any]]:
    if type(a) is not type(b):
        return [(path, a, b)]
    if isinstance(a, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append((f"{path}.{k}", a.get(k, "<absent>"), b.get(k, "<absent>")))
            else:
                out.extend(all_diffs(a[k], b[k], f"{path}.{k}"))
        return out
    if isinstance(a, list):
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out.extend(all_diffs(x, y, f"{path}[{i}]"))
        if len(a) != len(b):
            out.append((f"{path}.len", len(a), len(b)))
        return out
    if isinstance(a, float) and math.isnan(a) and math.isnan(b):
        return []  # a NaN feature (e.g. no previous edit of the key) equals itself
    return [] if a == b else [(path, a, b)]


def _strip_clock(payload: dict) -> dict:
    return {**payload, "budget": {k: v for k, v in payload["budget"].items() if k not in CLOCK_KEYS}}


def compare_traces(base: dict, other: dict, label: str, *, base_outcome: dict, other_outcome: dict) -> dict:
    """Exact comparison of every decision-effective value; raw clock differences are returned, not dropped."""
    bc, oc = base["controller"], other["controller"]
    effective: list = []
    raw: list = []
    if len(bc) != len(oc):
        effective.append(("controller.len", len(bc), len(oc)))
    for i, (x, y) in enumerate(zip(bc, oc)):
        at = f"controller[{i}]({x['epoch']} b{x['budget_index']})"
        for key in ("epoch", "budget_index", "mask"):
            effective += [(f"{at}.{key}{p}", u, v) for p, u, v in all_diffs(x[key], y[key])]
        dx = {k: v for k, v in x["decision"].items() if k != "input_hash"}
        dy = {k: v for k, v in y["decision"].items() if k != "input_hash"}
        effective += [(f"{at}.decision{p}", u, v) for p, u, v in all_diffs(dx, dy)]
        effective += [(f"{at}.payload{p}", u, v)
                      for p, u, v in all_diffs(_strip_clock(x["payload"]), _strip_clock(y["payload"]))]
        raw += [(f"{at}.payload{p}", u, v) for p, u, v in all_diffs(x["payload"], y["payload"])]
        if x["view_input_hash"] != y["view_input_hash"]:
            raw.append((f"{at}.input_hash", x["view_input_hash"], y["view_input_hash"]))
        if x["decision"]["input_hash"] != x["view_input_hash"]:
            effective.append((f"{at}.decision.input_hash_is_not_the_view_hash", x["view_input_hash"],
                              x["decision"]["input_hash"]))
    for key in ("prior", "proposer"):
        effective += [(f"{key}{p}", u, v) for p, u, v in all_diffs(base[key], other[key])]
    outcome = {k: v for k, v in compare(base_outcome, other_outcome).items() if v is not None and k not in ALLOWED}
    for k, v in outcome.items():
        effective.append((f"outcome.{v['path']}", v["uninterrupted"], v["split"]))
    raw_paths = sorted({p.split(".payload", 1)[-1] if ".payload" in p else p.split(").", 1)[-1] for p, _, _ in raw})
    used = lambda t: [c["payload"]["budget"]["worker_seconds_used"] for c in t["controller"]]  # noqa: E731
    record = {
        "label": label,
        "controller_calls": [len(bc), len(oc)], "prior_calls": [len(base["prior"]), len(other["prior"])],
        "proposer_calls": [len(base["proposer"]), len(other["proposer"])],
        "worker_seconds_used_last": [used(base)[-1] if bc else None, used(other)[-1] if oc else None],
        "decision_effective_differences": [list(map(str, d)) for d in effective[:50]],
        "decision_effective_difference_count": len(effective),
        "raw_difference_paths": raw_paths,
        "raw_difference_count": len(raw),
        "input_hash_differs_at": sum(1 for p, _, _ in raw if p.endswith(".input_hash")),
        "raw_examples": [list(map(str, d)) for d in raw[:6]],
    }
    if RESULTS is not None:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / f"{label}.json").write_text(json.dumps(record, indent=1, sort_keys=True, default=str))
        (RESULTS / f"{label}.raw.json").write_text(json.dumps([list(map(str, d)) for d in raw], indent=0))
    return record


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("base")
    return {arm: full(tmp, arm, "none") for arm in ("K", "P", "L", "X")}


# ----------------------------------------------------------------------------- K: repeated controls, perturbations

def test_k_repeated_uninterrupted_control_without_perturbation(tmp_path, base):
    """Two more unperturbed K runs: decision-effective values identical; the raw clock values differ."""
    for i in (1, 2):
        rep = full(tmp_path, "K", "none", f"-rep{i}")
        rec = compare_traces(base["K"]["trace"], rep["trace"], f"ktrace-K-control-rep{i}",
                             base_outcome=base["K"]["outcome"], other_outcome=rep["outcome"])
        assert rec["decision_effective_difference_count"] == 0, rec["decision_effective_differences"]
        assert set(rec["raw_difference_paths"]) <= {".budget.worker_seconds_used", "input_hash"}


@pytest.mark.parametrize("pert", ["skew", "jitter", "slow"])
def test_k_uninterrupted_under_timing_perturbation(tmp_path, base, pert):
    run = full(tmp_path, "K", pert)
    rec = compare_traces(base["K"]["trace"], run["trace"], f"ktrace-K-full-{pert}",
                         base_outcome=base["K"]["outcome"], other_outcome=run["outcome"])
    assert rec["decision_effective_difference_count"] == 0, rec["decision_effective_differences"]
    # the perturbation reached the clock field and the hash (not a vacuous comparison)
    assert rec["raw_difference_paths"] == [".budget.worker_seconds_used", "input_hash"], rec["raw_difference_paths"]
    assert rec["input_hash_differs_at"] > 0
    if pert == "skew":
        assert rec["worker_seconds_used_last"][1] > 100 * max(rec["worker_seconds_used_last"][0], 1e-3)


def test_k_zero_pause_under_perturbation(tmp_path, base):
    run = ktrace(tmp_path, "zero-K", {"mode": "segment", "arm": "K", "root": str(tmp_path / "zero-K"),
                                      "ckpt_root": str(tmp_path / "ckpt"), "pause_at": [], **PERTURB["jitter"]})
    assert run["status"] == "complete"
    rec = compare_traces(base["K"]["trace"], run["trace"], "ktrace-K-zero-pause-jitter",
                         base_outcome=base["K"]["outcome"], other_outcome=run["outcome"])
    assert rec["decision_effective_difference_count"] == 0, rec["decision_effective_differences"]


@pytest.mark.parametrize("pauses,perts", [([10], ["skew", "jitter"]), ([3, 8, 14], ["slow", "skew", "jitter", "none"]),
                                          ([2], ["none", "skew"])])
def test_k_fresh_process_split_under_perturbation(tmp_path, base, pauses, perts):
    s = split(tmp_path, "K", pauses, perts)
    label = f"ktrace-K-split-{'-'.join(map(str, pauses))}-{'-'.join(perts)}"
    rec = compare_traces(base["K"]["trace"], s["trace"], label,
                         base_outcome=base["K"]["outcome"], other_outcome=s["final"]["outcome"])
    assert [x.get("paused_at") for x in s["segments"] if x.get("paused_at")] == pauses
    assert rec["decision_effective_difference_count"] == 0, rec["decision_effective_differences"]


# ----------------------------------------------------------------------------- the other arms

@pytest.mark.parametrize("arm", ["P", "L", "X"])
def test_other_arm_under_timing_perturbation(tmp_path, base, arm):
    run = full(tmp_path, arm, "skew")
    rec = compare_traces(base[arm]["trace"], run["trace"], f"ktrace-{arm}-full-skew",
                         base_outcome=base[arm]["outcome"], other_outcome=run["outcome"])
    assert rec["decision_effective_difference_count"] == 0, rec["decision_effective_differences"]


@pytest.mark.parametrize("arm", ["P", "L", "X"])
def test_other_arm_split_under_perturbation(tmp_path, base, arm):
    s = split(tmp_path, arm, [10], ["skew", "jitter"])
    rec = compare_traces(base[arm]["trace"], s["trace"], f"ktrace-{arm}-split-10-skew-jitter",
                         base_outcome=base[arm]["outcome"], other_outcome=s["final"]["outcome"])
    assert rec["decision_effective_difference_count"] == 0, rec["decision_effective_differences"]


# ----------------------------------------------------------------------------- sensitivity of the instrument

def test_instrument_detects_a_planted_clock_dependency(tmp_path):
    """Negative control: a clock-derived value planted in the decision detail (test-only) is caught as a
    decision-effective difference under the same skew, so a zero count above is not vacuous."""
    runs = []
    for pert in ("none", "skew"):
        name = f"plant-K-{pert}"
        out = ktrace(tmp_path, name, {"mode": "full", "arm": "K", "root": str(tmp_path / name),
                                      "plant_clock_dependency": True, **PERTURB[pert]})
        assert out["status"] == "complete", out.get("error")
        runs.append(out)
    rec = compare_traces(runs[0]["trace"], runs[1]["trace"], "ktrace-K-negative-control-planted",
                         base_outcome=runs[0]["outcome"], other_outcome=runs[1]["outcome"])
    assert rec["decision_effective_difference_count"] > 0
    assert any("planted_clock_bucket" in d[0] for d in rec["decision_effective_differences"])
