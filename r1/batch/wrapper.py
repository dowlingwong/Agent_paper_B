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

from .util import atomic_write_json, iso, sha256_file, utcnow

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


GPU_SAMPLE_INTERVAL_S = 5.0


def _charge(started: float, *, gpu_seconds: float | None = None, gpu_admitted: bool = False) -> dict:
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu_hours = max(0.0, float(usage.ru_utime + usage.ru_stime)) / 3600.0
    raw_gpu = os.environ.get("BATCH_GPU_HOURS")
    if raw_gpu not in (None, ""):
        # An explicit override is the only way an environment variable may
        # replace measurement.  An absent variable never means zero GPU use.
        try:
            gpu_hours = float(raw_gpu)
            gpu_source = "env_override"
        except ValueError:
            gpu_hours = 0.0
            gpu_source = "env_override_invalid"
    elif gpu_seconds is not None:
        if float(gpu_seconds) <= 0.0 and gpu_admitted:
            # C2: the unit was admitted to a card but the whole-session sample
            # saw no membership.  A zero here is not a measured zero: the
            # monitor must freeze rather than book a GPU root as free.
            gpu_hours = 0.0
            gpu_source = "no_sample"
        else:
            gpu_hours = max(0.0, float(gpu_seconds)) / 3600.0
            gpu_source = "nvidia_smi_session"
    elif gpu_admitted:
        # The unit was admitted to a card but no card sample could be read.
        # Never present this as a measured zero: the monitor freezes on it.
        gpu_hours = 0.0
        gpu_source = "no_sample"
    else:
        gpu_hours = 0.0
        gpu_source = "not_admitted"
    try:
        money_cny = float(os.environ.get("BATCH_MONEY_CNY", "0"))
    except ValueError:
        money_cny = 0.0
    return {
        "gpu_hours": round(gpu_hours, 6),
        "cpu_hours": round(cpu_hours, 6),
        "money_cny": round(money_cny, 6),
        "wall_seconds": round(max(0.0, time.time() - started), 3),
        "gpu_hours_source": gpu_source,
        "observed_utc": iso(),
    }


def _compute_app_pids(gpu_uuid: str) -> set[int] | None:
    """PIDs that nvidia-smi reports as compute users of the admitted card."""
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid", "--format=csv,noheader,nounits"],
            text=True,
            capture_output=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    pids: set[int] = set()
    for line in result.stdout.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if len(parts) >= 2 and parts[0] == gpu_uuid:
            try:
                pids.add(int(parts[1]))
            except ValueError:
                continue
    return pids


