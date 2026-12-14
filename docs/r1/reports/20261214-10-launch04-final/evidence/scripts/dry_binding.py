#!/usr/bin/env python3
"""Dry, value-free binding walk for the final D.3c launch-04b bytes.

Calls the driver's own loaders/validators up to (not including) attempt-root creation.
No lease, no sidecar, no campaign, no protected read, nothing written.
"""
import hashlib
import json
import sys
from pathlib import Path

R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
PAPER = R / "launch-04/paper"
C = R / "launch-binding/launch04-candidate"
NOTE = R / "launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
NOTE_SHA = "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440"
ADD = C / "ADDENDUM_D3C_20261213E2.md"
ADD_SHA = "e89d2f617a7de48a74a2038cedd8acb2e58ac382a322b6d9a8fa3e6f106b0847"
LAUNCH = C / "launch-04b.json"
RUNTIME = C / "runtime-04b.json"
EXPECT_LAUNCH = "261c25b4cecc8421ed4c294a9f5da9629283c021ae350a58891d036b2f40a4cd"
EXPECT_RUNTIME = "8229824f5e078937dad7cb302deb49edc3c284edd0dd079c909b9e5f90519f9b"

sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S  # noqa: E402
from r1.c3 import d3c_runner as Run  # noqa: E402

assert hashlib.sha256(ADD.read_bytes()).hexdigest() == ADD_SHA
assert hashlib.sha256(LAUNCH.read_bytes()).hexdigest() == EXPECT_LAUNCH
assert hashlib.sha256(RUNTIME.read_bytes()).hexdigest() == EXPECT_RUNTIME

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
print("PASS load_signed_note + load_launch_binding + load_runtime")
print("PASS validate_bindings")
print("PASS validate_runtime_files")
print("PASS _validate_launch_fixture_receipt:", launch_fixture["call_index"])
print("PASS check_preconditions:", pre["verdict"], "campaigns", pre["campaigns"])
print("PASS _validate_attempt_root_binding:", out)
print("PASS _validate_prior_attempts:", prior.get("current_attempt"), [r.get("attempt") for r in prior.get("attempts", [])])
print("OUT_ROOT_ABSENT", not out.exists() and not out.is_symlink())
