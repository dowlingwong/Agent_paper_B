"""§4F lane GPU services (compute/20261219-75 add. 82 C9). CPU only, loopback only.

The services are real child processes: a small HTTP server on 127.0.0.1 that also reports its own
environment (``/environ``, NUL-separated), so on hosts without ``/proc`` the test reader still reads
the child's real environment. Production reads ``/proc/<pid>/environ``. No device or remote host.
"""
from __future__ import annotations

import json
import os
import signal
import socket
import sys
import time
import urllib.request
from pathlib import Path

import pytest

from r1.c3 import b4f_lane_launch as LL
from r1.c3 import b4f_lane_services as LS
from r1.tests.test_b4f_busy import U, output
from r1.tests.test_b4f_lane_launch import Clock, Feed, _lane, _load_wrapper, _wrapper_config
from r1.tests.test_b4f_lane_launch import _in_process_path2_leader  # noqa: F401 (add. 99 N21, autouse)

SERVER = r'''
import http.server, os, signal, sys
port, mode = int(sys.argv[1]), sys.argv[2]
if mode == "exit":
    sys.exit(3)
if mode == "ignore_term":
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"\0".join(f"{k}={v}".encode() for k, v in os.environ.items()) if self.path == "/environ" else b"ok"
        self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass
http.server.HTTPServer(("127.0.0.1", port), H).serve_forever()
'''


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _exe_sha() -> str:
    import hashlib
    return hashlib.sha256(Path(sys.executable).resolve().read_bytes()).hexdigest()


def _prod(spec):
    """Add. 84 C11 + add. 86 S2: a production Python-module spec.

    ``<venv>/bin/python -B -m svcpkg <port> <mode>`` with cwd = PYTHONPATH = the test directory,
    PYTHONNOUSERSITE=1, ``exe_sha256`` of the resolved interpreter, and the served package and a
    (small, fake) venv site-packages bound in ``trees_sha256``.
    """
    base = Path(spec["argv"][2]).parent
    root = base / "svcroot"  # add. 87 S2b: a dedicated cwd that holds only the package
    pkg = root / "svcpkg"
    pkg.mkdir(parents=True, exist_ok=True)
    (pkg / "__main__.py").write_text(SERVER)
    py = base / "venv" / "bin" / "python"
    py.parent.mkdir(parents=True, exist_ok=True)
    if not py.is_symlink():
        py.symlink_to(sys.executable)
    site = base / "venv" / "lib" / "python3.11" / "site-packages"  # add. 87 S2a: the root itself
    site.mkdir(parents=True, exist_ok=True)
    (site / "marker.txt").write_text("fake site-packages for the tests\n")
    port, mode = spec["argv"][3], spec["argv"][4]
    return dict(spec, argv=[str(py), "-B", "-m", "svcpkg", port, mode], cwd=str(root),
                env={"PYTHONPATH": str(root), "PYTHONNOUSERSITE": "1"}, exe_sha256=_exe_sha(),
                trees_sha256={str(root): LS.tree_sha256(root), str(site): LS.tree_sha256(site)})


def _spec(tmp_path, name="proposer", mode="ok", **extra):
    script = tmp_path / "svc_server.py"
    script.write_text(SERVER)
    port = _free_port()
    return dict({"name": name, "argv": [sys.executable, "-B", str(script), str(port), mode],
                 "port": port, "ready_path": "/health", "ready_timeout_s": 20.0, "stop_timeout_s": 5.0},
                **extra)


def http_environ_reader(ports):
    """Test reader: ask the service (by pid -> port) for its own environment."""
    def read(pid):
        port = ports[pid] if isinstance(ports, dict) else ports(pid)
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/environ", timeout=5) as r:
            return r.read()
    return read


def _services(tmp_path, specs, **kw):
    holder = {}

    def by_pid(pid):
        for name, proc in holder["s"].procs.items():
            if proc.pid == pid:
                return next(s["port"] for s in holder["s"].specs if s["name"] == name)
        raise OSError("unknown pid")

    s = LS.LaneServices(specs, read_environ=kw.pop("read_environ", http_environ_reader(by_pid)),
                        log_dir=tmp_path / "logs", **kw)
    holder["s"] = s
    return s


@pytest.fixture
def bound_env(monkeypatch):
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", U[6])
    return U[6]


