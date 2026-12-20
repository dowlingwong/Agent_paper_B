"""§4F lane wiring on the launch path (compute/20261219-75 addendum 80 C1, C2). Inactive until launch.

The launcher never picks a card itself. For each unit it opens a ``LaneSession`` and calls
``acquire``, which, under the exclusive lane lock:

1. runs ``LaneBinder.entry`` with the pinned producer ``PinnedProbe(b4f_busy_probe.sh,
   PROBE_SHA256, b4f_busy.run_local, b4f_busy.parse)``; the binder is built with the same
   ``execute``/``parse`` objects, so any other producer is refused by identity;
2. on ``None`` holds (no acquisition, nothing written);
3. otherwise creates the lease-registry entry ``<uuid>.<lane_id>`` (exclusive create, fsynced),
   which every other lane's probe then counts as busy, and journals ``acquisition``.

``campaign_start`` and ``release`` journal the matching events; ``release`` removes the registry
entry only after the runner confirmed the card release. Every call holds the lane lock.

``first_k`` (C2) is refused not only by the lane journal but also when the runner's durable records
show a start for the lane (``durable_starts``): a registry entry for the lane, a non-empty attempts
directory, or another directory under the lanes parent carrying this lane id (a moved or copied
run root). The submit host additionally checks the compute journal (``journal_starts``).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from r1.c3 import b4f_busy as B
from r1.c3 import b4f_lane as L

ADA_ROOT = Path("/data1/zli538/paperbc_ada_20261219/b4f")
LANES_PARENT = ADA_ROOT / "lanes"                    # frozen in 8h r3 (exists, empty, mode 700)
REGISTRY = ADA_ROOT / "leases"                       # = the registry listed by b4f_busy_probe.sh
PROBE_SCRIPT = Path(__file__).with_name("b4f_busy_probe.sh")
PROBE_SHA256 = "3085c2790927e63e8b98ba68a7c43bdf2e82c29921f344cf4278400ae32f0aab"
ATTEMPTS_NAME = "attempts"


def _refuse(why):
    raise ValueError(f"§4F lane launch: {why}")


def production_probe() -> L.PinnedProbe:
    return L.PinnedProbe(PROBE_SCRIPT, PROBE_SHA256, B.run_local, B.parse)


def run_root(lane_id: str, lanes_parent: Path = LANES_PARENT) -> Path:
    if type(lane_id) is not str or not L._LANE.fullmatch(lane_id) or lane_id in (".", ".."):
        _refuse("lane id")
    return Path(lanes_parent) / lane_id


def durable_starts(lane_id: str, *, lanes_parent: Path = LANES_PARENT,
                   registry: Path = REGISTRY) -> list[str]:
    """Evidence that this lane has started before (C2). Unreadable roots count as evidence."""
    found: list[str] = []
    root = run_root(lane_id, lanes_parent)
    try:
        for name in sorted(os.listdir(registry)):
            if name.partition(".")[2].split(".")[0] == lane_id:
                found.append(f"registry:{name}")
    except FileNotFoundError:
        found.append(f"registry missing:{registry}")
    except OSError as exc:
        found.append(f"registry unreadable:{exc!r}")
    attempts = root / ATTEMPTS_NAME
    if attempts.exists():
        try:
            entries = sorted(os.listdir(attempts))
        except OSError as exc:
            entries = [f"unreadable:{exc!r}"]
        found += [f"attempt:{e}" for e in entries]
    try:
        for name in sorted(os.listdir(lanes_parent)):
            if name != lane_id and name.startswith(lane_id):
                found.append(f"lanes_parent:{name}")
    except OSError as exc:
        found.append(f"lanes parent unreadable:{exc!r}")
    return found


def journal_starts(round_json: Path, lane_id: str) -> list[dict]:
    """Submit-host check: compute-journal intents whose stable key names this lane (C2)."""
    data = json.loads(Path(round_json).read_text())
    return [i for i in data.get("intents", []) if lane_id in str(i.get("key", ""))]


def production_binder(lane_id: str, *, lanes_parent: Path = LANES_PARENT,
                      registry: Path = REGISTRY, clock=None) -> L.LaneBinder:
    kwargs = {} if clock is None else {"clock": clock}
    return L.LaneBinder(run_root(lane_id, lanes_parent), list(B.FROZEN_ORDER), lane_id=lane_id,
                        probe_sha256=PROBE_SHA256, execute=B.run_local, parse=B.parse,
                        prior_starts=lambda: durable_starts(lane_id, lanes_parent=lanes_parent,
                                                            registry=registry),
                        **kwargs)


def _create_lease(registry: Path, uuid: str, lane_id: str, unit_id: str) -> Path:
    path = Path(registry) / f"{uuid}.{lane_id}"
    data = json.dumps({"uuid": uuid, "lane_id": lane_id, "unit_id": unit_id},
                      sort_keys=True).encode() + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, data)
        os.fsync(fd)
    finally:
        os.close(fd)
    L._fsync_dir(Path(registry))
    return path


class LaneSession:
    """One lane on the launch path. ``binder`` and ``probe`` come from the production factories;
    tests inject both (with their own execute/parse bound by identity in the binder)."""

    def __init__(self, binder: L.LaneBinder, probe: L.PinnedProbe, *, registry: Path = REGISTRY):
        if type(binder) is not L.LaneBinder or type(probe) is not L.PinnedProbe:
            _refuse("binder and probe must be the pinned types")
        self.binder, self.probe, self.registry = binder, probe, Path(registry)
        self.uuid: str | None = None
        self.lease: Path | None = None

    @property
    def attempts_root(self) -> Path:
        return self.binder.dir / ATTEMPTS_NAME

    def acquire(self, unit_id: str, acquire_card=None):
        """Bound UUID with the card acquired and journaled, or ``None`` (hold)."""
        if self.uuid is not None:
            _refuse("lane session already holds a card")
        with self.binder.locked():
            u = self.binder.entry(self.probe)
            if u is None:
                return None
            self.lease = _create_lease(self.registry, u, self.binder.lane_id, unit_id)
            try:
                if acquire_card is not None:
                    acquire_card(u)
                self.binder.note("acquisition", u, unit_id=unit_id, lease=self.lease.name)
            except BaseException:
                self.lease.unlink()  # nothing was started on the card
                L._fsync_dir(self.registry)
                self.lease = None
                raise
            self.uuid = u
        return u

    def campaign_start(self, campaign_id: str) -> None:
        if self.uuid is None:
            _refuse("campaign start without an acquired card")
        with self.binder.locked():
            self.binder.note("campaign_start", self.uuid, campaign_id=campaign_id)

    def release(self, unit_id: str, release_result=None) -> None:
        """After the runner confirmed the card release: journal it, then drop the lease entry."""
        if self.uuid is None or self.lease is None:
            _refuse("release without an acquired card")
        with self.binder.locked():
            self.binder.note("release", self.uuid, unit_id=unit_id,
                             released=bool((release_result or {}).get("released", True)))
            self.lease.unlink()
            L._fsync_dir(self.registry)
        self.uuid, self.lease = None, None
