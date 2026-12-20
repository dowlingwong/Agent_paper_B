"""§4F containment path 2: the external watchdog (compute/20261219-75 add. 88 item 2).

Usage: python3 -I -B tools/b4f_containment_watchdog.py RUN_DIR PLAN_SHA256

Started before the job, in its own session (``start_new_session``), so it is outside the job's process
tree.  It reads the sealed plan once (the deadline F is immutable thereafter), arms
(``armed.external.json``), waits for admission (``admitted.json``), then spawns the job in a new session.
On Linux it is a child subreaper, so orphaned or re-``setsid`` workers re-parent to it and stay tracked.
At F, or when the leader exits, it terminates the whole tree, confirms it empty, runs the drain check and
the release, and writes ``settled.external.json``.  If admission never comes before F it settles with
nothing spawned.
"""
from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from r1.c3 import b4f_containment as C  # noqa: E402

PR_SET_CHILD_SUBREAPER = 36
ARM_WAIT_S = 30.0  # add. 93 F4: a production job must arm path 1 within this bound (every T >= 95 s)


def _subreaper() -> bool:
    if not sys.platform.startswith("linux"):
        return False
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        return libc.prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0) == 0
    except (OSError, AttributeError):
        return False


def _exclude_sentinel(run_dir: Path, tracker: C.TreeTracker, leader_pid: int, leader_start: str | None) -> None:
    """add. 93 F8 / add. 94: never kill the path 1 sentinel (its own session) before it settles. Only a
    record naming this leader as host, with the sentinel's live start identity, is honoured."""
    try:
        rec = json.loads((run_dir / "armed.in_job.json").read_bytes())
    except (OSError, ValueError):
        return
    if not isinstance(rec, dict) or not rec.get("process") or rec.get("host_pid") != leader_pid \
            or rec.get("host_start") != leader_start:
        return
    pid = rec.get("pid")
    if isinstance(pid, int) and C.start_identity(pid) == rec.get("start") and C._sid(pid) == pid:
        tracker.exclude.add(pid)
        tracker.seen.pop(pid, None)


def main(argv: list[str]) -> int:
    run_dir, digest = Path(argv[1]), argv[2]
    plan = C.load_plan(run_dir, digest)
    if plan.disabled_path == "external":
        return 2
    F = plan.F  # immutable from here on
    reaper = _subreaper()
    me = os.getpid()
    job_cg = None
    if plan.lane_cgroup:  # add. 95: the job sub-cgroup exists before arming, or this path never arms
        try:
            job_cg = Path(C.prepare_job_cgroup(run_dir, digest)["job"])
        except (OSError, C.ContainmentError) as exc:
            C._write_excl(run_dir / "refused.external.json",
                          C._canon({"path": "external", "pid": me, "error": f"{type(exc).__name__}: {exc}"}), 0o444)
            return 4
    C._write_excl(run_dir / "armed.external.json",
                  C._canon({"path": "external", "pid": me, "start": C.start_identity(me),
                            "sid": os.getsid(0), "plan_sha256": digest, "F": F, "subreaper": reaper,
                            "own_cgroup": None if job_cg is None else str(C.cgroup_of("self")),
                            "job_cgroup": None if job_cg is None else str(job_cg)}), 0o444)
    admitted = run_dir / "admitted.json"
    while not admitted.exists():
        if time.time() >= F:
            now = time.time()
            term = {"tracked": [], "left": [], "empty": True, "empty_scans": C.EMPTY_SCANS,
                    "terminate_s": 0.0, "term_at": now, "confirmed_at": now, "spawned": False}
            C.settle(run_dir, "external", plan, digest, "not_admitted", term)
            return 0
        time.sleep(C.POLL_S)
    # add. 93 F5: from admission on, every exit (spawn failure, any exception) ends in terminate ->
    # drain -> release -> durable settlement, with the error recorded.
    job, tracker, reason, error = None, None, "deadline", None
    in_job_needed = plan.disabled_path is None  # production: path 1 must arm too (F4)
    arm_by = min(F, time.time() + ARM_WAIT_S)
    try:
        out = open(run_dir / "job.out", "ab")
        job = subprocess.Popen(list(plan.job_argv), start_new_session=True, close_fds=True,
                               stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                               env={**os.environ, "B4F_CONTAINMENT_RUN_DIR": str(run_dir),
                                    "B4F_CONTAINMENT_PLAN_SHA256": digest},
                               # add. 95: the job enters its sub-cgroup before exec, so before any fork
                               preexec_fn=None if job_cg is None else (lambda: C.enter_cgroup(job_cg)))
        tracker = C.TreeTracker(job.pid, job.pid, reaper_pid=me if reaper else None, cgroup=job_cg)
        leader_start = C.start_identity(job.pid)
        leader_cg = None if job_cg is None else C.cgroup_of(job.pid)
        C._write_excl(run_dir / "job.external.json",
                      C._canon({"leader_pid": job.pid, "leader_start": leader_start, "sid": job.pid,
                                "leader_cgroup": None if leader_cg is None else str(leader_cg)}), 0o444)
        if job_cg is not None and leader_cg != job_cg and C.child_status(job.pid) is None:
            raise C.ContainmentError(f"lane cgroup: the job leader is in {leader_cg}, not {job_cg}")
        while time.time() < F:
            _exclude_sentinel(run_dir, tracker, job.pid, leader_start)
            tracker.snapshot()
            if C.child_status(job.pid) is not None:  # F6: never Popen.poll after a waitpid(-1)
                reason = "leader_exit"
                break
            if in_job_needed and time.time() >= arm_by and not (run_dir / "armed.in_job.json").exists():
                reason = "in_job_not_armed"  # F4: no useful work without both paths
                break
            C.reap_children()
            time.sleep(min(C.POLL_S, max(0.0, F - time.time())))
    except BaseException as exc:  # noqa: BLE001 - recorded in the settlement
        reason, error = "watchdog_error", f"{type(exc).__name__}: {exc}"
    finally:
        if tracker is not None:
            _exclude_sentinel(run_dir, tracker, job.pid, leader_start)
            term = C.terminate_tree(tracker)
        else:
            now = time.time()
            term = {"tracked": [], "left": [], "empty": True, "empty_scans": C.EMPTY_SCANS,
                    "terminate_s": 0.0, "term_at": now, "confirmed_at": now}
        term["spawned"] = job is not None
        term["leader_rc"] = None if job is None else C.exit_code(C.child_status(job.pid))
        if error is not None:
            term["error"] = error
        C.settle(run_dir, "external", plan, digest, reason, term)
    return 0 if error is None else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
