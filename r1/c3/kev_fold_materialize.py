"""Materialize the cleared Sweep 1/2 T0 train/dev rows bundle for ``kev_fold_inputs build``
(local/20261216-10, tier 1/2).

Reads the two mixed proposal tables with the ``r1.c3.grouped_dev_audit``
allowlist-before-decode reader, reads labels only through
``release.traindev_labels`` with the pinned receipts, replays the pinned Kev
prompts for the wanted proposal IDs, and writes one JSONL rows bundle for the
72 roots of the pinned ``folds.json``.  Any root outside those 72, any identity
mismatch, any missing prompt/label/field or a forbidden path fails closed.  No
test, evaluation, gate, C1, predict-only or T1 input is opened.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from r1.c3 import arms_freeze, grouped_dev_audit as G, labels as LB, p3_split
from r1.c3 import kev_fold_inputs as K

SCHEMA = "paperb_kev_fold_rows/v1"
ROWS_FIELDS = ("proposal_id", "root_id", "task", "source", "memory_mode", "soft", "noop",
               "duplicate", "features", "prompt", "delta_hat", "sigma_node", "sigma_cmp",
               "audit_measured", "label_kind")


class MaterializeError(ValueError):
    """Fail-closed refusal for fold-row materialization."""


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(Path(path).read_bytes())


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _json_safe(value):
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, Mapping):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


def _soft_for_row(row: Mapping, label: Mapping | None, *, noop: bool, duplicate: bool) -> tuple[list[float] | None, str | None]:
    sigma_node = float(row["sigma_node"])
    if noop:
        if label is None:
            raise MaterializeError(f"{row['proposal_id']}: a no-op without its rule_noop label row")
        kind = label.get("label_kind")
        if kind != "rule_noop":
            raise MaterializeError(f"{row['proposal_id']}: no-op label_kind is {kind!r}, expected 'rule_noop'")
        soft = LB.soft_label(None, None, sigma_node, inert=True, sigma_mode="pooled_node")
        return [float(x) for x in soft], kind
    if duplicate:
        if label is not None:
            raise MaterializeError(f"{row['proposal_id']}: a within-campaign duplicate carries a label row")
        return None, None
    if label is None:
        raise MaterializeError(f"{row['proposal_id']}: non-inert proposal without its label row")
    kind = label.get("label_kind")
    if kind != "audit":
        return None, kind
    tails = LB.label_tail_options(label, tier="T0")
    params = label.get("soft_parameters") or {}
    k_label = params.get("k_label", label.get("k_label"))
    if isinstance(k_label, bool) or not isinstance(k_label, int) or k_label < 1:
        raise MaterializeError(f"{row['proposal_id']}: audit label lacks a positive integer k_label")
    try:
        soft = LB.soft_label(label["delta_label"], None, sigma_node, sigma_mode="pooled_node",
                             k_label=k_label, **tails)
    except (KeyError, TypeError, ValueError) as exc:
        raise MaterializeError(f"{row['proposal_id']}: soft target refused ({exc})") from exc
    return [float(x) for x in soft], kind


def replay_prompts(cfg: Mapping, wanted: Sequence[str], tokenizers: Mapping | None) -> tuple[dict, dict]:
    """Pinned prompt replay for one sweep's wanted proposal IDs."""
    from r1.c3 import dataset as D
    from r1.c3.train import sft_data as S

    index = Path(cfg["index"])
    paper_root = Path(cfg["paper_root"])
    classification = Path(cfg["classification"]) if cfg.get("classification") else None
    inputs = D.sweep_replay_inputs(index, paper_root=paper_root, classification=classification)
    prompts = S.sweep_prompts(inputs, tokenizers=tokenizers, wanted=set(wanted))
    out = {}
    for pid, (prompt, _features) in prompts.items():
        out[str(pid)] = {"state": prompt.state, "proposal": prompt.proposal,
                         "question": prompt.question, "options": list(prompt.options)}
    meta = {
        "index_path": str(index), "index_sha256": _sha256_file(index) if index.is_file() else None,
        "paper_root": str(paper_root),
        "classification_path": str(classification) if classification is not None else None,
        "classification_sha256": _sha256_file(classification) if classification is not None and classification.is_file() else None,
        "prompt_count": len(out),
    }
    return out, meta