def _port_open(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


# ------------------------------------------------------------------------------- start / verify / stop

def test_c9_start_verifies_environ_then_stop_leaves_nothing(tmp_path, bound_env):
    specs = [_spec(tmp_path, "proposer"), _spec(tmp_path, "sidecar_K"), _spec(tmp_path, "sidecar_P")]
    s = _services(tmp_path, specs)
    started = s.start(bound_env)
    assert [r["name"] for r in started] == ["proposer", "sidecar_K", "sidecar_P"]
    assert all(r["environ_cuda_visible_devices"] == U[6] and r["environ_check"] == "exactly_bound_uuid"
               for r in started)
    assert all(_port_open(sp["port"]) for sp in specs)
    stopped = s.stop()
    assert [r["name"] for r in stopped] == ["sidecar_P", "sidecar_K", "proposer"]  # reverse order
    assert all(r["group_gone"] and r["port_closed"] for r in stopped)
    assert not any(_port_open(sp["port"]) for sp in specs)
    assert s.record()["running"] == [] and s.stop() == stopped  # idempotent


def test_c9_environ_must_be_exactly_the_bound_uuid(tmp_path, bound_env):
    spec = _spec(tmp_path)
    s = _services(tmp_path, [spec], read_environ=lambda pid: f"CUDA_VISIBLE_DEVICES={U[7]}".encode())
    with pytest.raises(LS.LaneServiceError, match="not the bound card"):
        s.start(bound_env)
    assert not _port_open(spec["port"]) and s.record()["running"] == []  # stopped on failure
    for raw in (b"PATH=/bin", f"CUDA_VISIBLE_DEVICES={U[6]}\0CUDA_VISIBLE_DEVICES={U[6]}".encode()):
        s2 = _services(tmp_path, [_spec(tmp_path)], read_environ=lambda pid, raw=raw: raw)
        with pytest.raises(LS.LaneServiceError, match="not the bound card"):
            s2.start(bound_env)


def test_c9_start_refusals(tmp_path, bound_env, monkeypatch):
    with pytest.raises(LS.LaneServiceError, match="exited with rc 3"):
        _services(tmp_path, [_spec(tmp_path, mode="exit")]).start(bound_env)
    busy = _spec(tmp_path)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", busy["port"]))
        sock.listen()
        with pytest.raises(LS.LaneServiceError, match="already in use"):
            _services(tmp_path, [busy]).start(bound_env)
    with pytest.raises(LS.LaneServiceError, match="pinned"):
        _services(tmp_path, [_spec(tmp_path, exe_sha256="0" * 64)]).start(bound_env)
    with pytest.raises(LS.LaneServiceError, match="physical GPU UUID"):
        _services(tmp_path, [_spec(tmp_path)]).start("0")
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", U[5])
    with pytest.raises(LS.LaneServiceError, match="not bound to the lane card"):
        _services(tmp_path, [_spec(tmp_path)]).start(U[6])


def test_c9_a_failed_later_service_stops_the_earlier_ones(tmp_path, bound_env):
    first = _spec(tmp_path, "proposer")
    s = _services(tmp_path, [first, _spec(tmp_path, "sidecar_K", mode="exit")])
    with pytest.raises(LS.LaneServiceError, match="sidecar_K"):
        s.start(bound_env)
    assert not _port_open(first["port"]) and s.record()["running"] == []


def test_c9_term_ignored_is_killed_and_verified(tmp_path, bound_env):
    spec = _spec(tmp_path, mode="ignore_term", stop_timeout_s=0.5)
    s = _services(tmp_path, [spec])
    s.start(bound_env)
    rec = s.stop()[0]
    assert rec["group_gone"] and rec["port_closed"] and rec["returncode"] == -signal.SIGKILL


def test_c9_stop_failure_raises_and_keeps_the_record(tmp_path, bound_env, monkeypatch):
    s = _services(tmp_path, [_spec(tmp_path)])
    s.start(bound_env)
    monkeypatch.setattr(LS, "_port_open", lambda port: True)  # port never verified closed
    with pytest.raises(LS.LaneServiceError, match="not verified stopped"):
        s.stop()
    assert s.record()["running"] == ["proposer"]
    monkeypatch.undo()
    s.stop()
    assert s.record()["running"] == []


@pytest.mark.parametrize("bad", [[], [{"name": "a", "argv": ["x"]}], [{"name": "a b", "argv": ["x"], "port": 1}],
                                 [{"name": "a", "argv": "x", "port": 1}], [{"name": "a", "argv": ["x"], "port": 0}],
                                 [{"name": "a", "argv": ["x"], "port": 1}, {"name": "a", "argv": ["x"], "port": 2}],
                                 [{"name": "a", "argv": ["x"], "port": 1}, {"name": "b", "argv": ["x"], "port": 1}],
                                 [{"name": "a", "argv": ["x"], "port": 1, "shell": True}],
                                 [{"name": "a", "argv": ["x"], "port": 1, "ready_timeout_s": float("inf")}],
                                 [{"name": "a", "argv": ["x"], "port": 1, "ready_path": "health"}]])
def test_c9_spec_validation(bad):
    with pytest.raises(LS.LaneServiceError):
        LS.validate_specs(bad)


# ------------------------------------------------------------------------------- lane session release

def test_c9_release_stops_services_before_journaling_and_keeps_the_lease_on_failure(tmp_path, bound_env):
    session, parent, registry = _lane(tmp_path, Feed(output()))
    u = session.acquire("unit-1")
    order = []

    class Svc:
        fail = True

        def stop(self):
            order.append(("stop", [e["event"] for e in session.binder._read_journal()]))
            if self.fail:
                raise LS.LaneServiceError("lane services not verified stopped: ['proposer']")
            return []

    session.services = Svc()
    with pytest.raises(LS.LaneServiceError):
        session.release("unit-1", {"released": True})
    assert (registry / f"{u}.lane-a").exists() and session.uuid == u  # fail-closed: card stays busy
    session.services.fail = False
    session.release("unit-1", {"released": True})
    assert order[-1] == ("stop", ["open", "bound", "acquisition"])  # stopped before "release"
    assert [e["event"] for e in session.binder._read_journal()][-1] == "release"
    assert not (registry / f"{u}.lane-a").exists()


def test_c9_failed_acquisition_note_stops_started_services_then_drops_the_lease(tmp_path, bound_env,
                                                                                monkeypatch):
    session, parent, registry = _lane(tmp_path, Feed(output(used={5: 900}, apps=[(5, 11)],
                                                            pids=[(5, 11, "C")])))
    specs = [_spec(tmp_path, "proposer"), _spec(tmp_path, "sidecar_K")]
    session.services = _services(tmp_path, specs)
    real_note = session.binder.note

    def note(event, uuid, **fields):
        if event == "acquisition":
            raise OSError("journal append failed")
        return real_note(event, uuid, **fields)

    monkeypatch.setattr(session.binder, "note", note)
    with pytest.raises(OSError, match="journal append failed"):
        session.acquire("unit-1", acquire_card=session.services.start)
    assert not any(_port_open(sp["port"]) for sp in specs)  # no service outlives the lease
    assert session.services.record()["running"] == [] and not list(registry.iterdir())
    assert session.uuid is None and [e["event"] for e in session.binder._read_journal()] == ["open", "bound"]


def test_c9_unverified_stop_after_a_failed_start_keeps_the_lease(tmp_path, bound_env):
    session, parent, registry = _lane(tmp_path, Feed(output(used={5: 900}, apps=[(5, 11)],
                                                            pids=[(5, 11, "C")])))

    class Svc:  # start failed and its own clean-up could not verify the stop
        def stop(self):
            raise LS.LaneServiceError("lane services not verified stopped: ['proposer']")

    def start(u):
        raise LS.LaneServiceError("proposer: not ready within 600 s")

    session.services = Svc()
    with pytest.raises(LS.LaneServiceError, match="not verified stopped"):
        session.acquire("unit-1", acquire_card=start)
    assert [p.name for p in registry.iterdir()] == [f"{U[6]}.lane-a"]  # fail-closed: card stays busy
    assert [e["event"] for e in session.binder._read_journal()] == ["open", "bound"]


# ------------------------------------------------------------------------------- wrapper integration

def test_c9_wrapper_starts_services_inside_the_lease_and_records_them(tmp_path, monkeypatch):
    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    wrapper_mod = _load_wrapper()
    feed = Feed(output(used={5: 900}, apps=[(5, 11)], pids=[(5, 11, "C")]))
    session, parent, registry = _lane(tmp_path, feed)
    specs = [_prod(_spec(tmp_path, n)) for n in ("proposer", "sidecar_K", "sidecar_P")]
    ports = {}
    seen = []

    def arm(**kw):  # every arm runs while the services are up and the lease is held
        seen.append((kw["campaign_id"], sorted(os.listdir(registry)),
                     all(_port_open(sp["port"]) for sp in specs)))

    w = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session, lane_services=specs),
        release_primary=lambda u, r: {"released": True}, release_fallback=lambda u, r: {"released": True},
        arm_executor=arm, audit_executor=lambda **kw: None, clock=Clock(), heartbeat_interval_s=0.02)
    w.lane_session = session

    def reader(pid):
        if pid not in ports:
            for name, proc in w.lane_services.procs.items():
                ports[proc.pid] = next(s["port"] for s in specs if s["name"] == name)
        return http_environ_reader(ports)(pid)

    w.environ_reader = reader
    terminal = w.run()
    assert terminal["status"] == "complete"
    assert len(seen) == 4 and all(lease == [f"{U[6]}.lane-a"] and up for _, lease, up in seen)
    rec = terminal["lane_services"]
    assert rec["uuid"] == U[6] and [r["name"] for r in rec["started"]] == ["proposer", "sidecar_K", "sidecar_P"]
    assert all(r["environ_cuda_visible_devices"] == U[6] for r in rec["started"])
    assert all(r["group_gone"] and r["port_closed"] for r in rec["stopped"]) and rec["running"] == []
    assert not any(_port_open(sp["port"]) for sp in specs) and not list(registry.iterdir())
    receipt = json.loads((session.attempts_root / "digits_mlp__s11300001__a01" / "wrapper.json").read_text())
    assert receipt["lane"]["services"]["started"] == rec["started"]
    assert (LL.markers_dir(registry) / "lane-a").is_file()


