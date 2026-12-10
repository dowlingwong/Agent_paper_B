"""Formal C1 control-error rates and the label-free campaign chain check.

AI-assisted (DeepSeek Harness implementation subagent, 10 Dec 2026). Tier E under
``docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md`` A§7 and A§8 unit 5.
This module computes no C1 statistic until the caller has completed the signed release procedure. The chain-check
subcommand reads tables, root ledgers and receipt metadata only; its receipt contains campaign ids, counts, statuses,
failure codes and sha256 bindings, never a label, evaluation value, metric or increment.

The current PLAN row R1-STEP-ORDER withdrew the amendment's historical calendar fallback. Accordingly ``analyze``
has two explicit modes: ``full`` requires one valid T0 test-release row; ``partial`` is allowed only when that row is
provably absent and the caller supplies an explicit submission-assembly fallback context under R1-STEP-ORDER (2)(d).
A present-but-malformed, non-unique, unpublished, dirty or otherwise invalid row is always a refusal, never "absent".
No date is consulted. Wasted-run accounting uses all instances in both modes, as A§12 item 4 declares.

Binding file (schema ``r1_c3_c1_binding/v1``). Relative paths are resolved against the binding file's directory::

    {
      "schema": "r1_c3_c1_binding/v1",
      "paper_root": ".",
      "release_root": "results/r1/releases/C1",
      "noise_summary": "results/r1/noise/D28_REPAIR_20261027/summary.json",
      "sources": {
        "sweep1": {"table_dir": "results/r1/evidence/S1/table",
                   "index": "results/r1/pilot/C3_sweep_index_20261028T033315Z.json",
                   "classification": "results/r1/evidence/S1/classification.json"},
        "sweep2": {"table_dir": "results/r1/evidence/S2/table",
                   "index": "results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json"}
      },
      "receipts": {
        "sweep1": {"traindev": {"path": "results/r1/releases/C1/sweep1/traindev/RECEIPT.json",
                                 "sha256": "<64 hex>"}},
        "sweep2": {"traindev": {"path": "results/r1/releases/C1/sweep2/traindev/RECEIPT.json",
                                 "sha256": "<64 hex>"}}
      },
      "chain_check": {"path": "results/r1/evidence/C1_CHAIN_CHECK/chain_check.json",
                      "sha256": "<64 hex>"}
    }

For ``analyze --mode full``, each source also needs a ``receipts.<source>.test`` entry. The chain-check command needs
only the sweep-2 train/dev receipt, whose release-code commit pins the sweep-2 replay builder. Receipt files are read as
metadata only by chain-check; label and evaluation partition files are opened only by ``analyze`` through
``release.open_partition`` with the receipt sha256 pinned.

Stable chain-check CLI and receipt (the A4 release prerequisite boundary)::

    python -m r1.c3.c1_rates chain-check --binding C1_BINDING.json --out-dir C1_CHAIN_CHECK

The output directory must not exist. The command writes ``chain_check.json`` and ``SHA256SUMS``. The JSON schema is
``r1_c3_c1_chain_check/v1`` with top-level ``schema``, ``pass``, ``mode`` (``"exact"``),
``label_values_read`` (false), ``evaluation_values_read`` (false), ``code_sha256``, ``amendment_sha256``,
``code_bindings``, ``input_bindings``, ``campaigns`` and ``counts``. ``SHA256SUMS`` is a companion file bound by the
author row together with the receipt path and sha256; its hash is not embedded in the receipt because that would be
self-referential. The tier-E run/review report required by A§8 is likewise an external committed record.
``input_bindings`` is a nested hash-only map:
``binding_sha256`` plus one object per source containing table/index/classification/receipt hashes and a ``ledgers``
map from campaign id to ledger sha256; sweep-1 also carries ``ledger_git_bindings`` with the named commit, regular
blob sha1 and ledger sha256 for every active remapped ledger. Each ``campaigns`` item has only ``campaign_id``, ``proposal_count``,
``kept_count``, ``status`` and ``failures``. Campaign ids are ``<sweep1|sweep2>:<instance>:<memory_mode>``.
``counts`` contains campaign/proposal/keep totals and failure-category counts. ``pass`` is true exactly when every
campaign is chain-eligible; a campaign failure is reported in the receipt and is not an input refusal. Exit codes are
0 for ``pass=true``, 2 for a valid receipt with ``pass=false``, and 1 for an input refusal (no receipt is written).

Full/partial analysis CLI::

    python -m r1.c3.c1_rates analyze --binding C1_BINDING.json --mode full --out-dir C1_FULL
    python -m r1.c3.c1_rates analyze --binding C1_BINDING.json --mode partial \
        --assembly-fallback "submission assembly: full T0 release unavailable" --out-dir C1_PARTIAL

It writes ``c1_rates.json`` (schema ``r1_c3_c1_rates/v1``) and ``SHA256SUMS``. The chain-check receipt is sha256-bound
and its per-campaign eligibility is used unchanged, so the set of campaigns omitted from record bias is fixed before
any C1 audit value is read. Rates, numerators, denominators, bootstrap coverage and input/audit/ledger coverage are
reported per node and sweep, with seven-primary-node and all-eight-node pooled rows.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from r1.c3 import audit, dataset, features, gate, p3_split, release, sweep1_compat, sweep2_batch
from r1.c3.arms import is_duplicate, is_noop

SCHEMA = "r1_c3_c1_rates/v1"
CHAIN_SCHEMA = "r1_c3_c1_chain_check/v1"
BINDING_SCHEMA = "r1_c3_c1_binding/v1"
AMENDMENT_PATH = "docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md"
AMENDMENT_SHA256 = "ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51"
NOISE_PATH = "results/r1/noise/D28_REPAIR_20261027/summary.json"
NOISE_SHA256 = "3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310"
SOURCES = ("sweep1", "sweep2")
SENSITIVITY_NODE = "openml_wdbc"
T0_NODES = tuple(gate.T0_NODES)
LABEL_SEEDS = tuple(range(7001, 7006))
EVALUATION_SEEDS = tuple(range(7006, 7011))
IDENTITY_REL_TOL = 1e-12
IDENTITY_ABS_TOL = 1e-12
N_RESAMPLES = gate.N_RESAMPLES
BOOTSTRAP_SEED = gate.SEED
QUANTILE_METHOD = gate.QUANTILE_METHOD
FAILURE_CODES = (
    "missing_incumbent_hash",
    "pre_keep_incumbent_mismatch",
    "first_keep_incumbent_mismatch",
    "kept_incumbent_hash_mismatch",
    "kept_current_best_mismatch",
    "kept_delta_identity_mismatch",
    "kept_outside_audited",
)
RATE_METRICS = {
    "FK": ("fk_num", "fk_den"),
    "MK": ("mk_num", "mk_den"),
    "FK_delta": ("fk_delta_num", "fk_den"),
    "MK_delta": ("mk_delta_num", "mk_den"),
    "Z": ("z_num", "audited"),
    "RB": ("rb_sum", "rb_denom"),
    "RB_keep": ("rb_keep_sum", "rb_keep_denom"),
    "WR": ("wr_wasted", "wr_runs"),
}
CONTRIBUTION_KEYS = tuple(dict.fromkeys(k for pair in RATE_METRICS.values() for k in pair))
TABLE_VALUE_KEYS = {
    "delta_label", "delta_evaluation", "label_kind", "se_label", "se_evaluation", "soft", "soft_label",
    "divergent_seeds", "evaluation", "label",
}
_HEX = re.compile(r"[0-9a-f]{64}")
_COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


class C1Refusal(ValueError):
    """A fail-closed input refusal; no output receipt is written."""


def _refuse(message: str) -> None:
    raise C1Refusal(message)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_file(path: Path | str) -> str:
    try:
        return _sha(Path(path).read_bytes())
    except OSError as exc:
        raise C1Refusal(f"required input is unreadable: {path}") from exc


def _code_sha256() -> str:
    return _sha_file(Path(__file__).resolve())


def _code_bindings() -> dict[str, str]:
    here = Path(__file__).resolve().parent
    return {name: _sha_file(here / f"{name}.py") for name in
            ("c1_rates", "audit", "dataset", "features", "release", "sweep1_compat", "sweep2_batch",
             "gate", "arms", "p3_split")}


def _read_json(path: Path, what: str) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise C1Refusal(f"{what} is unreadable or not JSON: {path}") from exc


def _resolve(base: Path, value: Any, what: str) -> Path:
    if not isinstance(value, str) or not value:
        _refuse(f"{what} must be a non-empty path")
    p = Path(value).expanduser()
    return (p if p.is_absolute() else base / p).resolve()


def _safe_relative(root: Path, value: Any, what: str) -> Path:
    if not isinstance(value, str) or not value:
        _refuse(f"{what} must be a non-empty relative path")
    rel = Path(value)
    if rel.is_absolute() or ".." in rel.parts:
        _refuse(f"{what} must be repository-relative without '..'")
    out = (root / rel).resolve()
    if not out.is_relative_to(root.resolve()):
        _refuse(f"{what} escapes the paper root")
    return out


def _valid_sha(value: Any) -> bool:
    return isinstance(value, str) and _HEX.fullmatch(value) is not None


@dataclass(frozen=True)
class Binding:
    path: Path
    sha256: str
    paper_root: Path
    release_root: Path | None
    noise_summary: Path | None
    sources: dict[str, dict[str, Path]]
    receipts: dict[str, dict[str, dict[str, Any]]]
    chain_check: dict[str, Any] | None


def load_binding(path: Path | str) -> Binding:
    path = Path(path).resolve()
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise C1Refusal(f"C1 binding is unreadable: {path}") from exc
    obj = _read_json(path, "C1 binding")
    if not isinstance(obj, dict) or obj.get("schema") != BINDING_SCHEMA:
        _refuse("C1 binding has the wrong schema")
    allowed = {"schema", "paper_root", "release_root", "noise_summary", "sources", "receipts", "chain_check"}
    if set(obj) - allowed:
        _refuse(f"C1 binding has unknown keys: {sorted(set(obj) - allowed)}")
    base = path.parent
    paper_root = _resolve(base, obj.get("paper_root"), "paper_root")
    release_root = _resolve(base, obj["release_root"], "release_root") if obj.get("release_root") else None
    noise = _resolve(base, obj["noise_summary"], "noise_summary") if obj.get("noise_summary") else None
    raw_sources = obj.get("sources")
    if not isinstance(raw_sources, dict) or set(raw_sources) != set(SOURCES):
        _refuse("C1 binding must declare exactly sweep1 and sweep2")
    sources: dict[str, dict[str, Path]] = {}
    for source in SOURCES:
        spec = raw_sources[source]
        if not isinstance(spec, dict):
            _refuse(f"{source}: source binding must be an object")
        allowed_source = {"table_dir", "index", "classification"}
        if set(spec) - allowed_source:
            _refuse(f"{source}: unknown source-binding keys: {sorted(set(spec) - allowed_source)}")
        if source == "sweep1" and "classification" not in spec:
            _refuse("sweep1: classification is required for the compatibility replay")
        if source == "sweep2" and "classification" in spec:
            _refuse("sweep2: classification is not part of its replay binding")
        sources[source] = {key: _resolve(base, spec.get(key), f"{source}.{key}")
                           for key in ("table_dir", "index") + (("classification",) if source == "sweep1" else ())}
    raw_receipts = obj.get("receipts", {})
    if not isinstance(raw_receipts, dict) or set(raw_receipts) - set(SOURCES):
        _refuse("receipts must be an object keyed by sweep1/sweep2")
    receipts: dict[str, dict[str, dict[str, Any]]] = {source: {} for source in SOURCES}
    for source, stages in raw_receipts.items():
        if not isinstance(stages, dict) or set(stages) - {"traindev", "test"}:
            _refuse(f"{source}: receipts may contain only traindev/test")
        for stage, spec in stages.items():
            if not isinstance(spec, dict) or set(spec) != {"path", "sha256"} or not _valid_sha(spec.get("sha256")):
                _refuse(f"{source}/{stage}: receipt needs path and a sha256")
            receipts[source][stage] = {"path": _resolve(base, spec["path"], f"{source}/{stage} receipt"),
                                       "sha256": spec["sha256"]}
    chain = obj.get("chain_check")
    if chain is not None:
        if not isinstance(chain, dict) or set(chain) != {"path", "sha256"} or not _valid_sha(chain.get("sha256")):
            _refuse("chain_check needs path and a sha256")
        chain = {"path": _resolve(base, chain["path"], "chain_check receipt"), "sha256": chain["sha256"]}
    return Binding(path, _sha(raw), paper_root, release_root, noise, sources, receipts, chain)


def _pinned_receipt(spec: dict[str, Any], source: str, stage: str) -> dict:
    path = Path(spec["path"])
    if _sha_file(path) != spec["sha256"]:
        _refuse(f"{source}/{stage}: receipt sha256 mismatch")
    receipt = _read_json(path, f"{source}/{stage} receipt")
    if not isinstance(receipt, dict) or receipt.get("schema") != release.RECEIPT_SCHEMA or \
            receipt.get("source") != source or receipt.get("stage") != stage or receipt.get("tier") != "T0":
        _refuse(f"{source}/{stage}: not the expected T0 release receipt")
    return receipt


def _assert_sweep2_builder(receipt: dict, paper_root: Path) -> None:
    """The in-tree replay builder must be byte-identical to the receipt's release-code builder (A§7.4)."""
    commit = receipt.get("release_commit")
    if not isinstance(commit, str) or _COMMIT.fullmatch(commit) is None:
        _refuse("sweep2: train/dev receipt has no valid release_commit")
    here = Path(__file__).resolve().parent
    for name in ("dataset.py", "features.py"):
        try:
            committed = subprocess.run(
                ["git", "-C", str(paper_root), "show", f"{commit}:r1/c3/{name}"],
                check=True, capture_output=True, timeout=60,
            ).stdout
        except (OSError, subprocess.SubprocessError) as exc:
            raise C1Refusal(f"sweep2: release-code builder {name} is unavailable") from exc
        if (here / name).read_bytes() != committed:
            _refuse(f"sweep2: {name} differs from the receipt's release-code commit")


