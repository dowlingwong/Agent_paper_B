#!/usr/bin/env python3
"""CPU-only stub regression for compute/20261219-75 addendum 20 instrumentation fixes.

Uses the published r1/c3/serve.py (from origin/main 4c4c03ac3), a tiny stub model,
the real ThreadingHTTPServer serving path, and the fixed replay75 client.
"""
from __future__ import annotations
import concurrent.futures
import hashlib
import importlib.util
import json
import shutil
import sys
import tempfile
import threading
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVE_PY = HERE / "test_inputs" / "serve.py"
PROFILE_CALLS = []


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def make_package(name):
    mod = types.ModuleType(name)
    mod.__path__ = []
    sys.modules[name] = mod
    return mod


class StubParam:
    def __init__(self, numel, dtype="float32", device="cpu"):
        self._numel = int(numel)
        self.dtype = dtype
        self.device = device

    def numel(self):
        return self._numel


class StubLeaf:
    def __init__(self, name, params=(), buffers=()):
        self._name = name
        self._params = list(params)
        self._buffers = list(buffers)

    def children(self):
        return iter(())

    def modules(self):
        yield self

    def parameters(self, recurse=False):
        return iter(self._params)

    def buffers(self, recurse=False):
        return iter(self._buffers)


class StubRoot:
    def __init__(self, children):
        self._children = list(children)

    def children(self):
        return iter(self._children)

    def modules(self):
        yield self
        for c in self._children:
            yield from c.modules()

    def named_parameters(self):
        for i, child in enumerate(self._children):
            for j, p in enumerate(child.parameters()):
                yield f"child{i}.param{j}", p

    def named_buffers(self):
        for i, child in enumerate(self._children):
            for j, p in enumerate(child.buffers()):
                yield f"child{i}.buffer{j}", p


class FakeEvent:
    def __init__(self, key, count, cpu, dev, device_type):
        self.key, self.count = key, count
        self.self_cpu_time_total, self.self_device_time_total = cpu, dev
        self.device_type = device_type


class FakeProfile:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.enter_thread = None
        self.exit_thread = None
        self.closed = False
        PROFILE_CALLS.append(self)

    def __enter__(self):
        self.enter_thread = threading.get_ident()
        return self

    def __exit__(self, *exc):
        self.exit_thread = threading.get_ident()
        self.closed = True
        return False

    def key_averages(self):
        return [FakeEvent("aten::matmul", 1, 0.1, 0.0, "DeviceType.CPU"),
                FakeEvent("stub_cuda_kernel", 2, 0.0, 1.0, "DeviceType.CUDA")]


class FakeProfilerActivity:
    CPU = "CPU"
    CUDA = "CUDA"


class FakeProfiler:
    ProfilerActivity = FakeProfilerActivity
    profile = FakeProfile


class FakeCuda:
    @staticmethod
    def is_available():
        return True

    @staticmethod
    def device_count():
        return 1

    @staticmethod
    def get_device_name(i):
        return "stub-cpu"

    @staticmethod
    def memory_allocated():
        return 0

    @staticmethod
    def memory_reserved():
        return 0

    @staticmethod
    def max_memory_allocated():
        return 0

    @staticmethod
    def max_memory_reserved():
        return 0

    @staticmethod
    def synchronize():
        return None