def test_c9_failed_service_start_leaves_no_lease_and_no_acquisition(tmp_path, monkeypatch):
    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    wrapper_mod = _load_wrapper()
    session, parent, registry = _lane(tmp_path, Feed(output()))
    w = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session, lane_services=[_prod(_spec(tmp_path, mode="exit"))]),
        release_primary=lambda u, r: {"released": True}, release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    w.lane_session = session
    with pytest.raises(LS.LaneServiceError, match="exited"):
        w.run()
    assert not list(registry.iterdir()) and w.runner is None
    assert [e["event"] for e in session.binder._read_journal()] == ["open", "bound"]


def test_c9_production_path_requires_lane_services(tmp_path):
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed(output()))
    w = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session), release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="lane_services is required"):
        w.run()  # no injected session: the production path
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="non-empty list"):
        wrapper_mod.B4FJobWrapper(_wrapper_config(tmp_path, session, lane_services=[]),
                                  arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)


# ------------------------------------------------------------------------------- add. 84 C11

@pytest.mark.parametrize("drop", ["ready_path", "exe_sha256"])
def test_c11_production_specs_need_ready_path_and_exe_sha256(tmp_path, drop):
    spec = _prod(_spec(tmp_path))
    LS.validate_specs([spec], production=True)
    bad = {k: v for k, v in spec.items() if k != drop}
    LS.validate_specs([bad])  # development use stays possible
    with pytest.raises(LS.LaneServiceError, match="production lane service needs"):
        LS.validate_specs([bad], production=True)
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed(output()))
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="production lane service needs"):
        wrapper_mod.B4FJobWrapper(_wrapper_config(tmp_path, session, lane_services=[bad]),
                                  arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)


# ------------------------------------------------------------------------------- add. 84 C10

def test_c10_durable_record_exists_before_the_acquisition_note(tmp_path, monkeypatch):
    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    wrapper_mod = _load_wrapper()
    session, parent, registry = _lane(tmp_path, Feed(output(used={5: 900}, apps=[(5, 11)],
                                                            pids=[(5, 11, "C")])))
    specs = [_prod(_spec(tmp_path, n)) for n in ("proposer", "sidecar_K")]
    w = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session, lane_services=specs),
        release_primary=lambda u, r: {"released": True}, release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None, audit_executor=lambda **kw: None, clock=Clock(),
        heartbeat_interval_s=0.02)
    w.lane_session = session
    w.environ_reader = lambda pid: f"CUDA_VISIBLE_DEVICES={U[6]}".encode()
    seen = {}
    real_note = session.binder.note

    def note(event, uuid, **fields):
        if event == "acquisition":
            path = wrapper_mod.services_record_path(session.binder.dir, "digits_mlp__s11300001")
            seen["rec"] = json.loads(path.read_text())
        return real_note(event, uuid, **fields)

    monkeypatch.setattr(session.binder, "note", note)
    terminal = w.run()
    rec = seen["rec"]
    assert rec["schema"] == LS.RECORD_SCHEMA and rec["uuid"] == U[6]
    assert rec["unit_id"] == "digits_mlp__s11300001"
    assert [r["name"] for r in rec["services"]] == ["proposer", "sidecar_K"]
    assert all(r["state"] == "verified" and r["pid"] == r["pgid"] and r["start_identity"]
               for r in rec["services"])
    final = json.loads(Path(terminal["lane_services"]["record_path"]).read_text())
    assert all(r["state"] == "stopped" for r in final["services"])


