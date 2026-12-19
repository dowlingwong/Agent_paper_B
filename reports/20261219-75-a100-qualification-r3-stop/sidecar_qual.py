"""compute/20261219-75 addendum 20: placement-checked A5 sidecar (engineering only).

Placement instrumentation runs once in the main thread before the threaded HTTP
server is started.  During serving the wrapper records only torch.cuda.memory_*
counters and thread identity; no profiler is used inside a request path.
"""
import hashlib
import json
import os
import signal
import sys
import threading
import time
import traceback
from pathlib import Path

root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(".")
port = int(sys.argv[2]) if len(sys.argv) > 2 else 18098
placement_path = Path(sys.argv[3]) if len(sys.argv) > 3 else root / "placement.json"
src = root / "src"
harness = root / "harness"
pydeps = root / "pydeps"
for p in (str(pydeps), str(src), str(harness / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ["AR_HARNESS_ROOT"] = str(harness)
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

from r1.c3 import d3c_sidecar as C
from r1.c3.d3 import learned
from r1.c3 import serve as serve_mod

SIDECAR_DIGEST = "a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e"
FIXTURE_SHA = "0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4"
PLACEMENT_SCHEMA = "pbc_4f_a100_sidecar_placement/v2"
_ACTIVE = {"recorder": None}


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def native_id():
    fn = getattr(threading, "get_native_id", None)
    return int(fn()) if callable(fn) else None


def cuda_memory():
    """Best-effort torch.cuda.memory_* snapshot (serving path only, no profiler)."""
    try:
        import torch
        if not torch.cuda.is_available():
            return {"cuda_available": False}
        return {
            "cuda_available": True,
            "allocated": int(torch.cuda.memory_allocated()),
            "reserved": int(torch.cuda.memory_reserved()),
            "max_allocated": int(torch.cuda.max_memory_allocated()),
            "max_reserved": int(torch.cuda.max_memory_reserved()) if hasattr(torch.cuda, "max_memory_reserved") else None,
        }
    except BaseException as exc:
        return {"cuda_available": None, "error": repr(exc)}


class PlacementRecorder:
    def __init__(self, path):
        self.path = Path(path)
        self.lock = threading.RLock()
        self.requests = 0
        self.placement = {
            "schema": PLACEMENT_SCHEMA,
            "created": utc(),
            "pid": os.getpid(),
            "environment": {},
            "model": {},
            "placement_check": {},
            "serving": {"profiler_used": False, "instrumentation": ["torch.cuda.memory_*", "nvidia-smi monitor"]},
            "requests": [],
            "errors": [],
        }

    def save_locked(self):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.placement, indent=2, sort_keys=True, allow_nan=False) + "\n")
        tmp.replace(self.path)

    def save(self):
        with self.lock:
            self.save_locked()

    def note_signal(self, signum):
        with self.lock:
            self.placement["signal"] = signum
            self.placement["signal_time"] = utc()
            self.save_locked()

    def record_environment(self):
        import torch
        with self.lock:
            self.placement["environment"] = {
                "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
                "torch_version": torch.__version__,
                "cuda_available": bool(torch.cuda.is_available()),
                "cuda_device_count": int(torch.cuda.device_count()) if hasattr(torch.cuda, "device_count") else None,
                "cuda_device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() and hasattr(torch.cuda, "get_device_name") else None,
                "main_thread_ident": threading.get_ident(),
                "main_thread_native_id": native_id(),
                "main_thread_name": threading.current_thread().name,
            }
            self.save_locked()

    def record_model(self, model, pin):
        import torch
        if model is None:
            with self.lock:
                self.placement["errors"].append("record_model: _built_model is None")
                self.save_locked()
            return
        devs = {}
        dtypes = {}
        for name, p in list(model.named_parameters()) + list(model.named_buffers()):
            key = str(p.device)
            devs[key] = devs.get(key, 0) + int(p.numel())
            dk = str(p.dtype)
            dtypes[dk] = dtypes.get(dk, 0) + int(p.numel())
        leaves = {}
        leaf_count = 0
        for m in model.modules():
            if len(list(m.children())) == 0:
                leaf_count += 1
                mtype = type(m).__name__
                entry = leaves.setdefault(mtype, {"count": 0, "devices": {}})
                entry["count"] += 1
                mdevs = set()
                for p in list(m.parameters(recurse=False)) + list(m.buffers(recurse=False)):
                    mdevs.add(str(p.device))
                if not mdevs:
                    mdevs.add("n/a")
                for d in mdevs:
                    entry["devices"][d] = entry["devices"].get(d, 0) + 1
        with self.lock:
            self.placement["model"] = {
                "torch_version": torch.__version__,
                "cuda_available": bool(torch.cuda.is_available()),
                "cuda_device_count": int(torch.cuda.device_count()) if hasattr(torch.cuda, "device_count") else None,
                "cuda_device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() and hasattr(torch.cuda, "get_device_name") else None,
                "parameter_buffer_counts_by_device": devs,
                "dtype_counts": dtypes,
                "leaf_module_count": leaf_count,
                "leaf_modules_by_type_device": leaves,
                "model_class": type(model).__name__,
                "pin_model_spec": dict(getattr(pin, "model", None) or {}),
                "model_recording_thread_ident": threading.get_ident(),
                "model_recording_thread_native_id": native_id(),
            }
            self.save_locked()

    def wrap(self, predict):
        recorder = self

        def wrapped(row):
            with recorder.lock:
                recorder.requests += 1
                idx = recorder.requests
            before = cuda_memory()
            rec = {
                "index": idx,
                "thread_ident": threading.get_ident(),
                "thread_native_id": native_id(),
                "thread_name": threading.current_thread().name,
                "cuda_memory_before": before,
                "started": utc(),
            }
            t0 = time.perf_counter()
            try:
                result = predict(row)
            except BaseException as exc:
                rec.update({
                    "seconds": time.perf_counter() - t0,
                    "ok": False,
                    "error": repr(exc),
                    "exception_chain": traceback.format_exc(limit=12),
                    "cuda_memory_after": cuda_memory(),
                    "finished": utc(),
                })
                with recorder.lock:
                    recorder.placement["requests"].append(rec)
                    recorder.placement["errors"].append("serve_request_" + str(idx) + " " + repr(exc))
                    recorder.save_locked()
                raise
            rec.update({
                "seconds": time.perf_counter() - t0,
                "ok": True,
                "cuda_memory_after": cuda_memory(),
                "finished": utc(),
            })
            with recorder.lock:
                recorder.placement["requests"].append(rec)
                recorder.save_locked()
            return result

        return wrapped

    def run_placement_check(self, predict, row, meta):
        import torch
        main_ident = self.placement["environment"].get("main_thread_ident")
        if threading.get_ident() != main_ident:
            raise ValueError("placement check must run in the main thread")
        if not torch.cuda.is_available() or int(torch.cuda.device_count()) != 1:
            raise ValueError("placement check requires exactly one visible CUDA device")
        profiler_mod = getattr(torch, "profiler", None)
        profile = getattr(profiler_mod, "profile", None)
        activities = getattr(profiler_mod, "ProfilerActivity", None)
        if profile is None or activities is None:
            raise ValueError("torch.profiler unavailable for placement check")
        t0 = time.perf_counter()
        sync = getattr(torch.cuda, "synchronize", None)
        with profile(activities=[activities.CPU, activities.CUDA], record_shapes=False, profile_memory=False) as prof:
            probs = predict(row)
            if callable(sync):
                sync()
        forward_seconds = time.perf_counter() - t0
        try:
            probs_list = [float(x) for x in probs]
            finite = all(x == x and abs(x) != float("inf") for x in probs_list)
            probs_sum = sum(probs_list)
            probs_len = len(probs_list)
        except BaseException as exc:
            probs_list = []
            finite = False
            probs_sum = None
            probs_len = None
            self.placement["errors"].append("placement_result " + repr(exc))
        if probs_len != 12 or not finite:
            raise ValueError(f"placement check forward returned invalid probabilities: len={probs_len} finite={finite}")
        evs = []
        for ev in prof.key_averages():
            evs.append({
                "key": str(ev.key),
                "count": int(ev.count),
                "self_cpu_time_total": float(getattr(ev, "self_cpu_time_total", 0.0)),
                "self_device_time_total": float(getattr(ev, "self_device_time_total", 0.0)),
                "device_type": str(getattr(ev, "device_type", "")),
            })
        cuda_events = [e for e in evs if "CUDA" in e["device_type"] or e["self_device_time_total"] > 0]
        top = sorted(evs, key=lambda e: (-e["self_device_time_total"], -e["count"], e["key"]))[:250]
        with self.lock:
            self.placement["placement_check"] = {
                "trial_id": meta.get("trial_id"),
                "node": meta.get("node"),
                "fixture_step_index": meta.get("fixture_step_index"),
                "prompt_chars": meta.get("prompt_chars"),
                "seconds": forward_seconds,
                "finished": utc(),
                "thread_ident": threading.get_ident(),
                "thread_native_id": native_id(),
                "thread_name": threading.current_thread().name,
                "profiler_closed_before_start": True,
                "profiler_events": top,
                "cuda_event_count": len(cuda_events),
                "operator_event_total": len(evs),
                "all_events_cuda_or_device": [e["key"] for e in cuda_events][:120],
                "result": {"probs_len": probs_len, "probs_sum": probs_sum, "probs_finite": bool(finite)},
            }
            self.placement["serving"]["profiler_used"] = False
            self.placement["serving"]["profiler_end_before_server_start"] = True
            self.save_locked()
        return {"seconds": forward_seconds, "probs_len": probs_len, "probs_sum": probs_sum, "finite": bool(finite)}

    def record_service(self, sidecar, started):
        with self.lock:
            self.placement["digest"] = sidecar.digest
            self.placement["version"] = sidecar.version
            self.placement["url"] = started
            self.placement["serving_started"] = utc()
            self.placement["serving_started_thread_ident"] = threading.get_ident()
            self.placement["serving_started_thread_native_id"] = native_id()
            self.save_locked()


