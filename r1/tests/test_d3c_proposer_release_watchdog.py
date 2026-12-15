"""Desk-only tests for the D.3c proposer auto-release watchdog.

No GPU, lease acquisition, proposer model or host access is used.  The tests
start the watchdog module as a local subprocess on 127.0.0.1 against dummy
adapter/server processes and a temporary lease file.
"""
from __future__ import annotations

import fcntl
import importlib.util
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
WATCHDOG = ROOT / "tools/d3c_proposer_release_watchdog.py"
HEARTBEAT = ROOT / "tools/d3c_proposer_heartbeat.py"
TOKEN = "test-release-token-" + "a" * 24
REAPER_SCRIPT = """import os, signal, subprocess, sys
pidfile, argv = sys.argv[1], sys.argv[2:]
child = subprocess.Popen(argv)
with open(pidfile, "w", encoding="utf-8") as handle:
    handle.write(str(child.pid) + "\\n")
def forward(_signum, _frame):
    try:
        child.terminate()
    except OSError:
        pass
for _sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
    signal.signal(_sig, forward)
rc = child.wait()
raise SystemExit(128 + (-rc) if rc < 0 else rc)
"""

_spec = importlib.util.spec_from_file_location("d3c_proposer_release_watchdog", WATCHDOG)
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _request(port: int, method: str, path: str, token: str | None = None):
    data = b"{}" if method == "POST" else None
    headers = {"Content-Type": "application/json"}
    if token is not None:
        headers["X-D3C-Release-Token"] = token
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data,
                                 method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            return response.status, json.loads(response.read().decode())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode())


def _wait_http(port: int, timeout_s: float = 10.0) -> dict:
    deadline = time.monotonic() + timeout_s
    last_error = None
    while time.monotonic() < deadline:
        try:
            code, payload = _request(port, "GET", "/health")
            if code == 200:
                return payload
        except (OSError, urllib.error.URLError, json.JSONDecodeError) as exc:
            last_error = exc
        time.sleep(0.05)
    raise AssertionError(f"watchdog health did not become ready: {last_error}")