def test_c10_every_release_callback_stops_the_services_first(tmp_path, monkeypatch):
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", U[6])
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed(output()))
    specs = [_prod(_spec(tmp_path, n)) for n in ("proposer", "sidecar_K", "sidecar_P")]
    calls = []

    def bound_command(u, r):  # the bound release command sees no lane service left
        calls.append((u, r, [_port_open(sp["port"]) for sp in specs]))
        return {"released": True}

    w = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session, lane_services=specs),
        release_primary=bound_command, release_fallback=bound_command,
        arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    w.lane_services = _services(tmp_path, specs, record_path=tmp_path / "svc.json")
    w.lane_services.start(U[6])
    assert all(_port_open(sp["port"]) for sp in specs)
    out = w.release_primary("unit-1", "deadman")
    assert calls == [("unit-1", "deadman", [False, False, False])]
    assert out["released"] is True and out["lane_services_stop"]["ok"] is True
    assert [r["name"] for r in out["lane_services_stop"]["stopped"]] == ["sidecar_P", "sidecar_K", "proposer"]
    assert w.release_fallback("unit-1", "fallback")["released"] is True  # idempotent second channel


def test_c10_runner_and_deadman_are_built_with_the_wrapped_callbacks(tmp_path, monkeypatch):
    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    wrapper_mod = _load_wrapper()
    session, parent, registry = _lane(tmp_path, Feed(output(used={5: 900}, apps=[(5, 11)],
                                                            pids=[(5, 11, "C")])))
    seen = []
    w = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session, lane_services=[_prod(_spec(tmp_path, "proposer"))]),
        release_primary=lambda u, r: {"released": True}, release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: seen.append((w.runner.release_primary, w.runner.release_fallback,
                                               w.runner.budget.deadman_primary_release,
                                               w.runner.budget.deadman_fallback_release)),
        audit_executor=lambda **kw: None, clock=Clock(), heartbeat_interval_s=0.02)
    w.lane_session = session
    w.environ_reader = lambda pid: f"CUDA_VISIBLE_DEVICES={U[6]}".encode()
    w.run()
    assert w.release_primary.__name__ == "release_after_services"  # add. 86 N8: stop in primary only
    assert w.release_fallback.__name__ == "release_if_services_stopped"
    assert seen and all(p is w.release_primary and f is w.release_fallback and
                        dp is w.release_primary and df is w.release_fallback for p, f, dp, df in seen)


