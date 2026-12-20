"""§4F lane binder (compute/20261219-75 add. 71 B4, add. 76 R1–R2). CPU only; synthetic UUIDs.

The probe producer is a pinned synthetic script whose ``execute`` returns rows; no GPU probe.
"""
import hashlib
import json
import multiprocessing
import os
import stat

import pytest

from r1.c3 import b4f_lane as L

IDS = ["GPU-00000000-0000-0000-0000-%012d" % i for i in (5, 6, 7, 4)]
A, B, C, D = IDS
T0 = 1_800_000_000.0
SCRIPT = b"#!/bin/sh\n# synthetic all-user probe for the lane binder tests\n"
PSHA = hashlib.sha256(SCRIPT).hexdigest()
LANE = "b4f-lane-test"


class Clock:
    """Returns ``t``; a producer may advance it to model the probe's own duration."""

    def __init__(self, t=T0):
        self.t = t

    def __call__(self):
        return self.t


class SeqClock:
    def __init__(self, times):
        self.times = list(times)

    def __call__(self):
        return self.times.pop(0) if len(self.times) > 1 else self.times[0]


def rows(**busy):
    out = {u: dict(uuid=u, mapping_verified=True, processes=0, contexts=0,
                   excess_memory_bytes=0, leases=0, utilization=0) for u in IDS}
    for u, field in busy.items():
        out[dict(a=A, b=B, c=C, d=D)[u]][field] = 1
    return out


class Producer(L.PinnedProbe):
    """A pinned producer over a synthetic script; records each call."""

    def __init__(self, script_path, r=None, clock=None, dt=0.0, sha=PSHA):
        self.rows, self.clock, self.dt, self.calls = r if r is not None else rows(), clock, dt, 0
        super().__init__(script_path, sha, self._run, json.loads)

    def _run(self, data):
        assert data == Path_read(self.script_path)
        self.calls += 1
        if self.clock is not None and self.dt:
            self.clock.t += self.dt
        return json.dumps(self.rows).encode()


def Path_read(p):
    with open(p, "rb") as fh:
        return fh.read()


@pytest.fixture
def root(tmp_path):
    r = tmp_path / "lane"
    r.mkdir()
    (tmp_path / "probe.sh").write_bytes(SCRIPT)
    return r


@pytest.fixture
def clock():
    return Clock(T0)


@pytest.fixture
def binder(root, clock):
    return L.LaneBinder(root, IDS, lane_id=LANE, probe_sha256=PSHA, clock=clock)


def prod(root, r=None, **kw):
    return Producer(root.parent / "probe.sh", r, **kw)


def enter(b, root, r=None, **kw):
    with b.locked():
        return b.entry(prod(root, r, **kw))


def journal(root):
    return [json.loads(line) for line in (root / L.JOURNAL_NAME).read_text().splitlines()]


def test_choose_is_the_published_rule():
    # the add. 67 synthetic cases, verbatim
    r = rows()
    for k in L.FIELDS:
        r[A][k] = 1
        assert L.choose(IDS, r, None, True) == B
        assert L.choose(IDS, r, A, False) is None
        r[A][k] = 0
        assert L.choose(IDS, r, B, False) == B
    for args in [(IDS, r, None, False), (IDS, r, B, True), ([A, A], r, None, True),
                 (IDS, {A: r[B]}, None, True), (IDS, {A: dict(r[A], contexts=None)}, None, True)]:
        with pytest.raises(ValueError):
            L.choose(*args)


# ------------------------------------------------------------------ binding and the anchor (R1)

def test_first_entry_binds_first_idle_and_anchors_in_journal(binder, root):
    assert enter(binder, root, rows(a="processes")) == B
    rec = json.loads((root / L.RECORD_NAME).read_text())
    assert rec["uuid"] == B and rec["ordered"] == IDS and rec["schema"] == L.SCHEMA
    assert rec["lane_id"] == LANE and rec["producer_sha256"] == PSHA
    ev = journal(root)
    assert [e["event"] for e in ev] == ["open", "bound"]
    assert ev[0]["run_root"] == str(root.resolve()) and ev[0]["probe_sha256"] == PSHA
    assert ev[1]["record_sha256"] == rec["record_sha256"] and ev[1]["uuid"] == B
    assert ev[1]["prev"] == hashlib.sha256(L._canon(ev[0])).hexdigest()
    assert binder.bound() == B
    assert not list(root.glob(".lane_binding.*.tmp"))


