#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
PAPER = R / "launch-07/paper"
C = R / "launch-binding/launch07"
NOTE = R / "launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
NOTE_SHA = "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440"
ADD = C / "ADDENDUM_D3C_20261214H.md"
ADD_SHA = "bb7a4b6256d2173b32b4cbce1a8778a39a683037acf8813c2e394dc6b2414ec1"
LAUNCH = C / "launch-07.json"; RUNTIME = C / "runtime-07.json"
EXPECT_LAUNCH = "8cd600a767009dd0f495447ce6ea006e8c1f4a22ff8f7d919ed2eef032258b16"; EXPECT_RUNTIME = "f13442cc9c13a72143bc25b973ed493b2fa4c426e4cb75d26a6d5ec5c17aa93d"
assert hashlib.sha256(ADD.read_bytes()).hexdigest() == ADD_SHA
assert hashlib.sha256(LAUNCH.read_bytes()).hexdigest() == EXPECT_LAUNCH
assert hashlib.sha256(RUNTIME.read_bytes()).hexdigest() == EXPECT_RUNTIME
sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as Run
note, note_sha = S.load_signed_note(NOTE, NOTE_SHA)
binding = S.load_launch_binding(ADD, ADD_SHA, note_sha)
launch_raw = LAUNCH.read_bytes(); launch_sha = hashlib.sha256(launch_raw).hexdigest()
spec = Run.LaunchSpec.from_launch(json.loads(launch_raw))
runtime, runtime_sha = S.load_runtime(RUNTIME, spec.notes["smoke_runtime_sha256"])
assert spec.notes["independent_review_commit"] == binding["independent_review_commit"]
assert binding["driver_sha256"] == S.sha256_file(Path(S.__file__))
S._check_pin_supersessions(S._pin_supersessions(binding["pin_supersessions"]), spec)
assert S._mapping_sha(runtime["paper_file_pins"]) == binding["paper_file_pins_sha256"]
assert S._mapping_sha(runtime["harness_file_pins"]) == binding["harness_file_pins_sha256"]
repo = Path(S.__file__).resolve().parents[2]
for rel, digest in runtime["paper_file_pins"].items(): S._check_file_pin(repo / rel, digest, f"paper pin {rel}")
for rel, digest in runtime["harness_file_pins"].items(): S._check_file_pin(Path(runtime["harness_root"]) / rel, digest, f"harness pin {rel}")
S._validate_final_fixture_receipt(binding, spec)
S._validate_matched_suite_receipt(binding, note, spec, harness_root=Path(runtime["harness_root"]))
S._validate_launch_fixture_receipt(binding, runtime, spec)
pre = Run.check_preconditions(spec)
out_root = spec.notes["launch_id_and_fresh_attempt_root"].split(":", 1)[1]
out = S._validate_attempt_root_binding(spec, binding, out_root)
prior = S._validate_prior_attempts(binding, spec, out, note=note, harness_root=Path(runtime["harness_root"]))
print("PASS bindings, file pins, receipts, launch fixture, preconditions, prior attempts")
print("PASS check_preconditions:", pre["verdict"], "campaigns", pre["campaigns"])
print("PASS _validate_prior_attempts (retry validator):", [r.get("attempt") for r in prior.get("attempts", [])])
print("OUT_ROOT_ABSENT", not out.exists() and not out.is_symlink())
