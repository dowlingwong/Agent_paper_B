#!/usr/bin/env python3
"""Dry pre-lease validation for D.3c launch-03 (no lease, no sidecar, no campaign, no model).

Mirrors run_smoke() up to (and including) load_deployment, plus the live proposer preflight.
The addendum is the draft that Gate B reviews; the launch itself uses the published bytes and sha.
"""
import hashlib
import json
import sys
from pathlib import Path

R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
PAPER = R / "launch-r2/paper"
RT = R / "runtime"
LB = R / "launch-binding"

sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S  # noqa: E402
from r1.c3 import d3c_runner as Rr  # noqa: E402

NOTE = LB / "from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
ADD = LB / "ADDENDUM_D3C_20261213D.md"
LAUNCH = RT / "launch-03.json"
RUNTIME = RT / "runtime-03.json"
OUT = R / "attempts/d3c-smoke-20261213b/launch-03"

note_sha = hashlib.sha256(NOTE.read_bytes()).hexdigest()
add_sha = hashlib.sha256(ADD.read_bytes()).hexdigest()
launch_sha = hashlib.sha256(LAUNCH.read_bytes()).hexdigest()
runtime_sha = hashlib.sha256(RUNTIME.read_bytes()).hexdigest()

note, note_digest = S.load_signed_note(NOTE, note_sha)
binding = S.load_launch_binding(ADD, add_sha, note_digest)
spec = Rr.LaunchSpec.from_launch(json.loads(LAUNCH.read_bytes()))
runtime, runtime_digest = S.load_runtime(RUNTIME, spec.notes.get("smoke_runtime_sha256", ""))
assert runtime_digest == runtime_sha

S.validate_bindings(note, spec, runtime, launch_spec_sha256=launch_sha,
                    runtime_sha256=runtime_sha, binding=binding)
print("PASS validate_bindings")
S.validate_runtime_files(spec, runtime)
print("PASS validate_runtime_files")
check = Rr.check_preconditions(spec)
assert check.get("verdict") == "PASS", check
print("PASS check_preconditions")
assert not Path(NOTE).resolve().is_relative_to(PAPER)
assert not Path(ADD).resolve().is_relative_to(PAPER)
print("PASS note/addendum outside checkout")
out = S._validate_attempt_root_binding(spec, binding, str(OUT))
assert out == OUT.resolve()
print("PASS attempt-root binding", out)
prior = S._validate_prior_attempts(binding, spec, out)
print("PASS prior_attempts", json.dumps(prior, sort_keys=True))
assert not out.exists() and not out.is_symlink()
print("PASS launch-03 root absent")
S.refuse_sealed(out)
print("PASS output root outside sealed tree")
S._validate_live_checkout(PAPER, spec)
print("PASS live paper checkout")
S._validate_harness_checkout(runtime, spec)
print("PASS harness checkout")
S._validate_live_proposer(runtime, spec)
print("PASS live_proposer")
deployment, a3, constants = S.load_deployment(spec, runtime)
print("PASS load_deployment", json.dumps({"a5": deployment.digest, "a3": a3.digest}, sort_keys=True))

print("PASS ALL")
print(json.dumps({
    "note_sha256": note_digest,
    "addendum_sha256": add_sha,
    "launch_spec_sha256": launch_sha,
    "runtime_sha256": runtime_sha,
    "attempt": spec.attempt,
    "launch_id": spec.launch_id,
    "out_root": str(out),
    "attestation_sha256": runtime["proposer_attestation_sha256"],
    "driver_interpreter": runtime.get("driver_interpreter"),
}, indent=1, sort_keys=True))
