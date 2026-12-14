#!/usr/bin/env python3
"""Read-only TASL-2 diagnostic for D.3c attempt-6 fix (a): materialize node data.

Does not modify the bound node tree, take a lease, touch the GPU, load a model,
or read any protected label/evaluation partition.  It builds a scratch copy of
the bound node tree with `data/` materialized as a real in-tree directory and
recomputes the pinned digests and the driver/controller preconditions for both
the current (external symlink) tree and the materialized copy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REMOTE_NAME = "d3c-attempt6-diag-20261214a"


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_hash(payload: Any) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def git(path: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(path), *args], text=True).strip()


def walk_special(root: Path) -> dict[str, Any]:
    symlinks: list[dict[str, Any]] = []
    hardlinked: list[dict[str, Any]] = []
    files = 0
    dirs = 0
    total_bytes = 0
    root_resolved = root.resolve()
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(dirpath)
        dirs += 1
        for name in list(dirnames) + list(filenames):
            path = current / name
            info = path.lstat()
            rel = path.relative_to(root).as_posix()
            if stat.S_ISLNK(info.st_mode):
                target = os.readlink(path)
                try:
                    resolved = str(path.resolve(strict=True))
                    unresolvable = None
                except Exception as exc:  # noqa: BLE001
                    resolved = None
                    unresolvable = f"{type(exc).__name__}: {exc}"
                if resolved is None:
                    escaping = None
                else:
                    escaping = not (resolved == str(root_resolved) or resolved.startswith(str(root_resolved) + os.sep))
                symlinks.append({"path": rel, "target": target, "resolved": resolved,
                                 "unresolvable": unresolvable, "escapes_tree": escaping})
            elif stat.S_ISREG(info.st_mode):
                files += 1
                total_bytes += info.st_size
                if info.st_nlink > 1:
                    hardlinked.append({"path": rel, "nlink": info.st_nlink})
    return {"files": files, "dirs": dirs, "bytes": total_bytes,
            "symlinks": sorted(symlinks, key=lambda r: r["path"]),
            "hardlinked_files": sorted(hardlinked, key=lambda r: r["path"])}


def data_manifest_check(manifest_path: Path) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text())
    rows = {}
    ok = True
    for name, expected in sorted(manifest.get("files", {}).items()):
        path = manifest_path.parent / name
        if not path.is_file() or path.is_symlink():
            rows[name] = {"present": False, "matches": False}
            ok = False
            continue
        digest = sha256_file(path)
        size = path.stat().st_size
        matched = digest == expected.get("sha256") and size == expected.get("bytes")
        rows[name] = {"present": True, "sha256": digest, "bytes": size,
                      "expected_sha256": expected.get("sha256"), "matches": matched}
        ok = ok and matched
    return {"path": str(manifest_path), "file_sha256": sha256_file(manifest_path),
            "files": rows, "all_files_match": ok}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", default="/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-04c/paper")
    ap.add_argument("--harness", default="/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-04c/harness")
    ap.add_argument("--launch-binding", default="/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch05")
    ap.add_argument("--node-dir", default="/home/dowling/r1_tracks/d3c_smoke_20261213a/node/mlgym_fmnist")
    ap.add_argument("--node-spec", default="/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/node_spec.json")
    ap.add_argument("--dataset-manifest", default="/home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist/data_manifest.json")
    ap.add_argument("--out", default="/home/dowling/r1_tracks/d3c_attempt6_diag_20261214a")
    ap.add_argument("--remote-name", default=REMOTE_NAME)
    args = ap.parse_args()

    paper = Path(args.paper).resolve()
    harness = Path(args.harness).resolve()
    binding = Path(args.launch_binding).resolve()
    node_dir = Path(args.node_dir).resolve()
    node_spec_path = Path(args.node_spec).resolve()
    dataset_manifest = Path(args.dataset_manifest).resolve()
    out = Path(args.out).resolve()
    if out.exists():
        print(f"STOP: output root already exists: {out}", file=sys.stderr)
        return 2

    os.makedirs(out, exist_ok=False)
    for src, name in ((node_spec_path, "node_spec.json"),
                      (dataset_manifest, "dataset_manifest.json"),
                      (binding / "launch-05.json", "launch-05.json"),
                      (binding / "runtime-05.json", "runtime-05.json"),
                      (binding / "prior-attempts-v5.json", "prior-attempts-v5.json")):
        if src.is_file():
            shutil.copy2(src, out / name)

    log_lines: list[str] = []

    def log(message: str) -> None:
        line = f"[{utcnow()}] {message}"
        print(line, flush=True)
        log_lines.append(line)

    log(f"remote-name={args.remote_name} task=compute/20261213-10 host={os.uname().nodename}")
    log(f"started_utc={utcnow()}")
    log(f"paper={paper} head={git(paper, 'rev-parse', 'HEAD')} status={git(paper, 'status', '--porcelain')!r}")
    log(f"harness={harness} head={git(harness, 'rev-parse', 'HEAD')} status={git(harness, 'status', '--porcelain')!r}")

    os.environ["AR_HARNESS_ROOT"] = str(harness)
    sys.path.insert(0, str(harness / "src"))
    sys.path.insert(0, str(paper))
    from r1.c3 import d3c_smoke as S
    from autoresearch.trackg import node_template as NT
    from autoresearch.trackg import controller_v2_diff as C
    from autoresearch.trackg import isolation as I

    node_spec_obj = json.loads(node_spec_path.read_text())
    spec = NT.TrackGNodeSpec.from_mapping(node_spec_obj)
    runtime = json.loads((binding / "runtime-05.json").read_text())
    launch = json.loads((binding / "launch-05.json").read_text())

    def tree_facts(root: Path, label: str) -> dict[str, Any]:
        facts: dict[str, Any] = {"label": label, "path": str(root)}
        facts["symlinks"] = walk_special(root)
        try:
            digest, manifest = S._node_code_manifest(root)
            facts["node_code_manifest_sha256"] = digest
            facts["node_code_manifest_counts"] = {
                "files": len([v for v in manifest["files"].values() if v.get("type") == "file"]),
                "symlinks": len([v for v in manifest["files"].values() if v.get("type") == "symlink"]),
                "dirs": len(manifest["dirs"]),
            }
        except Exception as exc:  # noqa: BLE001
            facts["node_code_manifest_error"] = f"{type(exc).__name__}: {exc}"
        try:
            frozen = I.frozen_file_hashes(root, spec.frozen_paths)
            facts["frozen_file_hashes_count"] = len(frozen)
            facts["frozen_file_hashes_canonical_sha256"] = canonical_hash(frozen)
            facts["frozen_file_hashes"] = frozen
            facts["frozen_data_entry"] = frozen.get("data")
            facts["frozen_data_entries"] = sorted(
                k for k in frozen if k == "data" or k.startswith("data/"))
        except Exception as exc:  # noqa: BLE001
            facts["frozen_file_hashes_error"] = f"{type(exc).__name__}: {exc}"
        try:
            snap = C.pin_tree(root)
            facts["controller_pin_tree_sha256"] = snap.sha256
            facts["controller_pin_tree_manifest_entries"] = len(snap.manifest)
        except Exception as exc:  # noqa: BLE001
            facts["controller_pin_tree_error"] = f"{type(exc).__name__}: {exc}"
        try:
            dm = data_manifest_check(root / "data" / "data_manifest.json")
            facts["in_tree_data_manifest"] = dm
        except Exception as exc:  # noqa: BLE001
            facts["in_tree_data_manifest_error"] = f"{type(exc).__name__}: {exc}"
        try:
            runtime_probe = {"node_dir": str(root)}
            S._validate_staged_node_tree(runtime_probe)
            facts["driver_validate_staged_node_tree"] = {"pass": True}
        except Exception as exc:  # noqa: BLE001
            facts["driver_validate_staged_node_tree"] = {
                "pass": False, "error_type": type(exc).__name__, "error": str(exc)}
        return facts

    summary: dict[str, Any] = {
        "schema": "d3c_attempt6_symlink_diag/v1",
        "task": "compute/20261213-10",
        "remote_name": args.remote_name,
        "engineering_only": True,
        "no_lease": True,
        "no_gpu": True,
        "no_llm": True,
        "started_utc": utcnow(),
        "host": os.uname().nodename,
        "paths": {
            "paper": str(paper), "harness": str(harness), "launch_binding": str(binding),
            "node_dir": str(node_dir), "node_spec": str(node_spec_path),
            "dataset_manifest": str(dataset_manifest), "out": str(out),
        },
        "commits": {
            "paper_head": git(paper, "rev-parse", "HEAD"),
            "paper_status": git(paper, "status", "--porcelain"),
            "harness_head": git(harness, "rev-parse", "HEAD"),
            "harness_status": git(harness, "status", "--porcelain"),
        },
        "launch_spec": {
            "launch_id": launch.get("launch_id"),
            "attempt": launch.get("attempt"),
            "arms": launch.get("arms"),
            "nodes": launch.get("nodes"),
            "instance_seeds": launch.get("instance_seeds"),
            "node_spec_sha256": launch.get("node_spec_sha256"),
            "pins": launch.get("pins"),
        },
        "node_spec": {
            "file_sha256": sha256_file(node_spec_path),
            "canonical_raw_sha256": spec.raw_sha256,
            "matches_launch_pin": spec.raw_sha256 == launch.get("pins", {}).get("node_spec_sha256", launch.get("node_spec_sha256", {}).get("mlgym_fmnist")),
            "frozen_paths": list(spec.frozen_paths),
        },
        "dataset": {
            "manifest_sha256": sha256_file(dataset_manifest),
            "matches_launch_pin": sha256_file(dataset_manifest) == launch.get("pins", {}).get("dataset"),
            "manifest_check": data_manifest_check(dataset_manifest),
        },
        "bound_symlinks_only_data": None,
        "current": None,
        "materialized_variant": None,
    }

    log("computing current tree facts (read-only)")
    current = tree_facts(node_dir, "current_external_symlink")
    summary["current"] = current
    symlinks = current["symlinks"]["symlinks"]
    summary["bound_symlinks_only_data"] = (
        len(symlinks) == 1 and symlinks[0]["path"] == "data" and
        symlinks[0]["escapes_tree"] is True and
        current["symlinks"]["hardlinked_files"] == [])
    log(f"current start_code={current.get('node_code_manifest_sha256')} "
        f"pin_tree={current.get('controller_pin_tree_sha256', current.get('controller_pin_tree_error'))} "
        f"driver_validate={current.get('driver_validate_staged_node_tree')}")
    log(f"current symlinks={json.dumps(symlinks, sort_keys=True)}")
    log(f"current hardlinked_files={current['symlinks']['hardlinked_files']}")

    resolved_data = (node_dir / "data").resolve()
    variant_root = out / "variants" / "materialized" / "node" / "mlgym_fmnist"
    variant_root.parent.mkdir(parents=True, exist_ok=False)
    log(f"building scratch materialized variant at {variant_root} from {node_dir} (symlinks preserved)")
    shutil.copytree(node_dir, variant_root, symlinks=True)
    variant_data = variant_root / "data"
    if not variant_data.is_symlink():
        raise RuntimeError("variant copy did not preserve the data symlink before materialization")
    variant_data.unlink()
    log(f"copying resolved data dir {resolved_data} -> {variant_data} (cp -a semantics)")
    shutil.copytree(resolved_data, variant_data, symlinks=True)
    log("computing materialized variant facts")
    variant = tree_facts(variant_root, "materialized_in_tree_data")
    summary["materialized_variant"] = variant
    log(f"variant start_code={variant.get('node_code_manifest_sha256')} "
        f"pin_tree={variant.get('controller_pin_tree_sha256', variant.get('controller_pin_tree_error'))} "
        f"driver_validate={variant.get('driver_validate_staged_node_tree')}")
    log(f"variant symlinks={json.dumps(variant['symlinks']['symlinks'], sort_keys=True)}")
    log(f"variant hardlinked_files={variant['symlinks']['hardlinked_files']}")

    summary["comparison"] = {
        "node_spec_canonical_unchanged": summary["node_spec"]["canonical_raw_sha256"] == spec.raw_sha256,
        "start_code_unchanged": current.get("node_code_manifest_sha256") == variant.get("node_code_manifest_sha256"),
        "start_code_current": current.get("node_code_manifest_sha256"),
        "start_code_materialized": variant.get("node_code_manifest_sha256"),
        "start_code_pin": launch.get("pins", {}).get("start_code"),
        "start_code_current_matches_pin": current.get("node_code_manifest_sha256") == launch.get("pins", {}).get("start_code"),
        "start_code_materialized_matches_pin": variant.get("node_code_manifest_sha256") == launch.get("pins", {}).get("start_code"),
        "dataset_manifest_unchanged": summary["dataset"]["manifest_sha256"] == sha256_file(variant_root / "data" / "data_manifest.json"),
        "dataset_pin": launch.get("pins", {}).get("dataset"),
        "dataset_manifest_matches_pin": sha256_file(variant_root / "data" / "data_manifest.json") == launch.get("pins", {}).get("dataset"),
        "frozen_file_hashes_changed": current.get("frozen_file_hashes_canonical_sha256") != variant.get("frozen_file_hashes_canonical_sha256"),
        "frozen_canonical_current": current.get("frozen_file_hashes_canonical_sha256"),
        "frozen_canonical_materialized": variant.get("frozen_file_hashes_canonical_sha256"),
        "frozen_current_data_entry": current.get("frozen_data_entry"),
        "frozen_materialized_data_entries": variant.get("frozen_data_entries"),
        "controller_pin_tree_current_error": current.get("controller_pin_tree_error"),
        "controller_pin_tree_materialized_sha256": variant.get("controller_pin_tree_sha256"),
        "driver_validate_current": current.get("driver_validate_staged_node_tree"),
        "driver_validate_materialized": variant.get("driver_validate_staged_node_tree"),
        "snapshot_policy_path": runtime.get("snapshot_policy_path"),
    }

    # Snapshot policy as bound in runtime-05 / launch05 binding.
    policy_candidates = [binding / "snapshot-policy.json"]
    if runtime.get("snapshot_policy_path"):
        policy_candidates.insert(0, Path(runtime["snapshot_policy_path"]))
    policy_info = {}
    for cand in policy_candidates:
        if cand.is_file():
            policy_info = {"path": str(cand), "sha256": sha256_file(cand),
                           "content": json.loads(cand.read_text())}
            shutil.copy2(cand, out / "snapshot-policy.json")
            break
    summary["snapshot_policy"] = policy_info

    summary["finished_utc"] = utcnow()
    (out / "diag-summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    (out / "diag.log").write_text("\n".join(log_lines) + "\n")
    log("DONE")

    files: list[str] = []
    for path in sorted(out.rglob("*")):
        if not path.is_file() or path.name == "SHA256SUMS":
            continue
        rel = path.relative_to(out).as_posix()
        files.append(f"{sha256_file(path)}  {rel}")
    (out / "SHA256SUMS").write_text("\n".join(files) + "\n")
    print("DIAG_SUMMARY " + json.dumps({
        "comparison": summary["comparison"],
        "bound_symlinks_only_data": summary["bound_symlinks_only_data"],
        "nodes": launch.get("nodes"),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
