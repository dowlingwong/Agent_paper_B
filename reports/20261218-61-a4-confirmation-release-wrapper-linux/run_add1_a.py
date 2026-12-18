#!/usr/bin/env python3
"""compute/20261218-61 addendum 1: run the release wrapper on cleared two-host fixtures (deepthought2 side)."""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

WORK = Path("/var/tmp/pbc-20261218-61-add1-work-a")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
EVID = WORK / "evidence"
RESULTS = {
    "task": "compute/20261218-61", "addendum": 1, "side": "deepthought2",
    "host": os.uname().nodename, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "checks": {}, "failures": [], "result_lines": [],
}
LOG = []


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


def rj(path):
    return json.loads(Path(path).read_text())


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


def cli_for(pair, job_id):
    run_root = Path(pair["run_root"])
    copy_root = Path(pair["copy_root"])
    cmd = [
        sys.executable, "-B", "-m", "r1.c3.a4_confirmation_release",
        "--root", str(run_root), "--job-id", job_id,
        "--seal-commit", pair["seal_spec"],
        "--expected-roster-sha256", pair["expected_roster_sha256"],
        "--expected-pins-full-sha256", pair["expected_pins_full_sha256"],
        "--expected-pins-first-pair-sha256", pair["expected_pins_first_pair_sha256"],
        "--expected-root", str(run_root),
        "--expected-copy-root", str(copy_root),
        "--config", str(run_root / "analysis-config.json"),
        "--exposure-map", str(run_root / "exposure_map.json"),
        "--expected-map-sha256", pair["expected_map_sha256"],
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{run_root}/src:{HARNESS}/src:{PYDEPS}"
    env["AR_HARNESS_ROOT"] = str(HARNESS)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return cmd, env, run_root


def run_cli(label, pair, job_id, timeout=300):
    cmd, env, cwd = cli_for(pair, job_id)
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=str(cwd), env=env, text=True,
                          capture_output=True, timeout=timeout)
    dt = time.time() - t0
    out_p = WORK / f"cli_{label}_{job_id}.out"
    err_p = WORK / f"cli_{label}_{job_id}.err"
    out_p.write_text(proc.stdout)
    err_p.write_text(proc.stderr)
    return {"rc": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr,
            "seconds": dt, "out_path": str(out_p), "err_path": str(err_p)}


def snapshot_prod(root: Path) -> dict:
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


