#!/home/dwong/anaconda3/bin/python3
"""Real worker search run and audit fit group check for compute/20261217-27 part 2 step 3.
CPU only, no proposer/Kev, engineering seeds outside roster/registries. Reports only
status, time, CPU and survivors, never a metric."""
import json
import logging
import os
import resource
import sys
import time
import uuid
from pathlib import Path

logging.disable(logging.CRITICAL)
SRC = Path("/tmp/pbc-20261217-27-realworker/src")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
CACHE = "/work/dwong/screen_fix_20261127/data_cache_20261127T134927Z"
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/pbc-20261217-27-realworker/run1")
TASKS = ["digits_mlp", "openml_breast_w", "openml_climate",
         "openml_credit_approval", "openml_ionosphere", "openml_sonar", "tabular_mlp"]
SEARCH_BASE_SEED = 990001
FIT_BASE_SEED = 990101

sys.path.insert(0, str(SRC))
sys.path.insert(0, str(HARNESS / "src"))
os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
os.environ["PYTHONPATH"] = f"{SRC}:{HARNESS / 'src'}"


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def scan_marker(marker):
    key = f"PB27_SURV_MARK={marker}".encode()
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
    nodes_root = OUT / "nodes"
    nodes_root.mkdir(mode=0o700)
    from r1.c3.d3 import adapter as A
    from r1.c3.d3 import audit as G6
    from r1.c3 import a4_campaign_runner as R
    from r1.c3 import a4_audit_runner as AR
    from autoresearch.worker.local_worker import LocalWorker
    from types import SimpleNamespace

    result = {"task": "compute/20261217-27-part2-step3", "utc": utc(),
              "main_commit": "a54fc5bd141c1401a8113a9ac267568a8029b27a",
              "python": sys.executable, "search_base_seed": SEARCH_BASE_SEED,
              "fit_base_seed": FIT_BASE_SEED, "tasks": []}
    for idx, node in enumerate(TASKS):
        search_seed = SEARCH_BASE_SEED + idx
        fit_seed = FIT_BASE_SEED + idx
        spec = A.load_registered_node(node, repo_root=str(HARNESS))
        node_dir = nodes_root / node
        A.prepare_node_dir(node, node_dir, spec=spec, harness=HARNESS, data_cache_root=CACHE)
        files = {rel: (node_dir / rel).read_text() for rel in spec.editable_paths}
        entry = {"task": node, "search_seed": search_seed, "fit_seed": fit_seed}
        # One search run of the start configuration through _SearchLimitWorker.
        marker = "s-" + uuid.uuid4().hex
        os.environ["PB27_SURV_MARK"] = marker
        inner = LocalWorker(node_root=node_dir, artifact_dir=OUT / "search-art" / node,
                            timeout_seconds=R.SEARCH_RUN_LIMIT_S,
                            train_seed=search_seed, split_seed=search_seed)
        wrapped = R._SearchLimitWorker(inner)
        proposal = SimpleNamespace(objective="No change: run the start configuration.",
                                   targeted_files=(), proposal_id="start-config",
                                   rationale="real worker group check")
        r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        t0 = time.monotonic()
        try:
            wr = wrapped.run_trial(proposal, spec, 0)
            status = "ok" if getattr(wr, "success", False) else "worker_failed"
            err = None
        except BaseException as exc:  # noqa: BLE001
            status = "error"
            err = type(exc).__name__
        wall = time.monotonic() - t0
        r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = (r1.ru_utime + r1.ru_stime) - (r0.ru_utime + r0.ru_stime)
        surv = scan_marker(marker)
        if surv:
            kill_marker(surv)
        del os.environ["PB27_SURV_MARK"]
        entry["search"] = {"status": status, "error_class": err,
                           "wall_seconds": round(wall, 3),
                           "cpu_seconds_actual": round(cpu, 3),
                           "survivors": len(surv),
                           "survivor_pids": [s["pid"] for s in surv]}
        # One fit through _run_fit_in_group with the production harness runner.
        marker2 = "f-" + uuid.uuid4().hex
        os.environ["PB27_SURV_MARK"] = marker2
        scratch = OUT / "fit-scratch" / node
        scratch.mkdir(parents=True, mode=0o700)
        runner = G6.harness_runner(scratch)
        t0 = time.monotonic()
        try:
            outcome = AR._run_fit_in_group(
                G6.audit_config, (node, files, (fit_seed,), runner, None), {}, 600.0)
            status2 = outcome.get("kind")
            cpu2 = float(outcome.get("cpu_seconds") or 0.0)
            err2 = None
        except BaseException as exc:  # noqa: BLE001
            status2 = "error"
            cpu2 = None
            err2 = type(exc).__name__
        wall2 = time.monotonic() - t0
        surv2 = scan_marker(marker2)
        if surv2:
            kill_marker(surv2)
        del os.environ["PB27_SURV_MARK"]
        entry["fit"] = {"status": status2, "error_class": err2,
                        "wall_seconds": round(wall2, 3),
                        "cpu_seconds_charged": None if cpu2 is None else round(cpu2, 3),
                        "survivors": len(surv2),
                        "survivor_pids": [s["pid"] for s in surv2]}
        result["tasks"].append(entry)
        print(json.dumps(entry, sort_keys=True), flush=True)
        (OUT / "result.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    result["finished_utc"] = utc()
    (OUT / "result.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    print("ALL_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
