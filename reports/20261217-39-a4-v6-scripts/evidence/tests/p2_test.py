#!/usr/bin/env python3
"""Planted cases for compute/20261217-39 point 2 (audit identity / sealed summary).

Synthetic root, attempts, manifests, snapshots, forecast-digests and seal in a
local git fixture.  Against the old scripts: a mismatched forecast publication,
an exchanged F/X arm directory with consistent digests, a coherently replaced
start configuration for an arm that kept nothing, and a subset plan are accepted
(or the summary has no published-forecast argument at all).
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import importlib.util
import inspect
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
REPO = BASE / "repo"
STAGE = BASE / "stage"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(STAGE / "scripts"))
os.environ.setdefault("AR_HARNESS_ROOT", "/ceph/dwong/pbc-20261216-16-a4/harness")
spec = importlib.util.spec_from_file_location("a4_job_p2", STAGE / "a4_job.py")
AJ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AJ)
from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_seed_roster as RS
from r1.c3.d3.snapshots import config_sha256

WORK = BASE / "p2-work"
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir()
root = WORK / "root"
root.mkdir()
for d in ("audit", "start-checks", "service-records", "lease-records"):
    (root / d).mkdir(parents=True)
shutil.copy2(STAGE / "a4_start_check.py", root / "a4_start_check.py")
AJ.ROOT = root
AJ.SRC = root / "src"
AJ.BATCH_OUT = root / "batch-output"
AJ.AUDIT_ROOT = root / "audit"
AJ.START_CHECKS = root / "start-checks"


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def write_json(path: Path, obj) -> bytes:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    path.write_bytes(raw)
    return raw


def canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


# constants into root/src
const_rel = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
const_path = root / "src" / const_rel
const_path.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(REPO / const_rel, const_path)
const_sha = sha_bytes(const_path.read_bytes())
constants = json.loads(const_path.read_text())

# roster and pins
roster = RS.build_roster(start_base=13_000_001, audit_base=13_200_001,
                         confirmation_block=(13_100_001, 13_100_427), seed=20261222)
RS.check_roster(roster)
roster_path = root / "roster.json"
write_json(roster_path, roster)
roster_sha = sha_bytes(roster_path.read_bytes())
starts = roster["starts"][:1]
start = starts[0]
cid = start["campaign_id"]
task = start["task"]
seed = start["start_seed"]
audit_seeds = [int(x) for x in start["audit_seeds"]]
admissible = [f"{s['campaign_id']}:{a}" for s in roster["starts"] for a in s["arm_order"]]
pins_doc = {
    "schema": "paperb_a4_pilot_pins/v1",
    "code_commit": "3c7628f38f496c9a232c00dc7ded72be15a2a25e",
    "d3": {"constants": {"sha256": const_sha}},
    "admissible_campaign_ids": admissible,
    "bindings": {"seed_registry": {"sha256": roster_sha}},
}
pins_path = root / "pins-full.json"
write_json(pins_path, pins_doc)

sigma = AR.sigma_from_constants(constants, [task])
start_cfg = {"train.py": f"X = {seed}\n"}
start_sha = config_sha256(start_cfg)
final_cfg = {"train.py": f"X = {seed}-F\n"}
final_sha = config_sha256(final_cfg)

# attempt/campaign records for F (kept) and X (no keep)
meta = {}
plan_rows = []
campaign_records = []
starts_records = [{
    "node": task, "start_seed": seed, "config_sha256": start_sha,
    "audit_seeds": audit_seeds, "status": "COMPLETE",
    "runs": [{"seed": s, "metric": 1.0 + (s % 97) / 1000.0,
              "run_sha256": sha_bytes(f"start-{cid}-{s}".encode()), "cached": False}
             for s in audit_seeds],
}]
start_metrics = {s: 1.0 + (s % 97) / 1000.0 for s in audit_seeds}

manifests = {}
for arm in ("F", "X"):
    adir = root / "batch-output" / "attempts" / cid / arm / "attempt-01"
    cdir = adir / "chunk" / "campaigns" / cid
    cdir.mkdir(parents=True)
    if arm == "F":
        ledger_rows = [
            {"budget_index": 1, "campaign_id": cid, "arm": arm, "decision": "kept",
             "worker_mode": "langgraph_manager", "extra": {}},
            {"budget_index": 2, "campaign_id": cid, "arm": arm, "decision": "discarded",
             "worker_mode": "langgraph_manager", "extra": {}},
        ]
        (cdir / "keeps").mkdir()
        write_json(cdir / "keeps" / "keep-1.json",
                   {"keep_run": 1, "config_sha256": final_sha, "files": final_cfg})
        incumbent_cfg = final_cfg
        incumbent_sha = final_sha
    else:
        ledger_rows = [
            {"budget_index": 1, "campaign_id": cid, "arm": arm, "decision": "discarded",
             "worker_mode": "langgraph_manager", "extra": {}},
            {"budget_index": 2, "campaign_id": cid, "arm": arm, "decision": "discarded",
             "worker_mode": "langgraph_manager", "extra": {}},
        ]
        incumbent_cfg = start_cfg
        incumbent_sha = start_sha
    (cdir / "ledger.jsonl").write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in ledger_rows))
    a4_rows = [{"seq": 0, "prev": "0" * 64, "hash": "0" * 64,
                "record": {"trial": 1, "arm": arm}}]
    a4_raw = "".join(json.dumps(r, sort_keys=True) + "\n" for r in a4_rows).encode()
    (cdir / "a4_ledger.jsonl").write_bytes(a4_raw)
    shadow_raw = (json.dumps({"arm": arm, "step": 1}, sort_keys=True) + "\n").encode()
    (cdir / "shadow.jsonl").write_bytes(shadow_raw)
    snap = {
        "schema": "r1_d3_snapshot/v1", "stage": "4a", "arm": arm, "node": task,
        "repetition": 0, "instance_id": cid, "w": 2, "w_actual": 2,
        "incumbent_config": incumbent_cfg, "start_config": start_cfg,
        "last_kept_trial_index": 0 if arm == "F" else None,
        "worker_runs": 2, "llm_calls": 2, "llm_calls_basis": "budget_observed_at_run",
        "ended": True, "final": True, "ended_on": "budget",
        "config_sha256": incumbent_sha, "controller_state_sha256": sha_bytes(b"state"),
        "pending_action": None, "trial_id": None, "step_index": 1,
        "run_kind": "final", "timestamp_utc": "2026-12-17T00:00:00Z",
    }
    write_json(cdir / "snapshots" / "final.json", snap)
    manifest_rel = f"batch-output/manifests/000-{cid}-{arm}.json"
    manifest_path = root / manifest_rel
    manifest = {
        "schema": R.SCHEMA,
        "a4": {
            "arm": arm, "code_commit": pins_doc["code_commit"],
            "start": {"campaign_id": cid, "task": task, "start_seed": seed, "repetition": 0},
            "arm_order": list(start["arm_order"]), "audit_seeds": audit_seeds,
            "max_attempts": 2, "pins": {}, "bindings": {},
        },
        "d3": {"schema": R.SCHEMA},
    }
    manifest_raw = write_json(manifest_path, manifest)
    manifest_sha = sha_bytes(manifest_raw)
    intent = {
        "schema": R.INTENT_SCHEMA, "status": "RUNNING",
        "campaign_id": cid, "arm": arm, "task": task, "start_seed": seed,
        "attempt": 1, "manifest_path": str(manifest_path), "manifest_sha256": manifest_sha,
        "out_dir": str(adir),
    }
    terminal = {
        "schema": R.TERMINAL_SCHEMA, "status": "COMPLETE",
        "campaign_id": cid, "arm": arm, "task": task, "start_seed": seed,
        "attempt": 1, "audit_seeds": audit_seeds,
        "manifest_path": str(manifest_path), "manifest_sha256": manifest_sha,
        "campaign_dir": str(cdir), "start_files_sha256": start_sha,
        "prediction_ledger_sha256": sha_bytes(a4_raw), "shadow_sha256": sha_bytes(shadow_raw),
    }
    write_json(adir / "intent.json", intent)
    write_json(adir / "terminal.json", terminal)
    plan_rows.append({
        "campaign_id": cid, "arm": arm, "node": task, "start_seed": seed,
        "audit_seeds": audit_seeds, "campaign_dir": str(cdir),
        "attempt_dir": str(adir), "attempt": 1,
        "manifest_path": str(manifest_path), "manifest_sha256": manifest_sha,
        "terminal_status": "COMPLETE", "start_files_sha256": start_sha,
        "prediction_ledger_sha256": sha_bytes(a4_raw),
        "shadow_sha256": sha_bytes(shadow_raw), "bindings": {},
        "configs": [
            {"role": "start", "config_sha256": start_sha, "config": start_cfg, "seeds": audit_seeds},
            {"role": "final", "config_sha256": incumbent_sha, "config": incumbent_cfg, "seeds": audit_seeds},
        ],
    })
    final_metrics = {s: start_metrics[s] + 0.01 + (0 if arm == "F" else 0.002) for s in audit_seeds}
    runs = []
    for s in audit_seeds:
        fin = final_metrics[s]
        stm = start_metrics[s]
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
        "audit_seeds": audit_seeds, "status": "COMPLETE", "error": None,
        "start_config_sha256": start_sha, "final_config_sha256": incumbent_sha,
        "sigma_node": float(sigma[task]), "k": AR.K,
        "y_raw": float(y_raw), "Y": float(y), "runs": runs,
    })
    meta[arm] = {"adir": adir, "cdir": cdir, "manifest_path": manifest_path,
                 "manifest_sha": manifest_sha, "a4_sha": sha_bytes(a4_raw),
                 "snap": snap}

plan_doc = {"schema": AP.SCHEMA, "k": AP.K, "campaign_count": len(plan_rows),
            "campaigns": plan_rows}
plan_dir = root / "audit" / "test-summary"
plan_dir.mkdir(parents=True)
plan_path = plan_dir / "audit-plan.json"
plan_raw = write_json(plan_path, plan_doc)
plan_sha = sha_bytes(plan_raw)
out_dir = plan_dir / "out"
out_dir.mkdir()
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
audits_raw = write_json(audits_path, audits_doc)
audits_sha = sha_bytes(audits_raw)
sums_path = out_dir / "SHA256SUMS"
sums_path.write_text(f"{audits_sha}  audit_records.json\n")
sums_sha = sha_bytes(sums_path.read_bytes())

# git publication fixture: root/src with origin bare and coord/coordinator
bare = WORK / "origin.git"
subprocess.run(["git", "init", "--bare", "-q", str(bare)], check=True)
src = root / "src"
subprocess.run(["git", "-C", str(src), "init", "-q"], check=True)
subprocess.run(["git", "-C", str(src), "config", "user.email", "test@example.com"], check=True)
subprocess.run(["git", "-C", str(src), "config", "user.name", "test"], check=True)
subprocess.run(["git", "-C", str(src), "add", const_rel], check=True)
subprocess.run(["git", "-C", str(src), "commit", "-q", "-m", "init fixture"], check=True)
subprocess.run(["git", "-C", str(src), "remote", "add", "origin", str(bare)], check=True)
subprocess.run(["git", "-C", str(src), "push", "-q", "origin", "HEAD:refs/heads/coord/coordinator"], check=True)

PUB_REL = "reports/20261217-39-test/forecast-digests.json"
SEAL_REL = "reports/20261217-39-test/audit-seal.json"


def publish(rel: str, obj, tag: str) -> str:
    raw = write_json(src / rel, obj)
    subprocess.run(["git", "-C", str(src), "add", rel], check=True)
    subprocess.run(["git", "-C", str(src), "commit", "-q", "-m", f"publish {tag}"], check=True)
    commit = subprocess.check_output(["git", "-C", str(src), "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(["git", "-C", str(src), "push", "-q", "origin", "HEAD:refs/heads/coord/coordinator"], check=True)
    return commit


forecast_entries = [
    {"campaign_id": cid, "arm": "F", "attempt": 1, "ledger_sha256": meta["F"]["a4_sha"]},
    {"campaign_id": cid, "arm": "X", "attempt": 1, "ledger_sha256": meta["X"]["a4_sha"]},
]
forecast_doc = {
    "schema": "paperb_a4_forecast_digests/v1", "job_id": "test-fd-01",
    "generated_utc": "2026-12-17T00:00:00Z", "root": str(root),
    "entries": forecast_entries, "entry_count": len(forecast_entries),
    "note": "digests and metadata only",
}
forecast_raw = write_json(src / PUB_REL, forecast_doc)
forecast_sha = sha_bytes(forecast_raw)
PUB_COMMIT = publish(PUB_REL, forecast_doc, "forecast")
PUB_SPEC = f"{PUB_COMMIT}:{PUB_REL}"

seal = {
    "schema": AJ.AUDIT_SEAL_SCHEMA, "job_id": "test-summary",
    "audit_records_path": "out/audit_records.json", "audit_records_sha256": audits_sha,
    "audit_sums_path": "out/SHA256SUMS", "audit_sums_sha256": sums_sha,
    "audit_plan_path": "audit-plan.json", "audit_plan_sha256": plan_sha,
    "audit_plan_canonical_sha256": sha_bytes(canon(plan_doc)),
    "forecast_digests_sha256": forecast_sha,
    "constants_sha256": const_sha,
}
SEAL_COMMIT = publish(SEAL_REL, seal, "seal")
SEAL_SPEC = f"{SEAL_COMMIT}:{SEAL_REL}"

# Build the durable-copy record list that cmd_summary verifies first.
dc = subprocess.run([sys.executable, "-B", str(STAGE / "scripts" / "durable_copy.py"),
                     "build-final-list", "--root", str(root)],
                    capture_output=True, text=True)
if dc.returncode != 0:
    raise RuntimeError(f"durable_copy build-final-list failed rc={dc.returncode}: {dc.stderr}")

SUMMARY_PARAMS = inspect.signature(AJ.cmd_summary).parameters
HAS_FORECAST_ARG = "forecast_digests_commit" in SUMMARY_PARAMS


def call_summary(tag, *, audits=audits_path, audit_sums=sums_path, plan=plan_path,
                 plan_sha_v=plan_sha, const=const_path, const_sha_v=const_sha,
                 pins=pins_path, roster_v=roster_path, seal_spec=SEAL_SPEC,
                 forecast_spec=PUB_SPEC):
    out = root / f"summary-{tag}.json"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        if HAS_FORECAST_ARG:
            rc = AJ.cmd_summary("test-summary", audits, plan, plan_sha_v, out, seal_spec,
                                forecast_digests_commit=forecast_spec,
                                audit_sums=audit_sums, roster=roster_v, constants=const,
                                constants_sha256=const_sha_v, pins=pins)
        else:
            rc = AJ.cmd_summary("test-summary", audits, plan, plan_sha_v, out, seal_spec,
                                audit_sums=audit_sums, roster=roster_v, constants=const,
                                constants_sha256=const_sha_v, pins=pins)
    return rc, out, buf.getvalue()


results = {}


def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""))


def refused(name, **kw):
    rc, out, txt = call_summary(name, **kw)
    check(name + "_refused", rc != 0 and not out.exists() and "audit_seal_refused" in txt,
          {"rc": rc, "out_exists": out.exists(), "stdout": txt[-250:]})


# untouched accepted
rc, out, txt = call_summary("untouched")
summary_doc = json.loads(out.read_text()) if out.is_file() else None
check("untouched_accepted",
      rc == 0 and out.is_file() and isinstance(summary_doc, dict)
      and summary_doc.get("schema") == "paperb_a4_blinded_variance/v2",
      {"rc": rc, "out_exists": out.is_file(), "stdout_tail": txt[-250:],
       "forecast_arg_present": HAS_FORECAST_ARG})

# 1 other forecast publication: seal names forecast A, summary given publication B
forecast_b = copy.deepcopy(forecast_doc)
forecast_b["entries"][0]["ledger_sha256"] = "0" * 64
PUB_B = publish(PUB_REL, forecast_b, "forecast B")
PUB_B_SPEC = f"{PUB_B}:{PUB_REL}"
if HAS_FORECAST_ARG:
    refused("other_forecast_publication", forecast_spec=PUB_B_SPEC)
else:
    check("other_forecast_publication_refused", False,
          {"old_signature_has_no_forecast_arg": True})

# 1b forecast content mismatch: seal matches published digest, content differs from copy ledgers
forecast_c = copy.deepcopy(forecast_doc)
forecast_c["entries"][1]["ledger_sha256"] = "0" * 64
forecast_c_raw = write_json(src / "reports/20261217-39-test/forecast-bad-content.json", forecast_c)
PUB_C = publish("reports/20261217-39-test/forecast-bad-content.json", forecast_c, "forecast C")
seal_c = dict(seal)
seal_c["forecast_digests_sha256"] = sha_bytes(forecast_c_raw)
SEAL_C = publish(SEAL_REL, seal_c, "seal C")
if HAS_FORECAST_ARG:
    refused("forecast_content_differs", seal_spec=f"{SEAL_C}:{SEAL_REL}",
            forecast_spec=f"{PUB_C}:reports/20261217-39-test/forecast-bad-content.json")
else:
    check("forecast_content_differs_refused", False, {"old_signature_has_no_forecast_arg": True})

# 2 F/X arm directory exchanged with consistent digests
plan_swap = copy.deepcopy(plan_doc)
row_f = next(r for r in plan_swap["campaigns"] if r["arm"] == "F")
row_x = next(r for r in plan_swap["campaigns"] if r["arm"] == "X")
row_f["campaign_dir"], row_x["campaign_dir"] = row_x["campaign_dir"], row_f["campaign_dir"]
row_f["attempt_dir"], row_x["attempt_dir"] = row_x["attempt_dir"], row_f["attempt_dir"]
row_f["manifest_path"], row_x["manifest_path"] = row_x["manifest_path"], row_f["manifest_path"]
row_f["manifest_sha256"], row_x["manifest_sha256"] = row_x["manifest_sha256"], row_f["manifest_sha256"]
row_f["prediction_ledger_sha256"], row_x["prediction_ledger_sha256"] = (
    row_x["prediction_ledger_sha256"], row_f["prediction_ledger_sha256"])
row_f["configs"], row_x["configs"] = row_x["configs"], row_f["configs"]
aud_swap = copy.deepcopy(audits_doc)
rec_f = next(r for r in aud_swap["campaigns"] if r["arm"] == "F")
rec_x = next(r for r in aud_swap["campaigns"] if r["arm"] == "X")
# swap the per-arm measurement/config payloads but keep campaign identity keys
for k in ("final_config_sha256", "y_raw", "Y", "runs"):
    rec_f[k], rec_x[k] = rec_x[k], rec_f[k]
plan_swap_path = plan_dir / "audit-plan-swap.json"
plan_swap_raw = write_json(plan_swap_path, plan_swap)
plan_swap_sha = sha_bytes(plan_swap_raw)
aud_swap["plan_sha256"] = plan_swap_sha
aud_swap["plan_canonical_sha256"] = sha_bytes(canon(plan_swap))
swap_dir = out_dir / "swap"
swap_dir.mkdir()
aud_swap_path = swap_dir / "audit_records.json"
aud_swap_raw = write_json(aud_swap_path, aud_swap)
aud_swap_sha = sha_bytes(aud_swap_raw)
sums_swap = swap_dir / "SHA256SUMS"
sums_swap.write_text(f"{aud_swap_sha}  audit_records.json\n")
seal_swap = dict(seal)
seal_swap.update({
    "audit_records_sha256": aud_swap_sha,
    "audit_sums_sha256": sha_bytes(sums_swap.read_bytes()),
    "audit_plan_sha256": plan_swap_sha,
    "audit_plan_canonical_sha256": sha_bytes(canon(plan_swap)),
})
SEAL_SWAP = publish(SEAL_REL, seal_swap, "seal swap")
refused("arm_directory_exchanged",
        audits=aud_swap_path, audit_sums=sums_swap, plan=plan_swap_path,
        plan_sha_v=plan_swap_sha, seal_spec=f"{SEAL_SWAP}:{SEAL_REL}")

# 3 start configuration replaced consistently in plan, digest and final row for no-keep arm X
tampered_cfg = {"train.py": "X = tampered-start\n"}
tampered_sha = config_sha256(tampered_cfg)
plan_start = copy.deepcopy(plan_doc)
row_x2 = next(r for r in plan_start["campaigns"] if r["arm"] == "X")
for entry in row_x2["configs"]:
    entry["config"] = tampered_cfg
    entry["config_sha256"] = tampered_sha
row_x2["start_files_sha256"] = tampered_sha
plan_start_path = plan_dir / "audit-plan-start.json"
plan_start_raw = write_json(plan_start_path, plan_start)
plan_start_sha = sha_bytes(plan_start_raw)
aud_start = copy.deepcopy(audits_doc)
rec_x2 = next(r for r in aud_start["campaigns"] if r["arm"] == "X")
rec_x2["start_config_sha256"] = tampered_sha
rec_x2["final_config_sha256"] = tampered_sha
aud_start["plan_sha256"] = plan_start_sha
aud_start["plan_canonical_sha256"] = sha_bytes(canon(plan_start))
start_dir = out_dir / "start"
start_dir.mkdir()
aud_start_path = start_dir / "audit_records.json"
aud_start_raw = write_json(aud_start_path, aud_start)
aud_start_sha = sha_bytes(aud_start_raw)
sums_start = start_dir / "SHA256SUMS"
sums_start.write_text(f"{aud_start_sha}  audit_records.json\n")
seal_start = dict(seal)
seal_start.update({
    "audit_records_sha256": aud_start_sha,
    "audit_sums_sha256": sha_bytes(sums_start.read_bytes()),
    "audit_plan_sha256": plan_start_sha,
    "audit_plan_canonical_sha256": sha_bytes(canon(plan_start)),
})
SEAL_START = publish(SEAL_REL, seal_start, "seal start config")
refused("start_config_replaced_no_keep",
        audits=aud_start_path, audit_sums=sums_start, plan=plan_start_path,
        plan_sha_v=plan_start_sha, seal_spec=f"{SEAL_START}:{SEAL_REL}")

# 4 subset plan (only F row while both F and X accepted attempts exist)
plan_sub = copy.deepcopy(plan_doc)
plan_sub["campaigns"] = [r for r in plan_sub["campaigns"] if r["arm"] == "F"]
plan_sub["campaign_count"] = len(plan_sub["campaigns"])
plan_sub_path = plan_dir / "audit-plan-subset.json"
plan_sub_raw = write_json(plan_sub_path, plan_sub)
plan_sub_sha = sha_bytes(plan_sub_raw)
aud_sub = copy.deepcopy(audits_doc)
aud_sub["campaigns"] = [r for r in aud_sub["campaigns"] if r["arm"] == "F"]
aud_sub["plan_sha256"] = plan_sub_sha
aud_sub["plan_canonical_sha256"] = sha_bytes(canon(plan_sub))
sub_dir = out_dir / "subset"
sub_dir.mkdir()
aud_sub_path = sub_dir / "audit_records.json"
aud_sub_raw = write_json(aud_sub_path, aud_sub)
aud_sub_sha = sha_bytes(aud_sub_raw)
sums_sub = sub_dir / "SHA256SUMS"
sums_sub.write_text(f"{aud_sub_sha}  audit_records.json\n")
seal_sub = dict(seal)
seal_sub.update({
    "audit_records_sha256": aud_sub_sha,
    "audit_sums_sha256": sha_bytes(sums_sub.read_bytes()),
    "audit_plan_sha256": plan_sub_sha,
    "audit_plan_canonical_sha256": sha_bytes(canon(plan_sub)),
})
SEAL_SUB = publish(SEAL_REL, seal_sub, "seal subset")
refused("plan_subset",
        audits=aud_sub_path, audit_sums=sums_sub, plan=plan_sub_path,
        plan_sha_v=plan_sub_sha, seal_spec=f"{SEAL_SUB}:{SEAL_REL}")

# 5 row campaign/arm not in pins: remove X from pins copy
pins_nop = copy.deepcopy(pins_doc)
pins_nop["admissible_campaign_ids"] = [e for e in pins_nop["admissible_campaign_ids"]
                                       if not e.startswith(cid + ":X")]
pins_nop_path = root / "pins-no-x.json"
write_json(pins_nop_path, pins_nop)
refused("arm_not_in_pins", pins=pins_nop_path)

print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results},
                 indent=1, sort_keys=True))
sys.exit(0 if all(v["ok"] for v in results.values()) else 1)
