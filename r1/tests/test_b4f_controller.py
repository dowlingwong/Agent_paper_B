"""§4F ladder, durable persistence, independent controller, order correction and the scoring gate
(compute/20261219-75 add. 128; Science trace r3 REVISE items 1 and 3-7). Tier-2 CPU; loopback only;
no GPU, no launch, no contact, no spending. The code under test is INACTIVE on every launch path.

Crash and hard-kill proofs use real processes: a stand-in unit (``r1.tests.b4f_unit_stub``) writing through
the real ``UnitLink`` and killing itself with SIGKILL at each boundary, a hung loopback request that ignores
SIGTERM, a torn journal write, and a controller (``r1.tests.b4f_controller_crash_stub``) hard-killed after
every one of its journal appends and restarted. The real ``B4FUnitRunner`` path is exercised on the
add. 123/124 fixture (``test_b4f_timing_fixtures.run_unit``) with a ``controller_link``.

``B4F_TIMING_FIXTURE_OUT`` (as in add. 123/124/127) receives one JSON per scenario, prefixed ``c128_``.
"""
from __future__ import annotations

import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_analysis as A
from r1.c3 import b4f_containment as CT
from r1.c3 import b4f_controller as BC
from r1.c3 import b4f_durable as D
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_ladder as L
from r1.c3 import b4f_roster as R
from r1.tests import test_b4f as TB

REPO = Path(__file__).resolve().parents[2]
OUT = os.environ.get("B4F_TIMING_FIXTURE_OUT")
N = 14


def _out(name, doc):
    if OUT:
        Path(OUT).mkdir(parents=True, exist_ok=True)
        Path(OUT, f"c128_{name}.json").write_text(json.dumps(doc, indent=1, sort_keys=True, default=str))


def _env():
    return {"PYTHONPATH": str(REPO), "PYTHONDONTWRITEBYTECODE": "1"}


def _stub(root, cid, mode, *extra):
    return [sys.executable, "-B", "-m", "r1.tests.b4f_unit_stub", str(root), cid, mode, *map(str, extra)]


def _roster():
    return R.build_roster(n=N)


def _cids(roster):
    return [r["campaign_id"] for r in sorted(roster["starts"], key=lambda r: r["order"])]


def _far_ladder():
    return L.make_ladder(time.time(), 30579.0, 30604.0)


def _events(log):
    return [(r["event"], r.get("campaign_id")) for r in log.read()["records"]]


# ====================================================================== durability (item 4, D10)

def test_durable_json_and_hash_chained_log(tmp_path):
    sha = D.atomic_json_durable(tmp_path / "a" / "x.json", {"b": 1, "a": [1, 2]})
    assert sha == D.sha256_doc({"a": [1, 2], "b": 1}) and not list((tmp_path / "a").glob("*.tmp"))
    log = D.DurableLog(tmp_path / "j.jsonl", name="t")
    for i in range(3):
        log.append("e", i=i)
    got = log.read()
    assert [r["seq"] for r in got["records"]] == [0, 1, 2] and got["torn_tail"] is False
    # a torn final line (a write cut by a kill) is never a record, and the next append truncates it
    with open(log.path, "ab") as fh:
        fh.write(b'{"schema":"b4f_durable_log/v1","log":"t","seq":3,"prev":"')
    assert log.read()["torn_tail"] is True and len(log.read()["records"]) == 3
    log.append("e", i=3)
    assert [r["i"] for r in log.read()["records"]] == [0, 1, 2, 3] and log.read()["torn_tail"] is False
    # any other damage is a STOP, never a guess
    lines = log.path.read_bytes().split(b"\n")
    lines[1] = lines[1].replace(b'"i":1', b'"i":9')
    log.path.write_bytes(b"\n".join(lines))
    with pytest.raises(D.DurabilityError, match="digest mismatch"):
        log.read()


def test_durable_log_survives_sigkill_during_appends(tmp_path):
    code = ("import sys\nfrom r1.c3 import b4f_durable as D\nlog = D.DurableLog(sys.argv[1], name='k')\n"
            "i = 0\nwhile True:\n    log.append('e', i=i, pad='x' * 512)\n    i += 1\n")
    proc = subprocess.Popen([sys.executable, "-B", "-c", code, str(tmp_path / "k.jsonl")],
                            env=dict(os.environ, **_env()))
    time.sleep(1.0)
    proc.send_signal(signal.SIGKILL)
    proc.wait(timeout=10)
    log = D.DurableLog(tmp_path / "k.jsonl", name="k")
    got = log.read()
    n = len(got["records"])
    assert n > 5 and [r["i"] for r in got["records"]] == list(range(n))
    log.append("after_kill")
    assert log.read()["records"][-1]["event"] == "after_kill" and log.read()["records"][-1]["seq"] == n
    _out("durable_log_sigkill", {"records_before_kill": n, "torn_tail_at_kill": got["torn_tail"]})


