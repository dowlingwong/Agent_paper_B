"""Operator-side route supervision for the Paper C digits E2 pilot.

Two roles are implemented here, both owned by Compute:

``RouteWatcher``
    Runs on the worker host (deepthought2).  It is the only writer of the
    admission receipt.  While the route is healthy it publishes a fresh
    heartbeat and ``route_state: ready``.  On a failed forwarded probe it
    publishes ``route_state: hold`` *before* it starts recovery, increments
    ``route_generation`` once, and clears the hold only after two consecutive
    successful forwarded probes plus a full identity re-attestation inside a
    bounded 20-second monotonic window.  Paper B demand, a lost lease, a
    changed pin or identity, or an exhausted recovery window revokes.

``HopSupervisor``
    Runs on the author's Mac.  It owns only the two ``ssh`` forward children
    of this route (Mac local listener to Ada, and deepthought2 reverse
    listener to the Mac), restarts a failed hop under the same owner, and
    verifies both loopback legs after a restart.  It never touches another
    process.

The module keeps the state machine and the pure helpers testable; the thin
CLI wrappers are ``paperC/scripts/e2_route_watch.py`` and
``paperC/scripts/e2_route_supervisor.py``.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import time
import urllib.request

HEARTBEAT_INTERVAL_S = 3.0
PROBE_TIMEOUT_S = 3.0
HOLD_WINDOW_NS = 20_000_000_000
RECOVERY_POLLS = 3
RECOVERY_POLL_INTERVAL_S = 5.0
DEFAULT_MODEL = "gemma4_31b"

PAPER_B_TOKENS = ("g5_tasl.py", "audit_g5", "d3_analysis", "paperb_", "p4_")

READY = "ready"
HOLD = "hold"
REVOKED = "revoked"

PROTOCOL = "protocol"
RESOURCE = "resource"


class RouteError(RuntimeError):
    """A route or identity check failed; the caller decides hold or revoke."""


def utc(now: float | None = None) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))


def atomic_json(path: Path, value: dict) -> None:
    """Publish canonical JSON atomically in the target directory."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    raw = (json.dumps(value, sort_keys=True, indent=1) + "\n").encode()
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)
    # Make the rename durable too; a watcher receipt must never be a torn file.
    dirfd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(dirfd)
    finally:
        os.close(dirfd)


def probe_models(base_url: str, *, timeout: float = PROBE_TIMEOUT_S,
                 opener=urllib.request.urlopen) -> str:
    """Return the single model id served by the loopback endpoint."""
    try:
        with opener(base_url.rstrip("/") + "/models", timeout=timeout) as response:
            body = json.load(response)
    except Exception as exc:  # transport, timeout, HTTP, JSON
        raise RouteError(f"forwarded /v1/models unavailable: {type(exc).__name__}") from exc
    models = [entry.get("id") for entry in body.get("data", []) if isinstance(entry, dict)]
    models = [model for model in models if isinstance(model, str) and model]
    if len(models) != 1:
        raise RouteError(f"expected one pinned model, saw {len(models)}")
    return models[0]


def check_model(base_url: str, expected_model: str, **kwargs) -> str:
    model = probe_models(base_url, **kwargs)
    if model != expected_model:
        raise RouteError(f"pinned model changed: {model!r} != {expected_model!r}")
    return model


def pid_start_ticks(pid: int, proc_root: Path = Path("/proc")) -> int:
    """Linux proc(5) field 22; parse after the parenthesized comm."""
    raw = (Path(proc_root) / str(pid) / "stat").read_text()
    fields = raw.rsplit(")", 1)[1].split()
    return int(fields[18])


def pid_state(pid: int, proc_root: Path = Path("/proc")) -> str:
    raw = (Path(proc_root) / str(pid) / "stat").read_text()
    return raw.rsplit(")", 1)[1].split()[0]


def boot_id(proc_root: Path = Path("/proc")) -> str:
    return (Path(proc_root) / "sys/kernel/random/boot_id").read_text().strip()


