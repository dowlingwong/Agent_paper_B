#!/home/dwong/anaconda3/bin/python3
"""Card -52 C: with the new allocation_scope.py, a real active run_audit scope refuses a
repeat; after it ends the repeat is admitted with the remainder."""
from __future__ import annotations
import json, os, shutil, subprocess, sys, time
from pathlib import Path

STAGE = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)
results = {}
def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" {detail}"), flush=True)
def rj(p): return json.loads(Path(p).read_text())
def wj(p, o):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, indent=1, sort_keys=True) + "\n")

allow = 8.0
root = WORK / "root"
(root / "scripts").mkdir(parents=True)
(root / "lease-records").mkdir()
for f in ("allocation_scope.py", "run_audit.sh"):
    shutil.copy2(STAGE / "scripts" / f, root / "scripts" / f)
    (root / "scripts" / f).chmod(0o755)
stub = '''#!/home/dwong/anaconda3/bin/python3
import json, os, sys
from pathlib import Path
root = Path(__file__).resolve().parent
unit = os.environ.get("A4_SCOPE_UNIT", "")
cg = Path("/proc/self/cgroup").read_bytes().decode("utf-8", "replace").splitlines()
ok = bool(unit) and any((l.split(":", 2)[2] if l.count(":") >= 2 else "").endswith("/" + unit) for l in cg)
(root / "stub_called.json").write_text(json.dumps({"unit": unit, "cgroup_ok": ok, "argv": sys.argv[1:]})+"\\n")
raise SystemExit(0 if ok else 2)
'''
(root / "launch_wrapper.py").write_text(stub)
(root / "launch_wrapper.py").chmod(0o755)
wj(root / "pins-full.json", {"a4_test_margin_override": True,
                               "limits": {"pair_hours_first": 25.1, "pair_hours_retry": 2.5,
                                          "audit_cpu_hours": allow / 3600.0}})
prior = root / "audit" / "prior-audit"
wj(prior / "audit_records.json", {"audit_cpu": {"used_child_cpu_seconds": 3.0}, "audit_fits": {"used": 10}})
wj(prior / "audit_fits_state.json", {"charged_cpu_seconds": 3.0, "fits_started": 1, "fits_limit": 30})

unit_base = f"pbc-a4-run_audit-livetest-{os.getpid()}"
unit = unit_base + ".scope"
live = subprocess.Popen(["systemd-run", "--user", "--scope", "--collect", "--quiet",
                         f"--unit={unit_base}", "-p", "RuntimeMaxSec=600",
                         "-p", "KillSignal=SIGKILL", "-p", "TimeoutStopSec=5",
                         "--", "/bin/sleep", "600"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
state = None
for _ in range(600):
    state = subprocess.run(["systemctl", "--user", "is-active", unit],
                           capture_output=True, text=True).stdout.strip()
    if state == "active":
        break
    time.sleep(0.1)
check("live_scope_active", state == "active", {"unit": unit, "state": state})
wj(root / "lease-records" / f"allocation-scope-{unit}.json",
   {"schema": "paperb_a4_allocation_scope/v1", "mode": "audit",
    "script": str(root / "scripts" / "run_audit.sh"), "unit": unit,
    "seconds": 600.0, "started_epoch": time.time()})
env = os.environ.copy(); env.pop("A4_SCOPE_UNIT", None)
cmd = ["bash", str(root / "scripts" / "run_audit.sh"), "test-refused",
       "--forecast-digests-commit", "0" * 40 + ":reports/x.json",
       "--prior-audit-dir", str(prior)]
p1 = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=600)
recs = sorted((root / "lease-records").glob("allocation-scope-*.json"))
check("refused_while_scope_lives",
      p1.returncode == 2 and "earlier run_audit scope is still active" in p1.stderr
      and len(recs) == 1 and not (root / "stub_called.json").exists(),
      {"rc": p1.returncode, "stderr": p1.stderr[-500:], "records": len(recs),
       "stub": (root / "stub_called.json").is_file()})
# end our live scope
subprocess.run(["systemctl", "--user", "stop", unit], capture_output=True, text=True)
try:
    live.wait(timeout=20)
except Exception:
    pass
for _ in range(100):
    st = subprocess.run(["systemctl", "--user", "is-active", unit],
                        capture_output=True, text=True).stdout.strip()
    if st in ("inactive", "failed", ""):
        break
    time.sleep(0.1)
check("live_scope_ended", st in ("inactive", "failed", ""), {"unit": unit, "state": st})
p2 = subprocess.run(["bash", str(root / "scripts" / "run_audit.sh"), "test-after-end",
                     "--forecast-digests-commit", "0" * 40 + ":reports/x.json",
                     "--prior-audit-dir", str(prior)],
                    env=env, capture_output=True, text=True, timeout=600)
new = [r for r in sorted((root / "lease-records").glob("allocation-scope-*.json"))
       if r.name != f"allocation-scope-{unit}.json"]
doc = rj(new[-1]) if new else {}
check("admitted_with_remainder_after_end",
      p2.returncode == 0 and (root / "stub_called.json").is_file() and len(new) == 1
      and doc.get("mode") == "audit"
      and abs(float(doc.get("seconds", -1)) - (allow - 3.0)) < 1e-3
      and abs(float(doc.get("used_audit_cpu_seconds", -1)) - 3.0) < 1e-6,
      {"rc": p2.returncode, "new_records": len(new), "record": doc,
       "stderr_tail": p2.stderr[-300:]})
out = {"ok": all(v["ok"] for v in results.values()), "checks": results}
wj(WORK / "result.json", out)
print(json.dumps({"ok": out["ok"], "failed": [k for k, v in results.items() if not v["ok"]]}))
raise SystemExit(0 if out["ok"] else 1)
