#!/usr/bin/env python3
"""compute/20261218-61 addendum 2: copy-root calls on deepthought for changed release-wrapper fixtures."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

WORK = Path("/var/tmp/pbc-20261218-61-add2-work-b")
SHARED = Path("/work/dwong/pbc-20261218-61-add2")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
ALIAS_PARENT = Path("/var/tmp/pbc-20261218-61-add2")
FINAL = "confirmation-analysis-consumed.json"
RESULTS = {
    "task": "compute/20261218-61", "addendum": 2, "side": "deepthought",
    "host": os.uname().nodename,
    "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "checks": {}, "failures": [], "result_lines": [],
}


def log(msg):
    print(f"[{time.strftime('%H:%M:%S', time.gmtime())}] {msg}", flush=True)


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
        RESULTS["result_lines"].append({"check": name, "ok": bool(cond), "detail": detail})
    log(("CHECK PASS " if cond else "CHECK FAIL ") + name +
        ("" if cond else f": {detail!r}"))
    return bool(cond)


def save():
    RESULTS["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    path = SHARED / "copy_call_b_results.json"
    path.write_text(json.dumps(RESULTS, indent=1, sort_keys=True, allow_nan=False) + "\n")
    (SHARED / "copy_call_b_results.sha256").write_text(
        sha(path) + "  copy_call_b_results.json\n")


def cli(copy_root: Path, pair: dict, root_arg: str, job_id: str):
    run_root = pair["run_root"]
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{copy_root}/src:{HARNESS}/src:{PYDEPS}"
    env["AR_HARNESS_ROOT"] = str(HARNESS)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    cmd = [
        sys.executable, "-B", "-m", "r1.c3.a4_confirmation_release",
        "--root", root_arg, "--job-id", job_id,
        "--seal-commit", pair["seal_spec"],
        "--expected-roster-sha256", pair["expected_roster_sha256"],
        "--expected-pins-full-sha256", pair["expected_pins_full_sha256"],
        "--expected-pins-first-pair-sha256", pair["expected_pins_first_pair_sha256"],
        "--expected-root", str(run_root),
        "--expected-copy-root", str(pair["copy_root"]),
        "--config", str(Path(root_arg) / "analysis-config.json"),
        "--exposure-map", str(Path(root_arg) / "exposure_map.json"),
        "--expected-map-sha256", pair["expected_map_sha256"],
    ]
    return subprocess.run(cmd, cwd=str(copy_root), env=env, text=True,
                          capture_output=True, timeout=120)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    ctx = rj(SHARED / "fixture_context.json")
    if not ALIAS_PARENT.exists():
        ALIAS_PARENT.mkdir(mode=0o700)

    for label in ("kill_between",):
        pair = ctx["pairs"][label]
        run_root = Path(pair["run_root"])
        copy_root = Path(pair["copy_root"])
        if not copy_root.is_dir() or not (copy_root / "src").is_dir():
            raise RuntimeError(f"copy root missing: {label}")
        alias = ALIAS_PARENT / ("run-" + label)
        if not alias.exists() and not alias.is_symlink():
            alias.symlink_to(str(copy_root))
        resolved_alias = alias.resolve()
        check(f"{label}_alias_resolves_to_copy_root",
              resolved_alias == copy_root.resolve(),
              {"alias": str(alias), "resolved": str(resolved_alias),
               "copy_root": str(copy_root)})
        cons_path = copy_root / FINAL
        check(f"{label}_copy_record_visible_on_deepthought",
              cons_path.is_file(),
              {"path": str(cons_path),
               "sha256": sha(cons_path) if cons_path.is_file() else None,
               "record": rj(cons_path) if cons_path.is_file() else None})
        if not cons_path.is_file():
            continue
        before_entries = sorted(p.name for p in copy_root.iterdir())
        before_cons_sha = sha(cons_path)
        calls = [("copy_root_direct", str(copy_root)),
                 ("copy_root_alias", str(alias))]
        for tag, root_arg in calls:
            proc = cli(copy_root, pair, root_arg,
                       f"fixture-add2-{label}-copycall")
            (WORK / f"copycall_{label}_{tag}.out").write_text(proc.stdout)
            (WORK / f"copycall_{label}_{tag}.err").write_text(proc.stderr)
            out = proc.stdout.strip()
            check(f"{label}_{tag}_refused",
                  proc.returncode == 2 and out == "STOP: release_already_consumed",
                  {"root_arg": root_arg, "rc": proc.returncode, "stdout": out,
                   "stderr": proc.stderr[-300:]}, result_line=True)
        after_entries = sorted(p.name for p in copy_root.iterdir())
        after_cons_sha = sha(cons_path)
        check(f"{label}_copy_calls_wrote_nothing",
              before_entries == after_entries and before_cons_sha == after_cons_sha and
              not any((copy_root / n).exists() for n in (
                  "confirmation-release-receipt.json", "confirmation-analysis.json",
                  "confirmation-analysis-receipt.json")) and
              not (copy_root / "confirmation-exports").exists(),
              {"entries_equal": before_entries == after_entries,
               "consumption_sha_equal": before_cons_sha == after_cons_sha})

    save()
    log(f"COPYCALL DONE failures={RESULTS['failures']}")
    return 0 if not RESULTS["failures"] else 1


if __name__ == "__main__":
    try:
        rc = main()
    except BaseException as exc:
        import traceback
        RESULTS["failures"].append("fatal")
        RESULTS["fatal"] = traceback.format_exc()
        save()
        print("COPYCALL FATAL", repr(exc), flush=True)
        rc = 1
    raise SystemExit(rc)
