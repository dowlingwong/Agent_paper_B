import json, subprocess, sys, time
from pathlib import Path
run = Path(sys.argv[1]); uuid = sys.argv[2]
def run_(cmd):
    p = subprocess.run(cmd, text=True, capture_output=True)
    return p.returncode, p.stdout
def apps():
    rc, out = run_(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid", "--format=csv,noheader,nounits"])
    pids = set()
    if rc == 0:
        for line in out.splitlines():
            p = [x.strip() for x in line.split(",")]
            if len(p) >= 2 and p[0] == uuid:
                try: pids.add(int(p[1]))
                except ValueError: pass
    return pids
def members(sid, pgid):
    rc, out = run_(["ps", "-A", "-o", "pid=,pgid=,sid="])
    pids = set()
    if rc == 0:
        for line in out.splitlines():
            p = line.split()
            if len(p) != 3: continue
            try: pid, g, s = map(int, p)
            except ValueError: continue
            if (sid is not None and s == sid) or (pgid is not None and g == pgid): pids.add(pid)
    return pids
sid = pgid = None
for _ in range(60):
    try:
        st = json.loads((run / "status.json").read_text())
    except Exception:
        time.sleep(0.5); continue
    sid, pgid = st.get("child_sid"), st.get("child_pgid")
    if sid or pgid: break
    time.sleep(0.5)
total = 0.0; last = time.monotonic(); active = False
while True:
    try:
        st = json.loads((run / "status.json").read_text())
    except Exception:
        st = {}
    if st.get("state") in ("done", "failed"): break
    now = time.monotonic()
    if sid is not None or pgid is not None:
        cur = bool(apps() & members(sid, pgid))
        if active and cur: total += max(0.0, now - last)
        active = cur
    last = now
    time.sleep(2.0)
out = {"gpu_seconds": round(total, 3), "gpu_hours": round(total/3600.0, 6), "sid": sid, "pgid": pgid,
       "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
print(json.dumps(out))
(run.parent / "probe.json").write_text(json.dumps(out))
