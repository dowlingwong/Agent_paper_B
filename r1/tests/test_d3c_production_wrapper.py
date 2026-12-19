"""Desk-only Gate-A tests for the D.3c production launch wrapper.

Starts the reviewed release watchdog and heartbeat sender as local subprocesses
(no GPU, lease, proposer model or host access) and exercises wrapper SIGKILL,
driver loss, failed release, first-heartbeat failure and exit-code preservation.
"""
from __future__ import annotations

import http.server
import importlib.util
import json
import os
import socket
import subprocess
import sys
import threading
import time
import types
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
WATCHDOG = ROOT / "tools/d3c_proposer_release_watchdog.py"
HEARTBEAT = ROOT / "tools/d3c_proposer_heartbeat.py"
WRAPPER = ROOT / "tools/d3c_production_wrapper.py"
_spec = importlib.util.spec_from_file_location("d3c_production_wrapper", WRAPPER)
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)
TOKEN = "wrapper-test-token-" + "b" * 24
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
STUB_DRIVER = """import json, os, sys, time
code = int(sys.argv[1]) if len(sys.argv) > 1 else 0
record = sys.argv[2] if len(sys.argv) > 2 else ''
delay = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
if record:
    with open(record, 'w', encoding='utf-8') as handle:
        json.dump({'pid': os.getpid(), 'token': os.environ.get('D3C_WATCHDOG_TOKEN'),
                   'wrapper_pid': os.environ.get('D3C_WRAPPER_PID')}, handle)
if delay > 0:
    time.sleep(delay)
raise SystemExit(code)
"""


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _request(port: int, method: str, path: str):
    data = b"{}" if method == "POST" else None
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as response:
        return response.status, json.loads(response.read().decode())


def _wait_http(port: int, timeout_s: float = 10.0) -> dict:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            code, payload = _request(port, "GET", "/health")
            if code == 200:
                return payload
        except (OSError, urllib.error.URLError, json.JSONDecodeError):
            pass
        time.sleep(0.05)
    raise AssertionError("watchdog health did not become ready")


class Watchdog:
    def __init__(self, tmp_path: Path, *, heartbeat_timeout_s: float = 2.0):
        self.dir = tmp_path / "proposer"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.lease = tmp_path / "gpu0.lock"
        self.lease.touch()
        self.token_file = tmp_path / "release-token.txt"
        self.token_file.write_text(TOKEN + "\n", encoding="utf-8")
        self.token_file.chmod(0o600)
        self.port = _free_port()
        self.heartbeat_timeout_s = heartbeat_timeout_s
        self.adapter = self.server = self.proc = None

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
        lease = {"schema": "d3c_gpu_lease/v1", "host": "TASL-7",
                 "gpu_uuid": "GPU-22222222-2222-2222-2222-222222222222",
                 "lease_path": str(self.lease), "pid": os.getpid(),
                 "proposer_pid": server_pid,
                 "started_utc": "2026-12-15T00:00:00Z",
                 "ended_utc": "2026-12-15T00:00:10Z", "held_seconds": 10.0}
        (self.dir / "gpu-lease.json").write_text(json.dumps(lease) + "\n", encoding="utf-8")
        cmd = [sys.executable, str(WATCHDOG),
               "--proposer-dir", str(self.dir), "--lease", str(self.lease),
               "--bind", "127.0.0.1", "--port", str(self.port),
               "--token-file", str(self.token_file),
               "--heartbeat-timeout-s", str(self.heartbeat_timeout_s)]
        if sys.platform == "darwin":
            cmd += ["--adapter-marker", "", "--server-marker", ""]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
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
            time.sleep(0.05)
        raise AssertionError("release-record.json was not written in time")


@pytest.fixture
def watchdog(tmp_path):
    items: list[Watchdog] = []

    def make(**kwargs):
        item = Watchdog(tmp_path / f"w{len(items)}", **kwargs).start()
        items.append(item)
        return item

    yield make
    for item in items:
        item.close()


@pytest.fixture
def stub_driver(tmp_path):
    path = tmp_path / "stub_driver.py"
    path.write_text(STUB_DRIVER, encoding="utf-8")
    return path


