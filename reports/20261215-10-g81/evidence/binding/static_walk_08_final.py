#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
PAPER = R / "launch-08/paper"
C = R / "launch-binding/launch08"
NOTE = R / "launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
NOTE_SHA = "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440"
ADD = C / "ADDENDUM_D3C_20261215I.md"
ADD_SHA = "97f360d34deb403e505dbfbcae4b8cda0503be802fff7460d5e52b5923128c29"
LAUNCH = C / "launch-08.json"; RUNTIME = C / "runtime-08.json"
EXPECT_LAUNCH = "8833c8849e21d92e21913c79d101100e972ee9f3096e29086bcaa7e7eaeacdf2"; EXPECT_RUNTIME = "7d41d8b7e4fa49981f5cdc45b4144f87c3de470f4abe84755c9b486c3f6abecd"
WATCHDOG_SHA = "747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209"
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
wd = runtime["proposer_release_watchdog"]
assert wd["schema"] == "d3c_proposer_release_watchdog_binding/v1"
assert wd["sha256"] == WATCHDOG_SHA
assert wd["path"] == "/home/dowling/r1_tracks/d3c_proposer_20261215a/runtime/d3c_proposer_release_watchdog.py"
assert wd["argv"] == ["python3", wd["path"], "--proposer-dir", "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer", "--lease", "/home/dowling/r1_locks/gpu0.lock", "--bind", "100.106.74.51", "--port", "8097", "--token-file", "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt"]
assert wd["health_url"] == "http://100.106.74.50:8097/health"
assert wd["release_url"] == "http://100.106.74.50:8097/release"
assert wd["token_file"] == "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt"
assert wd["token_in_bound_files"] is False
assert isinstance(wd["pid"], int) and wd["pid"] > 0
assert wd["token_file_present"] is True
assert wd["token_file_mode"] == "0o600"
assert hashlib.sha256((C / "d3c_proposer_release_watchdog.py").read_bytes()).hexdigest() == WATCHDOG_SHA
wrapper = (C / "run-launch-08.sh").read_text()
for token in ("trap on_exit EXIT", "trap 'exit 130' INT", "trap 'exit 143' TERM", "trap 'exit 129' HUP",
              "X-D3C-Release-Token", "/release", 'exit "$rc"', "addendum I sha256"):
    assert token in wrapper, token
print("PASS bindings, file pins, receipts, launch fixture, preconditions, prior attempts")
print("PASS check_preconditions:", pre["verdict"], "campaigns", pre["campaigns"])
print("PASS _validate_prior_attempts (retry validator):", [r.get("attempt") for r in prior.get("attempts", [])])
print("PASS proposer_release_watchdog binding + sha256 + argv + wrapper EXIT/signal trap")
print("OUT_ROOT_ABSENT", not out.exists() and not out.is_symlink())
