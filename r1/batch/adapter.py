"""Host adapters for the batch monitor.

Three backends share one contract:

    submit(name, unit_key, command, run_dir) -> Submission
    status(name, run_dir) -> RemoteStatus
    cancel(name, run_dir, token) -> bool

``SyntheticAdapter`` persists a tiny state machine and is used by the fault
tests.  ``SubprocessAdapter`` starts a detached local wrapper and is the backend
for the non-evidence deepthought demonstration.  ``TmuxAdapter`` starts the same
wrapper in a named tmux session and is the backend for remote hosts; its command
construction and status parsing are unit-tested without SSH or a real session.

Every backend is idempotent by stable remote name: a second ``submit`` with a
name that already has a status file returns the existing submission and never
starts a duplicate process.
"""
from __future__ import annotations

import json
import os
import shlex
import signal
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Protocol

from .util import atomic_write_json, iso, read_json, sha256_file, utcnow

STATUS_SCHEMA = "r1.batch.status/v1"


class AdapterError(RuntimeError):
    pass


class LostAck(AdapterError):
    """Submission happened but the acknowledgement was lost (simulated or real)."""


class DuplicateError(AdapterError):
    pass


@dataclass(frozen=True)
class Submission:
    remote_name: str
    job_id: str | None
    run_dir: str
    utc: str


@dataclass(frozen=True)
class RemoteStatus:
    remote_name: str
    state: str  # absent|pending|running|done|failed
    exit: int | None = None
    job_id: str | None = None
    token: str | None = None
    unit_key: str | None = None
    started_utc: str | None = None
    ended_utc: str | None = None
    charge: dict | None = None
    artifacts: dict | None = None
    pins: dict | None = None
    detail: str | None = None
    infrastructure_reason: str | None = None
    local_receipt: dict | None = None
    pid: int | None = None
    child_pid: int | None = None
    child_sid: int | None = None
    child_pgid: int | None = None


class Adapter(Protocol):
    kind: str

    def submit(
        self,
        name: str,
        unit_key: str,
        command: list[str],
        run_dir: Path,
        token: str,
        *,
        allowed_roots: tuple[str, ...] = (),
        script_index: int | None = None,
        script_sha256: str | None = None,
        executable_sha256: str | None = None,
    ) -> Submission: ...
    def status(self, name: str, run_dir: Path) -> RemoteStatus: ...
    def cancel(self, name: str, run_dir: Path, token: str) -> bool: ...
    def disk_free(self, path: Path) -> int: ...


def _read_status(run_dir: Path) -> dict | None:
    return read_json(Path(run_dir) / "status.json", None)


def _pid_start(pid: int | None) -> str | None:
    """A process start marker that a PID reuse cannot forge.

    Linux exposes it in ``/proc/<pid>/stat`` (field 22).  On macOS the local
    adapter falls back to ``ps -o lstart=``.  ``None`` means the identity could
    not be proven, so cancellation must refuse to signal.
    """
    if not isinstance(pid, int) or pid <= 0:
        return None
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
        # The comm field may contain spaces and parentheses; split after the
        # final ')'.  starttime is field 22 overall, field 20 after comm/state.
        rest = stat.rsplit(")", 1)[1].split()
        return "proc:" + rest[19]
    except (OSError, IndexError):
        pass
    try:
        out = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    value = out.stdout.strip()
    if out.returncode != 0 or not value:
        return None
    return "ps:" + value


