#!/usr/bin/env python3
"""One fresh-process E-INT two-update shape measurement on one visible Ada card.

This is the reviewed diagnostic driver for `compute/20261129-19` under
R1-PAPERC-EINT-DESIGN-CHECK (2).  It imports the pinned ``Model``, ``train_update``,
``documents`` and ``updates`` functions from the clean checkout at
``18cd410597822759d8e029eb9eec6be353d35549`` and writes only counts, peaks and digests.
It does not run a census, evaluate a validation stream or write target identifiers.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
import torch

from paperc import eint_batches as E
from paperc import eint_census as C

SEED = 61005
TARGETS_PER_UPDATE = 8192
EXPECTED_PAPER_COMMIT = "18cd410597822759d8e029eb9eec6be353d35549"
SWEEP_CONTEXTS = (512, 1024, 1536, 2048)
CAP_18GIB = 19_327_352_832


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], text=True, timeout=60).strip()


def state_dict_digest(model) -> str:
    """Match the staging block's seeded-initial-weights digest."""
    digest = hashlib.sha256()
    for name, tensor in sorted(model.state_dict().items()):
        array = np.asarray(tensor.detach().cpu(), dtype="<f4", order="C")
        digest.update(json.dumps([name, list(array.shape)], separators=(",", ":")).encode())
        digest.update(b"\n")
        digest.update(array.tobytes())
    return digest.hexdigest()


def cuda_peaks():
    try:
        return int(torch.cuda.max_memory_allocated(0)), int(torch.cuda.max_memory_reserved(0))
    except Exception:
        return None, None


def nvidia_smi(gpu_uuid: str, query: str) -> str:
    return subprocess.check_output(
        ["nvidia-smi", "-i", gpu_uuid, f"--query-gpu={query}", "--format=csv,noheader,nounits"],
        text=True, timeout=30).strip()


def layout(segments, context: int, packed: bool, max_rows: int = 4) -> dict:
    """Read the row layout of the same segments the training update will consume."""
    rows, tokens, microbatches = [], 0, 0
    for batch in E.rows(segments, context=context, packed=packed, max_rows=max_rows):
        rows.append(int(batch["input_ids"].shape[0]))
        tokens += int(batch["loss_tokens"])
        microbatches += 1
    expected = sum(len(segment.targets) for segment in segments)
    if tokens != expected:
        raise ValueError("layout changed the effective token budget")
    if not rows or max(rows) != max_rows:
        raise ValueError("layout did not reach four rows in one microbatch")
    return {"rows_per_microbatch": rows, "max_rows": max(rows), "microbatches": microbatches,
            "loss_tokens": tokens}


