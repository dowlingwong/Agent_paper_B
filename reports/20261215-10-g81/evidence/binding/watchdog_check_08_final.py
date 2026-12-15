#!/usr/bin/env python3
import argparse, hashlib, json, os, stat, sys, urllib.request
from pathlib import Path
R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
C = R / "launch-binding/launch08"
RT = C / "runtime-08.json"
WATCHDOG_SHA = "747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209"
TOKEN_TASL2 = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/d3c-proposer-release-token.launch08.txt")
ap = argparse.ArgumentParser()
ap.add_argument("--live", action="store_true")
a = ap.parse_args()
rt = json.loads(RT.read_text())
wd = rt["proposer_release_watchdog"]
assert wd["schema"] == "d3c_proposer_release_watchdog_binding/v1"
assert wd["sha256"] == WATCHDOG_SHA
assert hashlib.sha256((C / "d3c_proposer_release_watchdog.py").read_bytes()).hexdigest() == WATCHDOG_SHA
assert wd["path"] == "/home/dowling/r1_tracks/d3c_proposer_20261215a/runtime/d3c_proposer_release_watchdog.py"
assert wd["argv"] == ["python3", wd["path"], "--proposer-dir", "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer", "--lease", "/home/dowling/r1_locks/gpu0.lock", "--bind", "100.106.74.51", "--port", "8097", "--token-file", "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt"]
assert wd["health_url"] == "http://100.106.74.50:8097/health"
assert wd["release_url"] == "http://100.106.74.50:8097/release"
assert wd["token_file"] == "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt"
assert wd["token_in_bound_files"] is False
assert isinstance(wd.get("pid"), int) and wd["pid"] > 0
assert wd.get("token_file_present") is True
assert wd.get("token_file_mode") == "0o600"
health = None
if a.live:
    with urllib.request.urlopen(wd["health_url"], timeout=10) as response:
        health = json.loads(response.read().decode("utf-8"))
    assert health.get("status") == "ok", health
    assert health.get("proposer_dir") == "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer", health
    assert health.get("lease_path") == "/home/dowling/r1_locks/gpu0.lock", health
    assert health.get("pid") == wd["pid"], (health, wd)
    assert isinstance(health.get("pid"), int) and health["pid"] > 0, health
    assert TOKEN_TASL2.is_file(), TOKEN_TASL2
    mode = stat.S_IMODE(TOKEN_TASL2.stat().st_mode)
    assert mode == 0o600, oct(mode)
    assert TOKEN_TASL2.read_text(encoding="utf-8").strip(), "empty token file"
    assert str(TOKEN_TASL2) not in (C / "runtime-08.json").read_text(), "token path unexpectedly in runtime"
result = {"schema": "d3c_gate_a_watchdog/v1", "pass": True, "draft": not a.live,
          "watchdog_armed": bool(a.live), "watchdog_sha256": WATCHDOG_SHA,
          "watchdog_argv": wd["argv"], "health_url": wd["health_url"],
          "health": health, "token_file_tasl2_present": TOKEN_TASL2.is_file() if a.live else False}
(C / ("gate-a-watchdog-live-08.json" if a.live else "gate-a-watchdog-08.json")).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PASS watchdog binding static" + (" + live GET /health armed + token file 0600" if a.live else " (draft: live not started before Gate B)"))
