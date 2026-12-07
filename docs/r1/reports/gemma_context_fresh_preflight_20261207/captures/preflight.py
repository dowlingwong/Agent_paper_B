#!/usr/bin/env python3
"""Exp 3 isolation preflight: read-only checks before collection is admitted."""
import argparse, fcntl, hashlib, json, os, platform, subprocess, sys
from pathlib import Path


def sha(path):
    with Path(path).open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def sh(*cmd):
    return subprocess.check_output(cmd, text=True).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--spec-sha256", required=True)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--harness", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--data-sha256", required=True)
    ap.add_argument("--original-manifest", required=True)
    ap.add_argument("--worker-gpu", required=True)
    ap.add_argument("--server-gpus", nargs="+", required=True)
    ap.add_argument("--cgroup", required=True)
    ap.add_argument("--lock", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--env-out", required=True)
    args = ap.parse_args()

    checks = {}
    def check(name, ok, detail=None):
        checks[name] = {"pass": bool(ok), "detail": detail}

    spec = json.loads(Path(args.spec).read_bytes())
    check("spec_sha256", sha(args.spec) == args.spec_sha256, sha(args.spec))
    sys.path.insert(0, args.repo)
    from r1.scripts.qwen4_cifar_pilot import check_namespaces
    try:
        n = check_namespaces(spec)
        check("seed_namespace", n == 729, f"{n} distinct unassigned seeds")
    except Exception as exc:
        check("seed_namespace", False, f"{type(exc).__name__}: {exc}")

    data = Path(args.data)
    files = sorted(p.name for p in data.iterdir())
    check("data_only_training_arrays", files == ["data_manifest.json", "train_x.npy", "train_y.npy"] and
          not any(p.is_symlink() for p in data.iterdir()), files)
    check("data_manifest_sha256", sha(data / "data_manifest.json") == args.data_sha256,
          sha(data / "data_manifest.json"))
    check("original_manifest_sha256", sha(args.original_manifest) == spec["baseline_data_manifest_sha256"],
          sha(args.original_manifest))
    stray = []
    for p in Path(args.repo).rglob("*"):
        if p.name in ("test_x.npy", "test_y.npy"):
            stray.append(str(p))
    check("no_cifar_test_arrays", not stray, stray[:5])

    harness = Path(args.harness)
    git = lambda *a: sh("git", "-C", str(harness), *a)
    check("harness_head", git("rev-parse", "HEAD") == spec["harness_base"], git("rev-parse", "HEAD"))
    check("harness_patch_files", sorted(git("diff", "--name-only", "HEAD").splitlines()) == sorted(spec["patched_files"]),
          git("diff", "--name-only", "HEAD").splitlines())
    patched = {name: sha(harness / name) for name in spec["patched_files"]}
    check("harness_patched_hashes", patched == spec["patched_files"], patched)
    check("baseline_train_sha256", sha(harness / "nodes/mlab_cifar10/train.py") == spec["baseline_train_sha256"],
          sha(harness / "nodes/mlab_cifar10/train.py"))

    gpus = {}
    for line in sh("nvidia-smi", "--query-gpu=index,uuid,name,driver_version,memory.total",
                   "--format=csv,noheader").splitlines():
        idx, uuid, name, driver, mem = [x.strip() for x in line.split(",")]
        gpus[idx] = {"uuid": uuid, "name": name, "driver": driver, "memory_total": mem}
    procs = {}
    for line in sh("nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory,process_name",
                   "--format=csv,noheader").splitlines():
        uuid, pid, mem, name = [x.strip() for x in line.split(",")]
        procs.setdefault(uuid, []).append({"pid": int(pid), "memory_mib": int(mem.replace(" MiB", "")), "process": name})
    worker = args.worker_gpu
    check("worker_gpu_class", gpus.get(worker, {}).get("name") == spec["gpu_model"], gpus.get(worker))
    check("worker_gpu_empty", not procs.get(gpus[worker]["uuid"]), procs.get(gpus[worker]["uuid"], []))
    server_details = {}
    for idx in args.server_gpus:
        uuid = gpus[idx]["uuid"]
        server_details[idx] = {"uuid": uuid, "name": gpus[idx]["name"], "processes": procs.get(uuid, [])}
    check("server_gpus_loaded", all(len(v["processes"]) == 1 for v in server_details.values()), server_details)
    check("server_gpus_distinct", all(gpus[i]["uuid"] != gpus[worker]["uuid"] for i in args.server_gpus),
          {i: gpus[i]["uuid"] for i in args.server_gpus})

    lock = Path(args.lock)
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock_free = None
    with lock.open("a") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fh, fcntl.LOCK_UN)
            lock_free = True
        except BlockingIOError:
            lock_free = False
    check("worker_lock_free", lock_free, str(lock))

    cg = Path(args.cgroup)
    check("cgroup_parent", (cg / "cgroup.procs").is_file() and (cg / "cgroup.controllers").is_file(),
          str(cg))
    memmax = (cg / "memory.max").read_text().strip() if (cg / "memory.max").is_file() else None
    check("cgroup_memory_limit", memmax not in (None, "max"), memmax)

    python = sys.executable
    env = {
        "schema": "qwen4-cifar10-worker-environment/1",
        "utc": subprocess.check_output(["date", "-u", "+%FT%TZ"], text=True).strip(),
        "hostname": platform.node(),
        "kernel": platform.release(),
        "platform": platform.platform(),
        "python": python,
        "python_version": platform.python_version(),
        "torch": subprocess.check_output([python, "-c", "import torch;print(torch.__version__)"], text=True).strip(),
        "numpy": subprocess.check_output([python, "-c", "import numpy;print(numpy.__version__)"], text=True).strip(),
        "harness_commit": git("rev-parse", "HEAD"),
        "patched_files": patched,
        "data_manifest_sha256": sha(data / "data_manifest.json"),
        "worker_gpu": gpus[worker],
        "cgroup": str(cg),
        "cgroup_memory_max": memmax,
        "cpu_affinity": sorted(os.sched_getaffinity(0)),
        "models": spec["arms"],
    }
    Path(args.env_out).write_text(json.dumps(env, indent=2, sort_keys=True) + "\n")
    record = {
        "schema": "qwen4-cifar10-isolation-preflight/1",
        "utc": env["utc"],
        "pass": all(c["pass"] for c in checks.values()),
        "checks": checks,
        "worker_gpu": gpus[worker],
        "server_gpus": server_details,
        "cgroup": str(cg),
        "spec_sha256": sha(args.spec),
        "worker_environment_sha256": sha(args.env_out),
        "python": python,
    }
    Path(args.out).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"pass": record["pass"], "checks": {k: v["pass"] for k, v in checks.items()},
                      "preflight_sha256": sha(args.out),
                      "worker_environment_sha256": record["worker_environment_sha256"]}, indent=2))
    return 0 if record["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
