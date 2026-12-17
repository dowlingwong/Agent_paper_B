#!/home/dwong/anaconda3/bin/python3
"""Stub A5 sidecar for the addendum-3 manager/client rehearsal (production Sidecar class, fake loader)."""
import json
import os
import signal
import sys
import time
from pathlib import Path

BASE = Path(sys.argv[1])
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 0
SRC = Path(sys.argv[3])
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
for p in (str(HARNESS / "src"), str(SRC), str(PYDEPS)):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin  # noqa: E402

RAW = [0.1, 0.0, 0.0, 0.05, 0.1, 0.15, 0.2, 0.2, 0.1, 0.05, 0.03, 0.02]
pin = Pin.load(write_fake_pin(BASE / "sidecar-pin"))
sc = Sidecar(pin, FakeLoader({"default": RAW}))
url = sc.start(host="127.0.0.1", port=PORT)
ready = BASE / "sidecar_ready.json"
tmp = BASE / "sidecar_ready.json.tmp"
tmp.write_text(json.dumps({"pid": os.getpid(), "url": url, "digest": sc.digest}, sort_keys=True) + "\n")
os.replace(tmp, ready)


def stop(signum, frame):
    try:
        sc.stop()
    finally:
        sys.exit(0)


signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)
while True:
    time.sleep(1)
