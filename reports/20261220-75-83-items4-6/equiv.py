"""add. 83 item 4: final-code endpoint equivalence against the code quoted verbatim in prediction r5.

usage: python3 -I -B equiv.py RESEARCH_GIT_DIR TIP PREDICTION_MD
For every quoted block ("<path>:<a>–<b> · SHA-256 <digest>" followed by a ```python block) it reports:
- whether the quoted file digest equals the file at TIP;
- whether the quoted block occurs verbatim in the file at TIP, and where;
- otherwise a unified diff between the quoted block and the TIP region that starts at the block's first
  line (the def/class anchor), of equal length plus 40 lines.
Reads git objects only. Prints JSON.
"""
import difflib
import hashlib
import json
import re
import subprocess
import sys

GIT, TIP, PRED = sys.argv[1], sys.argv[2], sys.argv[3]
HEAD = re.compile(r"^(r1/c3/[A-Za-z0-9_/]+\.py):(\d+)\u2013(\d+) \u00b7 SHA-256 ([0-9a-f]{64})$")


def show(path):
    return subprocess.run(["git", "-C", GIT, "show", f"{TIP}:{path}"], capture_output=True, check=True).stdout


lines = open(PRED, encoding="utf-8").read().splitlines()
quotes = []
i = 0
while i < len(lines):
    m = HEAD.match(lines[i])
    if m:
        j = i + 1
        while not lines[j].startswith("```"):
            j += 1
        k = j + 1
        while not lines[k].startswith("```"):
            k += 1
        quotes.append((i + 1, m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), lines[j + 1:k]))
        i = k
    i += 1

out = []
for at, path, a, b, digest, block in quotes:
    data = show(path)
    tip_digest = hashlib.sha256(data).hexdigest()
    flines = data.decode().splitlines()
    n = len(block)
    found = [s + 1 for s in range(len(flines) - n + 1) if flines[s:s + n] == block]
    row = {"prediction_line": at, "path": path, "quoted_lines": [a, b], "quoted_lines_count": n,
           "quoted_sha256": digest, "tip_sha256": tip_digest, "file_unchanged": tip_digest == digest,
           "verbatim_at_tip": bool(found), "tip_lines": [found[0], found[0] + n - 1] if found else None}
    if not found:
        anchor = block[0]
        starts = [s for s, line in enumerate(flines) if line == anchor]
        region = flines[starts[0]:starts[0] + n + 40] if starts else []
        row["anchor_found"] = bool(starts)
        row["diff"] = list(difflib.unified_diff(block, region, "quoted", f"{TIP[:9]}:{path}", lineterm="", n=1))
    out.append(row)
print(json.dumps({"schema": "b4f_item4_endpoint_equivalence/v1", "tip": TIP,
                  "prediction_sha256": hashlib.sha256(open(PRED, "rb").read()).hexdigest(),
                  "quotes": out}, indent=1))
