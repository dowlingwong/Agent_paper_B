#!/usr/bin/env python3
"""launch-05 Gate A fork+join probe: child joins a run cgroup via the SAME join_cgroup_preexec path."""
import os, sys
from pathlib import Path
HARNESS = sys.argv[2] if len(sys.argv) > 2 else "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-04c/harness"
sys.path.insert(0, HARNESS + "/src")
from autoresearch.trackg import isolation
W = Path(sys.argv[1])
def selfcg():
    for line in open("/proc/self/cgroup"):
        if line.startswith("0::"):
            return line.strip().split("::", 1)[1]
print("DRIVER_CGROUP", selfcg(), flush=True)
rc = isolation.RunCgroup.create(W, "probe-launch05")
r, w = os.pipe()
pid = os.fork()
if pid == 0:
    os.close(r)
    try:
        isolation.join_cgroup_preexec(rc)()
        msg = "CHILD_CGROUP " + selfcg()
    except OSError as exc:
        msg = "JOIN_ERR %r" % (exc,)
    os.write(w, msg.encode())
    os._exit(0)
os.close(w)
data = os.read(r, 4096).decode()
os.waitpid(pid, 0)
print(data.strip(), flush=True)
print("RUN_CGROUP", rc.path, flush=True)
print("RUN_PROCS", rc.procs(), flush=True)
child_cg = data.split("CHILD_CGROUP ", 1)[1].strip() if data.startswith("CHILD_CGROUP ") else ""
run_cg = str(rc.path).removeprefix("/sys/fs/cgroup")
ok = child_cg == run_cg
removed = rc.remove()
print("RUN_CGROUP_REMOVED", removed, flush=True)
print("PROBE", "PASS" if ok and removed else "FAIL", flush=True)
sys.exit(0 if ok and removed else 3)
