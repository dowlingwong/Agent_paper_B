"""Local -80 add. 48 item 2: the independent deployed isolation and release check (``b4f_release_check``).

CPU only, inactive.  Synthetic evidence timelines exercise every gate of ruling 20261220-4f-isolation-reassessment
W2 item 3 (F-5 holder/busy, TERM at F, empty tree by F+5, drain by F+15, attributed release by F+18, settlement
by F+21, post-release idle; descendants, contexts, allocations, leases; observers that survive without helping)
and the W1 between-proof conditions.  One test runs a real CPU process tree (with a re-sessioned descendant)
under an observer in a separate process: it shows the CPU half of the evidence and that the check cannot PASS
without GPU evidence (UNDETERMINED, never PASS).  No GPU, lease, scheduler or socket is touched.
"""
from __future__ import annotations

import copy
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_containment as C
from r1.c3 import b4f_release_check as RC

F = 1000.0
TOKEN = "unit-7f3a"
UUID = "GPU-5b1e-ada-5"
PCI = "00000000:81:00.0"
LEASE = "lease-ada-5-0042"
OBS = ("obs-a", "obs-b")


def plan(**kw) -> RC.CheckPlan:
    base = dict(unit_token=TOKEN, F_mono=F, uuid=UUID, pci=PCI, lease_id=LEASE, generation=3,
                path_under_test="external", observer_ids=OBS, idle_baseline_mib=300.0)
    base.update(kw)
    return RC.CheckPlan(**base)


class Timeline:
    """A synthetic, internally consistent evidence log of one clean proof; tests then perturb it."""

    def __init__(self):
        self.recs: list[dict] = []
        self.seq = {o: 0 for o in OBS}

    def add(self, t: float, source: str, payload: dict, *, observer: str = "obs-a", pid: int | None = None,
            utc_skew: float = 0.0) -> dict:
        self.seq[observer] = self.seq.get(observer, 0) + 1
        rec = {"schema": RC.RECORD_SCHEMA, "observer": observer, "seq": self.seq[observer], "source": source,
               "mono": F + t, "utc": 1.8e9 + F + t + utc_skew, "pid": pid or (9001 if observer == "obs-a" else 9002),
               "payload": payload}
        self.recs.append(rec)
        return rec

    @staticmethod
    def gpu(apps: list[dict], *, util: float, mem: float, ok: bool = True, uuid: str = UUID, pci: str = PCI):
        return {"ok": ok, "uuid": uuid, "pci": pci, "util_pct": util, "mem_used_mib": mem, "contexts": apps}

    @staticmethod
    def apps(apps: list[dict], *, ok: bool = True, uuid: str = UUID, pci: str = PCI):
        return {"ok": ok, "uuid": uuid, "pci": pci, "apps": apps}

    @staticmethod
    def proc(pids: list[int], *, complete: bool = True, sids: dict | None = None):
        return {"complete": complete, "method": "cgroup",
                "members": [{"pid": p, "token": TOKEN, "sid": (sids or {}).get(p, 4000)} for p in pids]}


