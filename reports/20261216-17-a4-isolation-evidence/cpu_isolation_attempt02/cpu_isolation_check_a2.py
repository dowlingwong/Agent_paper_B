#!/home/dwong/anaconda3/bin/python3
"""compute/20261216-17 item 3: CPU isolation and per-task run time on a fixed taskset set.

Tier 2 engineering only, no study prompt, no campaign authorization, no roster seed,
no audit, no analysis. Runs the scripted fixed 4-edit campaign (real LocalWorker,
pinned harness 9bb41680 and code afc57eb86) once per primary T0 task on fixed CPU
set 80-87 plus ten repeated campaigns per task, on deepthought2. Reports host load,
affinity inheritance, taskset limits and observed per-core utilization, and the
per-task campaign and trial times beside the 600 s T0 run budget.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path

DURABLE = Path("/ceph/dwong/pbc-20261216-16-a4")
ROOT = Path("/ceph/dwong/pbc-20261216-17-a4-evidence")
OUT = Path(os.environ.get("PBC_TASK17_CPU_OUT", str(ROOT / "pbc-20261216-17-cpu-isolation")))
SRC = DURABLE / "src"
HARNESS = DURABLE / "harness"
PYDEPS = DURABLE / "pydeps"
WRAPPER = DURABLE / "launch_wrapper.py"
PINS = DURABLE / "pins-full.json"
ROSTER = DURABLE / "roster.json"
CPU_SET = list(range(80, 88))
REPEATS = 10
SEED_BASE = 12_000_101
TASKS = ["digits_mlp", "openml_breast_w", "openml_climate",
         "openml_credit_approval", "openml_ionosphere", "openml_sonar", "tabular_mlp"]

for p in (str(PYDEPS), str(SRC), str(HARNESS / "src"), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_file(path):
    import hashlib
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")


def cpu_stat():
    out = {}
    for line in Path("/proc/stat").read_text().splitlines():
        if line.startswith("cpu") and line[3:4].isdigit():
            p = line.split()
            cpu = int(p[0][3:])
            vals = [int(x) for x in p[1:]]
            out[cpu] = (sum(vals), vals[3] + vals[4])
    return out


def sampler(stop, samples):
    prev = cpu_stat()
    while not stop.wait(1.0):
        cur = cpu_stat()
        util = {}
        for c in CPU_SET:
            dt = cur[c][0] - prev[c][0]
            di = cur[c][1] - prev[c][1]
            util[str(c)] = round(100.0 * (dt - di) / dt, 2) if dt else 0.0
        try:
            load = Path("/proc/loadavg").read_text().strip()
        except OSError:
            load = None
        samples.append({"utc": iso_now(), "loadavg": load, "pinned_set_util_pct": util})
        prev = cur


def host_state():
    def read(path):
        try:
            return Path(path).read_text().strip()
        except OSError:
            return None

    def out(cmd):
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return r.stdout.strip()

    return {
        "utc": iso_now(),
        "hostname": subprocess.run(["hostname"], capture_output=True, text=True).stdout.strip(),
        "nproc": os.cpu_count(),
        "loadavg": read("/proc/loadavg"),
        "affinity": sorted(os.sched_getaffinity(0)),
        "cpus_allowed_list": read("/proc/self/status"),
        "cgroup": read("/proc/self/cgroup"),
        "cpuset_effective": read("/sys/fs/cgroup/cpuset.cpus.effective"),
        "cpu_max": read("/sys/fs/cgroup/cpu.max"),
        "lscpu_pinned_cores": out(
            "lscpu -e=CPU,CORE,SOCKET | awk 'NR==1 || ($1>=80 && $1<=87) || ($2>=16 && $2<=23)'"),
        "mem_free_gb": out("free -g | awk '/^Mem:/ {print $4}'"),
        "top_cpu_processes": out(
            "ps -eo user,pid,psr,pcpu,comm --sort=-pcpu | head -12"),
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True, mode=0o700)
    started = time.time()
    result = {
        "schema": "paperb_a4_cpu_isolation_check/v1", "task": "compute/20261216-17",
        "tier": 2, "engineering": True, "no_study_prompt": True,
        "started_utc": iso_now(), "status": "STARTED",
        "root": str(OUT), "cpu_set": CPU_SET, "repeats": REPEATS,
        "seed_base": SEED_BASE, "tasks": list(TASKS),
        "pins_sha256": sha256_file(PINS),
    }
    write_json(OUT / "result.json", result)
    samples = []
    stop = threading.Event()
    thread = None
    try:
        wv = subprocess.run([str(WRAPPER), "verify"], capture_output=True, text=True, timeout=120)
        result["wrapper_verify"] = {"rc": wv.returncode, "stdout": wv.stdout.strip(),
                                    "stderr": wv.stderr.strip()}
        if wv.returncode != 0:
            raise RuntimeError("pinned launch wrapper verify failed")
        from r1.c3 import a4_pilot_batch as PB
        from r1.c3 import a4_seed_roster as RS
        from r1.c3.d3 import adapter as A
        from r1.c3 import a4_live_binding as LB
        from r1.c3.d3.snapshots import SnapshotRecorder
        from autoresearch.control_plane.campaign import run_real_campaign
        from autoresearch.worker.local_worker import LocalWorker
        import aa_restore_check as AA

        pins, pins_dir, pins_sha = PB.load_pins(PINS)
        if pins_sha != "7fb04757bb31e3070740e1ab039042e2b7269b6b5ab718ca7fa03b00ef7ec36a":
            raise RuntimeError("pins-full sha differs from -16 pin")
        PB.verify_checkout(pins["repo_root"], pins["code_commit"])
        PB.verify_harness(pins["harness_root"], pins["d3"]["harness_commit"])
        result["src_head"] = subprocess.run(["git", "-C", str(SRC), "rev-parse", "HEAD"],
                                            capture_output=True, text=True).stdout.strip()
        result["harness_head"] = subprocess.run(["git", "-C", str(HARNESS), "rev-parse", "HEAD"],
                                                capture_output=True, text=True).stdout.strip()
        result["pins_checkout"] = {"repo": str(SRC), "harness": str(HARNESS),
                                   "code_commit": pins["code_commit"],
                                   "harness_commit": pins["d3"]["harness_commit"]}
        d3m = A.load_manifest(pins["d3"], repo_root=SRC)
        constants = A.load_constants(d3m)
        A.apply_proposer_environment(d3m)

        result["affinity"] = sorted(os.sched_getaffinity(0))
        if result["affinity"] != CPU_SET:
            raise RuntimeError(f"launch affinity {result['affinity']} differs from fixed set {CPU_SET}")
        child = subprocess.run(
            [sys.executable, "-c", "import os; print(sorted(os.sched_getaffinity(0)))"],
            capture_output=True, text=True, timeout=60)
        result["child_inheritance"] = {
            "rc": child.returncode, "stdout": child.stdout.strip(), "stderr": child.stderr.strip(),
            "equal_to_fixed_set": child.stdout.strip() == str(CPU_SET),
        }
        if child.returncode != 0 or not result["child_inheritance"]["equal_to_fixed_set"]:
            raise RuntimeError("child process did not inherit the fixed taskset set")

        # engineering seeds outside roster and published registries
        seeds = {task: SEED_BASE + i for i, task in enumerate(TASKS)}
        roster = json.loads(ROSTER.read_text())
        roster_starts = {int(s["start_seed"]) for s in roster["starts"]}
        roster_audits = {int(x) for s in roster["starts"] for x in s["audit_seeds"]}
        conflict = sorted(set(seeds.values()) & (roster_starts | roster_audits))
        coll = RS.collision_check(list(seeds.values()),
                                  [SEED_BASE + 500, SEED_BASE + 501])
        result["seed_collision_check"] = {"result": coll, "roster_conflicts": conflict,
                                          "roster_sha256": roster.get("roster_sha256")}
        if conflict or coll.get("verdict") != "PASS":
            raise RuntimeError("engineering seed collision")
        result["checkout"] = {"code_commit": pins["code_commit"],
                              "harness_commit": pins["d3"]["harness_commit"]}
        result["before"] = host_state()
        thread = threading.Thread(target=sampler, args=(stop, samples), daemon=True)
        thread.start()

        def one_campaign(task, seed, label, root_dir):
            cdir = root_dir / label / task
            cdir.mkdir(parents=True, exist_ok=False)
            node_dir = cdir / "node"
            spec_node = A.load_registered_node(task, repo_root=HARNESS)
            A.prepare_node_dir(task, node_dir, spec=spec_node, harness=HARNESS,
                               data_cache_root=d3m.data_cache_root)
            campaign_id = f"{task}__s{seed}"
            ctx = A.node_context(task, node_dir, spec_node, constants)
            g2 = {n: {"c": constants.ladder[n]["c"], "eta": constants.ladder[n]["eta"]}
                  for n in constants.ladder}
            arm_obj = LB.make_ladder_arm(ctx, ledger_path=cdir / "a4_ledger.jsonl",
                                         start_id=campaign_id, task=task, g2_constants=g2)
            manager_log = cdir / "manager_calls.jsonl"
            worker_log = cdir / "worker_calls.jsonl"
            manager = AA.ScriptedFixedManager(task, node_dir, spec_node, manager_log)
            worker_probe = AA.ProbeWorker(
                LocalWorker(node_root=node_dir, artifact_dir=cdir / "art",
                            timeout_seconds=600, train_seed=seed, split_seed=seed),
                node_dir, spec_node, worker_log)
            kwargs = arm_obj.campaign_kwargs(d3=False, W=AA.MAX_EDITS,
                                             llm_cap=AA.MAX_EDITS, trials=AA.MAX_EDITS)
            kwargs["verify_runs"] = A.VERIFY_RUNS
            kwargs["verify_seed_base"] = A.VERIFY_SEED_BASE
            kwargs.update({
                "node_spec": spec_node, "campaign_id": campaign_id,
                "manager_mode": "langgraph_manager", "memory_mode": A.MEMORY_MODE,
                "records_path": cdir / "ledger.jsonl", "worker": worker_probe,
                "proposal_backend": manager, "event_store": A._event_store(cdir / "events.jsonl"),
            })
            recorder = SnapshotRecorder(out_dir=cdir, stage="4a", arm="L", node=task,
                                        repetition=0, instance_id=campaign_id)
            kwargs = A.wrap(kwargs, recorder)
            t0 = time.monotonic()
            res = run_real_campaign(**kwargs)
            wall = time.monotonic() - t0
            wc = AA.read_ledger(worker_log)
            h_ledger = AA.read_ledger(cdir / "ledger.jsonl")
            trial_times = [float(x.get("wall_seconds", 0.0)) for x in wc]
            decisions = [str(x.get("decision")) for x in h_ledger]
            metrics = [dict(x.get("parsed_metrics") or {}) for x in wc]
            return {
                "label": label, "task": task, "seed": seed, "campaign_id": campaign_id,
                "campaign_dir": str(cdir), "campaign_wall_seconds": wall,
                "trial_wall_seconds": trial_times,
                "max_trial_wall_seconds": max(trial_times) if trial_times else None,
                "sum_trial_wall_seconds": sum(trial_times),
                "worker_calls": len(wc), "worker_successes": sum(1 for x in wc if x.get("success")),
                "decisions": decisions, "metrics": metrics,
                "ended_on": getattr(res, "ended_on", None),
            }

        result["tasks"] = {}
        for task in TASKS:
            seed = seeds[task]
            print(json.dumps({"task": task, "seed": seed, "phase": "start"}), flush=True)
            runs = []
            for i in range(REPEATS + 1):
                label = "measured" if i == 0 else f"repeat-{i:02d}"
                r = one_campaign(task, seed, label, OUT / "campaigns")
                runs.append(r)
                print(json.dumps({"task": task, "label": label,
                                  "campaign_wall_s": round(r["campaign_wall_seconds"], 3),
                                  "trial_walls": [round(x, 3) for x in r["trial_wall_seconds"]],
                                  "successes": r["worker_successes"],
                                  "decisions": r["decisions"]}), flush=True)
            walls = [r["campaign_wall_seconds"] for r in runs]
            trial_all = [x for r in runs for x in r["trial_wall_seconds"]]
            repeated = walls[1:]
            measured = runs[0]
            task_res = {
                "task": task, "seed": seed,
                "measured": measured,
                "repeats": runs[1:],
                "campaign_wall_seconds": {
                    "measured": walls[0],
                    "repeat_10": repeated,
                    "min": min(walls), "median": sorted(walls)[len(walls) // 2],
                    "mean": sum(walls) / len(walls), "max": max(walls),
                },
                "trial_wall_seconds": {
                    "count": len(trial_all),
                    "min": min(trial_all), "median": sorted(trial_all)[len(trial_all) // 2],
                    "mean": sum(trial_all) / len(trial_all), "max": max(trial_all),
                },
                "all_worker_success": all(r["worker_successes"] == r["worker_calls"] and r["worker_calls"] > 0
                                          for r in runs),
                "all_decisions_equal": len({tuple(r["decisions"]) for r in runs}) == 1,
                "max_run_seconds": max(trial_all),
                "margin_to_600s_seconds": 600.0 - max(trial_all),
                "measured_campaign_margin_to_600s": 600.0 - walls[0],
            }
            result["tasks"][task] = task_res
            write_json(OUT / f"task-{task}.json", task_res)
        result["after"] = host_state()
        stop.set()
        thread.join(timeout=3)
        result["sampler"] = {
            "n_samples": len(samples),
            "loadavg_start": samples[0]["loadavg"] if samples else None,
            "loadavg_end": samples[-1]["loadavg"] if samples else None,
            "loadavg_max_field1": max((float(s["loadavg"].split()[0]) for s in samples
                                       if s.get("loadavg")), default=None),
            "per_cpu_mean_util_pct": {
                str(c): round(sum(s["pinned_set_util_pct"][str(c)] for s in samples) / len(samples), 2)
                if samples else None for c in CPU_SET
            },
            "per_cpu_max_util_pct": {
                str(c): max((s["pinned_set_util_pct"][str(c)] for s in samples), default=None)
                for c in CPU_SET
            },
            "samples": samples[:400],
        }
        result["taskset"] = {
            "command_applied": "taskset -c 80-87",
            "pins_own_process_and_children": True,
            "reserves_cores_against_other_users": False,
            "reason": "shared cgroup cpuset 0-127 with no exclusive allocation; taskset controls affinity only",
            "affinity_verified": result["affinity"] == CPU_SET,
            "child_inheritance_verified": result["child_inheritance"]["equal_to_fixed_set"],
        }
        result["status"] = "DONE"
        return 0
    except BaseException as exc:
        result["status"] = "STOP"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        print(json.dumps({"status": "STOP", "error": result["error"]}), flush=True)
        return 2
    finally:
        stop.set()
        if thread is not None:
            try:
                thread.join(timeout=3)
            except Exception:
                pass
        result["ended_utc"] = iso_now()
        result["wall_seconds"] = time.time() - started
        try:
            write_json(OUT / "result.json", result)
            sums = []
            for p in sorted(OUT.iterdir()):
                if p.is_file() and p.name not in ("SHA256SUMS", "STATUS"):
                    sums.append(f"{sha256_file(p)}  {p.name}")
            (OUT / "SHA256SUMS").write_text("\n".join(sums) + "\n")
            (OUT / "STATUS").write_text(f"status={result['status']} utc={iso_now()}\n")
        except Exception:
            pass
        print("RESULT_STATUS", result["status"], "wall_s", round(result["wall_seconds"], 3), flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
