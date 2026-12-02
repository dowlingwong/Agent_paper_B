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
    verifies both loopback legs after a restart.  It also re-attests the
    Ada-side proposer PID/start identity, GPU UUID and lease and can publish
    that state to the worker host for the watcher.  It never touches another
    process.

The module keeps the state machine and the pure helpers testable; the thin
CLI wrappers are ``paperC/scripts/e2_route_watch.py`` and
``paperC/scripts/e2_route_supervisor.py``.
"""

from __future__ import annotations

import json
import math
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
SUPERVISOR_MAX_AGE_S = 10.0
DEFAULT_MODEL = "gemma4_31b"
DEFAULT_ATTEMPT = "20261201T1430Z-a02"

PAPER_B_TOKENS = ("g5_tasl.py", "audit_g5", "d3_analysis", "paperb_", "p4_")

READY = "ready"
HOLD = "hold"
REVOKED = "revoked"

PROTOCOL = "protocol"
RESOURCE = "resource"

# A supervisor that is between hops, or whose state file has not been refreshed
# yet, is not a resource stop by itself: wait inside the same 20 s window.
RECOVERABLE_SUPERVISOR_REASONS = (
    "route supervisor is restarting",
    "route supervisor state is stale",
)

VOLATILE = ("checked_utc", "checked_monotonic_ns", "route_state", "route_generation",
            "route_reason", "route_hold_started_monotonic_ns", "revocation_kind")


class RouteError(RuntimeError):
    """A route or resource check failed; the caller decides hold or revoke."""


class ProtocolRouteError(RouteError):
    """A confirmed pin or identity change; revoke immediately as ``protocol``."""


def utc(now: float | None = None) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if now is None else now))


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
    if not isinstance(body, dict):
        raise RouteError("malformed forwarded /v1/models body")
    data = body.get("data")
    if not isinstance(data, list):
        raise RouteError("malformed forwarded /v1/models data")
    models = [entry.get("id") for entry in data if isinstance(entry, dict)]
    models = [model for model in models if isinstance(model, str) and model]
    if not models:
        # An endpoint that answers but advertises no model has lost the pin;
        # only an unavailable/ambiguous *transport* is a hold-and-recover case.
        raise ProtocolRouteError("pinned model absent from /v1/models")
    if len(models) != 1:
        raise ProtocolRouteError(f"expected one pinned model, saw {len(models)}")
    return models[0]


def check_model(base_url: str, expected_model: str, **kwargs) -> str:
    model = probe_models(base_url, **kwargs)
    if model != expected_model:
        raise ProtocolRouteError(f"pinned model changed: {model!r} != {expected_model!r}")
    return model


def pid_start_ticks(pid: int, proc_root: Path = Path("/proc")) -> int:
    """Linux proc(5) field 22 (starttime), the runner's identity field."""
    raw = (Path(proc_root) / str(pid) / "stat").read_text()
    state, *fields = raw.rsplit(")", 1)[1].split()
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

    ``flock -n`` is used only as a presence probe: on a free lease it takes and
    immediately releases the lock.  A missing lease file is not held.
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