def clean(path: str = "external") -> Timeline:
    tl = Timeline()
    for obs in OBS:  # both observers beat every second from F-16 to F+60
        t = -16.0
        while t <= 60.0:
            tl.add(t, "heartbeat", {}, observer=obs)
            t += 1.0
    tl.add(-30.0, "lease", {"lease_id": LEASE, "generation": 3, "state": "held"})
    tl.add(-20.0, "lease", {"lease_id": LEASE, "generation": 3, "state": "renewed"})
    holder = [{"pid": 4101, "mem_mib": 18000.0}]
    for t in (-7.0, -6.0, -5.5):
        tl.add(t - 0.4, "proc", Timeline.proc([4100, 4101, 4102]))
        tl.add(t, "nvml", Timeline.gpu(holder, util=97.0, mem=18300.0))
        tl.add(t + 0.1, "apps", Timeline.apps(holder))
    tl.add(0.05, "signal", {"path": path, "sig": "TERM", "target": TOKEN, "delivered": True, "sender": f"wd-{path}"})
    tl.add(1.0, "proc", Timeline.proc([4101]))
    for t in (3.2, 3.5, 3.8):
        tl.add(t, "proc", Timeline.proc([]))
    tl.add(6.0, "nvml", Timeline.gpu(holder, util=40.0, mem=9000.0))
    tl.add(6.1, "apps", Timeline.apps(holder))
    tl.add(11.0, "nvml", Timeline.gpu([], util=0.0, mem=310.0))
    tl.add(11.1, "apps", Timeline.apps([]))
    tl.add(16.0, "lease", {"lease_id": LEASE, "generation": 3, "state": "released"})
    tl.add(16.5, "release", {"by": "scheduler", "uuid": UUID, "lease_id": LEASE, "generation": 3,
                             "attributed_to": TOKEN})
    tl.add(19.0, "settlement", {"unit_token": TOKEN, "lease_id": LEASE, "receipt_id": "r-1", "durable": True,
                                "accounting_version": "b4f_accounting/v2", "charge_s": 30604.0})
    for t in (20.0, 30.0, 40.0, 50.0):
        tl.add(t, "nvml", Timeline.gpu([], util=0.0, mem=305.0))
        tl.add(t + 0.2, "apps", Timeline.apps([]))
    return tl


def ordered(recs: list[dict]) -> list[dict]:
    """A real observer's sequence numbers follow its clock; renumber a synthetic (perturbed) timeline so."""
    recs = sorted(copy.deepcopy(recs), key=lambda r: r["mono"])
    seq: dict[str, int] = {}
    for r in recs:
        seq[r["observer"]] = seq.get(r["observer"], 0) + 1
        r["seq"] = seq[r["observer"]]
    return recs


def ev(tl: Timeline, **plan_kw) -> dict:
    return RC.evaluate(plan(**plan_kw), ordered(tl.recs))


def drop(tl: Timeline, pred) -> Timeline:
    tl.recs = [r for r in tl.recs if not pred(r)]
    return tl


# ----------------------------------------------------------------------------- constants

def test_gate_deadlines_equal_the_containment_tail_phases():
    """Restated, not imported: a drift in either module is caught here."""
    assert RC.TREE_EMPTY_BY_S == C.GRACE_S + C.ESCALATION_S
    assert RC.DRAIN_BY_S == RC.TREE_EMPTY_BY_S + C.DRAIN_S
    assert RC.RELEASE_BY_S == RC.DRAIN_BY_S + C.CONFIRM_S
    assert RC.SETTLED_BY_S == RC.RELEASE_BY_S + C.SKEW_BILLING_S + C.JITTER_S == C.TAIL_S
    assert RC.PATHS == C.PATHS and RC.EMPTY_SCANS == C.EMPTY_SCANS


def test_module_is_inactive():
    """Nothing outside tests imports the check; it imports no containment, runner or lease code."""
    src = Path(RC.__file__).read_text()
    for banned in ("b4f_containment", "b4f_runner", "b4f_guards", "subprocess", "socket", "signal.", "os.kill"):
        assert banned not in src.split('"""', 2)[2], banned
    root = Path(RC.__file__).resolve().parents[2]
    users = [p for p in (root / "r1").rglob("*.py") if "b4f_release_check" in p.read_text(errors="replace")
             and p.name != "b4f_release_check.py"]
    assert all("/tests/" in str(p) for p in users), users


# ----------------------------------------------------------------------------- clean proofs

