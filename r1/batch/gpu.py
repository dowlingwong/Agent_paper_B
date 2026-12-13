"""GPU visibility and occupancy probes for the isolation tests.

A lane must prove that (a) the assigned GPU is visible before a service starts,
and (b) after the service starts the memory is charged to that service's GPU and
not to its sibling.  The probe allocates a small tensor in a child process and
compares two ``nvidia-smi`` snapshots.  It refuses to run when the expected GPU
is missing or already held by another user's process.
"""
from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class ProbeError(RuntimeError):
    pass


@dataclass(frozen=True)
class GpuSnapshot:
    utc: str
    gpus: tuple[dict[str, Any], ...]
    apps: tuple[dict[str, Any], ...]

    def by_uuid(self, uuid: str) -> dict[str, Any]:
        for gpu in self.gpus:
            if gpu.get("uuid") == uuid:
                return gpu
        raise ProbeError(f"GPU {uuid} is not visible")

    def used_mib(self, uuid: str) -> int:
        return int(self.by_uuid(uuid).get("memory_used_mib", 0))


def _run(argv: list[str]) -> str:
    result = subprocess.run(argv, text=True, capture_output=True)
    if result.returncode != 0:
        raise ProbeError(f"{argv} failed: {result.stderr.strip()}")
    return result.stdout


def _utc() -> str:
    import time

    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def snapshot(utc: str = "") -> GpuSnapshot:
    gpu_out = _run(
        [
            "nvidia-smi",
            "--query-gpu=index,uuid,name,memory.total,memory.used,utilization.gpu",
            "--format=csv,noheader,nounits",
        ]
    )
    app_out = _run(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits"])
    gpus = []
    for line in gpu_out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 6:
            continue
        gpus.append(
            {
                "index": int(parts[0]),
                "uuid": parts[1],
                "name": parts[2],
                "memory_total_mib": int(parts[3]),
                "memory_used_mib": int(parts[4]),
                "utilization_pct": int(parts[5]),
            }
        )
    apps = []
    for line in app_out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            continue
        apps.append({"gpu_uuid": parts[0], "pid": int(parts[1]), "used_memory_mib": int(parts[2])})
    return GpuSnapshot(utc=utc, gpus=tuple(gpus), apps=tuple(apps))


def assert_free(snap: GpuSnapshot, uuid: str, *, foreign_apps: tuple[dict, ...] = ()) -> None:
    gpu = snap.by_uuid(uuid)
    mine = {app["pid"] for app in foreign_apps}
    others = [app for app in snap.apps if app["gpu_uuid"] == uuid and app["pid"] not in mine]
    if others:
        raise ProbeError(f"GPU {uuid} is held by another process: {others}")
    used = int(gpu["memory_used_mib"])
    if used <= 64:
        return
    # Memory is in use but nvidia-smi lists no compute app on the card (a
    # graphics/display process, a container-namespace process or a stale
    # context).  Treat it as foreign-held: do not share a card we cannot account
    # for, and never risk touching another owner's work.
    raise ProbeError(
        f"GPU {uuid} has {used} MiB used with no listed compute app; treating it as foreign-held"
    )


def assert_visible(before: GpuSnapshot, after: GpuSnapshot, uuid: str, *, min_increase_mib: int) -> dict:
    assert_free(before, uuid)
    increase = after.used_mib(uuid) - before.used_mib(uuid)
    if increase < min_increase_mib:
        raise ProbeError(f"GPU {uuid} occupancy did not rise: +{increase} MiB < {min_increase_mib}")
    siblings = [g for g in after.gpus if g["uuid"] != uuid and int(g["memory_used_mib"]) > int(before.by_uuid(g["uuid"])["memory_used_mib"]) + 32]
    if siblings:
        raise ProbeError(f"allocation spilled onto sibling GPUs: {[g['uuid'] for g in siblings]}")
    return {"uuid": uuid, "increase_mib": increase, "before_apps": list(before.apps), "after_apps": list(after.apps)}


def _cuda_index(expect_uuid: str) -> int:
    out = _run(["nvidia-smi", "--query-gpu=index,uuid", "--format=csv,noheader"])
    for line in out.splitlines():
        index, _, uuid = line.partition(",")
        if uuid.strip() == expect_uuid:
            return int(index)
    raise ProbeError(f"GPU {expect_uuid} is not visible")


def _ctypes_alloc(expect_uuid: str, alloc_mb: int, hold_seconds: float) -> int:
    """Allocate with the CUDA runtime directly; no torch or compiler needed."""
    import ctypes
    import ctypes.util
    import time

    path = ctypes.util.find_library("cudart") or "libcudart.so"
    try:
        lib = ctypes.CDLL(path)
    except OSError as exc:
        raise ProbeError(f"libcudart is unavailable: {exc}") from exc
    lib.cudaSetDevice.argtypes = [ctypes.c_int]
    lib.cudaMalloc.argtypes = [ctypes.POINTER(ctypes.c_void_p), ctypes.c_size_t]
    lib.cudaMemset.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_size_t]
    lib.cudaFree.argtypes = [ctypes.c_void_p]
    index = _cuda_index(expect_uuid)
    rc = lib.cudaSetDevice(index)
    if rc != 0:
        raise ProbeError(f"cudaSetDevice({index}) failed rc={rc}")
    ptr = ctypes.c_void_p()
    size = int(alloc_mb) * 1024 * 1024
    rc = lib.cudaMalloc(ctypes.byref(ptr), size)
    if rc != 0:
        raise ProbeError(f"cudaMalloc({size}) failed rc={rc}")
    try:
        rc = lib.cudaMemset(ptr, 1, size)
        if rc != 0:
            raise ProbeError(f"cudaMemset failed rc={rc}")
        time.sleep(hold_seconds)
    finally:
        lib.cudaFree(ptr)
    return 0


