#!/usr/bin/env python3
"""Paper C E2 preflight resource watcher.

Runs as the worker account on deepthought2.  It admits the binding window while
the loopback proposer endpoint is healthy, the load stays under the reviewed
ceiling, and no Paper B job appears on the CPU host.  On any of those failures
it writes a close record and exits; the E2 runner then refuses the window.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import time
import urllib.request

PAPER_B_TOKENS = ("g5_tasl.py", "audit_g5", "d3_analysis", "paperb_", "p4_")


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def atomic(path: Path, value: dict) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, sort_keys=True, indent=1) + "\n")
    os.replace(tmp, path)


def forward_ok(base: str) -> tuple[bool, str | None]:
    try:
        with urllib.request.urlopen(base.rstrip("/") + "/models", timeout=3) as response:
            body = json.load(response)
        models = [m.get("id") for m in body.get("data", [])]
        return bool(models), models[0] if models else None
    except Exception:
        return False, None


def paperb_procs() -> list[str]:
    found = []
    me = os.getpid()
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit() or int(entry.name) == me:
            continue
        try:
            raw = (entry / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
        except OSError:
            continue
        if any(token in raw for token in PAPER_B_TOKENS):
            found.append(f"{entry.name}:{raw[:180]}")
    return found


def main() -> int:
    cli = argparse.ArgumentParser()
    cli.add_argument("--base-url", required=True)
    cli.add_argument("--load-ceiling", type=float, default=64.0)
    cli.add_argument("--status", type=Path, required=True)
    cli.add_argument("--close", type=Path, required=True)
    cli.add_argument("--interval", type=float, default=3.0)
    cli.add_argument("--self-test", action="store_true")
    args = cli.parse_args()

    failures = 0
    high = 0
    while True:
        ok, model = forward_ok(args.base_url)
        load = os.getloadavg()[0]
        procs = paperb_procs()
        reason = None
        if not ok:
            failures += 1
            if failures >= 2 or args.self_test:
                reason = "forward_unavailable"
        else:
            failures = 0
        if load > args.load_ceiling:
            high += 1
            if high >= 3:
                reason = "load_ceiling"
        else:
            high = 0
        if procs:
            reason = "paper_b_demand"
        atomic(args.status, {"admitted": reason is None, "checked_utc": utc(),
                             "forward_ok": ok, "server_model": model,
                             "load_1m": load, "paper_b_procs": procs})
        if reason:
            atomic(args.close, {"admitted": False, "reason": reason,
                                "checked_utc": utc(), "status": str(args.status)})
            return 3
        if args.self_test:
            return 3
        time.sleep(args.interval)


if __name__ == "__main__":
    raise SystemExit(main())
