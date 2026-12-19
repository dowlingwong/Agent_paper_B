"""§4F lane binder (compute/20261219-75 add. 71 B4). CPU only; synthetic UUIDs, no GPU probe."""
import json
import multiprocessing
import os

import pytest

from r1.c3 import b4f_lane as L

IDS = ["GPU-00000000-0000-0000-0000-%012d" % i for i in (5, 6, 7, 4)]
A, B, C, D = IDS
T0 = 1_800_000_000.0


class Clock:
    def __init__(self, t=T0):
        self.t = t

    def __call__(self):
        return self.t


def rows(**busy):
    out = {u: dict(uuid=u, mapping_verified=True, processes=0, contexts=0,
                   excess_memory_bytes=0, leases=0, utilization=0) for u in IDS}
    for u, field in busy.items():
        out[dict(a=A, b=B, c=C, d=D)[u]][field] = 1
    return out


def probe(epoch, at=T0, r=None):
    return dict(lock_epoch=epoch, observed_at=at, rows=r if r is not None else rows())


@pytest.fixture
def binder(tmp_path):
    return L.LaneBinder(tmp_path, IDS, clock=Clock(T0 + 5))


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


def test_first_entry_binds_first_idle_and_persists(binder, tmp_path):
    with binder.locked() as ep:
        assert binder.entry(probe(ep, r=rows(a="processes"))) == B
    rec = json.loads((tmp_path / "lane_binding.json").read_text())
    assert rec["uuid"] == B and rec["ordered"] == IDS and rec["schema"] == L.SCHEMA
    assert binder.bound() == B
    assert not list(tmp_path.glob(".lane_binding.*.tmp"))


def test_once_only_binding_never_reselects(binder, monkeypatch):
    with binder.locked() as ep:
        assert binder.entry(probe(ep)) == A
    calls = []
    monkeypatch.setattr(L, "choose", lambda *a: calls.append(a) or C)
    with binder.locked() as ep:  # A now busy: hold, never move to B
        assert binder.entry(probe(ep, r=rows(a="utilization"))) is None
    with binder.locked() as ep:
        assert binder.entry(probe(ep)) == A
    assert calls == []  # choose is not called once the record exists
    assert binder.bound() == A


def test_no_idle_card_writes_no_record(binder, tmp_path):
    r = rows(a="processes", b="contexts", c="leases", d="excess_memory_bytes")
    with binder.locked() as ep:
        assert binder.entry(probe(ep, r=r)) is None
    assert binder.bound() is None and not (tmp_path / "lane_binding.json").exists()
    with binder.locked() as ep:
        assert binder.entry(probe(ep, r=rows(a="processes", b="contexts"))) == C


def test_fsync_of_file_and_directory_before_return(binder, monkeypatch):
    synced = []
    real = os.fsync
    monkeypatch.setattr(L.os, "fsync", lambda fd: synced.append(os.fstat(fd).st_mode) or real(fd))
    with binder.locked() as ep:
        assert binder.entry(probe(ep)) == A
    import stat
    assert [stat.S_ISREG(m) for m in synced] == [True, False]  # record, then its directory


@pytest.mark.parametrize("age", [L.MAX_PROBE_AGE_S + 0.001, 3600.0, -0.5])
def test_stale_or_future_probe_refused(tmp_path, age):
    b = L.LaneBinder(tmp_path, IDS, clock=Clock(T0 + age))
    with b.locked() as ep:
        with pytest.raises(ValueError, match="probe age"):
            b.entry(probe(ep))
    assert b.bound() is None


def test_probe_from_other_epoch_refused(binder):
    with binder.locked() as old:
        pass
    with binder.locked() as ep:
        assert ep != old
        with pytest.raises(ValueError, match="epoch"):
            binder.entry(probe(old))
    with pytest.raises(ValueError, match="not under the lane lock"):
        binder.entry(probe(old))


