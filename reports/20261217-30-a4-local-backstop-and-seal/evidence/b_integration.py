#!/usr/bin/env python3
import contextlib, copy, hashlib, importlib.util, io, json, os, shutil, subprocess, sys, time
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
REPO = BASE / "repo"
STAGE = BASE / "stage"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(STAGE / "scripts"))
os.environ.setdefault("AR_HARNESS_ROOT", "/tmp/pbc30-test/harness")
spec = importlib.util.spec_from_file_location("a4_job_under_test", STAGE / "a4_job.py")
AJ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AJ)
from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_seed_roster as RS
from r1.c3.d3.snapshots import config_sha256

WORK = BASE / "b-int-work"
if WORK.exists(): shutil.rmtree(WORK)
WORK.mkdir()
root = WORK / "root"; root.mkdir()
for d in ("audit", "start-checks", "service-records", "lease-records"):
    (root / d).mkdir(parents=True)
shutil.copy2(STAGE / "a4_start_check.py", root / "a4_start_check.py")
AJ.ROOT = root; AJ.SRC = root / "src"; AJ.BATCH_OUT = root / "batch-output"; AJ.AUDIT_ROOT = root / "audit"; AJ.START_CHECKS = root / "start-checks"

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    path.write_bytes(raw); return raw
def canon(obj): return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

# constants into root/src
const_rel = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
const_path = root / "src" / const_rel
const_path.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(REPO / const_rel, const_path)
const_sha = sha_bytes(const_path.read_bytes())
constants = json.loads(const_path.read_text())
pins_path = root / "pins.json"; write_json(pins_path, {"d3": {"constants": {"sha256": const_sha}}})

# roster (full valid roster; only two starts get plan/audit rows)
roster = RS.build_roster(start_base=13_000_001, audit_base=13_200_001,
                         confirmation_block=(13_100_001, 13_100_427), seed=20261222)
RS.check_roster(roster)
roster_path = root / "roster.json"; write_json(roster_path, roster)
starts = roster["starts"][:2]
sigma = AR.sigma_from_constants(constants, sorted({s["task"] for s in starts}))

