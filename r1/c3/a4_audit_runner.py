"""§4A audit runner over the released audit code (local/20261216-12, tier 2).

Reads the audit plan built by ``a4_audit_plan`` and runs each start configuration once
per start (shared by the F/X/L arms), then each campaign's final configuration, on the ten
paired audit seeds with the released ``r1.c3.d3.audit.audit_config`` / cache code on CPU.
Writes audit records only (per-seed metrics, deltas, y_raw/Y, cache flags and failures); it
does not summarize variance or interpret outcomes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import ctypes
import mmap
import math
import os
import pickle
import resource
import select
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
from collections import OrderedDict
from pathlib import Path
from typing import Any, Callable, Mapping

from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_campaign_runner as R
from r1.c3.a4_reduced_x_fit import PRIMARY_TASKS
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256
from r1.harness import harness_root as default_harness_root

SCHEMA = "paperb_a4_audit_run/v1"
RUN_RECEIPTS = "run_receipts.jsonl"
RECEIPT_SCHEMA = "paperb_a4_audit_run_receipt/v1"
RECEIPT_FIELDS = frozenset({"schema", "node", "config_sha256", "seed", "metric",
                            "worker_run_sha256"})
K = AP.K
DEFAULT_AUDIT_CPU_HOURS = 4.3
AUDIT_FIT_BOUND_CPU_S = 8.0
# A fit is ended this much before its reservation, so that the time between two
# looks at the process group, the kernel's 10 ms clock steps for each live process and
# the time to end the group stay inside the reservation.
AUDIT_CPU_GUARD_S = 0.25
# Rounding between clock ticks and exact usage that may make a later sum smaller.
CPU_SUM_TOLERANCE_S = 0.05
# No fit starts with less than this left of the CPU allowance.
AUDIT_FIT_MIN_START_CPU_S = 8.0
# Fixed limit of 8 CPU-s per fit; the whole-plan bound scales with planned_audit_fits.
AUDIT_REPEAT_CPU_S_PER_FIT = 8.0
HANDSHAKE_WAIT_S = 30.0
GROUP_END_WAIT_S = 5.0
AUDIT_FITS_STATE_SCHEMA = "paperb_a4_audit_fits_state/v1"
BINDING_FIELDS = ("x_model", "donor_counts", "folds", "seed_registry")
BINDING_COMMON = BINDING_FIELDS
THREAD_VARS = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
               "NUMEXPR_NUM_THREADS")
AUDIT_WORKER_FIELDS = ("worker_python", "worker_prefix", "worker_versions",
                       "package_list_sha256")


class AuditBudgetStop(RuntimeError):
    """Synchronous audit CPU budget STOP."""

    def __init__(self, message: str = "audit CPU budget reached"):
        super().__init__(message)
        self.cpu_limit = False


class _FitCpuLimit(AuditBudgetStop):
    """The fit reached its reserved CPU limit and was terminated."""

    def __init__(self, message: str = "audit fit CPU limit reached",
                 cpu_seconds: float = 0.0):
        super().__init__(message)
        self.cpu_limit = True
        self.cpu_seconds = float(cpu_seconds)


def _children_cpu_seconds() -> float:
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return float(usage.ru_utime + usage.ru_stime)


def _public_error_class(exc: BaseException) -> str:
    if isinstance(exc, AuditBudgetStop):
        return "AuditBudgetStop"
    if isinstance(exc, G6.AuditStop):
        return "AuditStop"
    if isinstance(exc, AuditRunError):
        return "AuditRunError"
    return "AuditError"


def _darwin_group_cpu(pgid: int) -> float | None:
    try:
        lib = ctypes.CDLL("/usr/lib/libproc.dylib")
        n = lib.proc_listpids(1, 0, None, 0)
        if n <= 0:
            return None
        arr = (ctypes.c_uint32 * (n // 4 + 2))()
        n2 = lib.proc_listpids(1, 0, arr, ctypes.sizeof(arr))
        if n2 <= 0:
            return 0.0
        raw = (ctypes.c_ubyte * 4096)()
        # The kernel reports mach time units, which are not nanoseconds on Apple silicon.
        base = (ctypes.c_uint32 * 2)()
        if ctypes.CDLL("/usr/lib/libSystem.dylib").mach_timebase_info(base) != 0 or not base[1]:
            return None
        tick_s = int(base[0]) / int(base[1]) / 1_000_000_000.0
        total = 0.0
        seen = False
        for i in range(n2 // 4):
            pid = int(arr[i])
            if pid <= 0:
                continue
            try:
                if os.getpgid(pid) != int(pgid):
                    continue
            except OSError:
                continue
            if lib.proc_pid_rusage(pid, 2, raw) != 0:
                continue
            vals = ctypes.cast(raw, ctypes.POINTER(ctypes.c_uint64))
            total += (int(vals[2]) + int(vals[3])) * tick_s
            seen = True
        return total if seen else None
    except Exception:  # noqa: BLE001 - unavailable accounting platform
        return None


def _pid_exists(pid: int) -> bool:
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    return True


# Set while a fit runs: the runner's pid and the children of the runner that are not
# part of the fit (its guard, and whatever existed before).
_FIT_TREE: dict[str, Any] | None = None


def _linux_stat(pid: int) -> tuple[int, int, int, int] | None:
    """(parent, group, CPU ticks with waited children, start ticks); None if it is gone."""
    try:
        raw = Path(f"/proc/{int(pid)}/stat").read_bytes()
    except (FileNotFoundError, ProcessLookupError):
        if _pid_exists(int(pid)):
            raise AuditRunError("process record unreadable") from None
        return None
    except OSError:
        raise AuditRunError("process record unreadable") from None
    try:
        rest = raw[raw.rindex(b")") + 2:].split()
        return (int(rest[1]), int(rest[2]),
                int(rest[11]) + int(rest[12]) + int(rest[13]) + int(rest[14]), int(rest[19]))
    except (ValueError, IndexError):
        raise AuditRunError("process record unreadable") from None


def _linux_fit_members(pgid: int) -> tuple[bool, dict[int, tuple[int, int, int, int]]]:
    """(scan complete, records of every process of the fit).

    The fit is its process group and all descendants.  The runner is the subreaper, so
    a process that left the group or lost its parent is still below the runner.  Only a
    process that the kernel also reports as gone may be left out; a live process
    without a readable record could belong to the fit, so the scan is then incomplete.
    """
    complete = True
    table: dict[int, tuple[int, int, int, int]] = {}
    try:
        pids = [int(p.name) for p in Path("/proc").iterdir() if p.name.isdigit()]
    except OSError:
        return False, {}
    for pid in pids:
        try:
            record = _linux_stat(pid)
        except AuditRunError:
            complete = False
            continue
        if record is not None:
            table[pid] = record
    for pid, record in list(table.items()):
        if record[0] != 0 and record[0] not in table:
            # The parent ended during the scan: the kernel has named a new one.
            try:
                again = _linux_stat(pid)
            except AuditRunError:
                complete = False
                continue
            if again is None:
                del table[pid]
            else:
                table[pid] = again
    tree = _FIT_TREE or {"runner": None, "not_fit": set()}
    apart = set(tree["not_fit"]) | {tree["runner"], os.getpid()}
    members = {pid for pid, rec in table.items()
               if pid == int(pgid) or rec[1] == int(pgid)
               or (tree["runner"] is not None and rec[0] == tree["runner"])}
    if _FIT_TREE is not None:
        members -= apart
    below: dict[int, list[int]] = {}
    for pid, rec in table.items():
        below.setdefault(rec[0], []).append(pid)
    todo = list(members)
    while todo:
        for pid in below.get(todo.pop(), ()):
            if pid not in members and not (_FIT_TREE is not None and pid in apart):
                members.add(pid)
                todo.append(pid)
    return complete, {pid: table[pid] for pid in members}


def _linux_group_cpu(pgid: int) -> float | None:
    """CPU seconds of the fit, or None after an incomplete scan.

    An incomplete scan must not be used to extend the guard's deadline.
    """
    try:
        clk = float(os.sysconf("SC_CLK_TCK"))
    except (ValueError, OSError, AttributeError):
        return None
    complete, members = _linux_fit_members(pgid)
    # The unreaped child is always listed; nothing seen means /proc is not readable.
    if not complete or not members or clk <= 0:
        return None
    return sum(rec[2] for rec in members.values()) / clk


def _group_cpu_seconds(pgid: int) -> float | None:
    if sys.platform.startswith("linux"):
        return _linux_group_cpu(pgid)
    if sys.platform == "darwin":
        return _darwin_group_cpu(pgid)
    return None


def _group_alive(pgid: int) -> bool:
    try:
        os.killpg(int(pgid), 0)
        return True
    except ProcessLookupError:
        if _FIT_TREE is None:
            return False
        complete, members = _linux_fit_members(pgid)
        if not complete:
            raise AuditRunError("audit fit process state uncertain") from None
        return bool(members)
    except PermissionError as exc:
        raise AuditRunError("audit fit process group state uncertain") from exc
    except OSError as exc:
        raise AuditRunError("audit fit process group state uncertain") from exc


def _kill_group(pid: int) -> None:
    try:
        os.killpg(int(pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        pass
    try:
        os.kill(int(pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        pass
    if _FIT_TREE is None:
        return
    for member, record in _linux_fit_members(pid)[1].items():
        try:
            now = _linux_stat(member)
            if now is not None and now[3] == record[3]:
                os.kill(member, signal.SIGKILL)
        except (AuditRunError, OSError):
            pass


def _reload_cache(cache: Any) -> None:
    """Read what the fit wrote; a cache that cannot be read stops the audit."""
    path = getattr(cache, "path", None)
    if path is not None:
        cache.rows = G6.Cache(path).rows


_GUARD_STRUCT = struct.Struct("<ddII")
_FIT_RESULT_DIR: str | None = None
_PR_GET_CHILD_SUBREAPER = 37
_PR_SET_CHILD_SUBREAPER = 36


def _subreaper_get() -> bool | None:
    if not sys.platform.startswith("linux"):
        return None
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        value = ctypes.c_int(0)
        rc = libc.prctl(_PR_GET_CHILD_SUBREAPER, ctypes.byref(value), 0, 0, 0)
        return bool(value.value) if rc == 0 else None
    except Exception:  # noqa: BLE001 - unavailable accounting feature
        return None


def _subreaper_set(enabled: bool) -> bool:
    if not sys.platform.startswith("linux"):
        return False
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        return libc.prctl(_PR_SET_CHILD_SUBREAPER, 1 if enabled else 0, 0, 0, 0) == 0
    except Exception:  # noqa: BLE001
        return False


def _guard_pack(mm, timestamp: float, cpu: float, done: int, fired: int) -> None:
    mm.seek(0)
    mm.write(_GUARD_STRUCT.pack(float(timestamp), float(cpu), int(done), int(fired)))


def _guard_read(mm) -> tuple[float, float, int, int]:
    mm.seek(0)
    raw = mm.read(_GUARD_STRUCT.size)
    if len(raw) != _GUARD_STRUCT.size:
        return 0.0, 0.0, 1, 0
    return _GUARD_STRUCT.unpack(raw)


def _end_unconfirmed_fit(pid: int, *, wait_s: float = GROUP_END_WAIT_S,
                         reaped: bool = False) -> bool:
    until = time.monotonic() + wait_s
    while True:
        _kill_group(pid)
        try:
            if sys.platform.startswith("linux"):
                while True:
                    done, _status, _ru = os.wait4(-1, os.WNOHANG)
                    if done == 0:
                        break
                    if done == pid:
                        reaped = True
            else:
                done, _status, _ru = os.wait4(pid, os.WNOHANG)
                if done == pid:
                    reaped = True
        except (ChildProcessError, OSError):
            pass
        if reaped:
            try:
                alive = _group_alive(pid)
            except AuditRunError:
                alive = True
            if not alive:
                return True
        if time.monotonic() >= until:
            return False
        time.sleep(0.005)


def _start_error(message: str, ended: bool) -> "AuditRunError":
    if ended:
        return AuditRunError(message)
    return AuditEndUncertain(message + "; child end not confirmed")


def _run_fit_in_group(fn, args: tuple, kwargs: dict, limit_s: float,
                      thread_vars: Mapping[str, str] | None = None) -> dict:
    """Run one fit and account for its whole process tree; see ``_run_fit``."""
    global _FIT_TREE
    if not sys.platform.startswith("linux"):
        return _run_fit(fn, args, kwargs, limit_s, thread_vars)
    runner = os.getpid()
    for _ in range(3):
        _FIT_TREE = None
        complete, below = _linux_fit_members(runner)
        if complete:
            break
        time.sleep(0.01)
    else:
        raise AuditRunError("audit fit process list unavailable")
    # Every process already below the runner before the fit is not part of the
    # fit, including descendants of an existing child that are later reparented
    # to the subreaper runner when their parent ends.
    _FIT_TREE = {"runner": runner, "not_fit": set(below) - {runner}}
    try:
        return _run_fit(fn, args, kwargs, limit_s, thread_vars)
    finally:
        _FIT_TREE = None


def _run_fit(fn, args: tuple, kwargs: dict, limit_s: float,
             thread_vars: Mapping[str, str] | None = None) -> dict:
    """Run one fit in its own process group on one CPU under a fixed CPU limit.

    One CPU affinity makes group CPU time at most its wall time; a second guard
    process outside the fit group kills it by wall clock if the monitor is late.
    The child sets its limits and waits; it works only after the guard has reported
    that it runs and the guard's clock has started.  The rolling figure holds every live
    process of the fit, also one that left the group, and every descendant already
    reaped here.
    Returns {"kind": "ok"|"error"|"limit", "value": result|exception, "cpu_seconds": float}.
    """
    limit_s = float(limit_s)
    if not math.isfinite(limit_s) or limit_s <= 0:
        raise AuditRunError("audit fit limit must be positive and finite")
    # The result holds a metric and outlives a hard kill: it stays in the sealed folder.
    fd, tmp_name = tempfile.mkstemp(prefix="a4-audit-", suffix=".pickle", dir=_FIT_RESULT_DIR)
    os.close(fd)
    rfd, wfd = os.pipe()
    go_r, go_w = os.pipe()
    target_cpu = None
    if sys.platform.startswith("linux") and hasattr(os, "sched_getaffinity"):
        try:
            allowed = sorted(os.sched_getaffinity(0))
            target_cpu = allowed[0] if allowed else None
        except OSError:
            target_cpu = None
    previous_subreaper = _subreaper_get()
    subreaper_ok = _subreaper_set(True)
    if sys.platform.startswith("linux") and not subreaper_ok:
        os.close(rfd)
        os.close(wfd)
        os.close(go_r)
        os.close(go_w)
        os.unlink(tmp_name)
        raise AuditRunError("audit fit descendants cannot be followed")
    try:
        pid = os.fork()
    except OSError as exc:
        for end in (rfd, wfd, go_r, go_w):
            os.close(end)
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        if subreaper_ok:
            _subreaper_set(bool(previous_subreaper))
        raise AuditRunError("audit fit process could not be created") from exc
    if pid == 0:
        os.close(rfd)
        os.close(go_w)
        try:
            os.setsid()
        except OSError:
            try:
                os.write(wfd, b"setsid_fail")
            except OSError:
                pass
            os._exit(1)
        backstop = max(1, int(math.ceil(float(limit_s))))
        try:
            resource.setrlimit(resource.RLIMIT_CPU, (backstop, backstop))
        except (ValueError, OSError):
            os._exit(2)
        if sys.platform.startswith("linux") and hasattr(os, "sched_setaffinity"):
            if target_cpu is None:
                os._exit(2)
            try:
                os.sched_setaffinity(0, {int(target_cpu)})
            except OSError:
                os._exit(2)
        if thread_vars is not None:
            os.environ.update({str(k): str(v) for k, v in thread_vars.items()})
        try:
            os.write(wfd, b"ok")
            os.close(wfd)
            # Closed without a byte: the parent is gone or no guard runs.
            if os.read(go_r, 1) != b"g":
                os._exit(3)
            os.close(go_r)
        except OSError:
            os._exit(3)
        try:
            payload = ("ok", fn(*args, **kwargs))
            try:
                pickle.dumps(payload)
            except Exception:
                payload = ("error", "AuditRunError", "audit fit result is not picklable", None)
        except BaseException as exc:  # noqa: BLE001 - propagate to parent
            payload = ("error", type(exc).__name__, str(exc),
                       getattr(exc, "stop_class", None))
        try:
            with open(tmp_name, "wb") as fh:
                pickle.dump(payload, fh, protocol=pickle.HIGHEST_PROTOCOL)
                fh.flush()
                os.fsync(fh.fileno())
        except BaseException:
            pass
        os._exit(0)
    os.close(wfd)
    os.close(go_r)
    handshake = b""
    try:
        try:
            ready, _, _ = select.select([rfd], [], [], HANDSHAKE_WAIT_S)
            handshake = os.read(rfd, 32) if ready else b""
        except BaseException:
            os.close(go_w)
            ended = _end_unconfirmed_fit(pid)
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            if subreaper_ok:
                _subreaper_set(bool(previous_subreaper))
            raise _start_error("audit fit handshake failed", ended) from None
    finally:
        try:
            os.close(rfd)
        except OSError:
            pass
    if handshake != b"ok":
        os.close(go_w)
        ended = _end_unconfirmed_fit(pid)
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        if subreaper_ok:
            _subreaper_set(bool(previous_subreaper))
        raise _start_error("audit fit process group could not be created", ended)

    mm = mmap.mmap(-1, _GUARD_STRUCT.size)
    # Timestamp 0 tells the guard that the fit has not been released yet.
    _guard_pack(mm, 0.0, 0.0, 0, 0)
    stop_at = float(limit_s) - min(float(AUDIT_CPU_GUARD_S), 0.5 * float(limit_s))
    parent_pid = os.getpid()
    arm_r, arm_w = os.pipe()
    guard_pid = 0

    def _abandon(message: str) -> AuditRunError:
        """End child and guard before any work was released."""
        os.close(go_w)
        if guard_pid > 0:
            try:
                os.kill(guard_pid, signal.SIGKILL)
            except OSError:
                pass
        ended = _end_unconfirmed_fit(pid)
        if guard_pid > 0:
            try:
                os.waitpid(guard_pid, 0)
            except (ChildProcessError, OSError):
                pass
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        try:
            mm.close()
        except Exception:
            pass
        if subreaper_ok:
            _subreaper_set(bool(previous_subreaper))
        return _start_error(message, ended)

    try:
        guard_pid = os.fork()
    except OSError:
        os.close(arm_r)
        os.close(arm_w)
        raise _abandon("audit fit guard process could not be created") from None
    if _FIT_TREE is not None:
        _FIT_TREE["not_fit"].add(guard_pid or os.getpid())
    if guard_pid == 0:
        try:
            os.close(arm_r)
            os.close(go_w)
            os.write(arm_w, b"armed")
            os.close(arm_w)
            while True:
                t, cpu, done, _fired = _guard_read(mm)
                if done:
                    os._exit(0)
                if t <= 0.0:
                    if os.getppid() != parent_pid:
                        _kill_group(pid)
                        os._exit(0)
                    time.sleep(0.001)
                    continue
                remaining = max(0.0, stop_at - max(0.0, min(float(cpu), stop_at)))
                deadline = float(t) + remaining
                if time.monotonic() >= deadline:
                    try:
                        alive = _group_alive(pid)
                    except AuditRunError:
                        alive = True
                    if alive:
                        _guard_pack(mm, t, cpu, 0, 1)
                        _kill_group(pid)
                    os._exit(0)
                time.sleep(min(0.01, max(0.001, deadline - time.monotonic())))
        except BaseException:
            try:
                _kill_group(pid)
            except Exception:
                pass
            os._exit(0)
    os.close(arm_w)
    armed = b""
    try:
        try:
            ready, _, _ = select.select([arm_r], [], [], HANDSHAKE_WAIT_S)
            armed = os.read(arm_r, 8) if ready else b""
        except BaseException:
            raise _abandon("audit fit guard handshake failed") from None
    finally:
        os.close(arm_r)
    if armed != b"armed":
        raise _abandon("audit fit guard did not start")
    # The guard's clock starts before the fit is released.
    last_obs_time = time.monotonic()
    last_obs_cpu = 0.0
    _guard_pack(mm, last_obs_time, last_obs_cpu, 0, 0)
    try:
        os.write(go_w, b"g")
    except OSError:
        raise _abandon("audit fit could not be released") from None
    os.close(go_w)

    status = None
    rusage = None
    fit_done = False
    guard_reaped = False
    guard_fired = False
    descendant_cpu = 0.0
    peak_cpu = 0.0
    unread = 0
    limit_hit = False
    accounting_failed = False
    parent_killed = False

    def _reap_once() -> None:
        nonlocal status, rusage, fit_done, guard_reaped, descendant_cpu
        if sys.platform.startswith("linux") and subreaper_ok:
            while True:
                try:
                    done, st, ru = os.wait4(-1, os.WNOHANG)
                except ChildProcessError:
                    break
                if done == 0:
                    break
                if done == pid:
                    status, rusage = st, ru
                    fit_done = True
                elif done == guard_pid:
                    guard_reaped = True
                else:
                    descendant_cpu += float(ru.ru_utime + ru.ru_stime)
        elif not fit_done:
            try:
                done, st, ru = os.wait4(pid, os.WNOHANG)
            except ChildProcessError:
                done, st, ru = pid, 0, None
            if done == pid:
                status, rusage = st, ru
                fit_done = True

    try:
        while True:
            _reap_once()
            if fit_done:
                break
            _t, _c, _d, fired_flag = _guard_read(mm)
            if fired_flag:
                guard_fired = True
                limit_hit = True
                break
            # Time before the scan: CPU used during it belongs to the guard's allowance.
            looked_at = time.monotonic()
            cpu = _group_cpu_seconds(pid)
            if cpu is not None:
                # Reaped descendants have left the group; zombies are still listed.
                cpu = float(cpu) + descendant_cpu
            if cpu is None:
                unread += 1
            else:
                unread = 0
                # A sum below an earlier one has lost a record: it must not move the deadline.
                complete = cpu >= peak_cpu - CPU_SUM_TOLERANCE_S
                if float(cpu) > peak_cpu:
                    peak_cpu = float(cpu)
                _t, _c, _d, fired_flag = _guard_read(mm)
                if fired_flag:
                    guard_fired = True
                    limit_hit = True
                    break
                if complete:
                    last_obs_time = looked_at
                    last_obs_cpu = peak_cpu
                    _guard_pack(mm, last_obs_time, last_obs_cpu, 0, 0)
            _t, _c, _d, fired_flag = _guard_read(mm)
            if fired_flag:
                guard_fired = True
                limit_hit = True
                break
            if unread >= 3:
                accounting_failed = True
                break
            if cpu is not None and peak_cpu >= stop_at:
                limit_hit = True
                parent_killed = True
                _kill_group(pid)
                break
            time.sleep(0.005)

        # End the fit group and reap every descendant before measuring.
        uncertain = False
        confirm_until = time.monotonic() + GROUP_END_WAIT_S
        while True:
            _reap_once()
            try:
                alive = _group_alive(pid)
            except AuditRunError:
                alive = True
            if fit_done and not alive:
                break
            if alive and (fit_done or limit_hit or parent_killed or accounting_failed
                          or guard_fired or not fit_done):
                _kill_group(pid)
            if time.monotonic() >= confirm_until:
                uncertain = True
                break
            time.sleep(0.005)
        _t, _c, _d, fired_flag = _guard_read(mm)
        if fired_flag:
            guard_fired = True
            limit_hit = True
        # Signal the guard to exit and reap it without a blocking wait.
        _guard_pack(mm, last_obs_time, last_obs_cpu, 1, 1 if guard_fired else 0)
        guard_until = time.monotonic() + 1.0
        while not guard_reaped and time.monotonic() < guard_until:
            _reap_once()
            if not (sys.platform.startswith("linux") and subreaper_ok):
                try:
                    done, _gst, _gru = os.wait4(guard_pid, os.WNOHANG)
                except ChildProcessError:
                    done = guard_pid
                if done == guard_pid:
                    guard_reaped = True
            if not guard_reaped:
                time.sleep(0.005)
        if not guard_reaped:
            try:
                os.kill(guard_pid, signal.SIGKILL)
            except OSError:
                pass
    except BaseException as fault:
        # An error of the monitor itself: no fit and no guard may outlive it.
        try:
            os.kill(guard_pid, signal.SIGKILL)
        except OSError:
            pass
        ended = _end_unconfirmed_fit(pid, reaped=fit_done)
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        if not ended:
            raise _start_error("audit fit monitor failed", ended) from fault
        raise
    finally:
        try:
            mm.close()
        except Exception:
            pass
        if subreaper_ok:
            _subreaper_set(bool(previous_subreaper))

    if uncertain:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise AuditEndUncertain("audit fit process group termination uncertain")
    if accounting_failed:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise AuditRunError("audit fit CPU accounting unavailable")

    now = time.monotonic()
    elapsed_since_obs = max(0.0, now - last_obs_time)
    fit_cpu = float(rusage.ru_utime + rusage.ru_stime) if rusage is not None else 0.0
    measured = max(peak_cpu, fit_cpu + descendant_cpu)
    if rusage is None:
        cpu_seconds = max(float(limit_s), measured)
    elif guard_fired or (elapsed_since_obs > 0.1 and not fit_done) or limit_hit:
        possible = min(float(limit_s), last_obs_cpu + elapsed_since_obs)
        cpu_seconds = max(measured, possible)
    else:
        cpu_seconds = measured
    if limit_hit or guard_fired or cpu_seconds >= float(limit_s):
        cpu_seconds = max(cpu_seconds, float(limit_s))
        result = {"kind": "limit", "value": None, "cpu_seconds": cpu_seconds}
    else:
        try:
            raw = Path(tmp_name).read_bytes()
        except OSError:
            raw = b""
        if not raw:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise AuditRunError("audit fit ended without a result")
        try:
            payload = pickle.loads(raw)
        except Exception as exc:  # noqa: BLE001
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise AuditRunError("audit fit returned an unreadable result") from exc
        if not isinstance(payload, tuple) or not payload:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise AuditRunError("audit fit returned an invalid result")
        if payload[0] == "ok":
            result = {"kind": "ok", "value": payload[1], "cpu_seconds": cpu_seconds}
        elif payload[0] == "error":
            name = str(payload[1]) if len(payload) > 1 else "AuditRunError"
            message = str(payload[2]) if len(payload) > 2 else ""
            if name == "AuditFitFailed":
                exc = G6.AuditFitFailed(message)
            elif name == "AuditStop":
                exc = G6.AuditStop(message)
            elif name == "AuditBudgetStop":
                exc = AuditBudgetStop(message)
            elif name == "AuditRunError":
                exc = AuditRunError(message)
            else:
                cls = type(name if name.isidentifier() else "AuditError", (Exception,), {})
                exc = cls(message)
            if len(payload) > 3 and payload[3] is not None:
                exc.stop_class = payload[3]
            result = {"kind": "error", "value": exc, "cpu_seconds": cpu_seconds}
        else:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise AuditRunError("audit fit returned an unknown payload")
    try:
        os.unlink(tmp_name)
    except OSError:
        pass
    if result["kind"] == "limit":
        raise _FitCpuLimit(cpu_seconds=result["cpu_seconds"])
    return result


class AuditRunError(ValueError):
    """A plan, constants or audit-record refusal."""


class AuditEndUncertain(AuditRunError):
    """The end of a fit could not be confirmed."""


def _hex64(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(
        c in "0123456789abcdef" for c in value)


def validate_audit_environment(*, audit_worker: Any, audit_data_caches: Any,
                               audit_thread_vars: Any,
                               route_environment: Any,
                               data_cache_root: Any = None,
                               tasks: list[str] | tuple[str, ...] | None = None,
                               check_cache_files: bool = False) -> dict[str, Any]:
    """Validate the explicit three audit inputs; never read host values for pins."""
    if not isinstance(audit_worker, Mapping):
        raise AuditRunError("audit_worker pins are required")
    if set(audit_worker) != set(AUDIT_WORKER_FIELDS):
        raise AuditRunError("audit_worker must have exactly the four pinned items")
    worker_python = audit_worker.get("worker_python")
    worker_prefix = audit_worker.get("worker_prefix")
    if not isinstance(worker_python, str) or not worker_python:
        raise AuditRunError("audit_worker.worker_python is required")
    if not isinstance(worker_prefix, str) or not worker_prefix:
        raise AuditRunError("audit_worker.worker_prefix is required")
    versions = audit_worker.get("worker_versions")
    if not isinstance(versions, Mapping) or not versions or any(
            not isinstance(k, str) or not k or not isinstance(v, str) or not v
            for k, v in versions.items()):
        raise AuditRunError("audit_worker.worker_versions must be a non-empty package map")
    digest = audit_worker.get("package_list_sha256")
    if not _hex64(digest):
        raise AuditRunError("audit_worker.package_list_sha256 must be a full sha256 digest")
    if not isinstance(route_environment, Mapping) or not isinstance(
            route_environment.get("packages"), Mapping):
        raise AuditRunError("d3.route.environment.packages is required for audit worker comparison")
    if dict(versions) != dict(route_environment["packages"]):
        raise AuditRunError("audit_worker.worker_versions differs from d3.route.environment.packages")
    if "python" in route_environment and route_environment.get("python") != worker_python:
        raise AuditRunError("audit_worker.worker_python differs from d3.route.environment.python")
    if "prefix" in route_environment and route_environment.get("prefix") != worker_prefix:
        raise AuditRunError("audit_worker.worker_prefix differs from d3.route.environment.prefix")
    if "package_list_sha256" in route_environment and             route_environment.get("package_list_sha256") != digest:
        raise AuditRunError("audit_worker.package_list_sha256 differs from d3.route.environment")

    if not isinstance(audit_data_caches, Mapping):
        raise AuditRunError("audit_data_caches pins are required")
    cache_root = audit_data_caches.get("root")
    tree = audit_data_caches.get("tree_sha256")
    if tree is None and isinstance(audit_data_caches.get("tasks"), Mapping):
        tree = {}
        for node, entry in audit_data_caches["tasks"].items():
            if isinstance(entry, str):
                tree[node] = entry
            elif isinstance(entry, Mapping):
                tree[node] = (entry.get("tree_sha256") or entry.get("sha256")
                              or entry.get("digest"))
    if not isinstance(cache_root, str) or not cache_root:
        raise AuditRunError("audit_data_caches.root is required")
    if not isinstance(tree, Mapping) or not tree or any(
            not isinstance(k, str) or not k.startswith("openml_") or not _hex64(v)
            for k, v in tree.items()):
        raise AuditRunError("audit_data_caches.tree_sha256 must map OpenML tasks to sha256 digests")
    if data_cache_root is not None:
        try:
            if Path(cache_root) != Path(str(data_cache_root)):
                raise AuditRunError("audit_data_caches.root differs from d3.data_cache_root")
        except TypeError as exc:
            raise AuditRunError("audit_data_caches.root differs from d3.data_cache_root") from exc
    required_tasks = [str(t) for t in (tasks or []) if str(t).startswith("openml_")]
    if any(t not in tree for t in required_tasks):
        raise AuditRunError("audit_data_caches lacks a tree digest for a plan task")
    if check_cache_files and required_tasks:
        from r1.scripts.c3_env_replay import tree_digest

        root = Path(cache_root)
        if root.is_symlink() or not root.is_dir():
            raise AuditRunError("audit data cache root unavailable")
        for node in required_tasks:
            source = (root / "data_cache") if root.name == node else (root / node / "data_cache")
            if source.is_symlink() or not source.is_dir() or any(
                    item.is_symlink() for item in source.rglob("*")):
                raise AuditRunError("audit data cache directory missing or unsafe")
            if tree_digest(source) != tree[node]:
                raise AuditRunError("audit data cache tree digest differs from pins")

    if not isinstance(audit_thread_vars, Mapping):
        raise AuditRunError("audit_thread_vars pins are required")
    if set(audit_thread_vars) != set(THREAD_VARS):
        raise AuditRunError("audit_thread_vars must set all four thread variables")
    normalized_threads: dict[str, str] = {}
    for key in THREAD_VARS:
        value = audit_thread_vars[key]
        if isinstance(value, bool) or value not in ("1", 1):
            raise AuditRunError("audit_thread_vars must set each thread variable to one")
        normalized_threads[key] = "1"
    return {"worker": {key: audit_worker[key] for key in AUDIT_WORKER_FIELDS},
            "data_caches": {"root": cache_root, "tree_sha256": dict(tree)},
            "thread_vars": normalized_threads}


def verify_audit_worker(worker: Mapping[str, Any], tasks: list[str],
                        harness: Path | str,
                        thread_vars: Mapping[str, str]) -> None:
    """Probe the pinned worker interpreter before any audit output directory exists."""
    from r1.c3 import audit as sweep_audit
    from r1.harness import import_harness

    try:
        import_harness()
        from autoresearch.nodes.registry import load_registered_node
        env = os.environ.copy()
        env.update(dict(thread_vars))
        seen: set[str] = set()
        for node in sorted(set(tasks)):
            spec = load_registered_node(node, repo_root=str(harness))
            command = spec.run_command
            if command in seen:
                continue
            seen.add(command)
            sweep_audit.worker_runtime(dict(worker), command, env)
    except AuditRunError:
        raise
    except Exception as exc:  # noqa: BLE001 - fixed public refusal, private detail
        err = AuditRunError("audit worker environment refused")
        err.detail = f"{type(exc).__name__}: {exc}"
        raise err from exc


def _audit_cache_stager(node: str, data_caches: Mapping[str, Any]):
    if not node.startswith("openml_"):
        return None
    from r1.scripts.c3_env_replay import tree_digest

    root = Path(str(data_caches["root"]))
    digest = data_caches["tree_sha256"].get(node)
    source = (root / "data_cache") if root.name == node else (root / node / "data_cache")

    def check(path: Path) -> None:
        if path.is_symlink() or not path.is_dir():
            raise AuditRunError("audit data cache missing or unsafe")
        if any(item.is_symlink() for item in path.rglob("*")):
            raise AuditRunError("audit data cache contains a symlink")
        if tree_digest(path) != digest:
            raise AuditRunError("audit data cache digest differs")

    def stage(node_dir: Path) -> Callable[[], None]:
        check(source)
        target = Path(node_dir) / "data_cache"
        if target.exists():
            target.rename(Path(node_dir).parent / "harness_data_cache")
        shutil.copytree(source, target)
        check(target)
        return lambda: check(target)

    return stage


def _prepare_audit_cache(node_dir: Path, data_caches: Mapping[str, Any]):
    node = Path(node_dir).name
    stager = _audit_cache_stager(node, data_caches)
    if stager is None:
        if node.startswith("openml_"):
            raise AuditRunError("audit data cache pins missing for OpenML task")
        return None
    return stager(node_dir)


def _canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _read_json(path: Path, what: str) -> dict:
    try:
        doc = R._strict_json(Path(path).read_bytes(), what)
    except OSError as exc:
        err = AuditRunError(f"{what} unavailable")
        err.detail = f"{path}: {exc}"
        raise err from exc
    except R.RunnerError as exc:
        raise AuditRunError(f"{what} invalid") from exc
    if not isinstance(doc, Mapping):
        raise AuditRunError(f"{what} must be a JSON object")
    return dict(doc)


def _is_finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _plan_configs(row: Mapping[str, Any]) -> tuple[Mapping[str, Any], Mapping[str, Any]]:
    configs = row.get("configs")
    if not isinstance(configs, list) or len(configs) != 2:
        raise AuditRunError("each plan campaign must carry start and final configs")
    by_role = {}
    for entry in configs:
        if not isinstance(entry, Mapping) or entry.get("role") not in ("start", "final"):
            raise AuditRunError("plan config roles must be start and final")
        if entry["role"] in by_role:
            raise AuditRunError("duplicate plan config role")
        by_role[entry["role"]] = entry
    if set(by_role) != {"start", "final"}:
        raise AuditRunError("plan campaign lacks start or final config")
    for entry in by_role.values():
        if not isinstance(entry.get("config"), Mapping) or not entry["config"]:
            raise AuditRunError("plan config must be a non-empty file map")
        if entry.get("config_sha256") != config_sha256(entry["config"]):
            raise AuditRunError("plan config_sha256 differs from its configuration")
        if not isinstance(entry.get("seeds"), list) or len(entry["seeds"]) != K:
            raise AuditRunError("plan config must carry the ten audit seeds")
    return by_role["start"], by_role["final"]


def validate_plan(plan: Mapping[str, Any]) -> dict:
    if not isinstance(plan, Mapping) or plan.get("schema") != AP.SCHEMA:
        raise AuditRunError(f"plan schema must be {AP.SCHEMA!r}")
    if plan.get("k") != K:
        raise AuditRunError(f"plan must use K={K}")
    campaigns = plan.get("campaigns")
    if not isinstance(campaigns, list) or not campaigns:
        raise AuditRunError("plan has no campaigns")
    seen: set[tuple[str, str]] = set()
    groups: dict[tuple[str, int], dict[str, Any]] = {}
    common_bindings: dict[str, str] | None = None
    for row in campaigns:
        if not isinstance(row, Mapping):
            raise AuditRunError("plan campaign row is not an object")
        for key in ("campaign_dir", "attempt_dir", "manifest_path", "manifest_sha256", "attempt",
                    "stage", "arm", "node", "start_seed", "repetition", "campaign_id",
                    "audit_seeds", "bindings", "prediction_ledger_sha256", "shadow_sha256",
                    "start_files_sha256"):
            if key not in row:
                raise AuditRunError(f"plan campaign row lacks {key!r}")
        if row["node"] not in PRIMARY_TASKS:
            raise AuditRunError("plan node invalid")
        if row["arm"] not in R.LIVE_ARMS:
            raise AuditRunError("plan arm invalid")
        if row["stage"] != R.STAGE:
            raise AuditRunError("plan stage invalid")
        if type(row["start_seed"]) is not int or row["start_seed"] <= 0:
            raise AuditRunError("plan start_seed must be a positive integer")
        if row["campaign_id"] != f"{row['node']}__s{row['start_seed']}":
            raise AuditRunError("plan campaign_id invalid")
        seeds = row["audit_seeds"]
        if (not isinstance(seeds, list) or len(seeds) != K
                or any(type(seed) is not int or seed <= 0 for seed in seeds)
                or len(set(seeds)) != K):
            raise AuditRunError("plan audit_seeds must be ten distinct positive integers")
        for digest_field in ("prediction_ledger_sha256", "shadow_sha256", "start_files_sha256"):
            value = row.get(digest_field)
            if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
                raise AuditRunError(f"plan {digest_field} must be a full 64-hex digest")
        bindings = row.get("bindings")
        if not isinstance(bindings, Mapping):
            raise AuditRunError("plan campaign row lacks the required binding files")
        canon = {}
        for field in BINDING_FIELDS:
            val = bindings.get(field)
            if not isinstance(val, Mapping):
                raise AuditRunError(f"plan binding {field} must be {{path, sha256}}")
            path = val.get("path")
            digest = val.get("sha256")
            if not isinstance(path, str) or not path:
                raise AuditRunError(f"plan binding {field} needs a path")
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise AuditRunError(f"plan binding {field} must be a full 64-hex digest")
            canon[field] = digest
        if common_bindings is None:
            common_bindings = {k: canon[k] for k in BINDING_COMMON}
        elif any(canon[k] != common_bindings[k] for k in BINDING_COMMON):
            raise AuditRunError("plan campaign bindings differ across the batch")
        key = (str(row["campaign_id"]), str(row["arm"]))
        if key in seen:
            raise AuditRunError("duplicate plan campaign")
        seen.add(key)
        start_cfg, final_cfg = _plan_configs(row)
        if start_cfg["seeds"] != seeds or final_cfg["seeds"] != seeds:
            raise AuditRunError("plan config seeds differ from the campaign audit_seeds")
        if start_cfg["config_sha256"] != row["start_files_sha256"]:
            raise AuditRunError("plan start-files digest differs from the start configuration")
        group_key = (str(row["node"]), int(row["start_seed"]))
        summary = {"audit_seeds": list(seeds), "start_sha": start_cfg["config_sha256"],
                   "start_files_sha256": row["start_files_sha256"]}
        old = groups.get(group_key)
        if old is None:
            groups[group_key] = summary
        elif old != summary:
            raise AuditRunError("arms of one start differ in seeds or start config "
                             "(or start files digest)")
    return dict(plan)


def verify_harness(harness_root: Path | str, expected_commit: str) -> dict:
    """Verify the harness checkout commit and cleanliness against its pin; record the result."""
    if not isinstance(expected_commit, str) or len(expected_commit) != 40 \
            or any(c not in "0123456789abcdef" for c in expected_commit):
        raise AuditRunError("harness_commit must be a full 40-hex commit pin")
    root = Path(harness_root).resolve()
    if not root.is_dir():
        raise AuditRunError("harness root missing")
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root), capture_output=True,
                              text=True, check=True).stdout.strip()
        status = subprocess.run(["git", "status", "--porcelain=v1", "--untracked-files=all"],
                                cwd=str(root), capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise AuditRunError("cannot verify harness checkout") from exc
    if head != expected_commit:
        raise AuditRunError("harness HEAD differs from pinned harness_commit")
    if status.strip():
        raise AuditRunError("harness checkout is dirty")
    return {"root": str(root), "commit": head, "clean": True, "pin": expected_commit}


def planned_audit_fits(plan_doc: Mapping[str, Any]) -> int:
    """Fits a complete audit plan starts: shared start config once per start, final per campaign."""
    campaigns = plan_doc.get("campaigns")
    if not isinstance(campaigns, list) or not campaigns:
        raise AuditRunError("plan has no campaigns")
    groups = {(str(row["node"]), int(row["start_seed"])) for row in campaigns}
    return int(K * (len(groups) + len(campaigns)))


def _write_fit_state(out: Path, *, used: int, limit: int | None,
                     charged_cpu_seconds: float = 0.0,
                     whole_audit_repeat_used: bool = False) -> None:
    payload = {
        "schema": AUDIT_FITS_STATE_SCHEMA,
        "fits_started": int(used),
        "fits_limit": None if limit is None else int(limit),
        "charged_cpu_seconds": round(float(charged_cpu_seconds), 6),
        "whole_audit_repeat_used": bool(whole_audit_repeat_used),
    }
    raw = (json.dumps(payload, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    target = out / "audit_fits_state.json"
    tmp = out / "audit_fits_state.json.tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, target)


def _ensure_fit_state(out: Path, **kwargs: Any) -> None:
    """Persist state after a stop; retry once, then raise without touching the file."""
    try:
        _write_fit_state(out, **kwargs)
        return
    except OSError:
        pass
    _write_fit_state(out, **kwargs)


def check_audit_admission(plan_doc: Mapping[str, Any], *,
                          audit_fits_limit: int,
                          audit_fits_started: int,
                          audit_cpu_hours_limit: float,
                          audit_cpu_seconds_used: float,
                          repeat_cpu_seconds_bound: float | None = None,
                          prior_audit_zero_exposure: bool = False,
                          cpu_admission_retry: bool = False,
                          cpu_admission_retry_used: bool = False,
                          operation_bound_cpu_minutes: float | None = None,
                          operation_key: str | None = None,
                          prior_audit_repeat_used: bool = False,
                          prior_audit_repeat_count: int = 0) -> dict:
    """Admit a first or repeated audit run against the remaining fit and CPU allowances.

    A repeat after an interruption needs enough remaining fits for the complete plan and a
    positive CPU-seconds bound covered by the remaining CPU allowance.  A zero-exposure CPU
    admission retry (R1-BC-CPU-ADMISSION-RETRY) is distinguished by measured zero exposure,
    one unused allowance, an operation key and an operation bound of at most 15 CPU minutes.
    """
    if type(audit_fits_limit) is not int or audit_fits_limit <= 0:
        raise AuditRunError("audit_fits_limit must be a positive integer")
    if type(audit_fits_started) is not int or audit_fits_started < 0:
        raise AuditRunError("audit_fits_started must be a non-negative integer")
    if not _is_finite_number(audit_cpu_hours_limit) or float(audit_cpu_hours_limit) <= 0:
        raise AuditRunError("audit_cpu_hours_limit must be positive and finite")
    if not _is_finite_number(audit_cpu_seconds_used) or float(audit_cpu_seconds_used) < 0:
        raise AuditRunError("audit_cpu_seconds_used must be non-negative and finite")
    required_fits = planned_audit_fits(plan_doc)
    remaining_fits = int(audit_fits_limit) - int(audit_fits_started)
    remaining_cpu_seconds = float(audit_cpu_hours_limit) * 3600.0 - float(audit_cpu_seconds_used)
    if remaining_cpu_seconds < 0:
        raise AuditRunError("audit CPU allowance is already exhausted")
    if not isinstance(prior_audit_repeat_used, bool):
        raise AuditRunError("prior_audit_repeat_used must be a boolean")
    if type(prior_audit_repeat_count) is not int or prior_audit_repeat_count < 0:
        raise AuditRunError("prior_audit_repeat_count must be a non-negative integer")
    if prior_audit_repeat_used or prior_audit_repeat_count >= 1:
        raise AuditRunError("audit repeat refused: a second whole-audit repeat is not allowed")
    is_repeat = bool(audit_fits_started > 0 or float(audit_cpu_seconds_used) > 0 or cpu_admission_retry)
    if not is_repeat:
        if remaining_fits < required_fits:
            raise AuditRunError(
                f"audit initial admission refused: remaining fits {remaining_fits} below required {required_fits}")
        return {
            "kind": "initial",
            "required_fits": required_fits,
            "prior_fits_started": int(audit_fits_started),
            "remaining_fits": remaining_fits,
            "remaining_cpu_seconds": remaining_cpu_seconds,
            "repeat_cpu_seconds_bound": None,
            "whole_audit_repeat_used": bool(prior_audit_repeat_used),
        }
    if cpu_admission_retry:
        if not prior_audit_zero_exposure or audit_fits_started != 0 \
                or float(audit_cpu_seconds_used) != 0.0:
            raise AuditRunError("CPU admission retry lacks measured zero exposure")
        if cpu_admission_retry_used is True:
            raise AuditRunError("CPU admission retry allowance is already used")
        if not isinstance(operation_key, str) or not operation_key.strip():
            raise AuditRunError("CPU admission retry lacks its operation key")
        if not _is_finite_number(operation_bound_cpu_minutes) \
                or float(operation_bound_cpu_minutes) <= 0 \
                or float(operation_bound_cpu_minutes) > 15.0:
            raise AuditRunError("CPU admission retry operation bound must be in (0, 15] CPU minutes")
        bound_seconds = float(operation_bound_cpu_minutes) * 60.0
        if remaining_fits < required_fits:
            raise AuditRunError(
                f"audit CPU admission retry refused: remaining fits {remaining_fits} below required {required_fits}")
        if remaining_cpu_seconds + 1e-9 < bound_seconds:
            raise AuditRunError(
                "audit CPU admission retry refused: remaining CPU seconds below the operation bound")
        return {
            "kind": "cpu_admission_retry",
            "required_fits": required_fits,
            "prior_fits_started": int(audit_fits_started),
            "remaining_fits": remaining_fits,
            "remaining_cpu_seconds": remaining_cpu_seconds,
            "repeat_cpu_seconds_bound": bound_seconds,
            "operation_key": operation_key.strip(),
            "whole_audit_repeat_used": bool(prior_audit_repeat_used),
        }
    if not _is_finite_number(repeat_cpu_seconds_bound) or float(repeat_cpu_seconds_bound) <= 0:
        raise AuditRunError("audit repeat refused: a positive required CPU-seconds bound is missing")
    bound_seconds = float(repeat_cpu_seconds_bound)
    if bound_seconds + 1e-9 < required_fits * AUDIT_REPEAT_CPU_S_PER_FIT:
        raise AuditRunError("audit repeat refused: the CPU-seconds bound is below the whole plan")
    if remaining_fits < required_fits:
        raise AuditRunError(
            f"audit repeat refused: remaining fits {remaining_fits} below required {required_fits}")
    if remaining_cpu_seconds + 1e-9 < bound_seconds:
        raise AuditRunError(
            "audit repeat refused: remaining CPU seconds below the required bound")
    return {
        "kind": "interrupted_repeat",
        "required_fits": required_fits,
        "prior_fits_started": int(audit_fits_started),
        "remaining_fits": remaining_fits,
        "remaining_cpu_seconds": remaining_cpu_seconds,
        "repeat_cpu_seconds_bound": bound_seconds,
        "whole_audit_repeat_used": True,
    }


def load_plan(path: Path | str, *, plan_sha256: str | None = None) -> tuple[dict, str]:
    path = Path(path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        err = AuditRunError("plan unavailable")
        err.detail = f"{path}: {exc}"
        raise err from exc
    actual = hashlib.sha256(raw).hexdigest()
    if plan_sha256 is not None and actual != plan_sha256:
        raise AuditRunError("plan sha256 differs from pinned")
    try:
        doc = R._strict_json(raw, "audit plan")
    except R.RunnerError as exc:
        raise AuditRunError(str(exc)) from exc
    if not isinstance(doc, Mapping):
        raise AuditRunError("plan must be a JSON object")
    try:
        validate_plan(doc)
    except AuditRunError:
        raise
    except Exception as exc:  # noqa: BLE001 - fixed public refusal
        raise AuditRunError("plan invalid") from exc
    return dict(doc), actual


def sigma_from_constants(constants: Mapping[str, Any], tasks: list[str] | tuple[str, ...]) -> dict[str, float]:
    nodes = constants.get("nodes")
    if not isinstance(nodes, Mapping):
        raise AuditRunError("constants file lacks nodes")
    out: dict[str, float] = {}
    for task in tasks:
        node = nodes.get(task)
        if not isinstance(node, Mapping):
            raise AuditRunError("constants file lacks a required node")
        value = None
        if isinstance(node.get("noise"), Mapping):
            value = node["noise"].get("sigma_node")
        if value is None:
            value = node.get("sigma_node")
        if not _is_finite_number(value) or float(value) <= 0:
            raise AuditRunError("sigma_node must be a positive finite number")
        out[task] = float(value)
    return out


def load_sigma(constants_path: Path | str, *, tasks: list[str] | tuple[str, ...],
               expected_sha256: str | None = None) -> tuple[dict[str, float], str]:
    path = Path(constants_path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        err = AuditRunError("constants file unavailable")
        err.detail = f"{path}: {exc}"
        raise err from exc
    actual = hashlib.sha256(raw).hexdigest()
    if expected_sha256 is not None and actual != expected_sha256:
        raise AuditRunError("constants sha256 differs from pinned")
    try:
        doc = R._strict_json(raw, "constants")
    except R.RunnerError as exc:
        raise AuditRunError(str(exc)) from exc
    if not isinstance(doc, Mapping):
        raise AuditRunError("constants file must be a JSON object")
    return sigma_from_constants(doc, tasks), actual


def _runs_record(runs: Mapping[int, G6.Run], seeds: list[int]) -> list[dict]:
    out = []
    for seed in seeds:
        run = runs[seed]
        out.append({"seed": int(seed), "metric": float(run.metric),
                    "run_sha256": str(run.run_sha256), "cached": bool(run.cached)})
    return out


WORKER_FAILURE = "worker_failure"


def _receipt_digest(receipt: Mapping[str, Any]) -> str:
    return hashlib.sha256(_canonical_bytes(dict(receipt))).hexdigest()


def _receipt_runner(runner: G6.Runner, path: Path) -> G6.Runner:
    """Bind every result to its task, configuration and seed when the worker returns it.

    The receipt is written before the result can reach the cache.  The digest that cache
    and records carry is the digest of this receipt, so a result stored under another
    identity no longer matches.
    """
    def bound(node: str, files: Mapping[str, str], seeds: list[int]) -> list[G6.Run]:
        wanted = [int(s) for s in seeds]
        config = config_sha256(dict(files))
        try:
            runs = list(runner(node, dict(files), list(wanted)))
        except G6.AuditFitFailed as exc:
            exc.stop_class = WORKER_FAILURE
            raise
        if [int(run.seed) for run in runs] != wanted:
            raise G6.AuditStop("the worker returned other seeds than requested")
        out = []
        for run in runs:
            receipt = {"schema": RECEIPT_SCHEMA, "node": str(node), "config_sha256": config,
                       "seed": int(run.seed), "metric": float(run.metric),
                       "worker_run_sha256": str(run.run_sha256)}
            line = _canonical_bytes(receipt) + b"\n"
            fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
            try:
                if os.write(fd, line) != len(line):
                    raise G6.AuditStop("run receipt not written")
                os.fsync(fd)
            finally:
                os.close(fd)
            out.append(G6.Run(seed=int(run.seed), metric=float(run.metric),
                              run_sha256=_receipt_digest(receipt)))
        return out
    return bound


def load_run_receipts(path: Path | str) -> dict[tuple[str, str, int], dict[str, Any]]:
    """Read the receipts; one per identity, no worker result under two seeds.

    A worker's row names its seed, so equal rows under two seeds are a copy.  Two
    configurations may give equal rows at one seed by chance.
    """
    out: dict[tuple[str, str, int], dict[str, Any]] = {}
    seed_of: dict[str, int] = {}
    try:
        lines = Path(path).read_bytes().splitlines()
    except OSError:
        raise AuditRunError("run receipts unreadable") from None
    for line in lines:
        try:
            row = R._strict_json(line, "run receipt")
        except R.RunnerError:
            raise AuditRunError("run receipt invalid") from None
        if not isinstance(row, Mapping) or set(row) != RECEIPT_FIELDS \
                or row["schema"] != RECEIPT_SCHEMA or not isinstance(row["node"], str) \
                or not isinstance(row["config_sha256"], str) or type(row["seed"]) is not int \
                or type(row["metric"]) is not float or not math.isfinite(row["metric"]) \
                or not isinstance(row["worker_run_sha256"], str) or not row["worker_run_sha256"]:
            raise AuditRunError("run receipt invalid")
        key = (row["node"], row["config_sha256"], row["seed"])
        if key in out:
            raise AuditRunError("two run receipts for one identity")
        if seed_of.setdefault(row["worker_run_sha256"], row["seed"]) != row["seed"]:
            raise AuditRunError("one worker result under two seeds")
        out[key] = dict(row)
    return out


def check_run_receipts(path: Path | str,
                       observed: Mapping[tuple[str, str, int], tuple[float, str]],
                       *, complete: bool = True) -> None:
    """Refuse any observation that is not the worker's own result for its identity."""
    receipts = load_run_receipts(path)
    if complete and set(receipts) != set(observed):
        raise AuditRunError("run receipts differ from the observations")
    for key, (metric, run_sha) in observed.items():
        receipt = receipts.get(key)
        if receipt is None or float(metric) != receipt["metric"] \
                or str(run_sha) != _receipt_digest(receipt):
            raise AuditRunError("observation differs from the worker's run receipt")


