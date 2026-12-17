#!/usr/bin/env python3
"""Planted cases for compute/20261217-39 addendum 2:
 - a pair of two COMPLETE arms is finished only when its pair check exists;
 - verified requires the current campaign inventory to equal the receipt inventory,
   so a pair whose own records changed is copied again.
Synthetic root only; no launch, service, campaign or read.
"""
from __future__ import annotations
import hashlib, importlib.util, json, shutil, subprocess, sys
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
STAGE = BASE / "stage"
WORK = BASE / "p7c-work"
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)
ROOT = WORK / "root"
ROOT.mkdir()
PY = sys.executable
DCOPY = STAGE / "scripts" / "durable_copy.py"
CID = "task_a__s1"

def write_bytes(path: Path, raw: bytes) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()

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

starts = [
    {"campaign_id": CID, "task": "task_a", "start_seed": 1,
     "arm_order": ["F", "X"], "audit_seeds": list(range(101, 111))},
    {"campaign_id": "task_b__s2", "task": "task_b", "start_seed": 2,
     "arm_order": ["F", "X"], "audit_seeds": list(range(201, 211))},
]
write_json(ROOT / "roster.json", {"schema": "paperb_a4_seed_roster/v1", "starts": starts})
for arm in ("F", "X"):
    adir = ROOT / "batch-output" / "attempts" / CID / arm / "attempt-01"
    write_json(adir / "intent.json", {"schema": "paperb_a4_attempt_intent/v2",
                                      "campaign_id": CID, "arm": arm, "attempt": 1})
    write_json(adir / "terminal.json", {"schema": "paperb_a4_attempt_terminal/v2",
                                        "campaign_id": CID, "arm": arm, "attempt": 1,
                                        "status": "COMPLETE"})
    cdir = adir / "chunk" / "campaigns" / CID
    write_bytes(cdir / "a4_ledger.jsonl",
                (json.dumps({"seq": 1, "trial": 1, "decision": "kept"}, sort_keys=True) + "\n").encode())
    write_bytes(cdir / "ledger.jsonl",
                (json.dumps({"budget_index": 1, "decision": "kept"}, sort_keys=True) + "\n").encode())
    write_json(ROOT / "batch-output" / "manifests" / f"000-{CID}-{arm}.json",
               {"schema": "r1_d3_campaign_manifest/v1",
                "a4": {"arm": arm, "start": {"campaign_id": CID, "task": "task_a",
                                             "start_seed": 1}}})
for rel, obj in (("start-checks/a.json", {"ok": True}),
                 ("lease-records/b.json", {"ok": True, "state": "open"}),
                 ("service-records/c.json", {"ok": True, "state": "running"}),
                 ("batch-output/batch_result.json", {"status": "COMPLETE"})):
    write_json(ROOT / rel, obj)

# 1. Both terminals exist, pair check does not yet exist.
rc, doc, out, err = run_dc("list-finished")
rows = (doc or {}).get("finished") if isinstance(doc, dict) else None
check("complete_pair_without_pair_check_not_finished",
      rc == 0 and isinstance(rows, list) and not any(r.get("campaign_id") == CID for r in rows),
      {"rc": rc, "doc": doc, "err": (out + err)[-300:]})
rc, prep0, out, err = run_dc("prepare-pair", "--campaign-id", CID)
check("prepare_pair_refused_before_pair_check",
      rc == 2 and isinstance(prep0, dict) and prep0.get("ok") is False,
      {"rc": rc, "doc": prep0, "err": (out + err)[-300:]})

# 2. Pair check appears; pair is finished but not yet verified.
write_json(ROOT / "batch-output" / "pair-checks" / f"{CID}.json",
           {"schema": "paperb_a4_pair_check/v1", "campaign_id": CID, "status": "pass"})
rc, doc, out, err = run_dc("list-finished")
row = next((r for r in (doc or {}).get("finished", []) if r.get("campaign_id") == CID), None) \
    if isinstance(doc, dict) else None
check("pair_finished_after_pair_check_unverified",
      rc == 0 and isinstance(row, dict) and row.get("verified") is False,
      {"rc": rc, "row": row, "err": (out + err)[-300:]})

