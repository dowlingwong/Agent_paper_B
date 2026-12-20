"""Summarise the r161 outputs: build vs lock, S2a before/after, trace outcome and watched attempts."""
import hashlib
import json
import re
import sys
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r161")
O = W / sys.argv[1]


def norm(n): return re.sub(r"[-_.]+", "-", n).lower()


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


for n in sorted(p.name for p in O.iterdir()):
    print(f"{sha(O / n)}  {n}")
print("== status", (O / "status").read_text().strip() if (O / "status").exists() else None)
lock = {}
for line in (W / "lock.txt").read_text().splitlines():
    m = re.match(r"([A-Za-z0-9_.\-]+)==([^ ]+) \\", line)
    if m:
        lock[norm(m.group(1))] = m.group(2)
if (O / "freeze.txt").exists():
    fr = {}
    for line in (O / "freeze.txt").read_text().splitlines():
        m = re.match(r"([A-Za-z0-9_.\-]+)==(\S+)$", line.strip())
        if m:
            fr[norm(m.group(1))] = m.group(2)
        elif line.strip():
            print("freeze other:", line)
    print("== freeze entries", len(fr), "lock", len(lock), "equal", fr == lock)
    for k in sorted(set(fr) | set(lock)):
        if fr.get(k) != lock.get(k):
            print("  diff", k, "freeze", fr.get(k), "lock", lock.get(k))
for n in ("s2a_before.json", "s2a_after.json"):
    if (O / n).exists():
        print("==", n, (O / n).read_text().strip())
if (O / "trace.json").exists():
    d = json.loads((O / "trace.json").read_text())
    print("== trace", d["version"].split()[0], d["executable"], "dont_write_bytecode", d["dont_write_bytecode"])
    print("env", d["env"])
    print("outcome", d["outcome"]["kind"], d["outcome"]["value"][:300])
    print("tb tail", "".join((d["outcome"].get("traceback") or [])[-6:]))
    print("attempts", d["n_attempts"], "distinct", d["n_distinct"], "stop_package_attempted", d["stop_package_attempted"])
    for k, v in d["watched"].items():
        print(f"  {k}: attempts {v['attempts']} resolved {v['resolved']} first {v['first']}")
    print("torch", d["torch"])
    print("r1 modules", len(d["r1_modules"]))
    for p in d["r1_modules"]:
        print("  ", p.split("/svc/", 1)[-1])
