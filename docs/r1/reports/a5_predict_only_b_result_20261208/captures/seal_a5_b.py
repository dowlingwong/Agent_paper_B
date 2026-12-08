#!/usr/bin/env python3
"""Recover the A5 predict-only -b aggregate seal after the driver finalizer hung.

Reads only the 13 arm completion receipts and hashes the private/run trees.
Never prints or copies prediction vectors.
"""
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RUN_ID = "trackp-p4-p2-a5-predict-20261208-b"
CODE = "eba246c2a8788a862f0577f4c9b5ad0622fac1a3"
NOTE_SHA = "2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659"
INPUTS_SHA = "1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f"
MAIN = "04de87637c377080a5b77553ebc835851aae2a04"
MEAS_SHA = "b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7"
TOL = 0.0001

PRIVATE = Path("/data1/zli538/paperb_p4_phase2_20261206") / RUN_ID
RUN = Path("/data1/zli538/paperb_d3b_dev_replay_20261208/predict-20261208b")
REC = Path("/data1/zli538/paperb_d3b_dev_replay_20261208/a5-predict-b-seal-20261208T1358Z-a2")

EXPECTED_COUNTS = {
    "A5": 6658,
    "A5-kev-0.8b": 6658,
    "A5-qwen3.5-0.8b-base": 6658,
    "A5-qwen3.5-4b-base": 6658,
    "A5@lono:digits_mlp": 684,
    "A5@lono:openml_breast_w": 596,
    "A5@lono:openml_climate": 600,
    "A5@lono:openml_credit_approval": 585,
    "A5@lono:openml_ionosphere": 610,
    "A5@lono:openml_sonar": 637,
    "A5@lono:tabular_mlp": 684,
    "A5@loso:MLAgentBench": 541,
    "A5@loso:MLGym": 1105,
}
FULL_ARMS = ["A5", "A5-kev-0.8b", "A5-qwen3.5-0.8b-base", "A5-qwen3.5-4b-base"]