def install_stubs(serve_mod):
    r1pkg = make_package("r1")
    c3pkg = make_package("r1.c3")
    r1pkg.c3 = c3pkg
    c3pkg.serve = serve_mod
    ag = types.ModuleType("r1.c3.analysis_guard")
    ag.refuse_sealed = lambda *a, **k: None
    sys.modules["r1.c3.analysis_guard"] = ag
    sys.modules["r1.c3"].analysis_guard = ag

    torch_mod = types.ModuleType("torch")
    torch_mod.__version__ = "stub-2.6-cpu"
    torch_mod.cuda = FakeCuda()
    torch_mod.profiler = FakeProfiler()
    sys.modules["torch"] = torch_mod

    class StubFrozenA5Loader:
        def __init__(self):
            pass

        def _build(self, spec):
            return StubRoot([
                StubLeaf("Linear", [StubParam(128), StubParam(32)], [StubParam(32)]),
                StubLeaf("LayerNorm", [StubParam(32)]),
            ])

        def load(self, pin):
            model = self._build(dict(pin.model or {}))
            call = {"n": 0}
            lock = threading.Lock()

            def predict(row):
                with lock:
                    call["n"] += 1
                time.sleep(0.004)
                return [1.0 / 12.0] * 12

            self._stub_model = model
            return predict

    learned = types.ModuleType("r1.c3.d3.learned")
    learned.FrozenA5Loader = StubFrozenA5Loader
    d3pkg = make_package("r1.c3.d3")
    sys.modules["r1.c3.d3.learned"] = learned
    d3pkg.learned = learned

    class FakeDep:
        def __init__(self, pin):
            self.pin = pin
            self.digest = pin.digest
            self.version = "stub/version"

    class FakeSidecarAPI:
        @staticmethod
        def bind_d3c_a5(**kwargs):
            return FakeDep(make_pin())

        @staticmethod
        def serve(dep, loader=None):
            return serve_mod.Sidecar(dep.pin, loader)

    C = types.ModuleType("r1.c3.d3c_sidecar")
    C.bind_d3c_a5 = FakeSidecarAPI.bind_d3c_a5
    C.serve = FakeSidecarAPI.serve
    sys.modules["r1.c3.d3c_sidecar"] = C
    sys.modules["r1.c3"].d3c_sidecar = C


def make_pin():
    serve_mod = sys.modules["r1.c3.serve"]
    tmp = Path(tempfile.mkdtemp(prefix="pbc75_pin_"))
    files = {}
    for name, data in (("adapter", b"stub adapter\n"), ("head", b"stub head\n"), ("manifest", b"{}\n")):
        p = tmp / f"{name}.bin"
        p.write_bytes(data)
        files[name] = {"path": str(p), "sha256": hashlib.sha256(data).hexdigest()}
    return serve_mod.Pin(name="A5", base="stub@0", files=files,
                         model={"family": "kev", "base_path": "stub", "head_form": "softmax12", "dtype": "float32"})


