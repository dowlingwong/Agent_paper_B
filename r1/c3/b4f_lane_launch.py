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
directory, another directory under the lanes parent carrying this lane id (a moved or copied
run root), or the lane's durable marker (add. 82 C8). The submit host may additionally check the
compute journal (``journal_starts``); nothing depends on it.

Add. 82 C8: at every acquisition, under the lane lock and before the lease exists, one line is
appended (fsynced) to ``<registry parent>/lane-markers/<lane_id>`` (production:
``b4f/lane-markers/<lane_id>``). The marker sits outside the run root, is append-only and is never
removed by any code; its existence is start evidence, so a renamed or moved run root cannot reopen
``first_k``. Add. 82 C9: ``LaneSession.release`` first stops the lane's GPU services
(``b4f_lane_services``) and refuses (lease kept, card busy) unless all of them are verified stopped.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from r1.c3 import b4f_busy as B
from r1.c3 import b4f_lane as L

ADA_ROOT = Path("/data1/zli538/paperbc_ada_20261219/b4f")
LANES_PARENT = ADA_ROOT / "lanes"                    # frozen in 8h r3 (exists, empty, mode 700)
REGISTRY = ADA_ROOT / "leases"                       # = the registry listed by b4f_busy_probe.sh
MARKERS_NAME = "lane-markers"
LANE_MARKERS = ADA_ROOT / MARKERS_NAME               # add. 82 C8 = markers_dir(REGISTRY)
PROBE_SCRIPT = Path(__file__).with_name("b4f_busy_probe.sh")
PROBE_SHA256 = "3085c2790927e63e8b98ba68a7c43bdf2e82c29921f344cf4278400ae32f0aab"
ATTEMPTS_NAME = "attempts"


def markers_dir(registry: Path) -> Path:
    """The lane-marker directory sits next to the lease registry (production: b4f/lane-markers)."""
    return Path(registry).parent / MARKERS_NAME


def _refuse(why):
    raise ValueError(f"§4F lane launch: {why}")


def production_probe() -> L.PinnedProbe:
    return L.PinnedProbe(PROBE_SCRIPT, PROBE_SHA256, B.run_local, B.parse)


def run_root(lane_id: str, lanes_parent: Path = LANES_PARENT) -> Path:
    if type(lane_id) is not str or not L._LANE.fullmatch(lane_id) or lane_id in (".", ".."):
        _refuse("lane id")
    return Path(lanes_parent) / lane_id


def durable_starts(lane_id: str, *, lanes_parent: Path = LANES_PARENT,
                   registry: Path = REGISTRY, markers: Path | None = None) -> list[str]:
    """Evidence that this lane has started before (C2, C8). Unreadable roots count as evidence."""
    found: list[str] = []
    root = run_root(lane_id, lanes_parent)
    marker = (markers_dir(registry) if markers is None else Path(markers)) / lane_id
    try:
        os.lstat(marker)
        found.append(f"marker:{marker.name}")
    except FileNotFoundError:
        pass
    except OSError as exc:
        found.append(f"marker unreadable:{exc!r}")
    try:
        for name in sorted(os.listdir(registry)):
            if name.partition(".")[2] == lane_id:  # add. 82 R8: the whole suffix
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


LANES_LOCK_WAIT_S = 10.0
PROOF_PREFIX = "proof-"  # add. 107 decision point 1 (a): reserved for containment proof lanes


def lane_space_check(lane_id: str, *, proof: bool) -> None:
    """Add. 107/108 F: a proof lane id starts with ``proof-``; a production lane id may neither start with
    ``proof`` nor be a prefix of ``proof-`` (``p`` ... ``proof``: ``durable_starts`` would read every proof root
    as its own start evidence). Enforced where a card is acquired (``ensure_run_root``)."""
    if proof:
        if not lane_id.startswith(PROOF_PREFIX):
            _refuse(f"a proof lane id starts with {PROOF_PREFIX!r}: {lane_id!r}")
    elif lane_id.startswith("proof") or PROOF_PREFIX.startswith(lane_id):
        _refuse(f"lane id {lane_id!r} is in the reserved proof space; production refuses it")


