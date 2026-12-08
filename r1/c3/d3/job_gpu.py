"""Enforce one leased CUDA device for a D.3b job and its child processes."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from collections import defaultdict

from r1.c3.d3.endpoint_guard import EndpointStop, HostProbe, STOP_RC
from r1.c3.d3.launch import LaunchStop
from r1.c3.d3.probe import check_ssh_lease_fd, gpu_selector_from_lease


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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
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
        probe = HostProbe()
        environment = leased_environment(args.lease, args.gpu_uuid, probe=probe)
        if args.action == "exec":
            command = args.command[1:] if args.command[:1] == ["--"] else args.command
            if not command:
                parser.error("exec requires a command")
            os.execvpe(command[0], command, environment)

        table = subprocess.run(["ps", "-eo", "pid=,ppid="], check=True, capture_output=True, text=True)
        pids = check_gpu_processes(probe.compute_apps(), job_pids(table.stdout, args.job_pid),
                                   args.gpu_uuid, args.gpu_pid)
        print(json.dumps({"gpu_uuid": args.gpu_uuid, "gpu_pids": pids, "status": "pass"}, sort_keys=True))
    except (EndpointStop, LaunchStop, OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(STOP_RC, f"STOP: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