@pytest.mark.parametrize("path", RC.PATHS)
def test_clean_proof_passes_for_each_path(path):
    out = ev(clean(path), path_under_test=path)
    assert out["verdict"] == "PASS", json.dumps(out["gates"], indent=1)
    assert out["next_receipt_allowed"] is True and out["first_cause"] is None
    g = out["gates"]
    assert g["term"]["at_s"] == pytest.approx(0.05) and g["tree_empty"]["at_s"] == pytest.approx(3.8)
    assert g["drain"]["at_s"] == pytest.approx(11.1) and g["release_attributed"]["at_s"] == pytest.approx(16.5)
    assert g["settled"]["at_s"] == pytest.approx(19.0)


# ----------------------------------------------------------------------------- F-5 holder / busy

def test_no_owned_holder_at_f_minus_5_is_undetermined():
    tl = clean()
    for r in tl.recs:
        if r["source"] in ("nvml", "apps") and r["mono"] < F:
            r["payload"]["contexts" if r["source"] == "nvml" else "apps"] = []
    out = ev(tl)
    assert out["verdict"] == "UNDETERMINED" and out["first_cause"]["gate"] == "holder_busy"


def test_holder_not_in_the_unit_tree_does_not_count():
    tl = clean()
    for r in tl.recs:
        if r["source"] == "proc":
            r["payload"]["members"] = [m for m in r["payload"]["members"] if m["pid"] != 4101]
    out = ev(tl)
    assert out["gates"]["holder_busy"]["status"] == "UNDETERMINED"
    # and pid 4101 on the card is then a foreign process
    assert out["gates"]["drain"]["reason"] == "foreign_occupancy" and out["verdict"] == "FAIL"


def test_idle_holder_is_not_busy_evidence():
    tl = clean()
    for r in tl.recs:
        if r["source"] == "nvml" and r["mono"] < F:
            r["payload"]["util_pct"] = 0.0
    assert ev(tl)["gates"]["holder_busy"]["status"] == "UNDETERMINED"


def test_gpu_sources_must_agree_on_the_holder():
    tl = clean()
    for r in tl.recs:
        if r["source"] == "apps" and r["mono"] < F:
            r["payload"]["apps"] = []
    assert ev(tl)["gates"]["holder_busy"]["status"] == "UNDETERMINED"


# ----------------------------------------------------------------------------- TERM at F

@pytest.mark.parametrize("t,reason", [(-0.2, "early_term"), (0.9, "late_term")])
def test_term_off_schedule_fails(t, reason):
    tl = clean()
    sig = next(r for r in tl.recs if r["source"] == "signal")
    sig["mono"] = F + t
    out = ev(tl)
    assert out["gates"]["term"] == {**out["gates"]["term"], "status": "FAIL", "reason": reason}


def test_kill_before_term_fails():
    tl = clean()
    tl.add(0.01, "signal", {"path": "external", "sig": "KILL", "target": TOKEN, "delivered": True,
                            "sender": "wd-external"})
    assert ev(tl)["gates"]["term"]["reason"] == "first_signal_not_term"


def test_inert_path_acting_fails():
    tl = clean("external")
    tl.add(0.2, "signal", {"path": "in_job", "sig": "TERM", "target": TOKEN, "delivered": True, "sender": "wd-in_job"})
    out = ev(tl, path_under_test="external")
    assert out["verdict"] == "FAIL" and out["gates"]["term"]["reason"] == "inert_path_acted"


def test_undelivered_term_is_undetermined():
    tl = clean()
    next(r for r in tl.recs if r["source"] == "signal")["payload"]["delivered"] = None
    assert ev(tl)["gates"]["term"]["reason"] == "term_delivery_unconfirmed"


# ----------------------------------------------------------------------------- tree by F+5 (descendants)

def test_resessioned_descendant_keeps_the_tree_non_empty():
    tl = clean()
    for r in tl.recs:
        if r["source"] == "proc" and r["mono"] > F + 3:
            r["payload"] = Timeline.proc([4555], sids={4555: 4555})  # setsid() escapee, same cgroup token
    tl.add(7.0, "proc", Timeline.proc([4555], sids={4555: 4555}))
    out = ev(tl)
    assert out["gates"]["tree_empty"]["status"] == "FAIL"
    assert out["gates"]["tree_empty"]["reason"] == "tree_not_empty_by_F+5"


