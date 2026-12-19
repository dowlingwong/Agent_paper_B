"""Local/20261219-80 addendum 17: versioned wrapper tests for the Ada scope candidate.

Reviewed tip: compute-20261219-76-d3c-budget @ 051257076d789a2fbc8460fff8c2434825a6d839.
Mac CPU only: the test harness supplies the required launch identity and a
test-only shim for the Linux scope/systemd surface that the Mac lacks.  The
production wrapper, heartbeat sender, watchdog and drivers are unchanged.
Bare-subprocess termination without a verified scope stays refused.
"""
from __future__ import annotations

import http.server
import importlib.util
import json
import os
import signal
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
_spec = importlib.util.spec_from_file_location("d3c_production_wrapper_v2", WRAPPER)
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
                   'wrapper_pid': os.environ.get('D3C_WRAPPER_PID'),
                   'run_dir': os.environ.get('PBC_D3C_RUN_DIR'),
                   'run_key': os.environ.get('PBC_RUN_KEY'),
                   'attempt_id': os.environ.get('PBC_ATTEMPT_ID'),
                   'gpu': os.environ.get('CUDA_VISIBLE_DEVICES')}, handle)
if delay > 0:
    time.sleep(delay)
raise SystemExit(code)
"""
HARNESS_SCRIPT = r'''import json, os, signal, subprocess, sys
from pathlib import Path
sys.path.insert(0, os.environ["TEST_REPO_ROOT"])
from tools import d3c_production_wrapper as W
from r1.c3 import d3c_scope as scope
cfg = json.loads(Path(os.environ["TEST_HARNESS_CONFIG"]).read_text(encoding="utf-8"))
scope.ROOT = Path(cfg["scope_root"])
scope._launch = {}
def fake_proc_identity(pid):
    return {"pid": int(pid), "start_ticks": 1234, "cgroup": cfg["cgroup"],
            "boot_id": cfg["boot_id"]}
scope.proc_identity = fake_proc_identity
def fake_inspect_scope(unit):
    if unit != cfg["unit"]:
        raise RuntimeError("unexpected unit")
    return dict(cfg["record"]["scope"])
scope.inspect_scope = fake_inspect_scope
def fake_query(*args):
    if args and str(args[0]).endswith("systemctl") and "stop" in args:
        pid = int(Path(cfg["pidfile"]).read_text(encoding="utf-8"))
        os.kill(pid, signal.SIGTERM)
        return ""
    raise RuntimeError("unexpected system query")
scope._query = fake_query
_pfds = {}
def fake_pidfd_open(pid):
    fd = os.open(os.devnull, os.O_RDONLY)
    _pfds[fd] = int(pid)
    return fd
def fake_pidfd_send_signal(fd, sig):
    os.kill(_pfds[fd], sig)
os.pidfd_open = fake_pidfd_open
signal.pidfd_send_signal = fake_pidfd_send_signal
def fake_host_hard_limit_argv(argv, **kwargs):
    record_path = Path(cfg["record_path"])
    if not record_path.exists():
        record_path.write_text(json.dumps(cfg["record"]), encoding="utf-8")
    return [str(x) for x in argv]
W.host_hard_limit_argv = fake_host_hard_limit_argv
if cfg.get("identity_change"):
    orig = W.process_identity
    state = {"n": 0}
    def changed(pid):
        state["n"] += 1
        if state["n"] > 4 and pid != os.getpid():
            return "proc:changed"
        return orig(pid)
    W.process_identity = changed
_orig_popen = subprocess.Popen
def patched_popen(args, *a, **kw):
    proc = _orig_popen(args, *a, **kw)
    try:
        if isinstance(args, (list, tuple)) and len(args) >= 2 and str(args[1]) == cfg["driver_script"]:
            Path(cfg["pidfile"]).write_text(str(proc.pid), encoding="utf-8")
    except OSError:
        pass
    return proc
subprocess.Popen = patched_popen
raise SystemExit(W.main(sys.argv[1:]))
'''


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


def _scoped_bundle(tmp_path: Path, stub_driver: Path):
    root = tmp_path.resolve() / "scope-root"
    root.mkdir(mode=0o700)
    run = root / "run"
    run.mkdir(mode=0o700)
    unit = "pbc-d3c-" + "c" * 32 + ".scope"
    gpu = "GPU-12345678-1234-1234-1234-123456789abc"
    group = "/sys/fs/cgroup/app.slice/" + unit
    runtime = tmp_path / "runtime.json"
    runtime.write_text(json.dumps({
        "driver_cgroup_scope": group + "/driver",
        "worker_cgroup_parent": group + "/workers",
        "host_hard_limit": {"implementation": "systemd-run", "seconds_per_host": 8440.21065},
    }) + "\n", encoding="utf-8")
    scope_info = {"unit": unit, "invocation": "b" * 32,
                  "cgroup": "/user.slice/user-1000.slice/user@1000.service/app.slice/" + unit,
                  "activation_us": 1_000_000}
    record = {"task": "local/20261219-80-addendum-17", "key": "trial", "attempt": "a1",
              "scope": scope_info, "leader": {"boot_id": "boot-1"}, "gpu": gpu,
              "expiry_us": scope_info["activation_us"] + 8380 * 1_000_000}
    pidfile = tmp_path / "driver.pid"
    cfg_path = tmp_path / "harness-config.json"
    cfg = {"scope_root": str(root), "unit": unit, "run_key": "trial", "attempt_id": "a1",
           "gpu": gpu, "cgroup": scope_info["cgroup"], "boot_id": "boot-1",
           "record_path": str(run / (unit + ".json")), "record": record,
           "pidfile": str(pidfile), "driver_script": str(stub_driver)}
    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
    harness = tmp_path / "wrapper_harness.py"
    harness.write_text(HARNESS_SCRIPT, encoding="utf-8")
    bindir = tmp_path / "bin"
    bindir.mkdir(exist_ok=True)
    ps = bindir / "ps"
    ps.write_text("#!/bin/sh\necho 'Mon Dec 19 00:00:00 2026'\n", encoding="utf-8")
    ps.chmod(0o755)
    env = {**os.environ, "PATH": str(bindir) + os.pathsep + os.environ.get("PATH", ""),
           "PYTHONDONTWRITEBYTECODE": "1",
           "TEST_REPO_ROOT": str(ROOT), "TEST_HARNESS_CONFIG": str(cfg_path)}
    extra = ["--run-dir", str(run), "--run-key", "trial", "--attempt-id", "a1",
             "--gpu-uuid", gpu, "--scope-unit", unit]
    return {"root": root, "run": run, "unit": unit, "gpu": gpu, "cfg": cfg,
            "cfg_path": cfg_path, "harness": harness, "runtime": runtime,
            "env": env, "extra": extra, "pidfile": pidfile}


def _scoped_cmd(bundle, stub_driver: Path, watchdog, token_file: Path, *,
                interval: float = 0.2, timeout: float = 0.2,
                max_failures: int = 3, freeze_grace_s: float = 2.0,
                driver_args: list[str] | None = None,
                log_path: Path | None = None,
                identity_change: bool = False):
    env = dict(bundle["env"])
    if identity_change:
        cfg = dict(bundle["cfg"], identity_change=True)
        bundle["cfg_path"].write_text(json.dumps(cfg), encoding="utf-8")
    args = list(driver_args or [])
    args += ["--runtime", str(bundle["runtime"])]
    cmd = [sys.executable, str(bundle["harness"]),
           "--driver-python", sys.executable, "--driver-script", str(stub_driver),
           "--watchdog-url", f"http://127.0.0.1:{watchdog.port}",
           "--token-file", str(token_file),
           "--heartbeat-sender", str(HEARTBEAT),
           "--heartbeat-interval", str(interval),
           "--heartbeat-timeout", str(timeout),
           "--max-failures", str(max_failures),
           "--freeze-grace-s", str(freeze_grace_s),
           *bundle["extra"]]
    if log_path is not None:
        cmd.extend(["--log-path", str(log_path)])
    cmd.append("--")
    cmd.extend(args)
    return cmd, env


def test_wrapper_preserves_exit_code_arms_release_and_injects_token(tmp_path, watchdog, stub_driver):
    w = watchdog()
    bundle = _scoped_bundle(tmp_path, stub_driver)
    record = tmp_path / "driver-record.json"
    cmd, env = _scoped_cmd(bundle, stub_driver, w, w.token_file,
                           driver_args=["0", str(record), "0.3"])
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            timeout=30, env=env)
    assert result.returncode == 0, result.stderr
    payload = json.loads(record.read_text(encoding="utf-8"))
    assert payload["token"] == TOKEN
    assert payload["wrapper_pid"]
    assert payload["run_dir"] == str(bundle["run"])
    assert payload["run_key"] == "trial" and payload["attempt_id"] == "a1"
    assert payload["gpu"] == bundle["gpu"]
    assert TOKEN not in result.stderr
    assert "D3C_PRODUCTION_WRAPPER_RELEASE" in result.stderr
    release = w.wait_record()
    assert release["status"] == "RELEASED"
    assert release["trigger"] == "http_release"
    assert release["lease_lock_free"] is True


def test_wrapper_preserves_nonzero_driver_exit_code(tmp_path, watchdog, stub_driver):
    w = watchdog()
    bundle = _scoped_bundle(tmp_path, stub_driver)
    record = tmp_path / "driver-record.json"
    cmd, env = _scoped_cmd(bundle, stub_driver, w, w.token_file,
                           driver_args=["7", str(record), "0.1"])
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            timeout=30, env=env)
    assert result.returncode == 7, result.stderr
    release = w.wait_record()
    assert release["status"] == "RELEASED"
    assert release["trigger"] == "http_release"


def test_wrapper_sigkill_alone_stops_heartbeat_and_watchdog_releases_within_60s(tmp_path, watchdog, stub_driver):
    w = watchdog(heartbeat_timeout_s=2.0)
    bundle = _scoped_bundle(tmp_path, stub_driver)
    record = tmp_path / "driver-record.json"
    cmd, env = _scoped_cmd(bundle, stub_driver, w, w.token_file,
                           driver_args=["0", str(record), "300"])
    wrapper = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               env=env)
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
    bundle = _scoped_bundle(tmp_path, stub_driver)
    record = tmp_path / "driver-record.json"
    cmd, env = _scoped_cmd(bundle, stub_driver, w, w.token_file,
                           driver_args=["0", str(record), "0.5"])
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            timeout=30, env=env)
    assert result.returncode == 0, result.stderr
    release = w.wait_record()
    assert release["status"] == "RELEASED"
    assert release["trigger"] == "http_release"


def test_wrapper_driver_sigkill_requests_release(tmp_path, watchdog, stub_driver):
    w = watchdog(heartbeat_timeout_s=3.0)
    bundle = _scoped_bundle(tmp_path, stub_driver)
    record = tmp_path / "driver-record.json"
    cmd, env = _scoped_cmd(bundle, stub_driver, w, w.token_file,
                           driver_args=["0", str(record), "300"])
    wrapper = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               env=env)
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
    bundle = _scoped_bundle(tmp_path, stub_driver)
    record = tmp_path / "driver-record.json"
    log_path = tmp_path / "wrapper.log"
    cmd, env = _scoped_cmd(bundle, stub_driver, types.SimpleNamespace(port=dead_port),
                           token_file, interval=0.1, timeout=0.1, max_failures=5,
                           freeze_grace_s=2.0,
                           driver_args=["0", str(record), "300"], log_path=log_path)
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            timeout=20, env=env)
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
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    bundle = _scoped_bundle(tmp_path, stub_driver)
    record = tmp_path / "driver-record.json"
    cmd, env = _scoped_cmd(bundle, stub_driver, w, token_file, interval=1.0, timeout=1.0,
                           max_failures=5, freeze_grace_s=2.0,
                           driver_args=["0", str(record), "300"], identity_change=True)
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            timeout=20, env=env)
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
    bundle = _scoped_bundle(tmp_path, stub_driver)
    record = tmp_path / "driver-record.json"
    out_root = tmp_path / "attempt-01"
    marker = tmp_path / "attempt-01.heartbeat-freeze.json"
    log_path = tmp_path / "wrapper.log"
    port = server.server_address[1]
    cmd, env = _scoped_cmd(bundle, stub_driver, types.SimpleNamespace(port=port),
                           token_file, interval=0.1, timeout=0.1, max_failures=5,
                           freeze_grace_s=2.0,
                           driver_args=["0", str(record), "300", "--out-root", str(out_root)],
                           log_path=log_path)
    wrapper = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               env=env)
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

    no_marker_args = types.SimpleNamespace(
        token_file=str(token_file), log_path=None, token_env="D3C_WATCHDOG_TOKEN",
        driver_args=[], freeze_marker=None)
    wrapper2 = W.Wrapper(no_marker_args)
    wrapper2.driver = types.SimpleNamespace(pid=os.getpid())
    wrapper2._activate_freeze("HEARTBEAT_FAILED")
    assert wrapper2.force_stop_reason == "freeze_marker_write_failed"
    assert "freeze_new_dispatch" not in wrapper2.events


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


def _inprocess_scope(tmp_path, monkeypatch):
    unit = "pbc-d3c-" + "d" * 32 + ".scope"
    root = tmp_path.resolve() / "scope-root"
    root.mkdir(mode=0o700)
    run = root / "run"
    run.mkdir(mode=0o700)
    monkeypatch.setattr(W.scope, "ROOT", root)
    monkeypatch.setattr(W.scope, "_launch", {})
    gpu = "GPU-12345678-1234-1234-1234-123456789abc"
    identity = {"PBC_D3C_RUN_DIR": str(run), "PBC_RUN_KEY": "trial",
                "PBC_ATTEMPT_ID": "a1", "CUDA_VISIBLE_DEVICES": gpu}
    for key in identity:
        monkeypatch.delenv(key, raising=False)
    info = {"unit": unit, "invocation": "b" * 32,
            "cgroup": "/user.slice/user-1000.slice/user@1000.service/app.slice/" + unit,
            "activation_us": 1_000_000}
    return unit, run, gpu, identity, info


def test_wrapper_force_stop_run_loop_terminates_driver_with_verified_scope(tmp_path, monkeypatch):
    unit, run, gpu, identity, info = _inprocess_scope(tmp_path, monkeypatch)
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    log_path = tmp_path / "wrapper.log"
    W.scope.bind_launch(unit, identity)
    W.scope.persist(run / (unit + ".json"), {
        "task": "local/20261219-80-addendum-17", "key": "trial", "attempt": "a1",
        "scope": info, "leader": {"boot_id": "boot-1"}, "gpu": gpu,
        "expiry_us": info["activation_us"] + 8380 * 1_000_000})
    monkeypatch.setattr(W.scope, "proc_identity",
                        lambda pid: {"pid": pid, "start_ticks": 1234,
                                     "cgroup": info["cgroup"], "boot_id": "boot-1"})
    monkeypatch.setattr(W.scope, "inspect_scope", lambda u: dict(info))
    current: dict[str, object] = {}

    def fake_query(*args):
        if args and str(args[0]).endswith("systemctl") and "stop" in args:
            driver = current["driver"]
            os.kill(driver.pid, signal.SIGTERM)
            return ""
        raise RuntimeError("unexpected query")

    monkeypatch.setattr(W.scope, "_query", fake_query)
    drivers = []

    def make_wrapper(freeze_marker, driver_args):
        args = types.SimpleNamespace(
            token_file=str(token_file), log_path=str(log_path), token_env="D3C_WATCHDOG_TOKEN",
            driver_args=driver_args, freeze_marker=freeze_marker, freeze_grace_s=2.0,
            scope_unit=unit, run_dir=str(run), run_key="trial", attempt_id="a1", gpu_uuid=gpu)
        wrapper = W.Wrapper(args)
        wrapper.scope_unit = unit
        wrapper.sender = types.SimpleNamespace(poll=lambda: None, returncode=None)
        return wrapper

    def start_driver():
        driver = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        drivers.append(driver)
        return driver

    def assert_stopped(wrapper, driver):
        current["driver"] = driver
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

    try:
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
    finally:
        for driver in drivers:
            if driver.poll() is None:
                driver.kill()
                driver.wait(timeout=3)


def test_wrapper_bare_subprocess_stop_without_verified_scope_is_refused(tmp_path, monkeypatch):
    unit, run, gpu, identity, info = _inprocess_scope(tmp_path, monkeypatch)
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n", encoding="utf-8")
    token_file.chmod(0o600)
    log_path = tmp_path / "wrapper.log"
    assert W.scope.stop_scope(unit) is False
    blocked_parent = tmp_path / "blocked-parent"
    blocked_parent.write_text("not a directory\n", encoding="utf-8")
    args = types.SimpleNamespace(
        token_file=str(token_file), log_path=str(log_path), token_env="D3C_WATCHDOG_TOKEN",
        driver_args=[], freeze_marker=str(blocked_parent / "freeze-marker.json"),
        freeze_grace_s=2.0, scope_unit=unit, run_dir=str(run), run_key="trial",
        attempt_id="a1", gpu_uuid=gpu)
    wrapper = W.Wrapper(args)
    wrapper.scope_unit = unit
    wrapper.sender = types.SimpleNamespace(poll=lambda: None, returncode=None)
    driver = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    wrapper.driver = driver
    try:
        wrapper._activate_freeze("HEARTBEAT_FAILED")
        assert wrapper.force_stop_reason == "freeze_marker_write_failed"
        with pytest.raises(RuntimeError, match="hold"):
            wrapper._watch_driver()
        assert driver.poll() is None
    finally:
        if driver.poll() is None:
            driver.kill()
            driver.wait(timeout=3)
