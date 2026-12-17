#!/usr/bin/env python3
"""Planted cases for compute/20261217-39 addendum 2 (relay CLI and wrapper).

Synthetic/local only: no connection to the two roots, no real SSH.  Checks the
changed relay exposes a parser with required roots, 120 s interval, explicit
--finalize, and wraps remote commands with nice -n 19 and a CPU set that avoids
CPUs 80-87.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
STAGE = BASE / "stage"
WORK = BASE / "relay-cli-work"
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)
RELAY = STAGE / "relay_durable_copy.py"

results = {}


def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""))


spec = importlib.util.spec_from_file_location("relay_under_test", RELAY)
relay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(relay)

parser_fn = getattr(relay, "build_parser", None)
check("relay_exposes_build_parser", callable(parser_fn), "build_parser missing")
if callable(parser_fn):
    parser = parser_fn()
    try:
        parser.parse_args([])
        missing_roots_refused = False
        missing_roots_detail = "accepted"
    except SystemExit as exc:
        missing_roots_refused = exc.code != 0
        missing_roots_detail = exc.code
    check("relay_roots_required", missing_roots_refused, missing_roots_detail)
    args = parser.parse_args(["--source-root", "/s", "--dest-root", "/d"])
    check("relay_default_interval_120", getattr(args, "interval", None) == 120.0,
          getattr(args, "interval", None))
    check("relay_default_no_finalize", getattr(args, "finalize", False) is False,
          getattr(args, "finalize", None))
    args2 = parser.parse_args(["--source-root", "/s", "--dest-root", "/d", "--finalize"])
    check("relay_accepts_finalize_flag", getattr(args2, "finalize", False) is True, args2.finalize)

wrap_fn = getattr(relay, "remote_wrap", None)
wrapped = wrap_fn("python3 -B /x/scripts/durable_copy.py list-finished --root /x") if callable(wrap_fn) else ""
check("relay_wraps_nice_and_cpu_mask",
      callable(wrap_fn) and "nice -n 19" in wrapped and "taskset -c 0-79" in wrapped
      and "80-87" not in wrapped,
      wrapped)

# Fake ssh records the exact command argument for one poll, then fails cleanly.
fakebin = WORK / "fakebin"
fakebin.mkdir()
log = WORK / "ssh-args.log"
fake_ssh = fakebin / "ssh"
fake_ssh.write_text(
    "#!/bin/bash\n"
    f"printf '%s\\n' \"$*\" >> '{log}'\n"
    "exit 1\n")
fake_ssh.chmod(0o755)
env = dict(os.environ)
env["PATH"] = str(fakebin) + os.pathsep + env.get("PATH", "")
p = subprocess.run([sys.executable, "-B", str(RELAY),
                    "--source-host", "src.invalid", "--source-root", "/tmp/synthetic-src",
                    "--dest-host", "dst.invalid", "--dest-root", "/tmp/synthetic-dst",
                    "--interval", "0.01", "--max-polls", "1"],
                   capture_output=True, timeout=60, env=env)
logged = log.read_text() if log.is_file() else ""
check("relay_ssh_command_has_nice_and_cpu_mask",
      p.returncode == 0 and "nice -n 19 taskset -c 0-79" in logged,
      {"rc": p.returncode, "log": logged[-400:], "err": p.stderr.decode(errors="replace")[-200:]})
check("relay_does_not_finalize_without_batch_result_or_flag",
      "FINAL_VERIFIED" not in (p.stdout.decode(errors="replace") + p.stderr.decode(errors="replace")),
      p.stdout.decode(errors="replace")[-300:])

# Missing roots must fail at argument parsing, before any SSH.
p2 = subprocess.run([sys.executable, "-B", str(RELAY), "--source-host", "src.invalid",
                     "--dest-host", "dst.invalid", "--interval", "0.01", "--max-polls", "1"],
                    capture_output=True, timeout=30)
check("relay_cli_refuses_missing_roots",
      p2.returncode == 2 and b"required" in p2.stderr,
      {"rc": p2.returncode, "err": p2.stderr.decode(errors="replace")[-300:]})

print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results},
                 indent=1, sort_keys=True))
sys.exit(0 if all(v["ok"] for v in results.values()) else 1)
