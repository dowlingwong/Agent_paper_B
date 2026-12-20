"""r161: split lock d398e6ad by its recorded source index (lock_sources.json) into two hash-locked files.

Each half is installed from its own index only (no cross-index candidates). Checks: every lock entry is in
exactly one half, entry text is copied byte-for-byte, the union equals the lock, the STOP names are absent.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

W = Path(sys.argv[1])
lock = (W / "lock.txt").read_text()
assert hashlib.sha256(lock.encode()).hexdigest() == "d398e6ad7d144b870ea7efc46cf3ffb5c2966cb175b97fddd3043ea0c4d297bb"
src = json.loads((W / "lock_sources.json").read_text())

entries, cur = [], None
for line in lock.splitlines(keepends=True):
    if line.startswith("#") or not line.strip():
        continue
    if not line.startswith(" "):
        cur = [line]
        entries.append(cur)
    else:
        cur.append(line)
by_name = {}
for e in entries:
    m = re.match(r"([A-Za-z0-9_.\-]+)==([^ ]+) \\", e[0])
    assert m, e[0]
    key = re.sub(r"[-_.]+", "-", m.group(1)).lower()
    assert key not in by_name
    by_name[key] = (m.group(2), "".join(e))
assert len(by_name) == 117, len(by_name)
halves = {"pypi": [], "cu124": []}
seen = set()
for s in src:
    key = re.sub(r"[-_.]+", "-", s["name"]).lower()
    ver, text = by_name[key]
    assert ver == s["version"], (key, ver, s["version"])
    for f in s["files"]:
        assert f"sha256:{f['sha256']}" in text, (key, f["filename"])
    halves[s["source"]].append(text)
    seen.add(key)
assert seen == set(by_name), set(by_name) ^ seen
for stop in ("causal-conv1d", "kev", "laya", "startlux-decide"):
    assert stop not in by_name
for name, items in halves.items():
    body = "".join(items)
    (W / "bundle" / f"lock-{name}.txt").write_text(body)
    print(name, len(items), hashlib.sha256(body.encode()).hexdigest())