def _table_binding(table_dir: Path) -> tuple[dict, dict[str, str]]:
    build_path = table_dir / "build.json"
    build = _read_json(build_path, "table build metadata")
    if not isinstance(build, dict):
        _refuse("table build metadata must be an object")
    hashes = {"table_build_sha256": _sha_file(build_path)}
    pinned_table = build.get("table_sha256")
    if pinned_table is not None and not isinstance(pinned_table, dict):
        _refuse("table build metadata has malformed table_sha256")
    for key, name in (("table_proposals_sha256", "proposals.jsonl"), ("table_configs_sha256", "configs.json")):
        path = table_dir / name
        if not path.is_file():
            _refuse(f"table is missing {name}")
        digest = _sha_file(path)
        pinned = (pinned_table or {}).get(name)
        if pinned is not None and pinned != digest:
            _refuse(f"table {name} differs from build.json")
        hashes[key] = digest
    return build, hashes


def _verify_replay(source: str, table_dir: Path, paper_root: Path, index: Path,
                   classification: Path | None, receipt: dict | None) -> None:
    try:
        if source == "sweep1":
            if classification is None:
                _refuse("sweep1: classification is required")
            audit._verify_replay(table_dir, paper_root, index, classification,
                                 replay_builder=sweep1_compat.rebuild_v2_table)
        else:
            if receipt is None:
                _refuse("sweep2: the train/dev receipt is required to bind the replay builder")
            _assert_sweep2_builder(receipt, paper_root)
            sweep2_batch.verify(index, paper_root)
            audit._verify_replay(table_dir, paper_root, index, None)
    except C1Refusal:
        raise
    except Exception as exc:  # replay modules raise ValueError/RuntimeError and subprocess errors
        raise C1Refusal(f"{source}: full source replay refused the table: {exc}") from exc


def _index_binding(source: str, build: dict, index_path: Path, classification: Path | None,
                   paper_root: Path) -> tuple[dict, dict]:
    pinned = build.get("sweep_index")
    if not isinstance(pinned, dict) or not _valid_sha(pinned.get("sha256")):
        _refuse(f"{source}: build.json does not pin a sweep index")
    pinned_path = pinned.get("path")
    if not isinstance(pinned_path, str):
        _refuse(f"{source}: build.json has a malformed sweep-index path")
    if source == "sweep1":
        # R1-SWEEP1-RELEASE-COMPAT-SCOPE / A§7.4 (4): the sealed build records
        # /ceph paths and a relative index path, while the replay uses one
        # /work paper root.  Paths are provenance only for sweep 1; the pinned
        # SHA-256s remain mandatory and both supplied files must be in-root.
        if not index_path.resolve().is_relative_to(paper_root.resolve()):
            _refuse("sweep1: supplied index is outside the paper root")
    elif Path(pinned_path).resolve() != index_path.resolve():
        _refuse(f"{source}: supplied index is not the index pinned by build.json")
    if _sha_file(index_path) != pinned["sha256"]:
        _refuse(f"{source}: sweep index sha256 mismatch")
    index = _read_json(index_path, f"{source} sweep index")
    if not isinstance(index, dict) or index.get("schema") != dataset.SWEEP_INDEX_SCHEMA:
        _refuse(f"{source}: wrong sweep-index schema")
    out = {"sweep_index_sha256": pinned["sha256"]}
    if source == "sweep1":
        c = build.get("classification")
        if not isinstance(c, dict) or not _valid_sha(c.get("sha256")) or classification is None or \
                not isinstance(c.get("path"), str):
            _refuse("sweep1: supplied classification is not the one pinned by build.json")
        if not classification.resolve().is_relative_to(paper_root.resolve()):
            _refuse("sweep1: supplied classification is outside the paper root")
        if _sha_file(classification) != c["sha256"]:
            _refuse("sweep1: classification sha256 mismatch")
        out["classification_sha256"] = c["sha256"]
        out["sweep_index_paths"] = {"pinned": pinned_path, "supplied": str(index_path)}
        out["classification_paths"] = {"pinned": c["path"], "supplied": str(classification)}
    return index, out


