"""Fit the frozen reduced context model X once on the 757 Sweep 2 training rows (local/20261216-10).

Reads the pinned 757-row Sweep 2 training roster through the same cleared-manifest
reader and derives the pre-action history fields from the cleared Sweep 2 train/dev
proposal table (allowlist-before-decode P3 reader) rather than from the Kev prompt's
truncated history.  The prompt state text supplies the head fields parsed by the
same shared parser used by the live X predictor.  Parses the pre-action fields of
the reduced-X specification, fits ``ContextModel`` once with k=20 neighbor
shrinkage 10, writes the frozen model file and a receipt with digests.  No score,
comparison, tuning, labeling, validation map or test material is touched.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np

from r1.c3 import a4_x_context as XC
from r1.c3 import live_ablation as LA

SCHEMA = "paperb_a4_reduced_x_fit/v1"
ROSTER_SHA = "dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b"
PRIMARY_TASKS = ("digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
                 "openml_ionosphere", "openml_sonar", "tabular_mlp")
EXPECTED_ROWS = 757
EXPECTED_STARTS = 42
K_NEIGHBORS = 20
SHRINKAGE = 10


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
    try:
        manifest = json.loads(manifest_path.read_text())
    except ValueError as exc:
        raise FitError("roster manifest is not JSON") from exc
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


def load_sweep2_table(table_dir: Path) -> dict:
    """Cleared P3 train/dev reader for the Sweep 2 proposal table (allowlist before decode)."""
    from r1.c3 import grouped_dev_audit as G, p3_split

    try:
        split = p3_split.load(p3_split.DEFAULT_PATH)
        assign = p3_split.assignment(split)
        rows, meta = G.read_table_train_dev(Path(table_dir), "sweep2", assign)
    except Exception as exc:  # fail closed on any reader/guard refusal
        raise FitError(f"sweep2 table reader refused: {exc}") from exc
    return {"rows": rows, "meta": meta}


def index_table_rows(rows: Sequence[Mapping]) -> tuple[dict, dict]:
    by_pid, campaigns = {}, {}
    for raw in rows:
        if not isinstance(raw, Mapping):
            raise FitError("table row is not an object")
        pid = raw.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in by_pid:
            raise FitError(f"invalid or duplicate table proposal_id {pid!r}")
        instance, node = raw.get("instance"), raw.get("node")
        source, mode = raw.get("source"), raw.get("memory_mode")
        b = raw.get("budget_index")
        if not isinstance(instance, str) or not instance or not isinstance(node, str) or not node:
            raise FitError(f"{pid}: missing instance/node in table")
        if not isinstance(source, str) or not source or mode not in ("append_only_summary", "none"):
            raise FitError(f"{pid}: missing source/memory_mode in table")
        if isinstance(b, bool) or not isinstance(b, int) or b < 1:
            raise FitError(f"{pid}: invalid budget_index in table")
        if not isinstance(raw.get("features"), Mapping):
            raise FitError(f"{pid}: table row lacks features")
        sigma = raw.get("sigma_node")
        if isinstance(sigma, bool) or not isinstance(sigma, (int, float)) or not math.isfinite(float(sigma)) \
                or float(sigma) <= 0:
            raise FitError(f"{pid}: table row lacks a positive finite sigma_node")
        by_pid[pid] = raw
        campaigns.setdefault((source, instance, mode), []).append(raw)
    for key, items in campaigns.items():
        items.sort(key=lambda r: int(r["budget_index"]))
        if len({int(r["budget_index"]) for r in items}) != len(items):
            raise FitError(f"duplicate budget_index within campaign {key}")
    return by_pid, campaigns


def parse_prompt_payload(payload) -> dict:
    try:
        return XC.parse_prompt_payload(payload, require_full_projection=True)
    except XC.XContextError as exc:
        raise FitError(str(exc)) from exc


def build_x_row(input_row: Mapping, target_row: Mapping, table_row: Mapping,
                campaign_rows: Sequence[Mapping]) -> dict:
    pid = input_row.get("proposal_id")
    if pid != target_row.get("proposal_id") or pid != table_row.get("proposal_id") or \
            input_row.get("node") != target_row.get("node") or input_row.get("instance") != target_row.get("instance") \
            or table_row.get("node") != target_row.get("node") or \
            table_row.get("instance") != target_row.get("instance"):
        raise FitError(f"{pid}: roster input/target/table identity disagreement")
    parsed = parse_prompt_payload(input_row.get("prompt"))
    if table_row.get("memory_mode") != parsed.get("mode"):
        raise FitError(f"{pid}: table memory_mode differs from the prompt state")
    trial = parsed.get("trial")
    prefix = [r for r in campaign_rows if int(r["budget_index"]) < int(trial)]
    try:
        core = XC.build_x_row_core(
            task=target_row["node"], state_info=parsed, features=table_row.get("features") or {},
            ledger_rows=prefix, sigma_node=float(table_row["sigma_node"]),
            masked_dropped_lines=None, table=True, proposal_id=pid)
    except XC.XContextError as exc:
        raise FitError(f"{pid}: {exc}") from exc
    target = _dist12(target_row.get("y"), f"{pid} target")
    return {**core, "target": [float(x) for x in target], "root_id": target_row["instance"]}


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
    payload = model.to_payload()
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
        "history_source": "pre_action_ledger",
        "training_row_sha256": hashlib.sha256(
            json.dumps([{k: r[k] for k in ("proposal_id", "task", "mode", "target")}
                        for r in rows], sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        ).hexdigest(),
    }
    with (out_dir / "fit_receipt.json").open("xb") as fh:
        fh.write((json.dumps(receipt, indent=1, sort_keys=True) + "\n").encode())
        fh.flush()
    return receipt


def fit_from_roster(roster_dir: Path, table_dir: Path, out_dir: Path) -> dict:
    roster = load_training_roster(roster_dir)
    table = load_sweep2_table(table_dir)
    by_pid, campaigns = index_table_rows(table["rows"])
    by_tgt = {r["proposal_id"]: r for r in roster["targets"]}
    rows = []
    for inp in roster["inputs"]:
        pid = inp["proposal_id"]
        table_row = by_pid.get(pid)
        if table_row is None:
            raise FitError(f"{pid}: training proposal is outside the cleared Sweep 2 train/dev table")
        key = (table_row["source"], table_row["instance"], table_row["memory_mode"])
        rows.append(build_x_row(inp, by_tgt[pid], table_row, campaigns[key]))
    if len({r["root_id"] for r in rows}) != EXPECTED_STARTS:
        raise FitError("training roster starts differ from 42")
    record = {
        "manifest_sha256": roster["manifest_sha256"],
        "files": roster["files"],
        "train_inputs_sha256": roster["manifest"]["files"]["train.inputs.jsonl"],
        "train_targets_sha256": roster["manifest"]["files"]["train.targets.jsonl"],
        "sweep2_table_meta": table["meta"],
    }
    return fit_rows(rows, out_dir, input_record=record)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--roster", required=True, type=Path)
    ap.add_argument("--sweep2-table", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args(argv)
    try:
        result = fit_from_roster(args.roster, args.sweep2_table, args.out)
    except (FitError, LA.A4Error, OSError, ValueError, KeyError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
