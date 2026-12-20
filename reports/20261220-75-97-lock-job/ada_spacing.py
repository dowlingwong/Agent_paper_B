"""Ada contact spacing guard (compute -75 add. 97): >= 300 s between Ada contacts, one loop.

    python3 -I -B ada_spacing.py check   -> exit 0 only if the last recorded contact is >= 300 s old
    python3 -I -B ada_spacing.py stamp   -> record "now" as the latest contact (run right after contacting)

Use as:  python3 -I -B .../ada_spacing.py check && /usr/bin/ssh ... ; python3 -I -B .../ada_spacing.py stamp
A missing or unreadable state file refuses (fail closed) unless seeded with `seed ISO_UTC`.
"""
import datetime as dt
import json
import os
import sys

STATE = "/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/ada_last_contact.json"
MIN_S = 300.0


def now() -> float:
    return dt.datetime.now(dt.timezone.utc).timestamp()


def write(ts: float, note: str) -> None:
    tmp = STATE + ".tmp"
    with open(tmp, "w") as fh:
        json.dump({"last_contact_utc": dt.datetime.fromtimestamp(ts, dt.timezone.utc).isoformat(),
                   "last_contact_ts": ts, "note": note}, fh)
    os.replace(tmp, STATE)


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "check":
        try:
            last = float(json.load(open(STATE))["last_contact_ts"])
        except (OSError, ValueError, KeyError, TypeError):
            print("ada_spacing: no readable last-contact record; refusing", file=sys.stderr)
            return 3
        gap = now() - last
        if gap < MIN_S:
            print(f"ada_spacing: last contact {gap:.0f} s ago (< {MIN_S:.0f} s); refusing", file=sys.stderr)
            return 3
        print(f"ada_spacing: ok, last contact {gap:.0f} s ago")
        return 0
    if cmd == "stamp":
        write(now(), "stamp")
        return 0
    if cmd == "seed" and len(argv) == 3:
        write(dt.datetime.fromisoformat(argv[2].replace("Z", "+00:00")).timestamp(), "seed")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
