"""Grouped T0 development-roster, leakage and action-support audit (local/20261216-01).

Engineering and development metadata only. The collector applies the P3 train/dev
allowlist BEFORE decoding mixed proposal-table rows, opens labels only through
``release.traindev_labels``, and never opens test, evaluation, gate, C1,
predict-only or T1 material. It writes counts, hashes, root grouping, folds,
overlap metadata and verdict lines; it never fits a model or scores a forecast.

Data live on deepthought. Local cannot reach them, so this module and its
synthetic-fixture tests are handed to Compute in the report. The CLI takes the
exact table/release roots and pinned receipt/preflight SHA-256 values.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from r1.c3 import analysis_guard, arms_freeze, features, p3_split, release
from r1.c3.train import sft_data

SCHEMA = "paperb_grouped_dev_audit/v1"
T0_NODES = p3_split.T0_NODES
T0_SET = set(T0_NODES)
SPLIT_FILE_SHA256 = p3_split.P3_SPLIT_SHA256
FOLD_RULE = "per task, order eligible roots by sha256('paperb_grouped_fold/v1:' + root_id); fold = index % 3"
FOLD_COUNT = 3

# Underlying dataset and its alternate names/family; OpenML IDs come from the published node metadata.
DATASETS = {
    "digits_mlp": {"family": "sklearn_digits", "dataset": "sklearn.datasets.load_digits",
                   "also_known_as": ["digits"]},
    "tabular_mlp": {"family": "sklearn_tabular", "dataset": "sklearn.datasets.make_classification",
                    "also_known_as": ["synthetic_tabular"]},
    "openml_breast_w": {"family": "openml", "dataset": "openml:15 breast-w",
                        "openml_dataset_id": 15, "also_known_as": ["breast-w", "breast_cancer"]},
    "openml_climate": {"family": "openml", "dataset": "openml:1467 climate-model-simulation-crashes",
                       "openml_dataset_id": 1467, "also_known_as": ["climate-model-simulation-crashes"]},
    "openml_credit_approval": {"family": "openml", "dataset": "openml:29 credit-approval",
                               "openml_dataset_id": 29, "also_known_as": ["credit-approval", "credit_a"]},
    "openml_ionosphere": {"family": "openml", "dataset": "openml:59 ionosphere",
                          "openml_dataset_id": 59, "also_known_as": ["ionosphere"]},
    "openml_sonar": {"family": "openml", "dataset": "openml:40 sonar",
                     "openml_dataset_id": 40, "also_known_as": ["sonar"]},
    "openml_wdbc": {"family": "openml", "dataset": "openml:1510 wdbc",
                    "openml_dataset_id": 1510, "also_known_as": ["wdbc", "breast-w-diagnostic"]},
}
SHARED_OPENML_FAMILY = ["openml_breast_w", "openml_climate", "openml_credit_approval",
                        "openml_ionosphere", "openml_sonar", "openml_wdbc"]
PRIMARY_SEVEN = ["digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
                 "openml_ionosphere", "openml_sonar", "tabular_mlp"]

# Published provenance of existing models/constants (stages that consume roots).
# ``old_trackp_split`` selects roots by the pre-signature salt split on sweep 1.
MODEL_PROVENANCE = [
    {"model": "sweep1_kev", "description": "Sweep-1 Kev phase-1 models (kev-0.8b/kev-4b)",
     "stages": [
         {"stage": "sft", "sources": ["sweep1"], "p3_splits": ["train"]},
         {"stage": "normalization", "used": False, "note": "no learned normalization in Track P prompt/SFT"},
         {"stage": "early_stopping", "sources": ["sweep1"], "p3_splits": ["dev"]},
         {"stage": "calibration", "sources": ["sweep1"], "p3_splits": ["dev"]},
         {"stage": "threshold_fitting", "used": False, "note": "no threshold fitted for Kev"},
         {"stage": "selection", "sources": ["sweep1"], "p3_splits": ["dev"]},
     ]},
    {"model": "pooled_a5_kev4b", "description": "Pooled A5 Kev-4B (P4 phase 2; T0 overlap shown, g5 T1 separate)",
     "t1_g5_note": "g5 (T1) train/dev also entered the pooled fit; T1 material is outside this T0 audit and was not opened",
     "stages": [
         {"stage": "sft", "sources": ["sweep1", "sweep2", "g5"], "p3_splits": ["train"]},
         {"stage": "normalization", "used": False, "note": "no learned normalization in Track P prompt/SFT"},
         {"stage": "early_stopping", "sources": ["sweep1", "sweep2", "g5"], "p3_splits": ["dev"]},
         {"stage": "calibration", "sources": ["sweep1", "sweep2", "g5"], "p3_splits": ["dev"]},
         {"stage": "threshold_fitting", "used": False, "note": "no threshold fitted for Kev"},
         {"stage": "selection", "sources": ["sweep1", "sweep2", "g5"], "p3_splits": ["dev"]},
     ]},
    {"model": "a3_lightgbm", "description": "A3 LightGBM; selected sweep2_only model, pooled candidate also fitted",
     "t1_g5_note": "g5 (T1) train/dev also entered the fits; T1 material is outside this T0 audit and was not opened",
     "stages": [
         {"stage": "sft", "sources": ["sweep2", "g5"], "p3_splits": ["train"],
          "note": "final selected sweep2_only model"},
         {"stage": "preselect_pooled_candidate_fit", "sources": ["sweep1", "sweep2", "g5"],
          "p3_splits": ["train"], "note": "pooled candidate fitted before PRE-SELECT on dev"},
         {"stage": "normalization", "used": False, "note": "fixed feature matrix; no learned normalization"},
         {"stage": "early_stopping", "used": False, "note": "fixed 80 rounds"},
         {"stage": "calibration", "sources": ["sweep2", "g5"], "p3_splits": ["dev"]},
         {"stage": "threshold_fitting", "used": False, "note": "no threshold fitted for LightGBM"},
         {"stage": "selection", "sources": ["sweep2", "g5"], "p3_splits": ["dev"]},
     ]},
    {"model": "g2_constants_a2_ladder", "description": "D.3 gap-G2 A2 rule constants and LADDER eta",
     "stages": [
         {"stage": "sft", "used": False, "note": "constants fit, no training"},
         {"stage": "normalization", "used": False},
         {"stage": "early_stopping", "used": False},
         {"stage": "calibration", "used": False},
         {"stage": "threshold_fitting", "sources": ["sweep2"], "p3_splits": ["dev"],
          "note": "LADDER grid over c in -3..+3 and A1/A2 soft-label means on dev"},
         {"stage": "selection", "sources": ["sweep2"], "p3_splits": ["dev"]},
     ]},
    {"model": "trackp_sft_v1", "description": "Pre-signature Track P SFT engineering uses (old salt split; disclosed leak)",
     "stages": [
         {"stage": "sft", "sources": ["sweep1"], "old_trackp_split": ["train"],
          "disclosure": "Track P SFT on trackp_sft/v1 used sweep-1 labels including P3-test instances (disclosed)"},
         {"stage": "normalization", "used": False},
         {"stage": "early_stopping", "sources": ["sweep1"], "old_trackp_split": ["val"],
          "disclosure": "old trackp_sft/v1 val roots include P3-test instances"},
         {"stage": "calibration", "sources": ["sweep1"], "old_trackp_split": ["val"],
          "disclosure": "old trackp_sft/v1 val roots include P3-test instances"},
         {"stage": "threshold_fitting", "used": False},
         {"stage": "selection", "sources": ["sweep1"], "old_trackp_split": ["val"],
          "disclosure": "old trackp_sft/v1 val roots include P3-test instances"},
     ]},
]

SKIP_DECISIONS = {"skipped", "not_run_inert", "not_run_duplicate", "not_run_refused"}
KEEP_DECISIONS = {"kept", "keep"}
DISCARD_DECISIONS = {"discarded", "discard"}
DIVERGENT_DECISIONS = {"discarded_divergent"}
LABEL_KINDS_MEASURED = {"audit", "divergent", "rule_noop", "inert"}

_INSTANCE_RE = re.compile(rb'"instance"\s*:\s*"([^"\\]+)"')


class GroupedAuditError(ValueError):
    """A refusal: bad input path, malformed allowed row, leaked field, or failed reader check."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def checkout_commit() -> str:
    return subprocess.check_output(["git", "-C", str(Path(__file__).resolve().parents[2]),
                                    "rev-parse", "--verify", "HEAD"]).decode().strip()


