"""r162: split lock-cu124.txt (15) into torch (cu124 index only) and the 14 others (nvidia-*, triton), byte-for-byte."""
import hashlib
import sys
from pathlib import Path

B = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r161/bundle")
text = (B / "lock-cu124.txt").read_text()
assert hashlib.sha256(text.encode()).hexdigest() == "7169dac096a74169898b76e6116d71b8c468d2572379c9561ed25fec59c0477c"
entries, cur = [], None
for line in text.splitlines(keepends=True):
    if not line.startswith(" "):
        cur = [line]
        entries.append(cur)
    else:
        cur.append(line)
torch = [e for e in entries if e[0].startswith("torch==")]
rest = [e for e in entries if not e[0].startswith("torch==")]
assert len(torch) == 1 and len(rest) == 14
assert "".join("".join(e) for e in entries) == text
for name, part in (("lock-cu124-torch.txt", torch), ("lock-cu124-rest.txt", rest)):
    body = "".join("".join(e) for e in part)
    (B / name).write_text(body)
    print(name, len(part), hashlib.sha256(body.encode()).hexdigest(), [e[0].split(" ")[0] for e in part])
