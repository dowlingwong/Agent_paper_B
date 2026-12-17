#!/home/dwong/anaconda3/bin/python3
"""§4A running-job lease record wrapper (compute/20261216-20, tier 2).

The pins' observed_path names one observed/lease record file.  At rest that
file is an at-rest record with lease=false, which the released check_hardware
refuses.  At job start this wrapper:

  1. verifies the pinned observed_path currently holds an at-rest record
     (lease=false); a stale lease=true record is preserved and refused;
  2. takes own-job cooperative per-card flock leases on the two pinned L40S
     cards and proves another process is blocked while they are held;
  3. snapshots the cards, checks the pinned free-memory floors and the pinned
     model/proposer identities;
  4. atomically replaces observed_path with the running-job lease record:
     lease=true, lease_path/sidecar_lease_path/lease_holder/leases of this
     job, job_id, wrapper pid/start ticks and the fresh memory observation;
     an immutable copy goes to --record-dir;
  5. runs the pinned batch/audit command while the locks are held;
  6. releases the locks, restores the original at-rest record bytes and
     writes a release record.

compute/20261216-20 changes only step 5/6 lifetime handling:

  * the command runs in its own session/process group under a small guardian
    process (this same file, internal mode).  SIGTERM, SIGHUP and SIGINT sent
    to the wrapper are forwarded to the command's process group; the wrapper
    waits for the command to end, then releases and restores as before;
  * the guardian is started with PR_SET_PDEATHSIG=SIGTERM.  If the wrapper is
    killed with SIGKILL, the kernel signals the guardian, which forwards
    SIGTERM to the command's process group, escalates to SIGKILL after a
    bounded grace period, and reaps it.  Command children inherit the command
    process group and end with it unless they explicitly escape the group;
  * a stale lease=true observed_path after a wrapper SIGKILL is still refused
    at the next start, unchanged.

Any failure before the child starts leaves the at-rest record in place and
returns a non-zero code.  This wrapper starts no service or study process by
itself; it wraps the exact command given after `--`.
"""
from __future__ import annotations

import argparse
import ctypes
import fcntl
import hashlib
import json
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

SCHEMA_WRAPPER = "paperb_a4_lease_runner/v2"
PR_SET_PDEATHSIG = 1
GUARDIAN_GRACE_SECONDS = 5.0
GUARDIAN_PDEATHSIG = signal.SIGUSR1
FORWARDED_SIGNALS = (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)
PROBE = (
    "import fcntl,os,sys\n"
    "fd=os.open(sys.argv[1],os.O_RDWR|os.O_CREAT,0o600)\n"
    "try:\n fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)\n"
    "except BlockingIOError:\n print('BLOCKED'); sys.exit(3)\n"
    "print('AVAILABLE'); sys.exit(0)\n"
)


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def proc_start_ticks(pid):
    try:
        stat = Path(f"/proc/{pid}/stat").read_bytes()
        rest = stat[stat.rindex(b")") + 2:].split()
        return int(rest[19])
    except Exception:
        return None


def run(cmd, **kw):
    return subprocess.run(cmd, text=True, capture_output=True, **kw)


def set_pdeathsig(signum):
    """Ask the kernel to signal this process when its parent dies."""
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(PR_SET_PDEATHSIG, int(signum), 0, 0, 0) != 0:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))


def guardian_preexec(parent_pid):
    def fn():
        # SIGUSR1 is reserved for kernel parent-death notification so it is
        # distinguishable from SIGTERM/HUP/INT the wrapper forwards for the job.
        set_pdeathsig(GUARDIAN_PDEATHSIG)
        # Close the fork->prctl race: if the parent already died we must not
        # keep running without a wrapper.
        if os.getppid() != parent_pid:
            os.kill(os.getpid(), signal.SIGKILL)
    return fn


