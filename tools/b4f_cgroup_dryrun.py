#!/usr/bin/env python3
"""§4F add. 95: CPU-only dry run of the lane cgroup (choice (a)), each containment path alone.

Run inside a delegated cgroup v2 user scope, for example on Ada:

    systemd-run --user --scope -p Delegate=yes --unit=KEY python3 -B tools/b4f_cgroup_dryrun.py OUT_DIR

or, for the deployed start of path 2 (add. 95 residual 4; path 2 alone, the driver needs no scope because
``launch_contained`` starts path 2 in its own scope ``b4f-lane-<digest16>``):

    python3 -B tools/b4f_cgroup_dryrun.py OUT_DIR --launch

No GPU, no lease, no card. Short test span (R = 27 s, T = 2 s). For each path alone (the other disabled)
and each variant, the job tree is hostile:

  * a TERM-ignoring child with a TERM-ignoring grandchild;
  * a double-fork + ``setsid`` daemon that ignores TERM (re-parented away from the job, own session);
  * the host (job leader) ignores TERM and either hangs to F (``deadline``) or SIGKILLs itself once the
    tree is up (``host_kill``: for path 1 the sentinel must still settle; for path 2 the leader exit fires).

Each run checks: settlement ok, termination through ``cgroup.kill`` (kill_ok), ``cgroup.procs`` of the
job subtree empty and unpopulated on fresh reads, every recorded pid gone, exactly one release, and for
``deadline`` the timeline (TERM at F, tree gone by F + 5, release by F + 18, within R). The driver re-reads
the job sub-cgroup itself after settlement (with ``--launch`` a job + scope cgroup that systemd already
removed counts as empty only when the settlement recorded kill_ok, empty and no procs left).
Writes ``OUT_DIR/summary.json``; exit 0 only if every run passes.
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from r1.c3 import b4f_containment as C  # noqa: E402

SPANS = {"t27": 27.0}

HOST = r'''
import os, signal, subprocess, sys, time
variant, pids, repo, arm, here = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "arm", sys.argv[5]
sys.path.insert(0, repo)
from r1.c3 import b4f_containment as C
if arm:
    d = C.InJobDeadman(os.environ["B4F_CONTAINMENT_RUN_DIR"], os.environ["B4F_CONTAINMENT_PLAN_SHA256"])
    d.arm()
signal.signal(signal.SIGTERM, signal.SIG_IGN)
open(pids, "a").write("host %d\n" % os.getpid())
subprocess.Popen([sys.executable, "-B", os.path.join(here, "tree.py"), pids])
subprocess.Popen([sys.executable, "-B", os.path.join(here, "daemon.py"), pids])
end = time.time() + 10
while time.time() < end:
    roles = [l.split()[0] for l in open(pids).read().splitlines() if l.strip()]
    if {"child", "grandchild", "daemon"} <= set(roles):
        break
    time.sleep(0.05)
if variant == "host_kill":
    os.kill(os.getpid(), signal.SIGKILL)
time.sleep(600)
'''

TREE = r'''
import os, signal, subprocess, sys, time
signal.signal(signal.SIGTERM, signal.SIG_IGN)
subprocess.Popen([sys.executable, "-c",
    "import os,signal,sys,time\n"
    "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
    "open(sys.argv[1], 'a').write('grandchild %d\\n' % os.getpid())\n"
    "time.sleep(600)\n", sys.argv[1]])
open(sys.argv[1], "a").write("child %d\n" % os.getpid())
time.sleep(600)
'''

DAEMON = r'''
import os, signal, sys, time
if os.fork() == 0:
    os.setsid()
    if os.fork() == 0:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        open(sys.argv[1], "a").write("daemon %d %d\n" % (os.getpid(), os.getsid(0)))
        time.sleep(600)
        os._exit(0)
    os._exit(0)
os._exit(0)
'''


def _alive(pid: int) -> bool:
    return C.start_identity(pid) is not None and not C._is_zombie(pid)


def _read_pids(path: Path) -> dict[str, int]:
    out: dict[str, int] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            parts = line.split()
            if len(parts) >= 2:
                out[parts[0]] = int(parts[1])
    return out


def _wait(path: Path, timeout: float) -> dict | None:
    end = time.time() + timeout
    while time.time() < end:
        if path.exists():
            try:
                return json.loads(path.read_bytes())
            except ValueError:
                pass
        time.sleep(0.1)
    return None


def run_one(work: Path, alone: str, variant: str, launch: bool = False) -> dict:
    """One dry run: ``alone`` in ("in_job", "external"), ``variant`` in ("deadline", "host_kill").

    ``launch`` (residual 4): path 2 starts through ``launch_contained``, i.e. in its own delegated scope
    ``b4f-lane-<digest16>`` started by ``systemd-run``; the driver itself then needs no scope."""
    work.mkdir(parents=True)
    for name, text in (("host.py", HOST), ("tree.py", TREE), ("daemon.py", DAEMON)):
        (work / name).write_text(text)
    pids, marker = work / "pids", work / "released"
    pids.write_text("")
    disabled = "external" if alone == "in_job" else "in_job"
    argv = [sys.executable, "-B", str(work / "host.py"), variant, str(pids), str(ROOT),
            "arm" if alone == "in_job" else "noarm", str(work)]
    plan = C.make_plan("t27", time.time(), job_argv=argv, spans=SPANS, disabled_path=disabled,
                       release_argv=[sys.executable, "-c", f"open({str(marker)!r}, 'a').write('ok')"],
                       drain_argv=[sys.executable, "-c", "pass"], lane_cgroup=True)
    run = work / "run"
    run.mkdir()
    digest = C.seal_plan(run, plan)
    res: dict = {"alone": alone, "variant": variant, "plan_sha256": digest, "F": plan.F,
                 "hard_end": plan.hard_end, "driver_cgroup": str(C.cgroup_of("self"))}
    job = None
    try:
        if alone == "external" and launch:
            _, res["launch"] = C.launch_contained(run, digest, production=False)
            C.admit(run, digest, production=False)
        elif alone == "external":
            C.start_external_watchdog(run, digest)
            C.wait_armed(run, "external")
            C.admit(run, digest, production=False)
        else:  # the proof harness spawns the job into the job sub-cgroup (path 2 is disabled)
            job_cg = Path(C.prepare_job_cgroup(run, digest)["job"])
            C.admit(run, digest, production=False)
            env = {**os.environ, "B4F_CONTAINMENT_RUN_DIR": str(run), "B4F_CONTAINMENT_PLAN_SHA256": digest}
            job = subprocess.Popen(argv, start_new_session=True, env=env, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, preexec_fn=lambda: C.enter_cgroup(job_cg))
        job_cg, base = C.load_job_cgroup(run, digest)
        res["job_cgroup"] = str(job_cg)
        armed = _wait(run / f"armed.{alone}.json", 15)
        res["armed"] = armed
        end = time.time() + 10
        while time.time() < end and not {"host", "child", "grandchild", "daemon"} <= set(_read_pids(pids)):
            time.sleep(0.05)
        tree = _read_pids(pids)
        res["tree"] = tree
        res["tree_in_job_cgroup_before_F"] = {
            role: (str(C.cgroup_of(pid)) if _alive(pid) else "gone") for role, pid in tree.items()}
        if armed and alone == "in_job":
            res["sentinel_cgroup"] = str(C.cgroup_of(armed["pid"]))
        if alone == "external" and armed:
            res["watchdog_cgroup"] = str(C.cgroup_of(armed["pid"]))
        rec = _wait(run / f"settled.{alone}.json", max(0.0, plan.F - time.time()) + C.TAIL_S + 5)
        res["settlement"] = rec
        time.sleep(0.3)
        after = {"procs": C.cgroup_tree_procs(job_cg), "populated": C.cgroup_populated(job_cg),
                 "alive": {role: _alive(pid) for role, pid in tree.items()}, "read_at": time.time()}
        # --launch: path 2 is the scope's only process; once it exits after settlement, systemd stops the
        # empty scope and removes its cgroup (job sub-cgroup included). The kernel refuses rmdir of a
        # populated cgroup, so a vanished job + scope cgroup proves they were empty when removed. It counts
        # as empty on recheck only with a settlement that itself recorded kill_ok, empty and no procs left.
        settle_cg = (rec["termination"].get("cgroup") or {}) if rec else {}
        after["job_cgroup_exists"] = job_cg.exists()
        after["scope_cgroup_exists"] = job_cg.parent.exists()
        after["removed_after_settle"] = bool(
            launch and after["procs"] is None and after["populated"] is None
            and not after["job_cgroup_exists"] and not after["scope_cgroup_exists"]
            and job_cg.parent.name == f"{C.scope_unit(digest)}.scope"
            and settle_cg.get("kill_ok") is True and settle_cg.get("empty") is True
            and settle_cg.get("procs_left") == [] and settle_cg.get("path") == str(job_cg))
        res["driver_recheck"] = after
        checks = {
            "settled_ok": bool(rec and rec.get("ok")),
            "tree_complete": {"host", "child", "grandchild", "daemon"} <= set(tree),
            "tree_started_in_job_cgroup": all(v in (str(job_cg), "gone")
                                              for v in res["tree_in_job_cgroup_before_F"].values()),
            "path_outside_job_cgroup": all(
                not C._under(Path(res[k]), job_cg) for k in ("sentinel_cgroup", "watchdog_cgroup") if k in res),
            "cgroup_kill_ok": bool(rec and (rec["termination"].get("cgroup") or {}).get("kill_ok")),
            "cgroup_empty_at_settle": bool(rec and (rec["termination"].get("cgroup") or {}).get("empty") is True),
            "cgroup_empty_on_recheck": (after["procs"] == [] and after["populated"] is False)
                                       or after["removed_after_settle"],
            "all_pids_gone": not any(after["alive"].values()),
            "one_release": marker.exists() and marker.read_text() == "ok",
            "other_path_untouched": not (run / f"armed.{disabled}.json").exists(),
        }
        if launch:
            scope = f"{C.scope_unit(digest)}.scope"
            lrec = json.loads((run / C.LAUNCH_RECORD).read_bytes())
            checks["launch_record_scope"] = lrec.get("scope_unit") == C.scope_unit(digest) \
                and Path(str(lrec.get("own_cgroup"))).name == scope
            checks["watchdog_in_plan_scope"] = Path(res.get("watchdog_cgroup", "")).name == scope \
                and Path(res["job_cgroup"]).parent.name == scope
            checks["driver_outside_scope"] = not C._under(C.cgroup_of("self") or Path("/"), job_cg.parent)
        if rec:
            term = rec["termination"]
            res["timeline"] = {"term_minus_F": round(term["term_at"] - plan.F, 3),
                               "gone_minus_F": round(term["confirmed_at"] - plan.F, 3),
                               "release_minus_F": round(rec["release"]["done_at"] - plan.F, 3),
                               "settled_minus_F": round(rec["settled_at"] - plan.F, 3),
                               "within_R": rec["within_R"], "reason": rec["reason"]}
            if variant == "deadline":
                checks["term_at_F"] = plan.F <= term["term_at"] <= plan.F + C.JITTER_S
                checks["gone_by_F+5"] = term["confirmed_at"] <= plan.F + 5.0
                checks["release_by_F+18"] = rec["release"]["done_at"] <= plan.F + 18.0
            else:
                checks["fired_before_F"] = term["term_at"] < plan.F
                checks["reason"] = rec["reason"] == ("host_exit" if alone == "in_job" else "leader_exit")
            checks["within_R"] = bool(rec["within_R"])
        res["checks"] = checks
        res["pass"] = all(checks.values())
    except BaseException as exc:  # noqa: BLE001 - recorded
        res["error"] = f"{type(exc).__name__}: {exc}"
        res["pass"] = False
    finally:
        for pid in _read_pids(pids).values():
            if _alive(pid):
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass
        if job is not None:
            try:
                job.wait(5)
            except subprocess.TimeoutExpired:
                job.kill()
    return res


def main(argv: list[str]) -> int:
    launch = "--launch" in argv[2:]  # residual 4: path 2 alone, started through launch_contained
    out = Path(argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=False)
    runs = []
    for alone in (("external",) if launch else ("in_job", "external")):
        for variant in ("deadline", "host_kill"):
            r = run_one(out / f"{alone}-{variant}", alone, variant, launch=launch)
            runs.append(r)
            print(json.dumps({"alone": alone, "variant": variant, "pass": r["pass"],
                              "timeline": r.get("timeline"), "error": r.get("error")}), flush=True)
    summary = {"schema": "b4f_cgroup_dryrun/v1", "host": os.uname().nodename, "kernel": os.uname().release,
               "python": sys.version.split()[0], "driver_cgroup": str(C.cgroup_of("self")),
               "runs": runs, "pass": all(r["pass"] for r in runs)}
    (out / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True, default=str))
    return 0 if summary["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
