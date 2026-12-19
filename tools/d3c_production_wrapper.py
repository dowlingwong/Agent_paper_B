#!/usr/bin/env python3
"""D.3c production launch wrapper (TASL-2 side).

Starts the bound production driver, starts the reviewed wrapper-tied heartbeat
sender, verifies the identity of the wrapper and driver PIDs, traps EXIT/INT/
TERM/HUP to request an authenticated POST /release from the TASL-7 watchdog,
and preserves the driver's exit code.

On the first failed heartbeat it writes a freeze marker beside the attempt
root so the production driver starts no new campaign, logs and alerts, and
waits; the marker is cleared when the sender reports HEARTBEAT_OK again.  The
driver terminates with SIGTERM (sealing a structured STOP through its signal
handler) when the sender exits after --max-failures failures, when the
wrapper/driver process identity changes, or when the freeze marker cannot be
written or cleared: an unwritable marker means the driver cannot see the
freeze, and an uncleared marker leaves dispatch frozen indefinitely.  A sticky
force-stop reason is retained even if a later marker clear succeeds, so an
uncertain freeze can never silently resume dispatch.  A SIGKILL to this
wrapper cannot be trapped; the sender stops beating when the wrapper PID
disappears, so the watchdog's heartbeat timeout releases the proposer within
its bounded window.

The token is read from a private mode-0600 file, injected into the driver's
environment under --token-env, and never printed or logged.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import stat
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from r1.c3 import d3c_budget as _B
from r1.c3.d3c_budget import HOST_HARD_LIMIT_S, host_hard_limit_argv

from r1.c3 import d3c_scope as scope
DEFAULT_TOKEN_ENV = "D3C_WATCHDOG_TOKEN"
MAX_HEARTBEAT_INTERVAL_S = 5.0
MAX_HEARTBEAT_TIMEOUT_S = 5.0
DEFAULT_FREEZE_GRACE_S = 5.0
RELEASE_TIMEOUT_S = 55.0


def utc_text() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def runtime_path_from_driver_args(driver_args: list[str]) -> Path | None:
    """Locate the runtime JSON passed to the production driver, if present."""
    for index, token in enumerate(driver_args):
        if token == "--runtime" and index + 1 < len(driver_args):
            return Path(driver_args[index + 1])
        if token.startswith("--runtime=") and len(token) > len("--runtime="):
            return Path(token.split("=", 1)[1])
    return None


def derive_freeze_marker(driver_args: list[str]) -> Path | None:
    """The driver's attempt root carries a sibling heartbeat-freeze marker."""
    for index, token in enumerate(driver_args):
        if token == "--out-root" and index + 1 < len(driver_args):
            out = Path(driver_args[index + 1]).resolve()
            return out.with_name(out.name + ".heartbeat-freeze.json")
    return None


def close_inherited_fds() -> list[int]:
    """Close inherited descriptors above stderr so the wrapper holds only stdio."""
    keep = {0, 1, 2}
    named: list[int] | None = None
    for virtual_dir in ("/proc/self/fd", "/dev/fd"):
        try:
            named = [int(name) for name in os.listdir(virtual_dir) if name.isdigit()]
            break
        except OSError:
            continue
    if named is None:
        try:
            import resource
            limit = int(resource.getrlimit(resource.RLIMIT_NOFILE)[0])
        except Exception:
            limit = 1024
        named = list(range(3, min(limit, 65536)))
    closed: list[int] = []
    for fd in sorted(set(named)):
        if fd in keep:
            continue
        try:
            os.close(fd)
        except OSError:
            continue
        closed.append(fd)
    return closed


def process_identity(pid: int) -> str | None:
    """A PID-reuse-resistant identity token shared with the heartbeat sender."""
    if not isinstance(pid, int) or pid <= 0:
        return None
    try:
        fields = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()
        if len(fields) > 19 and fields[0] != "Z":
            return f"proc:{fields[19]}"
    except (OSError, IndexError):
        pass
    try:
        import psutil  # optional; present on the desk venv, absent on some hosts
        created = psutil.Process(pid).create_time()
        return f"psutil:{created:.6f}"
    except Exception:
        pass
    try:
        output = subprocess.check_output(["ps", "-o", "lstart=", "-p", str(pid)],
                                         text=True, stderr=subprocess.DEVNULL, timeout=2.0).strip()
        if output:
            return f"ps:{output}"
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def read_token(path: Path) -> str:
    try:
        mode = stat.S_IMODE(path.stat().st_mode)
    except OSError as exc:
        raise ValueError(f"release token file is unreadable: {exc}") from exc
    if mode & 0o077:
        raise ValueError(f"release token file must be mode 0600, got {mode:04o}")
    token = path.read_text(encoding="utf-8").strip()
    if not token:
        raise ValueError("release token file is empty")
    return token


