#!/usr/bin/env python3
import hashlib, json, os, shutil, sys
from pathlib import Path
SRC_ROOT = Path(os.environ.get("A4_P3_SRC_ROOT", "/var/tmp/pbc-20261217-42-rehearsal-a2/root"))
STAGE_SRC = Path(os.environ.get("A4_P3_STAGE_SRC", "/var/tmp/pbc-20261217-42-staging/src"))
STAGE_SCRIPTS = Path(os.environ.get("A4_P3_STAGE_SCRIPTS", "/var/tmp/pbc-20261217-42-staging/scripts"))
BASE = Path(sys.argv[1]).resolve()
ROOT = BASE / "root"
if ROOT.exists():
    shutil.rmtree(ROOT)
ROOT.mkdir(parents=True)
shutil.copytree(SRC_ROOT / "batch-output", ROOT / "batch-output")
shutil.copytree(SRC_ROOT / "audit" / "test-job-23-audit-exact",
                ROOT / "audit" / "test-job-23-audit-exact")
for f in ("pins-full.json", "pins-first-pair.json", "roster.json", "observed.json",
          "x_model.json", "folds.json", "donor_counts_by_cell_and_fold.json",
          "clientdeps.sha256", "launch_wrapper.py", "lease_runner.py",
          "a4_start_check.py", "forecast-digests.json"):
    shutil.copy2(SRC_ROOT / f, ROOT / f)
shutil.copytree(STAGE_SCRIPTS, ROOT / "scripts")
const_rel = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
(ROOT / "src" / const_rel).parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(STAGE_SRC / const_rel, ROOT / "src" / const_rel)
old = str(SRC_ROOT)
new = str(ROOT)
for path in (ROOT / "batch-output").rglob("*.json"):
    if path.parent.name == "manifests" or "pair-checks" in path.parts:
        continue
    raw = path.read_text()
    if old in raw:
        path.write_text(raw.replace(old, new))
# rewrite root string in forecast-digests file metadata
fpath = ROOT / "forecast-digests.json"
fraw = fpath.read_text()
if old in fraw:
    fpath.write_text(fraw.replace(old, new))
# rebuild audit plan for new root paths
sys.path.insert(0, str(STAGE_SRC))
from r1.c3 import a4_audit_plan as AP
attempts_root = ROOT / "batch-output" / "attempts"
latest = []
for cdir in sorted(p for p in attempts_root.iterdir() if p.is_dir()):
    for adir in sorted(p for p in cdir.iterdir() if p.is_dir()):
        atts = sorted(p for p in adir.glob("attempt-*") if p.is_dir())
        if atts:
            latest.append(atts[-1])
plan = AP.build_pilot_audit_plan(latest)
plan_path = ROOT / "audit" / "test-job-23-audit-exact" / "audit-plan.json"
plan_raw = (json.dumps(plan, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
plan_path.write_bytes(plan_raw)
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(obj): return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
plan_sha = sha(plan_raw)
plan_canon = sha(canon(plan))
out = ROOT / "audit" / "test-job-23-audit-exact" / "out"
aud_path = out / "audit_records.json"
aud = json.loads(aud_path.read_text())
aud["plan_sha256"] = plan_sha
aud["plan_canonical_sha256"] = plan_canon
aud_raw = (json.dumps(aud, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
aud_path.write_bytes(aud_raw)
aud_sha = sha(aud_raw)
cache_sha = sha((out / "cache.jsonl").read_bytes())
state_sha = sha((out / "audit_fits_state.json").read_bytes())
sums = f"{aud_sha}  audit_records.json\n{cache_sha}  cache.jsonl\n{state_sha}  audit_fits_state.json\n"
sums_path = out / "SHA256SUMS"
sums_path.write_text(sums)
seal = {
    "schema": "paperb_a4_audit_seal/v1", "job_id": "test-job-23-audit-exact",
    "audit_records_path": "out/audit_records.json", "audit_records_sha256": aud_sha,
    "audit_sums_path": "out/SHA256SUMS", "audit_sums_sha256": sha(sums_path.read_bytes()),
    "audit_plan_path": "audit-plan.json", "audit_plan_sha256": plan_sha,
    "audit_plan_canonical_sha256": plan_canon,
    "forecast_digests_sha256": sha(fpath.read_bytes()),
    "constants_sha256": sha((ROOT / "src" / const_rel).read_bytes()),
}
seal_path = ROOT / "audit" / "test-job-23-audit-exact" / "audit-seal.json"
seal_path.write_text(json.dumps(seal, indent=1, sort_keys=True) + "\n")
print(json.dumps({"root": str(ROOT), "plan_sha256": plan_sha, "audit_records_sha256": aud_sha,
                  "seal_sha256": sha(seal_path.read_bytes())}))
