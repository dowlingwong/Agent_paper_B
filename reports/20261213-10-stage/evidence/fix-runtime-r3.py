#!/usr/bin/env python3
"""compute/20261213-10 step 1 (R3-1): add sidecar_env and record the measured worker
peak source in the TASL-2 bound host runtime.json.  No other key is changed."""
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

PATH = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/runtime.json")
PRE = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/runtime.r3-pre.json")
EXPECTED = "4bbdd98977ae17aaa9aeead0b9c17238756e4a73a1dbe99f8c8c2f7967d1fc21"
GPU = "GPU-4d623e76-7587-ee15-a633-46f60d220d94"
SOURCE = ("reports/20261213-10-workerpeak/summary.json (compute report 85ab1b0a3): "
          "TASL-2 three FMNIST baseline runs, whole-process nvidia-smi peak 990 MiB; "
          "declared reserve 1024 MiB")

raw = PATH.read_bytes()
digest = hashlib.sha256(raw).hexdigest()
if digest != EXPECTED:
    sys.exit(f"STOP: runtime.json hash {digest} != expected {EXPECTED}")
if not PRE.exists():
    PRE.write_bytes(raw)
    os.chmod(PRE, 0o444)
r = json.loads(raw)
if "sidecar_env" in r:
    sys.exit("STOP: sidecar_env already present; refusing to overwrite")
r["sidecar_env"] = {"CUDA_VISIBLE_DEVICES": GPU}
r["worker_reserve"]["measured_source"] = SOURCE
with tempfile.NamedTemporaryFile("w", dir=PATH.parent, delete=False) as stream:
    json.dump(r, stream, indent=2, sort_keys=True)
    stream.write("\n")
    stream.flush()
    os.fsync(stream.fileno())
    tmp = Path(stream.name)
os.replace(tmp, PATH)
os.chmod(PATH, 0o644)
new = hashlib.sha256(PATH.read_bytes()).hexdigest()
print("PRE_SHA256", hashlib.sha256(PRE.read_bytes()).hexdigest())
print("NEW_SHA256", new)
print("SIDECAR_ENV", json.dumps(r["sidecar_env"], sort_keys=True))
print("MEASURED_SOURCE", r["worker_reserve"]["measured_source"])
