#!/usr/bin/env python3
"""§4F add. 92 item 3: the bound settlement commands of a containment plan (``drain_argv``, ``release_argv``).

Both run after a containment path terminated the job tree, from that path's settlement; the job may be
gone. Each prints one JSON line.

    drain:   poll the pinned busy probe until the lane's bound card shows no process, context, excess
             memory or utilization (its own lease is still there), at most --wait-s; exit 0 only when
             drained.
    release: stop the unit's lane services from their durable record (``--no-services`` only when the
             unit started none), then journal the release and drop exactly this unit's lease entry;
             exit 0 only when released. Any doubt keeps the lease (card busy).

    python3 -B tools/b4f_lane_settle.py drain   --lane-id L [--wait-s 7]
    python3 -B tools/b4f_lane_settle.py release --lane-id L --unit-id U [--no-services]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from r1.c3 import b4f_lane_launch as LL  # noqa: E402
from r1.c3 import b4f_lane_services as LS  # noqa: E402


def _binder(args):
    return LL.production_binder(args.lane_id)


def drain(args, binder=None, probe=None, sleep=time.sleep, clock=time.time) -> tuple[int, dict]:
    binder = binder or _binder(args)
    probe = probe or LL.production_probe()
    end, polls, out = clock() + float(args.wait_s), 0, None
    while True:
        polls += 1
        out = LL.drained(binder, probe)
        if out["drained"] or clock() >= end:
            break
        sleep(min(1.0, max(0.0, end - clock())))
    out = dict(out, polls=polls, done_at=clock())
    return (0 if out["drained"] else 1), out


def release(args, binder=None, registry=LL.REGISTRY) -> tuple[int, dict]:
    binder = binder or _binder(args)
    record = binder.dir / "services" / f"{args.unit_id}.json"
    if args.no_services:
        if record.exists():
            raise ValueError(f"--no-services, but a lane-service record exists: {record}")
        stop = None
    else:
        if not record.is_file():
            raise ValueError(f"no lane-service record {record} (use --no-services only if none started)")
        stop = lambda: LS.stop_from_record(record)  # noqa: E731
    out = LL.settle_release(binder, args.unit_id, registry=registry, stop_services=stop)
    return 0, out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("drain")
    d.add_argument("--lane-id", required=True)
    # settlement runs drain under DRAIN_S = 10 s (F + 5 .. F + 15); leave the last probe room inside it
    d.add_argument("--wait-s", type=float, default=7.0)
    r = sub.add_parser("release")
    r.add_argument("--lane-id", required=True)
    r.add_argument("--unit-id", required=True)
    r.add_argument("--no-services", action="store_true")
    args = ap.parse_args(argv)
    try:
        rc, out = drain(args) if args.cmd == "drain" else release(args)
    except (ValueError, OSError, KeyError, LS.LaneServiceError) as exc:
        print(json.dumps({"cmd": args.cmd, "ok": False, "error": f"{type(exc).__name__}: {exc}"}))
        return 1
    print(json.dumps(dict(out, cmd=args.cmd, ok=rc == 0), sort_keys=True, default=str))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
