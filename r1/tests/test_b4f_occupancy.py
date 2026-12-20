"""§4F owned-resource diagnostic, occupancy monitor and foreign-occupancy rule (compute -75 add. 115/116).

CPU only. A fake ``/proc`` tree stands in for Ada; field formats follow the 20 Dec 13:09Z read-only
check (``/proc/<pid>/{stat,status,cgroup}`` readable for other users' pids, ``exe``/``fd`` not).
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
OWNED = O.Owned(uid=ME, roots=(LANE, LAUNCH))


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
    mkproc(p, 200, uid=OTHER, cgroup="/user.slice/user-2001.slice/session-9.scope")
    mkproc(p, 300, uid=ME, cgroup="/user.slice/user-1008.slice/session-575596.scope")  # same uid, not ours
    mkproc(p, 400, uid=OTHER, cgroup=None, stat=True, status=False)                   # status unreadable
    mkproc(p, 500, uid=ME, cgroup=LANE + "-evil.scope")                                 # prefix trap
    mkproc(p, 600, uid=ME, euid=OTHER, cgroup=LANE)                                    # euid differs
    return p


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


def test_no_process_name_is_queried():
    assert all("name" not in q for q in O.APPS_QUERY)
    calls = []

    class R:
        def __init__(self, out):
            self.stdout = out

    def run(argv, **kw):
        calls.append(argv)
        return R(f"{U6}, 5, 0\n" if "--query-gpu" in argv[1] else f"{U6}, 100, 7\n")
    card, apps = O.nvidia_smi_sampler(U6, run=run)()
    assert card == {"used_mib": 5, "utilization": 0} and apps == [(U6, 100, 7)]
    assert not any("name" in a for argv in calls for a in argv)


# ------------------------------------------------------------------ ownership

@pytest.mark.parametrize("pid,want", [
    (100, O.OWN), (101, O.OWN), (200, O.FOREIGN), (300, O.UNKNOWN), (400, O.UNKNOWN),
    (500, O.UNKNOWN), (600, O.UNKNOWN), (999, O.UNKNOWN)])
def test_classify(proc, pid, want):
    assert O.classify(pid, OWNED, proc=proc) == want


def test_recorded_start_mismatch_is_unknown(proc):
    assert O.classify(100, O.Owned(ME, (LANE,), {100: "proc:555"}), proc=proc) == O.OWN
    assert O.classify(100, O.Owned(ME, (LANE,), {100: "proc:554"}), proc=proc) == O.UNKNOWN


def test_recorded_own_pid_reused_by_other_user_is_unknown_not_foreign(proc):
    owned = O.Owned(ME, (LANE,), {200: "proc:7"})   # pid 200 was ours with another start
    assert O.classify(200, owned, proc=proc) == O.UNKNOWN


def test_start_changes_during_read_is_unknown(proc, monkeypatch):
    seq = iter(["proc:1", "proc:2"])
    monkeypatch.setattr(O, "_start", lambda p, pid: next(seq))
    assert O.classify(100, OWNED, proc=proc) == O.UNKNOWN


@pytest.mark.parametrize("roots", [(), ("/",), ("/user.slice/user-1008.slice/user@1008.service",),
                                   ("/user.slice/user-1008.slice/user@1008.service/app.slice",),
                                   (LANE + "/",), ("relative.scope",)])
def test_owned_roots_must_be_specific(roots):
    with pytest.raises(O.OccupancyError):
        O.Owned(ME, roots)


# ------------------------------------------------------------------ diagnostic

def test_diagnostic_2b_like_foreign_only(proc):
    # 2b post-probe shape: one process, 43.87 GB, ours gone. Here the residual is a foreign pid.
    whole = {"drained": False, "processes": 1}
    d = O.diagnostic(U6, [(U6, 200, 41830)], {"used_mib": 41835, "utilization": 100}, OWNED,
                     idle_memory_mib=5, whole_card=whole, proc=proc)
    assert d["diagnostic_only"] is True and "pass" not in d
    assert d["binding_whole_card"] is whole
    assert d["foreign_present"] and d["ownership_reconciled"] and d["own_resources_released"]
    assert d["processes"] == {"own": 0, "foreign": 1, "unknown": 0} and d["own_pids"] == []
    assert "200" not in json.dumps({k: v for k, v in d.items() if k != "binding_whole_card"})


def test_diagnostic_own_left_and_unknown_fail_closed(proc):
    d = O.diagnostic(U6, [(U6, 100, 300)], {"used_mib": 305, "utilization": 3}, OWNED,
                     idle_memory_mib=5, proc=proc)
    assert d["own_pids"] == [100] and not d["own_resources_released"] and d["ownership_reconciled"]
    d = O.diagnostic(U6, [(U6, 300, 300)], {"used_mib": 305, "utilization": 3}, OWNED,
                     idle_memory_mib=5, proc=proc)
    assert not d["ownership_reconciled"] and not d["own_resources_released"]


def test_unattributed_memory_fails_closed(proc):
    # no listed pid, but 2 GiB above idle (e.g. a context whose pid is gone)
    d = O.diagnostic(U6, [], {"used_mib": 2053, "utilization": 0}, OWNED, idle_memory_mib=5, proc=proc)
    assert d["unattributed_mib"] == 2048 and not d["ownership_reconciled"] and not d["own_resources_released"]
    d = O.diagnostic(U6, [], {"used_mib": 15, "utilization": 0}, OWNED, idle_memory_mib=5, proc=proc)
    assert d["own_resources_released"]


def test_own_memory_na_is_unknown(proc):
    d = O.diagnostic(U6, [(U6, 100, None)], {"used_mib": 5, "utilization": 0}, OWNED,
                     idle_memory_mib=5, proc=proc)
    assert d["processes"]["unknown"] == 1 and not d["own_resources_released"]


def test_other_cards_ignored(proc):
    d = O.diagnostic(U6, [(U5, 200, 9999)], {"used_mib": 5, "utilization": 0}, OWNED,
                     idle_memory_mib=5, proc=proc)
    assert d["processes"] == {"own": 0, "foreign": 0, "unknown": 0} and d["own_resources_released"]


# ------------------------------------------------------------------ monitor

class Clock:
    def __init__(self, t=1000.0):
        self.t = t

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


def test_monitor_records_counts_gaps_and_events(proc, tmp_path):
    clk = Clock()
    script = iter([
        ({"used_mib": 305, "utilization": 50}, [(U6, 100, 300)]),
        ({"used_mib": 305, "utilization": 50}, [(U6, 100, 300)]),
        RuntimeError("nvidia-smi timeout"),
        ({"used_mib": 41835, "utilization": 100}, [(U6, 100, 300), (U6, 200, 41530)]),
    ] + [({"used_mib": 5, "utilization": 0}, [])] * 20)

    def sampler():
        x = next(script)
        if isinstance(x, Exception):
            clk.t += 1.2
            raise x
        return x
    events = []
    out = tmp_path / "mon.jsonl"
    m = O.Monitor(U6, OWNED, out, sampler=sampler, idle_memory_mib=5, cadence_s=0.5, proc=proc,
                  clock=clk, sleep=clk.sleep, on_event=events.append)
    s = m.run(until=1005.0)
    recs = O.read_log(out)
    assert recs[0]["kind"] == "start" and recs[-1]["kind"] == "end" and s["gaps"] == 1
    assert any(e["kind"] == "gap" for e in events)
    occ = [e for e in events if e["kind"] == "occupancy"]
    assert occ and occ[0]["foreign"] == 1
    text = out.read_text()
    assert '"own_pids": [100]' in text and "200" not in text.replace("1200", "")
    fails = [r for r in recs if r["kind"] == "sample" and not r["ok"]]
    assert len(fails) == 1 and fails[0]["attribution"] is None


def test_monitor_cadence_bound(proc, tmp_path):
    with pytest.raises(O.OccupancyError):
        O.Monitor(U6, OWNED, tmp_path / "m", sampler=lambda: None, idle_memory_mib=5, cadence_s=1.5)


def test_monitor_has_no_containment_imports():
    tree = ast.parse(Path(O.__file__).read_text())
    mods = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    mods |= {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    assert not any(m and ("b4f" in m or "r1" in m) for m in mods), mods


# ------------------------------------------------------------------ rule

def log(samples, start=0.0, end=100.0, gaps=()):
    recs = [{"kind": "start", "at": start}]
    for t, proc_counts, unattr in samples:
        recs.append({"kind": "sample", "t0": t, "t1": t + 0.1, "ok": proc_counts is not None,
                     "attribution": None if proc_counts is None else
                     {"processes": dict(zip(("own", "foreign", "unknown"), proc_counts)),
                      "unattributed_mib": unattr}})
    recs += [{"kind": "gap", "from": a, "to": b} for a, b in gaps]
    recs.append({"kind": "end", "at": end})
    return recs


CLEAN = [(t, (1, 0, 0), 0) for t in range(10, 90)]


def test_rule_clean_interval_valid():
    r = O.occupancy_rule(log(CLEAN), (20.0, 40.0))
    assert r["timing_valid"] and not r["stop_useful_work"] and r["reasons"] == []
    assert r["signal_or_wait_on_foreign"] is False and r["automatic_replacement"] is False


@pytest.mark.parametrize("mut,why", [
    (lambda s: s + [(30, (1, 1, 0), 0)], "foreign"),
    (lambda s: s + [(30, (1, 0, 1), 0)], "unresolved"),
    (lambda s: s + [(30, (1, 0, 0), 500)], "unresolved"),
    (lambda s: s + [(30, None, 0)], "failed"),
])
def test_rule_invalidates(mut, why):
    r = O.occupancy_rule(log(mut(CLEAN)), (20.0, 40.0))
    assert not r["timing_valid"] and r["stop_useful_work"] and r["retain_incident"]
    assert any(why in x for x in r["reasons"])


def test_rule_gap_and_coverage():
    assert not O.occupancy_rule(log(CLEAN, gaps=[(25.0, 27.0)]), (20.0, 40.0))["timing_valid"]
    assert O.occupancy_rule(log(CLEAN, gaps=[(45.0, 47.0)]), (20.0, 40.0))["timing_valid"]
    assert not O.occupancy_rule(log(CLEAN, start=25.0), (20.0, 40.0))["timing_valid"]
    assert not O.occupancy_rule(log(CLEAN, end=35.0), (20.0, 40.0))["timing_valid"]
    assert not O.occupancy_rule(log([]), (20.0, 40.0))["timing_valid"]
    with pytest.raises(O.OccupancyError):
        O.occupancy_rule(log(CLEAN), (40.0, 20.0))


def test_foreign_outside_interval_does_not_invalidate():
    r = O.occupancy_rule(log(CLEAN + [(95, (0, 1, 0), 0)], end=100.0), (20.0, 40.0))
    assert r["timing_valid"]