def test_once_only_binding_never_reselects(binder, root, monkeypatch):
    assert enter(binder, root) == A
    calls = []
    monkeypatch.setattr(L, "choose", lambda *a: calls.append(a) or C)
    assert enter(binder, root, rows(a="utilization")) is None  # A busy: hold, never move
    assert enter(binder, root) == A
    assert calls == []
    assert binder.bound() == A
    assert [e["event"] for e in journal(root)] == ["open", "bound"]


def test_no_idle_card_writes_no_record(binder, root):
    r = rows(a="processes", b="contexts", c="leases", d="excess_memory_bytes")
    assert enter(binder, root, r) is None
    assert binder.bound() is None and not (root / L.RECORD_NAME).exists()
    assert [e["event"] for e in journal(root)] == ["open"]
    assert enter(binder, root, rows(a="processes", b="contexts")) == C


def test_fsync_order_before_return(binder, root, monkeypatch):
    synced = []
    real = os.fsync
    monkeypatch.setattr(L.os, "fsync", lambda fd: synced.append(os.fstat(fd).st_mode) or real(fd))
    assert enter(binder, root) == A
    # journal open (file, new-file directory), record (file, directory), journal bound (file)
    assert [stat.S_ISREG(m) for m in synced] == [True, False, True, False, True]


def test_record_loss_is_refused_not_rebound(binder, root):
    assert enter(binder, root) == A
    (root / L.RECORD_NAME).unlink()
    with pytest.raises(ValueError, match="record is missing"):
        enter(binder, root, rows(a="processes"))
    with pytest.raises(ValueError, match="record is missing"):
        binder.bound()
    assert not (root / L.RECORD_NAME).exists()


def test_self_consistent_replacement_record_is_refused(binder, root):
    assert enter(binder, root) == A
    path = root / L.RECORD_NAME
    rec = json.loads(path.read_text())
    rec["uuid"] = C
    body = {k: v for k, v in rec.items() if k != "record_sha256"}
    rec["record_sha256"] = hashlib.sha256(L._canon(body)).hexdigest()
    path.write_text(json.dumps(rec))
    with pytest.raises(ValueError, match="not the one anchored"):
        binder.bound()
    with pytest.raises(ValueError, match="not the one anchored"):
        enter(binder, root)


def test_journal_loss_with_record_present_is_refused(binder, root):
    assert enter(binder, root) == A
    (root / L.JOURNAL_NAME).unlink()
    with pytest.raises(ValueError, match="not the one anchored"):
        enter(binder, root)


@pytest.mark.parametrize("damage", ["edit", "drop_first", "partial", "reopen", "noncanonical"])
def test_damaged_journal_is_refused(binder, root, damage):
    assert enter(binder, root) == A
    path = root / L.JOURNAL_NAME
    lines = path.read_bytes().split(b"\n")[:-1]
    if damage == "edit":
        ev = json.loads(lines[1])
        ev["uuid"] = B
        lines[1] = L._canon(ev)
        path.write_bytes(b"\n".join(lines) + b"\n")
    elif damage == "drop_first":
        path.write_bytes(b"\n".join(lines[1:]) + b"\n")
    elif damage == "partial":
        path.write_bytes(path.read_bytes() + b'{"seq":2')
    elif damage == "reopen":
        ev = json.loads(lines[0])
        ev.update(seq=2, prev=hashlib.sha256(lines[1]).hexdigest())
        path.write_bytes(path.read_bytes() + L._canon(ev) + b"\n")
    else:
        path.write_bytes(lines[0].replace(b",", b", ", 1) + b"\n" + lines[1] + b"\n")
    with pytest.raises(ValueError):
        binder.bound()


def test_first_k_refused_once_lane_started_even_without_a_binding(binder, root):
    # A self-consistent rewritten journal with a campaign start but no binding: no first_k.
    with binder.locked():
        events = binder._open_journal(binder._read_journal())
        binder._append(events, "campaign_start", uuid=A)
    with pytest.raises(ValueError, match="first_k refused"):
        enter(binder, root)
    assert not (root / L.RECORD_NAME).exists()


def test_note_records_lane_events_for_the_bound_card_only(binder, root):
    assert enter(binder, root) == A
    with pytest.raises(ValueError, match="not under the lane lock"):
        binder.note("acquisition", A)
    with binder.locked():
        binder.note("acquisition", A, what="refit K")
        binder.note("campaign_start", A, arm="K")
        with pytest.raises(ValueError, match="not the bound one"):
            binder.note("acquisition", B)
        with pytest.raises(ValueError, match="unknown lane event"):
            binder.note("bound", A)
        with pytest.raises(ValueError, match="reserved"):
            binder.note("release", A, seq=9)
    assert [e["event"] for e in journal(root)] == ["open", "bound", "acquisition", "campaign_start"]
    assert enter(binder, root) == A


