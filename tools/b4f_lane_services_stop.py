#!/usr/bin/env python3
"""§4F add. 84 C10: stop one unit's lane GPU services from its durable record.

For the bound Ada release command and the recovery row "the wrapper is gone and its lane services
may still run". The record is ``<lane run root>/services/<unit_id>.json`` (written by
``b4f_lane_services.LaneServices`` before the acquisition is journaled). A group is signalled only
when the recorded leader is still the same process, or when the leader is gone and the group still
exists; a reused pid is never signalled. Prints one JSON line; exit 0 only when every recorded
service group is gone and every recorded port is closed, else 1 (the lease must then stay).
It never touches the lease, the lane journal or any other unit.

    python3 -B tools/b4f_lane_services_stop.py --run-root <lane run root> --unit-id <unit_id>
    python3 -B tools/b4f_lane_services_stop.py --record <path>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from r1.c3 import b4f_lane_services as LS  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--record")
    src.add_argument("--run-root")
    ap.add_argument("--unit-id")
    ap.add_argument("--term-wait-s", type=float, default=LS.RELEASE_TERM_WAIT_S)
    ap.add_argument("--kill-wait-s", type=float, default=LS.RELEASE_KILL_WAIT_S)
    args = ap.parse_args(argv)
    if args.run_root is not None:
        if not args.unit_id:
            ap.error("--run-root needs --unit-id")
        record = Path(args.run_root) / "services" / f"{args.unit_id}.json"
    else:
        record = Path(args.record)
    if not record.is_file():
        print(json.dumps({"record": str(record), "all_stopped": None, "error": "no record"}))
        return 1
    try:
        out = LS.stop_from_record(record, term_wait_s=args.term_wait_s, kill_wait_s=args.kill_wait_s)
    except (LS.LaneServiceError, OSError, ValueError, KeyError) as exc:
        print(json.dumps({"record": str(record), "all_stopped": None,
                          "error": f"{type(exc).__name__}: {exc}"}))
        return 1
    print(json.dumps(out, sort_keys=True))
    return 0 if out["all_stopped"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