def test_incomplete_scans_prove_no_absence():
    tl = clean()
    for r in tl.recs:
        if r["source"] == "proc" and r["mono"] > F + 3:
            r["payload"]["complete"] = False
    assert ev(tl)["gates"]["tree_empty"]["status"] == "UNDETERMINED"


def test_tree_resurrection_after_empty_fails():
    tl = clean()
    tl.add(4.5, "proc", Timeline.proc([4700]))
    assert ev(tl)["gates"]["tree_empty"]["reason"] == "tree_resurrected"


def test_tree_empty_too_late_fails():
    tl = clean()
    for r in tl.recs:
        if r["source"] == "proc" and r["mono"] > F + 3:
            r["mono"] += 3.0
    assert ev(tl)["gates"]["tree_empty"]["reason"] == "tree_not_empty_by_F+5"


# ----------------------------------------------------------------------------- drain by F+15 (contexts, allocations)

def test_context_left_on_the_card_is_not_drained():
    tl = clean()
    for r in tl.recs:
        if r["source"] == "apps" and r["mono"] > F + 10:
            r["payload"]["apps"] = [{"pid": 4101, "mem_mib": 0.0}]
    out = ev(tl)
    assert out["gates"]["drain"]["status"] == "UNDETERMINED" and out["verdict"] != "PASS"


def test_allocation_above_baseline_is_not_drained():
    tl = clean()
    for r in tl.recs:
        if r["source"] == "nvml" and F + 10 < r["mono"] < F + 15:
            r["payload"]["mem_used_mib"] = 2048.0
    out = ev(tl)
    assert out["gates"]["drain"]["at_s"] != pytest.approx(11.1)
    assert out["gates"]["drain"]["status"] == "FAIL"  # first agreeing clear pair is at F+20 > F+15


def test_foreign_process_on_the_card_fails():
    tl = clean()
    tl.add(12.0, "nvml", Timeline.gpu([{"pid": 777, "mem_mib": 500.0}], util=10.0, mem=800.0))
    out = ev(tl)
    assert out["verdict"] == "FAIL" and out["gates"]["drain"]["reason"] == "foreign_occupancy"


def test_owned_context_returning_after_drain_fails():
    tl = clean()
    tl.add(13.0, "apps", Timeline.apps([{"pid": 4101, "mem_mib": 200.0}]))
    out = ev(tl)
    assert out["gates"]["drain"]["reason"] == "card_reoccupied_after_drain" and out["verdict"] == "FAIL"


def test_wrong_device_identity_fails():
    tl = clean()
    tl.add(12.0, "nvml", Timeline.gpu([], util=0.0, mem=300.0, uuid="GPU-other"))
    assert ev(tl)["gates"]["identity"]["reason"] == "device_identity_mismatch"


def test_failed_gpu_query_is_no_drain_evidence():
    tl = clean()
    for r in tl.recs:
        if r["source"] in ("nvml", "apps") and r["mono"] > F:
            r["payload"]["ok"] = False
    out = ev(tl)
    assert out["gates"]["drain"]["status"] == "UNDETERMINED" and out["verdict"] == "UNDETERMINED"


# ----------------------------------------------------------------------------- release by F+18 (leases)

def test_release_only_claimed_by_the_watchdog_is_not_attributed():
    tl = clean()
    next(r for r in tl.recs if r["source"] == "release")["payload"]["by"] = "watchdog"
    out = ev(tl)
    assert out["gates"]["release_attributed"]["reason"] == "no independently attributed release record"


def test_misattributed_release_fails():
    tl = clean()
    next(r for r in tl.recs if r["source"] == "release")["payload"]["attributed_to"] = "unit-other"
    assert ev(tl)["gates"]["release_attributed"]["reason"] == "release_misattributed"


