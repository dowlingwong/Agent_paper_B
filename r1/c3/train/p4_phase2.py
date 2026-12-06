"""Track P phase 2 train/dev data and P4 dev receipts.

The preflight uses the live P.4 authority check and reads only committed
authority and optional receipt metadata. Data construction additionally
requires the signed phase-2 note and released partitions.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess

import numpy as np

from r1.c3 import arms_freeze as AF, dataset as D, gate_input_builder as B, p3_split, release
from r1.c3.analysis_guard import SWEEP1_INDEX_PATH, SWEEP1_INDEX_SHA, refuse_sealed, require_d8_confirmation
from r1.c3.train import p4_phase1 as P1, sft_data as SD
from r1.harness import REPO

SPEC_SCHEMA = "trackp_p4_phase2_data/v1"
PREFLIGHT_SCHEMA = "trackp_p4_phase2_guard_preflight/v1"
SUITE_SCHEMA = "trackp_p4_phase2_dev_suites/v1"
LAUNCH_ROW = "R1-P4-PHASE2-A5-LAUNCH"
CLASSIFICATION = "results/r1/evidence/C3_sweep_classification_20261028.json"
SWEEP1_FREEZE = "docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md"
SOURCES = ("sweep1", "sweep2", "g5")
SPLIT = {"path": release.SPLIT_V2_PATH, "sha256": p3_split.P3_SPLIT_V2_SHA256}
AUTHORITY = (
    "docs/r1/PLAN.md", release.PREREG_PATH, release.SPLIT_V2_PATH,
    release.SPLIT_AMENDMENT_PATH, release.GATE_PATH, release.BUILDER_PATH,
    release.RELEASE_PATH, D.P4_SOURCE_LABEL_BLOCK.rsplit("/", 1)[0] + "/evidence_completion.json",
    SWEEP1_FREEZE, SWEEP1_INDEX_PATH, CLASSIFICATION, P1.FEAT_ONE_IDENTITY["path"],
)
SHA256 = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"[0-9a-f]{40}")
ARMS = ("kev-0.8b", "kev-4b", "qwen3.5-0.8b-base", "qwen3.5-4b-base")
RATES = (1e-5, 3e-5, 1e-4)
SEEDS = (0, 1, 2)
PHASE2_LABEL = "EVIDENCE (Track P phase 2, released train/dev only)"


class Phase2Error(ValueError):
    """The phase-2 data or report boundary could not be verified."""


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _json(path: Path) -> tuple[dict, str]:
    refuse_sealed(path, path.resolve())
    if path.is_symlink():
        raise Phase2Error(f"{path}: symlinks are forbidden at the phase-2 boundary")
    raw = path.read_bytes()
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise Phase2Error(f"{path}: expected a JSON object")
    return value, _sha(raw)


def _git(root: Path, *args) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL, timeout=30)


def _digest(value, field: str) -> str:
    if not isinstance(value, str) or not SHA256.fullmatch(value):
        raise Phase2Error(f"{field}: expected a SHA-256")
    return value


def _spec(path: Path, *, preflight: bool) -> tuple[dict, str]:
    spec, digest = _json(path)
    if set(spec) != {"schema", "paper_commit", "sources"} or spec["schema"] != SPEC_SCHEMA:
        raise Phase2Error("invalid phase-2 data spec")
    if not isinstance(spec["paper_commit"], str) or not COMMIT.fullmatch(spec["paper_commit"]):
        raise Phase2Error("invalid phase-2 checkout pin")
    sources = spec["sources"]
    if not isinstance(sources, dict) or (set(sources) != set(SOURCES) and not (preflight and not sources)):
        raise Phase2Error("phase-2 sources must bind sweep1, sweep2 and g5 together")
    for name, source in sources.items():
        expected = {"table", "table_sha256", "release_root", "receipt_sha256"}
        if name == "sweep2":
            expected |= {"index", "index_sha256"}
        if not isinstance(source, dict) or set(source) != expected:
            raise Phase2Error(f"{name}: unexpected phase-2 source fields")
        for key in ("table", "release_root", *(("index",) if name == "sweep2" else ())):
            if not isinstance(source[key], str) or not Path(source[key]).is_absolute():
                raise Phase2Error(f"{name}.{key}: expected an absolute staging path")
        pins = source["table_sha256"]
        table_files = {"proposals.jsonl", "build.json"}
        if name != "g5":
            table_files.add("configs.json")
        if not isinstance(pins, dict) or set(pins) != table_files:
            raise Phase2Error(f"{name}: table-file pins differ from the table schema")
        for key, value in pins.items():
            _digest(value, f"{name}.{key}")
        _digest(source["receipt_sha256"], f"{name}.receipt")
        if name == "sweep2":
            _digest(source["index_sha256"], "sweep2.index")
    return spec, digest


def _authority(root: Path, code: str) -> dict:
    head = _git(root, "rev-parse", "HEAD").decode().strip()
    if head != code:
        raise Phase2Error("phase-2 checkout differs from the pinned commit")
    if _git(root, "status", "--porcelain", "--untracked-files=no"):
        raise Phase2Error("phase-2 checkout has tracked modifications")
    paths = list(AUTHORITY)
    if (root / release.G5_TAILS_AMENDMENT_PATH).exists():
        paths.append(release.G5_TAILS_AMENDMENT_PATH)
    published = D._verify_published(root, paths, p4_plan_additions=True)
    _git(root, "merge-base", "--is-ancestor", head, published)
    require_d8_confirmation()
    plan = _git(root, "show", f"{published}:docs/r1/PLAN.md")
    pinned_plan = _git(root, "show", "HEAD:docs/r1/PLAN.md")
    return {
        "paper_commit": head, "published_main": published,
        "tracking_main": _git(root, "rev-parse", "refs/remotes/origin/main").decode().strip(),
        "pinned_plan_sha256": _sha(pinned_plan), "published_plan_sha256": _sha(plan),
        "source_label_tree_entry": _git(root, "ls-tree", published, "--", D.P4_SOURCE_LABEL_BLOCK).decode().strip(),
        "t1_release_published": any(key == release.ROWS["T1", "traindev"]
                                    for key, _ in release.author_rows(plan.decode())),
        "t1_release_committed": any(key == release.ROWS["T1", "traindev"]
                                    for key, _ in release.author_rows(pinned_plan.decode())),
        "protected_sha256": {path: _sha(_git(root, "show", f"{published}:{path}"))
                             for path in paths if path != "docs/r1/PLAN.md"},
    }


def _receipt(name: str, spec: dict) -> dict:
    """Check receipt metadata without opening or hashing its output partition."""
    path = Path(spec["release_root"]) / name / "traindev" / "RECEIPT.json"
    if path.absolute() != path.resolve():
        raise Phase2Error(f"{name}: release receipt path contains an alias")
    receipt, actual = _json(path)
    out = receipt.get("outputs")
    counts = receipt.get("counts")
    if (actual != spec["receipt_sha256"] or receipt.get("schema") != release.RECEIPT_SCHEMA
            or receipt.get("source") != name or receipt.get("tier") != release.SOURCES[name]
            or receipt.get("stage") != "traindev" or not isinstance(out, dict)
            or set(out) != {SD.PARTITION_NAME} or not isinstance(counts, dict) or counts.get("evaluation_rows") != 0):
        raise Phase2Error(f"{name}: altered or out-of-scope train/dev receipt")
    _digest(out[SD.PARTITION_NAME], f"{name}.partition")
    return receipt


def _authorize(root: Path, authority: dict, spec_sha: str, spec: dict, preflight_path: Path) -> None:
    if not authority["t1_release_published"]:
        raise Phase2Error("R1-T1-LABELS-UNSEAL is absent from published main")
    origin = _git(root, "remote", "get-url", "origin").decode().strip()
    if not re.fullmatch(r"(?:https://github\.com/|git@github\.com:)"
                        r"dowlingwong/Agent_paper_B(?:\.git)?", origin, re.IGNORECASE):
        raise Phase2Error("phase-2 evidence requires the Paper B publication origin")
    rows = release.author_rows(_git(root, "show", f"{authority['published_main']}:docs/r1/PLAN.md").decode())
    matching = [decision for key, decision in rows if key == LAUNCH_ROW]
    pattern = (r"Use the signed P\.4 phase-2 authorization "
               r"`(docs/r1/authorizations/trackp_p4_phase2_[0-9]{8}\.md)` "
               r"\(sha256 `([0-9a-f]{64})`\)\.")
    match = re.fullmatch(pattern, matching[0]) if len(matching) == 1 else None
    if not match:
        raise Phase2Error("exact signed P.4 phase-2 launch row is missing")
    path, digest = match.groups()
    raw = _git(root, "show", f"{authority['published_main']}:{path}")
    from r1.c3.audit import _key_block
    key = _key_block(raw.decode())
    required = {"approved": "true", "phase": "2", "paper_commit": authority["paper_commit"],
                "data_spec_sha256": spec_sha, "T1_train_dev_receipt_sha256": spec["sources"]["g5"]["receipt_sha256"]}
    if (_sha(raw) != digest or any(key.get(k) != v for k, v in required.items())
            or not key.get("signed_by") or key["signed_by"].startswith(("TODO", "<"))):
        raise Phase2Error("published phase-2 note does not bind this exact data spec")
    published_tail = _git(root, "show", f"{authority['published_main']}:{release.G5_TAILS_AMENDMENT_PATH}")
    if published_tail != release._committed(release.G5_TAILS_AMENDMENT_PATH, root):
        raise Phase2Error("published G.5 tail-law authority changed")
    receipt, receipt_sha = _json(preflight_path)
    required_preflight = {
        "schema": PREFLIGHT_SCHEMA, "label": "ENGINEERING_ONLY", "spec_sha256": spec_sha,
        "opened_label_files": 0, "t1_release_committed": True, "t1_release_published": True,
        "paper_commit": authority["paper_commit"], "pinned_plan_sha256": authority["pinned_plan_sha256"],
        "protected_sha256": authority["protected_sha256"],
    }
    probes = receipt.get("metadata_receipt_probes")
    if (receipt_sha != key.get("phase2_second_guard_preflight_sha256")
            or any(receipt.get(k) != v for k, v in required_preflight.items())
            or not isinstance(probes, dict) or set(probes) != set(SOURCES)
            or any(probes[name].get("receipt_sha256") != spec["sources"][name]["receipt_sha256"] for name in SOURCES)):
        raise Phase2Error("P.4 phase-2 note lacks the matching final-commit label-free preflight")
    release.release_row("T1", "traindev", root=root)
    release.split_v2_amendment(root)


def preflight(root: Path, spec: dict, digest: str) -> dict:
    """Evidence caller's authority path, including optional metadata-only receipt probes."""
    authority = _authority(root, spec["paper_commit"])
    probes = {
        name: {"receipt_sha256": part["receipt_sha256"],
               "partition_sha256": _receipt(name, part)["outputs"][SD.PARTITION_NAME]}
        for name, part in spec["sources"].items()
    }
    return {"schema": PREFLIGHT_SCHEMA, "label": "ENGINEERING_ONLY", "spec_sha256": digest,
            **authority, "metadata_receipt_probes": probes, "opened_label_files": 0}


