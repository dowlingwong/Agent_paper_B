#!/usr/bin/env python3
import hashlib, json, os, subprocess, sys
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
LIVE = os.environ.get("D3C_GATE_A_LIVE") == "1"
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
focused = S.validate_bindings(note, spec, runtime, launch_spec_sha256=launch_sha,
                              runtime_sha256=runtime_sha, binding=binding)
S.validate_runtime_files(spec, runtime)
launch_fixture = S._validate_launch_fixture_receipt(binding, runtime, spec)
pre = Run.check_preconditions(spec)
out_root = spec.notes["launch_id_and_fresh_attempt_root"].split(":", 1)[1]
out = S._validate_attempt_root_binding(spec, binding, out_root)
prior = S._validate_prior_attempts(binding, spec, out, note=note, harness_root=Path(runtime["harness_root"]))
repo = Path(S.__file__).resolve().parents[2]
S._validate_live_checkout(repo, spec)
S._validate_harness_checkout(runtime, spec)
wd = runtime["proposer_release_watchdog"]
assert wd["sha256"] == "747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209"
assert hashlib.sha256((C / "d3c_proposer_release_watchdog.py").read_bytes()).hexdigest() == wd["sha256"]
wrapper = (C / "run-launch-08.sh").read_text()
for token in ("trap on_exit EXIT", "trap 'exit 130' INT", "trap 'exit 143' TERM", "trap 'exit 129' HUP",
              "X-D3C-Release-Token", "/release", 'exit "$rc"'):
    assert token in wrapper, token
cg = Path(runtime["worker_cgroup_parent"])
assert cg.is_dir() and not cg.is_symlink(), cg
memory_max = (cg / "memory.max").read_text().strip()
swap_max = (cg / "memory.swap.max").read_text().strip()
assert memory_max == "8589934592" and swap_max == "0", (memory_max, swap_max)
affinity = sorted(os.sched_getaffinity(0))
assert set(runtime["worker_cpu_list"]) <= set(affinity)
for pid in runtime["own_pids"]:
    assert Path(f"/proc/{pid}").stat().st_uid == os.geteuid()
pane_cg = next(l.strip().split("::",1)[1] for l in Path("/proc/self/cgroup").read_text().splitlines() if l.startswith("0::"))
assert pane_cg == runtime["worker_scope"]["driver_scope"]["cgroup"].removeprefix("/sys/fs/cgroup"), pane_cg
live_proposer = None
if LIVE:
    live_proposer = S._validate_live_proposer(runtime, spec)
result = {"schema": "d3c_gate_a_dry08/v1", "pass": True, "launch_spec_sha256": launch_sha,
          "runtime_sha256": runtime_sha, "addendum_sha256": ADD_SHA,
          "driver_sha256": S.sha256_file(Path(S.__file__)),
          "watchdog_sha256": wd["sha256"], "watchdog_argv": wd["argv"],
          "watchdog_binding_static_pass": True, "wrapper_trap_static_pass": True,
          "check_preconditions": pre, "prior_attempts": [r.get("attempt") for r in prior.get("attempts", [])],
          "launch_fixture_call_index": launch_fixture["call_index"],
          "worker_cgroup_parent": str(cg), "memory_max": memory_max, "memory_swap_max": swap_max,
          "driver_cgroup": pane_cg, "own_pids": runtime["own_pids"],
          "proposer_attestation_sha256": runtime["proposer_attestation_sha256"],
          "live_proposer_checked": LIVE, "live_proposer": live_proposer,
          "live_proposer_note": ("Live proposer checked." if LIVE else "Card: fresh proposer and watchdog start only after Gate B; draft runtime-08 binds the last TASL-7 attestation (launch-07) for static checks. Fresh attestation + runtime/launch/addendum re-bind required before final Gate A."),
          "out_root": str(out), "out_root_absent": not out.exists() and not out.is_symlink()}
(C / "gate-a-dry-final-08.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PASS validate_bindings (incl. static proposer attestation)")
print("PASS validate_runtime_files")
print("PASS _validate_launch_fixture_receipt:", launch_fixture["call_index"])
print("PASS check_preconditions:", pre["verdict"], "campaigns", pre["campaigns"])
print("PASS _validate_prior_attempts (retry validator):", [r.get("attempt") for r in prior.get("attempts", [])])
print("PASS _validate_live_checkout")
print("PASS _validate_harness_checkout")
print("PASS static worker cgroup/own-pids:", json.dumps({"cgroup": str(cg), "memory_max": memory_max, "memory_swap_max": swap_max, "driver_cgroup": pane_cg, "own_pids": runtime["own_pids"]}, sort_keys=True))
print("PASS watchdog binding static + wrapper trap static")
if live_proposer is not None:
    print("PASS _validate_live_proposer:", json.dumps(live_proposer, sort_keys=True))
print("LIVE_PROPOSER_CHECKED", LIVE)
print("OUT_ROOT_ABSENT", result["out_root_absent"])