class Wrapper:
    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.token_file = Path(args.token_file)
        self.log_path = Path(args.log_path) if args.log_path else None
        self.token = ""
        self.driver: subprocess.Popen | None = None
        self.sender: subprocess.Popen | None = None
        self.stop_requested: int | None = None
        self.freeze_reason: str | None = None
        self.first_heartbeat_failure = threading.Event()
        self.freeze_marker: Path | None = (
            Path(args.freeze_marker) if getattr(args, "freeze_marker", None)
            else derive_freeze_marker(getattr(args, "driver_args", [])))
        self.freeze_active = False
        self.freeze_lock = threading.Lock()
        self.force_stop_reason: str | None = None
        self.sender_lines: list[str] = []
        self.sender_reader: threading.Thread | None = None
        self.released_ok: bool | None = None
        self.wrapper_identity: str | None = None
        self.driver_identity: str | None = None
        self.last_identity_check = 0.0
        self.token_env = args.token_env
        self.events: list[str] = []
        self.scope_unit = f"pbc-d3c-{os.urandom(16).hex()}.scope"
        self.host_hard_limit: dict[str, object] | None = None

    def _declared_host_hard_limit(self) -> dict[str, object]:
        path = runtime_path_from_driver_args(list(getattr(self.args, "driver_args", []) or []))
        if path is None:
            implementation = _B.default_host_hard_limit_implementation()
            return {"implementation": implementation, "seconds_per_host": HOST_HARD_LIMIT_S}
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"cannot read runtime file for host_hard_limit: {exc}") from exc
        if not isinstance(payload, Mapping):
            raise ValueError("runtime JSON must contain an object with host_hard_limit")
        return _B.validate_host_hard_limit_config(payload.get("host_hard_limit"))

    def log(self, event: str, **fields: object) -> None:
        now = utc_text()
        parts = [f"{now} D3C_PRODUCTION_WRAPPER_{event}"]
        for key, value in fields.items():
            text = str(value).replace("\n", " ")[:500]
            parts.append(f"{key}={text}")
        line = " ".join(parts)
        self.events.append(event)
        print(line, file=sys.stderr, flush=True)
        if self.log_path is not None:
            try:
                self.log_path.parent.mkdir(parents=True, exist_ok=True)
                with self.log_path.open("a", encoding="utf-8") as handle:
                    handle.write(line + "\n")
                    handle.flush()
                    os.fsync(handle.fileno())
            except OSError:
                pass

    def _write_freeze_marker(self, reason: str) -> bool:
        marker = self.freeze_marker
        if marker is None:
            self.log("ALERT", reason="freeze_marker_unavailable")
            return False
        payload = {
            "schema": "d3c_heartbeat_freeze/v1", "reason": reason,
            "wrapper_pid": os.getpid(),
            "driver_pid": self.driver.pid if self.driver is not None else None,
            "written_utc": utc_text(),
        }
        text = json.dumps(payload, indent=1, sort_keys=True) + "\n"
        try:
            marker.parent.mkdir(parents=True, exist_ok=True)
            tmp = marker.with_name(marker.name + f".tmp-{os.getpid()}")
            tmp.write_text(text, encoding="utf-8")
            os.replace(tmp, marker)
            return True
        except OSError as exc:
            self.log("ALERT", reason="freeze_marker_replace_failed", detail=type(exc).__name__)
            try:
                marker.with_name(marker.name + f".tmp-{os.getpid()}").unlink(missing_ok=True)
            except OSError:
                pass
        try:
            with marker.open("w", encoding="utf-8") as handle:
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
            self.log("ALERT", reason="freeze_marker_fallback_written")
            return True
        except OSError as exc:
            self.log("ALERT", reason="freeze_marker_write_failed", detail=type(exc).__name__)
            return False

    def _clear_freeze_marker(self) -> bool:
        marker = self.freeze_marker
        if marker is None:
            return False
        try:
            marker.unlink(missing_ok=True)
            return True
        except OSError as exc:
            self.log("ALERT", reason="freeze_marker_clear_failed", detail=type(exc).__name__)
            return False

    def _activate_freeze(self, line: str) -> None:
        with self.freeze_lock:
            if not self.freeze_active:
                self.freeze_active = True
                if not self._write_freeze_marker("heartbeat_failure"):
                    self.force_stop_reason = "freeze_marker_write_failed"
                else:
                    self.log("ALERT", reason="freeze_new_dispatch", cause="heartbeat_failure")
            if not self.first_heartbeat_failure.is_set():
                self.first_heartbeat_failure.set()
                self.log("ALERT", reason="first_heartbeat_failure",
                         detail=line.replace(" ", "_")[:300])
            else:
                self.log("ALERT", reason="heartbeat_failure",
                         detail=line.replace(" ", "_")[:300])

    def _clear_freeze(self, line: str) -> None:
        with self.freeze_lock:
            if self.freeze_active:
                if not self._clear_freeze_marker():
                    self.force_stop_reason = "freeze_marker_clear_failed"
                    self.log("ALERT", reason="freeze_new_dispatch",
                             cause="freeze_marker_clear_failed")
                    return
                self.freeze_active = False
                self.log("RESUME", reason="heartbeat_ok", detail=line.replace(" ", "_")[:300])

    def _read_sender(self) -> None:
        assert self.sender is not None and self.sender.stderr is not None
        try:
            for raw in self.sender.stderr:
                line = raw.strip()
                if not line:
                    continue
                self.sender_lines.append(line)
                print(f"D3C_HEARTBEAT_SENDER {line}", file=sys.stderr, flush=True)
                if "HEARTBEAT_FAILED" in line:
                    self._activate_freeze(line)
                elif "HEARTBEAT_OK" in line:
                    self._clear_freeze(line)
                elif "HEARTBEAT_FATAL" in line or "HEARTBEAT_STOPPED" in line:
                    self.log("ALERT", reason="heartbeat_sender_stopped",
                             detail=line.replace(" ", "_")[:300])
        except (OSError, ValueError):
            return

    def _request_release(self, reason: str) -> bool:
        url = self.args.watchdog_url.rstrip("/") + "/release"
        body = json.dumps({"trigger": "wrapper_release", "reason": reason}).encode("utf-8")
        request = urllib.request.Request(
            url, data=body, method="POST",
            headers={"Content-Type": "application/json",
                     "X-D3C-Release-Token": self.token})
        try:
            with urllib.request.urlopen(request, timeout=RELEASE_TIMEOUT_S) as response:
                raw = response.read().decode("utf-8", errors="replace")
                try:
                    payload = json.loads(raw)
                except json.JSONDecodeError:
                    payload = {"status": "unparsed"}
                if not isinstance(payload, Mapping):
                    self.log("ALERT", reason="release_not_released",
                             status="malformed_body", http=response.status)
                    return False
                status = payload.get("status")
                lease_free = payload.get("lease_lock_free")
                remaining = payload.get("remaining_pids")
                errors = payload.get("errors")
                if response.status == 200 and status == "RELEASED" and \
                        lease_free is True and remaining == [] and errors == []:
                    self.log("RELEASE", status="RELEASED", reason=reason,
                             trigger=payload.get("trigger"))
                    return True
                self.log("ALERT", reason="release_not_released", status=status,
                         http=response.status, lease_lock_free=lease_free,
                         remaining_pids=remaining, errors=errors)
                return False
        except urllib.error.HTTPError as exc:
            body_text = ""
            try:
                body_text = exc.read().decode("utf-8", errors="replace")[:200]
            except Exception:
                pass
            self.log("ALERT", reason="release_failed", http=exc.code,
                     detail=body_text.replace(" ", "_"))
            return False
        except (OSError, urllib.error.URLError, ValueError) as exc:
            self.log("ALERT", reason="release_failed", detail=type(exc).__name__)
            return False

    def _terminate(self, proc: subprocess.Popen | None, *, grace: float, label: str) -> None:
        if proc is None or proc.poll() is not None:
            return
        if proc is not self.driver:
            raise RuntimeError("unregistered driver")
        if not scope.stop_scope(self.scope_unit):
            raise RuntimeError("hold: missing stop identity")
        proc.wait(timeout=grace + scope.GRACE)

    def _check_identity(self) -> bool:
        if self.driver is None:
            return True
        wrapper_now = process_identity(os.getpid())
        driver_now = process_identity(self.driver.pid)
        if self.wrapper_identity is None or self.driver_identity is None or wrapper_now is None:
            self.log("ALERT", reason="identity_unavailable")
            return False
        if wrapper_now != self.wrapper_identity:
            self.log("ALERT", reason="wrapper_identity_changed")
            return False
        if self.driver.poll() is None and driver_now is None:
            self.log("ALERT", reason="driver_identity_unavailable", pid=self.driver.pid)
            return False
        if self.driver.poll() is None and driver_now != self.driver_identity:
            self.log("ALERT", reason="driver_identity_changed",
                     pid=self.driver.pid)
            return False
        return True

    def _watch_driver(self) -> None:
        assert self.driver is not None
        while self.driver.poll() is None:
            if self.stop_requested is not None:
                try:
                    if not scope.stop_scope(self.scope_unit):
                        raise RuntimeError("hold: missing stop identity")
                except OSError:
                    pass
                break
            if self.force_stop_reason is not None and self.freeze_reason is None:
                self.freeze_reason = self.force_stop_reason
                self.log("ALERT", reason="freeze_new_dispatch",
                         cause=self.force_stop_reason)
                self._terminate(self.driver, grace=self.args.freeze_grace_s, label="driver")
                break
            if self.sender is not None and self.sender.poll() is not None and self.driver.poll() is None:
                self.freeze_reason = "heartbeat_sender_exit"
                self.log("ALERT", reason="freeze_new_dispatch",
                         cause="heartbeat_sender_exit", sender_rc=self.sender.returncode)
                self._terminate(self.driver, grace=self.args.freeze_grace_s, label="driver")
                break
            now = time.monotonic()
            if now - self.last_identity_check >= 0.5:
                self.last_identity_check = now
                if not self._check_identity():
                    self.freeze_reason = "process_identity_changed"
                    self.log("ALERT", reason="freeze_new_dispatch",
                             cause="process_identity_changed")
                    self._terminate(self.driver, grace=self.args.freeze_grace_s, label="driver")
                    break
            time.sleep(0.05)
        if self.driver.poll() is None:
            try:
                self.driver.wait(timeout=self.args.freeze_grace_s)
            except subprocess.TimeoutExpired:
                self._terminate(self.driver, grace=self.args.freeze_grace_s, label="driver")

    def run(self) -> int:
        close_inherited_fds()
        try:
            self.token = read_token(self.token_file)
        except ValueError as exc:
            self.log("ERROR", reason="token", detail=str(exc).replace(" ", "_"))
            return 2
        try:
            self.host_hard_limit = self._declared_host_hard_limit()
        except ValueError as exc:
            self.log("ERROR", reason="host_hard_limit", detail=str(exc).replace(" ", "_"))
            return 2
        implementation = str(self.host_hard_limit["implementation"])
        limit_seconds = float(self.host_hard_limit["seconds_per_host"])
        env = dict(os.environ)
        try:
            self.scope_unit = getattr(self.args, "scope_unit", None)
            if not self.scope_unit or not scope.UNIT.fullmatch(self.scope_unit):
                raise RuntimeError("unbound scope")
            identity = dict(PBC_D3C_RUN_DIR=getattr(self.args, "run_dir", None),
                            PBC_RUN_KEY=getattr(self.args, "run_key", None),
                            PBC_ATTEMPT_ID=getattr(self.args, "attempt_id", None),
                            CUDA_VISIBLE_DEVICES=getattr(self.args, "gpu_uuid", None))
            if self.token_env in identity or any(env.get(k, v) != v for k, v in identity.items()):
                raise RuntimeError("conflicting scope identity")
            env.update(identity)
            path = runtime_path_from_driver_args(self.args.driver_args)
            if path is None:
                raise RuntimeError("missing runtime layout")
            layout = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(layout, dict) or not isinstance(layout.get("driver_cgroup_scope"), str):
                raise RuntimeError("invalid scope layout")
            driver = Path(layout["driver_cgroup_scope"])
            if (not driver.is_absolute() or driver.name != "driver"
                    or driver.parent.name != self.scope_unit or ".." in driver.parts
                    or layout.get("worker_cgroup_parent") != str(driver.parent / "workers")):
                raise RuntimeError("wrong job subtree")
            scope.bind_launch(self.scope_unit, env)
        except (RuntimeError, ValueError, OSError):
            self.log("ERROR", reason="invalid_scope_identity")
            return 2
        env["D3C_WRAPPER_PID"] = str(os.getpid())
        env[self.token_env] = self.token
        driver_argv = host_hard_limit_argv(
            [self.args.driver_python, self.args.driver_script, *self.args.driver_args],
            implementation=implementation, unit=self.scope_unit)
        self.log("START", scope_unit=self.scope_unit, wrapper_pid=os.getpid(), driver_python=self.args.driver_python,
                 driver_script=self.args.driver_script,
                 watchdog_url=self.args.watchdog_url,
                 interval_s=self.args.heartbeat_interval,
                 timeout_s=self.args.heartbeat_timeout,
                 max_failures=self.args.max_failures,
                 host_hard_limit_implementation=implementation,
                 host_hard_limit_s=limit_seconds)

        def on_signal(signum, _frame):
            self.stop_requested = signum
            self.log("SIGNAL", signal=signum)

        for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(signum, on_signal)

        self.wrapper_identity = process_identity(os.getpid())
        if self.wrapper_identity is None:
            self.log("ERROR", reason="wrapper_identity_unavailable")
            return 2
        try:
            self.driver = subprocess.Popen(driver_argv, env=env)
        except OSError as exc:
            self.log("ERROR", reason="driver_spawn", detail=type(exc).__name__)
            return 2
        self.driver_identity = process_identity(self.driver.pid)
        if self.driver_identity is None:
            self.log("ERROR", reason="driver_identity_unavailable", pid=self.driver.pid)
            self._terminate(self.driver, grace=self.args.freeze_grace_s, label="driver")
            self.released_ok = self._request_release("identity_unavailable")
            return 2
        sender_argv = [
            sys.executable, self.args.heartbeat_sender,
            "--url", self.args.watchdog_url,
            "--token-file", str(self.token_file),
            "--wrapper-pid", str(os.getpid()),
            "--driver-pid", str(self.driver.pid),
            "--wrapper-identity", self.wrapper_identity,
            "--driver-identity", self.driver_identity,
            "--interval", str(self.args.heartbeat_interval),
            "--timeout", str(self.args.heartbeat_timeout),
            "--max-failures", str(self.args.max_failures),
        ]
        self.sender = subprocess.Popen(
            sender_argv, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        sender_identity = (scope.OwnedChild(self.sender, self.scope_unit, "sender")
                           if self.sender.poll() is None else None)
        self.sender_reader = threading.Thread(target=self._read_sender, daemon=True)
        self.sender_reader.start()
        self.log("STARTED", wrapper_pid=os.getpid(), driver_pid=self.driver.pid,
                 sender_pid=self.sender.pid)

        try:
            self._watch_driver()
        finally:
            if self.sender is not None and self.sender.poll() is None:
                try:
                    sender_identity.send(signal.SIGTERM)
                    self.sender.wait(timeout=2.0)
                except (OSError, subprocess.TimeoutExpired):
                    try:
                        sender_identity.send(signal.SIGKILL)
                    except OSError:
                        pass
            driver_rc = self.driver.returncode if self.driver is not None else None
            reason = self.freeze_reason or (
                f"signal_{self.stop_requested}" if self.stop_requested is not None
                else "driver_exit")
            self.released_ok = self._request_release(reason)
        return self._exit_code(driver_rc)

    def _exit_code(self, driver_rc: int | None) -> int:
        if driver_rc is None:
            code = 128 + (self.stop_requested or signal.SIGTERM)
        elif driver_rc < 0:
            code = 128 + (-driver_rc)
        else:
            code = driver_rc
        if code != 0:
            return code
        return 0 if self.released_ok else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("run-dir", "run-key", "attempt-id", "gpu-uuid", "scope-unit"):
        parser.add_argument("--" + field)
    parser.add_argument("--driver-python", required=True)
    parser.add_argument("--driver-script", required=True)
    parser.add_argument("--watchdog-url", required=True)
    parser.add_argument("--token-file", required=True)
    parser.add_argument("--heartbeat-sender", required=True)
    parser.add_argument("--token-env", default=DEFAULT_TOKEN_ENV)
    parser.add_argument("--heartbeat-interval", type=float, default=5.0)
    parser.add_argument("--heartbeat-timeout", type=float, default=5.0)
    parser.add_argument("--max-failures", type=int, default=3)
    parser.add_argument("--freeze-grace-s", type=float, default=DEFAULT_FREEZE_GRACE_S)
    parser.add_argument("--log-path")
    parser.add_argument("--freeze-marker")
    parser.add_argument("driver_args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if not 0 < args.heartbeat_interval <= MAX_HEARTBEAT_INTERVAL_S:
        parser.error(f"--heartbeat-interval must be in (0, {MAX_HEARTBEAT_INTERVAL_S:g}]")
    if not 0 < args.heartbeat_timeout <= MAX_HEARTBEAT_TIMEOUT_S:
        parser.error(f"--heartbeat-timeout must be in (0, {MAX_HEARTBEAT_TIMEOUT_S:g}]")
    if args.max_failures <= 0:
        parser.error("--max-failures must be positive")
    if args.freeze_grace_s <= 0:
        parser.error("--freeze-grace-s must be positive")
    if not args.token_env or not args.token_env[0].isalpha() or \
            any(not (char.isalnum() or char == "_") for char in args.token_env):
        parser.error("--token-env must be an environment variable name")
    if args.driver_args and args.driver_args[0] == "--":
        args.driver_args = args.driver_args[1:]
    return Wrapper(args).run()


if __name__ == "__main__":
    raise SystemExit(main())
