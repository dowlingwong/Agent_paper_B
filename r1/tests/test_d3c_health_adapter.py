"""Loopback HTTP only. Synthetic listener, process, lease and GPU."""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import threading
from types import SimpleNamespace

import pytest

from tools import d3c_health_adapter as A
from r1.c3 import d3c_smoke as S

GPU = "GPU-12345678-1234-1234-1234-123456789abc"
PID = 321


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        data = self.server.health if self.path == "/health" else b'{"data":[{"id":"fixture"}]}'
        self.send_response(self.server.code)
        for key, value in getattr(self.server, "framing", [("Content-Length", str(len(data)))]):
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.headers.get("Transfer-Encoding") == "chunked":
            data = bytearray()
            while size := int(self.rfile.readline(), 16):
                data.extend(self.rfile.read(size))
                self.rfile.read(2)
            self.rfile.read(2)
        else:
            data = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.request_seen = (self.path, self.headers["Content-Type"], bytes(data))
        self.send_response(201)
        self.send_header("Transfer-Encoding", "chunked")
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        self.wfile.write(b"4\r\nabc\n\r\n")
        if self.server.resume.wait(5):
            self.wfile.write(b"3\r\nxyz\r\n0\r\n\r\n")


@contextmanager
def serve(handler):
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


@pytest.fixture
def site(tmp_path, monkeypatch):
    with serve(Fake) as upstream, serve(A.Handler) as proxy:
        upstream.health, upstream.code = b'{"status":"ok"}', 200
        upstream.resume = threading.Event()
        monkeypatch.setattr(A, "UPSTREAM", upstream.server_address)
        proc = tmp_path / "proc"
        monkeypatch.setattr(A, "PROC", proc)
        (proc / "net").mkdir(parents=True)
        tcp = proc / "net/tcp"
        tcp.write_text(f"header\n0: 0100007F:{upstream.server_port:04X} peer 0A q t r u 0 128\n")
        pid = proc / str(PID)
        (pid / "fd").mkdir(parents=True)
        (pid / "fdinfo").mkdir()
        (pid / "stat").write_text(f"{PID} (llama-server) S " + "0 " * 18 + "222")
        (pid / "exe").symlink_to("/opt/llama-server")
        (pid / "fd/7").symlink_to("socket:[128]")
        lease = tmp_path.resolve() / "gpu0.lock"
        lease.touch()
        (pid / "fd/9").symlink_to(lease)
        st = lease.stat()
        dev = f"{os.major(st.st_dev):02x}:{os.minor(st.st_dev):02x}:{st.st_ino}"
        lock = pid / "fdinfo/9"
        lock.write_text(f"lock: 1: FLOCK ADVISORY WRITE {PID} {dev} 0 EOF\n")
        smi = tmp_path / "nvidia-smi"
        smi.write_text(f"#!/bin/sh\necho '{PID}, {GPU}'\n")
        smi.chmod(0o700)
        monkeypatch.setenv("PATH", str(tmp_path))
        proxy.pid, proxy.lease = PID, lease
        yield SimpleNamespace(proxy=proxy, server=upstream, lease=lease, lock=lock, smi=smi,
                              tcp=tcp, pid=pid, url=f"http://127.0.0.1:{proxy.server_port}/v1")


def request(site, path="/health"):
    conn = http.client.HTTPConnection(*site.proxy.server_address, timeout=5)
    try:
        conn.request("GET", path)
        with conn.getresponse() as r:
            return r.status, r.read()
    finally:
        conn.close()


