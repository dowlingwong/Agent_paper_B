import json, os, signal, sys, time, traceback
from pathlib import Path
from urllib.parse import urlparse

root = Path(sys.argv[1]).resolve()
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
PLACEMENT = {"schema": "pbc_4f_a100_sidecar_placement/v1", "requests": [], "model": {}, "profiler": {}, "errors": []}

def save():
    tmp = placement_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(PLACEMENT, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(placement_path)

class InstrumentedLoader(learned.FrozenA5Loader):
    def _build(self, spec):
        model = super()._build(spec)
        self._built_model = model
        return model

    def load(self, pin):
        predict = super().load(pin)
        import torch
        model = getattr(self, "_built_model", None)
        if model is not None:
            devs = {}; dtypes = {}; mods = []
            for name, p in list(model.named_parameters()) + list(model.named_buffers()):
                key = str(p.device); devs[key] = devs.get(key, 0) + int(p.numel())
                dk = str(p.dtype); dtypes[dk] = dtypes.get(dk, 0) + int(p.numel())
            for m in model.modules():
                if len(list(m.children())) == 0:
                    mods.append({"name": type(m).__name__, "device": str(next(m.parameters(), torch.empty(0)).device) if list(m.parameters()) else "n/a"})
            PLACEMENT["model"] = {
                "torch_version": torch.__version__,
                "cuda_available": bool(torch.cuda.is_available()),
                "cuda_device_count": int(torch.cuda.device_count()),
                "cuda_device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                "parameter_buffer_counts_by_device": devs,
                "dtype_counts": dtypes,
                "leaf_module_count": len(mods),
                "leaf_module_types": sorted({m["name"] for m in mods}),
                "model_class": type(model).__name__,
            }
        PLACEMENT["model"]["pin_model_spec"] = dict(pin.model or {})
        first = {"done": False}
        def wrapped(row):
            t0 = time.perf_counter()
            prof = None
            if not first["done"]:
                first["done"] = True
                try:
                    from torch.profiler import profile, ProfilerActivity
                    prof = profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA], record_shapes=False, profile_memory=False)
                    prof.__enter__()
                except BaseException as exc:
                    PLACEMENT["errors"].append("profiler_setup " + repr(exc))
                    prof = None
            try:
                result = predict(row)
            finally:
                if prof is not None:
                    try:
                        prof.__exit__(None, None, None)
                        evs = []
                        for ev in prof.key_averages():
                            evs.append({"key": str(ev.key), "count": int(ev.count),
                                        "self_cpu_time_total": float(getattr(ev, "self_cpu_time_total", 0.0)),
                                        "self_device_time_total": float(getattr(ev, "self_device_time_total", 0.0)),
                                        "device_type": str(getattr(ev, "device_type", ""))})
                        PLACEMENT["profiler"] = {"events": evs[:200],
                                                 "cuda_event_count": sum(1 for e in evs if "cuda" in e["key"].lower() or e["self_device_time_total"] > 0),
                                                 "event_total": len(evs)}
                    except BaseException as exc:
                        PLACEMENT["errors"].append("profiler_summary " + repr(exc))
            dt = time.perf_counter() - t0
            rec = {"seconds": dt,
                   "cuda_allocated": int(torch.cuda.memory_allocated()) if torch.cuda.is_available() else None,
                   "cuda_reserved": int(torch.cuda.memory_reserved()) if torch.cuda.is_available() else None,
                   "cuda_max_allocated": int(torch.cuda.max_memory_allocated()) if torch.cuda.is_available() else None}
            PLACEMENT["requests"].append(rec)
            try:
                save()
            except BaseException as exc:
                PLACEMENT["errors"].append("save " + repr(exc))
            return result
        return wrapped

def handle_signal(signum, frame):
    try:
        PLACEMENT["signal"] = signum
        save()
    finally:
        raise SystemExit(0)

signal.signal(signal.SIGTERM, handle_signal)
signal.signal(signal.SIGINT, handle_signal)

dep = C.bind_d3c_a5(
    record_path=src / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md",
    record_sha256="4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178",
    artifacts=root / "artefacts",
    base=root / "qwen3.5-4b-base",
    host_config=src / "r1/scripts/configs/trackp_ada_v1.json",
    manifest_path=src / "docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json",
)
assert dep.digest == SIDECAR_DIGEST
sidecar = C.serve(dep, loader=InstrumentedLoader())
started = sidecar.start("127.0.0.1", port)
PLACEMENT["digest"] = sidecar.digest
PLACEMENT["version"] = sidecar.version
PLACEMENT["url"] = started
save()
print(json.dumps({"url": started, "pid": os.getpid(), "digest": sidecar.digest,
                  "version": sidecar.version}, sort_keys=True), flush=True)
while True:
    time.sleep(3600)
