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


_launch = {}


def bind_launch(unit, env):
    if not UNIT.fullmatch(unit) or unit in _launch:
        raise RuntimeError("invalid or reused scope")
    for name in ("PBC_RUN_KEY", "PBC_ATTEMPT_ID"):
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,199}", env.get(name) or ""):
            raise RuntimeError("invalid run identity")
    if not re.fullmatch(r"GPU-[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}",
                        env.get("CUDA_VISIBLE_DEVICES") or ""):
        raise RuntimeError("single leased GPU UUID required")
    directory = Path(env.get("PBC_D3C_RUN_DIR") or "")
    if not directory.is_absolute() or directory.resolve(strict=True) != directory:
        raise RuntimeError("invalid run directory")
    if not directory.is_dir() or directory.stat().st_uid != os.geteuid():
        raise RuntimeError("invalid run owner")
    if record_path(unit, env).exists():
        raise RuntimeError("scope record exists")
    _launch[unit] = {k: env[k] for k in ("PBC_D3C_RUN_DIR", "PBC_RUN_KEY",
                                         "PBC_ATTEMPT_ID", "CUDA_VISIBLE_DEVICES")}


def record_path(unit, env=None):
    if not UNIT.fullmatch(unit):
        raise RuntimeError("invalid run unit")
    directory = Path((env or _launch.get(unit) or os.environ)["PBC_D3C_RUN_DIR"]).resolve(strict=True)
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
    env = _launch.get(unit, os.environ)
    if any(os.environ.get(k, v) != v for k, v in _launch.get(unit, {}).items()):
        raise RuntimeError("conflicting launch identity")
    doc = json.loads(record_path(unit).read_text())
    scope = inspect_scope(unit)
    if (doc["scope"] != scope or doc["key"] != env["PBC_RUN_KEY"]
            or doc["attempt"] != env["PBC_ATTEMPT_ID"]
            or doc["leader"]["boot_id"] != proc_identity(os.getpid())["boot_id"]
            or doc["gpu"] != env["CUDA_VISIBLE_DEVICES"]):
        raise RuntimeError("scope identity mismatch")
    return scope


def stop_scope(unit):
    try:
        verified(unit)
    except KeyError:
        return False
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise RuntimeError("hold: scope identity unavailable") from exc
    _query("/usr/bin/systemctl", "--user", "stop", "--no-block", unit)
    return True


class OwnedChild:
    """Capture only a directly spawned, unreaped child. Never signal a bare PID."""
    def __init__(self, process, unit, role):
        self.process, self.unit = process, unit
        self.path = record_path(unit).with_suffix(f".{role}-{process.pid}.json")
        self.identity = {**proc_identity(process.pid), "unit": unit, "role": role}
        if role == "sidecar":
            root = verified(unit)["cgroup"]
            driver = proc_identity(os.getpid())["cgroup"]
            if driver not in (root, root + "/driver") or self.identity["cgroup"] != driver:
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


def attest_tree(root, leader, proc=Path("/proc")):
    """Require exact membership at a quiescent checkpoint, including thread children."""
    members = set()
    for directory, _, _ in os.walk(root, onerror=_raise_walk):
        members.update(map(int, (Path(directory) / "cgroup.procs").read_text().split()))
    tree = set()
    todo = [leader]
    while todo:
        pid = todo.pop()
        if pid in tree:
            continue
        tree.add(pid)
        for task in (proc / str(pid) / "task").iterdir():
            todo.extend(map(int, (task / "children").read_text().split()))
    if tree != members:
        raise RuntimeError("scope and process tree differ")
    return sorted(tree)


def _raise_walk(exc):
    raise exc


def delegate(root, memory, gpu):
    unit = os.environ.get("PBC_D3C_SCOPE", "")
    scope = verified(unit)
    pid = os.getpid()
    identity = proc_identity(pid)
    if (root != Path("/sys/fs/cgroup" + scope["cgroup"]) or root.resolve(strict=True) != root
            or identity["cgroup"] != scope["cgroup"] or os.environ["CUDA_VISIBLE_DEVICES"] != gpu
            or identity != json.loads(record_path(unit).read_text())["leader"]
            or attest_tree(root, pid) != [pid]):
        raise RuntimeError("unbound driver")
    required = {"memory", "pids"}
    if not required <= set((root / "cgroup.controllers").read_text().split()):
        raise RuntimeError("missing delegated controllers")
    driver, workers = root / "driver", root / "workers"
    driver.mkdir()
    (driver / "cgroup.procs").write_text("0\n")
    (root / "cgroup.subtree_control").write_text("+memory +pids\n")
    if not required <= set((root / "cgroup.subtree_control").read_text().split()):
        raise RuntimeError("controller delegation failed")
    workers.mkdir()
    (workers / "memory.max").write_text(str(memory))
    (workers / "memory.swap.max").write_text("0")
    if proc_identity(pid)["cgroup"] != scope["cgroup"] + "/driver":
        raise RuntimeError("driver placement failed")
    return attest_tree(root, pid)


if __name__ == "__main__":
    gate(sys.argv[1], sys.argv[2:])