def _instance_hint(raw: bytes) -> str:
    found = _INSTANCE_RE.findall(raw)
    if len(found) != 1:
        raise GroupedAuditError("a table line must carry exactly one instance id before decoding")
    return found[0].decode("utf-8")


def load_split():  # pragma: no cover - thin wrapper around the pinned split
    split = p3_split.load(p3_split.DEFAULT_PATH)
    return split, p3_split.assignment(split)


def _t0_allowed(assign: dict) -> set[str]:
    return {inst for inst, meta in assign.items()
            if meta["tier"] == "T0" and meta["split"] in ("train", "dev")}


def read_table_train_dev(table_dir: Path, source: str, assign: dict) -> tuple[list[dict], dict]:
    """Rows of the P3 train/dev allowlist only; disallowed lines are never JSON-decoded."""
    table_dir = Path(table_dir)
    proposals = table_dir / "proposals.jsonl"
    build_meta = table_dir / "build.json"
    refuse_input_path(table_dir, proposals)
    if not proposals.is_file():
        raise GroupedAuditError(f"{proposals}: missing mixed proposal table")
    if not build_meta.is_file():
        raise GroupedAuditError(f"{build_meta}: missing table build metadata")
    try:
        analysis_guard.guard_table(table_dir, proposals)
    except Exception as exc:
        raise GroupedAuditError(f"{source}: table provenance guard refused ({exc})") from exc
    allowed = _t0_allowed(assign)
    rows = []
    skipped_lines = 0
    with proposals.open("rb") as fh:
        for raw in fh:
            if not raw.strip():
                continue
            inst = _instance_hint(raw)
            if inst not in allowed:
                skipped_lines += 1
                continue
            try:
                row = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                raise GroupedAuditError(f"{source}: malformed allowed table row for {inst}") from exc
            meta = assign.get(inst)
            if meta is None:
                raise GroupedAuditError(f"{source}: allowed instance {inst} is not in the split")
            if row.get("instance") != inst or row.get("node") != meta["node"] or meta["split"] not in ("train", "dev"):
                raise GroupedAuditError(f"{source}: allowed row {row.get('proposal_id')} does not match its split entry")
            try:
                arms_freeze.check_table_rows([row])
            except arms_freeze.ArmsFreezeError as exc:
                raise GroupedAuditError(str(exc)) from exc
            if not isinstance(row.get("features"), dict):
                raise GroupedAuditError(f"{source}: allowed row {row.get('proposal_id')} lacks features")
            rows.append(row)
    if not rows:
        raise GroupedAuditError(f"{source}: no P3 train/dev table rows")
    meta = {
        "source": source,
        "table_dir": str(table_dir),
        "proposals_path": str(proposals),
        "proposals_sha256": sha256_file(proposals),
        "build_json_path": str(build_meta),
        "build_json_sha256": sha256_file(build_meta),
        "allowed_instance_count": len(allowed),
        "rows": len(rows),
    }
    del skipped_lines  # never emit a count of disallowed (test/outside-allowlist) rows
    return rows, meta


