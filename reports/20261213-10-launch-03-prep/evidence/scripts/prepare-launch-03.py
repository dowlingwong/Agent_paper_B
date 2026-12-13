#!/usr/bin/env python3
"""Prepare the D.3c launch-03 bindings on TASL-2 (engineering only; no lease, no launch).

New files only.  launch-01 and launch-02 files stay byte-identical.  Every path named
by the sidecar argv is repointed at a launch-03 file, including the nested `--runtime`
argument whose stale `runtime.json` (launch-01) caused the launch-02 STOP.
"""
import hashlib
import json
from pathlib import Path

R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
RT = R / "runtime"
LB = R / "launch-binding"
LAUNCH_ID = "d3c-smoke-20261213b"
ROOT = str(R / "attempts" / LAUNCH_ID / "launch-03")
DRIVER = "/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3"
OWNER = hashlib.sha256(f"{LAUNCH_ID}:launch-03".encode()).hexdigest()

SEAL_01 = "a1f287e18400cc92e4e462640105341b2d37b987724152e510f156be4e382b49"
SEAL_02 = "9b26a1f393c96c3ade97f4fb6f82eadfc5155b7c0c27514b5bc88c7c778c336e"
GPU_UUID = "GPU-4d623e76-7587-ee15-a633-46f60d220d94"
GPU_MODEL = "NVIDIA GeForce RTX 4090"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


launch_old = json.loads((RT / "launch-02.json").read_text())
runtime_old = json.loads((RT / "runtime-02.json").read_text())

# --- runtime-03: repoint every launch/record/runtime path and the ownership token -------------
runtime = json.loads(json.dumps(runtime_old))
cmd = list(runtime["sidecar_command"])
mapping = {
    str(RT / "launch.json"): str(RT / "launch-03.json"),
    str(RT / "launch-02.json"): str(RT / "launch-03.json"),
    str(RT / "runtime.json"): str(RT / "runtime-03.json"),
    str(RT / "runtime-02.json"): str(RT / "runtime-03.json"),
    str(RT / "intents" / f"{LAUNCH_ID}-launch-01.json"): str(RT / "intents" / f"{LAUNCH_ID}-launch-03.json"),
    str(RT / "intents" / f"{LAUNCH_ID}-launch-02.json"): str(RT / "intents" / f"{LAUNCH_ID}-launch-03.json"),
    "7a15dce3a3c69c15a68f294ee329eac11b0a007f860eea4eba83b3fa8b7d2d6f": OWNER,
}
cmd = [mapping.get(arg, arg) for arg in cmd]
runtime["sidecar_command"] = cmd
dump(RT / "runtime-03.json", runtime)

# --- launch-03: attempt 3, fresh root, bind runtime-03 --------------------------------------
launch = json.loads(json.dumps(launch_old))
launch["attempt"] = 3
notes = dict(launch.get("notes", {}))
notes["launch_id_and_fresh_attempt_root"] = f"{LAUNCH_ID}:{ROOT}"
notes["driver_interpreter"] = DRIVER
notes["smoke_runtime_sha256"] = sha(RT / "runtime-03.json")
launch["notes"] = notes
dump(RT / "launch-03.json", launch)

# --- prior attempts v3: both sealed attempts, in order --------------------------------------
prior = {
    "schema": "d3c_prior_attempts/v1",
    "current_attempt": 3,
    "attempts": [
        {
            "attempt": 1,
            "launch_id": LAUNCH_ID,
            "root": str(R / "attempts" / LAUNCH_ID / "launch-01"),
            "seal_sha256": SEAL_01,
            "worker_host": "TASL-2",
            "worker_gpu_uuid": GPU_UUID,
            "gpu_model": GPU_MODEL,
        },
        {
            "attempt": 2,
            "launch_id": LAUNCH_ID,
            "root": str(R / "attempts" / LAUNCH_ID / "launch-02"),
            "seal_sha256": SEAL_02,
            "worker_host": "TASL-2",
            "worker_gpu_uuid": GPU_UUID,
            "gpu_model": GPU_MODEL,
        },
    ],
}
dump(LB / "prior-attempts-v3.json", prior)

# --- self-checks on the seals and the new argv ----------------------------------------------
assert sha(R / "attempts" / LAUNCH_ID / "launch-01" / "SHA256SUMS") == SEAL_01
assert sha(R / "attempts" / LAUNCH_ID / "launch-02" / "SHA256SUMS") == SEAL_02
assert not (R / "attempts" / LAUNCH_ID / "launch-03").exists()
assert not (RT / "intents" / f"{LAUNCH_ID}-launch-03.json").exists()
assert cmd[cmd.index("--launch") + 1] == str(RT / "launch-03.json")
assert cmd[cmd.index("--runtime") + 1] == str(RT / "runtime-03.json")
assert cmd[cmd.index("--record") + 1] == str(RT / "intents" / f"{LAUNCH_ID}-launch-03.json")
assert not any(arg.endswith("/runtime.json") or "launch-02.json" in arg or "launch-01.json" in arg
               for arg in cmd), cmd

print(json.dumps({
    "runtime_03": sha(RT / "runtime-03.json"),
    "launch_03": sha(RT / "launch-03.json"),
    "prior_attempts_v3": sha(LB / "prior-attempts-v3.json"),
    "attempt": launch["attempt"],
    "root": ROOT,
    "owner": OWNER,
    "sidecar_launch_arg": cmd[cmd.index("--launch") + 1],
    "sidecar_runtime_arg": cmd[cmd.index("--runtime") + 1],
    "sidecar_record_arg": cmd[cmd.index("--record") + 1],
    "sidecar_paper_arg": cmd[cmd.index("--paper") + 1],
}, indent=1, sort_keys=True))
