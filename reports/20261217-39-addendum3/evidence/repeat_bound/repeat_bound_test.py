#!/usr/bin/env python3
"""Planted cases for compute/20261217-39 point 3 (repeat CPU bound from the code constant).

Synthetic root and a stubbed audit runner call; no campaign, service, GPU or real
audit.  With the old script and the merged audit runner's AUDIT_REPEAT_CPU_S_PER_FIT=8:

  * a low observed mean (1.5 CPU-s/fit) gives an old bound of 90 s for 60 fits, which
    the merged runner refuses as below the whole plan (60 * 8 = 480 s);
  * a high observed mean (10 CPU-s/fit) gives an old bound of 600 s and refuses a
    repeat whose remaining CPU allowance (510 s) covers the 480 s code bound;
  * zero started fits with no --repeat-cpu-seconds-bound was refused by the old script.

The new script takes the constant from the deployed code, never the mean.
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import shutil
import sys
from contextlib import redirect_stdout
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
REPO = BASE / "repo"
STAGE = BASE / "stage"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(STAGE / "scripts"))
os.environ.setdefault("AR_HARNESS_ROOT", "/ceph/dwong/pbc-20261216-16-a4/harness")
spec = importlib.util.spec_from_file_location("a4_job_repeat", STAGE / "a4_job.py")
AJ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AJ)
from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_audit_runner as AR

WORK = BASE / "repeat-work"
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir()
root = WORK / "root"
root.mkdir()
for d in ("audit", "start-checks", "campaigns/c1", "service-records", "lease-records"):
    (root / d).mkdir(parents=True, exist_ok=True)
AJ.ROOT = root
AJ.SRC = root / "src"
AJ.BATCH_OUT = root / "batch-output"
AJ.AUDIT_ROOT = root / "audit"
AJ.START_CHECKS = root / "start-checks"
AJ.PINS_FULL = root / "pins-full.json"


def write_json(path: Path, obj) -> bytes:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    path.write_bytes(raw)
    return raw


PLAN_ROWS = []
PUBLISHED = {}
for i in range(5):
    cid = f"toy-campaign-{i}"
    arm = "F" if i % 2 == 0 else "X"
    ledger_sha = hashlib.sha256(f"toy-ledger-{i}".encode()).hexdigest()
    PLAN_ROWS.append({
        "campaign_id": cid, "arm": arm, "attempt": 1,
        "prediction_ledger_sha256": ledger_sha,
        "node": "toy/node", "start_seed": 1,
    })
    PUBLISHED[(cid, arm, 1)] = ledger_sha
PLAN_DOC = {"schema": AP.SCHEMA, "k": AP.K, "campaign_count": len(PLAN_ROWS),
            "campaigns": PLAN_ROWS}
PLAN_FITS = 60  # 10 * (1 start group + 5 campaigns)
assert int(AR.planned_audit_fits(PLAN_DOC)) == PLAN_FITS

AP.build_pilot_audit_plan = lambda dirs: PLAN_DOC
AJ._verify_copy_records = lambda: None
AJ._start_check = lambda *a, **k: None
AJ._read_published_forecast_digests = lambda spec: (
    dict(PUBLISHED), "f" * 64, "c" * 40, "reports/toy/forecast-digests.json")


def fake_run_audit_plan(plan_path, out_dir, **kwargs):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    records = {
        "status": "COMPLETE", "starts": [], "campaigns": [], "failures": [],
        "plan_canonical_sha256": "b" * 64,
        "audit_cpu": {"used_child_cpu_seconds": 0.0, "limit_hours": 4.3, "stop": False},
        "audit_fits": {"used": PLAN_FITS, "limit": 61, "planned": PLAN_FITS, "stop": False},
    }
    raw = (json.dumps(records, indent=1, sort_keys=True) + "\n").encode()
    (out_dir / "audit_records.json").write_bytes(raw)
    (out_dir / "SHA256SUMS").write_text(
        f"{hashlib.sha256(raw).hexdigest()}  audit_records.json\n")
    return records


AR.run_audit_plan = fake_run_audit_plan


def write_prior(name: str, *, used_seconds: float, fits_started: int) -> Path:
    prior = root / "audit" / name
    write_json(prior / "out" / "audit_records.json", {
        "audit_cpu": {"used_child_cpu_seconds": used_seconds},
        "audit_fits": {"used": fits_started, "whole_audit_repeat_used": False},
    })
    return prior


def run_case(name: str, *, prior: Path, given, cpu_hours: float):
    AJ._pin_limits = lambda p: {"audit_fits": 61, "audit_cpu_hours": cpu_hours}
    buf = io.StringIO()
    rc = None
    err = ""
    try:
        with redirect_stdout(buf):
            rc = AJ.cmd_audit(name, prior, [root / "campaigns" / "c1"],
                              "c" * 40 + ":reports/toy/forecast-digests.json", given)
    except SystemExit as exc:
        err = str(exc)
    plan_dir = root / "audit" / name
    receipt_path = plan_dir / "audit-cpu-resume-receipt.json"
    receipt = json.loads(receipt_path.read_text()) if receipt_path.is_file() else None
    return rc, err, receipt, buf.getvalue()


results = {}


def check(name: str, cond: bool, detail=None):
    results[name] = bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""))


constant = float(AR.AUDIT_REPEAT_CPU_S_PER_FIT)
expected = PLAN_FITS * constant
check("code_constant_is_the_fixed_per_fit_bound",
      abs(constant - 8.0) <= 1e-9 and abs(expected - 480.0) <= 1e-9,
      {"constant": constant, "expected": expected})

# (a) Low observed mean: old mean bound 90 s is below the code whole-plan bound.
low = write_prior("prior-low-mean", used_seconds=1.5, fits_started=1)
rc, err, receipt, out = run_case("repeat-low-mean", prior=low, given=None,
                                 cpu_hours=4.3)
check("low_mean_repeat_admitted_with_code_constant",
      rc == 0 and receipt is not None
      and abs(float(receipt.get("repeat_cpu_seconds_bound", -1)) - expected) < 1e-6
      and abs(float(receipt.get("repeat_cpu_seconds_bound_computed", -1)) - expected) < 1e-6
      and "AUDIT_REPEAT_CPU_S_PER_FIT" in str(receipt.get("repeat_cpu_seconds_bound_source", ""))
      and "mean" not in str(receipt.get("repeat_cpu_seconds_bound_source", "")).lower()
      and abs(float(receipt.get("admission", {}).get("repeat_cpu_seconds_bound", -1))
              - expected) < 1e-6,
      {"rc": rc, "error": err, "receipt": receipt, "stdout": out[-300:]})

# (b) High observed mean: old mean bound 600 s exceeds remaining 510 s; code bound 480 s fits.
high = write_prior("prior-high-mean", used_seconds=10.0, fits_started=1)
rc, err, receipt, out = run_case("repeat-high-mean-given", prior=high, given=130,
                                 cpu_hours=520.0 / 3600.0)
check("high_mean_repeat_admitted_with_code_constant",
      rc == 0 and receipt is not None
      and abs(float(receipt.get("repeat_cpu_seconds_bound", -1)) - expected) < 1e-6
      and receipt.get("repeat_cpu_seconds_bound_given") == 130
      and "AUDIT_REPEAT_CPU_S_PER_FIT" in str(receipt.get("repeat_cpu_seconds_bound_source", ""))
      and "mean" not in str(receipt.get("repeat_cpu_seconds_bound_source", "")).lower(),
      {"rc": rc, "error": err, "receipt": receipt, "stdout": out[-300:]})

# (c) A larger explicit bound is kept (never lowered to the code constant).
rc, err, receipt, out = run_case("repeat-given-larger", prior=low, given=600,
                                 cpu_hours=4.3)
check("larger_given_bound_kept",
      rc == 0 and receipt is not None
      and abs(float(receipt.get("repeat_cpu_seconds_bound", -1)) - 600.0) < 1e-6
      and abs(float(receipt.get("repeat_cpu_seconds_bound_computed", -1)) - expected) < 1e-6
      and ">" in str(receipt.get("repeat_cpu_seconds_bound_source", "")),
      {"rc": rc, "error": err, "receipt": receipt})

# (d) Zero started fits with prior CPU use: no mean exists, but the code constant does.
zero = write_prior("prior-zero-fits", used_seconds=1.0, fits_started=0)
rc, err, receipt, out = run_case("repeat-zero-fits", prior=zero, given=None,
                                 cpu_hours=4.3)
check("zero_started_fits_use_code_constant",
      rc == 0 and receipt is not None
      and abs(float(receipt.get("repeat_cpu_seconds_bound", -1)) - expected) < 1e-6
      and "AUDIT_REPEAT_CPU_S_PER_FIT" in str(receipt.get("repeat_cpu_seconds_bound_source", "")),
      {"rc": rc, "error": err, "receipt": receipt, "stdout": out[-300:]})

# (e) A repeat with less remaining CPU than the code bound is refused before output.
tight = write_prior("prior-tight", used_seconds=1.5, fits_started=1)
rc, err, receipt, out = run_case("repeat-tight-cpu", prior=tight, given=130,
                                 cpu_hours=400.0 / 3600.0)
check("repeat_below_code_bound_cpu_refused",
      rc != 0 and receipt is None and "remaining CPU seconds below the required bound" in err,
      {"rc": rc, "error": err})

failed = [k for k, v in results.items() if not v]
print(f"REPEAT_BOUND_CHECKS {len(results) - len(failed)} PASS / {len(failed)} FAIL")
raise SystemExit(1 if failed else 0)