def test_c10_unverified_stop_makes_the_release_unconfirmed_but_still_runs_the_command(tmp_path,
                                                                                       monkeypatch):
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", U[6])
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed(output()))
    specs = [_prod(_spec(tmp_path))]
    calls = []
    w = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session, lane_services=specs),
        release_primary=lambda u, r: calls.append(r) or {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    w.lane_services = _services(tmp_path, specs)
    w.lane_services.start(U[6])
    monkeypatch.setattr(LS, "_port_open", lambda port: True)
    out = w.release_primary("unit-1", "deadman")
    assert calls == ["deadman"] and out["released"] is False
    assert "not verified stopped" in out["lane_services_stop"]["error"]
    monkeypatch.undo()
    assert w.release_primary("unit-1", "deadman")["released"] is True  # the retry stops them
    assert w.lane_services.record()["running"] == []


def test_c10_release_command_must_leave_room_for_the_service_stop(tmp_path):
    from r1.c3 import b4f_guards as G
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed(output()))
    too_long = G.RELEASE_CALL_BOUND_SECONDS - LS.RELEASE_STOP_BOUND_S + 1.0
    release = {"primary": {"kind": "command", "argv": ["true"], "timeout_s": too_long}}
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="lane-service stop"):
        wrapper_mod.B4FJobWrapper(
            _wrapper_config(tmp_path, session, lane_services=[_prod(_spec(tmp_path))], release=release),
            arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    assert LS.RELEASE_STOP_BOUND_S < G.RELEASE_CALL_BOUND_SECONDS


def test_c10_parallel_stop_fits_the_release_share(tmp_path, bound_env):
    specs = [_spec(tmp_path, n, mode="ignore_term", stop_timeout_s=1.0) for n in ("a", "b", "c")]
    s = _services(tmp_path, specs)
    s.start(bound_env)
    t0 = time.monotonic()
    rec = s.stop(term_wait_s=1.0, kill_wait_s=5.0)
    assert time.monotonic() - t0 < 2.5  # one shared wait, not one per service
    assert all(r["group_gone"] and r["port_closed"] and r["returncode"] == -signal.SIGKILL for r in rec)


ORPHAN = r'''
import json, os, sys
sys.path.insert(0, sys.argv[1])
from r1.c3 import b4f_lane_services as LS
uuid, record, specs = sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
s = LS.LaneServices(specs, read_environ=lambda pid: ("CUDA_VISIBLE_DEVICES=" + uuid).encode(),
                    record_path=record, production=True, unit_id="u1")
s.start(uuid)
os._exit(0)  # the wrapper dies without any release: the services stay up in their own sessions
'''


def _wait_closed(port, timeout=10.0):
    t0 = time.monotonic()
    while _port_open(port) and time.monotonic() - t0 < timeout:
        time.sleep(0.05)
    return not _port_open(port)


def test_c10_stop_tool_stops_orphaned_services_from_the_record(tmp_path, bound_env):
    import subprocess
    root = Path(__file__).resolve().parents[2]
    specs = [_prod(_spec(tmp_path, "proposer")), _prod(_spec(tmp_path, "sidecar_K", mode="ignore_term"))]
    record = tmp_path / "run" / "services" / "u1.json"
    script = tmp_path / "orphan.py"
    script.write_text(ORPHAN)
    subprocess.run([sys.executable, "-B", str(script), str(root), U[6], str(record), json.dumps(specs)],
                   check=True, timeout=60)
    assert all(_port_open(sp["port"]) for sp in specs)  # orphaned, still serving
    tool = [sys.executable, "-B", str(root / "tools" / "b4f_lane_services_stop.py")]
    r = subprocess.run(tool + ["--run-root", str(tmp_path / "run"), "--unit-id", "u1",
                               "--term-wait-s", "1", "--kill-wait-s", "5"],
                       capture_output=True, text=True, timeout=60)
    out = json.loads(r.stdout)
    assert r.returncode == 0 and out["all_stopped"] is True, r.stdout + r.stderr
    assert all(x["action"] == "signalled" for x in out["services"])
    assert all(_wait_closed(sp["port"]) for sp in specs)
    assert all(row["state"] == "stopped" for row in json.loads(record.read_text())["services"])
    again = subprocess.run(tool + ["--record", str(record)], capture_output=True, text=True, timeout=60)
    assert again.returncode == 0 and all(x["action"] == "already_stopped"
                                         for x in json.loads(again.stdout)["services"])
    missing = subprocess.run(tool + ["--record", str(tmp_path / "none.json")], capture_output=True,
                             text=True, timeout=60)
    assert missing.returncode == 1 and json.loads(missing.stdout)["error"] == "no record"


def test_c10_stop_from_record_never_signals_a_reused_pid(tmp_path):
    record = tmp_path / "u1.json"
    record.write_text(json.dumps({"schema": LS.RECORD_SCHEMA, "unit_id": "u1", "uuid": U[6], "host": LS.HOST,
                                  "services": [{"name": "proposer", "pid": os.getpid(), "pgid": os.getpgid(0),
                                                "port": _free_port(), "start_identity": "darwin:1.000000",
                                                "state": "verified"}]}))
    out = LS.stop_from_record(record, term_wait_s=0.2, kill_wait_s=0.2)
    assert out["all_stopped"] is True  # we are still alive: nothing was signalled
    assert out["services"][0]["action"] == "pid_reused_not_signalled"


# ------------------------------------------------------------------------------- add. 86 R11

KILLED_AFTER_SPAWN = r'''
import json, os, sys
sys.path.insert(0, sys.argv[1])
from r1.c3 import b4f_lane_services as LS
uuid, record, specs, pidfile, after = sys.argv[2], sys.argv[3], json.loads(sys.argv[4]), sys.argv[5], int(sys.argv[6])
real, n = LS.subprocess.Popen, [0]
def popen(*a, **kw):
    proc = real(*a, **kw)
    n[0] += 1
    open(pidfile, "a").write(f"{proc.pid}\n")
    if n[0] == after:
        os._exit(0)  # killed between the spawn and the pid row
    return proc
LS.subprocess.Popen = popen
s = LS.LaneServices(specs, read_environ=lambda pid: ("CUDA_VISIBLE_DEVICES=" + uuid).encode(),
                    record_path=record, production=True, unit_id="u1")
s.start(uuid)
'''


@pytest.mark.parametrize("after", [1, 2])
def test_r11_wrapper_killed_between_spawn_and_pid_row_is_never_all_clear(tmp_path, bound_env, after):
    import subprocess
    root = Path(__file__).resolve().parents[2]
    specs = [_prod(_spec(tmp_path, "proposer")), _prod(_spec(tmp_path, "sidecar_K"))]
    record, pidfile = tmp_path / "run" / "services" / "u1.json", tmp_path / "pids"
    script = tmp_path / "killed.py"
    script.write_text(KILLED_AFTER_SPAWN)
    subprocess.run([sys.executable, "-B", str(script), str(root), U[6], str(record), json.dumps(specs),
                    str(pidfile), str(after)], check=True, timeout=60)
    pids = [int(x) for x in pidfile.read_text().split()]
    try:
        rows = json.loads(record.read_text())["services"]
        assert rows[-1]["state"] == "spawning" and rows[-1]["pid"] is None  # the intent row
        tool = [sys.executable, "-B", str(root / "tools" / "b4f_lane_services_stop.py")]
        r = subprocess.run(tool + ["--record", str(record), "--term-wait-s", "1", "--kill-wait-s", "2"],
                           capture_output=True, text=True, timeout=60)
        out = json.loads(r.stdout)
        assert r.returncode == 1 and out["all_stopped"] is False
        assert out["rows_without_pid"] == [rows[-1]["name"]]
    finally:
        for pid in pids:
            try:
                os.killpg(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass


def test_r11_empty_record_is_not_all_clear(tmp_path):
    record = tmp_path / "u1.json"
    record.write_text(json.dumps({"schema": LS.RECORD_SCHEMA, "unit_id": "u1", "uuid": U[6],
                                  "host": LS.HOST, "services": []}))
    out = LS.stop_from_record(record)
    assert out["all_stopped"] is False and out["empty_record"] is True


def test_r11_spawn_failed_in_process_leaves_a_clear_row(tmp_path, bound_env):
    spec = dict(_spec(tmp_path), cwd=str(tmp_path / "no-such-dir"))
    s = _services(tmp_path, [spec], record_path=tmp_path / "svc.json")
    with pytest.raises(FileNotFoundError):
        s.start(bound_env)
    row, = json.loads((tmp_path / "svc.json").read_text())["services"]
    assert row["state"] == "spawn_failed" and row["pid"] is None
    out = LS.stop_from_record(tmp_path / "svc.json")
    assert out["all_stopped"] is True and out["services"][0]["action"] == "spawn_failed_no_child"


def test_r11_interrupted_spawn_is_never_called_clear(tmp_path, bound_env, monkeypatch):
    """Only an OSError from Popen proves no child exists; any other exception may follow the fork."""
    def interrupted(*a, **kw):
        raise KeyboardInterrupt

    monkeypatch.setattr(LS.subprocess, "Popen", interrupted)
    s = _services(tmp_path, [_spec(tmp_path)], record_path=tmp_path / "svc.json")
    with pytest.raises(KeyboardInterrupt):
        s.start(bound_env)
    row, = json.loads((tmp_path / "svc.json").read_text())["services"]
    assert row["state"] == "spawning" and row["pid"] is None
    out = LS.stop_from_record(tmp_path / "svc.json", term_wait_s=0.2, kill_wait_s=0.2)
    assert out["all_stopped"] is False and out["services"][0]["action"] == "no_pid_not_clear"


# ------------------------------------------------------------------------------- add. 86 S1-S3

def test_s1_placeholder_text_is_refused_mechanically(tmp_path):
    spec = _prod(_spec(tmp_path))
    with pytest.raises(LS.LaneServiceError, match="TO_BIND"):
        LS.validate_specs([dict(spec, argv=spec["argv"] + ["TO_BIND: flags"])])
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed(output()))
    cfg = _wrapper_config(tmp_path, session, lane_services=[spec])
    cfg["roster_row"] = dict(cfg["roster_row"], note="TO_BIND: anything")
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="TO_BIND"):
        wrapper_mod.B4FJobWrapper(cfg, arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)