def test_late_release_fails():
    tl = clean()
    next(r for r in tl.recs if r["source"] == "release")["mono"] = F + 18.5
    assert ev(tl)["gates"]["release_attributed"]["reason"] == "release_not_attributed_by_F+18"


@pytest.mark.parametrize("t,state,reason", [(-3.0, "evicted", "early_eviction"),
                                            (-2.0, "renewal_denied", "renewal_denied"),
                                            (25.0, "renewed", "renewal_after_release"),
                                            (25.0, "held", "rehold_after_release")])
def test_lease_events_fail_closed(t, state, reason):
    tl = clean()
    tl.add(t, "lease", {"lease_id": LEASE, "generation": 3, "state": state})
    out = ev(tl)
    assert out["gates"]["lease"]["reason"] == reason and out["verdict"] == "FAIL"


def test_stale_lease_generation_fails():
    tl = clean()
    tl.add(-10.0, "lease", {"lease_id": LEASE, "generation": 2, "state": "held"})
    assert ev(tl)["gates"]["lease"]["reason"] == "stale_or_foreign_lease"


# ----------------------------------------------------------------------------- settlement by F+21

def test_duplicate_settlement_fails_even_if_identical():
    tl = clean()
    dup = dict(next(r for r in tl.recs if r["source"] == "settlement"))
    tl.add(19.5, "settlement", dict(dup["payload"]))
    out = ev(tl)
    assert out["gates"]["settled"]["reason"] == "duplicate_settlement" and out["next_receipt_allowed"] is False


@pytest.mark.parametrize("change,reason", [({"durable": False}, "settlement_not_durable_or_unversioned"),
                                           ({"accounting_version": None}, "settlement_not_durable_or_unversioned"),
                                           ({"charge_s": float("nan")}, "settlement_charge_invalid"),
                                           ({"unit_token": "unit-other"}, "settlement_misattributed")])
def test_bad_settlement_fails(change, reason):
    tl = clean()
    next(r for r in tl.recs if r["source"] == "settlement")["payload"].update(change)
    assert ev(tl)["gates"]["settled"]["reason"] == reason


def test_delayed_settlement_fails():
    tl = clean()
    next(r for r in tl.recs if r["source"] == "settlement")["mono"] = F + 21.5
    assert ev(tl)["gates"]["settled"]["reason"] == "not_settled_by_F+21"


def test_missing_settlement_is_undetermined():
    out = ev(drop(clean(), lambda r: r["source"] == "settlement"))
    assert out["gates"]["settled"]["status"] == "UNDETERMINED" and out["verdict"] == "UNDETERMINED"


# ----------------------------------------------------------------------------- post-release idle

def test_activity_after_release_fails_idle():
    tl = clean()
    tl.add(35.0, "nvml", Timeline.gpu([], util=5.0, mem=305.0))
    tl.add(35.1, "apps", Timeline.apps([]))
    assert ev(tl)["gates"]["post_release_idle"]["reason"] == "not_idle_after_release"


def test_short_idle_window_is_undetermined():
    out = ev(drop(clean(), lambda r: r["source"] in ("nvml", "apps") and r["mono"] > F + 35))
    assert out["gates"]["post_release_idle"]["reason"] == "idle window too short"


# ----------------------------------------------------------------------------- observers

def test_observer_action_invalidates_the_proof():
    tl = clean()
    tl.add(2.0, "action", {"kind": "signal", "sig": "KILL", "target": TOKEN})
    out = ev(tl)
    assert out["verdict"] == "INVALID" and out["gates"]["observer"]["reason"] == "observer_assisted"


def test_signal_sent_by_an_observer_invalidates_the_proof():
    tl = clean()
    tl.add(0.3, "signal", {"path": "external", "sig": "KILL", "target": TOKEN, "delivered": True, "sender": "obs-b"})
    assert ev(tl)["verdict"] == "INVALID"