def _apply_sweep1_classification_remap(index: dict, classification_path: Path, paper_root: Path) -> dict:
    """Apply the classification old_dir -> new_dir mapping exactly as dataset.sweep_sources does."""
    classification = _read_json(classification_path, "sweep-1 classification")
    if not isinstance(classification, dict) or classification.get("schema") != "r1.c3_classification/1" or \
            not isinstance(classification.get("sweeps"), list):
        _refuse("sweep1: classification has the wrong schema or no sweeps list")
    entries = classification["sweeps"]
    if not isinstance(index.get("sweeps"), list) or not all(isinstance(sweep, dict) for sweep in index["sweeps"]):
        _refuse("sweep1: sweep index has malformed sweeps")
    indexed_modes = [sweep.get("memory_mode") for sweep in index["sweeps"]]
    entry_modes = [entry.get("memory_mode") if isinstance(entry, dict) else None for entry in entries]
    if not all(isinstance(mode, str) and mode for mode in (*indexed_modes, *entry_modes)) or \
            len(entry_modes) != len(indexed_modes) or len(set(entry_modes)) != len(entry_modes) or \
            set(entry_modes) != set(indexed_modes):
        _refuse("sweep1: classification must contain exactly one entry per indexed memory mode")
    by_mode = {entry["memory_mode"]: entry for entry in entries}
    remapped = dict(index)
    remapped["sweeps"] = []
    for sweep in index["sweeps"]:
        if not isinstance(sweep, dict):
            _refuse("sweep1: malformed sweep entry")
        entry = by_mode[sweep["memory_mode"]]
        old_raw, new_raw = entry.get("old_dir"), entry.get("new_dir")
        if not isinstance(old_raw, str) or not isinstance(new_raw, str):
            _refuse("sweep1: classification paths must be strings")
        old, new = Path(old_raw), Path(new_raw)
        if old.is_absolute() or ".." in old.parts or str(old) != sweep.get("out"):
            _refuse("sweep1: classification old_dir differs from the indexed sweep directory")
        _safe_relative(paper_root, new_raw, "sweep1 classified directory")
        moved = dict(sweep)
        try:
            for key in ("out", "manifest", "ledgers"):
                moved[key] = str(new / Path(sweep[key]).relative_to(old))
        except (KeyError, TypeError, ValueError) as exc:
            raise C1Refusal("sweep1: classified path is not relative to old_dir") from exc
        remapped["sweeps"].append(moved)
    return remapped


def _bind_sweep1_ledger_blobs(paths: dict[tuple[str, str], Path], paper_root: Path) -> dict[str, dict[str, str]]:
    """Bind every active sweep-1 ledger to a clean regular blob at the named HEAD commit before reading rows."""
    root = paper_root.resolve()
    try:
        commit = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
                                check=True, capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        raise C1Refusal("sweep1: cannot resolve the committed ledger binding") from exc
    if _COMMIT.fullmatch(commit) is None:
        _refuse("sweep1: invalid HEAD for ledger binding")
    bindings: dict[str, dict[str, str]] = {}
    for key, path in sorted(paths.items()):
        try:
            rel = path.resolve().relative_to(root)
        except ValueError as exc:
            raise C1Refusal("sweep1: active ledger escapes the paper root") from exc
        rel_text = rel.as_posix()
        try:
            tree = subprocess.run(["git", "-C", str(root), "ls-tree", "-z", commit, "--", rel_text],
                                  check=True, capture_output=True, timeout=60).stdout
            diff = subprocess.run(["git", "-C", str(root), "diff", "--quiet", commit, "--", rel_text],
                                  capture_output=True, timeout=60)
            committed = subprocess.run(["git", "-C", str(root), "cat-file", "blob", f"{commit}:{rel_text}"],
                                       check=True, capture_output=True, timeout=60).stdout
        except (OSError, subprocess.SubprocessError) as exc:
            raise C1Refusal(f"sweep1: active ledger is not a committed blob: {rel_text}") from exc
        records = [record for record in tree.split(b"\0") if record]
        if len(records) != 1:
            _refuse(f"sweep1: active ledger is not exactly one committed entry: {rel_text}")
        meta, name = records[0].split(b"\t", 1)
        mode, kind, blob = meta.decode("ascii").split()
        if name.decode("utf-8") != rel_text or mode not in {"100644", "100755"} or kind != "blob" or \
                _COMMIT.fullmatch(blob) is None:
            _refuse(f"sweep1: active ledger is not a committed regular blob: {rel_text}")
        try:
            working = path.read_bytes()
        except OSError as exc:
            raise C1Refusal(f"sweep1: active ledger is unreadable: {rel_text}") from exc
        if diff.returncode != 0 or working != committed:
            _refuse(f"sweep1: active ledger is dirty or differs from its committed blob: {rel_text}")
        bindings[campaign_id("sweep1", *key)] = {"commit": commit, "blob_sha1": blob,
                                                  "sha256": _sha(working)}
    return bindings


def _validate_table_rows(source: str, rows: list[dict]) -> None:
    seen: set[str] = set()
    for row in rows:
        if not isinstance(row, dict):
            _refuse(f"{source}: table row is not an object")
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or pid in seen:
            _refuse(f"{source}: missing or duplicate proposal_id")
        seen.add(pid)
        bad = TABLE_VALUE_KEYS & set(row)
        if bad:
            _refuse(f"{source}:{pid}: table row carries label/evaluation fields {sorted(bad)}")
        for key in ("node", "instance", "memory_mode", "candidate_hash", "incumbent_hash"):
            if not isinstance(row.get(key), str) or not row[key]:
                _refuse(f"{source}:{pid}: missing {key}")
        if isinstance(row.get("budget_index"), bool) or not isinstance(row.get("budget_index"), int) or row["budget_index"] < 2:
            _refuse(f"{source}:{pid}: budget_index must be an integer >= 2")
        if not isinstance(row.get("decision"), str) or not row["decision"]:
            _refuse(f"{source}:{pid}: decision must be a non-empty string")
        for key in ("metric", "delta_hat", "current_best_before"):
            value = row.get(key)
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)):
                _refuse(f"{source}:{pid}: {key} must be finite or null")
        if row.get("metric") is None or row.get("delta_hat") is None:
            _refuse(f"{source}:{pid}: a table proposal needs a parsed metric and delta_hat")


def _active_ledger_paths(source: str, index: dict, paper_root: Path) -> dict[tuple[str, str], Path]:
    sweeps = index.get("sweeps")
    if not isinstance(sweeps, list) or not sweeps:
        _refuse(f"{source}: sweep index has no sweeps")
    modes: set[str] = set()
    paths: dict[tuple[str, str], Path] = {}
    nodes = set(index.get("nodes") or [])
    if not nodes:
        _refuse(f"{source}: sweep index has no nodes")
    for sweep in sweeps:
        if not isinstance(sweep, dict):
            _refuse(f"{source}: malformed sweep entry")
        mode = sweep.get("memory_mode")
        if not isinstance(mode, str) or mode in modes:
            _refuse(f"{source}: missing or duplicate memory mode")
        modes.add(mode)
        ledgers = _safe_relative(paper_root, sweep.get("ledgers"), f"{source}/{mode} ledgers")
        if not ledgers.is_dir():
            _refuse(f"{source}/{mode}: ledger directory is missing")
        found = 0
        try:
            instance_dirs = sorted(p for p in ledgers.iterdir() if p.is_dir())
            expected = int(index.get("instances", -1)) * len(nodes)
        except (OSError, TypeError, ValueError) as exc:
            raise C1Refusal(f"{source}/{mode}: malformed ledger inventory") from exc
        for instance_dir in instance_dirs:
            if instance_dir.is_symlink() or not instance_dir.resolve().is_relative_to(ledgers.resolve()):
                _refuse(f"{source}/{mode}: ledger directory escapes the bound tree")
            candidates = [instance_dir / "root_trials.jsonl", instance_dir / "root_trials.jsonl.gz"]
            present = [p for p in candidates if p.is_file()]
            if len(present) != 1:
                _refuse(f"{source}/{mode}/{instance_dir.name}: expected exactly one active root ledger")
            if present[0].is_symlink() or not present[0].resolve().is_relative_to(ledgers.resolve()):
                _refuse(f"{source}/{mode}/{instance_dir.name}: root ledger escapes the bound tree")
            instance = instance_dir.name
            if "__s" not in instance or instance.split("__s", 1)[0] not in nodes:
                _refuse(f"{source}/{mode}: ledger of an unknown node: {instance}")
            key = (instance, mode)
            if key in paths:
                _refuse(f"{source}: duplicate campaign {instance}/{mode}")
            paths[key] = present[0]
            found += 1
        if found != expected:
            _refuse(f"{source}/{mode}: {found} active ledgers, expected {expected}")
    return paths