def test_settlement_write_time_is_measured(tmp_path):
    """S: time of the durable writes of one settlement (unit terminal + settlement + journal entry +
    controller finalization), measured here on the Mac; Ada (/data1) must be measured before activation."""
    doc = {"unit_id": "u", "status": "complete", "evidence": {"terminal_seals": {a: "0" * 64 for a in "KPLX"},
                                                             "pad": "x" * 20000}}
    times = []
    log = D.DurableLog(tmp_path / "j.jsonl", name="s")
    for i in range(20):
        t = time.perf_counter()
        D.atomic_json_durable(tmp_path / "terminal.json", doc)
        D.atomic_json_durable(tmp_path / "settlement.json", doc)
        log.append("settlement", i=i)
        log.append("finalized", i=i)
        times.append(time.perf_counter() - t)
    worst = max(times)
    _out("settlement_write_time", {"n": len(times), "max_s": worst, "median_s": sorted(times)[len(times) // 2],
                                   "provisional_S_s": L.S_PROVISIONAL_S})
    assert worst < L.S_PROVISIONAL_S


# ====================================================================== the deadline ladder (item 1)

def test_ladder_deadlines_clocks_headroom_and_reserve():
    plans = {"x1.00": (24464.0, 24489.0), "x1.25": (30579.0, 30604.0)}
    table = L.ladder_table(plans)
    _out("ladder_table", {"bounds": L.PROVISIONAL.__dict__, "arm_envelope_s": L.ARM_ENVELOPE_S,
                          "table": table})
    b = L.PROVISIONAL
    assert b.A_s == 606.0 and b.S_s == 10.0 and b.delta_s == 6.0
    lad = L.make_ladder(0.0, 30579.0, 30604.0)
    assert lad.F == 30583.0 and lad.F + 21.0 == lad.hard_end            # containment unchanged
    assert lad.audit_deadline == lad.F - 60.0 - b.S_s - b.delta_s        # B = F - 60 - S - delta
    assert lad.search_deadline == lad.audit_deadline - b.A_s             # latest search finish B - A
    rows = lad.to_json()["deadlines"]
    assert rows["search_deadline"]["acquisition_s"] == rows["search_deadline"]["held_card_s"] == 29897.0
    # add. 129 (ladder r4 item 1): with full delta the worst-case release ends at F, not F - delta
    assert rows["audit_deadline"]["held_card_s"] == 30503.0 and rows["release_by"]["span_s"] == 30583.0
    # an orderly stop at B (detect + interrupt, settle, release) ends exactly by F
    assert lad.audit_deadline + b.delta_s + b.S_s + L.RELEASE_S == lad.F
    # full span liability through release plus the distinct guard reserves, in GPU-s
    assert L.admission_reserve_gpu_s(lad) == 30604.0 + (G.R_GPU_H + G.H_GPU_H) * 3600.0
    # headroom at the declared pace: x1.25 plan at x1.25 and x1.00 plan at x1.00 are feasible; x1.5 is not
    h125 = table["x1.25"]["headroom"]["1.25"]
    h100 = table["x1.00"]["headroom"]["1.0"]
    h150 = table["x1.25"]["headroom"]["1.5"]
    assert h125["feasible"] and h125["headroom_s"] == pytest.approx(29897.0 - 4 * L.ARM_ENVELOPE_S * 1.25)
    assert h100["feasible"] and h100["headroom_s"] > 400
    assert not h150["feasible"] and h150["search_s"] == pytest.approx(35064.98, abs=0.01)
    # the verdicts per phase
    assert L.decide(lad, 100.0, "before_arm")["action"] == "continue"
    assert L.decide(lad, lad.search_deadline, "before_arm") == {
        "action": "cut", "reason": "search_deadline", "phase": "before_arm", "late_s": 0.0}
    assert L.decide(lad, lad.search_deadline + 1, "audit")["action"] == "continue"
    assert L.decide(lad, lad.audit_deadline, "audit")["reason"] == "audit_deadline"
    assert L.decide(lad, lad.F, "settle")["action"] == "hard_kill"


def test_ladder_refuses_inconsistent_plans():
    with pytest.raises(L.LadderError):
        L.make_ladder(0.0, 30600.0, 30604.0)                            # F + 21 > t0 + R
    with pytest.raises(L.LadderError):
        L.make_ladder(0.0, 95.0, 120.0)                                 # a proof span has no search time
    with pytest.raises(L.LadderError):
        L.make_ladder(0.0, 30579.0, 30604.0, bounds=L.Bounds(0.0, 10.0, 6.0))


# ====================================================================== controller: real unit processes

SCENARIOS = {
    # mode: (scorable, first cause, other causes that must also be recorded)
    "ok": (True, None, ()),
    "isolated_K_fallback": (True, None, ()),
    "sigkill_after_settlement": (True, None, ()),
    "sigkill_after_seals": (False, "parent_loss", ("absent_audit", "absent_settlement")),
    "sigkill_mid_audit": (False, "parent_loss", ("absent_audit", "absent_settlement")),
    "sigkill_before_settlement": (False, "parent_loss", ("absent_settlement",)),
    "torn_write": (False, "parent_loss", ("absent_audit",)),
    "stop_inside_audit": (False, "budget_stop_held_card_seconds_deadline",
                          ("budget_stop_independent_deadman_release",)),
}


@pytest.mark.parametrize("mode", sorted(SCENARIOS))
def test_controller_survives_unit_kills_and_records_each_start_once(tmp_path, mode):
    scorable, first, others = SCENARIOS[mode]
    roster = _roster()
    cids = _cids(roster)
    ctl = BC.Controller(tmp_path, roster)
    ctl.begin_span(0)
    res = ctl.supervise(cids[0], _stub(tmp_path, cids[0], mode), _far_ladder(), env=_env())
    closed = ctl.close_span(0)
    st = ctl.state()
    unit = D.DurableLog(ctl.start_root(cids[0]) / "unit.jsonl", name=BC.UNIT_LOG).read()
    doc = {"mode": mode, "returncode": res["returncode"], "span_valid": closed["valid"],
           "controller_events": BC.counts(ctl.log.read()["records"]), "unit_torn_tail": unit["torn_tail"],
           "unit_events": BC.counts(unit["records"])}
    if scorable:
        assert closed["valid"] is True and not st["campaign_stopped"] and cids[0] in st["finalized"]
        fin = st["finalized"][cids[0]]["finalization"]
        settlement = D.read_json_strict(ctl.start_root(cids[0]) / BC.SETTLEMENT_NAME)
        assert A.authenticated_finalization(fin, cids[0], cids[0] + "__a01", settlement)
        tampered = dict(settlement, charged_card_seconds=0.0)
        assert not A.authenticated_finalization(fin, cids[0], cids[0] + "__a01", tampered)
        if mode == "isolated_K_fallback":
            settled = ctl._has("start_settled", campaign_id=cids[0])
            assert settled["isolated_arm_incidents"] == [{"arm": "K", "cause": "sidecar_fallback_stop"}]
        doc["finalization"] = fin
    else:
        cut = st["cut"][cids[0]]
        assert cut["first_cause"] == first and all(c in cut["causes"] for c in others), cut["causes"]
        assert set(cut["record"]["arms"]) == set(R.ARMS)
        assert all(a["status"] == "MISSING" and a["missing_reason"] == first for a in cut["record"]["arms"].values())
        assert closed["valid"] is False and st["campaign_stopped"] and st["first_cause"] == first
        assert sorted(st["not_run"]) == sorted(cids[1:]) and not st["finalized"]
        records = ctl.audit_records({})
        assert [r["campaign_id"] for r in records] == cids                    # one record per roster start
        with pytest.raises(BC.CampaignStopped):
            ctl.begin_span(1)                                                  # STOP before the next span
        doc["cut"] = {k: cut[k] for k in ("first_cause", "scope", "causes", "audit_fits")}
    if mode == "torn_write":
        assert unit["torn_tail"] is True
    # idempotent: deciding again writes nothing
    before = len(ctl.log.read()["records"])
    ctl.finalize_start(cids[0])
    ctl.close_span(0)
    assert len(ctl.log.read()["records"]) == before
    _out(f"unit_{mode}", doc)


class _SilentServer:
    """Loopback server that accepts and never answers (a hung proposer request)."""

    def __init__(self):
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(4)
        self.port = self.sock.getsockname()[1]
        self.conns = []
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        try:
            while True:
                conn, _ = self.sock.accept()
                self.conns.append(conn)
        except OSError:
            pass

    def close(self):
        for c in self.conns:
            c.close()
        self.sock.close()


def test_hung_request_is_killed_at_the_search_deadline_within_delta(tmp_path):
    """delta = detection + interruption: the controller polls the ladder (1 s), the unit ignores SIGTERM in
    a request that never returns, so the kill escalates after GRACE_S; measured against the provisional
    6 s. The cut start gets one record; the release callback runs once; the campaign STOPs."""
    roster = _roster()
    cids = _cids(roster)
    ctl = BC.Controller(tmp_path, roster)
    server = _SilentServer()
    released = []
    now = time.time()
    lad = L.Ladder(t0=now, T=60.0, R=85.0, t_acq=now, bounds=L.PROVISIONAL, F=now + 64.0,
                   hard_end=now + 85.0, audit_deadline=now + 40.0, search_deadline=now + 2.0)
    try:
        ctl.begin_span(0)
        res = ctl.supervise(cids[0], _stub(tmp_path, cids[0], "hung_request", server.port), lad, env=_env(),
                            release=lambda cid, cause: (released.append((cid, cause)), {"released": True})[1])
    finally:
        server.close()
    ctl.close_span(0)
    st = ctl.state()
    assert res["verdict"]["reason"] == "search_deadline" and res["returncode"] == -signal.SIGKILL
    assert 0.0 <= res["delta_measured_s"] < L.DELTA_PROVISIONAL_S
    assert released == [(cids[0], "search_deadline")]
    assert st["cut"][cids[0]]["first_cause"] == "search_deadline" and st["campaign_stopped"]
    _out("hung_request_delta", {"delta_measured_s": res["delta_measured_s"],
                                "delta_provisional_s": L.DELTA_PROVISIONAL_S,
                                "grace_s": 3.0, "poll_s": L.CONTROLLER_POLL_S, "returncode": res["returncode"]})


def _setup_cut_start(tmp_path):
    roster = _roster()
    cids = _cids(roster)
    subprocess.run(_stub(tmp_path, cids[0], "stop_inside_audit"), env=dict(os.environ, **_env()), check=True)
    # add. 130 C2: close_span refuses a span that was never begun, so the seed begins span 0.
    BC.Controller(tmp_path, roster).begin_span(0)
    return roster, cids


def _crash_run(root, crash_after):
    return subprocess.run([sys.executable, "-B", "-m", "r1.tests.b4f_controller_crash_stub", str(root),
                           str(N), "0", str(crash_after)], env=dict(os.environ, **_env())).returncode


def test_controller_hard_kill_after_every_append_then_restart_records_once(tmp_path):
    seed = tmp_path / "seed"
    roster, cids = _setup_cut_start(seed)
    clean = tmp_path / "clean"
    shutil.copytree(seed, clean)
    assert _crash_run(clean, 0) == 0
    clean_events = _events(BC.Controller(clean, roster).log)
    assert clean_events[0] == ("span_begin", None)                       # seeded before the crash runs
    assert clean_events[1] == ("cut", cids[0]) and clean_events[-1] == ("span_closed", None)
    assert len(clean_events) == 1 + 1 + 1 + 1 + (N - 1) + 1             # begin, cut, invalid, stop, not-run, closed
    results = {}
    for k in range(1, len(clean_events)):                                # appends made by the run itself
        root = tmp_path / f"crash{k}"
        shutil.copytree(seed, root)
        rc = _crash_run(root, k)
        assert rc == -signal.SIGKILL, (k, rc)
        assert _crash_run(root, 0) == 0                                    # restart
        ctl = BC.Controller(root, roster)
        events = _events(ctl.log)
        assert events == clean_events, k                                   # same records, each exactly once
        assert len(ctl.audit_records({})) == N
        results[k] = len(events)
    _out("controller_crash_every_append", {"appends_in_clean_run": len(clean_events), "crash_points": results})


def test_controller_journal_torn_tail_is_ignored_on_restart(tmp_path):
    roster, cids = _setup_cut_start(tmp_path)
    assert _crash_run(tmp_path, 3) == -signal.SIGKILL
    with open(tmp_path / "controller.jsonl", "ab") as fh:
        fh.write(b'{"schema":"b4f_durable_log/v1","log":"b4f_controller","seq":3,"ev')
    assert _crash_run(tmp_path, 0) == 0
    ctl = BC.Controller(tmp_path, roster)
    assert ctl.log.read()["torn_tail"] is False and len(ctl.audit_records({})) == N
    assert BC.counts(ctl.log.read()["records"])["campaign_stop"] == 1


def test_span_scope_incident_invalidates_every_start_of_the_span(tmp_path):
    """Shared or uncertain impact (e.g. a co-tenant on the bound card) invalidates the whole span: both of
    its settled starts become all-missing, the campaign STOPs before the next span."""
    roster = _roster()
    cids = _cids(roster)
    spans = [cids[0:2]] + [[c] for c in cids[2:]]
    ctl = BC.Controller(tmp_path, roster, spans=spans)
    ctl.begin_span(0)
    for cid in cids[0:2]:
        ctl.supervise(cid, _stub(tmp_path, cid, "ok"), _far_ladder(), env=_env())
    ctl.incident("co_tenant_on_bound_card", span=0, detail={"source": "fixture"})
    ctl.close_span(0)
    st = ctl.state()
    assert sorted(st["cut"]) == sorted(cids[0:2]) and not st["finalized"]
    assert all(st["cut"][c]["first_cause"] == "span_invalidated: co_tenant_on_bound_card" for c in cids[0:2])
    assert st["campaign_stopped"] and sorted(st["not_run"]) == sorted(cids[2:])
    assert BC.scope_of("co_tenant_on_bound_card") == "span" and BC.scope_of("something_new") == "span"
    assert BC.scope_of("budget_stop_held_card_seconds_deadline") == "unit"
    assert BC.scope_of("sidecar_fallback_stop") == "arm"


# ====================================================================== the scoring gate end to end (items 4, 6, 7)

def _link_start(ctl, cid, rec, settlement, *, stop=None):
    link = ctl.unit_link(cid)
    link.begin(list(R.ARMS))
    for arm, doc in rec["arms"].items():
        ok = doc.get("status") == "COMPLETE"
        link.arm_seal(arm, doc.get("search_terminal_sha256"), status=doc.get("status"), eligible=ok)
        if not ok:
            link.arm_incident(arm, doc.get("failure") or "invalid_search_terminal")
    link.audit_begin()
    for i in range(1, 51):
        if stop and i == 30:
            link.unit_stop(stop)
        link.audit_fit(i)
    link.audit_complete(settlement["evidence"]["audit_start_sha256"], fits=50)
    link.settlement(settlement)


def test_analysis_scores_only_authenticated_finalized_starts(tmp_path):
    roster = _roster()
    cids = _cids(roster)
    scales = R.load_task_scales(REPO / TB.CONSTANTS_REL)
    audits = TB._audits(roster, scales["sigma_node"], include_traces=False)
    by_cid = {s["campaign_id"]: s for s in audits["starts"]}
    # start 3: an isolated sidecar fallback STOP in K (the arm is missing, charges kept, other arms valid)
    k3 = dict(by_cid[cids[3]]["arms"]["K"], status="STOP", failure="sidecar_fallback_stop")
    by_cid[cids[3]] = dict(by_cid[cids[3]], arms=dict(by_cid[cids[3]]["arms"], K=k3))
    seals = TB._settlements({"starts": list(by_cid.values())})
    seals[cids[3]]["status"] = "interrupted"
    # start 4: a unit stop inside the audit (D14); its settlement records it
    seals[cids[4]] = dict(seals[cids[4]], status="stopped",
                          evidence=dict(seals[cids[4]]["evidence"], stop_reason="held_card_seconds_deadline"))
    ctl = BC.Controller(tmp_path, roster)
    for i in range(5):
        ctl.begin_span(i)
        _link_start(ctl, cids[i], by_cid[cids[i]], seals[cids[i]],
                    stop="budget_stop_held_card_seconds_deadline" if i == 4 else None)
        ctl.close_span(i)
    st = ctl.state()
    assert sorted(st["finalized"]) == sorted(cids[:4]) and list(st["cut"]) == [cids[4]]
    assert st["campaign_stopped"] and sorted(st["not_run"]) == sorted(cids[5:])
    records = ctl.audit_records(by_cid)
    run = dict(audits, starts=records)
    out = A.analyze(run, roster, TB._scoring(), scales, settlements=ctl.settlements(),
                    finalizations=ctl.finalizations())
    miss = out["missingness"]
    assert out["status"] == "MISSING_PRIMARY" and out["primary_contrast"]["estimable"] is False
    assert miss["total_missing_endpoints"] == 1 + 4 + 4 * (N - 5)
    assert miss["by_scope"] == {"arm": 1, "unit": 4, "campaign": 4 * (N - 5)}
    assert miss["by_arm_cause"]["K"]["sidecar_fallback_stop"] == 1
    pk = out["primary_contrast"]["paired_denominators"]
    assert pk == {"planned_starts": N, "complete_pairs": 3, "missing_pair_starts": N - 3}
    assert out["reference_contrasts"]["L-X"]["paired_denominators"]["complete_pairs"] == 4
    assert out["primary_contrast"]["unconditional_comparison_supported"] is False
    # without an authenticated finalization nothing is scored; a tampered settlement loses its start
    bad = dict(ctl.settlements())
    bad[cids[0]] = dict(bad[cids[0]], charged_card_seconds=1.0)
    out_bad = A.analyze(run, roster, TB._scoring(), scales, settlements=bad, finalizations=ctl.finalizations())
    lost = [m for m in out_bad["missingness"]["records"] if m["campaign_id"] == cids[0]]
    assert len(lost) == 4 and {m["cause"] for m in lost} == {"no_authenticated_finalization"}
    _out("analysis_gate", {"status": out["status"], "missingness": {k: miss[k] for k in (
        "total_missing_endpoints", "by_arm", "by_arm_cause", "by_scope")},
        "primary_paired_denominators": pk,
        "reference_paired_denominators": {k: v["paired_denominators"]
                                          for k, v in out["reference_contrasts"].items()}})


def test_d19_service_loss_without_isolation_cuts_the_start_and_stops_the_campaign(tmp_path):
    """add. 129 item 6 end to end: an unverified sidecar loss in K of start 1 is span scope, so start 1
    is cut, its span is invalid, and the campaign STOPs; start 0 (before it) stays finalized."""
    roster = _roster()
    cids = _cids(roster)
    scales = R.load_task_scales(REPO / TB.CONSTANTS_REL)
    audits = TB._audits(roster, scales["sigma_node"], include_traces=False)
    by_cid = {s["campaign_id"]: s for s in audits["starts"]}
    k1 = dict(by_cid[cids[1]]["arms"]["K"], status="INFRASTRUCTURE_STOP", failure="sidecar_lost")
    by_cid[cids[1]] = dict(by_cid[cids[1]], arms=dict(by_cid[cids[1]]["arms"], K=k1))
    seals = TB._settlements({"starts": list(by_cid.values())})
    ctl = BC.Controller(tmp_path, roster)
    for i in range(2):
        ctl.begin_span(i)
        _link_start(ctl, cids[i], by_cid[cids[i]], seals[cids[i]])
        ctl.close_span(i)
    st = ctl.state()
    assert list(st["finalized"]) == [cids[0]] and list(st["cut"]) == [cids[1]]
    assert st["cut"][cids[1]]["first_cause"] == "sidecar_lost" and st["cut"][cids[1]]["scope"] == "span"
    assert st["campaign_stopped"] and sorted(st["not_run"]) == sorted(cids[2:])
    with pytest.raises(BC.CampaignStopped):
        ctl.begin_span(2)


def test_stopped_settlement_is_never_scored_even_with_valid_seals():
    """D14 closed in the frozen analysis itself: whatever the controller does, a settlement that records a
    unit stop (status 'stopped', a stop reason or a first stop reason) scores no endpoint of its start."""
    roster = _roster()
    scales = R.load_task_scales(REPO / TB.CONSTANTS_REL)
    audits = TB._audits(roster, scales["sigma_node"], include_traces=False)
    seals = TB._settlements(audits)
    cid = audits["starts"][0]["campaign_id"]
    for variant in ({"status": "stopped"}, {"evidence": {"stop_reason": "held_card_seconds_deadline"}},
                    {"evidence": {"first_stop_reason": "budget_stop_independent_deadman_release"}}):
        s = dict(seals)
        base = dict(s[cid])
        if "evidence" in variant:
            base["evidence"] = dict(base["evidence"], **variant["evidence"])
        else:
            base.update(variant)
        s[cid] = base
        out = A.analyze(audits, roster, TB._scoring(), scales, settlements=s)
        recs = [m for m in out["missingness"]["records"] if m["campaign_id"] == cid]
        assert len(recs) == 4 and all(m["scope"] == "unit" and m["cause"].startswith("unit_stop: ") for m in recs)
        assert out["status"] == "MISSING_PRIMARY"
    out = A.analyze(audits, roster, TB._scoring(), scales, settlements=seals)
    assert out["status"] == "OK" and out["missingness"]["total_missing_endpoints"] == 0


# ====================================================================== order correction (item 5, D15)

@pytest.mark.parametrize("n", [14, 21, 28, 35, 364])
def test_paired_order_rule_balances_positions_and_precedence(n):
    roster = R.build_roster(n=n, order_rule=R.ORDER_RULE_PAIRED)
    rep = R.check_order_rule(roster)
    per_task = n // 7
    for task, st in rep["by_task"].items():
        assert abs(2 * st["K_before_P"] - per_task) <= 1, task
        if per_task % 2 == 0:
            assert all(m == 1.5 for m in st["mean_position"].values()), task
    over = rep["overall"]
    assert abs(2 * over["K_before_P"] - n) <= 1
    if per_task % 2 == 1:                                  # residual rows rotate across tasks
        firsts = {r["arm_order"][0] for i, r in enumerate(roster["starts"]) if i % per_task == per_task - 1}
        assert len(firsts) == 4
    assert R.check_roster(roster)["roster_sha256"] == roster["roster_sha256"]
    tampered = json.loads(json.dumps(roster))
    tampered["starts"][0]["arm_order"], tampered["starts"][1]["arm_order"] = (
        tampered["starts"][1]["arm_order"], tampered["starts"][0]["arm_order"])
    tampered["roster_sha256"] = R._digest_body(tampered, digest_key="roster_sha256")
    with pytest.raises(R.RosterError, match="differ from"):
        R.check_roster(tampered)
    _out(f"order_rule_n{n}", {"paired": rep["overall"], "cycle24": R.order_balance(R.build_roster(n=n))["overall"]})


def test_default_order_rule_and_frozen_stage_roster_unchanged():
    roster = R.build_stage_roster()
    assert roster["roster_sha256"] == R.FROZEN_ROSTER_SHA256 and "arm_order_rule" not in roster
    assert R.build_roster(n=21)["roster_sha256"] == R.build_roster(n=21, order_rule=R.ORDER_RULE_CYCLE24)[
        "roster_sha256"]


# ====================================================================== the real runner with a controller_link

@pytest.fixture()
def linked(monkeypatch):
    from r1.tests import test_b4f_timing_fixtures as T

    def run(tmp_path, plan, **kw):
        roster = _roster()
        ctl = BC.Controller(tmp_path / "ctl", roster)
        real = T.BR.B4FUnitRunner

        class Linked(real):
            def __init__(self, *a, **k):
                k["controller_link"] = ctl.unit_link(k["unit_id"])
                super().__init__(*a, **k)
        monkeypatch.setattr(T.BR, "B4FUnitRunner", Linked)
        try:
            fp = T.run_unit(tmp_path, plan, **kw)
        finally:
            monkeypatch.setattr(T.BR, "B4FUnitRunner", real)
        cid = _cids(roster)[0]
        assert next(r for r in roster["starts"] if r["task"] == T.TASK)["campaign_id"] == cid
        unit = D.DurableLog(ctl.start_root(cid) / "unit.jsonl", name=BC.UNIT_LOG).read()["records"]
        ctl.begin_span(0)
        ctl.finalize_start(cid)
        closed = ctl.close_span(0)
        return ctl, cid, fp, unit, closed
    return run, T


def _unit_summary(unit):
    return {"events": BC.counts(unit), "stops": [r["reason"] for r in unit if r["event"] == "unit_stop"],
            "incidents": [(r.get("arm"), r["cause"], r["scope"]) for r in unit if r["event"] == "incident"],
            "seals": {r["arm"]: r["eligible"] for r in unit if r["event"] == "arm_seal"}}


def test_runner_link_complete_unit_is_durable_and_finalized(tmp_path, linked):
    run, T = linked
    ctl, cid, fp, unit, closed = run(tmp_path, {})
    s = _unit_summary(unit)
    assert fp["unit_status"] == "complete" and closed["valid"] is True
    assert s["seals"] == {a: True for a in R.ARMS} and s["stops"] == [] and s["events"]["settlement"] == 1
    done = next(r for r in unit if r["event"] == "audit_complete")
    assert s["events"]["audit_complete"] == 1 and done["fits"] == s["events"]["audit_fit"] == G.AUDIT_FITS_PER_START
    settlement = D.read_json_strict(ctl.start_root(cid) / BC.SETTLEMENT_NAME)
    terminal = json.loads((tmp_path / "launch" / cid / f"{cid}__a01" / "terminal.json").read_text())
    assert settlement == terminal and settlement["evidence"]["first_stop_reason"] is None
    fin = ctl.finalizations()[cid]
    assert A.authenticated_finalization(fin, cid, cid + "__a01", settlement)
    _out("runner_complete", {"unit": s, "finalization": fin})


def test_runner_link_deadline_inside_audit_interrupts_and_cuts(tmp_path, linked):
    """The r3 D14 case on the real runner: U_max fires while the audit runs. With the link the next fit
    is refused (B4FUnitStop), the settlement records the stop, the controller cuts the start once with the
    first cause, and the analysis would not score it."""
    run, T = linked
    running = threading.Event()
    real_factory = T.X._audit_runner_factory

    def slow_factory(events):
        inner = real_factory(events)

        def runner(node, files, seeds):
            running.set()
            time.sleep(0.05)
            return inner(node, files, seeds)
        return runner

    def probe(runner, root, attempt_id, order):
        now = time.monotonic()
        started = float((runner.budget.state.get("active") or {}).get("started_at", now))
        return {"now": now, "observed_card_seconds": 3600.0 if running.is_set() else max(0.0, now - started),
                "last_telemetry_at": now}
    mp = pytest.MonkeyPatch()
    mp.setattr(T.X, "_audit_runner_factory", slow_factory)
    try:
        ctl, cid, fp, unit, closed = run(tmp_path, {}, probe=probe, monitor_interval_s=0.05)
    finally:
        mp.undo()
    s = _unit_summary(unit)
    st = ctl.state()
    settlement = D.read_json_strict(ctl.start_root(cid) / BC.SETTLEMENT_NAME)
    assert s["stops"] == ["held_card_seconds_deadline"]
    assert "audit_complete" not in s["events"] and s["events"].get("audit_fit", 0) < G.AUDIT_FITS_PER_START
    assert settlement["status"] == "stopped"
    assert all(fp["arms"][a]["audit_status"] != "COMPLETE" for a in R.ARMS)   # every later fit refused
    assert settlement["evidence"]["first_stop_reason"] == "budget_stop_held_card_seconds_deadline"
    assert st["cut"][cid]["first_cause"] == "held_card_seconds_deadline" and closed["valid"] is False
    assert A.unit_stop_through_settlement(settlement) is not None
    _out("runner_deadline_inside_audit", {"unit": s, "cut": {k: st["cut"][cid][k] for k in (
        "first_cause", "scope", "causes", "audit_fits")}, "settlement_status": settlement["status"]})


def test_runner_link_isolated_sidecar_fallback_keeps_the_campaign(tmp_path, linked):
    run, T = linked
    ctl, cid, fp, unit, closed = run(tmp_path, {}, sidecar={"K": {"loader": T._OOMOnce(3)}})
    s = _unit_summary(unit)
    st = ctl.state()
    assert fp["unit_status"] == "interrupted" and fp["arms"]["K"]["stop_class"] == "fallback_stop"
    assert s["seals"]["K"] is False and ("K", "sidecar_fallback_stop", "arm") in s["incidents"]
    assert s["stops"] == [] and fp["budget_stop_reason"] is None          # no unit STOP for an isolated failure
    assert closed["valid"] is True and cid in st["finalized"] and not st["campaign_stopped"]
    _out("runner_isolated_sidecar_fallback", {"unit": s, "settled": ctl._has("start_settled", campaign_id=cid)})


@pytest.mark.parametrize("cause,scope", [("pin_drift", "unit"), ("sidecar_lost", "span")])
def test_runner_link_unit_or_span_scope_arm_cause_stops_the_unit_at_once(tmp_path, linked, monkeypatch,
                                                                         cause, scope):
    """add. 130 C7 (and D19 on the real runner): an ineligible arm whose cause is not arm scope stops the unit
    at once: STOP journaled and persisted before release, no later arm, no audit, the start cut, the span
    invalid. The injected K fallback is mapped to ``cause`` by patching ``_arm_cause`` (labelled fixture)."""
    run, T = linked
    from r1.c3 import b4f_runner as BR
    real = BR._arm_cause
    monkeypatch.setattr(BR, "_arm_cause",
                        lambda term: cause if term.get("stop_class") == "fallback_stop" else real(term))
    ctl, cid, fp, unit, closed = run(tmp_path, {}, sidecar={"K": {"loader": T._OOMOnce(3)}})
    s = _unit_summary(unit)
    st = ctl.state()
    order = list(next(r for r in _roster()["starts"] if r["campaign_id"] == cid)["arm_order"])
    ran = order[:order.index("K") + 1]
    assert ("K", cause, scope) in s["incidents"] and s["stops"] == [cause]
    assert sorted(s["seals"]) == sorted(ran) and s["seals"]["K"] is False       # no arm after K
    assert "audit_begin" not in s["events"] and fp["unit_status"] == "stopped"
    assert fp["budget_stop_reason"] is not None                                 # STOP persisted before release
    assert st["cut"][cid]["first_cause"] == cause and closed["valid"] is False and st["campaign_stopped"]
    _out(f"runner_{scope}_scope_arm_cause", {"unit": s, "cut": st["cut"][cid]["first_cause"],
                                             "budget_stop_reason": fp["budget_stop_reason"]})


def test_unconfirmed_group_kill_skips_release_and_stops_the_campaign(tmp_path, monkeypatch):
    """add. 130 C3: when the group cannot be confirmed empty within GRACE_S + ESCALATION_S, the controller
    never releases, records ``kill_unconfirmed`` (span scope) and does not raise; the span is invalid."""
    roster = _roster()
    cid = _cids(roster)[0]
    ctl = BC.Controller(tmp_path, roster)
    ctl.begin_span(0)
    monkeypatch.setattr(BC.Controller, "_group_alive", classmethod(lambda cls, pgid: True))
    calls = []
    lad = L.make_ladder(time.time() - 29899.5, 30579.0, 30604.0)       # search deadline (29,901 s) ~1.5 s away
    t0 = time.monotonic()
    res = ctl.supervise(cid, _stub(tmp_path, cid, "term_ignoring_child"), lad, env=_env(),
                        release=lambda c, cause: (calls.append(cause), {"released": True})[1])
    took = time.monotonic() - t0
    monkeypatch.undo()
    pid_file = tmp_path / "child.pid"
    if pid_file.exists():
        try:
            os.kill(int(pid_file.read_text()), signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    ctl.close_span(0)
    st = ctl.state()
    assert res["kill"]["group_empty_confirmed"] is False and calls == []
    assert any(r["cause"] == "kill_unconfirmed" and r["scope"] == "span" for r in st["incidents"])
    assert st["campaign_stopped"] and cid in st["cut"]
    assert took < 30.0 and res["delta_measured_s"] <= CT.GRACE_S + CT.ESCALATION_S + 1.5


def test_runner_link_deadline_before_audit_cuts_once_with_first_cause(tmp_path, linked):
    run, T = linked

    def probe(runner, root, attempt_id, order):
        now = time.monotonic()
        started = float((runner.budget.state.get("active") or {}).get("started_at", now))
        virtual = T._completed(root, attempt_id, order) * T.PER_ARM_CARD_S * 1.5
        return {"now": now, "observed_card_seconds": max(now - started, virtual), "last_telemetry_at": now}
    ctl, cid, fp, unit, closed = run(tmp_path, {}, probe=probe)
    s = _unit_summary(unit)
    st = ctl.state()
    assert fp["completed_arms"] == ["K", "P", "L"] and s["stops"] == ["held_card_seconds_deadline"]
    cut = st["cut"][cid]
    assert cut["first_cause"] == "held_card_seconds_deadline" and "absent_audit" in cut["causes"]
    assert BC.counts(ctl.log.read()["records"])["cut"] == 1 and len(ctl.audit_records({})) == N
    _out("runner_deadline_before_audit", {"unit": s, "cut": {k: cut[k] for k in ("first_cause", "causes")}})


def test_runner_link_ladder_audit_deadline_refuses_the_next_fit(tmp_path, monkeypatch):
    """The in-process ladder check between audit fits (the hook Local reviews): an audit deadline already
    passed refuses the first fit; the start is cut with cause ladder_audit_deadline."""
    from r1.tests import test_b4f_timing_fixtures as T
    roster = _roster()
    ctl = BC.Controller(tmp_path / "ctl", roster)
    cid = _cids(roster)[0]
    now = time.time()
    lad = L.Ladder(t0=now, T=1e6, R=1e6 + 25, t_acq=now, bounds=L.PROVISIONAL, F=now + 1e6,
                   hard_end=now + 1e6 + 25, audit_deadline=now - 1.0, search_deadline=now + 1e5)
    real = T.BR.B4FUnitRunner

    class Linked(real):
        def __init__(self, *a, **k):
            k["controller_link"] = ctl.unit_link(k["unit_id"], ladder=lad)
            super().__init__(*a, **k)
    monkeypatch.setattr(T.BR, "B4FUnitRunner", Linked)
    fp = T.run_unit(tmp_path, {})
    monkeypatch.setattr(T.BR, "B4FUnitRunner", real)
    unit = D.DurableLog(ctl.start_root(cid) / "unit.jsonl", name=BC.UNIT_LOG).read()["records"]
    s = _unit_summary(unit)
    ctl.begin_span(0)
    ctl.close_span(0)
    assert s["stops"] == ["ladder_audit_deadline"] and s["events"].get("audit_fit", 0) == 0
    assert ctl.state()["cut"][cid]["first_cause"] == "ladder_audit_deadline"
    assert fp["unit_status"] == "stopped"


# ====================================================================== transport accounting -> decision outcome (item 7)

# Every arm ending the executor can produce (b4f_executor.arm_executor except-clauses), the transport event
# behind it, the controller cause and scope, and the analysis consequence. The executable trajectories of
# add. 127 (r3_executable_trajectories) end in the first three rows.
LINKAGE = [
    # transport / proposer event, terminal (status, stop_class, error), cause, scope
    ("RefusedRetry (lost reply, no slack for the retry)",
     ("INFRASTRUCTURE_STOP", "transport_loss", "ProposerTransportLoss(refused_retry)"),
     "proposer_transport_loss", "arm"),
    ("transport retries exhausted (3 sends lost / HTTP 5xx x3)",
     ("INFRASTRUCTURE_STOP", "service_lost", "ProposerTransportLoss(server_5xx)"), "proposer_service_lost", "arm"),
    ("reservation BudgetStop (no send admitted)", ("BUDGET_STOP", "budget_stop", "BudgetStop"),
     "arm_budget_stop", "arm"),
    ("sidecar fallback above 1 % (one fallback in <= 80 forecasts)", ("STOP", "fallback_stop", "ScienceStop"),
     "sidecar_fallback_stop", "arm"),
    ("sidecar lost", ("INFRASTRUCTURE_STOP", "service_lost", "SidecarLost"), "sidecar_lost", "arm"),
    ("search run over the 600 s run limit", ("STOP", "limit_hit", "WorkerLimitHit"), "run_limit_hit", "arm"),
    ("served weights differ from the pin", ("STOP", "digest_or_pin_drift", "SidecarPinMismatch"), "pin_drift",
     "unit"),
]


def test_transport_endings_link_to_arm_decisions_and_pair_outcomes():
    from r1.c3 import b4f_runner as BR
    rows = []
    for event, (status, stop_class, error), cause, scope in LINKAGE:
        term = {"status": status, "stop_class": stop_class, "error": error}
        got = BR._arm_cause(term)
        assert got == cause and BC.scope_of(got) == scope, (event, got)
        assert not A.eligible_terminal(dict(term, ended_on="worker_runs", cap_stop=True), "u", "K", "u__a01",
                                       "0" * 64)
        # D19 (add. 129 item 6): a service loss is arm scope only with demonstrated isolation across arms.
        effective = {}
        for verified in (False, True):
            effective[verified] = BC.incident_scope(got, {"service_isolation_verified": verified})
        if got in BC.SERVICE_CAUSES:
            assert effective == {False: "span", True: "arm"}, (event, effective)
        else:
            assert effective == {False: scope, True: scope}, (event, effective)
        for arm in R.ARMS:
            blocked = sorted("-".join(p) for p in ((("K", "P"),) + A.REFERENCE_CONTRASTS) if arm in p)
            for verified, eff in effective.items():
                if got not in BC.SERVICE_CAUSES and verified:
                    continue
                rows.append({"event": event, "arm": arm, "terminal": f"{status}/{stop_class}", "cause": cause,
                             "table_scope": scope, "service_isolation_verified": verified,
                             "scope": eff, "endpoint": "MISSING",
                             "start": ("other arms scored; span valid" if eff == "arm"
                                       else "cut (all four missing), span invalid, campaign STOP"),
                             "pairs_blocked": blocked if eff == "arm" else "all",
                             "primary_suppressed": bool(arm in ("K", "P") or eff != "arm")})
    _out("transport_to_decision_linkage", {"rows": rows})


def test_d19_unverified_service_loss_invalidates_the_span(tmp_path):
    """add. 129 item 6: the controller journals a service loss without demonstrated isolation as span
    scope; with ``service_isolation_verified is True`` it stays arm scope."""
    link = BC.UnitLink(tmp_path / "u", unit_id="u", attempt_id="u__a01")
    link.arm_incident("K", "sidecar_lost", status="INFRASTRUCTURE_STOP", stop_class="service_lost",
                      service_isolation_verified=False)
    link.arm_incident("P", "proposer_transport_loss", status="INFRASTRUCTURE_STOP",
                      stop_class="transport_loss", service_isolation_verified=True)
    link.arm_incident("L", "proposer_service_lost")
    link.arm_incident("X", "run_limit_hit")
    scopes = [(r["arm"], r["cause"], r["scope"]) for r in link.log.events("incident")]
    assert scopes == [("K", "sidecar_lost", "span"), ("P", "proposer_transport_loss", "arm"),
                      ("L", "proposer_service_lost", "span"), ("X", "run_limit_hit", "arm")]
    # a truthy non-boolean is not a demonstration
    assert BC.incident_scope("sidecar_lost", {"service_isolation_verified": "yes"}) == "span"
    assert BC.incident_scope("budget_stop_overrun_attempt") == "unit"
