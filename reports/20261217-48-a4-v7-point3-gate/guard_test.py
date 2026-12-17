#!/usr/bin/env python3
"""Short guard test for the staging-only margin override on deepthought2."""
import importlib.util, json, os, shutil, subprocess, sys, time
from pathlib import Path
STAGE = Path("/var/tmp/pbc-20261217-48-p3-staging")
WORK = Path(os.environ.get("A4_GUARD_WORK", "/var/tmp/pbc-20261217-48-guard-work-a1"))
if WORK.exists():
    raise SystemExit(f"STOP work exists: {WORK}")
WORK.mkdir(parents=True)
os.environ["A4_P1_STAGE"] = str(STAGE)
os.environ["A4_P1_WORK"] = str(WORK)
spec = importlib.util.spec_from_file_location("p1p", "/tmp/pbc-20261217-48-p1_plants_guard.py")
P1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(P1)
results = {}
def chk(name, ok, detail=None):
    results[name] = {"ok": bool(ok), "detail": detail}
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" {detail}"), flush=True)

def strip_marker(root):
    for name in ("pins-full.json", "pins-first-pair.json"):
        p = root / name
        d = json.loads(p.read_text()); d.pop("a4_test_margin_override", None)
        p.write_text(json.dumps(d, indent=1, sort_keys=True) + "\n")

def write_probe(root):
    p = root / "probe_scope.py"
    p.write_text("""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
out = Path(sys.argv[1])
out.write_text(json.dumps({"unit": os.environ.get("A4_SCOPE_UNIT"), "pid": os.getpid(),
                           "cgroup": Path("/proc/self/cgroup").read_text()}) + "\\n")
""")
    p.chmod(0o755)
    return p

# 1. production-like pins + set margin variable -> STOP before anything starts
root_p = P1.make_root("prod_margin_env", 3600.0, patch_fault=False)
strip_marker(root_p)
probe = write_probe(root_p)
mark = root_p / "probe_ran.json"
p = subprocess.run(["bash", str(root_p / "scripts" / "start_services.sh")],
                   env={**os.environ, "A4_WATCHDOG_MARGIN_SECONDS": "7"}, capture_output=True, text=True, timeout=20)
chk("prod_margin_env_refused",
    p.returncode != 0 and "staging test marker" in p.stderr
    and not (root_p / "allocation-token").exists()
    and not list((root_p / "service-records").glob("*.json"))
    and not list((root_p / "lease-records").glob("allocation-scope-*.json")),
    {"rc": p.returncode, "stderr": p.stderr[-300:]})
p_probe = subprocess.run(["/usr/bin/python3", "-B", str(root_p / "scripts" / "allocation_scope.py"),
                          str(root_p), str(probe), str(mark)],
                         env={**os.environ, "A4_WATCHDOG_MARGIN_SECONDS": "7"},
                         capture_output=True, text=True, timeout=20)
chk("prod_margin_env_scope_refused",
    p_probe.returncode != 0 and "staging test marker" in p_probe.stderr and not mark.exists(),
    {"rc": p_probe.returncode, "stderr": p_probe.stderr[-300:]})

# 2. production-like pins without the variable: scope runs the probe
mark2 = root_p / "probe_ran_noenv.json"
p_ok = subprocess.run(["/usr/bin/python3", "-B", str(root_p / "scripts" / "allocation_scope.py"),
                       str(root_p), str(probe), str(mark2)],
                      env={k: v for k, v in os.environ.items() if k != "A4_WATCHDOG_MARGIN_SECONDS"},
                      capture_output=True, text=True, timeout=20)
probe2 = json.loads(mark2.read_text()) if mark2.is_file() else {}
chk("prod_no_margin_env_runs",
    p_ok.returncode == 0 and mark2.is_file() and bool(probe2.get("unit")),
    {"rc": p_ok.returncode, "stderr": p_ok.stderr[-300:], "probe": probe2})

# 3. staging marker + set margin variable: scope runs the probe
root_t = P1.make_root("test_margin_env", 60.0, patch_fault=False)
probe_t = write_probe(root_t)
mark3 = root_t / "probe_ran.json"
p_m = subprocess.run(["/usr/bin/python3", "-B", str(root_t / "scripts" / "allocation_scope.py"),
                      str(root_t), str(probe_t), str(mark3)],
                     env={**os.environ, "A4_WATCHDOG_MARGIN_SECONDS": "7"},
                     capture_output=True, text=True, timeout=20)
chk("test_marker_margin_env_runs",
    p_m.returncode == 0 and mark3.is_file()
    and list((root_t / "lease-records").glob("allocation-scope-*.json")),
    {"rc": p_m.returncode, "stderr": p_m.stderr[-300:]})

# 4. start_services.sh guard itself inside a matching scope on production-like pins
root_s = P1.make_root("prod_start_services_guard", 60.0, patch_fault=False)
strip_marker(root_s)
stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
base = f"pbc-a4-start_services-guard-{stamp}-{os.getpid()}"
unit = base + ".scope"
cmd = ["systemd-run", "--user", "--scope", "--collect", "--quiet", f"--unit={base}",
       "-p", "RuntimeMaxSec=15", "-p", "KillSignal=SIGKILL", "-p", "TimeoutStopSec=5", "--",
       "bash", "-c",
       f"cd {root_s} && A4_SCOPE_UNIT={unit} A4_WATCHDOG_MARGIN_SECONDS=7 bash scripts/start_services.sh"]
p_s = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
chk("start_services_own_margin_guard",
    p_s.returncode != 0 and "staging test marker" in p_s.stderr
    and not (root_s / "allocation-token").exists()
    and not list((root_s / "service-records").glob("*.json")),
    {"rc": p_s.returncode, "stderr": p_s.stderr[-400:], "stdout": p_s.stdout[-200:]})

out = {"ok": all(v["ok"] for v in results.values()), "checks": results}
(WORK / "result.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
print(json.dumps({"ok": out["ok"], "checks": len(results)}, sort_keys=True))
sys.exit(0 if out["ok"] else 1)