class InstrumentedLoader(learned.FrozenA5Loader):
    def __init__(self, recorder):
        super().__init__()
        self.recorder = recorder
        self._built_model = None
        self._base_predict = None
        self._pin = None

    def _build(self, spec):
        model = super()._build(spec)
        self._built_model = model
        return model

    def load(self, pin):
        predict = super().load(pin)
        self._pin = pin
        self._base_predict = predict
        self.recorder.record_model(getattr(self, "_built_model", None), pin)
        return self.recorder.wrap(predict)

    def run_placement_check(self, row, meta):
        if self._base_predict is None:
            raise ValueError("no loaded predictor for placement check")
        return self.recorder.run_placement_check(self._base_predict, row, meta)


def cleared_fixture_row(root):
    path = Path(root) / "replay_fixture.json"
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != FIXTURE_SHA:
        raise ValueError(f"fixture sha256 differs: {digest}")
    fixture = json.loads(raw.decode())
    step = fixture["steps"][0]
    if fixture.get("schema") != "pbc_4f_a100_qualification_fixture/v2" or "sidecar_state" not in step:
        raise ValueError("fixture is not the production-builder v2 fixture")
    row = {
        "node": step["node"],
        "features": {"synthetic": "cleared_timing_fixture"},
        "prompt": {"state": step["sidecar_state"], "proposal": step["sidecar_proposal"]},
    }
    meta = {
        "trial_id": step["trial_id"],
        "node": step["node"],
        "prompt_chars": len(step["sidecar_state"]),
        "sidecar_state_tokens": step["sidecar_state_tokens"],
        "fixture_step_index": 0,
    }
    return row, meta


