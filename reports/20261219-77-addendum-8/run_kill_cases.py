#!/usr/bin/env python3
"""Run the four CPU synthetic interruption cases for -77 addendum 8 and publish receipts."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def wait_for(path: Path, proc: subprocess.Popen, timeout: float = 60.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if path.exists():
            return True
        if proc.poll() is not None:
            return False
        time.sleep(0.01)
    return False


def classify_with_cli(python: str, verifier: Path, out: Path, roots: int, json_out: Path,
                      manifest_out: Path, expect_wrapper: bool | None):
    cmd = [python, "-B", str(verifier), "--out", str(out), "--roots", str(roots),
           "--json-out", str(json_out), "--manifest-out", str(manifest_out)]
    if expect_wrapper is True:
        cmd += ["--expect-stop-wrapper", "yes"]
    elif expect_wrapper is False:
        cmd += ["--expect-stop-wrapper", "no"]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return proc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--wrapper", type=Path, required=True)
    ap.add_argument("--verifier", type=Path, required=True)
    ap.add_argument("--harness", type=Path, required=True)
    ap.add_argument("--python", required=True)
    ap.add_argument("--work-base", type=Path, required=True)
    ap.add_argument("--publish-dir", type=Path, required=True)
    ap.add_argument("--roots", type=int, default=6)
    args = ap.parse_args()

    work_base = args.work_base
    work_base.mkdir(parents=True, exist_ok=True)
    publish = args.publish_dir
    publish.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.harness, publish / "synthetic_harness.py")
    shutil.copyfile(Path(__file__), publish / "run_kill_cases.py")
    head = subprocess.check_output(["git", "-C", str(args.repo), "rev-parse", "HEAD"], text=True).strip()
    summary = {
        "schema": "paperc_sgd_dl_pilot_kill_cases/v1",
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "deployed_commit": head,
        "verifier_sha256": sha_file(args.verifier),
        "wrapper_sha256": sha_file(args.wrapper),
        "harness_sha256": sha_file(args.harness),
        "roots": args.roots,
        "cases": {},
    }
    cases = [
        ("midroot", "kill during a prefix epoch of root-0"),
        ("completion", "kill while root-0/root_record.json is truncated during completion"),
        ("between", "kill after root-0 complete and before root-1 directory"),
        ("watchdog", "wrapper watchdog SIGKILL via stop-request file; no in-process STOP.json"),
    ]
    for case, desc in cases:
        case_dir = work_base / case
        if case_dir.exists():
            shutil.rmtree(case_dir)
        case_dir.mkdir(parents=True)
        out = case_dir / "out"
        receipt = case_dir / "wrapper-receipt"
        ready = case_dir / "ready"
        train = case_dir / "train"
        train.mkdir()
        stop_req = case_dir / "stop.request"
        state = case_dir / "d3c_state.json"
        state.write_text(json.dumps({
            "schema": "sgd_dl_pilot_d3c_admission/v1",
            "d3c_stage_accept": False, "d3c_plan_row": False,
            "checked_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "source": "synthetic CPU test fixture (current D.3c state checked separately)",
        }, sort_keys=True, indent=1) + "\n")
        n_train = 512 if case in ("midroot", "watchdog") else (512 if case == "between" else 256)
        n_val = 64
        command = [args.python, "-B", str(args.harness), case, "--repo", str(args.repo),
                   "--out", str(out), "--roots", str(args.roots), "--commit", head,
                   "--train-dir", str(train), "--ready-file", str(ready),
                   "--n-train", str(n_train), "--n-val", str(n_val)]
        wrapper_cmd = [sys.executable, "-B", str(args.wrapper), "--repo", str(args.repo),
                       "--out", str(out), "--roots", str(args.roots), "--train-dir", str(train),
                       "--device", "cpu", "--commit", head, "--d3c-state", str(state),
                       "--receipt-dir", str(receipt), "--task-timeout-s", "60",
                       "--watchdog-timeout-s", "70", "--kill-grace-s", "2",
                       "--command-json", json.dumps(command)]
        if case == "watchdog":
            wrapper_cmd += ["--stop-request-file", str(stop_req)]
        wrapper_log = case_dir / "wrapper.stdout.log"
        wrapper_err = case_dir / "wrapper.stderr.log"
        with open(wrapper_log, "wb") as wout, open(wrapper_err, "wb") as werr:
            wproc = subprocess.Popen(wrapper_cmd, stdout=wout, stderr=werr)
        trigger_ok = wait_for(ready, wproc, timeout=60.0)
        state_at_action = {}
        if case in ("midroot", "completion", "between"):
            if trigger_ok:
                pid_file = receipt / "child.pid"
                for _ in range(500):
                    if pid_file.is_file():
                        break
                    time.sleep(0.005)
                child_pid = int(pid_file.read_text().strip())
                # snapshot what exists before the kill
                state_at_action = {
                    "ready": ready.read_text().strip() if ready.exists() else None,
                    "root_record_exists": (out / "root-0" / "root_record.json").exists(),
                    "root_record_size": (out / "root-0" / "root_record.json").stat().st_size
                    if (out / "root-0" / "root_record.json").exists() else None,
                    "complete_exists": (out / "root-0" / "complete.json").exists(),
                    "root1_dir_exists": (out / "root-1").exists(),
                    "prefix_files": sorted(p.name for p in (out / "root-0").glob("prefix-*.json"))
                    if (out / "root-0").is_dir() else [],
                    "action_dirs": sorted(p.name for p in (out / "root-0").glob("action-*"))
                    if (out / "root-0").is_dir() else [],
                }
                os.kill(child_pid, signal.SIGKILL)
        elif case == "watchdog":
            if trigger_ok:
                state_at_action = {
                    "ready": ready.read_text().strip() if ready.exists() else None,
                    "stop_request_written": True,
                }
                stop_req.write_text("watchdog stop request\n")
        else:
            raise SystemExit(case)
        try:
            wrc = wproc.wait(timeout=60)
        except subprocess.TimeoutExpired:
            wproc.kill()
            wrc = wproc.wait(timeout=10)
        # run post-run verifier
        class_json = case_dir / "classification.json"
        manifest_json = case_dir / "trace_manifest.json"
        vproc = classify_with_cli(args.python, args.verifier, out, args.roots,
                                  class_json, manifest_json, expect_wrapper=True)
        classification = json.loads(class_json.read_text()) if class_json.is_file() else None
        # expected classification
        if case in ("midroot", "completion", "watchdog"):
            expected = {
                "complete_roots": [],
                "complete_eligible_roots": [],
                "complete_empty_roots": [],
                "interrupted_roots": [0],
                "unstarted_roots": list(range(1, args.roots)),
                "stop_json_present": False,
                "stop_wrapper_present": True,
            }
        elif case == "between":
            expected = {
                "complete_roots": [0],
                "complete_eligible_roots": [0],
                "complete_empty_roots": [],
                "interrupted_roots": [],
                "unstarted_roots": list(range(1, args.roots)),
                "stop_json_present": False,
                "stop_wrapper_present": True,
            }
        else:
            raise SystemExit(case)
        actual = {
            "complete_roots": classification["complete_roots"],
            "complete_eligible_roots": classification["complete_eligible_roots"],
            "complete_empty_roots": classification["complete_empty_roots"],
            "interrupted_roots": classification["interrupted_roots"],
            "unstarted_roots": classification["unstarted_roots"],
            "stop_json_present": (out / "STOP.json").is_file(),
            "stop_wrapper_present": (out / "STOP_WRAPPER.json").is_file(),
            "classification_ok": classification["classification_ok"],
            "errors": classification["errors"],
            "trace_manifest_sha256": classification["trace_manifest_sha256"],
            "interrupted_scored": classification["interrupted_scored"],
        }
        checks = {
            "classification_cli_rc_zero": vproc.returncode == 0,
            "classification_ok": classification["classification_ok"] is True,
            "complete_roots_match": actual["complete_roots"] == expected["complete_roots"],
            "eligible_match": actual["complete_eligible_roots"] == expected["complete_eligible_roots"],
            "empty_match": actual["complete_empty_roots"] == expected["complete_empty_roots"],
            "interrupted_match": actual["interrupted_roots"] == expected["interrupted_roots"],
            "unstarted_match": actual["unstarted_roots"] == expected["unstarted_roots"],
            "stop_json_absent": actual["stop_json_present"] is False,
            "stop_wrapper_present": actual["stop_wrapper_present"] is True,
            "interrupted_unscored": classification["interrupted_scored"] is False,
        }
        if case == "completion":
            rr = out / "root-0" / "root_record.json"
            try:
                json.loads(rr.read_text())
                truncated = False
            except Exception:
                truncated = True
            checks["root_record_file_exists"] = rr.is_file()
            checks["root_record_truncated"] = truncated
            checks["root_record_not_scored"] = classification["interrupted_roots"] == [0]
        if case == "between":
            dr = next(d for d in classification["interrupted_details"]
                      if d["root"] == 0) if classification["interrupted_roots"] else None
            checks["root0_complete_valid"] = 0 in classification["complete_eligible_roots"]
        sw = json.loads((out / "STOP_WRAPPER.json").read_text()) \
            if (out / "STOP_WRAPPER.json").is_file() else None
        if sw is not None:
            checks["stop_wrapper_signal"] = sw.get("signal") == "SIGKILL"
            checks["stop_wrapper_time"] = bool(sw.get("time"))
            checks["stop_wrapper_last_root_present"] = "last_root_dir" in sw
        all_ok = all(checks.values())
        # publish copies
        pub_case = publish / f"case-{case}"
        pub_case.mkdir(parents=True, exist_ok=True)
        for src, name in [
            (class_json, "classification.json"),
            (manifest_json, "trace_manifest.json"),
            (out / "STOP_WRAPPER.json", "STOP_WRAPPER.json"),
            (receipt / "wrapper.json", "wrapper.json"),
            (wrapper_log, "wrapper.stdout.log"),
            (wrapper_err, "wrapper.stderr.log"),
            (case_dir / "ready", "ready.txt"),
        ]:
            if src.is_file():
                shutil.copyfile(src, pub_case / name)
        (pub_case / "verifier.stdout.json").write_text(vproc.stdout)
        (pub_case / "verifier.stderr.log").write_text(vproc.stderr)
        entry = {
            "case": case,
            "description": desc,
            "expected": expected,
            "actual": actual,
            "checks": checks,
            "all_checks_pass": all_ok,
            "wrapper_returncode": wrc,
            "wrapper_stdout": wrapper_log.read_text(errors="replace") if wrapper_log.is_file() else "",
            "verifier_returncode": vproc.returncode,
            "state_at_action": state_at_action,
            "stop_wrapper": sw,
            "raw_output_dir": str(out),
            "publish_dir": str(pub_case.relative_to(publish)),
        }
        summary["cases"][case] = entry
        print(case, "OK" if all_ok else "FAIL", json.dumps(checks, sort_keys=True))
        if not all_ok:
            raise SystemExit(f"case {case} failed: {checks}")
    (publish / "kill_cases_summary.json").write_text(
        json.dumps(summary, sort_keys=True, indent=1, allow_nan=False) + "\n")
    print("ALL_KILL_CASES_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
