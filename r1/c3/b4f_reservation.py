"""§4F reservation admission guard (compute/20261219-75 add. 122 B; Science ruling 20261220-4f-ada-reservation-draft
item 6). Inactive until Local accepts it and a launch configuration names a reservation.

The lane binder keeps its first-idle order (``b4f_lane.choose``, frozen order 5 -> 6 -> 7 -> 4). This guard does not
filter that order and never picks a card. It only refuses: under the lane lock in ``LaneSession.acquire``, the UUID
the binder selected must be the UUID of the **active reservation**, with a matching PCI address, device minor and
actual worker binding, before the card is used. Anything else is a ``ReservationStop``:

* ``before_lease(uuid)`` runs after ``LaneBinder.entry`` returned a UUID and **before** the lane marker and the lease
  exist. It re-reads the reservation record (digest pinned in the launch configuration; missing, altered, not yet
  valid or expired = STOP), requires ``uuid == reservation.uuid``, then reads the card identity fresh from three
  sources (``nvidia-smi`` query: UUID and PCI; ``nvidia-smi -q``: Minor Number; the driver's
  ``/proc/driver/nvidia/gpus/<pci>/information``: UUID, Bus Location, Device Minor) plus the device node
  ``/dev/nvidia<minor>`` (character device 195:<minor>). Every value must equal the reservation's.
* ``after_binding(uuid, services)`` runs inside the lease after the lane's GPU services started (``acquire_card``) and
  before ``acquisition`` is journaled, so before any use. The wrapper's own ``CUDA_VISIBLE_DEVICES`` and each
  service's verified ``/proc/<pid>/environ`` value must be the reserved UUID, and NVML (``nvidia-smi
  --query-compute-apps``) must show every service pid on the reserved UUID and PCI address and on no other card.
  Only rows for our own service pids are kept; nothing about other processes is recorded.

No substitution: the binder writes its binding record in ``entry`` before this guard runs, so a lane that selected a
non-reserved card stays bound to it and every later entry STOPs again. Reserving index 6 cannot make the binder skip an
idle index 5 (Science item 6): the guard has no influence on the order.

``ReservationStop`` is a ``RuntimeError``, not a ``ValueError``: it is a STOP, never a hold. Every decision (admit or
STOP) is appended, fsynced, to ``reservation_admission.jsonl`` in the lane run root.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import stat
import subprocess
import time
from pathlib import Path
from typing import Any, Callable

SCHEMA = "b4f-ada-reservation-v1"
EVIDENCE_NAME = "reservation_admission.jsonl"
NVIDIA_MAJOR = 195
MAX_IDENTITY_AGE_S = 30.0   # candidate; frozen with the receipt
COMMAND_TIMEOUT_S = 20.0
RECORD_KEYS = frozenset({"schema", "reservation_id", "uuid", "pci", "minor", "not_before", "not_after"})
_UUID = re.compile(r"GPU-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")
_PCI = re.compile(r"[0-9A-F]{8}:[0-9A-F]{2}:[0-9A-F]{2}\.[0-9A-F]")
_HEX64 = re.compile(r"[0-9a-f]{64}")
_RID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")


class ReservationStop(RuntimeError):
    """The selected card is not the active reservation, or its identity/binding is missing, stale or mismatched."""


def _stop(why: str):
    raise ReservationStop(f"§4F reservation guard: STOP: {why} (no substitution)")


def _unique(pairs):
    if len({k for k, _ in pairs}) != len(pairs):
        _stop("reservation record has a duplicate key")
    return dict(pairs)


def _bad_constant(name):
    _stop(f"reservation record has a non-finite constant {name}")


def norm_pci(text: str) -> str:
    """``0000:a1:00.0`` / ``00000000:A1:00.0`` -> ``00000000:A1:00.0`` (nvidia-smi form)."""
    m = re.fullmatch(r"([0-9A-Fa-f]{4,8}):([0-9A-Fa-f]{2}):([0-9A-Fa-f]{2})\.([0-9A-Fa-f])", text.strip())
    if not m:
        _stop(f"unparsable PCI address {text!r}")
    return f"{int(m.group(1), 16):08X}:{m.group(2).upper()}:{m.group(3).upper()}.{m.group(4).upper()}"


def driver_pci(pci: str) -> str:
    """The driver/sysfs form ``0000:a1:00.0`` of an nvidia-smi PCI address."""
    p = norm_pci(pci)
    return f"{p[4:8].lower()}:{p[9:11].lower()}:{p[12:14].lower()}.{p[15].lower()}"


def load_reservation(path, sha256: str, *, now: float, need_until: float | None = None) -> dict:
    """The active reservation: the record at ``path`` with exactly the pinned digest, valid at ``now`` and, when
    ``need_until`` is given, still valid then. Anything else is a STOP."""
    if type(sha256) is not str or not _HEX64.fullmatch(sha256):
        _stop("reservation digest must be a SHA-256")
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        _stop(f"reservation record missing or unreadable: {exc!r}")
    if hashlib.sha256(raw).hexdigest() != sha256:
        _stop("reservation record differs from the pinned digest")
    try:
        rec = json.loads(raw, object_pairs_hook=_unique, parse_constant=_bad_constant)
    except (json.JSONDecodeError, UnicodeDecodeError):
        _stop("reservation record unreadable")
    if type(rec) is not dict or set(rec) != RECORD_KEYS or rec["schema"] != SCHEMA:
        _stop("reservation record schema")
    if type(rec["reservation_id"]) is not str or not _RID.fullmatch(rec["reservation_id"]):
        _stop("reservation id")
    if type(rec["uuid"]) is not str or not _UUID.fullmatch(rec["uuid"]):
        _stop("reservation UUID must be a physical GPU UUID")
    if type(rec["pci"]) is not str or not _PCI.fullmatch(rec["pci"]):
        _stop("reservation PCI address must be in the nvidia-smi form 00000000:BB:DD.F")
    if type(rec["minor"]) is not int or not 0 <= rec["minor"] <= 255:
        _stop("reservation device minor")
    for k in ("not_before", "not_after"):
        if type(rec[k]) not in (int, float) or not math.isfinite(rec[k]):
            _stop(f"reservation {k} must be a finite epoch time")
    if not rec["not_before"] < rec["not_after"]:
        _stop("reservation window is empty")
    if type(now) is not float or not math.isfinite(now):
        _stop("clock returned a non-finite or non-float time")
    if now < rec["not_before"]:
        _stop("reservation not yet active")
    if now >= rec["not_after"]:
        _stop("reservation expired (stale)")
    if need_until is not None and not need_until <= rec["not_after"]:
        _stop(f"reservation ends before the protected interval ({need_until!r} > {rec['not_after']!r})")
    return rec


# -- identity readers (injected in tests; production runs them on Ada) ----------------------------------------
def _run(argv: list[str]) -> str:
    out = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=COMMAND_TIMEOUT_S,
                         check=False)
    if out.returncode != 0:
        _stop(f"{argv[0]} exited {out.returncode}")
    try:
        return out.stdout.decode("ascii")
    except UnicodeDecodeError:
        _stop(f"{argv[0]} output is not ASCII")


def parse_query(text: str, uuid: str) -> dict:
    """``nvidia-smi --query-gpu=uuid,pci.bus_id --format=csv,noheader -i <uuid>`` -> one row (uuid, pci)."""
    rows = [ln for ln in text.splitlines() if ln.strip()]
    if len(rows) != 1:
        _stop(f"nvidia-smi query returned {len(rows)} rows for {uuid}")
    parts = [p.strip() for p in rows[0].split(",")]
    if len(parts) != 2:
        _stop("nvidia-smi query row malformed")
    return {"uuid": parts[0], "pci": norm_pci(parts[1])}


def parse_smi_q(text: str) -> dict:
    """``nvidia-smi -q -i <uuid>``: exactly one GPU block with its UUID and Minor Number."""
    heads = re.findall(r"^GPU ([0-9A-Fa-f]{8}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}\.[0-9A-Fa-f])\s*$", text, re.M)
    uuids = re.findall(r"^\s+GPU UUID\s+:\s+(\S+)\s*$", text, re.M)
    minors = re.findall(r"^\s+Minor Number\s+:\s+(\d+)\s*$", text, re.M)
    if len(heads) != 1 or len(uuids) != 1 or len(minors) != 1:
        _stop("nvidia-smi -q must name exactly one GPU with one UUID and one Minor Number")
    return {"pci": norm_pci(heads[0]), "uuid": uuids[0], "minor": int(minors[0])}


def parse_driver_info(text: str) -> dict:
    """``/proc/driver/nvidia/gpus/<pci>/information``: GPU UUID, Bus Location, Device Minor."""
    def one(key):
        vals = re.findall(rf"^{key}:\s+(\S+)\s*$", text, re.M)
        if len(vals) != 1:
            _stop(f"driver information lacks exactly one {key!r}")
        return vals[0]
    minor = one("Device Minor")
    if not minor.isdigit():
        _stop("driver Device Minor is not an integer")
    return {"uuid": one("GPU UUID"), "pci": norm_pci(one("Bus Location")), "minor": int(minor)}


def read_identity(uuid: str, pci: str, *, run: Callable[[list[str]], str] = _run,
                  read_text: Callable[[str], str] = lambda p: Path(p).read_text("ascii"),
                  stat_node: Callable[[str], os.stat_result] = os.stat) -> dict:
    """Three independent identity sources plus the device node, read now. Values are reported, not judged."""
    q = parse_query(run(["nvidia-smi", "--query-gpu=uuid,pci.bus_id", "--format=csv,noheader", "-i", uuid]), uuid)
    s = parse_smi_q(run(["nvidia-smi", "-q", "-i", uuid]))
    d = parse_driver_info(read_text(f"/proc/driver/nvidia/gpus/{driver_pci(pci)}/information"))
    node = f"/dev/nvidia{s['minor']}"
    try:
        st = stat_node(node)
    except OSError as exc:
        _stop(f"device node {node} unreadable: {exc!r}")
    return {"query": q, "smi_q": s, "driver": d, "node": {
        "path": node, "char": stat.S_ISCHR(st.st_mode),
        "major": os.major(st.st_rdev), "minor": os.minor(st.st_rdev)}}


def parse_compute_apps(text: str, pids) -> list[dict]:
    """``nvidia-smi --query-compute-apps=pid,gpu_uuid,gpu_bus_id --format=csv,noheader``: rows of our pids only."""
    want = {int(p) for p in pids}
    rows = []
    for ln in text.splitlines():
        if not ln.strip() or ln.strip().startswith("No running"):
            continue
        parts = [p.strip() for p in ln.split(",")]
        if len(parts) != 3 or not parts[0].isdigit():
            _stop("compute-apps row malformed")
        pid = int(parts[0])
        if pid in want:
            rows.append({"pid": pid, "uuid": parts[1], "pci": norm_pci(parts[2])})
    return rows


def read_compute_apps(pids, *, run: Callable[[list[str]], str] = _run) -> list[dict]:
    return parse_compute_apps(run(["nvidia-smi", "--query-compute-apps=pid,gpu_uuid,gpu_bus_id",
                                   "--format=csv,noheader"]), pids)


# -- the guard ---------------------------------------------------------------------------------------------------
class AdmissionGuard:
    """Bound to one lane run root and one pinned reservation record. Production builds it with the defaults."""

    def __init__(self, path, sha256: str, *, run_root, need_until: float | None = None,
                 clock: Callable[[], float] = time.time,
                 identity: Callable[[str, str], dict] | None = None,
                 compute_apps: Callable[[Any], list[dict]] | None = None,
                 environ: Callable[[], Any] | None = None):
        if type(sha256) is not str or not _HEX64.fullmatch(sha256):
            _stop("reservation digest must be a SHA-256")
        if not os.path.isabs(str(path)):
            _stop("reservation record path must be absolute")
        self.path, self.sha256, self.need_until = Path(path), sha256, need_until
        self.run_root = Path(run_root)
        self._clock = clock
        self._identity = identity or read_identity
        self._apps = compute_apps or read_compute_apps
        self._environ = environ or (lambda: os.environ)
        self.reservation: dict | None = None
        self.admitted_uuid: str | None = None

    def _now(self) -> float:
        t = self._clock()
        if type(t) is not float or not math.isfinite(t):
            _stop("clock returned a non-finite or non-float time")
        return t

    def _evidence(self, step: str, ok: bool, **fields) -> None:
        line = json.dumps(dict(fields, step=step, ok=ok, at=self._now(), reservation_sha256=self.sha256),
                          sort_keys=True, separators=(",", ":"), allow_nan=False, default=str).encode() + b"\n"
        path = self.run_root / EVIDENCE_NAME
        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            if os.write(fd, line) != len(line):
                raise ReservationStop("§4F reservation guard: short evidence write")
            os.fsync(fd)
        finally:
            os.close(fd)

    def _guarded(self, step: str, body: Callable[[], dict], **ctx) -> dict:
        try:
            out = body()
        except ReservationStop as exc:
            self._evidence(step, False, reason=str(exc), **ctx)
            raise
        except Exception as exc:  # any other failure while checking is a missing identity: STOP
            self._evidence(step, False, reason=repr(exc), **ctx)
            raise ReservationStop(f"§4F reservation guard: STOP: {step} could not be verified: {exc!r} "
                                  f"(no substitution)") from exc
        self._evidence(step, True, **ctx, **out)
        return out

    def before_lease(self, uuid: str) -> dict:
        """Under the lane lock, after ``LaneBinder.entry`` selected ``uuid``, before the marker and the lease."""
        def body():
            now = self._now()
            res = load_reservation(self.path, self.sha256, now=now, need_until=self.need_until)
            if uuid != res["uuid"]:
                _stop(f"selected card {uuid} is not the reserved card {res['uuid']}")
            t0 = self._now()
            ident = self._identity(res["uuid"], res["pci"])
            t1 = self._now()
            if not 0.0 <= t1 - t0 <= MAX_IDENTITY_AGE_S:
                _stop(f"identity reading took {t1 - t0!r} s (stale)")
            q, s, d, n = ident["query"], ident["smi_q"], ident["driver"], ident["node"]
            for src, row in (("nvidia-smi query", q), ("nvidia-smi -q", s), ("driver information", d)):
                if row["uuid"] != res["uuid"]:
                    _stop(f"{src} UUID {row['uuid']} differs from the reservation")
                if row["pci"] != res["pci"]:
                    _stop(f"{src} PCI {row['pci']} differs from the reservation {res['pci']}")
            for src, minor in (("nvidia-smi -q", s["minor"]), ("driver information", d["minor"])):
                if minor != res["minor"]:
                    _stop(f"{src} device minor {minor} differs from the reservation {res['minor']}")
            if (n["char"] is not True or n["major"] != NVIDIA_MAJOR or n["minor"] != res["minor"]
                    or n["path"] != f"/dev/nvidia{res['minor']}"):
                _stop(f"device node {n['path']} is not character device {NVIDIA_MAJOR}:{res['minor']}")
            self.reservation, self.admitted_uuid = res, uuid
            return {"reservation_id": res["reservation_id"], "uuid": uuid, "pci": res["pci"],
                    "minor": res["minor"], "identity": ident, "identity_read_s": t1 - t0}
        return self._guarded("before_lease", body, selected_uuid=uuid)

    def after_binding(self, uuid: str, services) -> dict:
        """Inside the lease, after the GPU services started, before ``acquisition`` is journaled (before use)."""
        def body():
            if self.reservation is None or self.admitted_uuid != uuid:
                _stop("worker binding checked without a before_lease admission of this card")
            res = load_reservation(self.path, self.sha256, now=self._now(), need_until=self.need_until)
            if res != self.reservation:
                _stop("reservation record changed between selection and binding")
            env = self._environ().get("CUDA_VISIBLE_DEVICES")
            if env != res["uuid"]:
                _stop(f"wrapper CUDA_VISIBLE_DEVICES {env!r} is not the reserved UUID")
            if services is None:
                _stop("no lane services: the worker binding cannot be observed")
            started = services.record().get("started") or []
            if not started:
                _stop("no started lane service: the worker binding cannot be observed")
            for row in started:
                if (row.get("environ_cuda_visible_devices") != res["uuid"]
                        or row.get("environ_check") != "exactly_bound_uuid"):
                    _stop(f"service {row.get('name')!r} environment is not bound to the reserved UUID")
            pids = sorted({int(row["pid"]) for row in started})
            apps = self._apps(pids)
            for pid in pids:
                mine = [a for a in apps if a["pid"] == pid]
                if not mine:
                    _stop(f"service pid {pid} has no NVML context: actual binding not observed")
                for a in mine:
                    if a["uuid"] != res["uuid"] or a["pci"] != res["pci"]:
                        _stop(f"service pid {pid} runs on {a['uuid']} {a['pci']}, not the reserved card")
            return {"uuid": uuid, "pids": pids, "nvml": apps}
        return self._guarded("after_binding", body, selected_uuid=uuid)


def from_config(cfg, *, run_root, need_until: float | None = None) -> AdmissionGuard | None:
    """``launch_config["reservation"] = {"path": <absolute>, "sha256": <hex>}`` -> guard; absent -> ``None``."""
    if cfg is None:
        return None
    if not isinstance(cfg, dict) or set(cfg) != {"path", "sha256"}:
        _stop("launch_config reservation must be exactly {path, sha256}")
    return AdmissionGuard(cfg["path"], cfg["sha256"], run_root=run_root, need_until=need_until)