def _table_and_receipt(name: str, spec: dict, root: Path) -> tuple[list, dict, dict]:
    receipt = _receipt(name, spec)
    pins, table = spec["table_sha256"], Path(spec["table"])
    rows, _ = SD.load_table(table, pins)
    build, build_sha = _json(table / "build.json")
    if build_sha != pins["build.json"]:
        raise Phase2Error(f"{name}: build metadata changed")
    if name != "g5":
        index_sha = SWEEP1_INDEX_SHA if name == "sweep1" else spec["index_sha256"]
        if build.get("sweep_index", {}).get("sha256") != index_sha:
            raise Phase2Error(f"{name}: table and pinned sweep index differ")
    if name == "sweep1":
        P1.check_receipt_table(receipt, table_proposals_sha256=pins["proposals.jsonl"], root=root)
        if receipt["inputs"].get("label_block_sha256") != P1.SOURCE_BLOCK_SHA256:
            raise Phase2Error("sweep1: the receipt does not bind the original frozen label block")
    elif receipt.get("inputs", {}).get("proposals_sha256") != pins["proposals.jsonl"]:
        raise Phase2Error(f"{name}: table differs from the train/dev release")
    if name == "g5":
        # The signed SFT loader returns wire rows. Decode after verifying the file pins.
        rows = [D.decode_g5_proposal(row) for row in rows]
    return rows, receipt, build