def read_labels_train_dev(release_root: Path, source: str, receipt_sha256: str, assign: dict) -> tuple[list[dict], dict]:
    release_root = Path(release_root)
    refuse_input_path(release_root, release_root / source / "traindev")
    if not re.fullmatch(r"[0-9a-f]{64}", str(receipt_sha256 or "")):
        raise GroupedAuditError(f"{source}: receipt sha256 must be a full pinned hex digest")
    try:
        labels, receipt = release.traindev_labels(release_root, source, receipt_sha256=receipt_sha256)
    except Exception as exc:  # fail closed on any reader/receipt refusal
        raise GroupedAuditError(f"{source}: approved traindev label reader refused ({exc})") from exc
    if receipt.get("stage") != "traindev" or receipt.get("source") != source:
        raise GroupedAuditError(f"{source}: label reader returned a non-traindev receipt")
    if (receipt.get("counts") or {}).get("evaluation_rows") != 0:
        raise GroupedAuditError(f"{source}: traindev receipt reports evaluation rows")
    try:
        arms_freeze.check_label_rows(labels, assign)
    except arms_freeze.ArmsFreezeError as exc:
        raise GroupedAuditError(str(exc)) from exc
    allowed = _t0_allowed(assign)
    for lab in labels:
        parts = str(lab.get("proposal_id", "")).split(":")
        if len(parts) != 3 or parts[1] not in allowed:
            raise GroupedAuditError(f"{source}: label row {lab.get('proposal_id')} is outside the T0 train/dev allowlist")
        meta = assign[parts[1]]
        if lab.get("node") != meta["node"]:
            raise GroupedAuditError(f"{source}: label row node differs from its split entry")
    label_dir = release_root / source / "traindev"
    label_block = label_dir / "label_block.traindev.jsonl"
    meta = {
        "source": source,
        "release_root": str(release_root),
        "receipt_path": str(label_dir / "RECEIPT.json"),
        "receipt_sha256": sha256_file(label_dir / "RECEIPT.json"),
        "label_block_path": str(label_block),
        "label_block_sha256": sha256_file(label_block),
        "label_rows": len(labels),
        "evaluation_rows": int((receipt.get("counts") or {}).get("evaluation_rows", 0)),
    }
    return labels, meta


def refuse_input_path(*paths) -> None:
    """Name-level refusal for raw/test/evaluation inputs before anything is opened."""
    try:
        arms_freeze.refuse_input_path(*paths)
    except arms_freeze.ArmsFreezeError as exc:
        raise GroupedAuditError(str(exc)) from exc
    for p in paths:
        if p is None:
            continue
        q = Path(p)
        names = {q.name.casefold(), q.resolve().name.casefold()}
        if names & {"label_block.test.jsonl", "evaluation_block.all.jsonl", "evaluation_block.jsonl",
                    "predictions.json", "a5-predict-only", "r1_sealed"}:
            raise GroupedAuditError(f"{q}: forbidden test/evaluation/predict-only path")
        if any(part.casefold() in {"test", "evaluation", "r1_sealed", "a5-predict-only"} for part in q.parts):
            raise GroupedAuditError(f"{q}: path traverses a forbidden test/evaluation/predict-only directory")


