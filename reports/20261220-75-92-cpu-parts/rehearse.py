"""§4F containment: CPU-only dry rehearsal of the short-span proofs on Ada (compute/20261219-75 add. 92 item 2).

NOT the GPU proofs: no GPU context (CUDA_VISIBLE_DEVICES empty), no card, no lease, the drain step is
not exercised (empty drain_argv, recorded as skipped). Each priced short span (95 / 339 / 501 s useful
time) is rehearsed with each path alone, the other disabled, against a hostile tree:
  * a leader that ignores SIGTERM and hangs;
  * a child that ignores SIGTERM, with a grandchild that re-setsids and ignores SIGTERM;
  * a worker that fails (exit 1) after 2 s (workload failure: the path must survive it).
It records F, TERM, whole-tree kill and settlement timings from the deployed module's settlement record.

Usage: python -B rehearse.py SRC OUT
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

SRC, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path.insert(0, str(SRC))
from r1.c3 import b4f_containment as C  # noqa: E402

HOSTILE = r'''
import os, signal, subprocess, sys, time
mode, out, src = sys.argv[1], sys.argv[2], sys.argv[3]
if mode == "injob":
    sys.path.insert(0, src)
    from r1.c3 import b4f_containment as C
    d = C.InJobDeadman(os.environ["B4F_CONTAINMENT_RUN_DIR"], os.environ["B4F_CONTAINMENT_PLAN_SHA256"])
    d.arm()
fail = subprocess.Popen([sys.executable, "-c", "import time,sys; time.sleep(2); sys.exit(1)"])
child = subprocess.Popen([sys.executable, "-c",
    "import signal,time,subprocess,sys,os\n"
    "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
    "g = subprocess.Popen([sys.executable, '-c', 'import os,signal,time; os.setsid(); signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(3600)'])\n"
    "open(sys.argv[1], 'w').write(str(os.getpid()) + ' ' + str(g.pid))\n"
    "time.sleep(3600)\n", out])
signal.signal(signal.SIGTERM, signal.SIG_IGN)
rc = fail.wait()
open(out + ".fail", "w").write(str(rc))
time.sleep(3600)
'''


def alive(pid: int) -> bool:
    return C.start_identity(pid) is not None and not C._is_zombie(pid)


def wait_file(p: Path, timeout: float) -> dict | None:
    end = time.time() + timeout
    while time.time() < end:
        if p.exists():
            try:
                return json.loads(p.read_bytes())
            except ValueError:
                pass
        time.sleep(0.2)
    return None


def pids_of(d: Path) -> list[int]:
    p = d / "pids"
    for _ in range(100):
        if p.exists() and p.read_text().strip():
            return [int(x) for x in p.read_text().split()]
        time.sleep(0.1)
    return []


def rehearse(span: str, alone: str) -> dict:
    disabled = "in_job" if alone == "external" else "external"
    d = OUT / f"{span}-{alone}"
    d.mkdir(parents=True)
    script = d / "hostile.py"
    script.write_text(HOSTILE)
    marker = d / "released"
    mode = "hang" if alone == "external" else "injob"
    argv = [sys.executable, "-B", str(script), mode, str(d / "pids"), str(SRC)]
    plan = C.make_plan(span, time.time(), job_argv=argv,
                       release_argv=[sys.executable, "-c", f"open({str(marker)!r}, 'w').write('ok')"],
                       disabled_path=disabled)
    run = d / "run"
    run.mkdir()
    digest = C.seal_plan(run, plan)
    res: dict = {"span": span, "alone": alone, "disabled": disabled, "plan_sha256": digest,
                 "R": plan.R, "T": plan.T, "t0": plan.t0, "F": plan.F, "hard_end": plan.hard_end}
    try:  # production must refuse a proof-mode plan before any useful work
        C.admit(run, digest, production=True)
        res["production_refused"] = False
    except (C.ContainmentError, OSError) as exc:
        res["production_refused"] = f"{type(exc).__name__}: {exc}"
    leader = None
    if alone == "external":
        wd = C.start_external_watchdog(run, digest, python=sys.executable)
        res["armed"] = C.wait_armed(run, "external", 20)
        res["admitted"] = C.admit(run, digest, production=False)
        job = wait_file(run / "job.external.json", 20)
        leader = None if job is None else job["leader_pid"]
    else:
        env = {**os.environ, "B4F_CONTAINMENT_RUN_DIR": str(run), "B4F_CONTAINMENT_PLAN_SHA256": digest}
        jp = subprocess.Popen(argv, start_new_session=True, env=env,
                              stdout=open(d / "job.out", "ab"), stderr=subprocess.STDOUT)
        leader = jp.pid
        res["armed"] = C.wait_armed(run, "in_job", 20)
    pids = pids_of(d)
    res["leader_pid"], res["tree_pids"] = leader, pids
    rec = wait_file(run / f"settled.{alone}.json", plan.hard_end - time.time() + 30)
    res["settlement"] = rec
    time.sleep(1.0)
    if alone == "external":
        try:
            wd.wait(10)
        except subprocess.TimeoutExpired:
            pass
    else:
        try:
            jp.wait(10)
        except subprocess.TimeoutExpired:
            pass
    left = [p for p in pids + ([leader] if leader else []) if alive(p)]
    fail_rc = (d / "pids.fail").read_text() if (d / "pids.fail").exists() else None
    res["workload_failure_rc"] = fail_rc
    res["left_after"] = left
    res["released_marker"] = marker.exists() and marker.read_text() == "ok"
    res["other_path_untouched"] = not (run / f"armed.{disabled}.json").exists() and \
        not (run / f"settled.{disabled}.json").exists()
    if rec is not None:
        t = rec["termination"]
        res["timeline_s_after_F"] = {
            "term": round(t["term_at"] - plan.F, 3), "tree_confirmed": round(t["confirmed_at"] - plan.F, 3),
            "drain_done": round(rec["drain"]["done_at"] - plan.F, 3),
            "release_done": round(rec["release"]["done_at"] - plan.F, 3),
            "settled": round(rec["settled_at"] - plan.F, 3), "R_end": round(plan.hard_end - plan.F, 3)}
        tl = res["timeline_s_after_F"]
        res["checks"] = {
            "reason_deadline": rec["reason"] == "deadline",
            "term_at_F": 0.0 <= tl["term"] <= 1.0,
            "tree_gone_by_F+5": tl["tree_confirmed"] <= 5.0 and t["empty"],
            "drain_by_F+15 (skipped: CPU rehearsal)": tl["drain_done"] <= 15.0,
            "release_by_F+18": tl["release_done"] <= 18.0 and rec["release"]["ok"],
            "settled_within_R": rec["within_R"] and rec["settled_at"] <= plan.hard_end,
            "no_process_left": not left and len(pids) == 2,
            "workload_failure_survived": fail_rc == "1",
            "production_refused_proof_plan": bool(res["production_refused"]),
            "other_path_untouched": res["other_path_untouched"],
            "settlement_ok": rec["ok"]}
        res["pass"] = all(res["checks"].values())
    else:
        res["pass"] = False
    (d / "result.json").write_text(json.dumps(res, indent=1, sort_keys=True, default=str))
    return res


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    env = {"CUDA_VISIBLE_DEVICES": os.environ.get("CUDA_VISIBLE_DEVICES"), "host": os.uname().nodename,
           "python": sys.version, "src": str(SRC), "started": time.time()}
    results = []
    for span in ("control_120", "short_364", "short_526"):
        for alone in ("external", "in_job"):
            r = rehearse(span, alone)
            results.append({k: r.get(k) for k in ("span", "alone", "pass", "timeline_s_after_F", "checks")})
            (OUT / "summary.json").write_text(json.dumps({"env": env, "results": results}, indent=1,
                                                         sort_keys=True, default=str))
    ok = all(r["pass"] for r in results) and len(results) == 6
    (OUT / "summary.json").write_text(json.dumps({"env": env, "results": results, "all_pass": ok,
                                                  "finished": time.time()}, indent=1, sort_keys=True, default=str))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
