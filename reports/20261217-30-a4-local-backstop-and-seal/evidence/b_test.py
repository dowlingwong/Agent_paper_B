#!/usr/bin/env python3
import hashlib, importlib.util, json, os, sys, tempfile
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
REPO = BASE / "repo"
STAGE = BASE / "stage"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(STAGE / "scripts"))
spec = importlib.util.spec_from_file_location("a4_job_under_test", STAGE / "a4_job.py")
AJ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AJ)
from r1.c3.d3.snapshots import config_sha256

work = BASE / "b-work"
if work.exists():
    import shutil; shutil.rmtree(work)
work.mkdir()
root = work / "root"
root.mkdir()
AJ.ROOT = root
AJ.SRC = root / "src"
AJ.BATCH_OUT = root / "batch-output"
AJ.AUDIT_ROOT = root / "audit"
AJ.START_CHECKS = root / "start-checks"

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    path.write_bytes(raw); return raw
def strict_bytes(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

start_cfg = {"train.py": "X = 1\n"}
final_cfg = {"train.py": "X = 2\n"}
start_sha = config_sha256(start_cfg)
final_sha = config_sha256(final_cfg)
cdir = root / "batch-output/attempts/c1/F/attempt-01/chunk/campaigns/c1"
cdir.mkdir(parents=True)
ledger_rows = [
    {"budget_index": 1, "campaign_id": "c1", "decision": "kept", "worker_mode": "langgraph_manager", "extra": {}},
    {"budget_index": 2, "campaign_id": "c1", "decision": "discarded", "worker_mode": "langgraph_manager", "extra": {}},
]
(cdir / "ledger.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in ledger_rows))
(cdir / "keeps").mkdir()
write_json(cdir / "keeps/keep-1.json", {"keep_run": 1, "config_sha256": final_sha, "files": final_cfg})
plan_doc = {"schema": "paperb_a4_audit_plan/v1", "k": 10, "campaign_count": 1,
            "campaigns": [{"campaign_id": "c1", "arm": "F", "node": "digits_mlp", "start_seed": 1,
                           "audit_seeds": list(range(1, 11)), "campaign_dir": str(cdir),
                           "configs": [{"role": "start", "config_sha256": start_sha, "config": start_cfg},
                                       {"role": "final", "config_sha256": final_sha, "config": final_cfg}]}]}
plan_path = work / "plan.json"; plan_raw = write_json(plan_path, plan_doc); plan_sha = sha_bytes(plan_raw)
canon_plan = sha_bytes(strict_bytes(plan_doc))
audits_doc = {"schema": "paperb_a4_audit_run/v1", "status": "COMPLETE", "plan_sha256": plan_sha,
              "plan_canonical_sha256": canon_plan, "campaigns": [
                  {"campaign_id": "c1", "arm": "F", "final_config_sha256": final_sha,
                   "start_config_sha256": start_sha, "Y": 1.0, "y_raw": 0.01}]}
audits_path = work / "audit_records.json"; audits_raw = write_json(audits_path, audits_doc); audits_sha = sha_bytes(audits_raw)
sums_path = work / "SHA256SUMS"; sums_path.write_text(f"{audits_sha}  audit_records.json\n"); sums_sha = sha_bytes(sums_path.read_bytes())
const_path = work / "constants.json"; const_raw = write_json(const_path, {"nodes": {}}); const_sha = sha_bytes(const_raw)
pins_path = work / "pins.json"; write_json(pins_path, {"d3": {"constants": {"sha256": const_sha}}})
seal = {"schema": AJ.AUDIT_SEAL_SCHEMA, "audit_records_sha256": audits_sha,
        "audit_sums_sha256": sums_sha, "audit_plan_sha256": plan_sha,
        "audit_plan_canonical_sha256": canon_plan, "constants_sha256": const_sha,
        "forecast_digests_sha256": "1" * 64}

def validate(seal_obj, audits=audits_path, sums=sums_path, plan=plan_path, plan_sha_v=plan_sha,
             const=const_path, const_sha_v=const_sha, pins=pins_path):
    AJ._validate_audit_seal_inputs(seal=seal_obj, audits=audits, audit_sums=sums, plan=plan,
        plan_sha256=plan_sha_v, constants=const, constants_sha256=const_sha_v, pins=pins)

def expect_refused(name, fn):
    try:
        fn()
    except AJ.AuditSealError as exc:
        print("PASS", name, str(exc)[:80]); return True
    print("FAIL", name, "accepted"); return False

ok = True
try:
    validate(seal); print("PASS untouched accepted")
except Exception as exc:
    ok = False; print("FAIL untouched", exc)

# 1 changed final metric/delta/Y coherently with new SHA256SUMS (old seal)
aud2 = json.loads(audits_raw)
aud2["campaigns"][0]["Y"] = 1.5; aud2["campaigns"][0]["y_raw"] = 0.015
path2 = work / "audit_records2.json"; raw2 = write_json(path2, aud2); sha2 = sha_bytes(raw2)
sums2 = work / "SHA256SUMS2"; sums2.write_text(f"{sha2}  audit_records2.json\n")
ok &= expect_refused("metric_delta_Y_changed_new_sums", lambda: validate(seal, audits=path2, sums=sums2))

# 2 substituted plan with own correct digest but wrong final configuration (old seal)
plan2 = json.loads(plan_raw)
wrong_cfg = {"train.py": "X = 3\n"}
plan2["campaigns"][0]["configs"][1]["config"] = wrong_cfg
plan2["campaigns"][0]["configs"][1]["config_sha256"] = config_sha256(wrong_cfg)
plan2_path = work / "plan2.json"; plan2_raw = write_json(plan2_path, plan2); plan2_sha = sha_bytes(plan2_raw)
ok &= expect_refused("plan_wrong_final_with_own_digest", lambda: validate(seal, plan=plan2_path, plan_sha_v=plan2_sha))

# 2b same but a matching seal/audit/sums for the substituted plan: rebuild must refuse
aud2b = json.loads(audits_raw); aud2b["plan_sha256"] = plan2_sha
aud2b["plan_canonical_sha256"] = sha_bytes(strict_bytes(plan2))
aud2b_path = work / "audit_records2b.json"; aud2b_raw = write_json(aud2b_path, aud2b); aud2b_sha = sha_bytes(aud2b_raw)
sums2b = work / "SHA256SUMS2b"; sums2b.write_text(f"{aud2b_sha}  audit_records2b.json\n")
seal2b = dict(seal); seal2b.update({"audit_records_sha256": aud2b_sha,
    "audit_sums_sha256": sha_bytes(sums2b.read_bytes()), "audit_plan_sha256": plan2_sha,
    "audit_plan_canonical_sha256": sha_bytes(strict_bytes(plan2))})
ok &= expect_refused("substituted_plan_rebuild_refused", lambda: validate(seal2b, audits=aud2b_path, sums=sums2b, plan=plan2_path, plan_sha_v=plan2_sha))

# 3 constants replaced
const2 = work / "constants2.json"; const2_raw = write_json(const2, {"nodes": {"digits_mlp": {"noise": {"sigma_node": 99.0}}}}); const2_sha = sha_bytes(const2_raw)
pins2 = work / "pins2.json"; write_json(pins2, {"d3": {"constants": {"sha256": const2_sha}}})
ok &= expect_refused("constants_replaced", lambda: validate(seal, const=const2, const_sha_v=const2_sha, pins=pins2))

print("B_UNIT", "OK" if ok else "FAILED")
sys.exit(0 if ok else 1)
