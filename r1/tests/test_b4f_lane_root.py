"""§4F lane run root (compute/20261219-75 add. 109, proof-1 STOP): created by ``production_binder`` in the
first_k case only, under the lanes-parent lock. CPU only; the lanes parent and registry are temporary dirs;
canned probe outputs from ``test_b4f_busy.output``; the probe script is the real pinned file."""
from __future__ import annotations

import fcntl
import inspect
import os
import shutil
import threading
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_busy as B
from r1.c3 import b4f_lane as L
from r1.c3 import b4f_lane_launch as LL
from r1.tests.test_b4f_busy import U, output

REPO = Path(__file__).resolve().parents[2]
LID = "proof-01b-t95-injob"


class Feed:
    def __init__(self, *outputs):
        self.outputs = list(outputs)

    def __call__(self, script_bytes):
        return self.outputs.pop(0)


def _dirs(tmp_path):
    lanes, reg = tmp_path / "lanes", tmp_path / "leases"
    lanes.mkdir(mode=0o700)
    reg.mkdir()
    return lanes, reg


def _session(lanes, reg, feed, lane_id=LID):
    """The production binder's shape (run root, frozen set, prior_starts = durable_starts) with an injected
    probe execute, as in test_b4f_lane_launch."""
    binder = L.LaneBinder(LL.run_root(lane_id, lanes), list(B.FROZEN_ORDER), lane_id=lane_id,
                          probe_sha256=LL.PROBE_SHA256, execute=feed, parse=B.parse,
                          prior_starts=lambda: LL.durable_starts(lane_id, lanes_parent=lanes, registry=reg))
    probe = L.PinnedProbe(LL.PROBE_SCRIPT, LL.PROBE_SHA256, feed, B.parse)
    return LL.LaneSession(binder, probe, registry=reg)


def test_proof_1_failure_reproduced_then_fixed_by_create_root(tmp_path):
    lanes, reg = _dirs(tmp_path)
    plain = LL.production_binder(LID, lanes_parent=lanes, registry=reg)
    with pytest.raises(ValueError, match="lane run root missing"), plain.locked():
        pass  # be3470c1a: nothing created the root (proof 1, add. 107)
    assert not (lanes / LID).exists()  # read-only users never create a root
    made = LL.production_binder(LID, lanes_parent=lanes, registry=reg, create_root=True, proof=True)
    st = os.lstat(lanes / LID)
    assert (st.st_mode & 0o777) == 0o700 and made.dir == lanes / LID
    with made.locked():
        assert made.bound() is None  # before K
    assert LL.durable_starts(LID, lanes_parent=lanes, registry=reg) == []  # the root is not start evidence


def test_root_created_once_never_recreated(tmp_path):
    lanes, reg = _dirs(tmp_path)
    assert LL.ensure_run_root(LID, lanes_parent=lanes, registry=reg, proof=True) == {"path": str(lanes / LID), "created": True}
    ino = os.lstat(lanes / LID).st_ino
    (lanes / LID / "keep").write_text("x")
    assert LL.ensure_run_root(LID, lanes_parent=lanes, registry=reg, proof=True)["created"] is False
    assert os.lstat(lanes / LID).st_ino == ino and (lanes / LID / "keep").read_text() == "x"


@pytest.mark.parametrize("evidence", ["marker", "lease", "prefix"])
def test_missing_root_with_start_evidence_is_refused(tmp_path, evidence):
    lanes, reg = _dirs(tmp_path)
    if evidence == "marker":
        (tmp_path / "lane-markers").mkdir()
        (tmp_path / "lane-markers" / LID).write_text("{}\n")
    elif evidence == "lease":
        (reg / f"{U[5]}.{LID}").write_text("{}")
    else:
        (lanes / f"{LID}-old").mkdir()
    with pytest.raises(ValueError, match="missing with start evidence"):
        LL.ensure_run_root(LID, lanes_parent=lanes, registry=reg, proof=True)
    with pytest.raises(ValueError, match="missing with start evidence"):
        LL.production_binder(LID, lanes_parent=lanes, registry=reg, create_root=True, proof=True)
    assert not (lanes / LID).exists()


def test_missing_lanes_parent_is_refused_not_created(tmp_path):
    reg = tmp_path / "leases"
    reg.mkdir()
    with pytest.raises(ValueError, match="lanes parent"):
        LL.ensure_run_root(LID, lanes_parent=tmp_path / "lanes", registry=reg, proof=True)
    assert not (tmp_path / "lanes").exists()