def nvidia_snapshot():
    gpu = run(["nvidia-smi", "--query-gpu=index,uuid,name,memory.total,memory.free,driver_version",
               "--format=csv,noheader"])
    apps = run(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
                "--format=csv,noheader"])
    if gpu.returncode != 0:
        raise RuntimeError(f"nvidia-smi gpu query failed rc={gpu.returncode}: {gpu.stderr.strip()[:200]}")
    if apps.returncode != 0:
        raise RuntimeError(f"nvidia-smi app query failed rc={apps.returncode}: {apps.stderr.strip()[:200]}")
    rows = {}
    for line in gpu.stdout.splitlines():
        if not line.strip():
            continue
        idx, uuid, name, total, free, driver = [x.strip() for x in line.split(",")]
        rows[uuid] = {"index": int(idx), "uuid": uuid, "name": name,
                      "total_mib": int(total.split()[0]), "free_mib": int(free.split()[0]),
                      "driver": driver}
    app_rows = []
    for line in apps.stdout.splitlines():
        if not line.strip():
            continue
        uuid, pid, pname, used = [x.strip() for x in line.split(",")]
        app_rows.append({"gpu_uuid": uuid, "pid": int(pid), "process_name": pname,
                         "used_memory_mib": int(used.split()[0])})
    return {"gpus": rows, "apps": app_rows}


def own_service_memory(service_dir, snap):
    """MiB that the proposer and the sidecar of this root hold, by card.

    Only a process that a start record of this root names, with the same start time and
    still alive, and the processes below it count.  Everything else is another user's.
    """
    own = {}
    parent = {}
    for stat in Path("/proc").glob("[0-9]*/stat"):
        try:
            fields = stat.read_text().rsplit(")", 1)[1].split()
        except (OSError, IndexError):
            continue
        parent[int(stat.parent.name)] = int(fields[1])
    roots = set()
    for service in ("proposer", "sidecar"):
        for path in Path(service_dir).glob(f"service-start-{service}-*.json"):
            doc = json.loads(path.read_text())
            if doc["pid"] in parent and proc_start_ticks(doc["pid"]) == doc["start_ticks"]:
                roots.add(doc["pid"])
    for app in snap["apps"]:
        pid = app["pid"]
        seen = set()
        while pid in parent and pid not in roots and pid not in seen:
            seen.add(pid)
            pid = parent[pid]
        if pid in roots:
            own[app["gpu_uuid"]] = own.get(app["gpu_uuid"], 0) + app["used_memory_mib"]
    return own


def lease_probe(path):
    p = subprocess.run([sys.executable, "-c", PROBE, str(path)], text=True, capture_output=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def acquire_lease(path, scope):
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(fd)
        raise RuntimeError(f"cooperative lease already held: {path}")
    st = os.fstat(fd)
    payload = {"path": str(path), "scope": scope, "holder_pid": os.getpid(),
               "holder_start_ticks": proc_start_ticks(os.getpid()),
               "host": socket.gethostname(), "acquired_utc": iso_now(),
               "lease_kind": "own-job cooperative per-card flock lease"}
    raw = (json.dumps(payload, sort_keys=True) + "\n").encode()
    os.ftruncate(fd, 0)
    os.lseek(fd, 0, os.SEEK_SET)
    os.write(fd, raw)
    os.fsync(fd)
    probe_rc, probe_out = lease_probe(path)
    if probe_rc == 0:
        raise RuntimeError(f"lease probe unexpectedly available while held: {path}")
    return {"fd": fd, "path": str(path), "scope": scope, "holder": payload,
            "inode": st.st_ino, "probe_other_process_rc": probe_rc,
            "probe_other_process_blocked": probe_rc != 0, "probe_output": probe_out}


def release_lease(lease):
    os.close(lease["fd"])
    probe_rc, probe_out = lease_probe(lease["path"])
    lease["released_utc"] = iso_now()
    lease["probe_other_process_available_after_release"] = probe_rc == 0
    lease["probe_after_output"] = probe_out
    lease["released"] = True


def atomic_write(path, raw, mode=0o600):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp." + str(os.getpid()))
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)
    try:
        dfd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except OSError:
        pass


