#!/usr/bin/env python3
"""compute/20261218-61 addendum 4: Linux retest of Local -60 addendum 2 (deepthought2 side)."""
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
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
SHARED = Path("/work/dwong/pbc-20261218-61-add4")
PROD_A = Path("/var/tmp/pbc-20261218-59-a4c")
PROD_B = Path("/work/dwong/pbc-20261218-59-a4c/campaign-copy")
FINAL = "confirmation-analysis-consumed.json"
EVID = WORK / "evidence"
CODE_DIR = "/work/dwong/pbc-20261218-61-add4/code"
RESULTS = {
    "task": "compute/20261218-61", "addendum": 4, "side": "deepthought2",
    "host": os.uname().nodename,
    "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "checks": {}, "failures": [], "result_lines": [],
}
LOG = []

PLANTED_RUNNER = r'''#!/usr/bin/env python3
import os, sys, time
from pathlib import Path
from r1.c3 import a4_confirmation_release as CR

mode = sys.argv[1]
args = sys.argv[2:]
copy_root = Path(os.environ["PBC_PLANT_COPY_ROOT"]).resolve()
if mode == "fsync_stall":
    real_fsync = CR._fsync_directory
    def planted_fsync(target):
        if Path(target).resolve() == copy_root:
            time.sleep(60)
        return real_fsync(target)
    CR._fsync_directory = planted_fsync
elif mode == "fsync_error":
    real_fsync = CR._fsync_directory
    def planted_fsync(target):
        if Path(target).resolve() == copy_root:
            raise OSError("planted copy directory fsync error")
        return real_fsync(target)
    CR._fsync_directory = planted_fsync
elif mode == "prelink_error_once":
    marker = Path(os.environ["PBC_PLANT_MARKER"])
    real_link = CR.os.link
    def planted_link(src, dst):
        d = Path(dst)
        if d.name == CR.CONSUMPTION_FILENAME and d.parent.resolve() == copy_root and not marker.exists():
            marker.write_text("planted-prelink-error\n")
            raise OSError("planted copy link error before final record")
        return real_link(src, dst)
    CR.os.link = planted_link
elif mode == "prediction_diff":
    CR.PUBLISHED_PREDICTION_SHA256 = "0" * 64
else:
    raise SystemExit("unknown planted mode: " + mode)
raise SystemExit(CR.main(args))
'''


def log(msg):
    line = f"[{time.strftime('%H:%M:%S', time.gmtime())}] {msg}"
    LOG.append(line)
    print(line, flush=True)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def rj(path):
    return json.loads(Path(path).read_text())