def allocation_probe(expect_uuid: str, alloc_mb: int = 64, hold_seconds: float = 2.0) -> int:
    """Child process: allocate ``alloc_mb`` on the expected GPU and hold briefly."""
    try:
        import torch  # type: ignore
    except Exception:  # noqa: BLE001
        return _ctypes_alloc(expect_uuid, alloc_mb, hold_seconds)
    if not torch.cuda.is_available():
        raise ProbeError("torch reports no CUDA device")
    uuids = [str(torch.cuda.get_device_properties(i).uuid) for i in range(torch.cuda.device_count())]
    if expect_uuid not in uuids:
        raise ProbeError(f"expected GPU {expect_uuid} not in torch device list {uuids}")
    index = uuids.index(expect_uuid)
    torch.cuda.set_device(index)
    tensor = torch.zeros((alloc_mb * 1024 * 1024) // 4, dtype=torch.float32, device=f"cuda:{index}")
    torch.cuda.synchronize()
    import time

    time.sleep(hold_seconds)
    assert tensor.numel() > 0
    return 0


def main(argv: list[str] | None = None) -> int:
    import argparse
    import time

    parser = argparse.ArgumentParser(prog="r1.batch.gpu")
    parser.add_argument("--expect-uuid", required=True)
    parser.add_argument("--alloc-mb", type=int, default=64)
    parser.add_argument("--hold-seconds", type=float, default=2.0)
    parser.add_argument("--out", required=True)
    parser.add_argument("--child", action="store_true")
    args = parser.parse_args(argv)
    if args.child:
        return allocation_probe(args.expect_uuid, args.alloc_mb, args.hold_seconds)
    before = snapshot(utc=_utc())
    assert_free(before, args.expect_uuid)
    child = subprocess.Popen(
        [sys.executable, "-m", "r1.batch.gpu", "--child", "--expect-uuid", args.expect_uuid, "--alloc-mb", str(args.alloc_mb), "--hold-seconds", str(args.hold_seconds), "--out", args.out],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    peak = None
    deadline = time.time() + max(5.0, args.hold_seconds + 5.0)
    while time.time() < deadline:
        snap = snapshot(utc=_utc())
        if snap.used_mib(args.expect_uuid) - before.used_mib(args.expect_uuid) >= max(16, args.alloc_mb // 2):
            peak = snap
            break
        if child.poll() is not None:
            break
        time.sleep(0.25)
    out, err = child.communicate(timeout=30)
    if peak is None:
        peak = snapshot(utc=_utc())
    verdict = {"ok": False, "error": "allocation never appeared"}
    try:
        if child.returncode != 0:
            raise ProbeError(f"child failed rc={child.returncode}: {err.strip() or out.strip()}")
        verdict = {"ok": True, **assert_visible(before, peak, args.expect_uuid, min_increase_mib=max(16, args.alloc_mb // 2))}
    except ProbeError as exc:
        verdict = {"ok": False, "error": str(exc)}
    doc = {"schema": "r1.batch.gpu_probe/v1", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "expect_uuid": args.expect_uuid, "before": before.__dict__, "peak": peak.__dict__, "verdict": verdict}
    Path(args.out).write_text(json.dumps(doc, indent=2, default=list) + "\n")
    return 0 if verdict["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())


def default_probe(uuid: str) -> bool:
    """Monitor-side admission probe: the expected card exists and is free.

    This is the pre-spawn visibility check.  The allocation/occupancy probe is
    ``assert_visible`` and is run by the unit's own service smoke; the monitor
    cannot attribute a child process to a card, so it refuses a card that is
    missing or already held by a foreign process.
    """
    try:
        snap = snapshot()
        assert_free(snap, uuid)
    except ProbeError:
        return False
    return True


def _snapshot_via(runner: Any, utc: str = "") -> GpuSnapshot:
    """Build a snapshot from an injected command runner (local or ssh)."""
    gpu_out = runner(
        [
            "nvidia-smi",
            "--query-gpu=index,uuid,name,memory.total,memory.used,utilization.gpu",
            "--format=csv,noheader,nounits",
        ]
    )
    if getattr(gpu_out, "returncode", 0) != 0:
        raise ProbeError(f"remote nvidia-smi failed rc={gpu_out.returncode}: {gpu_out.stderr}")
    app_out = runner(
        ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits"]
    )
    if getattr(app_out, "returncode", 0) != 0:
        raise ProbeError(f"remote nvidia-smi apps failed rc={app_out.returncode}: {app_out.stderr}")
    gpus = []
    for line in gpu_out.stdout.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 6:
            continue
        gpus.append(
            {
                "index": int(parts[0]),
                "uuid": parts[1],
                "name": parts[2],
                "memory_total_mib": int(parts[3]),
                "memory_used_mib": int(parts[4]),
                "utilization_pct": int(parts[5]),
            }
        )
    apps = []
    for line in app_out.stdout.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            continue
        apps.append({"gpu_uuid": parts[0], "pid": int(parts[1]), "used_memory_mib": int(parts[2])})
    return GpuSnapshot(utc=utc, gpus=tuple(gpus), apps=tuple(apps))


def remote_probe(runner: Any, uuid: str) -> bool:
    """Pre-spawn admission probe executed on the *target* host.

    The monitor's own ``nvidia-smi`` says nothing about a tmux/ssh target.  This
    probe asks the host that will run the unit, and applies the same
    free-or-foreign-held rule as ``default_probe``.
    """
    snap = _snapshot_via(runner)
    assert_free(snap, uuid)
    return True


def remote_occupancy(runner: Any, uuid: str) -> bool:
    """Post-spawn check on the target host: the admitted UUID is still visible.

    A process may not have allocated GPU memory at the instant the submit
    returns, so this asserts device identity/visibility, not a memory figure.
    """
    snap = _snapshot_via(runner)
    snap.by_uuid(uuid)
    return True
