#!/usr/bin/env python3
"""Synthetic CPU-only HTCondor add33 evidence-preservation payload."""
import hashlib, json, os, sys, time
from pathlib import Path
key = sys.argv[1] if len(sys.argv) > 1 else "unknown"
evidence = {"schema": "paperb_b4f_cpu_add33_partial/v1", "job_key": key,
            "known_content": "add33-partial-evidence-known-hash",
            "release_callbacks": {"primary": "stalled", "fallback": "stalled"},
            "slot_busy": True}
raw = (json.dumps(evidence, sort_keys=True, separators=(",", ":")) + "\n").encode()
Path("partial_evidence.json").write_bytes(raw)
Path("partial_evidence.sha256").write_text(hashlib.sha256(raw).hexdigest() + "  partial_evidence.json\n")
Path("release_callbacks.json").write_text(json.dumps({"primary": "stalled", "fallback": "stalled", "started_epoch": time.time(), "pid": os.getpid()}, sort_keys=True) + "\n")
with open("trace.log", "a") as fh:
    fh.write(f"START pid={os.getpid()} key={key} epoch={time.time():.3f} sha256={hashlib.sha256(raw).hexdigest()}\n")
end = time.time() + 900.0
i = 0
while time.time() < end:
    i += 1
    with open("trace.log", "a") as fh:
        fh.write(f"TICK {i} epoch={time.time():.3f}\n")
    time.sleep(1.0)
