import re
from datetime import datetime, timedelta
from pathlib import Path

ROSTER = Path("/ceph/dwong/paperc_measure_b_20261201/roster_reattempt1.log")
WATCH = Path("/ceph/dwong/paperc_measure_b_20261201/forward_watch.log")
OUT = Path("/ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/PER_ROOT_FORWARD_CHECK.txt")


def to_utc(s):
    # log times are CET (UTC+1) in December
    return (datetime.strptime(s, "%Y-%m-%dT%H:%M:%S") - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")


roots = []
cur = None
for line in ROSTER.read_text().splitlines():
    m = re.search(r"ROOT_START node=(\S+) seed=(\d+) utc=(\S+)", line)
    if m:
        cur = {"node": m.group(1), "seed": int(m.group(2)), "start": m.group(3),
               "first_post": None, "done": None, "rc": None}
        roots.append(cur)
        continue
    if cur and cur["first_post"] is None and "HTTP Request: POST" in line and "200 OK" in line:
        m2 = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", line)
        if m2:
            cur["first_post"] = to_utc(m2.group(1))
    m = re.search(r"ROOT_DONE node=(\S+) seed=(\d+) rc=(-?\d+) utc=(\S+)", line)
    if m and cur and cur["seed"] == int(m.group(2)):
        cur["done"] = m.group(4)
        cur["rc"] = int(m.group(3))

watch = []
for line in WATCH.read_text().splitlines():
    p = line.split()
    if len(p) >= 2 and p[0].endswith("Z"):
        watch.append((p[0], p[1]))


def nearest(t):
    if not watch:
        return "n/a"
    if t < watch[0][0]:
        return "n/a (watch starts " + watch[0][0] + "; driver first POST 200 proves the endpoint)"
    target = datetime.strptime(t, "%Y-%m-%dT%H:%M:%SZ")
    best = min(watch, key=lambda x: abs((datetime.strptime(x[0], "%Y-%m-%dT%H:%M:%SZ") - target).total_seconds()))
    d = abs((datetime.strptime(best[0], "%Y-%m-%dT%H:%M:%SZ") - target).total_seconds())
    return best[1] + " @ " + best[0] + " (" + str(int(d)) + "s)"


lines = [
    "schema paperc_measure_b_per_root_forward_check/1",
    "generated_utc " + datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    "root | start_utc | first_POST_200_utc | endpoint_near_start | done_utc | rc",
]
for r in roots:
    lines.append(" | ".join([
        r["node"] + ":" + str(r["seed"]),
        r["start"],
        r["first_post"] or "PENDING",
        nearest(r["start"]),
        r["done"] or "PENDING",
        str(r["rc"]) if r["rc"] is not None else "PENDING",
    ]))
OUT.write_text("\n".join(lines) + "\n")
print("\n".join(lines))
