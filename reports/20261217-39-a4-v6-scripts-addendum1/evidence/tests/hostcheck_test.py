#!/usr/bin/env python3
"""Planted cases for the copy-root preparation host guard (finish_B.sh).

Synthetic paths only.  Runs a temp copy of the script with its hard-coded root
paths remapped under a temp directory.  Checks the deepthought host guard runs
before any deletion, and that an existing non-link at the run-root path is never
removed or replaced.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
SCRIPT = Path(sys.argv[2]).resolve()
WORK = BASE / "hostcheck-work"
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)

results = {}


def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""))


text = SCRIPT.read_text()
head = "\n".join(text.splitlines()[:5])
check("host_guard_at_head", "hostname -s" in head and "deepthought" in head, head)
check("no_rm_rf_of_run_root", 'rm -rf "$A"' not in text, "rm -rf $A present")


def make_case(name: str, hostname_out: str, a_kind: str):
    case = WORK / name
    S = case / "staging"
    B = case / "copy"
    A = case / "runroot"
    OUT = case / "out"
    fakebin = case / "fakebin"
    (S / "src").mkdir(parents=True)
    (S / "data_cache_20261127T134927Z").mkdir(parents=True)
    (B / "scripts").mkdir(parents=True)
    OUT.mkdir(parents=True)
    fakebin.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(S / "src")], check=True)
    subprocess.run(["git", "-C", str(S / "src"), "config", "user.email", "t@t"], check=True)
    subprocess.run(["git", "-C", str(S / "src"), "config", "user.name", "t"], check=True)
    (S / "src" / "dummy.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(S / "src"), "add", "dummy.txt"], check=True)
    subprocess.run(["git", "-C", str(S / "src"), "commit", "-q", "-m", "fixture"], check=True)
    sha = subprocess.check_output(["git", "-C", str(S / "src"), "rev-parse", "HEAD"], text=True).strip()
    for f in ("a4_job.py", "a4_start_check.py", "lease_runner.py", "launch_wrapper.py",
              "pins-full.json", "pins-first-pair.json"):
        (B / f).write_text("fixture\n")
    (B / "scripts" / "a.sh").write_text("#!/bin/bash\n")
    (B / "scripts" / "a.py").write_text("#!/usr/bin/python3\n")
    if a_kind == "file":
        A.write_text("sentinel-A\n")
    elif a_kind == "dir":
        A.mkdir(parents=True)
        (A / "sentinel-A").write_text("sentinel-A\n")
    fake_hostname = fakebin / "hostname"
    fake_hostname.write_text(f"#!/bin/bash\nprintf '%s\\n' '{hostname_out}'\n")
    fake_hostname.chmod(0o755)
    remapped = text
    remapped = remapped.replace("/work/dwong/pbc-20261216-19-a4/campaign-copy", str(B))
    remapped = remapped.replace("/dev/shm/pbc-20261217-30-staging-local", str(S))
    remapped = remapped.replace("/var/tmp/pbc-20261217-30-a4", str(A))
    remapped = remapped.replace("/tmp/pbc-20261217-30-local-deploy", str(OUT))
    remapped = remapped.replace("/home/dwong/anaconda3/bin/python3", "/bin/true")
    remapped = remapped.replace("3c7628f38f496c9a232c00dc7ded72be15a2a25e", sha)
    temp_script = case / "finish_B_test.sh"
    temp_script.write_text(remapped)
    temp_script.chmod(0o755)
    env = dict(os.environ)
    env["PATH"] = str(fakebin) + os.pathsep + env.get("PATH", "")
    return case, S, B, A, temp_script, env


# Wrong host: must stop before deleting anything under the copy root.
case, S, B, A, script, env = make_case("wronghost", "otherhost", "none")
(B / "src").mkdir(parents=True, exist_ok=True)
sentinel = B / "src" / "sentinel.txt"
sentinel.write_text("keep\n")
p = subprocess.run(["bash", str(script)], capture_output=True, timeout=60, env=env)
check("wrong_host_stops_before_deletion",
      p.returncode != 0 and sentinel.is_file() and not A.exists(),
      {"rc": p.returncode, "stdout": p.stdout.decode(errors="replace")[-200:],
       "stderr": p.stderr.decode(errors="replace")[-200:], "sentinel": sentinel.is_file()})

# Existing regular file at run root: must stop and leave it intact (not replace with a link).
case2, S2, B2, A2, script2, env2 = make_case("occupied", "deepthought", "file")
p2 = subprocess.run(["bash", str(script2)], capture_output=True, timeout=60, env=env2)
check("occupied_run_root_is_not_removed_or_replaced",
      p2.returncode != 0 and A2.is_file() and A2.read_text() == "sentinel-A\n" and not A2.is_symlink(),
      {"rc": p2.returncode, "stdout": p2.stdout.decode(errors="replace")[-200:],
       "stderr": p2.stderr.decode(errors="replace")[-200:], "exists": A2.exists(), "link": A2.is_symlink()})

# Absent run root: creates the link to the copy root.
case3, S3, B3, A3, script3, env3 = make_case("absent", "deepthought", "none")
p3 = subprocess.run(["bash", str(script3)], capture_output=True, timeout=60, env=env3)
check("absent_run_root_gets_copy_link",
      p3.returncode == 0 and A3.is_symlink() and os.readlink(A3) == str(B3),
      {"rc": p3.returncode, "stdout": p3.stdout.decode(errors="replace")[-300:],
       "stderr": p3.stderr.decode(errors="replace")[-300:],
       "islink": A3.is_symlink() if A3.exists() else False})

print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results},
                 indent=1, sort_keys=True))
sys.exit(0 if all(v["ok"] for v in results.values()) else 1)