@dataclass
class _Labels:
    records: list[dict]
    receipt: dict

    def label_records(self):
        return self.records

    def provenance(self):
        return self.receipt


def _label_part(name, part, rows, receipt, t1) -> tuple[_Labels, list[dict]]:
    partition = Path(part["release_root"]) / name / "traindev" / SD.PARTITION_NAME
    refuse_sealed(partition, partition.resolve())
    if partition.absolute() != partition.resolve():
        raise Phase2Error(f"{name}: train/dev partition path contains an alias")
    labels, actual = AF.load_traindev(part["release_root"], name, part["receipt_sha256"])
    if actual != receipt:
        raise Phase2Error(f"{name}: receipt changed after the metadata check")
    trows = AF.training_rows(name, rows, labels, assign=release._row_assignment(receipt), t1=t1)
    label_of = {r["proposal_id"]: r for r in labels}
    records = []
    for row in trows:
        if row["soft"] is None:
            continue
        pid, kind = row["proposal_id"], row["label_kind"]
        lab = label_of[pid]
        params = lab.get("soft_parameters") or {}
        records.append({"proposal_id": pid, "node": row["node"], "label_kind": kind,
                        "delta_label": lab.get("delta_label"), "k_label": params.get("k_label", 0),
                        "sigma_node": params.get("sigma_node"),
                        **{k: row[k] for k in ("tails", "nu") if k in row}})
    provenance = {"kind": "g5_traindev_partition" if name == "g5" else "traindev_partition",
                  "source": name, "receipt_sha256": part["receipt_sha256"],
                  "label_seeds": sorted({seed for r in labels for seed in (r.get("seeds") or ())}),
                  "partition_sha256": receipt["outputs"][SD.PARTITION_NAME]}
    return _Labels(records, provenance), trows


