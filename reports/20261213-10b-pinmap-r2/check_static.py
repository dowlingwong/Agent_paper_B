#!/usr/bin/env python3
"""Static, lease-free check of the revised D.3c pin map on TASL-2.

Excluded on purpose (STEP 2/3 outputs):
  * the live proposer /health attestation (produced at step 2 under the TASL-7 lease);
  * the live worker cgroup identity and driver own-pid (created at step 3);
  * any A5 model load, campaign, lease or protected read.

Everything else is checked with the driver's own functions at e277cf48.
"""
import hashlib
import json
import os
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
LAUNCH = ROOT / "launch-r2" / "paper"
HARNESS = ROOT / "launch-r2" / "harness"
RUNTIME = ROOT / "runtime" / "runtime.json"
LAUNCH_JSON = ROOT / "runtime" / "launch.json"

sys.path.insert(0, str(LAUNCH))
sys.path.insert(0, str(HARNESS / "src"))
os.environ["AR_HARNESS_ROOT"] = str(HARNESS)

from r1.c3 import d3c_smoke as S  # noqa: E402
from r1.c3 import d3c_runner as R  # noqa: E402
from r1.c3 import d3c_placement as P  # noqa: E402

fail = []


def _nodespec(path):
    from autoresearch.trackg.node_template import TrackGNodeSpec
    spec = TrackGNodeSpec.from_mapping(json.loads(Path(path).read_text()))
    expected = "65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9"
    if spec.raw_sha256 != expected:
        raise AssertionError(f"node spec {spec.raw_sha256} != {expected}")
    return spec.raw_sha256


def check(label, fn):
    try:
        value = fn()
        print(f"PASS {label}: {value}")
        return value
    except Exception as exc:  # noqa: BLE001
        fail.append((label, repr(exc)))
        print(f"FAIL {label}: {exc!r}")
        return None


runtime = json.loads(RUNTIME.read_text())
# Static stand-ins for the two step-3 values; the launch will write the real ones.
runtime["own_pids"] = [os.getppid()]
runtime["worker_cgroup_parent"] = ("/sys/fs/cgroup/user.slice/user-1008.slice/user@1008.service/"
                                   "app.slice/d3c-smoke-worker-d3c-smoke-20261213b.scope")
runtime["proposer_attestation_sha256"] = "0" * 64
launch = json.loads(LAUNCH_JSON.read_text())
launch["notes"]["smoke_runtime_sha256"] = hashlib.sha256(RUNTIME.read_bytes()).hexdigest()

spec = check("LaunchSpec.from_launch", lambda: R.LaunchSpec.from_launch(launch))
if spec is None:
    print("STOP: launch spec did not parse")
    sys.exit(2)

# The identity is a step-3 output; the static check reads the proposed file and
# replaces only the attestation reader, which needs the live endpoint.
S._validate_proposer_attestation = lambda *a, **k: {"excluded": "step 2"}
check("validate_runtime_files", lambda: S.validate_runtime_files(spec, runtime) or "ok")
check("_validate_staged_node_tree", lambda: S._validate_staged_node_tree(runtime) or "ok")
check("start_code", lambda: S._node_code_manifest(runtime["node_dir"])[0])
check("start_code == pin", lambda: (_ for _ in ()).throw(AssertionError("mismatch"))
      if S._node_code_manifest(runtime["node_dir"])[0] != spec.pins["start_code"] else "equal")
check("node_spec_raw_sha256", lambda: _nodespec(runtime["node_spec_path"]))
check("placement.validate", lambda: P.Request.from_mapping(runtime["placement"]).validate() or "ok")
check("worker host == socket.gethostname()",
      lambda: (_ for _ in ()).throw(AssertionError(socket.gethostname()))
      if spec.worker["host"] != socket.gethostname() else "equal")
check("sidecar pin", lambda: hashlib.sha256(Path(runtime["sidecar_runtime_path"]).read_bytes()).hexdigest())
check("sidecar pin == pins.sidecar",
      lambda: "equal" if hashlib.sha256(Path(runtime["sidecar_runtime_path"]).read_bytes()).hexdigest()
      == spec.pins["sidecar"] else (_ for _ in ()).throw(AssertionError("mismatch")))
check("worker_runtime pin",
      lambda: "equal" if hashlib.sha256(Path(runtime["worker_runtime_path"]).read_bytes()).hexdigest()
      == spec.pins["worker_runtime"] else (_ for _ in ()).throw(AssertionError("mismatch")))
check("sidecar_command[3]", lambda: "equal" if runtime["sidecar_command"][3] == runtime["sidecar_runtime_path"]
      else (_ for _ in ()).throw(AssertionError("mismatch")))

# Admission arithmetic under the projected post-sidecar free memory.
rows = subprocess.check_output(["nvidia-smi", "--query-gpu=uuid,memory.total,memory.free",
                                "--format=csv,noheader,nounits"], text=True).strip().splitlines()
total = free = None
for row in rows:
    uuid, t, f = [v.strip() for v in row.split(",")]
    if uuid == "GPU-4d623e76-7587-ee15-a633-46f60d220d94":
        total, free = int(t), int(f)
check("GPU visible", lambda: f"total={total} free={free}")
request = P.Request.from_mapping(runtime["placement"])
projected_free = free - request.required_sidecar_mib
check("post-load projected free", lambda: f"{projected_free} MiB")
obs = P.Observation.from_mapping({
    "schema": P.OBSERVED_SCHEMA, "host": socket.gethostname(),
    "gpu_uuid": request.endpoint_gpu_uuid, "memory_total_mib": total,
    "memory_free_mib": projected_free, "compute_apps": [],
    "own_pids": [os.getpid()], "sidecar_idle": True, "lease_held": True,
    "endpoint_gpu_uuid": request.endpoint_gpu_uuid,
    "timestamp": "2026-12-13T00:00:00Z", "endpoint_digest": request.deployment_digest,
})
record = check("C8 admission projection", lambda: P.admit(request, obs))
if record:
    print("admission required_mib", record["required_mib"], "free", record["free_mib"],
          "verdict", record["verdict"], "reasons", record["reasons"])

# A short delegated-scope probe: the same unit pattern the launch will use.
probe = subprocess.run([
    "systemd-run", "--user", "--scope", "--collect", "--unit",
    "d3c-pinmap-probe-20261213b", "-p", "Delegate=yes", "-p", "MemoryMax=8G",
    "-p", "MemorySwapMax=0", "sh", "-c",
    'C=$(awk -F: "{print \\$3}" /proc/self/cgroup); echo "$C"; cat /sys/fs/cgroup$C/memory.max; '
    'cat /sys/fs/cgroup$C/memory.swap.max; mkdir /sys/fs/cgroup$C/probe-child && echo MKDIR_OK; '
    'rmdir /sys/fs/cgroup$C/probe-child',
], capture_output=True, text=True, timeout=60)
print("CGROUP_PROBE rc", probe.returncode)
print(probe.stdout.strip())
print(probe.stderr.strip())
if probe.returncode != 0 or "MKDIR_OK" not in probe.stdout:
    fail.append(("cgroup probe", probe.stderr.strip()))

print("FAILURES", len(fail))
for label, err in fail:
    print(" -", label, err)
sys.exit(1 if fail else 0)