class Watchdog:
    def __init__(self, tmp_path: Path, *, heartbeat_timeout_s: float = W.DEFAULT_HEARTBEAT_TIMEOUT_S,
                 lease_ended: bool = True, pass_fds: tuple[int, ...] = ()):
        self.tmp_path = Path(tmp_path)
        self.dir = self.tmp_path / "proposer"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.lease = self.tmp_path / "gpu0.lock"
        self.lease.touch()
        self.token_file = self.tmp_path / "release-token.txt"
        self.token_file.write_text(TOKEN + "\n", encoding="utf-8")
        self.port = _free_port()
        self.heartbeat_timeout_s = heartbeat_timeout_s
        self.lease_ended = lease_ended
        self.pass_fds = pass_fds
        self.adapter = None
        self.server = None
        self.proc = None

    def _spawn_reaped(self, marker: str, pidfile: Path) -> subprocess.Popen:
        process = subprocess.Popen(
            [sys.executable, "-c", REAPER_SCRIPT, str(pidfile),
             sys.executable, "-c", "import time; time.sleep(300)", marker],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            if pidfile.is_file() and pidfile.read_text(encoding="utf-8").strip():
                break
            time.sleep(0.02)
        return process

    def start(self) -> "Watchdog":
        self.adapter = self._spawn_reaped("d3c_health_adapter.py", self.dir / "adapter.pid")
        self.server = self._spawn_reaped("llama-server", self.dir / "server.pid")
        server_pid = int((self.dir / "server.pid").read_text(encoding="utf-8").strip())
        lease = {
            "schema": "d3c_gpu_lease/v1", "host": "TASL-7",
            "gpu_uuid": "GPU-22222222-2222-2222-2222-222222222222",
            "lease_path": str(self.lease), "pid": os.getpid(),
            "proposer_pid": server_pid,
            "started_utc": "2026-12-15T00:00:00Z",
            "ended_utc": "2026-12-15T00:00:10Z" if self.lease_ended else None,
            "held_seconds": 10.0 if self.lease_ended else None,
        }
        (self.dir / "gpu-lease.json").write_text(
            json.dumps(lease, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        cmd = [
            sys.executable, str(WATCHDOG),
            "--proposer-dir", str(self.dir),
            "--lease", str(self.lease),
            "--bind", "127.0.0.1",
            "--port", str(self.port),
            "--token-file", str(self.token_file),
            "--heartbeat-timeout-s", str(self.heartbeat_timeout_s),
        ]
        if sys.platform == "darwin":
            # The watchdog reads Linux /proc/<pid>/cmdline for its marker check.
            # macOS has no /proc; the test-only empty markers keep the release
            # path testable on the desk while Linux still enforces both markers.
            cmd += ["--adapter-marker", "", "--server-marker", ""]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL,
                                     pass_fds=self.pass_fds)
        _wait_http(self.port)
        return self

    def close(self) -> None:
        for proc in (self.proc, self.adapter, self.server):
            if proc is not None and proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=3)

    def wait_record(self, timeout_s: float = 20.0) -> dict:
        path = self.dir / "release-record.json"
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if path.exists():
                return json.loads(path.read_text(encoding="utf-8"))
            if self.proc.poll() is not None and path.exists():
                return json.loads(path.read_text(encoding="utf-8"))
            time.sleep(0.05)
        raise AssertionError("release-record.json was not written in time")


@pytest.fixture
def world(tmp_path):
    items: list[Watchdog] = []

    def make(**kwargs):
        item = Watchdog(tmp_path / f"w{len(items)}", **kwargs).start()
        items.append(item)
        return item

    yield make
    for item in items:
        item.close()


def _reap(proc: subprocess.Popen) -> int:
    try:
        return proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        return proc.wait(timeout=5)


def test_default_heartbeat_timeout_is_bounded():
    assert W.DEFAULT_HEARTBEAT_TIMEOUT_S == 20.0
    assert W.MAX_HEARTBEAT_TIMEOUT_S == 20.0
    assert W.HANDLER_TIMEOUT_S <= 20.0
    with pytest.raises(ValueError):
        W.HeartbeatState(0)


def test_health_heartbeat_and_release_require_token(world):
    w = world()
    code, health = _request(w.port, "GET", "/health")
    assert code == 200 and health["status"] == "ok"
    assert health["released"] is False
    assert health["heartbeat"]["armed"] is False
    code, payload = _request(w.port, "POST", "/heartbeat", token="wrong")
    assert code == 403 and payload["status"] == "forbidden"
    code, payload = _request(w.port, "POST", "/release", token="wrong")
    assert code == 403 and payload["status"] == "forbidden"
    req = urllib.request.Request(f"http://127.0.0.1:{w.port}/heartbeat", data=b"{}",
                                 method="POST", headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=5)
        raise AssertionError("missing token was accepted")
    except urllib.error.HTTPError as exc:
        assert exc.code == 403
    code, payload = _request(w.port, "GET", "/not-a-route")
    assert code == 404 and payload["status"] == "not_found"
    assert not (w.dir / "release-record.json").exists()
    code, payload = _request(w.port, "POST", "/heartbeat", token=TOKEN)
    assert code == 200 and payload["status"] == "ok"
    assert payload["heartbeat"]["armed"] is True
    assert payload["heartbeat"]["count"] == 1


def test_release_with_inherited_lease_fd_closes_it_and_succeeds(tmp_path):
    # Reproduce the launch-08 defect: the parent holds the gpu0.lock flock on
    # a descriptor that the watchdog inherits.  After the parent closes its
    # copy, the lease is free only if the watchdog closed the inherited fd.
    lease_file = tmp_path / "gpu0.lock"
    lease_file.touch()
    lock_fd = os.open(lease_file, os.O_RDWR)
    fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    w = Watchdog(tmp_path, lease_ended=True, pass_fds=(lock_fd,)).start()
    try:
        os.close(lock_fd)
        code, payload = _request(w.port, "POST", "/release", token=TOKEN)
        assert code == 200 and payload["status"] == "RELEASED"
        assert payload["lease_lock_free"] is True
        assert payload["errors"] == []
        record = json.loads((w.dir / "release-record.json").read_text(encoding="utf-8"))
        assert record["trigger"] == "http_release"
        assert record["lease_lock_free"] is True
        assert record["status"] == "RELEASED"
        assert set(record["targets"]) == {"adapter", "server"}
        assert _reap(w.adapter) != 0
        assert _reap(w.server) != 0
        assert w.proc.wait(timeout=5) == 0
    finally:
        try:
            os.close(lock_fd)
        except OSError:
            pass
        w.close()


def test_heartbeat_silence_releases_without_http_release_and_writes_fallback_lease(world):
    w = world(heartbeat_timeout_s=1.0, lease_ended=False)
    # Before any heartbeat the watchdog is staged and must not release.
    time.sleep(1.4)
    code, health = _request(w.port, "GET", "/health")
    assert code == 200 and health["released"] is False
    assert health["heartbeat"]["armed"] is False
    assert w.adapter.poll() is None and w.server.poll() is None
    code, payload = _request(w.port, "POST", "/heartbeat", token=TOKEN)
    assert code == 200 and payload["heartbeat"]["armed"] is True
    started = time.monotonic()
    record = w.wait_record(timeout_s=20.0)
    elapsed = time.monotonic() - started
    assert elapsed < 60.0
    assert record["status"] == "RELEASED"
    assert record["trigger"] == "heartbeat_timeout"
    assert record["lease_fallback_written"] is True
    assert record["lease_lock_free"] is True
    assert record["errors"] == []
    assert record["heartbeat"]["armed"] is True
    assert record["heartbeat"]["count"] == 1
    assert record["heartbeat"]["silence_s"] >= 1.0
    assert record["lease"]["ended_utc"]
    assert _reap(w.adapter) != 0
    assert _reap(w.server) != 0
    assert w.proc.wait(timeout=5) == 0


def test_heartbeats_keep_proposer_alive_until_they_stop(world):
    w = world(heartbeat_timeout_s=1.0, lease_ended=True)
    code, _ = _request(w.port, "POST", "/heartbeat", token=TOKEN)
    assert code == 200
    for _ in range(4):
        time.sleep(0.35)
        code, payload = _request(w.port, "POST", "/heartbeat", token=TOKEN)
        assert code == 200 and payload["heartbeat"]["armed"] is True
    assert w.adapter.poll() is None and w.server.poll() is None
    code, health = _request(w.port, "GET", "/health")
    assert code == 200 and health["released"] is False
    assert health["heartbeat"]["count"] == 5
    last = time.monotonic()
    record = w.wait_record(timeout_s=10.0)
    elapsed = time.monotonic() - last
    assert elapsed >= 0.7
    assert record["status"] == "RELEASED"
    assert record["trigger"] == "heartbeat_timeout"
    assert record["heartbeat"]["count"] == 5
    assert record["lease_fallback_written"] is False
    assert record["lease_lock_free"] is True
    assert _reap(w.adapter) != 0
    assert _reap(w.server) != 0
    assert w.proc.wait(timeout=5) == 0


def test_heartbeat_timeout_cli_is_validated(tmp_path):
    cmd = [
        sys.executable, str(WATCHDOG),
        "--proposer-dir", str(tmp_path), "--lease", str(tmp_path / "gpu0.lock"),
        "--bind", "127.0.0.1", "--port", str(_free_port()),
        "--token-file", str(tmp_path / "token"), "--heartbeat-timeout-s", "20.5",
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, timeout=10)
    assert result.returncode == 2
    assert "heartbeat-timeout-s" in result.stderr


def test_stalled_client_does_not_block_health_or_release(world):
    w = world(heartbeat_timeout_s=2.0, lease_ended=True)
    stalled = socket.create_connection(("127.0.0.1", w.port), timeout=5)
    try:
        stalled.sendall(b"GET /health HTTP/1.1\r\nHost: 127.0.0.1\r\n")
        time.sleep(0.2)
        code, health = _request(w.port, "GET", "/health")
        assert code == 200 and health["released"] is False
        code, payload = _request(w.port, "POST", "/heartbeat", token=TOKEN)
        assert code == 200 and payload["heartbeat"]["armed"] is True
        code, payload = _request(w.port, "POST", "/release", token=TOKEN)
        assert code == 200 and payload["status"] == "RELEASED"
    finally:
        stalled.close()
        w.close()


def test_heartbeat_sender_stops_when_wrapper_is_killed_and_watchdog_releases(world):
    # Gate-A requirement: SIGKILL only the wrapper PID; the sender must stop
    # beating and the watchdog must release through heartbeat_timeout.
    w = world(heartbeat_timeout_s=2.0, lease_ended=True)
    wrapper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)", "wrapper"])
    driver = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)", "driver"])
    sender = subprocess.Popen(
        [sys.executable, str(HEARTBEAT), "--url", f"http://127.0.0.1:{w.port}",
         "--token-file", str(w.token_file), "--wrapper-pid", str(wrapper.pid),
         "--driver-pid", str(driver.pid), "--interval", "0.2", "--max-failures", "20"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            code, health = _request(w.port, "GET", "/health")
            if code == 200 and health["heartbeat"]["armed"]:
                break
            time.sleep(0.05)
        else:
            raise AssertionError("heartbeat sender did not arm the watchdog")
        count_before = health["heartbeat"]["count"]
        wrapper.kill()
        wrapper.wait(timeout=5)
        started = time.monotonic()
        record = w.wait_record(timeout_s=15.0)
        elapsed = time.monotonic() - started
        assert elapsed < 60.0
        assert record["status"] == "RELEASED"
        assert record["trigger"] == "heartbeat_timeout"
        assert record["heartbeat"]["count"] <= count_before + 2
        assert sender.wait(timeout=5) == 0
        assert _reap(w.adapter) != 0
        assert _reap(w.server) != 0
        assert w.proc.wait(timeout=5) == 0
    finally:
        wrapper.kill()
        driver.kill()
        for proc in (sender, wrapper, driver):
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
        w.close()


def test_heartbeat_sender_exits_nonzero_after_failed_posts(tmp_path):
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    dead_port = _free_port()
    result = subprocess.run(
        [sys.executable, str(HEARTBEAT), "--url", f"http://127.0.0.1:{dead_port}",
         "--token-file", str(token_file), "--wrapper-pid", str(os.getpid()),
         "--driver-pid", str(os.getpid()), "--interval", "0.05", "--timeout", "0.2",
         "--max-failures", "2"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=10)
    assert result.returncode == 1
    assert "HEARTBEAT_FATAL" in result.stderr
    assert TOKEN not in result.stderr