def _wrapper_cmd(stub_driver: Path, watchdog: Watchdog, token_file: Path, *,
                 interval: float = 0.2, timeout: float = 0.2,
                 max_failures: int = 3, freeze_grace_s: float = 2.0,
                 driver_args: list[str] | None = None,
                 log_path: Path | None = None) -> list[str]:
    cmd = [sys.executable, str(WRAPPER),
           "--driver-python", sys.executable, "--driver-script", str(stub_driver),
           "--watchdog-url", f"http://127.0.0.1:{watchdog.port}",
           "--token-file", str(token_file),
           "--heartbeat-sender", str(HEARTBEAT),
           "--heartbeat-interval", str(interval),
           "--heartbeat-timeout", str(timeout),
           "--max-failures", str(max_failures),
           "--freeze-grace-s", str(freeze_grace_s)]
    if log_path is not None:
        cmd.extend(["--log-path", str(log_path)])
    cmd.append("--")
    cmd.extend(driver_args or [])
    return cmd


def test_wrapper_preserves_exit_code_arms_release_and_injects_token(tmp_path, watchdog, stub_driver):
    w = watchdog()
    record = tmp_path / "driver-record.json"
    cmd = _wrapper_cmd(stub_driver, w, w.token_file, driver_args=["0", str(record), "0.3"])
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    payload = json.loads(record.read_text(encoding="utf-8"))
    assert payload["token"] == TOKEN
    assert payload["wrapper_pid"]
    assert TOKEN not in result.stderr
    assert "D3C_PRODUCTION_WRAPPER_RELEASE" in result.stderr
    release = w.wait_record()
    assert release["status"] == "RELEASED"
    assert release["trigger"] == "http_release"
    assert release["lease_lock_free"] is True


def test_wrapper_preserves_nonzero_driver_exit_code(tmp_path, watchdog, stub_driver):
    w = watchdog()
    record = tmp_path / "driver-record.json"
    cmd = _wrapper_cmd(stub_driver, w, w.token_file, driver_args=["7", str(record), "0.1"])
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
    assert result.returncode == 7, result.stderr
    release = w.wait_record()
    assert release["status"] == "RELEASED"
    assert release["trigger"] == "http_release"


def test_wrapper_sigkill_alone_stops_heartbeat_and_watchdog_releases_within_60s(tmp_path, watchdog, stub_driver):
    w = watchdog(heartbeat_timeout_s=2.0)
    record = tmp_path / "driver-record.json"
    cmd = _wrapper_cmd(stub_driver, w, w.token_file, driver_args=["0", str(record), "300"])
    wrapper = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    driver_pid = None
    try:
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            if record.exists():
                driver_pid = json.loads(record.read_text(encoding="utf-8"))["pid"]
            try:
                _, health = _request(w.port, "GET", "/health")
                if driver_pid and health.get("heartbeat", {}).get("armed"):
                    break
            except (OSError, urllib.error.URLError, json.JSONDecodeError):
                pass
            time.sleep(0.05)
        else:
            raise AssertionError("wrapper sender did not arm the watchdog")
        wrapper.kill()
        wrapper.wait(timeout=5)
        start = time.monotonic()
        release = w.wait_record(timeout_s=15.0)
        elapsed = time.monotonic() - start
        assert elapsed < 60.0
        assert release["status"] == "RELEASED"
        assert release["trigger"] == "heartbeat_timeout"
        # The driver is test-owned and cleaned up below; the watchdog released the proposer.
    finally:
        wrapper.kill()
        wrapper.wait(timeout=5)
        if driver_pid:
            try:
                os.kill(driver_pid, 9)
            except OSError:
                pass
        w.close()


def test_wrapper_driver_loss_requests_release(tmp_path, watchdog, stub_driver):
    w = watchdog(heartbeat_timeout_s=3.0)
    record = tmp_path / "driver-record.json"
    cmd = _wrapper_cmd(stub_driver, w, w.token_file, driver_args=["0", str(record), "0.5"])
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    release = w.wait_record()
    assert release["status"] == "RELEASED"
    assert release["trigger"] == "http_release"


