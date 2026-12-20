"""§4F per-span containment (compute/20261219-75 add. 88 item 2; Science stage-conditions ruling).

Each priced span binds an all-inclusive reservation R separately from the useful time T:

    F = t0 + LEAD_S + T          (the immutable kill deadline)
    F + TAIL_S <= t0 + R          (termination, drain, release, settlement and skew fit inside R)

with LEAD_S = 4 and TAIL_S = 21, so T = R - 25.  The 25 s are added once: R is all-inclusive and
``useful_seconds`` refuses any T that would add them again.

Two independent pre-armed paths:

* Path 1, in-job (``InJobDeadman``): an independent sentinel process (``tools/b4f_injob_sentinel.py``,
  add. 93/94) armed by the job before any work, in its own session, with its own timer, outliving the
  job; at F (or on host death) it terminates the job tree and settles through the bound commands.
* Lane cgroup (add. 95, choice (a), plan field ``lane_cgroup``): the job runs in a job sub-cgroup of a
  delegated cgroup v2 user scope; both paths sit outside it, terminate through ``cgroup.kill`` and
  confirm the job subtree empty. Production admission on Linux refuses without it. Residual: a same-uid
  workload can still kill a sentinel by pid or migrate itself out of the job sub-cgroup (both need
  deliberate hostile code); each path is then the other's backstop.
* Path 2, external (``tools/b4f_containment_watchdog.py``): a separate process started **before** the
  job, in its own session, outside the job's process tree.  It spawns the job itself into a new session,
  becomes a child subreaper on Linux (orphaned and re-``setsid`` workers re-parent to it), snapshots the
  descendants with their start identity every poll, and at F (or when the leader exits) terminates the
  whole tree, confirms nothing is left, checks the GPU drain, runs the release and writes a durable
  settlement record.  A pidfd on the leader alone is not used and would not be sufficient.

The plan is sealed once (O_EXCL, mode 0400, fsync) and bound by its SHA-256; both paths read the deadline
from the sealed plan and never from a mutable source.  ``admit`` refuses a production start unless both
paths are armed against the same plan digest.  Proof mode (one path disabled) is recorded in the plan
and is never admissible for production.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

SCHEMA = "b4f_containment_plan/v1"
SETTLEMENT_SCHEMA = "b4f_containment_settlement/v1"
LEAD_S = 4.0
TAIL_S = 21.0
# Tail phases after F (8h r2 liability terms; they sum to TAIL_S).
GRACE_S = 3.0          # SIGTERM -> SIGKILL
ESCALATION_S = 2.0     # SIGKILL -> confirmed empty tree
DRAIN_S = 10.0         # GPU drain
CONFIRM_S = 3.0        # release confirmation
SKEW_BILLING_S = 2.0
JITTER_S = 1.0
assert GRACE_S + ESCALATION_S + DRAIN_S + CONFIRM_S + SKEW_BILLING_S + JITTER_S == TAIL_S

# Ruling: R of 364 / 526 / 30,604 / 120 permits T of at most 339 / 501 / 30,579 / 95 s.
PRICED_SPANS_R: Mapping[str, float] = {
    "short_364": 364.0,
    "short_526": 526.0,
    "row_30604": 30604.0,
    "control_120": 120.0,
}
PATHS = ("in_job", "external")
POLL_S = 0.25


class ContainmentError(RuntimeError):
    pass


def useful_seconds(R: float, T: float | None = None) -> float:
    """Return T for reservation R (T = R - 25); refuse a T that does not fit or re-adds the 25 s."""
    R = float(R)
    if not math.isfinite(R) or R <= LEAD_S + TAIL_S:
        raise ContainmentError(f"reservation R={R!r} must exceed LEAD_S + TAIL_S = {LEAD_S + TAIL_S}")
    t_max = R - LEAD_S - TAIL_S
    if T is None:
        return t_max
    T = float(T)
    if not math.isfinite(T) or T <= 0.0 or T > t_max + 1e-9:
        raise ContainmentError(f"useful time T={T!r} exceeds R - 25 = {t_max} (the 25 s are counted once)")
    return T


@dataclass(frozen=True)
class Plan:
    span: str
    R: float
    T: float
    t0: float            # wall clock (time.time()) at admission
    F: float             # t0 + LEAD_S + T
    hard_end: float      # t0 + R
    release_argv: tuple[str, ...]
    drain_argv: tuple[str, ...]
    disabled_path: str | None   # proof mode only
    job_argv: tuple[str, ...]
    lane_cgroup: bool = False   # add. 95: the job runs in a delegated cgroup v2 job sub-cgroup

    def to_json(self) -> dict[str, Any]:
        return {"schema": SCHEMA, "span": self.span, "R": self.R, "T": self.T, "t0": self.t0, "F": self.F,
                "hard_end": self.hard_end, "lead_s": LEAD_S, "tail_s": TAIL_S,
                "release_argv": list(self.release_argv), "drain_argv": list(self.drain_argv),
                "disabled_path": self.disabled_path, "job_argv": list(self.job_argv),
                "lane_cgroup": bool(self.lane_cgroup)}


def make_plan(span: str, t0: float, *, job_argv: Iterable[str], release_argv: Iterable[str],
              drain_argv: Iterable[str] = (), T: float | None = None, disabled_path: str | None = None,
              spans: Mapping[str, float] = PRICED_SPANS_R, lane_cgroup: bool = False) -> Plan:
    if span not in spans:
        raise ContainmentError(f"unknown priced span {span!r}")
    if disabled_path is not None and disabled_path not in PATHS:
        raise ContainmentError(f"disabled_path must be one of {PATHS}")
    R = float(spans[span])
    T = useful_seconds(R, T)
    job_argv, release_argv = tuple(map(str, job_argv)), tuple(map(str, release_argv))
    if not job_argv:
        raise ContainmentError("job_argv is required")
    if not release_argv:
        raise ContainmentError("release_argv is required (release is part of settlement)")
    F = float(t0) + LEAD_S + T
    hard_end = float(t0) + R
    if F + TAIL_S > hard_end + 1e-9:
        raise ContainmentError("F + TAIL_S exceeds t0 + R")
    return Plan(span, R, T, float(t0), F, hard_end, release_argv, tuple(map(str, drain_argv)),
                disabled_path, job_argv, bool(lane_cgroup))


def _canon(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def _write_excl(path: Path, data: bytes, mode: int = 0o400) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        os.write(fd, data)
        os.fsync(fd)
    finally:
        os.close(fd)
    dfd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


def seal_plan(run_dir: Path, plan: Plan) -> str:
    """Write plan.json once (O_EXCL, 0400, fsync) and return its SHA-256."""
    data = _canon(plan.to_json())
    _write_excl(Path(run_dir) / "plan.json", data)
    return hashlib.sha256(data).hexdigest()


def load_plan(run_dir: Path, digest: str) -> Plan:
    data = (Path(run_dir) / "plan.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ContainmentError("plan digest mismatch")
    d = json.loads(data)
    if d.get("schema") != SCHEMA or d.get("lead_s") != LEAD_S or d.get("tail_s") != TAIL_S:
        raise ContainmentError("plan schema/constants mismatch")
    if not isinstance(d.get("lane_cgroup"), bool):
        raise ContainmentError("plan does not bind lane_cgroup (add. 95)")
    p = Plan(d["span"], d["R"], d["T"], d["t0"], d["F"], d["hard_end"], tuple(d["release_argv"]),
             tuple(d["drain_argv"]), d["disabled_path"], tuple(d["job_argv"]), d["lane_cgroup"])
    if abs(p.F - (p.t0 + LEAD_S + p.T)) > 1e-6 or p.F + TAIL_S > p.hard_end + 1e-6:
        raise ContainmentError("plan arithmetic mismatch")
    return p


# ---------------------------------------------------------------- process identity and tree
# Production (Ada, Linux) reads /proc.  The Darwin backend (libproc via ctypes, no ``ps``) exists for the
# Mac development tests only.

_HAVE_PROC = os.path.isdir("/proc/self")
_libproc = None


def _darwin_lib():
    global _libproc
    if _libproc is None:
        import ctypes
        import ctypes.util
        _libproc = ctypes.CDLL(ctypes.util.find_library("proc") or "/usr/lib/libproc.dylib", use_errno=True)
    return _libproc


def _darwin_info(pid: int) -> tuple[int, int, str, int] | None:
    """(ppid, pgid, start identity, status) from PROC_PIDTBSDINFO; None if not visible."""
    import ctypes
    import struct
    buf = ctypes.create_string_buffer(136)
    n = _darwin_lib().proc_pidinfo(int(pid), 3, ctypes.c_uint64(0), buf, 136)
    if n != 136:
        return None
    raw = buf.raw
    status, = struct.unpack_from("<I", raw, 4)
    ppid, = struct.unpack_from("<I", raw, 16)
    pgid, = struct.unpack_from("<I", raw, 100)
    sec, usec = struct.unpack_from("<QQ", raw, 120)
    return ppid, pgid, f"darwin:{sec}.{usec:06d}", status


def _darwin_uniq(pid: int) -> tuple[int, int] | None:
    """(unique id, parent unique id) from PROC_PIDT_BSDINFOWITHUNIQID. The parent unique id is fixed at
    fork and survives re-parenting, so a double-fork/setsid orphan stays linked (development backend)."""
    import ctypes
    import struct
    buf = ctypes.create_string_buffer(192)
    n = _darwin_lib().proc_pidinfo(int(pid), 18, ctypes.c_uint64(0), buf, 192)
    if n != 192:
        return None
    return struct.unpack_from("<QQ", buf.raw, 136 + 16)


def _linux_stat(pid: int) -> list[str] | None:
    try:
        with open(f"/proc/{pid}/stat", "rb") as fh:
            raw = fh.read().decode(errors="replace")
        return raw[raw.rindex(")") + 2:].split()
    except (OSError, ValueError):
        return None


def start_identity(pid: int) -> str | None:
    """A start identity that survives pid reuse: /proc starttime (Linux), libproc start time (Darwin)."""
    if _HAVE_PROC:
        f = _linux_stat(pid)
        return ("proc:" + f[19]) if f and len(f) > 19 else None
    info = _darwin_info(pid)
    return info[2] if info else None


def process_table() -> list[tuple[int, int, int]]:
    """(pid, ppid, pgid) for every visible process."""
    rows: list[tuple[int, int, int]] = []
    if _HAVE_PROC:
        for name in os.listdir("/proc"):
            if name.isdigit():
                f = _linux_stat(int(name))
                if f and len(f) > 2:
                    rows.append((int(name), int(f[1]), int(f[2])))
        return rows
    import ctypes
    lib = _darwin_lib()
    cap = 8192
    while True:
        arr = (ctypes.c_int * cap)()
        n = lib.proc_listallpids(arr, ctypes.sizeof(arr))
        if n < cap:
            break
        cap *= 2
    for pid in arr[:max(n, 0)]:
        info = _darwin_info(pid) if pid > 0 else None
        if info:
            rows.append((pid, info[0], info[1]))
    return rows


def _sid(pid: int) -> int | None:
    try:
        return os.getsid(pid)
    except OSError:
        return None


# ---------------------------------------------------------------- lane cgroup (add. 95, choice (a))
# The job runs in a job sub-cgroup of a delegated cgroup v2 user scope (``systemd-run --user --scope
# -p Delegate=yes``). Both paths sit outside it, each in its own process: path 2 in the scope itself,
# path 1 in its own sibling leaf. Each path terminates through ``cgroup.kill`` and confirms
# ``cgroup.procs`` (the whole job subtree) empty and ``cgroup.events`` unpopulated on repeated fresh reads;
# start-identity tracking stays the secondary record. Membership no longer depends on the host, the
# session or the process group, so a double-fork + setsid orphan stays a member after host death.

CGROUP_FS = Path("/sys/fs/cgroup")
JOB_CGROUP_RECORD = "cgroup.job.json"
_LINUX = sys.platform.startswith("linux")


def cgroup_names(digest: str) -> tuple[str, str]:
    """(job sub-cgroup, path 1 sentinel leaf), both bound to the plan digest."""
    return f"b4f-job-{digest[:16]}", f"b4f-p1-{digest[:16]}"


def cgroup_of(pid: int | str = "self") -> Path | None:
    """The cgroup v2 directory of ``pid`` (``/proc/PID/cgroup`` line ``0::``), or None."""
    try:
        text = Path(f"/proc/{pid}/cgroup").read_text()
    except OSError:
        return None
    for line in text.splitlines():
        if line.startswith("0::"):
            rel = line[3:].strip()
            if not rel.startswith("/") or rel.endswith("(deleted)"):
                return None
            return CGROUP_FS / rel.lstrip("/")
    return None


def _under(path: Path, ancestor: Path) -> bool:
    return path == ancestor or ancestor in path.parents


def cgroup_tree_procs(cg: Path) -> list[int] | None:
    """Every pid in ``cg`` and its descendant cgroups (``cgroup.procs``), or None if unreadable."""
    out: list[int] = []
    try:
        for d, _, files in os.walk(cg):
            if "cgroup.procs" in files:
                out += [int(x) for x in (Path(d) / "cgroup.procs").read_text().split()]
    except (OSError, ValueError):
        return None
    if not (Path(cg) / "cgroup.procs").exists():
        return None
    return sorted(set(out))


def cgroup_populated(cg: Path) -> bool | None:
    try:
        for line in (Path(cg) / "cgroup.events").read_text().splitlines():
            k, _, v = line.partition(" ")
            if k == "populated":
                return v.strip() != "0"
    except OSError:
        pass
    return None


def cgroup_kill(cg: Path) -> bool:
    """SIGKILL every process of ``cg`` and its descendants, atomically against forks (kernel >= 5.14)."""
    try:
        with open(Path(cg) / "cgroup.kill", "w") as fh:
            fh.write("1")
        return True
    except OSError:
        return False


def cgroup_empty(cg: Path) -> bool:
    """Fail closed: empty only if cgroup.procs is readable and empty over the subtree and unpopulated."""
    return cgroup_tree_procs(cg) == [] and cgroup_populated(cg) is False


def enter_cgroup(cg: Path) -> None:
    """Move the calling process into ``cg`` (used as the job's preexec and by the sentinel)."""
    with open(Path(cg) / "cgroup.procs", "w") as fh:
        fh.write("0")


def prepare_job_cgroup(run_dir: Path, digest: str) -> dict[str, Any]:
    """Create the job sub-cgroup below the caller's (delegated) cgroup and record it once (O_EXCL).

    Called by whoever spawns the job: path 2, or the proof harness when path 2 is disabled. Refuses
    (ContainmentError) without cgroup v2, without a writable delegated parent, if the sub-cgroup exists
    already, or if ``cgroup.kill`` is unavailable."""
    if not (CGROUP_FS / "cgroup.controllers").exists():
        raise ContainmentError("lane cgroup: no cgroup v2 hierarchy")
    base = cgroup_of("self")
    if base is None or not os.access(base, os.W_OK) or not os.access(base / "cgroup.procs", os.W_OK):
        raise ContainmentError(f"lane cgroup: the caller's cgroup {base} is not a writable delegated parent")
    job = base / cgroup_names(digest)[0]
    try:
        os.mkdir(job, 0o755)
    except OSError as exc:
        raise ContainmentError(f"lane cgroup: cannot create the job sub-cgroup {job}: {exc}") from exc
    if not (job / "cgroup.kill").exists():
        raise ContainmentError("lane cgroup: cgroup.kill is unavailable")
    if not cgroup_empty(job):
        raise ContainmentError("lane cgroup: the new job sub-cgroup is not empty")
    rec = {"base": str(base), "job": str(job), "plan_sha256": digest, "creator_pid": os.getpid(),
           "creator_start": start_identity(os.getpid())}
    _write_excl(Path(run_dir) / JOB_CGROUP_RECORD, _canon(rec), 0o444)
    return rec


def load_job_cgroup(run_dir: Path, digest: str) -> tuple[Path, Path]:
    """(job sub-cgroup, delegated parent) from the record, checked against the digest and the layout."""
    try:
        rec = json.loads((Path(run_dir) / JOB_CGROUP_RECORD).read_bytes())
    except (OSError, ValueError) as exc:
        raise ContainmentError("lane cgroup: no job sub-cgroup record") from exc
    if not isinstance(rec, dict) or rec.get("plan_sha256") != digest:
        raise ContainmentError("lane cgroup: the job sub-cgroup record names another plan")
    job, base = Path(str(rec.get("job"))), Path(str(rec.get("base")))
    if job.name != cgroup_names(digest)[0] or job.parent != base or not _under(base, CGROUP_FS):
        raise ContainmentError("lane cgroup: the job sub-cgroup record has the wrong layout")
    if not (job / "cgroup.kill").exists():
        raise ContainmentError("lane cgroup: cgroup.kill is unavailable on the job sub-cgroup")
    return job, base


class TreeTracker:
    """Tracks every process ever seen in the job tree, keyed by (pid, start identity).

    Membership: descendants of ``root_pid`` by ppid walk, plus every process in the job's session or
    process group, plus processes re-parented to ``reaper_pid`` (the watchdog as subreaper).
    """

    def __init__(self, root_pid: int, sid: int, reaper_pid: int | None = None, cgroup: Path | None = None):
        self.root_pid, self.sid, self.reaper_pid = root_pid, sid, reaper_pid
        self.cgroup = cgroup  # add. 95: the job sub-cgroup; every process in its subtree is a member
        # add. 99 N19: the session/group rule (membership and killpg) is sound only when the root is its own
        # session leader; for any other root the session holds foreign processes, so the rule is off.
        self.session_rule = True
        self.seen: dict[int, str] = {}
        self.exclude = {os.getpid()}
        self.uniq_seen: set[int] = set()  # Darwin: unique ids of members ever seen

    def _same(self, pid: int) -> bool:
        """add. 93 F7: a tracked pid counts only while its current start identity is the recorded one."""
        ident = self.seen.get(pid)
        return ident is None or start_identity(pid) == ident

    def snapshot(self) -> None:
        rows = process_table()
        children: dict[int, list[int]] = {}
        for pid, ppid, _ in rows:
            children.setdefault(ppid, []).append(pid)
        members = set()
        # add. 93 F7: descend only from pids whose start identity still matches (never a reused pid)
        stack = [p for p in [self.root_pid] + list(self.seen) if self._same(p)]
        if self.reaper_pid is not None:
            stack += children.get(self.reaper_pid, [])
        while stack:
            p = stack.pop()
            if p in members or p in self.exclude or not self._same(p):
                continue
            members.add(p)
            stack.extend(children.get(p, []))
        for pid, _, pgid in rows if self.session_rule else ():
            if pid in self.exclude:
                continue
            if pgid == self.sid or _sid(pid) == self.sid:
                members.add(pid)
        if self.cgroup is not None:  # add. 95: kernel membership, independent of host, session and group
            members.update(p for p in (cgroup_tree_procs(self.cgroup) or []) if p not in self.exclude)
        if not _HAVE_PROC:  # Darwin development backend: follow parent unique ids to a fixpoint (F3)
            uniq = {pid: _darwin_uniq(pid) for pid, _, _ in rows if pid not in self.exclude}
            known = self.uniq_seen | {uniq[p][0] for p in members if uniq.get(p)}
            grown = True
            while grown:
                grown = False
                for pid, u in uniq.items():
                    if u and pid not in members and u[1] in known and self._same(pid):
                        members.add(pid)
                        known.add(u[0])
                        grown = True
            self.uniq_seen = known
        for pid in members:
            if pid in self.seen:
                continue
            ident = start_identity(pid)
            if ident is not None:
                self.seen[pid] = ident

    def alive(self) -> list[int]:
        out = []
        for pid, ident in self.seen.items():
            if pid in self.exclude:
                continue
            if start_identity(pid) == ident and not _is_zombie(pid):
                out.append(pid)
        return out

    def signal_all(self, sig: int) -> None:
        # The in-job path lives inside the job's group: it signals members one by one and settles
        # before it kills itself.  The external watchdog is in its own session and also signals the group.
        if self.session_rule and os.getpgid(0) != self.sid:
            try:
                os.killpg(self.sid, sig)
            except OSError:
                pass
        for pid in self.alive():
            try:
                os.kill(pid, sig)
            except OSError:
                pass


def _is_zombie(pid: int) -> bool:
    if _HAVE_PROC:
        f = _linux_stat(pid)
        return f is None or f[0] in ("Z", "X")
    info = _darwin_info(pid)
    return info is None or info[3] == 5  # SZOMB


REAPED: dict[int, int] = {}  # add. 93 F6: wait status of every child reaped here, by pid


def reap_children() -> None:
    while True:
        try:
            pid, status = os.waitpid(-1, os.WNOHANG)
        except ChildProcessError:
            return
        if pid == 0:
            return
        REAPED[pid] = status


def child_status(pid: int) -> int | None:
    """add. 93 F6: the wait status of our child ``pid`` (reaped here or now), or None while it runs."""
    if pid in REAPED:
        return REAPED[pid]
    try:
        got, status = os.waitpid(pid, os.WNOHANG)
    except ChildProcessError:
        return REAPED.get(pid)
    if got == pid:
        REAPED[pid] = status
        return status
    return None


def exit_code(status: int | None) -> int | None:
    """Exit code, or minus the signal number for a signalled child (as ``Popen.returncode``)."""
    return None if status is None else os.waitstatus_to_exitcode(status)


EMPTY_SCANS = 3  # add. 93 F1: consecutive fresh empty scans before a tree counts as gone


def _sweep(tracker: TreeTracker, sig: int, until: float, clock: Callable[[], float]) -> list[int]:
    """Fresh snapshot -> signal every live member, repeated until a fresh scan is empty (or ``until``)."""
    while True:
        reap_children()
        tracker.snapshot()
        alive = tracker.alive()
        if not alive or clock() >= until:
            return alive
        tracker.signal_all(sig)
        time.sleep(0.02)


def terminate_tree(tracker: TreeTracker, clock: Callable[[], float] = time.time) -> dict[str, Any]:
    """SIGTERM, GRACE_S, then freeze and kill to a fixpoint, confirmed by fresh empty scans (add. 93 F1).

    After the grace, every member is stopped (SIGSTOP) until a fresh scan finds no new member, so no
    member can fork while the kill sweep runs; then SIGKILL is repeated over fresh scans until
    ``EMPTY_SCANS`` consecutive fresh scans are empty, within ESCALATION_S. ``left`` always comes from a
    fresh scan; ``empty`` is reported only after the consecutive empty scans.
    """
    tracker.snapshot()
    t_start = clock()
    tracker.signal_all(signal.SIGTERM)
    while clock() < t_start + GRACE_S:
        reap_children()
        tracker.snapshot()
        if not tracker.alive():
            break
        time.sleep(0.05)
    end_by = t_start + GRACE_S + ESCALATION_S
    cg = tracker.cgroup
    cg_rec: dict[str, Any] | None = None
    if cg is not None:  # add. 95: the kernel kills the whole job subtree at once, forks included
        cg_rec = {"path": str(cg), "kill_at": clock(), "kill_ok": cgroup_kill(cg)}
    frozen_n, sweeps = -1, 0
    while clock() < end_by:  # freeze to a fixpoint: no new member appears between two scans
        reap_children()
        tracker.snapshot()
        alive = tracker.alive()
        tracker.signal_all(signal.SIGSTOP)
        sweeps += 1
        if len(tracker.seen) == frozen_n or not alive:
            break
        frozen_n = len(tracker.seen)
        time.sleep(0.01)
    empty_scans, left = 0, []
    while clock() < end_by:
        if cg is not None:
            cgroup_kill(cg)
        left = _sweep(tracker, signal.SIGKILL, end_by, clock)
        if left or (cg is not None and not cgroup_empty(cg)):
            empty_scans = 0
            time.sleep(0.01)
            continue
        empty_scans += 1
        if empty_scans >= EMPTY_SCANS:
            break
        time.sleep(0.02)
    reap_children()
    tracker.snapshot()
    left = tracker.alive()  # fresh
    cg_empty = True
    if cg is not None:
        cg_empty = cgroup_empty(cg)  # fresh
        cg_rec.update(empty=cg_empty, procs_left=cgroup_tree_procs(cg), populated=cgroup_populated(cg))
    if left or not cg_empty:
        empty_scans = 0
    end = clock()
    # add. 92 proof standard: timestamped evidence (TERM at F; whole tree gone by F + 5).
    out = {"tracked": sorted(tracker.seen), "left": left,
           "empty": not left and cg_empty and empty_scans >= EMPTY_SCANS,
           "empty_scans": empty_scans, "freeze_sweeps": sweeps,
           "terminate_s": round(end - t_start, 3), "term_at": t_start, "confirmed_at": end}
    if cg_rec is not None:
        out["cgroup"] = cg_rec
    return out


def run_bounded(argv: tuple[str, ...], timeout_s: float) -> dict[str, Any]:
    if not argv:
        return {"argv": [], "rc": None, "ok": True, "skipped": True}
    try:
        r = subprocess.run(list(argv), capture_output=True, text=True, timeout=timeout_s,
                           start_new_session=True)
        return {"argv": list(argv), "rc": r.returncode, "ok": r.returncode == 0,
                "stdout": r.stdout[-2000:], "stderr": r.stderr[-2000:]}
    except subprocess.TimeoutExpired:
        return {"argv": list(argv), "rc": None, "ok": False, "timeout": True}
    except OSError as exc:
        return {"argv": list(argv), "rc": None, "ok": False, "error": repr(exc)}


def armings(run_dir: Path, plan: Plan, digest: str) -> dict[str, Any]:
    """add. 93 F4: the arming records of every enabled path, on this digest. Production needs both."""
    out: dict[str, Any] = {}
    for p in PATHS:
        if p == plan.disabled_path:
            out[p] = "disabled"
            continue
        try:
            rec = json.loads((Path(run_dir) / f"armed.{p}.json").read_bytes())
        except (OSError, ValueError):
            out[p] = None
            continue
        out[p] = rec if isinstance(rec, dict) and rec.get("plan_sha256") == digest and rec.get("F") == plan.F \
            else None
    out["all_enabled_armed"] = all(out[p] is not None for p in PATHS)
    return out


def _release_once(run_dir: Path, path: str, plan: Plan, clock: Callable[[], float]) -> dict[str, Any]:
    """add. 93 F8: exactly one release per run. The first path to claim ``release.claim`` (O_EXCL) runs
    the bound release and records ``release.json`` (O_EXCL); a later path runs nothing and adopts that
    record, waiting at most CONFIRM_S for it.

    add. 99 N20: if the claimant's start identity is gone (it died between claim and record), the waiting
    path takes the claim over through one O_EXCL ``release.takeover`` record and runs the bound release
    itself; only one path can take over, and the claimant can no longer write ``release.json``. The bound
    release is exactly-once by itself as well: it drops the unit's lease entry and refuses (lease kept)
    when the entry is already gone, so a release the dead claimant completed is never repeated."""
    run_dir = Path(run_dir)
    me = os.getpid()
    claim = {"path": path, "pid": me, "start": start_identity(me), "at": clock()}
    taken_over_from = None
    try:
        _write_excl(run_dir / "release.claim", _canon(claim), 0o444)
    except FileExistsError:
        end = clock() + CONFIRM_S
        while True:
            try:
                rec = json.loads((run_dir / "release.json").read_bytes())
                return dict(rec, adopted_by=path)
            except (OSError, ValueError):
                pass
            if taken_over_from is None:
                held = _claim_holder_gone(run_dir / "release.claim")
                if held is not None:
                    try:
                        _write_excl(run_dir / "release.takeover",
                                    _canon(dict(claim, at=clock(), dead_claimant=held)), 0o444)
                        taken_over_from = held
                        break
                    except FileExistsError:
                        taken_over_from = {}  # the other path took it over: wait for its record
            if clock() >= end:
                return {"ok": False, "adopted_by": path, "done_at": clock(),
                        "error": "release claimed by the other path, no record in time"}
            time.sleep(0.05)
    release = run_bounded(plan.release_argv, CONFIRM_S)
    release["done_at"] = clock()  # add. 92: release confirmed by F + 18
    release["claimed_by"] = path
    if taken_over_from:
        release["taken_over_from"] = taken_over_from
    _write_excl(run_dir / "release.json", _canon(release), 0o444)
    return release


def _claim_holder_gone(claim_path: Path) -> dict[str, Any] | None:
    """add. 99 N20: the claim record if its claimant is gone (start identity changed or absent, or a zombie);
    None while it lives or while the record cannot be read (never a proof of death)."""
    try:
        held = json.loads(claim_path.read_bytes())
        pid = int(held["pid"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    ident = start_identity(pid)
    recorded = held.get("start")
    if recorded is None:  # a claim without a start identity: gone only if the pid does not exist at all
        return held if ident is None else None
    return held if ident != recorded or _is_zombie(pid) else None


def settle(run_dir: Path, path: str, plan: Plan, digest: str, reason: str, term: dict[str, Any],
           clock: Callable[[], float] = time.time) -> dict[str, Any]:
    """Drain check, exactly-once release, durable settlement (O_EXCL per path).

    add. 93 F9: ``ok`` needs the whole tree confirmed gone, a recorded (non-skipped) drain, a confirmed
    release, every phase inside its bound (TERM no later than F + JITTER_S, tree gone by TERM + 5, drain
    by TERM + 15, release by TERM + 18) and the settlement within R. F4: and every enabled path armed."""
    drain = run_bounded(plan.drain_argv, DRAIN_S)
    drain["done_at"] = clock()  # add. 92: GPU drained by F + 15
    release = _release_once(Path(run_dir), path, plan, clock)
    end = clock()
    arms = armings(Path(run_dir), plan, digest)
    t = term.get("term_at")
    phases = {
        "term_by_F": t is not None and t <= plan.F + JITTER_S,
        "tree_gone_by_term+5": t is not None and bool(term.get("empty"))
        and term.get("confirmed_at", math.inf) <= t + GRACE_S + ESCALATION_S + 1e-6,
        "drain_recorded_by_term+15": t is not None and drain["ok"] and not drain.get("skipped")
        and drain["done_at"] <= t + GRACE_S + ESCALATION_S + DRAIN_S + 1e-6,
        "release_confirmed_by_term+18": t is not None and bool(release.get("ok"))
        and release.get("done_at", math.inf) <= t + GRACE_S + ESCALATION_S + DRAIN_S + CONFIRM_S + 1e-6,
    }
    if plan.lane_cgroup:  # add. 95: terminated through cgroup.kill, job subtree confirmed empty
        cgr = term.get("cgroup") or {}
        phases["lane_cgroup_killed_and_empty"] = bool(cgr.get("kill_ok")) and cgr.get("empty") is True
    within_R = end + SKEW_BILLING_S <= plan.hard_end + 1e-9
    rec = {"schema": SETTLEMENT_SCHEMA, "path": path, "plan_sha256": digest, "reason": reason,
           "F": plan.F, "hard_end": plan.hard_end,
           "termination": term, "drain": drain, "release": release, "settled_at": end,
           "armings": arms, "phases": phases, "within_R": within_R,
           "ok": all(phases.values()) and within_R and arms["all_enabled_armed"] and not term.get("error")}
    _write_excl(Path(run_dir) / f"settled.{path}.json", _canon(rec), 0o444)
    return rec


# ---------------------------------------------------------------- path 1: in-job dead-man

SENTINEL_POLL_S = 0.05  # path 1 membership snapshot interval (a separate process; no GIL sharing)
DISARM_SETTLE_S = 1.0   # add. 99 N19: members still exiting at disarm get this long to be gone
PR_SET_CHILD_SUBREAPER = 36


def disarm_leftovers(tracker: TreeTracker, host_pid: int, clock: Callable[[], float] = time.time,
                     settle_s: float = DISARM_SETTLE_S) -> dict[str, Any]:
    """add. 99 N19: the tree members (and job-cgroup processes) other than the host that are alive at
    disarm. Empty only after ``EMPTY_SCANS`` consecutive fresh empty scans; members that are still exiting
    get ``settle_s``. A non-empty result makes the sentinel fire instead of disarming."""
    end, empty_scans, members = clock() + settle_s, 0, []
    while True:
        tracker.snapshot()
        found = set(tracker.alive())
        if tracker.cgroup is not None:
            procs = cgroup_tree_procs(tracker.cgroup)
            if procs is None:  # unreadable cgroup: never a proof of emptiness
                found.add(-1)
            else:
                found.update(p for p in procs if p not in tracker.exclude)
        members = sorted(p for p in found if p != host_pid)
        empty_scans = 0 if members else empty_scans + 1
        if empty_scans >= EMPTY_SCANS or clock() >= end:
            break
        time.sleep(0.02)
    # not confirmed empty in time -> fire (fail closed), even if the very last scan happened to be empty
    return {"empty": empty_scans >= EMPTY_SCANS, "members": members, "empty_scans": empty_scans}


def set_child_subreaper() -> bool:
    """Linux: make the calling process a child subreaper (orphans of its tree re-parent to it)."""
    if not sys.platform.startswith("linux"):
        return False
    try:
        import ctypes
        return ctypes.CDLL(None, use_errno=True).prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0) == 0
    except (OSError, AttributeError):
        return False


def check_host_is_leader(run_dir: Path, digest: str) -> None:
    """add. 99 N21: with both paths enabled, the process that arms path 1 must be the job leader that path 2
    spawned (path 2 honours the sentinel only for a host that is its leader; otherwise it would treat the
    sentinel as a tree member and kill it). Path 2 starts the leader directly in a new session, so the
    leader is its own session leader and a direct child of the armed watchdog. A wrapper started through a
    shell or launcher without ``exec`` (e.g. ``sh -c '...; true'``) fails both and is refused here."""
    try:
        ext = json.loads((Path(run_dir) / "armed.external.json").read_bytes())
    except (OSError, ValueError) as exc:
        raise ContainmentError("N21: path external is not armed for this run") from exc
    if not isinstance(ext, dict) or ext.get("plan_sha256") != digest:
        raise ContainmentError("N21: path external is armed on another plan")
    me = os.getpid()
    if os.getsid(0) != me or os.getppid() != ext.get("pid"):
        raise ContainmentError("N21: the arming host is not the job leader spawned by path 2 "
                               f"(pid {me}, sid {os.getsid(0)}, ppid {os.getppid()}, watchdog {ext.get('pid')}); "
                               "the deployed job_argv must exec the wrapper, never 'sh -c ...; true'")


def _close_ctl_in_forked_children(deadman: "InJobDeadman") -> None:
    """add. 99 N18: a worker fork()ed by the host (multiprocessing ``fork``, a DataLoader) must not keep
    the control pipe's write end open, or the sentinel would see EOF only when that worker ends. The fd is
    already O_CLOEXEC; this closes it in every fork()ed child while the deadman is armed (the sentinel's
    start-identity watch covers a child created by any other means)."""
    import weakref
    ref = weakref.ref(deadman)

    def _in_child() -> None:
        d = ref()
        if d is not None and d._ctl is not None:
            try:
                os.close(d._ctl)
            except OSError:
                pass
            d._ctl = None

    os.register_at_fork(after_in_child=_in_child)


class InJobDeadman:
    """Path 1 (add. 93 F2/F3, add. 94 F10). ``arm`` starts ``tools/b4f_injob_sentinel.py``, an independent
    process in its own session with its own timer and its own tree membership, which outlives this host
    and settles through the bound commands at F, or at once if the host dies without disarming."""

    def __init__(self, run_dir: Path, digest: str, *, clock: Callable[[], float] = time.time):
        self.run_dir, self.digest, self.clock = Path(run_dir), digest, clock
        self.plan = load_plan(self.run_dir, digest)
        if self.plan.disabled_path == "in_job":
            raise ContainmentError("path in_job is disabled in this (proof) plan")
        self.F = self.plan.F  # immutable copy
        self.proc: subprocess.Popen | None = None
        self._ctl: int | None = None
        self.subreaper = False
        self.fired: dict[str, Any] | None = None

    def arm(self, python: str = sys.executable, timeout_s: float = 10.0) -> dict[str, Any]:
        if self.proc is not None:
            raise ContainmentError("path in_job is already armed")
        me = os.getpid()
        host_start = start_identity(me)
        if host_start is None:
            raise ContainmentError("no start identity for the host")
        if self.plan.disabled_path is None:
            check_host_is_leader(self.run_dir, self.digest)  # add. 99 N21
        self.subreaper = set_child_subreaper()  # before any workload: orphans stay in the host's tree
        rfd, wfd = os.pipe()  # non-inheritable; only the read end is passed to the sentinel
        script = Path(__file__).resolve().parents[2] / "tools" / "b4f_injob_sentinel.py"
        try:
            self.proc = subprocess.Popen(
                [python, "-I", "-B", str(script), str(self.run_dir), self.digest, str(me), host_start, str(rfd)],
                start_new_session=True, close_fds=True, pass_fds=(rfd,),
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except BaseException:
            os.close(wfd)
            raise
        finally:
            os.close(rfd)
        self._ctl = wfd  # O_CLOEXEC (os.pipe is non-inheritable): closed on exec
        _close_ctl_in_forked_children(self)  # add. 99 N18: and closed in fork()ed children
        try:
            rec = wait_armed(self.run_dir, "in_job", timeout_s, proc=self.proc)
        except ContainmentError:
            self.proc.kill()
            raise
        if rec.get("pid") != self.proc.pid or rec.get("host_pid") != me or rec.get("plan_sha256") != self.digest \
                or rec.get("F") != self.F:
            self.proc.kill()
            raise ContainmentError("path in_job armed with a foreign record")
        return rec

    def disarm(self) -> None:
        """Normal end of the host's work: the sentinel exits without firing (records disarmed.in_job.json)."""
        if self._ctl is None:
            return
        try:
            os.write(self._ctl, b"D")
        except OSError:
            pass
        finally:
            os.close(self._ctl)
            self._ctl = None
        if self.proc is not None:
            try:
                self.proc.wait(5)
            except subprocess.TimeoutExpired:
                pass


# ---------------------------------------------------------------- admission

def start_external_watchdog(run_dir: Path, digest: str, python: str = sys.executable) -> subprocess.Popen:
    """Start path 2 before the job, in its own session; it spawns the job itself."""
    script = Path(__file__).resolve().parents[2] / "tools" / "b4f_containment_watchdog.py"
    return subprocess.Popen([python, "-I", "-B", str(script), str(run_dir), digest],
                            start_new_session=True, close_fds=True,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


SYSTEMD_RUN = "/usr/bin/systemd-run"
LAUNCH_RECORD = "launch.external.json"


def scope_unit(digest: str) -> str:
    """The delegated user scope that carries path 2 and the job sub-cgroup, bound to the plan digest."""
    return f"b4f-lane-{digest[:16]}"


def watchdog_argv(run_dir: Path, digest: str, *, lane_cgroup: bool, python: str = sys.executable,
                  systemd_run: str = SYSTEMD_RUN) -> list[str]:
    """Path 2's start command. With the lane cgroup (add. 95 residual 4) it runs inside a delegated user
    scope; ``systemd-run --scope`` execs the watchdog, so the started pid is the watchdog's."""
    script = Path(__file__).resolve().parents[2] / "tools" / "b4f_containment_watchdog.py"
    argv = [python, "-I", "-B", str(script), str(run_dir), digest]
    if not lane_cgroup:
        return argv
    return [systemd_run, "--user", "--scope", "-p", "Delegate=yes", "--quiet",
            f"--unit={scope_unit(digest)}", "--", *argv]


def _launch_env() -> dict[str, str]:
    """os.environ without any LD_* name (C12); the user bus for ``systemd-run --user``."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("LD_")}
    env.setdefault("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
    env.setdefault("DBUS_SESSION_BUS_ADDRESS", f"unix:path={env['XDG_RUNTIME_DIR']}/bus")
    return env


def check_armed_scope(armed: Mapping[str, Any], digest: str) -> None:
    """With the lane cgroup, path 2 must have armed inside this plan's scope, with the job sub-cgroup as
    its direct child."""
    own, job = armed.get("own_cgroup"), armed.get("job_cgroup")
    if not isinstance(own, str) or not isinstance(job, str):
        raise ContainmentError("lane cgroup: path 2 armed without its own and job cgroups recorded")
    if Path(own).name != f"{scope_unit(digest)}.scope":
        raise ContainmentError(f"lane cgroup: path 2 armed in {own}, not in scope {scope_unit(digest)}")
    if Path(job) != Path(own) / cgroup_names(digest)[0]:
        raise ContainmentError(f"lane cgroup: the job sub-cgroup {job} is not a child of the scope {own}")


def launch_contained(run_dir: Path, digest: str, *, production: bool = True, python: str = sys.executable,
                     systemd_run: str = SYSTEMD_RUN, arm_timeout_s: float = 20.0
                     ) -> tuple[subprocess.Popen | None, dict[str, Any]]:
    """The deployed start of path 2 (add. 95 residual 4): sealed plan -> path 2 (in the delegated scope
    when the plan binds the lane cgroup) -> armed on this digest. Admission stays a separate step
    (``admit``). Refuses, starting nothing, when a production plan on Linux lacks the lane cgroup or
    ``systemd-run`` is missing; a path 2 that refuses to arm raises ``ContainmentError``."""
    run_dir = Path(run_dir)
    plan = load_plan(run_dir, digest)
    if _LINUX and not plan.lane_cgroup:  # add. 99 R13: every Linux plan, proof or production
        raise ContainmentError("every plan on Linux (Ada) needs the lane cgroup (add. 95/99 R13): plan lane_cgroup")
    if plan.disabled_path == "external":
        if production:
            raise ContainmentError("admission refuses without both paths")
        return None, {"external": "disabled"}
    if plan.lane_cgroup and not (os.path.isfile(systemd_run) and os.access(systemd_run, os.X_OK)):
        raise ContainmentError(f"lane cgroup: {systemd_run} is not available for the delegated scope")
    argv = watchdog_argv(run_dir, digest, lane_cgroup=plan.lane_cgroup, python=python, systemd_run=systemd_run)
    proc = subprocess.Popen(argv, start_new_session=True, close_fds=True, env=_launch_env(),
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    armed = wait_armed(run_dir, "external", arm_timeout_s, proc=proc)
    if armed.get("plan_sha256") != digest or armed.get("pid") != proc.pid:
        raise ContainmentError("path 2 armed on another plan or as another process")
    if plan.lane_cgroup:
        check_armed_scope(armed, digest)
    rec = {"argv": argv, "pid": proc.pid, "start": armed.get("start"), "plan_sha256": digest,
           "scope_unit": scope_unit(digest) if plan.lane_cgroup else None,
           "own_cgroup": armed.get("own_cgroup"), "job_cgroup": armed.get("job_cgroup")}
    _write_excl(run_dir / LAUNCH_RECORD, _canon(rec), 0o444)
    return proc, rec


def wait_armed(run_dir: Path, path: str, timeout_s: float = 10.0,
               proc: subprocess.Popen | None = None) -> dict[str, Any]:
    p = Path(run_dir) / f"armed.{path}.json"
    end = time.time() + timeout_s
    while time.time() < end:
        if p.exists():
            try:
                return json.loads(p.read_bytes())
            except ValueError:
                pass
        if proc is not None and proc.poll() is not None:
            raise ContainmentError(f"path {path} refused to arm (exit {proc.returncode})")
        time.sleep(0.05)
    raise ContainmentError(f"path {path} did not arm within {timeout_s} s")


def admit(run_dir: Path, digest: str, *, production: bool = True) -> dict[str, Any]:
    """Refuse unless the plan is sealed and the external path is armed on the same digest.

    The in-job path arms inside the job (it records ``armed.in_job.json``); the job must refuse to start
    work until it has armed, and the external watchdog's settlement fails the run if it never did.
    """
    plan = load_plan(Path(run_dir), digest)
    if production and plan.disabled_path is not None:
        raise ContainmentError("proof-mode plan (a path disabled) is not admissible for production")
    if production and not plan.drain_argv:
        raise ContainmentError("a production plan needs a bound drain_argv (add. 93 F9)")
    job_cg = None
    if plan.lane_cgroup:  # add. 95: refuse unless the job sub-cgroup exists, is empty and has cgroup.kill
        job_cg, _ = load_job_cgroup(Path(run_dir), digest)
        if not cgroup_empty(job_cg):
            raise ContainmentError("lane cgroup: the job sub-cgroup is not empty before admission")
    elif _LINUX:  # add. 99 R13: every Linux plan, proof or production; the non-cgroup branch is Mac-only
        raise ContainmentError("every plan on Linux (Ada) needs the lane cgroup (add. 95/99 R13): plan lane_cgroup")
    if plan.disabled_path != "external":
        armed = json.loads((Path(run_dir) / "armed.external.json").read_bytes())
        if armed.get("plan_sha256") != digest:
            raise ContainmentError("external watchdog armed on a different plan")
        if start_identity(int(armed["pid"])) != armed.get("start"):
            raise ContainmentError("external watchdog is not alive")
    elif production:
        raise ContainmentError("admission refuses without both paths")
    rec = {"admitted": True, "plan_sha256": digest, "F": plan.F, "span": plan.span,
           "disabled_path": plan.disabled_path, "lane_cgroup": None if job_cg is None else str(job_cg)}
    _write_excl(Path(run_dir) / "admitted.json", _canon(rec), 0o444)
    return rec
