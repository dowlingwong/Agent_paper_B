"""Ada scope gate. Never infer ownership from a user, GPU or process name."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

# The remaining 60.21065 seconds cover stop escalation and confirmed release.
RUNTIME = 8380
GRACE = 3
ROOT = Path("/data1/zli538/paperbc_ada_20261219/d3c")
UNIT = re.compile(r"pbc-d3c-[0-9a-f]{32}\.scope")


def proc_identity(pid):
    fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    group, = (line[3:] for line in Path(f"/proc/{pid}/cgroup").read_text().splitlines()
              if line.startswith("0::"))
    return {"pid": pid, "start_ticks": int(fields[19]), "cgroup": group,
            "boot_id": Path("/proc/sys/kernel/random/boot_id").read_text().strip()}


def _query(*args):
    return subprocess.check_output(args, timeout=2, text=True).strip()


def inspect_scope(unit):
    if not UNIT.fullmatch(unit):
        raise RuntimeError("invalid scope name")
    if _query("/usr/bin/loginctl", "show-user", str(os.getuid()), "-p", "Linger", "--value") != "yes":
        raise RuntimeError("user manager does not linger")
    props = dict(line.split("=", 1) for line in _query(
        "/usr/bin/systemctl", "--user", "show", unit, "--no-pager").splitlines() if "=" in line)
    if (props.get("Id") != unit or props.get("ActiveState") != "active"
            or props.get("Transient") != "yes" or props.get("KillMode") != "control-group"
            or props.get("SendSIGKILL") != "yes" or props.get("TimeoutStopUSec") != "3s"
            or props.get("RuntimeMaxUSec") not in {"2h 19min 40s", "8380s"}
            or not re.fullmatch("[0-9a-f]{32}", props.get("InvocationID", ""))
            or props["InvocationID"] == "0" * 32
            or not props.get("ControlGroup", "").endswith("/" + unit)):
        raise RuntimeError("unverified transient scope")
    return {"unit": unit, "invocation": props["InvocationID"], "cgroup": props["ControlGroup"],
            "activation_us": int(props["ActiveEnterTimestampMonotonic"])}


def record_path(unit):
    if not UNIT.fullmatch(unit):
        raise RuntimeError("invalid run unit")
    directory = Path(os.environ["PBC_D3C_RUN_DIR"]).resolve(strict=True)
    if not directory.is_relative_to(ROOT) or directory == ROOT or directory.stat().st_mode & 0o077:
        raise RuntimeError("need a private run directory")
    return directory / (unit + ".json")


def persist(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, sort_keys=True)
        handle.flush()
        os.fsync(handle.fileno())
    fd = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def verified(unit):
    doc = json.loads(record_path(unit).read_text())
    scope = inspect_scope(unit)
    if (doc["scope"] != scope or doc["key"] != os.environ["PBC_RUN_KEY"]
            or doc["attempt"] != os.environ["PBC_ATTEMPT_ID"]
            or doc["leader"]["boot_id"] != proc_identity(os.getpid())["boot_id"]
            or doc["gpu"] != os.environ["CUDA_VISIBLE_DEVICES"]):
        raise RuntimeError("scope identity mismatch")
    return scope


def stop_scope(unit):
    verified(unit)
    _query("/usr/bin/systemctl", "--user", "stop", "--no-block", unit)


class OwnedChild:
    """Capture only a directly spawned, unreaped child. Never signal a bare PID."""
    def __init__(self, process, unit, role):
        self.process, self.unit = process, unit
        self.path = record_path(unit).with_suffix(f".{role}-{process.pid}.json")
        self.identity = {**proc_identity(process.pid), "unit": unit, "role": role}
        if role == "sidecar" and self.identity["cgroup"] != verified(unit)["cgroup"]:
            raise RuntimeError("sidecar outside driver scope")
        if process.poll() is not None:
            raise RuntimeError("child exited during registration")
        persist(self.path, self.identity)

    def send(self, sig):
        if self.process.poll() is not None:
            return
        fd = os.pidfd_open(self.process.pid)
        try:
            if (self.identity != json.loads(self.path.read_text())
                    or {**proc_identity(self.process.pid), "unit": self.unit,
                        "role": self.identity["role"]} != self.identity):
                raise RuntimeError("child identity mismatch")
            signal.pidfd_send_signal(fd, sig)
        finally:
            os.close(fd)


def gate(unit, argv):
    scope = inspect_scope(unit)
    leader = proc_identity(os.getpid())
    gpu = os.environ.get("CUDA_VISIBLE_DEVICES", "")
    if (not re.fullmatch(r"GPU-[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", gpu)
            or scope["cgroup"] != leader["cgroup"] or not argv):
        raise RuntimeError("scope, payload or UUID missing")
    activation = scope["activation_us"]
    if not 0 < activation <= time.monotonic_ns() // 1000:
        raise RuntimeError("unverified activation clock")
    persist(record_path(unit), {"task": "compute/20261219-76", "key": os.environ["PBC_RUN_KEY"],
                                "attempt": os.environ["PBC_ATTEMPT_ID"],
                                "scope": scope, "leader": leader, "gpu": gpu,
                                "expiry_us": activation + RUNTIME * 1000000})
    os.environ["PBC_D3C_SCOPE"] = unit
    verified(unit)
    os.execvp(argv[0], argv)


if __name__ == "__main__":
    gate(sys.argv[1], sys.argv[2:])