@pytest.mark.parametrize("mutate,match", [
    (lambda s: s.pop("cwd"), "cwd"),
    (lambda s: s["env"].update(PYTHONPATH="/elsewhere"), "PYTHONPATH"),
    (lambda s: s["env"].pop("PYTHONNOUSERSITE"), "PYTHONNOUSERSITE"),
    (lambda s: s["trees_sha256"].pop(next(p for p in s["trees_sha256"] if p.endswith("svcroot"))), "dedicated cwd"),
    (lambda s: s["trees_sha256"].pop(next(p for p in s["trees_sha256"] if "site-packages" in p)), "site-packages"),
    (lambda s: s["argv"].insert(1, "-I"), "-B -m"),
    (lambda s: s["argv"].remove("-B"), "-B -m"),
    # add. 90 N14: exactly -B; any other interpreter flag is refused
    (lambda s: s["argv"].insert(1, "-E"), "exactly"),
    (lambda s: s["argv"].insert(1, "-s"), "exactly"),
    (lambda s: s["argv"].__setitem__(slice(1, 1), ["-X", "importtime"]), "exactly"),
    (lambda s: s["argv"].insert(1, "-P"), "exactly"),
    (lambda s: s["argv"].insert(1, "-B"), "exactly"),
    (lambda s: s["env"].update(LD_PRELOAD="/x.so"), "may not set"),
])
def test_s2_python_service_must_bind_venv_cwd_and_import_root(tmp_path, mutate, match):
    spec = _prod(_spec(tmp_path))
    LS.validate_specs([spec], production=True)
    bad = json.loads(json.dumps(spec))
    mutate(bad)
    with pytest.raises(LS.LaneServiceError, match=match):
        LS.validate_specs([bad], production=True)


def test_s2_changed_served_tree_refuses_the_start_before_any_spawn(tmp_path, bound_env):
    spec = _prod(_spec(tmp_path))
    (tmp_path / "svcroot" / "svcpkg" / "extra.py").write_text("x = 1\n")  # the tree no longer matches
    s = _services(tmp_path, [spec], record_path=tmp_path / "svc.json", production=True)
    with pytest.raises(LS.LaneServiceError, match="is not the bound"):
        s.start(bound_env)
    assert not _port_open(spec["port"])
    assert json.loads((tmp_path / "svc.json").read_text())["services"] == []  # nothing spawned


def test_s2_served_module_runs_from_the_bound_cwd(tmp_path, bound_env):
    spec = _prod(_spec(tmp_path))
    s = _services(tmp_path, [spec], production=True)
    started, = s.start(bound_env)
    try:
        env = dict(kv.split("=", 1) for kv in
                   http_environ_reader({started["pid"]: spec["port"]})(started["pid"]).decode().split("\0") if "=" in kv)
        assert env["PYTHONPATH"] == str(tmp_path / "svcroot") and env["PYTHONNOUSERSITE"] == "1"
        # add. 87 S2c: only allowlisted inherited names, the spec env and the bound card reach the child
        allowed = set(LS.ENV_INHERIT_ALLOWLIST) | {"PYTHONPATH", "PYTHONNOUSERSITE", "CUDA_VISIBLE_DEVICES"}
        allowed |= set(LS.ENV_FIXED)  # add. 100: offline, no hub kernels, in the real child
        assert set(env) <= allowed | {"__CF_USER_TEXT_ENCODING", "LC_CTYPE"}, sorted(set(env) - allowed)
        assert env["CUDA_VISIBLE_DEVICES"] == bound_env
        assert {k: env[k] for k in LS.ENV_FIXED} == LS.ENV_FIXED
    finally:
        s.stop()


# ------------------------------------------------------------------------------- add. 87 S2a-S3a

def test_s2a_site_packages_root_itself_not_a_subdirectory(tmp_path):
    spec = _prod(_spec(tmp_path))
    site = next(p for p in spec["trees_sha256"] if p.endswith("site-packages"))
    sub = Path(site) / "sub"
    sub.mkdir()
    bad = json.loads(json.dumps(spec))
    bad["trees_sha256"].pop(site)
    bad["trees_sha256"][str(sub)] = LS.tree_sha256(sub)
    with pytest.raises(LS.LaneServiceError, match="site-packages root"):
        LS.validate_specs([bad], production=True)
    both = json.loads(json.dumps(spec))
    both["trees_sha256"][str(sub)] = LS.tree_sha256(sub)  # the root plus a subdirectory: refused
    with pytest.raises(LS.LaneServiceError, match="site-packages root"):
        LS.validate_specs([both], production=True)


