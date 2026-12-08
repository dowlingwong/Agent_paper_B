#!/usr/bin/env python3
"""Read-only protected-host receipt for the A5 predict-only reissue -b arms.

Hashes the sealed prediction/complete/bin-logit files and projects only scalar
receipt fields.  It never parses a prediction vector, never reads a label, a
test/evaluation value, a G.5 seal or a signed file body.
"""
import base64
import hashlib
import json
import os
import platform
import socket
import subprocess
import sys
import time

EXPECT = json.loads(base64.b64decode(sys.argv[1]).decode("utf-8"))
RUN_ROOT = EXPECT["run_root"]


def sha256_file(path):
    h = hashlib.sha256()
    n = 0
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
            n += len(chunk)
    return h.hexdigest(), n


def nvidia_smi():
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=index,uuid,memory.used,utilization.gpu",
             "--format=csv,noheader"],
            check=True, capture_output=True, text=True, timeout=60).stdout
        apps = subprocess.run(
            ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
             "--format=csv,noheader"],
            check=True, capture_output=True, text=True, timeout=60).stdout
        return {"gpus": [x.strip() for x in out.splitlines() if x.strip()],
                "compute_apps": [x.strip() for x in apps.splitlines() if x.strip()]}
    except Exception as exc:  # pragma: no cover - host diagnostic
        return {"error": repr(exc)}


def project_receipt(d):
    a = d.get("authority") or {}
    k = d.get("kernel_replay") or {}
    dev = d.get("dev_replay")
    return {
        "schema": d.get("schema"),
        "arm": d.get("arm"),
        "n_predictions": d.get("n_predictions"),
        "missing_for_gate_len": len(d.get("missing_for_gate") or []),
        "predictions_sha256": d.get("predictions_sha256"),
        "authority": {x: a.get(x) for x in
                      ("note_sha256", "code_commit", "inputs_sha256",
                       "run_id", "dev_replay_tolerance", "published_main")},
        "pin_sha256": (d.get("pin") or {}).get("sha256"),
        "pin_path": (d.get("pin") or {}).get("path"),
        "preselect_sha256": (d.get("preselect") or {}).get("sha256"),
        "preselect_path": (d.get("preselect") or {}).get("path"),
        "best_tree_sha256": (d.get("run_pin") or {}).get("best_tree_sha256"),
        "temperature_sha256": (d.get("run_pin") or {}).get("temperature_sha256"),
        "run_dir": (d.get("run_pin") or {}).get("run_dir"),
        "autotune_lines": k.get("autotune_lines"),
        "kernel_source_arm": k.get("source_arm"),
        "gpu_isolation": k.get("gpu_isolation"),
        "dev_replay": None if dev is None else {
            "n_compared": dev.get("n_compared"),
            "max_abs_error": dev.get("max_abs_error"),
            "dev_prompt_sha256": dev.get("dev_prompt_sha256"),
            "absolute_tolerance": dev.get("absolute_tolerance"),
            "phase2_predictions_sha256": dev.get("phase2_predictions_sha256"),
        },
    }