def test_wrapper_driver_sigkill_requests_release(tmp_path, watchdog, stub_driver):
    w = watchdog(heartbeat_timeout_s=3.0)
    record = tmp_path / "driver-record.json"
    cmd = _wrapper_cmd(stub_driver, w, w.token_file, driver_args=["0", str(record), "300"])
    wrapper = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        deadline = time.monotonic() + 8
        driver_pid = None
        while time.monotonic() < deadline:
            if record.exists():
                driver_pid = json.loads(record.read_text(encoding="utf-8"))["pid"]
                break
            time.sleep(0.05)
        assert driver_pid, "driver did not start"
        os.kill(driver_pid, 9)
        stdout, stderr = wrapper.communicate(timeout=15)
        assert wrapper.returncode == 137, stderr
        release = w.wait_record(timeout_s=10.0)
        assert release["status"] == "RELEASED"
        assert release["trigger"] == "http_release"
        assert TOKEN not in stderr
    finally:
        if wrapper.poll() is None:
            wrapper.kill()
            wrapper.wait(timeout=3)


def test_wrapper_first_heartbeat_failure_freezes_driver_and_logs_alert(tmp_path, stub_driver):
    dead_port = _free_port()
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    record = tmp_path / "driver-record.json"
    log_path = tmp_path / "wrapper.log"
    cmd = [sys.executable, str(WRAPPER),
           "--driver-python", sys.executable, "--driver-script", str(stub_driver),
           "--watchdog-url", f"http://127.0.0.1:{dead_port}",
           "--token-file", str(token_file), "--heartbeat-sender", str(HEARTBEAT),
           "--heartbeat-interval", "0.1", "--heartbeat-timeout", "0.1",
           "--max-failures", "5", "--freeze-grace-s", "2.0",
           "--log-path", str(log_path),
           "--", "0", str(record), "300"]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=20)
    assert result.returncode != 0
    driver_pid = json.loads(record.read_text(encoding="utf-8"))["pid"]
    assert _wait_gone(driver_pid, 5.0)
    text = result.stderr + (log_path.read_text(encoding="utf-8") if log_path.exists() else "")
    assert "first_heartbeat_failure" in text
    assert "freeze_new_dispatch" in text
    assert "release_failed" in text
    assert TOKEN not in text


