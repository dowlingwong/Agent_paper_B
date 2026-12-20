"""§4F per-card all-user busy evidence for the lane binder (compute/20261219-75 add. 78). Inactive.

``b4f_busy_probe.sh`` is the pinned producer: its SHA-256 is the ``LaneBinder.probe_sha256``
frozen in stage record 8h r3, and ``b4f_lane.PinnedProbe`` checks it on every call. ``parse``
turns its output into the rows ``b4f_lane.choose`` reads, for every UUID of the frozen ordered
set, and refuses (``ValueError``, so the binder holds) on anything incomplete, ambiguous or
inconsistent. ``run_local`` executes the script on the launch host (the §4F launcher runs on Ada)
with a hard timeout below ``MAX_PROBE_DURATION_S``.

Row fields (all ``int``, card idle only when all are 0):

* ``processes``: distinct PIDs of any user on the card (compute apps and the ``-q -d PIDS`` list);
* ``contexts``: process entries of any type (C, G, C+G) on the card in ``-q -d PIDS``;
* ``excess_memory_bytes``: ``memory.used`` above the frozen idle baseline, in bytes;
* ``leases``: registry entries ``<uuid>.<suffix>`` naming the card;
* ``utilization``: ``utilization.gpu`` in percent.

``mapping_verified`` is true only when the card's index and PCI bus id equal the frozen inventory
(``reports/20261220-ada/inventory-0052.txt``, SHA-256 840c9e8b…). Candidates frozen in 8h r3:
``FROZEN_INVENTORY``, ``IDLE_MEMORY_MIB`` (5 MiB, the idle reading of cards 6 and 7 at 00:52 CET),
the registry path in the script, and the script digest.
"""
from __future__ import annotations

import re
import subprocess

from r1.c3 import b4f_lane as L

# Frozen order 5, 6, 7, 4 (add. 67 fallback rule); uuid -> (index, pci.bus_id).
FROZEN_INVENTORY = {
    "GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d": (5, "00000000:A1:00.0"),
    "GPU-3b36edea-1a09-a37e-aa42-8277c7319e77": (6, "00000000:C1:00.0"),
    "GPU-3719bd35-06de-4674-7c7a-e56136fed589": (7, "00000000:E1:00.0"),
    "GPU-379470db-a02e-893a-57a0-71b119173890": (4, "00000000:81:00.0"),
}
FROZEN_ORDER = tuple(FROZEN_INVENTORY)
IDLE_MEMORY_MIB = 5
MIB = 1 << 20
SECTIONS = ("GPUS", "APPS", "PIDS", "LEASES")
_UUID = re.compile(L._UUID)
_BUS = re.compile(r"[0-9A-F]{8}:[0-9A-F]{2}:[0-9A-F]{2}\.[0-9A-F]")
_PIDS_GPU = re.compile(r"GPU ([0-9A-Fa-f]{8}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}\.[0-9A-Fa-f])")
_PIDS_PID = re.compile(r"\s+Process ID\s+:\s+(\d+)")


def _refuse(why):
    raise ValueError(f"§4F busy probe: {why}")


def _int(text, what):
    text = text.strip()
    if not re.fullmatch(r"\d+", text):
        _refuse(f"{what} is not a non-negative integer: {text!r}")
    return int(text)


def _sections(output: bytes) -> dict[str, list[str]]:
    if type(output) is not bytes:
        _refuse("output must be bytes")
    try:
        lines = output.decode("ascii").splitlines()
    except UnicodeDecodeError:
        _refuse("output is not ASCII")
    if not lines or lines[-1] != "END_PROBE":
        _refuse("output is truncated (no END_PROBE)")
    out: dict[str, list[str]] = {}
    i = 0
    for name in SECTIONS:
        if i >= len(lines) or lines[i] != f"BEGIN_{name}":
            _refuse(f"section {name} missing or out of order")
        try:
            j = lines.index(f"END_{name}", i + 1)
        except ValueError:
            _refuse(f"section {name} not closed")
        out[name] = lines[i + 1:j]
        i = j + 1
    if lines[i:] != ["END_PROBE"]:
        _refuse("unexpected output after the sections")
    return out