def ensure_run_root(lane_id: str, *, lanes_parent: Path = LANES_PARENT, registry: Path = REGISTRY,
                    proof: bool = False) -> dict:
    """Compute -75 add. 109 (proof-1 STOP): the lane run root is created here, for proof and production alike.

    Under the lanes-parent lock (``flock`` on the lanes-parent directory itself, so no entry is added to it):
    an existing root is never recreated (returned as is; the binder's journal and record govern it); a missing
    root is created (exclusive ``mkdir``, mode 0700, then fsync of the lanes parent) only in the first_k case,
    i.e. when ``durable_starts(lane_id)`` is empty (no marker, lease, attempts or prefix-colliding entry). A
    missing root with any start evidence is a refusal (C2, C8 unchanged). The root's own name is not start
    evidence for its lane: ``durable_starts`` counts only *other* lanes-parent entries starting with the id."""
    import fcntl
    root = run_root(lane_id, lanes_parent)
    lane_space_check(lane_id, proof=proof)
    parent = Path(lanes_parent)
    if not parent.is_dir():
        _refuse(f"lanes parent {parent} missing (frozen in 8h r3; never created here)")
    fd = os.open(parent, os.O_RDONLY)
    try:
        end = time.monotonic() + LANES_LOCK_WAIT_S
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= end:
                    _refuse("lanes-parent lock held elsewhere")
                time.sleep(0.05)
        try:
            if os.path.lexists(root):
                return {"path": str(root), "created": False}
            starts = durable_starts(lane_id, lanes_parent=parent, registry=registry)
            if starts:
                _refuse(f"lane run root missing with start evidence; refused (C2/C8): {starts[:4]!r}")
            os.mkdir(root, 0o700)
            L._fsync_dir(parent)
            return {"path": str(root), "created": True}
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def production_binder(lane_id: str, *, lanes_parent: Path = LANES_PARENT,
                      registry: Path = REGISTRY, clock=None, create_root: bool = False,
                      proof: bool = False) -> L.LaneBinder:
    """The lane binder of the launch path. ``create_root=True`` (the job wrappers that acquire a card) first
    runs ``ensure_run_root`` (add. 109) with the lane-space rule (``proof=True`` only for the containment proof
    job); read-only users (drain, release, the proof launcher's observations) never create a root."""
    if create_root:
        ensure_run_root(lane_id, lanes_parent=lanes_parent, registry=registry, proof=proof)
    kwargs = {} if clock is None else {"clock": clock}
    return L.LaneBinder(run_root(lane_id, lanes_parent), list(B.FROZEN_ORDER), lane_id=lane_id,
                        probe_sha256=PROBE_SHA256, execute=B.run_local, parse=B.parse,
                        prior_starts=lambda: durable_starts(lane_id, lanes_parent=lanes_parent,
                                                            registry=registry),
                        **kwargs)


def _append_marker(markers: Path, lane_id: str, uuid: str, unit_id: str) -> Path:
    """Add. 82 C8: append-only, fsynced start marker outside the run root; never removed."""
    markers = Path(markers)
    try:
        markers.mkdir(mode=0o700)
        L._fsync_dir(markers.parent)
    except FileExistsError:
        pass
    path = markers / lane_id
    created = not path.exists()
    line = json.dumps({"lane_id": lane_id, "uuid": uuid, "unit_id": unit_id, "at": time.time()},
                      sort_keys=True, separators=(",", ":")).encode() + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        if os.write(fd, line) != len(line):
            _refuse("short lane-marker write")
        os.fsync(fd)
    finally:
        os.close(fd)
    if created:
        L._fsync_dir(markers)
    return path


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


DRAIN_FIELDS = ("processes", "contexts", "excess_memory_bytes", "utilization")  # not "leases"


def drained(binder: L.LaneBinder, probe: L.PinnedProbe) -> dict:
    """Add. 92 item 3, the settlement drain check: the lane's bound card shows no process, context,
    memory above the idle baseline or utilization. Its own lease still exists (release comes after
    the drain), so ``leases`` is reported, not tested. Read-only; refuses before K."""
    u = binder.bound()
    if u is None:
        _refuse("drain check before the lane is bound")
    rows = probe()
    row = rows.get(u)
    if row is None or row.get("uuid") != u or row.get("mapping_verified") is not True:
        _refuse("bound card missing or unverified in the probe")
    values = {k: row[k] for k in DRAIN_FIELDS + ("leases",)}
    if any(type(values[k]) is not int or values[k] < 0 for k in values):
        _refuse("incomplete probe")
    return {"uuid": u, "drained": not any(values[k] for k in DRAIN_FIELDS), "row": values,
            "probe_sha256": probe.producer_sha256}


