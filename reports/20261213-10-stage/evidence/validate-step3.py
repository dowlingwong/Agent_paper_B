import hashlib, json, sys
from pathlib import Path
PAPER = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-r2/paper")
RT = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime")
sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as R
launch_raw = (RT / "launch.json").read_bytes()
runtime_raw = (RT / "runtime.json").read_bytes()
spec = R.LaunchSpec.from_launch(json.loads(launch_raw))
runtime = json.loads(runtime_raw)
if spec.notes.get("smoke_runtime_sha256") != hashlib.sha256(runtime_raw).hexdigest():
    raise SystemExit("STOP: launch does not bind the runtime hash")
S.validate_runtime_files(spec, runtime)
print("PASS validate_runtime_files")
print("runtime_sha256", hashlib.sha256(runtime_raw).hexdigest())
print("launch_sha256", hashlib.sha256(launch_raw).hexdigest())
print("cgroup", runtime["worker_cgroup_parent"])
print("own_pids", runtime["own_pids"])
