"""Local -83 batch 2, add. 4 item 4: which restored field, when lost, changes the G1 record (not just decisions).

For each arm and each of two boundaries, segment 0 runs once and writes its checkpoint.  For every restored
item in ``local_83_driver.RESTORED_FIELDS`` the checkpoint is copied (so each resume holds its own claim) and
segment 1 resumes in a fresh process with ONLY that item dropped.  The result is classified against the
uninterrupted run:

* ``refused`` / ``error``: the resume STOPs or crashes (the loss cannot pass silently);
* ``g1``: the G1 record changed (normalised ``final.json``, every snapshot, the trial-config digest);
* ``decisions``: decisions, ledger, forecast ledger, decision events or controller state changed;
* ``accounting``: limits, budget guard, charged runs, LLM calls or worker accounting changed;
* ``other``: history, fallback rule, eligibility or the fixture score changed;
* ``none``: no observable change at this boundary (the fresh value equals the lost one here, or it is not
  read after the boundary).  ``none`` at one boundary is not a claim that the field is never needed.

CPU only; development evidence; replaced parts as in batch 1.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from r1.tests.local_83_compare import compare
from r1.tests.local_83_driver import RESTORED_FIELDS

REPO = Path(__file__).resolve().parents[2]
RESULTS = Path(os.environ["LOCAL83_RESULTS"]) if os.environ.get("LOCAL83_RESULTS") else None
ALLOWED = {"segment_markers", "final_sha256_raw", "snapshot_hashes"}
GROUPS = {
    "g1": ("final", "snapshots", "trial_configs_sha256"),
    "decisions": ("decisions", "ledger", "forecast_ledger", "decision_events", "controller_state",
                  "controller_state_sha256"),
    "accounting": ("limits", "budget_guard", "w_final", "llm_calls", "worker_accounting"),
    "other": ("history", "fallback_rule", "audit_eligible", "score", "ended_on"),
}


def drive(tmp: Path, name: str, args: dict) -> dict:
    args = dict(args, out=str(tmp / f"{name}.out.json"))
    path = tmp / f"{name}.args.json"
    path.write_text(json.dumps(args))
    proc = subprocess.run([sys.executable, "-B", "-m", "r1.tests.local_83_driver", str(path)],
                          cwd=REPO, capture_output=True, text=True, env=dict(os.environ), timeout=600)
    if proc.returncode != 0:
        return {"status": "crash", "error": proc.stderr[-1500:]}
    return json.loads((tmp / f"{name}.out.json").read_text())


def classify(full: dict, out: dict) -> dict:
    report = out.get("dropped_report")
    if out.get("status") != "complete":
        return {"class": ["refused" if out.get("status") == "refused" else "error"],
                "status": out.get("status"), "reason": out.get("reason") or (out.get("error") or "")[:400],
                "dropped_report": report}
    diffs = {k: v for k, v in compare(full["outcome"], out["outcome"]).items() if v is not None and k not in ALLOWED}
    classes = [g for g, keys in GROUPS.items() if any(k in diffs for k in keys)]
    first = {k: v["path"] for k, v in diffs.items()}
    return {"class": classes or ["none"], "first_paths": first, "dropped_report": report,
            "example": {k: [str(v["uninterrupted"])[:160], str(v["split"])[:160]] for k, v in list(diffs.items())[:3]}}


@pytest.mark.parametrize("arm", ["K", "P", "L", "X"])
@pytest.mark.parametrize("boundary", [5, 15])
def test_dropped_field_matrix(tmp_path, arm, boundary):
    full = drive(tmp_path, "full", {"mode": "full", "arm": arm, "root": str(tmp_path / "full")})
    assert full["status"] == "complete"
    seg0_root = tmp_path / "seg0"
    base_ckpt = tmp_path / "ckpt0"
    seg0 = drive(tmp_path, "seg0", {"mode": "segment", "arm": arm, "root": str(seg0_root),
                                    "ckpt_root": str(base_ckpt), "pause_at": [boundary]})
    assert seg0["status"] == "paused" and seg0["paused_at"] == boundary
    matrix = {}
    for field in ["<control: nothing dropped>"] + list(RESTORED_FIELDS):
        tag = field.replace("<", "").replace(">", "").replace(":", "").replace(" ", "_")
        ckpt = tmp_path / f"ckpt-{tag}"
        shutil.copytree(base_ckpt, ckpt)
        args = {"mode": "resume", "arm": arm, "root": str(tmp_path / f"r-{tag}"), "ckpt_root": str(ckpt),
                "prior_roots": [str(seg0_root)]}
        if not field.startswith("<"):
            args["skip_restore"] = [field]
        matrix[field] = classify(full, drive(tmp_path, f"r-{tag}", args))
    if RESULTS is not None:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / f"dropped-fields-{arm}-b{boundary}.json").write_text(
            json.dumps(matrix, indent=1, sort_keys=True, default=str))
    assert matrix["<control: nothing dropped>"]["class"] == ["none"], matrix["<control: nothing dropped>"]
