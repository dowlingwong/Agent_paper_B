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
    specs = [_spec(tmp_path, "proposer"), _spec(tmp_path, "sidecar_K"), _spec(tmp_path, "sidecar_P")]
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
        _wrapper_config(tmp_path, session, lane_services=[_spec(tmp_path, mode="exit")]),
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
