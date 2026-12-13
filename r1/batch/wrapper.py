"""One non-evidence unit runner used by the host adapters.

The wrapper owns the unit's ``status.json``.  It refuses to start when a
terminal status already exists, writes ``pending`` before the child starts,
runs the child in the unit directory, and writes ``done``/``failed``
atomically with the exit code, timings, charge estimate, pins and artefact
hashes.  It never reads or writes outside its run directory.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from .util import atomic_write_json, iso, utcnow

SCHEMA = "r1.batch.status/v1"
_KEEP = {"status.json", "launched.json", "launcher.log", "claim"}


def _artifacts(run_dir: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for path in sorted(run_dir.rglob("*")):
        if not path.is_file() or path.name in _KEEP:
            continue
        rel = str(path.relative_to(run_dir))
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        out[rel] = h.hexdigest()
    return out


def _charge(started: float) -> dict:
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu_hours = max(0.0, float(usage.ru_utime + usage.ru_stime)) / 3600.0
    try:
        gpu_hours = float(os.environ.get("BATCH_GPU_HOURS", "0"))
    except ValueError:
        gpu_hours = 0.0
    try:
        money_cny = float(os.environ.get("BATCH_MONEY_CNY", "0"))
    except ValueError:
        money_cny = 0.0
    return {
        "gpu_hours": round(gpu_hours, 6),
        "cpu_hours": round(cpu_hours, 6),
        "money_cny": round(money_cny, 6),
        "wall_seconds": round(max(0.0, time.time() - started), 3),
    }


def _pins() -> dict:
    raw = os.environ.get("BATCH_PINS")
    if not raw:
        return {}
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        return {"parse_error": True}
    return value if isinstance(value, dict) else {"parse_error": True}


def _read(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return None
    except json.JSONDecodeError:
        return {"state": "corrupt"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="r1.batch.wrapper")
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--unit-key", required=True)
    parser.add_argument("--token", required=True)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("a command is required after --")

    run_dir = Path(args.run_dir).resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    # Validation and execution are separated in time, and the stage root is
    # writable by the units.  Re-check the script target immediately before
    # the status write/Popen so a file planted after validation cannot turn
    # into a symlink to a foreign script.
    script_arg = next((arg for arg in command[1:] if os.path.isabs(arg)), None)
    if script_arg is not None:
        script = Path(script_arg)
        if not script.is_file() or script.is_symlink():
            print(f"REFUSE script is missing or a symlink at execution time: {script}", file=sys.stderr)
            return 74
        stage_root = run_dir.parent.resolve()
        if script.is_relative_to(stage_root) and not script.resolve().is_relative_to(stage_root):
            print(f"REFUSE script resolves outside the stage run root: {script}", file=sys.stderr)
            return 74
    status_path = run_dir / "status.json"
    existing = _read(status_path)
    if existing is not None and existing.get("state") in ("pending", "running", "done", "failed"):
        print(f"REFUSE duplicate start: status already {existing.get('state')}", file=sys.stderr)
        return 73
    started = time.time()
    base = {
        "schema": SCHEMA,
        "remote_name": args.name,
        "unit_key": args.unit_key,
        "token": args.token,
        "command": command,
        "pid": os.getpid(),
        "utc": iso(),
        "started_utc": iso(),
        "state": "pending",
        "exit": None,
        "charge": {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0},
        "pins": _pins(),
    }
    child: subprocess.Popen | None = None
    terminated = False

    def _stop(signum: int, _frame: Any) -> None:
        nonlocal terminated
        terminated = True
        # A signal may arrive after the running status is written but before
        # Popen returns; main() re-checks ``terminated`` right after Popen.
        if child is not None and child.poll() is None:
            child.terminate()

    # Install the handlers before the first status write: a cancellation that
    # arrives while the wrapper is still setting up must set ``terminated`` and
    # leave a terminal status, not kill the process with the default action.
    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)

    atomic_write_json(status_path, base)
    base["state"] = "running"
    base["utc"] = iso()
    console = None
    try:
        atomic_write_json(status_path, base)
        console = open(run_dir / "console.log", "ab")
        # Do not block the cancellation signals around Popen: the child would
        # inherit the blocked mask and ignore the wrapper's terminate().
        child = subprocess.Popen(command, cwd=str(run_dir), stdin=subprocess.DEVNULL, stdout=console, stderr=subprocess.STDOUT)
        base["child_pid"] = child.pid
        atomic_write_json(status_path, {**base, "utc": iso()})
    except OSError as exc:
        if console is None:
            console = open(run_dir / "console.log", "ab")
        console.write(f"wrapper: command could not start: {exc}\n".encode())
        exit_code = 127
    finally:
        if console is not None:
            console.close()
    if child is not None:
        # A signal may have arrived after the running status write but before
        # Popen returned; terminate the child that Popen just created.
        if terminated and child.poll() is None:
            child.terminate()
        exit_code = child.wait()
    elif "exit_code" not in locals():
        exit_code = 127
    ended = iso()
    record = {
        **base,
        "utc": ended,
        "ended_utc": ended,
        "state": "done" if exit_code == 0 and not terminated else "failed",
        "exit": exit_code,
        "detail": "terminated by signal" if terminated else None,
        "infrastructure_reason": "infrastructure_node" if terminated else None,
        "charge": _charge(started),
        "artifacts": _artifacts(run_dir),
    }
    atomic_write_json(status_path, record)
    return 0 if exit_code == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