def settle_release(binder: L.LaneBinder, unit_id: str, *, registry: Path = REGISTRY,
                   stop_services=None) -> dict:
    """Add. 92 item 3, the settlement release (the job may be dead): stop the unit's lane services
    from their durable record, then journal the release and drop exactly this unit's lease entry.

    Refuses (lease kept, card stays busy) when a service is not verified stopped, the lease entry is
    missing or names another unit, or the lane is not bound to that card."""
    u = binder.bound()
    if u is None:
        _refuse("release before the lane is bound")
    lease = Path(registry) / f"{u}.{binder.lane_id}"
    try:
        body = json.loads(lease.read_bytes())
    except FileNotFoundError:
        _refuse(f"no lease entry {lease.name} to release")
    if body != {"uuid": u, "lane_id": binder.lane_id, "unit_id": unit_id}:
        _refuse(f"lease entry {lease.name} does not name unit {unit_id}")
    services = None
    if stop_services is not None:
        services = stop_services()
        if not services.get("all_stopped"):
            _refuse("a lane service is not verified stopped; the lease stays")
    with binder.locked():
        binder.note("release", u, unit_id=unit_id, released=True, by="containment_settlement")
        lease.unlink()
        L._fsync_dir(Path(registry))
    return {"uuid": u, "unit_id": unit_id, "lease": lease.name, "released": True, "services": services}


class LaneSession:
    """One lane on the launch path. ``binder`` and ``probe`` come from the production factories;
    tests inject both (with their own execute/parse bound by identity in the binder)."""

    def __init__(self, binder: L.LaneBinder, probe: L.PinnedProbe, *, registry: Path = REGISTRY,
                 markers: Path | None = None):
        if type(binder) is not L.LaneBinder or type(probe) is not L.PinnedProbe:
            _refuse("binder and probe must be the pinned types")
        self.binder, self.probe, self.registry = binder, probe, Path(registry)
        self.markers = markers_dir(registry) if markers is None else Path(markers)
        self.uuid: str | None = None
        self.lease: Path | None = None
        self.services = None  # add. 82 C9: set by the job wrapper (b4f_lane_services.LaneServices)

    @property
    def attempts_root(self) -> Path:
        return self.binder.dir / ATTEMPTS_NAME

    def acquire(self, unit_id: str, acquire_card=None, admission=None):
        """Bound UUID with the card acquired and journaled, or ``None`` (hold).

        Add. 122 B: ``admission`` (a ``b4f_reservation.AdmissionGuard``; ``None`` = inactive) checks the selected
        UUID against the active reservation before the marker and the lease, and the actual worker binding after
        ``acquire_card`` and before ``acquisition`` is journaled. Its ``ReservationStop`` propagates (STOP, not a
        hold); after the lease exists the usual cleanup runs (services stopped, lease removed)."""
        if self.uuid is not None:
            _refuse("lane session already holds a card")
        with self.binder.locked():
            u = self.binder.entry(self.probe)
            if u is None:
                return None
            if admission is not None:
                admission.before_lease(u)  # no marker, no lease for a non-reserved card
            _append_marker(self.markers, self.binder.lane_id, u, unit_id)  # C8: before the lease
            self.lease = _create_lease(self.registry, u, self.binder.lane_id, unit_id)
            try:
                if acquire_card is not None:
                    acquire_card(u)
                if admission is not None:
                    admission.after_binding(u, self.services)
                self.binder.note("acquisition", u, unit_id=unit_id, lease=self.lease.name)
            except BaseException:
                if self.services is not None:
                    # add. 82 C9: no service outlives the lease. Stop and verify whatever was
                    # started (a no-op if nothing runs); if that fails, the lease stays (card busy).
                    self.services.stop()
                self.lease.unlink()  # nothing runs on the card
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
        if self.services is not None:
            # add. 82 C9: every GPU service of the unit is stopped and verified gone before the
            # release is journaled; any failure raises and leaves the lease (card stays busy).
            self.services.stop()
        with self.binder.locked():
            self.binder.note("release", self.uuid, unit_id=unit_id,
                             released=bool((release_result or {}).get("released", True)))
            self.lease.unlink()
            L._fsync_dir(self.registry)
        self.uuid, self.lease = None, None
