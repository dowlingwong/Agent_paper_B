#!/usr/bin/env python3
"""Pre-proposer static walk for launch-04c: bindings, file pins, receipts, prior attempts.
No lease, GPU, model, sidecar or protected read. The live-proposer checks are in Gate A."""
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
assert spec.notes["independent_review_commit"] == binding["independent_review_commit"]
assert binding["driver_sha256"] == S.sha256_file(Path(S.__file__))
S._check_pin_supersessions(S._pin_supersessions(binding["pin_supersessions"]), spec.pins)
assert S._mapping_sha(runtime["paper_file_pins"]) == binding["paper_file_pins_sha256"]
assert S._mapping_sha(runtime["harness_file_pins"]) == binding["harness_file_pins_sha256"]
repo = Path(S.__file__).resolve().parents[2]
for rel, digest in runtime["paper_file_pins"].items():
    S._check_file_pin(repo / rel, digest, f"paper pin {rel}")
for rel, digest in runtime["harness_file_pins"].items():
    S._check_file_pin(Path(runtime["harness_root"]) / rel, digest, f"harness pin {rel}")
S._validate_final_fixture_receipt(binding, spec)
S._validate_matched_suite_receipt(binding, note, spec)
S._validate_launch_fixture_receipt(binding, runtime, spec)
pre = Run.check_preconditions(spec)
out_root = spec.notes["launch_id_and_fresh_attempt_root"].split(":", 1)[1]
out = S._validate_attempt_root_binding(spec, binding, out_root)
prior = S._validate_prior_attempts(binding, spec, out)
print("PASS bindings, file pins, receipts, launch fixture, preconditions, prior attempts")
print("PASS check_preconditions:", pre["verdict"], "campaigns", pre["campaigns"])
print("PASS _validate_prior_attempts:", [r.get("attempt") for r in prior.get("attempts", [])])
print("OUT_ROOT_ABSENT", not out.exists() and not out.is_symlink())
