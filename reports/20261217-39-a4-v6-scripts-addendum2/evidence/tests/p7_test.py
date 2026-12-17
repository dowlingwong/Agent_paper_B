#!/usr/bin/env python3
"""Planted cases for compute/20261217-39 point 7 (durable copy inventory lists).

Synthetic root only.  Runs the stage's durable_copy.py CLI and a4_job.py gates.
Against the old scripts: build-final-list omits an unfinished start's attempts,
prepare-pair raises TypeError for an unfinished pair, and verify-list accepts
empty/short lists.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
STAGE = BASE / "stage"
WORK = BASE / "p7-work"
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)
ROOT = WORK / "root"
ROOT.mkdir()

PY = sys.executable
DCOPY = STAGE / "scripts" / "durable_copy.py"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def write_bytes(path: Path, raw: bytes) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return sha(raw)


def write_json(path: Path, obj) -> str:
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    return write_bytes(path, raw)


def run_dc(mode: str, *args, input_bytes: bytes | None = None, timeout=120):
    p = subprocess.run([PY, "-B", str(DCOPY), mode, "--root", str(ROOT), *[str(a) for a in args]],
                       input=input_bytes, capture_output=True, timeout=timeout)
    try:
        doc = json.loads(p.stdout.decode()) if p.stdout.strip() else None
    except ValueError:
        doc = None
    return p.returncode, doc, p.stdout.decode(errors="replace"), p.stderr.decode(errors="replace")


results = {}


def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""))


# Fixture: roster with two starts; start1 finished (X attempt-01 failed, attempt-02 complete);
# start2 unfinished (X attempt-01 INFRASTRUCTURE_STOP retry_allowed true, no attempt-02).
starts = [
    {"campaign_id": "task_a__s1", "task": "task_a", "start_seed": 1,
     "arm_order": ["F", "X"], "audit_seeds": list(range(101, 111))},
    {"campaign_id": "task_b__s2", "task": "task_b", "start_seed": 2,
     "arm_order": ["F", "X"], "audit_seeds": list(range(201, 211))},
]
write_json(ROOT / "roster.json", {"schema": "paperb_a4_seed_roster/v1", "starts": starts})

for st in starts:
    cid = st["campaign_id"]
    for arm in ("F", "X"):
        n_attempts = 2 if (cid == "task_a__s1" and arm == "X") else 1
        for n in range(1, n_attempts + 1):
            adir = ROOT / "batch-output" / "attempts" / cid / arm / f"attempt-{n:02d}"
            write_json(adir / "intent.json", {"schema": "paperb_a4_attempt_intent/v2",
                                              "campaign_id": cid, "arm": arm, "attempt": n})
            status = "COMPLETE"
            extra = {}
            if cid == "task_a__s1" and arm == "X" and n == 1:
                status = "INFRASTRUCTURE_STOP"
                extra = {"retry_allowed": True, "stop_class": "service_lost"}
            if cid == "task_b__s2" and arm == "X" and n == 1:
                status = "INFRASTRUCTURE_STOP"
                extra = {"retry_allowed": True, "stop_class": "service_lost"}
            write_json(adir / "terminal.json", {"schema": "paperb_a4_attempt_terminal/v2",
                                                "campaign_id": cid, "arm": arm, "attempt": n,
                                                "status": status, **extra})
            cdir = adir / "chunk" / "campaigns" / cid
            write_bytes(cdir / "a4_ledger.jsonl",
                        (json.dumps({"seq": 0, "trial": 1, "decision": "kept"}, sort_keys=True) + "\n").encode())
            write_bytes(cdir / "ledger.jsonl",
                        (json.dumps({"budget_index": 1, "decision": "kept"}, sort_keys=True) + "\n").encode())
            write_bytes(cdir / "shadow.jsonl", b'{"step":1}\n')
        write_json(ROOT / "batch-output" / "manifests" / f"000-{cid}-{arm}.json",
                   {"schema": "r1_d3_campaign_manifest/v1",
                    "a4": {"arm": arm, "start": {"campaign_id": cid, "task": st["task"],
                                                 "start_seed": st["start_seed"]}}})
    write_json(ROOT / "batch-output" / "pair-checks" / f"{cid}.json",
               {"schema": "paperb_a4_pair_check/v1", "campaign_id": cid, "status": "pass"})

for rel, obj in (("start-checks/a.json", {"ok": True}),
                 ("lease-records/b.json", {"ok": True}),
                 ("service-records/c.json", {"ok": True}),
                 ("batch-output/batch_result.json", {"status": "COMPLETE"})):
    write_json(ROOT / rel, obj)

# ------------------------------------------------------------------ build-final-list includes every attempt
rc, final_info, _out, err = run_dc("build-final-list")
check("build_final_list_rc", rc == 0 and isinstance(final_info, dict) and final_info.get("ok") is True
      and final_info.get("count", 0) > 0, {"rc": rc, "info": final_info, "err": err[-300:]})
if isinstance(final_info, dict):
    check("final_list_has_inventory_digest_and_count",
          isinstance(final_info.get("inventory_sha256"), str) and len(final_info["inventory_sha256"]) == 64
          and isinstance(final_info.get("inventory_count"), int)
          and final_info.get("inventory_count") == final_info.get("count"),
          final_info)
list_path = ROOT / "durable-copy" / "records.sha256"
listed = []
if list_path.is_file():
    for line in list_path.read_text().splitlines():
        if line.strip():
            listed.append(line.split("  ", 1)[1])
    check("final_list_includes_unfinished_start_attempts",
          any(r.startswith("batch-output/attempts/task_b__s2/") for r in listed),
          {"listed": listed})
    check("final_list_includes_failed_attempt_and_ledger",
          any("task_a__s1/X/attempt-01/" in r for r in listed)
          and any(r.endswith("a4_ledger.jsonl") for r in listed),
          {"listed": listed})
else:
    check("final_list_has_inventory_digest_and_count", False, "records.sha256 missing")
    check("final_list_includes_unfinished_start_attempts", False, "records.sha256 missing")
    check("final_list_includes_failed_attempt_and_ledger", False, "records.sha256 missing")

# ------------------------------------------------------------------ valid verify-list passes
rc, doc, out, err = run_dc("verify-list", "--list", "durable-copy/records.sha256")
check("valid_final_list_verifies", rc == 0 and isinstance(doc, dict) and doc.get("ok") is True
      and doc.get("count", 0) > 0 and doc.get("inventory_sha256") == (final_info or {}).get("inventory_sha256"),
      {"rc": rc, "doc": doc, "err": out + err})

# ------------------------------------------------------------------ prepare-pair unfinished returns 2 (no TypeError)
rc, doc, out, err = run_dc("prepare-pair", "--campaign-id", "task_b__s2")
check("prepare_pair_unfinished_returns_2",
      rc == 2 and isinstance(doc, dict) and doc.get("ok") is False
      and "pair not finished" in str(doc.get("error", "")),
      {"rc": rc, "doc": doc, "stderr": err[-300:]})

# prepare-pair finished pair includes failed attempt of that start and inventory fields
rc, pair_doc, out, err = run_dc("prepare-pair", "--campaign-id", "task_a__s1")
check("prepare_pair_finished_inventory",
      rc == 0 and isinstance(pair_doc, dict) and pair_doc.get("ok") is True
      and isinstance(pair_doc.get("inventory_sha256"), str)
      and pair_doc.get("inventory_count") == pair_doc.get("count") and pair_doc.get("count", 0) > 0,
      {"rc": rc, "doc": pair_doc, "err": out + err})
pair_rel = pair_doc.get("list") if isinstance(pair_doc, dict) else "durable-copy/pairs/task_a__s1.sha256"
pair_entries = []
if (ROOT / pair_rel).is_file():
    for line in (ROOT / pair_rel).read_text().splitlines():
        if line.strip():
            pair_entries.append((line[:64], line.split("  ", 1)[1]))
check("pair_list_has_failed_attempt_of_start",
      any("task_a__s1/X/attempt-01/" in rel for _h, rel in pair_entries),
      {"pair_rel": pair_rel, "n": len(pair_entries)})

# ------------------------------------------------------------------ planted short / empty lists with matching receipt
def write_bad_list(rel_list: Path, entries: list[tuple[str, str]], receipt_cid: str):
    raw = "".join(f"{h}  {r}\n" for h, r in entries).encode()
    write_bytes(rel_list, raw)
    list_sha = sha(raw)
    inv_sha = sha(("".join(f"{r}\n" for _h, r in sorted(entries, key=lambda x: x[1]))).encode())
    receipt = {
        "schema": "paperb_a4_durable_copy_receipt/v1",
        "status": "verified",
        "campaign_id": receipt_cid,
        "arms": {"F": {"latest_attempt": 1, "status": "COMPLETE", "attempts": [1]},
                 "X": {"latest_attempt": 2, "status": "COMPLETE", "attempts": [1, 2]}},
        "source_root": str(ROOT),
        "copy_root": str(ROOT),
        "digest_list_path": rel_list.relative_to(ROOT).as_posix(),
        "digest_list_sha256": list_sha,
        "file_count": len(entries),
        "inventory_sha256": inv_sha,
        "inventory_count": len(entries),
        "verified_utc": "2026-12-17T00:00:00Z",
    }
    write_json(ROOT / "durable-copy" / "pairs" / f"{receipt_cid}.json", receipt)
    return list_sha


valid_entries = [(line.split("  ", 1)[0], line.split("  ", 1)[1])
                 for line in list_path.read_text().splitlines() if line.strip()] if list_path.is_file() else []

bad_cases = [
    ("short_missing_failed_attempt",
     [e for e in valid_entries if "task_a__s1/X/attempt-01/" not in e[1]]),
    ("short_missing_ledger",
     [e for e in valid_entries if not e[1].endswith("a4_ledger.jsonl")]),
    ("empty_list", []),
]
for name, entries in bad_cases:
    before = len(entries)
    if name == "empty_list":
        # empty list at the main records path
        write_bad_list(list_path, [], "task_a__s1")
        rc, doc, out, err = run_dc("verify-list", "--list", "durable-copy/records.sha256")
        check(name + "_durable_copy_refused",
              rc != 0 and isinstance(doc, dict) and doc.get("ok") is False,
              {"rc": rc, "doc": doc, "out": out[-200:]})
    else:
        rel_bad = ROOT / "durable-copy" / "pairs" / "task_a__s1.sha256"
        write_bad_list(rel_bad, entries, "task_a__s1")
        rc, doc, out, err = run_dc("verify-list", "--list", "durable-copy/pairs/task_a__s1.sha256")
        check(name + "_durable_copy_refused",
              rc != 0 and isinstance(doc, dict) and doc.get("ok") is False,
              {"before": before, "rc": rc, "doc": doc, "out": out[-200:]})

# Restore a valid pair list/receipt and the valid final list/receipt for gate tests.
rc, pair_doc, _o, _e = run_dc("prepare-pair", "--campaign-id", "task_a__s1")
valid_pair_sha = pair_doc.get("list_sha256") if isinstance(pair_doc, dict) else None
valid_pair_inv = pair_doc.get("inventory_sha256") if isinstance(pair_doc, dict) else None
valid_pair_count = pair_doc.get("count") if isinstance(pair_doc, dict) else None
receipt_ok = {
    "schema": "paperb_a4_durable_copy_receipt/v1", "status": "verified",
    "campaign_id": "task_a__s1",
    "arms": {"F": {"latest_attempt": 1, "status": "COMPLETE", "attempts": [1]},
             "X": {"latest_attempt": 2, "status": "COMPLETE", "attempts": [1, 2]}},
    "source_root": str(ROOT), "copy_root": str(ROOT),
    "digest_list_path": "durable-copy/pairs/task_a__s1.sha256",
    "digest_list_sha256": valid_pair_sha,
    "file_count": valid_pair_count,
    "inventory_sha256": valid_pair_inv,
    "inventory_count": valid_pair_count,
    "verified_utc": "2026-12-17T00:00:00Z",
}
write_json(ROOT / "durable-copy" / "pairs" / "task_a__s1.json", receipt_ok)
if list_path.is_file():
    # restore full valid final list
    run_dc("build-final-list")

spec = importlib.util.spec_from_file_location("a4_job_p7", STAGE / "a4_job.py")
AJ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AJ)
AJ.ROOT = ROOT
AJ.DURABLE_COPY_DIR = ROOT / "durable-copy"

try:
    info = AJ._verify_copy_records()
    check("a4_job_valid_final_list_accepted", isinstance(info, dict) and info.get("count", 0) > 0, info)
except Exception as exc:
    check("a4_job_valid_final_list_accepted", False, repr(exc))

try:
    ok, reason = AJ._pair_copy_receipt_ok("task_a__s1", verify_files=True)
    check("a4_job_valid_pair_receipt_accepted", ok is True, {"ok": ok, "reason": reason})
except Exception as exc:
    check("a4_job_valid_pair_receipt_accepted", False, repr(exc))

# Planted list without failed attempt / without one ledger / empty with matching receipt at a4_job gate.
for name, entries in bad_cases:
    if name == "empty_list":
        write_bad_list(list_path, [], "task_a__s1")
        try:
            AJ._verify_copy_records()
            check("a4_job_" + name + "_refused", False, "accepted")
        except SystemExit as exc:
            check("a4_job_" + name + "_refused", True, str(exc)[:120])
        except Exception as exc:
            check("a4_job_" + name + "_refused", True, repr(exc))
    else:
        write_bad_list(ROOT / "durable-copy" / "pairs" / "task_a__s1.sha256", entries, "task_a__s1")
        try:
            ok, reason = AJ._pair_copy_receipt_ok("task_a__s1", verify_files=True)
            check("a4_job_" + name + "_refused", ok is False, {"ok": ok, "reason": reason})
        except Exception as exc:
            check("a4_job_" + name + "_refused", True, repr(exc))

# write-receipt refuses a receipt whose inventory digest does not match the source inventory.
write_bad_list(ROOT / "durable-copy" / "pairs" / "task_a__s1.sha256", valid_entries, "task_a__s1")
# restore valid pair list for this check then tamper only the receipt fields
run_dc("prepare-pair", "--campaign-id", "task_a__s1")
bad_receipt = dict(receipt_ok)
bad_receipt["inventory_sha256"] = "0" * 64
rc, doc, out, err = run_dc("write-receipt", "--name", "task_a__s1",
                           input_bytes=(json.dumps(bad_receipt) + "\n").encode())
check("write_receipt_refuses_wrong_inventory_digest",
      rc != 0 and (doc is None or doc.get("ok") is not True),
      {"rc": rc, "doc": doc, "err": err[-200:]})

print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results},
                 indent=1, sort_keys=True))
sys.exit(0 if all(v["ok"] for v in results.values()) else 1)