def _ledger_rows(path: Path) -> list[dict]:
    try:
        rows = features.read_jsonl(path)
    except Exception as exc:
        raise C1Refusal(f"root ledger is unreadable: {path}") from exc
    seen: set[int] = set()
    for row in rows:
        if not isinstance(row, dict):
            _refuse(f"root ledger row is not an object: {path}")
        b = row.get("budget_index")
        if isinstance(b, bool) or not isinstance(b, int) or b in seen:
            _refuse(f"root ledger has a missing or duplicate budget_index: {path}")
        seen.add(b)
    return rows


def _bind_table_to_ledgers(source: str, rows: list[dict], ledgers: dict[tuple[str, str], list[dict]]) -> None:
    by_campaign: dict[tuple[str, str], dict[int, dict]] = {}
    for key, records in ledgers.items():
        by_campaign[key] = {row["budget_index"]: row for row in records}
    for row in rows:
        key = (row["instance"], row["memory_mode"])
        if key not in by_campaign:
            _refuse(f"{source}:{row['proposal_id']}: table campaign has no bound root ledger")
        logged = by_campaign[key].get(row["budget_index"])
        if logged is None:
            _refuse(f"{source}:{row['proposal_id']}: budget_index is absent from the root ledger")
        comparisons = (
            ("decision", row.get("decision"), logged.get("decision")),
            ("delta_hat", row.get("delta_hat"), logged.get("delta_vs_best")),
            ("current_best_before", row.get("current_best_before"), logged.get("current_best_before")),
            ("metric", row.get("metric"), features.parsed_metric(logged)),
        )
        if any(left != right for _, left, right in comparisons):
            _refuse(f"{source}:{row['proposal_id']}: table and root-ledger logged fields differ")


@dataclass
class SourceData:
    source: str
    rows: list[dict]
    ledgers: dict[tuple[str, str], list[dict]]
    bindings: dict[str, Any]


def load_source(binding: Binding, source: str) -> SourceData:
    spec = binding.sources[source]
    table_dir = spec["table_dir"]
    build, hashes = _table_binding(table_dir)
    receipt = None
    if source == "sweep1":
        if build.get("commit") != sweep1_compat.V2_BUILDER_COMMIT:
            _refuse("sweep1: sealed table is not from the pinned v2 builder commit")
    else:
        td = binding.receipts.get(source, {}).get("traindev")
        if td is None:
            _refuse("sweep2: a pinned train/dev receipt is required")
        receipt = _pinned_receipt(td, source, "traindev")
        hashes["traindev_receipt_sha256"] = td["sha256"]
    index, index_hashes = _index_binding(source, build, spec["index"], spec.get("classification"),
                                         binding.paper_root)
    prebound_paths = None
    if source == "sweep1":
        index = _apply_sweep1_classification_remap(index, spec["classification"], binding.paper_root)
        # A§7.4: bind the committed bytes, including WR-only fields, before replay or C1 reads any ledger row.
        prebound_paths = _active_ledger_paths(source, index, binding.paper_root)
        hashes["ledger_git_bindings"] = _bind_sweep1_ledger_blobs(prebound_paths, binding.paper_root)
    _verify_replay(source, table_dir, binding.paper_root, spec["index"], spec.get("classification"), receipt)
    try:
        rows = dataset.load_table(table_dir)
    except Exception as exc:
        raise C1Refusal(f"{source}: released table loader refused the input: {exc}") from exc
    _validate_table_rows(source, rows)
    paths = prebound_paths if prebound_paths is not None else _active_ledger_paths(source, index, binding.paper_root)
    ledgers = {key: _ledger_rows(path) for key, path in sorted(paths.items())}
    _bind_table_to_ledgers(source, rows, ledgers)
    hashes.update(index_hashes)
    hashes["ledgers"] = {campaign_id(source, *key): _sha_file(path) for key, path in sorted(paths.items())}
    return SourceData(source, rows, ledgers, hashes)


def campaign_id(source: str, instance: str, memory_mode: str) -> str:
    return f"{source}:{instance}:{memory_mode}"


def chain_check_campaign(proposals: list[dict]) -> dict:
    """A§7.4(3) on one campaign. Exact logged-value equality; failures are counted, never raised."""
    ordered = sorted(proposals, key=lambda row: row["budget_index"])
    failures: set[str] = set()
    kept = [row for row in ordered if row.get("decision") == "kept"]
    other = sum(row.get("decision") not in {"kept", "discarded"} for row in ordered)
    kept_duplicates = sum(is_duplicate(row) for row in kept)
    kept_noops = sum(is_noop(row) for row in kept)
    if kept_duplicates or kept_noops:
        failures.add("kept_outside_audited")
    if ordered:
        reference = ordered[0].get("incumbent_hash")
        if not isinstance(reference, str) or not reference:
            failures.add("missing_incumbent_hash")
        else:
            first_keep = next((i for i, row in enumerate(ordered) if row.get("decision") == "kept"), len(ordered))
            if any(row.get("incumbent_hash") != reference for row in ordered[:first_keep]):
                failures.add("pre_keep_incumbent_mismatch")
            if first_keep < len(ordered) and ordered[first_keep].get("incumbent_hash") != reference:
                failures.add("first_keep_incumbent_mismatch")
        for earlier, later in zip(kept, kept[1:]):
            if later.get("incumbent_hash") != earlier.get("candidate_hash"):
                failures.add("kept_incumbent_hash_mismatch")
            if later.get("current_best_before") != earlier.get("metric"):
                failures.add("kept_current_best_mismatch")
        for row in kept:
            metric, before, delta = row.get("metric"), row.get("current_best_before"), row.get("delta_hat")
            if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
                       for v in (metric, before, delta)) or delta != metric - before:
                failures.add("kept_delta_identity_mismatch")
    return {
        "eligible": not failures,
        "failures": sorted(failures),
        "proposal_count": len(ordered),
        "kept_count": len(kept),
        "kept_duplicates": int(kept_duplicates),
        "kept_noops": int(kept_noops),
        "other_decisions": int(other),
    }


def build_chain_receipt(binding: Binding, sources: dict[str, SourceData]) -> dict:
    campaigns: list[dict] = []
    failure_counts = {code: 0 for code in FAILURE_CODES}
    totals = {"campaigns": 0, "proposals": 0, "kept_proposals": 0, "kept_duplicates": 0,
              "kept_noops": 0, "other_decisions": 0}
    for source in SOURCES:
        data = sources[source]
        grouped: dict[tuple[str, str], list[dict]] = {}
        for row in data.rows:
            grouped.setdefault((row["instance"], row["memory_mode"]), []).append(row)
        if set(grouped) - set(data.ledgers):
            _refuse(f"{source}: table campaigns are not a subset of bound ledgers")
        for key in sorted(data.ledgers):
            result = chain_check_campaign(grouped.get(key, []))
            cid = campaign_id(source, *key)
            campaigns.append({"campaign_id": cid, "proposal_count": result["proposal_count"],
                              "kept_count": result["kept_count"],
                              "status": "pass" if result["eligible"] else "fail",
                              "failures": result["failures"]})
            totals["campaigns"] += 1
            totals["proposals"] += result["proposal_count"]
            totals["kept_proposals"] += result["kept_count"]
            totals["kept_duplicates"] += result["kept_duplicates"]
            totals["kept_noops"] += result["kept_noops"]
            totals["other_decisions"] += result["other_decisions"]
            for code in result["failures"]:
                failure_counts[code] += 1
    failed = sum(item["status"] == "fail" for item in campaigns)
    if not campaigns:
        _refuse("chain check has no campaigns")
    return {
        "schema": CHAIN_SCHEMA,
        "pass": failed == 0,
        "mode": "exact",
        "label_values_read": False,
        "evaluation_values_read": False,
        "code_sha256": _code_sha256(),
        "amendment_sha256": AMENDMENT_SHA256,
        "code_bindings": _code_bindings(),
        "input_bindings": {"binding_sha256": binding.sha256,
                           **{source: sources[source].bindings for source in SOURCES}},
        "campaigns": campaigns,
        "counts": {**totals, "campaigns_passed": len(campaigns) - failed, "campaigns_failed": failed,
                   "failures": failure_counts},
    }