def test_driver_real_health_and_models(site, tmp_path):
    identifier = dict(model="fixture", model_file_sha256="a"*64, server_build_sha256="b"*64)
    runtime = {"proposer": {"base_url": site.url}}
    spec = SimpleNamespace(gpu_models={S.N.SMOKE_NODE: "RTX 4090"}, worker={"gpu_uuid": "other"})

    def pin(key, record):
        path = tmp_path / (key + ".json")
        path.write_text(json.dumps(record))
        runtime[key + "_path"] = str(path)
        runtime[key + "_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()

    pin("proposer_identity", identifier)
    att = dict(schema=S.PROPOSER_ATTESTATION_SCHEMA, host="TASL-7", gpu_uuid=GPU,
               gpu_model="RTX 4090", base_url=site.url, lease_path=str(site.lease),
               lease_held=True, pid=PID, model_file_sha256="a"*64, server_build_sha256="b"*64,
               observed_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    pin("proposer_attestation", att)
    assert S._validate_live_proposer(runtime, spec)["health"] == "ok"
    for patch in (dict(pid=PID+1), dict(gpu_uuid=GPU[:-1]+"e"), dict(lease_path="/wrong")):
        pin("proposer_attestation", dict(att, **patch))
        with pytest.raises(S.SmokeStop, match="health identity differs"):
            S._validate_live_proposer(runtime, spec)


@pytest.mark.parametrize("fault", ["wrong_pid", "socket", "listener", "exe", "lock", "inode",
                                   "shared", "uuid", "multiple", "smi", "status", "code", "json"])
def test_health_fresh_and_closed(site, fault):
    assert request(site)[0] == 200
    if fault == "wrong_pid":
        site.proxy.pid += 1
    elif fault == "socket":
        (site.pid / "fd/7").rename(site.pid / "old")
    elif fault == "listener":
        site.tcp.write_text(site.tcp.read_text() * 2)
    elif fault == "exe":
        (site.pid / "exe").rename(site.pid / "old")
    elif fault == "lock":
        site.lock.write_text("")
    elif fault == "inode":
        site.lock.write_text(site.lock.read_text().replace(" 0 EOF", "9 0 EOF"))
    elif fault == "shared":
        site.lock.write_text(site.lock.read_text().replace("WRITE", "READ"))
    elif fault == "uuid":
        site.smi.write_text("#!/bin/sh\necho '321, unavailable'\n")
    elif fault == "multiple":
        site.smi.write_text(site.smi.read_text() * 2)
    elif fault == "smi":
        site.smi.write_text("#!/bin/sh\nexit 1\n")
    elif fault == "status":
        site.server.health = b'{"status":"loading"}'
    elif fault == "code":
        site.server.code = 500
    else:
        site.server.health = b"bad"
    assert request(site)[0] == 503


@pytest.mark.parametrize("chunked", [True, False])
def test_binary_and_streaming(site, chunked):
    body = b"\x00\xff\n" * 50000
    path = "/v1/chat/completions?q=%2B"
    conn = http.client.HTTPConnection(*site.proxy.server_address, timeout=3)
    conn.request("POST", path, iter([body[:2], body[2:]]) if chunked else body,
                 {"Content-Type": "application/octet-stream"}, encode_chunked=chunked)
    with conn.getresponse() as r:
        assert r.status == 201 and r.getheader("Content-Type") == "text/event-stream"
        assert r.read(4) == b"abc\n"
        assert site.server.request_seen == (path, "application/octet-stream", body)
        site.server.resume.set()
        assert r.read() == b"xyz"
    conn.close()
    assert request(site, "/other")[0] == 404


def test_identity_changes_during_probe(site, monkeypatch):
    uuids = iter((GPU, GPU[:-1] + "f"))
    monkeypatch.setattr(A, "gpu", lambda pid: next(uuids))
    assert request(site)[0] == 503


def test_reject_ambiguous_status(site):
    site.server.health = b'{"status":"error","status":"ok"}'
    assert request(site)[0] == 503


@pytest.mark.parametrize("framing", [
    [("Content-Length", "99")],
    [("Content-Length", "15"), ("Content-Length", "15")],
    [("Content-Length", "invalid")],
    [("Content-Length", "15"), ("Transfer-Encoding", "chunked")],
    [("Transfer-Encoding", "identity")],
    [("Transfer-Encoding", "chunked"), ("Transfer-Encoding", "chunked")],
])
def test_bad_health_framing(site, framing):
    site.server.framing = framing
    assert request(site)[0] == 503
