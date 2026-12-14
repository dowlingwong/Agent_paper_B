#!/usr/bin/env python3
"""Gate A live half: the driver's full value-free pre-lease sequence on the final launch-04c bytes."""
import hashlib, json, sys
from pathlib import Path
R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
PAPER = R / "launch-04c/paper"
C = R / "launch-binding/launch04c"
NOTE = R / "launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
NOTE_SHA = "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440"
ADD = C / "ADDENDUM_D3C_20261214E3.md"
ADD_SHA = "19323800175b1f65221c98f42846a37b4fd52f55a0943289f2fb61ef41b54e3e"
LAUNCH = C / "launch-04c.json"
RUNTIME = C / "runtime-04c.json"
EXPECT_LAUNCH = "6bfa55f650f5efda08fe402b252394b19cd5fdd5291f142c7110bcb9aeeff4d3"
EXPECT_RUNTIME = "4098dd5740d8e6b9446193258633095de81de0e84512641dd6f71acfc0e3f458"
assert hashlib.sha256(ADD.read_bytes()).hexdigest() == ADD_SHA
assert hashlib.sha256(LAUNCH.read_bytes()).hexdigest() == EXPECT_LAUNCH
assert hashlib.sha256(RUNTIME.read_bytes()).hexdigest() == EXPECT_RUNTIME
sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as Run
note, note_sha = S.load_signed_note(NOTE, NOTE_SHA)
binding = S.load_launch_binding(ADD, ADD_SHA, note_sha)
launch_raw = LAUNCH.read_bytes()
launch_sha = hashlib.sha256(launch_raw).hexdigest()
spec = Run.LaunchSpec.from_launch(json.loads(launch_raw))
runtime, runtime_sha = S.load_runtime(RUNTIME, spec.notes["smoke_runtime_sha256"])
focused = S.validate_bindings(note, spec, runtime, launch_spec_sha256=launch_sha,
                              runtime_sha256=runtime_sha, binding=binding)
S.validate_runtime_files(spec, runtime)
launch_fixture = S._validate_launch_fixture_receipt(binding, runtime, spec)
pre = Run.check_preconditions(spec)
out_root = spec.notes["launch_id_and_fresh_attempt_root"].split(":", 1)[1]
out = S._validate_attempt_root_binding(spec, binding, out_root)
prior = S._validate_prior_attempts(binding, spec, out)
repo = Path(S.__file__).resolve().parents[2]
S._validate_live_checkout(repo, spec)
S._validate_harness_checkout(runtime, spec)
live = S._validate_live_runtime(runtime, spec)
result = {"schema": "d3c_gate_a_live/v1", "pass": True, "launch_spec_sha256": launch_sha,
          "runtime_sha256": runtime_sha, "addendum_sha256": ADD_SHA,
          "driver_sha256": S.sha256_file(Path(S.__file__)),
          "check_preconditions": pre, "prior_attempts": [r.get("attempt") for r in prior.get("attempts", [])],
          "launch_fixture_call_index": launch_fixture["call_index"],
          "live_runtime": {k: live[k] for k in ("cgroup_parent", "memory_max", "memory_swap_max",
                                                "worker_cpu_list", "gpu_uuid", "gpu_model", "gpu_driver")},
          "live_proposer": live["proposer"], "out_root": str(out), "out_root_absent": not out.exists() and not out.is_symlink()}
(C / "gate-a-live-04c.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PASS validate_bindings")
print("PASS validate_runtime_files")
print("PASS _validate_launch_fixture_receipt:", launch_fixture["call_index"])
print("PASS check_preconditions:", pre["verdict"], "campaigns", pre["campaigns"])
print("PASS _validate_prior_attempts:", [r.get("attempt") for r in prior.get("attempts", [])])
print("PASS _validate_live_checkout")
print("PASS _validate_harness_checkout")
print("PASS _validate_live_runtime:", json.dumps({k: live[k] for k in ("memory_max", "memory_swap_max", "worker_cpu_list", "gpu_uuid", "gpu_model", "gpu_driver")}, sort_keys=True))
print("PASS _validate_live_proposer:", json.dumps(live["proposer"], sort_keys=True))
print("OUT_ROOT_ABSENT", result["out_root_absent"])