def test_wrapper_pid_identity_changed_freezes_dispatch(tmp_path, watchdog, stub_driver):
    w = watchdog(heartbeat_timeout_s=5.0)
    script = tmp_path / "fake_wrapper.py"
    script.write_text(
        "import importlib.util, pathlib, sys\n"
        f"spec=importlib.util.spec_from_file_location('d3c_wrapper', {str(WRAPPER)!r})\n"
        "mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)\n"
        "orig=mod.process_identity\n"
        "calls={'n':0}\n"
        "def changed(pid):\n"
        "    calls['n']+=1\n"
        "    if calls['n'] > 4 and pid != mod.os.getpid(): return 'proc:changed'\n"
        "    return orig(pid)\n"
        "mod.process_identity=changed\n"
        "raise SystemExit(mod.main(sys.argv[1:]))\n", encoding="utf-8")
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    record = tmp_path / "driver-record.json"
    result = subprocess.run(
        [sys.executable, str(script),
         "--driver-python", sys.executable, "--driver-script", str(stub_driver),
         "--watchdog-url", f"http://127.0.0.1:{w.port}",
         "--token-file", str(token_file), "--heartbeat-sender", str(HEARTBEAT),
         "--heartbeat-interval", "1", "--heartbeat-timeout", "1",
         "--max-failures", "5", "--freeze-grace-s", "2.0",
         "--", "0", str(record), "300"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=20)
    assert result.returncode != 0
    driver_pid = json.loads(record.read_text(encoding="utf-8"))["pid"]
    assert _wait_gone(driver_pid, 5.0)
    assert "process_identity_changed" in result.stderr
    assert TOKEN not in result.stderr


def test_wrapper_refuses_non_private_token_file(tmp_path, stub_driver):
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o644)
    dead_port = _free_port()
    result = subprocess.run(
        [sys.executable, str(WRAPPER),
         "--driver-python", sys.executable, "--driver-script", str(stub_driver),
         "--watchdog-url", f"http://127.0.0.1:{dead_port}",
         "--token-file", str(token_file), "--heartbeat-sender", str(HEARTBEAT)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=10)
    assert result.returncode == 2
    assert "0600" in result.stderr
    assert TOKEN not in result.stderr


def test_wrapper_release_requires_complete_released_record(tmp_path):
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    args = types.SimpleNamespace(watchdog_url="", token_file=str(token_file),
                                 log_path=None, token_env="D3C_WATCHDOG_TOKEN")
    wrapper = W.Wrapper(args)
    wrapper.token = TOKEN

    def serve(payload):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                self.rfile.read(length)
                body = json.dumps(payload).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *_args):
                return
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        return server

    for payload, expected in (
            ({}, False),
            ([], False),
            ({"status": "RELEASED"}, False),
            ({"status": "RELEASED", "lease_lock_free": True}, False),
            ({"status": "RELEASED", "lease_lock_free": True,
              "remaining_pids": [], "errors": None}, False),
            ({"status": "RELEASED", "lease_lock_free": False,
              "remaining_pids": [], "errors": []}, False),
            ({"status": "RELEASED", "lease_lock_free": True,
              "remaining_pids": [123], "errors": []}, False),
            ({"status": "FAILED", "errors": ["x"]}, False),
            ({"status": "RELEASED", "lease_lock_free": True,
              "remaining_pids": [], "errors": []}, True)):
        server = serve(payload)
        args.watchdog_url = f"http://127.0.0.1:{server.server_address[1]}"
        try:
            assert wrapper._request_release("test") is expected
        finally:
            server.shutdown()
            server.server_close()


def test_heartbeat_sender_stops_on_pid_identity_mismatch(tmp_path):
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    wrapper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", "wrapper"])
    driver = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", "driver"])
    try:
        def run(**overrides):
            cmd = [sys.executable, str(HEARTBEAT), "--url", f"http://127.0.0.1:{_free_port()}",
                   "--token-file", str(token_file),
                   "--wrapper-pid", str(wrapper.pid), "--driver-pid", str(driver.pid),
                   "--interval", "0.2"]
            for key, value in overrides.items():
                cmd.extend([f"--{key.replace('_', '-')}", str(value)])
            return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True, timeout=10)
        bad_wrapper = run(wrapper_identity="wrong")
        assert bad_wrapper.returncode == 0
        assert "wrapper_identity_changed" in bad_wrapper.stderr
        bad_driver = run(driver_identity="wrong")
        assert bad_driver.returncode == 0
        assert "driver_identity_changed" in bad_driver.stderr
        good = run(wrapper_identity="x", driver_identity="y")
        assert good.returncode == 0
    finally:
        for proc in (wrapper, driver):
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=3)


def _wait_gone(pid: int, timeout_s: float) -> bool:
    if not pid:
        return True
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.05)
    return False