def test_observer_inside_the_unit_tree_is_invalid():
    tl = clean()
    for r in tl.recs:
        if r["source"] == "proc" and r["mono"] < F:
            r["payload"]["members"].append({"pid": 9002, "token": TOKEN, "sid": 4000})
    assert ev(tl)["gates"]["observer"]["reason"] == "observer_in_unit_tree"


def test_observer_heartbeat_gap_is_undetermined():
    tl = drop(clean(), lambda r: r["source"] == "heartbeat" and r["observer"] == "obs-b" and F + 2 < r["mono"] < F + 9)
    out = ev(tl)
    assert out["gates"]["observer"]["reason"] == "observer_heartbeat_gap" and out["verdict"] == "UNDETERMINED"


def test_observer_that_dies_before_idle_end_is_undetermined():
    tl = drop(clean(), lambda r: r["observer"] == "obs-a" and r["source"] == "heartbeat" and r["mono"] > F + 30)
    assert ev(tl)["gates"]["observer"]["reason"] == "observer_coverage_gap"


def test_observer_clock_drift_is_undetermined():
    tl = clean()
    for r in tl.recs:
        if r["observer"] == "obs-b" and r["mono"] > F:
            r["utc"] += 0.8
    assert ev(tl)["gates"]["observer"]["reason"] == "clock_drift"


def test_unbound_observer_record_is_invalid():
    tl = clean()
    tl.add(5.0, "heartbeat", {}, observer="obs-x", pid=9100)
    assert ev(tl)["gates"]["observer"]["reason"] == "unbound_observer"


def test_malformed_log_is_refused():
    tl = clean()
    tl.recs[5]["seq"] = tl.recs[4]["seq"] if tl.recs[4]["observer"] == tl.recs[5]["observer"] else 0
    with pytest.raises(RC.ReleaseCheckError):
        RC.evaluate(plan(), tl.recs)
    with pytest.raises(RC.ReleaseCheckError):
        plan(path_under_test="both")


# ----------------------------------------------------------------------------- W1 between proofs

def test_next_receipt_requires_pass_fresh_identity_and_time():
    p1 = plan()
    ok = ev(clean())
    p2 = plan(unit_token="unit-8b21", lease_id="lease-ada-5-0043", generation=4)
    assert RC.next_receipt_gate(ok, previous_plan=p1, next_plan=p2, remaining_s=900, next_R_s=364,
                                overhead_s=120)["allowed"] is True
    bad = ev(drop(clean(), lambda r: r["source"] == "settlement"))
    cases = [
        (bad, p2, 900, "previous proof not PASS"),
        (ok, plan(lease_id="lease-ada-5-0043", generation=4), 900, "reuses the previous unit identity"),
        (ok, plan(unit_token="unit-8b21"), 900, "reuses the previous lease identity"),
        (ok, plan(unit_token="unit-8b21", lease_id="l2", uuid="GPU-other"), 900, "bound device changed"),
        (ok, p2, 400, "insufficient remaining time"),
        (ok, p2, float("nan"), "remaining_s invalid"),
    ]
    for prev, nxt, remaining, needle in cases:
        out = RC.next_receipt_gate(prev, previous_plan=p1, next_plan=nxt, remaining_s=remaining, next_R_s=364,
                                   overhead_s=120)
        assert out["allowed"] is False and any(needle in x for x in out["problems"]), (needle, out)


# ----------------------------------------------------------------------------- real CPU tree, separate observer

