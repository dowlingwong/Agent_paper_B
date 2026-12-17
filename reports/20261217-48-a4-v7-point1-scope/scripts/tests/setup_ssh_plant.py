#!/usr/bin/env python3
import json, os, shutil, sys
from pathlib import Path
STAGE = Path("/var/tmp/pbc-20261217-48-staging")
WORK = Path(os.environ.get("A4_SSH_WORK", "/var/tmp/pbc-20261217-48-ssh-work-a1"))
ROOT = WORK / "root"
if WORK.exists():
    raise SystemExit(f"STOP work exists: {WORK}")
ROOT.mkdir(parents=True)
for sub in ("scripts", "lease-records", "service-records"):
    (ROOT / sub).mkdir()
for src in sorted((STAGE / "scripts").iterdir()):
    if src.is_file():
        dst = ROOT / "scripts" / src.name
        shutil.copy2(src, dst); dst.chmod(0o755)
shutil.copy2(STAGE / "a4_job.py", ROOT / "a4_job.py")
pins = {"limits": {"pair_hours_first": float(os.environ.get("A4_SSH_ALLOWED", "40.0")) / 3600.0, "pair_hours_retry": 0.0}}
(ROOT / "pins-full.json").write_text(json.dumps(pins, indent=1, sort_keys=True) + "\n")
stub = r'''#!/usr/bin/env python3
import json, os, signal, subprocess, sys, time
from pathlib import Path
root = Path(__file__).resolve().parent
unit = os.environ.get("A4_SCOPE_UNIT", "")
pidf = root / "worker.pid"
hb = root / "heartbeat.json"
code = r"""
import json, os, signal, sys, time
for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
    signal.signal(s, signal.SIG_IGN)
os.setsid()
pidf, hb = sys.argv[1], sys.argv[2]
with open(pidf, "w") as f:
    f.write(str(os.getpid()))
while True:
    with open(hb, "w") as f:
        f.write(json.dumps({"epoch": time.time(), "pid": os.getpid()}))
    time.sleep(0.05)
"""
subprocess.Popen([sys.executable, "-B", "-c", code, str(pidf), str(hb)],
                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                 stderr=subprocess.DEVNULL)
print(json.dumps({"ssh_plant_stub": True, "scope_unit": unit, "pid": os.getpid()}), flush=True)
time.sleep(60)
'''
(ROOT / "lease_runner.py").write_text(stub)
(ROOT / "lease_runner.py").chmod(0o755)
print(json.dumps({"root": str(ROOT), "stage": str(STAGE)}))