def _source_bindings_match(source: str, received: Any, current: dict) -> bool:
    """Compare input hashes; a later HEAD may advance while the committed ledger bytes stay identical."""
    if source != "sweep1":
        return received == current
    if not isinstance(received, dict) or set(received) != set(current):
        return False
    if any(received[key] != current[key] for key in current if key != "ledger_git_bindings"):
        return False
    old_git, new_git = received.get("ledger_git_bindings"), current.get("ledger_git_bindings")
    if old_git is None and new_git is None:
        return True
    if not isinstance(old_git, dict) or not isinstance(new_git, dict) or set(old_git) != set(new_git):
        return False
    for campaign, old in old_git.items():
        new = new_git[campaign]
        if not isinstance(old, dict) or set(old) != {"commit", "blob_sha1", "sha256"} or \
                not isinstance(old.get("commit"), str) or _COMMIT.fullmatch(old["commit"]) is None or \
                old.get("blob_sha1") != new.get("blob_sha1") or \
                old.get("sha256") != new.get("sha256"):
            return False
    return True


def _load_chain_receipt(binding: Binding, sources: dict[str, SourceData]) -> dict:
    if binding.chain_check is None:
        _refuse("analyze requires the committed chain-check receipt")
    spec = binding.chain_check
    if _sha_file(spec["path"]) != spec["sha256"]:
        _refuse("chain-check receipt sha256 mismatch")
    receipt = _read_json(spec["path"], "chain-check receipt")
    required = {"schema", "pass", "mode", "label_values_read", "evaluation_values_read", "code_sha256",
                "amendment_sha256", "code_bindings", "input_bindings", "campaigns", "counts"}
    if not isinstance(receipt, dict) or set(receipt) != required or receipt.get("schema") != CHAIN_SCHEMA:
        _refuse("chain-check receipt has the wrong schema")
    if receipt.get("mode") != "exact" or receipt.get("label_values_read") is not False or \
            receipt.get("evaluation_values_read") is not False:
        _refuse("chain-check receipt lacks the exact label-free attestations")
    if receipt.get("code_sha256") != _code_sha256():
        _refuse("chain-check receipt was produced by different c1_rates.py bytes")
    if receipt.get("code_bindings") != _code_bindings():
        _refuse("chain-check receipt dependency code bindings differ")
    if receipt.get("amendment_sha256") != AMENDMENT_SHA256:
        _refuse("chain-check receipt cites another amendment")
    bindings = receipt.get("input_bindings")
    if not isinstance(bindings, dict) or not _valid_sha(bindings.get("binding_sha256")):
        _refuse("chain-check receipt has no valid input_bindings")
    for source in SOURCES:
        if not _source_bindings_match(source, bindings.get(source), sources[source].bindings):
            _refuse(f"{source}: chain-check input bindings differ from the current bound source")
    campaigns = receipt.get("campaigns")
    if not isinstance(campaigns, list) or not campaigns:
        _refuse("chain-check receipt has no campaigns")
    seen: set[str] = set()
    for item in campaigns:
        if not isinstance(item, dict) or set(item) != {"campaign_id", "proposal_count", "kept_count", "status", "failures"}:
            _refuse("chain-check campaign has a malformed schema")
        cid = item.get("campaign_id")
        if not isinstance(cid, str) or cid in seen or item.get("status") not in {"pass", "fail"} or \
                not isinstance(item.get("failures"), list) or \
                not all(isinstance(code, str) for code in item["failures"]) or \
                len(set(item["failures"])) != len(item["failures"]) or set(item["failures"]) - set(FAILURE_CODES):
            _refuse("chain-check campaign has an invalid id, status or failure code")
        if any(isinstance(item.get(key), bool) or not isinstance(item.get(key), int) or item[key] < 0
               for key in ("proposal_count", "kept_count")):
            _refuse("chain-check campaign counts must be non-negative integers")
        if (item["status"] == "pass") != (not item["failures"]):
            _refuse("chain-check campaign status disagrees with its failure codes")
        seen.add(cid)
    # Recompute every campaign from the bound label-free table rows. A receipt is evidence of an earlier check, not
    # an authority to include a campaign in RB; status/count tampering must fail even when aggregates are repaired.
    expected_receipt = build_chain_receipt(binding, sources)
    if campaigns != expected_receipt["campaigns"]:
        _refuse("chain-check campaign items disagree with recomputed counts, statuses or failures")
    if receipt.get("pass") is not expected_receipt["pass"]:
        _refuse("chain-check pass field disagrees with recomputed campaign statuses")
    counts = receipt.get("counts")
    if not isinstance(counts, dict) or any(
            isinstance(value, bool) or not isinstance(value, int) or value < 0
            for key, value in counts.items() if key != "failures") or \
            not isinstance(counts.get("failures"), dict) or any(
                isinstance(value, bool) or not isinstance(value, int) or value < 0
                for value in counts["failures"].values()):
        _refuse("chain-check receipt counts have an invalid schema")
    if counts != expected_receipt["counts"]:
        _refuse("chain-check receipt counts disagree with recomputed campaigns or bound table rows")
    receipt["_statuses"] = {item["campaign_id"]: item["status"] == "pass"
                            for item in expected_receipt["campaigns"]}
    return receipt


def _finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _validate_audit_label(row: dict, table_row: dict) -> None:
    pid = row.get("proposal_id")
    if row.get("node") != table_row.get("node"):
        _refuse(f"{pid}: label node differs from the table")
    if row.get("label_kind") != "audit":
        _refuse(f"{pid}: an audited proposal needs label_kind='audit'")
    if "divergent_seeds" in row:
        _refuse(f"{pid}: divergent_seeds is present")
    seeds = row.get("seeds")
    if not isinstance(seeds, list) or tuple(seeds) != LABEL_SEEDS:
        _refuse(f"{pid}: label seeds are not 7001-7005")
    soft = row.get("soft_parameters")
    if not isinstance(soft, dict) or isinstance(soft.get("k_label"), bool) or \
            not isinstance(soft.get("k_label"), int) or soft["k_label"] != 5:
        _refuse(f"{pid}: k_label is not 5")
    if "k_label" in row and (isinstance(row.get("k_label"), bool) or
                             not isinstance(row.get("k_label"), int) or row["k_label"] != 5):
        _refuse(f"{pid}: top-level k_label is not 5")
    if not _finite_number(row.get("delta_label")):
        _refuse(f"{pid}: delta_label is not finite")
    if "delta_evaluation" in row:
        _refuse(f"{pid}: label row carries an evaluation value")


def _validate_audit_evaluation(row: dict, table_row: dict) -> None:
    pid = row.get("proposal_id")
    if row.get("node") != table_row.get("node"):
        _refuse(f"{pid}: evaluation node differs from the table")
    if "divergent_seeds" in row:
        _refuse(f"{pid}: divergent_seeds is present")
    seeds = row.get("seeds")
    if not isinstance(seeds, list) or tuple(seeds) != EVALUATION_SEEDS:
        _refuse(f"{pid}: evaluation seeds are not 7006-7010")
    # Released evaluation rows carry the five-seed list; when k_evaluation is present it must also be exactly 5.
    if "k_evaluation" in row and (isinstance(row.get("k_evaluation"), bool) or
                                  not isinstance(row.get("k_evaluation"), int) or row["k_evaluation"] != 5):
        _refuse(f"{pid}: k_evaluation is not 5")
    if len(seeds) != 5:
        _refuse(f"{pid}: evaluation row does not contain five seeds")
    if not _finite_number(row.get("delta_evaluation")):
        _refuse(f"{pid}: delta_evaluation is not finite")
    if "delta_label" in row:
        _refuse(f"{pid}: evaluation row carries a label value")