def test_s2b_cwd_with_a_stray_module_is_refused(tmp_path):
    spec = _prod(_spec(tmp_path))
    (tmp_path / "svcroot" / "json.py").write_text("x = 1\n")
    rebound = dict(spec, trees_sha256=dict(spec["trees_sha256"]))
    rebound["trees_sha256"][spec["cwd"]] = LS.tree_sha256(spec["cwd"])  # even when bound with it
    with pytest.raises(LS.LaneServiceError, match="must hold only the package"):
        LS.validate_specs([rebound], production=True)


@pytest.mark.parametrize("name", ["PYTHONHOME", "LD_PRELOAD", "LD_LIBRARY_PATH", "PYTHONPYCACHEPREFIX",
                                  "DYLD_INSERT_LIBRARIES", "LD_AUDIT", "PYTHONSTARTUP"])
def test_s2c_forbidden_names_refused_from_spec_and_inherited_env(tmp_path, name):
    spec = _prod(_spec(tmp_path))
    with pytest.raises(LS.LaneServiceError):
        LS.validate_specs([dict(spec, env=dict(spec["env"], **{name: "/x"}))], production=True)
    with pytest.raises(LS.LaneServiceError, match="inherited environment"):
        LS.child_environment(spec["env"], U[6], inherited={"PATH": "/bin", name: "/x"})
    env = LS.child_environment(spec["env"], U[6], inherited={"PATH": "/bin", "SECRET": "s",
                                                             "CUDA_VISIBLE_DEVICES": U[1]})
    assert env == {"PATH": "/bin", "PYTHONPATH": spec["cwd"], "PYTHONNOUSERSITE": "1",
                   "CUDA_VISIBLE_DEVICES": U[6], **LS.ENV_FIXED}


def test_add100_offline_and_no_hub_kernels_are_fixed_values(tmp_path):
    assert LS.ENV_FIXED == {"HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "USE_HUB_KERNELS": "NO"}
    spec = _prod(_spec(tmp_path))
    inherited = {"PATH": "/bin", "HF_HUB_OFFLINE": "0", "TRANSFORMERS_OFFLINE": "0", "USE_HUB_KERNELS": "YES"}
    env = LS.child_environment(spec["env"], U[6], inherited=inherited)  # never inherited, always fixed
    assert {k: env[k] for k in LS.ENV_FIXED} == LS.ENV_FIXED
    same = LS.child_environment(dict(spec["env"], **LS.ENV_FIXED), U[6], inherited={"PATH": "/bin"})
    assert same == env | {"PATH": "/bin"}
    for name, bad in (("HF_HUB_OFFLINE", "0"), ("TRANSFORMERS_OFFLINE", ""), ("USE_HUB_KERNELS", "YES"),
                      ("USE_HUB_KERNELS", "no")):
        with pytest.raises(LS.LaneServiceError, match="fixed offline values"):
            LS.child_environment(dict(spec["env"], **{name: bad}), U[6], inherited={"PATH": "/bin"})


def test_s2c_start_refuses_a_forbidden_inherited_name_before_any_spawn(tmp_path, bound_env, monkeypatch):
    spec = _prod(_spec(tmp_path))
    monkeypatch.setenv("PYTHONHOME", "/elsewhere")
    s = _services(tmp_path, [spec], record_path=tmp_path / "svc.json", production=True)
    with pytest.raises(LS.LaneServiceError, match="inherited environment"):
        s.start(bound_env)
    assert not _port_open(spec["port"])


LLAMA_LIBS =("libllama.so", "libggml.so", "libggml-base.so", "libggml-cuda.so", "libmtmd.so")


def _llama_build(tmp_path):
    """A fixture llama.cpp build: bin/llama-server plus its shared libraries (add. 93 C12)."""
    exe = tmp_path / "bin" / "llama-server"
    exe.parent.mkdir()
    exe.write_text("#!/bin/sh\nexit 3\n")
    exe.chmod(0o755)
    for lib in LLAMA_LIBS:
        (exe.parent / lib).write_bytes(lib.encode())
    model = tmp_path / "model.gguf"
    model.write_bytes(b"GGUF fixture bytes")
    import hashlib
    files = {str(model): LS.file_sha256(model)}
    files.update({str(exe.parent / lib): LS.file_sha256(exe.parent / lib) for lib in LLAMA_LIBS})
    spec = {"name": "proposer", "argv": [str(exe), "-m", str(model), "--port", "18097"], "port": _free_port(),
            "ready_path": "/health", "exe_sha256": hashlib.sha256(exe.read_bytes()).hexdigest(),
            "cwd": str(exe.parent), "files_sha256": files,
            "trees_sha256": {str(exe.parent): LS.tree_sha256(exe.parent)}}  # add. 99 R14
    return exe, model, spec


@pytest.mark.parametrize("extra", [["--model", "/m2.gguf"], ["-hf", "org/repo"], ["-mu", "http://x"],
                                   ["--lora", "/a.gguf"], ["-md", "/d.gguf"], ["--model-draft=/d.gguf"],
                                   ["--mmproj", "/p.gguf"], ["--hf-file", "f"], ["-m", "/m2.gguf"],
                                   ["--rpc", "10.0.0.2:50052"], ["--rpc=10.0.0.2:50052"]])  # add. 90 N12
def test_s3a_llama_server_refuses_every_other_model_flag(tmp_path, extra):
    exe, model, spec = _llama_build(tmp_path)
    LS.validate_specs([spec], production=True)
    with pytest.raises(LS.LaneServiceError):
        LS.validate_specs([dict(spec, argv=spec["argv"] + extra)], production=True)


def test_c12_llama_server_cwd_is_bin_and_every_library_is_bound(tmp_path):
    exe, model, spec = _llama_build(tmp_path)
    LS.validate_specs([spec], production=True)
    for bad_cwd in (None, str(tmp_path)):
        with pytest.raises(LS.LaneServiceError, match="cwd must be the build's bin/"):
            LS.validate_specs([dict(spec, cwd=bad_cwd)], production=True)
    for lib in LLAMA_LIBS:
        files = {k: v for k, v in spec["files_sha256"].items() if not k.endswith("/" + lib)}
        with pytest.raises(LS.LaneServiceError, match=lib.replace(".", r"\.")):
            LS.validate_specs([dict(spec, files_sha256=files)], production=True)
    (exe.parent / "libextra.so.1").write_bytes(b"x")  # a new library in bin/ must be bound too
    with pytest.raises(LS.LaneServiceError, match="libextra"):
        LS.validate_specs([spec], production=True)
    for lib in LLAMA_LIBS + ("libextra.so.1",):
        (exe.parent / lib).unlink()
    with pytest.raises(LS.LaneServiceError, match="libllama"):
        LS.validate_specs([spec], production=True)


def test_r14_llama_server_bin_is_bound_as_a_whole_tree_and_verified_at_start(tmp_path, bound_env):
    exe, model, spec = _llama_build(tmp_path)
    LS.validate_specs([spec], production=True)
    with pytest.raises(LS.LaneServiceError, match="whole tree"):
        LS.validate_specs([dict(spec, trees_sha256={})], production=True)
    s = _services(tmp_path, [spec], production=True)  # validated with bin/ as it is now
    (exe.parent / "notalib.txt").write_bytes(b"added after validation")  # not a lib*: no C12 per-file check
    with pytest.raises(LS.LaneServiceError, match="is not the bound"):
        s.start(bound_env)  # the whole-tree digest is re-hashed at start
    assert not _port_open(spec["port"])


def test_s3_llama_server_binds_its_model_file(tmp_path, bound_env):
    exe, model, spec = _llama_build(tmp_path)
    LS.validate_specs([spec], production=True)
    with pytest.raises(LS.LaneServiceError, match="-m model"):
        LS.validate_specs([dict(spec, files_sha256={})], production=True)
    with pytest.raises(LS.LaneServiceError, match="llama-server or a venv Python module"):
        LS.validate_specs([dict(spec, argv=["/bin/sh"] + spec["argv"][1:])], production=True)
    model.write_bytes(b"GGUF other bytes")
    s = _services(tmp_path, [spec], production=True)
    with pytest.raises(LS.LaneServiceError, match="is not the bound"):
        s.start(bound_env)


def test_tree_digest_is_content_exact(tmp_path):
    d = tmp_path / "t"
    (d / "a b").mkdir(parents=True)
    (d / "a b" / "f.py").write_text("x")
    one = LS.tree_sha256(d)
    assert LS.tree_sha256(d) == one
    (d / "a b" / "f.py").chmod(0o755)
    two = LS.tree_sha256(d)
    assert two != one  # execute bit
    (d / "link").symlink_to("a b")
    assert LS.tree_sha256(d) != two  # symlinks count, not followed
    (d / "empty").mkdir()
    assert LS.tree_sha256(d) not in (one, two)


# ------------------------------------------------------------------------------- add. 86 N8

def test_n8_commands_are_admitted_against_their_real_channel_share(tmp_path):
    from r1.c3 import b4f_guards as G
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed(output()))
    half = G.RELEASE_CALL_BOUND_SECONDS / 2.0

    def build(p, f):
        release = {"primary": {"kind": "command", "argv": ["true"], "timeout_s": p},
                   "fallback": {"kind": "command", "argv": ["true"], "timeout_s": f}}
        return wrapper_mod.B4FJobWrapper(
            _wrapper_config(tmp_path, session, lane_services=[_prod(_spec(tmp_path))], release=release),
            arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)

    build(half - LS.RELEASE_STOP_BOUND_S, half)
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="primary"):
        build(half - LS.RELEASE_STOP_BOUND_S + 0.5, half)
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="fallback"):
        build(half - LS.RELEASE_STOP_BOUND_S, half + 0.5)


