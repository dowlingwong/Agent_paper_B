#!/usr/bin/env python3
"""End-to-end relay test on synthetic files outside the two §4A roots.

Run from the Mac worker.  Creates a synthetic source root on deepthought2 and
an empty copy root on deepthought under /tmp, then checks the relay:
  * without --finalize: copies verified pairs/shared records but writes no FINAL;
  * with --finalize: writes the final list and FINAL.json once, verified.
"""
from __future__ import annotations

import argparse, hashlib, json, os, shutil, subprocess, sys, tarfile, tempfile
from pathlib import Path

WORK_LOCAL = Path(__file__).resolve().parent / "relay-e2e"

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def ssh(host, cmd, input_bytes=None, timeout=180):
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", host, cmd],
                       input=input_bytes, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout.decode(errors="replace"), p.stderr.decode(errors="replace")

def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--relay", required=True)
    ap.add_argument("--durable-copy", required=True)
    ap.add_argument("--tag", required=True)
    args = ap.parse_args()
    root = WORK_LOCAL / args.tag
    if root.exists():
        shutil.rmtree(root)
    fix = root / "fixture"
    fix.mkdir(parents=True)
    dcopy = Path(args.durable_copy).resolve()
    relay = Path(args.relay).resolve()

    # Synthetic roster: one finished pair plus one unfinished start (not in pair gate).
    starts = [
        {"campaign_id": "relay_a__s1", "task": "relay_a", "start_seed": 1,
         "arm_order": ["F", "X"], "audit_seeds": list(range(101, 111))},
        {"campaign_id": "relay_b__s2", "task": "relay_b", "start_seed": 2,
         "arm_order": ["F", "X"], "audit_seeds": list(range(201, 211))},
    ]
    write(fix / "roster.json", json.dumps({"schema": "paperb_a4_seed_roster/v1", "starts": starts}) + "\n")
    for arm in ("F", "X"):
        adir = fix / "batch-output" / "attempts" / "relay_a__s1" / arm / "attempt-01"
        write(adir / "intent.json", json.dumps({"campaign_id": "relay_a__s1", "arm": arm}) + "\n")
        write(adir / "terminal.json", json.dumps({"campaign_id": "relay_a__s1", "arm": arm,
                                                  "status": "COMPLETE"}) + "\n")
        write(adir / "chunk" / "campaigns" / "relay_a__s1" / "a4_ledger.jsonl",
              json.dumps({"seq": 1, "decision": "kept"}) + "\n")
        write(fix / "batch-output" / "manifests" / f"000-relay_a__s1-{arm}.json",
              json.dumps({"arm": arm}) + "\n")
    write(fix / "batch-output" / "pair-checks" / "relay_a__s1.json",
          json.dumps({"campaign_id": "relay_a__s1", "status": "pass"}) + "\n")
    write(fix / "start-checks" / "a.json", json.dumps({"ok": True}) + "\n")
    write(fix / "lease-records" / "b.json", json.dumps({"state": "open"}) + "\n")
    write(fix / "service-records" / "c.json", json.dumps({"state": "running"}) + "\n")
    write(fix / "batch-output" / "batch_result.json", json.dumps({"status": "COMPLETE"}) + "\n")
    write(fix / "scripts" / "durable_copy.py", dcopy.read_text())
    # an unfinished start's attempt record exists before the final list
    write(fix / "batch-output" / "attempts" / "relay_b__s2" / "X" / "attempt-01" / "terminal.json",
          json.dumps({"campaign_id": "relay_b__s2", "arm": "X", "status": "INFRASTRUCTURE_STOP",
                      "retry_allowed": True}) + "\n")

    src_root = f"/tmp/pbc-20261217-39b-relay-{args.tag}-src"
    dst_root = f"/tmp/pbc-20261217-39b-relay-{args.tag}-dst"
    for host, path in (("deepthought2", src_root), ("deepthought", dst_root)):
        ssh(host, f"rm -rf '{path}' && mkdir -p '{path}'")
    # upload fixture to source host
    tar_local = root / "fixture.tgz"
    with tarfile.open(tar_local, "w:gz") as tf:
        for p in sorted(fix.rglob("*")):
            tf.add(p, arcname=str(p.relative_to(fix)))
    rc, out, err = ssh("deepthought2", f"tar -C '{src_root}' -xzf -", input_bytes=tar_local.read_bytes())
    if rc != 0:
        raise SystemExit(f"upload failed: {err}")
    # stage only scripts/durable_copy.py on dest
    rc, out, err = ssh("deepthought", f"mkdir -p '{dst_root}/scripts' && cat > '{dst_root}/scripts/durable_copy.py'",
                       input_bytes=dcopy.read_bytes())
    if rc != 0:
        raise SystemExit(f"dest script upload failed: {err}")

    results = {}
    def check(name, cond, detail=None):
        results[name] = {"ok": bool(cond), "detail": detail}
        print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""))

    # 1. watcher run without --finalize, one poll
    log1 = root / "run1.log"
    p1 = run([sys.executable, "-B", str(relay),
              "--source-host", "deepthought2", "--source-root", src_root,
              "--dest-host", "deepthought", "--dest-root", dst_root,
              "--interval", "1", "--max-polls", "1", "--log", str(log1)], timeout=240)
    dest_files = ssh("deepthought", f"cd '{dst_root}' && find . -type f | sort")[1].splitlines()
    src_final = ssh("deepthought2", f"test -f '{src_root}/durable-copy/FINAL.json' && echo YES || echo NO")[1].strip()
    dst_final = ssh("deepthought", f"test -f '{dst_root}/durable-copy/FINAL.json' && echo YES || echo NO")[1].strip()
    check("watcher_copied_pair_receipt",
          p1.returncode == 0 and "./durable-copy/pairs/relay_a__s1.json" in dest_files,
          {"rc": p1.returncode, "stdout": p1.stdout[-500:], "stderr": p1.stderr[-300:], "dest": dest_files})
    check("watcher_copied_shared_records",
          "./start-checks/a.json" in dest_files and "./lease-records/b.json" in dest_files
          and "./service-records/c.json" in dest_files and "./durable-copy/shared.sha256" in dest_files,
          dest_files)
    check("watcher_does_not_finalize_without_flag",
          src_final == "NO" and dst_final == "NO",
          {"src_final": src_final, "dst_final": dst_final, "log": log1.read_text()[-400:] if log1.is_file() else ""})

    # 2. explicit --finalize invoked once
    log2 = root / "run2.log"
    p2 = run([sys.executable, "-B", str(relay),
              "--source-host", "deepthought2", "--source-root", src_root,
              "--dest-host", "deepthought", "--dest-root", dst_root,
              "--interval", "1", "--finalize", "--log", str(log2)], timeout=240)
    src_final2 = ssh("deepthought2", f"test -f '{src_root}/durable-copy/FINAL.json' && echo YES || echo NO")[1].strip()
    dst_final2 = ssh("deepthought", f"test -f '{dst_root}/durable-copy/FINAL.json' && echo YES || echo NO")[1].strip()
    verify = ssh("deepthought", f"python3 -B '{dst_root}/scripts/durable_copy.py' verify-list --root '{dst_root}' --list durable-copy/records.sha256")[1]
    try:
        vdoc = json.loads(verify)
    except ValueError:
        vdoc = {}
    l2 = log2.read_text() if log2.is_file() else ""
    check("explicit_finalize_writes_final_on_both_hosts",
          p2.returncode == 0 and src_final2 == "YES" and dst_final2 == "YES",
          {"rc": p2.returncode, "src": src_final2, "dst": dst_final2, "stdout": p2.stdout[-400:], "stderr": p2.stderr[-200:]})
    check("final_list_verifies_on_dest", vdoc.get("ok") is True and vdoc.get("inventory_count", 0) > 0,
          {"verify": verify[-400:]})
    check("finalize_runs_once", l2.count("FINAL_VERIFIED") == 1, {"count": l2.count("FINAL_VERIFIED"), "log": l2[-400:]})
    check("final_list_contains_unfinished_attempt_and_shared",
          ssh("deepthought", f"grep -c 'relay_b__s2/X/attempt-01' '{dst_root}/durable-copy/records.sha256'")[1].strip() not in ("", "0")
          and ssh("deepthought", f"grep -c 'start-checks/a.json' '{dst_root}/durable-copy/records.sha256'")[1].strip() not in ("", "0"),
          "final list missing expected records")

    print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results}, indent=1, sort_keys=True))
    return 0 if all(v["ok"] for v in results.values()) else 1

if __name__ == "__main__":
    raise SystemExit(main())
