"""§4A donor-bank support counts and X feature availability (local/20261216-07, tier 2).

Counts only. The collector reads the Sweep 2 mixed proposal table with the
P3 train/dev allowlist applied before row decode, reads labels only through
``release.traindev_labels`` with the pinned receipt, and reads the frozen
181-row/21-start (dev) and 757-row/42-start (train) roster through its pinned
manifest. It emits row/parent counts per donor cell (zeros included), the
halves-collapsed map, hold-one-parent-out checks, reachable live cells,
availability of every context-X field on the 757 training rows, and the two
different 371-row population reconciliations. No gain, label value, forecast
value or ranking is written; bound-layer row filtering is optional and only
its counts are emitted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Mapping, Sequence

from r1.c3 import analysis_guard, arms_freeze, features, p3_split, release

SCHEMA = "paperb_a4_donor_support/v1"
P3_SPLIT_SHA = p3_split.P3_SPLIT_SHA256
SWEEP2_RECEIPT = "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c"
ROSTER_SHA = "dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b"
G2_REL = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
G2_SHA = "4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93"
P4_BUILD_RELS = (
    "docs/r1/reports/p4_phase2_exports_20261207/build/run/build-full-pooled.json",
    "docs/r1/reports/p4_phase2_exports_20261207/build/run/build-full-sweep2_only.json",
)
P4_CELL_SUITES_REL = ("docs/r1/reports/p4_phase2_learning_readout_20261207/cells/pooled/"
                      "kev-0.8b-lr1e-05-s0-n250/attempt-01/suites.json")
BOUND_PARENT_SHA = "114ed39eced2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f"
PRIMARY_TASKS = ("digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
                 "openml_ionosphere", "openml_sonar", "tabular_mlp")
EXPECTED_DEV_TASK_ROWS = {"digits_mlp": 19, "openml_breast_w": 16, "openml_climate": 29,
                          "openml_credit_approval": 29, "openml_ionosphere": 23,
                          "openml_sonar": 27, "tabular_mlp": 38}
PROPOSER_REVISION = "gemma4_31b_it"
DECODING = "thinking_off,temperature0.2,D26_seed,context32768"
W = 20

_INSTANCE_RE = re.compile(rb'"instance"\s*:\s*"([^"\\]+)"')
_BUDGET_RE = re.compile(r"Budget: trial (\d+); worker runs used (\d+) of (\d+)")
_BUDGET_OLD_RE = re.compile(r"Budget index \(trial number\): (\d+)")
_MEMORY_RE = re.compile(r"^Memory: (\S+)", re.M)
_INC_RE = re.compile(r"^Incumbent metric: ([^;\n]+); recorded gain since the first valid trial: z = ([^\n]+)$", re.M)
_HIST_LINE_RE = re.compile(r"^t(\d+): .*?; (.+)$")


class DonorSupportError(ValueError):
    """Fail-closed refusal for inputs, join, counts or bound layer."""


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(float(x)) != float("inf")


# -------------------------------------------------------------------------------- cleared mixed-table reader

def _instance_hint(raw: bytes) -> str:
    found = _INSTANCE_RE.findall(raw)
    if len(found) != 1:
        raise DonorSupportError("table line must carry exactly one instance id before decoding")
    return found[0].decode("utf-8")


def read_sweep2_table_train_dev(table_dir: Path, assign: dict) -> tuple[list[dict], dict]:
    """Same reader contract as local/20261216-01: P3 train/dev allowlist before row JSON decode."""
    table_dir = Path(table_dir)
    proposals = table_dir / "proposals.jsonl"
    build_meta = table_dir / "build.json"
    if not proposals.is_file() or not build_meta.is_file():
        raise DonorSupportError("missing Sweep 2 proposals.jsonl or build.json")
    try:
        arms_freeze.refuse_input_path(table_dir, proposals)
        analysis_guard.guard_table(table_dir, proposals)
    except Exception as exc:
        raise DonorSupportError(f"table guard refused: {exc}") from exc
    allowed = {i for i, m in assign.items() if m["tier"] == "T0" and m["split"] in ("train", "dev")}
    rows = []
    with proposals.open("rb") as fh:
        for raw in fh:
            if not raw.strip():
                continue
            inst = _instance_hint(raw)
            if inst not in allowed:
                continue
            try:
                row = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                raise DonorSupportError(f"malformed allowed table row for {inst}") from exc
            meta = assign.get(inst)
            if meta is None or row.get("instance") != inst or row.get("node") != meta["node"]:
                raise DonorSupportError(f"allowed row {row.get('proposal_id')} does not match its split entry")
            try:
                arms_freeze.check_table_rows([row])
            except arms_freeze.ArmsFreezeError as exc:
                raise DonorSupportError(str(exc)) from exc
            if not isinstance(row.get("features"), dict):
                raise DonorSupportError(f"allowed row {row.get('proposal_id')} lacks features")
            rows.append(row)
    return rows, {"table_dir": str(table_dir), "proposals_sha256": sha256_file(proposals),
                  "build_json_sha256": sha256_file(build_meta), "rows": len(rows), "allowed_instances": len(allowed)}


def read_sweep2_labels(release_root: Path, assign: dict) -> tuple[list[dict], dict]:
    release_root = Path(release_root)
    try:
        arms_freeze.refuse_input_path(release_root, release_root / "sweep2" / "traindev")
        labels, receipt = release.traindev_labels(release_root, "sweep2", receipt_sha256=SWEEP2_RECEIPT)
    except Exception as exc:
        raise DonorSupportError(f"approved traindev label reader refused: {exc}") from exc
    if receipt.get("stage") != "traindev" or receipt.get("source") != "sweep2":
        raise DonorSupportError("label reader returned a non-Sweep-2 traindev receipt")
    if (receipt.get("counts") or {}).get("evaluation_rows") != 0:
        raise DonorSupportError("traindev receipt reports evaluation rows")
    try:
        arms_freeze.check_label_rows(labels, assign)
    except arms_freeze.ArmsFreezeError as exc:
        raise DonorSupportError(str(exc)) from exc
    allowed = {i for i, m in assign.items() if m["tier"] == "T0" and m["split"] in ("train", "dev")}
    for lab in labels:
        parts = str(lab.get("proposal_id", "")).split(":")
        if len(parts) != 3 or parts[1] not in allowed:
            raise DonorSupportError(f"label row {lab.get('proposal_id')} outside T0 train/dev allowlist")
        if lab.get("node") != assign[parts[1]]["node"]:
            raise DonorSupportError("label row node differs from split entry")
    label_dir = release_root / "sweep2" / "traindev"
    return labels, {"receipt_sha256": sha256_file(label_dir / "RECEIPT.json"),
                    "label_block_sha256": sha256_file(label_dir / "label_block.traindev.jsonl"),
                    "rows": len(labels), "evaluation_rows": 0}


def _verify_roster_files(roster_dir: Path, files: Mapping[str, str]) -> dict:
    """Verify every present roster file against the manifest; only exclusions.jsonl may be absent.

    The frozen host roster has manifest.json plus the four input/target files; its historical
    exclusions.jsonl is absent on the host and is recorded as missing, never synthesized or replaced.
    """
    status = {}
    for name, expected in sorted(files.items()):
        p = Path(roster_dir) / name
        if not p.is_file():
            if name == "exclusions.jsonl":
                status[name] = {"status": "missing_recorded", "manifest_sha256": expected}
                continue
            raise DonorSupportError(f"roster file missing: {name}")
        if sha256_file(p) != expected:
            raise DonorSupportError(f"roster file {name} sha256 differs from manifest")
        status[name] = {"status": "present_verified", "sha256": expected}
    return status


def load_roster(roster_dir: Path) -> dict:
    roster_dir = Path(roster_dir)
    manifest_path = roster_dir / "manifest.json"
    if not manifest_path.is_file():
        raise DonorSupportError("roster manifest missing")
    if sha256_file(manifest_path) != ROSTER_SHA:
        raise DonorSupportError("roster manifest sha256 differs from the frozen pin")
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("schema") != "qwen4-kev-pilot/1" or manifest.get("release_receipt_sha256") != SWEEP2_RECEIPT:
        raise DonorSupportError("unexpected roster manifest schema or release receipt")
    files = manifest.get("files") or {}
    status = _verify_roster_files(roster_dir, files)

    def read(name):
        p = roster_dir / name
        return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]

    train_in, dev_in = read("train.inputs.jsonl"), read("dev.inputs.jsonl")
    train_tgt, dev_tgt = read("train.targets.jsonl"), read("dev.targets.jsonl")
    if len(train_in) != 757 or len(train_tgt) != 757 or len(dev_in) != 181 or len(dev_tgt) != 181:
        raise DonorSupportError("roster row counts are not 757 train / 181 dev")
    if {r["proposal_id"] for r in train_in} != {r["proposal_id"] for r in train_tgt} or \
            {r["proposal_id"] for r in dev_in} != {r["proposal_id"] for r in dev_tgt}:
        raise DonorSupportError("roster inputs/targets IDs differ")
    if len({r["instance"] for r in train_tgt}) != 42 or len({r["instance"] for r in dev_tgt}) != 21:
        raise DonorSupportError("roster starts are not 42 train / 21 dev")
    if {r["proposal_id"] for r in train_tgt} & {r["proposal_id"] for r in dev_tgt}:
        raise DonorSupportError("train and dev roster overlap")
    if any(r["node"] not in PRIMARY_TASKS for r in train_tgt + dev_tgt):
        raise DonorSupportError("roster contains a task outside the seven primary tasks")
    return {"manifest": manifest, "manifest_sha256": ROSTER_SHA,
            "roster_files": status,
            "train_inputs": train_in, "dev_inputs": dev_in,
            "train_targets": train_tgt, "dev_targets": dev_tgt}


# ----------------------------------------------------------------------------------------- donor counts

def derive_donor_row(table_row: Mapping, target_row: Mapping) -> dict:
    pid = target_row["proposal_id"]
    if table_row.get("proposal_id") != pid or table_row.get("node") != target_row.get("node") or \
            table_row.get("instance") != target_row.get("instance"):
        raise DonorSupportError(f"{pid}: table/target identity disagreement")
    mode = table_row.get("memory_mode")
    if mode not in ("append_only_summary", "none"):
        raise DonorSupportError(f"{pid}: unexpected memory mode {mode!r}")
    if not isinstance(table_row.get("source"), str) or not table_row["source"]:
        raise DonorSupportError(f"{pid}: table row has no source label")
    edit_kind = table_row.get("edit_kind")
    if edit_kind not in ("structural", "local"):
        sym = (table_row.get("edit") or {}).get("symbol")
        edit_kind = "structural" if sym == "model_type" else "local"
    feats = table_row.get("features") or {}
    frac = feats.get("budget_frac_left")
    if not _finite(frac) or not (0.0 <= float(frac) <= 1.0):
        raise DonorSupportError(f"{pid}: missing budget_frac_left for actual preceding charges")
    remaining_float = W * float(frac)
    remaining = int(round(remaining_float))
    if abs(remaining_float - remaining) > 1e-9 or not (1 <= remaining <= W):
        raise DonorSupportError(f"{pid}: remaining worker credits not an integer in 1..20: {remaining_float}")
    half = "1-10" if remaining <= 10 else "11-20"
    return {
        "proposal_id": pid, "task": target_row["node"], "parent": target_row["instance"],
        "proposer_revision": PROPOSER_REVISION, "decoding": DECODING,
        "memory_mode": mode, "edit_class": edit_kind, "remaining_workers": remaining,
        "worker_half": half, "table_budget_index": table_row.get("budget_index"),
    }


def cell_key(row: Mapping, *, collapse_worker_half: bool = False) -> tuple:
    return (row["task"], row["proposer_revision"], row["decoding"], row["memory_mode"],
            row["edit_class"], "all" if collapse_worker_half else row["worker_half"])


def _grid_rows() -> list[dict]:
    """All task × mode × class × half cells, zeros included; proposer/decoding constant for Sweep 2."""
    rows = []
    for task in PRIMARY_TASKS:
        for mode in ("append_only_summary", "none"):
            for cls in ("structural", "local"):
                for half in ("1-10", "11-20"):
                    rows.append({"task": task, "proposer_revision": PROPOSER_REVISION,
                                 "decoding": DECODING, "memory_mode": mode, "edit_class": cls,
                                 "worker_half": half})
    return rows


def cell_summary(rows: Sequence[Mapping], *, collapse_worker_half: bool = False) -> dict:
    cells = {}
    rows_by_cell = defaultdict(list)
    for row in rows:
        rows_by_cell[cell_key(row, collapse_worker_half=collapse_worker_half)].append(row)
    if collapse_worker_half:
        grid = []
        for task in PRIMARY_TASKS:
            for mode in ("append_only_summary", "none"):
                for cls in ("structural", "local"):
                    grid.append((task, PROPOSER_REVISION, DECODING, mode, cls, "all"))
    else:
        grid = [cell_key(r) for r in _grid_rows()]
    for key in grid:
        items = rows_by_cell.get(key, [])
        parents = sorted({r["parent"] for r in items})
        cells["|".join(map(str, key))] = {
            "task": key[0], "proposer_revision": key[1], "decoding": key[2], "memory_mode": key[3],
            "edit_class": key[4], "worker_half": key[5],
            "rows": len(items), "distinct_parents": len(parents),
            "rows_by_parent": dict(sorted(Counter(r["parent"] for r in items).items())),
        }
    return {"collapse_worker_half": bool(collapse_worker_half), "cells": cells,
            "rows": len(rows), "distinct_parents": len({r["parent"] for r in rows})}


def holdout_check(rows: Sequence[Mapping], *, collapse_worker_half: bool = False, min_parents: int = 2) -> dict:
    """Hold out each development parent in turn, removing all its rows (both modes/descendants)."""
    by_cell = defaultdict(list)
    for row in rows:
        by_cell[cell_key(row, collapse_worker_half=collapse_worker_half)].append(row)
    parents = sorted({r["parent"] for r in rows})
    failures = []
    checks = 0
    min_remaining = None
    for parent in parents:
        parent_rows = [r for r in rows if r["parent"] == parent]
        cells_for_parent = sorted({cell_key(r, collapse_worker_half=collapse_worker_half) for r in parent_rows})
        remaining_rows = [r for r in rows if r["parent"] != parent]
        rem_by_cell = defaultdict(set)
        for r in remaining_rows:
            rem_by_cell[cell_key(r, collapse_worker_half=collapse_worker_half)].add(r["parent"])
        for cell in cells_for_parent:
            checks += 1
            n = len(rem_by_cell.get(cell, set()))
            min_remaining = n if min_remaining is None else min(min_remaining, n)
            if n < min_parents:
                failures.append({"parent": parent, "cell": list(cell), "remaining_donor_parents": n})
    return {"ok": not failures, "min_parents_required": min_parents,
            "min_remaining_parents": min_remaining, "parents_checked": len(parents),
            "held_out_lookups_checked": checks, "failures": failures,
            "collapse_worker_half": bool(collapse_worker_half),
            "rule": "remove all rows of held-out parent (both modes/descendants); count distinct remaining parents in that lookup cell"}


def live_edit_classes() -> dict:
    """Reachable live edit classes by the declared legal edit space for the seven T0 tasks."""
    out = {}
    for task in PRIMARY_TASKS:
        fam = features.NODE_INFO[task]["family"]
        # OpenML templates expose model_type/scaler/class_weight/imputer (structural keys);
        # MLP nodes expose only numeric hyperparameters in train.py.
        out[task] = ("structural", "local") if fam == "openml" else ("local",)
    return out


def live_cells_report(rows: Sequence[Mapping], *, collapse_worker_half: bool = False,
                      min_parents: int = 2) -> dict:
    classes = live_edit_classes()
    halves = ("all",) if collapse_worker_half else ("1-10", "11-20")
    by_cell = defaultdict(set)
    row_count = Counter()
    for row in rows:
        key = cell_key(row, collapse_worker_half=collapse_worker_half)
        by_cell[key].add(row["parent"])
        row_count[key] += 1
    cells, failures = [], []
    for task in PRIMARY_TASKS:
        for cls in classes[task]:
            for half in halves:
                key = (task, PROPOSER_REVISION, DECODING, "append_only_summary", cls, half)
                n = len(by_cell.get(key, set()))
                cells.append({"task": task, "proposer_revision": PROPOSER_REVISION, "decoding": DECODING,
                              "memory_mode": "append_only_summary", "edit_class": cls,
                              "worker_half": half, "distinct_parents": n,
                              "rows": row_count.get(key, 0)})
                if n < min_parents:
                    failures.append({"cell": list(key), "remaining_donor_parents": n})
    return {"ok": not failures, "min_parents_required": min_parents, "cells": cells,
            "empty_or_undercovered": failures,
            "rule": ("live policy Gemma 4 31B-it thinking off, append_only_summary mode, seven T0 tasks; "
                     "structural edit class reachable only where the node's legal edit space contains a "
                     "structural key (OpenML templates); both worker halves reachable because W=20 credits "
                     "span 11-20 and 1-10; every cross-product cell enumerated including empty cells"),
            "collapse_worker_half": bool(collapse_worker_half)}


def choose_branch(fine: Mapping, collapsed: Mapping) -> dict:
    """Branch rule from the Science ruling §3; counts do not themselves authorize launch."""
    fine_pass = bool(fine.get("holdout_ok")) and bool(fine.get("live_ok"))
    collapse_pass = bool(collapsed.get("holdout_ok")) and bool(collapsed.get("live_ok"))
    if fine_pass:
        return {"map": "fine", "omit_M": False, "collapse_disclosure": None,
                "rule": "fine map passes both tests"}
    if collapse_pass:
        return {"map": "collapsed", "omit_M": False,
                "collapse_disclosure": "weaker budget match (worker halves collapsed globally once)",
                "rule": "fine map failed; collapsed map passes both tests"}
    return {"map": "omit_M", "omit_M": True,
            "collapse_disclosure": "both fine and collapsed maps fail count tests",
            "rule": "omit M globally and freeze F-X as primary"}


# --------------------------------------------------------------------------------------- X availability

X_FIELDS = ("remaining_worker_credits", "manager_calls", "incumbent_metric", "recorded_gain_sigma",
            "previous_keeps", "trials_since_last_keep", "recent_increment_1", "recent_increment_2",
            "recent_increment_3", "history_length", "masked_dropped_lines", "mode_indicator")


def _parse_prompt_payload(payload) -> dict:
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except ValueError as exc:
            raise DonorSupportError("roster prompt payload is not JSON") from exc
    if not isinstance(payload, Mapping) or set(payload) != {"state", "proposal", "question", "options"}:
        raise DonorSupportError("roster prompt payload keys differ from the common projection")
    state = payload.get("state")
    if not isinstance(state, str):
        raise DonorSupportError("roster prompt state is not text")
    out = {"state": state}
    m = _BUDGET_RE.search(state)
    if m:
        out["trial"] = int(m.group(1))
        out["worker_runs_used"] = int(m.group(2))
        out["worker_runs_total"] = int(m.group(3))
        out["remaining_worker_credits"] = out["worker_runs_total"] - out["worker_runs_used"]
    else:
        m = _BUDGET_OLD_RE.search(state)
        if m:
            out["trial"] = int(m.group(1))
    mem = _MEMORY_RE.search(state)
    if mem:
        out["mode"] = mem.group(1)
    inc = _INC_RE.search(state)
    if inc:
        metric_txt, gain_txt = inc.group(1).strip(), inc.group(2).strip()
        out["incumbent_metric"] = float(metric_txt) if metric_txt.lower() != "nan" else None
        out["recorded_gain_sigma"] = float(gain_txt) if gain_txt.lower() != "n/a" else None
    lines = []
    if "History (oldest first):" in state:
        tail = state.split("History (oldest first):", 1)[1]
        for line in tail.splitlines():
            m = _HIST_LINE_RE.match(line.strip())
            if m:
                lines.append((int(m.group(1)), m.group(2).strip()))
    elif "Prior trial memory:" in state:
        tail = state.split("Prior trial memory:", 1)[1]
        for line in tail.splitlines():
            m = re.match(r"^\S+-trial-(\d+): decision=([^;]+);", line.strip())
            if m:
                lines.append((int(m.group(1)), m.group(2).strip()))
    out["history_lines"] = lines
    keeps = []
    increments = []
    for t, outcome in lines:
        if outcome.startswith("kept"):
            keeps.append(t)
        m = re.search(r"z\s+([+-]?[0-9]*\.?[0-9]+)", outcome)
        if m and not outcome.startswith(("skipped", "no valid metric")):
            try:
                val = float(m.group(1))
                if val == val and abs(val) != float("inf"):
                    increments.append(val)
            except ValueError:
                pass
    out["previous_keeps"] = len(keeps)
    out["last_keep_t"] = keeps[-1] if keeps else None
    out["increments_most_recent_first"] = increments[::-1]
    return out


def x_availability(inputs: Sequence[Mapping], targets: Sequence[Mapping],
                   table_by_pid: Mapping[str, Mapping] | None = None,
                   masked_dropped_counts: Mapping[str, int] | None = None) -> dict:
    """Availability counts on the 757 training rows; decide full/reduced X by masked-count availability only."""
    if len(inputs) != 757 or len(targets) != 757:
        raise DonorSupportError("X availability requires the 757 training rows")
    by_tgt = {r["proposal_id"]: r for r in targets}
    counts = {field: {"rows": 757, "available": 0, "missing_expected": 0,
                      "missing_unexpected": 0} for field in X_FIELDS}
    masked_missing = 757
    parse_errors = []
    trial_total_mismatch = 0
    actual_dropped_inferable = 0
    for inp in inputs:
        pid = inp["proposal_id"]
        tgt = by_tgt.get(pid)
        if tgt is None or tgt.get("node") != inp.get("node") or tgt.get("instance") != inp.get("instance"):
            raise DonorSupportError(f"{pid}: input/target identity disagreement")
        try:
            parsed = _parse_prompt_payload(inp.get("prompt"))
        except DonorSupportError as exc:
            parse_errors.append(f"{pid}: {exc}")
            continue
        # remaining credits: prompt budget line and table feature must agree when both exist
        table = (table_by_pid or {}).get(pid)
        frac_remaining = None
        if table is not None:
            fr = (table.get("features") or {}).get("budget_frac_left")
            if _finite(fr):
                frac_remaining = int(round(W * float(fr)))
        rem = parsed.get("remaining_worker_credits")
        if rem is not None and 1 <= rem <= W and (frac_remaining is None or frac_remaining == rem):
            counts["remaining_worker_credits"]["available"] += 1
        else:
            counts["remaining_worker_credits"]["missing_unexpected"] += 1
        # manager calls through current proposal: trial number/budget index available; note caveat
        trial = parsed.get("trial")
        table_b = table.get("budget_index") if table is not None else None
        if trial is not None and (table_b is None or int(table_b) == trial):
            counts["manager_calls"]["available"] += 1
        else:
            counts["manager_calls"]["missing_unexpected"] += 1
        if parsed.get("incumbent_metric") is not None:
            counts["incumbent_metric"]["available"] += 1
        else:
            counts["incumbent_metric"]["missing_unexpected"] += 1
        if parsed.get("recorded_gain_sigma") is not None:
            counts["recorded_gain_sigma"]["available"] += 1
        else:
            counts["recorded_gain_sigma"]["missing_expected"] += 1
        if "previous_keeps" in parsed:
            counts["previous_keeps"]["available"] += 1
            if parsed["previous_keeps"] == 0:
                counts["trials_since_last_keep"]["missing_expected"] += 1
            elif parsed.get("last_keep_t") is not None and trial is not None:
                if trial >= parsed["last_keep_t"]:
                    counts["trials_since_last_keep"]["available"] += 1
                else:
                    counts["trials_since_last_keep"]["missing_unexpected"] += 1
            else:
                counts["trials_since_last_keep"]["missing_unexpected"] += 1
        else:
            counts["previous_keeps"]["missing_unexpected"] += 1
            counts["trials_since_last_keep"]["missing_unexpected"] += 1
        incs = parsed.get("increments_most_recent_first", [])
        for k in range(3):
            key = f"recent_increment_{k + 1}"
            if k < len(incs):
                counts[key]["available"] += 1
            else:
                counts[key]["missing_expected"] += 1
        if parsed.get("history_lines") is not None:
            counts["history_length"]["available"] += 1
            if trial is not None:
                total_prior = trial - 1  # profile includes baseline t1 when present
                maybe_dropped = total_prior - len(parsed["history_lines"])
                if maybe_dropped > 0:
                    actual_dropped_inferable += 1
                if maybe_dropped < 0:
                    trial_total_mismatch += 1
        else:
            counts["history_length"]["missing_unexpected"] += 1
        if parsed.get("mode") in ("append_only_summary", "none"):
            counts["mode_indicator"]["available"] += 1
        else:
            counts["mode_indicator"]["missing_unexpected"] += 1
        # masked dropped-line counts require a tokenizer replay; only supplied counts are admissible
        if masked_dropped_counts is not None and isinstance(masked_dropped_counts.get(pid), int) \
                and masked_dropped_counts[pid] >= 0:
            counts["masked_dropped_lines"]["available"] += 1
            masked_missing -= 1
    if counts["masked_dropped_lines"]["available"] == 0:
        counts["masked_dropped_lines"]["missing_expected"] = 757
    else:
        counts["masked_dropped_lines"]["missing_expected"] = masked_missing
    reduced_required_bad = sum(
        counts[f]["missing_unexpected"] + (counts[f]["missing_expected"] if f not in
        ("recorded_gain_sigma", "trials_since_last_keep", "recent_increment_1", "recent_increment_2",
         "recent_increment_3") else 0)
        for f in X_FIELDS if f not in ("masked_dropped_lines",))
    full_available = counts["masked_dropped_lines"]["available"] == 757
    return {
        "rows": 757, "fields": counts, "parse_errors": parse_errors[:5],
        "trial_history_mismatches": trial_total_mismatch,
        "actual_dropped_inferable_rows": actual_dropped_inferable,
        "masked_dropped_available_rows": counts["masked_dropped_lines"]["available"],
        "full_X_available": full_available,
        "x_mode_decision": "full" if full_available else "reduced",
        "reason": ("complete masked dropped-line count on all 757 rows" if full_available else
                   "masked dropped-line count unavailable on 757/757 rows; omit only that count globally and "
                   "label reduced X; never substitute actual dropped count or choose by performance"),
        "reduced_required_unexpected_missing": reduced_required_bad,
        "manager_calls_note": "trial number/budget_index is present; verify invalid-request counting against the ledger before use",
        "no_label_or_forecast_output": True,
    }


# ---------------------------------------------------------------------------------- population reconcile

def load_g2_and_p4(repo_root: Path) -> dict:
    repo_root = Path(repo_root)
    g2_path = repo_root / G2_REL
    if sha256_file(g2_path) != G2_SHA:
        raise DonorSupportError("G2 constants sha256 differs from pin")
    g2 = json.loads(g2_path.read_text())
    g2_rows = {task: {"A1": int(g2["nodes"][task]["rows"]["A1"]),
                      "A2": int(g2["nodes"][task]["rows"]["A2"]),
                      "dev_instances": len(g2["nodes"][task]["dev_instances"])}
               for task in PRIMARY_TASKS}
    p4_build = {}
    for rel in P4_BUILD_RELS:
        p = repo_root / rel
        d = json.loads(p.read_text())
        p4_build[rel] = {"counts": d.get("counts"), "sha256": sha256_file(p)}
    suites_path = repo_root / P4_CELL_SUITES_REL
    suites = json.loads(suites_path.read_text())
    return {"g2": {"sha256": G2_SHA, "rows": g2_rows, "A2_total": sum(v["A2"] for v in g2_rows.values()),
                   "A1_total": sum(v["A1"] for v in g2_rows.values()),
                   "dev_instances_total": sum(v["dev_instances"] for v in g2_rows.values())},
            "p4_builds": p4_build,
            "p4_cell": {"path": P4_CELL_SUITES_REL,
                        "aggregate_n_dev": suites["aggregate"]["n_dev"],
                        "suites_T0_n_dev": suites["suites"]["T0"]["n_dev"]}}


def reconcile_populations(roster: dict, repo_root: Path) -> dict:
    train_counts = Counter(r["node"] for r in roster["train_targets"])
    dev_counts = Counter(r["node"] for r in roster["dev_targets"])
    meta = load_g2_and_p4(repo_root)
    g2 = meta["g2"]
    per_task = {}
    for task in PRIMARY_TASKS:
        expected = EXPECTED_DEV_TASK_ROWS[task]
        dev_n = dev_counts[task]
        g2_n = g2["rows"][task]["A2"]
        per_task[task] = {"roster_dev": dev_n, "expected_dev": expected,
                          "g2_A2_rows": g2_n, "g2_minus_roster": g2_n - dev_n,
                          "match_expected_dev": dev_n == expected}
    return {
        "roster": {"train_rows": len(roster["train_targets"]),
                   "train_starts": len({r["instance"] for r in roster["train_targets"]}),
                   "dev_rows": len(roster["dev_targets"]),
                   "dev_starts": len({r["instance"] for r in roster["dev_targets"]}),
                   "tasks": sorted(train_counts), "per_task_dev": per_task,
                   "roster_files": roster.get("roster_files", {})},
        "g2_371": {"sha256": g2["sha256"], "A1_total": g2["A1_total"], "A2_total": g2["A2_total"],
                   "dev_instances": g2["dev_instances_total"],
                   "relation": "G2 A2 rows 371 = roster dev 181 + 190 train-repeat exclusions"},
        "p4_371": {"aggregate_n_dev": meta["p4_cell"]["aggregate_n_dev"],
                   "suites_T0_n_dev": meta["p4_cell"]["suites_T0_n_dev"],
                   "t1_n_dev": meta["p4_cell"]["aggregate_n_dev"] - meta["p4_cell"]["suites_T0_n_dev"],
                   "wdbc_dev_rows": 24, "seven_task_T0_dev": sum(EXPECTED_DEV_TASK_ROWS.values()),
                   "relation": "P4 validation 371 spans suites: T0 205 (roster181 + WDBC24) + T1 166",
                   "builds_val": {rel: b["counts"]["val"] for rel, b in meta["p4_builds"].items()}},
        "distinct_371_warning": ("G2 371 = seven-task dev A2 rows before repeat exclusions; P4 371 = T0+T1 "
                                 "suite validation rows; they are different populations"),
    }


# ------------------------------------------------------------------------------------------- collector

def collect(sweep2_table: Path, sweep2_release: Path, roster_dir: Path, out_dir: Path, *,
            repo_root: Path | None = None, bound_vectors: Path | None = None,
            bound_sha256: str = BOUND_PARENT_SHA, split=None, checkout_sha: str | None = None) -> dict:
    out_dir = Path(out_dir)
    if out_dir.exists():
        raise DonorSupportError(f"{out_dir}: output directory already exists")
    repo_root = Path(repo_root) if repo_root else Path(__file__).resolve().parents[2]
    split_obj = split if split is not None else p3_split.load(p3_split.DEFAULT_PATH)
    if p3_split.sha256_bytes(p3_split.render(split_obj)) != P3_SPLIT_SHA:
        raise DonorSupportError("not the pinned P3 v1 split")
    assign = p3_split.assignment(split_obj)
    table_rows, tmeta = read_sweep2_table_train_dev(Path(sweep2_table), assign)
    labels, lmeta = read_sweep2_labels(Path(sweep2_release), assign)
    roster = load_roster(Path(roster_dir))
    by_pid = {r["proposal_id"]: r for r in table_rows}
    if len(by_pid) != len(table_rows):
        raise DonorSupportError("duplicate proposal id in allowlisted table")
    # roster rows must join the P3 train/dev table split and node, and no test instance
    for name, rows in (("train", roster["train_targets"]), ("dev", roster["dev_targets"])):
        for row in rows:
            inst, split = row["instance"], assign.get(row["instance"])
            if split is None or split["split"] != name or split["node"] != row["node"]:
                raise DonorSupportError(f"{name} roster row {row['proposal_id']} disagrees with P3 split")
            if row["proposal_id"] not in by_pid:
                raise DonorSupportError(f"roster {name} row missing from allowlisted table")
            if by_pid[row["proposal_id"]]["node"] != row["node"] or \
                    by_pid[row["proposal_id"]]["instance"] != row["instance"]:
                raise DonorSupportError(f"roster {name} row disagrees with table identity")
    labels_by_pid = {l["proposal_id"]: l for l in labels}
    for row in roster["dev_targets"]:
        if row["proposal_id"] not in labels_by_pid:
            raise DonorSupportError(f"dev roster row {row['proposal_id']} lacks a traindev label row")
    dev_rows = [derive_donor_row(by_pid[r["proposal_id"]], r) for r in roster["dev_targets"]]
    if len(dev_rows) != 181 or len({r["parent"] for r in dev_rows}) != 21:
        raise DonorSupportError("derived dev donor rows are not 181/21")
    # upper-bound layers
    fine_cells = cell_summary(dev_rows, collapse_worker_half=False)
    collapse_cells = cell_summary(dev_rows, collapse_worker_half=True)
    fine_hold = holdout_check(dev_rows, collapse_worker_half=False)
    collapse_hold = holdout_check(dev_rows, collapse_worker_half=True)
    fine_live = live_cells_report(dev_rows, collapse_worker_half=False)
    collapse_live = live_cells_report(dev_rows, collapse_worker_half=True)
    upper_decision = choose_branch({"holdout_ok": fine_hold["ok"], "live_ok": fine_live["ok"]},
                                   {"holdout_ok": collapse_hold["ok"], "live_ok": collapse_live["ok"]})
    upper_layer = {
        "name": "UPPER BOUND (counts before vector binding to parent 114ed39e)",
        "fine": {"cells": fine_cells, "holdout": fine_hold, "live_cells": fine_live},
        "collapsed": {"cells": collapse_cells, "holdout": collapse_hold, "live_cells": collapse_live},
        "branch": upper_decision,
        "implication": (("M fails on the upper bound for both fine and collapsed maps; any Ada vector "
                         "binding can only remove rows -> omit M globally and freeze F-X as primary")
                        if upper_decision["omit_M"] else
                        (f"upper-bound map {upper_decision['map']} passes both tests; "
                         "unverified until vector binding to parent 114ed39e")),
    }
    # bound layer (optional)
    bound_layer = {"name": "BOUND LAYER (rows bound to parent 114ed39e)",
                   "available": False, "reason": "parent vector file not supplied or not found"}
    if bound_vectors is not None and Path(bound_vectors).is_file():
        bpath = Path(bound_vectors)
        digest = sha256_file(bpath)
        if digest != bound_sha256:
            bound_layer.update({"available": True, "accepted": False,
                                "reason": f"vector file sha256 {digest} != parent {bound_sha256}"})
        else:
            raw_text = bpath.read_text()
            bound_ids = set()
            try:
                if raw_text.lstrip().startswith("{"):
                    obj = json.loads(raw_text)
                    if isinstance(obj, dict):
                        for pid, vec in obj.items():
                            if pid in by_pid and isinstance(vec, list) and len(vec) == 12:
                                bound_ids.add(pid)
                else:
                    for line in raw_text.splitlines():
                        if not line.strip():
                            continue
                        row = json.loads(line)
                        pid = row.get("proposal_id")
                        vec = row.get("probabilities", row.get("probability"))
                        if pid in by_pid and isinstance(vec, (list, tuple)) and len(vec) == 12:
                            bound_ids.add(pid)
            except (ValueError, TypeError) as exc:
                raise DonorSupportError(f"bound vector file unreadable: {exc}") from exc
            bound_targets = [r for r in roster["dev_targets"] if r["proposal_id"] in bound_ids]
            bound_rows = [derive_donor_row(by_pid[r["proposal_id"]], r) for r in bound_targets]
            bfine = cell_summary(bound_rows, collapse_worker_half=False)
            bcol = cell_summary(bound_rows, collapse_worker_half=True)
            bfh = holdout_check(bound_rows, collapse_worker_half=False)
            bch = holdout_check(bound_rows, collapse_worker_half=True)
            bfl = live_cells_report(bound_rows, collapse_worker_half=False)
            bcl = live_cells_report(bound_rows, collapse_worker_half=True)
            bdec = choose_branch({"holdout_ok": bfh["ok"], "live_ok": bfl["ok"]},
                                 {"holdout_ok": bch["ok"], "live_ok": bcl["ok"]})
            bound_layer = {
                "name": "BOUND LAYER (rows bound to parent 114ed39e)", "available": True, "accepted": True,
                "vector_file_sha256": digest, "bound_rows": len(bound_rows),
                "bound_parents": len({r["parent"] for r in bound_rows}),
                "fine": {"cells": bfine, "holdout": bfh, "live_cells": bfl},
                "collapsed": {"cells": bcol, "holdout": bch, "live_cells": bcl},
                "branch": bdec,
                "no_forecast_values_output": True,
            }
    # X availability on 757 train rows
    train_table = {r["proposal_id"]: by_pid[r["proposal_id"]] for r in roster["train_targets"]}
    x = x_availability(roster["train_inputs"], roster["train_targets"], train_table)
    reconcile = reconcile_populations(roster, repo_root)
    if any(not v["match_expected_dev"] for v in reconcile["roster"]["per_task_dev"].values()):
        raise DonorSupportError("roster dev task counts do not match the published T0 counts")
    try:
        checkout = checkout_sha if checkout_sha is not None else \
            __import__("subprocess").check_output(["git", "-C", str(repo_root), "rev-parse", "HEAD"]).decode().strip()
    except Exception:
        checkout = checkout_sha
    payload = {
        "schema": SCHEMA,
        "checkout_commit": checkout,
        "split_file_sha256": P3_SPLIT_SHA,
        "roster_manifest_sha256": ROSTER_SHA,
        "sweep2_receipt_sha256": SWEEP2_RECEIPT,
        "inputs": {"table": tmeta, "labels": lmeta},
        "population_reconciliation": reconcile,
        "upper_bound": upper_layer,
        "bound_layer": bound_layer,
        "x_feature_availability": x,
        "reader_contract": {"p3_allowlist_before_row_decode": True,
                            "labels_via": "release.traindev_labels pinned receipt",
                            "forbidden_opened": [],
                            "no_gain_label_forecast_or_ranking_output": True},
    }
    out_dir.mkdir(parents=True, mode=0o700, exist_ok=False)
    files = {}
    for name, obj in (("donor_support.json", payload), ("upper_bound.json", upper_layer),
                      ("population_reconciliation.json", reconcile), ("x_availability.json", x)):
        raw = (json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=True) + "\n").encode()
        (out_dir / name).write_bytes(raw)
        files[name] = sha256_bytes(raw)
    receipt = {"schema": SCHEMA, "out_dir": str(out_dir), "files": files,
               "checkout_commit": checkout, "upper_bound": upper_layer["branch"],
               "bound_layer_available": bound_layer["available"],
               "x_mode_decision": x["x_mode_decision"]}
    (out_dir / "OUTPUTS.json").write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
    return receipt


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    for flag in ("sweep2-table", "sweep2-release", "roster", "out"):
        c.add_argument(f"--{flag}", required=True)
    c.add_argument("--repo-root")
    c.add_argument("--bound-vectors")
    c.add_argument("--bound-sha256", default=BOUND_PARENT_SHA)
    a = ap.parse_args(argv)
    try:
        res = collect(Path(a.sweep2_table), Path(a.sweep2_release), Path(a.roster), Path(a.out),
                      repo_root=Path(a.repo_root) if a.repo_root else None,
                      bound_vectors=Path(a.bound_vectors) if a.bound_vectors else None,
                      bound_sha256=a.bound_sha256)
    except DonorSupportError as exc:
        print(f"REFUSED: {exc}")
        return 2
    print(json.dumps(res, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
