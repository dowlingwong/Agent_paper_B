#!/home/dwong/anaconda3/bin/python3
"""§4A running-job lease record wrapper (compute/20261216-19 item 4, tier 2).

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

Any failure before the child starts leaves the at-rest record in place and
returns a non-zero code.  This wrapper starts no service or study process by
itself; it wraps the exact command given after `--`.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

SCHEMA_WRAPPER = "paperb_a4_lease_runner/v1"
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
        stat = Path(f"/proc/{pid}/stat").read_text()
        rest = stat[stat.rindex(")") + 2:].split()
        return int(rest[19])
    except Exception:
        return None


def run(cmd, **kw):
    return subprocess.run(cmd, text=True, capture_output=True, **kw)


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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pins", type=Path, required=True)
    ap.add_argument("--observed", type=Path, required=True)
    ap.add_argument("--lock-dir", type=Path, required=True)
    ap.add_argument("--record-dir", type=Path, required=True)
    ap.add_argument("--job-id", required=True)
    ap.add_argument("command", nargs=argparse.REMAINDER)
    args = ap.parse_args(argv)
    cmd = list(args.command)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        print("STOP: no command given after --", file=sys.stderr)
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
    if p["free_mib"] < prop_floor or s["free_mib"] < side_floor:
        print(f"STOP: free memory below pinned floors: proposer {p['free_mib']}<{prop_floor} sidecar {s['free_mib']}<{side_floor}",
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
    child_rc = None
    running_sha = release_sha = None
    running_path = None
    started = iso_now()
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
            "required_memory_mib": prop_floor,
            "required_sidecar_memory_mib": side_floor,
        })
        raw = (json.dumps(running, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        running_sha = sha256_bytes(raw)
        running_path = record_dir / f"lease-running-{args.job_id}-{started.replace(':','')}.json"
        running_path.write_bytes(raw)
        atomic_write(args.observed, raw)
        child = subprocess.run(cmd)
        child_rc = child.returncode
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
