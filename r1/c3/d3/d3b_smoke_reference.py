"""P.4 interpreter entry for the offline A5 reference and live engineering telemetry."""
from __future__ import annotations

import argparse
import importlib
from importlib.metadata import version
import json
from pathlib import Path
import sys
import threading
import time

from r1.c3.d3 import job_gpu, learned
from r1.c3.d3.campaign_chunk import _write_json
from r1.c3.d3.d3b_launch import read_pinned, require
from r1.c3.d3.d3b_smoke_cases import append
from r1.c3.d3.d3b_smoke_fixture import Fixture, a5_reference, prompt_sha
from r1.c3.d3.endpoint_guard import HostProbe, utc_now
from r1.c3.train import serialize


def modules(packages):
    return {name: {"version": version(name), "origin": importlib.import_module(name).__file__} for name in packages}


class MeasuredLoader:
    """Record forward CUDA-event elapsed time and allocator peaks for synthetic requests."""

    def __init__(self, loader, output):
        self.loader = loader
        self.output = output
        require(not output.exists() and output.parent.is_dir(), "engineering metrics need a fresh file")

    def load(self, pin):
        import torch

        require(torch.cuda.is_available() and torch.cuda.device_count() == 1, "sidecar needs one leased CUDA device")
        predict = self.loader.load(pin)
        lock = threading.Lock()

        def measured(row):
            with lock:
                before = time.perf_counter()
                start = torch.cuda.Event(enable_timing=True)
                end = torch.cuda.Event(enable_timing=True)
                start.record()
                probabilities = predict(row)
                end.record()
                end.synchronize()
                append(self.output, {"utc": utc_now(), "prompt_sha256": prompt_sha(row["prompt"]),
                                     "cuda_event_seconds": start.elapsed_time(end) / 1000,
                                     "forward_wall_seconds": time.perf_counter() - before,
                                     "torch_peak_allocated_bytes": torch.cuda.max_memory_allocated(),
                                     "torch_peak_reserved_bytes": torch.cuda.max_memory_reserved()})
                return probabilities

        return measured


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("manifest", "record", "artifacts", "base", "host-config", "fixture", "out"):
        parser.add_argument(f"--{key}", required=True, type=Path)
    for key in ("manifest-sha256", "record-sha256", "fixture-sha256", "lease", "gpu-uuid"):
        parser.add_argument(f"--{key}", required=True)
    parser.add_argument("--sigma", required=True, type=float)
    args = parser.parse_args(argv)
    manifest = json.loads(read_pinned(args.manifest, args.manifest_sha256, "offline reference manifest"))
    route = manifest["route"]
    learned.check_sidecar_runtime(route["sidecar_runtime"])
    job_gpu.check_cpu_binding(route)
    job_gpu.leased_environment(args.lease, args.gpu_uuid, probe=HostProbe(ss_bin="ss", nvidia_smi_bin="nvidia-smi",
                                                                          proc_root="/proc"))
    fixture = Fixture(args.fixture)
    require(fixture.sha256 == args.fixture_sha256, "offline reference fixture differs")
    pin = learned.bind_a5(args.record, args.record_sha256, args.artifacts, base=args.base, host_config=args.host_config)
    prompts = fixture.p4_prompts(fixture.context(args.sigma), serialize.pool_tokenizers(local_files_only=True))
    result = a5_reference(pin, prompts)
    result.update(interpreter=sys.executable, resolved_interpreter=str(Path(sys.executable).resolve()),
                  runtime=route["sidecar_runtime"], modules=modules(("torch", "transformers", "tokenizers", "huggingface_hub")))
    _write_json(args.out, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