def guardian_main(argv):
    """Internal mode: own the command process group and survive wrapper death.

    Signals from the wrapper (SIGTERM/SIGHUP/SIGINT forwarded to our process
    group) are forwarded to the command's process group.  If our parent dies
    (PR_SET_PDEATHSIG or a ppid check), we forward the signal, wait a bounded
    grace period, escalate to SIGKILL on the command group, and reap it.
    """
    parent_pid = None
    grace = GUARDIAN_GRACE_SECONDS
    end_record = None
    job_id = None
    started_utc = None
    cmd = []
    i = 0
    while i < len(argv):
        if argv[i] == "--parent-pid" and i + 1 < len(argv):
            parent_pid = int(argv[i + 1])
            i += 2
        elif argv[i] == "--grace-seconds" and i + 1 < len(argv):
            grace = float(argv[i + 1])
            i += 2
        elif argv[i] == "--end-record" and i + 1 < len(argv):
            end_record = Path(argv[i + 1])
            i += 2
        elif argv[i] == "--job-id" and i + 1 < len(argv):
            job_id = argv[i + 1]
            i += 2
        elif argv[i] == "--started-utc" and i + 1 < len(argv):
            started_utc = argv[i + 1]
            i += 2
        elif argv[i] == "--":
            cmd = list(argv[i + 1:])
            break
        else:
            print(f"STOP: unexpected guardian argument {argv[i]!r}", file=sys.stderr)
            return 64
    if parent_pid is None or not cmd:
        print("STOP: guardian needs --parent-pid and a command after --", file=sys.stderr)
        return 64

    state = {"proc": None, "signals": [], "parent_dead": False, "deadline": None}
    blocked = set(FORWARDED_SIGNALS) | {GUARDIAN_PDEATHSIG}
    old_mask = signal.pthread_sigmask(signal.SIG_BLOCK, blocked)

    def forward(signum):
        # Signal-handler safe: never call Popen methods here (they take a
        # non-reentrant lock that the main thread may hold in wait/poll).
        proc = state["proc"]
        if proc is not None:
            try:
                os.killpg(proc.pid, signum)
            except ProcessLookupError:
                pass

    def begin_parent_death(signum):
        if state["parent_dead"]:
            return
        state["parent_dead"] = True
        state["signals"].append(int(GUARDIAN_PDEATHSIG))
        state["deadline"] = time.monotonic() + grace
        forward(signum)

    def handler(signum, frame):
        if os.getppid() != parent_pid:
            begin_parent_death(signum)
        else:
            state["signals"].append(int(signum))
            forward(signum)

    def parent_death_handler(signum, frame):
        # Unconditional: kernel delivered PR_SET_PDEATHSIG, so the wrapper is
        # dead even if its process entry is still an unreaped zombie.
        begin_parent_death(signal.SIGTERM)

    for sig in FORWARDED_SIGNALS:
        signal.signal(sig, handler)
    signal.signal(GUARDIAN_PDEATHSIG, parent_death_handler)

    def child_preexec():
        # Do not leak the guardian's temporary signal mask into the command.
        signal.pthread_sigmask(signal.SIG_SETMASK, old_mask)

    try:
        proc = subprocess.Popen(cmd, start_new_session=True, preexec_fn=child_preexec)
    except OSError as exc:
        print(f"STOP: cannot start command: {type(exc).__name__}: {exc}", file=sys.stderr)
        signal.pthread_sigmask(signal.SIG_SETMASK, old_mask)
        return 78
    state["proc"] = proc
    signal.pthread_sigmask(signal.SIG_SETMASK, old_mask)
    if os.getppid() != parent_pid:
        begin_parent_death(signal.SIGTERM)
    killed_group = False
    while True:
        rc = proc.poll()
        if rc is not None:
            if state["parent_dead"] and not killed_group:
                # Parent death path: make sure no group member remains even if
                # the direct command exited before the escalation deadline.
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                killed_group = True
            break
        if not state["parent_dead"] and os.getppid() != parent_pid:
            begin_parent_death(signal.SIGTERM)
        if state["parent_dead"] and state["deadline"] is not None and time.monotonic() >= state["deadline"]:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            state["deadline"] = None
            killed_group = True
        time.sleep(0.05)
    # Reap the direct command and, on the parent-death path, any surviving
    # members of its process group.
    pgid = proc.pid
    rc = proc.wait()
    if state["parent_dead"]:
        try:
            os.killpg(pgid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline:
            try:
                os.killpg(pgid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.02)
    if end_record is not None:
        try:
            end_doc = {
                "schema": "paperb_a4_lease_guardian_end/v1",
                "job_id": job_id,
                "started_utc": started_utc,
                "ended_utc": iso_now(),
                "guardian_pid": os.getpid(),
                "command_pid": int(pgid),
                "command_returncode": int(rc),
                "parent_dead": bool(state["parent_dead"]),
                "signals": list(state["signals"]),
                "grace_seconds": grace,
                "note": "written by the guardian at command-group exit; last process end time for an earlier lease without a release record",
            }
            raw = (json.dumps(end_doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
            atomic_write(end_record, raw)
        except Exception as exc:  # noqa: BLE001 - missing end record fails closed in recovery
            print(f"STOP: guardian could not write end record: {type(exc).__name__}: {exc}", file=sys.stderr)
    if rc < 0:
        return 128 + (-rc)
    return int(rc)


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv and argv[0] == "--internal-guardian":
        return guardian_main(argv[1:])

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pins", type=Path, required=True)
    ap.add_argument("--observed", type=Path, required=True)
    ap.add_argument("--lock-dir", type=Path, required=True)
    ap.add_argument("--record-dir", type=Path, required=True)
    ap.add_argument("--job-id", required=True)
    ap.add_argument("--grace-seconds", type=float, default=GUARDIAN_GRACE_SECONDS)
    ap.add_argument("command", nargs=argparse.REMAINDER)
    args = ap.parse_args(argv)
    cmd = list(args.command)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        print("STOP: no command given after --", file=sys.stderr)
        return 64
    if not 0 < args.grace_seconds < float("inf"):
        print("STOP: --grace-seconds must be positive and finite", file=sys.stderr)
        return 64
    pins = json.loads(Path(args.pins).read_text())
    at_rest_raw = Path(args.observed).read_bytes()
    at_rest = json.loads(at_rest_raw)
    record_dir = Path(args.record_dir)
    record_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    if at_rest.get("lease") is not False:
        stale = record_dir / f"stale-observed-{args.job_id}-{int(time.time())}.json"
        stale.write_bytes(at_rest_raw)
        print(f"STOP: observed_path at rest declares lease={at_rest.get('lease')!r}; stale record preserved at {stale}",
              file=sys.stderr)
        return 79
    memory = pins["memory"]
    prop_uuid = memory["proposer_gpu_uuid"]
    side_uuid = memory["sidecar_gpu_uuid"]
    prop_floor = int(memory["proposer_min_free_mib"])
    side_floor = int(memory["sidecar_min_free_mib"])
    d3 = pins.get("d3", {})
    prop_model = str((d3.get("proposer") or {}).get("alias") or at_rest.get("proposer_model") or "")
    expected_campaign_model = str(d3.get("campaign_model") or at_rest.get("model") or "")
    expected_host = str((d3.get("route") or {}).get("host") or "")
    if expected_host and socket.gethostname().split(".")[0] != expected_host.split(".")[0]:
        print(f"STOP: host {socket.gethostname()!r} differs from pinned route host {expected_host!r}", file=sys.stderr)
        return 78
    snap = nvidia_snapshot()
    for uuid in (prop_uuid, side_uuid):
        if uuid not in snap["gpus"]:
            print(f"STOP: pinned card {uuid} absent", file=sys.stderr)
            return 78
    p = snap["gpus"][prop_uuid]
    s = snap["gpus"][side_uuid]
    # The floors are what the services need before they start.  Once they run, what they
    # hold themselves counts as available; the batch checks the floors for a running pair.
    own = own_service_memory(record_dir.parent / "service-records", snap)
    prop_have = p["free_mib"] + own.get(prop_uuid, 0)
    side_have = s["free_mib"] + own.get(side_uuid, 0)
    if prop_have < prop_floor or side_have < side_floor:
        print(f"STOP: free memory below pinned floors: proposer {prop_have}<{prop_floor} sidecar {side_have}<{side_floor}",
              file=sys.stderr)
        return 78
    if expected_campaign_model and p["name"] != expected_campaign_model:
        print(f"STOP: GPU model {p['name']!r} differs from pin {expected_campaign_model!r}", file=sys.stderr)
        return 78
    if not prop_model:
        print("STOP: proposer_model missing from pins and at-rest record", file=sys.stderr)
        return 78
    lock_dir = Path(args.lock_dir)
    lock_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    leases = []
    child = None
    child_rc = None
    running_sha = release_sha = None
    running_path = None
    started = iso_now()
    wrapper_signals = []
    pending_signals = []

    def forward_to_guardian(signum):
        # Signal-handler safe: do not call child.poll()/wait() here.
        if child is not None:
            try:
                os.killpg(child.pid, signum)
            except ProcessLookupError:
                pass
        else:
            pending_signals.append(int(signum))

    def wrapper_handler(signum, frame):
        wrapper_signals.append(int(signum))
        forward_to_guardian(signum)

    for sig in FORWARDED_SIGNALS:
        signal.signal(sig, wrapper_handler)

    try:
        leases = [
            acquire_lease(lock_dir / f"{prop_uuid}.lock",
                          "deepthought2 L40S card 0 proposer (campaign card); Paper B §4A own-job flock lease"),
            acquire_lease(lock_dir / f"{side_uuid}.lock",
                          "deepthought2 L40S card 1 A5 sidecar; Paper B §4A own-job flock lease"),
        ]
        other = {"count": 0, "used_memory_mib": 0,
                 "proposer_card": {"count": 0, "used_memory_mib": 0},
                 "sidecar_card": {"count": 0, "used_memory_mib": 0}}
        for a in snap["apps"]:
            other["count"] += 1
            other["used_memory_mib"] += a["used_memory_mib"]
            if a["gpu_uuid"] == prop_uuid:
                other["proposer_card"]["count"] += 1
                other["proposer_card"]["used_memory_mib"] += a["used_memory_mib"]
            elif a["gpu_uuid"] == side_uuid:
                other["sidecar_card"]["count"] += 1
                other["sidecar_card"]["used_memory_mib"] += a["used_memory_mib"]
        running = dict(at_rest)
        running.update({
            "chunk_start_utc": started,
            "driver": p["driver"],
            "gpu_uuid": prop_uuid,
            "sidecar_gpu_uuid": side_uuid,
            "lease": True,
            "lease_kind": "own-job cooperative per-card flock lease (held)",
            "lease_path": leases[0]["path"],
            "sidecar_lease_path": leases[1]["path"],
            "lease_scope": leases[0]["scope"],
            "lease_holder": leases[0]["holder"],
            "leases": [{k: (v if k != "lease" else {kk: vv for kk, vv in v.items()}) for k, v in l.items() if k != "fd"} for l in leases],
            "memory_check": "pass",
            "memory_free": p["free_mib"],
            "memory_total": p["total_mib"],
            "sidecar_memory_free": s["free_mib"],
            "sidecar_memory_total": s["total_mib"],
            "model": p["name"],
            "proposer_model": prop_model,
            "other_processes_start": other,
            "other_processes_end": None,
            "lease_job_id": args.job_id,
            "lease_wrapper_pid": os.getpid(),
            "lease_wrapper_start_ticks": proc_start_ticks(os.getpid()),
            "lease_started_utc": started,
            "lease_record_schema": SCHEMA_WRAPPER,
            "own_services_memory_mib": {"proposer_card": own.get(prop_uuid, 0),
                                        "sidecar_card": own.get(side_uuid, 0)},
            "required_memory_mib": prop_floor,
            "required_sidecar_memory_mib": side_floor,
        })
        raw = (json.dumps(running, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        running_sha = sha256_bytes(raw)
        running_path = record_dir / f"lease-running-{args.job_id}-{started.replace(':','')}.json"
        running_path.write_bytes(raw)
        atomic_write(args.observed, raw)
        end_record = record_dir / f"lease-guardian-end-{args.job_id}-{started.replace(':','')}.json"
        guardian_cmd = [
            sys.executable, "-B", str(Path(__file__).resolve()),
            "--internal-guardian", "--parent-pid", str(os.getpid()),
            "--grace-seconds", str(args.grace_seconds),
            "--end-record", str(end_record), "--job-id", args.job_id,
            "--started-utc", started, "--",
            *cmd,
        ]
        child_env = os.environ.copy()
        child_env.update({
            "PAPERB_A4_LEASE_RUNNING_RECORD": str(running_path),
            "PAPERB_A4_LEASE_STARTED_UTC": started,
            "PAPERB_A4_LEASE_JOB_ID": args.job_id,
            "PAPERB_A4_LEASE_RECORD_DIR": str(record_dir),
        })
        child = subprocess.Popen(
            guardian_cmd,
            start_new_session=True,
            preexec_fn=guardian_preexec(os.getpid()),
            env=child_env,
        )
        while pending_signals:
            sig = pending_signals.pop(0)
            try:
                os.killpg(child.pid, sig)
            except ProcessLookupError:
                pass
        child_rc = child.wait()
    finally:
        release_info = []
        for lease in leases:
            try:
                release_lease(lease)
            except Exception as exc:
                lease["release_error"] = f"{type(exc).__name__}: {exc}"
            release_info.append({k: v for k, v in lease.items() if k != "fd"})
        # restore the exact at-rest record bytes
        atomic_write(args.observed, at_rest_raw)
        release_doc = {
            "schema": SCHEMA_WRAPPER, "job_id": args.job_id, "started_utc": started,
            "ended_utc": iso_now(), "command": cmd, "child_returncode": child_rc,
            "running_record_path": str(running_path) if running_path else None,
            "running_record_sha256": running_sha, "leases": release_info,
            "observed_path": str(args.observed),
            "observed_restored_sha256": sha256_bytes(Path(args.observed).read_bytes()),
            "at_rest_sha256": sha256_bytes(at_rest_raw),
            "lease_wrapper_pid": os.getpid(),
            "lease_guardian_pid": child.pid if child is not None else None,
            "guardian_end_record_path": str(end_record) if end_record else None,
            "guardian_end_record_sha256": (
                sha256_bytes(end_record.read_bytes()) if end_record and end_record.is_file() else None
            ),
            "wrapper_signals_received": wrapper_signals,
            "guardian_grace_seconds": args.grace_seconds,
            "process_group_cleanup": (
                "command runs in its own session; wrapper forwards SIGTERM/SIGHUP/SIGINT "
                "to it; PR_SET_PDEATHSIG=SIGTERM wakes the guardian if the wrapper dies, "
                "which forwards SIGTERM and escalates SIGKILL after the grace period "
                "(children that create a new session can escape and are named in tests)"
            ),
        }
        release_path = record_dir / f"lease-release-{args.job_id}-{started.replace(':','')}.json"
        raw_rel = (json.dumps(release_doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        release_path.write_bytes(raw_rel)
        release_sha = sha256_bytes(raw_rel)
    if child_rc is None:
        return 78
    return int(child_rc)


if __name__ == "__main__":
    raise SystemExit(main())