def test_note_before_binding_refused(binder, root):
    with binder.locked():
        with pytest.raises(ValueError, match="not the bound one"):
            binder.note("acquisition", A)


@pytest.mark.parametrize("other", ["lane", "producer", "root"])
def test_journal_of_another_lane_producer_or_root_refused(binder, root, tmp_path, other):
    assert enter(binder, root) == A
    if other == "lane":
        b = L.LaneBinder(root, IDS, lane_id="other-lane", probe_sha256=PSHA, clock=Clock())
    elif other == "producer":
        b = L.LaneBinder(root, IDS, lane_id=LANE, probe_sha256="e" * 64, clock=Clock())
    else:
        moved = tmp_path / "moved"
        root.rename(moved)
        root = moved
        b = L.LaneBinder(moved, IDS, lane_id=LANE, probe_sha256=PSHA, clock=Clock())
    with pytest.raises(ValueError):
        b.bound()


# ------------------------------------------------------------------ the probe (R2)

def test_caller_supplied_rows_are_refused(binder):
    with binder.locked() as ep:
        with pytest.raises(ValueError, match="pinned producer"):
            binder.entry(dict(lock_epoch=ep, observed_at=T0, rows=rows()))
        with pytest.raises(ValueError, match="pinned producer"):
            binder.entry(lambda: rows())
    assert binder.bound() is None


def test_producer_called_only_under_the_lock(binder, root):
    p = prod(root)
    with pytest.raises(ValueError, match="not under the lane lock"):
        binder.entry(p)
    assert p.calls == 0
    with binder.locked():
        assert binder.entry(p) == A
    assert p.calls == 1


def test_producer_with_other_pin_or_changed_script_refused(binder, root):
    with binder.locked():
        with pytest.raises(ValueError, match="not the frozen one"):
            binder.entry(prod(root, sha="f" * 64))
    (root.parent / "probe.sh").write_bytes(SCRIPT + b"# edited\n")
    p = prod(root)
    with binder.locked():
        with pytest.raises(ValueError, match="script digest"):
            binder.entry(p)
    assert p.calls == 0 and binder.bound() is None


def test_observed_at_is_the_binders_own_t0(binder, root, clock):
    assert enter(binder, root, clock=clock, dt=2.0) == A
    rec = json.loads((root / L.RECORD_NAME).read_text())
    assert rec["observed_at"] == T0 and rec["bound_at"] == T0 + 2.0


@pytest.mark.parametrize("dt, ok", [(0.0, True), (L.MAX_PROBE_DURATION_S, True),
                                    (L.MAX_PROBE_DURATION_S + 0.001, False), (3600.0, False)])
def test_probe_duration_bound(binder, root, clock, dt, ok):
    if ok:
        assert enter(binder, root, clock=clock, dt=dt) == A
    else:
        with pytest.raises(ValueError, match="probe duration"):
            enter(binder, root, clock=clock, dt=dt)
        assert binder.bound() is None


@pytest.mark.parametrize("times, match", [
    ([T0, T0 - 1.0, T0], "probe duration"),             # clock went backwards
    ([T0, T0 + 1.0, T0 + L.MAX_PROBE_AGE_S + 0.5], "probe age"),  # stale by the time it is used
    ([T0, T0 + 1.0, T0 - 0.5], "probe age"),            # used before it was observed
    ([T0, float("nan")], "non-finite"),
    ([int(T0)], "non-finite"),
])
def test_clock_anomalies_refused(root, times, match):
    b = L.LaneBinder(root, IDS, lane_id=LANE, probe_sha256=PSHA, clock=SeqClock(times))
    with pytest.raises(ValueError, match=match):
        enter(b, root)


@pytest.mark.parametrize("bad", [
    {u: r for u, r in rows().items() if u != D},                             # not the whole set
    dict(rows(), **{"GPU-00000000-0000-0000-0000-000000000009": rows()[A]}),
    {u: dict(r, extra=1) for u, r in rows().items()},
    [],
])
def test_malformed_probe_rows_refused(binder, root, bad):
    with pytest.raises(ValueError):
        enter(binder, root, bad)
    assert binder.bound() is None


@pytest.mark.parametrize("change", [
    dict(uuid=C), dict(mapping_verified=1), dict(processes=None), dict(leases=-1),
    dict(utilization=True),
])
def test_alias_or_incomplete_row_refused_before_and_after_binding(binder, root, change):
    r = rows()
    r[A] = dict(r[A], **change)
    with pytest.raises(ValueError):
        enter(binder, root, r)
    assert enter(binder, root, rows(a="processes")) == B
    r = rows()
    r[B] = dict(r[B], **change)
    with pytest.raises(ValueError):
        enter(binder, root, r)