def main():
    root = Path(tempfile.mkdtemp(prefix="pbc75_cpu_"))
    shutil.copy2(HERE / "replay_fixture.json", root / "replay_fixture.json")
    (root / "receipt").mkdir()
    serve_mod = load_module("r1.c3.serve", SERVE_PY)
    install_stubs(serve_mod)
    sys.path.insert(0, str(HERE))
    sidecar_qual = load_module("sidecar_qual_cpu_test", HERE / "sidecar_qual.py")
    replay75 = load_module("replay75_cpu_test", HERE / "replay75.py")
    fixture = json.loads((HERE / "replay_fixture.json").read_text())
    steps = fixture["steps"]
    dep = sidecar_qual.C.bind_d3c_a5()
    placement_path = root / "receipt" / "placement_cpu_stub.json"
    sidecar, recorder, loader = sidecar_qual.build_and_start(
        dep, root, 0, placement_path, expected_digest=dep.digest, install_signals=False)
    port = sidecar.server.server_address[1]
    replay75.IWD = root
    replay75.OUT = root / "receipt"
    replay75.SIDECAR_PORT = port
    replay75.SIDECAR_DIGEST = dep.digest
    replay75.MODE["name"] = "cpu_stub"
    replay75.DATA["http_exchanges"] = []
    replay75.DATA["request_failures"] = []

    got = [replay75.call_sidecar(step, step_index=i) for i, step in enumerate(steps)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(replay75.call_sidecar, steps[0], 0)
        f2 = pool.submit(replay75.call_sidecar, steps[0], 0)
        pair = [f1.result(), f2.result()]
    assert len(got) == 8 and len(pair) == 2
    for v in got + pair:
        assert len(v["probs"]) == 12 and abs(sum(v["probs"]) - 1.0) < 1e-9
        assert v["digest"] == dep.digest

    sidecar.stop()
    placement = json.loads(placement_path.read_text())
    exchanges = replay75.DATA["http_exchanges"]
    assert len(exchanges) == 10, len(exchanges)
    for ex in exchanges:
        assert ex["service"] == "sidecar" and ex["status"] == 200 and ex["ok"] is True, ex
        assert ex["body"] and len(ex["body"].encode()) <= 4096, ex
        assert ex["exception_chain"] == [], ex
    assert placement["environment"]["main_thread_ident"] == threading.get_ident()
    pc = placement["placement_check"]
    assert pc["thread_ident"] == placement["environment"]["main_thread_ident"]
    assert pc["profiler_closed_before_start"] is True
    assert placement["serving"]["profiler_used"] is False
    assert placement["serving"]["profiler_end_before_server_start"] is True
    assert pc["result"]["probs_len"] == 12 and pc["result"]["probs_finite"] is True
    assert pc["cuda_event_count"] == 1 and pc["operator_event_total"] == 2
    assert placement["model"]["parameter_buffer_counts_by_device"] == {"cpu": 224}
    assert len(PROFILE_CALLS) == 1
    assert PROFILE_CALLS[0].closed and PROFILE_CALLS[0].enter_thread == PROFILE_CALLS[0].exit_thread
    assert len(placement["requests"]) == 10
    assert all(r["ok"] for r in placement["requests"])
    assert all(r["thread_ident"] != placement["environment"]["main_thread_ident"] for r in placement["requests"])
    assert all("profiler" not in r and "probs" not in r for r in placement["requests"])
    # serving wrapper recorded only memory/thread fields
    allowed = {"index", "thread_ident", "thread_native_id", "thread_name", "cuda_memory_before",
               "cuda_memory_after", "seconds", "ok", "started", "finished"}
    assert all(set(r) <= allowed for r in placement["requests"]), [set(r) for r in placement["requests"]]

    # failure path: HTTP 500 body + exception chain recorded, no retry
    class FailOnSixth:
        def __init__(self):
            self.n = 0
            self.lock = threading.Lock()

        def load(self, pin):
            def predict(row):
                with self.lock:
                    self.n += 1
                    n = self.n
                if n == 6:
                    raise ValueError("STUB_FAILURE_MARKER_6")
                return [1.0 / 12.0] * 12
            return predict

    fail_loader = FailOnSixth()
    fail_sidecar = serve_mod.Sidecar(make_pin(), fail_loader)
    fail_url = fail_sidecar.start("127.0.0.1", 0)
    fail_port = fail_sidecar.server.server_address[1]
    replay75.SIDECAR_PORT = fail_port
    replay75.SIDECAR_DIGEST = fail_sidecar.digest
    replay75.DATA["http_exchanges"] = []
    replay75.DATA["request_failures"] = []
    failure = None
    for i in range(6):
        try:
            replay75.call_sidecar(steps[i], step_index=i)
        except Exception as exc:
            failure = exc
            break
    fail_sidecar.stop()
    assert failure is not None, "expected failure on request 6"
    assert fail_loader.n == 6, fail_loader.n
    assert len(replay75.DATA["request_failures"]) == 1
    fr = replay75.DATA["request_failures"][0]
    assert fr["status"] == 500 and "STUB_FAILURE_MARKER_6" in fr["body"], fr
    assert fr["validation_exception_chain"] and fr["response_exception_chain"], fr
    assert "status=500" in str(failure) and "STUB_FAILURE_MARKER_6" in str(failure)
    assert len(replay75.DATA["http_exchanges"]) == 6
    assert len(replay75._body_text(b"x" * 5000)) == 4096
    print(json.dumps({
        "status": "PASS",
        "sequential_requests": 8,
        "concurrent_pair": 2,
        "exchange_records": len(exchanges),
        "all_status_200": all(e["status"] == 200 for e in exchanges),
        "placement_thread_ident_main": pc["thread_ident"] == placement["environment"]["main_thread_ident"],
        "serving_request_thread_different": all(r["thread_ident"] != placement["environment"]["main_thread_ident"] for r in placement["requests"]),
        "profiler_calls": len(PROFILE_CALLS),
        "profiler_closed_before_start": pc["profiler_closed_before_start"],
        "serving_profiler_used": placement["serving"]["profiler_used"],
        "failure_status": fr["status"],
        "failure_body": fr["body"][:200],
        "failure_sixth_call_no_retry": fail_loader.n,
        "body_truncation_4096": len(replay75._body_text(b"x" * 5000)) == 4096,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
