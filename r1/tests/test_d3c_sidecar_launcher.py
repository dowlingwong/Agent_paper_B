"""Desk-only launcher checks. No CUDA, checkpoint, endpoint or host access."""
import hashlib
import json
import os
from pathlib import Path
import socket
import threading
from types import SimpleNamespace

import pytest

from tools import d3c_sidecar_launcher as L


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@pytest.fixture
def world(tmp_path, monkeypatch):
    paper = Path(__file__).resolve().parents[2]
    args = SimpleNamespace(launch=tmp_path/"launch", runtime=tmp_path/"runtime",
                           paper=paper, record=tmp_path/"intent", owner="a"*64)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        args.port = sock.getsockname()[1]
    command = ["python", "-I", "-B", L.__file__, "--owner", args.owner]
    manifest = paper/"docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json"
    frozen = json.loads(manifest.read_bytes())
    pins = dict(sidecar=sha(L.__file__), arms_frozen_record=frozen["arms_frozen_record"]["sha256"],
                a5_model=frozen["a5"]["composite_digest"])
    host = socket.gethostname()
    worker = dict(host=host, gpu_uuid=L.GPU, required_mib=8192)
    lease = tmp_path.resolve()/"gpu0.lock"
    lease.touch()
    monkeypatch.setattr(L, "LEASE", str(lease))
    monkeypatch.setattr(L, "PROC", tmp_path/"proc")
    parent = os.getppid()
    proc = L.PROC/str(parent)
    (proc/"fd").mkdir(parents=True)
    (proc/"fd/8").symlink_to(lease)
    (proc/"fdinfo").mkdir()
    st = lease.stat()
    dev = f"{os.major(st.st_dev):02x}:{os.minor(st.st_dev):02x}:{st.st_ino}"
    lock = proc/"fdinfo/8"
    lock.write_text(f"lock: 1: FLOCK ADVISORY WRITE {parent} {dev} 0 EOF\n")
    placement = dict(schema="r1_d3c_sidecar_request/v1", mode="beside_worker", host=host,
                     worker_gpu_uuid=L.GPU, sidecar_gpu_uuid=L.GPU, endpoint_gpu_uuid=L.GPU,
                     deployment_digest=pins["a5_model"], lease_path=L.LEASE,
                     max_foreign_processes=0, required_worker_mib=8192,
                     required_sidecar_mib=9360, headroom_mib=2048)
    runtime = dict(schema="d3c_smoke_runtime/v1", placement=placement,
                   sidecar_command=command, sidecar_runtime_path=L.__file__, lease_paths=[L.LEASE],
                   sidecar_url=f"http://127.0.0.1:{args.port}", a5_manifest_path=str(manifest),
                   arms_record_path=str(paper/frozen["arms_frozen_record"]["path"]),
                   a5_host_config=str(paper/"r1/scripts/configs/trackp_ada_v1.json"),
                   a5_artifacts="fixture", a5_base="fixture-base")
    args.runtime.write_text(json.dumps(runtime))
    spec = dict(schema="r1_d3c_launch/v1", stage="d3c_smoke", paper_commit=L.PAPER,
                harness_commit=L.HARNESS, pins=pins, worker=worker,
                notes=dict(smoke_runtime_sha256=sha(args.runtime)))
    args.launch.write_text(json.dumps(spec))
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", L.GPU)
    observed = dict(card=f"{L.GPU}, 24564, 19600", apps="")
    def query(cmd, **kwargs):
        assert cmd[:3] == ["nvidia-smi", "-i", L.GPU]
        return observed["apps" if "compute-apps" in cmd[3] else "card"]
    monkeypatch.setattr(L.subprocess, "check_output", query)
    return SimpleNamespace(**locals())


def test_launch_bindings(world):
    w = world
    assert L.verify(w.args, w.command) == (w.spec, w.runtime)
    with pytest.raises(ValueError):
        L.verify(w.args, w.command + ["extra"])
    w.args.runtime.write_bytes(w.args.runtime.read_bytes() + b" ")
    with pytest.raises(ValueError, match="pin mismatch"):
        L.verify(w.args, w.command)


