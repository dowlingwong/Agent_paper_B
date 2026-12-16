#!/home/dwong/anaconda3/bin/python3
"""Seven-task default-configuration reproduction check through LocalWorker + pinned harness.

Runs the published development noise records' c0 joint seed pairs for the seven
primary T0 tasks.  In `frozen` mode the worker `python3` must resolve to the
frozen worker venv; in `old` mode it resolves to the old packet anaconda python.
No study prompt, campaign, model call, audit or tuning is involved.
"""
from __future__ import annotations

import argparse
import dataclasses
import datetime
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path("/ceph/dwong/pbc-20261216-16-a4")
SRC = ROOT / "src"
HARNESS = ROOT / "harness"
DATA_CACHE_ROOT = "/work/dwong/screen_fix_20261127/data_cache_20261127T134927Z"
PRIMARY_TASKS = [
    "digits_mlp",
    "tabular_mlp",
    "openml_breast_w",
    "openml_climate",
    "openml_credit_approval",
    "openml_ionosphere",
    "openml_sonar",
]
SEEDS_PER_TASK = 3
SUMMARY_REL = "results/r1/noise/D28_REPAIR_20261027/summary.json"
SUMMARY_SHA = "3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310"

# Import the pinned harness before clearing PYTHONPATH from the child env.
sys.path.insert(0, str(HARNESS / "src"))
from autoresearch.manager.base import ManagerProposal  # noqa: E402
from autoresearch.nodes.registry import load_registered_node  # noqa: E402
from autoresearch.worker.local_worker import LocalWorker  # noqa: E402

# LocalWorker subprocesses inherit os.environ; strip PYTHONPATH so the frozen
# worker venv alone supplies the four worker packages (old mode: anaconda alone).
os.environ.pop("PYTHONPATH", None)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iso_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def published_sources():
    summary_path = SRC / SUMMARY_REL
    if sha256_file(summary_path) != SUMMARY_SHA:
        raise SystemExit(f"published noise summary sha differs: {sha256_file(summary_path)}")
    summary = json.loads(summary_path.read_text())
    mapping = {}
    for name, entry in summary["sources"].items():
        p = entry["path"]
        runs_rel = p[:-len("summary.json")] + "runs.jsonl" if p.endswith("summary.json") else p.rstrip("/") + "/runs.jsonl"
        runs_path = SRC / runs_rel
        if not runs_path.is_file():
            raise SystemExit(f"source runs.jsonl missing: {runs_rel}")
        actual_sha = sha256_file(runs_path)
        if entry.get("runs_sha256") and actual_sha != entry["runs_sha256"]:
            raise SystemExit(f"{runs_rel}: runs_sha256 differs from summary source")
        for node in entry["nodes"]:
            if node in PRIMARY_TASKS:
                if node in mapping:
                    raise SystemExit(f"duplicate source mapping for {node}")
                mapping[node] = {
                    "source": name,
                    "path": runs_rel,
                    "sha256": actual_sha,
                    "summary_runs_sha256": entry.get("runs_sha256"),
                    "summary_path": str(summary_path),
                    "summary_sha256": SUMMARY_SHA,
                }
    missing = [t for t in PRIMARY_TASKS if t not in mapping]
    if missing:
        raise SystemExit(f"tasks without source runs.jsonl: {missing}")
    mapping["_summary"] = {"path": SUMMARY_REL, "sha256": SUMMARY_SHA, "description": summary.get("description")}
    return mapping


def pick_rows(task: str, source: dict, n: int):
    path = SRC / source["path"]
    rows = []
    seen = set()
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("node") != task or row.get("config") != "c0" or row.get("condition") != "joint":
            continue
        if row.get("success") is not True:
            continue
        ts, ss = row.get("train_seed"), row.get("split_seed")
        if not isinstance(ts, int) or not isinstance(ss, int) or ts <= 0 or ss <= 0:
            continue
        key = (ts, ss)
        if key in seen:
            continue
        seen.add(key)
        rows.append(row)
    rows.sort(key=lambda r: (r["train_seed"], r["split_seed"]))
    if len(rows) < n:
        raise SystemExit(f"{task}: only {len(rows)} published c0 joint seed pairs")
    return rows[:n]


