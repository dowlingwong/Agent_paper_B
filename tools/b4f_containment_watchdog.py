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


def _subreaper() -> bool:
    if not sys.platform.startswith("linux"):
        return False
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        return libc.prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0) == 0
    except (OSError, AttributeError):
        return False


def main(argv: list[str]) -> int:
    run_dir, digest = Path(argv[1]), argv[2]
    plan = C.load_plan(run_dir, digest)
    if plan.disabled_path == "external":
        return 2
    F = plan.F  # immutable from here on
    reaper = _subreaper()
    me = os.getpid()
    C._write_excl(run_dir / "armed.external.json",
                  C._canon({"path": "external", "pid": me, "start": C.start_identity(me),
                            "sid": os.getsid(0), "plan_sha256": digest, "F": F, "subreaper": reaper}), 0o444)
    admitted = run_dir / "admitted.json"
    while not admitted.exists():
        if time.time() >= F:
            term = {"tracked": [], "left": [], "empty": True, "terminate_s": 0.0, "spawned": False}
            C.settle(run_dir, "external", plan, digest, "not_admitted", term)
            return 0
        time.sleep(C.POLL_S)
    out = open(run_dir / "job.out", "ab")
    job = subprocess.Popen(list(plan.job_argv), start_new_session=True, close_fds=True,
                           stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                           env={**os.environ, "B4F_CONTAINMENT_RUN_DIR": str(run_dir),
                                "B4F_CONTAINMENT_PLAN_SHA256": digest})
    leader_start = C.start_identity(job.pid)
    C._write_excl(run_dir / "job.external.json",
                  C._canon({"leader_pid": job.pid, "leader_start": leader_start, "sid": job.pid}), 0o444)
    tracker = C.TreeTracker(job.pid, job.pid, reaper_pid=me if reaper else None)
    reason = "deadline"
    while time.time() < F:
        tracker.snapshot()
        if job.poll() is not None:
            reason = "leader_exit"
            break
        C.reap_children()
        time.sleep(min(C.POLL_S, max(0.0, F - time.time())))
    term = C.terminate_tree(tracker)
    term["leader_rc"] = job.poll()
    term["spawned"] = True
    C.settle(run_dir, "external", plan, digest, reason, term)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
