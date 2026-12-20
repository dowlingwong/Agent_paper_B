#!/usr/bin/env python3
"""A100-Q in-job observation probe (compute/20261219-75 add. 139 rev 2; add. 150/151 rev 3). INACTIVE: nothing
submits it. Rev 3: the dead-man is anchored at the job ad's ``JobCurrentStartDate`` (``--deadman-claim-s``) by a
real-time interval timer covering every step, and E1 reads ``NVIDIA_VISIBLE_DEVICES`` (never sets it).

Runs inside one TOpAS HTCondor container job with ``request_gpus = 1``. Two modes:

* ``entry``  (``a100q-01-entry``):  G0 gate, E1 binding, E2 driver/runtime, E3 sm_80 presence, E4 device policy,
  E5 masked count, E6 ownership + idle baseline, E7 handles (own namespace only), E9 exit stamp.
* ``vacate`` (``a100q-02-vacate``): G0 gate, E1 binding, then an ACTIVE CUDA context (allocation + a small kernel
  every second) until our own ``condor_vacate_job`` arrives; the SIGTERM handler records the signal, releases the
  context, reads the assigned card and exits. Dead-man at ``DEADMAN_S``.

Safety rules (Science ruling 20261220-4f-a100q-draft-review items 3-4), enforced in code and tested on CPU:

1. **No open of a non-assigned device.** Non-assigned ``/dev/nvidiaN`` nodes are only ``os.stat``-ed. The probe
   never calls ``open``/``os.open`` on any ``/dev/nvidia*`` path itself.
2. **Gate before any GPU library.** NVML (``nvidia-smi``) and CUDA (``torch``) are loaded only if G0 passes:
   every non-assigned ``/dev/nvidiaN`` node is ABSENT from the job's ``/dev``. A present node, even with a deny
   policy, fails the gate (a GPU library could attempt to open it), and so does an unknown policy. G0 failure =
   HOLD: the probe records E1/E4 passively and exits 3 without loading any GPU library.
3. **No unmasked enumeration.** The assigned card is identified from the job's machine ad and read through
   ``/proc/driver/nvidia/gpus/<its PCI>/information`` only; no directory of other cards is read. ``nvidia-smi``
   is called with ``-i <assigned UUID>`` only, after G0.
4. Every record is one JSON line, flushed and fsynced, in ``<out>/records.jsonl`` (transferred on exit or evict).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import stat as _stat
import subprocess
import sys
import time
from typing import Any, Callable

PROBE_VERSION = "a100q-probe/rev3"
IDLE_BASELINE_MIB = 4          # A100-PCIE-40GB idle reading, TOpAS 19 Dec r4 (760398.0 baseline/after)
CONTEXT_MIB = 64
DEADMAN_S = 420                # rev 2 value (in-job-start relative); kept for the record, not used by rev 3
DEADMAN_CLAIM_S = 420          # rev 3: dead-man anchored at JobCurrentStartDate; outer limits in b4f_a100q_jobs
HEARTBEAT_ATTR = "PbcHeartbeat"  # add. 152 S4: written to the schedd job ad by condor_chirp (independently read)


def chirp_heartbeat(n: int, t: float) -> dict[str, Any]:
    """add. 152 S4: publish a live heartbeat outside the job (the schedd's job ad, via the I/O proxy). The
    Coordinator reads it before the deliberate vacate; a missing heartbeat means no vacate (progression stops)."""
    exe = None
    for cand in (os.path.join(os.environ.get("_CONDOR_LIBEXEC", ""), "condor_chirp"), "/usr/libexec/condor/condor_chirp",
                 "/usr/bin/condor_chirp"):
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            exe = cand
            break
    if exe is None:
        return {"chirp": None, "error": "condor_chirp not found"}
    r = _run([exe, "set_job_attr", HEARTBEAT_ATTR, f'"{n}@{t:.3f}"'], timeout=10)
    return {"chirp": exe, "rc": r.get("rc"), "error": r.get("error")}
NVIDIA_NODE = re.compile(r"^nvidia(\d+)$")
LIBGGML_CUDA = "/opt/r1/llama/bin/libggml-cuda.so"   # Dockerfile 3c54a0e89 l.146: build/bin copied to /opt/r1/llama/bin
LIBGGML_CUDA_SHA256 = "56bdbdc3bcfa109e57406af682c991ea4b1250d946a0ab95e6fc8135ac79859a"
FATBIN_MAGIC = 0xBA55ED50


class Recorder:
    def __init__(self, out_dir: str, clock: Callable[[], float] = time.time):
        os.makedirs(out_dir, exist_ok=True)
        self.path = os.path.join(out_dir, "records.jsonl")
        self.clock = clock

    def write(self, check: str, **fields: Any) -> dict[str, Any]:
        rec = {"probe": PROBE_VERSION, "check": check, "t": self.clock(), **fields}
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        return rec


# ---------------------------------------------------------------- passive reads (no device open)

def read_ad(path: str | None) -> dict[str, str]:
    """Parse an HTCondor ClassAd file in long form (``Attr = value``); values kept as raw text."""
    ad: dict[str, str] = {}
    if not path or not os.path.isfile(path):
        return ad
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if " = " in line:
                k, v = line.rstrip("\n").split(" = ", 1)
                ad[k.strip()] = v.strip()
    return ad


def _unq(v: str | None) -> str | None:
    return v[1:-1] if v and len(v) >= 2 and v[0] == '"' and v[-1] == '"' else v


def assigned_from_ads(job_ad: dict[str, str], machine_ad: dict[str, str]) -> dict[str, Any]:
    """The assigned GPU id and its PCI bus id/UUID from the machine ad's per-GPU nested ad (``GPUs_<id>``)."""
    assigned = _unq(machine_ad.get("AssignedGPUs")) or os.environ.get("_CONDOR_AssignedGPUs")
    out: dict[str, Any] = {"assigned_gpus": assigned, "slot": _unq(machine_ad.get("Name")),
                           "machine": _unq(machine_ad.get("Machine")),
                           "global_job_id": _unq(job_ad.get("GlobalJobId")),
                           "job_current_start_date": job_ad.get("JobCurrentStartDate"),
                           "num_job_starts": job_ad.get("NumJobStarts"), "pbc_key": _unq(job_ad.get("PbcKey"))}
    if assigned and "," not in assigned:
        nested = machine_ad.get("GPUs_" + assigned.replace("-", "_"), "")
        for attr, key in (("DevicePciBusId", "pci_bus_id"), ("DeviceUuid", "uuid")):
            m = re.search(attr + r'\s*=\s*"([^"]+)"', nested)
            out[key] = m.group(1) if m else None
    return out


def proc_gpu_information(pci_bus_id: str | None, proc_root: str = "/proc") -> dict[str, str]:
    """Read ``/proc/driver/nvidia/gpus/<pci>/information`` for the assigned card ONLY (no directory listing)."""
    if not pci_bus_id:
        return {}
    path = os.path.join(proc_root, "driver", "nvidia", "gpus", pci_bus_id.lower(), "information")
    info: dict[str, str] = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if ":" in line:
                    k, v = line.split(":", 1)
                    info[k.strip()] = v.strip()
    except OSError as exc:
        info["_error"] = f"{type(exc).__name__}: {exc}"
    return info


def stat_nvidia_nodes(dev_root: str = "/dev") -> dict[str, Any]:
    """``os.stat`` every ``/dev/nvidiaN`` (never open). Returns name -> {major, minor, mode} or the stat error."""
    nodes: dict[str, Any] = {}
    try:
        names = sorted(n for n in os.listdir(dev_root) if NVIDIA_NODE.match(n))
    except OSError as exc:
        return {"_error": f"{type(exc).__name__}: {exc}"}
    for n in names:
        try:
            st = os.stat(os.path.join(dev_root, n))
            nodes[n] = {"major": os.major(st.st_rdev), "minor": os.minor(st.st_rdev),
                        "mode": oct(_stat.S_IMODE(st.st_mode)), "chr": _stat.S_ISCHR(st.st_mode)}
        except OSError as exc:
            nodes[n] = {"error": f"{type(exc).__name__}: {exc}"}
    return nodes


def device_policy(cgroup_root: str = "/sys/fs/cgroup", proc_self: str = "/proc/self") -> dict[str, Any]:
    """The effective device policy as far as it is VERIFIABLE from inside: cgroup v1 ``devices.list`` is readable;
    cgroup v2 uses an eBPF program that an unprivileged job cannot read, so its policy is UNKNOWN."""
    pol: dict[str, Any] = {"cgroup": None, "version": None, "devices_list": None, "verified": False}
    try:
        with open(os.path.join(proc_self, "cgroup"), encoding="utf-8") as fh:
            pol["cgroup"] = fh.read().strip().splitlines()
    except OSError as exc:
        pol["cgroup"] = [f"error {type(exc).__name__}"]
    v1 = os.path.join(cgroup_root, "devices", "devices.list")
    if os.path.isfile(v1):
        pol["version"] = 1
        try:
            with open(v1, encoding="utf-8") as fh:
                pol["devices_list"] = fh.read().strip().splitlines()
            pol["verified"] = True
        except OSError as exc:
            pol["devices_list"] = [f"error {type(exc).__name__}"]
    elif os.path.isfile(os.path.join(cgroup_root, "cgroup.controllers")):
        pol["version"] = 2
    return pol


def process_identity(proc_self: str = "/proc/self") -> dict[str, Any]:
    ident: dict[str, Any] = {"pid": os.getpid(), "ppid": os.getppid(), "uid": os.getuid()}
    try:
        with open(os.path.join(proc_self, "stat"), encoding="utf-8") as fh:
            ident["starttime_ticks"] = int(fh.read().rsplit(")", 1)[1].split()[19])
    except (OSError, IndexError, ValueError):
        ident["starttime_ticks"] = None
    try:
        with open(os.path.join(proc_self, "status"), encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("NSpid:"):
                    ident["nspid"] = [int(x) for x in line.split()[1:]]
    except OSError:
        pass
    return ident


def gate(binding: dict[str, Any], nodes: dict[str, Any]) -> dict[str, Any]:
    """G0. PASS only if the assigned card is bound consistently AND no non-assigned ``/dev/nvidiaN`` exists here."""
    reasons: list[str] = []
    uuid_ad, uuid_proc, minor = binding.get("uuid"), binding.get("proc_uuid"), binding.get("device_minor")
    if not binding.get("assigned_gpus") or not uuid_ad:
        reasons.append("assigned GPU or its UUID missing from the machine ad")
    if uuid_proc is None or uuid_proc != uuid_ad:
        reasons.append(f"procfs UUID {uuid_proc!r} != machine-ad UUID {uuid_ad!r}")
    if "_error" in nodes:
        reasons.append("cannot list /dev: " + nodes["_error"])
    assigned_node = f"nvidia{minor}" if minor is not None else None
    if assigned_node is None or assigned_node not in nodes:
        reasons.append(f"assigned node {assigned_node!r} not present")
    else:
        a = nodes[assigned_node]
        if not a.get("chr") or a.get("major") != 195 or a.get("minor") != minor:
            reasons.append(f"assigned node {assigned_node} is not char 195:{minor}: {a}")
    others = sorted(n for n in nodes if n != assigned_node and not n.startswith("_"))
    if others:
        reasons.append("non-assigned device nodes present (stat only, never opened): " + ",".join(others))
    return {"verdict": "PASS" if not reasons else "HOLD", "reasons": reasons, "assigned_node": assigned_node,
            "non_assigned_present": others}


def collect_binding(job_ad_path: str | None, machine_ad_path: str | None, proc_root: str = "/proc") -> dict[str, Any]:
    b = assigned_from_ads(read_ad(job_ad_path), read_ad(machine_ad_path))
    info = proc_gpu_information(b.get("pci_bus_id"), proc_root)
    b["proc_uuid"] = info.get("GPU UUID")
    b["proc_model"] = info.get("Model")
    b["device_minor"] = int(info["Device Minor"]) if info.get("Device Minor", "").isdigit() else None
    b["proc_error"] = info.get("_error")
    b["cuda_visible_devices"] = os.environ.get("CUDA_VISIBLE_DEVICES")
    b["nvidia_visible_devices"] = os.environ.get("NVIDIA_VISIBLE_DEVICES")  # rev 3: read, never set or changed
    b["nvidia_visible_devices_matches"] = short_uuid_names(b["nvidia_visible_devices"], b.get("uuid"),
                                                           b.get("assigned_gpus"))
    b["identity"] = process_identity()
    return b


def short_uuid_names(nvd: str | None, full_uuid: str | None, assigned: str | None) -> bool:
    """rev 3 (add. 150 item 4): NVIDIA_VISIBLE_DEVICES is the site's short UUID of the ONE assigned card: a single
    entry, equal to AssignedGPUs, and a prefix of the machine ad's full UUID."""
    def norm(s: str) -> str:
        s = s.strip().lower()
        return s[4:] if s.startswith("gpu-") else s
    if not nvd or not full_uuid or not assigned or "," in nvd or "," in assigned:
        return False
    n = norm(nvd)
    return bool(n) and n == norm(assigned) and norm(full_uuid).startswith(n)


def claim_start(job_ad_path: str | None) -> float | None:
    v = read_ad(job_ad_path).get("JobCurrentStartDate")
    try:
        t = float(v) if v is not None else None
    except ValueError:
        return None
    return t if t is not None and t > 0 else None


# ---------------------------------------------------------------- after G0 only

def _run(cmd: list[str], timeout: float = 30) -> dict[str, Any]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return {"cmd": cmd, "rc": p.returncode, "stdout": p.stdout[-20000:], "stderr": p.stderr[-4000:]}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"cmd": cmd, "rc": None, "error": f"{type(exc).__name__}: {exc}"}


def smi(uuid: str, *args: str) -> dict[str, Any]:
    return _run(["nvidia-smi", "-i", uuid, *args])


def card_reading(uuid: str) -> dict[str, Any]:
    mem = smi(uuid, "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits")
    apps = smi(uuid, "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits")
    return {"memory": mem, "compute_apps": apps}


def fatbin_sm_versions(blob: bytes) -> list[int]:
    """Pinned CPU parser: sm versions of ELF entries (kind 2) in every fatbin container found in ``blob``.
    Layout: header {u32 magic, u16 version, u16 header_size, u64 fat_size}; entries {u16 kind, u16 version,
    u32 header_size, u32 padded_payload_size, ..., u32 sm_version at +28}. Presence only (ruling item 3)."""
    out: list[int] = []
    magic = FATBIN_MAGIC.to_bytes(4, "little")
    pos = blob.find(magic)
    while pos != -1 and pos + 16 <= len(blob):
        hsize = int.from_bytes(blob[pos + 6:pos + 8], "little")
        fsize = int.from_bytes(blob[pos + 8:pos + 16], "little")
        e, end = pos + hsize, min(len(blob), pos + hsize + fsize)
        while hsize and e + 32 <= end:
            kind = int.from_bytes(blob[e:e + 2], "little")
            ehs = int.from_bytes(blob[e + 4:e + 8], "little")
            pay = int.from_bytes(blob[e + 8:e + 12], "little")
            if kind == 2:
                out.append(int.from_bytes(blob[e + 28:e + 32], "little"))
            if ehs == 0:
                break
            e += ehs + pay
        pos = blob.find(magic, max(pos + 1, end))
    return sorted(set(out))


def e3_sm80(lib: str = LIBGGML_CUDA) -> dict[str, Any]:
    import hashlib
    rec: dict[str, Any] = {"lib": lib}
    try:
        with open(lib, "rb") as fh:
            blob = fh.read()
    except OSError as exc:
        return {**rec, "verdict": "FAIL", "error": f"{type(exc).__name__}: {exc}"}
    rec["sha256"] = hashlib.sha256(blob).hexdigest()
    rec["sha256_match"] = rec["sha256"] == LIBGGML_CUDA_SHA256
    cu = _run(["cuobjdump", "--list-elf", lib], timeout=120)
    rec["cuobjdump"] = {k: cu.get(k) for k in ("rc", "error")}
    if cu.get("rc") == 0:
        rec["method"] = "cuobjdump"
        rec["sm"] = sorted({int(m) for m in re.findall(r"sm_(\d+)", cu["stdout"])})
    else:
        rec["method"] = "fatbin-parser"
        rec["sm"] = fatbin_sm_versions(blob)
    rec["verdict"] = "PASS" if rec["sha256_match"] and 80 in rec["sm"] else "FAIL"
    return rec


def e7_handles(minor: int, proc_root: str = "/proc") -> dict[str, Any]:
    """Handles to the ASSIGNED node among processes this job can see (readlink only; limited evidence)."""
    target, seen, holders, denied = f"/dev/nvidia{minor}", 0, [], 0
    for pid in (p for p in os.listdir(proc_root) if p.isdigit()):
        fd_dir = os.path.join(proc_root, pid, "fd")
        try:
            fds = os.listdir(fd_dir)
        except OSError:
            denied += 1
            continue
        seen += 1
        for fd in fds:
            try:
                if os.readlink(os.path.join(fd_dir, fd)) == target:
                    holders.append(int(pid))
                    break
            except OSError:
                pass
    return {"target": target, "pids_visible": seen, "pids_unreadable": denied, "holders": sorted(holders),
            "scope": "job PID namespace only; other namespaces are not observable from here"}


# ---------------------------------------------------------------- modes

def arm_deadman(rec: Recorder, deadline: float, clock: Callable[[], float] = time.time) -> float:
    """rev 3: one real-time interval timer to the claim-anchored deadline, whatever step is running. On firing it
    fsyncs a DEADMAN record and ends the process (the CUDA context is released by process exit)."""
    def _fire(_signum, _frame):
        rec.write("DEADMAN", deadline=deadline)
        rec.write("EXIT", rc=4, reason="dead-man (claim-anchored)")
        os._exit(4)
    signal.signal(signal.SIGALRM, _fire)
    left = deadline - clock()
    signal.setitimer(signal.ITIMER_REAL, max(left, 0.001))
    return left


def run(mode: str, out: str, job_ad: str | None, machine_ad: str | None,
        deadman_claim_s: float = DEADMAN_CLAIM_S) -> int:
    t_start = time.time()
    rec = Recorder(out)
    binding = collect_binding(job_ad, machine_ad)
    rec.write("E1", binding=binding)
    t_claim = claim_start(job_ad)
    if t_claim is None:  # rev 3: an unanchored dead-man could fire after the schedd hold -> no GPU library
        rec.write("EXIT", rc=3, reason="no JobCurrentStartDate: the dead-man cannot be anchored; no GPU library "
                  "loaded", elapsed=time.time() - t_start)
        return 3
    deadline = t_claim + deadman_claim_s
    rec.write("DEADMAN-armed", claim_start=t_claim, deadman_claim_s=deadman_claim_s, deadline=deadline,
              left_s=arm_deadman(rec, deadline))
    nodes = stat_nvidia_nodes()
    rec.write("E4", nodes=nodes, policy=device_policy())
    g = gate(binding, nodes)
    rec.write("G0", **g)
    if g["verdict"] != "PASS":
        signal.setitimer(signal.ITIMER_REAL, 0)
        rec.write("EXIT", rc=3, reason="G0 HOLD: no GPU library loaded", elapsed=time.time() - t_start)
        return 3
    uuid = binding["uuid"]
    rec.write("E6-entry", reading=card_reading(uuid))
    if mode == "entry":
        drv = None
        try:
            with open("/proc/driver/nvidia/version", encoding="utf-8") as fh:
                drv = fh.read().strip()
        except OSError as exc:
            drv = f"error {type(exc).__name__}"
        rec.write("E2", proc_driver_version=drv, smi=smi(uuid, "-q"))
        rec.write("E3", **e3_sm80())
    import torch  # noqa: PLC0415  (only after G0)
    rec.write("E5", masked_device_count=torch.cuda.device_count(),
              torch=torch.__version__, cuda=torch.version.cuda)
    buf = torch.empty(CONTEXT_MIB * 2 ** 20, dtype=torch.uint8, device="cuda:0")
    torch.cuda.synchronize()
    rec.write("E6-context", reading=card_reading(uuid), identity=process_identity())
    stop = {"sig": None, "t": None}

    def _term(signum, _frame):
        stop["sig"], stop["t"] = signum, time.time()

    signal.signal(signal.SIGTERM, _term)
    if mode == "vacate":
        rec.write("V0-armed", deadline=deadline)
        n = 0
        while stop["sig"] is None and time.time() < deadline:
            buf.add_(1)                 # active context: one small kernel per second
            torch.cuda.synchronize()
            n += 1
            if n % 10 == 0:
                rec.write("V0-heartbeat", n=n, independent=chirp_heartbeat(n, time.time()))
            time.sleep(1.0)
        rec.write("V1", signal=stop["sig"], t_signal=stop["t"], deadman=stop["sig"] is None, kernels=n)
    del buf
    torch.cuda.empty_cache()
    torch.cuda.synchronize()
    rec.write("E6-release", note="context still open in this process until exit; post-exit idle is not "
              "observable in-job (ruling item 2)", reading=card_reading(uuid))
    rc = 0 if mode == "entry" or stop["sig"] is not None else 4
    signal.setitimer(signal.ITIMER_REAL, 0)
    rec.write("EXIT", rc=rc, elapsed=time.time() - t_start)
    return rc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mode", choices=("entry", "vacate"))
    ap.add_argument("--out", default="a100q_out")
    ap.add_argument("--deadman-claim-s", type=float, default=DEADMAN_CLAIM_S)
    a = ap.parse_args(argv)
    return run(a.mode, a.out, os.environ.get("_CONDOR_JOB_AD"), os.environ.get("_CONDOR_MACHINE_AD"),
               a.deadman_claim_s)


if __name__ == "__main__":
    sys.exit(main())