def _process_token_matches(pid: int, token: str) -> bool | None:
    """Whether the live process carries our ownership token.

    ``None`` means the operating system does not expose the command line to
    this user/API; the caller then falls back to the launch record and the
    process-group identity.
    """
    try:
        raw = Path(f"/proc/{pid}/cmdline").read_bytes()
    except OSError:
        raw = b""
    if raw:
        return token.encode() in raw
    try:
        out = subprocess.run(["ps", "-o", "args=", "-p", str(pid)], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return token in out.stdout


def _launch_record_path(run_dir: Path, name: str) -> Path:
    # Kept beside the attempt directory, not inside the unit-writable status
    # file, so a unit cannot rewrite the PID that cancellation trusts (B6).
    safe = "".join(c for c in name if c.isalnum() or c in "._-")
    return Path(run_dir).parent / ".adapter" / f"{safe}.json"


def _write_launch_record(run_dir: Path, name: str, *, token: str, pid: int, pgid: int | None, writer_epoch: int | None, gpu_uuid: str | None) -> None:
    atomic_write_json(
        _launch_record_path(run_dir, name),
        {
            "schema": "r1.batch.launch/v1",
            "remote_name": name,
            "token": token,
            "pid": pid,
            "pgid": pgid,
            "pid_start": _pid_start(pid),
            "writer_epoch": writer_epoch,
            "gpu_uuid": gpu_uuid,
            "utc": iso(),
        },
    )


def _pid_alive(pid: int | None) -> bool:
    if not isinstance(pid, int) or pid <= 0:
        return True
    # Reap our own dead child if it is a zombie: kill(pid, 0) still succeeds
    # for a zombie, which would hide a wrapper that died without a status.
    try:
        reaped, _status = os.waitpid(pid, os.WNOHANG)
        if reaped == pid:
            return False
    except ChildProcessError:
        pass
    except OSError:
        pass
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


class SyntheticAdapter:
    """Durable fake scheduler.  Tests drive transitions with ``advance``."""

    kind = "synthetic"

    def __init__(self, root: str | Path, *, lose_ack: bool = False, fail_submit: bool = False) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.lose_ack = lose_ack
        self.fail_submit = fail_submit
        self.submit_calls = 0
        self.starts = 0

    def _path(self, name: str) -> Path:
        safe = "".join(c for c in name if c.isalnum() or c in "._-")
        return self.root / f"{safe}.json"

    def submit(
        self,
        name: str,
        unit_key: str,
        command: list[str],
        run_dir: Path,
        token: str,
        *,
        allowed_roots: tuple[str, ...] = (),
        script_index: int | None = None,
        script_sha256: str | None = None,
        executable_sha256: str | None = None,
        writer_epoch: int | None = None,
        ledger_lock: str | None = None,
        gpu_uuid: str | None = None,
        fence_check: Callable[[], None] | None = None,
    ) -> Submission:
        # B4: the fence is checked at the last moment before the submit side
        # effect.  A writer that lost the ledger while preparing must not start
        # a second attempt.
        if fence_check is not None:
            fence_check()
        self.submit_calls += 1
        path = self._path(name)
        existing = read_json(path, None)
        if existing is not None:
            return Submission(name, existing.get("job_id"), str(run_dir), existing["utc"])
        if self.fail_submit:
            raise AdapterError("synthetic submit refused")
        job_id = f"syn-{self.starts + 1}"
        self.starts += 1
        record = {
            "schema": "r1.batch.synthetic/v1",
            "remote_name": name,
            "unit_key": unit_key,
            "job_id": job_id,
            "token": token,
            "writer_epoch": writer_epoch,
            "gpu_uuid": gpu_uuid,
            "command": list(command),
            "state": "running",
            "exit": None,
            "utc": iso(),
            "started_utc": iso(),
            "charge": {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0},
        }
        atomic_write_json(path, record)
        if self.lose_ack:
            raise LostAck(f"submitted {name} as {job_id}, acknowledgement lost")
        return Submission(name, job_id, str(run_dir), record["utc"])

    def advance(self, name: str, state: str, exit: int | None = None, *, charge: dict | None = None, infrastructure_reason: str | None = None, local_receipt: dict | None = None) -> dict:
        if state not in ("pending", "running", "done", "failed"):
            raise AdapterError(f"bad synthetic state {state!r}")
        path = self._path(name)
        record = read_json(path, None)
        if record is None:
            raise AdapterError(f"no synthetic job {name}")
        record["state"] = state
        record["exit"] = exit
        record["ended_utc"] = iso() if state in ("done", "failed") else None
        record["infrastructure_reason"] = infrastructure_reason
        if charge is not None:
            record["charge"] = charge
        if local_receipt is not None:
            record["local_receipt"] = local_receipt
        atomic_write_json(path, record)
        return record

    def status(self, name: str, run_dir: Path) -> RemoteStatus:
        record = read_json(self._path(name), None)
        if record is None:
            return RemoteStatus(name, "absent")
        return RemoteStatus(
            remote_name=name,
            state=record["state"],
            unit_key=record.get("unit_key"),
            exit=record.get("exit"),
            job_id=record.get("job_id"),
            token=record.get("token"),
            started_utc=record.get("started_utc"),
            ended_utc=record.get("ended_utc"),
            charge=record.get("charge"),
            infrastructure_reason=record.get("infrastructure_reason"),
            local_receipt=record.get("local_receipt"),
        )

    def cancel(self, name: str, run_dir: Path, token: str) -> bool:
        record = read_json(self._path(name), None)
        if record is None or record.get("token") != token:
            return False
        self.advance(name, "failed", exit=-15)
        return True

    def disk_free(self, path: Path) -> int:
        return shutil.disk_usage(path).free

    def scheduler_charge(self, name: str, run_dir: Path) -> dict | None:
        """Independent scheduler/accounting report; none exists for the fake backend."""
        return None


class SubprocessAdapter:
    """Start ``r1.batch.wrapper`` as a detached local process."""

    kind = "local"

    def __init__(self, *, python: str | None = None, lose_ack: bool = False) -> None:
        self.python = python or sys.executable
        self.lose_ack = lose_ack
        self.starts = 0

    def submit(
        self,
        name: str,
        unit_key: str,
        command: list[str],
        run_dir: Path,
        token: str,
        *,
        allowed_roots: tuple[str, ...] = (),
        script_index: int | None = None,
        script_sha256: str | None = None,
        executable_sha256: str | None = None,
        writer_epoch: int | None = None,
        ledger_lock: str | None = None,
        gpu_uuid: str | None = None,
        fence_check: Callable[[], None] | None = None,
    ) -> Submission:
        run_dir = Path(run_dir)
        if fence_check is not None:
            fence_check()
        if allowed_roots:
            if script_index is None or not script_sha256:
                raise AdapterError("approved roots require the validated script index and digest")
            if "/" in command[0] and not executable_sha256:
                raise AdapterError("approved roots require the validated executable digest")
        existing = _read_status(run_dir)
        if existing is not None and existing.get("state") in ("pending", "running", "done", "failed"):
            return Submission(name, existing.get("pid"), str(run_dir), existing.get("utc", iso()))
        run_dir.mkdir(parents=True, exist_ok=True)
        # Atomic ownership claim.  The status check above is a check-then-act;
        # two immediate submits with the same stable name could both pass it.
        # O_EXCL admits exactly one launcher; a loser either adopts the
        # winner's status or reports an ambiguous lost acknowledgement and is
        # reconciled by name, never launched again.
        claim = run_dir / "claim"
        try:
            fd = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            existing = _read_status(run_dir)
            if existing is not None and existing.get("state") in ("pending", "running", "done", "failed"):
                return Submission(name, existing.get("pid"), str(run_dir), existing.get("utc", iso()))
            raise LostAck(f"claim for {name} exists without a status; refusing a second launcher")
        else:
            with os.fdopen(fd, "w") as fh:
                fh.write(f"{name}\n{token}\n{iso()}\n")
        argv = [
            self.python,
            "-m",
            "r1.batch.wrapper",
            "--run-dir",
            str(run_dir),
            "--name",
            name,
            "--unit-key",
            unit_key,
            "--token",
            token,
            *[part for root in allowed_roots for part in ("--allowed-root", root)],
            *(["--script-index", str(script_index)] if script_index is not None else []),
            *(["--script-sha256", script_sha256] if script_sha256 else []),
            *(["--executable-sha256", executable_sha256] if executable_sha256 else []),
            *(["--writer-epoch", str(writer_epoch)] if writer_epoch is not None else []),
            *(["--ledger-lock", ledger_lock] if ledger_lock else []),
            *(["--gpu-uuid", gpu_uuid] if gpu_uuid else []),
            "--",
            *command,
        ]
        env = dict(os.environ)
        repo_root = str(Path(__file__).resolve().parents[2])
        # The wrapper runs with cwd=run_dir, so an inherited relative PYTHONPATH
        # (for example ".") no longer resolves the package.  Prepend the
        # checkout and keep any absolute entries the caller supplied.
        inherited = [p for p in env.get("PYTHONPATH", "").split(os.pathsep) if p]
        absolute = [p for p in inherited if os.path.isabs(p)]
        env["PYTHONPATH"] = os.pathsep.join([repo_root, *absolute])
        proc = subprocess.Popen(
            argv,
            cwd=str(run_dir),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=open(run_dir / "launcher.log", "ab"),
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        self.starts += 1
        atomic_write_json(
            run_dir / "launched.json",
            {"schema": "r1.batch.launch/v1", "remote_name": name, "unit_key": unit_key, "token": token, "pid": proc.pid, "utc": iso()},
        )
        # B6: the authoritative launch record lives outside the unit directory.
        _write_launch_record(
            run_dir,
            name,
            token=token,
            pid=proc.pid,
            pgid=proc.pid,
            writer_epoch=writer_epoch,
            gpu_uuid=gpu_uuid,
        )
        if self.lose_ack:
            raise LostAck(f"launched {name} as pid {proc.pid}, acknowledgement lost")
        return Submission(name, str(proc.pid), str(run_dir), iso())

    def status(self, name: str, run_dir: Path) -> RemoteStatus:
        run_dir = Path(run_dir)
        record = _read_status(run_dir)
        if record is None:
            # B3: absence must be positive.  A claim, launched.json or the
            # adapter's own launch record proves a launcher may have run even
            # when status.json has not appeared yet.  Only the complete
            # absence of all launch evidence is ``absent``; anything else is
            # ``unknown`` and the monitor freezes instead of re-dispatching.
            evidence = [
                run_dir / "claim",
                run_dir / "launched.json",
                _launch_record_path(run_dir, name),
            ]
            if any(path.exists() for path in evidence):
                launch = read_json(_launch_record_path(run_dir, name), None) or read_json(run_dir / "launched.json", None) or {}
                pid = launch.get("pid")
                alive = _pid_alive(pid)
                return RemoteStatus(
                    name,
                    "unknown",
                    job_id=str(pid) if pid else None,
                    detail=(
                        f"launch evidence exists without status.json (pid {pid}, "
                        f"{'alive' if alive else 'not proven gone'}); absence is not established"
                    ),
                )
            return RemoteStatus(name, "absent")
        status = _status_from_record(record, name)
        if status.state in ("pending", "running") and not _pid_alive(record.get("pid")):
            # The wrapper died without writing a terminal status (SIGKILL, a
            # host reset).  If its child is still alive this is an ambiguous
            # live unit: report unknown and let the monitor freeze/reconcile,
            # never a retryable failure.  If the child is gone too, the unit is
            # a genuine infrastructure failure.
            child_pid = record.get("child_pid")
            if isinstance(child_pid, int) and child_pid > 0:
                if _pid_alive(child_pid):
                    return RemoteStatus(
                        name,
                        "unknown",
                        exit=None,
                        job_id=status.job_id,
                        token=status.token,
                        unit_key=status.unit_key,
                        started_utc=status.started_utc,
                        ended_utc=status.ended_utc,
                        charge=status.charge,
                        artifacts=status.artifacts,
                        pins=status.pins,
                        detail="wrapper pid is gone but the child is still alive; ambiguous live unit",
                    )
                return RemoteStatus(
                    name,
                    "failed",
                    exit=None,
                    job_id=status.job_id,
                    token=status.token,
                    unit_key=status.unit_key,
                    started_utc=status.started_utc,
                    ended_utc=status.ended_utc,
                    charge=status.charge,
                    artifacts=status.artifacts,
                    pins=status.pins,
                    detail="wrapper pid and child are gone",
                    infrastructure_reason="infrastructure_node",
                )
            # The wrapper died in the window between Popen and writing
            # child_pid.  The child may well be alive, so this is ambiguous:
            # report unknown and let the monitor freeze read-only.  Reporting
            # a retryable infrastructure failure here could start a second job
            # while the first child is still computing.
            return RemoteStatus(
                name,
                "unknown",
                exit=None,
                job_id=status.job_id,
                token=status.token,
                unit_key=status.unit_key,
                started_utc=status.started_utc,
                ended_utc=status.ended_utc,
                charge=status.charge,
                artifacts=status.artifacts,
                pins=status.pins,
                detail="wrapper pid is gone before child_pid was recorded; ambiguous live unit",
            )
        return status

    def cancel(self, name: str, run_dir: Path, token: str) -> bool:
        # B6: never trust a PID taken from the unit-writable status.json.  Use
        # the adapter-written launch record and verify the process identity
        # (start marker) before signalling.
        record = read_json(_launch_record_path(Path(run_dir), name), None)
        if record is None or record.get("token") != token:
            return False
        pid = record.get("pid")
        if not isinstance(pid, int) or pid <= 0:
            return False
        started = record.get("pid_start")
        current_start = _pid_start(pid)
        if started and current_start and started != current_start:
            return False
        # Prefer the ownership token from the live command line.  When the OS
        # does not expose it (macOS without ps, a restricted sandbox), require
        # the launch record, a live PID and the expected session/process group.
        token_match = _process_token_matches(pid, token)
        if token_match is False:
            return False
        pgid = record.get("pgid")
        if not isinstance(pgid, int) or pgid != pid:
            return False
        try:
            if os.getpgid(pid) != pgid:
                return False
        except ProcessLookupError:
            return False
        except OSError:
            return False
        # The wrapper is a session leader (start_new_session=True), so the unit
        # wrapper and its child share this process group.  Signal the group; the
        # wrapper writes the terminal status.
        try:
            os.killpg(pid, signal.SIGTERM)
        except ProcessLookupError:
            return False
        except PermissionError:
            return False
        return True

    def disk_free(self, path: Path) -> int:
        return shutil.disk_usage(path).free

    def scheduler_charge(self, name: str, run_dir: Path) -> dict | None:
        """The local wrapper reports rusage, not an independent scheduler charge."""
        return None


class TmuxAdapter:
    """Start the wrapper in a named tmux session.

    ``runner`` executes one argv list and returns a CompletedProcess.  The local
    runner runs it directly; an SSH runner prefixes ``ssh <alias>``.  Status is
    read from the unit's ``status.json`` through the same runner.
    """

    kind = "tmux"

    def __init__(self, runner: Callable[[list[str]], subprocess.CompletedProcess], *, python: str = "python3", lose_ack: bool = False) -> None:
        self.runner = runner
        self.python = python
        self.lose_ack = lose_ack
        self.starts = 0

    def _session(self, name: str) -> str:
        return "".join(c for c in name if c.isalnum() or c in "._-")[:80]

    def submit(
        self,
        name: str,
        unit_key: str,
        command: list[str],
        run_dir: Path,
        token: str,
        *,
        allowed_roots: tuple[str, ...] = (),
        script_index: int | None = None,
        script_sha256: str | None = None,
        executable_sha256: str | None = None,
        writer_epoch: int | None = None,
        ledger_lock: str | None = None,
        gpu_uuid: str | None = None,
        fence_check: Callable[[], None] | None = None,
    ) -> Submission:
        run_dir = Path(run_dir)
        if fence_check is not None:
            fence_check()
        if allowed_roots:
            if script_index is None or not script_sha256:
                raise AdapterError("approved roots require the validated script index and digest")
            if "/" in command[0] and not executable_sha256:
                raise AdapterError("approved roots require the validated executable digest")
        existing = self.status(name, run_dir)
        if existing.state == "unreachable":
            # B3: never start (or adopt) when the transport failed; a submit
            # through a broken connection is an unknown, not a duplicate.
            raise AdapterError(f"cannot reach the host to prove {name} absent: {existing.detail}")
        if existing.state != "absent":
            return Submission(name, existing.job_id, str(run_dir), existing.started_utc or iso())
        script = " ".join(
            [
                "mkdir",
                "-p",
                shlex.quote(str(run_dir)),
                "&&",
                "cd",
                shlex.quote(str(run_dir)),
                "&&",
                shlex.quote(self.python),
                "-m",
                "r1.batch.wrapper",
                "--run-dir",
                shlex.quote(str(run_dir)),
                "--name",
                shlex.quote(name),
                "--unit-key",
                shlex.quote(unit_key),
                "--token",
                shlex.quote(token),
                *[part for root in allowed_roots for part in ("--allowed-root", shlex.quote(root))],
                *(["--script-index", str(script_index)] if script_index is not None else []),
                *(["--script-sha256", shlex.quote(script_sha256)] if script_sha256 else []),
                *(["--executable-sha256", shlex.quote(executable_sha256)] if executable_sha256 else []),
                # A tmux target may be another host: the ledger lock path is
                # local to the monitor and cannot be read there.  The adapter's
                # local fence_check above is the B4 guard for this backend.
                *(["--gpu-uuid", shlex.quote(gpu_uuid)] if gpu_uuid else []),
                "--",
                " ".join(shlex.quote(part) for part in command),
            ]
        )
        session = self._session(name)
        # B4: the status probe above can take several ssh round-trips.  The
        # fence is checked again at the last moment before the side effect so
        # a writer that lost the ledger cannot start a duplicate session.
        if fence_check is not None:
            fence_check()
        result = self.runner(["tmux", "new-session", "-d", "-s", session, script])
        if result.returncode != 0:
            raise AdapterError(f"tmux new-session failed: {result.stderr or result.stdout}")
        self.starts += 1
        if self.lose_ack:
            raise LostAck(f"started tmux session {session}, acknowledgement lost")
        return Submission(name, session, str(run_dir), iso())

    def status(self, name: str, run_dir: Path) -> RemoteStatus:
        run_dir = Path(run_dir)
        raw = self.runner(["cat", str(run_dir / "status.json")])
        if raw.returncode == 0 and raw.stdout.strip():
            try:
                record = json.loads(raw.stdout)
            except json.JSONDecodeError:
                return RemoteStatus(name, "pending", detail="unreadable status.json")
            return _status_from_record(record, name)
        # B3: ssh failure is not absence.  rc 255 is the ssh transport code;
        # 124 is the monitor runner's timeout code.
        if raw.returncode in (124, 255):
            return RemoteStatus(
                name,
                "unreachable",
                detail=f"ssh/transport failure rc={raw.returncode}: {(raw.stderr or '').strip()[:300]}",
            )
        session = self._session(name)
        has = self.runner(["tmux", "has-session", "-t", f"={session}"])
        if has.returncode in (124, 255):
            return RemoteStatus(
                name,
                "unreachable",
                detail=f"tmux has-session transport failure rc={has.returncode}",
            )
        if has.returncode == 0:
            # The session exists but has not written status.json yet: a launch
            # is in flight, which is unknown, never retryable absence.
            return RemoteStatus(name, "unknown", job_id=session, detail="tmux session exists without a status file")
        # Positive absence needs both no session and no claim/launch/status
        # evidence in the run directory.
        for rel in ("claim", "launched.json", "status.json"):
            probe = self.runner(["test", "-e", str(run_dir / rel)])
            if probe.returncode in (124, 255):
                return RemoteStatus(name, "unreachable", detail=f"evidence probe failed rc={probe.returncode}")
            if probe.returncode == 0:
                return RemoteStatus(
                    name,
                    "unknown",
                    job_id=session,
                    detail=f"run directory has {rel} evidence but no live session or status",
                )
        return RemoteStatus(name, "absent")

    def cancel(self, name: str, run_dir: Path, token: str) -> bool:
        status = self.status(name, run_dir)
        if status.token != token or status.state not in ("pending", "running"):
            return False
        result = self.runner(["tmux", "kill-session", "-t", f"={self._session(name)}"])
        return result.returncode == 0

    def disk_free(self, path: Path) -> int:
        result = self.runner(["df", "-B1", "--output=avail", str(path)])
        if result.returncode != 0:
            raise AdapterError(f"df failed: {result.stderr}")
        lines = [line for line in result.stdout.splitlines() if line.strip()]
        return int(lines[-1].strip())

    def scheduler_charge(self, name: str, run_dir: Path) -> dict | None:
        """A remote scheduler report is a future backend; do not fabricate one."""
        return None


def _status_from_record(record: dict, name: str) -> RemoteStatus:
    if record.get("schema") != STATUS_SCHEMA:
        return RemoteStatus(name, "pending", detail="bad status schema")
    state = record.get("state")
    if state not in ("pending", "running", "done", "failed"):
        state = "pending"
    return RemoteStatus(
        remote_name=record.get("remote_name", name),
        state=state,
        exit=record.get("exit"),
        job_id=record.get("job_id") or record.get("pid"),
        token=record.get("token"),
        unit_key=record.get("unit_key"),
        started_utc=record.get("started_utc"),
        ended_utc=record.get("ended_utc"),
        charge=record.get("charge"),
        artifacts=record.get("artifacts"),
        pins=record.get("pins"),
        detail=record.get("detail"),
        infrastructure_reason=record.get("infrastructure_reason"),
        local_receipt=record.get("local_receipt"),
        pid=record.get("pid"),
        child_pid=record.get("child_pid"),
        child_sid=record.get("child_sid"),
        child_pgid=record.get("child_pgid"),
    )
