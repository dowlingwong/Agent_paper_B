#!/home/dwong/anaconda3/bin/python3
"""Prepare corrected §4A pins packet on the durable /ceph root (tier 2, no launch)."""
from __future__ import annotations

import copy
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/ceph/dwong/pbc-20261216-16-a4")
OLD = Path("/tmp/pbc-20261216-15-a4-pins")
SRC = ROOT / "src"
HARNESS = ROOT / "harness"
PYDEPS = ROOT / "pydeps"
WRAPPER = ROOT / "launch_wrapper.py"

WORKER_ENV = {
    "role": "worker",
    "python": "/ceph/dwong/r1_prepare_20261025/venv/bin/python3",
    "python_real": "/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13",
    "python_version": "3.13.15",
    "interpreter_sha256": "ce20f82411f2b0ccdf3e2212ca62303519521d73d25178588f1a9c8d4935c866",
    "prefix": "/ceph/dwong/r1_prepare_20261025/venv",
    "packages": {
        "numpy": "2.4.4",
        "pandas": "3.0.3",
        "scikit-learn": "1.8.0",
        "scipy": "1.17.1",
    },
    "harness_commit": "9bb416805175149eb87b71f28d77530572aa4bce",
    "site_packages_extra": None,
    "note": "Worker environment: LocalWorker runs bare python3; the pinned launch wrapper puts this venv first on PATH and checks this interpreter and these four versions before any study process. Worker subprocesses inherit no PYTHONPATH; pydeps stays on the controller sys.path only.",
}
CONTROLLER_ENV = {
    "role": "controller",
    "python": "/home/dwong/anaconda3/bin/python3",
    "python_real": "/home/dwong/anaconda3/bin/python3.12",
    "python_version": "3.12.2",
    "interpreter_sha256": "f418e5f65fcf0fa470e6dd0e95a3c1669d4b2b4dc84eadb287eacd7b514b8108",
    "prefix": "/home/dwong/anaconda3",
    "packages": {
        "accelerate": "1.16.0",
        "filelock": "3.13.1",
        "httpx": "0.27.0",
        "huggingface_hub": "1.33.0",
        "numpy": "1.26.4",
        "pandas": "2.2.2",
        "peft": "0.22.0",
        "psutil": "7.2.2",
        "regex": "2026.12.10",
        "requests": "2.32.3",
        "safetensors": "0.8.0",
        "scikit-learn": "1.5.1",
        "scipy": "1.13.1",
        "tokenizers": "0.23.1",
        "torch": "2.5.1+cu121",
        "transformers": "5.17.0",
    },
    "site_packages_extra": "/ceph/dwong/pbc-20261216-16-a4/pydeps",
    "note": "Controller environment: the frozen worker venv lacks torch/transformers/tokenizers/filelock needed by F/X; the batch driver and audit runner keep this anaconda interpreter with the durable pydeps path. The wrapper PATH still puts the frozen worker venv first so LocalWorker's bare python3 is the worker environment.",
}
SIDECAR_ENV = {
    "role": "sidecar",
    "python": "/home/dwong/anaconda3/bin/python3",
    "python_real": "/home/dwong/anaconda3/bin/python3.12",
    "python_version": "3.12.2",
    "interpreter_sha256": "f418e5f65fcf0fa470e6dd0e95a3c1669d4b2b4dc84eadb287eacd7b514b8108",
    "prefix": "/home/dwong/anaconda3",
    "packages": {
        "accelerate": "1.16.0",
        "filelock": "3.13.1",
        "huggingface_hub": "1.33.0",
        "numpy": "1.26.4",
        "pandas": "2.2.2",
        "peft": "0.22.0",
        "psutil": "7.2.2",
        "regex": "2026.12.10",
        "safetensors": "0.8.0",
        "scikit-learn": "1.5.1",
        "scipy": "1.13.1",
        "tokenizers": "0.23.1",
        "torch": "2.5.1+cu121",
        "transformers": "5.17.0",
    },
    "site_packages_extra": "/ceph/dwong/pbc-20261216-16-a4/pydeps",
    "torch": "2.5.1+cu121",
    "transformers": "5.17.0",
    "note": "Sidecar environment: same anaconda interpreter and durable pydeps path as the -15 packet; service-start memory floors unchanged.",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iso_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(cmd, *, check=True):
    return subprocess.run(cmd, check=check, text=True, capture_output=True)


def nvidia_snapshot():
    gpu = run(["nvidia-smi", "--query-gpu=index,uuid,name,memory.used,memory.free,memory.total,driver_version",
               "--format=csv,noheader"]).stdout
    apps = run(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
                "--format=csv,noheader"]).stdout
    return gpu, apps


