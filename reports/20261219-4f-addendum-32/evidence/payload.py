#!/usr/bin/env python3
"""Synthetic CPU-only HTCondor rehearsal payload for compute/20261219-75 add.32.

Writes deterministic partial evidence (known SHA-256), keeps the slot busy,
and simulates both release callbacks stalled (no self-release). No GPU, model,
data, lease or network access.
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

key = sys.argv[1] if len(sys.argv) > 1 else "unknown"
out = Path("out")
out.mkdir(parents=True, exist_ok=True)
evidence = {
    "schema": "paperb_b4f_cpu_rehearsal_partial/v1",
    "job_key": key,
    "known_content": "partial-evidence-known-hash",
    "release_callbacks": {"primary": "stalled", "fallback": "stalled"},
    "slot_busy": True,
}
raw = (json.dumps(evidence, sort_keys=True, separators=(",", ":")) + "\n").encode()
(out / "partial_evidence.json").write_bytes(raw)
(out / "partial_evidence.sha256").write_text(
    hashlib.sha256(raw).hexdigest() + "  partial_evidence.json\n")
(out / "release_callbacks.json").write_text(json.dumps({
    "primary": "stalled", "fallback": "stalled",
    "started_epoch": time.time(), "pid": os.getpid()}, sort_keys=True) + "\n")
with (out / "trace.log").open("a") as fh:
    fh.write(f"START pid={os.getpid()} key={key} epoch={time.time():.3f}\n")
end = time.time() + 900.0
i = 0
while time.time() < end:
    i += 1
    with (out / "trace.log").open("a") as fh:
        fh.write(f"TICK {i} epoch={time.time():.3f}\n")
    time.sleep(1.0)
