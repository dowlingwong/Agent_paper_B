#!/usr/bin/env python3
"""Planted case for compute/20261217-39 addendum 2 on synthetic remote roots:
poll between the second terminal record and the pair check; next poll after it.
Expected: no verified receipt without the pair check; the next poll copies it and
the continuation gate passes.
"""
from __future__ import annotations
import argparse, hashlib, json, shutil, subprocess, sys, tarfile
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
    ap.add_argument("--a4-job", required=True)
    ap.add_argument("--tag", required=True)
    args = ap.parse_args()
    root = WORK_LOCAL / args.tag
    if root.exists():
        shutil.rmtree(root)
    fix = root / "fixture"
    fix.mkdir(parents=True)
    dcopy = Path(args.durable_copy).resolve()
    relay = Path(args.relay).resolve()
    a4job = Path(args.a4_job).resolve()
    cid = "relay_c__s3"

    starts = [{"campaign_id": cid, "task": "relay_c", "start_seed": 3,
               "arm_order": ["F", "X"], "audit_seeds": list(range(101, 111))}]
    write(fix / "roster.json", json.dumps({"schema": "paperb_a4_seed_roster/v1", "starts": starts}) + "\n")
    for arm in ("F", "X"):
        adir = fix / "batch-output" / "attempts" / cid / arm / "attempt-01"
        write(adir / "intent.json", json.dumps({"campaign_id": cid, "arm": arm}) + "\n")
        write(adir / "terminal.json", json.dumps({"campaign_id": cid, "arm": arm,
                                                  "status": "COMPLETE"}) + "\n")
        write(adir / "chunk" / "campaigns" / cid / "a4_ledger.jsonl",
              json.dumps({"seq": 1, "decision": "kept"}) + "\n")
        write(fix / "batch-output" / "manifests" / f"000-{cid}-{arm}.json",
              json.dumps({"arm": arm}) + "\n")
    write(fix / "start-checks" / "a.json", json.dumps({"ok": True}) + "\n")
    write(fix / "lease-records" / "b.json", json.dumps({"state": "open"}) + "\n")
    write(fix / "batch-output" / "batch_result.json", json.dumps({"status": "COMPLETE"}) + "\n")
    write(fix / "scripts" / "durable_copy.py", dcopy.read_text())

    src_root = f"/tmp/pbc-20261217-39c-relay-{args.tag}-src"
    dst_root = f"/tmp/pbc-20261217-39c-relay-{args.tag}-dst"
    for host, path in (("deepthought2", src_root), ("deepthought", dst_root)):
        ssh(host, f"rm -rf '{path}' && mkdir -p '{path}'")
    tar_local = root / "fixture.tgz"
    with tarfile.open(tar_local, "w:gz") as tf:
        for p in sorted(fix.rglob("*")):
            tf.add(p, arcname=str(p.relative_to(fix)))
    rc, out, err = ssh("deepthought2", f"tar -C '{src_root}' -xzf -", input_bytes=tar_local.read_bytes())
    if rc != 0:
        raise SystemExit(f"upload failed: {err}")
    rc, out, err = ssh("deepthought", f"mkdir -p '{dst_root}/scripts' && cat > '{dst_root}/scripts/durable_copy.py'",
                       input_bytes=dcopy.read_bytes())
    if rc != 0:
        raise SystemExit(f"dest script upload failed: {err}")
    # For the continuation gate after the second poll.
    ssh("deepthought", f"cat > '{dst_root}/a4_job.py'", input_bytes=a4job.read_bytes())
    for rel, text in (("fakepkg/r1/__init__.py", ""),
                      ("fakepkg/r1/c3/__init__.py", ""),
                      ("fakepkg/r1/c3/a4_pilot_batch.py",
                       "def load_pins(path):\n"
                       "    return ({'first_pair_campaign_ids': ['relay_c__s3:F', 'relay_c__s3:X']}, None, None)\n")):
        ssh("deepthought", f"mkdir -p '{dst_root}/{Path(rel).parent}' && cat > '{dst_root}/{rel}'",
            input_bytes=text.encode())

    results = {}
    def check(name, cond, detail=None):
        results[name] = {"ok": bool(cond), "detail": detail}
        print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""))

    def poll(tag):
        log = root / f"{tag}.log"
        p = run([sys.executable, "-B", str(relay),
                 "--source-host", "deepthought2", "--source-root", src_root,
                 "--dest-host", "deepthought", "--dest-root", dst_root,
                 "--interval", "1", "--max-polls", "1", "--log", str(log)], timeout=240)
        return p, log

    # Poll 1: both terminal records exist, pair check absent.
    p1, log1 = poll("poll1")
    src_rcpt = ssh("deepthought2", f"test -f '{src_root}/durable-copy/pairs/{cid}.json' && echo YES || echo NO")[1].strip()
    dst_rcpt = ssh("deepthought", f"test -f '{dst_root}/durable-copy/pairs/{cid}.json' && echo YES || echo NO")[1].strip()
    check("poll1_no_verified_receipt_without_pair_check",
          p1.returncode == 0 and src_rcpt == "NO" and dst_rcpt == "NO",
          {"rc": p1.returncode, "src": src_rcpt, "dst": dst_rcpt,
           "stdout": p1.stdout[-500:], "stderr": p1.stderr[-300:],
           "log": log1.read_text()[-400:] if log1.is_file() else ""})

    # The batch writes the pair check after the second terminal record.
    pair_check = (json.dumps({"schema": "paperb_a4_pair_check/v1",
                              "campaign_id": cid, "status": "pass"}) + "\n").encode()
    ssh("deepthought2", f"mkdir -p '{src_root}/batch-output/pair-checks' && cat > '{src_root}/batch-output/pair-checks/{cid}.json'",
        input_bytes=pair_check)

    # Poll 2: pair is finished and not current -> copied again, receipt verified.
    p2, log2 = poll("poll2")
    src_rcpt = ssh("deepthought2", f"test -f '{src_root}/durable-copy/pairs/{cid}.json' && echo YES || echo NO")[1].strip()
    dst_rcpt = ssh("deepthought", f"test -f '{dst_root}/durable-copy/pairs/{cid}.json' && echo YES || echo NO")[1].strip()
    dst_pc = ssh("deepthought", f"test -f '{dst_root}/batch-output/pair-checks/{cid}.json' && echo YES || echo NO")[1].strip()
    l2 = log2.read_text() if log2.is_file() else ""
    check("poll2_copies_pair_with_pair_check",
          p2.returncode == 0 and src_rcpt == "YES" and dst_rcpt == "YES"
          and dst_pc == "YES" and "VERIFIED campaign=relay_c__s3" in l2,
          {"rc": p2.returncode, "src": src_rcpt, "dst": dst_rcpt, "paircheck": dst_pc,
           "stdout": p2.stdout[-500:], "log": l2[-500:]})

    # Gate on the copy root passes after the second poll.
    gate_cmd = (
        "python3 -B - <<'PY2'\n"
        "import importlib.util, json, sys\n"
        f"root = {dst_root!r}\n"
        "spec = importlib.util.spec_from_file_location('a4_job_relay', root + '/a4_job.py')\n"
        "AJ = importlib.util.module_from_spec(spec); spec.loader.exec_module(AJ)\n"
        "from pathlib import Path\n"
        "AJ.ROOT = Path(root); AJ.DURABLE_COPY_DIR = Path(root) / 'durable-copy'\n"
        "AJ.BATCH_OUT = Path(root) / 'batch-output'; AJ.PINS_FIRST = Path(root) / 'pins-first-pair.json'\n"
        "sys.path.insert(0, root + '/fakepkg')\n"
        "try:\n"
        "    AJ._require_first_pair_copy_verified(); print(json.dumps({'ok': True}))\n"
        "except BaseException as exc:\n"
        "    print(json.dumps({'ok': False, 'detail': repr(exc)}))\n"
        "PY2")
    grc, gout, gerr = ssh("deepthought", gate_cmd, timeout=120)
    try:
        gdoc = json.loads(gout.strip().splitlines()[-1]) if gout.strip() else {}
    except ValueError:
        gdoc = {}
    check("continuation_gate_passes_after_second_poll",
          grc == 0 and gdoc.get("ok") is True,
          {"rc": grc, "out": gout[-400:], "err": gerr[-300:]})

    # Verify list on dest as an independent check.
    vcmd = f"python3 -B '{dst_root}/scripts/durable_copy.py' verify-list --root '{dst_root}' --list durable-copy/pairs/{cid}.sha256"
    vrc, vout, verr = ssh("deepthought", vcmd, timeout=120)
    try:
        vdoc = json.loads(vout)
    except ValueError:
        vdoc = {}
    check("dest_pair_list_verifies", vrc == 0 and vdoc.get("ok") is True,
          {"rc": vrc, "out": vout[-400:], "err": verr[-300:]})

    print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results},
                     indent=1, sort_keys=True))
    return 0 if all(v["ok"] for v in results.values()) else 1

if __name__ == "__main__":
    raise SystemExit(main())