def prepare_audit_values(rows: list[dict], labels: list[dict], evaluations: list[dict], *,
                         selected_instances: set[str], mode: str) -> tuple[dict[str, float], dict]:
    """Validate released rows and return Delta_audit per selected audited proposal (A§7.3)."""
    by_pid = {row["proposal_id"]: row for row in rows}
    audited = {pid for pid, row in by_pid.items() if not is_noop(row) and not is_duplicate(row)}
    label_map: dict[str, dict] = {}
    for row in labels:
        if not isinstance(row, dict):
            _refuse("label partition row is not an object")
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or pid in label_map:
            _refuse("label partition has a missing or duplicate proposal_id")
        label_map[pid] = row
        if pid not in by_pid:
            _refuse(f"{pid}: label row is not in the released table")
        table_row = by_pid[pid]
        if is_noop(table_row):
            if row.get("label_kind") != "rule_noop":
                _refuse(f"{pid}: a no-op needs the rule_noop label kind")
        elif is_duplicate(table_row):
            _refuse(f"{pid}: a within-campaign duplicate must not receive a label")
        else:
            _validate_audit_label(row, table_row)
    eval_map: dict[str, dict] = {}
    for row in evaluations:
        if not isinstance(row, dict):
            _refuse("evaluation partition row is not an object")
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or pid in eval_map:
            _refuse("evaluation partition has a missing or duplicate proposal_id")
        eval_map[pid] = row
        if pid not in audited:
            _refuse(f"{pid}: evaluation row is not for an audited table proposal")
        _validate_audit_evaluation(row, by_pid[pid])
    if mode == "partial" and evaluations:
        _refuse("partial mode must not read an evaluation partition")
    values: dict[str, float] = {}
    for pid in sorted(audited):
        table_row = by_pid[pid]
        if table_row["instance"] not in selected_instances:
            continue
        if pid not in label_map:
            _refuse(f"{pid}: selected audited proposal has no released label row")
        label = float(label_map[pid]["delta_label"])
        if mode == "full":
            if pid not in eval_map:
                _refuse(f"{pid}: selected audited proposal has no released evaluation row")
            values[pid] = (label + float(eval_map[pid]["delta_evaluation"])) / 2.0
        elif mode == "partial":
            values[pid] = label
        else:
            _refuse(f"unknown C1 mode {mode}")
    selected_audited = {pid for pid in audited if by_pid[pid]["instance"] in selected_instances}
    coverage = {"expected_labels": len(selected_audited),
                "labels": sum(pid in label_map for pid in selected_audited),
                "label_rows_read": len(labels),
                "expected_evaluations": len(selected_audited) if mode == "full" else 0,
                "evaluations": sum(pid in eval_map for pid in selected_audited) if mode == "full" else 0,
                "evaluation_rows_read": len(evaluations)}
    return values, coverage


def _empty_contribution() -> dict[str, float]:
    return {key: 0.0 for key in CONTRIBUTION_KEYS}


def _wasted_runs(source: str, key: tuple[str, str], records: list[dict], proposals: list[dict]) -> dict:
    by_budget = {row["budget_index"]: row for row in proposals}
    out = {"total": 0, "wasted": 0, "noop": 0, "duplicate": 0, "invalid": 0,
           "invalid_rows": 0, "invalid_zero_run_rows": 0}
    for row in records:
        runs = features.row_worker_runs(row)
        out["total"] += runs
        invalid = row.get("decision") == "skipped" or features.parsed_metric(row) is None
        proposal = by_budget.get(row.get("budget_index"))
        noop = bool(proposal is not None and is_noop(proposal))
        duplicate = bool(proposal is not None and not noop and is_duplicate(proposal))
        if invalid:
            out["invalid_rows"] += 1
            out["invalid_zero_run_rows"] += int(runs == 0)
        if invalid or noop or duplicate:
            out["wasted"] += runs
            out["invalid" if invalid else "noop" if noop else "duplicate"] += runs
    return out


def compute_source(source: str, data: SourceData, deltas: dict[str, float], statuses: dict[str, bool],
                   noise: dict, selected_instances: set[str]) -> tuple[dict[str, dict], dict[str, dict]]:
    """Point contributions per node and per instance; no bootstrap draw is made here."""
    grouped: dict[tuple[str, str], list[dict]] = {}
    for row in data.rows:
        grouped.setdefault((row["instance"], row["memory_mode"]), []).append(row)
    nodes = sorted({row["node"] for row in data.rows} | {key[0].split("__s", 1)[0] for key in data.ledgers})
    node_instances: dict[str, dict[str, dict]] = {node: {} for node in nodes}
    coverage = {node: {
        "instances_total": 0, "instances_audit_population": 0,
        "campaigns_total": 0, "campaigns_audit_population": 0,
        "campaigns_chain_eligible": 0, "campaigns_chain_excluded": 0,
        "campaigns_with_keep": 0, "campaigns_without_keep": 0,
        "proposals_audit_population": 0, "audited_proposals": 0, "noop_proposals": 0,
        "duplicate_proposals": 0,
        "other_decisions": 0, "kept_duplicates": 0, "kept_noops": 0, "proposals_total": 0,
        "runs": {"total": 0, "wasted": 0, "noop": 0, "duplicate": 0, "invalid": 0,
                 "invalid_rows": 0, "invalid_zero_run_rows": 0},
    } for node in nodes}
    for key in sorted(data.ledgers):
        instance, mode = key
        node = instance.split("__s", 1)[0]
        cid = campaign_id(source, instance, mode)
        if cid not in statuses:
            _refuse(f"{cid}: chain-check receipt does not cover this campaign")
        proposals = grouped.get(key, [])
        cov = coverage[node]
        cov["campaigns_total"] += 1
        cov["proposals_total"] += len(proposals)
        if instance not in node_instances[node]:
            node_instances[node][instance] = _empty_contribution()
            cov["instances_total"] += 1
        contrib = node_instances[node][instance]
        runs = _wasted_runs(source, key, data.ledgers[key], proposals)
        for name, value in runs.items():
            cov["runs"][name] += value
        contrib["wr_wasted"] += runs["wasted"]
        contrib["wr_runs"] += runs["total"]
        if instance not in selected_instances:
            continue
        cov["campaigns_audit_population"] += 1
        cov["instances_audit_population"] = len([i for i in node_instances[node] if i in selected_instances])
        cov["campaigns_with_keep" if any(row.get("decision") == "kept" for row in proposals)
            else "campaigns_without_keep"] += 1
        eligible = statuses[cid]
        cov["campaigns_chain_eligible" if eligible else "campaigns_chain_excluded"] += 1
        if eligible:
            contrib["rb_denom"] += 1
        cov["proposals_audit_population"] += len(proposals)
        for row in proposals:
            noop, duplicate = is_noop(row), is_duplicate(row)
            cov["noop_proposals"] += int(noop)
            cov["duplicate_proposals"] += int(duplicate and not noop)
            if row.get("decision") not in {"kept", "discarded"}:
                cov["other_decisions"] += 1
            if row.get("decision") == "kept":
                cov["kept_duplicates"] += int(duplicate)
                cov["kept_noops"] += int(noop)
            if noop or duplicate:
                continue
            pid = row["proposal_id"]
            if pid not in deltas:
                _refuse(f"{pid}: no validated Delta_audit for an audited proposal")
            delta = deltas[pid]
            sigma = float(noise[node]["sigma_node"])
            cov["audited_proposals"] += 1
            contrib["audited"] += 1
            contrib["z_num"] += int(abs(delta) < float(noise[node]["delta_n"]))
            if row.get("decision") == "kept":
                contrib["fk_den"] += 1
                contrib["fk_num"] += int(delta <= 0.0)
                contrib["fk_delta_num"] += int(delta < float(noise[node]["delta_n"]))
                keep_bias = (float(row["delta_hat"]) - delta) / sigma
                contrib["rb_keep_sum"] += keep_bias
                contrib["rb_keep_denom"] += 1
                if eligible:
                    contrib["rb_sum"] += keep_bias
            elif row.get("decision") == "discarded":
                contrib["mk_den"] += 1
                contrib["mk_num"] += int(delta > 0.0)
                contrib["mk_delta_num"] += int(delta >= float(noise[node]["delta_n"]))
    return node_instances, coverage


def _sum_contributions(contributions: dict[str, dict]) -> dict[str, float]:
    return {key: math.fsum(float(item[key]) for item in contributions.values()) for key in CONTRIBUTION_KEYS}


def _interval(num: np.ndarray, den: np.ndarray) -> dict:
    usable = den > 0
    used = int(np.count_nonzero(usable))
    dropped = int(len(den) - used)
    if not used:
        return {"low": None, "high": None, "resamples": int(len(den)), "used": 0, "dropped": dropped,
                "method": "percentile_linear_95"}
    values = num[usable] / den[usable]
    low, high = np.quantile(values, (0.025, 0.975), method=QUANTILE_METHOD)
    return {"low": float(low), "high": float(high), "resamples": int(len(den)), "used": used,
            "dropped": dropped, "method": "percentile_linear_95"}