plan_rows = []
campaign_meta = {}
starts_records = []
campaign_records = []
for st in starts:
    task = st["task"]; seed = st["start_seed"]; cid = st["campaign_id"]
    seeds = [int(x) for x in st["audit_seeds"]]
    start_cfg = {"train.py": f"X = {seed}\n"}
    start_sha = config_sha256(start_cfg)
    start_metrics = {s: 1.0 + (s % 97) / 1000.0 for s in seeds}
    starts_records.append({
        "node": task, "start_seed": seed, "config_sha256": start_sha,
        "audit_seeds": seeds, "status": "COMPLETE",
        "runs": [{"seed": s, "metric": start_metrics[s],
                  "run_sha256": sha_bytes(f"start-{cid}-{s}".encode()), "cached": False}
                 for s in seeds],
    })
    for arm in st["arm_order"]:
        final_cfg = {"train.py": f"X = {seed}-{arm}\n"}
        final_sha = config_sha256(final_cfg)
        cdir = root / "batch-output/attempts" / cid / arm / "attempt-01/chunk/campaigns" / cid
        cdir.mkdir(parents=True, exist_ok=True)
        ledger_rows = [
            {"budget_index": 1, "campaign_id": cid, "arm": arm, "decision": "kept",
             "worker_mode": "langgraph_manager", "extra": {}},
            {"budget_index": 2, "campaign_id": cid, "arm": arm, "decision": "discarded",
             "worker_mode": "langgraph_manager", "extra": {}},
        ]
        (cdir / "ledger.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in ledger_rows))
        (cdir / "keeps").mkdir()
        write_json(cdir / "keeps/keep-1.json",
                   {"keep_run": 1, "config_sha256": final_sha, "files": final_cfg})
        plan_rows.append({
            "campaign_id": cid, "arm": arm, "node": task, "start_seed": seed,
            "audit_seeds": seeds, "campaign_dir": str(cdir),
            "start_files_sha256": start_sha,
            "configs": [
                {"role": "start", "config_sha256": start_sha, "config": start_cfg},
                {"role": "final", "config_sha256": final_sha, "config": final_cfg},
            ],
        })
        final_metrics = {s: start_metrics[s] + 0.01 + (0 if arm == "F" else 0.002)
                         for s in seeds}
        runs = []
        for s in seeds:
            fin = final_metrics[s]; stm = start_metrics[s]
            runs.append({
                "seed": s,
                "final": {"metric": fin, "run_sha256": sha_bytes(f"fin-{cid}-{arm}-{s}".encode()), "cached": False},
                "start": {"metric": stm, "run_sha256": sha_bytes(f"start-{cid}-{s}".encode()), "cached": False},
                "delta": fin - stm,
            })
        y_raw = sum(r["delta"] for r in runs) / len(runs)
        y = y_raw / float(sigma[task])
        campaign_records.append({
            "campaign_id": cid, "arm": arm, "node": task, "start_seed": seed,
            "audit_seeds": seeds, "status": "COMPLETE", "error": None,
            "start_config_sha256": start_sha, "final_config_sha256": final_sha,
            "sigma_node": float(sigma[task]), "k": AR.K,
            "y_raw": float(y_raw), "Y": float(y),
            "runs": runs,
        })
        campaign_meta[(cid, arm)] = (start_sha, final_sha, start_cfg, final_cfg)
plan_doc = {"schema": AP.SCHEMA, "k": AP.K, "campaign_count": len(plan_rows),
            "campaigns": plan_rows}
plan_dir = root / "audit/test-summary"; plan_dir.mkdir(parents=True)
plan_path = plan_dir / "audit-plan.json"
plan_raw = (json.dumps(plan_doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
plan_path.write_bytes(plan_raw); plan_sha = sha_bytes(plan_raw)
out_dir = plan_dir / "out"; out_dir.mkdir()
audits_doc = {
    "schema": AR.SCHEMA, "status": "COMPLETE", "plan_sha256": plan_sha,
    "plan_canonical_sha256": sha_bytes(canon(plan_doc)),
    "harness": None, "bindings": {},
    "audit_cpu": {"used_child_cpu_seconds": 0.0, "limit_hours": 4.3, "stop": False},
    "audit_fits": {"used": 8, "limit": 2240, "planned": 8, "stop": False,
                   "whole_audit_repeat_used": False},
    "k": AR.K, "sigma": sigma, "starts": starts_records,
    "campaigns": campaign_records, "failures": [],
}
audits_path = out_dir / "audit_records.json"
audits_raw = write_json(audits_path, audits_doc); audits_sha = sha_bytes(audits_raw)
sums_path = out_dir / "SHA256SUMS"
sums_path.write_text(f"{audits_sha}  audit_records.json\n")

# git publication fixture: root/src with origin bare and coord/coordinator
bare = WORK / "origin.git"; subprocess.run(["git", "init", "--bare", "-q", str(bare)], check=True)
src = root / "src"
# src already has docs file; initialise git around it
subprocess.run(["git", "-C", str(src), "init", "-q"], check=True)
subprocess.run(["git", "-C", str(src), "config", "user.email", "test@example.com"], check=True)
subprocess.run(["git", "-C", str(src), "config", "user.name", "test"], check=True)
subprocess.run(["git", "-C", str(src), "add", const_rel], check=True)
subprocess.run(["git", "-C", str(src), "commit", "-q", "-m", "init fixture"], check=True)
subprocess.run(["git", "-C", str(src), "remote", "add", "origin", str(bare)], check=True)
subprocess.run(["git", "-C", str(src), "push", "-q", "origin", "HEAD:refs/heads/coord/coordinator"], check=True)
seal_rel = "reports/20261217-30-test/audit-seal.json"

def publish_seal(seal_doc, name_tag):
    raw = write_json(src / seal_rel, seal_doc)
    subprocess.run(["git", "-C", str(src), "add", seal_rel], check=True)
    subprocess.run(["git", "-C", str(src), "commit", "-q", "-m", f"publish seal {name_tag}"], check=True)
    commit = subprocess.check_output(["git", "-C", str(src), "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(["git", "-C", str(src), "push", "-q", "origin", "HEAD:refs/heads/coord/coordinator"], check=True)
    return commit

seal = {
    "schema": AJ.AUDIT_SEAL_SCHEMA, "job_id": "test-summary",
    "audit_records_path": "out/audit_records.json", "audit_records_sha256": audits_sha,
    "audit_sums_path": "out/SHA256SUMS", "audit_sums_sha256": sha_bytes(sums_path.read_bytes()),
    "audit_plan_path": "audit-plan.json", "audit_plan_sha256": plan_sha,
    "audit_plan_canonical_sha256": sha_bytes(canon(plan_doc)),
    "forecast_digests_sha256": "1" * 64,
    "constants_sha256": const_sha,
}
seal_commit = publish_seal(seal, "1")
seal_spec = f"{seal_commit}:{seal_rel}"

def call_summary(tag, *, audits=audits_path, audit_sums=sums_path, plan=plan_path,
                 plan_sha_v=plan_sha, const=const_path, const_sha_v=const_sha,
                 pins=pins_path, seal_commit_v=seal_spec):
    out = root / f"summary-{tag}.json"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = AJ.cmd_summary("test-summary", audits, plan, plan_sha_v, out,
                            seal_commit_v, audit_sums=audit_sums,
                            roster=roster_path, constants=const,
                            constants_sha256=const_sha_v, pins=pins)
    return rc, out, buf.getvalue()

results = {}
def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""))

# a untouched audit accepted
rc, out, txt = call_summary("untouched")
summary_doc = json.loads(out.read_text()) if out.is_file() else None
check("untouched_accepted",
      rc == 0 and out.is_file() and summary_doc is not None
      and summary_doc.get("schema") == "paperb_a4_blinded_variance/v2",
      {"rc": rc, "out_exists": out.is_file(), "stdout_tail": txt[-300:]})

# b changed metric, delta and Y coherently with new SHA256SUMS
aud_t = copy.deepcopy(audits_doc)
for rec in aud_t["campaigns"]:
    rec["Y"] = float(rec["Y"]) + 0.5
    rec["y_raw"] = float(rec["y_raw"]) + 0.005
    for r in rec["runs"]:
        r["final"]["metric"] = float(r["final"]["metric"]) + 0.05
        r["delta"] = float(r["delta"]) + 0.05
tamper_dir = out_dir / "tamper-metric"; tamper_dir.mkdir()
tamper_path = tamper_dir / "audit_records.json"
tamper_raw = write_json(tamper_path, aud_t); tamper_sha = sha_bytes(tamper_raw)
tamper_sums = tamper_dir / "SHA256SUMS"
tamper_sums.write_text(f"{tamper_sha}  audit_records.json\n")
rc, out, txt = call_summary("metric", audits=tamper_path, audit_sums=tamper_sums)
check("changed_metric_delta_Y_new_sums_refused",
      rc != 0 and not out.exists() and "audit_seal_refused" in txt,
      {"rc": rc, "out": out.exists(), "stdout": txt[-200:]})

# c substituted plan with own correct digest and one wrong final configuration (old seal)
plan_t = copy.deepcopy(plan_doc)
wrong_cfg = {"train.py": "X = substituted\n"}
plan_t["campaigns"][0]["configs"][1]["config"] = wrong_cfg
plan_t["campaigns"][0]["configs"][1]["config_sha256"] = config_sha256(wrong_cfg)
plan_t_path = plan_dir / "audit-plan-tampered.json"
plan_t_raw = write_json(plan_t_path, plan_t); plan_t_sha = sha_bytes(plan_t_raw)
rc, out, txt = call_summary("plan", plan=plan_t_path, plan_sha_v=plan_t_sha)
check("substituted_plan_own_digest_refused",
      rc != 0 and not out.exists() and "audit_seal_refused" in txt,
      {"rc": rc, "out": out.exists(), "stdout": txt[-200:]})

# c2 matching new seal/audit/sums for substituted plan: rebuild check refuses
aud_t2 = copy.deepcopy(audits_doc)
aud_t2["plan_sha256"] = plan_t_sha
aud_t2["plan_canonical_sha256"] = sha_bytes(canon(plan_t))
for rec in aud_t2["campaigns"]:
    if rec["campaign_id"] == plan_t["campaigns"][0]["campaign_id"] and rec["arm"] == plan_t["campaigns"][0]["arm"]:
        rec["final_config_sha256"] = plan_t["campaigns"][0]["configs"][1]["config_sha256"]
t2_dir = out_dir / "tamper-plan2"; t2_dir.mkdir()
t2_audits = t2_dir / "audit_records.json"; t2_raw = write_json(t2_audits, aud_t2); t2_sha = sha_bytes(t2_raw)
t2_sums = t2_dir / "SHA256SUMS"; t2_sums.write_text(f"{t2_sha}  audit_records.json\n")
seal2 = dict(seal)
seal2.update({"audit_records_sha256": t2_sha,
              "audit_sums_sha256": sha_bytes(t2_sums.read_bytes()),
              "audit_plan_sha256": plan_t_sha,
              "audit_plan_canonical_sha256": sha_bytes(canon(plan_t))})
seal2_commit = publish_seal(seal2, "2")
# copy substituted plan into path matching seal? seal only carries digests; pass tampered plan path
rc, out, txt = call_summary("plan2", audits=t2_audits, audit_sums=t2_sums,
                            plan=plan_t_path, plan_sha_v=plan_t_sha,
                            seal_commit_v=f"{seal2_commit}:{seal_rel}")
check("substituted_plan_rebuild_refused",
      rc != 0 and not out.exists() and "audit_seal_refused" in txt,
      {"rc": rc, "out": out.exists(), "stdout": txt[-200:]})

# d constants replaced
const_t = root / "src" / "constants-tampered.json"
const_t.write_text(json.dumps({"nodes": {"digits_mlp": {"noise": {"sigma_node": 123.0}}}},
                              indent=1, sort_keys=True) + "\n")
const_t_sha = sha_bytes(const_t.read_bytes())
pins_t = root / "pins-tampered.json"; write_json(pins_t, {"d3": {"constants": {"sha256": const_t_sha}}})
rc, out, txt = call_summary("constants", const=const_t, const_sha_v=const_t_sha, pins=pins_t)
check("constants_replaced_refused",
      rc != 0 and not out.exists() and "audit_seal_refused" in txt,
      {"rc": rc, "out": out.exists(), "stdout": txt[-200:]})

# e local-only commit
local_only = subprocess.check_output(
    ["git", "-C", str(src), "-c", "user.email=test@example.com", "-c", "user.name=test",
     "commit-tree", f"{seal_commit}^{{tree}}", "-p", seal_commit, "-m", "local only"],
    text=True, input="local only\n").strip()
rc, out, txt = call_summary("local", seal_commit_v=f"{local_only}:{seal_rel}")
check("local_only_commit_refused",
      rc != 0 and not out.exists() and "audit_seal_refused" in txt,
      {"rc": rc, "out": out.exists(), "stdout": txt[-200:], "local_commit": local_only})

print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results},
                 indent=1, sort_keys=True))
sys.exit(0 if all(v["ok"] for v in results.values()) else 1)
