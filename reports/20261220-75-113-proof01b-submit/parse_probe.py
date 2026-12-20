"""Parse a raw probe capture with the real b4f_busy.parse at 1efe727b8 (code root = argv[1], capture = argv[2])."""
import json
import sys

sys.path.insert(0, sys.argv[1])
from r1.c3 import b4f_busy as B  # noqa: E402

text = open(sys.argv[2], "rb").read().decode("ascii")
raw = text.split("== BEGIN_RAW\n", 1)[1].split("== rc ", 1)[0]
rows = B.parse(raw.encode("ascii"))
out = []
for uuid in B.FROZEN_ORDER:
    r = rows[uuid]
    idle = (r["mapping_verified"] and r["processes"] == 0 and r["contexts"] == 0
            and r["excess_memory_bytes"] == 0 and r["leases"] == 0 and r["utilization"] == 0)
    out.append({"index": B.FROZEN_INVENTORY[uuid][0], **r, "completely_idle": idle})
print(json.dumps(out, indent=1))