def _is_noop(row: dict) -> bool:
    if "noop" in row:
        return bool(row["noop"])
    return bool((row.get("features") or {}).get("active_equals_incumbent"))


def _is_duplicate(row: dict) -> bool:
    if "duplicate" in row:
        return bool(row["duplicate"])
    return bool(not _is_noop(row) and (row.get("features") or {}).get("active_seen_before"))


def _action_of(row: dict) -> str:
    if row.get("rule_skip") or _is_noop(row) or _is_duplicate(row):
        return "skip"
    dec = row.get("decision")
    if dec in KEEP_DECISIONS:
        return "run_keep"
    if dec in DISCARD_DECISIONS:
        return "run_discard"
    if dec in DIVERGENT_DECISIONS:
        return "run_divergent"
    if dec in SKIP_DECISIONS:
        return "skip"
    return f"other:{dec}"


def _finite(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _campaign_key(source: str, memory_mode) -> str:
    return f"{source}|{memory_mode}"


def _new_action_bucket() -> dict:
    return {"total": 0, "label_rows": 0, "measured_known": 0, "measured_unknown": 0}


def build_audit(sources: list[tuple[str, list[dict], dict, list[dict], dict]], assign: dict,
                split_sha256: str = SPLIT_FILE_SHA256) -> dict:
    """Pure audit over already-read allowed rows/labels.

    ``sources`` entries: (source, table_rows, table_meta, label_rows, label_meta).
    """
    if split_sha256 != SPLIT_FILE_SHA256:
        raise GroupedAuditError("the collector must use the pinned P3 split file b5967dd7...")
    by_root: dict[str, dict] = {}
    by_pid_label: dict[str, dict] = {}
    for source, rows, tmeta, labels, lmeta in sources:
        for lab in labels:
            pid = lab["proposal_id"]
            if pid in by_pid_label:
                raise GroupedAuditError(f"duplicate label row {pid}")
            by_pid_label[pid] = lab
        for row in rows:
            inst = row["instance"]
            meta = assign[inst]
            if meta["split"] not in ("train", "dev"):
                raise GroupedAuditError(f"{inst}: test instance in the allowed builder input")
            root = by_root.setdefault(inst, {
                "root_id": inst, "task": meta["node"], "p3_split": meta["split"],
                "seed": int(inst.rsplit("__s", 1)[1]),
                "campaigns": {}, "actions": defaultdict(_new_action_bucket),
                "observed_decisions": Counter(), "label_kinds": Counter(),
                "seed_sets": set(), "descendant_groups": defaultdict(lambda: {"sources": set(), "memory_modes": set(),
                                                                             "proposal_ids": set()}),
            })
            camp_key = _campaign_key(source, row.get("memory_mode"))
            camp = root["campaigns"].setdefault(camp_key, {
                "source": source, "memory_mode": row.get("memory_mode"),
                "edit_count": 0, "proposal_ids": [], "min_budget_index": None,
                "pre_action_current_best_before": None,
                "first_incumbent_hash": None, "first_candidate_hash": None,
            })
            if camp["min_budget_index"] is None or int(row.get("budget_index", 0)) < camp["min_budget_index"]:
                camp["min_budget_index"] = int(row.get("budget_index", 0))
                camp["pre_action_current_best_before"] = row.get("current_best_before")
            if camp["first_incumbent_hash"] is None:
                camp["first_incumbent_hash"] = row.get("incumbent_hash")
                camp["first_candidate_hash"] = row.get("candidate_hash")
            camp["edit_count"] += 1
            camp["proposal_ids"].append(row["proposal_id"])
            action = _action_of(row)
            root["actions"][action]["total"] += 1
            root["observed_decisions"][str(row.get("decision"))] += 1
            lab = by_pid_label.get(row["proposal_id"])
            kind = lab.get("label_kind") if lab else None
            if lab is not None:
                root["actions"][action]["label_rows"] += 1
                root["label_kinds"][str(kind)] += 1
            if kind and kind in LABEL_KINDS_MEASURED:
                root["actions"][action]["measured_known"] += 1
            elif action == "skip" and (_is_noop(row) or _finite(row.get("known_metric"))):
                root["actions"][action]["measured_known"] += 1
            else:
                root["actions"][action]["measured_unknown"] += 1
            if lab and isinstance(lab.get("seeds"), list) and lab["seeds"]:
                root["seed_sets"].add(tuple(lab["seeds"]))
            key = (row.get("incumbent_hash"), row.get("candidate_hash"))
            grp = root["descendant_groups"][key]
            grp["sources"].add(source)
            grp["memory_modes"].add(str(row.get("memory_mode")))
            grp["proposal_ids"].add(row["proposal_id"])
    roots = []
    # fold assignment: per task over eligible roots
    by_task = defaultdict(list)
    for root_id in sorted(by_root):
        by_task[by_root[root_id]["task"]].append(root_id)
    for root_id in sorted(by_root):
        root = by_root[root_id]
        task_roots = by_task[root["task"]]
        order = sorted(task_roots, key=lambda r: hashlib.sha256(
            ("paperb_grouped_fold/v1:" + r).encode()).hexdigest())
        root["fold"] = order.index(root_id) % FOLD_COUNT
    for root_id in sorted(by_root):
        root = by_root[root_id]
        task = root["task"]
        campaigns = []
        linked = []
        for key in sorted(root["campaigns"], key=lambda k: str(k)):
            c = root["campaigns"][key]
            campaigns.append({
                "campaign_key": key, "source": c["source"], "memory_mode": c["memory_mode"],
                "edit_count": c["edit_count"], "proposal_ids_count": len(c["proposal_ids"]),
                "pre_action_performance": c["pre_action_current_best_before"],
                "pre_action_performance_field": "current_best_before at the lowest budget index",
                "first_incumbent_hash": c["first_incumbent_hash"],
                "first_candidate_hash": c["first_candidate_hash"],
                "start_config_identifier": c["first_incumbent_hash"],
                "parent_run": None, "checkpoint_hashes": None, "optimizer_hashes": None,
                "proposer": {"sweep1": "qwen2.5-coder:7b (legacy; cache_prompt default, not seed-replayable)",
                             "sweep2": "gemma4_31b thinking off"}.get(c["source"], "unknown"),
                "proposer_seed_namespace": {
                    "sweep1": "legacy llama.cpp request seed; not seed-replayable (R1-SWEEP1-CACHE-DISCLOSURE)",
                    "sweep2": "D26 manager_seed(instance_id, budget_index, repetition, revision_attempt)",
                }.get(c["source"], "unknown"),
                "audit_seed_namespace": "T0 K=10: label 7001-7005, evaluation 7006-7010",
                "not_applicable_note": "T0 CPU sweeps have no parent run/checkpoint/optimizer; hashes are null",
            })
        for (inc, cand), grp in sorted(root["descendant_groups"].items(), key=lambda kv: str(kv[0])):
            linked.append({
                "incumbent_hash": inc, "candidate_hash": cand,
                "sources": sorted(grp["sources"]),
                "memory_modes": sorted(grp["memory_modes"]),
                "proposal_count": len(grp["proposal_ids"]),
            })
        root_out = {
            "root_id": root_id,
            "task": task,
            "underlying_dataset": DATASETS.get(task, {"family": "unknown", "dataset": task}),
            "p3_split": root["p3_split"],
            "fold": root["fold"],
            "instance_seed": root["seed"],
            "split_seed": root["seed"],
            "training_seed": root["seed"],
            "proposer_and_audit_seed_namespaces": {
                "sweep1": "legacy llama.cpp sequence seeds; T0 audit 7001-7010 (K=10)",
                "sweep2": "D26 proposer stream; T0 audit 7001-7010 (K=10)",
            },
            "audit_label_seed_sets_observed": [list(s) for s in sorted(root["seed_sets"])],
            "campaigns": campaigns,
            "descendants": {
                "linked_edit_groups": linked,
                "linked_group_count": len(linked),
                "linked_group_sha256": sha256_bytes(json.dumps(linked, sort_keys=True, separators=(",", ":")).encode()),
            },
            "action_support": {k: dict(root["actions"][k]) for k in sorted(root["actions"])},
            "observed_decisions": {k: root["observed_decisions"][k] for k in sorted(root["observed_decisions"])},
            "label_kinds": {k: root["label_kinds"][k] for k in sorted(root["label_kinds"])},
        }
        roots.append(root_out)
    folds = []
    for fold in range(FOLD_COUNT):
        members = [r for r in roots if r["fold"] == fold]
        folds.append({
            "fold": fold,
            "roots": [r["root_id"] for r in members],
            "root_count": len(members),
            "by_task": dict(sorted(Counter(r["task"] for r in members).items())),
            "p3_split_counts": dict(sorted(Counter(r["p3_split"] for r in members).items())),
        })
    task_summary = {}
    for task in sorted({r["task"] for r in roots}):
        tr = [r for r in roots if r["task"] == task]
        total_actions = defaultdict(_new_action_bucket)
        decisions = Counter()
        label_kinds = Counter()
        for r in tr:
            for a, b in r["action_support"].items():
                for k, v in b.items():
                    total_actions[a][k] += v
            decisions.update(r["observed_decisions"])
            label_kinds.update(r["label_kinds"])
        task_summary[task] = {
            "independent_roots": len(tr),
            "roots_by_p3_split": dict(sorted(Counter(r["p3_split"] for r in tr).items())),
            "roots_by_fold": {str(f): sum(1 for r in tr if r["fold"] == f) for f in range(FOLD_COUNT)},
            "edits": sum(c["edit_count"] for r in tr for c in r["campaigns"]),
            "action_support": {k: dict(v) for k, v in sorted(total_actions.items())},
            "observed_decisions": dict(sorted(decisions.items())),
            "label_kinds": dict(sorted(label_kinds.items())),
            "frozen_out_of_fold_forecasts": {"sweep1_kev": 0, "pooled_a5_kev4b": 0, "a3_lightgbm": 0,
                                             "m1_models": 0},
        }
    overall_actions = defaultdict(_new_action_bucket)
    for t in task_summary.values():
        for a, b in t["action_support"].items():
            for k, v in b.items():
                overall_actions[a][k] += v
    counts = {
        "schema": SCHEMA,
        "independent_roots": len(roots),
        "roots_by_p3_split": dict(sorted(Counter(r["p3_split"] for r in roots).items())),
        "roots_by_fold": {str(f): sum(1 for r in roots if r["fold"] == f) for f in range(FOLD_COUNT)},
        "tasks": task_summary,
        "overall_action_support": {k: dict(v) for k, v in sorted(overall_actions.items())},
        "frozen_out_of_fold_forecasts": {
            "available_for_planned_folds": {"sweep1_kev": 0, "pooled_a5_kev4b": 0, "a3_lightgbm": 0,
                                            "m1_models": 0},
            "note": ("Existing frozen models were fitted/selected on P3 train/dev and overlap every planned "
                     "validation fold; no grouped-fold out-of-fold forecast exists. Gate/predict-only prediction "
                     "files were not opened. Refit candidates inside each fold before §4F ranking."),
        },
        "reader": {
            "allowlist_before_row_decode": True,
            "labels_via": "release.traindev_labels receipt-checked traindev partition",
            "forbidden_inputs_opened": [],
            "t1_material_opened": False,
            "test_evaluation_gate_c1_predict_only_opened": False,
            "split_file_sha256": split_sha256,
        },
        "input_hashes": [{"source": s, "table": t, "labels": l} for s, _, t, _, l in sources],
    }
    return {"schema": SCHEMA, "split_sha256": split_sha256, "roots": roots, "folds": folds,
            "counts": counts, "by_pid_label": by_pid_label}


def _old_trackp_split() -> dict[str, str]:
    cfg = dict(sft_data.DEFAULT_SPLITS)
    if cfg.get("salt") != "trackp_sft/v1" or cfg.get("test_instances_per_node") != 3 \
            or cfg.get("val_instances_per_node") != 3:
        raise GroupedAuditError("trackp_sft/v1 defaults changed; refuse to reconstruct the disclosed leak")
    universe = [p3_split.instance_id(n, p3_split.t0_instance_seed(n, k)) for n in T0_NODES for k in range(18)]
    return sft_data.assign_splits(universe, cfg, universe=universe)


def build_overlap(manifest: dict, assign: dict) -> dict:
    roots = manifest["roots"]
    root_by_id = {r["root_id"]: r for r in roots}
    fold_roots = {f["fold"]: set(f["roots"]) for f in manifest["folds"]}
    old = _old_trackp_split()
    rows, leaks = [], []
    for spec in MODEL_PROVENANCE:
        for stage in spec["stages"]:
            used = stage.get("used", True)
            if not used:
                rows.append({
                    "model": spec["model"], "stage": stage["stage"], "used": False,
                    "sources": [], "p3_splits": [], "roots_by_p3_split": {"train": 0, "dev": 0, "test": 0},
                    "fold_validation_overlap": {str(f): 0 for f in range(FOLD_COUNT)},
                    "test_root_leak": False, "note": stage.get("note", "not used"),
                })
                continue
            sources = set(stage.get("sources") or [])
            splits = set(stage.get("p3_splits") or [])
            if "old_trackp_split" in stage:
                selected = {inst for inst, part in old.items() if part in set(stage["old_trackp_split"])}
                if "sweep1" in sources:
                    selected = set(selected)  # old split is defined on the sweep-1 universe
                by_split = Counter(assign[i]["split"] for i in selected if i in assign)
                overlaps = {str(f): len(selected & fold_roots[f]) for f in range(FOLD_COUNT)}
                test_by_node = dict(sorted(Counter(assign[i]["node"] for i in selected
                                                   if i in assign and assign[i]["split"] == "test").items()))
                row = {
                    "model": spec["model"], "stage": stage["stage"], "used": True,
                    "sources": sorted(sources), "p3_splits": ["old_trackp_split:" + ",".join(stage["old_trackp_split"])],
                    "old_trackp_split": list(stage["old_trackp_split"]),
                    "roots_by_p3_split": {k: int(by_split.get(k, 0)) for k in ("train", "dev", "test")},
                    "test_roots_by_node": test_by_node,
                    "fold_validation_overlap": overlaps,
                    "test_root_leak": bool(by_split.get("test", 0)),
                    "disclosure": stage.get("disclosure", ""),
                }
                rows.append(row)
                if row["test_root_leak"]:
                    leaks.append({"model": spec["model"], "stage": stage["stage"],
                                  "kind": "disclosed_p3_test_roots_used",
                                  "test_roots": int(by_split["test"]),
                                  "test_roots_by_node": test_by_node,
                                  "disclosure": row["disclosure"]})
                continue
            selected = set()
            for r in roots:
                camp_sources = {c["source"] for c in r["campaigns"]}
                if camp_sources & sources and r["p3_split"] in splits:
                    selected.add(r["root_id"])
            by_split = Counter(root_by_id[i]["p3_split"] for i in selected)
            overlaps = {str(f): len(selected & fold_roots[f]) for f in range(FOLD_COUNT)}
            note = stage.get("note", "")
            if "g5" in sources:
                note = (note + "; " if note else "") + spec.get("t1_g5_note", "g5 T1 not opened")
            row = {
                "model": spec["model"], "stage": stage["stage"], "used": True,
                "sources": sorted(sources), "p3_splits": sorted(splits),
                "roots_by_p3_split": {k: int(by_split.get(k, 0)) for k in ("train", "dev", "test")},
                "fold_validation_overlap": overlaps,
                "test_root_leak": bool(by_split.get("test", 0)),
                "note": note,
            }
            rows.append(row)
            if row["test_root_leak"]:
                leaks.append({"model": spec["model"], "stage": stage["stage"],
                              "kind": "p3_test_roots_used", "test_roots": int(by_split["test"])})
    return {
        "schema": SCHEMA,
        "split_file_sha256": manifest["split_file"]["sha256"],
        "rows": rows,
        "leaks": leaks,
        "disclosures": [
            spec.get("t1_g5_note") for spec in MODEL_PROVENANCE if spec.get("t1_g5_note")
        ] + [s.get("disclosure") for spec in MODEL_PROVENANCE for s in spec["stages"] if s.get("disclosure")],
        "planned_folds": {str(f): sorted(fold_roots[f]) for f in range(FOLD_COUNT)},
    }


def build_verdicts(manifest: dict, overlap: dict) -> dict:
    counts = manifest["counts"]
    roots = counts["independent_roots"]
    edits = sum(t["edits"] for t in counts["tasks"].values())
    action = counts["overall_action_support"]
    measured = sum(v.get("measured_known", 0) for v in action.values())
    unmeasured = sum(v.get("measured_unknown", 0) for v in action.values())
    no_oof = all(v == 0 for v in counts["frozen_out_of_fold_forecasts"]["available_for_planned_folds"].values())
    leaks = overlap["leaks"]
    base_reason = (f"{roots} independent roots (P3 train/dev), {edits} edits, {measured} measured/known outcomes, "
                   f"{unmeasured} unknown-action outcomes across {len(counts['tasks'])} tasks.")
    return {
        "schema": SCHEMA,
        "planned_use_verdicts": {
            "§4A donors": {
                "verdict": "supported with limits" if roots and not any(l["kind"] != "disclosed_p3_test_roots_used"
                                                                         for l in leaks) else "unsupported",
                "reason": base_reason + (" Donor bank is restricted to P3 train/dev rows and excludes Track P SFT "
                                         "and all test/gate/predict-only inputs; donor matching strata and forecast "
                                         "coverage require the separately authorized replay."),
            },
            "§4F selectors": {
                "verdict": "unsupported" if no_oof else "supported with limits",
                "reason": ("No frozen grouped-fold out-of-fold forecasts exist for sweep1_kev, pooled_a5_kev4b or "
                           "a3_lightgbm; existing fits used P3 train/dev and overlap every planned fold validation "
                           "root. Refit each candidate inside each fold before ranking.")
                          if no_oof else base_reason,
            },
            "M1 roster": {
                "verdict": "supported with limits" if roots else "unsupported",
                "reason": base_reason + (" Shared edits come from P3 train/dev only; M1 adapters/model outputs are "
                                         "not yet present, so ranking stays exploratory and needs common edit IDs, "
                                         "masks and price."),
            },
        },
        "disclosed_leaks": leaks,
        "open_gaps": [
            "M1 forecasts for D3-Mini, D3-Ultra, GLiDE-27B and Nemotron 3.5 Lightning do not exist yet.",
            "Common edit IDs/masks/price and donor matching are not computed in this metadata card.",
            "T1/g5 roots are outside this T0 audit and were not opened.",
        ],
    }


def overlap_tsv(overlap: dict) -> str:
    cols = ["model", "stage", "used", "p3_train", "p3_dev", "p3_test", "fold0_val", "fold1_val",
            "fold2_val", "test_root_leak", "sources"]
    lines = ["\t".join(cols)]
    for r in overlap["rows"]:
        f = r.get("fold_validation_overlap", {"0": 0, "1": 0, "2": 0})
        lines.append("\t".join([
            r["model"], r["stage"], str(r["used"]).lower(),
            str(r["roots_by_p3_split"].get("train", 0)), str(r["roots_by_p3_split"].get("dev", 0)),
            str(r["roots_by_p3_split"].get("test", 0)),
            str(f.get("0", 0)), str(f.get("1", 0)), str(f.get("2", 0)),
            str(r["test_root_leak"]).lower(), ",".join(r.get("sources") or []),
        ]))
    return "\n".join(lines) + "\n"


def collect(sweep1: tuple, sweep2: tuple, out_dir: Path, *, split=None, checkout_sha: str | None = None) -> dict:
    """Collect from the two T0 sweeps. Each arg: (source, table_dir, release_root, receipt_sha256).

    Output directory must not exist; all five output files are written there exclusively.
    """
    out_dir = Path(out_dir)
    if out_dir.exists():
        raise GroupedAuditError(f"{out_dir}: output directory exists (never overwritten)")
    split_obj = split if split is not None else p3_split.load(p3_split.DEFAULT_PATH)
    if p3_split.sha256_bytes(p3_split.render(split_obj)) != SPLIT_FILE_SHA256:
        raise GroupedAuditError("split file is not the pinned P3 v1 split")
    split_sha = SPLIT_FILE_SHA256
    assign = p3_split.assignment(split_obj)
    sources = []
    for source, table_dir, release_root, receipt in (sweep1, sweep2):
        if source not in ("sweep1", "sweep2"):
            raise GroupedAuditError(f"unexpected T0 source {source!r}")
        rows, tmeta = read_table_train_dev(Path(table_dir), source, assign)
        labels, lmeta = read_labels_train_dev(Path(release_root), source, receipt, assign)
        sources.append((source, rows, tmeta, labels, lmeta))
    built = build_audit(sources, assign, split_sha)
    manifest = {
        "schema": SCHEMA,
        "split_file": {"path": p3_split.V1_REL, "sha256": split_sha, "schema": split_obj.get("schema")},
        "checkout_commit": checkout_sha if checkout_sha is not None else checkout_commit(),
        "reader_contract": {
            "p3_allowlist_before_row_decode": True,
            "labels_via": "release.traindev_labels with pinned receipt_sha256",
            "forbidden_opened": [],
            "never_open": ["test", "evaluation", "gate", "C1", "predict-only", "T1"],
        },
        "tasks": sorted({r["task"] for r in built["roots"]}),
        "shared_openml_family": SHARED_OPENML_FAMILY,
        "primary_t0_nodes": PRIMARY_SEVEN,
        "roots": built["roots"],
        "folds": built["folds"],
        "counts": built["counts"],
        "input_hashes": built["counts"]["input_hashes"],
    }
    folds = {
        "schema": SCHEMA,
        "split_file_sha256": split_sha,
        "rule": FOLD_RULE,
        "fold_count": FOLD_COUNT,
        "folds": built["folds"],
        "roots": [{"root_id": r["root_id"], "task": r["task"], "p3_split": r["p3_split"],
                   "fold": r["fold"], "seed": r["instance_seed"]} for r in built["roots"]],
    }
    overlap = build_overlap(manifest, assign)
    verdicts = build_verdicts(manifest, overlap)
    out_dir.mkdir(parents=True, mode=0o700, exist_ok=False)
    files = {}
    for name, obj in (("manifest.json", manifest), ("folds.json", folds), ("overlap.json", overlap),
                      ("counts.json", built["counts"]), ("verdicts.json", verdicts)):
        raw = (json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=True) + "\n").encode()
        (out_dir / name).write_bytes(raw)
        files[name] = sha256_bytes(raw)
    tsv = overlap_tsv(overlap).encode()
    (out_dir / "overlap.tsv").write_bytes(tsv)
    files["overlap.tsv"] = sha256_bytes(tsv)
    receipt = {"schema": SCHEMA, "out_dir": str(out_dir), "files": files,
               "split_file_sha256": split_sha, "checkout_commit": manifest["checkout_commit"]}
    rraw = (json.dumps(receipt, indent=1, sort_keys=True) + "\n").encode()
    (out_dir / "OUTPUTS.json").write_bytes(rraw)
    return {**receipt, "outputs_sha256": sha256_bytes(rraw)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    for src in ("sweep1", "sweep2"):
        c.add_argument(f"--{src}-table", required=True)
        c.add_argument(f"--{src}-release", required=True)
        c.add_argument(f"--{src}-receipt", required=True)
    c.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        result = collect(
            ("sweep1", a.sweep1_table, a.sweep1_release, a.sweep1_receipt),
            ("sweep2", a.sweep2_table, a.sweep2_release, a.sweep2_receipt),
            Path(a.out),
        )
    except GroupedAuditError as exc:
        print(f"REFUSED: {exc}")
        return 2
    print(json.dumps(result, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
