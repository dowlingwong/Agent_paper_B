"""Enforce one leased CUDA device for a D.3b job and its child processes."""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
from collections import defaultdict

from r1.c3.d3.endpoint_guard import EndpointStop, HostProbe, STOP_RC
from r1.c3.d3.launch import LaunchStop
from r1.c3.d3.probe import check_ssh_lease_fd, gpu_selector_from_lease

THREAD_VARS = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS")
CUDA_ENTRY = b"CUDA_VISIBLE_DEVICES="


def check_cpu_binding(route, *, lease_fd=8):
    """Verify the manifest's leased 16-CPU set before exec or inspection."""
    if not isinstance(route, dict):
        raise LaunchStop("D.3b requires a manifest route")
    spec = route.get("cpu_affinity")
    lease = route.get("cpu_lease_path")
    match = re.fullmatch(r"(\d+)-(\d+)", spec) if isinstance(spec, str) else None
    if not match or not isinstance(lease, str) or Path(lease).name != f"cpus-{spec}.lock":
        raise LaunchStop("D.3b requires a CPU range and its matching lease path")
    start, end = map(int, match.groups())
    affinity = getattr(os, "sched_getaffinity", None)
    if end - start != 15 or affinity is None or affinity(0) != set(range(start, end + 1)):
        raise LaunchStop("D.3b taskset must match the manifest's contiguous 16-CPU set")
    if any(key in os.environ for key in THREAD_VARS):
        raise LaunchStop("D.3b requires the D.3a thread environment without thread-count overrides")
    try:
        if not os.path.samestat(os.fstat(lease_fd), os.stat(lease)):
            raise LaunchStop("inherited CPU lease descriptor differs from the manifest lease")
        fcntl.flock(lease_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        raise LaunchStop("could not confirm the inherited CPU lease") from exc
    return spec


def leased_environment(lease, uuid, *, probe, lease_fd=9):
    """Check the inherited lock and live UUID before executing a CUDA process."""
    gpu_selector_from_lease(lease, uuid)
    check_ssh_lease_fd(lease, fd=lease_fd)
    if probe.lease_gpu_uuid(lease) != uuid:
        raise LaunchStop("leased card's live UUID differs from the declared GPU UUID")
    return {**os.environ, "CUDA_VISIBLE_DEVICES": uuid}


def job_pids(process_table, root):
    """Select the live job tree from a PID/PPID snapshot."""
    children = defaultdict(list)
    known = set()
    for line in process_table.splitlines():
        if line.strip():
            pid, parent = map(int, line.split())
            children[parent].append(pid)
            known.add(pid)
    if root not in known:
        raise LaunchStop("cannot inspect the D.3b job tree because its root PID is absent")
    pending, found = [root], set()
    while pending:
        pid = pending.pop()
        if pid not in found:
            found.add(pid)
            pending.extend(children[pid])
    return found


def check_gpu_processes(apps, own_pids, uuid, required_pids):
    """Require each registered GPU service on the lease, and refuse any job PID off it."""
    required_pids = set(required_pids)
    if not required_pids <= own_pids:
        raise LaunchStop("a required GPU service is outside the D.3b job tree")
    devices = {row["pid"]: set() for row in apps if row["pid"] in own_pids}
    for row in apps:
        if row["pid"] in devices:
            devices[row["pid"]].add(row["gpu_uuid"])
    stray = sorted(pid for pid, cards in devices.items() if cards != {uuid})
    if stray:
        raise LaunchStop(f"D.3b job PID(s) appeared on another card: {stray}")
    if not required_pids <= devices.keys():
        raise LaunchStop("a required GPU service has no compute context on the lease")
    return sorted(devices)


def check_process_environments(pids, uuid, *, required_pids, proc=Path("/proc")):
    """Inspect only the CUDA assignment of processes in the job snapshot."""
    expected = [CUDA_ENTRY + uuid.encode("ascii")]
    for pid in sorted(pids):
        try:
            data = (proc / str(pid) / "environ").read_bytes()
        except (FileNotFoundError, ProcessLookupError):
            if pid in required_pids:
                raise LaunchStop(f"required D.3b job PID {pid} exited during inspection") from None
            continue
        assignments = [value for value in data.split(b"\0") if value.startswith(CUDA_ENTRY)]
        if assignments != expected:
            raise LaunchStop(f"D.3b job PID {pid} lacks the exact leased CUDA environment")


def check_job(probe, uuid, root, required_pids, *, include_pid=None):
    table = subprocess.run(["ps", "-eo", "pid=,ppid="], check=True, capture_output=True, text=True)
    own = job_pids(table.stdout, root)
    if include_pid is not None and include_pid not in own:
        raise LaunchStop("the campaign process is outside its D.3b job tree")
    pids = check_gpu_processes(probe.compute_apps(), own, uuid, required_pids)
    required = {root, *pids}
    if include_pid is not None:
        required.add(include_pid)
    check_process_environments(own, uuid, required_pids=required, proc=Path(probe.proc_root))
    return pids


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--lease", required=True)
    parser.add_argument("--gpu-uuid", required=True)
    sub = parser.add_subparsers(dest="action", required=True)
    launch = sub.add_parser("exec")
    launch.add_argument("command", nargs=argparse.REMAINDER)
    check = sub.add_parser("check")
    check.add_argument("--job-pid", type=int, required=True)
    check.add_argument("--gpu-pid", type=int, action="append", required=True)
    args = parser.parse_args(argv)
    try:
        route = json.loads(args.manifest.read_text())["route"]
        cpu_affinity = check_cpu_binding(route)
        probe = HostProbe()
        environment = leased_environment(args.lease, args.gpu_uuid, probe=probe)
        if args.action == "exec":
            command = args.command[1:] if args.command[:1] == ["--"] else args.command
            if not command:
                parser.error("exec requires a command")
            os.execvpe(command[0], command, environment)

        pids = check_job(probe, args.gpu_uuid, args.job_pid, args.gpu_pid)
        print(json.dumps({"gpu_uuid": args.gpu_uuid, "gpu_pids": pids, "cpu_affinity": cpu_affinity,
                          "status": "pass"}, sort_keys=True))
    except (EndpointStop, LaunchStop, KeyError, TypeError, OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(STOP_RC, f"STOP: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
