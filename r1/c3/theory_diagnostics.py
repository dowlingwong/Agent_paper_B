"""Descriptive P1/P2 theory diagnostics for the released C3 train/dev logs.

This module deliberately has two entry modes:

* ``preflight`` is label-free.  It verifies the pinned sweep index, reads only
  the P3 train/dev root ledgers, and reports whether complete chronological
  ledgers are available outside sealed paths.  It never calls
  :func:`r1.c3.release.traindev_labels`.
* ``run`` first performs that preflight, verifies the receipted proposal-table
  pin, and only then obtains labels through
  :func:`r1.c3.release.traindev_labels`.  It emits aggregate JSON/Markdown only.

The required proposal-table SHA-256 pin necessitates reading the full bytes of
the mixed ``proposals.jsonl`` file.  Only P3 train/dev rows are JSON-parsed and
retained; other lines are skipped by proposal id before row parsing.  This is
not byte-strict train/dev-only table access and remains subject to the
coordinator's scope decision.

The primary P1 estimand is the equal-node mean of instance-balanced OOF
squared-error reduction over the seven primary T0 nodes, separately per sweep.
Three instance-grouped folds are fixed by
``int(sha256("theory_diagnostics_p1/v1:" + instance_id).hexdigest(), 16) % 3``;
both memory modes of an instance always share a fold.  P1 uses
``Ridge(alpha=1.0, solver="lsqr", fit_intercept=True)`` and 10,000 paired
PCG64 instance resamples (seed 20261210).  Train->dev is a sensitivity.

P2 uses all nine P3 train+dev instances per node.  Its primary summaries are the
within-spell Pearson correlation and the within-minus-boundary difference,
with root-equal pair weights and 10,000 node-stratified PCG64 resamples (seed
20261211).  Both memory modes are required within a node; their correlations
are averaged within node and supported primary nodes are then averaged equally.
These are descriptive diagnostics, not confirmatory tests and not inputs to A4
arm design or selection before the A4 freeze/signed omission.

Exact P1 token templates (1-based proposal-attempt ordinal ``p``; ``j < p``)::

    node=<node>
    mode=<memory_mode>
    chronology=raw_ledger
    cur:position_available=1
    cur:position=<p>
    cur:symbol=<symbol>                 (or cur:missing=1)
    cur:value=<canonical-json-literal>
    slot<j>:position=<j>
    slot<j>:present=0|1
    slot<j>:symbol=<symbol>             (when present)
    slot<j>:value=<canonical-json-literal> (when present)
    slot<j>:missing=1                   (when absent)
    aug:slot<j>:available=0|1

The only standardized continuous P1 inputs are ``cur:position`` and each
available earlier ``aug:slot<j>:delta_z = delta_hat / sigma_node``.  Means and
population standard deviations are fitted on the relevant training rows only;
unavailable earlier results are zero-filled *after* scaling and retain the
hashed availability mask.  Literal values are categorical canonical JSON, not
numeric inputs.  The fixed hasher is ``FeatureHasher(n_features=16384,
alternate_sign=False, input_type="string")``.

If a complete raw ledger is unavailable, the fixed table-only fallback uses
``table_slot<k>`` tokens in observed table order, ``cur:position=unknown`` and
explicit ``gap:after_budget=<a>:before_budget=<b>:missing=<n>`` tokens for
budget jumps.  It never treats ``budget_index`` as attempt position.  P2 is
unavailable in that fallback because table rows cannot reconstruct spells.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import os
import platform
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import sparse
from sklearn.feature_extraction import FeatureHasher
from sklearn.linear_model import Ridge

from r1.c3 import p3_split
from r1.c3.analysis_guard import refuse_sealed
from r1.harness import REPO


SCHEMA = "r1.c3_theory_diagnostics/v1"
P1_BOOTSTRAP_SEED = 20261210
P2_BOOTSTRAP_SEED = 20261211
BOOTSTRAP_REPLICATES = 10_000
P1_FOLDS = 3
HASH_FEATURES = 16_384
PRIMARY_NODES = tuple(n for n in p3_split.T0_NODES if n != "openml_wdbc")
SENSITIVITY_NODES = ("openml_wdbc",)
MODES = ("none", "append_only_summary")
SPLIT_PATH = "r1/c3/splits/c3_p3_split_v1.json"

SWEEP1_INDEX_SHA256 = "812468e26c0901a6cb5b3241f44a46fd4d1d2e498d172b76d63b1e91f6d835ab"
SWEEP2_INDEX_SHA256 = "b4697c496ca00659b8768afad238ae1bd20e1335597dd6a69cfdc1a23b7460b4"
SWEEP1_INDEX_PATH = "results/r1/pilot/C3_sweep_index_20261028T033315Z.json"
SWEEP1_CLASSIFICATION_PATH = "results/r1/evidence/C3_sweep_classification_20261028.json"
SWEEP1_CLASSIFICATION_SHA256 = "bb6d891c499f0fc187726ed7c8c1e1bce107a029b9106ccb95115989c0c0f1dc"
SWEEP2_INDEX_PATH = (
    "results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/"
    "C3_sweep2_index_s2ev-20261119-a.json"
)
PROPOSAL_PINS = {
    "sweep1": "b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4",
    "sweep2": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
}
INDEX_PINS = {"sweep1": SWEEP1_INDEX_SHA256, "sweep2": SWEEP2_INDEX_SHA256}
INDEX_PATHS = {"sweep1": SWEEP1_INDEX_PATH, "sweep2": SWEEP2_INDEX_PATH}
RECEIPT_PINS = {
    "sweep1": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
    "sweep2": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
}
AUTHORITY = {
    "labels": "R1-S2-LABELS-TRAINDEV-RELEASE",
    "sweep1": "R1-SWEEP1-RELEASE-COMPAT; R1-SWEEP1-CLASSIFY",
    "sweep2": "R1-SWEEP2-LABELS-FREEZE",
    "resampling_unit": "P3 instance <node>__s<seed>, both memory modes together",
    "firewall": (
        "Diagnostic outputs do not inform A4 arm design or selection before the A4 freeze "
        "or signed omission is recorded."
    ),
}

_PROTECTED_KEYS = frozenset(
    {
        "delta_label",
        "delta_hat",
        "se_label",
        "proposal_id",
        "candidate_hash",
        "incumbent_hash",
        "raw_proposal_chars",
        "worker_memory_context_text",
        "parsed_metrics",
        "metric",
        "edit",
        "table_rows",
        "campaigns",
        "start_files",
    }
)
_INSTANCE_RE = re.compile(r"\b[A-Za-z0-9_]+__s\d+\b")
_PID_RE = re.compile(r'"proposal_id"\s*:\s*"([^"\\]+)"')


class DiagnosticsError(RuntimeError):
    """A fail-closed refusal; messages never contain protected row values."""


@dataclass
class SourcePreflight:
    source: str
    report: dict
    assignment: dict[str, dict]
    index: dict
    table_rows: list[dict] | None
    campaigns: dict[tuple[str, str], list[dict]]
    chronology: str
    source_names: dict[str, str]


def _sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_file(path: Path) -> str:
    refuse_sealed(path)
    return _sha_bytes(path.read_bytes())


def _root_hash(instance: str) -> str:
    return hashlib.sha256(instance.encode("utf-8")).hexdigest()


def _canonical_literal(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def _finite_number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    out = float(value)
    return out if math.isfinite(out) else None


def _positive_int(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        return None
    return value


def _json_loads(data: bytes | str, what: str) -> Any:
    try:
        return json.loads(data)
    except (TypeError, ValueError) as exc:
        raise DiagnosticsError(f"{what} is not valid JSON") from exc


def _read_json(path: Path, what: str) -> tuple[Any, str]:
    refuse_sealed(path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise DiagnosticsError(f"{what} is unavailable") from exc
    return _json_loads(raw, what), _sha_bytes(raw)


def _assignment(paper_root: Path) -> dict[str, dict]:
    path = paper_root / SPLIT_PATH
    try:
        split = p3_split.load(path, sha256=p3_split.P3_SPLIT_SHA256)
    except Exception as exc:  # the pinned split is a hard boundary
        raise DiagnosticsError("the pinned P3 split is unavailable or invalid") from exc
    out: dict[str, dict] = {}
    for node, blocks in split["t0"]["nodes"].items():
        for split_name in ("train", "dev"):
            for instance in blocks[split_name]:
                out[instance] = {"node": node, "split": split_name}
    return out


def _instance_from_pid(pid: str) -> str | None:
    if not isinstance(pid, str) or ":" not in pid:
        return None
    instance = pid.split(":", 1)[1].rsplit(":t", 1)[0]
    return instance if re.fullmatch(r"[A-Za-z0-9_]+__s\d+", instance) else None


def _expected_pid(source_name: str, instance: str, budget_index: int) -> str:
    return f"{source_name}:{instance}:t{budget_index:03d}"


def _instance_seed(instance: str) -> int:
    return int(instance.rsplit("__s", 1)[1])


def _fold_of(instance: str) -> int:
    digest = hashlib.sha256(("theory_diagnostics_p1/v1:" + instance).encode("utf-8")).hexdigest()
    return int(digest, 16) % P1_FOLDS


def _repo_path(paper_root: Path, value: str, what: str) -> Path:
    rel = Path(value)
    if rel.is_absolute() or not rel.parts or ".." in rel.parts:
        raise DiagnosticsError(f"{what} must be a repository-relative path")
    path = paper_root / rel
    refuse_sealed(path)
    resolved = path.resolve()
    if not resolved.is_relative_to(paper_root.resolve()):
        raise DiagnosticsError(f"{what} escapes the paper root")
    return path


def _load_index(source: str, paper_root: Path, index_path: str | Path | None) -> tuple[dict, Path, str]:
    raw_path = Path(index_path) if index_path is not None else paper_root / INDEX_PATHS[source]
    refuse_sealed(raw_path)
    try:
        raw = raw_path.read_bytes()
    except OSError as exc:
        raise DiagnosticsError(f"{source} ledger index is unavailable") from exc
    got = _sha_bytes(raw)
    if got != INDEX_PINS[source]:
        raise DiagnosticsError(f"{source} ledger index hash does not match its pin")
    index = _json_loads(raw, f"{source} ledger index")
    if not isinstance(index, dict) or index.get("schema") != "r1.c3_sweep_index/1":
        raise DiagnosticsError(f"{source} ledger index has the wrong schema")
    if source == "sweep1" and raw_path.resolve() != (paper_root / SWEEP1_INDEX_PATH).resolve():
        raise DiagnosticsError("sweep1 ledger index is not the pinned authority path")
    if (not isinstance(index.get("nodes"), list) or len(index["nodes"]) != len(p3_split.T0_NODES)
            or set(index["nodes"]) != set(p3_split.T0_NODES)
            or index.get("instances") != 18 or index.get("runs") != 20):
        raise DiagnosticsError(f"{source} ledger index has an unexpected design")
    modes = [s.get("memory_mode") for s in index.get("sweeps", [])]
    if len(modes) != 2 or set(modes) != set(MODES):
        raise DiagnosticsError(f"{source} ledger index does not bind both memory modes")
    return index, raw_path, got


def _sweep1_classification(paper_root: Path, index: dict) -> dict[str, dict]:
    """Verify the receipt-bound sidecar before applying any pilot->evidence mapping."""
    path = paper_root / SWEEP1_CLASSIFICATION_PATH
    refuse_sealed(path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise DiagnosticsError("sweep1 classification sidecar is unavailable") from exc
    if _sha_bytes(raw) != SWEEP1_CLASSIFICATION_SHA256:
        raise DiagnosticsError("sweep1 classification sidecar hash does not match its pin")
    classification = _json_loads(raw, "sweep1 classification sidecar")
    if (not isinstance(classification, dict)
            or classification.get("schema") != "r1.c3_classification/1"
            or classification.get("label") != "EVIDENCE"
            or classification.get("decision_id") != "R1-SWEEP1-CLASSIFY"):
        raise DiagnosticsError("sweep1 classification sidecar identity mismatch")
    bound_index = classification.get("index") or {}
    if (bound_index.get("path") != SWEEP1_INDEX_PATH
            or bound_index.get("sha256") != SWEEP1_INDEX_SHA256):
        raise DiagnosticsError("sweep1 classification sidecar does not bind the pinned index")
    entries = classification.get("sweeps")
    if not isinstance(entries, list) or len(entries) != 2:
        raise DiagnosticsError("sweep1 classification sidecar does not bind both memory modes")
    by_mode = {entry.get("memory_mode"): entry for entry in entries}
    if set(by_mode) != set(MODES):
        raise DiagnosticsError("sweep1 classification sidecar memory-mode mismatch")
    indexed = {sweep.get("memory_mode"): sweep for sweep in index.get("sweeps", [])}
    for mode, entry in by_mode.items():
        old_out = Path(indexed[mode]["out"])
        expected_new = Path("results/r1/evidence") / old_out.name
        if entry.get("old_dir") != str(old_out) or entry.get("new_dir") != str(expected_new):
            raise DiagnosticsError("sweep1 classification sidecar path mapping mismatch")
        if not isinstance(entry.get("manifest_sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", entry["manifest_sha256"]):
            raise DiagnosticsError("sweep1 classification sidecar lacks a manifest hash")
    return by_mode


def _indexed_mode_paths(source: str, paper_root: Path, index: dict) -> dict[str, dict]:
    """Resolve index paths, applying the verified sweep-1 pilot->evidence mapping."""
    classification = _sweep1_classification(paper_root, index) if source == "sweep1" else None
    out: dict[str, dict] = {}
    for sweep in index["sweeps"]:
        mode = sweep["memory_mode"]
        old_out = Path(sweep["out"])
        if source == "sweep1":
            if old_out.parts[:3] != ("results", "r1", "pilot"):
                raise DiagnosticsError("sweep1 index has an unrecognized collection path")
            new_out = Path(classification[mode]["new_dir"])
            try:
                manifest_rel = new_out / Path(sweep["manifest"]).relative_to(old_out)
                ledgers_rel = new_out / Path(sweep["ledgers"]).relative_to(old_out)
            except ValueError as exc:
                raise DiagnosticsError("sweep1 index paths do not share the collection root") from exc
        else:
            new_out = old_out
            manifest_rel = Path(sweep["manifest"])
            ledgers_rel = Path(sweep["ledgers"])
        out[mode] = {
            "out": _repo_path(paper_root, str(new_out), "collection path"),
            "manifest": _repo_path(paper_root, str(manifest_rel), "manifest path"),
            "ledgers": _repo_path(paper_root, str(ledgers_rel), "ledger path"),
        }
        if classification is not None:
            out[mode]["classification_manifest_sha256"] = classification[mode]["manifest_sha256"]
    return out


def _read_ledger(path: Path) -> tuple[list[dict], str]:
    refuse_sealed(path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise DiagnosticsError("a train/dev root ledger is unavailable") from exc
    digest = _sha_bytes(raw)
    try:
        text = gzip.decompress(raw).decode("utf-8") if path.suffix == ".gz" else raw.decode("utf-8")
        rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    except (OSError, UnicodeError, ValueError) as exc:
        raise DiagnosticsError("a train/dev root ledger is malformed") from exc
    if not all(isinstance(row, dict) for row in rows):
        raise DiagnosticsError("a train/dev root ledger has a non-object row")
    return rows, digest


def _structured_edit(row: Mapping[str, Any]) -> dict | None:
    edit = row.get("edit")
    if not isinstance(edit, dict):
        edit = ((row.get("extra") or {}).get("manager") or {}).get("structured_edit")
    if not isinstance(edit, dict) or not isinstance(edit.get("symbol"), str) or not edit["symbol"]:
        return None
    if "new" not in edit:
        return None
    try:
        _canonical_literal(edit["new"])
    except (TypeError, ValueError):
        return None
    return edit


def _raw_metric(row: Mapping[str, Any]) -> float | None:
    metrics = row.get("parsed_metrics") or {}
    return _finite_number(metrics.get("val_score", metrics.get("val_auc")))


def _raw_resolved(row: Mapping[str, Any]) -> bool:
    return (
        row.get("decision") != "skipped"
        and _finite_number(row.get("delta_vs_best")) is not None
        and _finite_number(row.get("current_best_before")) is not None
        and _raw_metric(row) is not None
    )


def _table_line_instance(line: str) -> str | None:
    """Read only the proposal id needed to exclude test lines before JSON parsing."""
    match = _PID_RE.search(line)
    return _instance_from_pid(match.group(1)) if match else None


def _read_table_traindev(
    table_dir: Path, source: str, assignment: Mapping[str, dict], expected_source_names: Mapping[str, str]
) -> tuple[list[dict], dict]:
    path = Path(table_dir) / "proposals.jsonl"
    refuse_sealed(path)
    if path.is_symlink() or path.resolve().parent != Path(table_dir).resolve():
        raise DiagnosticsError(f"{source} proposal table path is redirected")
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise DiagnosticsError(f"{source} proposal table is unavailable") from exc
    if _sha_bytes(raw) != PROPOSAL_PINS[source]:
        raise DiagnosticsError(f"{source} proposal table hash does not match the receipt pin")
    rows: list[dict] = []
    counts: Counter = Counter()
    ids: set[str] = set()
    last_budget: dict[tuple[str, str], int] = {}
    try:
        lines = raw.decode("utf-8").splitlines()
    except UnicodeError as exc:
        raise DiagnosticsError(f"{source} proposal table is not UTF-8") from exc
    for line in lines:
        if not line.strip():
            continue
        counts["lines"] += 1
        instance = _table_line_instance(line)
        if instance is None:
            raise DiagnosticsError(f"{source} proposal table has an unreadable proposal id")
        if instance not in assignment:
            counts["test_lines_skipped_without_row_parse"] += 1
            continue
        try:
            row = json.loads(line)
        except ValueError as exc:
            raise DiagnosticsError(f"{source} train/dev proposal row is malformed") from exc
        if not isinstance(row, dict):
            raise DiagnosticsError(f"{source} train/dev proposal row is not an object")
        pid = row.get("proposal_id")
        if pid in ids:
            raise DiagnosticsError(f"{source} proposal table has an ambiguous proposal id")
        ids.add(pid)
        if row.get("instance") != instance or row.get("node") != assignment[instance]["node"]:
            raise DiagnosticsError(f"{source} proposal table identity mismatch")
        mode = row.get("memory_mode")
        if mode not in MODES or row.get("source") != expected_source_names[mode]:
            raise DiagnosticsError(f"{source} proposal table source or memory-mode mismatch")
        budget = _positive_int(row.get("budget_index"))
        if budget is None or pid != _expected_pid(expected_source_names[mode], instance, budget):
            raise DiagnosticsError(f"{source} proposal id and budget index disagree")
        campaign = (mode, instance)
        if campaign in last_budget and budget <= last_budget[campaign]:
            raise DiagnosticsError(f"{source} proposal table order is not strictly monotonic")
        last_budget[campaign] = budget
        rows.append(row)
        counts[f"mode:{mode}"] += 1
        counts[f"split:{assignment[instance]['split']}"] += 1
    if _sha_file(path) != PROPOSAL_PINS[source]:
        raise DiagnosticsError(f"{source} proposal table changed while being read")
    return rows, dict(counts)


def _new_mode_node_counts() -> dict:
    return {
        f"{mode}:{node}": {
            "memory_mode": mode,
            "node": node,
            "expected_traindev_roots": 9,
            "present_ledgers": 0,
            "readable_ledgers": 0,
            "attempts": 0,
            "structured_edits": 0,
            "missing_structured_edits": 0,
            "resolved_comparisons": 0,
            "skipped_or_invalid": 0,
            "kept_attempts": 0,
            "budget_gaps": 0,
            "duplicate_budgets": 0,
            "nonmonotonic_budgets": 0,
            "identity_mismatches": 0,
        }
        for mode in MODES
        for node in p3_split.T0_NODES
    }


def _chronology_mode(counts: Mapping[str, dict], errors: Counter, expected: int, readable: int) -> str:
    corrupt_keys = ("identity_mismatch", "invalid_budget", "duplicate_budget", "nonmonotonic_budget")
    if any(errors[key] for key in corrupt_keys):
        raise DiagnosticsError("raw train/dev ledger chronology is corrupt; refusing before label read")
    return "raw_ledger" if readable == expected and not errors else "table_only_fallback"


def preflight_source(
    source: str,
    paper_root: Path | str = REPO,
    *,
    index_path: Path | str | None = None,
    table_dir: Path | str | None = None,
) -> SourcePreflight:
    """Verify and read only label-free train/dev evidence; never read labels."""
    if source not in PROPOSAL_PINS:
        raise DiagnosticsError("unknown sweep source")
    paper_root = Path(paper_root)
    refuse_sealed(paper_root)
    assignment = _assignment(paper_root)
    index, resolved_index, index_sha = _load_index(source, paper_root, index_path)
    paths = _indexed_mode_paths(source, paper_root, index)
    tag = re.sub(r"[^0-9A-Za-z]", "", str(index.get("written_utc", "")))
    if not tag:
        raise DiagnosticsError(f"{source} ledger index has no source tag")
    source_names = {mode: f"c3_{tag}_{mode}" for mode in MODES}
    table_rows = None
    table_report = {"available": False, "reason": "not_supplied"}
    if table_dir is not None:
        table_rows, table_report = _read_table_traindev(Path(table_dir), source, assignment, source_names)
        table_report = {
            "available": True,
            "sha256": PROPOSAL_PINS[source],
            "byte_read_scope": (
                "full mixed proposals.jsonl bytes are read for the required SHA-256 pin; "
                "only train/dev rows are JSON-parsed and retained, and other lines are skipped by proposal id"
            ),
            **table_report,
        }

    counts = _new_mode_node_counts()
    campaigns: dict[tuple[str, str], list[dict]] = {}
    ledger_hashes: list[tuple[str, str]] = []
    manifest_hashes: dict[str, str] = {}
    chronology_errors: Counter = Counter()
    for mode in MODES:
        manifest, manifest_sha = _read_json(paths[mode]["manifest"], f"{source} manifest")
        manifest_hashes[mode] = manifest_sha
        if source == "sweep1" and manifest_sha != paths[mode]["classification_manifest_sha256"]:
            raise DiagnosticsError("sweep1 manifest hash differs from its classification sidecar")
        if not isinstance(manifest, dict) or manifest.get("memory_mode") != mode:
            raise DiagnosticsError(f"{source} manifest memory-mode mismatch")
        if (not isinstance(manifest.get("nodes"), list) or len(manifest["nodes"]) != len(p3_split.T0_NODES)
                or set(manifest["nodes"]) != set(p3_split.T0_NODES)):
            raise DiagnosticsError(f"{source} manifest node mismatch")
        if manifest.get("launch_provenance") != index.get("launch_provenance"):
            raise DiagnosticsError(f"{source} manifest launch-provenance mismatch")
        if manifest.get("root_failures") not in (0, "record", "none", None):
            raise DiagnosticsError(f"{source} manifest reports root failures")
        for node in p3_split.T0_NODES:
            cell = counts[f"{mode}:{node}"]
            instances = sorted(i for i, a in assignment.items() if a["node"] == node)
            for instance in instances:
                base = paths[mode]["ledgers"] / instance
                candidates = (base / "root_trials.jsonl", base / "root_trials.jsonl.gz")
                ledger_path = next((p for p in candidates if p.is_file()), None)
                if ledger_path is None:
                    chronology_errors["missing_ledger"] += 1
                    continue
                cell["present_ledgers"] += 1
                if ledger_path.is_symlink() or not ledger_path.resolve().is_relative_to(
                    paths[mode]["ledgers"].resolve()
                ):
                    chronology_errors["ledger_path_escape"] += 1
                    continue
                try:
                    rows, digest = _read_ledger(ledger_path)
                except DiagnosticsError:
                    chronology_errors["unreadable_ledger"] += 1
                    continue
                cell["readable_ledgers"] += 1
                campaigns[(mode, instance)] = rows
                ledger_hashes.append((_root_hash(instance) + ":" + mode, digest))
                previous_budget = None
                for row in rows:
                    cell["attempts"] += 1
                    if (
                        row.get("campaign_id") != instance
                        or row.get("node_id") != node
                        or row.get("memory_mode") != mode
                    ):
                        cell["identity_mismatches"] += 1
                        chronology_errors["identity_mismatch"] += 1
                    budget = _positive_int(row.get("budget_index"))
                    if budget is None:
                        chronology_errors["invalid_budget"] += 1
                    elif previous_budget is not None:
                        if budget == previous_budget:
                            cell["duplicate_budgets"] += 1
                            chronology_errors["duplicate_budget"] += 1
                        elif budget < previous_budget:
                            cell["nonmonotonic_budgets"] += 1
                            chronology_errors["nonmonotonic_budget"] += 1
                        elif budget > previous_budget + 1:
                            cell["budget_gaps"] += 1
                            chronology_errors["budget_gap"] += 1
                    previous_budget = budget
                    if _structured_edit(row) is None:
                        cell["missing_structured_edits"] += 1
                    else:
                        cell["structured_edits"] += 1
                    if _raw_resolved(row):
                        cell["resolved_comparisons"] += 1
                    else:
                        cell["skipped_or_invalid"] += 1
                    if row.get("decision") == "kept":
                        cell["kept_attempts"] += 1

    expected = len(MODES) * len(p3_split.T0_NODES) * 9
    readable = sum(c["readable_ledgers"] for c in counts.values())
    chronology = _chronology_mode(counts, chronology_errors, expected, readable)
    ledger_tree_sha = _sha_bytes(
        "\n".join(f"{root}:{digest}" for root, digest in sorted(ledger_hashes)).encode("utf-8")
    )
    report = {
        "source": source,
        "status": "available" if chronology == "raw_ledger" else "fallback",
        "label_reads": 0,
        "protected_row_values_emitted": False,
        "authority": AUTHORITY[source],
        "pins": {
            "ledger_index_sha256": index_sha,
            "proposals_sha256": PROPOSAL_PINS[source],
            **({"classification_sha256": SWEEP1_CLASSIFICATION_SHA256} if source == "sweep1" else {}),
        },
        "index": {"path": str(resolved_index), "sha256": index_sha},
        "manifests_sha256": manifest_hashes,
        "ledger_tree_sha256": ledger_tree_sha,
        "chronology": chronology,
        "fallback_scope": None if chronology == "raw_ledger" else "entire_source",
        "fallback_reason": None if chronology == "raw_ledger" else (
            "raw_budget_gaps" if chronology_errors["budget_gap"] else "raw_train_dev_ledgers_incomplete"
        ),
        "chronology_losses": dict(sorted(chronology_errors.items())),
        "expected_traindev_roots": expected,
        "readable_traindev_roots": readable,
        "excluded_test_roots_not_opened": len(MODES) * len(p3_split.T0_NODES) * 9,
        "proposal_table": table_report,
        "counts": list(counts.values()),
        "root_membership": [
            {
                "node": node,
                "memory_mode": mode,
                "split": assignment[instance]["split"],
                "root_id_sha256": _root_hash(instance),
                "readable": (mode, instance) in campaigns,
                "attempts": len(campaigns.get((mode, instance), [])),
            }
            for mode in MODES
            for node in p3_split.T0_NODES
            for instance in sorted(i for i, a in assignment.items() if a["node"] == node)
        ],
        "p2_available": chronology == "raw_ledger",
        "losses": {
            "raw_ledger_unavailable_roots": expected - readable,
            "p2_rows_lost_to_fallback": (
                len(table_rows) if table_rows is not None else sum(c["resolved_comparisons"] for c in counts.values())
            ) if chronology != "raw_ledger" else 0,
            "table_only_position": "unknown; budget_index is used only for explicit gap markers",
        },
    }
    return SourcePreflight(
        source=source,
        report=report,
        assignment=assignment,
        index=index,
        table_rows=table_rows,
        campaigns=campaigns,
        chronology=chronology,
        source_names=source_names,
    )


def preflight_all(
    sources: Sequence[str],
    paper_root: Path | str = REPO,
    *,
    index_paths: Mapping[str, Path | str | None] | None = None,
    table_dirs: Mapping[str, Path | str | None] | None = None,
) -> dict:
    reports: dict[str, dict] = {}
    for source in sources:
        try:
            reports[source] = preflight_source(
                source,
                paper_root,
                index_path=(index_paths or {}).get(source),
                table_dir=(table_dirs or {}).get(source),
            ).report
        except DiagnosticsError as exc:
            reports[source] = {
                "source": source,
                "status": "blocked",
                "label_reads": 0,
                "protected_row_values_emitted": False,
                "reason": str(exc),
                "p2_available": False,
            }
    return {
        "schema": SCHEMA,
        "mode": "preflight",
        "status": "available" if any(r["status"] == "available" for r in reports.values()) else "blocked",
        "methods": METHODS,
        "authority": AUTHORITY,
        "environment": environment_record(),
        "code": code_record(),
        "sources": reports,
    }


def _verify_receipt(release_root: Path, source: str) -> dict:
    part = release_root / source / "traindev"
    path = part / "RECEIPT.json"
    refuse_sealed(path)
    if path.is_symlink() or part.resolve() != release_root.resolve() / source / "traindev":
        raise DiagnosticsError(f"{source} release partition path is redirected")
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise DiagnosticsError(f"{source} train/dev receipt is unavailable") from exc
    if _sha_bytes(raw) != RECEIPT_PINS[source]:
        raise DiagnosticsError(f"{source} train/dev receipt hash does not match its pin")
    receipt = _json_loads(raw, f"{source} train/dev receipt")
    if not isinstance(receipt, dict) or receipt.get("source") != source or receipt.get("stage") != "traindev":
        raise DiagnosticsError(f"{source} train/dev receipt identity mismatch")
    inputs = receipt.get("inputs") or {}
    integrity = (receipt.get("integrity") or {}).get("completion") or {}
    if inputs.get("proposals_sha256") != PROPOSAL_PINS[source]:
        raise DiagnosticsError(f"{source} receipt proposal-table pin mismatch")
    if integrity.get("index_sha256") != INDEX_PINS[source]:
        raise DiagnosticsError(f"{source} receipt ledger-index pin mismatch")
    if receipt.get("split_sha256") != p3_split.P3_SPLIT_SHA256:
        raise DiagnosticsError(f"{source} receipt does not use the pinned P3 split")
    return receipt


def _receipted_labels(release_root: Path, source: str) -> list[dict]:
    """The only label-reading path in this module; called by ``run`` after preflight."""
    _verify_receipt(release_root, source)
    from r1.c3 import release

    try:
        labels, receipt = release.traindev_labels(
            release_root, source, receipt_sha256=RECEIPT_PINS[source]
        )
    except Exception as exc:
        raise DiagnosticsError(f"{source} receipted train/dev labels are unavailable") from exc
    if receipt.get("inputs", {}).get("proposals_sha256") != PROPOSAL_PINS[source] or \
            receipt.get("split_sha256") != p3_split.P3_SPLIT_SHA256:
        raise DiagnosticsError(f"{source} label reader returned a different receipt")
    return labels


def join_labels(
    source: str,
    table_rows: Sequence[dict],
    labels: Sequence[dict],
    campaigns: Mapping[tuple[str, str], list[dict]],
    chronology: str,
    assignment: Mapping[str, dict],
    source_names: Mapping[str, str],
) -> tuple[list[dict], dict, Counter]:
    """One-to-one id join with identity, chronology and exact sigma checks."""
    table_by_pid: dict[str, dict] = {}
    for row in table_rows:
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or pid in table_by_pid:
            raise DiagnosticsError(f"{source} proposal table has an ambiguous proposal id")
        table_by_pid[pid] = row
    label_by_pid: dict[str, dict] = {}
    for label in labels:
        pid = label.get("proposal_id")
        if not isinstance(pid, str) or pid in label_by_pid:
            raise DiagnosticsError(f"{source} label block has an ambiguous proposal id")
        label_by_pid[pid] = label

    losses: Counter = Counter()
    coverage: Counter = Counter()
    coverage["receipt_label_rows"] = len(labels)
    coverage["table_traindev_rows"] = len(table_rows)
    joined: list[dict] = []
    for pid, label in label_by_pid.items():
        row = table_by_pid.get(pid)
        if row is None:
            losses["label_without_table_row"] += 1
            continue
        instance = _instance_from_pid(pid)
        if instance not in assignment:
            raise DiagnosticsError(f"{source} label is outside the P3 train/dev assignment")
        mode = row.get("memory_mode")
        if mode not in MODES or row.get("source") != source_names.get(mode):
            raise DiagnosticsError(f"{source} joined source or memory-mode mismatch")
        if row.get("node") != label.get("node") or row.get("node") != assignment[instance]["node"]:
            raise DiagnosticsError(f"{source} joined node mismatch")
        if row.get("instance") != instance or row.get("instance_seed") != _instance_seed(instance):
            raise DiagnosticsError(f"{source} joined instance mismatch")
        budget = _positive_int(row.get("budget_index"))
        if budget is None or pid != _expected_pid(source_names[mode], instance, budget):
            raise DiagnosticsError(f"{source} proposal id and budget index disagree")
        sigma = _finite_number(row.get("sigma_node"))
        label_sigma = _finite_number((label.get("soft_parameters") or {}).get("sigma_node"))
        if sigma is None or sigma <= 0 or label_sigma is None or label_sigma <= 0:
            losses["invalid_sigma"] += 1
            continue
        if sigma != label_sigma:
            raise DiagnosticsError(f"{source} sigma_node mismatch at the label/table join")
        if label.get("label_kind") != "audit":
            losses["non_audit_label"] += 1
            continue
        if (label.get("seeds") != list(range(7001, 7006))
                or (label.get("soft_parameters") or {}).get("k_label") != 5):
            losses["wrong_label_seed_or_k"] += 1
            continue
        delta_label = _finite_number(label.get("delta_label"))
        se_label = _finite_number(label.get("se_label"))
        delta_hat = _finite_number(row.get("delta_hat"))
        if delta_label is None or se_label is None or se_label < 0 or delta_hat is None:
            losses["missing_or_nonfinite_target_or_comparison"] += 1
            continue
        if row.get("decision") == "skipped":
            losses["skipped_table_comparison"] += 1
            continue
        raw_position = None
        if chronology == "raw_ledger":
            campaign = campaigns.get((mode, instance))
            if campaign is None:
                losses["missing_raw_campaign"] += 1
                continue
            matches = [
                (ordinal, raw)
                for ordinal, raw in enumerate(campaign, start=1)
                if _positive_int(raw.get("budget_index")) == budget
            ]
            if len(matches) != 1:
                raise DiagnosticsError(f"{source} raw ledger proposal match is ambiguous")
            raw_position, raw = matches[0]
            if _expected_pid(source_names[mode], instance, budget) != pid:
                raise DiagnosticsError(f"{source} raw ledger proposal id mismatch")
            if _structured_edit(raw) != _structured_edit(row):
                raise DiagnosticsError(f"{source} raw and table structured edits disagree")
            if not math.isclose(delta_hat, float(raw["delta_vs_best"]), rel_tol=0.0, abs_tol=1e-12):
                raise DiagnosticsError(f"{source} raw and table comparisons disagree")
            if not _raw_resolved(raw):
                losses["unresolved_raw_comparison"] += 1
                continue
        else:
            campaign = [
                r for r in table_rows
                if r.get("memory_mode") == mode and r.get("instance") == instance
            ]
            # _read_table_traindev verified strict per-campaign monotonicity;
            # preserve the pinned table order rather than reconstructing it.
        edit = _structured_edit(row)
        if edit is None:
            losses["missing_current_structured_edit"] += 1
            continue
        if not isinstance(row.get("candidate_hash"), str) or not isinstance(row.get("incumbent_hash"), str):
            losses["missing_configuration_identity"] += 1
            continue
        item = {
            "proposal_id": pid,
            "source": source,
            "node": row["node"],
            "instance": instance,
            "instance_seed": _instance_seed(instance),
            "memory_mode": mode,
            "split": assignment[instance]["split"],
            "budget_index": budget,
            "attempt_position": raw_position,
            "sigma_node": sigma,
            "delta_label": delta_label,
            "delta_hat": delta_hat,
            "z": delta_label / sigma,
            "candidate_hash": row["candidate_hash"],
            "incumbent_hash": row["incumbent_hash"],
            "edit": edit,
            "raw": raw if chronology == "raw_ledger" else None,
        }
        joined.append(item)
        coverage["joined_audit_rows"] += 1
        coverage[f"split:{item['split']}"] += 1
        coverage[f"mode:{mode}"] += 1
        coverage[f"node:{item['node']}"] += 1
    for pid in table_by_pid.keys() - label_by_pid.keys():
        losses["table_row_without_label"] += 1
    coverage["eligible_rows"] = len(joined)
    coverage["represented_instances"] = len({(r["node"], r["instance"]) for r in joined})
    report = {
        "counts": dict(sorted(coverage.items())),
        "losses": dict(sorted(losses.items())),
        "one_to_one_join": True,
        "sigma_equality_required": True,
        "identity_checks": ["source", "node", "instance", "memory_mode", "proposal_id", "budget_index"],
    }
    return joined, report, losses


def _raw_feature_record(item: Mapping[str, Any], campaign: Sequence[dict]) -> tuple[list[str], dict[str, float]]:
    """Causal raw-ledger features; current/future outcomes are never inspected."""
    position = int(item["attempt_position"])
    if position < 1 or position > len(campaign):
        raise DiagnosticsError("raw proposal position is outside its campaign")
    current_raw = campaign[position - 1]
    if _positive_int(current_raw.get("budget_index")) != item["budget_index"]:
        raise DiagnosticsError("raw proposal position does not match its budget index")
    edit = item["edit"]
    tokens = {
        f"node={item['node']}",
        f"mode={item['memory_mode']}",
        "chronology=raw_ledger",
        "cur:position_available=1",
        f"cur:position={position}",
        f"cur:symbol={edit['symbol']}",
        f"cur:value={_canonical_literal(edit['new'])}",
    }
    numeric: dict[str, float] = {"cur:position": float(position)}
    sigma = float(item["sigma_node"])
    for ordinal, earlier in enumerate(campaign[: position - 1], start=1):
        tokens.add(f"slot{ordinal}:position={ordinal}")
        prior_edit = _structured_edit(earlier)
        if prior_edit is None:
            tokens.add(f"slot{ordinal}:present=0")
            tokens.add(f"slot{ordinal}:missing=1")
        else:
            tokens.add(f"slot{ordinal}:present=1")
            tokens.add(f"slot{ordinal}:symbol={prior_edit['symbol']}")
            tokens.add(f"slot{ordinal}:value={_canonical_literal(prior_edit['new'])}")
        delta = _finite_number(earlier.get("delta_vs_best"))
        available = _raw_resolved(earlier) and delta is not None
        tokens.add(f"aug:slot{ordinal}:available={int(available)}")
        numeric[f"aug:slot{ordinal}:delta_z"] = delta / sigma if available else math.nan
    return sorted(tokens), numeric


def _fallback_campaign(item: Mapping[str, Any], table_rows: Sequence[dict]) -> list[dict]:
    return [
        r for r in table_rows
        if r.get("memory_mode") == item["memory_mode"] and r.get("instance") == item["instance"]
    ]


def _fallback_feature_record(
    item: Mapping[str, Any], table_rows: Sequence[dict]
) -> tuple[list[str], dict[str, float]]:
    """Fixed lossy fallback: table order plus explicit budget-gap markers."""
    campaign = _fallback_campaign(item, table_rows)
    positions = [i for i, row in enumerate(campaign) if row.get("proposal_id") == item["proposal_id"]]
    if len(positions) != 1:
        raise DiagnosticsError("fallback proposal is absent or ambiguous in its table campaign")
    index = positions[0]
    edit = item["edit"]
    tokens = {
        f"node={item['node']}",
        f"mode={item['memory_mode']}",
        "chronology=table_only_fallback",
        "cur:position_available=0",
        "cur:position=unknown",
        f"cur:symbol={edit['symbol']}",
        f"cur:value={_canonical_literal(edit['new'])}",
    }
    numeric: dict[str, float] = {}
    previous_budget = 0
    sigma = float(item["sigma_node"])
    for k, earlier in enumerate(campaign):
        budget = int(earlier["budget_index"])
        if budget > previous_budget + 1:
            tokens.add(
                f"gap:after_budget={previous_budget}:before_budget={budget}:missing={budget - previous_budget - 1}"
            )
        previous_budget = max(previous_budget, budget)
        if k >= index:
            break
        prior_edit = _structured_edit(earlier)
        if prior_edit is None:
            tokens.add(f"table_slot{k}:present=0")
            tokens.add(f"table_slot{k}:missing=1")
        else:
            tokens.add(f"table_slot{k}:present=1")
            tokens.add(f"table_slot{k}:symbol={prior_edit['symbol']}")
            tokens.add(f"table_slot{k}:value={_canonical_literal(prior_edit['new'])}")
        delta = _finite_number(earlier.get("delta_hat"))
        available = delta is not None and earlier.get("decision") != "skipped"
        tokens.add(f"aug:table_slot{k}:available={int(available)}")
        numeric[f"aug:table_slot{k}:delta_z"] = delta / sigma if available else math.nan
    return sorted(tokens), numeric


def build_feature_record(
    item: Mapping[str, Any], campaign: Sequence[dict], chronology: str
) -> tuple[list[str], dict[str, float]]:
    if chronology == "raw_ledger":
        return _raw_feature_record(item, campaign)
    if chronology == "table_only_fallback":
        # The fallback campaign is already the item's table campaign.
        return _fallback_feature_record(item, campaign)
    raise DiagnosticsError("unknown chronology mode")


class _TrainStandardizer:
    """Train-only population standardization with post-scaling zero fill."""

    def __init__(self, names: Sequence[str]):
        self.names = tuple(names)
        self.means: dict[str, float] = {}
        self.scales: dict[str, float] = {}

    def fit(self, numeric_rows: Sequence[Mapping[str, float]]) -> None:
        for name in self.names:
            values = np.asarray(
                [row[name] for row in numeric_rows if name in row and math.isfinite(row[name])],
                dtype=float,
            )
            if values.size:
                mean = float(values.mean())
                scale = float(values.std(ddof=0))
            else:
                mean, scale = 0.0, 1.0
            self.means[name] = mean
            self.scales[name] = scale if scale > 0 else 1.0

    def transform(self, numeric_rows: Sequence[Mapping[str, float]]) -> np.ndarray:
        out = np.zeros((len(numeric_rows), len(self.names)), dtype=float)
        for i, row in enumerate(numeric_rows):
            for j, name in enumerate(self.names):
                value = row.get(name, math.nan)
                if math.isfinite(value):
                    out[i, j] = (value - self.means[name]) / self.scales[name]
        return out


def _design_matrices(
    records: Sequence[Mapping[str, Any]], train_indices: Sequence[int]
) -> tuple[sparse.csr_matrix, sparse.csr_matrix, list[str]]:
    if not records:
        raise DiagnosticsError("cannot design a model with no rows")
    hasher = FeatureHasher(
        n_features=HASH_FEATURES, alternate_sign=False, input_type="string", dtype=np.float64
    )
    proposal_tokens = [record["proposal_tokens"] for record in records]
    augmented_tokens = [record["augmented_tokens"] for record in records]
    numeric_names = sorted({name for record in records for name in record["proposal_numeric"]})
    numeric_names = sorted(set(numeric_names) | {name for record in records for name in record["augmented_numeric"]})
    proposal_scaler = _TrainStandardizer(numeric_names)
    augmented_scaler = _TrainStandardizer(numeric_names)
    proposal_scaler.fit([records[i]["proposal_numeric"] for i in train_indices])
    augmented_scaler.fit([records[i]["augmented_numeric"] for i in train_indices])
    # Both views share exactly the same continuous columns, but each view's
    # available values are standardized from that view's training rows only.
    proposal_numeric = proposal_scaler.transform([r["proposal_numeric"] for r in records])
    augmented_numeric = augmented_scaler.transform([r["augmented_numeric"] for r in records])
    x_proposal = sparse.hstack(
        [hasher.transform(proposal_tokens), sparse.csr_matrix(proposal_numeric)], format="csr"
    )
    x_augmented = sparse.hstack(
        [hasher.transform(augmented_tokens), sparse.csr_matrix(augmented_numeric)], format="csr"
    )
    return x_proposal, x_augmented, numeric_names


def _fit_predict(
    records: Sequence[Mapping[str, Any]], train_indices: Sequence[int], test_indices: Sequence[int]
) -> tuple[np.ndarray, np.ndarray]:
    if not train_indices or not test_indices:
        raise DiagnosticsError("a P1 fit requires nonempty train and score rows")
    x_proposal, x_augmented, _ = _design_matrices(records, train_indices)
    y = np.asarray([record["z"] for record in records], dtype=float)
    predictions = []
    for matrix in (x_proposal, x_augmented):
        model = Ridge(alpha=1.0, solver="lsqr", fit_intercept=True)
        model.fit(matrix[train_indices], y[train_indices])
        predictions.append(model.predict(matrix[test_indices]))
    return predictions[0], predictions[1]


def _prepare_p1_records(
    joined: Sequence[dict], preflight: SourcePreflight
) -> list[dict]:
    records: list[dict] = []
    for item in joined:
        if preflight.chronology == "raw_ledger":
            campaign = preflight.campaigns[(item["memory_mode"], item["instance"])]
            tokens, numeric = build_feature_record(item, campaign, preflight.chronology)
        else:
            campaign = _fallback_campaign(item, preflight.table_rows or [])
            tokens, numeric = build_feature_record(item, campaign, preflight.chronology)
        aug_tokens = list(tokens)
        records.append(
            {
                "node": item["node"],
                "instance": item["instance"],
                "memory_mode": item["memory_mode"],
                "split": item["split"],
                "z": item["z"],
                "pair": (item["candidate_hash"], item["incumbent_hash"]),
                "proposal_tokens": tokens,
                "proposal_numeric": {},
                "augmented_tokens": aug_tokens,
                "augmented_numeric": dict(numeric),
            }
        )
        # Proposal-only removes every augmented token and continuous input while
        # retaining the identical current proposal identifiers and row order.
        records[-1]["proposal_tokens"] = [
            token for token in tokens if not token.startswith("aug:")
        ]
        if preflight.chronology == "raw_ledger":
            records[-1]["proposal_numeric"] = {"cur:position": numeric["cur:position"]}
    return records


def _root_balanced_values(records: Sequence[dict], indices: Sequence[int]) -> dict[str, dict[str, float]]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for i in indices:
        row = records[i]
        grouped[row["instance"]].append(row)
    out: dict[str, dict[str, float]] = {}
    for root, rows in grouped.items():
        n = len(rows)
        out[root] = {
            "improvement": sum(r["improvement"] for r in rows) / n,
            "proposal_loss": sum(r["proposal_loss"] for r in rows) / n,
            "augmented_loss": sum(r["augmented_loss"] for r in rows) / n,
            "rows": float(n),
        }
    return out


def _percentile(values: Sequence[float]) -> list[float] | None:
    if not values:
        return None
    return [float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))]


def _bootstrap_p1(
    root_values: Mapping[str, Mapping[str, Mapping[str, float]]],
    *,
    seed: int,
    replicates: int = BOOTSTRAP_REPLICATES,
) -> tuple[dict, dict]:
    """Equal-node paired instance bootstrap; duplicate draws are distinct roots."""
    nodes = sorted(root_values)
    supported = [n for n in nodes if len(root_values[n]) >= 2]
    if not supported:
        return {"status": "unavailable", "reason": "fewer_than_two_roots_per_node"}, {}
    rng = np.random.default_rng(seed)
    pooled = {key: [] for key in ("improvement", "proposal_loss", "augmented_loss")}
    per_node = {n: {key: [] for key in pooled} for n in supported}
    undefined = 0
    for _ in range(replicates):
        node_means = {n: {key: [] for key in pooled} for n in supported}
        for node in supported:
            roots = sorted(root_values[node])
            draws = rng.integers(0, len(roots), size=len(roots))
            for key in pooled:
                values = [root_values[node][roots[int(i)]][key] for i in draws]
                node_means[node][key].append(float(np.mean(values)))
        for key in pooled:
            replicate_value = float(np.mean([node_means[n][key][-1] for n in supported]))
            pooled[key].append(replicate_value)
        for node in supported:
            for key in pooled:
                per_node[node][key].append(node_means[node][key][-1])
        if any(not math.isfinite(v) for values in pooled.values() for v in values[-1:]):
            undefined += 1
    point_nodes = [n for n in supported if all(math.isfinite(v) for v in root_values[n][next(iter(root_values[n]))].values())]
    # Point estimates are computed from observed root-balanced values, never from bootstrap means.
    point = {
        key: float(np.mean([np.mean([v[key] for v in root_values[n].values()]) for n in point_nodes]))
        for key in pooled
    }
    result = {
        "status": "available",
        "point": point,
        "ci95": {key: _percentile(values) for key, values in pooled.items()},
        "replicates": replicates,
        "undefined_replicates": undefined,
        "included_nodes": point_nodes,
        "excluded_nodes": [n for n in nodes if n not in point_nodes],
        "cluster_counts": {n: len(root_values[n]) for n in nodes},
        "resampling": "paired P3 instances within node; equal-node pool; duplicate draws distinct",
    }
    node_intervals = {
        n: {
            "point": {key: float(np.mean([v[key] for v in root_values[n].values()])) for key in pooled},
            "ci95": {key: _percentile(per_node[n][key]) for key in pooled},
            "roots": len(root_values[n]),
        }
        for n in supported
    }
    return result, node_intervals


def _score_p1_records(records: Sequence[dict], indices: Sequence[int]) -> list[dict]:
    scored: list[dict] = []
    for i in indices:
        row = dict(records[i])
        pred_proposal, pred_augmented = row["_predictions"]
        row["proposal_loss"] = (row["z"] - pred_proposal) ** 2
        row["augmented_loss"] = (row["z"] - pred_augmented) ** 2
        row["improvement"] = row["proposal_loss"] - row["augmented_loss"]
        scored.append(row)
    return scored


def _p1_root_values(scored: Sequence[dict]) -> dict[str, dict[str, dict[str, float]]]:
    by_node: dict[str, list[dict]] = defaultdict(list)
    for row in scored:
        by_node[row["node"]].append(row)
    return {
        node: _root_balanced_values(rows, list(range(len(rows))))
        for node, rows in sorted(by_node.items())
    }


def _decorate_p1_summary(summary: dict, scored: Sequence[dict]) -> dict:
    summary["rows"] = len(scored)
    summary["instances"] = len({r["instance"] for r in scored})
    summary["row_weighted_improvement_descriptive"] = float(np.mean([r["improvement"] for r in scored]))
    summary["memory_mode_points_descriptive"] = {
        mode: float(np.mean([r["improvement"] for r in scored if r["memory_mode"] == mode]))
        if any(r["memory_mode"] == mode for r in scored)
        else None
        for mode in MODES
    }
    return summary


def _p1_summary(scored: Sequence[dict], *, seed: int, replicates: int) -> tuple[dict, dict]:
    pooled, node_intervals = _bootstrap_p1(_p1_root_values(scored), seed=seed, replicates=replicates)
    return _decorate_p1_summary(pooled, scored), node_intervals


def _pool_p1_scored(
    scored: Sequence[dict], nodes: Sequence[str], *, seed: int, replicates: int
) -> dict:
    selected = [r for r in scored if r["node"] in nodes]
    if not selected:
        return {"status": "unavailable", "reason": "no_supported_primary_nodes"}
    pooled, _ = _bootstrap_p1(_p1_root_values(selected), seed=seed, replicates=replicates)
    pooled = _decorate_p1_summary(pooled, selected)
    pooled["included_nodes"] = [n for n in nodes if n in pooled.get("included_nodes", [])]
    interval = (pooled.get("ci95") or {}).get("improvement")
    pooled["adds_value_beyond_estimation_error"] = bool(interval[0] > 0) if interval else None
    return pooled


def _p1_crossfit(records: Sequence[dict], node: str, replicates: int) -> tuple[dict, dict, list[dict]] | None:
    indices = [i for i, r in enumerate(records) if r["node"] == node]
    roots = sorted({records[i]["instance"] for i in indices})
    if len(roots) != 9:
        return None
    folds = {root: _fold_of(root) for root in roots}
    if len(set(folds.values())) != P1_FOLDS:
        return None
    predictions: dict[int, tuple[float, float]] = {}
    for fold in range(P1_FOLDS):
        test = [i for i in indices if folds[records[i]["instance"]] == fold]
        train = [i for i in indices if folds[records[i]["instance"]] != fold]
        if not test or not train:
            return None
        pred_proposal, pred_augmented = _fit_predict(records, train, test)
        for i, p, a in zip(test, pred_proposal, pred_augmented):
            predictions[i] = (float(p), float(a))
    local_records = []
    for i in indices:
        row = dict(records[i])
        row["_predictions"] = predictions[i]
        local_records.append(row)
    scored = _score_p1_records(local_records, list(range(len(local_records))))
    summary, intervals = _p1_summary(scored, seed=P1_BOOTSTRAP_SEED, replicates=replicates)
    summary["fold_rule"] = "int(sha256('theory_diagnostics_p1/v1:' + instance_id).hexdigest(), 16) % 3"
    summary["fold_cluster_counts"] = dict(Counter(folds.values()))
    summary["fold_rule_version"] = "theory_diagnostics_p1/v1"
    return summary, intervals, scored


def _p1_train_dev(records: Sequence[dict], node: str, replicates: int) -> tuple[dict, dict, list[dict]] | None:
    train = [i for i, r in enumerate(records) if r["node"] == node and r["split"] == "train"]
    dev = [i for i, r in enumerate(records) if r["node"] == node and r["split"] == "dev"]
    dev_roots = sorted({records[i]["instance"] for i in dev})
    if not train or not dev:
        return None
    pred_proposal, pred_augmented = _fit_predict(records, train, dev)
    local_records = []
    for i, p, a in zip(dev, pred_proposal, pred_augmented):
        row = dict(records[i])
        row["_predictions"] = (float(p), float(a))
        local_records.append(row)
    scored = _score_p1_records(local_records, list(range(len(local_records))))
    summary, intervals = _p1_summary(scored, seed=P1_BOOTSTRAP_SEED, replicates=replicates)
    summary["train_roots"] = len({records[i]["instance"] for i in train})
    summary["dev_roots"] = len(dev_roots)
    summary["sparse"] = len(dev_roots) < 2
    if len(dev_roots) < 2:
        summary["status"] = "sparse"
        summary["ci95"] = {key: None for key in ("improvement", "proposal_loss", "augmented_loss")}
    return summary, intervals, scored


def _p1_unseen(
    records: Sequence[dict], scored_dev: Sequence[dict], node: str, replicates: int
) -> dict | None:
    train_pairs = {
        r["pair"] for r in records if r["node"] == node and r["split"] == "train"
    }
    dev = [r for r in scored_dev if r["node"] == node]
    unseen = [r for r in dev if r["pair"] not in train_pairs]
    if not unseen:
        return None
    summary, _ = _p1_summary(unseen, seed=P1_BOOTSTRAP_SEED, replicates=replicates)
    summary["dev_rows"] = len(dev)
    summary["unseen_rows"] = len(unseen)
    summary["seen_rows"] = len(dev) - len(unseen)
    summary["coverage_fraction"] = len(unseen) / len(dev)
    summary["instances"] = len({r["instance"] for r in unseen})
    return summary


def _fallback_loss_report(preflight: SourcePreflight, joined: Sequence[dict]) -> dict | None:
    if preflight.chronology != "table_only_fallback":
        return None
    campaigns: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in preflight.table_rows or []:
        campaigns[(row["memory_mode"], row["instance"])].append(row)
    gap_markers = 0
    gap_attempts = 0
    for rows in campaigns.values():
        previous = 0
        for row in rows:
            budget = int(row["budget_index"])
            if budget > previous + 1:
                gap_markers += 1
                gap_attempts += budget - previous - 1
            previous = max(previous, budget)
    return {
        "mode": "table_only_fallback",
        "rows_with_unknown_attempt_position": len(joined),
        "explicit_budget_gap_markers": gap_markers,
        "attempts_missing_at_budget_gaps": gap_attempts,
        "p2_status": "unavailable; spells and adjacency are not reconstructed from tables",
        "note": "budget_index is used only to mark gaps, never as proposal-attempt position",
    }


def analyze_p1(joined: Sequence[dict], preflight: SourcePreflight, *, replicates: int) -> dict:
    records = _prepare_p1_records(joined, preflight)
    primary_nodes = list(PRIMARY_NODES) + list(SENSITIVITY_NODES)
    crossfit = {}
    crossfit_intervals = {}
    traindev = {}
    traindev_intervals = {}
    unseen = {}
    all_oof: list[dict] = []
    all_dev_scored: list[dict] = []
    for node in primary_nodes:
        result = _p1_crossfit(records, node, replicates)
        if result is not None:
            crossfit[node], crossfit_intervals[node], scored = result
            all_oof.extend(scored)
        result = _p1_train_dev(records, node, replicates)
        if result is not None:
            traindev[node], traindev_intervals[node], scored = result
            all_dev_scored.extend(scored)
            result_unseen = _p1_unseen(records, scored, node, replicates)
            if result_unseen is not None:
                unseen[node] = result_unseen
    pooled_crossfit = _pool_p1_scored(
        all_oof, PRIMARY_NODES, seed=P1_BOOTSTRAP_SEED, replicates=replicates
    )
    if crossfit:
        pooled_crossfit["fold_rule"] = next(iter(crossfit.values()))["fold_rule"]
        pooled_crossfit["fold_rule_version"] = next(iter(crossfit.values()))["fold_rule_version"]
        pooled_crossfit["fold_cluster_counts"] = {
            node: summary["fold_cluster_counts"] for node, summary in crossfit.items()
        }
    pooled_traindev = _pool_p1_scored(
        all_dev_scored, PRIMARY_NODES, seed=P1_BOOTSTRAP_SEED, replicates=replicates
    )
    unseen_scored = [
        row for row in all_dev_scored
        if row["pair"] not in {r["pair"] for r in records if r["node"] == row["node"] and r["split"] == "train"}
    ]
    pooled_unseen = _pool_p1_scored(
        unseen_scored, PRIMARY_NODES, seed=P1_BOOTSTRAP_SEED, replicates=replicates
    )
    pooled_unseen["dev_rows"] = sum(item.get("dev_rows", 0) for item in unseen.values())
    pooled_unseen["unseen_rows"] = sum(item.get("unseen_rows", 0) for item in unseen.values())
    pooled_unseen["seen_rows"] = sum(item.get("seen_rows", 0) for item in unseen.values())
    pooled_unseen["coverage_fraction"] = (
        pooled_unseen["unseen_rows"] / pooled_unseen["dev_rows"] if pooled_unseen["dev_rows"] else None
    )
    pooled_unseen["roots_with_unseen_rows"] = len({row["instance"] for row in unseen_scored})
    return {
        "primary_estimand": "equal-node pooled instance-balanced OOF squared-error reduction over seven primary nodes",
        "reading_rule": "adds value beyond estimation error iff lower 95% percentile bound > 0",
        "learner": {"class": "Ridge", "alpha": 1.0, "solver": "lsqr", "fit_intercept": True},
        "hasher": {"n_features": HASH_FEATURES, "alternate_sign": False, "input_type": "string"},
        "bootstrap": {"replicates": replicates, "seed": P1_BOOTSTRAP_SEED, "generator": "PCG64"},
        "fold_rule": "int(sha256('theory_diagnostics_p1/v1:' + instance_id).hexdigest(), 16) % 3",
        "fold_rule_version": "theory_diagnostics_p1/v1",
        "chronology": preflight.chronology,
        "position": "1-based proposal-attempt ordinal in raw ledger" if preflight.chronology == "raw_ledger" else "unknown in table-only fallback",
        "fallback_losses": _fallback_loss_report(preflight, joined),
        "primary_crossfit": {
            "pooled": pooled_crossfit,
            "nodes": crossfit,
            "node_intervals": crossfit_intervals,
            "fold_rule": pooled_crossfit.get(
                "fold_rule", "int(sha256('theory_diagnostics_p1/v1:' + instance_id).hexdigest(), 16) % 3"
            ),
            "fold_rule_version": pooled_crossfit.get("fold_rule_version", "theory_diagnostics_p1/v1"),
            "fold_cluster_counts": pooled_crossfit.get("fold_cluster_counts", {}),
        },
        "train_to_dev_sensitivity": {
            "pooled": pooled_traindev,
            "nodes": traindev,
            "node_intervals": traindev_intervals,
            "label": "descriptive, unadjusted sensitivity; three dev instances per node",
        },
        "unseen_pair_sensitivity": {
            "pooled": pooled_unseen,
            "nodes": unseen,
            "label": "descriptive, unadjusted; dev ordered candidate/incumbent pairs absent from train",
        },
        "wdbc_sensitivity": {
            "crossfit": crossfit.get("openml_wdbc"),
            "train_to_dev": traindev.get("openml_wdbc"),
            "unseen_pair": unseen.get("openml_wdbc"),
            "label": "descriptive, unadjusted sensitivity",
        },
        "coverage": {
            "rows": len(joined),
            "instances": len({r["instance"] for r in joined}),
            "by_split": dict(Counter(r["split"] for r in joined)),
            "by_node_mode": [
                {
                    "node": node,
                    "memory_mode": mode,
                    "rows": sum(1 for r in joined if r["node"] == node and r["memory_mode"] == mode),
                    "instances": len({r["instance"] for r in joined if r["node"] == node and r["memory_mode"] == mode}),
                }
                for node in primary_nodes
                for mode in MODES
            ],
            "root_membership_sha256": [
                {
                    "node": node,
                    "root_id_sha256": _root_hash(instance),
                    "memory_modes": sorted({r["memory_mode"] for r in joined if r["instance"] == instance}),
                }
                for node in primary_nodes
                for instance in sorted({r["instance"] for r in joined if r["node"] == node})
            ],
        },
    }


def _weighted_pair_moments(pairs: Sequence[dict]) -> dict:
    if not pairs:
        return {
            "status": "undefined", "reason": "no_pairs", "roots": 0, "pairs": 0,
            "correlation": None, "covariance": None,
            "variance_earlier": None, "variance_later": None,
            "weights": "each represented root has total weight one within the group",
        }
    per_root: Counter = Counter(p["bootstrap_root"] for p in pairs)
    weights = np.asarray([1.0 / per_root[p["bootstrap_root"]] for p in pairs], dtype=float)
    x = np.asarray([p["earlier_residual"] for p in pairs], dtype=float)
    y = np.asarray([p["later_residual"] for p in pairs], dtype=float)
    total = float(weights.sum())
    mx = float(np.sum(weights * x) / total)
    my = float(np.sum(weights * y) / total)
    dx, dy = x - mx, y - my
    var_x = float(np.sum(weights * dx * dx) / total)
    var_y = float(np.sum(weights * dy * dy) / total)
    covariance = float(np.sum(weights * dx * dy) / total)
    roots = len(per_root)
    if roots < 2:
        reason = "fewer_than_two_represented_roots"
    elif var_x <= 0 or var_y <= 0:
        reason = "zero_residual_variance"
    else:
        reason = None
    correlation = covariance / math.sqrt(var_x * var_y) if reason is None else None
    return {
        "status": "estimable" if reason is None else "undefined",
        "reason": reason,
        "correlation": correlation,
        "covariance": covariance,
        "variance_earlier": var_x,
        "variance_later": var_y,
        "roots": roots,
        "pairs": len(pairs),
        "weights": "each represented root has total weight one within the group",
    }


def _pair_record(
    earlier: Mapping[str, Any], later: Mapping[str, Any], group: str, *, first_after_keep: bool = False
) -> dict:
    return {
        "node": earlier["node"],
        "memory_mode": earlier["memory_mode"],
        "instance": earlier["instance"],
        "bootstrap_root": earlier["instance"],
        "group": group,
        "earlier_residual": (earlier["delta_hat"] - earlier["delta_label"]) / earlier["sigma_node"],
        "later_residual": (later["delta_hat"] - later["delta_label"]) / later["sigma_node"],
        "shared_incumbent": earlier["incumbent_hash"] == later["incumbent_hash"],
        "shared_candidate": earlier["candidate_hash"] == later["candidate_hash"],
        "candidate_becomes_comparator": earlier["candidate_hash"] == later["incumbent_hash"],
        "distinct_candidates": earlier["candidate_hash"] != later["candidate_hash"],
        "first_after_keep": first_after_keep,
    }


def build_pairs(joined: Sequence[dict], preflight: SourcePreflight) -> tuple[list[dict], dict, Counter]:
    """Construct adjacent comparison pairs from full raw ledgers, never tables alone."""
    if preflight.chronology != "raw_ledger":
        return [], {"status": "unavailable", "reason": "table_only_fallback_cannot_reconstruct_spells"}, Counter(
            {"p2_rows_lost_to_fallback": len(joined)}
        )
    joined_by_pid = {row["proposal_id"]: row for row in joined}
    pairs: list[dict] = []
    losses: Counter = Counter()
    spell_counts: Counter = Counter()
    table_by_campaign: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in preflight.table_rows or []:
        table_by_campaign[(row["memory_mode"], row["instance"])].append(row)

    for (mode, instance), raw_campaign in preflight.campaigns.items():
        table_rows = sorted(table_by_campaign[(mode, instance)], key=lambda r: int(r["budget_index"]))
        metadata: list[dict] = []
        for table_row in table_rows:
            budget = _positive_int(table_row.get("budget_index"))
            matches = [
                (ordinal, raw)
                for ordinal, raw in enumerate(raw_campaign, start=1)
                if _positive_int(raw.get("budget_index")) == budget
            ]
            if len(matches) != 1:
                losses["unmatched_table_row_in_full_ledger"] += 1
                continue
            ordinal, raw = matches[0]
            metadata.append(
                {
                    "proposal_id": table_row["proposal_id"],
                    "node": table_row["node"],
                    "memory_mode": mode,
                    "instance": instance,
                    "attempt_position": ordinal,
                    "candidate_hash": table_row.get("candidate_hash"),
                    "incumbent_hash": table_row.get("incumbent_hash"),
                    "raw": raw,
                }
            )
        metadata.sort(key=lambda row: row["attempt_position"])
        previous_record = None
        spell_serial = 0
        for row in metadata:
            record = (row["incumbent_hash"], _finite_number(row["raw"].get("current_best_before")))
            if record != previous_record:
                spell_serial += 1
                previous_record = record
            row["spell"] = spell_serial
            joined_row = joined_by_pid.get(row["proposal_id"])
            if joined_row is not None:
                joined_row["spell"] = spell_serial
        spell_counts[f"{mode}:{instance}"] = spell_serial

        for earlier_index in range(len(metadata) - 1):
            earlier = metadata[earlier_index]
            later = metadata[earlier_index + 1]
            if int(later["attempt_position"]) - int(earlier["attempt_position"]) != 1:
                losses["nonadjacent_proposal_ordinals"] += 1
                continue
            joined_earlier = joined_by_pid.get(earlier["proposal_id"])
            joined_later = joined_by_pid.get(later["proposal_id"])
            if joined_earlier is None or joined_later is None:
                losses["pair_missing_audit_label"] += 1
                continue
            raw_earlier = earlier["raw"]
            raw_later = later["raw"]
            metric_e = _raw_metric(raw_earlier)
            metric_l = _raw_metric(raw_later)
            best_e = _finite_number(raw_earlier.get("current_best_before"))
            best_l = _finite_number(raw_later.get("current_best_before"))
            if metric_e is None or metric_l is None or best_e is None or best_l is None:
                losses["unresolved_comparison"] += 1
                continue
            if not math.isclose(metric_e - best_e, joined_earlier["delta_hat"], rel_tol=0.0, abs_tol=1e-12) or \
                    not math.isclose(metric_l - best_l, joined_later["delta_hat"], rel_tol=0.0, abs_tol=1e-12):
                losses["comparison_orientation_mismatch"] += 1
                continue
            replaced = raw_earlier.get("decision") == "kept" and \
                joined_earlier["candidate_hash"] != joined_earlier["incumbent_hash"]
            expected_incumbent = joined_earlier["candidate_hash"] if replaced else joined_earlier["incumbent_hash"]
            expected_metric = metric_e if replaced else best_e
            if joined_later["incumbent_hash"] != expected_incumbent:
                losses["incumbent_reset_or_inconsistency"] += 1
                continue
            if not math.isclose(best_l, expected_metric, rel_tol=0.0, abs_tol=1e-12):
                losses["carried_comparison_record_reset"] += 1
                continue
            group = "boundary" if replaced else "within"
            previous = metadata[earlier_index - 1] if earlier_index > 0 else None
            first_after_keep = (
                group == "within"
                and earlier["spell"] == later["spell"]
                and previous is not None
                and previous["spell"] != earlier["spell"]
                and previous["raw"].get("decision") == "kept"
                and previous["candidate_hash"] != previous["incumbent_hash"]
            )
            pairs.append(_pair_record(joined_earlier, joined_later, group, first_after_keep=first_after_keep))
    report = {
        "status": "available",
        "pairs": len(pairs),
        "within_pairs": sum(p["group"] == "within" for p in pairs),
        "boundary_pairs": sum(p["group"] == "boundary" for p in pairs),
        "campaigns_with_pairs": len({(p["memory_mode"], p["instance"]) for p in pairs}),
        "spells_in_full_table_campaigns": sum(spell_counts.values()),
        "shared_endpoint_pairs": {
            "shared_incumbent": sum(p["shared_incumbent"] for p in pairs),
            "shared_candidate": sum(p["shared_candidate"] for p in pairs),
            "candidate_becomes_comparator": sum(p["candidate_becomes_comparator"] for p in pairs),
        },
        "fresh_incumbent_comparator_remeasurement": {
            "status": "unavailable",
            "denominator": None,
            "reason": "released rows identify only audit means and standard errors, not a separate comparator remeasurement",
        },
        "losses": dict(sorted(losses.items())),
        "adjacency": "original 1-based proposal-attempt ordinals differ by exactly one",
    }
    return pairs, report, losses


def _p2_cell(pairs: Sequence[dict], node: str, mode: str, group: str) -> dict:
    selected = [p for p in pairs if p["node"] == node and p["memory_mode"] == mode and p["group"] == group]
    result = _weighted_pair_moments(selected)
    result.update({"node": node, "memory_mode": mode, "group": group})
    return result


def _resampled_cell_pairs(
    pairs: Sequence[dict], node: str, mode: str, group: str, draws: Sequence[int], roots: Sequence[str]
) -> list[dict]:
    selected = [p for p in pairs if p["node"] == node and p["memory_mode"] == mode and p["group"] == group]
    return _resample_selected_pairs(selected, draws, roots)


def _resample_selected_pairs(
    selected: Sequence[dict], draws: Sequence[int], roots: Sequence[str]
) -> list[dict]:
    by_root: dict[str, list[dict]] = defaultdict(list)
    for pair in selected:
        by_root[pair["instance"]].append(pair)
    out: list[dict] = []
    for copy, draw in enumerate(draws):
        root = roots[int(draw)]
        for pair in by_root.get(root, ()):
            clone = dict(pair)
            clone["bootstrap_root"] = f"{copy}:{root}"
            out.append(clone)
    return out


def _pair_index(pairs: Sequence[dict]) -> dict[tuple[str, str, str], list[dict]]:
    index: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for pair in pairs:
        index[(pair["node"], pair["memory_mode"], pair["group"])].append(pair)
    return index


def _p2_node_summary(cells: Sequence[dict], node: str) -> dict:
    """Average the two required memory modes within one node, never across nodes."""
    mode_cells = {cell["memory_mode"]: cell for cell in cells if cell["node"] == node}
    supported = all(
        mode in mode_cells and mode_cells[mode]["supported"]
        for mode in MODES
    )
    if not supported:
        return {
            "node": node,
            "status": "undefined",
            "reason": "one_or_both_required_memory_modes_undefined",
            "within_correlation": None,
            "boundary_correlation": None,
            "within_minus_boundary": None,
            "memory_modes": {
                mode: {
                    "supported": mode in mode_cells and mode_cells[mode]["supported"],
                    "within_correlation": (mode_cells.get(mode) or {}).get("within", {}).get("correlation"),
                    "boundary_correlation": (mode_cells.get(mode) or {}).get("boundary", {}).get("correlation"),
                }
                for mode in MODES
            },
        }
    within = float(np.mean([mode_cells[mode]["within"]["correlation"] for mode in MODES]))
    boundary = float(np.mean([mode_cells[mode]["boundary"]["correlation"] for mode in MODES]))
    return {
        "node": node,
        "status": "estimable",
        "within_correlation": within,
        "boundary_correlation": boundary,
        "within_minus_boundary": within - boundary,
        "memory_modes": {
            mode: {
                "supported": True,
                "within_correlation": mode_cells[mode]["within"]["correlation"],
                "boundary_correlation": mode_cells[mode]["boundary"]["correlation"],
            }
            for mode in MODES
        },
    }


def _bootstrap_p2_nodes(
    pairs: Sequence[dict],
    roots_by_node: Mapping[str, Sequence[str]],
    nodes: Sequence[str],
    *,
    seed: int,
    replicates: int,
) -> tuple[dict, dict, dict]:
    """Equal-node bootstrap; both modes share a draw and either mode can undefined a node."""
    if not nodes:
        return {"status": "unavailable", "reason": "no_supported_nodes"}, {}, {}
    rng = np.random.default_rng(seed)
    indexed_pairs = _pair_index(pairs)
    node_arrays = {
        node: {key: [] for key in ("within", "boundary", "difference")} for node in nodes
    }
    mode_arrays = {
        (node, mode): {key: [] for key in ("within", "boundary", "within_covariance", "boundary_covariance")}
        for node in nodes
        for mode in MODES
    }
    pooled = {key: [] for key in ("within", "boundary", "difference")}
    undefined = 0
    for _ in range(replicates):
        node_values: dict[str, dict[str, float]] = {}
        for node in nodes:
            roots = roots_by_node[node]
            draws = rng.integers(0, len(roots), size=len(roots))
            mode_values: dict[str, dict[str, float]] = {}
            node_valid = True
            for mode in MODES:
                within = _weighted_pair_moments(
                    _resample_selected_pairs(
                        indexed_pairs.get((node, mode, "within"), ()), draws, roots
                    )
                )
                boundary = _weighted_pair_moments(
                    _resample_selected_pairs(
                        indexed_pairs.get((node, mode, "boundary"), ()), draws, roots
                    )
                )
                if within["status"] == "estimable":
                    mode_arrays[(node, mode)]["within"].append(within["correlation"])
                    mode_arrays[(node, mode)]["within_covariance"].append(within["covariance"])
                if boundary["status"] == "estimable":
                    mode_arrays[(node, mode)]["boundary"].append(boundary["correlation"])
                    mode_arrays[(node, mode)]["boundary_covariance"].append(boundary["covariance"])
                if within["status"] != "estimable" or boundary["status"] != "estimable":
                    node_valid = False
                    continue
                mode_values[mode] = {
                    "within": within["correlation"],
                    "boundary": boundary["correlation"],
                }
            if not node_valid:
                continue
            node_values[node] = {
                "within": float(np.mean([mode_values[mode]["within"] for mode in MODES])),
                "boundary": float(np.mean([mode_values[mode]["boundary"] for mode in MODES])),
            }
            node_values[node]["difference"] = node_values[node]["within"] - node_values[node]["boundary"]
            for key in node_arrays[node]:
                node_arrays[node][key].append(node_values[node][key])
        if len(node_values) != len(nodes):
            undefined += 1
            continue
        for key in pooled:
            pooled[key].append(float(np.mean([node_values[node][key] for node in nodes])))
    node_intervals = {
        node: {
            "within_ci95": _percentile(node_arrays[node]["within"]),
            "boundary_ci95": _percentile(node_arrays[node]["boundary"]),
            "difference_ci95": _percentile(node_arrays[node]["difference"]),
            "undefined_or_inestimable_replicates": replicates - len(node_arrays[node]["within"]),
        }
        for node in nodes
    }
    mode_intervals = {
        (node, mode): {
            "within_ci95": _percentile(mode_arrays[(node, mode)]["within"]),
            "boundary_ci95": _percentile(mode_arrays[(node, mode)]["boundary"]),
            "within_covariance_ci95": _percentile(mode_arrays[(node, mode)]["within_covariance"]),
            "boundary_covariance_ci95": _percentile(mode_arrays[(node, mode)]["boundary_covariance"]),
            "within_undefined_replicates": replicates - len(mode_arrays[(node, mode)]["within"]),
            "boundary_undefined_replicates": replicates - len(mode_arrays[(node, mode)]["boundary"]),
        }
        for node in nodes
        for mode in MODES
    }
    result = {
        "status": "available" if pooled["difference"] else "unavailable",
        "replicates": replicates,
        "undefined_replicates": undefined,
        "undefined_fraction": undefined / replicates,
        "within_correlation": {
            "point": None,
            "ci95": _percentile(pooled["within"]),
            "conditional_on_estimability": True,
        },
        "boundary_correlation": {
            "point": None,
            "ci95": _percentile(pooled["boundary"]),
            "conditional_on_estimability": True,
        },
        "within_minus_boundary": {
            "point": None,
            "ci95": _percentile(pooled["difference"]),
            "conditional_on_estimability": True,
        },
        "included_nodes": list(nodes),
        "cluster_counts": {node: len(roots_by_node[node]) for node in nodes},
        "resampling": "P3 instances within node; both modes share each draw; modes averaged within node; nodes averaged equally",
    }
    return result, node_intervals, mode_intervals


def _p2_distinct_sensitivity(
    pairs: Sequence[dict], cells: Sequence[tuple[str, str]]
) -> dict:
    distinct = [p for p in pairs if p["group"] == "within" and p["distinct_candidates"]]
    points = []
    coverage = []
    for node, mode in cells:
        cell_pairs = [p for p in distinct if p["node"] == node and p["memory_mode"] == mode]
        moment = _weighted_pair_moments(cell_pairs)
        if moment["status"] == "estimable":
            points.append(moment.get("correlation"))
        all_within = [p for p in pairs if p["node"] == node and p["memory_mode"] == mode and p["group"] == "within"]
        coverage.append(
            {
                "node": node,
                "memory_mode": mode,
                "within_pairs": len(all_within),
                "distinct_candidate_pairs": len(cell_pairs),
                "coverage_fraction": len(cell_pairs) / len(all_within) if all_within else None,
                "correlation": moment.get("correlation"),
                "status": moment["status"],
            }
        )
    return {
        "pooled_point": float(np.mean(points)) if points else None,
        "included_cells": len(points),
        "coverage": coverage,
        "label": "descriptive, unadjusted within-spell correlation restricted to distinct active candidates",
    }


def analyze_p2(
    joined: Sequence[dict], preflight: SourcePreflight, assignment: Mapping[str, dict], *, replicates: int
) -> dict:
    pairs, pair_report, losses = build_pairs(joined, preflight)
    if pair_report["status"] != "available":
        return {"primary_estimand": "within-spell correlation and within-minus-boundary difference", "pair_construction": pair_report, "cells": [], "pooled": {"status": "unavailable"}}
    roots_by_node = {
        node: sorted(i for i, a in assignment.items() if a["node"] == node)
        for node in PRIMARY_NODES
    }
    observed_cells = []
    for node in PRIMARY_NODES:
        for mode in MODES:
            within = _p2_cell(pairs, node, mode, "within")
            boundary = _p2_cell(pairs, node, mode, "boundary")
            first_after_keep = _weighted_pair_moments(
                [p for p in pairs if p["node"] == node and p["memory_mode"] == mode and p["group"] == "within" and p["first_after_keep"]]
            )
            distinct = _weighted_pair_moments(
                [p for p in pairs if p["node"] == node and p["memory_mode"] == mode and p["group"] == "within" and p["distinct_candidates"]]
            )
            cell = {
                "node": node,
                "memory_mode": mode,
                "within": within,
                "boundary": boundary,
                "within_minus_boundary": (
                    within["correlation"] - boundary["correlation"]
                    if within["status"] == "estimable" and boundary["status"] == "estimable"
                    else None
                ),
                "first_after_logged_keep_descriptive": first_after_keep,
                "distinct_candidate_within_descriptive": distinct,
                "supported": within["status"] == "estimable" and boundary["status"] == "estimable",
            }
            observed_cells.append(cell)
    node_summaries = [_p2_node_summary(observed_cells, node) for node in PRIMARY_NODES]
    supported_nodes = [summary["node"] for summary in node_summaries if summary["status"] == "estimable"]
    excluded_nodes = [node for node in PRIMARY_NODES if node not in supported_nodes]
    bootstrap, node_intervals, mode_intervals = _bootstrap_p2_nodes(
        pairs, roots_by_node, supported_nodes, seed=P2_BOOTSTRAP_SEED, replicates=replicates
    )
    bootstrap["included_nodes"] = supported_nodes
    bootstrap["excluded_nodes"] = excluded_nodes
    bootstrap["cluster_counts"] = {node: len(roots) for node, roots in roots_by_node.items()}
    if supported_nodes:
        supported_summaries = [summary for summary in node_summaries if summary["status"] == "estimable"]
        bootstrap["within_correlation"]["point"] = float(
            np.mean([summary["within_correlation"] for summary in supported_summaries])
        )
        bootstrap["boundary_correlation"]["point"] = float(
            np.mean([summary["boundary_correlation"] for summary in supported_summaries])
        )
        bootstrap["within_minus_boundary"]["point"] = float(
            np.mean([summary["within_minus_boundary"] for summary in supported_summaries])
        )
    for summary in node_summaries:
        if summary["node"] in node_intervals:
            summary["bootstrap"] = node_intervals[summary["node"]]
    for cell in observed_cells:
        key = (cell["node"], cell["memory_mode"])
        if key in mode_intervals:
            cell["bootstrap"] = mode_intervals[key]
    wdbc_pairs = [p for p in pairs if p["node"] == "openml_wdbc"]
    return {
        "primary_estimand": "equal-node within-spell Pearson correlation and within-minus-boundary difference; average the two memory modes within node, then average supported primary nodes",
        "reading_rule": "report within correlation and within-minus-boundary difference with conditional percentile intervals; no combined verdict",
        "bootstrap": {
            "replicates": replicates,
            "seed": P2_BOOTSTRAP_SEED,
            "generator": "PCG64",
            "strata": "node; both modes, all pairs and spells carried together",
            "cluster_counts": {n: len(r) for n, r in roots_by_node.items()},
            "duplicate_draws": "distinct bootstrap roots",
            "undefined_rule": "a node is undefined if either required mode is undefined; a pooled replicate is undefined if any required node is undefined",
        },
        "pair_construction": pair_report,
        "cells": observed_cells,
        "cells_label": "descriptive per-mode cells; not the primary pooling unit",
        "node_summaries": node_summaries,
        "pooled": bootstrap,
        "distinct_candidate_sensitivity": _p2_distinct_sensitivity(
            pairs, [(node, mode) for node in PRIMARY_NODES for mode in MODES]
        ),
        "wdbc_sensitivity": {
            "pairs": len(wdbc_pairs),
            "cells": [
                {
                    "memory_mode": mode,
                    "within": _p2_cell(wdbc_pairs, "openml_wdbc", mode, "within"),
                    "boundary": _p2_cell(wdbc_pairs, "openml_wdbc", mode, "boundary"),
                }
                for mode in MODES
            ],
            "label": "descriptive, unadjusted sensitivity",
        },
        "losses": dict(sorted(losses.items())),
    }


def analyze_source(
    preflight: SourcePreflight, labels: Sequence[dict], *, replicates: int = BOOTSTRAP_REPLICATES
) -> dict:
    if preflight.table_rows is None:
        raise DiagnosticsError("authorized analysis requires the pinned proposal table")
    joined, join_report, _ = join_labels(
        preflight.source,
        preflight.table_rows,
        labels,
        preflight.campaigns,
        preflight.chronology,
        preflight.assignment,
        preflight.source_names,
    )
    return {
        "source": preflight.source,
        "status": "complete",
        "chronology": preflight.chronology,
        "join": join_report,
        "p1": analyze_p1(joined, preflight, replicates=replicates),
        "p2": analyze_p2(joined, preflight, preflight.assignment, replicates=replicates),
    }


def run_all(
    sources: Sequence[str],
    paper_root: Path | str = REPO,
    *,
    release_root: Path | str | None = None,
    release_roots: Mapping[str, Path | str] | None = None,
    index_paths: Mapping[str, Path | str | None] | None = None,
    table_dirs: Mapping[str, Path | str | None] | None = None,
    replicates: int = BOOTSTRAP_REPLICATES,
) -> dict:
    """Preflight every selected source before any label read; then analyze independently.

    ``release_roots[source]`` is a documented per-source root containing
    ``<source>/traindev``.  ``release_root`` is only a common-parent fallback;
    no symlink or copy is created.
    """
    paper_root = Path(paper_root)
    resolved_release_roots: dict[str, Path] = {}
    preflights: dict[str, SourcePreflight] = {}
    blocked: dict[str, dict] = {}
    for source in sources:
        try:
            table_dir = (table_dirs or {}).get(source)
            if table_dir is None:
                raise DiagnosticsError(f"{source} proposal table was not supplied")
            specific_root = (release_roots or {}).get(source)
            if specific_root is not None:
                resolved_release_roots[source] = Path(specific_root)
            elif release_root is not None:
                resolved_release_roots[source] = Path(release_root)
            else:
                raise DiagnosticsError(f"{source} release root was not supplied")
            preflights[source] = preflight_source(
                source, paper_root, index_path=(index_paths or {}).get(source), table_dir=table_dir
            )
            _verify_receipt(resolved_release_roots[source], source)
        except DiagnosticsError as exc:
            blocked[source] = {"source": source, "status": "blocked", "label_reads": 0, "reason": str(exc)}
    results: dict[str, dict] = {}
    for source, preflight in preflights.items():
        try:
            labels = _receipted_labels(resolved_release_roots[source], source)
            results[source] = analyze_source(preflight, labels, replicates=replicates)
            results[source]["release_root"] = str(resolved_release_roots[source])
            results[source]["inputs"] = {
                "receipt_sha256": RECEIPT_PINS[source],
                "proposals_sha256": PROPOSAL_PINS[source],
                "ledger_index_sha256": INDEX_PINS[source],
                "ledger_tree_sha256": preflight.report.get("ledger_tree_sha256"),
                "manifests_sha256": preflight.report.get("manifests_sha256"),
            }
        except DiagnosticsError as exc:
            blocked[source] = {"source": source, "status": "blocked", "label_reads": 1, "reason": str(exc)}
    for source, report in blocked.items():
        results[source] = report
    return {
        "schema": SCHEMA,
        "mode": "run",
        "status": "complete" if results and all(r["status"] == "complete" for r in results.values()) else (
            "partial" if any(r["status"] == "complete" for r in results.values()) else "blocked"
        ),
        "methods": METHODS,
        "authority": AUTHORITY,
        "environment": environment_record(),
        "code": code_record(),
        "sources": results,
        "label_reader": "r1.c3.release.traindev_labels with pinned receipt sha256",
        "test_label_or_evaluation_value_read": False,
        "proposal_table_byte_scope": METHODS["scope"],
    }


def environment_record() -> dict:
    import scipy
    import sklearn

    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "scikit_learn": sklearn.__version__,
        "blas_threads": {
            key: os.environ.get(key)
            for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
        },
    }


def code_record() -> dict:
    path = Path(__file__).resolve()
    record: dict[str, Any] = {"path": "r1/c3/theory_diagnostics.py", "sha256": _sha_file(path)}
    try:
        record["revision"] = subprocess.check_output(
            ["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
        record["dirty"] = bool(
            subprocess.check_output(
                ["git", "-C", str(REPO), "status", "--porcelain"], text=True, stderr=subprocess.DEVNULL
            ).strip()
        )
    except (OSError, subprocess.CalledProcessError):
        record["revision"] = "unavailable"
        record["dirty"] = None
    return record


METHODS = {
    "scope": (
        "released P3 train/dev labels and train/dev root ledgers only; no test label or evaluation value. "
        "The full mixed proposal-table bytes are read only for the required SHA-256 pin; non-train/dev "
        "lines are skipped by proposal id before JSON row parsing and are not retained"
    ),
    "p1": {
        "primary": "three-fold instance-grouped OOF over nine train+dev instances per node; both modes together",
        "fold_rule": "int(sha256('theory_diagnostics_p1/v1:' + instance_id).hexdigest(), 16) % 3",
        "fold_rule_version": "theory_diagnostics_p1/v1",
        "estimand": "equal-node pooled root-balanced squared-error reduction over seven primary nodes, per sweep",
        "reading": "lower 95% percentile bound > 0",
        "sensitivity": "six train fits -> three dev scores; sparse if fewer than two dev roots",
        "bootstrap": {"replicates": BOOTSTRAP_REPLICATES, "seed": P1_BOOTSTRAP_SEED, "generator": "PCG64"},
        "tokens": [
            "node=<node>", "mode=<memory_mode>", "chronology=raw_ledger",
            "cur:position_available=1", "cur:position=<p>", "cur:symbol=<symbol>",
            "cur:value=<canonical-json-literal>", "slot<j>:position=<j>", "slot<j>:present=0|1",
            "slot<j>:symbol=<symbol>", "slot<j>:value=<canonical-json-literal>", "slot<j>:missing=1",
            "aug:slot<j>:available=0|1",
        ],
        "standardized_continuous_inputs": ["cur:position", "aug:slot<j>:delta_z"],
        "standardization": "train-only mean/population sd; unavailable earlier results zero-filled after scaling",
        "hasher": {"n_features": HASH_FEATURES, "alternate_sign": False, "input_type": "string"},
        "learner": {"class": "Ridge", "alpha": 1.0, "solver": "lsqr", "fit_intercept": True},
    },
    "p2": {
        "primary": "train+dev; adjacent full-ledger proposal ordinals; within-spell and one-keep boundary pairs",
        "estimand": "within Pearson correlation and within-minus-boundary difference; average both memory modes within node, then average supported primary nodes equally",
        "weights": "each root has total weight one within each group via reciprocal root pair count",
        "bootstrap": {"replicates": BOOTSTRAP_REPLICATES, "seed": P2_BOOTSTRAP_SEED, "generator": "PCG64"},
        "estimability": "at least two represented roots and nonzero variance at both positions; undefined never zero-filled",
        "covariance": "scale-sensitive companion in squared node-noise units",
        "sensitivities": ["distinct active candidates", "openml_wdbc", "first after logged keep"],
    },
    "fallback": {
        "trigger": "complete raw train/dev ledgers unavailable outside sealed paths or raw budget gaps; corrupt duplicate/nonmonotonic/identity ledgers refuse instead",
        "p1": "table order plus explicit budget-gap markers; attempt position remains unknown",
        "p2": "unavailable; chronology and spells are never invented",
        "gap_template": "gap:after_budget=<a>:before_budget=<b>:missing=<n>",
    },
    "limitations": [
        "Descriptive, unadjusted diagnostics; no combined verdict across sweeps.",
        "P1 encoding approximates the full NI conditioning history and cannot identify a controller replacement effect.",
        "P2 associations can reflect reused incumbent scores, reused audit means, selection, or stable task effects.",
        "Released audit means do not identify the shared audit-mean component or a fresh comparator remeasurement.",
        "Table-only fallback loses attempt position, unlogged intervening attempts, and all P2 spell information.",
    ],
}


def _sanitize_aggregate(value: Any, path: str = "report") -> Any:
    if isinstance(value, Mapping):
        out = {}
        for key, item in value.items():
            if key in _PROTECTED_KEYS:
                raise DiagnosticsError(f"output boundary refused protected key at {path}")
            out[str(key)] = _sanitize_aggregate(item, f"{path}.{key}")
        return out
    if isinstance(value, (list, tuple)):
        return [_sanitize_aggregate(item, path) for item in value]
    if isinstance(value, float) and not math.isfinite(value):
        raise DiagnosticsError("output boundary refused a nonfinite aggregate")
    if isinstance(value, str) and _INSTANCE_RE.search(value):
        raise DiagnosticsError("output boundary refused an unhashed instance id")
    return value


def _md_value(value: Any) -> str:
    if value is None:
        return "NA"
    if isinstance(value, float):
        return f"{value:.6g}"
    if isinstance(value, (dict, list)):
        return _canonical_literal(value)
    return str(value).replace("|", "\\|")


def _md_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines.extend("| " + " | ".join(_md_value(v) for v in row) + " |" for row in rows)
    return lines


def render_markdown(report: Mapping[str, Any]) -> str:
    lines = [
        "# C3 theory diagnostics",
        "",
        f"Mode: **{report['mode']}**. Status: **{report['status']}**.",
        "",
        "Aggregate output only. Root identifiers are SHA-256 hashed. No label row, proposal row, or protected value is emitted.",
        "",
        "## Authority and firewall",
        "",
        f"- Labels: {AUTHORITY['labels']}",
        f"- Sweep 1: {AUTHORITY['sweep1']}",
        f"- Sweep 2: {AUTHORITY['sweep2']}",
        f"- Resampling unit: {AUTHORITY['resampling_unit']}",
        f"- Firewall: {AUTHORITY['firewall']}",
        "",
        "## Code and environment",
        "",
        f"- Code SHA-256: `{report['code']['sha256']}`",
        f"- Revision: `{report['code'].get('revision')}`; dirty: `{report['code'].get('dirty')}`",
        f"- Environment: `{_canonical_literal(report['environment'])}`",
        "",
        "## Methods",
        "",
        f"- P1: {METHODS['p1']['primary']}",
        f"- P1 fold rule: `{METHODS['p1']['fold_rule']}`",
        f"- P1 bootstrap: `{_canonical_literal(METHODS['p1']['bootstrap'])}`",
        f"- P1 standardized continuous inputs: `{', '.join(METHODS['p1']['standardized_continuous_inputs'])}`",
        f"- P1 tokens: `{', '.join(METHODS['p1']['tokens'])}`",
        f"- P2: {METHODS['p2']['primary']}",
        f"- P2 bootstrap: `{_canonical_literal(METHODS['p2']['bootstrap'])}`",
        f"- Fallback: {METHODS['fallback']['p1']}; {METHODS['fallback']['p2']}",
        "",
    ]
    preflight_rows = []
    for source, item in report["sources"].items():
        if report["mode"] == "preflight":
            preflight_rows.append(
                [
                    source, item["status"], item.get("chronology"), item.get("label_reads", 0),
                    item.get("expected_traindev_roots"), item.get("readable_traindev_roots"),
                    item.get("ledger_tree_sha256"), item.get("reason"),
                ]
            )
    if preflight_rows:
        lines += ["## Label-free source preflight", ""]
        lines += _md_table(
            ["Source", "Status", "Chronology", "Label reads", "Expected roots", "Readable roots", "Ledger tree SHA-256", "Reason"],
            preflight_rows,
        )
        lines.append("")
    if report["mode"] == "run":
        for source, item in report["sources"].items():
            lines += [f"## {source}", ""]
            if item["status"] != "complete":
                lines += [f"Status: **{item['status']}**. Reason: {item.get('reason')}", ""]
                continue
            p1 = item["p1"]
            lines += ["### P1", "", f"Chronology: `{p1['chronology']}`; position: {p1['position']}.", ""]
            for name in ("primary_crossfit", "train_to_dev_sensitivity", "unseen_pair_sensitivity"):
                block = p1[name]
                pooled = block["pooled"]
                lines += [f"#### {name}", ""]
                if pooled.get("status") == "available":
                    point = pooled["point"]
                    ci = pooled.get("ci95") or {}
                    lines += _md_table(
                        ["Improvement", "Proposal loss", "Augmented loss", "Improvement 95% interval", "Included nodes"],
                        [[point["improvement"], point["proposal_loss"], point["augmented_loss"], ci.get("improvement"), pooled.get("included_nodes")]],
                    )
                else:
                    lines += [f"Unavailable: {pooled.get('reason')}", ""]
                node_rows = [
                    [node, value.get("status"), value.get("instances", value.get("dev_roots")), (value.get("point") or {}).get("improvement")]
                    for node, value in block.get("nodes", {}).items()
                ]
                if node_rows:
                    lines += ["", *_md_table(["Node", "Status", "Instances", "Improvement"], node_rows)]
                lines.append("")
            p2 = item["p2"]
            lines += ["### P2", "", f"Pair construction: `{p2['pair_construction']['status']}`.", ""]
            if p2.get("cells"):
                rows = [
                    [c["node"], c["memory_mode"], c["within"].get("correlation"), c["boundary"].get("correlation"),
                     c["within_minus_boundary"], c["within"].get("roots"), c["boundary"].get("roots"), c["supported"]]
                    for c in p2["cells"]
                ]
                lines += _md_table(
                    ["Node", "Mode", "Within r", "Boundary r", "Difference", "Within roots", "Boundary roots", "Supported"],
                    rows,
                )
                lines.append("")
                pooled = p2["pooled"]
                if pooled.get("status") == "available":
                    lines += _md_table(
                        ["Pooled within r", "Within 95% interval", "Pooled difference", "Difference 95% interval", "Undefined fraction"],
                        [[pooled["within_correlation"].get("point"), pooled["within_correlation"].get("ci95"),
                          pooled["within_minus_boundary"].get("point"), pooled["within_minus_boundary"].get("ci95"),
                          pooled.get("undefined_fraction")]],
                    )
                else:
                    lines += [f"Pooled P2 unavailable: {pooled.get('reason', 'undefined')}", ""]
                lines += [
                    f"Included nodes: {_md_value(pooled.get('included_nodes', []))}; "
                    f"excluded nodes: {_md_value(pooled.get('excluded_nodes', []))}.",
                    "",
                ]
    lines += ["## Limitations", ""]
    lines += [f"- {item}" for item in METHODS["limitations"]]
    lines.append("")
    return "\n".join(lines)


def _validate_output_stem(stem: str) -> None:
    if (not isinstance(stem, str) or len(stem) > 128
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", stem)
            or stem in {".", ".."}):
        raise DiagnosticsError("output stem must be a safe basename")


def _atomic_publish_pair(
    output_dir: Path, stem: str, payloads: Sequence[tuple[str, bytes]]
) -> list[Path]:
    """Publish fully written files with no-replace hard links, rolling back a partial pair."""
    root = output_dir.resolve()
    root.mkdir(parents=True, exist_ok=True)
    finals = [root / f"{stem}.{suffix}" for suffix, _ in payloads]
    for path in finals:
        refuse_sealed(path)
        if path.exists() or path.is_symlink():
            raise DiagnosticsError("diagnostic output already exists; refusing to overwrite evidence")
    temporary: list[Path] = []
    published: list[Path] = []
    try:
        for _, data in payloads:
            fd, raw_temp = tempfile.mkstemp(prefix=f".{stem}.", suffix=".tmp", dir=root)
            temp_path = Path(raw_temp)
            temporary.append(temp_path)
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
        for final, temp_path in zip(finals, temporary):
            os.link(temp_path, final)  # atomic no-replace publication of complete bytes
            published.append(final)
        return finals
    except Exception as exc:
        for final in reversed(published):
            try:
                if final.resolve().parent == root and (final.exists() or final.is_symlink()):
                    final.unlink()
            except OSError:
                pass
        if isinstance(exc, DiagnosticsError):
            raise
        raise DiagnosticsError("diagnostic output publication failed; no partial pair was retained") from exc
    finally:
        for temp_path in temporary:
            try:
                if temp_path.exists():
                    temp_path.unlink()
            except OSError:
                pass


def write_outputs(report: Mapping[str, Any], output_dir: Path | str, *, stem: str = "theory_diagnostics") -> dict:
    """Write aggregate JSON/Markdown once; JSON records the Markdown output hash."""
    _validate_output_stem(stem)
    clean = _sanitize_aggregate(report)
    markdown = render_markdown(clean)
    markdown_bytes = markdown.encode("utf-8")
    clean["outputs"] = {
        "markdown": {"sha256": _sha_bytes(markdown_bytes)},
        "json": {"sha256": "self-hash reported by CLI and delivery evidence"},
    }
    json_bytes = (json.dumps(clean, indent=1, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")
    output_dir = Path(output_dir)
    refuse_sealed(output_dir / f"{stem}.json", output_dir / f"{stem}.md")
    json_path, markdown_path = _atomic_publish_pair(
        output_dir, stem, [("json", json_bytes), ("md", markdown_bytes)]
    )
    return {
        "json": str(json_path),
        "json_sha256": _sha_bytes(json_bytes),
        "markdown": str(markdown_path),
        "markdown_sha256": _sha_bytes(markdown_bytes),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("preflight", "run"):
        ap = sub.add_parser(name)
        ap.add_argument("--paper-root", default=str(REPO))
        ap.add_argument("--output-dir", required=True)
        ap.add_argument("--stem", default="theory_diagnostics_preflight" if name == "preflight" else "theory_diagnostics_run")
        ap.add_argument("--sweep", nargs="+", choices=tuple(PROPOSAL_PINS), default=list(PROPOSAL_PINS))
        ap.add_argument("--sweep1-index")
        ap.add_argument("--sweep2-index")
        ap.add_argument("--sweep1-table")
        ap.add_argument("--sweep2-table")
        if name == "run":
            ap.add_argument("--release-root", help="common parent containing <source>/traindev (fallback)")
            ap.add_argument("--sweep1-release-root", help="documented sweep-1 root containing sweep1/traindev")
            ap.add_argument("--sweep2-release-root", help="documented sweep-2 root containing sweep2/traindev")
    args = parser.parse_args(argv)
    index_paths = {"sweep1": args.sweep1_index, "sweep2": args.sweep2_index}
    table_dirs = {"sweep1": args.sweep1_table, "sweep2": args.sweep2_table}
    if args.command == "preflight":
        report = preflight_all(
            args.sweep, args.paper_root, index_paths=index_paths, table_dirs=table_dirs
        )
    else:
        report = run_all(
            args.sweep,
            args.paper_root,
            release_root=args.release_root,
            release_roots={
                "sweep1": args.sweep1_release_root,
                "sweep2": args.sweep2_release_root,
            },
            index_paths=index_paths,
            table_dirs=table_dirs,
        )
    outputs = write_outputs(report, args.output_dir, stem=args.stem)
    summary = {
        "mode": args.command,
        "status": report["status"],
        "sources": {
            source: {
                key: value.get(key)
                for key in ("status", "chronology", "label_reads", "expected_traindev_roots", "readable_traindev_roots", "reason")
            }
            for source, value in report["sources"].items()
        },
        "outputs": outputs,
    }
    print(json.dumps(summary, indent=1, sort_keys=True))
    if args.command == "run" and report["status"] == "blocked":
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
