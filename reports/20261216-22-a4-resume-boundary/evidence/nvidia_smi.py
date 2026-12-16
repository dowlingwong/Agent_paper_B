#!/home/dwong/anaconda3/bin/python3
"""Fake nvidia-smi for the compute/20261216-22 /tmp scripted run; no GPU touched."""
import sys

PROP = ("GPU-TEST-PROPOSER", "NVIDIA L40S", 46068, 31000, "570.211.01")
SIDE = ("GPU-TEST-SIDECAR", "NVIDIA L40S", 46068, 28000, "570.211.01")
args = sys.argv[1:]
query = None
for a in args:
    if a.startswith("--query-gpu="):
        query = a.split("=", 1)[1]
if query is not None:
    if "uuid" in query.split(",") and "mem" in query and "index" not in query.split(","):
        print(f"{PROP[0]}, {PROP[3]}")
        print(f"{SIDE[0]}, {SIDE[3]}")
    else:
        for idx, (uuid, name, total, free, driver) in enumerate((PROP, SIDE)):
            print(f"{idx}, {uuid}, {name}, {total}, {free}, {driver}")
    sys.exit(0)
if any(a.startswith("--query-compute-apps=") for a in args):
    sys.exit(0)
print("fake nvidia-smi: unsupported arguments", args, file=sys.stderr)
sys.exit(2)
