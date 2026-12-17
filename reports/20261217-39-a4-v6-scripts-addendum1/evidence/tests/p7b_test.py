#!/usr/bin/env python3
"""Planted cases for compute/20261217-39 addendum 1 point 1 (pair/shared copy lists).

Synthetic root only.  Runs the stage's durable_copy.py CLI and a4_job.py gates.
Against the old scripts the pair list contains changing shared records, so a lease
rewrite, a service stop record or a second pair check breaks the verified first-pair
gate; no separate shared list exists.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
STAGE = BASE / "stage"
WORK = BASE / "p7b-work"
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)
ROOT = WORK / "root"
ROOT.mkdir()

PY = sys.executable
DCOPY = STAGE / "scripts" / "durable_copy.py"
SHARED_LIST = "durable-copy/shared.sha256"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def write_bytes(path: Path, raw: bytes) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return sha(raw)


def write_json(path: Path, obj) -> str:
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    return write_bytes(path, raw)


def run_dc(mode: str, *args, input_bytes: bytes | None = None, timeout: int = 120):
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


def read_entries(rel_list: str):
    path = ROOT / rel_list
    if not path.is_file():
        return None
    out = []
    for line in path.read_text().splitlines():
        if line.strip():
            digest, rel = line.split("  ", 1)
            out.append((digest, rel))
    return out


# Fixture: one finished pair task_a__s1 (with a failed X attempt plus retry) and one
# unfinished start whose pair check does not exist yet, plus shared runtime records.
starts = [
    {"campaign_id": "task_a__s1", "task": "task_a", "start_seed": 1,
     "arm_order": ["F", "X"], "audit_seeds": list(range(101, 111))},
    {"campaign_id": "task_b__s2", "task": "task_b", "start_seed": 2,
     "arm_order": ["F", "X"], "audit_seeds": list(range(201, 211))},
]
write_json(ROOT / "roster.json", {"schema": "paperb_a4_seed_roster/v1", "starts": starts})

for st in starts[:1]:
    cid = st["campaign_id"]
    for arm in ("F", "X"):
        n_attempts = 2 if arm == "X" else 1
        for n in range(1, n_attempts + 1):
            adir = ROOT / "batch-output" / "attempts" / cid / arm / f"attempt-{n:02d}"
            write_json(adir / "intent.json", {"schema": "paperb_a4_attempt_intent/v2",
                                              "campaign_id": cid, "arm": arm, "attempt": n})
            status = "INFRASTRUCTURE_STOP" if (arm == "X" and n == 1) else "COMPLETE"
            extra = {"retry_allowed": True, "stop_class": "service_lost"} if status != "COMPLETE" else {}
            write_json(adir / "terminal.json", {"schema": "paperb_a4_attempt_terminal/v2",
                                                "campaign_id": cid, "arm": arm, "attempt": n,
                                                "status": status, **extra})
            cdir = adir / "chunk" / "campaigns" / cid
            write_bytes(cdir / "a4_ledger.jsonl",
                        (json.dumps({"seq": n, "trial": 1, "decision": "kept"}, sort_keys=True) + "\n").encode())
            write_bytes(cdir / "ledger.jsonl",
                        (json.dumps({"budget_index": 1, "decision": "kept"}, sort_keys=True) + "\n").encode())
        write_json(ROOT / "batch-output" / "manifests" / f"000-{cid}-{arm}.json",
                   {"schema": "r1_d3_campaign_manifest/v1",
                    "a4": {"arm": arm, "start": {"campaign_id": cid, "task": st["task"],
                                                 "start_seed": st["start_seed"]}}})
    write_json(ROOT / "batch-output" / "pair-checks" / f"{cid}.json",
               {"schema": "paperb_a4_pair_check/v1", "campaign_id": cid, "status": "pass"})

for rel, obj in (("start-checks/a.json", {"ok": True}),
                 ("lease-records/b.json", {"ok": True, "state": "open"}),
                 ("service-records/c.json", {"ok": True, "state": "running"}),
                 ("batch-output/batch_result.json", {"status": "COMPLETE"})):
    write_json(ROOT / rel, obj)

# --- prepare first pair and inspect the two lists
rc, prep, out, err = run_dc("prepare-pair", "--campaign-id", "task_a__s1")
check("prepare_pair_ok", rc == 0 and isinstance(prep, dict) and prep.get("ok") is True,
      {"rc": rc, "doc": prep, "err": (out + err)[-300:]})
pair_rel = prep.get("list") if isinstance(prep, dict) else "durable-copy/pairs/task_a__s1.sha256"
pair_entries = read_entries(pair_rel) or []
pair_rels = [rel for _h, rel in pair_entries]
check("pair_list_excludes_shared_records",
      bool(pair_rels) and not any(rel.startswith(("start-checks/", "lease-records/", "service-records/"))
                                  for rel in pair_rels),
      {"pair_rels": pair_rels})
check("pair_list_excludes_other_campaign",
      not any("task_b__s2" in rel for rel in pair_rels), {"pair_rels": pair_rels})
shared_entries = read_entries(SHARED_LIST)
check("shared_list_exists_with_runtime_records",
      shared_entries is not None
      and any(rel == "start-checks/a.json" for _h, rel in shared_entries)
      and any(rel == "lease-records/b.json" for _h, rel in shared_entries)
      and any(rel == "service-records/c.json" for _h, rel in shared_entries),
      {"exists": shared_entries is not None, "entries": [r for _h, r in (shared_entries or [])]})

# Write a verified receipt from the prepared pair list.
receipt = {
    "schema": "paperb_a4_durable_copy_receipt/v1", "status": "verified",
    "campaign_id": "task_a__s1",
    "arms": {"F": {"latest_attempt": 1, "status": "COMPLETE", "attempts": [1]},
             "X": {"latest_attempt": 2, "status": "COMPLETE", "attempts": [1, 2]}},
    "source_root": str(ROOT), "copy_root": str(ROOT),
    "digest_list_path": pair_rel,
    "digest_list_sha256": prep.get("list_sha256") if isinstance(prep, dict) else None,
    "file_count": prep.get("count") if isinstance(prep, dict) else None,
    "inventory_sha256": prep.get("inventory_sha256") if isinstance(prep, dict) else None,
    "inventory_count": prep.get("inventory_count") if isinstance(prep, dict) else None,
    "verified_utc": "2026-12-17T00:00:00Z",
}
rc, wr, out, err = run_dc("write-receipt", "--name", "task_a__s1",
                          input_bytes=(json.dumps(receipt) + "\n").encode())
check("write_receipt_ok", rc == 0 and isinstance(wr, dict) and wr.get("ok") is True,
      {"rc": rc, "doc": wr, "err": (out + err)[-300:]})

# Import a4_job from the stage and point it at the synthetic root.
spec = importlib.util.spec_from_file_location("a4_job_p7b", STAGE / "a4_job.py")
AJ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AJ)
AJ.ROOT = ROOT
AJ.DURABLE_COPY_DIR = ROOT / "durable-copy"
AJ.BATCH_OUT = ROOT / "batch-output"
AJ.PINS_FIRST = WORK / "pins-first-pair.json"

# Fake PB module for the continuation gate only.
fakepkg = WORK / "fakepkg"
(fakepkg / "r1" / "c3").mkdir(parents=True, exist_ok=True)
(fakepkg / "r1" / "__init__.py").write_text("")
(fakepkg / "r1" / "c3" / "__init__.py").write_text("")
(fakepkg / "r1" / "c3" / "a4_pilot_batch.py").write_text(
    "def load_pins(path):\n"
    "    return ({'first_pair_campaign_ids': ['task_a__s1:F', 'task_a__s1:X']}, None, None)\n")
sys.path.insert(0, str(fakepkg))

# --- shared records change after prepare-pair: continuation gate must still pass
write_json(ROOT / "lease-records/b.json", {"ok": True, "state": "closed"})
write_json(ROOT / "service-records/stop.json", {"ok": True, "state": "stopped"})
write_json(ROOT / "batch-output/pair-checks/task_b__s2.json",
           {"schema": "paperb_a4_pair_check/v1", "campaign_id": "task_b__s2", "status": "pass"})

rc, doc, out, err = run_dc("verify-list", "--list", pair_rel)
check("pair_verify_passes_after_shared_changes_between_prepare_and_verify",
      rc == 0 and isinstance(doc, dict) and doc.get("ok") is True,
      {"rc": rc, "doc": doc, "err": (out + err)[-300:]})
try:
    ok, reason = AJ._pair_copy_receipt_ok("task_a__s1", verify_files=True)
except Exception as exc:
    ok, reason = False, repr(exc)
check("a4_job_pair_gate_passes_after_shared_changes", ok is True, {"ok": ok, "reason": reason})
try:
    AJ._require_first_pair_copy_verified()
    cont_ok, cont_detail = True, None
except BaseException as exc:
    cont_ok, cont_detail = False, repr(exc)
check("continuation_gate_passes_after_shared_changes", cont_ok, {"detail": cont_detail})

# --- shared list is renewed at each copy (second prepare-pair sees new records)
rc, prep2, out, err = run_dc("prepare-pair", "--campaign-id", "task_a__s1")
shared2 = read_entries(SHARED_LIST)
shared2_rels = [rel for _h, rel in (shared2 or [])]
check("shared_list_renewed_with_new_records",
      rc == 0 and isinstance(prep2, dict) and prep2.get("ok") is True
      and any(rel == "service-records/stop.json" for rel in shared2_rels)
      and any(rel == "batch-output/pair-checks/task_b__s2.json" for rel in shared2_rels),
      {"rc": rc, "shared_rels": shared2_rels, "doc": prep2})
rc, doc, out, err = run_dc("verify-list", "--list", SHARED_LIST)
check("renewed_shared_list_verifies",
      rc == 0 and isinstance(doc, dict) and doc.get("ok") is True,
      {"rc": rc, "doc": doc, "err": (out + err)[-300:]})
try:
    ok, reason = AJ._pair_copy_receipt_ok("task_a__s1", verify_files=True)
except Exception as exc:
    ok, reason = False, repr(exc)
check("pair_gate_still_passes_after_shared_renewal", ok is True, {"ok": ok, "reason": reason})

# --- own attempt, ledger or pair check missing/changed is still refused
own_ledger = ROOT / "batch-output/attempts/task_a__s1/X/attempt-01/chunk/campaigns/task_a__s1/a4_ledger.jsonl"
orig_ledger = own_ledger.read_bytes()
own_pair_check = ROOT / "batch-output/pair-checks/task_a__s1.json"
orig_pair_check = own_pair_check.read_bytes()


def pair_refused(label: str):
    rc2, doc2, out2, err2 = run_dc("verify-list", "--list", pair_rel)
    dc_refused = rc2 != 0 and (isinstance(doc2, dict) and doc2.get("ok") is False)
    try:
        ok2, reason2 = AJ._pair_copy_receipt_ok("task_a__s1", verify_files=True)
    except Exception as exc:
        ok2, reason2 = False, repr(exc)
    check(label, dc_refused and ok2 is False, {"rc": rc2, "doc": doc2, "ok": ok2, "reason": reason2})


own_ledger.write_bytes(orig_ledger.replace(b"kept", b"changed"))
pair_refused("own_ledger_changed_refused")
own_ledger.write_bytes(orig_ledger)
own_pair_check.write_bytes(orig_pair_check.replace(b"pass", b"FAIL"))
pair_refused("own_pair_check_changed_refused")
own_pair_check.write_bytes(orig_pair_check)
# missing own file (temporarily move it)
own_ledger.rename(own_ledger.with_name("a4_ledger.jsonl.moved"))
pair_refused("own_attempt_file_missing_refused")
own_ledger.with_name("a4_ledger.jsonl.moved").rename(own_ledger)
try:
    ok, reason = AJ._pair_copy_receipt_ok("task_a__s1", verify_files=True)
except Exception as exc:
    ok, reason = False, repr(exc)
check("pair_gate_passes_after_temporary_tamper_restored", ok is True, {"ok": ok, "reason": reason})

# --- final list holds everything (all attempts, failed attempts, shared records)
rc, fin, out, err = run_dc("build-final-list")
final_entries = read_entries("durable-copy/records.sha256") or []
final_rels = [rel for _h, rel in final_entries]
check("final_list_holds_everything",
      rc == 0 and isinstance(fin, dict) and fin.get("ok") is True
      and any("task_a__s1/X/attempt-01/" in rel for rel in final_rels)
      and any(rel == "start-checks/a.json" for rel in final_rels)
      and any(rel == "lease-records/b.json" for rel in final_rels)
      and any(rel == "service-records/stop.json" for rel in final_rels)
      and any(rel == "batch-output/pair-checks/task_b__s2.json" for rel in final_rels),
      {"rc": rc, "doc": fin, "err": (out + err)[-300:], "n": len(final_rels)})
rc, doc, out, err = run_dc("verify-list", "--list", "durable-copy/records.sha256")
check("final_list_verifies",
      rc == 0 and isinstance(doc, dict) and doc.get("ok") is True,
      {"rc": rc, "doc": doc, "err": (out + err)[-300:]})

print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results},
                 indent=1, sort_keys=True))
sys.exit(0 if all(v["ok"] for v in results.values()) else 1)
