#!/home/dwong/anaconda3/bin/python3
"""Start check for the §4A /work root: free bytes and free entries >= 2x remaining need.

Remaining need is derived from the conservative per-campaign and per-audit-fit
measurements in compute/20261216-19:
  per campaign   853,754 bytes / 127 entries
  per audit fit  19,221,276 / 2,240 bytes / 11,972 / 2,240 entries
The check prints raw statvfs values and the required headroom, and writes a receipt
when --receipt is supplied.  It never writes outside the /work root and never starts
a service or campaign.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time
from pathlib import Path

PER_CAMPAIGN_BYTES = 853_754
PER_CAMPAIGN_ENTRIES = 127
AUDIT_FITS_TOTAL = 2_240
AUDIT_FITS_BYTES = 19_221_276
AUDIT_FITS_ENTRIES = 11_972
MULTIPLIER = 2


def remaining_need(campaigns: int, audit_fits: int) -> tuple[int, int]:
    if campaigns < 0 or audit_fits < 0 or audit_fits > AUDIT_FITS_TOTAL:
        raise ValueError("remaining campaigns/audit fits out of range")
    bytes_need = campaigns * PER_CAMPAIGN_BYTES + math.ceil(
        audit_fits * AUDIT_FITS_BYTES / AUDIT_FITS_TOTAL)
    entry_need = campaigns * PER_CAMPAIGN_ENTRIES + math.ceil(
        audit_fits * AUDIT_FITS_ENTRIES / AUDIT_FITS_TOTAL)
    return int(bytes_need), int(entry_need)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--remaining-campaigns", type=int, required=True)
    ap.add_argument("--remaining-audit-fits", type=int, required=True)
    ap.add_argument("--receipt", type=Path)
    args = ap.parse_args(argv)
    root = args.root.resolve()
    if not root.is_dir():
        print(f"STOP: storage root missing: {root}")
        return 2
    try:
        need_bytes, need_entries = remaining_need(args.remaining_campaigns,
                                                   args.remaining_audit_fits)
        st = os.statvfs(root)
        free_bytes = int(st.f_bavail) * int(st.f_frsize)
        free_entries = int(st.f_favail)
    except (OSError, ValueError) as exc:
        print(f"STOP: storage start check failed: {type(exc).__name__}: {exc}")
        return 2
    required_bytes = MULTIPLIER * need_bytes
    required_entries = MULTIPLIER * need_entries
    ok = free_bytes >= required_bytes and free_entries >= required_entries
    doc = {
        "schema": "paperb_a4_storage_start_check/v1",
        "checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "root": str(root),
        "command_free_bytes": f"python3 -c 'import os; s=os.statvfs(\"{root}\"); print(s.f_bavail*s.f_frsize)'",
        "command_free_entries": f"python3 -c 'import os; s=os.statvfs(\"{root}\"); print(s.f_favail)'",
        "free_bytes": free_bytes,
        "free_entries": free_entries,
        "remaining_campaigns": args.remaining_campaigns,
        "remaining_audit_fits": args.remaining_audit_fits,
        "remaining_need_bytes": need_bytes,
        "remaining_need_entries": need_entries,
        "multiplier": MULTIPLIER,
        "required_free_bytes": required_bytes,
        "required_free_entries": required_entries,
        "pass": bool(ok),
    }
    line = json.dumps(doc, sort_keys=True)
    print(line)
    if args.receipt is not None:
        try:
            args.receipt.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            args.receipt.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
        except OSError as exc:
            print(f"STOP: cannot write start-check receipt: {exc}")
            return 2
    return 0 if ok else 3


if __name__ == "__main__":
    raise SystemExit(main())
