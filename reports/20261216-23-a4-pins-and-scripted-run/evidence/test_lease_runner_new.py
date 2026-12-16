import json, os, signal, subprocess, sys, time
from pathlib import Path
BASE = Path(sys.argv[1]); ROOT = BASE / "root"
PY = "/home/dwong/anaconda3/bin/python3"
LR = BASE / "lease_runner.py"
env = os.environ.copy(); env["PATH"] = f"{BASE/'fakebin'}:" + env["PATH"]
common = [PY, "-B", str(LR), "--pins", str(ROOT/"pins-full.json"), "--observed", str(ROOT/"observed.json"),
          "--lock-dir", str(ROOT/"r1_locks"), "--record-dir", str(ROOT/"lease-records")]
# normal run with env capture
out = BASE / "child_env.json"
cmd = common + ["--job-id", "test-normal", "--", PY, "-B", "-c",
                f"import json,os; open({str(out)!r},'w').write(json.dumps({{k:v for k,v in os.environ.items() if k.startswith('PAPERB_A4_')}}))"]
p = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=60)
print("normal_rc", p.returncode, p.stderr[-200:])
assert p.returncode == 0, p.stderr
child_env = json.loads(out.read_text())
assert child_env.get("PAPERB_A4_LEASE_JOB_ID") == "test-normal", child_env
assert child_env.get("PAPERB_A4_LEASE_RUNNING_RECORD", "").endswith(".json"), child_env
rec = ROOT/"lease-records"
rels = sorted(rec.glob("lease-release-test-normal-*.json")); assert len(rels)==1, rels
rel = json.loads(rels[0].read_text())
assert rel.get("guardian_end_record_path") and rel.get("guardian_end_record_sha256")
end_path = Path(rel["guardian_end_record_path"]); assert end_path.is_file(), end_path
end = json.loads(end_path.read_text()); assert end.get("schema") == "paperb_a4_lease_guardian_end/v1"
assert end.get("parent_dead") is False and end.get("ended_utc")
# SIGKILL wrapper: guardian must kill child and write end record
run_rec = ROOT/"lease-records"
existing = set(run_rec.glob("*"))
cmd2 = common + ["--job-id", "test-kill", "--", "/bin/sleep", "30"]
p2 = subprocess.Popen(cmd2, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
deadline = time.time() + 15
runfile = None
while time.time() < deadline:
    fs = sorted(run_rec.glob("lease-running-test-kill-*.json"))
    if fs:
        runfile = fs[0]; break
    if p2.poll() is not None: raise SystemExit(f"wrapper exited early rc={p2.returncode}: {p2.stderr.read()}")
    time.sleep(0.05)
assert runfile is not None, "no running record"
run_doc = json.loads(runfile.read_text())
# find guardian pid? running record does not include it; kill wrapper p2.pid (should equal lease_wrapper_pid)
assert run_doc.get("lease_wrapper_pid") == p2.pid, (run_doc.get("lease_wrapper_pid"), p2.pid)
time.sleep(0.5)  # let the guardian install its parent-death handler
os.kill(p2.pid, signal.SIGKILL)
p2.wait(timeout=10)
suffix = runfile.name[len("lease-running-"):]
endfile = run_rec / ("lease-guardian-end-" + suffix)
deadline = time.time() + 15
while time.time() < deadline and not endfile.is_file():
    time.sleep(0.05)
assert endfile.is_file(), f"missing guardian end record {endfile}; records={sorted(x.name for x in run_rec.iterdir())}"
end2 = json.loads(endfile.read_text())
assert end2.get("schema") == "paperb_a4_lease_guardian_end/v1"
assert end2.get("parent_dead") is True, end2
# command process must have ended in bounded time
cmd_pid = end2.get("command_pid")
time.sleep(0.2)
assert not Path(f"/proc/{cmd_pid}").exists(), f"command pid {cmd_pid} still alive"
# no release record for killed wrapper
assert not list(run_rec.glob("lease-release-test-kill-*.json")), "unexpected release record after SIGKILL"
print("LEASE_RUNNER_NORMAL_AND_KILL_TESTS_PASS", end2.get("ended_utc"), end2.get("command_returncode"))