@pytest.mark.parametrize("key", ["sidecar", "a5_model", "arms_frozen_record"])
def test_drift(world, key):
    world.pins[key] = "0"*64
    world.args.launch.write_text(json.dumps(world.spec))
    with pytest.raises(ValueError):
        L.verify(world.args, world.command)


@pytest.mark.parametrize("key", ["a5_manifest_path", "a5_host_config", "arms_record_path",
                                 "sidecar_runtime_path", "sidecar_url"])
def test_resealed_runtime_cannot_override(world, key):
    w = world
    w.runtime[key] = str(w.args.launch)
    w.args.runtime.write_text(json.dumps(w.runtime))
    w.spec["notes"]["smoke_runtime_sha256"] = sha(w.args.runtime)
    w.args.launch.write_text(json.dumps(w.spec))
    with pytest.raises(ValueError):
        L.verify(w.args, w.command)


@pytest.mark.parametrize("fault", ["uuid", "host", "mode", "foreign", "free", "unknown", "gpu",
                                   "env", "lease", "reserve", "enabled"])
def test_placement(world, fault, monkeypatch):
    w = world
    assert L.admit(w.placement, w.worker, w.parent)["free_mib"] == 19600
    if fault == "uuid":
        w.placement["endpoint_gpu_uuid"] = "other"
    elif fault == "host":
        w.placement["host"] = "other"
    elif fault == "mode":
        w.placement["mode"] = "fixed_card"
    elif fault == "foreign":
        w.observed["apps"] = f"{L.GPU}, 123, 1"
    elif fault == "free":
        w.observed["card"] = f"{L.GPU}, 24564, 19599"
    elif fault == "unknown":
        w.observed["apps"] = f"{L.GPU}, 123, [N/A]"
    elif fault == "gpu":
        w.observed["card"] = "other, 24564, 19600"
    elif fault == "env":
        monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "0")
    elif fault == "lease":
        w.lock.write_text("")
    elif fault == "reserve":
        w.placement["required_worker_mib"] = 1
    else:
        w.placement["max_foreign_processes"] = 1
    with pytest.raises(ValueError):
        L.admit(w.placement, w.worker, w.parent)


def test_lifecycle_and_exclusive_intent(world):
    w = world
    calls = []
    stop = threading.Event()
    def bind(record, digest, artifacts, **kw):
        assert digest == sha(record) and artifacts == "fixture" and kw["base"] == "fixture-base"
        calls.append("bind")
        return SimpleNamespace(digest=w.pins["a5_model"])
    def start(host, port):
        assert (host, port) == ("127.0.0.1", w.args.port)
        calls.append("start")
        return w.runtime["sidecar_url"]
    def serve(dep):
        assert w.args.record.exists()
        calls.append("serve")
        return SimpleNamespace(digest=dep.digest, start=start, stop=lambda: calls.append("stop"))
    module = SimpleNamespace(REPO_ROOT=w.paper, bind_d3c_a5=bind, serve=serve,
                             check_health=lambda dep, url: stop.set())
    args = w.args, w.command, w.spec, w.runtime, module, stop
    L.run(*args)
    assert calls == ["bind", "serve", "start", "stop"]
    intent = json.loads(w.args.record.read_text())
    assert intent["pid"] == os.getpid() and intent["gpu_uuid"] == L.GPU
    assert intent["command"] == w.command and intent["owner"] == w.args.owner
    with pytest.raises(FileExistsError):
        L.run(*args)
    assert calls.count("serve") == 1


def test_wrong_owner_and_occupied_port(world):
    w = world
    w.args.owner = "0"*64
    with pytest.raises(ValueError, match="ownership"):
        L.verify(w.args, w.command)
    w.args.owner = "a"*64
    with socket.socket() as busy:
        busy.bind(("127.0.0.1", w.args.port))
        busy.listen()
        module = SimpleNamespace(REPO_ROOT=w.paper, bind_d3c_a5=lambda *a, **k:
                                 SimpleNamespace(digest=w.pins["a5_model"]))
        with pytest.raises(OSError):
            L.run(w.args, w.command, w.spec, w.runtime, module, threading.Event())
        assert not w.args.record.exists()
