"""Desk-only launcher checks. No CUDA, checkpoint, endpoint or host access.

Adapted for the route-1 RT-1 launcher: neither the paper commit nor the
harness commit is a constant. Both are read from the hash-bound launch spec
and checked against the live checkout HEAD.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import threading
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
LAUNCHER = (ROOT / "docs/r1/reports/20261214-10-consolidated/evidence/"
            "d3c_sidecar_launcher.py")
LAUNCHER_SHA256 = "feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c"
# Any 40-hex commit passes verify(); main() checks it against the live HEAD.
PAPER_COMMIT = "c2bdf9aa8d2b6072f76d903c53140727d22e0ed5"
HARNESS_COMMIT = "51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09"
MANIFEST = ROOT / "docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json"

_spec = importlib.util.spec_from_file_location("d3c_sidecar_launcher", LAUNCHER)
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def test_launcher_pin_is_the_reviewed_route1_rt1_revision():
    assert L.__file__ == str(LAUNCHER)
    assert sha(LAUNCHER) == LAUNCHER_SHA256


@pytest.fixture
def world(tmp_path, monkeypatch):
    paper = ROOT
    args = SimpleNamespace(launch=tmp_path/"launch", runtime=tmp_path/"runtime",
                           paper=paper, record=tmp_path/"intent", owner="a"*64)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        args.port = sock.getsockname()[1]
    command = ["python", "-I", "-B", L.__file__, "--owner", args.owner]
    frozen = json.loads(MANIFEST.read_bytes())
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
                   sidecar_url=f"http://127.0.0.1:{args.port}", a5_manifest_path=str(MANIFEST),
                   arms_record_path=str(paper/frozen["arms_frozen_record"]["path"]),
                   a5_host_config=str(paper/"r1/scripts/configs/trackp_ada_v1.json"),
                   a5_artifacts="fixture", a5_base="fixture-base")
    args.runtime.write_text(json.dumps(runtime))
    spec = dict(schema="r1_d3c_launch/v1", stage="d3c_smoke", paper_commit=PAPER_COMMIT,
                harness_commit=HARNESS_COMMIT, pins=pins, worker=worker,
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


def test_verify_rejects_bad_paper_commit_shape(world):
    w = world
    w.spec["paper_commit"] = "not-a-commit"
    w.args.launch.write_text(json.dumps(w.spec))
    with pytest.raises(ValueError, match="wrong launch"):
        L.verify(w.args, w.command)


def test_verify_rejects_bad_harness_commit_shape(world):
    w = world
    w.spec["harness_commit"] = "not-a-commit"
    w.args.launch.write_text(json.dumps(w.spec))
    with pytest.raises(ValueError, match="wrong launch"):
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


def test_main_refuses_commit_head_mismatch(tmp_path):
    """The launcher's own main() rejects a spec commit that is not the live HEAD."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    paper = ROOT
    frozen = json.loads(MANIFEST.read_bytes())
    owner = "a" * 64
    launch = tmp_path / "launch.json"
    runtime = tmp_path / "runtime.json"
    record = tmp_path / "intent.json"
    probe = subprocess.check_output(
        [sys.executable, "-I", "-B", "-c", "import sys,json;print(json.dumps(sys.orig_argv))"],
        text=True)
    real_python = json.loads(probe)[0]
    command = [real_python, "-I", "-B", str(LAUNCHER),
               "--launch", str(launch), "--runtime", str(runtime),
               "--paper", str(paper), "--record", str(record),
               "--owner", owner, "--port", str(port)]
    rt = dict(
        schema="d3c_smoke_runtime/v1",
        placement=dict(deployment_digest=frozen["a5"]["composite_digest"]),
        sidecar_command=command, sidecar_runtime_path=str(LAUNCHER),
        lease_paths=[L.LEASE], sidecar_url=f"http://127.0.0.1:{port}",
        a5_manifest_path=str(MANIFEST),
        arms_record_path=str(paper / frozen["arms_frozen_record"]["path"]),
        a5_host_config=str(paper / "r1/scripts/configs/trackp_ada_v1.json"),
        a5_artifacts="fixture", a5_base="fixture-base", harness_root=str(paper))
    runtime.write_text(json.dumps(rt))
    spec = dict(
        schema="r1_d3c_launch/v1", stage="d3c_smoke",
        paper_commit="0" * 40, harness_commit=HARNESS_COMMIT,
        pins=dict(sidecar=sha(LAUNCHER),
                  arms_frozen_record=frozen["arms_frozen_record"]["sha256"],
                  a5_model=frozen["a5"]["composite_digest"]),
        worker=dict(host=socket.gethostname(), gpu_uuid=L.GPU, required_mib=8192),
        notes=dict(smoke_runtime_sha256=sha(runtime)))
    launch.write_text(json.dumps(spec))
    proc = subprocess.run(command, capture_output=True, text=True, timeout=120)
    assert proc.returncode != 0, (proc.stdout, proc.stderr)
    assert "wrong launch checkout" in proc.stderr, proc.stderr
    assert not record.exists()