def test_wrapper_first_heartbeat_failure_freezes_then_resumes_without_killing_driver(tmp_path, stub_driver):
    state = {"fail": True, "failed": 0, "ok": 0, "releases": 0}
    lock = threading.Lock()
    class Handler(http.server.BaseHTTPRequestHandler):
        def _send(self, code, payload):
            body = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            self.rfile.read(length)
            if self.path == "/heartbeat":
                with lock:
                    if state["fail"]:
                        state["failed"] += 1
                        self._send(500, {"status": "failed"})
                    else:
                        state["ok"] += 1
                        self._send(200, {"status": "ok",
                                         "heartbeat": {"armed": True, "count": state["ok"]}})
            elif self.path == "/release":
                with lock:
                    state["releases"] += 1
                self._send(200, {"status": "RELEASED", "lease_lock_free": True,
                                 "remaining_pids": [], "errors": []})
            else:
                self._send(404, {"status": "not_found"})
        def log_message(self, *_args):
            return
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    record = tmp_path / "driver-record.json"
    out_root = tmp_path / "attempt-01"
    marker = tmp_path / "attempt-01.heartbeat-freeze.json"
    log_path = tmp_path / "wrapper.log"
    port = server.server_address[1]
    cmd = [sys.executable, str(WRAPPER),
           "--driver-python", sys.executable, "--driver-script", str(stub_driver),
           "--watchdog-url", f"http://127.0.0.1:{port}",
           "--token-file", str(token_file), "--heartbeat-sender", str(HEARTBEAT),
           "--heartbeat-interval", "0.1", "--heartbeat-timeout", "0.1",
           "--max-failures", "5", "--freeze-grace-s", "2.0",
           "--log-path", str(log_path),
           "--", "0", str(record), "300", "--out-root", str(out_root)]
    wrapper = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    driver_pid = None
    try:
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if record.exists():
                driver_pid = json.loads(record.read_text(encoding="utf-8"))["pid"]
            with lock:
                failed = state["failed"]
            if driver_pid and failed >= 1 and marker.exists():
                break
            time.sleep(0.05)
        else:
            raise AssertionError("first heartbeat failure did not freeze dispatch")
        payload = json.loads(marker.read_text(encoding="utf-8"))
        assert payload["schema"] == "d3c_heartbeat_freeze/v1"
        assert payload["reason"] == "heartbeat_failure"
        assert wrapper.poll() is None and not _wait_gone(driver_pid, 0.2)
        with lock:
            state["fail"] = False
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if not marker.exists():
                break
            time.sleep(0.05)
        else:
            raise AssertionError("heartbeat recovery did not clear the freeze marker")
        assert wrapper.poll() is None and not _wait_gone(driver_pid, 0.2)
        assert "D3C_PRODUCTION_WRAPPER_RESUME" in (log_path.read_text(encoding="utf-8")
                                                   if log_path.exists() else "")
        wrapper.terminate()
        wrapper.communicate(timeout=15)
        assert wrapper.returncode != 0
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            with lock:
                if state["releases"] >= 1:
                    break
            time.sleep(0.05)
        assert state["releases"] >= 1
    finally:
        if wrapper.poll() is None:
            wrapper.kill()
            wrapper.wait(timeout=3)
        if driver_pid:
            try:
                os.kill(driver_pid, 9)
            except OSError:
                pass
        server.shutdown()
        server.server_close()

def test_wrapper_freeze_marker_replace_fallback_and_clear_failure(tmp_path, monkeypatch):
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    args = types.SimpleNamespace(
        token_file=str(token_file), log_path=None, token_env="D3C_WATCHDOG_TOKEN",
        driver_args=["--out-root", str(tmp_path / "attempt-01")], freeze_marker=None)
    wrapper = W.Wrapper(args)
    wrapper.driver = types.SimpleNamespace(pid=os.getpid())
    real_replace = os.replace
    def failing_replace(_src, _dst):
        raise OSError("simulated replace failure")
    monkeypatch.setattr(os, "replace", failing_replace)
    wrapper._activate_freeze("HEARTBEAT_FAILED")
    marker = wrapper.freeze_marker
    assert marker is not None and marker.is_file()
    payload = json.loads(marker.read_text(encoding="utf-8"))
    assert payload["wrapper_pid"] == os.getpid() and payload["reason"] == "heartbeat_failure"
    assert wrapper.freeze_active is True and wrapper.force_stop_reason is None
    monkeypatch.setattr(os, "replace", real_replace)
    wrapper._activate_freeze("HEARTBEAT_FAILED")
    assert marker.is_file()
    real_unlink = Path.unlink
    def failing_unlink(_self, *args, **kwargs):
        raise OSError("simulated unlink failure")
    monkeypatch.setattr(Path, "unlink", failing_unlink)
    wrapper._clear_freeze("HEARTBEAT_OK recovered=1")
    assert wrapper.freeze_active is True
    assert wrapper.force_stop_reason == "freeze_marker_clear_failed"
    assert marker.is_file()
    monkeypatch.setattr(Path, "unlink", real_unlink)
    wrapper._clear_freeze("HEARTBEAT_OK recovered=1")
    assert wrapper.freeze_active is False and not marker.exists()

    # Both marker writes failing forces the wrapper to stop the driver instead
    # of reporting a freeze the driver cannot see.
    no_marker_args = types.SimpleNamespace(
        token_file=str(token_file), log_path=None, token_env="D3C_WATCHDOG_TOKEN",
        driver_args=[], freeze_marker=None)
    wrapper2 = W.Wrapper(no_marker_args)
    wrapper2.driver = types.SimpleNamespace(pid=os.getpid())
    wrapper2._activate_freeze("HEARTBEAT_FAILED")
    assert wrapper2.force_stop_reason == "freeze_marker_write_failed"
    assert "freeze_new_dispatch" not in wrapper2.events


