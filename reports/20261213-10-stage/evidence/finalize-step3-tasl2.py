#!/usr/bin/env python3
"""compute/20261213-10 step 3: fill the bound TASL-2 runtime with the fresh TASL-7
attestation, the delegated cgroup parent and the tmux shell PID; then bind the final
runtime hash in launch.json notes.smoke_runtime_sha256.  No lease, no campaign."""
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

RT = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime")
RUNTIME = RT / "runtime.json"
LAUNCH = RT / "launch.json"
ATTEST = RT / "proposer_attestation.json"
EXPECTED_RUNTIME = "89756584393c21e7aedbcc103f4358fd194d1f3a2420cafebf42fb556a7f68cc"
EXPECTED_LAUNCH = "c8ddfd6aecc59762f43d7018084b816fa19d89abdf36a4d00dbf0a63d79b9227"
CGROUP = ("/sys/fs/cgroup/user.slice/user-1008.slice/user@1008.service/app.slice/"
          "d3c-smoke-worker-d3c-smoke-20261213b.scope")
OWN_PIDS = [1184172]
SIGNED_UTC = "2026-12-13T11:06:17Z"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value, indent):
    with tempfile.NamedTemporaryFile("w", dir=Path(path).parent, delete=False) as stream:
        json.dump(value, stream, indent=indent, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
        tmp = Path(stream.name)
    os.replace(tmp, path)
    os.chmod(path, 0o644)


raw = RUNTIME.read_bytes()
if hashlib.sha256(raw).hexdigest() != EXPECTED_RUNTIME:
    sys.exit("STOP: runtime.json changed since the R3-1 fix")
if sha(LAUNCH) != EXPECTED_LAUNCH:
    sys.exit("STOP: launch.json is not the reviewed draft")
r = json.loads(raw)
att = json.loads(ATTEST.read_text())
assert att["schema"] == "d3c_proposer_attestation/v1"
assert att["host"] == "TASL-7"
assert att["base_url"] == r["proposer"]["base_url"], (att["base_url"], r["proposer"]["base_url"])
assert att["lease_held"] is True and att["pid"] > 0
assert att["gpu_uuid"] != r["placement"]["worker_gpu_uuid"]
assert att["observed_utc"] >= SIGNED_UTC
assert Path(CGROUP).is_dir(), CGROUP
assert (Path(CGROUP) / "memory.max").read_text().strip() == "8589934592"
assert (Path(CGROUP) / "memory.swap.max").read_text().strip() == "0"
r["proposer_attestation_sha256"] = sha(ATTEST)
r["worker_cgroup_parent"] = CGROUP
r["own_pids"] = OWN_PIDS
write_json(RUNTIME, r, 2)
runtime_sha = sha(RUNTIME)
launch = json.loads(LAUNCH.read_text())
assert launch["notes"]["smoke_runtime_sha256"] == "<STEP3_RUNTIME_SHA256>"
launch["notes"]["smoke_runtime_sha256"] = runtime_sha
write_json(LAUNCH, launch, 1)
print("ATTESTATION_SHA256", r["proposer_attestation_sha256"])
print("CGROUP", CGROUP)
print("OWN_PIDS", OWN_PIDS)
print("RUNTIME_SHA256", runtime_sha)
print("LAUNCH_SHA256", sha(LAUNCH))
print("LAUNCH_NOTES", json.dumps(launch["notes"], sort_keys=True))