# Dev prompt digests bound by the signed measurement manifest.
MEAS_DEV_PROMPT = {a: "50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473" for a in FULL_ARMS}
MEAS_SETTINGS = {
    "A5": "8c982ea8402477110b4eb08c25dfba0c9565cf1d2eee056d8421a438d0a22167",
    "A5-kev-0.8b": "f5bc3163157dd348dd1502d8ec33b03e726051e8d007ec3a7845569a78f79ba8",
    "A5-qwen3.5-0.8b-base": "1b88e9d548d49b8f5d688ec3d13cc84d05c89d310a21a931a827bacb396c62f8",
    "A5-qwen3.5-4b-base": "cdac3f4c3b0cf4404af2bead0ef0ad2a1db295f92f5d69bcb66c015e123770b9",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_sums(root: Path, out: Path, exclude_name=None):
    lines = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if exclude_name and rel == exclude_name:
            continue
        lines.append(f"{sha256(p)}  {rel}")
    out.write_text("\n".join(lines) + "\n")


def main():
    if REC.exists():
        print(f"REFUSING existing recovery dir {REC}", file=sys.stderr)
        return 3
    REC.mkdir(parents=False, exist_ok=False)

    checks = []
    arms = {}
    ok = True
    total_h = 0.0

    def check(name, cond, detail=""):
        nonlocal ok
        checks.append({"check": name, "pass": bool(cond), "detail": detail})
        if not cond:
            ok = False

    for arm, expected_n in EXPECTED_COUNTS.items():
        adir = PRIVATE / arm
        attempt = adir / "attempt-01"
        cpath = attempt / "complete.json"
        if not cpath.is_file():
            check(f"{arm}:complete", False, "missing complete.json")
            arms[arm] = {"error": "missing complete.json"}
            continue
        c = json.loads(cpath.read_bytes())
        auth = c.get("authority", {})
        kr = c.get("kernel_replay", {})
        lease = c.get("lease", {})
        dev = c.get("dev_replay") or {}
        pred = attempt / "predictions.json"
        pred_sha = sha256(pred) if pred.is_file() else None
        n = c.get("n_predictions")
        rec = {
            "complete_sha256": sha256(cpath),
            "n_predictions": n,
            "expected_n_predictions": expected_n,
            "predictions_sha256": c.get("predictions_sha256"),
            "predictions_file_sha256": pred_sha,
            "predictions_file_matches": pred_sha == c.get("predictions_sha256"),
            "dev_replay": dev,
            "kernel_settings_sha256": kr.get("settings_sha256"),
            "kernel_source_arm": kr.get("source_arm"),
            "autotune_lines": kr.get("autotune_lines"),
            "kernel_assignments_match_observed": kr.get("assignments") == kr.get("observed"),
            "missing_for_gate": c.get("missing_for_gate"),
            "held_device_hours": lease.get("held_device_hours"),
            "gpu_uuid": (lease.get("device") or {}).get("uuid"),
            "start_utc": lease.get("start_utc"),
            "end_utc": lease.get("end_utc"),
        }
        if arm.startswith("A5-qwen"):
            q = attempt / "qwen-bin-logits.json"
            qsha = sha256(q) if q.is_file() else None
            rec["qwen_bin_logits_sha256"] = c.get("qwen_bin_logits_sha256")
            rec["qwen_bin_logits_file_sha256"] = qsha
            rec["qwen_bin_logits_file_matches"] = qsha == c.get("qwen_bin_logits_sha256")
            check(f"{arm}:qwen_bin_logits", rec["qwen_bin_logits_file_matches"])
        else:
            rec["qwen_bin_logits_sha256"] = None

        check(f"{arm}:authority_code", auth.get("code_commit") == CODE)
        check(f"{arm}:authority_note", auth.get("note_sha256") == NOTE_SHA)
        check(f"{arm}:authority_inputs", auth.get("inputs_sha256") == INPUTS_SHA)
        check(f"{arm}:authority_main", auth.get("published_main") == MAIN)
        check(f"{arm}:authority_run_id", auth.get("run_id") == RUN_ID)
        check(f"{arm}:authority_tolerance", auth.get("dev_replay_tolerance") == TOL)
        check(f"{arm}:count", n == expected_n, f"{n} vs {expected_n}")
        check(f"{arm}:prediction_hash", rec["predictions_file_matches"])
        check(f"{arm}:missing_for_gate", c.get("missing_for_gate") == [], str(c.get("missing_for_gate")))
        check(f"{arm}:autotune_zero", kr.get("autotune_lines") == 0)
        check(f"{arm}:kernel_assignments", rec["kernel_assignments_match_observed"])
        if arm in FULL_ARMS:
            check(f"{arm}:dev_n", dev.get("n_compared") == 371)
            check(f"{arm}:dev_max", dev.get("max_abs_error") == 0.0)
            check(f"{arm}:dev_prompt_match", dev.get("dev_prompt_sha256") == MEAS_DEV_PROMPT[arm])
            check(f"{arm}:settings_match", kr.get("settings_sha256") == MEAS_SETTINGS[arm])
        total_h += lease.get("held_device_hours") or 0.0
        arms[arm] = rec

    check("n_arms", len(arms) == 13, str(len(arms)))
    check("total_held_device_hours", 0.0 < total_h < 12.0, f"{total_h:.6f}")

    log = RUN / "logs" / "driver.log"
    status = RUN / "status"
    log_text = log.read_text(errors="replace")
    check("driver:13_step_end", log_text.count("STEP_END") == 13)
    check("driver:13_rc0", log_text.count("rc=0") == 13)
    check("driver:4_lane_done", log_text.count("LANE_DONE") == 4)
    check("driver:no_fail_marker", "A5PREDICT_FAIL" not in log_text)
    bad_rc = []
    for rd in sorted((RUN / "legs").iterdir()):
        rc = (rd / "rc")
        if not rc.is_file() or rc.read_text().strip() not in ("0", "rc=0"):
            bad_rc.append(rd.name)
    check("driver:leg_rc_files", not bad_rc, ",".join(bad_rc))
    autotune_hits = [p.name for p in sorted((RUN / "legs").iterdir()) if "autotun" in (p / "stderr.txt").read_text(errors="replace").lower()]
    check("driver:no_autotune_lines", not autotune_hits, ",".join(autotune_hits))

    manifest = {
        "schema": "compute_a5_predict_only_manifest_20261208/v2-recovery",
        "run_id": RUN_ID,
        "code_commit": CODE,
        "note_sha256": NOTE_SHA,
        "inputs_sha256": INPUTS_SHA,
        "published_main": MAIN,
        "dev_replay_measurement_manifest_sha256": MEAS_SHA,
        "dev_replay_tolerance": TOL,
        "recovery": {
            "reason": "driver finalizer deadlocked after all 13 arm processes exited rc=0; aggregate manifest reconstructed from the sealed arm receipts",
            "run_root": str(RUN),
            "private_root": str(PRIVATE),
            "driver_log_sha256": sha256(log),
            "driver_status_sha256": sha256(status),
            "driver_status_at_recovery": status.read_text(errors="replace").strip(),
            "driver_pid": 2329044,
            "tmux_session": "a5-predict-20261208b",
            "utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "checks": checks,
        },
        "arms": arms,
        "n_arms": len(arms),
        "total_held_device_hours": round(total_h, 9),
        "verdict": "PASS" if ok else "FAIL",
    }
    (REC / "run-manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    # Preserve the hung-process scene (no vectors, no labels).
    ps = subprocess.run(["ps", "-eo", "pid,ppid,etime,stat,cmd"], text=True, capture_output=True)
    proc_lines = [ln for ln in ps.stdout.splitlines() if "2329044" in ln or "2329049" in ln or "2329051" in ln or "a5_predict_20261208b" in ln]
    wchan = {}
    for pid in (2329044, 2329049, 2329051):
        try:
            wchan[pid] = Path(f"/proc/{pid}/wchan").read_text().strip()
        except OSError as exc:
            wchan[pid] = f"unreadable: {exc}"
    tmux_pane = subprocess.run(
        ["tmux", "capture-pane", "-p", "-t", "a5-predict-20261208b", "-S", "-20"],
        text=True, capture_output=True,
    ).stdout
    (REC / "driver-hang.txt").write_text(
        "A5 predict-only -b driver finalizer hang (captured %s)\n"
        "tmux session: a5-predict-20261208b\n"
        "driver pid: 2329044; process-substitution shell: 2329049; tee: 2329051\n"
        "wchan: %s\n"
        "diagnosis: main bash is in do_wait; it waits for the process-substitution shell,\n"
        "which waits for tee; tee waits for EOF on the stdout pipe still held by main.\n"
        "All 13 arms had already exited rc=0 and written complete.json before the wait.\n"
        "status file at recovery: %s\n"
        "driver.log sha256: %s\n"
        "\n-- ps --\n%s\n"
        "\n-- tmux pane tail --\n%s\n"
        % (
            datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            json.dumps(wchan, sort_keys=True),
            status.read_text(errors="replace").strip(),
            sha256(log),
            "\n".join(proc_lines),
            tmux_pane,
        )
    )

    tree_sums(PRIVATE, REC / "private-SHA256SUMS")
    tree_sums(RUN, REC / "run-SHA256SUMS")
    tree_sums(REC, REC / "recovery-SHA256SUMS", exclude_name="recovery-SHA256SUMS")

    summary = {
        "verdict": manifest["verdict"],
        "n_arms": len(arms),
        "total_held_device_hours": manifest["total_held_device_hours"],
        "failed_checks": [c for c in checks if not c["pass"]],
        "manifest_sha256": sha256(REC / "run-manifest.json"),
        "private_sums_sha256": sha256(REC / "private-SHA256SUMS"),
        "run_sums_sha256": sha256(REC / "run-SHA256SUMS"),
        "driver_hang_sha256": sha256(REC / "driver-hang.txt"),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
