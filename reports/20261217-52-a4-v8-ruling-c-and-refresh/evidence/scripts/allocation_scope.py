#!/usr/bin/env python3
"""§4A kernel allocation cutoff (compute/20261217-48, tier 2, no launch).

Usage: allocation_scope.py [--mode pair-hours|audit] ROOT SCRIPT [ARGS...]

In audit mode the RuntimeMaxSec is limits.audit_cpu_hours*3600 minus the audit CPU
seconds already used as recorded under --prior-audit-dir (audit_records.json
used_child_cpu_seconds and audit_fits_state.json charged_cpu_seconds, the larger
when both exist).  No margin is subtracted: the audit runs every fit on one CPU,
so its child CPU seconds cannot exceed the wall time of the scope.

Compute the seconds left from the same pair-hours limits that start_services.sh
uses: (pair_hours_first + pair_hours_retry - a4_job._used_pair_hours()) * 3600
minus 0.4 of the watchdog margin (240 s of the default 600 s).  Refuse with a
STOP before starting anything when no positive time remains or systemd-run is
missing.  Otherwise write a record of the unit name, seconds and start time
under lease-records/ (a filename that the pair-hours scan ignores), set
A4_SCOPE_UNIT to the actual scope unit, and exec systemd-run --user --scope with
RuntimeMaxSec and SIGKILL so the kernel's cgroup ends the whole allocation even
if the watchdog and backstop are lost or process metadata is unreadable.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

DEFAULT_MARGIN_SECONDS = 600.0
CUT_FRACTION = 0.4
SCHEMA = "paperb_a4_allocation_scope/v1"
TASK = "compute/20261217-48"
CGROUP_ROOT = Path("/sys/fs/cgroup")


def utc(epoch: float | None = None) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if epoch is None else epoch))


def write_json_atomic(path: Path, obj) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    tmp = path.with_name(path.name + ".tmp." + str(os.getpid()))
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)
    dfd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


def script_unit_part(script: Path) -> str:
    stem = script.stem or script.name or "script"
    cleaned = re.sub(r"[^A-Za-z0-9_.-]", "_", stem).strip(".")
    if not cleaned:
        cleaned = "script"
    return cleaned[:48]


def resolve_script(root: Path, raw: str) -> Path:
    path = Path(raw)
    if not path.is_absolute():
        candidate = (Path.cwd() / path)
        if candidate.exists():
            path = candidate
        else:
            path = root / path
    return path.resolve()


def _systemd_scope_state(unit: str) -> str:
    """Return the exact is-active answer; a failed query is an error."""
    try:
        proc = subprocess.run(["systemctl", "--user", "is-active", unit],
                              capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError(f"systemd could not answer for {unit}: {type(exc).__name__}") from None
    answer = (proc.stdout or "").strip()
    if not answer:
        raise ValueError(f"systemd answer for {unit} is empty (rc={proc.returncode})")
    return answer


def _unit_cgroup_path(unit: str) -> Path | None:
    """Return the unit cgroup directory, or None when systemd reports no cgroup."""
    try:
        proc = subprocess.run(["systemctl", "--user", "show", "-p", "ControlGroup",
                               "--value", unit],
                              capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError(
            f"systemd could not report the cgroup of {unit}: {type(exc).__name__}") from None
    if proc.returncode != 0:
        raise ValueError(
            f"systemd show failed for cgroup of {unit}: rc={proc.returncode}")
    raw = (proc.stdout or "").strip()
    if not raw:
        return None
    return CGROUP_ROOT / raw.lstrip("/")


def _earlier_scope_refusal(unit: str) -> str | None:
    """Return a refusal reason if an earlier run_audit scope may still have a process.

    A failed unit (for example after RuntimeMaxSec) is admitted only when its cgroup
    no longer exists or its cgroup.procs is empty; any uncertainty refuses.
    """
    state = _systemd_scope_state(unit)
    if state == "inactive":
        return None
    if state == "active":
        return f"earlier run_audit scope is still active: {unit}"
    if state == "failed":
        cg = _unit_cgroup_path(unit)
        if cg is None:
            return None
        try:
            exists = cg.exists()
        except OSError as exc:
            raise ValueError(
                f"failed run_audit scope cgroup unreadable: {unit}: {type(exc).__name__}") from None
        if not exists:
            return None
        procs = cg / "cgroup.procs"
        try:
            raw = procs.read_bytes()
        except OSError as exc:
            raise ValueError(
                f"failed run_audit scope cgroup.procs unreadable: {unit}: "
                f"{type(exc).__name__}") from None
        if raw.strip():
            return f"earlier run_audit scope is still active: {unit} (failed unit cgroup has processes)"
        return None
    raise ValueError(
        f"systemd answer for {unit} is neither active, failed nor inactive: {state!r}")


def check_earlier_audit_scopes(root: Path) -> None:
    """Refuse an audit repeat while any earlier run_audit scope in this root may live."""
    records_dir = root / "lease-records"
    if not records_dir.is_dir():
        return
    for path in sorted(records_dir.glob("allocation-scope-*.json")):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ValueError(f"scope record unreadable: {path.name}: {type(exc).__name__}") from None
        if not isinstance(doc, dict):
            raise ValueError(f"scope record is not an object: {path.name}")
        script_name = Path(str(doc.get("script") or "")).name
        if doc.get("mode") != "audit" and script_name != "run_audit.sh":
            continue
        unit = doc.get("unit")
        if not isinstance(unit, str) or not unit.strip():
            raise ValueError(f"run_audit scope record lacks a unit: {path.name}")
        reason = _earlier_scope_refusal(unit.strip())
        if reason is not None:
            raise ValueError(reason)


def audit_allowance(root: Path, pins: dict, args: list[str]) -> tuple[float, float, float, str | None]:
    """Return (audit_cpu_hours_limit, used_seconds, remaining_seconds, prior_dir)."""
    limits = pins.get("limits") if isinstance(pins, dict) else None
    try:
        audit_hours = float(limits["audit_cpu_hours"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("pins limits lack audit_cpu_hours") from None
    if not math.isfinite(audit_hours) or audit_hours <= 0:
        raise ValueError("pins limits.audit_cpu_hours is not positive and finite")
    prior_raw = None
    i = 0
    while i < len(args):
        arg = str(args[i])
        if arg == "--prior-audit-dir":
            if i + 1 >= len(args):
                raise ValueError("--prior-audit-dir lacks a directory")
            prior_raw = str(args[i + 1])
            i += 2
            continue
        if arg.startswith("--prior-audit-dir="):
            prior_raw = arg.split("=", 1)[1]
        i += 1
    used = 0.0
    prior_dir = None
    if prior_raw is not None:
        prior = Path(prior_raw).resolve()
        if prior != root and root not in prior.parents:
            raise ValueError(f"prior audit dir outside root: {prior}")
        prior_dir = str(prior)
        rec = prior / "audit_records.json"
        if not rec.is_file() and (prior / "out" / "audit_records.json").is_file():
            rec = prior / "out" / "audit_records.json"
        state = prior / "audit_fits_state.json"
        if not state.is_file() and (prior / "out" / "audit_fits_state.json").is_file():
            state = prior / "out" / "audit_fits_state.json"
        rec_used = None
        state_used = None
        if rec.is_file():
            try:
                doc = json.loads(rec.read_text(encoding="utf-8"))
                value = float(doc["audit_cpu"]["used_child_cpu_seconds"])
            except (OSError, ValueError, KeyError, TypeError):
                raise ValueError(f"prior audit records invalid: {rec}") from None
            if not math.isfinite(value) or value < 0:
                raise ValueError("prior audit used_child_cpu_seconds is invalid")
            rec_used = value
        if state.is_file():
            try:
                doc = json.loads(state.read_text(encoding="utf-8"))
                value = float(doc["charged_cpu_seconds"])
            except (OSError, ValueError, KeyError, TypeError):
                raise ValueError(f"prior audit_fits_state invalid: {state}") from None
            if not math.isfinite(value) or value < 0:
                raise ValueError("prior audit charged_cpu_seconds is invalid")
            state_used = value
        if rec_used is None and state_used is None:
            raise ValueError(
                f"prior audit_records.json and audit_fits_state.json missing under {prior}")
        used = max(x for x in (rec_used, state_used) if x is not None)
        check_earlier_audit_scopes(root)
    remaining = audit_hours * 3600.0 - used
    if not math.isfinite(remaining) or remaining <= 0:
        raise ValueError(
            f"no audit CPU allowance left (limit_hours={audit_hours} used_seconds={used} "
            f"remaining={remaining})")
    return audit_hours, used, remaining, prior_dir


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    mode = "pair-hours"
    if argv and argv[0] == "--mode":
        if len(argv) < 2 or argv[1] not in ("pair-hours", "audit"):
            print("STOP: usage: allocation_scope.py [--mode pair-hours|audit] ROOT SCRIPT [ARGS...]", file=sys.stderr)
            return 64
        mode = argv[1]
        argv = argv[2:]
    elif argv and argv[0].startswith("--mode="):
        mode = argv[0].split("=", 1)[1]
        if mode not in ("pair-hours", "audit"):
            print("STOP: mode must be pair-hours or audit", file=sys.stderr)
            return 64
        argv = argv[1:]
    if len(argv) < 2:
        print("STOP: usage: allocation_scope.py [--mode pair-hours|audit] ROOT SCRIPT [ARGS...]", file=sys.stderr)
        return 64
    root = Path(argv[0]).resolve()
    raw_script = argv[1]
    args = argv[2:]
    script = resolve_script(root, raw_script)
    if not root.is_dir():
        print(f"STOP: allocation root missing: {root}", file=sys.stderr)
        return 2
    if not script.is_file() or not os.access(str(script), os.X_OK):
        print(f"STOP: allocation script missing or not executable: {script}", file=sys.stderr)
        return 2
    pins_path = root / "pins-full.json"
    try:
        pins = json.loads(pins_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"STOP: allocation pins unreadable: {pins_path}: {type(exc).__name__}", file=sys.stderr)
        return 2
    if mode == "audit":
        try:
            audit_hours, audit_used, remaining_seconds, prior_dir = audit_allowance(root, pins, args)
        except ValueError as exc:
            print(f"STOP: audit allocation scope refused: {exc}", file=sys.stderr)
            return 2
        allowed = audit_hours
        margin = 0.0
        cut = 0.0
        used_before = audit_used
    else:
        if "A4_WATCHDOG_MARGIN_SECONDS" in os.environ \
                and (not isinstance(pins, dict) or pins.get("a4_test_margin_override") is not True):
            print("STOP: A4_WATCHDOG_MARGIN_SECONDS is set on pins without the staging test marker "
                  "a4_test_margin_override=true", file=sys.stderr)
            return 2
        limits = pins.get("limits") if isinstance(pins, dict) else None
        try:
            allowed = float(limits["pair_hours_first"]) + float(limits["pair_hours_retry"])
        except (KeyError, TypeError, ValueError):
            print("STOP: pins limits lack pair_hours_first/pair_hours_retry", file=sys.stderr)
            return 2
        if not math.isfinite(allowed) or allowed <= 0:
            print("STOP: allowed pair-hours is not positive and finite", file=sys.stderr)
            return 2
        try:
            margin = float(os.environ.get("A4_WATCHDOG_MARGIN_SECONDS", str(DEFAULT_MARGIN_SECONDS)))
        except ValueError as exc:
            print(f"STOP: watchdog margin variable invalid: {exc}", file=sys.stderr)
            return 2
        if not math.isfinite(margin) or margin < 0:
            print("STOP: watchdog margin is invalid", file=sys.stderr)
            return 2
        cut = CUT_FRACTION * margin
        try:
            sys.path.insert(0, str(root))
            import a4_job as AJ  # noqa: WPS433 - root-local helper
            used_before = float(AJ._used_pair_hours())
        except SystemExit:
            raise
        except Exception as exc:
            print(f"STOP: pair-hours scan refused: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 2
        if not math.isfinite(used_before) or used_before < 0:
            print("STOP: pair-hours used is invalid", file=sys.stderr)
            return 2
        remaining_seconds = (allowed - used_before) * 3600.0 - cut
        if not math.isfinite(remaining_seconds) or remaining_seconds <= 0:
            print(
                "STOP: allocation scope refused: no time left above the cutoff "
                f"(allowed={allowed} used={used_before} cut={cut} remaining={remaining_seconds})",
                file=sys.stderr,
            )
            return 2
    systemd_run = shutil.which("systemd-run")
    if not systemd_run:
        print("STOP: systemd-run missing", file=sys.stderr)
        return 2
    started_epoch = time.time()
    started_utc = utc(started_epoch)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(started_epoch))
    unit_base = f"pbc-a4-{script_unit_part(script)}-{stamp}-{os.getpid()}"
    unit_name = unit_base + ".scope"
    seconds_text = f"{remaining_seconds:.6f}".rstrip("0").rstrip(".")
    if not seconds_text or float(seconds_text) <= 0:
        print("STOP: allocation scope refused: rounded RuntimeMaxSec is not positive", file=sys.stderr)
        return 2
    record = {
        "schema": SCHEMA,
        "task": TASK,
        "host": socket.gethostname(),
        "root": str(root),
        "script": str(script),
        "args": [str(a) for a in args],
        "unit": unit_name,
        "unit_requested": unit_base,
        "seconds": float(seconds_text),
        "runtime_max_sec": seconds_text,
        "started_utc": started_utc,
        "started_epoch": started_epoch,
        "allowed_pair_hours": allowed,
        "used_before_hours": used_before,
        "margin_seconds": margin,
        "cut_seconds": cut,
        "pid": os.getpid(),
        "systemd_run": systemd_run,
    }
    if mode == "audit":
        record.update({
            "mode": "audit",
            "audit_cpu_hours_limit": audit_hours,
            "used_audit_cpu_seconds": audit_used,
            "allowed_audit_seconds": audit_hours * 3600.0,
            "prior_audit_dir": prior_dir,
        })
    record_path = root / "lease-records" / f"allocation-scope-{unit_name}.json"
    try:
        write_json_atomic(record_path, record)
    except OSError as exc:
        print(f"STOP: allocation scope record write failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    env = os.environ.copy()
    env["A4_SCOPE_UNIT"] = unit_name
    cmd = [
        systemd_run,
        "--user",
        "--scope",
        "--collect",
        "--quiet",
        f"--unit={unit_base}",
        "-p", f"RuntimeMaxSec={seconds_text}",
        "-p", "KillSignal=SIGKILL",
        "-p", "TimeoutStopSec=5",
        "--",
        str(script),
        *[str(a) for a in args],
    ]
    try:
        os.execvpe(systemd_run, cmd, env)
    except OSError as exc:
        print(f"STOP: systemd-run exec failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