def _clean_git_repo(path, *, files=None):
    path.mkdir(parents=True)
    (path / "README.md").write_text("synthetic fixture\n", encoding="utf-8")
    for relative, source in (files or {}).items():
        target = path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(Path(source).read_bytes())
    for args in (["init", "-q"], ["config", "user.email", "d3c-test@example.invalid"],
                 ["config", "user.name", "d3c-test"], ["add", "."],
                 ["commit", "-q", "-m", "synthetic fixture"]):
        subprocess.check_call(["git", "-C", str(path), *args])
    return subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"],
                                   text=True).strip()


def test_main_refuses_harness_head_mismatch(tmp_path):
    """main() rejects a harness HEAD that differs from the spec harness commit."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    frozen = json.loads(MANIFEST.read_bytes())
    paper = tmp_path / "paper"
    paper_head = _clean_git_repo(paper, files={rel: ROOT / rel for rel in frozen["code"]})
    harness = tmp_path / "harness"
    _clean_git_repo(harness)
    owner = "a" * 64
    launch = tmp_path / "launch-harness.json"
    runtime = tmp_path / "runtime-harness.json"
    record = tmp_path / "intent-harness.json"
    probe = subprocess.check_output(
        [sys.executable, "-I", "-B", "-c", "import sys,json;print(json.dumps(sys.orig_argv))"],
        text=True)
    real_python = json.loads(probe)[0]
    command = [real_python, "-I", "-B", str(LAUNCHER),
               "--launch", str(launch), "--runtime", str(runtime),
               "--paper", str(paper), "--record", str(record),
               "--owner", owner, "--port", str(port)]
    rt = dict(
        schema="d3c_smoke_runtime/v1",
        placement=dict(deployment_digest=frozen["a5"]["composite_digest"]),
        sidecar_command=command, sidecar_runtime_path=str(LAUNCHER),
        lease_paths=[L.LEASE], sidecar_url=f"http://127.0.0.1:{port}",
        a5_manifest_path=str(MANIFEST),
        arms_record_path=str(ROOT / frozen["arms_frozen_record"]["path"]),
        a5_host_config=str(ROOT / "r1/scripts/configs/trackp_ada_v1.json"),
        a5_artifacts="fixture", a5_base="fixture-base", harness_root=str(harness))
    runtime.write_text(json.dumps(rt))
    spec = dict(
        schema="r1_d3c_launch/v1", stage="d3c_smoke",
        paper_commit=paper_head, harness_commit=HARNESS_COMMIT,
        pins=dict(sidecar=sha(LAUNCHER),
                  arms_frozen_record=frozen["arms_frozen_record"]["sha256"],
                  a5_model=frozen["a5"]["composite_digest"]),
        worker=dict(host=socket.gethostname(), gpu_uuid=L.GPU, required_mib=8192),
        notes=dict(smoke_runtime_sha256=sha(runtime)))
    launch.write_text(json.dumps(spec))
    proc = subprocess.run(command, capture_output=True, text=True, timeout=120)
    assert proc.returncode != 0, (proc.stdout, proc.stderr)
    assert "wrong launch checkout" in proc.stderr, proc.stderr
    assert not record.exists()