def materialize(sweep1: Mapping, sweep2: Mapping, folds_path: Path | str, out_dir: Path | str, *,
                split=None, tokenizers: Mapping | None = None,
                prompt_replay: Callable[[Mapping, Sequence[str], Mapping | None], tuple[dict, dict]] = replay_prompts) -> dict:
    """Build the cleared fold rows bundle; ``out_dir`` must not exist."""
    out_dir = Path(out_dir)
    if out_dir.exists():
        raise MaterializeError(f"{out_dir}: output directory exists (never overwritten)")
    try:
        folds_doc, fold_of, _by_fold = K.load_folds(Path(folds_path))
    except Exception as exc:
        raise MaterializeError(f"folds refused: {exc}") from exc
    root_task = {item["root_id"]: item["task"] for item in folds_doc["roots"]}
    if len(root_task) != 72 or set(root_task) != set(fold_of):
        raise MaterializeError("folds must define exactly 72 roots")
    split_obj = split if split is not None else p3_split.load(p3_split.DEFAULT_PATH)
    assign = p3_split.assignment(split_obj)
    out_rows: list[dict] = []
    sources_meta = {}
    seen_pids: set[str] = set()
    for source, cfg in (("sweep1", sweep1), ("sweep2", sweep2)):
        table_dir, release_root = Path(cfg["table"]), Path(cfg["release"])
        receipt = str(cfg["receipt"])
        try:
            rows, tmeta = G.read_table_train_dev(table_dir, source, assign)
            labels, lmeta = G.read_labels_train_dev(release_root, source, receipt, assign)
        except Exception as exc:
            raise MaterializeError(f"{source}: cleared reader refused ({exc})") from exc
        labels_by_pid = {}
        for lab in labels:
            pid = lab.get("proposal_id")
            if not isinstance(pid, str) or not pid or pid in labels_by_pid:
                raise MaterializeError(f"{source}: invalid or duplicate label row {pid!r}")
            labels_by_pid[pid] = lab
        wanted = [str(r["proposal_id"]) for r in rows]
        prompts, pmeta = prompt_replay(cfg, wanted, tokenizers)
        if not isinstance(prompts, Mapping):
            raise MaterializeError(f"{source}: prompt replay returned no mapping")
        missing = [pid for pid in wanted if pid not in prompts]
        if missing:
            raise MaterializeError(f"{source}: prompt replay lacks {len(missing)} wanted rows (e.g. {missing[:3]})")
        for row in rows:
            pid = row.get("proposal_id")
            inst, node = row.get("instance"), row.get("node")
            if not isinstance(pid, str) or not pid or pid in seen_pids:
                raise MaterializeError(f"{source}: invalid or duplicate proposal_id {pid!r}")
            seen_pids.add(pid)
            if inst not in root_task:
                raise MaterializeError(f"{pid}: root {inst!r} is outside the 72 pinned fold roots")
            if root_task[inst] != node:
                raise MaterializeError(f"{pid}: task {node!r} differs from folds root task {root_task[inst]!r}")
            features = row.get("features")
            if not isinstance(features, Mapping):
                raise MaterializeError(f"{pid}: table row lacks features")
            mode = row.get("memory_mode")
            if mode not in ("append_only_summary", "none"):
                raise MaterializeError(f"{pid}: unsupported memory_mode {mode!r}")
            sigma = row.get("sigma_node")
            if not _finite(sigma) or float(sigma) <= 0:
                raise MaterializeError(f"{pid}: positive finite sigma_node required")
            noop = bool(arms_freeze.is_noop(row))
            duplicate = bool(arms_freeze.is_duplicate(row))
            label = labels_by_pid.get(pid)
            soft, label_kind = _soft_for_row(row, label, noop=noop, duplicate=duplicate)
            prompt = prompts[pid]
            if not isinstance(prompt, Mapping) or not isinstance(prompt.get("state"), str) or \
                    not isinstance(prompt.get("proposal"), str) or \
                    not isinstance(prompt.get("question"), str) or \
                    not isinstance(prompt.get("options"), (list, tuple)) or len(prompt["options"]) != 12:
                raise MaterializeError(f"{pid}: replayed prompt payload is malformed")
            out = {
                "proposal_id": pid, "root_id": inst, "task": node, "source": source,
                "memory_mode": mode, "soft": soft, "noop": noop, "duplicate": duplicate,
                "features": dict(features),
                "prompt": {"state": prompt["state"], "proposal": prompt["proposal"],
                           "question": prompt["question"], "options": list(prompt["options"])},
                "delta_hat": float(row["delta_hat"]) if _finite(row.get("delta_hat")) else None,
                "sigma_node": float(sigma),
                "sigma_cmp": float(row["sigma_cmp"]) if _finite(row.get("sigma_cmp")) else None,
                "audit_measured": bool(label is not None and label_kind in
                                       ("audit", "divergent", "rule_noop", "inert")),
                "label_kind": label_kind,
            }
            out_rows.append(_json_safe(out))
        sources_meta[source] = {"table": tmeta, "labels": lmeta, "prompt_replay": pmeta,
                                "rows": len(rows), "labels_rows": len(labels)}
    if not out_rows:
        raise MaterializeError("materialization produced no rows")
    if len({r["root_id"] for r in out_rows}) != 72:
        raise MaterializeError("materialized rows do not cover all 72 pinned roots")
    out_dir.mkdir(parents=True, mode=0o700, exist_ok=False)
    raw = "".join(json.dumps(r, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
                  for r in out_rows).encode()
    rows_path = out_dir / "rows.jsonl"
    with rows_path.open("xb") as fh:
        fh.write(raw)
        fh.flush()
    counts = {
        "rows": len(out_rows),
        "roots": len({r["root_id"] for r in out_rows}),
        "by_source": dict(sorted(Counter(r["source"] for r in out_rows).items())),
        "by_task": dict(sorted(Counter(r["task"] for r in out_rows).items())),
        "by_memory_mode": dict(sorted(Counter(r["memory_mode"] for r in out_rows).items())),
        "with_soft": sum(1 for r in out_rows if r["soft"] is not None),
        "noop": sum(1 for r in out_rows if r["noop"]),
        "duplicate": sum(1 for r in out_rows if r["duplicate"]),
        "with_prompt": sum(1 for r in out_rows if r["prompt"] is not None),
    }
    manifest = {
        "schema": SCHEMA, "status": "MATERIALIZED",
        "folds_path": str(Path(folds_path)),
        "folds_sha256": K.FOLDS_SHA256,
        "fields": list(ROWS_FIELDS),
        "sources": sources_meta,
        "counts": counts,
        "rows_file": "rows.jsonl", "rows_sha256": _sha256_bytes(raw),
        "split_file_sha256": p3_split.P3_SPLIT_SHA256,
        "readers": {"table": "grouped_dev_audit.read_table_train_dev (P3 allowlist before decode)",
                     "labels": "grouped_dev_audit.read_labels_train_dev -> release.traindev_labels",
                     "prompt": "pinned dataset.sweep_replay_inputs + sft_data.sweep_prompts",
                     "forbidden_inputs_opened": []},
        "no_overwrite": True,
    }
    mraw = (json.dumps(manifest, indent=1, sort_keys=True) + "\n").encode()
    with (out_dir / "materialization_manifest.json").open("xb") as fh:
        fh.write(mraw)
        fh.flush()
    return {"schema": SCHEMA, "rows": counts["rows"], "roots": counts["roots"],
            "rows_sha256": manifest["rows_sha256"],
            "manifest_sha256": _sha256_bytes(mraw)}


def _cfg_from_args(args, source: str) -> dict:
    return {
        "table": getattr(args, f"{source}_table"),
        "release": getattr(args, f"{source}_release"),
        "receipt": getattr(args, f"{source}_receipt"),
        "index": getattr(args, f"{source}_index"),
        "paper_root": getattr(args, f"{source}_paper_root"),
        "classification": getattr(args, f"{source}_classification"),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for src in ("sweep1", "sweep2"):
        ap.add_argument(f"--{src}-table", required=True, type=Path)
        ap.add_argument(f"--{src}-release", required=True, type=Path)
        ap.add_argument(f"--{src}-receipt", required=True)
        ap.add_argument(f"--{src}-index", required=True, type=Path)
        ap.add_argument(f"--{src}-paper-root", required=True, type=Path)
        ap.add_argument(f"--{src}-classification", type=Path)
    ap.add_argument("--folds", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args(argv)
    try:
        result = materialize(_cfg_from_args(args, "sweep1"), _cfg_from_args(args, "sweep2"),
                             args.folds, args.out)
    except (MaterializeError, OSError, ValueError, KeyError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