def test_wrapper_force_stop_run_loop_terminates_driver(tmp_path, monkeypatch):
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    log_path = tmp_path / "wrapper.log"
    def make_wrapper(freeze_marker, driver_args):
        args = types.SimpleNamespace(
            token_file=str(token_file), log_path=str(log_path), token_env="D3C_WATCHDOG_TOKEN",
            driver_args=driver_args, freeze_marker=freeze_marker, freeze_grace_s=2.0)
        wrapper = W.Wrapper(args)
        wrapper.sender = types.SimpleNamespace(poll=lambda: None, returncode=None)
        return wrapper
    def start_driver():
        return subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    def assert_stopped(wrapper, driver):
        try:
            wrapper._watch_driver()
            deadline = time.monotonic() + 5
            while driver.poll() is None and time.monotonic() < deadline:
                time.sleep(0.05)
            assert driver.poll() is not None
            assert wrapper.freeze_reason == wrapper.force_stop_reason
        finally:
            if driver.poll() is None:
                driver.kill()
                driver.wait(timeout=3)
    # Both marker write paths fail: the freeze cannot be reported to the driver,
    # so the run loop must terminate it instead of continuing to dispatch.
    blocked_parent = tmp_path / "blocked-parent"
    blocked_parent.write_text("not a directory\n", encoding="utf-8")
    wrapper = make_wrapper(str(blocked_parent / "freeze-marker.json"), [])
    driver = start_driver()
    wrapper.driver = driver
    wrapper._activate_freeze("HEARTBEAT_FAILED")
    assert wrapper.force_stop_reason == "freeze_marker_write_failed"
    assert "freeze_new_dispatch" not in log_path.read_text(encoding="utf-8")
    assert_stopped(wrapper, driver)
    assert "freeze_new_dispatch" in log_path.read_text(encoding="utf-8")
    # A marker clear failure leaves the marker in place and force-stops too.
    marker = tmp_path / "attempt-02.heartbeat-freeze.json"
    wrapper_clear = make_wrapper(str(marker), [])
    wrapper_clear.driver = start_driver()
    wrapper_clear._activate_freeze("HEARTBEAT_FAILED")
    assert marker.is_file() and wrapper_clear.force_stop_reason is None
    real_unlink = Path.unlink
    def failing_unlink(_self, *args, **kwargs):
        raise OSError("simulated unlink failure")
    monkeypatch.setattr(Path, "unlink", failing_unlink)
    try:
        wrapper_clear._clear_freeze("HEARTBEAT_OK recovered=1")
    finally:
        monkeypatch.setattr(Path, "unlink", real_unlink)
    assert wrapper_clear.force_stop_reason == "freeze_marker_clear_failed"
    assert marker.is_file()
    assert_stopped(wrapper_clear, wrapper_clear.driver)
    marker.unlink(missing_ok=True)


