"""Fit the frozen reduced context model X once on the 757 Sweep 2 training rows (local/20261216-09 update).

Reads only the pinned 757-row Sweep 2 training roster through the same cleared-manifest reader
(pattern from local/20261216-07): every present roster file is verified against manifest
``dd10715a…`` and the absent historical ``exclusions.jsonl`` is recorded, never synthesized.
Parses the pre-action prompt fields of the reduced-X specification, fits ``ContextModel`` once
with k=20 neighbor shrinkage 10, writes the frozen model file and a receipt with digests.
No score, comparison, tuning, labeling, validation map or test material is touched.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np

from r1.c3 import live_ablation as LA

SCHEMA = "paperb_a4_reduced_x_fit/v1"
ROSTER_SHA = "dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b"
PRIMARY_TASKS = ("digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
                 "openml_ionosphere", "openml_sonar", "tabular_mlp")
EXPECTED_ROWS = 757
EXPECTED_STARTS = 42
K_NEIGHBORS = 20
SHRINKAGE = 10
_BUDGET_RE = re.compile(r"Budget: trial (\d+); worker runs used (\d+) of (\d+)")
_BUDGET_OLD_RE = re.compile(r"Budget index \(trial number\): (\d+)")
_MEMORY_RE = re.compile(r"^Memory: (\S+)", re.M)
_INC_RE = re.compile(r"^Incumbent metric: ([^;\n]+); recorded gain since the first valid trial: z = ([^\n]+)$", re.M)
_HIST_RE = re.compile(r"^t(\d+): .*?; (.+)$")


class FitError(ValueError):
    """Fail-closed refusal for roster, rows, fit or output."""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _dist12(value, what: str) -> np.ndarray:
    arr = np.asarray(value, dtype=float)
    if arr.shape != (12,) or not np.all(np.isfinite(arr)) or np.any(arr < 0.0):
        raise FitError(f"{what}: soft target must be 12 finite nonnegative numbers")
    total = float(arr.sum())
    if abs(total - 1.0) > 1e-6:
        raise FitError(f"{what}: soft target must sum to 1 within 1e-6")
    return arr / total


def verify_roster_files(roster_dir: Path, files: Mapping[str, str]) -> dict:
    status = {}
    for name, expected in sorted(files.items()):
        p = Path(roster_dir) / name
        if not p.is_file():
            if name == "exclusions.jsonl":
                status[name] = {"status": "missing_recorded", "manifest_sha256": expected}
                continue
            raise FitError(f"roster file missing: {name}")
        if sha256_file(p) != expected:
            raise FitError(f"roster file {name} sha256 differs from manifest")
        status[name] = {"status": "present_verified", "sha256": expected}
    return status


def load_training_roster(roster_dir: Path) -> dict:
    roster_dir = Path(roster_dir)
    manifest_path = roster_dir / "manifest.json"
    if not manifest_path.is_file() or sha256_file(manifest_path) != ROSTER_SHA:
        raise FitError("roster manifest missing or sha256 differs from the frozen pin")
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("schema") != "qwen4-kev-pilot/1" or \
            manifest.get("release_receipt_sha256") != "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c":
        raise FitError("unexpected roster manifest schema or release receipt")
    status = verify_roster_files(roster_dir, manifest.get("files") or {})

    def read(name):
        p = roster_dir / name
        return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]

    inputs, targets = read("train.inputs.jsonl"), read("train.targets.jsonl")
    if len(inputs) != EXPECTED_ROWS or len(targets) != EXPECTED_ROWS:
        raise FitError("training roster must have exactly 757 rows")
    if {r["proposal_id"] for r in inputs} != {r["proposal_id"] for r in targets}:
        raise FitError("roster inputs/targets IDs differ")
    if len({r["instance"] for r in targets}) != EXPECTED_STARTS:
        raise FitError("training roster must have 42 starts")
    if {r["node"] for r in targets} != set(PRIMARY_TASKS):
        raise FitError("training roster must cover the seven primary T0 tasks")
    return {"manifest": manifest, "manifest_sha256": ROSTER_SHA, "files": status,
            "inputs": inputs, "targets": targets}


def parse_prompt_payload(payload) -> dict:
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except ValueError as exc:
            raise FitError("prompt payload is not JSON") from exc
    if not isinstance(payload, Mapping) or set(payload) != {"state", "proposal", "question", "options"}:
        raise FitError("prompt payload keys differ from the common projection")
    state = payload.get("state")
    if not isinstance(state, str):
        raise FitError("prompt state is not text")
    out = {}
    m = _BUDGET_RE.search(state)
    if m:
        out["trial"] = int(m.group(1))
        used, total = int(m.group(2)), int(m.group(3))
        out["remaining_worker_credits"] = total - used
    else:
        m = _BUDGET_OLD_RE.search(state)
        if not m:
            raise FitError("prompt lacks the budget line")
        out["trial"] = int(m.group(1))
        raise FitError("prompt lacks worker-run budget fields for reduced X")
    mem = _MEMORY_RE.search(state)
    if not mem or mem.group(1) not in ("append_only_summary", "none"):
        raise FitError("prompt lacks a valid memory mode")
    out["mode"] = mem.group(1)
    inc = _INC_RE.search(state)
    if not inc:
        raise FitError("prompt lacks incumbent/gain line")
    mt, gt = inc.group(1).strip(), inc.group(2).strip()
    out["incumbent_metric"] = float(mt) if mt.lower() not in ("nan", "n/a") else None
    out["recorded_gain_sigma"] = float(gt) if gt.lower() not in ("nan", "n/a") else None
    lines = []
    if "History (oldest first):" in state:
        for line in state.split("History (oldest first):", 1)[1].splitlines():
            m = _HIST_RE.match(line.strip())
            if m:
                lines.append((int(m.group(1)), m.group(2).strip()))
    out["history_lines"] = lines
    keeps, incs = [], []
    for t, outcome in lines:
        if outcome.startswith("kept"):
            keeps.append(t)
        zm = re.search(r"z\s+([+-]?[0-9]*\.?[0-9]+)", outcome)
        if zm and not outcome.startswith(("skipped", "no valid metric")):
            v = float(zm.group(1))
            if math.isfinite(v):
                incs.append(v)
    out["previous_keeps"] = len(keeps)
    out["last_keep_t"] = keeps[-1] if keeps else None
    out["increments_most_recent_first"] = incs[::-1]
    return out


def build_x_row(input_row: Mapping, target_row: Mapping) -> dict:
    pid = input_row.get("proposal_id")
    if pid != target_row.get("proposal_id") or input_row.get("node") != target_row.get("node") or \
            input_row.get("instance") != target_row.get("instance"):
        raise FitError(f"{pid}: roster input/target identity disagreement")
    parsed = parse_prompt_payload(input_row.get("prompt"))
    for name in ("incumbent_metric", "recorded_gain_sigma"):
        if parsed.get(name) is None or not math.isfinite(float(parsed[name])):
            raise FitError(f"{pid}: {name} unavailable in the prompt")
    prev = parsed["previous_keeps"]
    trial = parsed["trial"]
    trials_since = None
    if prev > 0:
        if parsed["last_keep_t"] is None or trial < parsed["last_keep_t"]:
            raise FitError(f"{pid}: invalid last-keep trial")
        trials_since = trial - parsed["last_keep_t"]
    return {
        "proposal_id": pid,
        "task": target_row["node"],
        "mode": parsed["mode"],
        "remaining_worker_credits": int(parsed["remaining_worker_credits"]),
        "manager_calls": int(trial),
        "incumbent_metric": float(parsed["incumbent_metric"]),
        "recorded_gain_sigma": float(parsed["recorded_gain_sigma"]),
        "previous_keeps": int(prev),
        "trials_since_last_keep": trials_since,
        "recent_increments_sigma": list(parsed["increments_most_recent_first"]),
        "history_length": len(parsed["history_lines"]),
        "target": [float(x) for x in _dist12(target_row.get("y"), f"{pid} target")],
        "masked_dropped_lines": None,
    }


def fit_rows(rows: Sequence[Mapping], out_dir: Path | str, *, input_record: Mapping | None = None) -> dict:
    if len(rows) != EXPECTED_ROWS:
        raise FitError(f"reduced X fit requires exactly {EXPECTED_ROWS} rows, got {len(rows)}")
    if any("masked_dropped_lines" in r and r.get("masked_dropped_lines") is not None for r in rows):
        raise FitError("reduced X fit refuses supplied masked dropped-line counts")
    out_dir = Path(out_dir)
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FitError(f"{out_dir}: output directory exists and is not empty")
    model = LA.ContextModel(expected_training_rows=EXPECTED_ROWS)
    model.fit(rows, mode="reduced")
    if model.mode != "reduced" or "masked_dropped_lines" in model.feature_names:
        raise FitError("fitted model is not reduced X")
    payload = {
        "schema": "paperb_a4_reduced_x_model/v1",
        "mode": model.mode, "reason": model.mode_reason, "features": model.feature_names,
        "base_features": model.base_features, "modes": model.modes, "second_mode": model.second_mode,
        "k_neighbors": K_NEIGHBORS, "shrinkage": SHRINKAGE,
        "tasks": {task: {"means": m["means"], "sds": m["sds"], "ids": m["ids"],
                         "X": m["X"].tolist(), "Y": m["Y"].tolist(), "T": m["T"].tolist()}
                  for task, m in sorted(model._by_task.items())},
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()
    with (out_dir / "model.json").open("xb") as fh:
        fh.write(raw); fh.flush()
    model_sha = hashlib.sha256(raw).hexdigest()
    receipt = {
        "schema": SCHEMA, "status": "FIT", "mode": "reduced",
        "k_neighbors": K_NEIGHBORS, "shrinkage": SHRINKAGE,
        "training_rows": len(rows), "starts": len({r.get("root_id", r.get("instance")) for r in rows}),
        "tasks": sorted({r["task"] for r in rows}),
        "features": model.feature_names, "modes": model.modes,
        "model_file": "model.json", "model_sha256": model_sha,
        "input_record": dict(input_record or {}),
        "no_score": True, "no_comparison": True, "no_tuning": True,
        "roster_manifest_sha256": ROSTER_SHA,
        "training_row_sha256": hashlib.sha256(
            json.dumps([{k: r[k] for k in ("proposal_id", "task", "mode", "target")}
                        for r in rows], sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        ).hexdigest(),
    }
    with (out_dir / "fit_receipt.json").open("xb") as fh:
        fh.write((json.dumps(receipt, indent=1, sort_keys=True) + "\n").encode())
        fh.flush()
    return receipt


def fit_from_roster(roster_dir: Path, out_dir: Path) -> dict:
    roster = load_training_roster(roster_dir)
    by_tgt = {r["proposal_id"]: r for r in roster["targets"]}
    rows = []
    for inp in roster["inputs"]:
        rows.append(build_x_row(inp, by_tgt[inp["proposal_id"]]))
    for r in rows:
        r["root_id"] = by_tgt[r["proposal_id"]]["instance"]
    if len({r["root_id"] for r in rows}) != EXPECTED_STARTS:
        raise FitError("training roster starts differ from 42")
    record = {
        "manifest_sha256": roster["manifest_sha256"],
        "files": roster["files"],
        "train_inputs_sha256": roster["manifest"]["files"]["train.inputs.jsonl"],
        "train_targets_sha256": roster["manifest"]["files"]["train.targets.jsonl"],
    }
    return fit_rows(rows, out_dir, input_record=record)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--roster", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args(argv)
    try:
        result = fit_from_roster(args.roster, args.out)
    except (FitError, LA.A4Error, OSError, ValueError, KeyError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