def paper_b_procs(proc_root: Path = Path("/proc"), *, self_pid: int | None = None) -> list[str]:
    """Processes whose cmdline names a Paper B job (metadata only)."""
    me = os.getpid() if self_pid is None else self_pid
    found: list[str] = []
    for entry in Path(proc_root).iterdir():
        if not entry.name.isdigit() or int(entry.name) == me:
            continue
        try:
            raw = (entry / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
        except OSError:
            continue
        if any(token in raw for token in PAPER_B_TOKENS):
            found.append(f"{entry.name}:{raw[:180]}")
    return found


def lease_held(path: str | Path) -> bool:
    """True when another process holds the flock on ``path``.

    ``flock -n`` is used only as a read-only presence probe: on a free lease it
    takes and immediately releases the lock, which is the same probe the
    binding receipt used.  The watcher must not create a missing lease file.
    """
    path = Path(path)
    if not path.exists():
        return False
    result = subprocess.run(["flock", "-n", str(path), "true"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return result.returncode != 0


def gpu_uuid_for_pid(pid: int) -> str | None:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-compute-apps=pid,gpu_uuid", "--format=csv,noheader"],
            text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    for line in out.splitlines():
        fields = [part.strip() for part in line.split(",")]
        if len(fields) == 2 and fields[0].isdigit() and int(fields[0]) == pid:
            return fields[1]
    return None


def file_identity(path: str | Path) -> dict:
    st = Path(path).stat()
    return {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "inode": st.st_ino}


def file_identity_matches(path: str | Path, expected: dict) -> bool:
    try:
        return file_identity(path) == expected
    except OSError:
        return False


class RouteWatcher:
    """Publish the admission receipt and manage ready/hold/revoked transitions."""

    def __init__(self, receipt_path: Path, identity: dict, *,
                 base_url: str, expected_model: str = DEFAULT_MODEL,
                 load_ceiling: float = 64.0, affinity_size: int = 63,
                 interval_s: float = HEARTBEAT_INTERVAL_S,
                 hold_window_ns: int = HOLD_WINDOW_NS,
                 recovery_polls: int = RECOVERY_POLLS,
                 recovery_interval_s: float = RECOVERY_POLL_INTERVAL_S,
                 monotonic_ns=time.monotonic_ns, sleep=time.sleep,
                 probe=check_model, attest=None, publish=None,
                 proc_root: Path = Path("/proc")):
        self.path = Path(receipt_path)
        self.identity = dict(identity)
        self.base_url = base_url
        self.expected_model = expected_model
        self.load_ceiling = load_ceiling
        self.affinity_size = affinity_size
        self.interval_s = interval_s
        self.hold_window_ns = hold_window_ns
        self.recovery_polls = recovery_polls
        self.recovery_interval_s = recovery_interval_s
        self.monotonic_ns = monotonic_ns
        self.sleep = sleep
        self.probe = probe
        self.attest = attest if attest is not None else self._attest
        self.publish = publish if publish is not None else (
            lambda value: atomic_json(self.path, value))
        self.proc_root = Path(proc_root)
        self.generation = 0
        self.state = READY

    # -- receipt ---------------------------------------------------------
    def receipt(self, *, state: str, now_ns: int, hold_started_ns: int | None = None,
                reason: str | None = None, revocation_kind: str | None = None) -> dict:
        value = dict(self.identity)
        value.update({
            "attempt_id": self.identity.get("attempt_id"),
            "paper_b_clear": state != REVOKED,
            "checked_utc": utc(now_ns / 1e9),
            "checked_monotonic_ns": int(now_ns),
            "route_state": state,
            "route_generation": self.generation,
            "route_reason": reason,
        })
        if state == HOLD:
            value["route_hold_started_monotonic_ns"] = int(hold_started_ns)
        if state == REVOKED:
            value["revocation_kind"] = revocation_kind
        # Omit revocation_kind entirely on ready/hold; the runner rejects a
        # receipt that carries inconsistent revocation state.
        return value

    def emit(self, *, state: str, now_ns: int, hold_started_ns: int | None = None,
             reason: str | None = None, revocation_kind: str | None = None) -> None:
        self.state = state
        self.publish(self.receipt(state=state, now_ns=now_ns, hold_started_ns=hold_started_ns,
                                  reason=reason, revocation_kind=revocation_kind))

    def _attest(self) -> None:
        """Re-attest the worker-side identity and Paper B conditions.

        The proposer itself runs on another host (Ada).  When ``server_host``
        names this host the direct PID/lease/GPU checks run; otherwise the
        forwarded pinned-model endpoint plus the static receipt identity are
        the proposer attestation available from the worker, and the Mac
        supervisor owns the Ada-side lease/PID check.
        """
        identity = self.identity
        pid = identity.get("server_pid")
        local_server = identity.get("server_host") in (None, os.uname().nodename)
        if pid is not None and local_server:
            if pid_state(pid, self.proc_root) in ("X", "Z", "T", "t"):
                raise RouteError("bound proposer is not running")
            if pid_start_ticks(pid, self.proc_root) != identity.get("server_start_ticks"):
                raise RouteError("proposer start identity changed")
            if identity.get("gpu_uuid") and gpu_uuid_for_pid(pid) != identity["gpu_uuid"]:
                raise RouteError("proposer GPU UUID changed")
        lease = identity.get("lease_path")
        if lease and local_server and not lease_held(lease):
            raise RouteError("proposer GPU lease is not held")
        if len(os.sched_getaffinity(0)) != self.affinity_size:
            raise RouteError("worker affinity differs from the bound set")
        if os.getloadavg()[0] > self.load_ceiling:
            raise RouteError("load ceiling exceeded")
        if paper_b_procs(self.proc_root):
            raise RouteError("Paper B needs the slot")
        for key in ("gguf_path", "server_path"):
            path = identity.get(key)
            expected = identity.get(key + "_identity")
            if path and expected and not file_identity_matches(path, expected):
                raise RouteError(f"pinned runtime changed: {key}")
        expected_model = identity.get("expected_model")
        if expected_model is not None and expected_model != self.expected_model:
            raise RouteError("pinned model changed")

    # -- transitions -----------------------------------------------------
    def _revoke(self, now_ns: int, reason: str, kind: str) -> int:
        self.emit(state=REVOKED, now_ns=now_ns, reason=reason, revocation_kind=kind)
        return 3

    def ready_once(self) -> int:
        """One healthy heartbeat; revoke on an immediate identity/resource failure."""
        now = self.monotonic_ns()
        try:
            self.probe(self.base_url, self.expected_model)
            self.attest()
        except RouteError as exc:
            reason = str(exc)
            kind = PROTOCOL if any(word in reason for word in
                                   ("start identity", "GPU UUID", "runtime changed", "model changed")) else RESOURCE
            return self._revoke(now, reason, kind)
        self.emit(state=READY, now_ns=now)
        return 0

    def hold_and_recover(self) -> int:
        """Publish a hold, then recover under the 20-second monotonic window."""
        start = self.monotonic_ns()
        self.generation += 1
        self.emit(state=HOLD, now_ns=start, hold_started_ns=start,
                  reason="forwarded probe failed")
        successes = 0
        for poll in range(self.recovery_polls):
            remaining = self.hold_window_ns - (self.monotonic_ns() - start)
            if remaining <= 0:
                return self._revoke(self.monotonic_ns(), "route recovery exceeded 20 s", RESOURCE)
            self.sleep(min(self.recovery_interval_s, remaining / 1e9))
            # Refresh the hold heartbeat before probing: the runner refuses a
            # receipt older than 10 s even while it is waiting out a hold.
            self.emit(state=HOLD, now_ns=self.monotonic_ns(), hold_started_ns=start,
                      reason="route recovery in progress")
            try:
                self.probe(self.base_url, self.expected_model)
                successes += 1
            except RouteError:
                successes = 0
                continue
            if successes < 2:
                continue
            try:
                self.attest()
            except RouteError as exc:
                reason = str(exc)
                kind = PROTOCOL if any(word in reason for word in
                                       ("start identity", "GPU UUID", "runtime changed", "model changed")) else RESOURCE
                return self._revoke(self.monotonic_ns(), reason, kind)
            now = self.monotonic_ns()
            if now - start >= self.hold_window_ns:
                return self._revoke(now, "route recovery exceeded 20 s", RESOURCE)
            self.emit(state=READY, now_ns=now)
            return 0
        return self._revoke(self.monotonic_ns(), "route recovery did not attest", RESOURCE)

    def run(self, *, iterations: int | None = None) -> int:
        """Loop heartbeats until revoked or ``iterations`` health checks complete."""
        count = 0
        while iterations is None or count < iterations:
            now = self.monotonic_ns()
            try:
                self.probe(self.base_url, self.expected_model)
            except RouteError:
                return self.hold_and_recover()
            try:
                self.attest()
            except RouteError as exc:
                reason = str(exc)
                kind = PROTOCOL if any(word in reason for word in
                                       ("start identity", "GPU UUID", "runtime changed", "model changed")) else RESOURCE
                return self._revoke(now, reason, kind)
            self.emit(state=READY, now_ns=now)
            count += 1
            if iterations is not None and count >= iterations:
                return 0
            self.sleep(self.interval_s)
        return 0


class HopSupervisor:
    """Restart the two owned ssh forwards and verify both loopback legs.

    The command construction and process handling are separated from the loop
    so the unit tests can inject a fake ``spawn`` and fake probes.
    """

    def __init__(self, *, local_cmd: list[str], remote_cmd: list[str],
                 local_probe, remote_probe, state_path: Path,
                 restart_delay_s: float = 1.0, check_interval_s: float = 2.0,
                 deadline_s: float = 20.0, max_checks: int | None = None,
                 monotonic=time.monotonic, sleep=time.sleep, spawn=subprocess.Popen):
        self.commands = {"local": list(local_cmd), "remote": list(remote_cmd)}
        self.probes = {"local": local_probe, "remote": remote_probe}
        self.state_path = Path(state_path)
        self.restart_delay_s = restart_delay_s
        self.check_interval_s = check_interval_s
        self.deadline_s = deadline_s
        self.max_checks = max_checks
        self.monotonic = monotonic
        self.sleep = sleep
        self.spawn = spawn
        self.children: dict[str, object] = {}
        self.pids: dict[str, int | None] = {"local": None, "remote": None}

    def start(self, hop: str):
        child = self.spawn(self.commands[hop])
        self.children[hop] = child
        self.pids[hop] = getattr(child, "pid", None)
        return child

    def alive(self, hop: str) -> bool:
        child = self.children.get(hop)
        return child is not None and child.poll() is None

    def stop(self, hop: str) -> None:
        child = self.children.pop(hop, None)
        if child is not None and child.poll() is None:
            child.terminate()
            try:
                child.wait(timeout=5)
            except Exception:
                child.kill()
                child.wait()
        self.pids[hop] = None

    def stop_all(self) -> None:
        for hop in list(self.children):
            self.stop(hop)

    def publish(self, state: str, reason: str | None = None) -> None:
        atomic_json(self.state_path, {
            "state": state,
            "reason": reason,
            "checked_utc": utc(),
            "supervisor_pid": os.getpid(),
            "hops": dict(self.pids),
        })

    def verify_both(self) -> None:
        self.probes["local"]()
        self.probes["remote"]()

    def run(self) -> int:
        for hop in ("local", "remote"):
            self.start(hop)
        try:
            self.verify_both()
        except Exception as exc:
            self.publish("revoked", f"initial route verification failed: {exc}")
            self.stop_all()
            return 3
        self.publish("ready")
        failure_started: float | None = None
        checks = 0
        while self.max_checks is None or checks < self.max_checks:
            checks += 1
            bad = [hop for hop in ("local", "remote") if not self.alive(hop)]
            if bad:
                now = self.monotonic()
                if failure_started is None:
                    failure_started = now
                if now - failure_started >= self.deadline_s:
                    self.publish("revoked", "route did not recover within 20 s")
                    self.stop_all()
                    return 3
                self.publish("restarting", "hop exited: " + ",".join(bad))
                self.sleep(self.restart_delay_s)
                for hop in bad:
                    self.stop(hop)
                    self.start(hop)
                try:
                    self.verify_both()
                except Exception as exc:
                    self.publish("restarting", f"route verification failed: {exc}")
                    continue
                self.publish("ready")
                failure_started = None
            else:
                failure_started = None
            self.sleep(self.check_interval_s)
        return 0


def ssh_forward_commands(*, local_port: int, ada_host: str, ada_user: str, ada_port: int,
                         deepthought_host: str, deepthought_user: str, remote_port: int) -> dict:
    common = ["-N", "-o", "ExitOnForwardFailure=yes", "-o", "ServerAliveInterval=5",
              "-o", "ServerAliveCountMax=2", "-o", "BatchMode=yes"]
    return {
        "local": ["ssh", *common, "-L", f"127.0.0.1:{local_port}:127.0.0.1:{ada_port}",
                  f"{ada_user}@{ada_host}"],
        "remote": ["ssh", *common, "-R", f"127.0.0.1:{remote_port}:127.0.0.1:{local_port}",
                   f"{deepthought_user}@{deepthought_host}"],
    }