def test_lanes_parent_lock_held_elsewhere_refuses(tmp_path, monkeypatch):
    lanes, reg = _dirs(tmp_path)
    monkeypatch.setattr(LL, "LANES_LOCK_WAIT_S", 0.2)
    fd = os.open(lanes, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(ValueError, match="lanes-parent lock held elsewhere"):
            LL.ensure_run_root(LID, lanes_parent=lanes, registry=reg, proof=True)
    finally:
        os.close(fd)
    assert not (lanes / LID).exists()
    assert LL.ensure_run_root(LID, lanes_parent=lanes, registry=reg, proof=True)["created"] is True
    assert sorted(os.listdir(lanes)) == [LID]  # the lock adds no lanes-parent entry


def test_concurrent_creators_one_creates(tmp_path):
    lanes, reg = _dirs(tmp_path)
    got, errs = [], []

    def go():
        try:
            got.append(LL.ensure_run_root(LID, lanes_parent=lanes, registry=reg, proof=True)["created"])
        except Exception as exc:  # noqa: BLE001
            errs.append(exc)
    ts = [threading.Thread(target=go) for _ in range(6)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    assert not errs and sorted(got) == [False] * 5 + [True]


def test_existing_root_does_not_let_first_k_reselect(tmp_path):
    """After a start, the existing root is kept; the binding governs (no re-selection); a root removed after a
    start, or a record removed from it, is refused."""
    lanes, reg = _dirs(tmp_path)
    LL.ensure_run_root(LID, lanes_parent=lanes, registry=reg, proof=True)
    # first_k binds card 5 (all idle; frozen order 5, 6, 7, 4), acquires (marker + lease), releases
    s = _session(lanes, reg, Feed(output()))
    u = s.acquire("proof-01b")
    assert u == B.FROZEN_ORDER[0]
    s.release("proof-01b")
    assert [x for x in LL.durable_starts(LID, lanes_parent=lanes, registry=reg) if x.startswith("marker:")]
    assert LL.ensure_run_root(LID, lanes_parent=lanes, registry=reg, proof=True)["created"] is False
    # card 5 busy, 6 idle: an existing binding is not re-selected; the lane holds
    busy5 = output(apps=[(5, 4242)], pids=[(5, 4242, "C")])
    s2 = _session(lanes, reg, Feed(busy5))
    assert s2.acquire("proof-01b-2") is None and s2.binder.bound() == u
    # the record removed (journal kept): refused, never first_k again
    (lanes / LID / L.RECORD_NAME).unlink()
    s3 = _session(lanes, reg, Feed(output()))
    with pytest.raises(ValueError, match="record is missing"):
        s3.acquire("proof-01b-3")
    # the whole root removed after the start: the marker refuses its re-creation
    shutil.rmtree(lanes / LID)
    with pytest.raises(ValueError, match="missing with start evidence"):
        LL.ensure_run_root(LID, lanes_parent=lanes, registry=reg, proof=True)
    assert not (lanes / LID).exists()


@pytest.mark.parametrize("lid", ["p", "pr", "proof", "proof-", "proof-lane5", "proofx", "proof-01b-t95-injob"])
def test_production_refuses_the_proof_space(tmp_path, lid):
    """Add. 107/108 F (Local F2): at acquisition, production refuses any id starting with 'proof' or that is a
    prefix of 'proof-'; nothing is created."""
    lanes, reg = _dirs(tmp_path)
    (lanes / "proof-01-t95-injob").mkdir()  # an existing proof root
    try:
        LL.run_root(lid, lanes)
    except ValueError:
        pytest.skip("refused by the general lane id rule already")
    with pytest.raises(ValueError, match="reserved proof space"):
        LL.production_binder(lid, lanes_parent=lanes, registry=reg, create_root=True)
    assert sorted(os.listdir(lanes)) == ["proof-01-t95-injob"]


@pytest.mark.parametrize("lid,ok", [("proof-01b-t95-injob", True), ("lane-5", False), ("proof", False)])
def test_proof_job_accepts_only_the_proof_space(tmp_path, lid, ok):
    lanes, reg = _dirs(tmp_path)
    if ok:
        LL.production_binder(lid, lanes_parent=lanes, registry=reg, create_root=True, proof=True)
        assert (lanes / lid).is_dir()
    else:
        with pytest.raises(ValueError, match="starts with 'proof-'"):
            LL.production_binder(lid, lanes_parent=lanes, registry=reg, create_root=True, proof=True)
        assert os.listdir(lanes) == []


def test_production_lane_ids_outside_the_proof_space_are_admitted(tmp_path):
    lanes, reg = _dirs(tmp_path)
    (lanes / "proof-01-t95-injob").mkdir()
    for lid in ("lane5", "a5-l1", "q"):
        LL.production_binder(lid, lanes_parent=lanes, registry=reg, create_root=True)
        assert LL.durable_starts(lid, lanes_parent=lanes, registry=reg) == []


def test_wrappers_create_and_read_only_users_do_not():
    """The two acquiring wrappers pass create_root=True (the proof job with proof=True); drain/release and the
    proof launcher do not."""
    wrapper = (REPO / "tools" / "b4f_job_wrapper.py").read_text()
    assert wrapper.count("LL.production_binder(cfg[\"lane_id\"], create_root=True)") == 1
    assert wrapper.count("LL.production_binder(cfg[\"lane_id\"], create_root=True, proof=True)") == 1
    assert "create_root" not in (REPO / "tools" / "b4f_lane_settle.py").read_text()
    assert "create_root=True)," not in (REPO / "tools" / "b4f_proof_launch.py").read_text()
    assert "production_binder(lane_id)" in (REPO / "tools" / "b4f_proof_launch.py").read_text()
    assert inspect.signature(LL.production_binder).parameters["create_root"].default is False