def _write_sums(root: Path) -> None:
    entries = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.name in ("SHA256SUMS", "SHA256SUMS.tmp"):
            continue
        entries[path.relative_to(root).as_posix()] = _sha256_file(path)
    (root / "SHA256SUMS").write_text(
        "".join(f"{digest}  {rel}\n" for rel, digest in sorted(entries.items())), encoding="utf-8")


def _verify_plan_files(plan_doc: Mapping[str, Any]) -> None:
    """Hash the sealed output files and input binding files again before the first fit."""
    for row in plan_doc["campaigns"]:
        cdir = Path(str(row["campaign_dir"]))
        ledger = cdir / "a4_ledger.jsonl"
        shadow = cdir / "shadow.jsonl"
        if not ledger.is_file() or not shadow.is_file():
            raise AuditRunError("sealed a4_ledger.jsonl and shadow.jsonl are required")
        if hashlib.sha256(ledger.read_bytes()).hexdigest() != row["prediction_ledger_sha256"]:
            raise AuditRunError("a4_ledger.jsonl differs from the plan digest")
        if hashlib.sha256(shadow.read_bytes()).hexdigest() != row["shadow_sha256"]:
            raise AuditRunError("shadow.jsonl differs from the plan digest")
        if config_sha256(dict(row["configs"][0]["config"])) != row["start_files_sha256"]:
            raise AuditRunError("start files differ from the plan digest")
        for field in BINDING_FIELDS:
            entry = row["bindings"][field]
            path = Path(str(entry["path"]))
            if not path.is_file():
                raise AuditRunError("input binding file missing")
            if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
                raise AuditRunError("input binding file differs from the plan digest")