def test_wrapper_spawns_driver_with_host_hard_limit_prefix(tmp_path, monkeypatch):
    import io
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    runtime_path = tmp_path / "runtime.json"
    unit = "pbc-d3c-" + "7"*32 + ".scope"
    group = "/sys/fs/cgroup/app.slice/" + unit
    run = tmp_path.resolve() / "run"
    run.mkdir(mode=0o700)
    monkeypatch.setattr(W.scope, "ROOT", run.parent)
    monkeypatch.setattr(W.scope, "_launch", {})
    runtime_path.write_text(json.dumps({
        "driver_cgroup_scope": group + "/driver",
        "worker_cgroup_parent": group + "/workers",
        "host_hard_limit": {"implementation": "systemd-run", "seconds_per_host": 8440.21065},
    }) + "\n", encoding="utf-8")
    args = types.SimpleNamespace(
        scope_unit=unit, run_dir=str(run), run_key="trial", attempt_id="a1",
        gpu_uuid="GPU-12345678-1234-1234-1234-123456789abc",
        token_file=str(token_file), log_path=None, token_env="D3C_WATCHDOG_TOKEN",
        driver_args=["--runtime", str(runtime_path)], freeze_marker=None,
        driver_python=sys.executable,
        driver_script=str(tmp_path / "driver.py"), watchdog_url="http://127.0.0.1:9",
        heartbeat_sender=str(HEARTBEAT), heartbeat_interval=1.0, heartbeat_timeout=1.0,
        max_failures=1, freeze_grace_s=0.1)
    spawned = []
    class FakeDriver:
        pid = 111
        returncode = 0
        def poll(self): return 0
        def wait(self, timeout=None): return 0
        def terminate(self): pass
    class FakeSender:
        pid = 222
        returncode = 0
        stderr = io.StringIO("")
        def poll(self): return 0
        def wait(self, timeout=None): return 0
        def terminate(self): pass
    def fake_popen(argv, **kwargs):
        spawned.append(list(argv))
        return FakeDriver() if len(spawned) == 1 else FakeSender()
    monkeypatch.setattr(W.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(W, "process_identity", lambda pid: "proc:test")
    monkeypatch.setattr(W, "close_inherited_fds", lambda: [])
    wrapper = W.Wrapper(args)
    wrapper._request_release = lambda reason: True
    assert wrapper.run() == 0
    assert spawned[0][:5] == ["/usr/bin/systemd-run", "--user", "--scope", "-p",
                              "RuntimeMaxSec=8380s"]
    assert spawned[0][-4:] == [sys.executable, str(tmp_path / "driver.py"), "--runtime",
                              str(runtime_path)]


def test_wrapper_refuses_declared_reaper_implementation(tmp_path, monkeypatch):
    import io
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    runtime_path = tmp_path / "runtime.json"
    runtime_path.write_text(json.dumps({
        "host_hard_limit": {"implementation": "reaper", "seconds_per_host": 8440.21065},
    }) + "\n", encoding="utf-8")
    args = types.SimpleNamespace(
        token_file=str(token_file), log_path=None, token_env="D3C_WATCHDOG_TOKEN",
        driver_args=["--runtime", str(runtime_path)], freeze_marker=None,
        driver_python=sys.executable,
        driver_script=str(tmp_path / "driver.py"), watchdog_url="http://127.0.0.1:9",
        heartbeat_sender=str(HEARTBEAT), heartbeat_interval=1.0, heartbeat_timeout=1.0,
        max_failures=1, freeze_grace_s=0.1)
    spawned = []
    class FakeDriver:
        pid = 111
        returncode = 0
        def poll(self): return 0
        def wait(self, timeout=None): return 0
        def terminate(self): pass
    class FakeSender:
        pid = 222
        returncode = 0
        stderr = io.StringIO("")
        def poll(self): return 0
        def wait(self, timeout=None): return 0
        def terminate(self): pass
    def fake_popen(argv, **kwargs):
        spawned.append(list(argv))
        return FakeDriver() if len(spawned) == 1 else FakeSender()
    monkeypatch.setattr(W.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(W, "process_identity", lambda pid: "proc:test")
    monkeypatch.setattr(W, "close_inherited_fds", lambda: [])
    wrapper = W.Wrapper(args)
    wrapper._request_release = lambda reason: True
    assert wrapper.run() == 2
    assert spawned == []