def jbytes(obj):
    return (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()


def check(name, cond, detail=None, *, result_line=False):
    RESULTS["checks"][name] = {"ok": bool(cond), "detail": detail}
    if not cond:
        RESULTS["failures"].append(name)
    if result_line:
        RESULTS["result_lines"].append(
            {"check": name, "ok": bool(cond), "detail": detail})
    log(("CHECK PASS " if cond else "CHECK FAIL ") + name +
        ("" if cond else f": {detail!r}"))
    return bool(cond)


def save():
    RESULTS["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    RESULTS["log"] = LOG
    (WORK / "run_results_a.json").write_text(
        json.dumps(RESULTS, indent=1, sort_keys=True, allow_nan=False) + "\n")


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


def cli_for(pair, job_id, planted=None, root=None):
    run_root = Path(pair["run_root"])
    copy_root = Path(pair["copy_root"])
    use_root = Path(root) if root is not None else run_root
    wrapper_args = [
        "--root", str(use_root), "--job-id", job_id,
        "--seal-commit", pair["seal_spec"],
        "--expected-roster-sha256", pair["expected_roster_sha256"],
        "--expected-pins-full-sha256", pair["expected_pins_full_sha256"],
        "--expected-pins-first-pair-sha256", pair["expected_pins_first_pair_sha256"],
        "--expected-root", str(run_root),
        "--expected-copy-root", str(copy_root),
        "--config", str(use_root / "analysis-config.json"),
        "--exposure-map", str(use_root / "exposure_map.json"),
        "--expected-map-sha256", pair["expected_map_sha256"],
    ]
    if planted:
        cmd = [sys.executable, "-B", str(WORK / "planted_runner.py"), planted, *wrapper_args]
    else:
        cmd = [sys.executable, "-B", "-m", "r1.c3.a4_confirmation_release", *wrapper_args]
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{CODE_DIR}:{HARNESS}/src:{PYDEPS}"
    env["AR_HARNESS_ROOT"] = str(HARNESS)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PBC_PLANT_COPY_ROOT"] = str(copy_root)
    env["PBC_PLANT_MARKER"] = str(WORK / f"planted_marker_{job_id}")
    return cmd, env, use_root


def run_cli(label, pair, job_id, planted=None, root=None, timeout=600):
    cmd, env, cwd = cli_for(pair, job_id, planted, root)
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=str(cwd), env=env, text=True,
                          capture_output=True, timeout=timeout)
    dt = time.time() - t0
    out_p = WORK / f"cli_{label}_{job_id}.out"
    err_p = WORK / f"cli_{label}_{job_id}.err"
    out_p.write_text(proc.stdout)
    err_p.write_text(proc.stderr)
    log(f"CLI {label} job={job_id} rc={proc.returncode} dt={dt:.2f}s")
    return {"rc": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr,
            "seconds": dt, "out_path": str(out_p), "err_path": str(err_p)}


def rec_state(root):
    fin = root / FINAL
    temps = sorted(p.name for p in root.glob(f".{FINAL}*.tmp"))
    return {
        "final_exists": fin.is_file(), "final_symlink": fin.is_symlink(),
        "final_sha": sha(fin) if fin.is_file() else None,
        "temps": temps,
        "analysis_exists": (root / "confirmation-analysis.json").exists(),
        "analysis_receipt_exists": (root / "confirmation-analysis-receipt.json").exists(),
        "release_receipt_exists": (root / "confirmation-release-receipt.json").exists(),
        "exports_exists": (root / "confirmation-exports").exists(),
    }


def no_outputs(root):
    s = rec_state(root)
    return not (s["analysis_exists"] or s["analysis_receipt_exists"] or
                s["release_receipt_exists"] or s["exports_exists"])


def valid_record(path, expected_root, job_id, seal_sha):
    if not path.is_file() or path.is_symlink():
        return False
    try:
        d = rj(path)
    except Exception:
        return False
    return (d.get("schema") == "paperb_a4_confirmation_analysis_consumption/v1" and
            d.get("job_id") == job_id and d.get("seal_digest") == seal_sha and
            Path(d.get("root", "")).resolve(strict=False) == Path(expected_root).resolve())


def main():
    EVID.mkdir(parents=True, exist_ok=True)
    ctx = rj(WORK / "fixture_context.json")
    (WORK / "planted_runner.py").write_text(PLANTED_RUNNER)
    prod_before = {"A": snapshot_prod(PROD_A), "B": snapshot_prod(PROD_B)}
    normal_pair = ctx["pairs"]["normal"]
    nrun = Path(normal_pair["run_root"])
    sys.path[:0] = [str(Path(ctx["code_dir"])), str(HARNESS / "src"), str(PYDEPS)]
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    from r1.c3 import a4_confirmation_release as CRR
    check("fixture_code_is_local_addendum_2",
          sha(Path(ctx["code_dir"]) / "r1/c3/a4_confirmation_release.py") ==
          ctx["wrapper_sha256"] ==
          "0653411397599c39813f0e8aa25887270ed2d7de2d66c43385170a3a1c032923",
          {"wrapper_sha": sha(Path(ctx["code_dir"]) / "r1/c3/a4_confirmation_release.py"),
           "context_sha": ctx["wrapper_sha256"]}, result_line=True)
    check("fixture_scale", ctx["n_starts"] == 329 and ctx["n_campaigns"] == 987 and
          ctx["n_attempts"] == 988, {k: ctx[k] for k in
          ("n_starts", "n_campaigns", "n_attempts", "retry_campaign_id")})

    # ---- (1) normal path once
    log("RUN normal path")
    npair = ctx["pairs"]["normal"]
    nrun, ncopy = Path(npair["run_root"]), Path(npair["copy_root"])
    njob = "fixture-add4-normal-1"
    res = run_cli("normal", npair, njob)
    check("normal_cli_rc0", res["rc"] == 0,
          res["stdout"][-500:] + res["stderr"][-500:], result_line=True)
    summary = None
    try:
        summary = json.loads(res["stdout"].strip().splitlines()[-1])
    except Exception:
        pass
    check("normal_summary_json", isinstance(summary, dict) and
          summary.get("job_id") == njob and
          summary.get("release_receipt") == str(nrun / "confirmation-release-receipt.json"),
          summary, result_line=True)
    cons_run_path = nrun / FINAL
    cons_copy_path = ncopy / FINAL
    check("normal_both_records_valid",
          valid_record(cons_run_path, nrun, njob, npair["seal_sha256"]) and
          valid_record(cons_copy_path, ncopy, njob, npair["seal_sha256"]),
          {"run": rec_state(nrun), "copy": rec_state(ncopy)}, result_line=True)
    check("normal_no_temp_files_left",
          not rec_state(nrun)["temps"] and not rec_state(ncopy)["temps"],
          {"run": rec_state(nrun)["temps"], "copy": rec_state(ncopy)["temps"]})
    receipt_path = nrun / "confirmation-release-receipt.json"
    receipt = rj(receipt_path) if receipt_path.is_file() else {}
    pred = receipt.get("prediction") or {}
    ledger = receipt.get("ledger") or {}
    check("normal_receipt_prediction_and_config_digests",
          pred.get("commit") == ctx["published_prediction_commit"] and
          pred.get("path") == "reports/20261218-4a-confirmation-stage-v2/prediction.json" and
          pred.get("sha256") == ctx["published_prediction_sha256"] and
          pred.get("analysis_config_path") ==
          "reports/20261218-4a-confirmation-stage-v2/analysis-config.json" and
          pred.get("analysis_config_sha256") == ctx["published_config_sha256"] and
          (receipt.get("inputs") and isinstance(receipt["inputs"], list) and any(
              e.get("role") == "analysis_config" and
              e.get("sha256") == ctx["published_config_sha256"] for e in receipt["inputs"])),
          pred, result_line=True)
    check("normal_receipt_ledger_digests",
          ledger.get("plan_sha256") == ctx["audit_plan_sha256"] and
          ledger.get("campaigns") == 987 and ledger.get("attempts") == 988 and
          isinstance(ledger.get("final_attempts_sha256"), str) and
          len(ledger.get("final_attempts_sha256", "")) == 64,
          ledger, result_line=True)
    verification_ok = False
    publication_entries = []
    try:
        verified = CRR.verify_release_for_publication(
            nrun / "confirmation-analysis.json", receipt_path, nrun)
        publication_entries = CRR.publication_export_entries(
            nrun / "confirmation-analysis.json", receipt_path, nrun)
        verification_ok = bool(verified) and len(publication_entries) == 3
    except Exception as exc:
        log(f"publication verification error: {exc!r}")
    check("normal_release_receipt_verified_and_three_exports",
          verification_ok and len(publication_entries) == 3,
          {"verification_ok": verification_ok,
           "publication_entries": [str(p) for p, _ in publication_entries]},
          result_line=True)
    check("normal_analysis_and_three_exports_exist",
          (nrun / "confirmation-analysis.json").is_file() and
          all((nrun / "confirmation-exports" / n).is_file()
              for n in ("accounting.json", "switch.json", "exposure.json")),
          rec_state(nrun))
    # copy evidence copies for report
    for p, name in ((receipt_path, "normal-release-receipt.json"),
                    (cons_run_path, "normal-consumed-run.json"),
                    (cons_copy_path, "normal-consumed-copy.json"),
                    (nrun / "confirmation-analysis.json", "normal-analysis.json")):
        if p.is_file():
            shutil.copy2(p, EVID / name)

    # ---- (2) stall after copy link -> consumed, irreversible refusal from both roots
    log("RUN stall after copy link")
    spair = ctx["pairs"]["stall"]
    srun, scopy = Path(spair["run_root"]), Path(spair["copy_root"])
    sjob = "fixture-add4-stall-1"
    res = run_cli("stall", spair, sjob, planted="fsync_stall")
    check("stall_after_link_refused_as_consumed",
          res["rc"] == 2 and "STOP: release_already_consumed" in res["stdout"],
          {"rc": res["rc"], "stdout": res["stdout"][-300:]}, result_line=True)
    check("stall_bounded_wait",
          20.0 <= res["seconds"] <= 75.0, {"seconds": res["seconds"]}, result_line=True)
    srec_copy = scopy / FINAL
    srec_run = srun / FINAL
    check("stall_copy_record_kept_and_valid",
          valid_record(srec_copy, scopy, sjob, spair["seal_sha256"]),
          rec_state(scopy), result_line=True)
    check("stall_no_run_record_no_outputs",
          not srec_run.exists() and no_outputs(srun) and no_outputs(scopy),
          {"run": rec_state(srun), "copy": rec_state(scopy)}, result_line=True)
    scopy_sha_before = sha(srec_copy)
    for label, root, jid in (("stall", srun, "after-stall-root"),
                             ("stall", scopy, "after-stall-copy")):
        r2 = run_cli(f"{label}_{jid}", spair, jid, root=root)
        check(f"after_stall_refused_{jid}",
              r2["rc"] == 2 and "STOP: release_already_consumed" in r2["stdout"],
              {"rc": r2["rc"], "stdout": r2["stdout"][-300:]}, result_line=True)
    check("stall_copy_record_unchanged", sha(srec_copy) == scopy_sha_before)
    (SHARED / "alias_trigger_stall.json").write_text(json.dumps({
        "label": "stall", "job_id": sjob, "copy_root": str(scopy),
        "copy_record_sha256": scopy_sha_before,
        "expected_map_sha256": spair["expected_map_sha256"],
    }, sort_keys=True) + "\n")

    # ---- (3) fsync error after copy link -> consumed
    log("RUN fsync error after copy link")
    epair = ctx["pairs"]["fserror"]
    erun, ecopy = Path(epair["run_root"]), Path(epair["copy_root"])
    ejob = "fixture-add4-fserror-1"
    res = run_cli("fserror", epair, ejob, planted="fsync_error")
    check("fserror_after_link_refused_as_consumed",
          res["rc"] == 2 and "STOP: release_already_consumed" in res["stdout"],
          {"rc": res["rc"], "stdout": res["stdout"][-300:]}, result_line=True)
    erec_copy = ecopy / FINAL
    check("fserror_copy_record_kept_and_valid",
          valid_record(erec_copy, ecopy, ejob, epair["seal_sha256"]),
          rec_state(ecopy), result_line=True)
    check("fserror_no_run_record_no_outputs",
          not (erun / FINAL).exists() and no_outputs(erun) and no_outputs(ecopy),
          {"run": rec_state(erun), "copy": rec_state(ecopy)}, result_line=True)
    ecopy_sha_before = sha(erec_copy)
    for label, root, jid in (("fserror", erun, "after-fserror-root"),
                             ("fserror", ecopy, "after-fserror-copy")):
        r2 = run_cli(f"{label}_{jid}", epair, jid, root=root)
        check(f"after_fserror_refused_{jid}",
              r2["rc"] == 2 and "STOP: release_already_consumed" in r2["stdout"],
              {"rc": r2["rc"], "stdout": r2["stdout"][-300:]}, result_line=True)
    check("fserror_copy_record_unchanged", sha(erec_copy) == ecopy_sha_before)
    (SHARED / "alias_trigger_fserror.json").write_text(json.dumps({
        "label": "fserror", "job_id": ejob, "copy_root": str(ecopy),
        "copy_record_sha256": ecopy_sha_before,
        "expected_map_sha256": epair["expected_map_sha256"],
    }, sort_keys=True) + "\n")

    # ---- (4) failure before link -> no record, retry allowed
    log("RUN failure before link and retry")
    ppair = ctx["pairs"]["prelink"]
    prun, pcopy = Path(ppair["run_root"]), Path(ppair["copy_root"])
    pjob = "fixture-add4-prelink-1"
    res = run_cli("prelink_error", ppair, pjob, planted="prelink_error_once")
    check("prelink_error_no_record",
          res["rc"] == 2 and "STOP: release_copy_write_failed" in res["stdout"] and
          not (prun / FINAL).exists() and not (pcopy / FINAL).exists() and
          no_outputs(prun) and no_outputs(pcopy),
          {"rc": res["rc"], "stdout": res["stdout"][-300:]}, result_line=True)
    marker = WORK / f"planted_marker_{pjob}"
    check("prelink_marker_present", marker.is_file(), str(marker))
    res2 = run_cli("prelink_retry", ppair, "fixture-add4-prelink-retry")
    check("prelink_retry_succeeds",
          res2["rc"] == 0 and valid_record(prun / FINAL, prun, "fixture-add4-prelink-retry",
                                           ppair["seal_sha256"]) and
          valid_record(pcopy / FINAL, pcopy, "fixture-add4-prelink-retry",
                       ppair["seal_sha256"]) and
          (prun / "confirmation-release-receipt.json").is_file(),
          {"rc": res2["rc"], "stdout_tail": res2["stdout"][-300:],
           "stderr": res2["stderr"][-300:]}, result_line=True)

    # ---- (5) negative ledger and prediction/config checks
    log("RUN negative ledger/prediction/config checks")
    gpair = ctx["pairs"]["negative"]
    grun, gcopy = Path(gpair["run_root"]), Path(gpair["copy_root"])
    grun_s = str(grun)
    attempts = sorted(p for p in (grun / "batch-output").rglob("attempt-*") if p.is_dir())
    target = None
    retry_cid = ctx["retry_campaign_id"]
    for a in attempts:
        cid = a.parent.parent.name
        arm = a.parent.name
        if not (cid == retry_cid and arm == "F"):
            target = a
            break
    if target is None:
        raise RuntimeError("no single-attempt campaign candidate")
    term_path = target / "terminal.json"
    term_raw = term_path.read_bytes()
    log(f"negative target {target.relative_to(grun)}")

    def neg_call(name, expected_code, planted=None, root=None, job=None):
        jid = job or f"fixture-add4-neg-{name}"
        r = run_cli(f"neg_{name}", gpair, jid, planted=planted, root=root)
        check(f"negative_{name}_refusal",
              r["rc"] == 2 and f"STOP: {expected_code}" in r["stdout"],
              {"rc": r["rc"], "stdout": r["stdout"][-300:],
               "stderr": r["stderr"][-300:]}, result_line=True)
        check(f"negative_{name}_no_records_no_outputs",
              not (grun / FINAL).exists() and not (gcopy / FINAL).exists() and
              no_outputs(grun) and no_outputs(gcopy),
              {"run": rec_state(grun), "copy": rec_state(gcopy)}, result_line=True)

    # (5a) terminal missing
    term_path.unlink()
    neg_call("missing_terminal", "release_ledger_mismatch")
    term_path.write_bytes(term_raw)
    # (5b) attempt changed
    doc = json.loads(term_raw)
    doc["attempt"] = 2
    term_path.write_bytes(jbytes(doc))
    neg_call("attempt_changed", "release_ledger_mismatch")
    term_path.write_bytes(term_raw)
    # (5c) extra campaign
    extra_campaign = grun / "batch-output" / "fixture-attempts" / "batch" / "attempts" / "digits_mlp__s99999999"
    extra_dir = extra_campaign / "F" / "attempt-01"
    extra_dir.mkdir(parents=True)
    extra_doc = json.loads(term_raw)
    extra_doc.update({"campaign_id": "digits_mlp__s99999999", "task": "digits_mlp",
                      "start_seed": 99999999, "arm": "F", "attempt": 1})
    extra_doc["out_dir"] = str(extra_dir)
    extra_doc["campaign_dir"] = str(extra_dir / "chunk" / "campaigns" / "digits_mlp__s99999999")
    (extra_dir / "terminal.json").write_bytes(jbytes(extra_doc))
    neg_call("extra_campaign", "release_ledger_mismatch")
    shutil.rmtree(extra_campaign)
    # (5d) terminal bytes changed
    term_path.write_bytes(term_raw + b" ")
    neg_call("terminal_bytes_changed", "release_ledger_mismatch")
    term_path.write_bytes(term_raw)
    check("negative_restored_terminal", term_path.read_bytes() == term_raw)
    # (5e) prediction digest differs
    neg_call("prediction_digest_diff", "release_prediction_mismatch",
             planted="prediction_diff")
    # (5f) root config digest differs
    cfg_path = grun / "analysis-config.json"
    cfg_raw = cfg_path.read_bytes()
    cfg_doc = json.loads(cfg_raw)
    cfg_doc["metric_bounds_source"] = "changed after publication; still valid"
    cfg_path.write_bytes(jbytes(cfg_doc))
    neg_call("config_digest_diff", "release_prediction_mismatch")
    cfg_path.write_bytes(cfg_raw)
    check("negative_restored_config", sha(cfg_path) == ctx["published_config_sha256"])

    # production roots untouched
    prod_after = {"A": snapshot_prod(PROD_A), "B": snapshot_prod(PROD_B)}
    check("production_roots_unchanged", prod_before == prod_after,
          {"before": prod_before, "after": prod_after}, result_line=True)

    # copy evidence
    for p, name in ((WORK / "setup_summary.json", "setup_summary.json"),
                    (WORK / "fixture_context.json", "fixture_context.json"),
                    (WORK / "prod_before.json", "prod_before.json"),
                    (WORK / "prod_after.json", "prod_after.json")):
        if p.is_file():
            shutil.copy2(p, EVID / name)
    save()
    log(f"RUN DONE failures={RESULTS['failures']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        log(f"RUN FAILED: {type(exc).__name__}: {exc}")
        save()
        raise