# 3. Copy pair and write receipt; verified now true.
rc, prep, out, err = run_dc("prepare-pair", "--campaign-id", CID)
okprep = rc == 0 and isinstance(prep, dict) and prep.get("ok") is True
check("prepare_pair_after_pair_check", okprep, {"rc": rc, "doc": prep, "err": (out + err)[-300:]})
pair_rel = prep.get("list") if okprep else f"durable-copy/pairs/{CID}.sha256"
receipt = {
    "schema": "paperb_a4_durable_copy_receipt/v1", "status": "verified",
    "campaign_id": CID,
    "arms": {"F": {"latest_attempt": 1, "status": "COMPLETE", "attempts": [1]},
             "X": {"latest_attempt": 1, "status": "COMPLETE", "attempts": [1]}},
    "source_root": str(ROOT), "copy_root": str(ROOT),
    "digest_list_path": pair_rel,
    "digest_list_sha256": prep.get("list_sha256") if okprep else None,
    "file_count": prep.get("count") if okprep else None,
    "inventory_sha256": prep.get("inventory_sha256") if okprep else None,
    "inventory_count": prep.get("inventory_count") if okprep else None,
    "verified_utc": "2026-12-17T00:00:00Z",
}
rc, wr, out, err = run_dc("write-receipt", "--name", CID,
                          input_bytes=(json.dumps(receipt) + "\n").encode())
check("write_receipt_ok", rc == 0 and isinstance(wr, dict) and wr.get("ok") is True,
      {"rc": rc, "doc": wr, "err": (out + err)[-300:]})
rc, doc, out, err = run_dc("list-finished")
row = next((r for r in (doc or {}).get("finished", []) if r.get("campaign_id") == CID), None) \
    if isinstance(doc, dict) else None
check("pair_verified_with_current_inventory",
      rc == 0 and isinstance(row, dict) and row.get("verified") is True,
      {"rc": rc, "row": row, "err": (out + err)[-300:]})

# 4. Own record changes after the receipt: no longer verified; next poll recopies.
own_ledger = ROOT / "batch-output/attempts" / CID / "X" / "attempt-01" / "chunk" / "campaigns" / CID / "a4_ledger.jsonl"
orig = own_ledger.read_bytes()
own_ledger.write_bytes(orig.replace(b'"seq": 1', b'"seq": 2'))
rc, doc, out, err = run_dc("list-finished")
row = next((r for r in (doc or {}).get("finished", []) if r.get("campaign_id") == CID), None) \
    if isinstance(doc, dict) else None
check("changed_own_record_marks_receipt_unverified",
      rc == 0 and isinstance(row, dict) and row.get("verified") is False,
      {"rc": rc, "row": row, "err": (out + err)[-300:]})

# 5. Next prepare/write (the next poll) copies the changed record; gate passes.
rc, prep2, out, err = run_dc("prepare-pair", "--campaign-id", CID)
okprep2 = rc == 0 and isinstance(prep2, dict) and prep2.get("ok") is True
receipt.update({
    "digest_list_sha256": prep2.get("list_sha256") if okprep2 else None,
    "file_count": prep2.get("count") if okprep2 else None,
    "inventory_sha256": prep2.get("inventory_sha256") if okprep2 else None,
    "inventory_count": prep2.get("inventory_count") if okprep2 else None,
})
rc, wr2, out, err = run_dc("write-receipt", "--name", CID,
                           input_bytes=(json.dumps(receipt) + "\n").encode())
check("repair_copy_after_changed_record",
      okprep2 and rc == 0 and isinstance(wr2, dict) and wr2.get("ok") is True,
      {"prep": prep2, "rc": rc, "wr": wr2, "err": (out + err)[-300:]})

spec = importlib.util.spec_from_file_location("a4_job_p7c", STAGE / "a4_job.py")
AJ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AJ)
AJ.ROOT = ROOT
AJ.DURABLE_COPY_DIR = ROOT / "durable-copy"
AJ.BATCH_OUT = ROOT / "batch-output"
AJ.PINS_FIRST = WORK / "pins-first-pair.json"
fakepkg = WORK / "fakepkg"
(fakepkg / "r1" / "c3").mkdir(parents=True, exist_ok=True)
(fakepkg / "r1" / "__init__.py").write_text("")
(fakepkg / "r1" / "c3" / "__init__.py").write_text("")
(fakepkg / "r1" / "c3" / "a4_pilot_batch.py").write_text(
    "def load_pins(path):\n"
    "    return ({'first_pair_campaign_ids': ['task_a__s1:F', 'task_a__s1:X']}, None, None)\n")
sys.path.insert(0, str(fakepkg))
try:
    AJ._require_first_pair_copy_verified()
    gate_ok, detail = True, None
except BaseException as exc:
    gate_ok, detail = False, repr(exc)
check("continuation_gate_passes_after_second_poll", gate_ok, {"detail": detail})

print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results},
                 indent=1, sort_keys=True))
sys.exit(0 if all(v["ok"] for v in results.values()) else 1)
