"""Publishable probe extract: header lines, the GPUS/APPS/LEASES sections verbatim, and the PIDS section with
other users' executable paths removed (Name lines dropped). Also records the sha256 of the full raw capture."""
import hashlib
import sys

raw = open(sys.argv[1], "rb").read()
out = [f"# full capture sha256 {hashlib.sha256(raw).hexdigest()} (kept privately; Name lines of other users removed here)"]
for line in raw.decode("ascii").splitlines():
    if line.strip().startswith("Name ") and ":" in line:
        continue
    out.append(line)
open(sys.argv[2], "w").write("\n".join(out) + "\n")
