"""compute -75 add. 117: memory facts from the two published read-only probe captures (no Ada contact).

Inputs (published, Name lines of other users already removed):
  9f4068dcc:reports/20261220-75-113-proof01b-submit/probe1_redacted.txt      (11:50:38Z)
  c6e69a7b2:reports/20261220-75-114-proof02b-read/probe_pre_submit_redacted.txt
For each card: memory.used (MiB) from BEGIN_GPUS, and the per-pid "Used GPU Memory" lines of
`nvidia-smi -q -d PIDS`. Prints card used, process count, sum of per-pid memory and the residual.
Usage: python3 -B memory_facts.py <capture> [<capture> ...]
"""
import re
import sys

ROW = re.compile(r"^(\d), (GPU-[0-9a-f-]+), (\S+), (\d+), (\d+)$")
BUS = re.compile(r"^GPU (\S+)$")
USED = re.compile(r"Used GPU Memory\s+:\s+(\d+) MiB")


def parse(path):
    text = open(path, encoding="utf-8").read().splitlines()
    stamp = next((l.split("now ", 1)[1] for l in text if l.startswith("== host")), "?")
    cards, per_bus, bus = {}, {}, None
    for line in text:
        m = ROW.match(line.strip())
        if m:
            cards[m.group(3)] = {"index": int(m.group(1)), "used": int(m.group(4)), "util": int(m.group(5))}
            continue
        m = BUS.match(line.strip())
        if m and m.group(1) in cards:
            bus = m.group(1)
            per_bus.setdefault(bus, [])
            continue
        m = USED.search(line)
        if m and bus:
            per_bus[bus].append(int(m.group(1)))
    return stamp, cards, per_bus


for path in sys.argv[1:]:
    stamp, cards, per_bus = parse(path)
    print(f"== capture {path.rsplit('/', 1)[-1]} at {stamp}")
    print("card used_mib util processes sum_pid_mib residual_mib")
    for b, c in sorted(cards.items(), key=lambda kv: kv[1]["index"]):
        pids = per_bus.get(b, [])
        print(f"{c['index']} {c['used']} {c['util']} {len(pids)} {sum(pids)} {c['used'] - sum(pids)}")