def _bootstrap(node_instances: dict[str, dict[str, dict]]) -> dict[str, dict[str, np.ndarray]]:
    """The gate's node-stratified instance-cluster draw order, reused for every C1 rate."""
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    draws: dict[str, dict[str, np.ndarray]] = {}
    for node in sorted(node_instances):
        instances = sorted(node_instances[node])
        if not instances:
            _refuse(f"{node}: no instances for the bootstrap")
        array = np.asarray([[node_instances[node][instance][key] for key in CONTRIBUTION_KEYS]
                            for instance in instances], dtype=float)
        idx = rng.integers(0, len(instances), size=(N_RESAMPLES, len(instances)))
        draws[node] = {key: array[:, j][idx].sum(axis=1) for j, key in enumerate(CONTRIBUTION_KEYS)}
    return draws


def _cell(contributions: dict[str, dict], coverage: dict, draws: dict[str, dict[str, np.ndarray]] | None,
          nodes: list[str], noise: dict | None = None) -> dict:
    point = _sum_contributions(contributions)
    pooled_draws = None
    if draws is not None:
        pooled_draws = {key: np.sum([draws[node][key] for node in nodes], axis=0) for key in CONTRIBUTION_KEYS}
    rates = {}
    for name, (num_key, den_key) in RATE_METRICS.items():
        numerator, denominator = point[num_key], point[den_key]
        rates[name] = {"numerator": numerator, "denominator": denominator,
                       "value": numerator / denominator if denominator > 0 else None,
                       "interval": _interval(pooled_draws[num_key], pooled_draws[den_key])
                       if pooled_draws is not None else None}
    out = {"nodes": list(nodes), "coverage": coverage, "rates": rates}
    if noise is not None:
        out["noise"] = {node: {"sigma_node": float(noise[node]["sigma_node"]),
                               "delta_n": float(noise[node]["delta_n"])} for node in nodes}
    return out


def summarize_source(source: str, node_instances: dict[str, dict[str, dict]], coverage: dict,
                     audit_coverage: dict, noise: dict) -> dict:
    draws = _bootstrap(node_instances)
    nodes = sorted(node_instances)
    if not nodes:
        _refuse(f"{source}: no nodes to summarize")
    per_node = {}
    for node in nodes:
        per_node[node] = _cell(node_instances[node], coverage[node], {node: draws[node]}, [node], noise)
        per_node[node]["audit_rows"] = audit_coverage[node]
    primary = [node for node in nodes if node != SENSITIVITY_NODE]
    pooled = {}
    for label, selected in (("primary_seven", primary), ("all_eight", nodes)):
        if not selected:
            _refuse(f"{source}: pooled node set {label} is empty")
        cov = {key: sum(coverage[node][key] for node in selected)
               for key in ("instances_total", "instances_audit_population", "campaigns_total",
                           "campaigns_audit_population", "campaigns_chain_eligible", "campaigns_chain_excluded",
                           "campaigns_with_keep", "campaigns_without_keep",
                           "proposals_audit_population", "proposals_total", "audited_proposals", "noop_proposals",
                           "duplicate_proposals", "other_decisions", "kept_duplicates", "kept_noops")}
        cov["runs"] = {key: sum(coverage[node]["runs"][key] for node in selected)
                       for key in coverage[selected[0]]["runs"]}
        audit_cov = {key: sum(audit_coverage[node][key] for node in selected) for key in audit_coverage[selected[0]]}
        pooled[label] = _cell({node: _sum_contributions(node_instances[node]) for node in selected}, cov,
                              {node: draws[node] for node in selected}, selected)
        pooled[label]["audit_rows"] = audit_cov
    return {"nodes": per_node, "pooled": pooled}


def _partition_dir(binding: Binding, source: str, stage: str) -> Path:
    if binding.release_root is None:
        _refuse("analyze requires release_root")
    path = binding.release_root / source / stage
    # C1 never accepts a raw block or an evidence-audit directory, even after the test release row.
    if any(part in release.RAW_NAMES for part in (*path.parts, *path.resolve().parts)) or \
            release.evidence_root(path) is not None:
        _refuse(f"{source}/{stage}: raw blocks and evidence directories are not C1 inputs")
    release.guard_raw_label_path(path, tier="T0")
    return path


def _load_partitions(binding: Binding, source: str, mode: str,
                     table_proposals_sha256: str) -> tuple[list[dict], list[dict], list[dict], dict[str, dict]]:
    stages = ("traindev",) if mode == "partial" else ("traindev", "test")
    parts: dict[str, dict] = {}
    receipts: dict[str, dict] = {}
    for stage in stages:
        spec = binding.receipts.get(source, {}).get(stage)
        if spec is None:
            _refuse(f"{source}/{stage}: a pinned receipt is required")
        # Refuse raw/evidence paths before even reading receipt metadata.
        part_dir = _partition_dir(binding, source, stage)
        # Check the receipt hash before open_partition reads any partition row.
        _pinned_receipt(spec, source, stage)
        try:
            rows, receipt = release.open_partition(part_dir, expect_source=source, expect_stage=stage,
                                                   receipt_sha256=spec["sha256"])
        except Exception as exc:
            raise C1Refusal(f"{source}/{stage}: receipted partition refused: {exc}") from exc
        inputs = receipt.get("inputs")
        if not isinstance(inputs, dict) or inputs.get("proposals_sha256") != table_proposals_sha256 or \
                not _valid_sha(inputs.get("label_block_sha256")):
            _refuse(f"{source}/{stage}: receipt does not bind the C1 proposal table and label block")
        parts[stage] = rows
        receipts[stage] = receipt
    if receipts["traindev"].get("split_sha256") != receipts.get("test", receipts["traindev"]).get("split_sha256"):
        _refuse(f"{source}: train/dev and test receipts cite different splits")
    if mode == "full" and receipts["traindev"].get("inputs", {}).get("label_block_sha256") != \
            receipts["test"].get("inputs", {}).get("label_block_sha256"):
        _refuse(f"{source}: train/dev and test receipts come from different label blocks")
    return (parts["traindev"]["label_block.traindev.jsonl"],
            parts["test"]["evaluation_block.all.jsonl"] if mode == "full" else [],
            parts["test"]["label_block.test.jsonl"] if mode == "full" else [],
            receipts)


def _noise(binding: Binding, sources: dict[str, SourceData]) -> dict:
    if binding.noise_summary is None:
        _refuse("analyze requires noise_summary")
    if _sha_file(binding.noise_summary) != NOISE_SHA256:
        _refuse("noise summary differs from the signed PRE-DELTA source")
    try:
        noise = dataset.noise_table(binding.noise_summary)
    except Exception as exc:
        raise C1Refusal(f"noise summary refused: {exc}") from exc
    for source in SOURCES:
        nodes = {row["node"] for row in sources[source].rows}
        ledger_nodes = {key[0].split("__s", 1)[0] for key in sources[source].ledgers}
        if nodes != set(T0_NODES) or ledger_nodes != set(T0_NODES):
            _refuse(f"{source}: C1 table/ledger node set differs from the eight T0 nodes")
        for row in sources[source].rows:
            expected = noise.get(row["node"], {}).get("sigma_node")
            if not _finite_number(expected) or expected <= 0 or float(row["sigma_node"]) != float(expected):
                _refuse(f"{source}:{row['proposal_id']}: sigma_node differs from the pinned noise source")
    return noise


def _assignment(receipt: dict) -> dict:
    try:
        sha = receipt["split_sha256"]
        return p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(sha)))
    except Exception as exc:
        raise C1Refusal(f"receipt split assignment refused: {exc}") from exc


def _release_row_presence(plan: str, row_id: str) -> int:
    """Count row-id candidates even on malformed table lines, outside comments/fences/HTML.

    The state-machine order matches ``release.author_rows``: raw fence/HTML
    markers are handled before per-line HTML-comment removal.  The scan is
    deliberately conservative and covers the whole PLAN, so a malformed row
    that the canonical parser skips still blocks partial mode.
    """
    fenced = None
    html = None
    comment = False
    count = 0
    for raw in plan.splitlines():
        if html:
            if re.search(r"</" + re.escape(html) + r"\s*>", raw, re.I):
                html = None
            continue
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", raw)
        if fenced:
            if re.match(r"^ {0,3}" + re.escape(fenced[0]) + r"{" + str(len(fenced)) + r",}\s*$", raw):
                fenced = None
            continue
        if marker:
            fenced = marker.group(1)
            continue
        line, rest = "", raw
        while rest:
            if comment:
                pos = rest.find("-->")
                if pos < 0:
                    rest = ""
                    break
                rest = rest[pos + 3:]
                comment = False
                continue
            pos = rest.find("<!--")
            if pos < 0:
                line += rest
                break
            line += rest[:pos]
            rest = rest[pos + 4:]
            comment = True
        if not line.strip() or line.expandtabs(4).startswith("    "):
            continue
        tag = re.match(r"^ {0,3}<([A-Za-z][\w-]*)\b[^>]*>", line)
        if tag:
            if not re.search(r"</" + re.escape(tag.group(1)) + r"\s*>", line, re.I):
                html = tag.group(1)
            continue
        if "|" not in line:
            continue
        body = line.lstrip()
        if body.startswith("|"):
            body = body[1:]
        first_cell = body.split("|", 1)[0]
        if first_cell.strip().strip("*` ") == row_id:
            count += 1
    return count


