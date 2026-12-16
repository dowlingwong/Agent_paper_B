#!/usr/bin/env python3
"""Tier-2 signal/lifetime tests for lease_runner.py v2 (compute/20261216-20).

Run on a Linux host (deepthought2) with a fake nvidia-smi on PATH and no GPU
or service.  The test never touches a real card, lease directory, session or
paper output.  Every case uses its own root under --outdir.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import signal
import subprocess
import sys
import time
from pathlib import Path

FAKE_NVIDIA_SMI = """#!/bin/sh
case "$*" in
  *query-gpu*)
    echo "0, GPU-test-prop, L40S, 46068, 40000, 1.0"
    echo "1, GPU-test-side, L40S, 46068, 40000, 1.0"
    ;;
  *query-compute-apps*)
    true
    ;;
  *)
    echo "unexpected nvidia-smi query: $*" >&2
    exit 1
    ;;
esac
"""
PROBE = (
    "import fcntl,os,sys\n"
    "fd=os.open(sys.argv[1],os.O_RDWR|os.O_CREAT,0o600)\n"
    "try:\n fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)\n"
    "except BlockingIOError:\n print('BLOCKED'); sys.exit(3)\n"
    "print('AVAILABLE'); sys.exit(0)\n"
)
SHELL_WITH_CHILD = (
    'echo $$ > "$LEASE_TEST_CMD_PID"; '
    '/bin/sh -c \'echo $$ > "$LEASE_TEST_CHILD_PID"; exec sleep 300\''
)


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def wait_for(fn, timeout=10.0, interval=0.05):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if fn():
            return True
        time.sleep(interval)
    return False


def proc_alive(pid):
    if pid is None:
        return False
    try:
        status = Path(f"/proc/{pid}/status").read_text()
    except FileNotFoundError:
        return False
    except PermissionError:
        return True
    state = next((line for line in status.splitlines() if line.startswith("State:")), "")
    return not state.endswith("\tZ") and not state.strip().endswith("(zombie)")


def lock_probe(path):
    p = subprocess.run([sys.executable, "-c", PROBE, str(path)], text=True, capture_output=True)
    return {"rc": p.returncode, "output": (p.stdout + p.stderr).strip()}


def read_pid(path):
    try:
        return int(Path(path).read_text().strip())
    except Exception:
        return None


def write_case(root, job_ids_suffix=""):
    root.mkdir(parents=True, exist_ok=True)
    fakebin = root / "fakebin"
    fakebin.mkdir(exist_ok=True)
    smi = fakebin / "nvidia-smi"
    smi.write_text(FAKE_NVIDIA_SMI)
    smi.chmod(0o755)
    pins = {
        "memory": {
            "proposer_gpu_uuid": "GPU-test-prop",
            "sidecar_gpu_uuid": "GPU-test-side",
            "proposer_min_free_mib": 30000,
            "sidecar_min_free_mib": 30000,
        },
        "d3": {
            "campaign_model": "L40S",
            "proposer": {"alias": "gemma4_31b"},
            "route": {"host": platform.node().split(".")[0]},
        },
    }
    at_rest = {
        "lease": False,
        "model": "L40S",
        "proposer_model": "gemma4_31b",
        "test_scope": "fake nvidia-smi; tier-2 signal test",
    }
    pins_path = root / "pins.json"
    observed = root / "observed.json"
    pins_path.write_text(json.dumps(pins, indent=1, sort_keys=True) + "\n")
    observed.write_text(json.dumps(at_rest, indent=1, sort_keys=True) + "\n")
    return {
        "root": root, "fakebin": fakebin, "pins": pins_path, "observed": observed,
        "locks": root / "locks", "records": root / "records", "at_rest_sha": sha256(observed),
        "lock_paths": [root / "locks" / "GPU-test-prop.lock", root / "locks" / "GPU-test-side.lock"],
    }


def start_wrapper(ctx, wrapper, job_id, command, extra_env=None):
    env = dict(os.environ)
    env["PATH"] = str(ctx["fakebin"]) + ":" + env.get("PATH", "")
    env["PYTHONUNBUFFERED"] = "1"
    env["LEASE_TEST_CMD_PID"] = str(ctx["root"] / f"cmd-{job_id}.pid")
    env["LEASE_TEST_CHILD_PID"] = str(ctx["root"] / f"child-{job_id}.pid")
    if extra_env:
        env.update(extra_env)
    cmd = [
        sys.executable, "-B", str(wrapper),
        "--pins", str(ctx["pins"]), "--observed", str(ctx["observed"]),
        "--lock-dir", str(ctx["locks"]), "--record-dir", str(ctx["records"]),
        "--job-id", job_id, "--grace-seconds", "1.0", "--", *command,
    ]
    log_path = ctx["root"] / f"wrapper-{job_id}.log"
    log = open(log_path, "w")
    proc = subprocess.Popen(cmd, env=env, text=True, stdout=log, stderr=subprocess.STDOUT)
    log.close()
    proc._lease_log = log_path
    return proc


def finish(proc, timeout=15.0):
    timeout_flag = False
    try:
        proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        timeout_flag = True
        proc.kill()
        try:
            proc.wait(timeout=5.0)
        except subprocess.TimeoutExpired:
            pass
    log_path = getattr(proc, "_lease_log", None)
    text = log_path.read_text() if log_path and log_path.exists() else ""
    return {"rc": None if timeout_flag else proc.returncode, "timeout": timeout_flag,
            "stdout": text, "stderr": ""}


def running_state(ctx):
    try:
        doc = json.loads(ctx["observed"].read_text())
        return doc.get("lease") is True
    except Exception:
        return False


def last_record(ctx, prefix):
    files = sorted(ctx["records"].glob(prefix + "*.json"))
    return files[-1] if files else None


def base_result(case, ctx, proc):
    return {
        "case": case,
        "root": str(ctx["root"]),
        "wrapper_pid": proc.pid,
        "at_rest_sha256": ctx["at_rest_sha"],
    }


def finalize_case(res, ctx, proc, wrapper_out, check_extra=None):
    observed_doc = json.loads(ctx["observed"].read_text())
    observed_sha = sha256(ctx["observed"])
    locks = [lock_probe(p) for p in ctx["lock_paths"]]
    rel = last_record(ctx, "lease-release-")
    run = last_record(ctx, "lease-running-")
    res.update({
        "wrapper_rc": wrapper_out["rc"],
        "wrapper_timeout": wrapper_out["timeout"],
        "wrapper_stdout": wrapper_out["stdout"],
        "wrapper_stderr": wrapper_out["stderr"],
        "observed_after": {
            "lease": observed_doc.get("lease"),
            "sha256": observed_sha,
            "restored_at_rest_exact": observed_sha == ctx["at_rest_sha"],
        },
        "locks_free_after": [p["rc"] == 0 for p in locks],
        "lock_probes_after": locks,
        "running_record": str(run) if run else None,
        "release_record": str(rel) if rel else None,
    })
    res.setdefault("checks", {})
    if rel:
        res["release_doc"] = json.loads(rel.read_text())
    if run:
        res["running_record_sha256"] = sha256(run)
    if check_extra:
        check_extra(res, ctx, proc, observed_doc, observed_sha)
    res["pass"] = all(res["checks"].values())
    return res


def check_common_clean(res, key_prefix="", expect_lease=False):
    res["checks"].update({
        f"{key_prefix}locks_free": all(res["locks_free_after"]),
        f"{key_prefix}release_record_written": bool(res.get("release_record")),
    })


def case_simple(wrapper, outdir, name, command, expected_rc):
    ctx = write_case(outdir / name)
    proc = start_wrapper(ctx, wrapper, name, command)
    out = finish(proc)
    res = base_result(name, ctx, proc)

    def extra(res, ctx, proc, observed_doc, observed_sha):
        rel = last_record(ctx, "lease-release-")
        res["checks"].update({
            "rc_matches": res["wrapper_rc"] == expected_rc,
            "no_timeout": not res["wrapper_timeout"],
            "observed_at_rest": observed_doc.get("lease") is False and observed_sha == ctx["at_rest_sha"],
            "locks_free": all(res["locks_free_after"]),
            "release_record_written": rel is not None,
        })
        if rel:
            rel_doc = json.loads(rel.read_text())
            res["checks"]["release_child_returncode"] = rel_doc.get("child_returncode") == expected_rc
            gp = rel_doc.get("lease_guardian_pid")
            res["guardian_alive_after"] = proc_alive(gp)
            res["checks"]["guardian_gone"] = not proc_alive(gp)
    return finalize_case(res, ctx, proc, out, extra)


def case_signal(wrapper, outdir, name, sig, expected_signal_name):
    ctx = write_case(outdir / name)
    proc = start_wrapper(ctx, wrapper, name, ["/bin/sh", "-c", SHELL_WITH_CHILD])
    res = base_result(name, ctx, proc)
    cmd_pid_file = ctx["root"] / f"cmd-{name}.pid"
    child_pid_file = ctx["root"] / f"child-{name}.pid"
    started = wait_for(lambda: running_state(ctx) and read_pid(cmd_pid_file) and read_pid(child_pid_file), 8.0)
    cmd_pid = read_pid(cmd_pid_file)
    child_pid = read_pid(child_pid_file)
    res["started"] = bool(started)
    res["command_pid"] = cmd_pid
    res["command_child_pid"] = child_pid
    wrapper_alive_before = proc_alive(proc.pid)
    res["wrapper_alive_before_signal"] = wrapper_alive_before
    if started:
        os.kill(proc.pid, sig)
    out = finish(proc, timeout=15.0)
    # Allow reaping of grandchildren by init/guardian to settle.
    gone = wait_for(lambda: not proc_alive(cmd_pid) and not proc_alive(child_pid), 5.0)
    res["command_pid_alive_after"] = proc_alive(cmd_pid)
    res["command_child_pid_alive_after"] = proc_alive(child_pid)

    def extra(res, ctx, proc, observed_doc, observed_sha):
        rel = last_record(ctx, "lease-release-")
        res["checks"].update({
            "started": bool(started),
            "command_and_child_gone": bool(gone),
            "observed_at_rest": observed_doc.get("lease") is False and observed_sha == ctx["at_rest_sha"],
            "locks_free": all(res["locks_free_after"]),
            "release_record_written": rel is not None,
        })
        if rel:
            rel_doc = json.loads(rel.read_text())
            res["release_signals_received"] = rel_doc.get("wrapper_signals_received")
            res["checks"]["signal_forwarded_recorded"] = int(sig) in (rel_doc.get("wrapper_signals_received") or [])
            res["checks"]["wrapper_rc_nonzero_after_signal"] = res["wrapper_rc"] not in (0, None)
            gp = rel_doc.get("lease_guardian_pid")
            res["guardian_alive_after"] = proc_alive(gp)
            res["checks"]["guardian_gone"] = not proc_alive(gp)
    return finalize_case(res, ctx, proc, out, extra)


def case_sigkill(wrapper, outdir, name, grace=1.0):
    ctx = write_case(outdir / name)
    proc = start_wrapper(ctx, wrapper, name, ["/bin/sh", "-c", SHELL_WITH_CHILD])
    res = base_result(name, ctx, proc)
    cmd_pid_file = ctx["root"] / f"cmd-{name}.pid"
    child_pid_file = ctx["root"] / f"child-{name}.pid"
    started = wait_for(lambda: running_state(ctx) and read_pid(cmd_pid_file) and read_pid(child_pid_file), 8.0)
    cmd_pid = read_pid(cmd_pid_file)
    child_pid = read_pid(child_pid_file)
    run = last_record(ctx, "lease-running-")
    run_sha = sha256(run) if run else None
    wrapper_pid = proc.pid
    res.update({"started": bool(started), "command_pid": cmd_pid, "command_child_pid": child_pid,
                "running_record": str(run) if run else None, "running_record_sha256": run_sha})
    if started:
        os.kill(wrapper_pid, signal.SIGKILL)
    out = finish(proc, timeout=10.0)
    # Guardian gets PDEATHSIG=SIGTERM, forwards SIGTERM to the command group,
    # and escalates after the 1 s test grace if needed.
    gone = wait_for(lambda: not proc_alive(cmd_pid) and not proc_alive(child_pid) and not proc_alive(wrapper_pid), 8.0)
    observed_doc = json.loads(ctx["observed"].read_text())
    observed_sha = sha256(ctx["observed"])
    locks = [lock_probe(p) for p in ctx["lock_paths"]]
    res.update({
        "wrapper_rc": out["rc"],
        "wrapper_stdout": out["stdout"],
        "wrapper_stderr": out["stderr"],
        "command_pid_alive_after": proc_alive(cmd_pid),
        "command_child_pid_alive_after": proc_alive(child_pid),
        "observed_after_kill": {
            "lease": observed_doc.get("lease"),
            "sha256": observed_sha,
            "equals_running_record": bool(run_sha and observed_sha == run_sha),
        },
        "locks_free_after_kill": [p["rc"] == 0 for p in locks],
        "lock_probes_after_kill": locks,
        "release_record": None,
        "checks": {
            "started": bool(started),
            "command_and_child_gone": bool(gone),
            "locks_free_after_kill": all(p["rc"] == 0 for p in locks),
            "observed_stale_lease_true": observed_doc.get("lease") is True,
            "observed_equals_running_record": bool(run_sha and observed_sha == run_sha),
        },
    })
    # Next start must refuse the stale lease=true record, leave it intact,
    # and preserve a stale copy.  Both locks are free here.
    proc2 = start_wrapper(ctx, wrapper, name + "-next", ["/bin/sh", "-c", "exit 0"])
    out2 = finish(proc2, timeout=10.0)
    observed_after_refusal_sha = sha256(ctx["observed"])
    locks_after_refusal = [lock_probe(p) for p in ctx["lock_paths"]]
    stale_files = sorted(ctx["records"].glob("stale-observed-*.json"))
    res["next_start"] = {
        "rc": out2["rc"],
        "stdout": out2["stdout"],
        "stderr": out2["stderr"],
        "observed_sha256_unchanged": observed_after_refusal_sha == observed_sha,
        "locks_free": [p["rc"] == 0 for p in locks_after_refusal],
        "stale_copy": str(stale_files[-1]) if stale_files else None,
        "stale_copy_sha256": sha256(stale_files[-1]) if stale_files else None,
        "pass": out2["rc"] == 79 and "STOP: observed_path at rest declares lease=True"
                in (out2["stdout"] + out2["stderr"]) and observed_after_refusal_sha == observed_sha
                and all(p["rc"] == 0 for p in locks_after_refusal) and bool(stale_files),
    }
    res["checks"]["stale_refused_and_preserved"] = res["next_start"]["pass"]
    res["pass"] = all(res["checks"].values())
    return res


def case_second_wrapper(wrapper, outdir, name):
    ctx = write_case(outdir / name)
    proc1 = start_wrapper(ctx, wrapper, name + "-first", ["/bin/sh", "-c", SHELL_WITH_CHILD])
    res = base_result(name, ctx, proc1)
    cmd_pid_file = ctx["root"] / f"cmd-{name}-first.pid"
    child_pid_file = ctx["root"] / f"child-{name}-first.pid"
    started = wait_for(lambda: running_state(ctx) and read_pid(cmd_pid_file) and read_pid(child_pid_file), 8.0)
    cmd_pid = read_pid(cmd_pid_file)
    child_pid = read_pid(child_pid_file)
    run = last_record(ctx, "lease-running-")
    run_sha = sha256(run) if run else None
    locks_during = [lock_probe(p) for p in ctx["lock_paths"]]
    proc2 = start_wrapper(ctx, wrapper, name + "-second", ["/bin/sh", "-c", "exit 0"])
    out2 = finish(proc2, timeout=10.0)
    observed_during_sha = sha256(ctx["observed"])
    locks_after_second = [lock_probe(p) for p in ctx["lock_paths"]]
    res.update({
        "started": bool(started),
        "first_wrapper_pid": proc1.pid,
        "command_pid": cmd_pid,
        "command_child_pid": child_pid,
        "second_wrapper": {
            "rc": out2["rc"], "stdout": out2["stdout"], "stderr": out2["stderr"],
            "refused": out2["rc"] == 79,
        },
        "locks_held_while_first_runs": [p["rc"] != 0 for p in locks_during],
        "locks_free_after_second_while_first_runs": [p["rc"] == 0 for p in locks_after_second],
        "observed_during_equals_running_record": bool(run_sha and observed_during_sha == run_sha),
        "first_still_alive_after_second": proc_alive(proc1.pid),
        "checks": {
            "started": bool(started),
            "second_refused": out2["rc"] == 79,
            "second_refusal_preserved_running_record": bool(run_sha and observed_during_sha == run_sha),
            "locks_still_held": all(p["rc"] != 0 for p in locks_during)
                               and all(p["rc"] != 0 for p in locks_after_second),
            "first_still_running": proc_alive(proc1.pid),
        },
    })
    if started:
        os.kill(proc1.pid, signal.SIGTERM)
    out1 = finish(proc1, timeout=15.0)
    gone = wait_for(lambda: not proc_alive(cmd_pid) and not proc_alive(child_pid), 5.0)
    final = finalize_case(res, ctx, proc1, out1, None)
    observed_doc = json.loads(ctx["observed"].read_text())
    observed_sha = sha256(ctx["observed"])
    rel = last_record(ctx, "lease-release-")
    final.update({
        "first_rc": out1["rc"],
        "first_stderr": out1["stderr"],
        "command_and_child_gone_after_first_stop": bool(gone),
        "observed_final_lease": observed_doc.get("lease"),
        "observed_final_restored_exact": observed_sha == ctx["at_rest_sha"],
    })
    final["checks"].update({
        "command_and_child_gone": bool(gone),
        "observed_at_rest": observed_doc.get("lease") is False and observed_sha == ctx["at_rest_sha"],
        "locks_free": all(final["locks_free_after"]),
        "release_record_written": rel is not None,
    })
    final["pass"] = all(final["checks"].values())
    return final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wrapper", type=Path, required=True)
    ap.add_argument("--outdir", type=Path, required=True)
    args = ap.parse_args()
    wrapper = args.wrapper.resolve()
    outdir = args.outdir.resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    results = []
    # 1 normal end
    results.append(case_simple(wrapper, outdir, "normal_end", ["/bin/sh", "-c", "echo normal-ok; exit 0"], 0))
    # 2 command fails
    results.append(case_simple(wrapper, outdir, "command_fails", ["/bin/sh", "-c", "echo failing >&2; exit 7"], 7))
    # 3 signals to wrapper: SIGTERM, SIGINT, SIGHUP
    results.append(case_signal(wrapper, outdir, "sigterm_wrapper", signal.SIGTERM, "SIGTERM"))
    results.append(case_signal(wrapper, outdir, "sigint_wrapper", signal.SIGINT, "SIGINT"))
    results.append(case_signal(wrapper, outdir, "sighup_wrapper", signal.SIGHUP, "SIGHUP"))
    # 4 SIGKILL wrapper (PDEATHSIG path) then stale refusal at next start
    results.append(case_sigkill(wrapper, outdir, "sigkill_wrapper"))
    # 5 second wrapper while first runs
    results.append(case_second_wrapper(wrapper, outdir, "second_wrapper"))
    doc = {
        "schema": "paperb_a4_lease_runner_test_20261216/v2",
        "checked_utc": iso_now(),
        "host": platform.node(),
        "platform": platform.platform(),
        "python": sys.version,
        "wrapper_path": str(wrapper),
        "wrapper_sha256": sha256(wrapper),
        "test_script_sha256": sha256(__file__),
        "scope": "Linux deepthought2 tier-2 test with fake nvidia-smi; no GPU, service, real lease or paper output touched",
        "cases": results,
        "all_pass": all(r["pass"] for r in results),
    }
    out = outdir / "results.json"
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    for r in results:
        print(f"{r['case']}: {'PASS' if r['pass'] else 'FAIL'} {json.dumps(r['checks'], sort_keys=True)}")
    print(f"ALL_PASS={doc['all_pass']} results={out} sha256={sha256(out)}")
    return 0 if doc["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