def parse(output: bytes, *, inventory=None, idle_memory_mib=IDLE_MEMORY_MIB) -> dict[str, dict]:
    """Rows for every UUID of the frozen inventory; refuse on any doubt."""
    inventory = dict(FROZEN_INVENTORY if inventory is None else inventory)
    if type(idle_memory_mib) is not int or idle_memory_mib < 0:
        _refuse("idle memory baseline must be a non-negative int")
    sec = _sections(output)
    gpus: dict[str, dict] = {}
    buses: dict[str, str] = {}
    for line in sec["GPUS"]:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 5:
            _refuse(f"gpu row has {len(parts)} fields: {line!r}")
        index, uuid, bus, used, util = parts
        if not _UUID.fullmatch(uuid) or not _BUS.fullmatch(bus):
            _refuse(f"gpu row identity malformed: {line!r}")
        if uuid in gpus or bus in buses:
            _refuse(f"duplicate gpu {uuid} / {bus}")
        gpus[uuid] = {"index": _int(index, "index"), "bus": bus,
                      "used_mib": _int(used, "memory.used"),
                      "utilization": _int(util, "utilization.gpu")}
        buses[bus] = uuid
    if not gpus:
        _refuse("no gpu rows")
    pids: dict[str, set[int]] = {u: set() for u in gpus}
    for line in sec["APPS"]:
        if not line.strip() or line.strip() == "No running processes found":
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 2 or parts[0] not in gpus:
            _refuse(f"compute app row names no listed gpu: {line!r}")
        pids[parts[0]].add(_int(parts[1], "pid"))
    contexts = {u: 0 for u in gpus}
    seen_bus: set[str] = set()
    current = None
    for line in sec["PIDS"]:
        m = _PIDS_GPU.fullmatch(line.rstrip())
        if m:
            bus = m.group(1).upper()
            if bus not in buses or bus in seen_bus:
                _refuse(f"PIDS block for unknown or repeated bus {bus}")
            seen_bus.add(bus)
            current = buses[bus]
            continue
        m = _PIDS_PID.fullmatch(line.rstrip())
        if m is None and "Process ID" in line:  # e.g. "Process ID : N/A" (add. 80 R7)
            _refuse(f"unparseable PIDS process line: {line!r}")
        if m:
            if current is None:
                _refuse("process entry before any gpu block")
            contexts[current] += 1
            pids[current].add(int(m.group(1)))
    if seen_bus != set(buses):
        _refuse(f"PIDS blocks missing for {sorted(set(buses) - seen_bus)}")
    leases = {u: 0 for u in gpus}
    for name in sec["LEASES"]:
        uuid, dot, suffix = name.partition(".")
        if uuid not in gpus or not dot or not suffix or "/" in suffix:
            _refuse(f"lease registry entry not of the form <listed uuid>.<suffix>: {name!r}")
        leases[uuid] += 1
    rows: dict[str, dict] = {}
    for uuid, (index, bus) in inventory.items():
        g = gpus.get(uuid)
        if g is None:
            _refuse(f"frozen card {uuid} is not listed")
        rows[uuid] = {
            "uuid": uuid,
            "mapping_verified": g["index"] == index and g["bus"] == bus,
            "processes": len(pids[uuid]),
            "contexts": contexts[uuid],
            "excess_memory_bytes": max(0, g["used_mib"] - idle_memory_mib) * MIB,
            "leases": leases[uuid],
            "utilization": g["utilization"],
        }
    return rows


def run_local(script_bytes: bytes, *, timeout_s: float = L.MAX_PROBE_DURATION_S - 5.0) -> bytes:
    """Run the pinned script on this host (the launch host); non-zero exit or timeout refuses."""
    try:
        proc = subprocess.run(["bash", "-s"], input=script_bytes, capture_output=True,
                              timeout=timeout_s, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
    except (OSError, subprocess.SubprocessError) as exc:
        _refuse(f"probe did not run: {type(exc).__name__}: {exc}")
    if proc.returncode != 0:
        _refuse(f"probe exited {proc.returncode}: {proc.stderr[-200:]!r}")
    return proc.stdout