def start_ticks(value) -> int | None:
    """Normalise the admitted start-tick field (decimal string or int) to int."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().isdigit():
        return int(value.strip())
    return None


def _server_start(identity: dict) -> int | None:
    value = identity.get("server_process_started", identity.get("server_start_ticks"))
    return start_ticks(value)

SUPERVISOR_DEFAULT_LEASE = "/data1/zli538/r1_locks/gpu2.lock"
SUPERVISOR_DEFAULT_GGUF = ("/data1/zli538/paperb_d3a_20261129/models/"
                           "google_gemma-4-31B-it-Q4_K_M.gguf")
SUPERVISOR_DEFAULT_SERVER = ("/data1/zli538/paperb_d3a_20261129/opt/llama.cpp/"
                             "build/bin/llama-server")


def resolve_supervisor_identity(identity: dict, *, server_pid: int | None = None,
                                lease_path: str | None = None,
                                gguf_path: str | None = None,
                                server_path: str | None = None,
                                remote_state: str = "") -> tuple[dict, str]:
    """Resolve the canonical admission identity into the supervisor binding.

    The canonical admission carries many extra keys; the supervisor compares
    only ``HopSupervisor.IDENTITY_COMPARE``.  Decimal-string start ticks are
    normalised here so both sides compare integers.  Returns the expected
    identity and the deepthought2 state path the watcher must also use.
    """
    if not isinstance(identity, dict):
        raise ValueError("identity must be a JSON object")
    if "server_start_ticks" in identity and "server_process_started" not in identity:
        identity = dict(identity)
        identity["server_process_started"] = identity.pop("server_start_ticks")
    pid = server_pid if server_pid is not None else identity.get("server_pid")
    if pid is None:
        raise ValueError("identity has no server_pid and no override was given")
    started = start_ticks(identity.get("server_process_started"))
    if started is None:
        raise ValueError("identity has no usable start-tick field")
    try:
        pid = int(pid)
    except (TypeError, ValueError) as exc:
        raise ValueError("server_pid is not an integer") from exc
    resolved = dict(identity)
    resolved.update({
        "server_pid": pid,
        "server_process_started": started,
        "lease_path": lease_path or identity.get("lease_path") or SUPERVISOR_DEFAULT_LEASE,
        "gguf_path": gguf_path or identity.get("gguf_path") or SUPERVISOR_DEFAULT_GGUF,
        "server_path": server_path or identity.get("server_path") or SUPERVISOR_DEFAULT_SERVER,
    })
    state = remote_state or identity.get("supervisor_state_path") or ""
    if remote_state and identity.get("supervisor_state_path") not in (None, remote_state):
        raise ValueError("--remote-state differs from the identity's supervisor_state_path")
    return resolved, state


class RouteWatcher:
    """Publish the admission receipt and manage ready/hold/revoked transitions."""

    def __init__(self, receipt_path: Path, identity: dict, *,
                 base_url: str, expected_model: str = DEFAULT_MODEL,
                 load_ceiling: float = 64.0, affinity_size: int = 63,
                 interval_s: float = HEARTBEAT_INTERVAL_S,
                 hold_window_ns: int = HOLD_WINDOW_NS,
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
        value = {key: item for key, item in self.identity.items() if key not in VOLATILE}
        value.update({
            "attempt_id": self.identity.get("attempt_id"),
            "paper_b_clear": state != REVOKED,
            "checked_utc": utc(),
            "checked_monotonic_ns": int(now_ns),
            "route_state": state,
            "route_generation": self.generation,
            "route_reason": reason,
        })
        if state == HOLD:
            value["route_hold_started_monotonic_ns"] = int(hold_started_ns)
        if state == REVOKED:
            value["revocation_kind"] = revocation_kind
        return value

    def emit(self, *, state: str, now_ns: int, hold_started_ns: int | None = None,
             reason: str | None = None, revocation_kind: str | None = None) -> None:
        self.state = state
        self.publish(self.receipt(state=state, now_ns=now_ns, hold_started_ns=hold_started_ns,
                                  reason=reason, revocation_kind=revocation_kind))

    def revoke(self, reason: str, kind: str) -> int:
        self.emit(state=REVOKED, now_ns=self.monotonic_ns(), reason=reason,
                  revocation_kind=kind)
        return 3

    # -- attestation -----------------------------------------------------
    def _supervisor_state(self) -> dict:
        path = self.identity.get("supervisor_state_path")
        if not path:
            raise RouteError("no supervisor state is bound for the remote proposer")
        try:
            value = json.loads(Path(path).read_text())
        except (OSError, ValueError) as exc:
            raise RouteError("route supervisor state is unavailable") from exc
        if not isinstance(value, dict):
            raise RouteError("route supervisor state is malformed")
        try:
            checked = float(value.get("checked_unix"))
        except (TypeError, ValueError) as exc:
            raise RouteError("route supervisor state is malformed") from exc
        if not math.isfinite(checked):
            raise RouteError("route supervisor state is malformed")
        age = abs(time.time() - checked)
        if age > SUPERVISOR_MAX_AGE_S:
            raise RouteError("route supervisor state is stale")
        state = value.get("state")
        if state == REVOKED:
            # A revocation is final: the supervisor has stopped its hops and
            # will not publish ready again.
            if value.get("revocation_kind") == PROTOCOL:
                raise ProtocolRouteError(value.get("reason") or "proposer identity changed")
            raise RouteError(
                f"route supervisor is not ready: {value.get('reason') or 'revoked'}")
        if state != READY or not value.get("identity_ok"):
            # ``restarting`` is the supervisor's own bounded recovery.  It is
            # not a resource revocation by itself: the watcher keeps holding
            # and re-checks until the 20-second window expires.
            raise RouteError("route supervisor is restarting")
        return value

    def _attest(self) -> None:
        """Re-attest the bound identity and the local Paper B conditions."""
        identity = self.identity
        hostname = os.uname().nodename
        local_server = identity.get("server_host") == hostname
        pid = identity.get("server_pid")
        if pid is not None and local_server:
            try:
                state = pid_state(pid, self.proc_root)
                started = pid_start_ticks(pid, self.proc_root)
            except (OSError, ValueError, IndexError) as exc:
                raise RouteError("bound proposer is not running") from exc
            if state in ("X", "Z", "T", "t"):
                raise RouteError("bound proposer is not running")
            if started != _server_start(identity):
                raise ProtocolRouteError("proposer start identity changed")
            if identity.get("gpu_uuid") and gpu_uuid_for_pid(pid) != identity["gpu_uuid"]:
                raise ProtocolRouteError("proposer GPU UUID changed")
            if identity.get("lease_path") and not lease_held(identity["lease_path"]):
                raise RouteError("proposer GPU lease is not held")
        elif pid is not None or identity.get("server_host"):
            supervisor = self._supervisor_state()
            if supervisor.get("server_pid") != pid:
                raise ProtocolRouteError("proposer start identity changed")
            if _server_start(supervisor) != _server_start(identity):
                raise ProtocolRouteError("proposer start identity changed")
            if identity.get("gpu_uuid") and supervisor.get("gpu_uuid") != identity["gpu_uuid"]:
                raise ProtocolRouteError("proposer GPU UUID changed")
            if identity.get("lease_path") and not supervisor.get("lease_held"):
                raise RouteError("proposer GPU lease is not held")
            for key in ("gguf_identity", "server_identity"):
                expected = identity.get(key)
                if expected is not None and supervisor.get(key) != expected:
                    raise ProtocolRouteError(f"pinned runtime changed: {key[:-9]}")

        try:
            if len(os.sched_getaffinity(0)) != self.affinity_size:
                raise RouteError("worker affinity differs from the bound set")
        except AttributeError:  # non-Linux test host
            pass
        if os.getloadavg()[0] > self.load_ceiling:
            raise RouteError("load ceiling exceeded")
        if paper_b_procs(self.proc_root):
            raise RouteError("Paper B needs the slot")
        roster = identity.get("roster_lock_path")
        if roster and not lease_held(roster):
            raise RouteError("the E2 roster lock is not held")
        if local_server:
            for key in ("gguf_path", "server_path"):
                path = identity.get(key)
                expected = identity.get(key + "_identity")
                if path and expected and not file_identity_matches(path, expected):
                    raise ProtocolRouteError(f"pinned runtime changed: {key}")
        expected_model = identity.get("expected_model")
        if expected_model is not None and expected_model != self.expected_model:
            raise ProtocolRouteError("pinned model changed")

    # -- transitions -----------------------------------------------------
    IMMEDIATE_RESOURCE_REASONS = (
        "Paper B needs the slot",
        "lease is not held",
        "roster lock is not held",
        "affinity differs",
        "load ceiling exceeded",
        "bound proposer is not running",
        "route supervisor is not ready",
        "route did not recover",
        "supervisor state publish failed",
    )

    def _attest_during_hold(self) -> str | None:
        """Re-attest resource/identity conditions on every hold poll.

        The forward probe may be down while Paper B demand, a lost lease or a
        changed proposer identity still has to revoke at once.  Returns the
        non-immediate reason for the caller to keep holding, or ``None``.
        """
        try:
            self.attest()
        except ProtocolRouteError as exc:
            self.revoke(str(exc), PROTOCOL)
            return "__revoked__"
        except RouteError as exc:
            reason = str(exc)
            if any(token in reason for token in self.IMMEDIATE_RESOURCE_REASONS):
                self.revoke(reason, RESOURCE)
                return "__revoked__"
            return reason
        return None

    def hold_and_recover(self) -> int:
        """Publish a hold, then recover under the 20-second monotonic window."""
        start = self.monotonic_ns()
        self.generation += 1
        self.emit(state=HOLD, now_ns=start, hold_started_ns=start,
                  reason="forwarded probe failed")
        successes = 0
        polls = 0
        while True:
            # Attest identity/lease/Paper B even while the forward probe fails;
            # the design requires those checks to continue during a hold.
            reason = self._attest_during_hold()
            if reason == "__revoked__":
                return 3
            remaining = self.hold_window_ns - (self.monotonic_ns() - start)
            if remaining <= 0:
                return self.revoke("route recovery exceeded 20 s", RESOURCE)
            if polls >= RECOVERY_POLLS:
                # The designed three recovery polls are spent.  Do not run a
                # fourth probe and do not revoke before the full 20 s window
                # ends, but keep attesting and refreshing the hold heartbeat so
                # Paper B demand, a lost lease or a protocol change still
                # revokes immediately inside the remaining slice.
                self.sleep(min(1.0, remaining / 1e9))
                self.emit(state=HOLD, now_ns=self.monotonic_ns(),
                          hold_started_ns=start, reason="route recovery in progress")
                continue
            polls += 1
            self.sleep(min(self.recovery_interval_s, remaining / 1e9))
            # Refresh the hold heartbeat before probing: the runner refuses a
            # receipt older than 10 s even while it is waiting out a hold.
            self.emit(state=HOLD, now_ns=self.monotonic_ns(), hold_started_ns=start,
                      reason="route recovery in progress")
            try:
                self.probe(self.base_url, self.expected_model)
                successes += 1
            except ProtocolRouteError as exc:
                return self.revoke(str(exc), PROTOCOL)
            except RouteError:
                successes = 0
                continue
            if successes < 2:
                continue
            reason = self._attest_during_hold()
            if reason == "__revoked__":
                return 3
            if reason is not None:
                successes = 0
                continue
            now = self.monotonic_ns()
            if now - start >= self.hold_window_ns:
                return self.revoke("route recovery exceeded 20 s", RESOURCE)
            self.emit(state=READY, now_ns=now)
            return 0

    def run(self, *, iterations: int | None = None) -> int:
        """Loop heartbeats until revoked or ``iterations`` healthy beats complete."""
        count = 0
        while iterations is None or count < iterations:
            try:
                self.probe(self.base_url, self.expected_model)
            except ProtocolRouteError as exc:
                return self.revoke(str(exc), PROTOCOL)
            except RouteError:
                if self.hold_and_recover() != 0:
                    return 3
                continue
            try:
                self.attest()
            except ProtocolRouteError as exc:
                return self.revoke(str(exc), PROTOCOL)
            except RouteError as exc:
                if str(exc) in RECOVERABLE_SUPERVISOR_REASONS:
                    if self.hold_and_recover() != 0:
                        return 3
                    continue
                return self.revoke(str(exc), RESOURCE)
            now = self.monotonic_ns()
            self.emit(state=READY, now_ns=now)
            count += 1
            if iterations is not None and count >= iterations:
                return 0
            self.sleep(self.interval_s)
        return 0


class HopSupervisor:
    """Restart the two owned ssh forwards and verify both loopback legs."""

    def __init__(self, *, local_cmd: list[str], remote_cmd: list[str],
                 local_probe, remote_probe, state_path: Path,
                 restart_delay_s: float = 1.0, check_interval_s: float = 2.0,
                 deadline_s: float = 20.0, settle_s: float = 2.0,
                 verify_attempts: int = 3, max_checks: int | None = None,
                 identity_probe=None, expected_identity: dict | None = None,
                 remote_publish=None,
                 monotonic=time.monotonic, sleep=time.sleep, spawn=subprocess.Popen):
        self.commands = {"local": list(local_cmd), "remote": list(remote_cmd)}
        self.probes = {"local": local_probe, "remote": remote_probe}
        self.state_path = Path(state_path)
        self.restart_delay_s = restart_delay_s
        self.check_interval_s = check_interval_s
        self.deadline_s = deadline_s
        self.settle_s = settle_s
        self.verify_attempts = verify_attempts
        self.max_checks = max_checks
        self.identity_probe = identity_probe
        self.expected_identity = dict(expected_identity or {})
        self.remote_publish = remote_publish
        self.monotonic = monotonic
        self.sleep = sleep
        self.spawn = spawn
        self.children: dict[str, object] = {}
        self.pids: dict[str, int | None] = {"local": None, "remote": None}
        self.route_ok = False
        self.publish_failed = False
        self.identity = {}
        # After a local restart the restored local listener needs a moment
        # before the live reverse hop can carry a probe again.  Do not tear
        # that hop down inside this grace; restart it only if it still fails.
        self.local_restart_grace_until = 0.0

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

    # Only these Ada-side fields are compared; the canonical admission file
    # carries many more keys (attempt_id, affinity, hashes, ...), which are not
    # outputs of the identity probe.
    IDENTITY_COMPARE = ("server_pid", "server_process_started", "gpu_uuid",
                        "lease_held", "gguf_identity", "server_identity")

    def check_identity(self) -> tuple[bool, str | None, str | None]:
        """Return ``(ok, reason, revocation_kind)``.

        A failed probe (ssh timeout, Ada unavailable) is an availability
        failure (``resource``); only a successful probe with a mismatched
        bound field is a confirmed identity change (``protocol``).
        """
        if self.identity_probe is None:
            return True, None, None
        try:
            current = self.identity_probe()
        except Exception as exc:
            self.identity = {}
            return False, f"proposer identity probe failed: {exc}", RESOURCE
        self.identity = dict(current)
        if current.get("server_state") in ("X", "Z", "T", "t"):
            return False, "bound proposer is not running", RESOURCE
        if start_ticks(current.get("server_process_started")) is None:
            return False, "bound proposer is not running", RESOURCE
        expected = self.expected_identity
        if expected.get("lease_path") and current.get("lease_held") is False:
            return False, "proposer GPU lease is not held", RESOURCE
        for key in self.IDENTITY_COMPARE:
            if key not in expected:
                continue
            want, got = expected[key], current.get(key)
            if key == "server_process_started":
                want, got = start_ticks(want), start_ticks(got)
            if got != want:
                return False, f"proposer {key} changed", PROTOCOL
        return True, None, None

    def publish(self, state: str, reason: str | None = None, *, kind: str | None = None) -> None:
        value = {
            "state": state,
            "reason": reason,
            "revocation_kind": kind,
            "checked_utc": utc(),
            "checked_unix": time.time(),
            "supervisor_pid": os.getpid(),
            "identity_ok": (self.identity_probe is None or bool(self.identity)) and state == READY,
            "server_pid": self.identity.get("server_pid"),
            "server_process_started": _server_start(self.identity),
            "gpu_uuid": self.identity.get("gpu_uuid"),
            "lease_held": self.identity.get("lease_held"),
            "gguf_identity": self.identity.get("gguf_identity"),
            "server_identity": self.identity.get("server_identity"),
            "hops": dict(self.pids),
        }
        atomic_json(self.state_path, value)
        if self.remote_publish is not None:
            try:
                self.remote_publish(value)
            except Exception as exc:
                # The worker-side watcher must never keep reading a stale
                # "ready" state while this supervisor cannot publish.
                self.route_ok = False
                atomic_json(self.state_path, {
                    **value, "state": REVOKED, "identity_ok": False,
                    "revocation_kind": kind or RESOURCE,
                    "reason": f"supervisor state publish failed: {type(exc).__name__}",
                })
                self.stop_all()
                self.publish_failed = True

    def verify_both(self) -> None:
        self.probes["local"]()
        self.probes["remote"]()

    def verify_with_retry(self, deadline_s: float | None = None) -> bool:
        attempts = max(1, self.verify_attempts)
        step = max(0.05, (deadline_s or self.settle_s) / attempts)
        finish = self.monotonic() + (deadline_s or self.settle_s)
        while True:
            try:
                self.verify_both()
                return True
            except Exception:
                if self.monotonic() + step > finish:
                    return False
                self.sleep(step)

    def leg_status(self) -> dict[str, bool]:
        """Probe each loopback leg independently.

        A dead ssh child is reported without waiting for its probe timeout.  The
        remote leg carries traffic through the local listener, so it is only
        probed when the local leg answers.
        """
        status: dict[str, bool] = {}
        for hop in ("local", "remote"):
            if hop == "remote" and not status.get("local", False):
                status[hop] = False
                continue
            if not self.alive(hop):
                status[hop] = False
                continue
            try:
                self.probes[hop]()
                status[hop] = True
            except Exception:
                status[hop] = False
        return status

    def restart_target(self, status: dict[str, bool]) -> list[str]:
        """Restart only the leg that is down, local before remote.

        A live reverse hop whose probe fails just after the local leg was
        restarted is normally waiting for the restored local listener.  Its
        probe failure is not evidence that the reverse hop is stale, and
        tearing it down makes its replacement rebind the remote listener
        against a peer that has not released it yet.  Allow a short grace,
        then restart the reverse leg only if it is still failing (or its
        child has exited).
        """
        if not status.get("local", False):
            return ["local"]
        if not status.get("remote", False):
            if self.alive("remote") and self.monotonic() < self.local_restart_grace_until:
                return []
            return ["remote"]
        return []

    def run(self) -> int:
        for hop in ("local", "remote"):
            self.start(hop)
        ok, reason, kind = self.check_identity()
        if not ok:
            self.publish(REVOKED, reason, kind=kind)
            self.stop_all()
            return 3
        # Listener setup is bounded by the same 20 s recovery window, not by
        # the short settle interval used after a restart.
        if not self.verify_with_retry(deadline_s=self.deadline_s):
            self.publish(REVOKED, "initial route verification failed", kind=RESOURCE)
            self.stop_all()
            return 3
        if self.publish_failed:
            return 3
        self.route_ok = True
        self.publish(READY)
        if self.publish_failed:
            return 3
        failure_started: float | None = None
        checks = 0
        while self.max_checks is None or checks < self.max_checks:
            checks += 1
            ok, reason, kind = self.check_identity()
            if not ok:
                self.publish(REVOKED, reason, kind=kind)
                self.stop_all()
                return 3
            now = self.monotonic()
            if failure_started is not None and now - failure_started >= self.deadline_s:
                # The deadline is absolute from the first detected failure; a
                # late healthy sample cannot re-open the route.
                self.publish(REVOKED, "route did not recover within 20 s", kind=RESOURCE)
                self.stop_all()
                return 3
            status = self.leg_status()
            now = self.monotonic()
            if failure_started is not None and now - failure_started >= self.deadline_s:
                # Probe time counts against the 20 s deadline too; a slow
                # successful leg_status() must not publish a late ready.
                self.publish(REVOKED, "route did not recover within 20 s", kind=RESOURCE)
                self.stop_all()
                return 3
            if all(status.values()):
                if not self.route_ok:
                    self.route_ok = True
                    failure_started = None
                self.publish(READY)
                if self.publish_failed:
                    return 3
            else:
                if failure_started is None:
                    failure_started = now
                # Restart only the failing leg.  Restarting both whenever the
                # route is merely not-yet-ready tears down a healthy hop and
                # makes the reverse listener rebind against a stale peer.
                restart = self.restart_target(status)
                self.publish("restarting", "route verification failed", kind=RESOURCE)
                if self.publish_failed:
                    return 3
                self.sleep(self.restart_delay_s)
                for hop in restart:
                    self.stop(hop)
                    self.start(hop)
                remaining = self.deadline_s - (self.monotonic() - failure_started)
                window = max(0.1, min(8.0, remaining))
                if "local" in restart:
                    # The next restart decision comes only after this
                    # verification slice, one settle/check interval and the
                    # leg probes.  A live reverse hop that still fails
                    # throughout that slice is waiting for the restored local
                    # listener, not stale: keep it through the whole slice.
                    # Leave the rest of the window for the rebind (or for the
                    # deadline to revoke a persistent loss).  A reverse child
                    # that has exited is restarted immediately.
                    grace = window + self.settle_s + self.check_interval_s
                    grace = min(grace, max(0.0, remaining - max(1.0, self.check_interval_s)))
                    self.local_restart_grace_until = self.monotonic() + grace
                if self.verify_with_retry(deadline_s=window):
                    if (failure_started is not None
                            and self.monotonic() - failure_started >= self.deadline_s):
                        # The verification slice reached the deadline before it
                        # succeeded; do not publish a late ready.
                        self.publish(REVOKED, "route did not recover within 20 s",
                                     kind=RESOURCE)
                        self.stop_all()
                        return 3
                    self.route_ok = True
                    failure_started = None
                    self.publish(READY)
                    if self.publish_failed:
                        return 3
                else:
                    self.route_ok = False
            self.sleep(self.check_interval_s)
        if not self.route_ok:
            self.publish(REVOKED, "route verification did not recover", kind=RESOURCE)
            self.stop_all()
            return 3
        self.stop_all()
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
