#!/usr/bin/env python3
"""Publish the Paper C digits E2 admission receipt from deepthought2.

Run this on the worker host under the admitted CPU affinity.  It owns the
receipt while the route is admitted.  The static identity (attempt id,
proposer fields, pinned hashes) is read from ``--identity`` or from an
existing receipt; the watcher adds its own live identity and refreshes
``checked_monotonic_ns`` / ``route_state`` every few seconds.  See
``paperc.e2_route`` for the hold/recovery rules.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import sys

from paperc import e2_route as route


def main() -> int:
    cli = argparse.ArgumentParser()
    cli.add_argument("--receipt", type=Path, required=True)
    cli.add_argument("--identity", type=Path,
                     help="static JSON merged into the receipt (default: the existing receipt)")
    cli.add_argument("--base-url", required=True)
    cli.add_argument("--attempt-id", default=route.DEFAULT_ATTEMPT)
    cli.add_argument("--expected-model", default=route.DEFAULT_MODEL)
    cli.add_argument("--load-ceiling", type=float, default=64.0)
    cli.add_argument("--affinity-size", type=int, default=63)
    cli.add_argument("--interval", type=float, default=route.HEARTBEAT_INTERVAL_S)
    cli.add_argument("--iterations", type=int, help="stop after N healthy heartbeats (tests)")
    cli.add_argument("--self-test", action="store_true",
                     help="one health check; exit 3 when the route is not admitted")
    args = cli.parse_args()

    if args.identity is not None:
        identity = json.loads(args.identity.read_text())
    elif args.receipt.exists():
        identity = json.loads(args.receipt.read_text())
    else:
        print("STOP: --identity is required when the receipt does not exist", file=sys.stderr)
        return 2

    if identity.get("attempt_id") != args.attempt_id:
        print(f"STOP: identity attempt {identity.get('attempt_id')!r} is not {args.attempt_id!r}",
              file=sys.stderr)
        return 2
    identity.update({
        "watcher_pid": os.getpid(),
        "watcher_start_ticks": route.pid_start_ticks(os.getpid()),
        "watcher_boot_id": route.boot_id(),
        "expected_model": args.expected_model,
    })
    watcher = route.RouteWatcher(
        args.receipt, identity, base_url=args.base_url,
        expected_model=args.expected_model, load_ceiling=args.load_ceiling,
        affinity_size=args.affinity_size, interval_s=args.interval)

    def stop(_signum=None, _frame=None):
        watcher.revoke("route watcher stopped", route.RESOURCE)
        raise SystemExit(3)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    return watcher.run(iterations=1 if args.self_test else args.iterations)


if __name__ == "__main__":
    raise SystemExit(main())