def _private_error(out: Path, *, scope: str, error_text: str, **fields: Any) -> None:
    target = out / "private_errors.jsonl"
    row = {"scope": scope, "error": str(error_text),
           **{k: v for k, v in fields.items() if v is not None}}
    line = (json.dumps(row, sort_keys=True, allow_nan=False) + "\n").encode()
    fd = os.open(target, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, line)
        os.fsync(fd)
    finally:
        os.close(fd)


def run_audit_plan(plan: Mapping[str, Any] | Path | str, out_dir: Path | str, *,
                   sigma_by_task: Mapping[str, float] | None = None,
                   constants_path: Path | str | None = None,
                   constants_sha256: str | None = None,
                   runner: G6.Runner | None = None,
                   runner_factory: Callable[[Path], G6.Runner] | None = None,
                   scratch_dir: Path | str | None = None,
                   plan_sha256: str | None = None,
                   harness_root: Path | str | None = None,
                   harness_commit: str | None = None,
                   audit_cpu_hours_limit: float | None = None,
                   audit_cpu_seconds_used: float = 0.0,
                   audit_fits_limit: int | None = None,
                   audit_fits_started: int = 0,
                   repeat_cpu_seconds_bound: float | None = None,
                   prior_audit_zero_exposure: bool = False,
                   cpu_admission_retry: bool = False,
                   cpu_admission_retry_used: bool = False,
                   operation_bound_cpu_minutes: float | None = None,
                   operation_key: str | None = None,
                   prior_audit_repeat_used: bool = False,
                   audit_repeat_used: bool = False,
                   prior_audit_repeat_count: int = 0,
                   audit_repeat_count: int = 0,
                   pins: Mapping[str, Any] | Path | str | None = None,
                   audit_worker: Mapping[str, Any] | None = None,
                   audit_data_caches: Mapping[str, Any] | None = None,
                   audit_thread_vars: Mapping[str, Any] | None = None,
                   route_environment: Mapping[str, Any] | None = None,
                   data_cache_root: str | None = None) -> dict:
    """Execute the audit plan on CPU and write records; no variance summary is computed."""
    harness_record = None
    hroot: Path | None = None
    pin_limits: Mapping[str, Any] = {}
    if pins is not None:
        try:
            if isinstance(pins, Mapping):
                pin_doc = dict(pins)
            else:
                pin_doc = R._strict_json(Path(pins).read_bytes(), "pins")
        except (OSError, R.RunnerError, ValueError) as exc:
            raise AuditRunError("pins unavailable or invalid") from exc
        if not isinstance(pin_doc, Mapping):
            raise AuditRunError("pins must be a JSON object")
        if isinstance(pin_doc.get("limits"), Mapping):
            pin_limits = pin_doc["limits"]
        pin_d3 = pin_doc.get("d3")
        pin_d3 = pin_d3 if isinstance(pin_d3, Mapping) else {}
        pin_route = pin_d3.get("route")
        pin_route_env = pin_route.get("environment") if isinstance(pin_route, Mapping) else None
        pin_cache_root = pin_d3.get("data_cache_root")
        for label, explicit, derived in (
                ("audit_worker", audit_worker, pin_doc.get("audit_worker")),
                ("audit_data_caches", audit_data_caches, pin_doc.get("audit_data_caches")),
                ("audit_thread_vars", audit_thread_vars, pin_doc.get("audit_thread_vars")),
                ("d3.route.environment", route_environment, pin_route_env)):
            if explicit is not None and derived is not None and explicit != derived:
                raise AuditRunError(f"{label} input differs from pins")
        if audit_worker is None:
            audit_worker = pin_doc.get("audit_worker")
        if audit_data_caches is None:
            audit_data_caches = pin_doc.get("audit_data_caches")
        if audit_thread_vars is None:
            audit_thread_vars = (pin_doc.get("audit_thread_vars")
                                 or pin_doc.get("audit_thread_env"))
        if route_environment is None:
            route_environment = pin_route_env
        if data_cache_root is None:
            data_cache_root = pin_cache_root
    if harness_commit is not None:
        hroot = Path(harness_root) if harness_root is not None else default_harness_root()
        harness_record = verify_harness(hroot, harness_commit)
    elif runner is None:
        raise AuditRunError("the released audit runner needs --harness-root and --harness-commit pins")
    elif harness_root is not None:
        raise AuditRunError("--harness-root requires --harness-commit for verification")
    plan_path_sha = None
    if isinstance(plan, (str, Path)):
        plan_doc, plan_path_sha = load_plan(plan, plan_sha256=plan_sha256)
    else:
        try:
            plan_doc = validate_plan(plan)
        except AuditRunError:
            raise
        except Exception as exc:  # noqa: BLE001 - fixed public refusal
            raise AuditRunError("plan invalid") from exc
        if plan_sha256 is not None and plan_sha256 != hashlib.sha256(_canonical_bytes(plan_doc)).hexdigest():
            raise AuditRunError("plan_sha256 differs from the canonical plan")
    digest = plan_path_sha or hashlib.sha256(_canonical_bytes(plan_doc)).hexdigest()
    _verify_plan_files(plan_doc)
    tasks = sorted({str(row["node"]) for row in plan_doc["campaigns"]})
    if sigma_by_task is None:
        if constants_path is None:
            raise AuditRunError("provide sigma_by_task or constants_path")
        sigma_by_task, _ = load_sigma(constants_path, tasks=tasks, expected_sha256=constants_sha256)
    sigma = {task: float(sigma_by_task[task]) for task in tasks if task in sigma_by_task}
    if set(sigma) != set(tasks) or any(not math.isfinite(v) or v <= 0 for v in sigma.values()):
        raise AuditRunError("sigma_by_task must give a positive finite sigma for every plan task")
    audit_env = validate_audit_environment(
        audit_worker=audit_worker, audit_data_caches=audit_data_caches,
        audit_thread_vars=audit_thread_vars, route_environment=route_environment,
        data_cache_root=data_cache_root, tasks=tasks, check_cache_files=True)
    if runner is None and runner_factory is None:
        if hroot is None:
            raise AuditRunError("audit worker verification needs the harness")
        verify_audit_worker(audit_env["worker"], tasks, hroot, audit_env["thread_vars"])

    plan_limits = plan_doc.get("limits") if isinstance(plan_doc.get("limits"), Mapping) else {}
    if audit_cpu_hours_limit is None:
        raw_hours = pin_limits.get("audit_cpu_hours",
                                   plan_limits.get("audit_cpu_hours", DEFAULT_AUDIT_CPU_HOURS))
        if isinstance(raw_hours, bool) or not isinstance(raw_hours, (int, float)) \
                or not math.isfinite(float(raw_hours)) or float(raw_hours) <= 0:
            raise AuditRunError("audit_cpu_hours limit must be positive and finite")
        audit_cpu_hours_limit = float(raw_hours)
    planned_fits = planned_audit_fits(plan_doc)
    if audit_fits_limit is None:
        raw_fits = pin_limits.get("audit_fits")
        if raw_fits is None:
            raw_fits = plan_limits.get("audit_fits")
        if raw_fits is None:
            audit_fits_limit = planned_fits
        elif type(raw_fits) is int and raw_fits > 0:
            audit_fits_limit = raw_fits
        else:
            raise AuditRunError("audit_fits limit must be a positive integer")
    if repeat_cpu_seconds_bound is None:
        repeat_cpu_seconds_bound = float(planned_fits * AUDIT_REPEAT_CPU_S_PER_FIT)
    audit_cpu_limit = float(audit_cpu_hours_limit)
    audit_cpu_limit_seconds = audit_cpu_limit * 3600.0
    audit_cpu_used = float(audit_cpu_seconds_used)
    if type(prior_audit_repeat_count) is not int or prior_audit_repeat_count < 0 \
            or type(audit_repeat_count) is not int or audit_repeat_count < 0:
        raise AuditRunError("repeat count must be a non-negative integer")
    prior_repeat_used = bool(prior_audit_repeat_used or audit_repeat_used
                             or prior_audit_repeat_count >= 1 or audit_repeat_count >= 1)
    admission = check_audit_admission(
        plan_doc, audit_fits_limit=audit_fits_limit,
        audit_fits_started=audit_fits_started,
        audit_cpu_hours_limit=audit_cpu_limit,
        audit_cpu_seconds_used=audit_cpu_used,
        repeat_cpu_seconds_bound=repeat_cpu_seconds_bound,
        prior_audit_zero_exposure=prior_audit_zero_exposure,
        cpu_admission_retry=cpu_admission_retry,
        cpu_admission_retry_used=cpu_admission_retry_used,
        operation_bound_cpu_minutes=operation_bound_cpu_minutes,
        operation_key=operation_key,
        prior_audit_repeat_used=prior_repeat_used,
        prior_audit_repeat_count=prior_audit_repeat_count + audit_repeat_count,
    )
    audit_fits_used = int(audit_fits_started)
    fits_limit = int(audit_fits_limit)
    repeat_used_flag = bool(admission.get("whole_audit_repeat_used") or prior_repeat_used)

    out = Path(out_dir)
    if out.exists():
        raise AuditRunError("refusing existing audit output directory")
    out.mkdir(parents=True, mode=0o700)
    _write_fit_state(out, used=audit_fits_used, limit=fits_limit,
                     charged_cpu_seconds=audit_cpu_used,
                     whole_audit_repeat_used=repeat_used_flag)
    scratch = Path(scratch_dir) if scratch_dir is not None else out.parent / (out.name + "-scratch")
    if runner is None:
        if runner_factory is not None:
            runner = runner_factory(scratch)
        else:
            scratch.mkdir(parents=True, exist_ok=False, mode=0o700)
            runner = G6.harness_runner(
                scratch,
                prepare_cache=lambda nd: _prepare_audit_cache(nd, audit_env["data_caches"]),
                expected_worker=dict(audit_env["worker"]))
    scratch.mkdir(parents=True, exist_ok=True, mode=0o700)
    if scratch.stat().st_mode & 0o077:
        raise AuditRunError("audit scratch folder is open to others")
    receipts_path = out / RUN_RECEIPTS
    runner = _receipt_runner(runner, receipts_path)
    cache = G6.Cache(out / "cache.jsonl")
    budget_stopped = False
    fits_stopped = False
    cpu_stopped = False
    halted: str | None = None

    def _audit_call(fn, *args, **kwargs):
        nonlocal audit_cpu_used, audit_fits_used, budget_stopped, fits_stopped, cpu_stopped
        global _FIT_RESULT_DIR
        if halted is not None:
            raise AuditRunError("audit is stopped")
        if audit_fits_used >= fits_limit:
            budget_stopped = True
            fits_stopped = True
            raise AuditBudgetStop("audit fit hard ceiling reached")
        remaining_seconds = audit_cpu_limit_seconds - audit_cpu_used
        if audit_cpu_limit <= 0 or remaining_seconds < AUDIT_FIT_MIN_START_CPU_S:
            budget_stopped = True
            cpu_stopped = True
            raise AuditBudgetStop("audit CPU-hour hard ceiling reached")
        reservation = min(AUDIT_FIT_BOUND_CPU_S, remaining_seconds)
        next_used = audit_fits_used + 1
        reserved_total = min(audit_cpu_limit_seconds, audit_cpu_used + reservation)
        # Record the admitted fit before counting it, so a failed state write
        # leaves the records and the durable state on the same fit count.
        _write_fit_state(out, used=next_used, limit=fits_limit,
                         charged_cpu_seconds=reserved_total,
                         whole_audit_repeat_used=repeat_used_flag)
        audit_fits_used = next_used
        begun = time.monotonic()
        _FIT_RESULT_DIR = str(scratch)
        try:
            outcome = _run_fit_in_group(fn, args, kwargs, reservation,
                                        audit_env["thread_vars"])
        except _FitCpuLimit as limit:
            budget_stopped = True
            cpu_stopped = True
            audit_cpu_used += max(reservation, limit.cpu_seconds)
            _ensure_fit_state(out, used=audit_fits_used, limit=fits_limit,
                              charged_cpu_seconds=audit_cpu_used,
                              whole_audit_repeat_used=repeat_used_flag)
            exc = AuditBudgetStop("audit fit CPU limit reached")
            exc.cpu_limit = True
            raise exc
        except BaseException as exc:
            # No measured use.  A fit has one CPU, so it used at most the time that passed;
            # one that may still run can use all that is left, and then no repeat is admitted.
            charge = (remaining_seconds if isinstance(exc, AuditEndUncertain)
                      else max(reservation, time.monotonic() - begun))
            audit_cpu_used = min(audit_cpu_limit_seconds, audit_cpu_used + charge)
            if isinstance(exc, AuditEndUncertain):
                _ensure_fit_state(out, used=audit_fits_used, limit=fits_limit,
                                  charged_cpu_seconds=audit_cpu_used,
                                  whole_audit_repeat_used=repeat_used_flag)
            else:
                _write_fit_state(out, used=audit_fits_used, limit=fits_limit,
                                 charged_cpu_seconds=audit_cpu_used,
                                 whole_audit_repeat_used=repeat_used_flag)
            raise
        finally:
            _FIT_RESULT_DIR = None
        audit_cpu_used += float(outcome["cpu_seconds"])
        _write_fit_state(out, used=audit_fits_used, limit=fits_limit,
                         charged_cpu_seconds=audit_cpu_used,
                         whole_audit_repeat_used=repeat_used_flag)
        _reload_cache(cache)
        if outcome.get("kind") == "error":
            raise outcome["value"]
        return outcome.get("value")

    def _audit_config_fits(node: str, config: Mapping[str, Any], seeds: list[int]):
        out_runs: dict[int, Any] = {}
        config_sha = config_sha256(dict(config))
        for seed in seeds:
            one = _audit_call(G6.audit_config, node, config, (int(seed),), runner, cache)
            run = out_runs[int(seed)] = one[int(seed)]
            check_run_receipts(receipts_path, {
                (str(node), config_sha, int(seed)): (run.metric, run.run_sha256)}, complete=False)
        return out_runs

    def _note_stop(exc: BaseException) -> None:
        """Only a failure that the worker itself reports, fully accounted, lets the audit go on."""
        nonlocal budget_stopped, cpu_stopped, halted
        if isinstance(exc, AuditBudgetStop):
            budget_stopped = True
            if getattr(exc, "cpu_limit", False) or "CPU" in str(exc):
                cpu_stopped = True
        elif not (isinstance(exc, G6.AuditFitFailed)
                  and getattr(exc, "stop_class", None) == WORKER_FAILURE):
            halted = halted or _public_error_class(exc)

    rows = list(plan_doc["campaigns"])
    groups: "OrderedDict[tuple[str, int], list[Mapping[str, Any]]]" = OrderedDict()
    for row in rows:
        groups.setdefault((str(row["node"]), int(row["start_seed"])), []).append(row)

    failures: list[dict[str, Any]] = []
    starts: list[dict[str, Any]] = []
    campaign_records: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        campaign_records[(str(row["campaign_id"]), str(row["arm"]))] = {
            "campaign_id": str(row["campaign_id"]), "arm": str(row["arm"]),
            "node": str(row["node"]), "start_seed": int(row["start_seed"]),
            "audit_seeds": list(row["audit_seeds"]),
            "status": "MISSING", "error": None,
        }

    for (node, start_seed), group_rows in groups.items():
        if budget_stopped or halted:
            for row in group_rows:
                rec = campaign_records[(str(row["campaign_id"]), str(row["arm"]))]
                rec.update({"status": "MISSING", "error": halted or "AuditBudgetStop"})
            continue
        first = group_rows[0]
        start_cfg, _ = _plan_configs(first)
        seeds = [int(s) for s in first["audit_seeds"]]
        start_config = dict(start_cfg["config"])
        start_sha = config_sha256(start_config)
        try:
            start_runs = _audit_config_fits(node, start_config, seeds)
            start_record = {
                "node": node, "start_seed": start_seed, "config_sha256": start_sha,
                "audit_seeds": seeds, "status": "COMPLETE",
                "runs": _runs_record(start_runs, seeds),
            }
            starts.append(start_record)
        except Exception as exc:  # noqa: BLE001 - record the failed start audit and continue
            full_text = f"{type(exc).__name__}: {exc}"
            _note_stop(exc)
            error = _public_error_class(exc)
            _private_error(out, scope="start", error_text=full_text, node=node, start_seed=start_seed)
            failures.append({"scope": "start", "node": node, "start_seed": start_seed, "error": error})
            starts.append({"node": node, "start_seed": start_seed, "config_sha256": start_sha,
                           "audit_seeds": seeds, "status": "FAILED", "error": error, "runs": []})
            for row in group_rows:
                rec = campaign_records[(str(row["campaign_id"]), str(row["arm"]))]
                rec["status"] = "FAILED"
                rec["error"] = error
            continue
        for row in group_rows:
            rec = campaign_records[(str(row["campaign_id"]), str(row["arm"]))]
            if budget_stopped or halted:
                rec.update({"status": "MISSING", "error": halted or "AuditBudgetStop"})
                continue
            try:
                _, final_cfg = _plan_configs(row)
                final_config = dict(final_cfg["config"])
                final_sha = config_sha256(final_config)
                final_runs = _audit_config_fits(node, final_config, seeds)
                deltas = [final_runs[s].metric - start_runs[s].metric for s in seeds]
                y_raw = math.fsum(deltas) / len(seeds)
                y = y_raw / float(sigma[node])
                if not math.isfinite(y_raw) or not math.isfinite(y):
                    raise AuditRunError("non-finite y_raw/Y")
                runs = []
                for s in seeds:
                    fin, st = final_runs[s], start_runs[s]
                    runs.append({
                        "seed": int(s),
                        "final": {"metric": float(fin.metric), "run_sha256": str(fin.run_sha256),
                                  "cached": bool(fin.cached)},
                        "start": {"metric": float(st.metric), "run_sha256": str(st.run_sha256),
                                  "cached": bool(st.cached)},
                        "delta": float(fin.metric - st.metric),
                    })
                rec.update({
                    "status": "COMPLETE", "error": None,
                    "start_config_sha256": start_sha, "final_config_sha256": final_sha,
                    "sigma_node": float(sigma[node]), "k": K, "y_raw": float(y_raw), "Y": float(y),
                    "runs": runs,
                    "record_sha256": hashlib.sha256(_canonical_bytes({
                        "campaign_id": rec["campaign_id"], "arm": rec["arm"], "node": node,
                        "start_seed": start_seed, "audit_seeds": seeds, "y_raw": float(y_raw),
                        "Y": float(y), "runs": runs,
                    })).hexdigest(),
                })
            except Exception as exc:  # noqa: BLE001 - preserve this missing audit record
                full_text = f"{type(exc).__name__}: {exc}"
                _note_stop(exc)
                error = _public_error_class(exc)
                _private_error(out, scope="campaign", error_text=full_text,
                               campaign_id=rec["campaign_id"], arm=rec["arm"],
                               node=node, start_seed=start_seed)
                rec.update({"status": "FAILED", "error": error})
                failures.append({"scope": "campaign", "campaign_id": rec["campaign_id"],
                                 "arm": rec["arm"], "node": node, "start_seed": start_seed,
                                 "error": error})

    campaigns = [campaign_records[(str(row["campaign_id"]), str(row["arm"]))] for row in rows]
    status = ("COMPLETE" if not failures and all(c["status"] == "COMPLETE" for c in campaigns)
              else "BUDGET_STOP" if budget_stopped else "INCOMPLETE")
    first_bindings = {field: {"sha256": str(plan_doc["campaigns"][0]["bindings"][field]["sha256"])}
                      for field in BINDING_FIELDS}
    harness_public = None
    if harness_record is not None:
        harness_public = {key: harness_record[key] for key in ("commit", "clean", "pin")}
    records = {
        "schema": SCHEMA, "status": status, "halted": halted, "plan_sha256": digest,
        "plan_canonical_sha256": hashlib.sha256(_canonical_bytes(plan_doc)).hexdigest(),
        "harness": harness_public,
        "bindings": first_bindings,
        "bindings_note": "input files re-hashed before audit; sealed a4_ledger.jsonl and "
                         "shadow.jsonl re-hashed from campaign dirs; equal start-file digest per start",
        "audit_cpu": {"used_child_cpu_seconds": round(audit_cpu_used, 6),
                      "limit_hours": audit_cpu_limit, "stop": bool(cpu_stopped),
                      "source": "charged per-fit group CPU user+system seconds, capped at the fit "
                                "reservation; audit_fits_state.json records charged seconds"},
        "audit_fits": {
            "started_this_run": int(audit_fits_used - int(audit_fits_started)),
            "prior_started": int(audit_fits_started),
            "used": int(audit_fits_used),
            "limit": int(fits_limit),
            "planned": int(admission["required_fits"]),
            "stop": bool(fits_stopped),
            "whole_audit_repeat_used": bool(repeat_used_flag),
            "prior_audit_repeat_used": bool(prior_repeat_used),
            "admission": admission,
            "source": "fits started as counted before each audit_config call; state file "
                      "audit_fits_state.json is updated before each fit with started fits and "
                      "charged CPU seconds (in-progress fit charged its reservation)",
        },
        "k": K, "sigma": sigma, "starts": starts, "campaigns": campaigns, "failures": failures,
    }
    target = out / "audit_records.json"
    raw = (json.dumps(records, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    _write_sums(out)
    return records


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plan", required=True, type=Path)
    ap.add_argument("--plan-sha256")
    ap.add_argument("--constants", required=True, type=Path)
    ap.add_argument("--constants-sha256")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--pins", type=Path)
    ap.add_argument("--scratch", type=Path)
    ap.add_argument("--harness-root", type=Path)
    ap.add_argument("--harness-commit", required=True)
    ap.add_argument("--audit-fits-limit", type=int)
    ap.add_argument("--audit-fits-started", type=int, default=0)
    ap.add_argument("--repeat-cpu-seconds-bound", type=float)
    ap.add_argument("--prior-audit-zero-exposure", action="store_true")
    ap.add_argument("--cpu-admission-retry", action="store_true")
    ap.add_argument("--cpu-admission-retry-used", action="store_true")
    ap.add_argument("--operation-bound-cpu-minutes", type=float)
    ap.add_argument("--operation-key")
    ap.add_argument("--prior-audit-repeat-used", action="store_true")
    ap.add_argument("--audit-repeat-used", action="store_true")
    ap.add_argument("--prior-audit-repeat-count", type=int, default=0)
    ap.add_argument("--audit-repeat-count", type=int, default=0)
    args = ap.parse_args(argv)

    def _private_cli(text: str) -> None:
        out_path = Path(args.out)
        try:
            if out_path.is_dir():
                target = out_path / "private_errors.jsonl"
            else:
                out_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                target = out_path.parent / (out_path.name + ".private_errors.jsonl")
            row = {"scope": "audit_cli", "error": text}
            fd = os.open(target, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
            try:
                os.write(fd, (json.dumps(row, sort_keys=True) + "\n").encode())
                os.fsync(fd)
            finally:
                os.close(fd)
        except OSError:
            pass

    try:
        records = run_audit_plan(
            args.plan, args.out, constants_path=args.constants,
            constants_sha256=args.constants_sha256, plan_sha256=args.plan_sha256,
            pins=args.pins,
            scratch_dir=args.scratch, harness_root=args.harness_root,
            harness_commit=args.harness_commit,
            audit_fits_limit=args.audit_fits_limit,
            audit_fits_started=args.audit_fits_started,
            repeat_cpu_seconds_bound=args.repeat_cpu_seconds_bound,
            prior_audit_zero_exposure=args.prior_audit_zero_exposure,
            cpu_admission_retry=args.cpu_admission_retry,
            cpu_admission_retry_used=args.cpu_admission_retry_used,
            operation_bound_cpu_minutes=args.operation_bound_cpu_minutes,
            operation_key=args.operation_key,
            prior_audit_repeat_used=args.prior_audit_repeat_used or args.audit_repeat_used,
            prior_audit_repeat_count=args.prior_audit_repeat_count,
            audit_repeat_count=args.audit_repeat_count,
        )
    except (AuditRunError, R.RunnerError, G6.AuditStop, OSError, ValueError, TypeError,
            KeyError, AttributeError) as exc:
        _private_cli(f"{type(exc).__name__}: {getattr(exc, 'detail', '') or exc}")
        print("STOP: audit_error")
        return 2
    path = Path(args.out) / "audit_records.json"
    digest = _sha256_file(path)
    print(json.dumps({
        "records_sha256": digest, "status": records["status"],
        "starts": len(records["starts"]), "campaigns": len(records["campaigns"]),
        "failures": len(records["failures"]),
        "harness_commit": None if records.get("harness") is None else records["harness"]["commit"],
        "harness_clean": None if records.get("harness") is None else records["harness"]["clean"],
    }, sort_keys=True))
    return 0 if records["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
