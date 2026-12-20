"""§4F reservation admission guard (compute/20261219-75 add. 122 B; Science ruling item 6). CPU only.

Matching and mismatch paths through the real ``LaneSession.acquire`` and ``LaneBinder`` (temporary lanes parent and
registry, canned busy-probe output, injected identity/NVML readers). No device, lease or remote host is touched.
Identity texts are the formats captured read-only on Ada on 20 Dec (``reports/20261220-75-121-ada-reservation``).
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import b4f_busy as B
from r1.c3 import b4f_lane as L
from r1.c3 import b4f_lane_launch as LL
from r1.c3 import b4f_reservation as RES
from r1.tests.test_b4f_busy import U, output
from r1.tests.test_b4f_lane_launch import Clock, Feed

CARD = {5: ("GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d", "00000000:A1:00.0", 7),
        6: ("GPU-3b36edea-1a09-a37e-aa42-8277c7319e77", "00000000:C1:00.0", 5)}
T0 = 1_000.0


def _record(tmp_path, index=5, **over):
    uuid, pci, minor = CARD[index]
    rec = {"schema": RES.SCHEMA, "reservation_id": "ada-res-w1", "uuid": uuid, "pci": pci, "minor": minor,
           "not_before": 900.0, "not_after": 5_000.0} | over
    path = tmp_path / f"reservation-{index}.json"
    raw = json.dumps(rec, sort_keys=True).encode()
    path.write_bytes(raw)
    return path, hashlib.sha256(raw).hexdigest()


def _identity(index, **over):
    """What read_identity returns for the card at ``index`` (overrides per source)."""
    uuid, pci, minor = CARD[index]
    ident = {"query": {"uuid": uuid, "pci": pci}, "smi_q": {"pci": pci, "uuid": uuid, "minor": minor},
             "driver": {"uuid": uuid, "pci": pci, "minor": minor},
             "node": {"path": f"/dev/nvidia{minor}", "char": True, "major": 195, "minor": minor}}
    for k, v in over.items():
        ident[k] = ident[k] | v
    return ident


class Services:
    """Stands in for b4f_lane_services.LaneServices after a verified start (record + stop)."""

    def __init__(self, uuid, pids=(4101, 4102)):
        self.rows = [{"name": f"svc{i}", "pid": p, "environ_cuda_visible_devices": uuid,
                      "environ_check": "exactly_bound_uuid"} for i, p in enumerate(pids)]
        self.stopped = 0

    def record(self):
        return {"started": list(self.rows)}

    def stop(self):
        self.stopped += 1
        return []


def _lane(tmp_path, feed, lane_id="proof-02c-t95-external"):
    parent, registry = tmp_path / "lanes", tmp_path / "leases"
    parent.mkdir(exist_ok=True)
    registry.mkdir(exist_ok=True)
    root = LL.run_root(lane_id, parent)
    root.mkdir(exist_ok=True)
    binder = L.LaneBinder(root, list(B.FROZEN_ORDER), lane_id=lane_id, probe_sha256=LL.PROBE_SHA256,
                          execute=feed, parse=B.parse,
                          prior_starts=lambda: LL.durable_starts(lane_id, lanes_parent=parent, registry=registry),
                          clock=Clock(T0))
    probe = L.PinnedProbe(LL.PROBE_SCRIPT, LL.PROBE_SHA256, feed, B.parse)
    return LL.LaneSession(binder, probe, registry=registry), registry


def _guard(tmp_path, session, *, res_index=5, card_index=None, apps=None, env=None, clock=None, ident=None,
           need_until=None):
    path, sha = _record(tmp_path, res_index)
    card_index = res_index if card_index is None else card_index
    uuid, pci, _ = CARD[card_index]
    calls = {"identity": 0, "apps": 0}

    def identity(u, p):
        calls["identity"] += 1
        return ident if ident is not None else _identity(card_index)

    def compute_apps(pids):
        calls["apps"] += 1
        return apps(pids) if apps is not None else [{"pid": p, "uuid": uuid, "pci": pci} for p in pids]

    g = RES.AdmissionGuard(path, sha, run_root=session.binder.dir, need_until=need_until,
                           clock=clock or Clock(T0), identity=identity, compute_apps=compute_apps,
                           environ=lambda: env if env is not None else {"CUDA_VISIBLE_DEVICES": uuid})
    return g, calls


def _acquire_card(session, uuid_box):
    def cb(u):
        uuid_box.append(u)
        session.services = Services(u)
    return cb


def _evidence(session):
    p = session.binder.dir / RES.EVIDENCE_NAME
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def _events(session):
    return [ev["event"] for ev in session.binder._read_journal()]


# ------------------------------------------------------------------------------------------- matching path
def test_matching_path_admits_reserved_first_idle_card(tmp_path):
    feed = Feed(output())  # all idle: first idle in 5 -> 6 -> 7 -> 4 is index 5 = the reservation
    session, registry = _lane(tmp_path, feed)
    g, calls = _guard(tmp_path, session, res_index=5, need_until=T0 + 120.0)
    got = []
    u = session.acquire("proof-02c-t95-external", acquire_card=_acquire_card(session, got), admission=g)
    assert u == U[5] == CARD[5][0] and got == [u]
    assert (registry / f"{u}.proof-02c-t95-external").exists()
    assert _events(session) == ["open", "bound", "acquisition"]
    ev = _evidence(session)
    assert [(e["step"], e["ok"]) for e in ev] == [("before_lease", True), ("after_binding", True)]
    assert ev[0]["minor"] == 7 and ev[0]["pci"] == "00000000:A1:00.0" and ev[1]["pids"] == [4101, 4102]
    assert calls == {"identity": 1, "apps": 1}


def test_no_admission_is_unchanged_behaviour(tmp_path):
    feed = Feed(output())
    session, registry = _lane(tmp_path, feed)
    assert session.acquire("proof-x", acquire_card=lambda u: None) == U[5]
    assert not (session.binder.dir / RES.EVIDENCE_NAME).exists()


# ------------------------------------------------------------------------------------------- mismatch paths
def test_selected_card_not_reserved_stops_without_marker_or_lease(tmp_path):
    """Reservation on index 6, but index 5 is idle: the first-idle order still selects 5 -> STOP (Science item 6:
    reserving 6 cannot justify skipping an idle 5). No marker, no lease, no acquisition."""
    feed = Feed(output())
    session, registry = _lane(tmp_path, feed)
    g, calls = _guard(tmp_path, session, res_index=6)
    with pytest.raises(RES.ReservationStop, match="not the reserved card"):
        session.acquire("proof-02c-t95-external", acquire_card=lambda u: pytest.fail("used"), admission=g)
    assert os.listdir(registry) == [] and not (registry.parent / "lane-markers").exists()
    assert _events(session) == ["open", "bound"] and session.binder.bound() == U[5]
    assert calls["identity"] == 0 and session.uuid is None
    assert _evidence(session)[-1]["ok"] is False


def test_no_substitution_after_a_stop(tmp_path):
    """After the STOP the lane stays bound to 5: with 5 busy and 6 (reserved) idle the entry holds (None), and with
    5 idle again it STOPs again. The reserved card is never substituted in."""
    feed = Feed(output(), output(used={5: 4000}, apps=[(5, 777)]), output())
    session, registry = _lane(tmp_path, feed)
    g, _ = _guard(tmp_path, session, res_index=6)
    with pytest.raises(RES.ReservationStop):
        session.acquire("u1", admission=g)
    assert session.acquire("u1", admission=g) is None
    with pytest.raises(RES.ReservationStop, match="not the reserved card"):
        session.acquire("u1", admission=g)
    assert os.listdir(registry) == [] and session.binder.bound() == U[5]


def test_reserved_card_busy_moves_binder_on_then_stops(tmp_path):
    """Reservation 5 busy at entry: the binder moves on to 6 (its rule), the guard refuses 6."""
    feed = Feed(output(used={5: 4000}, apps=[(5, 777)]))
    session, registry = _lane(tmp_path, feed)
    g, _ = _guard(tmp_path, session, res_index=5)
    with pytest.raises(RES.ReservationStop, match=f"selected card {U[6]}"):
        session.acquire("u1", admission=g)
    assert os.listdir(registry) == []


@pytest.mark.parametrize("over,match", [
    ({"query": {"pci": "00000000:C1:00.0"}}, "nvidia-smi query PCI"),
    ({"smi_q": {"uuid": CARD[6][0]}}, "nvidia-smi -q UUID"),
    ({"smi_q": {"minor": 5}}, "nvidia-smi -q device minor 5"),
    ({"driver": {"minor": 5}}, "driver information device minor 5"),
    ({"driver": {"pci": "00000000:C1:00.0"}}, "driver information PCI"),
    ({"node": {"major": 10}}, "not character device 195:7"),
    ({"node": {"char": False}}, "not character device"),
    ({"node": {"minor": 5}}, "not character device"),
])
def test_identity_mismatch_stops(tmp_path, over, match):
    feed = Feed(output())
    session, registry = _lane(tmp_path, feed)
    g, _ = _guard(tmp_path, session, res_index=5, ident=_identity(5, **over))
    with pytest.raises(RES.ReservationStop, match=match):
        session.acquire("u1", admission=g)
    assert os.listdir(registry) == []


def test_identity_reader_failure_is_a_stop(tmp_path):
    feed = Feed(output())
    session, registry = _lane(tmp_path, feed)
    path, sha = _record(tmp_path, 5)

    def broken(u, p):
        raise OSError("nvidia-smi missing")

    g = RES.AdmissionGuard(path, sha, run_root=session.binder.dir, clock=Clock(T0), identity=broken)
    with pytest.raises(RES.ReservationStop, match="could not be verified"):
        session.acquire("u1", admission=g)
    assert os.listdir(registry) == []


def test_stale_identity_reading_stops(tmp_path):
    feed = Feed(output())
    session, registry = _lane(tmp_path, feed)
    ticks = iter([T0, T0, T0 + RES.MAX_IDENTITY_AGE_S + 1.0, T0 + 40.0])
    clock = lambda: next(ticks)  # noqa: E731
    g, _ = _guard(tmp_path, session, res_index=5, clock=clock)
    with pytest.raises(RES.ReservationStop, match="stale"):
        session.acquire("u1", admission=g)


@pytest.mark.parametrize("now,need_until,match", [
    (800.0, None, "not yet active"), (5_000.0, None, "expired"), (T0, 6_000.0, "ends before the protected"),
])
def test_reservation_window_stops(tmp_path, now, need_until, match):
    feed = Feed(output())
    session, registry = _lane(tmp_path, feed)
    g, _ = _guard(tmp_path, session, res_index=5, clock=Clock(now), need_until=need_until)
    with pytest.raises(RES.ReservationStop, match=match):
        session.acquire("u1", admission=g)
    assert os.listdir(registry) == []


def test_missing_or_altered_reservation_record_stops(tmp_path):
    feed = Feed(output(), output())
    session, registry = _lane(tmp_path, feed)
    g, _ = _guard(tmp_path, session, res_index=5)
    g.path.write_bytes(g.path.read_bytes().replace(b"ada-res-w1", b"ada-res-w9"))
    with pytest.raises(RES.ReservationStop, match="pinned digest"):
        session.acquire("u1", admission=g)
    g.path.unlink()
    with pytest.raises(RES.ReservationStop, match="missing or unreadable"):
        session.acquire("u1", admission=g)


@pytest.mark.parametrize("case", ["wrapper_env", "service_env", "nvml_other_card", "nvml_absent", "no_services"])
def test_worker_binding_mismatch_stops_and_cleans_up(tmp_path, case):
    """After the services started: any binding mismatch is a STOP; the services are stopped and the lease removed
    (LaneSession's existing cleanup); no acquisition is journaled."""
    feed = Feed(output())
    session, registry = _lane(tmp_path, feed)
    env = {"CUDA_VISIBLE_DEVICES": CARD[6][0]} if case == "wrapper_env" else None
    apps = None
    if case == "nvml_other_card":
        apps = lambda pids: [{"pid": p, "uuid": CARD[6][0], "pci": CARD[6][1]} for p in pids]  # noqa: E731
    if case == "nvml_absent":
        apps = lambda pids: [{"pid": pids[0], "uuid": CARD[5][0], "pci": CARD[5][1]}]  # noqa: E731
    g, _ = _guard(tmp_path, session, res_index=5, env=env, apps=apps)
    svc = Services(CARD[5][0])
    if case == "service_env":
        svc.rows[1]["environ_cuda_visible_devices"] = CARD[6][0]

    def cb(u):
        if case != "no_services":
            session.services = svc

    with pytest.raises(RES.ReservationStop):
        session.acquire("u1", acquire_card=cb, admission=g)
    assert os.listdir(registry) == [] and session.uuid is None
    assert "acquisition" not in _events(session)
    if case != "no_services":
        assert svc.stopped == 1
    assert [(e["step"], e["ok"]) for e in _evidence(session)] == [("before_lease", True), ("after_binding", False)]


def test_after_binding_without_before_lease_stops(tmp_path):
    session, _ = _lane(tmp_path, Feed())
    g, _ = _guard(tmp_path, session, res_index=5)
    with pytest.raises(RES.ReservationStop, match="without a before_lease"):
        g.after_binding(CARD[5][0], Services(CARD[5][0]))


def test_stop_is_not_a_hold():
    assert issubclass(RES.ReservationStop, RuntimeError) and not issubclass(RES.ReservationStop, ValueError)


# ------------------------------------------------------------------------------------------- record and parsers
@pytest.mark.parametrize("over,match", [
    ({"uuid": "5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d"}, "physical GPU UUID"),
    ({"pci": "0000:a1:00.0"}, "nvidia-smi form"),
    ({"minor": "7"}, "device minor"),
    ({"not_after": 900.0}, "window is empty"),
    ({"extra": 1}, "schema"),
])
def test_record_validation(tmp_path, over, match):
    path, sha = _record(tmp_path, 5, **over)
    with pytest.raises(RES.ReservationStop, match=match):
        RES.load_reservation(path, sha, now=T0)


def test_record_duplicate_key_and_nan(tmp_path):
    raw = (b'{"schema":"b4f-ada-reservation-v1","reservation_id":"r","uuid":"x","uuid":"y","pci":"p","minor":7,'
           b'"not_before":1,"not_after":2}')
    p = tmp_path / "r.json"
    p.write_bytes(raw)
    with pytest.raises(RES.ReservationStop, match="duplicate key"):
        RES.load_reservation(p, hashlib.sha256(raw).hexdigest(), now=T0)
    raw2 = raw.replace(b'"uuid":"y",', b"").replace(b'"not_after":2', b'"not_after":NaN')
    p.write_bytes(raw2)
    with pytest.raises(RES.ReservationStop, match="non-finite"):
        RES.load_reservation(p, hashlib.sha256(raw2).hexdigest(), now=T0)


SMI_Q = """
==============NVSMI LOG==============

Driver Version                            : 545.23.08
Attached GPUs                             : 8
GPU 00000000:A1:00.0
    Product Name                          : NVIDIA RTX 6000 Ada Generation
    GPU UUID                              : GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
    Minor Number                          : 7
"""
DRIVER_INFO = """Model: \t\t NVIDIA RTX 6000 Ada Generation
IRQ:   \t\t 250
GPU UUID: \t GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
Video BIOS: \t 95.02.59.00.09
Bus Type: \t PCIe
DMA Size: \t 47 bits
DMA Mask: \t 0x7fffffffffff
Bus Location: \t 0000:a1:00.0
Device Minor: \t 7
GPU Excluded:\t No
"""


def test_read_identity_from_captured_formats():
    seen = []

    def run(argv):
        seen.append(argv)
        if "--query-gpu=uuid,pci.bus_id" in argv:
            return "GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d, 00000000:A1:00.0\n"
        return SMI_Q

    def read_text(p):
        assert p == "/proc/driver/nvidia/gpus/0000:a1:00.0/information"
        return DRIVER_INFO

    node = SimpleNamespace(st_mode=stat.S_IFCHR | 0o666, st_rdev=os.makedev(195, 7))
    ident = RES.read_identity(CARD[5][0], CARD[5][1], run=run, read_text=read_text, stat_node=lambda p: node)
    assert ident == _identity(5)
    assert all("-i" in a and CARD[5][0] in a for a in seen)


def test_parsers_refuse_ambiguity():
    with pytest.raises(RES.ReservationStop, match="exactly one GPU"):
        RES.parse_smi_q(SMI_Q + SMI_Q.split("Attached GPUs")[1].split("\n", 1)[1])
    with pytest.raises(RES.ReservationStop, match="2 rows"):
        RES.parse_query("a, 00000000:A1:00.0\nb, 00000000:C1:00.0\n", "a")
    with pytest.raises(RES.ReservationStop, match="Device Minor"):
        RES.parse_driver_info(DRIVER_INFO.replace("Device Minor: \t 7\n", ""))
    assert RES.norm_pci("0000:a1:00.0") == "00000000:A1:00.0" == RES.norm_pci("00000000:A1:00.0")
    assert RES.driver_pci("00000000:A1:00.0") == "0000:a1:00.0"


def test_compute_apps_keeps_only_our_pids():
    text = ("4101, GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d, 00000000:A1:00.0\n"
            "999, GPU-3b36edea-1a09-a37e-aa42-8277c7319e77, 00000000:C1:00.0\n")
    assert RES.parse_compute_apps(text, [4101, 4102]) == [
        {"pid": 4101, "uuid": CARD[5][0], "pci": "00000000:A1:00.0"}]
    assert RES.parse_compute_apps("No running processes found\n", [1]) == []
    with pytest.raises(RES.ReservationStop, match="malformed"):
        RES.parse_compute_apps("x, y\n", [1])


# ------------------------------------------------------------------------------------------- wrapper and render
def test_wrapper_reservation_config_validation():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "b4f_job_wrapper_res", Path(__file__).resolve().parents[2] / "tools" / "b4f_job_wrapper.py")
    W = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(W)
    assert W._reservation_config({}) is None
    good = {"path": "/abs/res.json", "sha256": "a" * 64}
    assert W._reservation_config({"reservation": good}) == good
    for bad in ({"path": "rel.json", "sha256": "a" * 64}, {"path": "/abs", "sha256": "A" * 64},
                {"path": "/abs", "sha256": "a" * 64, "x": 1}, ["/abs", "a" * 64]):
        with pytest.raises(W.B4FLaunchBindingError, match="reservation must be"):
            W._reservation_config({"reservation": bad})
    lane = SimpleNamespace(binder=SimpleNamespace(dir=Path("/x")))
    g = W._reservation_guard(good, lane, {"F": 100.0})
    assert type(g) is RES.AdmissionGuard and g.need_until == 100.0 + W.CT.TAIL_S
    assert W._reservation_guard(None, lane, {"F": 1.0}) is None


def test_reservation_module_is_in_the_proof_code_manifest():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "b4f_proof_launch_res", Path(__file__).resolve().parents[2] / "tools" / "b4f_proof_launch.py")
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    assert "r1/c3/b4f_reservation.py" in P.MANIFEST_PATHS
