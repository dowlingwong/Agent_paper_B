#!/usr/bin/env python3
"""compute/20261218-61 addendum 2: Linux recheck of the changed release-wrapper parts (deepthought2 side)."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

WORK = Path("/var/tmp/pbc-20261218-61-add2-work-a3")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
EVID = WORK / "evidence"
FINAL = "confirmation-analysis-consumed.json"
RESULTS = {
    "task": "compute/20261218-61", "addendum": 2, "side": "deepthought2",
    "host": os.uname().nodename,
    "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "checks": {}, "failures": [], "result_lines": [],
}
LOG = []

PLANTED_RUNNER = r'''#!/usr/bin/env python3
import os, signal, sys, time
from pathlib import Path
from r1.c3 import a4_confirmation_release as CR

mode = sys.argv[1]
args = sys.argv[2:]
if mode == "probe_timeout":
    # Plant a hang inside the probe child; keep the production timeout (30 s).
    def hang(target):
        time.sleep(60)
    CR._probe_copy_root_once = hang
elif mode == "kill_between":
    # Kill this process after the copy record exists and before the run record.
    def boom(target, raw):
        os.kill(os.getpid(), signal.SIGKILL)
    CR._write_run_consumption_record = boom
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


def cli_for(pair, job_id, planted=None):
    run_root = Path(pair["run_root"])
    copy_root = Path(pair["copy_root"])
    wrapper_args = [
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
    if planted:
        cmd = [sys.executable, "-B", str(WORK / "planted_runner.py"),
               planted, *wrapper_args]
    else:
        cmd = [sys.executable, "-B", "-m", "r1.c3.a4_confirmation_release",
               *wrapper_args]
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{run_root}/src:{HARNESS}/src:{PYDEPS}"
    env["AR_HARNESS_ROOT"] = str(HARNESS)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return cmd, env, run_root


def run_cli(label, pair, job_id, planted=None, timeout=300):
    cmd, env, cwd = cli_for(pair, job_id, planted)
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


def rec_state(root: Path) -> dict:
    fin = root / FINAL
    temps = sorted(p.name for p in root.glob(f".{FINAL}*.tmp"))
    return {
        "final_exists": fin.is_file(),
        "final_sha": sha(fin) if fin.is_file() else None,
        "final_symlink": fin.is_symlink(),
        "temps": temps,
        "analysis_exists": (root / "confirmation-analysis.json").exists(),
        "receipt_exists": (root / "confirmation-release-receipt.json").exists(),
        "analysis_receipt_exists": (root / "confirmation-analysis-receipt.json").exists(),
        "exports_exists": (root / "confirmation-exports").exists(),
    }


def no_outputs(root: Path) -> bool:
    s = rec_state(root)
    return not (s["analysis_exists"] or s["receipt_exists"] or
                s["analysis_receipt_exists"] or s["exports_exists"])


def valid_record(path: Path, expected_root: str, job_id: str, seal_sha: str) -> bool:
    if not path.is_file() or path.is_symlink():
        return False
    try:
        d = rj(path)
    except Exception:
        return False
    return (d.get("schema") == "paperb_a4_confirmation_analysis_consumption/v1" and
            d.get("job_id") == job_id and d.get("seal_digest") == seal_sha and
            d.get("root") == expected_root)


def main():
    EVID.mkdir(parents=True, exist_ok=True)
    ctx = rj(WORK / "fixture_context.json")
    (WORK / "planted_runner.py").write_text(PLANTED_RUNNER)
    normal_run = Path(ctx["pairs"]["normal"]["run_root"])
    sys.path.insert(0, str(HARNESS / "src"))
    sys.path.insert(0, str(normal_run / "src"))
    sys.path.insert(0, str(PYDEPS))
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    from r1.c3 import a4_confirmation_analysis as CA
    from r1.c3 import a4_confirmation_release as CRR
    check("fixture_code_is_local_addendum_1",
          sha(normal_run / "src/r1/c3/a4_confirmation_release.py") ==
          ctx["release_wrapper_sha256"] ==
          "205224289962a8cd4600607136e666f74ee549ee9159e4607ece3c0b3e68aaa2",
          {"wrapper_sha": sha(normal_run / "src/r1/c3/a4_confirmation_release.py"),
           "context_sha": ctx["release_wrapper_sha256"]})

    # ---- (1) normal path once
    log("RUN normal path")
    npair = ctx["pairs"]["normal"]
    nrun, ncopy = Path(npair["run_root"]), Path(npair["copy_root"])
    njob = "fixture-add2-normal-1"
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
    cons_run = rj(cons_run_path) if cons_run_path.is_file() else {}
    cons_copy = rj(cons_copy_path) if cons_copy_path.is_file() else {}
    check("normal_both_records_valid",
          valid_record(cons_run_path, str(nrun), njob, npair["seal_sha256"]) and
          valid_record(cons_copy_path, str(ncopy), njob, npair["seal_sha256"]),
          {"run_record": cons_run, "copy_record": cons_copy,
           "run_sha": sha(cons_run_path) if cons_run_path.is_file() else None,
           "copy_sha": sha(cons_copy_path) if cons_copy_path.is_file() else None},
          result_line=True)
    check("normal_copy_record_over_work",
          ncopy.is_dir() and str(ncopy).startswith("/work/dwong/") and
          cons_copy_path.is_file(),
          {"copy_path": str(ncopy), "copy_record": str(cons_copy_path)},
          result_line=True)
    check("normal_no_temp_files_left",
          not list(nrun.glob(f".{FINAL}*.tmp")) and
          not list(ncopy.glob(f".{FINAL}*.tmp")),
          {"run_temps": rec_state(nrun)["temps"],
           "copy_temps": rec_state(ncopy)["temps"]}, result_line=True)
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
    check("normal_release_receipt_verified",
          isinstance(verified, dict) and verified.get("job_id") == njob and
          verified.get("seal", {}).get("sha256") == npair["seal_sha256"] and
          verified.get("stage", {}).get("root") == str(nrun) and
          verified.get("stage", {}).get("copy_root") == str(ncopy),
          {"err": verr,
           "receipt_sha": sha(receipt_path) if receipt_path.is_file() else None},
          result_line=True)
    recs = receipt_doc.get("consumption", {}).get("records", [])
    check("normal_receipt_records_copy_then_run",
          len(recs) == 2 and
          recs[0].get("root") == str(ncopy) and
          recs[1].get("root") == str(nrun) and
          recs[0].get("sha256") == sha(cons_copy_path) and
          recs[1].get("sha256") == sha(cons_run_path),
          {"records": recs}, result_line=True)
    outputs_ok = False
    out_detail = {}
    try:
        exports = receipt_doc.get("outputs", {}).get("exports", {})
        out_detail = {
            "analysis_sha": sha(result_path),
            "analysis_receipt_sha": sha(nrun / "confirmation-analysis-receipt.json"),
            "exports": {k: sha(nrun / v["path"]) for k, v in exports.items()},
        }
        outputs_ok = (
            result_path.is_file() and
            (nrun / "confirmation-analysis-receipt.json").is_file() and
            set(exports) == {"accounting", "switch", "exposure"} and
            out_detail["analysis_sha"] == receipt_doc["outputs"]["analysis"]["sha256"] and
            out_detail["analysis_receipt_sha"] ==
            receipt_doc["outputs"]["analysis"]["receipt_sha256"] and
            all(out_detail["exports"][k] == exports[k]["sha256"] for k in exports) and
            rj(result_path).get("schema") == CA.SCHEMA)
    except Exception as exc:  # noqa: BLE001
        out_detail["error"] = f"{type(exc).__name__}: {exc}"
    check("normal_analysis_and_three_exports", outputs_ok, out_detail, result_line=True)

    # ---- (2) copy root unwritable -> probe refusal, no record; writable retry succeeds
    log("RUN copy root unwritable probe refusal and retry")
    upair = ctx["pairs"]["probe_unwritable"]
    urun, ucopy = Path(upair["run_root"]), Path(upair["copy_root"])
    umode = oct(ucopy.stat().st_mode & 0o777)
    res_u = run_cli("probe_unwritable", upair, "fixture-add2-probe-unwritable-1")
    check("copy_root_unwritable_probe_failed_no_record",
          umode == "0o500" and res_u["rc"] == 2 and
          res_u["stdout"].strip() == "STOP: release_copy_probe_failed" and
          not (urun / FINAL).exists() and not (ucopy / FINAL).exists() and
          no_outputs(urun) and no_outputs(ucopy) and
          rec_state(urun)["temps"] == [] and rec_state(ucopy)["temps"] == [],
          {"rc": res_u["rc"], "stdout": res_u["stdout"].strip(),
           "copy_mode": umode, "run_state": rec_state(urun),
           "copy_state": rec_state(ucopy)}, result_line=True)
    ucopy.chmod(0o700)
    res_u2 = run_cli("probe_unwritable_retry", upair,
                     "fixture-add2-probe-unwritable-2")
    check("copy_probe_failure_retry_allowed_succeeds",
          res_u2["rc"] == 0 and
          valid_record(urun / FINAL, str(urun), "fixture-add2-probe-unwritable-2",
                       upair["seal_sha256"]) and
          valid_record(ucopy / FINAL, str(ucopy), "fixture-add2-probe-unwritable-2",
                       upair["seal_sha256"]),
          {"rc": res_u2["rc"], "stdout_tail": res_u2["stdout"][-300:]},
          result_line=True)

    # ---- (3) hang of the copy probe -> refusal within the production bound, no record
    log("RUN copy probe hang (planted sleep in probe child, default 30 s bound)")
    ptpair = ctx["pairs"]["probe_timeout"]
    ptrun, ptcopy = Path(ptpair["run_root"]), Path(ptpair["copy_root"])
    res_pt = run_cli("probe_timeout", ptpair, "fixture-add2-probe-timeout-1",
                     planted="probe_timeout", timeout=120)
    check("probe_hang_refused_within_bound_no_record",
          res_pt["rc"] == 2 and
          res_pt["stdout"].strip() == "STOP: release_copy_probe_failed" and
          res_pt["seconds"] >= 29.0 and res_pt["seconds"] < 45.0 and
          not (ptrun / FINAL).exists() and not (ptcopy / FINAL).exists() and
          no_outputs(ptrun) and no_outputs(ptcopy) and
          rec_state(ptrun)["temps"] == [] and rec_state(ptcopy)["temps"] == [],
          {"rc": res_pt["rc"], "stdout": res_pt["stdout"].strip(),
           "seconds": round(res_pt["seconds"], 3),
           "run_state": rec_state(ptrun), "copy_state": rec_state(ptcopy)},
          result_line=True)
    # ---- (4) kill between copy link and run link -> consumed; later calls refused from either root
    log("RUN kill between copy link and run link")
    kb_pair = ctx["pairs"]["kill_between"]
    kb_run, kb_copy = Path(kb_pair["run_root"]), Path(kb_pair["copy_root"])
    res_kb = run_cli("kill_between", kb_pair, "fixture-add2-kill-between-1",
                     planted="kill_between")
    check("kill_between_copy_and_run_consumed_no_read",
          res_kb["rc"] < 0 and
          valid_record(kb_copy / FINAL, str(kb_copy), "fixture-add2-kill-between-1",
                       kb_pair["seal_sha256"]) and
          not (kb_run / FINAL).exists() and
          no_outputs(kb_run) and no_outputs(kb_copy),
          {"rc": res_kb["rc"],
           "run_state": rec_state(kb_run), "copy_state": rec_state(kb_copy)},
          result_line=True)
    res_kb2 = run_cli("kill_between_second", kb_pair,
                      "fixture-add2-kill-between-2")
    check("kill_between_run_root_afterwards_refused",
          res_kb2["rc"] == 2 and
          res_kb2["stdout"].strip() == "STOP: release_already_consumed" and
          no_outputs(kb_run) and
          valid_record(kb_copy / FINAL, str(kb_copy), "fixture-add2-kill-between-1",
                       kb_pair["seal_sha256"]),
          {"rc": res_kb2["rc"], "stdout": res_kb2["stdout"].strip()},
          result_line=True)

    # ---- production roots untouched
    prod_before = rj(WORK / "prod_before.json")
    prod_after = {"A": snapshot_prod(Path("/var/tmp/pbc-20261218-59-a4c")),
                  "B": snapshot_prod(Path("/work/dwong/pbc-20261218-59-a4c/campaign-copy"))}
    check("production_roots_unchanged_after_tests", prod_before == prod_after,
          {"before": prod_before, "after": prod_after})

    # ---- collect small evidence copies
    log("collect evidence copies")
    for p in (cons_run_path, cons_copy_path, receipt_path, result_path,
              nrun / "confirmation-analysis-receipt.json"):
        if p.is_file():
            shutil.copy2(p, EVID / f"normal_{p.name}")
    for name in ("accounting.json", "switch.json", "exposure.json"):
        p = nrun / "confirmation-exports" / name
        if p.is_file():
            shutil.copy2(p, EVID / f"normal_export_{name}")
    for tag, rr, cc in (
        ("probe_unwritable_after_retry", urun, ucopy),
        ("kill_between", kb_run, kb_copy),
    ):
        for side, root in (("run", rr), ("copy", cc)):
            p = root / FINAL
            if p.is_file():
                shutil.copy2(p, EVID / f"{tag}_{side}_{p.name}")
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
