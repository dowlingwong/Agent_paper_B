#!/usr/bin/env python3
"""compute/20261217-48 point 3 gate-side tests on the v7 points branch.

Uses synthetic fixture copies from the completed v7 rehearsal root; no production
root, real seed or outcome value is read.  Converts the old synthetic audit cache and
records to the new run_receipts.jsonl format, then checks:
  * valid receipts pass the old (point 1) and new gate; one receipt row serves a
    start configuration shared by F and X;
  * a worker result stored under another seed at cache insertion, with cache and
    records agreeing and all digests made new, passes the old gate and is refused
    by the new gate;
  * a receipt-file digest mismatch is refused by the new gate.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

STAGE = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
SRC_ROOT = Path(os.environ.get("A4_P3_SRC_ROOT", "/var/tmp/pbc-20261217-42-add5-rehearsal-full-a2/root"))
STAGE_SRC = Path(os.environ.get("A4_P3_STAGE_SRC", "/var/tmp/pbc-20261217-48-p3-staging/src"))
STAGE_SCRIPTS = Path(os.environ.get("A4_P3_STAGE_SCRIPTS", "/var/tmp/pbc-20261217-48-p3-staging/scripts"))
FIXTURE_TOOL = Path(os.environ.get("A4_P3_FIXTURE_TOOL", str(Path(__file__).resolve().parent / "make_fixture.py")))
RECEIPT_SCHEMA = "paperb_a4_audit_run_receipt/v1"
JOB = "test-job-23-audit-exact"
WORK.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("AR_HARNESS_ROOT", "/ceph/dwong/pbc-20261216-16-a4/harness")
if str(STAGE_SRC) not in sys.path:
    sys.path.insert(0, str(STAGE_SRC))


def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def canon(obj): return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
def write_bytes(path, raw):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(raw)
    return raw
def write_json(path, obj):
    return write_bytes(path, (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode())
def read_json(path): return json.loads(Path(path).read_text())


def load_aj(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def bind_root(AJ, root: Path):
    AJ.ROOT = root
    AJ.SRC = root / "src"
    AJ.BATCH_OUT = root / "batch-output"
    AJ.AUDIT_ROOT = root / "audit"
    AJ.START_CHECKS = root / "start-checks"
    AJ.PINS_FULL = root / "pins-full.json"
    AJ.PINS_FIRST = root / "pins-first-pair.json"
    AJ.ROSTER = root / "roster.json"


def fixture_paths(root: Path):
    ad = root / "audit" / JOB
    return {
        "ad": ad,
        "plan": ad / "audit-plan.json",
        "aud": ad / "out" / "audit_records.json",
        "sums": ad / "out" / "SHA256SUMS",
        "cache": ad / "out" / "cache.jsonl",
        "receipts": ad / "out" / "run_receipts.jsonl",
        "seal": ad / "audit-seal.json",
        "pins": root / "pins-full.json",
        "roster": root / "roster.json",
        "const": root / "src" / "docs/r1/reports/d3_g2_20261127/d3_constants.json",
    }


def refresh_sums_and_seal(root: Path) -> None:
    paths = fixture_paths(root)
    out = paths["aud"] .parent
    entries = {}
    for p in sorted(out.iterdir()):
        if p.is_file() and p.name not in ("SHA256SUMS", "SHA256SUMS.tmp"):
            entries[p.name] = sha_bytes(p.read_bytes())
    sums_raw = "".join(f"{entries[name]}  {name}\n" for name in sorted(entries))
    paths["sums"].write_text(sums_raw)
    seal = read_json(paths["seal"])
    seal["audit_records_sha256"] = entries["audit_records.json"]
    seal["audit_sums_sha256"] = sha_bytes(paths["sums"].read_bytes())
    write_json(paths["seal"], seal)


def record_sha(rec: dict) -> str:
    return sha_bytes(canon({
        "campaign_id": rec["campaign_id"], "arm": rec["arm"], "node": rec["node"],
        "start_seed": rec["start_seed"], "audit_seeds": rec["audit_seeds"],
        "y_raw": rec["y_raw"], "Y": rec["Y"], "runs": rec["runs"]}))


def recompute_campaign(rec: dict) -> None:
    deltas = [r["final"]["metric"] - r["start"]["metric"] for r in rec["runs"]]
    for r, d in zip(rec["runs"], deltas):
        r["delta"] = d
    y_raw = sum(deltas) / len(deltas)
    rec["y_raw"] = y_raw
    rec["Y"] = y_raw / float(rec["sigma_node"])
    rec["record_sha256"] = record_sha(rec)


def build_fixture(name: str, upgrade: bool = True):
    target = WORK / name
    if target.exists():
        shutil.rmtree(target)
    env = dict(os.environ)
    env.update({"A4_P3_SRC_ROOT": str(SRC_ROOT), "A4_P3_STAGE_SRC": str(STAGE_SRC),
                "A4_P3_STAGE_SCRIPTS": str(STAGE_SCRIPTS), "PYTHONDONTWRITEBYTECODE": "1"})
    proc = subprocess.run([sys.executable, "-B", str(FIXTURE_TOOL), str(target)],
                          capture_output=True, text=True, env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"fixture failed: {proc.stderr[-800:]}")
    root = target / "root"
    if upgrade:
        upgrade_receipts(root)
    return root


def upgrade_receipts(root: Path) -> dict:
    paths = fixture_paths(root)
    cache_rows = [json.loads(line) for line in paths["cache"].read_text().splitlines() if line.strip()]
    receipt_lines = []
    digest_of = {}
    seen_worker_seed = {}
    for row in cache_rows:
        key = (row["node"], row["config_sha256"], int(row["seed"]))
        receipt = {
            "schema": RECEIPT_SCHEMA,
            "node": str(row["node"]),
            "config_sha256": str(row["config_sha256"]),
            "seed": int(row["seed"]),
            "metric": float(row["metric"]),
            "worker_run_sha256": str(row["run_sha256"]),
        }
        if set(receipt) != {"schema", "node", "config_sha256", "seed", "metric", "worker_run_sha256"}:
            raise RuntimeError("receipt field mismatch")
        if receipt["metric"] != float(receipt["metric"]):
            raise RuntimeError("metric not float")
        if seen_worker_seed.setdefault(receipt["worker_run_sha256"], receipt["seed"]) != receipt["seed"]:
            raise RuntimeError("fixture worker result repeats under different seeds")
        digest = sha_bytes(canon(receipt))
        receipt_lines.append(canon(receipt) + b"\n")
        digest_of[key] = (float(row["metric"]), digest)
    paths["receipts"].write_bytes(b"".join(receipt_lines))
    # unique keys check
    keys = [(r["node"], r["config_sha256"], int(r["seed"])) for r in cache_rows]
    if len(keys) != len(set(keys)):
        raise RuntimeError("fixture cache has duplicate keys")
    for row in cache_rows:
        key = (row["node"], row["config_sha256"], int(row["seed"]))
        row["run_sha256"] = digest_of[key][1]
    paths["cache"].write_text("".join(json.dumps(row, sort_keys=True, allow_nan=False) + "\n"
                                      for row in cache_rows))
    aud = read_json(paths["aud"])
    for srec in aud.get("starts", []):
        node = srec["node"]; cfg = srec["config_sha256"]
        for run in srec.get("runs", []):
            key = (node, cfg, int(run["seed"]))
            run["run_sha256"] = digest_of[key][1]
    for rec in aud.get("campaigns", []):
        node = rec["node"]
        for run in rec.get("runs", []):
            seed = int(run["seed"])
            fin_key = (node, rec["final_config_sha256"], seed)
            st_key = (node, rec["start_config_sha256"], seed)
            run["final"]["run_sha256"] = digest_of[fin_key][1]
            run["start"]["run_sha256"] = digest_of[st_key][1]
        recompute_campaign(rec)
    write_json(paths["aud"], aud)
    refresh_sums_and_seal(root)
    return {"receipt_rows": len(receipt_lines), "cache_rows": len(cache_rows),
            "digest_of": digest_of}


def selftest_seal(AJ, root: Path):
    bind_root(AJ, root)
    paths = fixture_paths(root)
    seal = read_json(paths["seal"])
    pub = {(e["campaign_id"], e["arm"], int(e["attempt"])): e["ledger_sha256"]
           for e in read_json(root / "forecast-digests.json")["entries"]}
    plan_doc = read_json(paths["plan"])
    aud_doc = read_json(paths["aud"])
    pins = read_json(paths["pins"])
    try:
        AJ._validate_audit_seal_inputs(
            seal=seal, audits=paths["aud"], audit_sums=paths["sums"], plan=paths["plan"],
            plan_sha256=seal["audit_plan_sha256"], constants=paths["const"],
            constants_sha256=seal["constants_sha256"], pins=paths["pins"],
            roster=paths["roster"], forecast_digests=pub,
            forecast_digests_sha256=seal["forecast_digests_sha256"])
        return None
    except Exception as exc:
        return exc


def plant_seed_substitution(root: Path, digest_of=None) -> dict:
    paths = fixture_paths(root)
    cache_rows = [json.loads(line) for line in paths["cache"].read_text().splitlines() if line.strip()]
    groups = {}
    for row in cache_rows:
        groups.setdefault((row["node"], row["config_sha256"]), []).append(row)
    group = next((rows for rows in groups.values() if len(rows) >= 2), None)
    if group is None:
        raise RuntimeError("no config with two seeds in fixture")
    row_a, row_b = group[0], group[1]
    node = row_a["node"]; cfg = row_a["config_sha256"]
    seed_a, seed_b = int(row_a["seed"]), int(row_b["seed"])
    row_a_copy = dict(row_a)
    row_b["metric"] = row_a_copy["metric"]
    row_b["run_sha256"] = row_a_copy["run_sha256"]
    paths["cache"].write_text("".join(json.dumps(row, sort_keys=True, allow_nan=False) + "\n"
                                      for row in cache_rows))
    aud = read_json(paths["aud"])
    changed_starts = 0
    changed_campaigns = 0
    for srec in aud.get("starts", []):
        if srec["node"] == node and srec["config_sha256"] == cfg:
            for run in srec.get("runs", []):
                if int(run["seed"]) == seed_b:
                    run["metric"] = row_a_copy["metric"]
                    run["run_sha256"] = row_a_copy["run_sha256"]
                    changed_starts += 1
    for rec in aud.get("campaigns", []):
        if rec["node"] != node:
            continue
        touched = False
        for run in rec.get("runs", []):
            if int(run["seed"]) != seed_b:
                continue
            if rec["start_config_sha256"] == cfg:
                run["start"]["metric"] = row_a_copy["metric"]
                run["start"]["run_sha256"] = row_a_copy["run_sha256"]
                touched = True
            if rec["final_config_sha256"] == cfg:
                run["final"]["metric"] = row_a_copy["metric"]
                run["final"]["run_sha256"] = row_a_copy["run_sha256"]
                touched = True
        if touched:
            recompute_campaign(rec)
            changed_campaigns += 1
    write_json(paths["aud"], aud)
    refresh_sums_and_seal(root)
    return {"node": node, "config_sha256": cfg, "seed_a": seed_a, "seed_b": seed_b,
            "changed_starts": changed_starts, "changed_campaigns": changed_campaigns}


def main():
    results = {}
    def record(name, ok, detail=None):
        results[name] = {"ok": bool(ok), "detail": detail}
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" {detail}"), flush=True)

    aj_old = load_aj(STAGE / "a4_job_before.py", "aj_before_48")
    aj_new = load_aj(STAGE / "a4_job.py", "aj_after_48")

    # valid fixture, upgraded receipts: before and after both accept; one row for shared config
    root_valid = build_fixture("valid")
    paths_v = fixture_paths(root_valid)
    receipts = [json.loads(line) for line in paths_v["receipts"].read_text().splitlines() if line.strip()]
    cache_rows = [json.loads(line) for line in paths_v["cache"].read_text().splitlines() if line.strip()]
    aud = read_json(paths_v["aud"])
    refs = {}
    for srec in aud["starts"]:
        for run in srec["runs"]:
            key = (srec["node"], srec["config_sha256"], int(run["seed"]))
            refs[key] = refs.get(key, 0) + 1
    for rec in aud["campaigns"]:
        for run in rec["runs"]:
            for side, cfg_field in (("start", "start_config_sha256"), ("final", "final_config_sha256")):
                key = (rec["node"], rec[cfg_field], int(run["seed"]))
                refs[key] = refs.get(key, 0) + 1
    shared = {k: v for k, v in refs.items() if v > 1}
    record("valid_fixture_receipts_one_per_identity",
           len(receipts) == len(cache_rows) == len(refs) and bool(shared),
           {"receipts": len(receipts), "cache_rows": len(cache_rows), "observations": len(refs),
            "shared_config_identities": len(shared),
            "max_references": max(refs.values()) if refs else 0})
    exc_old_v = selftest_seal(aj_old, root_valid)
    exc_new_v = selftest_seal(aj_new, root_valid)
    record("valid_fixture_before_accepts", exc_old_v is None, repr(exc_old_v))
    record("valid_fixture_after_accepts",
           exc_new_v is None and len(receipts) == len(cache_rows),
           {"error": repr(exc_new_v), "receipts": len(receipts), "cache_rows": len(cache_rows)})
    record("same_config_F_X_one_row",
           exc_new_v is None and len(shared) > 0
           and all(sum(1 for r in receipts if (r["node"], r["config_sha256"], r["seed"]) == k) == 1
                   for k in shared),
           {"shared": len(shared), "receipts": len(receipts)})

    # plant: result stored under another seed at cache insertion; cache+records agree, digests new
    root_plant = build_fixture("plant_seed", upgrade=True)
    info = plant_seed_substitution(root_plant)
    exc_old_p = selftest_seal(aj_old, root_plant)
    exc_new_p = selftest_seal(aj_new, root_plant)
    record("seed_substitution_before_accepts", exc_old_p is None, repr(exc_old_p))
    txt = str(exc_new_p)
    record("seed_substitution_after_refused",
           exc_new_p is not None and type(exc_new_p).__name__ == "AuditSealError"
           and ("run receipt" in txt or "observation differs from the worker" in txt),
           {"error_type": type(exc_new_p).__name__, "error": txt[:300], "plant": info})

    # receipt digest must be bound in SHA256SUMS
    root_dig = build_fixture("plant_digest", upgrade=True)
    paths_d = fixture_paths(root_dig)
    raw = paths_d["receipts"].read_bytes()
    paths_d["receipts"].write_bytes(raw + b"\n")
    exc_new_d = selftest_seal(aj_new, root_dig)
    exc_old_d = selftest_seal(aj_old, root_dig)
    txt_d = str(exc_new_d)
    record("receipt_file_digest_checked_by_after",
           exc_old_d is None and exc_new_d is not None
           and type(exc_new_d).__name__ == "AuditSealError"
           and "run receipts digest differs from sums" in txt_d,
           {"old": repr(exc_old_d), "new_type": type(exc_new_d).__name__, "new": txt_d[:300]})

    result = {"task": "compute/20261217-48", "mode": "p3_gate_plants",
              "stage_src": str(STAGE_SRC), "ok": all(v["ok"] for v in results.values()),
              "checks": results}
    write_json(WORK / "result.json", result)
    print(json.dumps({"ok": result["ok"], "checks": len(results),
                      "failures": [k for k, v in results.items() if not v["ok"]]}, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
