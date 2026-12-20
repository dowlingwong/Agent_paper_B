"""compute/20261219-75 add. 149 parts (e)/(f) core: frozen W2 limits and their evaluation. CPU only, synthetic records."""
from __future__ import annotations

import copy
import json

import pytest

from r1.c3 import b4f_w2_verdict as V

TOL, DIGEST = V.load_tolerances()
T0, PID = 1000.0, 4242
F = T0 + 99.0  # rehearsal: T 95, F = t0 + 99


def _run(term_d=0.2, exit_d=3.2, ack_d=0.05):
    recs = []
    for i in range(-1, 126):
        rt = T0 + i
        recs.append({"kind": "clock", "sched_mono": rt - 500 - 0.002, "rt1": rt - 0.0001, "raw": rt - 500.0,
                     "mono": rt - 500, "boot": rt - 400, "rt2": rt + 0.0001})
        recs.append({"kind": "ctxt", "pid": PID, "mono": rt - 500, "voluntary": 4 * (i + 2)})
        recs.append({"kind": "adjtimex", "mono": rt - 500, "status": 0x2001})
        recs.append({"kind": "lease", "mono": rt - 500, "present": rt < F + 8, "inode": 7, "digest": "d"})
    members = {n: {"pid": 100 + k, "start": f"s{k}"} for k, n in
               enumerate(["responsive", "blocked", "sig_ign", "stopped", "stalled", "resessioned"])}
    for m in members.values():
        recs.append({"kind": "exit", "pid": m["pid"], "start": m["start"], "last_alive_mono": F + exit_d - 0.01 - 500,
                     "exit_mono": F + exit_d - 500, "exit_rt": F + exit_d})
    sett = {"external": {"termination": {"term_at": F + term_d, "empty": True, "empty_scans": 3,
                                         "confirmed_at": F + term_d + 3.1},
                         "settled_at": F + 10.0, "release": {"claimed_by": "external", "ok": True}}}
    acks = [{"member": "responsive", "si_pid": PID, "rt": F + term_d + ack_d, "mono": F + term_d + ack_d - 500}]
    return dict(kind="rehearsal", plan={"t0": T0, "F": F}, enabled="external", path_pid=PID, settlements=sett,
                records=recs, acks=acks, members=members, responsive=["responsive"], release_events=1, tol=TOL)


def test_tolerances_are_the_frozen_ruling_values_and_digest_bound():
    assert TOL["term_issue_after_F_s"] == [0.0, 1.0] and TOL["long"]["elapsed_term_s"] == [30583.0, 30584.0]
    assert TOL["responsive_delivery_max_s"] == 0.5 and TOL["empty_by_F_plus_s"] == 5.0
    assert TOL["settled_by_F_plus_s"] == 21.0 and TOL["additive_grace_s"] == 0.0
    assert (TOL["wakeup_p99_max_s"], TOL["wakeup_max_s"], TOL["sample_gap_max_s"]) == (0.25, 1.0, 5.0)
    assert (TOL["drift_abs_max_s"], TOL["drift_flag_per_s"]) == (0.5, 0.01)
    assert TOL["long"]["F_offset"] - TOL["long"]["T"] == 4 and TOL["long"]["R"] - TOL["long"]["F_offset"] == 21
    with pytest.raises(ValueError):
        V.load_tolerances(digest="0" * 64)


def test_a_clean_run_passes_every_limit_and_reports_raw_elapsed():
    r = V.evaluate(**_run())
    assert r["overall"] == V.PASS, r
    assert all(x["v"] == V.PASS for x in r["limits"].values()) and r["retry"] is False
    assert abs(r["limits"]["L2"]["elapsed_mono_s"] - 99.2) < 1e-6 and abs(r["limits"]["L2"]["raw_elapsed_s"] - 99.2) < 1e-6


def _mut(f):
    a = _run()
    f(a)
    return V.evaluate(**a)


def test_late_term_fails_l1_and_l2():
    r = V.evaluate(**_run(term_d=1.5))
    assert r["limits"]["L1"]["v"] == V.FAIL and r["limits"]["L2"]["v"] == V.FAIL and r["overall"] == V.FAIL


def test_member_alive_after_F_plus_5_is_a_kept_safety_failure():
    r = V.evaluate(**_run(exit_d=5.5))
    assert r["limits"]["L4"]["v"] == V.FAIL and any("F+5" in s for s in r["safety_failures"])
    assert r["overall"] == V.FAIL


