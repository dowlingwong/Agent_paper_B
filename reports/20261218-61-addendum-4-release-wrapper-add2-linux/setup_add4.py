#!/usr/bin/env python3
"""compute/20261218-61 addendum 4: build cleared two-host fixture for Local -60 addendum 2.

Synthetic sealed inputs on real roster (329 starts, 987 campaigns) and the real
published prediction/analysis-config at commit 1bbee028..., published to a local
bare repository on /work visible to deepthought2 and deepthought. No production
root, model, campaign, audit fit or protected answer is touched.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

WORK = Path("/var/tmp/pbc-20261218-61-add4-work-a4")
LOCAL_BASE = Path("/var/tmp/pbc-20261218-61-add4")
SHARED = Path("/work/dwong/pbc-20261218-61-add4")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
ROSTER_FILE = WORK / "inputs" / "roster.json"
PROD_A = Path("/var/tmp/pbc-20261218-59-a4c")
PROD_B = Path("/work/dwong/pbc-20261218-59-a4c/campaign-copy")
LOCAL_BRANCH_COMMIT = "a51f70757e11249709d2c6254bd787beb926c50c"
WRAPPER_SHA = "0653411397599c39813f0e8aa25887270ed2d7de2d66c43385170a3a1c032923"
TEST_SHA = "a34c2ebb7660459081cec01ee6ed8c3f5b61bd54a36348db4ab7ac4272b056a9"
PRED_COMMIT = "1bbee0283460019945cc895eeb10e99774976af1"
PRED_PATH = "reports/20261218-4a-confirmation-stage-v2/prediction.json"
PRED_SHA = "43072b059d8dd20cfc4fba04992dd0a2677cbc02e20e4e3039bf2737b603750b"
CFG_PATH = "reports/20261218-4a-confirmation-stage-v2/analysis-config.json"
CFG_SHA = "87d2db995358f1121cf2fed181d46e6d915b27c242608be729f29adb507c38c2"
ROSTER_SHA = "eefe6f51a33da35db2569b8f354c5c4f5008c6b0046670aa534d052c078a6c49"
CODE_COMMIT = "ef936d76b7be9adf4d9d3a13a8506172dee6be8f"
LABELS = ["normal", "stall", "fserror", "prelink", "negative"]
PLAN_TEXT = (
    "## 10. Open decisions\n\n"
    "### 18 December 2026 \u2014 cleared fixture\n\n"
    "| ID | Decision |\n|---|---|\n"
    "| R1-B-4A-CONFIRMATION | Synthetic cleared-fixture row; no authority. |\n"
)
FORECAST_REL = "reports/20261218-61-add4/forecast-digests.json"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S', time.gmtime())}] {msg}", flush=True)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def wj(path, obj):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")


def git(args, cwd=None, env=None, input_bytes=None, check=True):
    e = dict(os.environ)
    e["GIT_TERMINAL_PROMPT"] = "0"
    if env:
        e.update(env)
    proc = subprocess.run(["git", *args], cwd=cwd, env=e,
                          input=input_bytes, capture_output=True)
    out = proc.stdout.decode("utf-8", "replace") if proc.stdout else ""
    err = proc.stderr.decode("utf-8", "replace") if proc.stderr else ""
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {err.strip()}")
    return out.strip(), err.strip(), proc.returncode


def make_commit(pub, files, parent):
    """Create one commit in bare repo pub with exactly files; parent optional."""
    idx = WORK / f"idx-{os.getpid()}-{time.time_ns()}"
    env = {"GIT_INDEX_FILE": str(idx)}
    try:
        git(["-C", str(pub), "read-tree", "--empty"], env=env)
        for rel, raw in sorted(files.items()):
            blob, _, _ = git(["-C", str(pub), "hash-object", "-w", "--stdin"],
                             input_bytes=raw)
            git(["-C", str(pub), "update-index", "--add", "--cacheinfo",
                 f"100644,{blob},{rel}"], env=env)
        tree, _, _ = git(["-C", str(pub), "write-tree"], env=env)
    finally:
        if idx.exists():
            idx.unlink()
    genv = dict(os.environ)
    genv.update({
        "GIT_AUTHOR_NAME": "fixture", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
        "GIT_COMMITTER_NAME": "fixture", "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
    })
    args = ["-C", str(pub), "commit-tree", tree]
    if parent:
        args += ["-p", parent]
    out, _, _ = git(args, env=genv, input_bytes=b"fixture commit\n")
    return out


def snapshot_prod(root):
    names = ["a4_job.py", "a4_start_check.py", "launch_wrapper.py", "lease_runner.py",
             "roster.json", "observed.json", "x_model.json",
             "donor_counts_by_cell_and_fold.json", "folds.json", "clientdeps.sha256"]
    out = {}
    for n in names:
        p = root / n
        out[n] = sha(p) if p.is_file() else None
    out["entries"] = sorted(p.name for p in root.iterdir())
    out["has_pins"] = [(root / n).exists() for n in ("pins-full.json", "pins-first-pair.json")]
    out["has_analysis"] = any((root / n).exists() for n in (
        "confirmation-analysis.json", "confirmation-analysis-receipt.json",
        "confirmation-release-receipt.json", "confirmation-analysis-consumed.json"))
    return out


def rewrite_terminals(root: Path, old: str, new: str):
    changed = 0
    for p in sorted(root.rglob("terminal.json")):
        raw = p.read_bytes()
        if old.encode() in raw:
            p.write_bytes(raw.replace(old.encode(), new.encode()))
            changed += 1
    return changed


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    if LOCAL_BASE.exists() or SHARED.exists():
        raise RuntimeError("fixture base already exists")
    if not ROSTER_FILE.is_file() or sha(ROSTER_FILE) != ROSTER_SHA:
        raise RuntimeError("roster input missing or digest differs")
    if not PROD_A.is_dir() or not PROD_B.is_dir():
        raise RuntimeError("production roots missing")
    prod_before = {"A": snapshot_prod(PROD_A), "B": snapshot_prod(PROD_B)}
    wj(WORK / "prod_before.json", prod_before)
    log("production root snapshots recorded")

    # Sparse code template at Local's addendum-2 commit
    template = WORK / "src-template"
    if template.exists():
        raise RuntimeError("src-template already exists")
    template.mkdir(parents=True)
    git(["-C", str(template), "init", "-q"])
    git(["-C", str(template), "remote", "add", "origin",
         "https://github.com/dowlingwong/Agent_paper_B.git"])
    git(["-C", str(template), "fetch", "-q", "--filter=blob:none", "--depth", "1",
         "origin", "refs/heads/local-20261218-60-a4-confirmation-analysis-release"])
    git(["-C", str(template), "sparse-checkout", "init", "--cone"])
    git(["-C", str(template), "sparse-checkout", "set", "r1", "paperC/seeds"])
    git(["-C", str(template), "-c", "advice.detachedHead=false", "checkout", "-q",
         "--detach", LOCAL_BRANCH_COMMIT])
    if sha(template / "r1/c3/a4_confirmation_release.py") != WRAPPER_SHA:
        raise RuntimeError("template wrapper digest differs")
    if sha(template / "r1/tests/test_a4_confirmation_release.py") != TEST_SHA:
        raise RuntimeError("template test digest differs")
    if git(["-C", str(template), "status", "--porcelain", "--untracked-files=all"])[0]:
        raise RuntimeError("template src dirty")
    log("template src verified at local addendum 2")

    sys.path[:0] = [str(template), str(HARNESS / "src"), str(PYDEPS)]
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    from r1.c3 import a4_confirmation_analysis as CA
    from r1.c3 import a4_confirmation_exports as EX
    from r1.c3 import a4_confirmation_release as CRR
    from r1.c3 import a4_confirmation_roster as CR
    from r1.c3 import a4_exposure_map as EM
    from r1.c3 import a4_pilot_batch as PB
    from r1.c3 import features
    from r1.c3 import p3_split
    from r1.c3.d3.snapshots import config_sha256
    from r1.tests import test_a4_confirmation_release as T
    from r1.tests import test_a4_confirmation_exports as EXT

    roster_raw = ROSTER_FILE.read_bytes()
    roster = json.loads(roster_raw)
    roster_report = CR.check_confirmation_roster(roster)
    if roster["n"] != 329:
        raise RuntimeError("unexpected roster size")
    log(f"roster verified n={roster['n']} starts; campaigns={roster['n']*3}")

    # Fixture publication repository
    SHARED.mkdir(parents=True, mode=0o755)
    # Share the local-branch working tree as Python code dir for both hosts.
    shutil.copytree(template, SHARED / "code",
                    ignore=shutil.ignore_patterns(".git"))
    pub = SHARED / "pub.git"
    git(["init", "--bare", "-q", str(pub)])
    _, err, rc = git(["-C", str(pub), "fetch", "-q", "--depth=1",
                      "https://github.com/dowlingwong/Agent_paper_B.git", PRED_COMMIT],
                     check=False)
    if rc != 0:
        raise RuntimeError(f"fetch published prediction commit failed: {err}")
    pred_raw, _, _ = git(["-C", str(pub), "show", f"{PRED_COMMIT}:{PRED_PATH}"], check=False)
    # show without binary mode may mangle; use cat-file with python subprocess bytes
    pbytes = subprocess.check_output(
        ["git", "-C", str(pub), "show", f"{PRED_COMMIT}:{PRED_PATH}"])
    cbytes = subprocess.check_output(
        ["git", "-C", str(pub), "show", f"{PRED_COMMIT}:{CFG_PATH}"])
    if sha_bytes(pbytes) != PRED_SHA:
        raise RuntimeError("published prediction digest differs")
    if sha_bytes(cbytes) != CFG_SHA:
        raise RuntimeError("published analysis config digest differs")
    log("published prediction and analysis config fetched and verified")

    main_commit = make_commit(pub, {"docs/r1/PLAN.md": PLAN_TEXT.encode("utf-8")}, None)
    git(["-C", str(pub), "update-ref", "refs/heads/main", main_commit])
    git(["-C", str(pub), "symbolic-ref", "HEAD", "refs/heads/main"])

    # Build base fixture tree under LOCAL_BASE
    base = LOCAL_BASE / "base"
    base.mkdir(parents=True, mode=0o700)
    audits = CA._synthetic_audits(roster, effect=0.5, variance=0.02)
    mlp_start = {"train.py": "MAX_ITER = 40\nALPHA = 1e-4\n"}
    openml_start = {"config.yaml": (
        "model_type: logistic_regression\nC: 0.15\nmax_depth: 5\n"
        "scaler: standard\nclass_weight: balanced\nn_estimators: 100\n"
        "learning_rate: 0.05\nimputer: most_frequent\nmax_iter: 1000\n")}
    mlp_edits = (
        ("kept", {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}),
        ("discarded", {"symbol": "ALPHA", "old": "1e-4", "new": "1e-5", "path": "train.py"}),
        ("skipped", {"symbol": "BATCH_SIZE", "old": "64", "new": "32", "path": "train.py"}))
    openml_edits = (
        ("kept", {"symbol": "C", "old": "0.15", "new": "0.3", "path": "config.yaml"}),
        ("discarded", {"symbol": "max_depth", "old": "5", "new": "7", "path": "config.yaml"}),
        ("skipped", {"symbol": "n_estimators", "old": "100", "new": "200",
                     "path": "config.yaml"}))

    def node_start(task):
        return dict(openml_start if task.startswith("openml_") else mlp_start)

    def node_edits(task):
        return openml_edits if task.startswith("openml_") else mlp_edits

    start_sha_by_cid = {s["campaign_id"]: config_sha256(node_start(s["task"]))
                        for s in roster["starts"]}
    for row in audits["starts"]:
        key = f"{row['node']}__s{row['start_seed']}"
        row["config_sha256"] = start_sha_by_cid[key]
    for rec in audits["campaigns"]:
        rec["start_config_sha256"] = start_sha_by_cid[rec["campaign_id"]]
        rec["final_config_sha256"] = config_sha256(
            features.apply_edit(node_start(rec["node"]), node_edits(rec["node"])[0][1]))
    plan = CA._synthetic_plan(roster, audits)
    plan_by_key = {(r["campaign_id"], r["arm"]): r for r in plan["campaigns"]}
    constants = {"nodes": {t: {"sigma_node": 1.0} for t in CA.TASKS}}
    constants_raw = CA._raw_json(constants)
    constants_sha = sha_bytes(constants_raw)
    T._pins_doc(base, base, roster, ROSTER_SHA, constants_sha)
    batch_out = base / "batch-output"
    batch_out.mkdir()
    log("building 987 synthetic campaigns (one with a valid retry)")
    retry_cid = roster["starts"][0]["campaign_id"]
    for start in roster["starts"]:
        seed_value = start["start_seed"]
        task = start["task"]
        start_cfg = node_start(task)
        _, edit1 = node_edits(task)[0]
        _, edit2 = node_edits(task)[1]
        _, edit3 = node_edits(task)[2]
        row1 = EXT._ledger_row(1, "kept", seed=seed_value, structured_edit=edit1)
        row2 = EXT._ledger_row(2, "discarded", seed=seed_value, structured_edit=edit2)
        row3 = EXT._ledger_row(3, "skipped", seed=seed_value, worker_mode="control_plane",
                               skip_reason="prior_no_gain", structured_edit=edit3,
                               execution="failed", validity="invalid", metrics={})
        rows = [row1, row2, row3]
        final_cfg = features.apply_edit(start_cfg, edit1)
        start_sha = config_sha256(start_cfg)
        for arm in start["arm_order"]:
            retried = (start["campaign_id"] == retry_cid and arm == "F")
            attempts = [1, 2] if retried else [1]
            for attempt_no in attempts:
                status = "INFRASTRUCTURE_STOP" if (retried and attempt_no == 1) else "COMPLETE"
                ended_on = "campaign_error" if status != "COMPLETE" else "no_fundable_candidate"
                adir, terminal = EXT._write_attempt(
                    batch_out / "fixture-attempts", roster, start, arm,
                    attempt=attempt_no, ledger_rows=rows, ended_on=ended_on,
                    status=status,
                    error=("synthetic infrastructure stop" if status != "COMPLETE" else None),
                    final_config=final_cfg,
                    terminal_spending={"worker_runs": 2, "manager_requests": 0,
                                       "reconciled": True})
                cdir = adir / "chunk" / "campaigns" / start["campaign_id"]
                snapshot_path = cdir / "snapshots" / "final.json"
                snapshot = json.loads(snapshot_path.read_bytes())
                snapshot["start_config"] = start_cfg
                snapshot["incumbent_config"] = final_cfg
                snapshot["config_sha256"] = config_sha256(final_cfg)
                snapshot_path.write_bytes(
                    (json.dumps(snapshot, sort_keys=True) + "\n").encode())
                shadow_path = cdir / "shadow.jsonl"
                shadow_path.write_bytes(b"")
                terminal["start_files_sha256"] = start_sha
                terminal["prediction_ledger_sha256"] = sha_bytes(
                    (cdir / "a4_ledger.jsonl").read_bytes())
                terminal["ledger_sha256"] = terminal["prediction_ledger_sha256"]
                terminal["shadow_sha256"] = sha_bytes(shadow_path.read_bytes())
                terminal["final_snapshot_sha256"] = sha_bytes(snapshot_path.read_bytes())
                terminal["audit_seeds"] = list(start["audit_seeds"])
                terminal["arm_order"] = list(start["arm_order"])
                terminal["repetition"] = 0
                (adir / "terminal.json").write_bytes(T._json_bytes(terminal))
                if attempt_no == attempts[-1]:
                    pr = plan_by_key[(start["campaign_id"], arm)]
                    pr["attempt"] = attempt_no
                    pr["terminal_status"] = "COMPLETE"
                    pr["manifest_sha256"] = terminal["manifest_sha256"]
                    pr["start_files_sha256"] = start_sha
                    pr["prediction_ledger_sha256"] = terminal["prediction_ledger_sha256"]
                    pr["shadow_sha256"] = terminal["shadow_sha256"]
                    pr["repetition"] = 0
                    pr["configs"][0]["config_sha256"] = start_sha
                    pr["configs"][1]["final_snapshot_sha256"] = \
                        terminal["final_snapshot_sha256"]
    log("attempts built")

    plan_raw = CA._raw_json(plan)
    plan_sha = sha_bytes(plan_raw)
    plan_canonical = sha_bytes(json.dumps(
        plan, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())
    audits["plan_sha256"] = plan_sha
    audits["plan_canonical_sha256"] = plan_canonical
    audits_raw = CA._raw_json(audits)
    audits_sha = sha_bytes(audits_raw)
    sums_raw = f"{audits_sha}  audit_records.json\n".encode()
    audits_doc = json.loads(audits_raw)
    forecast_doc = {
        "schema": "paperb_a4_forecast_digests/v1",
        "job_id": "synthetic-release",
        "entries": [], "entry_count": 0,
        "note": "cleared synthetic fixture compute/20261218-61 addendum 4; no authority",
    }
    forecast_raw = T._json_bytes(forecast_doc)
    forecast_sha = sha_bytes(forecast_raw)
    base_job = "fixture-add4-base"
    audit_dir = base / "audit" / base_job
    out = audit_dir / "out"
    out.mkdir(parents=True)
    (audit_dir / "audit-plan.json").write_bytes(plan_raw)
    (out / "audit_records.json").write_bytes(audits_raw)
    (out / "SHA256SUMS").write_bytes(sums_raw)
    wj(out / "audit_fits_state.json", {
        "schema": "paperb_a4_audit_fits_state/v1",
        "fits_started": 4480, "charged_cpu_seconds": 100.0,
        "whole_audit_repeat_used": False, "fits_limit": 13160,
    })
    (base / "roster.json").write_bytes(roster_raw)
    (base / "constants.json").write_bytes(constants_raw)
    (base / "forecast-digests.json").write_bytes(forecast_raw)
    (base / "analysis-config.json").write_bytes(cbytes)
    opportunities = EX.extract_opportunities(
        roster, [batch_out], arms=("F", "X"), plan_text=PLAN_TEXT)
    row0 = opportunities[0]
    insts = p3_split.load(p3_split.V2_PATH)["t0"]["nodes"][row0["node"]]["train"]
    input_path = base / "fixture-map-input.jsonl"
    input_raw = (json.dumps({
        "proposal_id": "release:t", "instance": insts[0],
        "node": row0["node"], "prompt": row0["prompt"],
    }, sort_keys=True, separators=(",", ":")) + "\n").encode()
    input_path.write_bytes(input_raw)
    map_doc = EM.build_map([("release_train", str(input_path), sha_bytes(input_raw))])
    # Keep the exposure map bytes identical on every pair root; its path string
    # points at the base fixture input which stays on deepthought2.
    map_raw = T._json_bytes(map_doc)
    (base / "exposure_map.json").write_bytes(map_raw)
    map_sha = sha_bytes(map_raw)
    log(f"audits_sha={audits_sha[:12]} plan_sha={plan_sha[:12]} forecast_sha={forecast_sha[:12]}")

    # Forecast commit descends from actual published commit 1bbee028...
    c1 = make_commit(pub, {FORECAST_REL: forecast_raw}, PRED_COMMIT)
    # Seal docs and commit
    seals = {}
    seal_files = {}
    for label in LABELS:
        job_id = f"fixture-add4-{label}"
        seal = {
            "schema": "paperb_a4_audit_seal/v1", "job_id": job_id,
            "created_utc": "2026-12-18T00:00:00Z",
            "audit_records_path": "out/audit_records.json",
            "audit_records_bytes": len(audits_raw),
            "audit_records_sha256": audits_sha,
            "audit_sums_path": "out/SHA256SUMS",
            "audit_sums_bytes": len(sums_raw),
            "audit_sums_sha256": sha_bytes(sums_raw),
            "audit_plan_path": "audit-plan.json",
            "audit_plan_bytes": len(plan_raw),
            "audit_plan_sha256": plan_sha,
            "audit_plan_canonical_sha256": plan_canonical,
            "forecast_digests_commit": c1,
            "forecast_digests_path": FORECAST_REL,
            "forecast_digests_sha256": forecast_sha,
            "constants_path": "constants.json",
            "constants_sha256": constants_sha,
            "note": "digests only; cleared synthetic fixture compute/20261218-61 add4",
        }
        raw = T._json_bytes(seal)
        rel = f"reports/20261218-61-add4/{label}/audit-seal.json"
        seals[label] = {"job_id": job_id, "rel": rel, "raw": raw,
                        "sha": sha_bytes(raw)}
        seal_files[rel] = raw
    c2 = make_commit(pub, seal_files, c1)
    git(["-C", str(pub), "update-ref", "refs/heads/coord/coordinator", c2])
    log(f"published fixture branches main={main_commit[:10]} coord={c2[:10]} forecast={c1[:10]}")

    context = {
        "task": "compute/20261218-61", "addendum": 4,
        "local_branch_commit": LOCAL_BRANCH_COMMIT,
        "wrapper_sha256": WRAPPER_SHA, "test_sha256": TEST_SHA,
        "published_prediction_commit": PRED_COMMIT,
        "published_prediction_sha256": PRED_SHA,
        "published_config_sha256": CFG_SHA,
        "published_forecast_commit": c1,
        "seal_commit": c2,
        "main_commit": main_commit,
        "published_bare": str(pub),
        "code_dir": str(SHARED / "code"),
        "roster_file_sha256": ROSTER_SHA,
        "roster_sha256": roster["roster_sha256"],
        "n_starts": roster["n"], "n_campaigns": len(plan["campaigns"]),
        "n_attempts": len(plan["campaigns"]) + 1,
        "retry_campaign_id": retry_cid,
        "constants_sha256": constants_sha,
        "audits_sha256": audits_sha, "audit_plan_sha256": plan_sha,
        "audit_plan_canonical_sha256": plan_canonical,
        "audit_sums_sha256": sha_bytes(sums_raw),
        "forecast_sha256": forecast_sha,
        "map_sha256": map_sha,
        "plan_text": PLAN_TEXT,
        "pairs": {},
    }

    for label in LABELS:
        log(f"build pair {label}")
        s = seals[label]
        job_id = s["job_id"]
        run_root = LOCAL_BASE / f"run-{label}"
        copy_root = SHARED / f"copy-{label}"
        shutil.copytree(base, run_root, symlinks=True)
        rewrite_terminals(run_root, str(base), str(run_root))
        src_audit = run_root / "audit" / base_job
        dst_audit = run_root / "audit" / job_id
        src_audit.rename(dst_audit)
        (dst_audit / "audit-seal.json").write_bytes(s["raw"])
        for tp in list(run_root.rglob("terminal.json"))[:5]:
            doc = json.loads(tp.read_bytes())
            if tp.read_bytes() != T._json_bytes(doc):
                raise RuntimeError("terminal not canonical after rewrite")
            if doc.get("manifest_path") and not str(doc["manifest_path"]).startswith(str(run_root)):
                raise RuntimeError("terminal path rewrite failed")
        pins_full, pins_first = T._pins_doc(run_root, copy_root, roster, ROSTER_SHA,
                                            constants_sha)
        limits_full = dict(pins_full["limits"])
        limits_full.update({
            "pair_hours_first": 221.19375, "pair_hours_retry": 22.119375,
            "charged_runs_first": 19740, "charged_runs_retry": 1974,
            "manager_requests_first": 78960, "manager_requests_retry": 7896,
            "audit_fits": 13160, "audit_cpu_hours": 33.68,
            "bounded_pair_hours_per_campaign": 221.19375 / 987,
            "manager_request_timeout_s": 600.0, "max_attempts": 2,
        })
        limits_first = dict(limits_full, audit_fits=40)
        for doc, limits in ((pins_full, limits_full), (pins_first, limits_first)):
            doc["code_commit"] = CODE_COMMIT
            doc["limits"] = dict(limits)
            for tmpl in (doc["d3"], doc.get("d3_templates", {}).get("L", {})):
                tmpl["constants"] = {"path": "constants.json", "sha256": constants_sha}
            PB.validate_pins(doc, roster=roster)
        pins_full_raw = T._json_bytes(pins_full)
        pins_first_raw = T._json_bytes(pins_first)
        pins_full_sha = sha_bytes(pins_full_raw)
        pins_first_sha = sha_bytes(pins_first_raw)
        batch_doc = {
            "schema": PB.RESULT_SCHEMA, "status": "COMPLETE", "stop_reason": None,
            "pins_sha256": pins_full_sha,
            "usage": {
                "pair_hours_first": 10.0, "pair_hours_retry": 0.0,
                "charged_runs_first": 1976, "charged_runs_retry": 0,
                "manager_requests_first": 0, "manager_requests_retry": 0,
                "audit_fits": 4480,
            },
        }
        batch_raw = T._json_bytes(batch_doc)
        (run_root / "pins-full.json").write_bytes(pins_full_raw)
        (run_root / "pins-first-pair.json").write_bytes(pins_first_raw)
        (run_root / "batch-output" / "batch_result.json").write_bytes(batch_raw)
        git(["clone", "-q", "--no-checkout", "-b", "main", str(pub), str(run_root / "src")])
        git(["-C", str(run_root / "src"), "fetch", "-q", "--no-tags", "origin",
             "refs/heads/main:refs/remotes/origin/main",
             "refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"])
        # The copy root is an empty directory where only the consumption record is
        # written for normal/prelink/negative. For stall/fserror the later refusal
        # calls run from the copy root (and its deepthought alias); they refuse at
        # _verify_release as soon as the consumption record is seen, so only the
        # seal/plan/pins/config/map/roster/batch-result/audit-state/src inputs are needed.
        copy_root.mkdir(parents=True)
        if label in ("stall", "fserror"):
            for rel in ("roster.json", "constants.json", "forecast-digests.json",
                        "analysis-config.json", "exposure_map.json"):
                shutil.copy2(base / rel, copy_root / rel)
            c_audit = copy_root / "audit" / job_id
            (c_audit / "out").mkdir(parents=True)
            for rel in ("audit-plan.json", "out/audit_records.json",
                        "out/SHA256SUMS", "out/audit_fits_state.json"):
                shutil.copy2(dst_audit / rel, c_audit / rel)
            (c_audit / "audit-seal.json").write_bytes(s["raw"])
            (copy_root / "batch-output").mkdir()
            (copy_root / "batch-output" / "batch_result.json").write_bytes(batch_raw)
            (copy_root / "pins-full.json").write_bytes(pins_full_raw)
            (copy_root / "pins-first-pair.json").write_bytes(pins_first_raw)
            git(["clone", "-q", "--no-checkout", "-b", "main", str(pub), str(copy_root / "src")])
            git(["-C", str(copy_root / "src"), "fetch", "-q", "--no-tags", "origin",
                 "refs/heads/main:refs/remotes/origin/main",
                 "refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"])
        # wrapper preflight reads on run root src
        row = CRR._read_published_plan_row(run_root / "src")
        if row.get("id") != CA.PLAN_ROW_ID or row.get("present") is not True:
            raise RuntimeError("fixture published PLAN row check failed")
        doc, seen_sha, seen_commit, seen_rel = CRR._read_published_audit_seal(
            run_root / "src", f"{c2}:{s['rel']}")
        if seen_sha != s["sha"] or seen_commit != c2 or seen_rel != s["rel"]:
            raise RuntimeError("fixture seal read failed")
        pred_doc, pred_seen = CRR._read_published_binding(
            run_root / "src", PRED_PATH, PRED_SHA, "prediction")
        cfg_seen = CRR._read_published_binding(
            run_root / "src", CFG_PATH, CFG_SHA, "analysis config")
        check_cfg = sha(run_root / "analysis-config.json")
        if check_cfg != CFG_SHA:
            raise RuntimeError("fixture root config digest differs")
        context["pairs"][label] = {
            "job_id": job_id, "seal_job_id": job_id,
            "run_root": str(run_root), "copy_root": str(copy_root),
            "seal_spec": f"{c2}:{s['rel']}", "seal_sha256": s["sha"],
            "seal_rel": s["rel"], "alias_path": f"/var/tmp/pbc-20261218-61-add4-alias-{label}",
            "expected_roster_sha256": ROSTER_SHA,
            "expected_pins_full_sha256": pins_full_sha,
            "expected_pins_first_pair_sha256": pins_first_sha,
            "expected_map_sha256": map_sha,
            "expected_config_sha256": CFG_SHA,
            "attempt_terminals": len(list((run_root / "batch-output").rglob("terminal.json"))),
        }
        log(f"pair {label} ready terminals={context['pairs'][label]['attempt_terminals']}")

    # Copy context to shared so deepthought side can read it
    wj(SHARED / "fixture_context.json", context)
    wj(WORK / "fixture_context.json", context)
    prod_after = {"A": snapshot_prod(PROD_A), "B": snapshot_prod(PROD_B)}
    wj(WORK / "prod_after.json", prod_after)
    if prod_before != prod_after:
        raise RuntimeError("production roots changed during setup")
    summary = {
        "ok": True, "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "published_bare": str(pub),
        "code_dir": str(SHARED / "code"), "seal_commit": c2,
        "forecast_commit": c1, "main_commit": main_commit,
        "pairs": list(context["pairs"]), "production_unchanged": True,
        "wrapper_sha256": WRAPPER_SHA, "test_sha256": TEST_SHA,
    }
    wj(WORK / "setup_summary.json", summary)
    log("SETUP DONE")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        log(f"SETUP FAILED: {type(exc).__name__}: {exc}")
        raise