def prepare_node(task: str, dest: Path):
    src_node = HARNESS / "nodes" / task
    if not src_node.is_dir():
        raise RuntimeError(f"harness node tree missing: {src_node}")
    shutil.copytree(src_node, dest, ignore=shutil.ignore_patterns("__pycache__", ".autoresearch_artifacts"))
    if task.startswith("openml_"):
        cache = dest / "data_cache"
        if cache.is_dir():
            return
        root = Path(DATA_CACHE_ROOT)
        candidates = [root / task / "data_cache", root / "data_cache", src_node / "data_cache"]
        chosen = next((c for c in candidates if c.is_dir() and c != cache), None)
        if chosen is None:
            raise RuntimeError(f"{task}: no data_cache under {[str(c) for c in candidates]}")
        shutil.copytree(chosen, cache)


def no_edit_proposal(spec):
    return ManagerProposal(
        manager_mode="e1_pilot",
        proposal_summary="no edit",
        proposal_rationale="",
        target_files=spec.editable_paths,
        objective="Run the current configuration; no change.",
    )


def worker_probe(out: Path):
    import importlib.metadata as md
    spec0 = load_registered_node("digits_mlp", repo_root=HARNESS)
    spec = dataclasses.replace(spec0, name="worker_probe", run_command="python3 probe.py",
                               editable_paths=("probe.py",), editable_symbols=())
    work = out / "_worker_probe"
    work.mkdir(parents=True, exist_ok=False)
    node_dir = work / "node"
    node_dir.mkdir()
    probe = node_dir / "probe.py"
    probe.write_text(
        "import importlib.metadata as md, json, os, sys\n"
        "versions = {n: md.version(n) for n in ('scikit-learn','numpy','pandas','scipy')}\n"
        "print('WORKER_PROBE=' + json.dumps({'sys_executable': sys.executable, "
        "'realpath': os.path.realpath(sys.executable), 'python_version': sys.version.split()[0], "
        "'versions': versions, 'path': os.environ.get('PATH'), 'pythonpath': os.environ.get('PYTHONPATH')}, sort_keys=True))\n"
        "print('val_score: 0.000000')\n",
        encoding="utf-8",
    )
    worker = LocalWorker(node_root=node_dir, artifact_dir=work / "art", timeout_seconds=120)
    res = worker.run_trial_at_seed(no_edit_proposal(spec), spec, 1, train_seed=123, split_seed=123)
    log_path = Path(res.raw_log_ref)
    text = log_path.read_text(encoding="utf-8") if log_path.is_file() else ""
    line = next((x for x in text.splitlines() if x.startswith("WORKER_PROBE=")), None)
    if line is None:
        return {"ok": False, "error": "no WORKER_PROBE line", "log": text, "success": res.success,
                "failure": res.failure_message}
    info = json.loads(line[len("WORKER_PROBE="):])
    info["ok"] = bool(res.success)
    info["failure"] = res.failure_message
    info["log_sha256"] = sha256_file(log_path) if log_path.is_file() else None
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("frozen", "old"), required=True)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    out = args.out
    if out.exists():
        raise SystemExit(f"refusing existing output directory {out}")
    out.mkdir(parents=True, mode=0o700)
    started = time.time()
    result = {
        "schema": "paperb_a4_worker_repro_check/v1",
        "mode": args.mode,
        "tier": 2,
        "engineering": True,
        "task": "compute/20261216-16",
        "started_utc": iso_now(),
        "status": "STARTED",
        "command": list(sys.argv),
        "sys_executable": sys.executable,
        "realpath": os.path.realpath(sys.executable),
        "path": os.environ.get("PATH", ""),
        "pythonpath_in_process_after_clear": os.environ.get("PYTHONPATH"),
        "data_cache_root": DATA_CACHE_ROOT,
        "source_root": str(SRC),
        "harness_root": str(HARNESS),
        "summary_sha256": SUMMARY_SHA,
    }
    try:
        sources = published_sources()
        result["sources"] = sources
        result["worker_probe"] = worker_probe(out)
        result["rows"] = []
        all_equal = True
        failures = []
        for task in PRIMARY_TASKS:
            source = sources[task]
            chosen = pick_rows(task, source, SEEDS_PER_TASK)
            spec = load_registered_node(task, repo_root=HARNESS)
            for index, pub in enumerate(chosen):
                ts, ss = int(pub["train_seed"]), int(pub["split_seed"])
                cfg = pub["config"]
                work = out / "work" / task / f"s{ts}-s{ss}"
                work.mkdir(parents=True, exist_ok=False)
                node_dir = work / "node"
                prepare_node(task, node_dir)
                proposal = no_edit_proposal(spec)
                worker = LocalWorker(node_root=node_dir, artifact_dir=work / "art", timeout_seconds=600)
                t0 = time.monotonic()
                res = worker.run_trial_at_seed(proposal, spec, 1, train_seed=ts, split_seed=ss)
                wall = time.monotonic() - t0
                metric = res.parsed_metrics.get(spec.metric_name)
                log_path = Path(res.raw_log_ref) if res.raw_log_ref else None
                log_text = log_path.read_text(encoding="utf-8") if log_path and log_path.is_file() else ""
                published = float(pub["metric"])
                if metric is None:
                    equal = False
                    got_s = None
                    diff = None
                else:
                    equal = f"{float(metric):.6f}" == f"{published:.6f}"
                    got_s = f"{float(metric):.6f}"
                    diff = abs(float(metric) - published)
                if not equal:
                    all_equal = False
                if not res.success:
                    failures.append({"node": task, "train_seed": ts, "split_seed": ss,
                                     "failure": res.failure_message})
                row = {
                    "node": task, "index": index, "config": cfg, "condition": "joint",
                    "train_seed": ts, "split_seed": ss,
                    "metric_name": spec.metric_name,
                    "published_metric": published,
                    "published_metric_6": f"{published:.6f}",
                    "got_metric": metric,
                    "got_metric_6": got_s,
                    "abs_diff": diff,
                    "equal_at_published_precision": bool(equal),
                    "success": bool(res.success),
                    "failure": res.failure_message,
                    "changed_files": list(res.changed_files),
                    "wall_seconds": wall,
                    "log_sha256": sha256_file(log_path) if log_path and log_path.is_file() else None,
                    "log_tail": log_text.splitlines()[-4:],
                    "source_path": source["path"],
                    "source_sha256": source["sha256"],
                }
                result["rows"].append(row)
                print(json.dumps(row, sort_keys=True), flush=True)
        result["summary"] = {
            "tasks": PRIMARY_TASKS,
            "rows_total": len(result["rows"]),
            "rows_equal": sum(1 for r in result["rows"] if r["equal_at_published_precision"]),
            "rows_differ": sum(1 for r in result["rows"] if not r["equal_at_published_precision"]),
            "rows_failed": sum(1 for r in result["rows"] if not r["success"]),
            "failures": failures,
            "all_equal": bool(all_equal and not failures),
            "seeds_per_task": SEEDS_PER_TASK,
        }
        if args.mode == "frozen":
            result["status"] = "PASS" if result["summary"]["all_equal"] else "STOP"
        else:
            result["status"] = "RECORD"
        result["ended_utc"] = iso_now()
        result["wall_seconds"] = time.time() - started
        (out / "result.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps({"mode": args.mode, "status": result["status"], "summary": result["summary"],
                          "worker_probe": result["worker_probe"], "out": str(out),
                          "wall_seconds": result["wall_seconds"]}, sort_keys=True), flush=True)
        return 0 if result["status"] in ("PASS", "RECORD") else 2
    except BaseException as exc:
        result["status"] = "STOP"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["ended_utc"] = iso_now()
        result["wall_seconds"] = time.time() - started
        (out / "result.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps({"mode": args.mode, "status": "STOP", "error": result["error"], "out": str(out)}, sort_keys=True), flush=True)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