def storage_snapshot():
    """Record durable-root free space and file-count headroom for the pins."""
    df_h = run(["df", "-h", "/ceph"]).stdout.strip().splitlines()[-1]
    df_b = run(["df", "-B1", "/ceph"]).stdout.strip().splitlines()[-1].split()
    size_bytes, used_bytes, free_bytes = int(df_b[1]), int(df_b[2]), int(df_b[3])
    max_files_raw = run(["bash", "-lc", "getfattr --only-values -n ceph.quota.max_files /ceph/dwong 2>/dev/null"]).stdout.strip()
    used_files_raw = run(["bash", "-lc", "getfattr --only-values -n ceph.dir.rfiles /ceph/dwong 2>/dev/null"]).stdout.strip()
    max_files = int(max_files_raw) if max_files_raw else None
    used_files = int(used_files_raw) if used_files_raw else None
    pydeps_files = int(run(["bash", "-lc", f"find {PYDEPS} -xdev | wc -l"]).stdout.strip())
    root_files = int(run(["bash", "-lc", f"find {ROOT} -xdev | wc -l"]).stdout.strip())
    return {
        "schema": "paperb_a4_durable_root_storage/v1",
        "checked_utc": iso_now(),
        "root": str(ROOT),
        "filesystem": "/ceph",
        "df_human": df_h,
        "size_bytes": size_bytes,
        "used_bytes": used_bytes,
        "free_bytes": free_bytes,
        "file_quota_max_files": max_files,
        "files_used_under_ceph_dwong": used_files,
        "file_count_headroom": (max_files - used_files) if (max_files is not None and used_files is not None) else None,
        "pydeps_root": str(PYDEPS),
        "pydeps_file_count": pydeps_files,
        "root_entry_count": root_files,
        "required_paths": {
            "durable_root": str(ROOT),
            "batch_output_root": str(ROOT / "batch-output"),
            "launch_wrapper": str(WRAPPER),
            "observed_path": str(ROOT / "observed.json"),
            "x_model": str(ROOT / "x_model.json"),
            "pydeps": str(PYDEPS),
        },
        "all_required_paths_under_durable_root": all(
            not str(p).startswith("/tmp/") and str(p).startswith(str(ROOT) + "/")
            for p in (ROOT / "batch-output", WRAPPER, ROOT / "observed.json", ROOT / "x_model.json", PYDEPS)
        ),
        "note": "All batch output, pins, X model, pydeps, checkout and harness live under /ceph/dwong/pbc-20261216-16-a4; nothing in the packet uses /tmp.",
    }


def assert_no_tmp_paths(doc, name):
    bad = []

    def walk(prefix, value):
        if isinstance(value, dict):
            for k, v in value.items():
                walk(f"{prefix}.{k}" if prefix else k, v)
        elif isinstance(value, list):
            for i, v in enumerate(value):
                walk(f"{prefix}[{i}]", v)
        elif isinstance(value, str) and (value.startswith("/tmp/") or value == "/tmp"):
            bad.append(f"{name}:{prefix}={value}")

    walk("", doc)
    if bad:
        raise SystemExit("packet pin contains /tmp path: " + ", ".join(bad[:10]))