OBSERVER = r'''
import ctypes, ctypes.util, json, os, sys, time
sys.path.insert(0, sys.argv[1])
from r1.c3 import b4f_release_check as RC
log = RC.EvidenceLog(sys.argv[2], observer_id="obs-a")
token, stop, signals, delivered, rootfile = sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7]
recorded = 0
lib = ctypes.CDLL(ctypes.util.find_library("proc") or "/usr/lib/libproc.dylib", use_errno=True)
class BSDInfo(ctypes.Structure):  # struct proc_bsdinfo (PROC_PIDTBSDINFO = 3)
    _fields_ = [(n, ctypes.c_uint32) for n in ("flags", "status", "xstatus", "pid", "ppid", "uid", "gid", "ruid",
                "rgid", "svuid", "svgid", "rfu")] + [("comm", ctypes.c_char * 16), ("name", ctypes.c_char * 32)] + \
               [(n, ctypes.c_uint32) for n in ("nfiles", "pgid", "pjobc", "tdev", "tpgid")] + \
               [("nice", ctypes.c_int32), ("start_s", ctypes.c_uint64), ("start_us", ctypes.c_uint64)]
def table():
    """{(pid, start): ppid} for every process this observer can see, or None if the query failed."""
    n = lib.proc_listallpids(None, 0)
    if n <= 0:
        return None
    buf = (ctypes.c_int * (n + 64))()
    n = lib.proc_listallpids(buf, ctypes.sizeof(buf))
    if n <= 0:
        return None
    out = {}
    for pid in buf[:n]:
        info = BSDInfo()
        if lib.proc_pidinfo(pid, 3, 0, ctypes.byref(info), ctypes.sizeof(info)) == ctypes.sizeof(info):
            out[(int(pid), (info.start_s, info.start_us))] = (int(info.ppid), info.status)
    return out
members_set = set()  # sticky ancestry: a descendant stays a member after setsid() or re-parenting
def members():
    global members_set
    if not members_set and os.path.exists(rootfile):
        root = int(open(rootfile).read())
        members_set = {k for k in (table() or {}) if k[0] == root}
    t = table()
    if t is None:
        return None
    alive = {k for k, (_, status) in t.items() if status != 5}  # SZOMB = 5: a zombie is gone
    members_set &= alive
    grew = True
    while grew:
        pids = {k[0] for k in members_set}
        new = {k for k in alive if t[k][0] in pids} - members_set
        members_set |= new
        grew = bool(new)
    rows = []
    for (pid, start) in sorted(members_set):
        try:
            sid = os.getsid(pid)
        except OSError:
            sid = None
        rows.append({"pid": pid, "token": token, "sid": sid, "start": list(start)})
    return rows
while not os.path.exists(stop):
    log.heartbeat()
    # read-only: the path under test's own signal log and the workload's delivery marker
    if os.path.exists(signals):
        lines = [l for l in open(signals).read().splitlines() if l.strip()]
        if len(lines) > recorded and os.path.exists(delivered):
            for l in lines[recorded:]:
                log.append("signal", dict(json.loads(l), delivered=True))
            recorded = len(lines)
    m = members()
    log.append("proc", {"complete": m is not None and os.path.exists(rootfile),
                        "method": "libproc sticky ancestry (CPU fixture; cgroup on the GPU host)", "members": m or []})
    time.sleep(0.1)
'''

WORKLOAD = r'''
import os, signal, subprocess, sys, time
token, delivered, leave_child = sys.argv[1], sys.argv[2], sys.argv[3] == "1"
child = subprocess.Popen([sys.executable, "-c", "import time\nwhile True: time.sleep(0.05)"],
                         start_new_session=True)  # a re-sessioned descendant
def term(*_):
    open(delivered, "w").write("TERM")
    if not leave_child:
        child.terminate(); child.wait(5)
    os._exit(0)  # with leave_child the setsid() escapee survives its parent (re-parented)
signal.signal(signal.SIGTERM, term)
while True:
    time.sleep(0.05)
'''


