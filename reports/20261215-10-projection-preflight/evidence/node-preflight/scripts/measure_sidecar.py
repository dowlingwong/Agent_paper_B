#!/usr/bin/env python3
"""Engineering node preflight: start the pinned D.3c A5 sidecar once under our own lease, read its health,
send the fixed E1 fixture forecast (3 times), verify identity/12-bin output, stop it.  No protected read.
The frozen A5 service is node-independent; the same measured service is compared with both node workers."""
from __future__ import annotations

import json
import os
import sys
import time
from types import SimpleNamespace

PAPER = "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-08/paper"
HARNESS = "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-08/harness"
RUNTIME = "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch08/runtime-08.json"
SPEC = "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch08/launch-08.json"
PORT = int(os.environ.get("SIDECAR_PREFLIGHT_PORT", "18115"))

sys.path.insert(0, PAPER)
os.environ["AR_HARNESS_ROOT"] = HARNESS
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

runtime = json.load(open(RUNTIME))
spec = json.load(open(SPEC))
from r1.c3 import d3c_sidecar, d3c_smoke  # noqa: E402

deployment = d3c_sidecar.bind_d3c_a5(
    runtime["arms_record_path"], spec["pins"]["arms_frozen_record"], runtime["a5_artifacts"],
    base=runtime["a5_base"], host_config=runtime["a5_host_config"],
    manifest_path=runtime["a5_manifest_path"])
assert deployment.digest == spec["pins"]["a5_model"]
online, identity = d3c_smoke._fixed_fixture_parts(SimpleNamespace(pins=spec["pins"]), runtime, deployment.digest)
service = d3c_sidecar.serve(deployment)
url = None
t0 = time.time()
try:
    url = service.start("127.0.0.1", PORT)
    health = d3c_sidecar.check_health(deployment, url)
    load_seconds = time.time() - t0
    prior = d3c_sidecar.make_prior(deployment, url, lambda row: (_ for _ in ()).throw(RuntimeError("fallback")))
    latencies = []
    probs = None
    for _ in range(3):
        t = time.perf_counter()
        forecast = d3c_sidecar.forecast_online(deployment, prior, online)
        latencies.append(time.perf_counter() - t)
        probs = [float(x) for x in forecast.probs]
        assert forecast.fallback is None
        assert forecast.digest == deployment.digest
        assert forecast.version == deployment.version
        assert len(probs) == 12 and all(x >= 0 for x in probs) and abs(sum(probs) - 1.0) <= 1e-6
    result = {
        "schema": "d3c_node_preflight_sidecar/v1", "pass": True, "port": PORT,
        "url": url, "health": health, "deployment_digest": deployment.digest,
        "forecast_version": deployment.version, "fixture_identity": identity,
        "features_bytes_sha256": __import__("hashlib").sha256(online.features_bytes).hexdigest(),
        "prompt_bytes_sha256": __import__("hashlib").sha256(online.prompt_bytes).hexdigest(),
        "model_input_bytes_sha256": __import__("hashlib").sha256(online.model_input_bytes).hexdigest(),
        "cache_key": online.cache_key, "load_seconds": round(load_seconds, 4),
        "forecast_latencies_s": [round(x, 4) for x in latencies],
        "forecast_total_seconds": round(sum(latencies), 4), "probs": probs,
        "protected_partition_reads": 0,
        "node_independence": "fixed A5 service and feature contract; memory/runtime are node-independent",
    }
    print(json.dumps({"event": "sidecar_ready", "load_seconds": round(load_seconds, 4),
                      "url": url, "digest": deployment.digest}), flush=True)
    print(json.dumps({"event": "result", **result}), flush=True)
finally:
    try:
        service.stop()
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"event": "stop_error", "error": f"{type(exc).__name__}: {exc}"}), flush=True)
