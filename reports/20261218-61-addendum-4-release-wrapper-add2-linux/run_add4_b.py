#!/usr/bin/env python3
"""compute/20261218-61 addendum 4: copy-root and alias refusal calls on deepthought."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

WORK = Path("/var/tmp/pbc-20261218-61-add4-work-b")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
SHARED = Path("/work/dwong/pbc-20261218-61-add4")
FINAL = "confirmation-analysis-consumed.json"
RESULTS = {
    "task": "compute/20261218-61", "addendum": 4, "side": "deepthought",
    "host": os.uname().nodename,
    "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "checks": {}, "failures": [], "result_lines": [], "calls": {},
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


def check(name, cond, detail=None, result_line=False):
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
    raw = json.dumps(RESULTS, indent=1, sort_keys=True, allow_nan=False) + "\n"
    (WORK / "alias_results.json").write_text(raw)
    (SHARED / "alias_results.json").write_text(raw)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    labels = ("stall", "fserror")
    waited = 0
    while True:
        if all((SHARED / f"alias_trigger_{l}.json").is_file() for l in labels):
            break
        if waited >= 1200:
            raise RuntimeError("timed out waiting for alias triggers")
        time.sleep(3)
        waited += 3
    log(f"triggers present after {waited}s")
    ctx = json.loads((SHARED / "fixture_context.json").read_text())
    code_dir = ctx.get("code_dir", str(SHARED / "code"))
    for label in labels:
        trigger = json.loads((SHARED / f"alias_trigger_{label}.json").read_text())
        pair = ctx["pairs"][label]
        copy_root = Path(pair["copy_root"])
        run_root = Path(pair["run_root"])
        alias = Path(pair["alias_path"])
        if alias.is_symlink():
            if alias.resolve() != copy_root.resolve():
                raise RuntimeError(f"existing alias points elsewhere: {alias}")
        elif alias.exists():
            raise RuntimeError(f"existing non-symlink alias path: {alias}")
        else:
            alias.symlink_to(copy_root)
        rec = copy_root / FINAL
        rec_sha = sha(rec)
        check(f"{label}_copy_record_sha_matches_trigger",
              rec_sha == trigger["copy_record_sha256"],
              {"actual": rec_sha, "trigger": trigger["copy_record_sha256"]},
              result_line=True)
        for use_root, tag in ((copy_root, "copy"), (alias, "alias")):
            jid = f"after-{label}-{tag}-dt"
            args = [
                "--root", str(use_root), "--job-id", jid,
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
            env = os.environ.copy()
            env["PYTHONPATH"] = f"{code_dir}:{HARNESS}/src:{PYDEPS}"
            env["AR_HARNESS_ROOT"] = str(HARNESS)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            t0 = time.time()
            proc = subprocess.run(
                [sys.executable, "-B", "-m", "r1.c3.a4_confirmation_release", *args],
                cwd=str(copy_root), env=env, text=True, capture_output=True, timeout=300)
            dt = time.time() - t0
            out_p = WORK / f"alias_{label}_{tag}.out"
            err_p = WORK / f"alias_{label}_{tag}.err"
            out_p.write_text(proc.stdout)
            err_p.write_text(proc.stderr)
            log(f"ALIAS {label} {tag} job={jid} rc={proc.returncode} dt={dt:.2f}s")
            entry = {"rc": proc.returncode, "stdout": proc.stdout[-400:],
                     "stderr": proc.stderr[-400:], "seconds": dt,
                     "root": str(use_root), "job_id": jid}
            RESULTS["calls"][f"{label}_{tag}"] = entry
            check(f"{label}_{tag}_refused_already_consumed",
                  proc.returncode == 2 and
                  "STOP: release_already_consumed" in proc.stdout,
                  entry, result_line=True)
        check(f"{label}_copy_record_unchanged_after_family",
              sha(rec) == rec_sha, sha(rec), result_line=True)
        check(f"{label}_no_run_or_extra_outputs",
              not (run_root / FINAL).exists() and
              not (copy_root / "confirmation-analysis.json").exists() and
              not (copy_root / "confirmation-release-receipt.json").exists(),
              {"run_record": (run_root / FINAL).exists()}, result_line=True)
    save()
    log(f"ALIAS DONE failures={RESULTS['failures']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        log(f"ALIAS FAILED: {type(exc).__name__}: {exc}")
        save()
        raise