def run(args: argparse.Namespace) -> int:
    paper = Path(args.paper).resolve()
    data = Path(args.data).resolve()
    out = Path(args.out).resolve()
    if out.exists():
        # Launcher bookkeeping exists before the probe starts; the probe's own outputs
        # (result.json, BRIEF.md, eint_shape_probe.py) are never accepted as pre-existing.
        allowed = {"foreign-before.txt", "foreign-before-errors.txt", "env-freeze.txt",
                   "env-freeze-errors.txt", "stdout.txt", "stderr.txt", "runner-pid.txt",
                   "process-memory.txt", "process-memory-errors.txt", "device-memory.txt"}
        present = {entry.name for entry in out.iterdir()}
        if (out / "result.json").exists() or present - allowed:
            print(f"STOP: output directory is not a fresh attempt: {out}", file=sys.stderr)
            return 2
    else:
        out.mkdir(parents=True)
    started = time.time()
    result = {
        "schema": "paperc_eint_shape/v1",
        "task": "compute/20261129-19",
        "kind": args.kind,
        "tag": args.tag,
        "repeat": args.repeat,
        "context": args.context,
        "packed": bool(args.packed),
        "seed": SEED,
        "updates": 2,
        "targets_per_update": TARGETS_PER_UPDATE,
        "paper_commit": None,
        "driver_sha256": sha256_file(Path(__file__).resolve()),
        "brief_sha256": None,
        "source_sha256": {},
        "data_manifest_sha256": E.MANIFEST_SHA256,
        "allocator_cap_bytes": int(args.cap_bytes),
        "gpu_uuid": args.gpu_uuid,
        "gpu": None,
        "lease": None,
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
        "steps": [],
        "trained_tokens": 0,
        "status": "failed",
        "exit_code": 4,
    }
    (out / "eint_shape_probe.py").write_bytes(Path(__file__).resolve().read_bytes())

    try:
        lease_path = os.environ.get("EINT_LEASE_JSON", "")
        if lease_path:
            result["lease"] = json.loads(Path(lease_path).read_text())
        head = git(paper, "rev-parse", "HEAD")
        if head != EXPECTED_PAPER_COMMIT:
            raise ValueError(f"paper checkout is {head}, not {EXPECTED_PAPER_COMMIT}")
        if git(paper, "status", "--porcelain"):
            raise ValueError("paper checkout is dirty")
        if Path(C.__file__).resolve().parents[3] != paper or Path(E.__file__).resolve().parents[3] != paper:
            raise ValueError("running modules did not come from the pinned paper checkout")
        brief = Path(args.brief).resolve()
        if not brief.is_file():
            raise ValueError("the reviewed E-INT design brief is absent")
        result["paper_commit"] = head
        result["brief_sha256"] = sha256_file(brief)
        (out / "BRIEF.md").write_bytes(brief.read_bytes())
        binding_path = Path(args.binding_receipt).resolve()
        binding = json.loads(binding_path.read_text())
        result["binding_receipt_sha256"] = sha256_file(binding_path)
        result["python_sha256"] = sha256_file(Path(sys.executable).resolve())
        freeze = out / "env-freeze.txt"
        result["env_freeze_sha256"] = sha256_file(freeze) if freeze.is_file() else None
        result["torch_version"] = str(torch.__version__)
        result["cuda_version"] = torch.version.cuda
        result["validation_target_sha256"] = binding.get("validation_target_sha256")
        result["initial_weights_sha256"] = (binding.get("initial_weights_sha256_by_seed") or {}).get(str(SEED))
        if binding.get("data_manifest_sha256") != E.MANIFEST_SHA256:
            raise ValueError("the staging receipt binds another data manifest")
        if binding.get("python_sha256") != result["python_sha256"]:
            raise ValueError("the interpreter differs from the staging receipt")
        if result["env_freeze_sha256"] != binding.get("env_freeze_sha256"):
            raise ValueError("the environment freeze differs from the staging receipt")
        if binding.get("torch") != str(torch.__version__) or binding.get("torch_cuda") != torch.version.cuda:
            raise ValueError("the torch runtime differs from the staging receipt")
        if args.kind == "sweep" and int(args.cap_bytes) != CAP_18GIB:
            raise ValueError("the sweep must use the 18 GiB allocator setting")
        result["source_sha256"] = {"eint_census": sha256_file(Path(C.__file__).resolve()),
                                   "eint_batches": sha256_file(Path(E.__file__).resolve())}

        if torch.cuda.device_count() != 1:
            raise ValueError("exactly one GPU must be visible")
        props = torch.cuda.get_device_properties(0)
        name = torch.cuda.get_device_name(0)
        if "RTX 6000 Ada" not in name:
            raise ValueError(f"visible GPU is not an RTX 6000 Ada: {name}")
        if os.environ.get("PYTORCH_NO_CUDA_MEMORY_CACHING", "0") not in ("", "0"):
            raise ValueError("the native caching allocator is disabled")
        if torch.cuda.memory.get_allocator_backend() != "native":
            raise ValueError("the native CUDA caching allocator is not active")
        cap = int(result["allocator_cap_bytes"])
        total = int(props.total_memory)
        if not 0 < cap <= total:
            raise ValueError("the allocator cap is outside the device memory")
        gpu = nvidia_smi(args.gpu_uuid, "uuid,name,driver_version,memory.total").split(", ")
        if gpu[0] != args.gpu_uuid:
            raise ValueError(f"visible UUID {gpu[0]} differs from the leased {args.gpu_uuid}")
        result["gpu"] = {"uuid": gpu[0], "name": gpu[1], "driver_version": gpu[2],
                         "memory_total_bytes": total, "torch_name": name,
                         "cap_fraction": cap / total}
        E.verify_data(data)
        validation_segments, = E.updates(
            E.documents(data, split="validation", seed=SEED), context=512,
            tokens_per_update=65_536, steps=1)
        validation_digest = hashlib.sha256()
        E.add_targets(validation_digest, validation_segments)
        if validation_digest.hexdigest() != result["validation_target_sha256"]:
            raise ValueError("the validation targets differ from the staging receipt")
        result["validation_target_sha256"] = validation_digest.hexdigest()

        torch.cuda.set_per_process_memory_fraction(cap / total, 0)
        torch.cuda.reset_peak_memory_stats(0)
        device = torch.device("cuda", 0)
        context, packed = int(args.context), bool(args.packed)
        torch.manual_seed(SEED)
        model = C.Model()
        initial_digest = state_dict_digest(model)
        if initial_digest != result["initial_weights_sha256"]:
            raise ValueError("the seeded initial weights differ from the staging receipt")
        result["initial_weights_sha256"] = initial_digest
        model = model.to(device)
        optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4)
        torch.cuda.synchronize()
        init_allocated = int(torch.cuda.max_memory_allocated(0))
        init_reserved = int(torch.cuda.max_memory_reserved(0))
        result["init_peak_allocated_bytes"] = init_allocated
        result["init_peak_reserved_bytes"] = init_reserved

        stream = E.documents(data, split="train", seed=SEED)
        updates = E.updates(stream, context=context, tokens_per_update=TARGETS_PER_UPDATE, steps=2)
        planned = [next(updates), next(updates)]
        with torch.autocast("cuda", dtype=torch.bfloat16, cache_enabled=False):
            for index, segments in enumerate(planned, 1):
                info = layout(segments, context=context, packed=packed)
                digest = hashlib.sha256()
                E.add_targets(digest, segments)
                torch.cuda.reset_peak_memory_stats(0)
                started_update = time.monotonic()
                count = C.train_update(model, optimizer, segments, device, context=context, packed=packed,
                                       max_rows=4)
                torch.cuda.synchronize()
                elapsed = time.monotonic() - started_update
                if count != TARGETS_PER_UPDATE:
                    raise ValueError("training update did not use 8,192 targets")
                result["trained_tokens"] += count
                result["steps"].append({
                    "update": index,
                    "loss_tokens": count,
                    "target_sha256": digest.hexdigest(),
                    "rows_per_microbatch": info["rows_per_microbatch"],
                    "max_rows": info["max_rows"],
                    "microbatches": info["microbatches"],
                    "training_seconds": elapsed,
                    "peak_allocated_bytes": int(torch.cuda.max_memory_allocated(0)),
                    "peak_reserved_bytes": int(torch.cuda.max_memory_reserved(0)),
                })
        peaks = [int(step["peak_reserved_bytes"]) for step in result["steps"]]
        allocated = [int(step["peak_allocated_bytes"]) for step in result["steps"]]
        result["whole_process_peak_allocated_bytes"] = max([init_allocated, *allocated])
        result["whole_process_peak_reserved_bytes"] = max([init_reserved, *peaks])
        result["training_seconds"] = sum(float(step["training_seconds"]) for step in result["steps"])
        if result["trained_tokens"] != 2 * TARGETS_PER_UPDATE:
            raise ValueError("the two-update target budget was not met")
        if result["whole_process_peak_reserved_bytes"] > cap:
            raise ValueError("reserved peak exceeds the allocator cap")
        result["status"] = "complete"
        result["exit_code"] = 0
        return 0
    except torch.OutOfMemoryError as exc:
        current_allocated, current_reserved = cuda_peaks()
        if current_reserved is not None:
            if result.get("init_peak_reserved_bytes") is None:
                result["failed_stage"] = "initialization"
            else:
                result["failed_update"] = len(result["steps"]) + 1
            result["failed_update_peak_allocated_bytes"] = current_allocated
            result["failed_update_peak_reserved_bytes"] = current_reserved
            reserved = [current_reserved, int(result.get("init_peak_reserved_bytes", 0))]
            allocated = [current_allocated, int(result.get("init_peak_allocated_bytes", 0))]
            reserved += [int(step["peak_reserved_bytes"]) for step in result["steps"]]
            allocated += [int(step["peak_allocated_bytes"]) for step in result["steps"]]
            result["whole_process_peak_reserved_bytes"] = max(reserved)
            result["whole_process_peak_allocated_bytes"] = max(allocated)
        result.update(status="out_of_memory", failure="OutOfMemoryError", exit_code=3,
                      failure_message=str(exc)[:500])
        return 3
    except Exception as exc:
        current_allocated, current_reserved = cuda_peaks()
        if current_reserved is not None and "whole_process_peak_reserved_bytes" not in result:
            if result.get("init_peak_reserved_bytes") is None:
                result["failed_stage"] = "setup"
            else:
                result["failed_update"] = len(result["steps"]) + 1
            result["failed_update_peak_allocated_bytes"] = current_allocated
            result["failed_update_peak_reserved_bytes"] = current_reserved
            reserved = [current_reserved, int(result.get("init_peak_reserved_bytes", 0))]
            allocated = [current_allocated, int(result.get("init_peak_allocated_bytes", 0))]
            reserved += [int(step["peak_reserved_bytes"]) for step in result["steps"]]
            allocated += [int(step["peak_allocated_bytes"]) for step in result["steps"]]
            result["whole_process_peak_reserved_bytes"] = max(reserved)
            result["whole_process_peak_allocated_bytes"] = max(allocated)
        result.update(status="failed", failure=type(exc).__name__, exit_code=4,
                      failure_message=str(exc)[:500])
        return 4
    finally:
        result["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        result["wall_seconds"] = time.time() - started
        if "whole_process_peak_reserved_bytes" not in result and result["steps"]:
            peaks = [int(step["peak_reserved_bytes"]) for step in result["steps"]]
            allocated = [int(step["peak_allocated_bytes"]) for step in result["steps"]]
            if result.get("init_peak_reserved_bytes") is not None:
                result["whole_process_peak_reserved_bytes"] = max([result["init_peak_reserved_bytes"], *peaks])
                result["whole_process_peak_allocated_bytes"] = max([result["init_peak_allocated_bytes"], *allocated])
        (out / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--context", type=int, choices=SWEEP_CONTEXTS, required=True)
    parser.add_argument("--packed", type=int, choices=(0, 1), required=True)
    parser.add_argument("--cap-bytes", type=int, required=True)
    parser.add_argument("--gpu-uuid", required=True)
    parser.add_argument("--kind", choices=("sweep", "confirm"), required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--brief", type=Path, required=True)
    parser.add_argument("--binding-receipt", type=Path, required=True)
    parser.add_argument("--repeat", type=int, default=0)
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
