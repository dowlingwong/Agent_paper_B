import hashlib, json, sys
from pathlib import Path
PAPER = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-r2/paper")
RT = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime")
LB = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding")
sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as R
NOTE_SHA = "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440"
ADD_SHA = "e0b87f6eb5c64ffc2666eca67011d5da754aeef0c498b4f48b09786932997b66"
launch_raw = (RT / "launch.json").read_bytes()
runtime_raw = (RT / "runtime.json").read_bytes()
launch_sha = hashlib.sha256(launch_raw).hexdigest()
runtime_sha = hashlib.sha256(runtime_raw).hexdigest()
spec = R.LaunchSpec.from_launch(json.loads(launch_raw))
runtime = json.loads(runtime_raw)
note, note_digest = S.load_signed_note(LB / "D3C_SMOKE_AUTHORIZATION_20261213.md", NOTE_SHA)
binding = S.load_launch_binding(LB / "ADDENDUM_D3C_20261213B.md", ADD_SHA, note_digest)
out = S._validate_attempt_root_binding(spec, binding, "/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-01")
focused = S.validate_bindings(note, spec, runtime, launch_spec_sha256=launch_sha,
                              runtime_sha256=runtime_sha, binding=binding)
S.validate_runtime_files(spec, runtime)
print("PASS dry validate_bindings + validate_runtime_files")
print("note_sha256", note_digest)
print("addendum_sha256", ADD_SHA)
print("launch_sha256", launch_sha)
print("runtime_sha256", runtime_sha)
print("attempt_root", out)
print("focused_keys", sorted(focused))
print("proposer_attestation_sha256", runtime["proposer_attestation_sha256"])
print("cgroup", runtime["worker_cgroup_parent"])
print("own_pids", runtime["own_pids"])
