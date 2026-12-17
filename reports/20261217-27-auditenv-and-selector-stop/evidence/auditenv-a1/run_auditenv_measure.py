#!/home/dwong/anaconda3/bin/python3
"""compute/20261217-27 audit environment measurement (tier 2, scratch, no metric).

Runs one start configuration per T0 task on three engineering seeds with the
released harness_runner, explicit expected_worker, thread caps=1 and the D.3
campaign OpenML data caches. Records only status, wall time, CPU seconds and
survivors; never prints or stores a metric.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import resource
import shutil
import socket
import subprocess
import sys
import time
import uuid
from pathlib import Path

SRC = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
EXPECT_HOST = sys.argv[3]
EXPECT_AFFINITY = None
if len(sys.argv) > 4:
    EXPECT_AFFINITY = json.loads(sys.argv[4])
COMMIT = "7ca6d3a609baa2fd426e26f867c6360ad803cc79"
PIN_ROOT = Path("/work/dwong/pbc-20261216-19-a4")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = "/ceph/dwong/pbc-20261216-16-a4/pydeps"
TASKS = ["digits_mlp", "openml_breast_w", "openml_climate",
         "openml_credit_approval", "openml_ionosphere", "openml_sonar", "tabular_mlp"]
SEEDS = [991001, 991002, 991003]
THREAD_VARS = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS")


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def scan_marker(marker):
    key = f"PB27_AUDITENV_SURV={marker}".encode()
    found = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        if pid == os.getpid():
            continue
        try:
            env = (entry / "environ").read_bytes()
        except OSError:
            continue
        if key in env:
            try:
                cmd = (entry / "cmdline").read_bytes().replace(b"\x00", b" ").decode(errors="replace")[:120]
            except OSError:
                cmd = ""
            found.append({"pid": pid, "cmd": cmd})
    return found


def kill_marker(found):
    for item in found:
        try:
            os.kill(item["pid"], 9)
        except OSError:
            pass


def main():
    if OUT.exists():
        raise SystemExit(f"STOP: output exists: {OUT}")
    OUT.mkdir(parents=True, mode=0o700)
    for p in (str(SRC), str(HARNESS / "src"), PYDEPS):
        if p not in sys.path:
            sys.path.insert(0, p)
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    for key in THREAD_VARS:
        os.environ[key] = "1"
    from r1.c3.d3 import adapter as A
    from r1.c3.d3 import audit as G6
    from r1.c3 import a4_audit_runner as AR
    from r1.c3.d3 import hpo_stage as HS
    from r1.c3.d3.snapshots import config_sha256
    from r1.scripts.c3_env_replay import tree_digest

    host = socket.gethostname().split(".")[0]
    affinity = sorted(os.sched_getaffinity(0))
    if host != EXPECT_HOST:
        raise SystemExit(f"STOP: host {host!r} != expected {EXPECT_HOST!r}")
    if EXPECT_AFFINITY is not None and affinity != sorted(EXPECT_AFFINITY):
        raise SystemExit(f"STOP: affinity {affinity} != expected {EXPECT_AFFINITY}")
    if os.cpu_count() and len(affinity) < 1:
        raise SystemExit("STOP: no CPU affinity")
    result = {
        "task": "compute/20261217-27-auditenv",
        "utc": utc(), "host": host, "affinity": affinity,
        "source_commit": subprocess.check_output(
            ["git", "-C", str(SRC), "rev-parse", "HEAD"], text=True).strip(),
        "source_clean": not subprocess.check_output(
            ["git", "-C", str(SRC), "status", "--porcelain", "--untracked-files=all"], text=True).strip(),
        "harness_commit": subprocess.check_output(
            ["git", "-C", str(HARNESS), "rev-parse", "HEAD"], text=True).strip(),
        "harness_clean": not subprocess.check_output(
            ["git", "-C", str(HARNESS), "status", "--porcelain", "--untracked-files=all"], text=True).strip(),
        "python": sys.executable, "thread_vars": {k: os.environ.get(k) for k in THREAD_VARS},
        "pins_sha256": sha256_file(PIN_ROOT / "pins-full.json"),
        "tasks": [],
    }
    if result["source_commit"] != COMMIT:
        raise SystemExit(f"STOP: source commit {result['source_commit']} != {COMMIT}")
    for key in THREAD_VARS:
        if os.environ.get(key) != "1":
            raise SystemExit(f"STOP: {key} != 1")
    pins = json.loads((PIN_ROOT / "pins-full.json").read_text())
    env = pins["d3"]["route"]["environment"]
    # Worker identity: exact released audit probe.
    worker_probe = HS._probe_audit_python(env["python"])
    if worker_probe["worker_versions"] != env["packages"] or \
            worker_probe["worker_python"] != env["python"] or \
            worker_probe["worker_prefix"] != env["prefix"]:
        raise SystemExit("STOP: worker probe differs from pins d3.route.environment")
    expected_worker = {
        "worker_python": worker_probe["worker_python"],
        "worker_prefix": worker_probe["worker_prefix"],
        "worker_versions": worker_probe["worker_versions"],
        "package_list_sha256": worker_probe["package_list_sha256"],
    }
    result["worker_probe"] = worker_probe
    result["expected_worker"] = expected_worker
    result["released_audit_pins"] = dict(HS.AUDIT_PINS)
    result["pins_route_environment"] = env
    # Caches: D.3 campaign cache root and per-node tree digests.
    cache_root = Path(pins["d3"]["data_cache_root"])
    caches = {}
    for node_dir in sorted(p for p in cache_root.iterdir() if p.is_dir()):
        node = node_dir.name
        data = node_dir / "data_cache"
        if data.is_dir():
            caches[node] = {"path": str(data), "tree_sha256": tree_digest(data),
                            "files": len([x for x in data.rglob("*") if x.is_file()])}
    result["data_cache_root"] = str(cache_root)
    result["data_cache_root_manifest_sha256"] = (
        sha256_file(cache_root / "MANIFEST.json") if (cache_root / "MANIFEST.json").is_file() else None)
    result["data_caches"] = caches
    # Use all six D.3 cache entries; verify each OpenML task in TASKS has one.
    result["cache_staging_rules"] = {}
    for node in TASKS:
        if node.startswith("openml_"):
            if node not in caches:
                raise SystemExit(f"STOP: no D.3 cache for {node}")
            result["cache_staging_rules"][node] = caches[node]
    # Load node specs and start configuration files (unedited start files).
    configs = {}
    for node in TASKS:
        spec = A.load_registered_node(node, repo_root=str(HARNESS))
        src_node = HARNESS / "nodes" / node
        files = {}
        for rel in spec.editable_paths:
            path = src_node / rel
            if not path.is_file():
                raise SystemExit(f"STOP: editable file missing: {node}/{rel}")
            files[rel] = path.read_text()
        configs[node] = (files, spec)
        result.setdefault("start_configs", {})[node] = {
            "editable_paths": list(spec.editable_paths),
            "config_sha256": config_sha256(files),
        }
    # Stage cache exactly from the D.3 campaign cache root with a tree check before and after.
    def make_stage(node):
        if not node.startswith("openml_"):
            return None
        source = cache_root / node / "data_cache"
        want = caches[node]["tree_sha256"]
        def check(path):
            path = Path(path)
            if not path.is_dir() or path.is_symlink() or any(x.is_symlink() for x in path.rglob("*")):
                raise RuntimeError(f"{node}: staged cache is missing or has a symlink")
            got = tree_digest(path)
            if got != want:
                raise RuntimeError(f"{node}: staged cache digest {got} != {want}")
        def stage(node_dir):
            target = Path(node_dir) / "data_cache"
            check(source)
            if target.exists():
                target.rename(Path(node_dir).parent / "harness_data_cache")
            shutil.copytree(source, target)
            check(target)
            return lambda: check(target)
        return stage

    for idx, node in enumerate(TASKS):
        files, spec = configs[node]
        task_entry = {"task": node, "seeds": SEEDS, "fits": []}
        scratch_root = OUT / "fit-scratch" / node
        scratch_root.mkdir(parents=True, mode=0o700)
        stage = make_stage(node)
        runner = G6.harness_runner(scratch_root, prepare_cache=stage,
                                   expected_worker=expected_worker)
        for seed in SEEDS:
            marker = "a-" + uuid.uuid4().hex
            os.environ["PB27_AUDITENV_SURV"] = marker
            t0 = time.monotonic()
            try:
                outcome = AR._run_fit_in_group(
                    G6.audit_config, (node, files, (seed,), runner, None), {}, 600.0)
                kind = outcome.get("kind")
                cpu = float(outcome.get("cpu_seconds") or 0.0)
                err = None
            except BaseException as exc:  # noqa: BLE001
                kind = "error"
                cpu = None
                err = f"{type(exc).__name__}: {str(exc)[:300]}"
            wall = time.monotonic() - t0
            surv = scan_marker(marker)
            if surv:
                kill_marker(surv)
            del os.environ["PB27_AUDITENV_SURV"]
            task_entry["fits"].append({
                "seed": seed, "status": kind, "error": err,
                "wall_seconds": round(wall, 4),
                "cpu_seconds": None if cpu is None else round(cpu, 6),
                "survivors": len(surv),
            })
            print(json.dumps({"task": node, "seed": seed, "status": kind,
                              "wall_seconds": round(wall, 3),
                              "cpu_seconds": None if cpu is None else round(cpu, 3),
                              "survivors": len(surv)}, sort_keys=True), flush=True)
            if kind != "ok":
                result["tasks"].append(task_entry)
                result["stopped_task"] = node
                result["stopped_seed"] = seed
                result["finished_utc"] = utc()
                (OUT / "result.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
                return 2
        ok_fits = [f for f in task_entry["fits"] if f["status"] == "ok"]
        cpu_total = math.fsum(f["cpu_seconds"] for f in ok_fits)
        wall_total = math.fsum(f["wall_seconds"] for f in ok_fits)
        n = len(ok_fits)
        task_entry["cpu_seconds_total"] = round(cpu_total, 6)
        task_entry["wall_seconds_total"] = round(wall_total, 6)
        task_entry["cpu_seconds_mean_per_fit"] = round(cpu_total / n, 6) if n else None
        task_entry["wall_seconds_mean_per_fit"] = round(wall_total / n, 6) if n else None
        task_entry["projected_240_fits_cpu_seconds"] = round(cpu_total / n * 240.0, 3) if n else None
        task_entry["projected_240_fits_wall_seconds"] = round(wall_total / n * 240.0, 3) if n else None
        result["tasks"].append(task_entry)
        (OUT / "result.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    means = [t["cpu_seconds_mean_per_fit"] for t in result["tasks"]]
    overall_mean = math.fsum(means) / len(means)
    result["overall_cpu_seconds_mean_per_fit"] = round(overall_mean, 6)
    result["projected_1680_fits_cpu_seconds"] = round(overall_mean * 1680.0, 3)
    result["projected_1680_fits_cpu_hours"] = round(overall_mean * 1680.0 / 3600.0, 6)
    result["audit_cpu_budget_hours"] = 4.3
    result["under_budget"] = overall_mean * 1680.0 / 3600.0 < 4.3
    result["finished_utc"] = utc()
    (OUT / "result.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    print("ALL_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
