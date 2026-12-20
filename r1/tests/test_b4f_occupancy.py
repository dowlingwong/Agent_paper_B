"""§4F owned-resource diagnostic, occupancy monitor and foreign-occupancy rule (compute -75 add. 115/116;
fixes of Local -80 add. 41 F1-F4, M1, M2 in add. 119).

CPU only. A fake ``/proc`` tree stands in for Ada; field formats follow the 20 Dec 13:09Z read-only
check (``/proc/<pid>/{stat,status,cgroup}`` readable for other users' pids, ``exe``/``fd`` not).
Tests named ``*_F1_*`` .. ``*_F4_*`` are the flipped forms of Local's FINDING tests.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from r1.c3 import b4f_occupancy as O

U6 = "GPU-3b36edea-1a09-a37e-aa42-8277c7319e77"
U5 = "GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d"
ME, OTHER = 1008, 2001
LANE = "/user.slice/user-1008.slice/user@1008.service/app.slice/b4f-lane-9f8365e0814c8467.scope"
LAUNCH = "/user.slice/user-1008.slice/user@1008.service/app.slice/pbc-20261220-75-proof02c-x.scope"
FOREIGN_CG = "/user.slice/user-2001.slice/session-9.scope"
OWNED = O.Owned(uid=ME, roots=(LANE, LAUNCH))
UP = 100_000.0                 # sample instant (s since boot); tick 10_000_000 at CLK_TCK 100
TCK = 100
FROZEN = {"uuid": U6, "cadence_s": 1.0, "tolerance_mib": 16, "idle_memory_mib": 5}


def mkproc(root: Path, pid: int, *, uid: int, cgroup: str | None, start: int = 1000, euid=None,
           stat=True, status=True):
    d = root / str(pid)
    d.mkdir(parents=True)
    fields = ["S", "1", str(pid), str(pid)] + ["0"] * 15 + [str(start)] + ["0"] * 5
    if stat:
        (d / "stat").write_text(f"{pid} (py thon) " + " ".join(fields) + "\n")
    if status:
        e = uid if euid is None else euid
        (d / "status").write_text(f"Name:\tx\nUid:\t{uid}\t{e}\t{e}\t{e}\n")
    if cgroup is not None:
        (d / "cgroup").write_text(f"0::{cgroup}\n")


@pytest.fixture
def proc(tmp_path):
    p = tmp_path / "proc"
    mkproc(p, 100, uid=ME, cgroup=LANE + "/b4f-job-9f8365e0814c8467", start=555)
    mkproc(p, 101, uid=ME, cgroup=LAUNCH)
    mkproc(p, 200, uid=OTHER, cgroup=FOREIGN_CG)
    mkproc(p, 300, uid=ME, cgroup="/user.slice/user-1008.slice/session-575596.scope")  # same uid, not ours
    mkproc(p, 400, uid=OTHER, cgroup=None, stat=True, status=False)                   # status unreadable
    mkproc(p, 500, uid=ME, cgroup=LANE + "-evil.scope")                                 # prefix trap
    mkproc(p, 600, uid=ME, euid=OTHER, cgroup=LANE)                                    # euid differs
    mkproc(p, 700, uid=OTHER, cgroup=FOREIGN_CG, start=int(UP * TCK) + 5)              # started after sample
    mkproc(p, 701, uid=ME, cgroup=LANE + "/b4f-job-x", start=int(UP * TCK))            # same tick as sample
    return p


def cls(pid, proc, owned=OWNED, up=UP):
    return O.classify(pid, owned, proc=proc, sample_uptime_s=up, clk_tck=TCK)


# ------------------------------------------------------------------ parsing

def test_parse_apps_and_na():
    rows = O.parse_apps(f"{U6}, 100, 512\n{U6}, 200, [N/A]\nNo running processes found\n")
    assert rows == [(U6, 100, 512), (U6, 200, None)]
    for bad in (f"{U6}, x, 1", f"{U6}, 1, 2, 3", "GPU-bad, 1, 2", f"{U6}, 1, 1.5"):
        with pytest.raises(O.OccupancyError):
            O.parse_apps(bad)


def test_parse_gpu_bound_row_only():
    t = f"{U5}, 42435, 100\n{U6}, 5, 0\n"
    assert O.parse_gpu(t, U6) == {"used_mib": 5, "utilization": 0}
    with pytest.raises(O.OccupancyError):
        O.parse_gpu(f"{U5}, 1, 1\n", U6)
    with pytest.raises(O.OccupancyError):
        O.parse_gpu(t + f"{U6}, 5, 0\n", U6)
    with pytest.raises(O.OccupancyError):
        O.parse_gpu(f"{U6}, [N/A], 0\n", U6)


def test_no_process_name_is_queried_and_uptime_is_read_between_the_queries(tmp_path):
    """F1: the instant is read after the gpu query and immediately before the compute-apps query."""
    assert all("name" not in q for q in O.APPS_QUERY)
    calls = []
    fake = tmp_path / "proc"
    fake.mkdir()

    class R:
        def __init__(self, out):
            self.stdout = out

    def run(argv, **kw):
        calls.append(argv)
        if "--query-gpu" in argv[1]:
            (fake / "uptime").write_text("10.25 99.00\n")
            return R(f"{U6}, 5, 0\n")
        (fake / "uptime").write_text("20.00 99.00\n")
        return R(f"{U6}, 100, 7\n")
    card, apps = O.nvidia_smi_sampler(U6, run=run, proc=fake)()
    assert card == {"used_mib": 5, "utilization": 0, "uptime_s": 10.25} and apps == [(U6, 100, 7)]
    assert len(calls) == 2 and not any("name" in a for argv in calls for a in argv)


def test_read_uptime_unreadable_or_malformed_is_none(tmp_path):
    assert O.read_uptime(tmp_path) is None
    for bad in ("", "x 1", "nan 1", "-1 2"):
        (tmp_path / "uptime").write_text(bad)
        assert O.read_uptime(tmp_path) is None
    (tmp_path / "uptime").write_text("12345.67 54321.00\n")
    assert O.read_uptime(tmp_path) == 12345.67


# ------------------------------------------------------------------ ownership

@pytest.mark.parametrize("pid,want", [
    (100, O.OWN), (101, O.OWN), (200, O.FOREIGN), (300, O.UNKNOWN), (400, O.UNKNOWN),
    (500, O.UNKNOWN), (600, O.UNKNOWN), (700, O.UNKNOWN), (701, O.UNKNOWN), (999, O.UNKNOWN)])
def test_classify(proc, pid, want):
    assert cls(pid, proc) == want


def test_F1_without_a_sample_instant_nothing_is_own_or_foreign(proc):
    for pid in (100, 101, 200):
        assert O.classify(pid, OWNED, proc=proc) == O.UNKNOWN
        assert cls(pid, proc, up=None) == O.UNKNOWN


def test_F1_start_tick_boundary(proc):
    # 701 started in the sample's own tick: not provably before it -> unknown; one tick later instant -> own
    assert cls(701, proc, up=UP) == O.UNKNOWN
    assert cls(701, proc, up=UP + 0.01) == O.OWN
    # /proc/uptime is printed in centiseconds; float rounding of 12345.67 * 100 must not lose a tick
    assert O._started_before("proc:1234566", 12345.67, 100) and not O._started_before("proc:1234567", 12345.67, 100)


def test_F1_unrecorded_own_pid_reused_by_other_uid_is_unknown_and_not_released(tmp_path):
    """Local's F1 FINDING, flipped: pid 700 listed with 20 GiB, reused by another user's process that
    started after the sample instant. It is unknown, so nothing is reconciled or released."""
    p = tmp_path / "proc"
    mkproc(p, 700, uid=OTHER, cgroup=FOREIGN_CG, start=99_999_999)
    d = O.diagnostic(U6, [(U6, 700, 20480)], {"used_mib": 20480, "utilization": 90, "uptime_s": 900_000.0},
                     OWNED, idle_memory_mib=0, proc=p)
    assert d["processes"] == {"own": 0, "foreign": 0, "unknown": 1}
    assert d["ownership_reconciled"] is False and d["own_resources_released"] is False
    assert d["sample_instant_known"] is True


def test_F1_own_pid_reused_after_the_sample_is_not_own(tmp_path):
    """Symmetric case: a foreign pid listed on the card exits, our new lane process takes the pid before
    the /proc read. It must not be counted as our own (that would hide foreign occupancy)."""
    p = tmp_path / "proc"
    mkproc(p, 800, uid=ME, cgroup=LANE + "/b4f-job-x", start=int(UP * TCK) + 1)
    assert cls(800, p) == O.UNKNOWN


def test_recorded_start_mismatch_is_unknown(proc):
    assert cls(100, proc, O.Owned(ME, (LANE,), {100: "proc:555"})) == O.OWN
    assert cls(100, proc, O.Owned(ME, (LANE,), {100: "proc:554"})) == O.UNKNOWN


def test_recorded_own_pid_reused_by_other_user_is_unknown_not_foreign(proc):
    owned = O.Owned(ME, (LANE,), {200: "proc:7"})   # pid 200 was ours with another start
    assert cls(200, proc, owned) == O.UNKNOWN


def test_start_changes_during_read_is_unknown(proc, monkeypatch):
    seq = iter(["proc:1", "proc:2"])
    monkeypatch.setattr(O, "_start", lambda p, pid: next(seq))
    assert cls(100, proc) == O.UNKNOWN


@pytest.mark.parametrize("roots", [(), ("/",), ("/user.slice/user-1008.slice/user@1008.service",),
                                   ("/user.slice/user-1008.slice/user@1008.service/app.slice",),
                                   (LANE + "/",), ("relative.scope",)])
def test_owned_roots_must_be_specific(roots):
    with pytest.raises(O.OccupancyError):
        O.Owned(ME, roots)


# ------------------------------------------------------------------ diagnostic

def diag(apps, card, proc, **kw):
    return O.diagnostic(U6, apps, card, OWNED, idle_memory_mib=5, proc=proc, sample_uptime_s=UP, **kw)


def test_diagnostic_2b_like_foreign_only(proc):
    # 2b post-probe shape: one process, 43.87 GB, ours gone. Here the residual is a foreign pid.
    whole = {"drained": False, "processes": 1}
    d = diag([(U6, 200, 41830)], {"used_mib": 41835, "utilization": 100}, proc, whole_card=whole)
    assert d["diagnostic_only"] is True and not any("pass" in k.lower() for k in d)
    assert d["foreign_present"] and d["ownership_reconciled"] and d["own_resources_released"]
    assert d["processes"] == {"own": 0, "foreign": 1, "unknown": 0} and d["own_pids"] == []
    assert "200" not in json.dumps({k: v for k, v in d.items() if k != "binding_whole_card"})


def test_M2_binding_whole_card_is_a_deep_copy(proc):
    whole = {"card_idle_after": False, "detail": {"processes": 1}}
    d = diag([(U6, 200, 41830)], {"used_mib": 41835, "utilization": 100}, proc, whole_card=whole)
    assert d["binding_whole_card"] == whole and d["binding_whole_card"] is not whole
    d["binding_whole_card"]["card_idle_after"] = True
    d["binding_whole_card"]["detail"]["processes"] = 0
    assert whole == {"card_idle_after": False, "detail": {"processes": 1}}


def test_diagnostic_own_left_and_unknown_fail_closed(proc):
    d = diag([(U6, 100, 300)], {"used_mib": 305, "utilization": 3}, proc)
    assert d["own_pids"] == [100] and not d["own_resources_released"] and d["ownership_reconciled"]
    d = diag([(U6, 300, 300)], {"used_mib": 305, "utilization": 3}, proc)
    assert not d["ownership_reconciled"] and not d["own_resources_released"]


def test_unattributed_memory_fails_closed(proc):
    # no listed pid, but 2 GiB above idle (e.g. a context whose pid is gone)
    d = diag([], {"used_mib": 2053, "utilization": 0}, proc)
    assert d["unattributed_mib"] == 2048 and not d["ownership_reconciled"] and not d["own_resources_released"]
    d = diag([], {"used_mib": 15, "utilization": 0}, proc)
    assert d["own_resources_released"]


def test_own_memory_na_is_unknown(proc):
    d = diag([(U6, 100, None)], {"used_mib": 5, "utilization": 0}, proc)
    assert d["processes"]["unknown"] == 1 and not d["own_resources_released"]


def test_foreign_na_memory_fails_closed_via_unattributed(proc):
    """Local CHECK (na_memory) under the new interface: with a sample instant the pid is foreign."""
    d = diag([(U6, 200, None)], {"used_mib": 905, "utilization": 0}, proc)
    assert d["processes"]["foreign"] == 1 and d["unattributed_mib"] == 900 and d["ownership_reconciled"] is False


def test_other_cards_ignored(proc):
    d = diag([(U5, 200, 9999)], {"used_mib": 5, "utilization": 0}, proc)
    assert d["processes"] == {"own": 0, "foreign": 0, "unknown": 0} and d["own_resources_released"]


# ------------------------------------------------------------------ monitor

class Clocks:
    """Wall and monotonic clocks; ``sleep`` advances both; ``step_wall`` moves only the wall clock."""

    def __init__(self, wall=1000.0, mono=5000.0):
        self.w, self.m = wall, mono

    def wall(self):
        return self.w

    def mono(self):
        return self.m

    def sleep(self, s):
        self.w += s
        self.m += s

    def stall(self, s, wall_step=0.0):
        self.m += s
        self.w += s + wall_step


def card(used=5, util=0):
    return {"used_mib": used, "utilization": util, "uptime_s": UP}


def monitor(out, proc, clk, sampler, **kw):
    return O.Monitor(U6, OWNED, out, sampler=sampler, idle_memory_mib=5, cadence_s=0.5, proc=proc,
                     clock=clk.wall, mono=clk.mono, sleep=clk.sleep, **kw)


def test_monitor_records_counts_gaps_and_events(proc, tmp_path):
    clk = Clocks()
    script = iter([
        (card(305, 50), [(U6, 100, 300)]),
        (card(305, 50), [(U6, 100, 300)]),
        RuntimeError("nvidia-smi timeout"),
        (card(41835, 100), [(U6, 100, 300), (U6, 200, 41530)]),
    ] + [(card(), [])] * 20)

    def sampler():
        x = next(script)
        if isinstance(x, Exception):
            clk.stall(1.2)
            raise x
        return x
    events = []
    out = tmp_path / "mon.jsonl"
    s = monitor(out, proc, clk, sampler, on_event=events.append).run(until=1005.0)
    recs = O.read_log(out)
    assert recs[0]["kind"] == "start" and recs[-1]["kind"] == "end" and s["gaps"] == 1
    assert recs[0]["idle_memory_mib"] == 5 and recs[0]["at_mono"] == 5000.0
    assert [e["reason"] for e in events if e["kind"] == "gap"] == ["failed samples"]
    occ = [e for e in events if e["kind"] == "occupancy"]
    assert occ and occ[0]["foreign"] == 1
    assert '"own_pids": [100]' in out.read_text()
    fails = [r for r in recs if r["kind"] == "sample" and not r["ok"]]
    assert len(fails) == 1 and fails[0]["attribution"] is None
    assert all({"t0", "t1", "m0", "m1"} <= r.keys() for r in recs if r["kind"] == "sample")


def test_monitor_privacy_no_foreign_pid_uid_cgroup_in_log(tmp_path):
    p = tmp_path / "proc"
    mkproc(p, 100, uid=ME, cgroup=LANE + "/b4f-job-x")
    mkproc(p, 48213, uid=OTHER, cgroup="/user.slice/user-2001.slice/session-SECRETNAME.scope")
    clk = Clocks()
    events = []
    out = tmp_path / "mon.jsonl"
    monitor(out, p, clk, lambda: (card(905, 50), [(U6, 100, 300), (U6, 48213, 600)]),
            on_event=events.append).run(until=1002.0)
    text = out.read_text() + json.dumps(events)
    for secret in ("48213", str(OTHER), "SECRETNAME", "user-2001"):
        assert secret not in text
    assert '"own_pids": [100]' in out.read_text() and '"foreign": 1' in out.read_text()


def test_failed_samples_are_gaps_and_invalidate_on_the_monotonic_interval(proc, tmp_path):
    """Local CHECK (failed_samples) under the new interface: the interval is on the monotonic clock."""
    clk = Clocks(wall=0.0, mono=0.0)
    n = {"i": 0}

    def flaky():
        n["i"] += 1
        if n["i"] in (2, 3, 4):
            raise RuntimeError("nvidia-smi timeout")
        return card(), []
    out = tmp_path / "mon.jsonl"
    s = monitor(out, proc, clk, flaky).run(until=5.0)
    assert s["gaps"] >= 1
    r = O.occupancy_rule(O.read_log(out), (0.2, 4.0), **dict(FROZEN, cadence_s=0.5))
    assert r["timing_valid"] is False
    assert any("failed sample" in x for x in r["reasons"]) and any("gap" in x for x in r["reasons"])


def test_monitor_cadence_bound(proc, tmp_path):
    with pytest.raises(O.OccupancyError):
        O.Monitor(U6, OWNED, tmp_path / "m", sampler=lambda: None, idle_memory_mib=5, cadence_s=1.5)


def test_monitor_has_no_containment_imports():
    tree = ast.parse(Path(O.__file__).read_text())
    mods = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    mods |= {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    assert not any(m and ("b4f" in m or "r1" in m) for m in mods), mods


def test_F2_monitor_refuses_an_existing_log_and_leaves_it_unchanged(proc, tmp_path):
    out = tmp_path / "mon.jsonl"
    clk = Clocks()
    monitor(out, proc, clk, lambda: (card(), [])).run(until=1002.0)
    before = out.read_bytes()
    with pytest.raises(O.OccupancyError):
        monitor(out, proc, clk, lambda: (card(), [])).run(until=1010.0)
    assert out.read_bytes() == before


def test_F2_crashed_and_restarted_monitor_cannot_append_and_a_spliced_log_is_invalid(proc, tmp_path):
    """Local's F2 FINDING, flipped. Run 1 is killed after 2 s (no end record); a restart on the same
    file is refused. A log spliced by hand from two runs (two starts) is invalid, and so is one with a
    single start and end but a 97 s hole and no recorded gap (coverage is recomputed)."""
    out = tmp_path / "mon.jsonl"
    clk = Clocks(wall=0.0, mono=0.0)
    m1 = monitor(out, proc, clk, lambda: (card(), []))
    m1._write({"kind": "start", "schema": O.SCHEMA_MON, "uuid": U6, "at": 0.0, "at_mono": 0.0, "until": 200.0,
               "cadence_s": 0.5, "tolerance_mib": 16, "idle_memory_mib": 5, "roots": []})
    m1.last_good = 0.0
    for _ in range(4):
        m1.tick()
        clk.sleep(0.5)
    clk.stall(98.0)
    with pytest.raises(O.OccupancyError):
        monitor(out, proc, clk, lambda: (card(), [])).run(until=105.0)
    m2out = tmp_path / "mon2.jsonl"
    monitor(m2out, proc, clk, lambda: (card(), [])).run(until=105.0)
    spliced = O.read_log(out) + O.read_log(m2out)
    fz = dict(FROZEN, cadence_s=0.5)
    r = O.occupancy_rule(spliced, (1.0, 103.0), **fz)
    assert r["timing_valid"] is False and any("exactly one start" in x for x in r["reasons"])
    holed = O.read_log(out) + [x for x in O.read_log(m2out) if x["kind"] in ("sample", "end")]
    r = O.occupancy_rule(holed, (1.0, 103.0), **fz)
    assert r["timing_valid"] is False and any("recomputed" in x for x in r["reasons"])
    assert not [x for x in holed if x["kind"] == "gap"]


@pytest.mark.parametrize("key,val", [("uuid", U5), ("cadence_s", 0.5), ("tolerance_mib", 4096),
                                     ("idle_memory_mib", 30000)])
def test_F2_start_record_must_equal_the_frozen_values(key, val):
    recs = log(CLEAN)
    recs[0][key] = val
    r = rule(recs, (20.0, 40.0))
    assert r["timing_valid"] is False and any(f"start record {key} differs" in x for x in r["reasons"])


@pytest.mark.parametrize("missing", O.FROZEN_FIELDS)
def test_F2_unsupplied_frozen_value_invalidates(missing):
    fz = {k: v for k, v in FROZEN.items() if k != missing}
    r = O.occupancy_rule(log(CLEAN), (20.0, 40.0), **fz)
    assert r["timing_valid"] is False and any(missing in x and "not supplied" in x for x in r["reasons"])


def test_F2_start_and_end_must_be_first_and_last():
    recs = log(CLEAN)
    assert rule(recs[1:] + recs[:1], (20.0, 40.0))["timing_valid"] is False
    assert rule(recs[-1:] + recs[:-1], (20.0, 40.0))["timing_valid"] is False
    assert rule(recs + [recs[-1]], (20.0, 40.0))["timing_valid"] is False
    assert rule(recs[:-1], (20.0, 40.0))["timing_valid"] is False


def test_F3_monitor_measures_gaps_on_the_monotonic_clock(proc, tmp_path):
    """Local's F3 FINDING, flipped: a 5 s stall coincides with a 5 s backward wall step. The monitor
    records a late gap on the monotonic clock, and the rule invalidates on the gap and the clock step."""
    clk = Clocks(wall=0.0, mono=0.0)
    n = {"i": 0}

    def sampler():
        n["i"] += 1
        if n["i"] == 3:
            clk.stall(5.0, wall_step=-5.0)
        return card(), []
    out = tmp_path / "mon.jsonl"
    s = monitor(out, proc, clk, sampler).run(until=4.0)
    recs = O.read_log(out)
    gaps = [g for g in recs if g["kind"] == "gap"]
    assert s["gaps"] == 1 and gaps[0]["reason"] == "late" and gaps[0]["seconds"] >= 5.0
    r = O.occupancy_rule(recs, (0.2, 6.0), **dict(FROZEN, cadence_s=0.5))
    assert r["timing_valid"] is False
    assert any("clock_step" in x for x in r["reasons"]) and any("gap" in x for x in r["reasons"])


def test_F3_wall_step_alone_invalidates():
    recs = log(CLEAN)
    for x in recs:
        if x["kind"] == "sample" and x["m0"] >= 30:
            x["t0"] += 2.0
            x["t1"] += 2.0
    recs[-1]["at"] += 2.0
    r = rule(recs, (20.0, 40.0))
    assert r["timing_valid"] is False and any("clock_step" in x for x in r["reasons"])


def test_F3_recomputed_gap_without_a_recorded_one():
    s = [x for x in CLEAN if not 25 <= x[0] <= 28]
    r = rule(log(s), (20.0, 40.0))
    assert r["timing_valid"] is False and any("recomputed" in x for x in r["reasons"])


# ------------------------------------------------------------------ rule

def log(samples, start=0.0, end=100.0, gaps=(), off=1000.0):
    recs = [{"kind": "start", "schema": O.SCHEMA_MON, "at": start + off, "at_mono": start, **FROZEN}]
    for t, proc_counts, unattr in samples:
        recs.append({"kind": "sample", "t0": t + off, "t1": t + 0.1 + off, "m0": t, "m1": t + 0.1,
                     "ok": proc_counts is not None,
                     "attribution": None if proc_counts is None else
                     {"processes": dict(zip(("own", "foreign", "unknown"), proc_counts)),
                      "unattributed_mib": unattr}})
    recs += [{"kind": "gap", "from": a, "to": b} for a, b in gaps]
    recs.append({"kind": "end", "at": end + off, "at_mono": end})
    return recs


def rule(recs, interval):
    return O.occupancy_rule(recs, interval, **FROZEN)


CLEAN = [(t, (1, 0, 0), 0) for t in range(10, 90)]


def at(t, counts, unattr=0):
    return [(x, counts, unattr) if x == t else (x, c, u) for x, c, u in CLEAN]


def test_rule_clean_interval_valid_never_establishes_isolation():
    r = rule(log(CLEAN), (20.0, 40.0))
    assert r["timing_valid"] and not r["occupancy_invalidates"] and not r["stop_useful_work"] and r["reasons"] == []
    assert r["establishes_isolation"] is False and r["bracketing"] == {"before": True, "after": True}
    assert r["signal_or_wait_on_foreign"] is False and r["automatic_replacement"] is False


@pytest.mark.parametrize("samples,why", [
    (at(30, (1, 1, 0)), "foreign"),
    (at(30, (1, 0, 1)), "unresolved"),
    (at(30, (1, 0, 0), 500), "unresolved"),
    (at(30, None), "failed"),
])
def test_rule_invalidates(samples, why):
    r = rule(log(samples), (20.0, 40.0))
    assert not r["timing_valid"] and r["occupancy_invalidates"] and r["stop_useful_work"] and r["retain_incident"]
    assert r["establishes_isolation"] is False
    assert any(why in x for x in r["reasons"])


def test_rule_gap_and_coverage():
    assert not rule(log(CLEAN, gaps=[(25.0, 27.0)]), (20.0, 40.0))["timing_valid"]
    assert rule(log(CLEAN, gaps=[(45.0, 47.0)]), (20.0, 40.0))["timing_valid"]
    assert not rule(log(CLEAN, gaps=[("x", 1)]), (20.0, 40.0))["timing_valid"]
    assert not rule(log(CLEAN, start=25.0), (20.0, 40.0))["timing_valid"]
    assert not rule(log(CLEAN, end=35.0), (20.0, 40.0))["timing_valid"]
    assert not rule(log([]), (20.0, 40.0))["timing_valid"]
    with pytest.raises(O.OccupancyError):
        rule(log(CLEAN), (40.0, 20.0))


def test_rule_records_without_monotonic_time_invalid():
    recs = log(CLEAN)
    del recs[5]["m1"]
    r = rule(recs, (20.0, 40.0))
    assert r["timing_valid"] is False and any("monotonic" in x for x in r["reasons"])


def test_F4_occupancy_first_seen_in_the_bracketing_sample_after_the_end_invalidates():
    """Local's F4 FINDING, flipped: clean sample at 40.0-40.1 overlaps b = 40.05; foreign first seen in
    the next sample (41.0): the co-tenant may have started before b. Uncertain overlap invalidates."""
    r = rule(log(at(41, (1, 1, 0))), (20.0, 40.05))
    assert r["timing_valid"] is False and r["foreign_samples"] == 1


def test_F4_occupancy_last_seen_in_the_bracketing_sample_before_the_start_invalidates():
    r = rule(log(at(19, (1, 1, 0))), (19.95, 40.0))
    assert r["timing_valid"] is False and r["foreign_samples"] == 1


def test_F4_missing_or_failed_bracketing_sample_invalidates():
    r = rule(log([x for x in CLEAN if x[0] <= 40]), (20.0, 40.05))      # no sample wholly after b
    assert r["timing_valid"] is False and any("wholly after" in x for x in r["reasons"])
    r = rule(log([x for x in CLEAN if x[0] >= 20]), (20.05, 40.0))      # no sample wholly before a
    assert r["timing_valid"] is False and any("wholly before" in x for x in r["reasons"])
    r = rule(log(at(41, None)), (20.0, 40.05))
    assert r["timing_valid"] is False and any("failed" in x for x in r["reasons"])


def test_occupancy_beyond_the_bracketing_samples_fails_closed():
    """Late detection after a clean bracketing sample needs independent onset evidence (missing-data
    item 4, Science r2), which a poll log cannot supply; earlier occupancy needs a verified clean reset
    (item 2), which this log does not show. Both invalidate."""
    r = rule(log(at(60, (0, 1, 0))), (20.0, 40.0))
    assert r["timing_valid"] is False and any("onset evidence" in x for x in r["reasons"])
    assert r["contaminated_samples_outside_window"] == {"before": 0, "after": 1}
    assert rule(log(at(12, None)), (20.0, 40.0))["timing_valid"] is True     # a gap outside the window
    r = rule(log(at(12, (1, 0, 1))), (20.0, 40.0))
    assert r["timing_valid"] is False and any("clean reset" in x for x in r["reasons"])
    assert r["contaminated_samples_outside_window"] == {"before": 1, "after": 0}
