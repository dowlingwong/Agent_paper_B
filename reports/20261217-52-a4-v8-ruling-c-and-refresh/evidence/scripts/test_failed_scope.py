#!/home/dwong/anaconda3/bin/python3
"""Card -52 C: failed-scope handling in allocation_scope.py, both branches.

Unit cases inject a failed systemd state and a temporary CGROUP_ROOT to test:
  - failed + cgroup missing -> admitted
  - failed + cgroup empty cgroup.procs -> admitted
  - failed + cgroup non-empty cgroup.procs -> refused
  - failed + cgroup.procs unreadable/missing -> refused
  - failed + systemctl show error -> refused
Real-systemd case: a real failed scope unit (without --collect) whose cgroup is gone
must be admitted by run_audit.sh's scope allocator and receive the remainder.
"""
from __future__ import annotations
import importlib.util, json, os, shutil, subprocess, sys, time
from pathlib import Path

STAGE = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
PY = sys.executable
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)

results = {}
def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" {detail}"), flush=True)

def rj(p): return json.loads(Path(p).read_text())

def load_module(path):
    spec = importlib.util.spec_from_file_location("allocation_scope_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

AS = load_module(STAGE / "scripts" / "allocation_scope.py")

def unit_root(name):
    root = WORK / name
    (root / "lease-records").mkdir(parents=True)
    (root / "scripts").mkdir()
    shutil.copy2(STAGE / "scripts" / "allocation_scope.py", root / "scripts" / "allocation_scope.py")
    shutil.copy2(STAGE / "scripts" / "run_audit.sh", root / "scripts" / "run_audit.sh")
    (root / "scripts" / "allocation_scope.py").chmod(0o755)
    (root / "scripts" / "run_audit.sh").chmod(0o755)
    unit = f"pbc-a4-run_audit-unit-{name}.scope"
    rec = {"schema": "paperb_a4_allocation_scope/v1", "mode": "audit",
           "script": str(root / "scripts" / "run_audit.sh"), "unit": unit,
           "seconds": 10.0, "started_epoch": time.time()}
    (root / "lease-records" / f"allocation-scope-{unit}.json").write_text(
        json.dumps(rec, indent=1, sort_keys=True) + "\n")
    return root, unit

def fake_cgroup(name, procs_bytes=None, missing_dir=False, no_procs=False):
    cgroot = WORK / f"cg-{name}"
    cgroot.mkdir(parents=True, exist_ok=True)
    cg = cgroot / "user.slice" / f"unit-{name}.scope"
    if not missing_dir:
        cg.mkdir(parents=True, exist_ok=True)
        if not no_procs:
            (cg / "cgroup.procs").write_bytes(procs_bytes if procs_bytes is not None else b"")
    return cgroot, cg

# ---- unit cases -------------------------------------------------------------
def run_unit(name, state, cg_builder, expect_ok, expect_in_msg=None):
    root, unit = unit_root(name)
    cgroot, cg = cg_builder()
    def fake_state(u):
        assert u == unit, (u, unit)
        return state
    def fake_show(u):
        assert u == unit, (u, unit)
        return cg
    old_state, old_show, old_root = AS._systemd_scope_state, AS._unit_cgroup_path, AS.CGROUP_ROOT
    AS._systemd_scope_state = fake_state
    AS._unit_cgroup_path = fake_show
    AS.CGROUP_ROOT = cgroot
    try:
        err = None
        try:
            AS.check_earlier_audit_scopes(root)
        except ValueError as exc:
            err = str(exc)
        ok = (err is None) if expect_ok else (err is not None and expect_in_msg in err)
        check(name, ok, {"raised": err})
    finally:
        AS._systemd_scope_state = old_state
        AS._unit_cgroup_path = old_show
        AS.CGROUP_ROOT = old_root

run_unit("failed_cgroup_missing_admitted", "failed",
         lambda: fake_cgroup("missing", missing_dir=True), True)
run_unit("failed_cgroup_empty_admitted", "failed",
         lambda: fake_cgroup("empty", procs_bytes=b"\n \n"), True)
run_unit("failed_cgroup_nonempty_refused", "failed",
         lambda: fake_cgroup("nonempty", procs_bytes=b"12345\n"), False,
         "earlier run_audit scope is still active")
run_unit("failed_cgroup_noprocfile_refused", "failed",
         lambda: fake_cgroup("noproc", no_procs=True), False,
         "cgroup.procs unreadable")
run_unit("active_refused", "active",
         lambda: fake_cgroup("active"), False, "still active")
run_unit("inactive_admitted", "inactive",
         lambda: fake_cgroup("inactive"), True)
run_unit("unknown_state_refused", "activating",
         lambda: fake_cgroup("unknown"), False, "neither active")

# failed + systemctl show error -> refused
root, unit = unit_root("show_error")
def fake_state_err(u): return "failed"
def fake_show_err(u): raise ValueError("systemd show planted failure")
old_state, old_show = AS._systemd_scope_state, AS._unit_cgroup_path
AS._systemd_scope_state = fake_state_err
AS._unit_cgroup_path = fake_show_err
try:
    err = None
    try:
        AS.check_earlier_audit_scopes(root)
    except ValueError as exc:
        err = str(exc)
    check("failed_show_error_refused", err is not None and "planted failure" in err, {"raised": err})
finally:
    AS._systemd_scope_state = old_state
    AS._unit_cgroup_path = old_show

# ---- real failed systemd unit admitted with remainder ----------------------
unit_base = f"pbc-a4-failedtest-{os.getpid()}"
proc = subprocess.run(["systemd-run", "--user", "--scope", "--quiet",
                       f"--unit={unit_base}", "-p", "RuntimeMaxSec=1",
                       "-p", "KillSignal=SIGKILL", "-p", "TimeoutStopSec=5",
                       "--", "/bin/sleep", "5"],
                      capture_output=True, text=True, timeout=20)
unit = unit_base + ".scope"
state = subprocess.run(["systemctl", "--user", "is-active", unit],
                       capture_output=True, text=True).stdout.strip()
cg = subprocess.run(["systemctl", "--user", "show", "-p", "ControlGroup", "--value", unit],
                    capture_output=True, text=True).stdout.strip()
cg_exists = bool(cg) and (Path("/sys/fs/cgroup") / cg.lstrip("/")).exists()
cg_procs = None
if cg_exists:
    try:
        cg_procs = (Path("/sys/fs/cgroup") / cg.lstrip("/") / "cgroup.procs").read_bytes().strip().decode()
    except Exception as exc:
        cg_procs = f"ERR:{type(exc).__name__}"
check("real_failed_unit_observed", state in ("failed", "inactive") and not cg_exists,
      {"unit": unit, "state": state, "control_group": cg, "cgroup_exists": cg_exists,
       "cgroup_procs": cg_procs, "systemd_run_rc": proc.returncode})

root = WORK / "real_failed_root"
(root / "scripts").mkdir(parents=True)
(root / "lease-records").mkdir()
shutil.copy2(STAGE / "scripts" / "allocation_scope.py", root / "scripts" / "allocation_scope.py")
shutil.copy2(STAGE / "scripts" / "run_audit.sh", root / "scripts" / "run_audit.sh")
(root / "scripts" / "allocation_scope.py").chmod(0o755)
(root / "scripts" / "run_audit.sh").chmod(0o755)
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
allow = 8.0
(root / "pins-full.json").write_text(json.dumps({
    "a4_test_margin_override": True,
    "limits": {"pair_hours_first": 25.1, "pair_hours_retry": 2.5, "audit_cpu_hours": allow / 3600.0},
}, indent=1, sort_keys=True) + "\n")
prior = root / "audit" / "prior-audit"
prior.mkdir(parents=True)
(prior / "audit_records.json").write_text(json.dumps(
    {"audit_cpu": {"used_child_cpu_seconds": 3.0}, "audit_fits": {"used": 10}},
    indent=1, sort_keys=True) + "\n")
(prior / "audit_fits_state.json").write_text(json.dumps(
    {"charged_cpu_seconds": 3.0, "fits_started": 1, "fits_limit": 30},
    indent=1, sort_keys=True) + "\n")
rec = {"schema": "paperb_a4_allocation_scope/v1", "mode": "audit",
       "script": str(root / "scripts" / "run_audit.sh"), "unit": unit,
       "seconds": 1.0, "started_epoch": time.time()}
(root / "lease-records" / f"allocation-scope-{unit}.json").write_text(
    json.dumps(rec, indent=1, sort_keys=True) + "\n")
env = os.environ.copy()
env.pop("A4_SCOPE_UNIT", None)
env["A4_PLANT_SLEEP"] = "1"
p = subprocess.run(["bash", str(root / "scripts" / "run_audit.sh"), "test-real-failed",
                    "--forecast-digests-commit", "0"*40 + ":reports/x.json",
                    "--prior-audit-dir", str(prior)],
                   env=env, capture_output=True, text=True, timeout=30)
new_recs = sorted(r for r in (root / "lease-records").glob("allocation-scope-*.json")
                  if r.name != f"allocation-scope-{unit}.json")
doc = rj(new_recs[-1]) if new_recs else {}
check("real_failed_unit_admitted_with_remainder",
      p.returncode == 0 and bool(new_recs) and (root / "stub_called.json").is_file()
      and doc.get("mode") == "audit"
      and abs(float(doc.get("seconds", -1)) - (allow - 3.0)) < 1e-3
      and abs(float(doc.get("used_audit_cpu_seconds", -1)) - 3.0) < 1e-6,
      {"rc": p.returncode, "new_records": len(new_recs),
       "seconds": doc.get("seconds"), "used": doc.get("used_audit_cpu_seconds"),
       "stderr": p.stderr[-400:]})
subprocess.run(["systemctl", "--user", "reset-failed", unit], capture_output=True, text=True)

out = {"ok": all(v["ok"] for v in results.values()), "checks": results}
(WORK / "result.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
print(json.dumps({"ok": out["ok"], "failed": [k for k, v in results.items() if not v["ok"]]}))
raise SystemExit(0 if out["ok"] else 1)
