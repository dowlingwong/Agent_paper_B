#!/usr/bin/env python3
import json, os, signal, subprocess, sys, time
from pathlib import Path
ROOT = "/var/tmp/pbc-20261217-48-ssh-work-a2/root"
SSH_OPTS = ["-o", "ControlMaster=auto", "-o", "ControlPath=/tmp/pbc-20261217-48-ssh-ctl", "-o", "ControlPersist=20"]
OUT = Path("/Users/wongdowling/Documents/agent_paper_B-workers/compute/.rbc-compute-48/p1")
def ssh(cmd, timeout=20):
    return subprocess.run(["ssh", *SSH_OPTS, "deepthought2", cmd], capture_output=True, text=True, timeout=timeout)
def read_remote_json(path):
    p = ssh(f"cat {path}")
    if p.returncode != 0:
        return None
    try:
        return json.loads(p.stdout)
    except Exception:
        return None
def remote_worker_alive(pid):
    p = ssh(f"[ -r /proc/{int(pid)}/stat ] && /home/dwong/anaconda3/bin/python3 -c 'import sys;raw=open(\"/proc/{int(pid)}/stat\",\"rb\").read();s=raw[raw.rindex(b\")\")+2:].split()[0].decode();print(s not in (\"Z\",\"X\"))' || echo False")
    return p.stdout.strip() == "True"
results = {}
def chk(name, ok, detail=None):
    results[name] = {"ok": bool(ok), "detail": detail}
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" {detail}"), flush=True)
# start scoped job over ssh; keep the ssh client process so we can close it
proc = subprocess.Popen(["ssh", *SSH_OPTS, "deepthought2", f"cd {ROOT} && env A4_WATCHDOG_MARGIN_SECONDS=4 bash scripts/start_continuation.sh test-job-ssh"],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
# wait for heartbeat and scope record
hb = None; rec = None; t_wait = time.monotonic() + 12
while time.monotonic() < t_wait:
    hb = read_remote_json(f"{ROOT}/heartbeat.json")
    recs = ssh(f"ls {ROOT}/lease-records/allocation-scope-*.json 2>/dev/null || true").stdout.split()
    if recs:
        rec = read_remote_json(recs[0])
    if hb and rec:
        break
    time.sleep(0.2)
chk("ssh_plant_started", hb is not None and rec is not None, {"hb": hb, "rec": rec, "ssh_alive": proc.poll() is None})
if hb is not None and rec is not None:
    pid = int(hb["pid"]); hb_before = float(hb["epoch"])
    chk("worker_alive_before_ssh_close", remote_worker_alive(pid), {"pid": pid})
    # close the local ssh client abruptly (process group)
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    try:
        proc.wait(timeout=3)
    except Exception:
        pass
    time.sleep(0.7)
    rc_p = proc.poll()
    chk("ssh_client_closed", rc_p is not None, {"rc": rc_p})
    hb1 = read_remote_json(f"{ROOT}/heartbeat.json")
    alive1 = remote_worker_alive(pid)
    time.sleep(0.5)
    hb2 = read_remote_json(f"{ROOT}/heartbeat.json")
    alive2 = remote_worker_alive(pid)
    chk("scope_goes_on_after_ssh_close",
        alive1 and alive2 and hb1 and hb2 and float(hb2["epoch"]) > float(hb1["epoch"]) > hb_before,
        {"alive1": alive1, "alive2": alive2, "hb_before": hb_before,
         "hb1": hb1, "hb2": hb2})
    expected_end = float(rec["started_epoch"]) + float(rec["seconds"])
    allocation_end = float(rec["started_epoch"]) + float(rec["allowed_pair_hours"]) * 3600.0
    # wait for scope cutoff
    deadline = time.monotonic() + max(5.0, expected_end - time.time() + 8.0)
    dead = False
    while time.monotonic() < deadline:
        if not remote_worker_alive(pid):
            dead = True
            break
        time.sleep(0.25)
    death_epoch = time.time()
    last_hb = read_remote_json(f"{ROOT}/heartbeat.json")
    unit = rec["unit"]
    state_p = ssh(f"systemctl --user is-active {unit}")
    chk("ssh_plant_worker_killed_by_scope", dead and death_epoch < allocation_end + 1.0,
        {"dead": dead, "death_epoch": death_epoch, "expected_end": expected_end,
         "allocation_end": allocation_end, "last_hb": last_hb, "unit": unit})
    chk("ssh_plant_time_from_heartbeat",
        dead and last_hb is not None and float(last_hb["epoch"]) < allocation_end + 1.0
        and abs(death_epoch - expected_end) <= 3.5,
        {"death_minus_expected": death_epoch - expected_end,
         "last_hb_epoch": float(last_hb["epoch"]) if last_hb else None,
         "allocation_end": allocation_end})
    chk("ssh_plant_scope_collected", state_p.stdout.strip() != "active",
        {"unit": unit, "state": state_p.stdout.strip()})
    # ensure no worker/scope left
    leftover = ssh("python3 -c 'import os;from pathlib import Path;u=\"%s\";out=[];\nfor e in Path(\"/proc\").iterdir():\n  if not e.name.isdigit(): continue\n  try: c=(e/\"cgroup\").read_bytes().decode(\"utf-8\",\"replace\")\n  except Exception: continue\n  if u in c: out.append(int(e.name))\nprint(out)'" % unit).stdout.strip()
    results["leftover_check"] = {"ok": leftover in ("[]", ""), "detail": leftover}
    chk("ssh_plant_no_leftover", leftover in ("[]", ""), leftover)
    try:
        os.unlink("/tmp/pbc-20261217-48-ssh-ctl")
    except OSError:
        pass
result = {"ok": all(v["ok"] for v in results.values()),
          "checks": results, "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
OUT.joinpath("ssh_plant_result.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print(json.dumps({"ok": result["ok"], "checks": len(results)}, sort_keys=True))
sys.exit(0 if result["ok"] else 1)
