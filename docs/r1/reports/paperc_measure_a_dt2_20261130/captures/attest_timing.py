#!/usr/bin/env python3
"""Paper C (a) deepthought2 runtime/timing attestation, compute/20261130-12.
Read-only w.r.t. the sealed scene; runs label-free engineering timings in /tmp."""
import hashlib, json, os, shutil, subprocess, sys, time

H = "/ceph/dwong/r1_prepare_20261025/r1_c3_sweep_ENGINEERING_ONLY_20261027_2YSBbw/autoresearch_harness"
V = "/ceph/dwong/r1_prepare_20261025/venv"
PLAN = "/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01/plan.json"
BASE = "/tmp/paperc_dt2_timing_20261130T1110Z"
CAPS = {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"}


def snap():
    out = {}
    for line in open("/proc/stat"):
        if line.startswith("cpu") and line[3].isdigit():
            p = line.split()
            out[int(p[0][3:])] = list(map(int, p[1:]))
    return out


def busy_map(seconds=5.0):
    a = snap()
    time.sleep(seconds)
    b = snap()
    vals = {}
    for c in sorted(a):
        d = [y - x for x, y in zip(a[c], b[c])]
        t = sum(d)
        vals[c] = 100.0 * (t - d[3] - d[4]) / t if t else 0.0
    return vals


def main():
    os.makedirs(BASE, exist_ok=False)
    vals = busy_map(5.0)
    chosen = sorted(sorted(vals, key=lambda c: (vals[c], c))[:64])
    cpuset = ",".join(map(str, chosen))
    host = {
        "host": os.uname().nodename,
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "nproc": os.cpu_count(),
        "affinity": len(os.sched_getaffinity(0)),
        "loadavg": open("/proc/loadavg").read().strip(),
        "mem_gb": subprocess.check_output(["free", "-g"], text=True).splitlines()[:2],
        "df_ceph": subprocess.check_output(["df", "-Pk", "/ceph"], text=True).splitlines()[-1],
        "dfi_ceph": subprocess.check_output(["df", "-Pi", "/ceph"], text=True).splitlines()[-1],
        "chosen_64_cpus": chosen,
        "chosen_cpuset": cpuset,
        "chosen_mean_busy_pct": round(sum(vals[c] for c in chosen) / 64, 3),
        "chosen_max_busy_pct": round(max(vals[c] for c in chosen), 3),
        "busy_over_20_pct": [[c, round(vals[c], 1)] for c in sorted(vals) if vals[c] > 20],
        "top_cpu_processes": subprocess.check_output(
            ["ps", "-eo", "pid,user,psr,pcpu,pmem,comm", "--sort=-pcpu"], text=True).splitlines()[:16],
    }
    print(json.dumps({"host_record": host}, sort_keys=True))

    plan = json.load(open(PLAN))
    results = []
    for node in ("digits_mlp", "tabular_mlp"):
        root = next(r for r in plan["roots"] if r["node"] == node)
        cfg = root["configs"][root["start"]]
        seeds = root["audit_seeds"][:3]
        work = os.path.join(BASE, node)
        shutil.copytree(os.path.join(H, "nodes", node), work)
        # The plan's first job for this node: the root's start configuration.
        for rel, text in cfg.items():
            p = os.path.join(work, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True) if os.path.dirname(p) else None
            with open(p, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
        before = {}
        for rel in cfg:
            before[rel] = hashlib.sha256(open(os.path.join(work, rel), "rb").read()).hexdigest()
        for i, seed in enumerate(seeds, 1):
            env = os.environ.copy()
            env.update(CAPS)
            env["PATH"] = V + "/bin:" + env.get("PATH", "")
            env["AR_HARNESS_ROOT"] = H
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["AR_TRAIN_SEED"] = str(seed)
            env["AR_SPLIT_SEED"] = str(seed)
            cmd = ["taskset", "-c", cpuset, "python3", "train.py"]
            t0 = time.perf_counter()
            try:
                r = subprocess.run(cmd, cwd=work, env=env, text=True, capture_output=True, timeout=600)
                rc, out, err = r.returncode, r.stdout, r.stderr
                timed_out = False
            except subprocess.TimeoutExpired as exc:
                rc, out, err = 124, (exc.stdout or b"").decode() if isinstance(exc.stdout, bytes) else (exc.stdout or ""), "timeout"
                timed_out = True
            wall = time.perf_counter() - t0
            metric = None
            for line in out.splitlines():
                if line.startswith("val_score:"):
                    metric = float(line.split(":", 1)[1].strip())
            after = {rel: hashlib.sha256(open(os.path.join(work, rel), "rb").read()).hexdigest() for rel in cfg}
            rec = {"node": node, "instance": root["instance"], "config": root["start"],
                   "seed": seed, "run_index": i, "wall_seconds": round(wall, 4),
                   "rc": rc, "timed_out": timed_out, "metric": metric,
                   "changed_files": before != after,
                   "stdout_tail": out.strip().splitlines()[-2:], "stderr_tail": err.strip().splitlines()[-4:]}
            results.append(rec)
            print(json.dumps({"timing": rec}, sort_keys=True), flush=True)
    vals2 = busy_map(3.0)
    print(json.dumps({"post_timing": {
        "loadavg": open("/proc/loadavg").read().strip(),
        "chosen_mean_busy_pct": round(sum(vals2[c] for c in chosen) / 64, 3),
        "chosen_max_busy_pct": round(max(vals2[c] for c in chosen), 3),
    }}, sort_keys=True))
    print(json.dumps({"summary": {
        "base": BASE, "results": len(results),
        "max_wall_seconds": max(r["wall_seconds"] for r in results),
        "min_wall_seconds": min(r["wall_seconds"] for r in results),
        "timed_out": sum(r["timed_out"] for r in results),
        "changed_files": sum(r["changed_files"] for r in results),
    }}, sort_keys=True))

if __name__ == "__main__":
    main()