def main():
    out = {
        "schema": "compute.a5b_protected_host_receipt/v1",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "host": {
            "hostname": socket.gethostname(),
            "user": getattr(os, "getlogin", lambda: None)() or os.environ.get("USER"),
            "python": platform.python_version(),
            "sys_platform": platform.platform(),
        },
        "task": "compute/20261208-01",
        "run_id": EXPECT["run_id"],
        "run_root": RUN_ROOT,
        "signed_note_sha256": EXPECT["note_sha256"],
        "code_commit": EXPECT["code_commit"],
        "inputs_sha256": EXPECT["inputs_sha256"],
        "published_main": EXPECT["published_main"],
        "tolerance": EXPECT["tolerance"],
        "arms_expected": len(EXPECT["arms"]),
        "arms": {},
        "gpu_state_at_check": nvidia_smi(),
        "no_vector_statement": (
            "Read-only: each predictions.json and qwen-bin-logits.json was "
            "SHA-256 streamed; complete.json was parsed only for scalar "
            "authority/count/pin/dev fields. No prediction vector, label, "
            "test/evaluation value, G.5 seal or signed-file body was read."),
        "expected_total_predictions": sum(
            a["n_predictions"] for a in EXPECT["arms"].values()),
    }
    for label, run_status in (
            ("run_root_status", os.path.join(RUN_ROOT, "status")),
            ("driver_scratch_status",
             "/data1/zli538/paperb_d3b_dev_replay_20261208/predict-20261208b/status")):
        try:
            with open(run_status) as fh:
                out[label] = fh.read().strip()[:200]
        except OSError as exc:
            out[label] = "absent: %r" % (exc,)

    failures = []
    for arm, exp in sorted(EXPECT["arms"].items()):
        rec = {"attempt_dirs": [], "checks": {}, "failures": []}
        arm_root = os.path.join(RUN_ROOT, arm)
        rec["arm_root"] = arm_root
        try:
            attempts = sorted(
                d for d in os.listdir(arm_root)
                if d.startswith("attempt-") and os.path.isdir(os.path.join(arm_root, d)))
        except OSError as exc:
            attempts = []
            rec["failures"].append("arm_root unreadable: %r" % (exc,))
        rec["attempt_dirs"] = attempts
        rec["checks"]["one_attempt"] = attempts == ["attempt-01"]
        if not rec["checks"]["one_attempt"]:
            rec["failures"].append("expected exactly ['attempt-01'], got %r" % (attempts,))
            rec["verdict"] = "FAIL"
            out["arms"][arm] = rec
            failures.append(arm)
            continue

        adir = os.path.join(arm_root, "attempt-01")
        try:
            complete_path = os.path.join(adir, "complete.json")
            pred_path = os.path.join(adir, "predictions.json")
            rec["complete_sha256"], rec["complete_bytes"] = sha256_file(complete_path)
            rec["predictions_sha256"], rec["predictions_bytes"] = sha256_file(pred_path)
            with open(complete_path, "rb") as fh:
                d = json.load(fh)
            rec["receipt"] = project_receipt(d)
        except Exception as exc:
            rec["failures"].append("receipt/prediction read failed: %r" % (exc,))
            rec["verdict"] = "FAIL"
            out["arms"][arm] = rec
            failures.append(arm)
            continue

        qexp = exp.get("qwen_bin_logits_sha256")
        if qexp:
            qpath = os.path.join(adir, "qwen-bin-logits.json")
            if os.path.exists(qpath):
                rec["qwen_bin_logits_sha256"], rec["qwen_bin_logits_bytes"] = sha256_file(qpath)
            else:
                rec["qwen_bin_logits_sha256"] = None
                rec["qwen_bin_logits_bytes"] = None
        else:
            rec["qwen_bin_logits_sha256"] = None
            rec["qwen_bin_logits_bytes"] = None
            rec["qwen_bin_logits_expected"] = None

        r = rec["receipt"]
        c = rec["checks"]
        c["complete_sha256"] = rec["complete_sha256"] == exp["complete_sha256"]
        c["predictions_sha256"] = rec["predictions_sha256"] == exp["predictions_sha256"]
        c["qwen_bin_logits_sha256"] = (
            (qexp is None and rec["qwen_bin_logits_sha256"] is None)
            or (qexp is not None and rec["qwen_bin_logits_sha256"] == qexp))
        c["n_predictions"] = r["n_predictions"] == exp["n_predictions"]
        c["missing_for_gate_empty"] = r["missing_for_gate_len"] == 0
        c["autotune_zero"] = r.get("autotune_lines") == 0
        a = r["authority"]
        c["authority_note"] = a.get("note_sha256") == EXPECT["note_sha256"]
        c["authority_code"] = a.get("code_commit") == EXPECT["code_commit"]
        c["authority_inputs"] = a.get("inputs_sha256") == EXPECT["inputs_sha256"]
        c["authority_run_id"] = a.get("run_id") == EXPECT["run_id"]
        c["authority_tolerance"] = a.get("dev_replay_tolerance") == EXPECT["tolerance"]
        c["authority_main"] = a.get("published_main") == EXPECT["published_main"]
        c["p4_arm_pin"] = (r.get("pin_sha256") == exp.get("p4_arm_pin_sha256")
                           if exp.get("p4_arm_pin_sha256") else True)
        c["checkpoint_tree"] = (r.get("best_tree_sha256") == exp.get("checkpoint_sha256")
                                if exp.get("checkpoint_sha256") else True)
        c["calibration_temperature"] = (
            r.get("temperature_sha256") == exp.get("calibration_sha256")
            if exp.get("calibration_sha256") else True)
        c["preselect"] = (r.get("preselect_sha256") == exp.get("preselect_sha256")
                          if exp.get("preselect_sha256") else True)

        dev_exp = exp.get("dev_replay")
        if dev_exp:
            dev = r.get("dev_replay") or {}
            c["dev_n_compared"] = dev.get("n_compared") == dev_exp.get("n_compared")
            c["dev_max_abs_error"] = dev.get("max_abs_error") == dev_exp.get("max_abs_error")
            c["dev_prompt_sha256"] = (dev.get("dev_prompt_sha256")
                                      == dev_exp.get("dev_prompt_sha256"))
            c["dev_tolerance"] = dev.get("absolute_tolerance") == EXPECT["tolerance"]
        else:
            c["dev_not_applicable"] = r.get("dev_replay") is None

        bad = [k for k, v in c.items() if not v]
        rec["failures"].extend("check failed: " + k for k in bad)
        rec["verdict"] = "PASS" if not bad else "FAIL"
        if bad:
            failures.append(arm)
        out["arms"][arm] = rec

    out["checks_summary"] = {
        "n_arms": len(EXPECT["arms"]),
        "n_pass": len(EXPECT["arms"]) - len(failures),
        "n_fail": len(failures),
        "failed_arms": failures,
        "all_pass": not failures,
    }
    out["verdict"] = "PASS" if not failures else "FAIL"
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    sys.stdout.write("\n")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
