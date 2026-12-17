#!/usr/bin/env python3
"""Planted cases for the parameterised root-preparation scripts (addendum 2).

Checks that finish_B.sh and remote_finish_A.sh take the new root, staging/bundle,
commit and output paths as arguments with no old v5 hard-coded values, keep the
host guard first, and never remove an occupied run root.
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
SCRIPT_B = Path(sys.argv[2]).resolve()
SCRIPT_A = Path(sys.argv[3]).resolve()
WORK = BASE / "hostargs-work"
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)
results = {}
def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""))

tb = SCRIPT_B.read_text()
ta = SCRIPT_A.read_text()
head_b = "\n".join(tb.splitlines()[:6])
head_a = "\n".join(ta.splitlines()[:6])
check("finish_B_host_guard_at_head", "hostname -s" in head_b and "deepthought" in head_b, head_b)
check("remote_finish_A_host_guard_at_head", "hostname -s" in head_a and "deepthought2" in head_a, head_a)
for old in ("20261216-19-a4", "20261217-30", "3c7628f38f496c9a232c00dc7ded72be15a2a25e"):
    check(f"no_old_v5_value_{old}_finish_B", old not in tb, old)
    check(f"no_old_v5_value_{old}_remote_A", old not in ta, old)
check("no_rm_rf_of_run_root", 'rm -rf "$A"' not in tb, "rm -rf $A present")

def fakebin(case: Path, host: str) -> Path:
    fb = case / "fakebin"
    fb.mkdir(parents=True, exist_ok=True)
    h = fb / "hostname"
    h.write_text(f"#!/bin/bash\nprintf '%s\\n' '{host}'\n")
    h.chmod(0o755)
    if shutil.which("sha256sum") is None:
        ss = fb / "sha256sum"
        ss.write_text("#!/bin/bash\nexec shasum -a 256 \"$@\"\n")
        ss.chmod(0o755)
    return fb

# Missing arguments: usage error before anything else.
p = subprocess.run(["bash", str(SCRIPT_B)], capture_output=True, timeout=60)
check("finish_B_requires_arguments", p.returncode == 64, {"rc": p.returncode,
      "err": p.stderr.decode(errors="replace")[-200:]})
p = subprocess.run(["bash", str(SCRIPT_A)], capture_output=True, timeout=60)
check("remote_A_requires_arguments", p.returncode == 64, {"rc": p.returncode,
      "err": p.stderr.decode(errors="replace")[-200:]})

# Wrong host with valid arguments: stop before touching the copy/run root.
case = WORK / "wronghost"
S = case / "staging"; B = case / "copy"; A = case / "runroot"; OUT = case / "out"
(S / "src").mkdir(parents=True); (S / "data_cache_20261127T134927Z").mkdir(parents=True)
(B / "src").mkdir(parents=True); (B / "src" / "sentinel.txt").write_text("keep\n")
fb = fakebin(case, "otherhost")
env = dict(os.environ); env["PATH"] = str(fb) + os.pathsep + env.get("PATH", "")
p = subprocess.run(["bash", str(SCRIPT_B), str(B), str(S), str(A), "0"*40, str(OUT)],
                   capture_output=True, timeout=60, env=env)
check("wrong_host_stops_before_change",
      p.returncode != 0 and (B / "src" / "sentinel.txt").is_file() and not A.exists(),
      {"rc": p.returncode, "err": p.stderr.decode(errors="replace")[-200:],
       "sentinel": (B / "src" / "sentinel.txt").is_file(), "A": A.exists()})

# Wrong host remote_finish_A: guard stops with STOP before creating output.
case_a = WORK / "wronghostA"
A_a = case_a / "runroot"; OUT_a = case_a / "out"; BUNDLE_a = case_a / "bundle"
A_a.mkdir(parents=True); BUNDLE_a.mkdir(parents=True)
fb_a = fakebin(case_a, "deepthought")
env_a = dict(os.environ); env_a["PATH"] = str(fb_a) + os.pathsep + env_a.get("PATH", "")
p = subprocess.run(["bash", str(SCRIPT_A), str(A_a), str(BUNDLE_a), str(OUT_a), "0"*40],
                   capture_output=True, timeout=60, env=env_a)
check("remote_A_wrong_host_stops_before_work",
      p.returncode == 2 and not OUT_a.exists() and "STOP: remote_finish_A.sh" in p.stderr.decode(errors="replace"),
      {"rc": p.returncode, "err": p.stderr.decode(errors="replace")[-200:], "OUT": OUT_a.exists()})

# Correct host (fake) and occupied run root: refuse and leave the file intact.
def make_finish_case(name: str, host: str, a_kind: str):
    c = WORK / name
    s = c / "staging"; b = c / "copy"; a = c / "runroot"; o = c / "out"
    (s / "src").mkdir(parents=True); (s / "data_cache_20261127T134927Z").mkdir(parents=True)
    (b / "scripts").mkdir(parents=True)
    for f in ("a4_job.py", "a4_start_check.py", "lease_runner.py", "launch_wrapper.py",
              "pins-full.json", "pins-first-pair.json"):
        (b / f).write_text("fixture\n")
    (b / "scripts" / "a.sh").write_text("#!/bin/bash\n")
    (b / "scripts" / "a.py").write_text("#!/usr/bin/python3\n")
    subprocess.run(["git", "init", "-q", str(s / "src")], check=True)
    subprocess.run(["git", "-C", str(s / "src"), "config", "user.email", "t@t"], check=True)
    subprocess.run(["git", "-C", str(s / "src"), "config", "user.name", "t"], check=True)
    (s / "src" / "dummy.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(s / "src"), "add", "dummy.txt"], check=True)
    subprocess.run(["git", "-C", str(s / "src"), "commit", "-q", "-m", "fixture"], check=True)
    sha = subprocess.check_output(["git", "-C", str(s / "src"), "rev-parse", "HEAD"], text=True).strip()
    if a_kind == "file":
        a.write_text("sentinel-A\n")
    fb = fakebin(c, host)
    script = c / "finish_B_test.sh"
    script.write_text(tb.replace("/home/dwong/anaconda3/bin/python3", shutil.which("true") or "/bin/true"))
    script.chmod(0o755)
    env = dict(os.environ); env["PATH"] = str(fb) + os.pathsep + env.get("PATH", "")
    return c, s, b, a, o, sha, script, env

c2, s2, b2, a2, o2, sha2, script2, env2 = make_finish_case("occupied", "deepthought", "file")
p2 = subprocess.run(["bash", str(script2), str(b2), str(s2), str(a2), sha2, str(o2)],
                    capture_output=True, timeout=60, env=env2)
check("occupied_run_root_kept_and_refused",
      p2.returncode != 0 and a2.is_file() and a2.read_text() == "sentinel-A\n" and not a2.is_symlink(),
      {"rc": p2.returncode, "err": p2.stderr.decode(errors="replace")[-200:], "a": str(a2),
       "islink": a2.is_symlink()})

c3, s3, b3, a3, o3, sha3, script3, env3 = make_finish_case("absent", "deepthought", "none")
p3 = subprocess.run(["bash", str(script3), str(b3), str(s3), str(a3), sha3, str(o3)],
                    capture_output=True, timeout=60, env=env3)
check("absent_run_root_gets_copy_link_from_arguments",
      p3.returncode == 0 and a3.is_symlink() and os.readlink(a3) == str(b3),
      {"rc": p3.returncode, "out": p3.stdout.decode(errors="replace")[-200:],
       "err": p3.stderr.decode(errors="replace")[-300:], "link": a3.is_symlink()})

print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results},
                 indent=1, sort_keys=True))
sys.exit(0 if all(v["ok"] for v in results.values()) else 1)