def test_lock_is_exclusive_across_processes(tmp_path):
    b = L.LaneBinder(tmp_path, IDS)
    ctx = multiprocessing.get_context("fork")
    q = ctx.Queue()

    def other():
        try:
            with L.LaneBinder(tmp_path, IDS).locked():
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
])
def test_tampered_record_refused(binder, tmp_path, change, reseal):
    with binder.locked() as ep:
        binder.entry(probe(ep))
    path = tmp_path / "lane_binding.json"
    rec = dict(json.loads(path.read_text()), **change)
    if reseal:  # a re-sealed forgery
        body = {k: v for k, v in rec.items() if k != "record_sha256"}
        rec["record_sha256"] = L.hashlib.sha256(L._canon(body)).hexdigest()
    path.write_text(json.dumps(rec))
    with binder.locked() as ep:
        with pytest.raises(ValueError):
            binder.entry(probe(ep))
    with pytest.raises(ValueError):
        binder.bound()


def test_record_with_foreign_uuid_refused_even_if_sealed(tmp_path):
    other = ["GPU-00000000-0000-0000-0000-000000000009"] + IDS[1:]
    b0 = L.LaneBinder(tmp_path, other, clock=Clock(T0))
    with b0.locked() as ep:
        r = rows()
        r[other[0]] = dict(r.pop(A), uuid=other[0])
        assert b0.entry(probe(ep, r=r)) == other[0]
    b = L.LaneBinder(tmp_path, IDS, clock=Clock(T0))
    with b.locked() as ep:
        with pytest.raises(ValueError, match="frozen set differs"):
            b.entry(probe(ep))


def test_duplicate_key_record_refused(binder, tmp_path):
    with binder.locked() as ep:
        binder.entry(probe(ep))
    path = tmp_path / "lane_binding.json"
    text = path.read_text()
    path.write_text(text.replace('"uuid":', '"uuid": "%s", "uuid":' % B, 1))
    with pytest.raises(ValueError, match="duplicate"):
        binder.bound()


def test_concurrent_record_is_never_overwritten(binder, tmp_path, monkeypatch):
    real = L.LaneBinder._read_record
    state = {"n": 0}

    def racing(self):
        state["n"] += 1
        out = real(self)
        if state["n"] == 1:  # a record appears between the read and the write
            (tmp_path / "lane_binding.json").write_text("{}")
        return out

    monkeypatch.setattr(L.LaneBinder, "_read_record", racing)
    with binder.locked() as ep:
        with pytest.raises(ValueError, match="concurrently"):
            binder.entry(probe(ep))
    assert (tmp_path / "lane_binding.json").read_text() == "{}"
    assert not list(tmp_path.glob(".lane_binding.*.tmp"))


@pytest.mark.parametrize("bad", [
    dict(rows={u: r for u, r in rows().items() if u != D}),               # not the whole set
    dict(rows=dict(rows(), **{"GPU-00000000-0000-0000-0000-000000000009": rows()[A]})),
    dict(observed_at=int(T0)), dict(observed_at=float("nan")),
    dict(extra=1),
])
def test_malformed_probe_refused(binder, bad):
    with binder.locked() as ep:
        with pytest.raises(ValueError):
            binder.entry(dict(probe(ep), **bad))
    assert binder.bound() is None


@pytest.mark.parametrize("change", [
    dict(uuid=C), dict(mapping_verified=1), dict(processes=None), dict(leases=-1),
    dict(utilization=True),
])
def test_alias_or_incomplete_row_refused_before_and_after_binding(binder, change):
    r = rows()
    r[A] = dict(r[A], **change)
    with binder.locked() as ep:
        with pytest.raises(ValueError):
            binder.entry(probe(ep, r=r))
    with binder.locked() as ep:
        r2 = rows(a="processes")
        assert binder.entry(probe(ep, r=r2)) == B
    r = rows()
    r[B] = dict(r[B], **change)
    with binder.locked() as ep:
        with pytest.raises(ValueError):
            binder.entry(probe(ep, r=r))


@pytest.mark.parametrize("ordered", [[], [A, A], IDS + [IDS[0][:-1] + "9"], ["5"], (A, 5)])
def test_frozen_set_validated(tmp_path, ordered):
    with pytest.raises(ValueError):
        L.LaneBinder(tmp_path, ordered)


@pytest.mark.parametrize("age", [0.0, -1.0, L.MAX_PROBE_AGE_S * 2, float("inf"), 30])
def test_age_limit_cannot_exceed_frozen_maximum(tmp_path, age):
    with pytest.raises(ValueError):
        L.LaneBinder(tmp_path, IDS, max_probe_age_s=age)
