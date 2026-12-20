"""Local -83 batch 2: one racing claimant / reserver per process (test-only).

``python -m r1.tests.local_83_ownership_cli <args.json>``: waits until the ``go`` file exists (so every
process is already running), then performs exactly one ``acquire`` or ``reserve`` and writes the result.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from r1.c3 import b4f_ownership as O
from r1.c3.b4f_checkpoint import CheckpointStop


def main(argv: list[str]) -> int:
    args = json.loads(Path(argv[1]).read_text())
    go = Path(args["go"])
    deadline = time.monotonic() + 60
    while not go.exists():
        if time.monotonic() > deadline:
            raise SystemExit("go file never appeared")
        time.sleep(0.001)
    out = {"who": args["who"]}
    try:
        if args["op"] == "acquire":
            reg = O.OwnershipRegistry(args["registry"], prebound_routes=args["prebound"],
                                        authority_host=args["authority_host"])
            lease = reg.acquire(args["start_id"], route=args["route"], lane=args["lane"], owner=args["who"])
            out.update(ok=True, lease=O.lease_dict(lease))
        elif args["op"] == "reserve":
            adm = O.AggregateAdmission(args["admission"], cap_s=args["cap_s"], authority_host=args["authority_host"])
            rec = adm.reserve(args["start_id"], lane=args["lane"], route=args["route"], generation=1,
                              components=args["components"])
            out.update(ok=True, reservation=rec)
        else:
            raise ValueError(args["op"])
    except CheckpointStop as exc:
        out.update(ok=False, reason=exc.reason, detail=exc.detail)
    Path(args["out"]).write_text(json.dumps(out, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
