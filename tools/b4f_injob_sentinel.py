"""§4F containment path 1 as an independent process (compute/20261219-75 add. 93 F2/F3, add. 94 F10).

Usage (exec'd by ``InJobDeadman.arm`` only):
    python3 -I -B tools/b4f_injob_sentinel.py RUN_DIR PLAN_SHA256 HOST_PID HOST_START CTL_FD

The host (the job process that calls ``arm``) starts this sentinel **before** any workload, in a new
session, so it is
  (i)   independent of the host's lifetime: a SIGKILL, OOM kill or segfault of the host does not end it,
        and the job's ``killpg``/session signals do not reach it (own session, own process group);
  (ii)  on its own timer: a separate interpreter, so a GIL-holding or hung workload cannot starve it;
  (iii) on its own whole-tree membership: it snapshots the host's tree (ppid walk from the host and every
        member seen, the host's session and group) with start identities every ``SENTINEL_POLL_S``; on
        Linux the host is made a child subreaper before the sentinel starts, so double-fork/setsid
        orphans re-parent to the host and stay in the walk; on Darwin (development only) membership also
        follows the kernel's parent unique id, which survives re-parenting;
  (iv)  settling through the bound commands: at F, or as soon as the host dies without disarming, it
        terminates the tree, runs the bound drain and the exactly-once release, and writes
        ``settled.in_job.json`` — whether or not the host is still there.

Disarm: the host writes ``D`` to the control pipe (an fd only the host holds; it is not inheritable).
The sentinel then exits without firing only if the tree and the job cgroup, apart from the host, are
confirmed empty by fresh scans (add. 99 N19); otherwise it fires (reason ``disarm_tree_alive``).
End-of-file without ``D`` means the host died: the sentinel fires at once (reason ``host_exit``).
"""
from __future__ import annotations

import os
import select
import signal
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from r1.c3 import b4f_containment as C  # noqa: E402


def main(argv: list[str]) -> int:
    run_dir, digest = Path(argv[1]), argv[2]
    host_pid, host_start, ctl = int(argv[3]), argv[4], int(argv[5])
    for sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM, signal.SIGPIPE):
        signal.signal(sig, signal.SIG_IGN)  # only SIGKILL by pid ends it; the job cannot reach it by group
    plan = C.load_plan(run_dir, digest)
    if plan.disabled_path == "in_job":
        return 2
    F = plan.F  # immutable from here on
    me = os.getpid()
    if C.start_identity(host_pid) != host_start:
        return 3  # the host is already gone: never arm on a reused pid
    job_cg = own_cg = None
    if plan.lane_cgroup:  # add. 95: leave the job sub-cgroup for an own sibling leaf before arming
        try:
            job_cg, base = C.load_job_cgroup(run_dir, digest)
            host_cg = C.cgroup_of(host_pid)
            if host_cg is None or not C._under(host_cg, job_cg):
                raise C.ContainmentError(f"lane cgroup: the host is in {host_cg}, not in {job_cg}")
            own_cg = base / C.cgroup_names(digest)[1]
            os.mkdir(own_cg, 0o755)
            C.enter_cgroup(own_cg)
            now_cg = C.cgroup_of("self")
            if now_cg != own_cg or C._under(now_cg, job_cg):
                raise C.ContainmentError(f"lane cgroup: the sentinel is in {now_cg}, not in {own_cg}")
        except (OSError, C.ContainmentError) as exc:
            C._write_excl(run_dir / "refused.in_job.json",
                          C._canon({"path": "in_job", "pid": me, "error": f"{type(exc).__name__}: {exc}"}), 0o444)
            return 4
    tracker = C.TreeTracker(host_pid, os.getsid(host_pid), cgroup=job_cg)
    # add. 99 N19: a host that is not its own session leader (only possible without path 2, N21) shares its
    # session with foreign processes: never adopt or signal them by session or group.
    tracker.session_rule = tracker.sid == host_pid
    tracker.seen[host_pid] = host_start
    tracker.exclude = {me}
    tracker.snapshot()
    C._write_excl(run_dir / "armed.in_job.json",
                  C._canon({"path": "in_job", "process": True, "pid": me, "start": C.start_identity(me),
                            "sid": os.getsid(0), "host_pid": host_pid, "host_start": host_start,
                            "host_sid": tracker.sid, "session_rule": tracker.session_rule,
                            "plan_sha256": digest, "F": F,
                            "job_cgroup": None if job_cg is None else str(job_cg),
                            "own_cgroup": None if own_cg is None else str(own_cg)}), 0o444)
    reason, error, alive_at_disarm = "deadline", None, None
    try:
        while True:
            now = time.time()
            if now >= F:
                break
            r, _, _ = select.select([ctl], [], [], min(C.SENTINEL_POLL_S, max(0.0, F - now)))
            if r:
                data = os.read(ctl, 1)
                if data == b"D":
                    # add. 99 N19: a disarm ends path 1 only when the tree (and the job cgroup), apart from
                    # the host itself, is confirmed empty; otherwise the sentinel fires and settles.
                    left = C.disarm_leftovers(tracker, host_pid)
                    if left["empty"]:
                        C._write_excl(run_dir / "disarmed.in_job.json",
                                      C._canon({"path": "in_job", "pid": me, "at": time.time(),
                                                "tree_empty_scans": left["empty_scans"]}), 0o444)
                        return 0
                    reason, alive_at_disarm = "disarm_tree_alive", left["members"]
                    break
                if not data:
                    reason = "host_exit"
                    break
            # add. 99 N18: host death without relying on pipe EOF (a fork()ed worker may still hold the
            # write end): the host's start identity is re-checked every poll (SENTINEL_POLL_S <= 1 s).
            if C.start_identity(host_pid) != host_start or C._is_zombie(host_pid):
                reason = "host_exit"
                break
            tracker.snapshot()
    except BaseException as exc:  # noqa: BLE001 - recorded in the settlement
        reason, error = "sentinel_error", f"{type(exc).__name__}: {exc}"
    term = C.terminate_tree(tracker)
    term["host_alive_at_settle"] = C.start_identity(host_pid) == host_start and not C._is_zombie(host_pid)
    if error is not None:
        term["error"] = error
    if alive_at_disarm is not None:
        term["alive_at_disarm"] = alive_at_disarm
    C.settle(run_dir, "in_job", plan, digest, reason, term)
    return 0 if error is None else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
