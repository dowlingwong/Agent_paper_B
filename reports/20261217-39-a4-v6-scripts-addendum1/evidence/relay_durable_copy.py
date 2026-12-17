#!/usr/bin/env python3
"""Stream finished-pair §4A records from deepthought2 local root to deepthought campaign-copy.

Runs on the Mac worker; every byte crosses as an ssh pipe; no data file and no record value is
written to or printed on the Mac.  Only digests, counts and fixed status lines are logged.
"""
from __future__ import annotations
import argparse, json, os, shlex, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

SSH_OPTS = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=12",
            "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=4"]
PY = "/usr/bin/python3"
NICE_CPU = "nice -n 19 taskset -c 0-79"
SHARED_LIST = "durable-copy/shared.sha256"

def now(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def log(msg, log_path):
    line = f"{now()} {msg}"
    print(line, flush=True)
    if log_path:
        try:
            with open(log_path, "a") as fh: fh.write(line + "\n")
        except OSError:
            pass

def remote_wrap(cmd: str) -> str:
    """Run every remote relay command at nice 19, avoiding CPUs 80-87."""
    return f"{NICE_CPU} sh -c {shlex.quote(cmd)}"

def ssh_run(host, cmd, timeout=60, input_bytes=None):
    try:
        p = subprocess.run(["ssh", *SSH_OPTS, host, remote_wrap(cmd)], input=input_bytes,
                           capture_output=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, b"", b"timeout"
    except Exception as exc:
        return 125, b"", str(exc).encode()

def helper(host, root, mode, *args, timeout=60, input_bytes=None):
    parts = [PY, "-B", f"{root}/scripts/durable_copy.py", mode, "--root", root, *args]
    cmd = " ".join("'" + p.replace("'", "'\\''") + "'" for p in parts)
    rc, out, err = ssh_run(host, cmd, timeout=timeout, input_bytes=input_bytes)
    try:
        doc = json.loads(out.decode().strip()) if out.strip() else None
    except ValueError:
        doc = None
    return rc, doc, err

def sha256_remote(host, path, timeout=60):
    rc, out, err = ssh_run(host, f"sha256sum '{path}'", timeout=timeout)
    if rc != 0:
        return None
    return out.decode().split()[0] if out.split() else None

def stream_copy(src_host, src_root, dst_host, dst_root, filelist_rel, log_path):
    """Copy records listed by filelist_rel as a tar stream; no Mac data file."""
    cmd1 = remote_wrap(f"cd '{src_root}' && tar -cf - -T '{filelist_rel}'")
    cmd2 = remote_wrap(f"mkdir -p '{dst_root}' && cd '{dst_root}' && tar -xf -")
    p1 = subprocess.Popen(["ssh", *SSH_OPTS, src_host, cmd1],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    p2 = subprocess.Popen(["ssh", *SSH_OPTS, dst_host, cmd2],
                          stdin=p1.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          start_new_session=True)
    p1.stdout.close()
    try:
        out2, err2 = p2.communicate(timeout=3600)
    except subprocess.TimeoutExpired:
        for p in (p2, p1):
            try: p.kill()
            except Exception: pass
        return False, "copy timeout"
    try:
        _out1, err1 = p1.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        try: p1.kill()
        except Exception: pass
        return False, "source tar timeout"
    if p1.returncode != 0 or p2.returncode != 0:
        return False, f"tar rc src={p1.returncode} dst={p2.returncode} err1={err1[-200:]!r} err2={err2[-200:]!r}"
    return True, ""

def stream_file(src_host, src_path, dst_host, dst_path):
    rc, raw, err = ssh_run(src_host, f"cat '{src_path}'", timeout=120)
    if rc != 0:
        return False, f"read digest list failed rc={rc}"
    rc2, _out, err2 = ssh_run(dst_host, f"mkdir -p '{os.path.dirname(dst_path)}' && cat > '{dst_path}'",
                              timeout=120, input_bytes=raw)
    if rc2 != 0:
        return False, f"write digest list failed rc={rc2}"
    return True, ""

def verify_remote(host, root, rel_list, timeout=1800):
    """Verify the digest list against the source inventory on one host."""
    rc, doc, err = helper(host, root, "verify-list", "--list", rel_list, timeout=timeout)
    ok = rc == 0 and isinstance(doc, dict) and doc.get("ok") is True \
        and type(doc.get("inventory_count")) is int and doc.get("inventory_count", 0) > 0 \
        and isinstance(doc.get("inventory_sha256"), str) and len(doc["inventory_sha256"]) == 64
    return ok, {"rc": rc, "detail": doc,
                "err_tail": err.decode(errors="replace")[-200:]}

def copy_shared(args, log_path, attempts=2):
    """Renew and copy the separate shared-record list; never part of a pair gate."""
    last = ""
    for attempt in range(1, attempts + 1):
        rc, shared, err = helper(args.source_host, args.source_root, "prepare-shared", timeout=300)
        if rc != 0 or not isinstance(shared, dict) or shared.get("ok") is not True \
                or shared.get("list") != SHARED_LIST or shared.get("count", 0) <= 0:
            last = f"prepare rc={rc} err={err.decode(errors='replace')[-160:]}"
            continue
        filelist_rel = shared["filelist"]
        ok, detail = stream_copy(args.source_host, args.source_root, args.dest_host, args.dest_root,
                                 filelist_rel, log_path)
        if not ok:
            last = f"copy {detail}"
            continue
        for rel in (shared["list"], filelist_rel):
            ok, detail = stream_file(args.source_host, f"{args.source_root}/{rel}",
                                     args.dest_host, f"{args.dest_root}/{rel}")
            if not ok:
                last = f"file copy {detail}"
                break
        else:
            if sha256_remote(args.dest_host, f"{args.dest_root}/{shared['list']}") != shared["list_sha256"]:
                last = "list digest"
                continue
            src_ok, src_detail = verify_remote(args.source_host, args.source_root, SHARED_LIST)
            dst_ok, dst_detail = verify_remote(args.dest_host, args.dest_root, SHARED_LIST)
            src_inv = (src_detail.get("detail") or {}).get("inventory_sha256") if isinstance(src_detail, dict) else None
            dst_inv = (dst_detail.get("detail") or {}).get("inventory_sha256") if isinstance(dst_detail, dict) else None
            src_cnt = (src_detail.get("detail") or {}).get("inventory_count") if isinstance(src_detail, dict) else None
            dst_cnt = (dst_detail.get("detail") or {}).get("inventory_count") if isinstance(dst_detail, dict) else None
            if src_ok and dst_ok and src_inv == dst_inv == shared.get("inventory_sha256") \
                    and src_cnt == dst_cnt == shared.get("inventory_count"):
                log(f"SHARED_VERIFIED files={shared['count']} list_sha256={shared['list_sha256']} attempt={attempt}",
                    log_path)
                return True
            last = f"verify src_ok={src_ok} dst_ok={dst_ok}"
    log(f"SHARED_FAIL {last}", log_path)
    return False

def process_pair(args, row, log_path):
    cid = row["campaign_id"]
    rc, prep, err = helper(args.source_host, args.source_root, "prepare-pair",
                           "--campaign-id", cid, timeout=300)
    if rc != 0 or not isinstance(prep, dict) or prep.get("ok") is not True:
        log(f"PREPARE_FAIL campaign={cid} rc={rc} detail={err.decode(errors='replace')[-200:]}", log_path)
        return False
    list_rel = prep["list"]
    filelist_rel = prep["filelist"]
    list_sha = prep["list_sha256"]
    log(f"PREPARED campaign={cid} files={prep['count']} list_sha256={list_sha}", log_path)
    ok, detail = stream_copy(args.source_host, args.source_root, args.dest_host, args.dest_root,
                             filelist_rel, log_path)
    if not ok:
        log(f"COPY_FAIL campaign={cid} detail={detail}", log_path)
        return False
    ok, detail = stream_file(args.source_host, f"{args.source_root}/{list_rel}",
                             args.dest_host, f"{args.dest_root}/{list_rel}")
    if not ok:
        log(f"LIST_COPY_FAIL campaign={cid} detail={detail}", log_path)
        return False
    ok2, detail2 = stream_file(args.source_host, f"{args.source_root}/{filelist_rel}",
                               args.dest_host, f"{args.dest_root}/{filelist_rel}")
    if not ok2:
        log(f"FILELIST_COPY_FAIL campaign={cid} detail={detail2}", log_path)
        return False
    dst_list_sha = sha256_remote(args.dest_host, f"{args.dest_root}/{list_rel}")
    if dst_list_sha != list_sha:
        log(f"LIST_DIGEST_FAIL campaign={cid} src={list_sha} dst={dst_list_sha}", log_path)
        return False
    src_ok, src_detail = verify_remote(args.source_host, args.source_root, list_rel)
    dst_ok, dst_detail = verify_remote(args.dest_host, args.dest_root, list_rel)
    src_inv = (src_detail.get("detail") or {}).get("inventory_sha256") if isinstance(src_detail, dict) else None
    dst_inv = (dst_detail.get("detail") or {}).get("inventory_sha256") if isinstance(dst_detail, dict) else None
    src_cnt = (src_detail.get("detail") or {}).get("inventory_count") if isinstance(src_detail, dict) else None
    dst_cnt = (dst_detail.get("detail") or {}).get("inventory_count") if isinstance(dst_detail, dict) else None
    prep_inv = prep.get("inventory_sha256")
    prep_cnt = prep.get("inventory_count")
    if not src_ok or not dst_ok or src_inv != dst_inv or src_cnt != dst_cnt \
            or src_inv != prep_inv or src_cnt != prep_cnt or not src_inv or not src_cnt:
        log(f"VERIFY_FAIL campaign={cid} src_ok={src_ok} dst_ok={dst_ok} "
            f"src_inv={src_inv} dst_inv={dst_inv} prep_inv={prep_inv} "
            f"src_cnt={src_cnt} dst_cnt={dst_cnt} prep_cnt={prep_cnt}", log_path)
        return False
    fl_sha = sha256_remote(args.source_host, f"{args.source_root}/{filelist_rel}")
    receipt = {
        "schema": "paperb_a4_durable_copy_receipt/v1",
        "status": "verified",
        "campaign_id": cid,
        "arms": row.get("arms") or {},
        "source_root": args.source_root,
        "copy_root": args.dest_root,
        "digest_list_path": list_rel,
        "digest_list_sha256": list_sha,
        "filelist_path": filelist_rel,
        "filelist_sha256": fl_sha,
        "file_count": prep_cnt,
        "inventory_sha256": src_inv,
        "inventory_count": src_cnt,
        "source_verify": src_detail,
        "copy_verify": dst_detail,
        "verified_utc": now(),
    }
    raw = json.dumps(receipt, indent=1, sort_keys=True, allow_nan=False).encode() + b"\n"
    for host, root in ((args.source_host, args.source_root), (args.dest_host, args.dest_root)):
        hrc, _doc, herr = helper(host, root, "write-receipt", "--name", cid,
                                 timeout=120, input_bytes=raw)
        if hrc != 0:
            log(f"RECEIPT_FAIL campaign={cid} host={host} rc={hrc} detail={herr.decode(errors='replace')[-160:]}",
                log_path)
            return False
    log(f"VERIFIED campaign={cid} files={prep['count']} list_sha256={list_sha}", log_path)
    # Renew and copy shared records; failures here never invalidate the pair receipt.
    copy_shared(args, log_path)
    return True

def finalize(args, log_path):
    copy_shared(args, log_path)
    rc, info, err = helper(args.source_host, args.source_root, "build-final-list", timeout=300)
    if rc != 0 or not isinstance(info, dict) or info.get("ok") is not True:
        log(f"FINAL_LIST_FAIL rc={rc} detail={err.decode(errors='replace')[-200:]}", log_path)
        return False
    list_rel = info["list"]
    filelist_rel = info["filelist"]
    list_sha = info["list_sha256"]
    ok, detail = stream_copy(args.source_host, args.source_root, args.dest_host, args.dest_root,
                             filelist_rel, log_path)
    if not ok:
        log(f"FINAL_COPY_FAIL detail={detail}", log_path)
        return False
    for rel in (list_rel, filelist_rel):
        ok, detail = stream_file(args.source_host, f"{args.source_root}/{rel}",
                                 args.dest_host, f"{args.dest_root}/{rel}")
        if not ok:
            log(f"FINAL_FILE_COPY_FAIL file={rel} detail={detail}", log_path)
            return False
    if sha256_remote(args.dest_host, f"{args.dest_root}/{list_rel}") != list_sha:
        log("FINAL_LIST_DIGEST_FAIL", log_path)
        return False
    src_ok, src_detail = verify_remote(args.source_host, args.source_root, list_rel)
    dst_ok, dst_detail = verify_remote(args.dest_host, args.dest_root, list_rel)
    src_inv = (src_detail.get("detail") or {}).get("inventory_sha256") if isinstance(src_detail, dict) else None
    dst_inv = (dst_detail.get("detail") or {}).get("inventory_sha256") if isinstance(dst_detail, dict) else None
    src_cnt = (src_detail.get("detail") or {}).get("inventory_count") if isinstance(src_detail, dict) else None
    dst_cnt = (dst_detail.get("detail") or {}).get("inventory_count") if isinstance(dst_detail, dict) else None
    prep_inv = info.get("inventory_sha256")
    prep_cnt = info.get("inventory_count")
    if not src_ok or not dst_ok or src_inv != dst_inv or src_cnt != dst_cnt \
            or src_inv != prep_inv or src_cnt != prep_cnt or not src_inv or not src_cnt:
        log(f"FINAL_VERIFY_FAIL src_ok={src_ok} dst_ok={dst_ok} "
            f"src_inv={src_inv} dst_inv={dst_inv} prep_inv={prep_inv} "
            f"src_cnt={src_cnt} dst_cnt={dst_cnt} prep_cnt={prep_cnt}", log_path)
        return False
    final_doc = {
        "schema": "paperb_a4_durable_copy_final/v1",
        "status": "verified",
        "source_root": args.source_root,
        "copy_root": args.dest_root,
        "digest_list_path": list_rel,
        "digest_list_sha256": list_sha,
        "file_count": info["count"],
        "inventory_sha256": src_inv,
        "inventory_count": src_cnt,
        "finished_pairs": info.get("finished_pairs"),
        "source_verify": src_detail,
        "copy_verify": dst_detail,
        "finalized_utc": now(),
    }
    raw = json.dumps(final_doc, indent=1, sort_keys=True, allow_nan=False).encode() + b"\n"
    for host, root in ((args.source_host, args.source_root), (args.dest_host, args.dest_root)):
        rc, _out, err = ssh_run(host, f"mkdir -p '{root}/durable-copy' && cat > '{root}/durable-copy/FINAL.json'",
                                timeout=120, input_bytes=raw)
        if rc != 0:
            log(f"FINAL_RECEIPT_FAIL host={host}", log_path)
            return False
    log(f"FINAL_VERIFIED files={info['count']} pairs={info.get('finished_pairs')} list_sha256={list_sha}", log_path)
    return True

def build_parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-host", default="deepthought2")
    ap.add_argument("--source-root", required=True)
    ap.add_argument("--dest-host", default="deepthought")
    ap.add_argument("--dest-root", required=True)
    ap.add_argument("--interval", type=float, default=120.0)
    ap.add_argument("--log", default="")
    ap.add_argument("--max-polls", type=int, default=0)
    ap.add_argument("--finalize", action="store_true",
                    help="copy pending pairs, build/copy/verify the final list once, then exit")
    return ap

def main():
    args = build_parser().parse_args()
    log_path = args.log or None
    log(f"RELAY_START src={args.source_host}:{args.source_root} dst={args.dest_host}:{args.dest_root}", log_path)
    if args.finalize:
        rc, doc, err = helper(args.source_host, args.source_root, "list-finished", timeout=120)
        if rc != 0 or not isinstance(doc, dict):
            log(f"LIST_FINISHED_FAIL rc={rc} detail={err.decode(errors='replace')[-200:]}", log_path)
            return 1
        rows = doc.get("finished") or []
        for row in [r for r in rows if not r.get("verified")]:
            if not process_pair(args, row, log_path):
                return 1
        brc, bout, _berr = ssh_run(args.source_host,
            f"test -f '{args.source_root}/batch-output/batch_result.json' && "
            f"cat '{args.source_root}/batch-output/batch_result.json'", timeout=60)
        if brc != 0 or not bout.strip():
            log("FINALIZE_REFUSED batch_result missing", log_path)
            return 2
        try:
            result = json.loads(bout.decode())
        except ValueError:
            result = None
        if not isinstance(result, dict) or not result.get("status"):
            log("FINALIZE_REFUSED batch_result has no status", log_path)
            return 2
        return 0 if finalize(args, log_path) else 1
    polls = 0
    while True:
        polls += 1
        rc, doc, err = helper(args.source_host, args.source_root, "list-finished", timeout=120)
        if rc != 0 or not isinstance(doc, dict):
            log(f"LIST_FINISHED_FAIL rc={rc} detail={err.decode(errors='replace')[-200:]}", log_path)
        else:
            rows = doc.get("finished") or []
            pending = [r for r in rows if not r.get("verified")]
            log(f"POLL finished={len(rows)} pending_copy={len(pending)}", log_path) if pending else None
            for row in pending:
                if not process_pair(args, row, log_path):
                    break
        if args.max_polls and polls >= args.max_polls:
            return 0
        time.sleep(args.interval)

if __name__ == "__main__":
    raise SystemExit(main())