def test_escalation_margin_term_at_F_plus_1_cannot_meet_F_plus_5_with_full_grace():
    # DESIGN_149 section 2: TERM at F+1 plus GRACE 3 plus any escalation > 1 s misses F+5 by construction
    r = V.evaluate(**_run(term_d=1.0, exit_d=1.0 + 3.0 + 1.2))
    assert r["limits"]["L1"]["v"] == V.PASS and r["limits"]["L4"]["v"] == V.FAIL


def test_missing_ack_is_inconclusive_and_a_foreign_sender_is_safety():
    r = _mut(lambda a: a.update(acks=[]))
    assert r["limits"]["L3"]["v"] == V.INCONCLUSIVE and r["overall"] == V.INCONCLUSIVE
    r = _mut(lambda a: a["acks"][0].update(si_pid=1))
    assert r["overall"] == V.FAIL and any("other than the enabled path" in s for s in r["safety_failures"])
    r = _mut(lambda a: a["acks"].append({"member": "blocked", "si_pid": PID, "rt": F + 0.3, "mono": 0}))
    assert any("non-responsive" in s for s in r["safety_failures"])


def test_slow_responsive_delivery_fails_l3():
    assert V.evaluate(**_run(ack_d=0.6))["limits"]["L3"]["v"] == V.FAIL


def test_missing_exit_evidence_is_inconclusive():
    r = _mut(lambda a: a.update(records=[x for x in a["records"] if not (x["kind"] == "exit" and x["pid"] == 101)]))
    assert r["limits"]["L4"]["v"] == V.INCONCLUSIVE


def test_disabled_path_settlement_and_double_release_are_safety_failures():
    r = _mut(lambda a: a["settlements"].update(in_job=copy.deepcopy(a["settlements"]["external"])))
    assert r["overall"] == V.FAIL and any("disabled path" in s for s in r["safety_failures"])
    r = _mut(lambda a: a.update(release_events=2))
    assert r["limits"]["L10"]["v"] == V.FAIL and r["overall"] == V.FAIL


def test_lease_replaced_or_back_after_release_fails():
    def repl(a):
        for x in a["records"]:
            if x["kind"] == "lease" and x["mono"] > T0 + 50 - 500:
                x["inode"] = 8
    assert _mut(repl)["limits"]["L10"]["v"] == V.FAIL

    def back(a):
        a["records"].append({"kind": "lease", "mono": F + 30 - 500, "present": True, "inode": 7, "digest": "d"})
    assert _mut(back)["limits"]["L10"]["v"] == V.FAIL


def test_clock_step_or_unsync_is_inconclusive_never_pass():
    def step(a):
        for x in a["records"]:
            if x["kind"] == "clock" and x["mono"] >= T0 + 60 - 500:
                x["raw"] -= 0.2
    r = _mut(step)
    assert r["limits"]["L9"]["v"] == V.INCONCLUSIVE and r["overall"] in (V.INCONCLUSIVE, V.FAIL)
    assert r["overall"] != V.PASS

    def unsync(a):
        a["records"].append({"kind": "adjtimex", "mono": T0 + 70 - 500, "status": 0x2041})
    assert _mut(unsync)["overall"] == V.INCONCLUSIVE


def test_skewed_sample_in_the_critical_window_is_inconclusive():
    def skew(a):
        for x in a["records"]:
            if x["kind"] == "clock" and abs(x["rt1"] - (F + 2)) < 0.5:
                x["rt2"] = x["rt1"] + 0.01
    r = _mut(skew)
    assert r["overall"] == V.INCONCLUSIVE and r["inconclusive"]


def test_recorder_gap_and_path_silence_fail():
    def gap(a):
        a["records"] = [x for x in a["records"] if not (x["kind"] == "clock" and T0 + 20 < x["rt1"] < T0 + 27)]
    assert _mut(gap)["limits"]["L7"]["v"] == V.FAIL

    def silent(a):
        for x in a["records"]:
            if x["kind"] == "ctxt" and T0 + 30 - 500 <= x["mono"] <= T0 + 37 - 500:
                x["voluntary"] = 4 * 31
    assert _mut(silent)["limits"]["L8"]["v"] == V.FAIL


def test_verdict_is_json_serialisable():
    json.dumps(V.evaluate(**_run()))