# ------------------------------------------------------------------ lock, record, construction

def test_lock_is_exclusive_across_processes(root):
    b = L.LaneBinder(root, IDS, lane_id=LANE, probe_sha256=PSHA)
    ctx = multiprocessing.get_context("fork")
    q = ctx.Queue()

    def other():
        try:
            with L.LaneBinder(root, IDS, lane_id=LANE, probe_sha256=PSHA).locked():
                q.put("got")
        except ValueError as exc:
            q.put(str(exc))

    with b.locked():
        p = ctx.Process(target=other)
        p.start()
        p.join(10)
        assert "held elsewhere" in q.get(timeout=5)
        with pytest.raises(ValueError, match="reentrant"):
            with b.locked():
                pass


@pytest.mark.parametrize("change,reseal", [
    (dict(uuid="GPU-00000000-0000-0000-0000-000000000009"), True),   # not in frozen set
    (dict(ordered=[B, A, C, D]), True),                               # other order
    (dict(uuid=B), False),                                            # digest breaks
    (dict(schema="v0"), True),
    (dict(lane_id="other"), True),
])
def test_tampered_record_refused(binder, root, change, reseal):
    enter(binder, root)
    path = root / L.RECORD_NAME
    rec = dict(json.loads(path.read_text()), **change)
    if reseal:  # a re-sealed forgery
        body = {k: v for k, v in rec.items() if k != "record_sha256"}
        rec["record_sha256"] = hashlib.sha256(L._canon(body)).hexdigest()
    path.write_text(json.dumps(rec))
    with pytest.raises(ValueError):
        enter(binder, root)
    with pytest.raises(ValueError):
        binder.bound()


def test_duplicate_key_record_refused(binder, root):
    enter(binder, root)
    path = root / L.RECORD_NAME
    text = path.read_text()
    path.write_text(text.replace('"uuid":', '"uuid": "%s", "uuid":' % B, 1))
    with pytest.raises(ValueError, match="duplicate"):
        binder.bound()


def test_concurrent_record_is_never_overwritten(binder, root, monkeypatch):
    real = L.LaneBinder._read_record
    state = {"n": 0}

    def racing(self):
        state["n"] += 1
        out = real(self)
        if state["n"] == 1:  # a record appears between the read and the write
            (root / L.RECORD_NAME).write_text("{}")
        return out

    monkeypatch.setattr(L.LaneBinder, "_read_record", racing)
    with pytest.raises(ValueError, match="concurrently"):
        enter(binder, root)
    assert (root / L.RECORD_NAME).read_text() == "{}"
    assert not list(root.glob(".lane_binding.*.tmp"))
    assert [e["event"] for e in journal(root)] == ["open"]


@pytest.mark.parametrize("ordered", [[], [A, A], IDS + [IDS[0][:-1] + "9"], ["5"], (A, 5)])
def test_frozen_set_validated(root, ordered):
    with pytest.raises(ValueError):
        L.LaneBinder(root, ordered, lane_id=LANE, probe_sha256=PSHA)


@pytest.mark.parametrize("kw", [
    dict(max_probe_age_s=0.0), dict(max_probe_age_s=-1.0), dict(max_probe_age_s=L.MAX_PROBE_AGE_S * 2),
    dict(max_probe_age_s=float("inf")), dict(max_probe_age_s=30),
    dict(max_probe_duration_s=0.0), dict(max_probe_duration_s=L.MAX_PROBE_DURATION_S + 1.0),
    dict(max_probe_duration_s=5),
    dict(lane_id=""), dict(lane_id="a/b"), dict(lane_id=7),
    dict(probe_sha256="x" * 64), dict(probe_sha256=PSHA.upper()),
])
def test_construction_limits_validated(root, kw):
    args = dict(lane_id=LANE, probe_sha256=PSHA)
    args.update(kw)
    with pytest.raises(ValueError):
        L.LaneBinder(root, IDS, **args)


def test_pinned_probe_construction_validated(root):
    with pytest.raises(ValueError):
        L.PinnedProbe(root.parent / "probe.sh", "short", lambda d: b"{}", json.loads)
    with pytest.raises(ValueError):
        L.PinnedProbe(root.parent / "probe.sh", PSHA, None, json.loads)


def test_missing_run_root_refused(tmp_path):
    b = L.LaneBinder(tmp_path / "absent", IDS, lane_id=LANE, probe_sha256=PSHA)
    with pytest.raises(ValueError, match="run root missing"):
        with b.locked():
            pass
