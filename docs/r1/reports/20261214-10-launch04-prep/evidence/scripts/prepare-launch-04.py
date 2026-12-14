#!/usr/bin/env python3
"""Prepare the D.3c launch-04 bindings on TASL-2 (engineering only; no lease, no launch).

New files only.  runtime-03 / launch-03 / prior-attempts-v3 stay byte-identical.
launch-04 keeps the same launch id, hardware class, pins and cgroup scope; it changes the
launch commit (2bd42a46, driver 83d68cce), the paper checkout, the sidecar argv targets and
the fresh attempt root.  The proposer attestation is the still-valid 2a538b5f receipt; it is
refreshed after Gate B and before launch, together with the runtime hash.
"""
import hashlib
import json
from pathlib import Path

R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
R4 = R / "launch-04"
RT = R / "runtime"
LB = R / "launch-binding"
LAUNCH_ID = "d3c-smoke-20261213b"
ROOT = str(R / "attempts" / LAUNCH_ID / "launch-04")
DRIVER = "/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3"
OWNER = hashlib.sha256(f"{LAUNCH_ID}:launch-04".encode()).hexdigest()
SEAL_01 = "a1f287e18400cc92e4e462640105341b2d37b987724152e510f156be4e382b49"
SEAL_02 = "9b26a1f393c96c3ade97f4fb6f82eadfc5155b7c0c27514b5bc88c7c778c336e"
SEAL_03 = "19b6a505195ce963e07d02fb8432603475595ccd342e89f7c86dc61e56fb224c"
GPU_UUID = "GPU-4d623e76-7587-ee15-a633-46f60d220d94"
GPU_MODEL = "NVIDIA GeForce RTX 4090"
OLD_DRIVER = "d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4"
NEW_DRIVER = "83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d"
REVIEW = "1b3900b4"
PAPER_COMMIT = "2bd42a462cd403fefda8a207b80099e4f7bbecdb"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def repath(value):
    if isinstance(value, str):
        return (value
                .replace(str(R / "launch-r2/paper"), str(R4 / "paper"))
                .replace(str(R / "launch-r2/harness"), str(R4 / "harness")))
    if isinstance(value, list):
        return [repath(v) for v in value]
    if isinstance(value, dict):
        return {k: repath(v) for k, v in value.items()}
    return value


launch_old = json.loads((RT / "launch-03.json").read_text())
runtime_old = json.loads((RT / "runtime-03.json").read_text())

# --- sanity: the paper checkout is the launch commit and the driver hash is the message pin ----
assert sha(R4 / "paper/r1/c3/d3c_smoke.py") == NEW_DRIVER, "driver hash differs from 83d68cce"
assert not (R4 / "paper/r1/c3/d3c_smoke.py").read_text().startswith("STOP"), "driver missing"
assert not (RT / "runtime-04.json").exists() and not (RT / "launch-04.json").exists()
assert not (RT / "intents" / f"{LAUNCH_ID}-launch-04.json").exists()
assert not Path(ROOT).exists()

# --- runtime-04 -------------------------------------------------------------------------------
runtime = repath(json.loads(json.dumps(runtime_old)))
runtime["paper_file_pins"]["r1/c3/d3c_smoke.py"] = NEW_DRIVER
cmd = list(runtime["sidecar_command"])
mapping = {
    str(RT / "launch-03.json"): str(RT / "launch-04.json"),
    str(RT / "runtime-03.json"): str(RT / "runtime-04.json"),
    str(RT / "intents" / f"{LAUNCH_ID}-launch-03.json"): str(RT / "intents" / f"{LAUNCH_ID}-launch-04.json"),
    "8384f8f8a96350a3397c6566398e80da691b485ffdbda7ec390f0a556720f3a0": OWNER,
}
cmd = [mapping.get(arg, arg) for arg in cmd]
runtime["sidecar_command"] = cmd
dump(RT / "runtime-04.json", runtime)

# --- launch-04 --------------------------------------------------------------------------------
launch = json.loads(json.dumps(launch_old))
launch["attempt"] = 4
launch["paper_commit"] = PAPER_COMMIT
notes = dict(launch.get("notes", {}))
notes["launch_id_and_fresh_attempt_root"] = f"{LAUNCH_ID}:{ROOT}"
notes["driver_interpreter"] = DRIVER
notes["smoke_runtime_sha256"] = sha(RT / "runtime-04.json")
notes["independent_review_commit"] = REVIEW
launch["notes"] = notes
dump(RT / "launch-04.json", launch)

# --- prior attempts v4: three sealed attempts, each on the superseded launch commit ----------
prior = {
    "schema": "d3c_prior_attempts/v1",
    "current_attempt": 4,
    "attempts": [
        {"attempt": n, "launch_id": LAUNCH_ID,
         "root": str(R / "attempts" / LAUNCH_ID / f"launch-0{n}"),
         "paper_commit": "e277cf48dbfa0ea811329f457e19ee3ff13c19b7",
         "seal_sha256": seal, "worker_host": "TASL-2", "worker_gpu_uuid": GPU_UUID,
         "gpu_model": GPU_MODEL}
        for n, seal in ((1, SEAL_01), (2, SEAL_02), (3, SEAL_03))
    ],
}
dump(LB / "prior-attempts-v4.json", prior)

# --- self-checks ------------------------------------------------------------------------------
assert sha(R / "attempts" / LAUNCH_ID / "launch-01" / "SHA256SUMS") == SEAL_01
assert sha(R / "attempts" / LAUNCH_ID / "launch-02" / "SHA256SUMS") == SEAL_02
assert sha(R / "attempts" / LAUNCH_ID / "launch-03" / "SHA256SUMS") == SEAL_03
assert (R / "attempts" / LAUNCH_ID / "launch-03" / "STOP.json").exists()
assert cmd[cmd.index("--launch") + 1] == str(RT / "launch-04.json")
assert cmd[cmd.index("--runtime") + 1] == str(RT / "runtime-04.json")
assert cmd[cmd.index("--record") + 1] == str(RT / "intents" / f"{LAUNCH_ID}-launch-04.json")
assert cmd[cmd.index("--paper") + 1] == str(R4 / "paper")
assert not any(arg.endswith("/runtime.json") or "launch-0" in arg and arg.endswith(".json") and
               ("launch-01" in arg or "launch-02" in arg or "launch-03" in arg) for arg in cmd), cmd

print(json.dumps({
    "runtime_04": sha(RT / "runtime-04.json"),
    "launch_04": sha(RT / "launch-04.json"),
    "prior_attempts_v4": sha(LB / "prior-attempts-v4.json"),
    "attempt": launch["attempt"],
    "root": ROOT,
    "owner": OWNER,
    "paper_commit": PAPER_COMMIT,
    "driver_sha256": NEW_DRIVER,
    "independent_review_commit": REVIEW,
    "proposer_attestation_sha256": runtime["proposer_attestation_sha256"],
    "sidecar_launch_arg": cmd[cmd.index("--launch") + 1],
    "sidecar_runtime_arg": cmd[cmd.index("--runtime") + 1],
    "sidecar_record_arg": cmd[cmd.index("--record") + 1],
    "sidecar_paper_arg": cmd[cmd.index("--paper") + 1],
}, indent=1, sort_keys=True))