def _t0_inputs(root: Path, name: str, part: dict) -> dict:
    if name == "sweep1":
        index = root / SWEEP1_INDEX_PATH
        index_sha = SWEEP1_INDEX_SHA
        kw = {"classification": root / CLASSIFICATION, "p4_plan_additions": True,
              "p4_label_freeze": root / SWEEP1_FREEZE}
    else:
        index = Path(part["index"])
        index_sha = part["index_sha256"]
        kw = {}
    refuse_sealed(index, index.resolve())
    if index.is_symlink() or SD.sha256_file(index) != index_sha:
        raise Phase2Error(f"{name}: sweep index differs from its pin")
    return D.sweep_replay_inputs(index, paper_root=root, **kw)


def _fold_nodes(fold: str, g5_nodes: set[str]) -> set[str]:
    if fold == "full":
        return set()
    if fold.startswith("node:") and fold[5:] in B.SEVEN_T0:
        return {fold[5:]}
    if fold.startswith("suite:"):
        nodes = {node for node in g5_nodes if p3_split.T1_SUITES[node] == fold[6:]}
        if nodes:
            return nodes
    raise Phase2Error("invalid or empty phase-2 fold")


def _assemble(spec, digest, fold, variant, out, authority, rows, labels, fit_rows, prompts):
    """Write deterministic SFT bytes using the existing PRE-SPLIT builder."""
    held = _fold_nodes(fold, {r["node"] for r in rows["g5"]})
    by_source = {name: [r for r in rows[name] if r["node"] not in held] for name in SOURCES}
    primary = B.primary_dev_population([B.Source(name, by_source[name], split_sha256=SPLIT["sha256"])
                                        for name in SOURCES], split_path=REPO / SPLIT["path"])
    train_sources = set(AF.VARIANTS[variant])
    source_by_id = {r["proposal_id"]: name for name in SOURCES for r in by_source[name]}
    if len(source_by_id) != sum(map(len, by_source.values())):
        raise Phase2Error("phase-2 tables repeat a proposal ID across sources")
    selected_rows = [r for name in SOURCES if name in train_sources for r in by_source[name]]
    by_id = {r["proposal_id"]: r for r in selected_rows}
    picked = set(by_id)
    parts = [_Labels([r for r in labels[name].records if r["proposal_id"] in picked], labels[name].receipt)
             for name in SOURCES if name in train_sources]
    training = [r for name in SOURCES if name in train_sources for r in fit_rows[name]
                if r["split"] == "train" and r["soft"] is not None and r["node"] not in held]
    weights = {r["proposal_id"]: r["weight"] for r in AF.twin_weighted(training)}
    bases = AF.base_rates([r for name in B.GATE_SOURCES for r in fit_rows[name] if r["node"] not in held])
    available = {r["proposal_id"] for name in B.GATE_SOURCES for r in fit_rows[name]
                 if r["split"] == "dev" and r["soft"] is not None and r["node"] not in held}
    missing = primary - available
    dev_rows = {r["proposal_id"]: r for name in B.GATE_SOURCES for r in fit_rows[name] if r["split"] == "dev"}
    missing_by_node = {}
    for pid in sorted(missing):
        row = dev_rows.get(pid, {})
        node = by_id[pid]["node"]
        entry = missing_by_node.setdefault(node, {"divergent": 0, "unlabelled_duplicate": 0, "other": 0})
        if row.get("label_kind") == "divergent":
            entry["divergent"] += 1
        elif row.get("duplicate"):
            entry["unlabelled_duplicate"] += 1
        else:
            entry["other"] += 1
    primary &= available
    if not primary:
        raise Phase2Error("PRE-DUP leaves no scored primary dev rows")
    # Stage the deterministic legacy format, then bind phase-2 weights and the
    # common PRE-DUP population without editing the preregistration-pinned builder.
    manifest = SD.build_sft_data(
        selected_rows, SD.CompositeLabelSource(parts), {pid: prompts[pid] for pid in picked if pid in prompts},
        out, split_cfg={"split_file": SPLIT},
        table_record={name: spec["sources"][name]["table_sha256"] for name in SOURCES},
    )
    SD.check_t1_manifest(manifest, diff_shown=True if by_source["g5"] else None)
    path = out / "rows.jsonl"
    recs = [json.loads(line) for line in path.read_text().splitlines()]
    for r in recs:
        pid = r["proposal_id"]
        name = source_by_id[pid]
        row = by_id[pid]
        r.update(corpus=name, tier=release.SOURCES[name], memory_mode=row["memory_mode"])
        if r["split"] == "train":
            r["train_weight"] = weights[pid]
        else:
            r["split"] = "val" if pid in primary else "val_seen"
    if {r["proposal_id"] for r in recs if r["split"] == "val"} != primary:
        raise Phase2Error("SFT output differs from the common primary dev population")
    path.write_text("".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in recs))
    manifest["rows_sha256"] = SD.sha256_file(path)
    manifest["label_status"] = PHASE2_LABEL
    counts = manifest["counts"]
    for split in ("train", "val", "val_seen"):
        counts[split] = sum(r["split"] == split for r in recs)
        if manifest.get("t1"):
            manifest["t1"]["rows"][split] = sum(r["split"] == split and r["tier"] == "T1" for r in recs)
    counts["val_full"] = counts["val"] + counts["val_seen"]
    counts["val_dropped_seen_in_train"] = counts["val_seen"]
    manifest["phase2"] = {
        "data_spec_sha256": digest, "variant": variant, "fold": fold, "held_out": sorted(held),
        "paper_commit": authority["paper_commit"], "pinned_plan_sha256": authority["pinned_plan_sha256"],
        "protected_sha256": authority["protected_sha256"],
        "receipt_sha256s": {name: spec["sources"][name]["receipt_sha256"] for name in SOURCES},
        "predup_primary_sha256": _sha("\n".join(sorted(primary)).encode()),
        "missing_primary_by_node": missing_by_node,
        "base_rates": {node: y.tolist() for node, y in bases.items()},
        "train_sources": sorted(train_sources), "twin_weights": "mode_group",
        "loss_weight_normalization": "mean_one_over_this_training_partition",
    }
    (out / "sft_data.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    return manifest


def build_data(root: Path, spec: dict, digest: str, variant: str, fold: str, out: Path,
               preflight_path: Path) -> dict:
    """Build one phase-2 SFT data directory after all evidence gates pass."""
    authority = _authority(root, spec["paper_commit"])
    _authorize(root, authority, digest, spec, preflight_path)
    refuse_sealed(out, out.resolve())
    staging = out.with_name(out.name + ".partial")
    if any(p.exists() or p.is_symlink() for p in (out, staging)):
        raise Phase2Error("phase-2 output or preserved partial path already exists")
    rows, receipts, builds = {}, {}, {}
    for name, part in spec["sources"].items():
        rows[name], receipts[name], builds[name] = _table_and_receipt(name, part, root)
    for name in SOURCES:
        row = release.release_row(release.SOURCES[name], "traindev", root=root)
        if any(receipts[name].get(key) != value for key, value in row.items()):
            raise Phase2Error(f"{name}: receipt differs from its release row")
    g5_rows = rows["g5"]
    g5_receipt = receipts["g5"]
    if g5_receipt.get("split_sha256") != SPLIT["sha256"] or not g5_receipt.get("g5_tail_amendment_sha256"):
        raise Phase2Error("G.5 must bind split v2 and the signed tail-law amendment")
    rows["g5"] = release.g5_consumer_rows(g5_receipt, g5_rows)
    nodes = {r["node"] for r in rows["g5"]}
    declared = set(g5_receipt.get("g1b_summaries", {})) - set(p3_split.T1_EXTRA_TASKS)
    if not nodes or nodes != declared or not nodes <= set(p3_split.T1_SUPPLY_NODES):
        raise Phase2Error("G.5 table differs from the released primary node roster")
    if {r["memory_mode"] for r in g5_rows} != {"history"}:
        raise Phase2Error("G.5 phase-2 input must use signed history mode")
    for name in ("sweep1", "sweep2"):
        if {r["memory_mode"] for r in rows[name]} != set(B.T0_MODES):
            raise Phase2Error(f"{name}: T0 input must keep both signed memory modes")
    _fold_nodes(fold, nodes)
    from r1.c3.train import serialize, serialize_t1
    if not serialize_t1.table_diff_mode(g5_rows, builds["g5"]):
        raise Phase2Error("phase-2 G.5 inputs require D7-DIFF B")
    t1 = B.Tier1({node: p3_split.T1_SUITES[node] for node in nodes}, ("history",))
    t1 = B.bind_g5_tail_laws(t1, spec["sources"]["g5"]["table"], g5_receipt)
    tokenizers = serialize.pool_tokenizers(local_files_only=True)
    t0_replay = {
        name: _t0_inputs(root, name, spec["sources"][name]) for name in ("sweep1", "sweep2")
    }
    labels, fit_rows, prompts = {}, {}, {}
    for name in SOURCES:
        labels[name], fit_rows[name] = _label_part(name, spec["sources"][name], rows[name], receipts[name],
                                                   t1 if name == "g5" else None)
        wanted = {r["proposal_id"] for r in labels[name].records}
        if name == "g5":
            prompts.update(serialize_t1.table_prompts(g5_rows, builds["g5"], budget_w=20,
                                                     tokenizers=tokenizers, wanted=wanted))
        else:
            prompts.update(SD.sweep_prompts(t0_replay[name], tokenizers=tokenizers, wanted=wanted))
    out.parent.mkdir(parents=True, exist_ok=True)
    staging.mkdir()
    manifest = _assemble(spec, digest, fold, variant, staging, authority, rows, labels, fit_rows, prompts)
    if out.exists() or out.is_symlink():
        raise Phase2Error(f"phase-2 output path was occupied during the build, staged data at {staging}")
    staging.rename(out)
    return {"data_dir": str(out), "manifest_sha256": SD.sha256_file(out / "sft_data.json"),
            "counts": manifest["counts"], "predup_primary_sha256": manifest["phase2"]["predup_primary_sha256"],
            "guard": authority}


def load_training_data(data_dir: Path, manifest_sha256: str):
    """Read the phase-2 train rows and carry the recorded twin weights to the trainer."""
    manifest, actual = _json(data_dir / "sft_data.json")
    if (actual != _digest(manifest_sha256, "SFT data manifest") or not manifest.get("phase2")
            or manifest.get("label_status") != PHASE2_LABEL):
        raise Phase2Error("phase-2 data manifest differs from its pin")
    train, dev, _ = SD.load_sft_data(data_dir)
    weights = {r["proposal_id"]: r.get("train_weight") for r in _data_rows(data_dir, manifest)
               if r["split"] == "train"}
    for row in train:
        weight = weights.get(row["proposal_id"])
        if type(weight) not in (int, float) or not math.isfinite(weight) or not 0 < weight <= 1:
            raise Phase2Error("missing or invalid phase-2 training weight")
        row["train_weight"] = weight
    mean_weight = sum(weights.values()) / len(train)
    for row in train:
        row["loss_weight"] = row["train_weight"] / mean_weight
    return train, dev, manifest


def _data_rows(data_dir: Path, manifest: dict) -> list[dict]:
    path = data_dir / "rows.jsonl"
    refuse_sealed(path, path.resolve())
    raw = path.read_bytes()
    if manifest.get("rows_sha256") != _sha(raw):
        raise Phase2Error("phase-2 rows differ from their manifest")
    data = [json.loads(line) for line in raw.splitlines()]
    if any(SD._eval_columns().search(key) for row in data for key in SD._all_keys(row)):
        raise Phase2Error("phase-2 rows carry evaluation fields")
    if any(r["split"] not in {"train", "val", "val_seen"} for r in data):
        raise Phase2Error("phase-2 rows include a partition outside released train/dev")
    if any(r["tier"] != release.SOURCES.get(r["corpus"]) or
           (r["node"] in B.G.T0_NODES) != (r["tier"] == "T0") for r in data):
        raise Phase2Error("phase-2 rows carry inconsistent source and tier")
    if len({r["proposal_id"] for r in data}) != len(data):
        raise Phase2Error("phase-2 rows repeat a proposal ID")
    return data


def _vector(value) -> np.ndarray:
    if not isinstance(value, list) or any(type(x) not in (int, float) for x in value):
        raise Phase2Error("phase-2 probability vectors need twelve numeric bins")
    p = np.asarray(value, dtype=float)
    if p.shape != (12,) or not np.isfinite(p).all() or np.any(p < 0) or not np.isclose(p.sum(), 1, atol=1e-6, rtol=0):
        raise Phase2Error("phase-2 probability vectors need twelve finite normalized bins")
    return p


def _missing(missing, nodes):
    fields = ("divergent", "unlabelled_duplicate", "other")
    return {key: sum(missing.get(node, {}).get(key, 0) for node in nodes) for key in fields}


def _metrics(train, dev, predictions, bases, missing) -> dict:
    from r1.c3.train import metrics as M

    result = {"n_train": len(train), "n_dev": len(dev), "missing": {**missing, "predictions": 0},
              "rps_skill": None, "nll": None, "ece_all_bins": None, "ece_top1": None,
              "pit_histogram": None, "interval_width_ratio": None, "unscored_nodes": []}
    if not dev:
        return result
    p = np.stack([predictions[r["proposal_id"]] for r in dev])
    y = np.stack([_vector(r["y"]) for r in dev])
    widths = M.width_ratio(p, y) if np.any(M.predictive_sd(y[y[:, 0] < 1 - 1e-9]) > 0) else None
    node_skills = {}
    for node in sorted({r["node"] for r in dev}):
        indices = [i for i, r in enumerate(dev) if r["node"] == node]
        if node not in bases or M.mean_rps(np.broadcast_to(bases[node], y[indices].shape), y[indices]) == 0.0:
            result["unscored_nodes"].append(node)
        else:
            node_skills[node] = M.rps_skill(p[indices], y[indices], bases[node])
    result.update(rps_skill=float(np.mean(list(node_skills.values()))) if node_skills else None,
                  nll=float(-(y * np.log(np.clip(p, 1e-12, None))).sum(axis=-1).mean()),
                  ece_all_bins=M.ece_all_bins(p, y), ece_top1=M.ece_top1(p, y),
                  pit_histogram=M.pit_histogram(p, y).tolist(), interval_width_ratio=widths)
    return result


def suite_report(data_dir: Path, data_sha256: str, scores_path: Path, scores_sha256: str) -> dict:
    """Emit aggregate, suite and node/source dev metrics bound to scored inputs."""
    manifest, actual = _json(data_dir / "sft_data.json")
    phase = manifest.get("phase2")
    if (actual != _digest(data_sha256, "SFT data manifest") or not phase
            or manifest.get("label_status") != PHASE2_LABEL):
        raise Phase2Error("phase-2 data manifest differs from its pin")
    scores, observed = _json(scores_path)
    expected = {"data_sha256", "arm", "variant", "fold", "lr", "seed", "checkpoint_sha256",
                "selection_sha256", "calibration_sha256", "probabilities"}
    if (observed != _digest(scores_sha256, "predictions") or set(scores) != expected
            or scores["data_sha256"] != actual
            or scores["variant"] != phase["variant"] or scores["fold"] != phase["fold"]
            or scores["arm"] not in ARMS or scores["lr"] not in RATES
            or type(scores["seed"]) is not int or scores["seed"] not in SEEDS):
        raise Phase2Error("phase-2 predictions do not bind this run and data")
    _digest(scores["checkpoint_sha256"], "checkpoint")
    for field in ("selection_sha256", "calibration_sha256"):
        if scores[field] is not None:
            _digest(scores[field], field)
    if scores["calibration_sha256"] and not scores["selection_sha256"]:
        raise Phase2Error("phase-2 temperature requires prior selection")
    rows = _data_rows(data_dir, manifest)
    train = [r for r in rows if r["split"] == "train"]
    dev = [r for r in rows if r["split"] == "val"]
    dev_ids = {r["proposal_id"] for r in dev}
    preds = scores["probabilities"]
    if not isinstance(preds, dict) or set(preds) != dev_ids:
        raise Phase2Error("phase-2 predictions omit primary dev rows or include out-of-scope rows")
    if _sha("\n".join(sorted(dev_ids)).encode()) != phase["predup_primary_sha256"]:
        raise Phase2Error("phase-2 primary dev membership differs from the manifest")
    preds = {pid: _vector(p) for pid, p in preds.items()}
    bases = {node: _vector(p) for node, p in phase["base_rates"].items()}
    missing = phase["missing_primary_by_node"]
    by_suite, strata = {}, {}
    for row in [*train, *dev]:
        node, tier, source = row["node"], row["tier"], row["corpus"]
        suite = "T0" if tier == "T0" else p3_split.T1_SUITES[node]
        by_suite.setdefault(suite, set()).add(node)
        strata.setdefault((suite, node, source, tier), []).append(row)
    metrics = []
    for (suite, node, source, tier), group in sorted(strata.items()):
        gtrain = [r for r in group if r["split"] == "train"]
        gdev = [r for r in group if r["split"] == "val"]
        metrics.append({"suite": suite, "node": node, "tier": tier, "source": source,
                        **_metrics(gtrain, gdev, preds, bases, _missing(missing, {node} if source in B.GATE_SOURCES else set()))})
    suites = {suite: _metrics([r for r in train if r["node"] in nodes],
                              [r for r in dev if r["node"] in nodes], preds, bases,
                              _missing(missing, nodes))
              for suite, nodes in sorted(by_suite.items())}
    return {"schema": SUITE_SCHEMA, "data_sha256": actual, "predictions_sha256": observed,
            "predup_primary_sha256": phase["predup_primary_sha256"],
            "dev_reporting": "calibrated" if scores["calibration_sha256"] else "uncalibrated",
            "provenance": {key: value for key, value in scores.items() if key != "probabilities"},
            "aggregate": _metrics(train, dev, preds, bases, _missing(missing, set(missing))),
            "suites": suites, "strata": metrics}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    data = sub.add_parser("sft-data")
    data.add_argument("--spec", type=Path, required=True)
    data.add_argument("--preflight", action="store_true")
    data.add_argument("--preflight-receipt", type=Path)
    data.add_argument("--variant", choices=AF.VARIANTS)
    data.add_argument("--fold", default="full")
    data.add_argument("--out", type=Path)
    report = sub.add_parser("suite-report")
    report.add_argument("--data", type=Path, required=True)
    report.add_argument("--data-sha256", required=True)
    report.add_argument("--predictions", type=Path, required=True)
    report.add_argument("--predictions-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "suite-report":
            result = suite_report(args.data, args.data_sha256, args.predictions, args.predictions_sha256)
        else:
            if args.preflight and (args.variant or args.out or args.preflight_receipt or args.fold != "full"):
                raise Phase2Error("label-free preflight takes no output, variant or fold")
            if not args.preflight and not (args.variant and args.out and args.preflight_receipt):
                raise Phase2Error("formal SFT data needs a variant, fresh output and exact preflight receipt")
            spec, digest = _spec(args.spec, preflight=args.preflight)
            result = (preflight(REPO, spec, digest) if args.preflight else
                      build_data(REPO, spec, digest, args.variant, args.fold, args.out, args.preflight_receipt))
        print(json.dumps(result, sort_keys=True, allow_nan=False))
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, AttributeError,
            RuntimeError, P1.P4Stop) as exc:
        parser.exit(2, f"STOP: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
