#!/usr/bin/env python3
"""Extra single-thread timing for the two non-1024 failed configs (compute/20261130-11 F2)."""
import hashlib, json, os, shutil, subprocess, time

H = "/ceph/dwong/r1_prepare_20261025/r1_c3_sweep_ENGINEERING_ONLY_20261027_2YSBbw/autoresearch_harness"
V = "/ceph/dwong/r1_prepare_20261025/venv"
PLAN = "/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01/plan.json"
BASE = "/tmp/paperc_dt2_extra_timing_20261130T1120Z"
CAPS = {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"}
CPUSET = "2,3,4,5,6,7,11,12,14,15,16,17,18,19,20,21,22,25,41,44,57,58,59,60,61,62,65,66,67,69,70,71,73,74,75,80,83,84,85,86,87,90,91,93,96,99,100,101,105,106,107,108,110,113,114,115,117,120,121,122,123,124,126,127"

def main():
    os.makedirs(BASE, exist_ok=False)
    plan = json.load(open(PLAN))
    out = []
    for target in ("7ba638eec5f3a6a157df", "a3a35a8d16eae08ffbe1"):
        root = next(r for r in plan["roots"] if target in r["configs"] and 10900010 in r["audit_seeds"])
        cfg = root["configs"][target]
        seed = 10900010
        work = os.path.join(BASE, target)
        shutil.copytree(os.path.join(H, "nodes", "digits_mlp"), work)
        for rel, text in cfg.items():
            p = os.path.join(work, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True) if os.path.dirname(p) else None
            with open(p, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
        before = {rel: hashlib.sha256(open(os.path.join(work, rel), "rb").read()).hexdigest() for rel in cfg}
        env = os.environ.copy(); env.update(CAPS)
        env["PATH"] = V + "/bin:" + env.get("PATH", "")
        env["AR_HARNESS_ROOT"] = H
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["AR_TRAIN_SEED"] = str(seed); env["AR_SPLIT_SEED"] = str(seed)
        cmd = ["taskset", "-c", CPUSET, "python3", "train.py"]
        t0 = time.perf_counter()
        try:
            r = subprocess.run(cmd, cwd=work, env=env, text=True, capture_output=True, timeout=600)
            rc, so, se, timed = r.returncode, r.stdout, r.stderr, False
        except subprocess.TimeoutExpired as exc:
            rc, so, se, timed = 124, "", "timeout", True
        wall = time.perf_counter() - t0
        metric = None
        for line in so.splitlines():
            if line.startswith("val_score:"):
                metric = float(line.split(":", 1)[1])
        after = {rel: hashlib.sha256(open(os.path.join(work, rel), "rb").read()).hexdigest() for rel in cfg}
        rec = {"config": target, "instance": root["instance"], "seed": seed, "wall_seconds": round(wall, 4),
               "rc": rc, "timed_out": timed, "metric": metric, "changed_files": before != after,
               "stdout_tail": so.strip().splitlines()[-2:], "stderr_tail": se.strip().splitlines()[-4:]}
        out.append(rec); print(json.dumps(rec, sort_keys=True), flush=True)
    print(json.dumps({"summary": {"base": BASE, "results": len(out), "max_wall_seconds": max(r["wall_seconds"] for r in out),
                                  "timed_out": sum(r["timed_out"] for r in out), "changed_files": sum(r["changed_files"] for r in out)}}, sort_keys=True))

if __name__ == "__main__":
    main()
