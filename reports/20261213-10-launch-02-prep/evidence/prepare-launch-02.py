#!/usr/bin/env python3
"""Prepare D.3c launch-02 bindings on TASL-2 (engineering only; no lease, no launch).

Writes new files only. launch-01's launch.json / runtime.json / addendum / prior-attempts
stay byte-identical.
"""
import hashlib
import json
from pathlib import Path

R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
RT = R / "runtime"
LB = R / "launch-binding"
DRIVER = "/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3"
ROOT = str(R / "attempts" / "d3c-smoke-20261213b" / "launch-02")
LAUNCH_ID = "d3c-smoke-20261213b"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


launch_old = json.loads((RT / "launch.json").read_text())
runtime_old = json.loads((RT / "runtime.json").read_text())

# runtime-02: only the sidecar's launch/record argv paths change (new files, old preserved)
runtime = json.loads(json.dumps(runtime_old))
runtime["driver_interpreter"] = DRIVER
cmd = list(runtime["sidecar_command"])
cmd = [str(RT / "launch-02.json") if a == str(RT / "launch.json") else a for a in cmd]
cmd = [str(RT / "intents" / f"{LAUNCH_ID}-launch-02.json")
       if a == str(RT / "intents" / f"{LAUNCH_ID}-launch-01.json") else a for a in cmd]
runtime["sidecar_command"] = cmd
dump(RT / "runtime-02.json", runtime)

# launch-02: attempt 2, fresh root launch-02, binds runtime-02 and the driver interpreter
launch = json.loads(json.dumps(launch_old))
launch["attempt"] = 2
notes = dict(launch.get("notes", {}))
notes["launch_id_and_fresh_attempt_root"] = f"{LAUNCH_ID}:{ROOT}"
notes["driver_interpreter"] = DRIVER
notes["smoke_runtime_sha256"] = sha(RT / "runtime-02.json")
launch["notes"] = notes
dump(RT / "launch-02.json", launch)

# prior attempts: one row for sealed launch-01; seal = its SHA256SUMS
prior = {
    "schema": "d3c_prior_attempts/v1",
    "current_attempt": 2,
    "attempts": [
        {
            "attempt": 1,
            "launch_id": LAUNCH_ID,
            "root": str(R / "attempts" / LAUNCH_ID / "launch-01"),
            "seal_sha256": "a1f287e18400cc92e4e462640105341b2d37b987724152e510f156be4e382b49",
            "worker_host": "TASL-2",
            "worker_gpu_uuid": "GPU-4d623e76-7587-ee15-a633-46f60d220d94",
            "gpu_model": "NVIDIA GeForce RTX 4090",
        }
    ],
}
dump(LB / "prior-attempts-v2.json", prior)

print(json.dumps({
    "runtime_02": sha(RT / "runtime-02.json"),
    "launch_02": sha(RT / "launch-02.json"),
    "prior_attempts_v2": sha(LB / "prior-attempts-v2.json"),
    "attempt": launch["attempt"],
    "root": ROOT,
    "sidecar_launch_arg": cmd[cmd.index("--launch") + 1],
    "sidecar_record_arg": cmd[cmd.index("--record") + 1],
}, indent=1, sort_keys=True))