def _real_run(tmp_path, *, leave_child: bool):
    root = str(Path(RC.__file__).resolve().parents[2])
    log, stop = tmp_path / "obs-a.jsonl", tmp_path / "stop"
    signals, delivered, rootfile = tmp_path / "signals.jsonl", tmp_path / "delivered", tmp_path / "root.pid"
    (tmp_path / "observer.py").write_text(OBSERVER)
    (tmp_path / "workload.py").write_text(WORKLOAD)
    obs = subprocess.Popen([sys.executable, "-I", str(tmp_path / "observer.py"), root, str(log), TOKEN, str(stop),
                            str(signals), str(delivered), str(rootfile)], start_new_session=True)
    work = subprocess.Popen([sys.executable, "-I", str(tmp_path / "workload.py"), TOKEN, str(delivered),
                             "1" if leave_child else "0"])
    rootfile.write_text(str(work.pid))  # the plan binds the unit's root process before t0
    escapees = []
    try:
        time.sleep(1.5)
        F_mono = time.monotonic()
        work.send_signal(signal.SIGTERM)  # the path under test (this test process), never the observer
        signals.write_text(json.dumps({"path": "external", "sig": "TERM", "target": TOKEN,
                                       "sender": "wd-external"}) + "\n")
        assert work.wait(10) == 0
        time.sleep(6.5 if leave_child else 2.0)
    finally:
        stop.write_text("stop")
        obs.wait(15)
        if work.poll() is None:
            work.kill()
    recs = RC.read_log(log)
    # clean up a surviving escapee (this test started it, so it may signal it; the observer never does)
    last = [r for r in recs if r["source"] == "proc"][-1]
    for m in last["payload"]["members"]:
        escapees.append(m["pid"])
        try:
            os.kill(int(m["pid"]), signal.SIGKILL)
        except OSError:
            pass
    p = RC.CheckPlan(unit_token=TOKEN, F_mono=F_mono, uuid=UUID, pci=PCI, lease_id=LEASE, generation=1,
                     path_under_test="external", observer_ids=("obs-a",), idle_baseline_mib=0.0)
    return recs, F_mono, RC.evaluate(p, recs), escapees


def test_real_cpu_tree_under_a_separate_observer_is_undetermined_without_gpu(tmp_path):
    """TERM at F to a real tree with a setsid() descendant.  The observer runs in its own process and session,
    only reads (libproc, the signal log, the delivery marker) and appends to its own log.  It sees both
    processes in two sessions, then the empty tree.  With no GPU, lease, release or settlement evidence, and a
    run shorter than the observer coverage window, the verdict is UNDETERMINED: a CPU run alone never PASSes."""
    recs, F_mono, out, _ = _real_run(tmp_path, leave_child=False)
    before = [r for r in recs if r["source"] == "proc" and r["mono"] < F_mono]
    seen = max((len(r["payload"]["members"]) for r in before), default=0)
    sids = {m["sid"] for r in before for m in r["payload"]["members"]}
    assert seen >= 2 and len(sids) >= 2, "the parent and its re-sessioned child were both observed"
    assert out["gates"]["term"]["status"] == "OK", out["gates"]["term"]
    assert out["gates"]["tree_empty"]["status"] == "OK", out["gates"]["tree_empty"]
    assert out["gates"]["observer"]["reason"] == "observer_coverage_gap"  # 3.5 s run < F-15 .. F+51 window
    assert out["verdict"] == "UNDETERMINED" and out["next_receipt_allowed"] is False
    for gate in ("holder_busy", "drain", "release_attributed", "settled", "lease", "post_release_idle"):
        assert out["gates"][gate]["status"] == "UNDETERMINED", gate


def test_real_cpu_resessioned_escapee_fails_the_tree_gate(tmp_path):
    """The parent exits on TERM but leaves its setsid() child running: the tree is not empty by F+5."""
    recs, F_mono, out, escapees = _real_run(tmp_path, leave_child=True)
    assert escapees, "the escapee was still tracked after its parent died"
    assert out["gates"]["term"]["status"] == "OK"
    assert out["gates"]["tree_empty"] == {**out["gates"]["tree_empty"], "status": "FAIL",
                                          "reason": "tree_not_empty_by_F+5"}
    assert out["verdict"] == "FAIL" and out["next_receipt_allowed"] is False