def handle_signal(signum, frame):
    rec = _ACTIVE.get("recorder")
    if rec is not None:
        try:
            rec.note_signal(signum)
        finally:
            raise SystemExit(0)
    raise SystemExit(0)


def build_and_start(dep, root_path, service_port, placement_file, expected_digest=SIDECAR_DIGEST, install_signals=True):
    if expected_digest is not None and dep.digest != expected_digest:
        raise ValueError("deployment digest differs from pinned A5 digest")
    recorder = PlacementRecorder(placement_file)
    _ACTIVE["recorder"] = recorder
    recorder.record_environment()
    if install_signals:
        signal.signal(signal.SIGTERM, handle_signal)
        signal.signal(signal.SIGINT, handle_signal)
    loader = InstrumentedLoader(recorder)
    sidecar = C.serve(dep, loader=loader)
    row, meta = cleared_fixture_row(root_path)
    loader.run_placement_check(row, meta)
    started = sidecar.start("127.0.0.1", service_port)
    recorder.record_service(sidecar, started)
    print(json.dumps({"url": started, "pid": os.getpid(), "digest": sidecar.digest,
                      "version": sidecar.version}, sort_keys=True), flush=True)
    return sidecar, recorder, loader


def main():
    dep = C.bind_d3c_a5(
        record_path=src / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md",
        record_sha256="4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178",
        artifacts=root / "artefacts",
        base=root / "qwen3.5-4b-base",
        host_config=src / "r1/scripts/configs/trackp_ada_v1.json",
        manifest_path=src / "docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json",
    )
    build_and_start(dep, root, port, placement_path)
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
