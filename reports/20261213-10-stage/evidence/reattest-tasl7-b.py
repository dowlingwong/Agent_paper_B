#!/usr/bin/env python3
"""compute/20261213-10 step 2 correction — rewrite the live TASL-7 attestation and
identity for the endpoint TASL-2 can actually reach (100.106.74.50:8096).  No restart,
no lease change, no campaign."""
import datetime as dt
import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path("/home/dowling/r1_tracks/d3c_proposer_20261213b/proposer")
LEASE = "/home/dowling/r1_locks/gpu0.lock"
GPU = "GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1"
BIN = "/home/dowling/exam-x/work/llama.cpp/build-exam/bin/llama-server"
MODEL = "/home/dowling/exam-x/models/gemma4_31b/google_gemma-4-31B-it-Q4_K_M.gguf"
BASE_URL = "http://100.106.74.50:8096/v1"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


pid = int((ROOT / "server.pid").read_text().split()[0])
assert Path(f"/proc/{pid}").is_dir(), "server not live"
assert os.readlink(f"/proc/{pid}/fd/9") == LEASE, "server lease fd changed"
health = json.loads(subprocess.check_output(
    ["curl", "-fsS", "--max-time", "10", "http://100.106.74.51:8096/health"], text=True))
assert health == {"status": "ok", "pid": pid, "gpu_uuid": GPU, "lease_path": LEASE}, health
gpu_model = subprocess.check_output(
    ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], text=True).strip().splitlines()[0]
model_sha, bin_sha = sha(MODEL), sha(BIN)
observed = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
att = {"schema": "d3c_proposer_attestation/v1", "host": "TASL-7", "gpu_uuid": GPU,
       "gpu_model": gpu_model, "base_url": BASE_URL, "lease_path": LEASE,
       "lease_held": True, "pid": pid, "model_file_sha256": model_sha,
       "server_build_sha256": bin_sha, "observed_utc": observed}
ident = {"model": "gemma4_31b", "base_url": BASE_URL, "model_file_sha256": model_sha,
         "server_build_sha256": bin_sha, "context_tokens": 32768, "thinking": False,
         "schema": "manager_proposal/v2-diff", "cache_prompt": False}
(ROOT / "proposer-attestation.json").write_text(json.dumps(att, indent=1, sort_keys=True) + "\n")
(ROOT / "proposer-identity.json").write_text(json.dumps(ident, indent=1, sort_keys=True) + "\n")
print("ATTESTATION_SHA256", sha(ROOT / "proposer-attestation.json"))
print("IDENTITY_SHA256", sha(ROOT / "proposer-identity.json"))
print("OBSERVED_UTC", observed)
print("BASE_URL", BASE_URL)
print("PID", pid)