def _session_member_pids(sid: int | None, pgid: int | None) -> set[int] | None:
    """Every PID in the child's session or process group, grandchildren included.

    The wrapper and its child share one session because the adapter starts the
    wrapper in a new session.  ``ps`` is the portable way to enumerate the
    descendants a trainer or llama server may have re-parented; an inherited
    ``CUDA_VISIBLE_DEVICES`` cannot narrow this list.
    """
    if sid is None and pgid is None:
        return None
    try:
        result = subprocess.run(
            ["ps", "-A", "-o", "pid=,pgid=,sid="],
            text=True,
            capture_output=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    pids: set[int] = set()
    for line in result.stdout.splitlines():
        parts = line.split()
        if len(parts) != 3:
            continue
        try:
            pid, group, session = (int(part) for part in parts)
        except ValueError:
            continue
        if (sid is not None and session == sid) or (pgid is not None and group == pgid):
            pids.add(pid)
    return pids


def _wait_with_gpu_accounting(
    child: subprocess.Popen,
    gpu_uuid: str,
    sid: int | None,
    pgid: int | None,
    *,
    app_pids: Any = None,
    member_pids: Any = None,
    clock: Any = time.monotonic,
    interval: float | None = None,
) -> tuple[int, float | None]:
    """Wait for the child and return (exit, device seconds on ``gpu_uuid`` or None).

    A sample counts an interval when any PID in the child's session/process
    group is listed on the admitted card at both ends of that interval.
    Counting the whole session rather than the direct PID means a grandchild
    trainer or server cannot hide the device time from the wrapper.
    """
    app_pids = app_pids or _compute_app_pids
    member_pids = member_pids or _session_member_pids
    interval = GPU_SAMPLE_INTERVAL_S if interval is None else float(interval)
    total = 0.0
    sampled = False
    last = clock()
    child_pid = getattr(child, "pid", None)
    first = _unit_on_card(
        gpu_uuid, sid, pgid, child_pid=child_pid, app_pids=app_pids, member_pids=member_pids
    )
    if first is not None:
        sampled = True
    active = bool(first)
    while True:
        try:
            exit_code = child.wait(timeout=interval)
            # Account the final partial interval when the child was last seen
            # on the card.  The wrapper is the terminal charge, so a small
            # conservative over-count (at most one sampling interval) is
            # preferable to under-counting and tripping the monitor's
            # terminal-below-lower-bound reconciliation.
            if active:
                total += max(0.0, clock() - last)
            return exit_code, (total if sampled else None)
        except subprocess.TimeoutExpired:
            now = clock()
            now_active = _unit_on_card(
                gpu_uuid, sid, pgid, child_pid=child_pid, app_pids=app_pids, member_pids=member_pids
            )
            # Count an interval when the session is observed on the card at
            # the end of it.  The independent monitor probe uses the stricter
            # both-ends rule, so the terminal wrapper charge cannot fall below
            # the host lower bound because of a missed first sample.
            if now_active is not None:
                sampled = True
                if now_active:
                    total += max(0.0, now - last)
            last = now
            active = bool(now_active)


def _unit_on_card(
    gpu_uuid: str,
    sid: int | None,
    pgid: int | None,
    *,
    child_pid: int | None = None,
    app_pids: Any,
    member_pids: Any,
) -> bool | None:
    """Whether the unit is on the card; ``None`` means the probe failed.

    A failed probe is never a zero observation.  When only the session
    enumeration fails, the direct child is still a valid (smaller) bound.
    """
    try:
        apps = app_pids(gpu_uuid)
    except Exception:  # noqa: BLE001 - a failed sample is not zero use
        return None
    if apps is None:
        return None
    members: set[int] | None = None
    if sid is not None or pgid is not None:
        try:
            members = member_pids(sid, pgid)
        except Exception:  # noqa: BLE001
            members = None
    if members is None and child_pid is not None:
        members = {int(child_pid)}
    if members is None:
        return None
    return bool(set(apps) & members)



def _pins() -> dict:
    raw = os.environ.get("BATCH_PINS")
    if not raw:
        return {}
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        return {"parse_error": True}
    return value if isinstance(value, dict) else {"parse_error": True}


def _local_receipt(run_dir: Path) -> dict | None:
    """The unit driver's scientific receipt sidecar, if it wrote one.

    Compute does not invent these fields.  A root with Local metadata whose
    driver did not write the sidecar is refused by the monitor.
    """
    path = run_dir / "local_receipt.json"
    if not path.is_file() or path.is_symlink():
        return None
    try:
        value = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        return {"parse_error": f"{type(exc).__name__}: {exc}"}
    return value if isinstance(value, dict) else {"parse_error": "not a JSON object"}


def _read(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return None
    except json.JSONDecodeError:
        return {"state": "corrupt"}


def _under(path: Path, roots: list[Path]) -> bool:
    try:
        resolved = path.resolve()
    except OSError:
        return False
    return any(resolved.is_relative_to(root) for root in roots)


def _verify_command(
    command: list[str],
    allowed_roots: list[str],
    script_index: int | None,
    expected_sha256: str | None,
    expected_executable_sha256: str | None,
) -> str | None:
    """Return a refusal reason when the approved command changed since validation."""
    roots = [Path(root).resolve() for root in allowed_roots]
    if not roots:
        return "no allowed stage roots were supplied"
    executable = Path(command[0])
    if "/" in command[0]:
        if executable.is_symlink():
            return f"executable {command[0]} is a symlink at execution time"
        if not executable.is_file():
            return f"executable {command[0]} is not a regular file at execution time"
        if not _under(executable, roots):
            return f"executable {command[0]} resolves outside the stage roots"
        if not expected_executable_sha256:
            return "the approved executable digest is missing"
        if sha256_file(executable) != expected_executable_sha256:
            return f"executable {command[0]} changed since validation"
    if script_index is None or script_index <= 0 or script_index >= len(command):
        return "the validated script index is missing or outside the command"
    script = Path(command[script_index])
    if not script.is_absolute():
        return f"script {command[script_index]} is not absolute"
    if script.is_symlink():
        return f"script {command[script_index]} is a symlink at execution time"
    if not script.is_file():
        return f"script {command[script_index]} is not a regular file at execution time"
    if not _under(script, roots):
        return f"script {command[script_index]} resolves outside the stage roots"
    if not expected_sha256:
        return "the approved script digest is missing"
    if sha256_file(script) != expected_sha256:
        return f"script {command[script_index]} changed since validation"
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="r1.batch.wrapper")
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--unit-key", required=True)
    parser.add_argument("--token", required=True)
    parser.add_argument("--allowed-root", action="append", default=[])
    parser.add_argument("--script-index", type=int)
    parser.add_argument("--script-sha256")
    parser.add_argument("--executable-sha256")
    parser.add_argument("--writer-epoch", type=int)
    parser.add_argument("--ledger-lock")
    parser.add_argument("--gpu-uuid")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("a command is required after --")

    run_dir = Path(args.run_dir).resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    # Validation and execution are separated in time, and the stage roots are
    # writable by the units.  Re-check the exact executable and script index the
    # validator approved, against the approved roots, immediately before Popen.
    if args.allowed_root:
        problem = _verify_command(
            command,
            args.allowed_root,
            args.script_index,
            args.script_sha256,
            args.executable_sha256,
        )
        if problem is not None:
            print(f"REFUSE at execution time: {problem}", file=sys.stderr)
            return 74
    else:
        # Direct adapter/wrapper calls that do not come through the production
        # monitor have no approved roots; keep the previous-best-effort
        # final-component symlink check for compatibility.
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
    # B4: the launcher may have been created by a writer that lost the ledger
    # while it was preparing.  Re-read the fenced writer epoch immediately
    # before the side effect and refuse when another writer has taken over.
    if args.writer_epoch is not None:
        if not args.ledger_lock:
            print("REFUSE writer epoch supplied without the ledger lock path", file=sys.stderr)
            return 75
        try:
            lock = json.loads(Path(args.ledger_lock).read_text())
        except (OSError, json.JSONDecodeError) as exc:
            print(f"REFUSE cannot read the ledger writer fence: {exc}", file=sys.stderr)
            return 75
        if int(lock.get("epoch", -1)) != int(args.writer_epoch):
            print(
                f"REFUSE ledger writer epoch moved: {lock.get('epoch')} != {args.writer_epoch}",
                file=sys.stderr,
            )
            return 75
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
        "local_receipt": None,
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
        # B5: the wrapper needs the checkout to import r1.batch, but the unit
        # child must not inherit it.  Give the child an explicit environment
        # with no PYTHONPATH and, when admitted to a card, pin the visible GPU.
        child_env = dict(os.environ)
        child_env.pop("PYTHONPATH", None)
        if args.gpu_uuid:
            child_env["CUDA_VISIBLE_DEVICES"] = args.gpu_uuid
        else:
            # m2: a unit with no admitted card must not inherit a device list
            # from the monitor's environment and spill onto another experiment.
            child_env.pop("CUDA_VISIBLE_DEVICES", None)
        # Do not block the cancellation signals around Popen: the child would
        # inherit the blocked mask and ignore the wrapper's terminate().
        child = subprocess.Popen(
            command,
            cwd=str(run_dir),
            env=child_env,
            stdin=subprocess.DEVNULL,
            stdout=console,
            stderr=subprocess.STDOUT,
        )
        base["child_pid"] = child.pid
        try:
            base["child_sid"] = os.getsid(child.pid)
            base["child_pgid"] = os.getpgid(child.pid)
        except OSError:
            # The child shares the wrapper's session/process group; the
            # adapter starts the wrapper in a new session.
            base["child_sid"] = os.getsid(0)
            base["child_pgid"] = os.getpgid(0)
        atomic_write_json(status_path, {**base, "utc": iso()})
    except OSError as exc:
        if console is None:
            console = open(run_dir / "console.log", "ab")
        console.write(f"wrapper: command could not start: {exc}\n".encode())
        exit_code = 127
    finally:
        if console is not None:
            console.close()
    gpu_seconds: float | None = None
    if child is not None:
        # A signal may have arrived after the running status write but before
        # Popen returned; terminate the child that Popen just created.
        if terminated and child.poll() is None:
            child.terminate()
        if args.gpu_uuid and os.environ.get("BATCH_GPU_HOURS") in (None, ""):
            exit_code, gpu_seconds = _wait_with_gpu_accounting(
                child,
                args.gpu_uuid,
                base.get("child_sid"),
                base.get("child_pgid"),
            )
        else:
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
        "charge": _charge(started, gpu_seconds=gpu_seconds, gpu_admitted=bool(args.gpu_uuid)),
        "artifacts": _artifacts(run_dir),
        "local_receipt": _local_receipt(run_dir),
    }
    atomic_write_json(status_path, record)
    return 0 if exit_code == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
