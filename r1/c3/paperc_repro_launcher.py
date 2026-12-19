"""CPU-limited launcher for the Paper C independent reproduction (local/20261219-73 add. 2).

Part 2 only; this module does not run unless invoked after the stage ACCEPT and
PLAN row.  It executes the frozen two-step protocol with ``ulimit -t`` and
``/usr/bin/time -p``:

1. input-check under ``ulimit -t 900``; record process CPU-s ``u1``
   (user + sys);
2. run under ``ulimit -t 900 - ceil(u1)`` into a fresh storage directory.

A single retry is allowed only when the run process dies from a non-cap
infrastructure signal before writing its output file; the used total is
reconciled first and the retry gets fresh storage under
``ulimit -t floor(900 - used)``.  A SIGXCPU/SIGKILL death or a missing or
uncertain CPU measurement is a STOP, never an infrastructure retry.  The
launcher also STOPs when the remaining allowance is below 199 CPU-s.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path
from typing import Any, Sequence

SCHEMA = "paperc_repro_launcher_receipt/v1"
DEFAULT_LIMIT_S = 900
MIN_REMAINDER_S = 199
TIME_BIN = "/usr/bin/time"
SHELL = "/bin/bash"
CAP_SIGNALS = {int(signal.SIGXCPU), int(signal.SIGKILL)}
INFRA_SIGNALS = {int(signal.SIGHUP), int(signal.SIGINT),
                 int(signal.SIGQUIT), int(signal.SIGTERM)}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _store_exclusive(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def parse_time_output(stderr: str) -> dict[str, Any] | None:
    """Parse exactly one real/user/sys triplet from ``/usr/bin/time -p``."""
    values: dict[str, list[str]] = {"real": [], "user": [], "sys": []}
    for line in stderr.splitlines():
        for key in ("real", "user", "sys"):
            match = re.fullmatch(rf"\s*{key}\s+([0-9]+(?:\.[0-9]+)?)\s*", line)
            if match:
                values[key].append(match.group(1))
    if any(len(values[key]) != 1 for key in ("real", "user", "sys")):
        return None
    try:
        real = Decimal(values["real"][0])
        user = Decimal(values["user"][0])
        sys_s = Decimal(values["sys"][0])
    except Exception:
        return None
    if any(v < 0 or not v.is_finite() for v in (real, user, sys_s)):
        return None
    cpu = user + sys_s
    return {
        "real_s": float(real), "user_s": float(user), "sys_s": float(sys_s),
        "cpu_s": float(cpu), "cpu_s_decimal": str(cpu),
    }


def _signal_from_returncode(rc: int) -> int | None:
    if rc < 0:
        return -rc
    if rc > 128:
        return rc - 128
    return None


def classify_process_result(returncode: int, stderr: str,
                            measurement: dict[str, Any] | None,
                            output_exists: bool) -> dict[str, Any]:
    sig = _signal_from_returncode(returncode)
    lower = stderr.lower()
    cap_text = ("cputime limit exceeded" in lower or "cpu time limit exceeded" in lower
                or "command terminated abnormally" in lower and sig in CAP_SIGNALS)
    cap_stop = bool(measurement is not None and (sig in CAP_SIGNALS or cap_text))
    infrastructure_death = bool(
        measurement is not None and returncode != 0 and not cap_stop
        and not output_exists and sig in INFRA_SIGNALS)
    return {
        "signal": sig, "cap_stop": cap_stop,
        "infrastructure_death": infrastructure_death,
    }


def run_limited_process(cmd: Sequence[str], *, limit_s: int, cwd: Path,
                        env: dict[str, str] | None = None) -> dict[str, Any]:
    """Run ``cmd`` in a subshell with ``ulimit -t limit_s`` and parse its CPU time."""
    if type(limit_s) is not int or limit_s <= 0:
        raise ValueError("limit_s must be a positive integer")
    command = shlex.join([str(part) for part in cmd])
    script = f"( ulimit -t {limit_s}; {TIME_BIN} -p {command} )"
    completed = subprocess.run(
        [SHELL, "-c", script], cwd=str(cwd), env=env,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    measurement = parse_time_output(completed.stderr)
    return {
        "command": script,
        "returncode": int(completed.returncode),
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "measurement": measurement,
    }


def _ceil_decimal(value: Decimal) -> int:
    return int(value.to_integral_value(rounding=ROUND_CEILING))


def _floor_decimal(value: Decimal) -> int:
    return int(value.to_integral_value(rounding=ROUND_FLOOR))


def _base_receipt(*, root: Path, work_dir: Path, python: str, module: str,
                  limit_s: int, min_remainder_s: int) -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "status": "STOP",
        "reason": None,
        "root": str(root),
        "work_dir": str(work_dir),
        "python": python,
        "module": module,
        "limit_s": limit_s,
        "min_remainder_s": min_remainder_s,
        "cpu_s_definition": "user_s + sys_s from /usr/bin/time -p",
        "steps": [],
        "cumulative_cpu_s": 0.0,
        "retry_used": False,
        "attempt_count": 0,
        "fresh_storage_dirs": [],
        "started_utc": utc_now(),
        "finished_utc": None,
        "output_path": None,
        "output_sha256": None,
    }


def run_launcher(root: Path, work_dir: Path, *, python: str = "python",
                 module: str = "r1.c3.paperc_repro",
                 limit_s: int = DEFAULT_LIMIT_S,
                 min_remainder_s: int = MIN_REMAINDER_S,
                 env: dict[str, str] | None = None) -> dict[str, Any]:
    """Run input-check then run with the CPU-limit protocol and write a receipt."""
    root = Path(root)
    work_dir = Path(work_dir)
    if work_dir.exists():
        raise FileExistsError(f"fresh work directory already exists: {work_dir}")
    work_dir.mkdir(parents=False, exist_ok=False)
    logs_dir = work_dir / "logs"
    logs_dir.mkdir(exist_ok=False)
    child_env = dict(os.environ if env is None else env)
    child_env.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    receipt = _base_receipt(root=root, work_dir=work_dir, python=python,
                            module=module, limit_s=limit_s,
                            min_remainder_s=min_remainder_s)
    cumulative = Decimal(0)

    def run_step(step: str, attempt: int, ulimit_t_s: int, args: Sequence[str], *,
                 fresh_storage_dir: Path | None, output_path: Path | None) -> dict[str, Any]:
        nonlocal cumulative
        cmd = [python, "-B", "-m", module, *args]
        command = shlex.join(cmd)
        script = f"( ulimit -t {ulimit_t_s}; {TIME_BIN} -p {command} )"
        completed = subprocess.run(
            [SHELL, "-c", script], cwd=str(root), env=child_env,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        stdout_bytes = completed.stdout.encode()
        stderr_bytes = completed.stderr.encode()
        stdout_path = logs_dir / f"{step}-{attempt}.stdout.log"
        stderr_path = logs_dir / f"{step}-{attempt}.stderr.log"
        _store_exclusive(stdout_path, stdout_bytes)
        _store_exclusive(stderr_path, stderr_bytes)
        measurement = parse_time_output(completed.stderr)
        output_exists = bool(output_path is not None and output_path.exists())
        classification = classify_process_result(
            completed.returncode, completed.stderr, measurement, output_exists)
        cpu = (Decimal(measurement["cpu_s_decimal"])
               if measurement is not None else None)
        if cpu is not None:
            cumulative += cpu
        record = {
            "step": step, "attempt": attempt,
            "ulimit_t_s": ulimit_t_s,
            "command": script,
            "cwd": str(root),
            "fresh_storage_dir": str(fresh_storage_dir) if fresh_storage_dir else None,
            "output_path": str(output_path) if output_path else None,
            "output_exists": output_exists,
            "returncode": int(completed.returncode),
            "signal": classification["signal"],
            "cap_stop": classification["cap_stop"],
            "infrastructure_death": classification["infrastructure_death"],
            "real_s": measurement["real_s"] if measurement else None,
            "user_s": measurement["user_s"] if measurement else None,
            "sys_s": measurement["sys_s"] if measurement else None,
            "cpu_s": measurement["cpu_s"] if measurement else None,
            "cpu_s_decimal": measurement["cpu_s_decimal"] if measurement else None,
            "cumulative_cpu_s": float(cumulative),
            "stdout_log": str(stdout_path),
            "stdout_sha256": sha256_bytes(stdout_bytes),
            "stderr_log": str(stderr_path),
            "stderr_sha256": sha256_bytes(stderr_bytes),
        }
        receipt["steps"].append(record)
        return record

    def write_receipt() -> None:
        receipt["cumulative_cpu_s"] = float(cumulative)
        receipt["finished_utc"] = utc_now()
        raw = (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode()
        _store_exclusive(work_dir / "launcher_receipt.json", raw)

    input_record = run_step(
        "input-check", 0, limit_s, ["input-check", "--root", str(root)],
        fresh_storage_dir=None, output_path=None)
    if input_record["cap_stop"]:
        receipt["reason"] = "input_check_cpu_limit_killed"
        write_receipt()
        return receipt
    if input_record["cpu_s"] is None:
        receipt["reason"] = "input_check_measurement_missing_or_uncertain"
        write_receipt()
        return receipt
    if input_record["returncode"] != 0:
        receipt["reason"] = "input_check_failed_nonzero"
        write_receipt()
        return receipt
    u1 = Decimal(input_record["cpu_s_decimal"])
    step2_limit = limit_s - _ceil_decimal(u1)
    if step2_limit < min_remainder_s or (Decimal(limit_s) - u1) < Decimal(min_remainder_s):
        receipt["reason"] = "remainder_below_minimum_before_run"
        write_receipt()
        return receipt
    attempt = 1
    storage = work_dir / f"attempt-{attempt}"
    storage.mkdir(exist_ok=False)
    output_path = storage / "paperc_repro_outputs.json"
    receipt["fresh_storage_dirs"].append(str(storage))
    receipt["attempt_count"] = attempt
    run_record = run_step(
        "run", attempt, step2_limit,
        ["run", "--root", str(root), "--out", str(output_path)],
        fresh_storage_dir=storage, output_path=output_path)
    receipt["output_path"] = str(output_path)
    if output_path.exists():
        receipt["output_sha256"] = sha256_file(output_path)
    if run_record["cpu_s"] is None:
        receipt["reason"] = "run_measurement_missing_or_uncertain"
        write_receipt()
        return receipt
    if run_record["cap_stop"]:
        receipt["reason"] = "run_cpu_limit_killed"
        write_receipt()
        return receipt
    if run_record["returncode"] == 0:
        if run_record["output_exists"]:
            receipt["status"] = "OK"
            receipt["reason"] = None
        else:
            receipt["reason"] = "output_missing_after_exit_zero"
        write_receipt()
        return receipt
    if run_record["output_exists"]:
        receipt["reason"] = "nonzero_exit_after_output_written"
        write_receipt()
        return receipt
    if not run_record["infrastructure_death"]:
        receipt["reason"] = "run_failed_nonzero_without_infrastructure_signal"
        write_receipt()
        return receipt
    used_before_retry = cumulative
    retry_limit = _floor_decimal(Decimal(limit_s) - used_before_retry)
    if retry_limit < min_remainder_s or (Decimal(limit_s) - used_before_retry) < Decimal(min_remainder_s):
        receipt["reason"] = "retry_remainder_below_minimum"
        write_receipt()
        return receipt
    receipt["retry_used"] = True
    attempt = 2
    retry_storage = work_dir / f"attempt-{attempt}"
    retry_storage.mkdir(exist_ok=False)
    retry_output = retry_storage / "paperc_repro_outputs.json"
    receipt["fresh_storage_dirs"].append(str(retry_storage))
    receipt["attempt_count"] = attempt
    retry_record = run_step(
        "run", attempt, retry_limit,
        ["run", "--root", str(root), "--out", str(retry_output)],
        fresh_storage_dir=retry_storage, output_path=retry_output)
    receipt["output_path"] = str(retry_output)
    if retry_output.exists():
        receipt["output_sha256"] = sha256_file(retry_output)
    if retry_record["cpu_s"] is None:
        receipt["reason"] = "retry_measurement_missing_or_uncertain"
        write_receipt()
        return receipt
    if retry_record["cap_stop"]:
        receipt["reason"] = "retry_cpu_limit_killed"
        write_receipt()
        return receipt
    if retry_record["returncode"] != 0:
        receipt["reason"] = "retry_failed_nonzero"
        write_receipt()
        return receipt
    if not retry_record["output_exists"]:
        receipt["reason"] = "retry_output_missing_after_exit_zero"
        write_receipt()
        return receipt
    receipt["status"] = "OK"
    receipt["reason"] = None
    write_receipt()
    return receipt


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--python", default="python")
    parser.add_argument("--module", default="r1.c3.paperc_repro")
    parser.add_argument("--limit-s", type=int, default=DEFAULT_LIMIT_S)
    parser.add_argument("--min-remainder-s", type=int, default=MIN_REMAINDER_S)
    args = parser.parse_args(argv)
    try:
        receipt = run_launcher(
            args.root, args.work_dir, python=args.python, module=args.module,
            limit_s=args.limit_s, min_remainder_s=args.min_remainder_s)
    except FileExistsError as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({
        "status": receipt["status"], "reason": receipt["reason"],
        "output_path": receipt["output_path"],
        "output_sha256": receipt["output_sha256"],
        "retry_used": receipt["retry_used"],
        "cumulative_cpu_s": receipt["cumulative_cpu_s"],
        "receipt": str(args.work_dir / "launcher_receipt.json"),
    }, sort_keys=True))
    return 0 if receipt["status"] == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