def main():
    EVID.mkdir(parents=True, exist_ok=True)
    ctx = rj(WORK / "fixture_context.json")
    normal_run = Path(ctx["pairs"]["normal"]["run_root"])
    sys.path.insert(0, str(HARNESS / "src"))
    sys.path.insert(0, str(normal_run / "src"))
    sys.path.insert(0, str(PYDEPS))
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    from r1.c3 import a4_confirmation_analysis as CA
    from r1.c3 import a4_confirmation_release as CRR

    # ---- normal path once
    log("RUN normal path")
    npair = ctx["pairs"]["normal"]
    nrun = Path(npair["run_root"])
    ncopy = Path(npair["copy_root"])
    res = run_cli("normal", npair, "fixture-add1-release-1")
    check("normal_cli_rc0", res["rc"] == 0, res["stdout"][-500:] + res["stderr"][-500:],
          result_line=True)
    summary = None
    try:
        summary = json.loads(res["stdout"].strip().splitlines()[-1])
    except Exception as exc:
        log(f"summary parse failed: {exc!r}")
    check("normal_summary_json", isinstance(summary, dict) and
          summary.get("job_id") == "fixture-add1-release-1" and
          summary.get("release_receipt") == str(nrun / "confirmation-release-receipt.json"),
          summary, result_line=True)

    cons_run_path = nrun / "confirmation-analysis-consumed.json"
    cons_copy_path = ncopy / "confirmation-analysis-consumed.json"
    cons_run = rj(cons_run_path) if cons_run_path.is_file() else {}
    cons_copy = rj(cons_copy_path) if cons_copy_path.is_file() else {}
    check("normal_consumption_both_roots",
          cons_run_path.is_file() and cons_copy_path.is_file() and
          cons_run.get("schema") == "paperb_a4_confirmation_analysis_consumption/v1" and
          cons_copy.get("schema") == "paperb_a4_confirmation_analysis_consumption/v1" and
          cons_run.get("job_id") == "fixture-add1-release-1" and
          cons_copy.get("job_id") == "fixture-add1-release-1" and
          cons_run.get("seal_digest") == npair["seal_sha256"] and
          cons_copy.get("seal_digest") == npair["seal_sha256"] and
          cons_run.get("root") == str(nrun) and
          cons_copy.get("root") == str(ncopy),
          {"run_record": cons_run, "copy_record": cons_copy,
           "run_sha": sha(cons_run_path), "copy_sha": sha(cons_copy_path)},
          result_line=True)
    check("normal_copy_record_over_work",
          ncopy.is_dir() and str(ncopy).startswith("/work/dwong/") and
          cons_copy_path.is_file(),
          {"copy_path": str(ncopy), "copy_record_path": str(cons_copy_path)},
          result_line=True)

    receipt_path = nrun / "confirmation-release-receipt.json"
    result_path = nrun / "confirmation-analysis.json"
    receipt_doc = rj(receipt_path) if receipt_path.is_file() else {}
    verified = None
    verr = None
    try:
        verified = CRR.verify_release_for_publication(
            result_path, receipt_path, root=nrun)
    except Exception as exc:  # noqa: BLE001
        verr = f"{type(exc).__name__}: {exc}"
    receipt_ok = (isinstance(verified, dict) and
                  verified.get("job_id") == "fixture-add1-release-1" and
                  verified.get("seal", {}).get("sha256") == npair["seal_sha256"] and
                  verified.get("stage", {}).get("root") == str(nrun) and
                  verified.get("stage", {}).get("copy_root") == str(ncopy))
    check("normal_release_receipt_verified", receipt_ok,
          {"verified_job": (verified or {}).get("job_id"), "err": verr,
           "receipt_sha": sha(receipt_path) if receipt_path.is_file() else None},
          result_line=True)
    outputs_ok = False
    out_detail = {}
    try:
        exports = receipt_doc.get("outputs", {}).get("exports", {})
        out_detail = {
            "analysis_sha": sha(result_path),
            "analysis_receipt_sha": sha(nrun / "confirmation-analysis-receipt.json"),
            "exports": {k: sha(nrun / v["path"]) for k, v in exports.items()},
            "schemas": [v.get("schema") for v in exports.values()],
        }
        outputs_ok = (
            result_path.is_file() and
            (nrun / "confirmation-analysis-receipt.json").is_file() and
            set(exports) == {"accounting", "switch", "exposure"} and
            out_detail["analysis_sha"] == receipt_doc["outputs"]["analysis"]["sha256"] and
            out_detail["analysis_receipt_sha"] == receipt_doc["outputs"]["analysis"]["receipt_sha256"] and
            all(out_detail["exports"][k] == exports[k]["sha256"] for k in exports) and
            rj(result_path).get("schema") == CA.SCHEMA
        )
    except Exception as exc:  # noqa: BLE001
        out_detail["error"] = f"{type(exc).__name__}: {exc}"
    check("normal_analysis_and_three_exports", outputs_ok, out_detail, result_line=True)
    # consumption records in the release receipt match the actual files
    rec_ok = False
    try:
        rec_ok = (receipt_doc["consumption"]["job_id"] == "fixture-add1-release-1" and
                  receipt_doc["consumption"]["records"][0]["sha256"] == sha(cons_run_path) and
                  receipt_doc["consumption"]["records"][1]["sha256"] == sha(cons_copy_path))
    except Exception:
        pass
    check("normal_receipt_consumption_digests", rec_ok,
          receipt_doc.get("consumption"), result_line=True)

    # ---- publication list with the patched a4_job.py
    log("RUN patched a4_job.py publication list")
    pub_job_id = "fixture-add1-pub"
    spec = importlib.util.spec_from_file_location("a4_job_add1_normal", nrun / "a4_job.py")
    job = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(job)
    job._verify_copy_records = lambda: None  # fixture lacks production durable-copy list
    pub_buf = io.StringIO()
    pub_err = io.StringIO()
    pub_rc = None
    try:
        with redirect_stdout(pub_buf), redirect_stderr(pub_err):
            pub_rc = job.cmd_publication_list(pub_job_id, None, result_path)
    except BaseException as exc:  # noqa: BLE001
        pub_err.write(f"{type(exc).__name__}: {exc}")
    (WORK / "publication_list.out").write_text(pub_buf.getvalue())
    (WORK / "publication_list.err").write_text(pub_err.getvalue())
    pub_doc = rj(nrun / "publication-list.json") if (nrun / "publication-list.json").is_file() else {}
    entries = pub_doc.get("entries", [])
    by_rel = {str(e.get("relative")): e for e in entries}
    exp_entries = [e for e in entries if e.get("category") == "released-confirmation-export"]
    an_entries = [e for e in entries if e.get("category") == "released-confirmation-analysis"]
    rel_entry = by_rel.get("confirmation-release-receipt.json", {})
    pub_ok = (
        pub_rc == 0 and
        pub_doc.get("schema") == "paperb_a4_publication_list/v1" and
        len(an_entries) == 1 and
        an_entries[0].get("relative") == "confirmation-analysis.json" and
        an_entries[0].get("sha256") == out_detail.get("analysis_sha") and
        len(exp_entries) == 3 and
        {e.get("relative") for e in exp_entries} == {
            "confirmation-exports/accounting.json",
            "confirmation-exports/switch.json",
            "confirmation-exports/exposure.json"} and
        all(e.get("sha256") == out_detail.get("exports", {}).get(
                e["relative"].split("/")[-1].split(".")[0]) for e in exp_entries) and
        rel_entry.get("category") == "stage-pin-or-wrapper" and
        rel_entry.get("sha256") == sha(receipt_path) and
        not any(str(e.get("relative", "")).startswith("audit/") or
                "/chunk/" in str(e.get("relative", "")) or
                str(e.get("relative", "")).startswith("batch-output/attempts/") and
                "/chunk/" in str(e.get("relative", "")) for e in entries)
    )
    check("publication_list_patched_accepts_release",
          pub_ok,
          {"rc": pub_rc, "err": pub_err.getvalue()[:300],
           "entry_count": pub_doc.get("entry_count"),
           "analysis_entries": an_entries,
           "export_entries": exp_entries,
           "release_receipt_entry": rel_entry,
           "out_sha": sha(nrun / "publication-list.json") if
           (nrun / "publication-list.json").is_file() else None},
          result_line=True)

    # ---- second call with another job id
    log("RUN second call normal with another job id")
    hashes_before = {p.name: sha(p) for p in nrun.iterdir()
                     if p.is_file()}
    res2 = run_cli("normal_second", npair, "fixture-add1-release-2")
    out2 = res2["stdout"].strip()
    hashes_after = {p.name: sha(p) for p in nrun.iterdir() if p.is_file()}
    check("second_call_other_job_id_refused",
          res2["rc"] == 2 and out2 == "STOP: release_already_consumed" and
          rj(cons_run_path).get("job_id") == "fixture-add1-release-1" and
          rj(cons_copy_path).get("job_id") == "fixture-add1-release-1" and
          all(hashes_before.get(k) == hashes_after.get(k) for k in hashes_before) and
          not (nrun / "confirmation-release-receipt-2.json").exists(),
          {"rc": res2["rc"], "stdout": out2, "stderr": res2["stderr"][-300:]},
          result_line=True)

    # ---- kill after consumption before receipt
    log("RUN kill after consumption before receipt")
    kpair = ctx["pairs"]["kill"]
    krun = Path(kpair["run_root"])
    kcopy = Path(kpair["copy_root"])
    cmd, env, cwd = cli_for(kpair, "fixture-add1-kill-release-1")
    proc = subprocess.Popen(cmd, cwd=str(cwd), env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            start_new_session=True)
    seen = None
    t0 = time.time()
    while time.time() - t0 < 180:
        p1 = krun / "confirmation-analysis-consumed.json"
        p2 = kcopy / "confirmation-analysis-consumed.json"
        if p1.is_file() and p2.is_file():
            try:
                d1 = rj(p1)
                d2 = rj(p2)
                if (d1.get("job_id") == "fixture-add1-kill-release-1" and
                        d2.get("job_id") == "fixture-add1-kill-release-1" and
                        d1.get("seal_digest") == kpair["seal_sha256"] and
                        d2.get("seal_digest") == kpair["seal_sha256"]):
                    seen = (time.time() - t0, d1, d2)
                    break
            except Exception:
                pass
        if proc.poll() is not None:
            break
        time.sleep(0.0005)
    killed_rc = None
    killed_out = ""
    killed_err = ""
    receipt_before = (krun / "confirmation-release-receipt.json").exists()
    result_before = (krun / "confirmation-analysis.json").exists()
    if seen is not None and proc.poll() is None:
        os.killpg(proc.pid, signal.SIGKILL)
        try:
            killed_out, killed_err = proc.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            killed_out, killed_err = proc.communicate(timeout=15)
        killed_rc = proc.returncode
    elif proc.poll() is not None:
        killed_out, killed_err = proc.communicate()
        killed_rc = proc.returncode
    else:
        os.killpg(proc.pid, signal.SIGKILL)
        try:
            killed_out, killed_err = proc.communicate(timeout=15)
        except Exception:
            pass
    (WORK / "kill_cli.out").write_text(killed_out or "")
    (WORK / "kill_cli.err").write_text(killed_err or "")
    k_cons = (krun / "confirmation-analysis-consumed.json").is_file() and \
             (kcopy / "confirmation-analysis-consumed.json").is_file()
    k_no_outputs = not any((krun / n).exists() for n in (
        "confirmation-release-receipt.json", "confirmation-analysis.json",
        "confirmation-analysis-receipt.json")) and \
        not (krun / "confirmation-exports").exists()
    check("kill_after_consumption_before_receipt",
          seen is not None and killed_rc is not None and killed_rc < 0 and
          not receipt_before and not result_before and k_cons and k_no_outputs,
          {"seen_after_s": None if seen is None else round(seen[0], 6),
           "rc": killed_rc, "receipt_before_kill": receipt_before,
           "result_before_kill": result_before, "both_consumption_present": k_cons,
           "no_analysis_or_receipt_outputs": k_no_outputs,
           "stdout_tail": (killed_out or "")[-200:],
           "stderr_tail": (killed_err or "")[-200:]},
          result_line=True)
    res_k2 = run_cli("kill_second", kpair, "fixture-add1-kill-release-2")
    check("kill_afterwards_refused",
          res_k2["rc"] == 2 and res_k2["stdout"].strip() == "STOP: release_already_consumed" and
          not (krun / "confirmation-analysis.json").exists() and
          not (krun / "confirmation-release-receipt.json").exists(),
          {"rc": res_k2["rc"], "stdout": res_k2["stdout"].strip(),
           "stderr": res_k2["stderr"][-200:]},
          result_line=True)

    # ---- copy root made unwritable
    log("RUN copy root made unwritable")
    upair = ctx["pairs"]["unwritable"]
    urun = Path(upair["run_root"])
    ucopy = Path(upair["copy_root"])
    if not (ucopy.stat().st_mode & 0o200):
        pass
    else:
        ucopy.chmod(0o500)
    unwritable_mode = oct(ucopy.stat().st_mode & 0o777)
    res_u = run_cli("unwritable", upair, "fixture-add1-unwritable-release-1")
    u_cons_run = urun / "confirmation-analysis-consumed.json"
    u_cons_copy = ucopy / "confirmation-analysis-consumed.json"
    u_no_outputs = not any((urun / n).exists() for n in (
        "confirmation-release-receipt.json", "confirmation-analysis.json",
        "confirmation-analysis-receipt.json")) and \
        not (urun / "confirmation-exports").exists() and \
        not any((ucopy / n).exists() for n in (
            "confirmation-release-receipt.json", "confirmation-analysis.json",
            "confirmation-analysis-receipt.json")) and \
        not (ucopy / "confirmation-exports").exists()
    check("copy_root_unwritable_refused_before_analysis",
          res_u["rc"] == 2 and
          res_u["stdout"].strip() == "STOP: release_copy_write_failed" and
          unwritable_mode == "0o500" and u_cons_run.is_file() and
          not u_cons_copy.exists() and u_no_outputs,
          {"rc": res_u["rc"], "stdout": res_u["stdout"].strip(),
           "stderr": res_u["stderr"][-300:], "copy_root_mode": unwritable_mode,
           "run_root_consumption": u_cons_run.is_file(),
           "copy_root_consumption": u_cons_copy.exists(),
           "no_analysis_or_export_outputs": u_no_outputs},
          result_line=True)
    # restore copy root permission for evidence inspection, record it
    ucopy.chmod(0o700)
    check("unwritable_copy_root_permission_restored",
          (ucopy.stat().st_mode & 0o777) == 0o700, oct(ucopy.stat().st_mode & 0o777))
    # fail-closed afterwards: partial run-root consumption refuses a second job id
    res_u2 = run_cli("unwritable_second", upair, "fixture-add1-unwritable-release-2")
    check("unwritable_afterwards_refused",
          res_u2["rc"] == 2 and res_u2["stdout"].strip() == "STOP: release_already_consumed",
          {"rc": res_u2["rc"], "stdout": res_u2["stdout"].strip(),
           "stderr": res_u2["stderr"][-200:]},
          result_line=True)

    # ---- production roots untouched
    prod_before = rj(WORK / "prod_before.json")
    prod_after = {"A": snapshot_prod(Path("/var/tmp/pbc-20261218-59-a4c")),
                  "B": snapshot_prod(Path("/work/dwong/pbc-20261218-59-a4c/campaign-copy"))}
    check("production_roots_unchanged_after_tests", prod_before == prod_after,
          {"before": prod_before, "after": prod_after})

    # ---- collect small evidence copies into WORK/evidence
    log("collect evidence copies")
    for p in (cons_run_path, cons_copy_path, receipt_path, result_path,
              nrun / "confirmation-analysis-receipt.json",
              nrun / "publication-list.json"):
        if p.is_file():
            shutil.copy2(p, EVID / f"normal_{p.name}")
    for name in ("accounting.json", "switch.json", "exposure.json"):
        p = nrun / "confirmation-exports" / name
        if p.is_file():
            shutil.copy2(p, EVID / f"normal_export_{name}")
    for p in (krun / "confirmation-analysis-consumed.json",
              kcopy / "confirmation-analysis-consumed.json",
              urun / "confirmation-analysis-consumed.json"):
        if p.is_file():
            tag = "kill" if "run-kill" in str(p) else ("kill_copy" if "copy-kill" in str(p) else "unwritable_run")
            shutil.copy2(p, EVID / f"{tag}_{p.name}")
    shutil.copy2(WORK / "fixture_context.json", EVID / "fixture_context.json")
    save()
    log(f"RUN DONE failures={RESULTS['failures']}")
    return 0 if not RESULTS["failures"] else 1


if __name__ == "__main__":
    try:
        rc = main()
    except BaseException as exc:
        import traceback
        RESULTS["failures"].append("fatal")
        RESULTS["fatal"] = traceback.format_exc()
        save()
        print("RUN FATAL", repr(exc), flush=True)
        rc = 1
    raise SystemExit(rc)