def _t0_test_release_state(root: Path | None = None) -> str:
    """Return ``absent`` or ``released``; every present-but-invalid authority condition is a refusal.

    ``release.test_released`` deliberately collapses all ReleaseStops to False, which is not safe for the partial C1
    path. Here a table row must be provably absent before partial mode is considered; a malformed, non-unique,
    unpublished, dirty or otherwise invalid row preserves the STOP.
    """
    try:
        plan = release._committed("docs/r1/PLAN.md", root).decode("utf-8")
    except Exception as exc:
        raise C1Refusal(f"T0 test-release authority cannot be validated: {exc}") from exc
    row_id = release.ROWS[("T0", "test")]
    # Two independent views are required. The conservative scan sees malformed candidate lines that the
    # canonical parser skips; the canonical parser then proves the one candidate is a fully valid release row.
    presence = _release_row_presence(plan, row_id)
    try:
        candidates = [decision for key, decision in release.author_rows(plan) if key == row_id]
    except Exception as exc:
        raise C1Refusal(f"{row_id}: present-but-malformed test-release row") from exc
    if presence == 0:
        if candidates:
            _refuse(f"{row_id}: canonical/presence mismatch for a present test-release row")
        return "absent"
    if presence != 1 or len(candidates) != 1:
        _refuse(f"{row_id}: present-but-invalid malformed or non-unique test-release row")
    try:
        row = release.release_row("T0", "test", root=root)
    except Exception as exc:
        raise C1Refusal(f"{row_id}: present-but-invalid test-release row: {exc}") from exc
    if not isinstance(row, dict) or row.get("row_id") != row_id:
        _refuse(f"{row_id}: present-but-invalid test-release row result")
    return "released"


def run_analysis(binding: Binding, mode: str, *, assembly_fallback: str | None = None) -> dict:
    if mode not in {"full", "partial"}:
        _refuse("mode must be full or partial")
    if mode == "partial":
        if not isinstance(assembly_fallback, str) or not assembly_fallback.strip():
            _refuse("partial mode requires an explicit submission-assembly fallback context")
    elif assembly_fallback is not None:
        _refuse("assembly_fallback is valid only for partial mode")
    release_state = _t0_test_release_state(binding.paper_root)
    if mode == "full" and release_state != "released":
        _refuse("full mode requires the T0 test-release row")
    if mode == "partial" and release_state != "absent":
        _refuse("partial mode is refused once the T0 test-release row exists")
    sources = {source: load_source(binding, source) for source in SOURCES}
    chain = _load_chain_receipt(binding, sources)
    noise = _noise(binding, sources)
    output = {
        "schema": SCHEMA,
        "descriptive": True,
        "mode": mode,
        "partial": mode == "partial",
        "release_state": release_state,
        "assembly_fallback": assembly_fallback if mode == "partial" else None,
        "code_sha256": _code_sha256(),
        "amendment_sha256": AMENDMENT_SHA256,
        "chain_check_sha256": binding.chain_check["sha256"] if binding.chain_check else None,
        "bootstrap": {"generator": "numpy.random.Generator(PCG64)", "seed": BOOTSTRAP_SEED,
                      "resamples": N_RESAMPLES, "quantile_method": QUANTILE_METHOD,
                      "levels": [0.025, 0.975], "zero_denominator": "drop for that rate and count"},
        "audit": {"label_seeds": list(LABEL_SEEDS),
                  "evaluation_seeds": list(EVALUATION_SEEDS) if mode == "full" else None,
                  "rate_instances": "all" if mode == "full" else "train and dev only",
                  "wasted_run_instances": "all"},
        "input_bindings": {"binding_sha256": binding.sha256, "noise_summary_sha256": NOISE_SHA256,
                           **{source: sources[source].bindings for source in SOURCES}},
        "sources": {},
    }
    for source in SOURCES:
        data = sources[source]
        traindev_labels, evaluations, test_labels, receipts = _load_partitions(
            binding, source, mode, data.bindings["table_proposals_sha256"])
        assign = _assignment(receipts["traindev"])
        all_instances = {row["instance"] for row in data.rows} | {key[0] for key in data.ledgers}
        if any(instance not in assign for instance in all_instances):
            _refuse(f"{source}: a campaign instance is outside the receipt's P3 split")
        selected = all_instances if mode == "full" else {
            instance for instance in all_instances if assign[instance]["split"] in {"train", "dev"}
        }
        labels = traindev_labels + test_labels
        deltas, audit_cov = prepare_audit_values(data.rows, labels, evaluations,
                                                 selected_instances=selected, mode=mode)
        # Coverage is per node, not only the source total.
        by_node = {node: {key: 0 for key in audit_cov} for node in T0_NODES}
        node_of_pid = {row["proposal_id"]: row["node"] for row in data.rows}
        for pid in deltas:
            node = node_of_pid[pid]
            by_node[node]["expected_labels"] += 1
            by_node[node]["labels"] += 1
            by_node[node]["expected_evaluations"] += int(mode == "full")
            by_node[node]["evaluations"] += int(mode == "full")
        for row in labels:
            if row.get("node") in by_node:
                by_node[row["node"]]["label_rows_read"] += 1
        for row in evaluations:
            if row.get("node") in by_node:
                by_node[row["node"]]["evaluation_rows_read"] += 1
        node_instances, coverage = compute_source(source, data, deltas, chain["_statuses"], noise, selected)
        output["sources"][source] = summarize_source(source, node_instances, coverage, by_node, noise)
        output["sources"][source]["instances"] = {"total": len(all_instances), "audit_population": len(selected),
                                                  "wasted_run_population": len(all_instances)}
        read_stages = ("traindev",) if mode == "partial" else ("traindev", "test")
        output["sources"][source]["receipt_bindings"] = {
            stage: {"sha256": binding.receipts[source][stage]["sha256"],
                    "outputs": dict(receipts[stage].get("outputs") or {})}
            for stage in read_stages
        }
    chain_status_counts = {"campaigns": len(chain["campaigns"]),
                           "passed": sum(item["status"] == "pass" for item in chain["campaigns"]),
                           "failed": sum(item["status"] == "fail" for item in chain["campaigns"])}
    output["chain_check"] = {"pass": chain["pass"], "counts": chain_status_counts,
                             "binding_sha256": chain["input_bindings"]["binding_sha256"],
                             "left_out_campaigns": [item["campaign_id"] for item in chain["campaigns"]
                                                    if item["status"] == "fail"]}
    return output


def _write_outputs(out_dir: Path | str, filename: str, obj: dict) -> dict[str, str]:
    out_dir = Path(out_dir)
    if out_dir.exists():
        _refuse(f"output directory already exists: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=False)
    path = out_dir / filename
    data = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    path.write_bytes(data)
    digest = _sha(data)
    (out_dir / "SHA256SUMS").write_text(f"{digest}  {filename}\n", encoding="utf-8")
    return {"output": str(path), "sha256": digest}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    chain = sub.add_parser("chain-check", help="label-free campaign chain check; writes chain_check.json and SHA256SUMS")
    chain.add_argument("--binding", required=True, type=Path)
    chain.add_argument("--out-dir", required=True, type=Path)
    analyze = sub.add_parser("analyze", help="bound full or partial C1 analysis after the release guard")
    analyze.add_argument("--binding", required=True, type=Path)
    analyze.add_argument("--mode", required=True, choices=("full", "partial"))
    analyze.add_argument("--assembly-fallback", default=None,
                         help="required for partial mode: explicit submission-assembly fallback context")
    analyze.add_argument("--out-dir", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        binding = load_binding(args.binding)
        if args.command == "chain-check":
            sources = {source: load_source(binding, source) for source in SOURCES}
            receipt = build_chain_receipt(binding, sources)
            written = _write_outputs(args.out_dir, "chain_check.json", receipt)
            print(json.dumps({"schema": CHAIN_SCHEMA, "pass": receipt["pass"], **written}, sort_keys=True))
            return 0 if receipt["pass"] else 2
        result = run_analysis(binding, args.mode, assembly_fallback=args.assembly_fallback)
        written = _write_outputs(args.out_dir, "c1_rates.json", result)
        print(json.dumps({"schema": SCHEMA, "mode": args.mode, **written}, sort_keys=True))
        return 0
    except C1Refusal as exc:
        print(f"C1 REFUSAL: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