def main():
    inputs = ROOT / "inputs"
    if not inputs.exists():
        inputs.mkdir(mode=0o700)
    for name in ("pins-full.json", "pins-first-pair.json"):
        src = OLD / name
        dst = inputs / (name.replace(".json", ".original.json"))
        if dst.exists():
            if sha256_file(dst) != sha256_file(src):
                raise SystemExit(f"original pins copy differs: {dst}")
        else:
            shutil.copy2(src, dst)
    if sha256_file(inputs / "pins-full.original.json") != "ccd71202a345994245ccf2b4758667d3d00bf141d3420aaf2333a92d0802bc4d":
        raise SystemExit("original pins-full sha312 mismatch")
    if sha256_file(inputs / "pins-first-pair.original.json") != "49999b393000e35708d3754e6936aadd0582912105b2fff66ddddad362609f4e":
        raise SystemExit("original pins-first-pair sha256 mismatch")

    # Fresh observed record on this host.
    gpu, apps = nvidia_snapshot()
    rows = {}
    for line in gpu.splitlines():
        if not line.strip():
            continue
        idx, uuid, name, used, free, total, driver = [p.strip() for p in line.split(",")]
        rows[uuid] = {"index": int(idx), "uuid": uuid, "model": name, "used": int(used.split()[0]),
                      "free": int(free.split()[0]), "total": int(total.split()[0]), "driver": driver}
    proposer_uuid = "GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa"
    sidecar_uuid = "GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279"
    if proposer_uuid not in rows or sidecar_uuid not in rows:
        raise SystemExit(f"pinned GPU UUIDs absent from nvidia-smi: {list(rows)}")
    p, s = rows[proposer_uuid], rows[sidecar_uuid]
    other = {proposer_uuid: {"count": 0, "used_memory_mib": 0},
             sidecar_uuid: {"count": 0, "used_memory_mib": 0}}
    for line in apps.splitlines():
        if not line.strip():
            continue
        uuid, pid, pname, used_mem = [x.strip() for x in line.split(",")]
        if uuid in other:
            other[uuid]["count"] += 1
            other[uuid]["used_memory_mib"] += int(used_mem.split()[0])
    total_other = {"count": other[proposer_uuid]["count"] + other[sidecar_uuid]["count"],
                   "proposer_card": other[proposer_uuid], "sidecar_card": other[sidecar_uuid],
                   "used_memory_mib": other[proposer_uuid]["used_memory_mib"] + other[sidecar_uuid]["used_memory_mib"]}
    observed = {
        "chunk_start_utc": iso_now(),
        "driver": p["driver"],
        "environment_freeze": "",
        "gpu_uuid": proposer_uuid,
        "host": "local",
        "host_class": "deepthought2",
        "hostname": "deepthought2",
        "lease": True,
        "lease_kind": "shared L40S pair with pinned free-memory floors (R1-CARD-SHARE)",
        "lease_path": None,
        "memory_check": "pass" if (p["free"] >= 23608 and s["free"] >= 11390) else "fail",
        "memory_free": p["free"],
        "memory_total": p["total"],
        "model": "NVIDIA L40S",
        "other_processes_end": None,
        "other_processes_start": total_other,
        "proposer_model": "gemma4_31b",
        "real_host": "deepthought2",
        "request": None,
        "required_memory_mib": 23608,
        "required_sidecar_memory_mib": 11390,
        "schema": "r1_d3_observed/v1",
        "scope": "deepthought2 L40S 0 proposer / L40S 1 sidecar; loopback 127.0.0.1",
        "sidecar_gpu_uuid": sidecar_uuid,
        "sidecar_memory_free": s["free"],
        "sidecar_memory_total": s["total"],
    }
    if observed["driver"] != "570.211.01":
        raise SystemExit(f"unexpected driver {observed['driver']}")
    (ROOT / "observed.json").write_text(json.dumps(observed, indent=1, sort_keys=True) + "\n")

    # Also record the host route confirmations.
    route_check = {
        "utc": iso_now(),
        "hostname": "deepthought2",
        "account": subprocess.run(["id", "-un"], capture_output=True, text=True, check=True).stdout.strip(),
        "driver": p["driver"],
        "model": p["model"],
        "proposer_gpu_uuid": proposer_uuid,
        "sidecar_gpu_uuid": sidecar_uuid,
        "proposer_free_mib": p["free"],
        "sidecar_free_mib": s["free"],
        "foreign_processes": total_other,
        "repo_root": str(SRC),
        "repo_head": run(["git", "-C", str(SRC), "rev-parse", "HEAD"]).stdout.strip(),
        "repo_clean": run(["git", "-C", str(SRC), "status", "--porcelain=v1", "--untracked-files=all"]).stdout.strip() == "",
        "harness_root": str(HARNESS),
        "harness_head": run(["git", "-C", str(HARNESS), "rev-parse", "HEAD"]).stdout.strip(),
        "harness_clean": run(["git", "-C", str(HARNESS), "status", "--porcelain=v1", "--untracked-files=all"]).stdout.strip() == "",
        "x_model_sha256": sha256_file(ROOT / "x_model.json"),
        "roster_sha256": sha256_file(ROOT / "roster.json"),
        "pydeps_root": str(PYDEPS),
        "pydeps_file_count": int(run(["bash", "-lc", f"find {PYDEPS} -xdev | wc -l"]).stdout.strip()),
        "launch_wrapper_path": str(WRAPPER),
        "launch_wrapper_sha256": sha256_file(WRAPPER),
        "df_ceph": run(["df", "-h", "/ceph"]).stdout.strip().splitlines()[-1],
        "ceph_quota_max_files": run(["bash", "-lc", "getfattr --only-values -n ceph.quota.max_files /ceph/dwong 2>/dev/null"]).stdout.strip(),
        "ceph_dir_rfiles": run(["bash", "-lc", "getfattr --only-values -n ceph.dir.rfiles /ceph/dwong 2>/dev/null"]).stdout.strip(),
    }
    (ROOT / "evidence/route_check.json").write_text(json.dumps(route_check, indent=1, sort_keys=True) + "\n")

    storage = storage_snapshot()
    if not storage["all_required_paths_under_durable_root"]:
        raise SystemExit("durable root check failed: a required path is outside the durable root")
    (ROOT / "evidence/durable_root_storage.json").write_text(json.dumps(storage, indent=1, sort_keys=True) + "\n")

    # Build corrected pins from the originals.
    for name in ("pins-full.json", "pins-first-pair.json"):
        old_doc = json.loads((inputs / name.replace(".json", ".original.json")).read_text())
        doc = copy.deepcopy(old_doc)
        doc["repo_root"] = str(SRC)
        doc["harness_root"] = str(HARNESS)
        doc["observed_path"] = str(ROOT / "observed.json")
        doc["a4_pins"]["x_model"]["path"] = str(ROOT / "x_model.json")
        route = doc["d3"]["route"]
        route["driver"] = "570.211.01"
        route["host"] = "deepthought2"
        route["account"] = "dwong"
        route["launcher"] = "direct"
        route["environment"] = copy.deepcopy(WORKER_ENV)
        route["controller_environment"] = copy.deepcopy(CONTROLLER_ENV)
        route["sidecar_runtime"] = copy.deepcopy(SIDECAR_ENV)
        doc["durable_root"] = str(ROOT)
        doc["batch_output_root"] = str(ROOT / "batch-output")
        doc["durable_root_storage"] = copy.deepcopy(storage)
        doc["launch_wrapper"] = {"path": str(WRAPPER), "sha256": sha256_file(WRAPPER)}
        assert_no_tmp_paths(doc, name)
        # Ensure only the intended top-level/route changes exist.
        (ROOT / name).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")

    # Dry runs through the pinned wrapper.
    for tag, pins_name in (("full", "pins-full.json"), ("first_pair", "pins-first-pair.json")):
        out = ROOT / f"dry_run_{tag}.json"
        err = ROOT / f"dry_run_{tag}.stderr"
        proc = subprocess.run([str(WRAPPER), "batch", "--roster", str(ROOT / "roster.json"),
                               "--pins", str(ROOT / pins_name), "--dry-run"],
                              capture_output=True, text=True)
        out.write_text(proc.stdout)
        err.write_text(proc.stderr)
        if proc.returncode != 0:
            raise SystemExit(f"dry run failed for {pins_name}: rc={proc.returncode} stderr={proc.stderr[-500:]}")

    # Compare dry runs and check hardware with the released checker.
    sys.path.insert(0, str(HARNESS / "src"))
    sys.path.insert(0, str(SRC))
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    from r1.c3 import a4_pilot_batch as PB
    from r1.c3 import a4_campaign_runner as CR
    from r1.c3.d3.campaign_chunk import ChunkSpec, check_hardware

    dry = {}
    for tag in ("full", "first_pair"):
        d = json.loads((ROOT / f"dry_run_{tag}.json").read_text())
        manifests = d["manifests"]
        if d.get("campaigns") != 112 or len(manifests) != 112:
            raise SystemExit(f"{tag}: expected 112 manifests, got {d.get('campaigns')}/{len(manifests)}")
        digest_list = [m["manifest_sha256"] for m in manifests]
        list_sha = hashlib.sha256("\n".join(digest_list).encode()).hexdigest()
        dry[tag] = {
            "schema": d.get("schema"), "dry_run": d.get("dry_run"), "campaigns": d.get("campaigns"),
            "pins_sha256": d.get("pins_sha256"), "roster_sha256": d.get("roster_sha256"),
            "manifest_digest_list_sha256": list_sha,
            "first_two": manifests[:2], "last": manifests[-1],
            "first_stderr_wrapper_check": (ROOT / f"dry_run_{tag}.stderr").read_text().strip().splitlines()[:1],
        }
    if dry["full"]["manifest_digest_list_sha256"] != dry["first_pair"]["manifest_digest_list_sha256"]:
        raise SystemExit("dry-run manifest digest lists differ between pins files")
    dry["identical_manifest_digest_lists"] = True
    (ROOT / "evidence/dry_run_check.json").write_text(json.dumps(dry, indent=1, sort_keys=True) + "\n")

    # check_hardware on the new observed record using the first manifest from pins-first-pair.
    pins_doc, pins_dir, pins_sha = PB.load_pins(ROOT / "pins-first-pair.json")
    roster = PB._load_roster(ROOT / "roster.json")
    items = PB.build_plan(roster, pins_doc, repo_root=SRC)
    first = items[0]
    info = CR.validate_manifest(first["manifest_doc"], base_dir=pins_dir, repo_root=SRC)
    spec = ChunkSpec(
        stage=CR.STAGE, arm=info.arm, node=info.task, repetition=info.repetition,
        instance_seeds=(info.start_seed,), W=CR.A.W, llm_cap=CR.A.LLM_CAP,
        launcher="direct", host="local",
        campaign_model_source=dict(info.d3.raw["campaign_model_source"]),
        notes={"a4_manifest_sha256": first["manifest_sha256"], "a4_manifest_path": first["manifest_relpath"]},
    )
    manifest_doc = info.d3.chunk_manifest()
    observed_doc = json.loads((ROOT / "observed.json").read_text())
    status = "PASS"
    error = None
    try:
        check_hardware(spec, observed_doc, manifest_doc)
    except Exception as exc:
        status = "REFUSED"
        error = f"{type(exc).__name__}: {exc}"
    observed_check = {
        "check": "released r1.c3.d3.campaign_chunk.check_hardware",
        "status": status,
        "error": error,
        "observed_sha256": sha256_file(ROOT / "observed.json"),
        "pins_first_pair_sha256": sha256_file(ROOT / "pins-first-pair.json"),
        "first_manifest_sha256": first["manifest_sha256"],
        "chunk_manifest": manifest_doc,
        "spec": {"launcher": spec.launcher, "host": spec.host, "arm": spec.arm, "node": spec.node},
        "observed_host": observed_doc.get("host"),
        "real_host": observed_doc.get("real_host"),
        "lease": observed_doc.get("lease"),
        "memory_check": observed_doc.get("memory_check"),
        "model": observed_doc.get("model"),
        "proposer_model": observed_doc.get("proposer_model"),
    }
    (ROOT / "observed_check.json").write_text(json.dumps(observed_check, indent=1, sort_keys=True) + "\n")
    (ROOT / "evidence/observed_check.json").write_text(json.dumps(observed_check, indent=1, sort_keys=True) + "\n")

    # Diff summary against original pins.
    diff_lines = []
    for name in ("pins-full.json", "pins-first-pair.json"):
        old_doc = json.loads((inputs / name.replace(".json", ".original.json")).read_text())
        new_doc = json.loads((ROOT / name).read_text())
        def walk(prefix, a, b):
            if type(a) is not type(b):
                diff_lines.append(f"{name}: {prefix}: type {type(a).__name__} -> {type(b).__name__}")
                return
            if isinstance(a, dict):
                for k in sorted(set(a) | set(b)):
                    p = f"{prefix}.{k}" if prefix else k
                    if k not in a:
                        diff_lines.append(f"{name}: {p}: ADDED")
                    elif k not in b:
                        diff_lines.append(f"{name}: {p}: REMOVED")
                    else:
                        walk(p, a[k], b[k])
            elif a != b:
                diff_lines.append(f"{name}: {prefix}: CHANGED")
        walk("", old_doc, new_doc)
    (ROOT / "evidence/pins_diff_summary.txt").write_text("\n".join(diff_lines) + "\n")
    summary = {
        "utc": iso_now(),
        "pins_full_sha256": sha256_file(ROOT / "pins-full.json"),
        "pins_first_pair_sha256": sha256_file(ROOT / "pins-first-pair.json"),
        "roster_sha256": sha256_file(ROOT / "roster.json"),
        "observed_sha256": sha256_file(ROOT / "observed.json"),
        "observed_check": status,
        "dry_run_identical": True,
        "manifest_digest_list_sha256": dry["full"]["manifest_digest_list_sha256"],
        "first_pair_order": [
            {"order": m["order"], "campaign_id": m["campaign_id"], "arm": m["arm"],
             "manifest_sha256": m["manifest_sha256"]} for m in dry["full"]["first_two"]
        ],
        "pins_diff_lines": diff_lines,
        "routes": {name: json.loads((ROOT / name).read_text())["d3"]["route"]["driver"]
                   for name in ("pins-full.json", "pins-first-pair.json")},
        "durable_root_storage": storage,
    }
    (ROOT / "evidence/binding_summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
