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
PREDICT_ROWS = []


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
                    PREDICT_ROWS.append(row)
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
    fixture_sha = hashlib.sha256((HERE / "replay_fixture.json").read_bytes()).hexdigest()
    assert fixture.get("schema") == "pbc_4f_a100_qualification_fixture/v2"
    assert replay75.FIXTURE_SHA == fixture_sha and sidecar_qual.FIXTURE_SHA == fixture_sha
    steps = fixture["steps"]
    assert all(s["sidecar_state_tokens"] <= 1024 for s in steps)
    assert all(s["sidecar_state"] != s["prompt"] for s in steps)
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
    replay75.DATA["sidecar_fallbacks"] = []

    got = [replay75.call_sidecar(step, step_index=i) for i, step in enumerate(steps)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(replay75.call_sidecar, steps[0], 0)
        f2 = pool.submit(replay75.call_sidecar, steps[0], 0)
        pair = [f1.result(), f2.result()]
    assert len(got) == 8 and len(pair) == 2
    for v in got + pair:
        assert len(v["probs"]) == 12 and abs(sum(v["probs"]) - 1.0) < 1e-9
        assert v["digest"] == dep.digest and not v.get("fallback")
    state_set = {s["sidecar_state"] for s in steps}
    assert len(PREDICT_ROWS) == 11, len(PREDICT_ROWS)  # 1 placement + 8 sequential + 2 concurrent
    assert PREDICT_ROWS[0]["prompt"]["state"] == steps[0]["sidecar_state"]
    assert all(r["prompt"]["state"] in state_set for r in PREDICT_ROWS)
    assert all(r["prompt"]["proposal"] in {s["sidecar_proposal"] for s in steps} for r in PREDICT_ROWS)
    assert all(r["prompt"]["state"] != steps[0]["prompt"] for r in PREDICT_ROWS)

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
    allowed = {"index", "thread_ident", "thread_native_id", "thread_name", "cuda_memory_before",
               "cuda_memory_after", "seconds", "ok", "started", "finished"}
    assert all(set(r) <= allowed for r in placement["requests"]), [set(r) for r in placement["requests"]]

    # non-200 sidecar path: production fallback (A1) logged/counted, status/body/exception chain
    # recorded, and the request is never retried.
    class FailOnSixth:
        def __init__(self, exc_factory):
            self.n = 0
            self.lock = threading.Lock()
            self.exc_factory = exc_factory

        def load(self, pin):
            def predict(row):
                with self.lock:
                    self.n += 1
                    n = self.n
                if n == 6:
                    raise self.exc_factory()
                return [1.0 / 12.0] * 12
            return predict

    fail_loader = FailOnSixth(lambda: ValueError("STUB_FAILURE_MARKER_6"))
    fail_sidecar = serve_mod.Sidecar(make_pin(), fail_loader)
    fail_sidecar.start("127.0.0.1", 0)
    fail_port = fail_sidecar.server.server_address[1]
    replay75.SIDECAR_PORT = fail_port
    replay75.SIDECAR_DIGEST = fail_sidecar.digest
    replay75.DATA["http_exchanges"] = []
    replay75.DATA["request_failures"] = []
    replay75.DATA["sidecar_fallbacks"] = []
    fail_results = []
    for i in range(6):
        fail_results.append(replay75.call_sidecar(steps[i], step_index=i))
    fail_sidecar.stop()
    assert fail_loader.n == 6, fail_loader.n  # no retry
    assert not replay75.DATA["request_failures"]
    assert len(replay75.DATA["sidecar_fallbacks"]) == 1
    fb = replay75.DATA["sidecar_fallbacks"][0]
    assert fb["error_class"] == "NonContextOverflowError" and fb["status"] == 500, fb
    assert "STUB_FAILURE_MARKER_6" in fb["body"], fb
    assert fb["exception_chain"] and fb["retry"] is False
    assert fail_results[5].get("fallback") is True and fail_results[5]["probs"] == steps[5]["a1_vector"]
    assert all(not r.get("fallback") for r in fail_results[:5])
    assert len(replay75.DATA["http_exchanges"]) == 6
    last_ex = replay75.DATA["http_exchanges"][-1]
    assert last_ex["status"] == 500 and "STUB_FAILURE_MARKER_6" in last_ex["body"]
    assert last_ex["exception_chain"]
    assert 1 / 8 > replay75.FALLBACK_STOP_SHARE  # one fallback in 8 > 1% production STOP

    # ContextOverflow classification (production fallback path; still >1% on 8 forecasts -> FAIL)
    class ContextOverflow(Exception):
        pass

    ctx_loader = FailOnSixth(lambda: ContextOverflow("state exceeds 1024 tokens: 1104"))
    ctx_sidecar = serve_mod.Sidecar(make_pin(), ctx_loader)
    ctx_sidecar.start("127.0.0.1", 0)
    replay75.SIDECAR_PORT = ctx_sidecar.server.server_address[1]
    replay75.SIDECAR_DIGEST = ctx_sidecar.digest
    replay75.DATA["http_exchanges"] = []
    replay75.DATA["request_failures"] = []
    replay75.DATA["sidecar_fallbacks"] = []
    ctx_results = [replay75.call_sidecar(steps[i], step_index=i) for i in range(6)]
    ctx_sidecar.stop()
    assert ctx_loader.n == 6
    assert len(replay75.DATA["sidecar_fallbacks"]) == 1
    assert replay75.DATA["sidecar_fallbacks"][0]["error_class"] == "ContextOverflow"
    assert ctx_results[5].get("fallback") is True and ctx_results[5]["fallback_class"] == "ContextOverflow"
    assert ctx_results[5]["probs"] == steps[5]["a1_vector"]

    assert len(replay75._body_text(b"x" * 5000)) == 4096
    print(json.dumps({
        "status": "PASS",
        "fixture_sha256": fixture_sha,
        "sidecar_state_source": "production serialize_view states (not T0 manager prompts)",
        "sequential_requests": 8,
        "concurrent_pair": 2,
        "exchange_records": len(exchanges),
        "all_status_200": all(e["status"] == 200 for e in exchanges),
        "placement_thread_ident_main": pc["thread_ident"] == placement["environment"]["main_thread_ident"],
        "serving_request_thread_different": all(r["thread_ident"] != placement["environment"]["main_thread_ident"] for r in placement["requests"]),
        "profiler_calls": len(PROFILE_CALLS),
        "profiler_closed_before_start": pc["profiler_closed_before_start"],
        "serving_profiler_used": placement["serving"]["profiler_used"],
        "non200_fallback_status": fb["status"],
        "non200_fallback_class": fb["error_class"],
        "non200_fallback_body": fb["body"][:200],
        "non200_no_retry_sixth_call": fail_loader.n,
        "contextoverflow_class": replay75.DATA["sidecar_fallbacks"][0]["error_class"],
        "fallback_share_one_of_eight_gt_1pct": 1 / 8 > replay75.FALLBACK_STOP_SHARE,
        "body_truncation_4096": len(replay75._body_text(b"x" * 5000)) == 4096,
        "replay75_sha256": hashlib.sha256((HERE / "replay75.py").read_bytes()).hexdigest(),
        "sidecar_qual_sha256": hashlib.sha256((HERE / "sidecar_qual.py").read_bytes()).hexdigest(),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
