import importlib.util, json, os, sys, time
from pathlib import Path
base = Path(sys.argv[1]).resolve()
base.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location("a4j", str(base / "a4_job.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.ROOT = base
m.START_CHECKS = base / "start-checks"
ld = base / "lease-records"; ld.mkdir(exist_ok=True)
sd = base / "service-records"; sd.mkdir(exist_ok=True)
def wj(path, obj): path.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")
def iso(ts): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))
now = time.time()
def reset():
    for d in (ld, sd, base / "start-checks"):
        if d.exists():
            for p in d.iterdir():
                if p.is_file(): p.unlink()
        else:
            d.mkdir()
os.environ.pop("PAPERB_A4_LEASE_RUNNING_RECORD", None)
# empty
assert m._pair_hours_before("j0", "t") == 0.0
# closed release 1h
s = now - 7200; e = s + 3600
wj(ld / "lease-release-a.json", {"started_utc": iso(s), "ended_utc": iso(e), "running_record_path": str(ld/"lease-running-a.json")})
wj(ld / "lease-running-a.json", {"lease_started_utc": iso(s), "lease_wrapper_pid": 999999, "lease_wrapper_start_ticks": 1})
h = m._pair_hours_before("j1", "t"); assert abs(h - 1.0) < 1e-4, h
# overlapping service interval 0.5h within lease -> union stays 1h
wj(sd / "service-start-gpu.json", {"event": "start", "service": "a5_proposer", "started_utc": iso(s+1800)})
wj(sd / "service-stop-gpu.json", {"event": "stop", "service": "a5_proposer", "stopped_utc": iso(s+3600)})
h = m._pair_hours_before("j2", "t"); assert abs(h - 1.0) < 1e-4, h
# extra service interval disjoint 0.25h -> adds
wj(sd / "service-start-gpu2.json", {"event": "start", "service": "sidecar", "started_utc": iso(now-900)})
wj(sd / "service-stop-gpu2.json", {"event": "stop", "service": "sidecar", "stopped_utc": iso(now-0)})
h = m._pair_hours_before("j3", "t"); assert h > 1.0 and h < 1.3, h
# current running lease interval 0.5h with env -> adds
cstart = time.time() - 1800
cur = ld / "lease-running-current.json"
wj(cur, {"lease_started_utc": iso(cstart), "lease_wrapper_pid": 999998, "lease_wrapper_start_ticks": 1})
os.environ["PAPERB_A4_LEASE_RUNNING_RECORD"] = str(cur)
h = m._pair_hours_before("current", "t"); assert h > 1.4 and h < 1.7, h
os.environ.pop("PAPERB_A4_LEASE_RUNNING_RECORD", None)
cur.unlink()
# earlier running with guardian end record (no release) -> counts only to end
ostart = now - 10800; oend = ostart + 1200
orphan = ld / "lease-running-orphan.json"
wj(orphan, {"lease_started_utc": iso(ostart), "lease_wrapper_pid": 999997, "lease_wrapper_start_ticks": 1})
wj(ld / "lease-guardian-end-orphan.json", {"ended_utc": iso(oend), "job_id": "orphan"})
h = m._pair_hours_before("orphan-check", "t"); assert abs(h - (1.0 + 1200/3600.0 + 0.25)) < 0.02, h  # +0.333h orphan, +0.25h service
# earlier running without release/end and dead wrapper -> STOP
bad = ld / "lease-running-bad.json"
wj(bad, {"lease_started_utc": iso(now-2000), "lease_wrapper_pid": 999996, "lease_wrapper_start_ticks": 1})
try:
    m._pair_hours_before("bad", "t")
    raise AssertionError("expected STOP")
except SystemExit as exc:
    assert "no release record" in str(exc), exc
bad.unlink()
# service stop without start -> STOP
wj(sd / "service-stop-only.json", {"event": "stop", "service": "x", "stopped_utc": iso(now)})
try:
    m._pair_hours_before("svc", "t")
    raise AssertionError("expected STOP")
except SystemExit as exc:
    assert "without a start" in str(exc), exc
print("PAIR_HOURS_HELPER_TESTS_PASS")