def test_n8_a_slow_failed_stop_leaves_the_fallback_its_whole_share(tmp_path, monkeypatch):
    from r1.c3 import bc_lease_guard as BG
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", U[6])
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed(output()))
    specs = [_prod(_spec(tmp_path))]
    seen = {}

    def primary(u, r):
        seen["primary_at"] = time.monotonic()
        return {"released": True}

    def fallback(u, r):
        seen["fallback_at"] = time.monotonic()
        return {"released": True}

    w = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session, lane_services=specs),
        release_primary=primary, release_fallback=fallback,
        arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    w.lane_services = _services(tmp_path, specs)
    w.lane_services.start(U[6])
    stops = []

    def slow_failed_stop():
        stops.append(time.monotonic())
        time.sleep(0.3)
        raise LS.LaneServiceError("lane services not verified stopped: ['proposer']")

    monkeypatch.setattr(w.lane_services, "stop_for_release", slow_failed_stop)
    t0 = time.monotonic()
    out = BG.bounded_release_callbacks(w.release_primary, w.release_fallback, "u", "deadman", timeout_s=2.0)
    assert len(stops) == 1  # the stop ran once, in the primary channel only
    assert out["released"] is False  # neither channel may confirm while the service runs
    assert out["primary"]["value"]["lane_services_stop"]["ok"] is False
    assert out["fallback"]["value"]["lane_services_running"] == ["proposer"]
    assert seen["primary_at"] - stops[0] >= 0.3  # the primary command ran after the slow stop
    assert seen["fallback_at"] - t0 < 1.0  # the fallback started inside its own half (1 s of 2) ...
    assert out["fallback"]["stalled"] is False and out["fallback"]["timeout_s"] >= 1.0  # ... in full
    monkeypatch.undo()
    w.lane_services.stop()
    assert w.release_fallback("u", "r")["released"] is True  # all stopped: the fallback may confirm
