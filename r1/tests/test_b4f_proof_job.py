"""Add. 92 item 3: the containment proof job on the deployed chain (Mac, no GPU, no lease outside tmp)."""
from __future__ import annotations

import itertools
import json
import os
import time

import pytest

from r1.c3 import b4f_containment as CT
from r1.tests.test_b4f_busy import U, output
from r1.tests.test_b4f_lane_launch import Feed, _lane, _load_wrapper, _wrapper_config

_IDS = itertools.count()


class StepClock:
    """Real time until ``jump`` is called, then real time + offset (drives the hold loop only)."""

    def __init__(self):
        self.offset = 0.0

    def __call__(self):
        return time.time() + self.offset


def _proof_plan(tmp_path, span, disabled_path, *, admit=True):
    run_dir = tmp_path / f"proof-{next(_IDS)}"
    run_dir.mkdir()
    plan = CT.make_plan(span, time.time(), job_argv=["b4f_job_wrapper", "--containment-proof"],
                        release_argv=["true"], disabled_path=disabled_path)
    digest = CT.seal_plan(run_dir, plan)
    if admit:
        if disabled_path != "external":  # path external enabled: admission needs its live arm record
            me = os.getpid()
            CT._write_excl(run_dir / "armed.external.json",
                           CT._canon({"path": "external", "pid": me, "start": CT.start_identity(me),
                                      "plan_sha256": digest, "F": plan.F}), 0o444)
        CT.admit(run_dir, digest, production=False)
    return run_dir, digest, plan


def _cfg(tmp_path, run_dir, digest, span="short_364", **extra):
    cfg = {"placement": "ada_lane", "lane_id": "lane-a", "unit_id": "proof-short_364-external",
           "proof_root": str(tmp_path / "proof-root"),
           "containment": {"span": span, "run_dir": str(run_dir), "plan_sha256": digest}}
    cfg.update(extra)
    return cfg


def _idle_feed():
    return Feed(output(used={5: 900}, apps=[(5, 11)], pids=[(5, 11, "C")]))


def test_production_wrapper_still_refuses_a_proof_plan(tmp_path):
    w = _load_wrapper()
    session, _, _ = _lane(tmp_path, _idle_feed())
    run_dir, digest, _ = _proof_plan(tmp_path, "short_364", "in_job")
    with pytest.raises(w.B4FLaunchBindingError, match="proof-mode plan"):
        w.B4FJobWrapper(_wrapper_config(tmp_path, session, containment={
            "span": "short_364", "run_dir": str(run_dir), "plan_sha256": digest}))


def test_proof_job_refuses_a_production_plan_and_useful_work(tmp_path):
    w = _load_wrapper()
    run_dir, digest, _ = _proof_plan(tmp_path, "short_364", None)
    with pytest.raises(w.B4FLaunchBindingError, match="disable exactly one path"):
        w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest))
    run_dir, digest, _ = _proof_plan(tmp_path, "short_364", "in_job")
    for key in ("executor_config", "executor_config_path", "roster_row", "campaign_id"):
        with pytest.raises(w.B4FLaunchBindingError, match="no useful-work binding"):
            w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest, **{key: {}}))
    with pytest.raises(w.B4FLaunchBindingError, match="lane binder"):
        w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest, card=U[6]))
    with pytest.raises(w.B4FLaunchBindingError, match="span"):
        w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest, span="short_526"))
    with pytest.raises(w.B4FLaunchBindingError, match="placement ada_lane"):
        w.B4FContainmentProofJob(dict(_cfg(tmp_path, run_dir, digest), placement="htcondor"))


@pytest.mark.parametrize("disabled", ["in_job", "external"])
def test_r13_proof_job_on_linux_refuses_a_plan_without_the_lane_cgroup(tmp_path, monkeypatch, disabled):
    w = _load_wrapper()
    run_dir, digest, _ = _proof_plan(tmp_path, "short_364", disabled)  # admitted on the Mac branch
    monkeypatch.setattr(CT, "_LINUX", True)
    with pytest.raises(w.B4FLaunchBindingError, match="lane cgroup"):
        w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest))
    monkeypatch.setattr(CT, "_LINUX", False)
    job = w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest))
    job.containment_environ = {"B4F_CONTAINMENT_RUN_DIR": str(run_dir), "B4F_CONTAINMENT_PLAN_SHA256": digest}
    monkeypatch.setattr(CT, "_LINUX", True)  # an admission record without a job sub-cgroup is refused too
    with pytest.raises(w.B4FLaunchBindingError, match="lane job sub-cgroup"):
        job._check_admission()


def test_external_alone_requires_the_watchdog_spawn_and_admission(tmp_path):
    w = _load_wrapper()
    run_dir, digest, _ = _proof_plan(tmp_path, "short_364", "in_job")
    job = w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest))
    job.containment_environ = {}
    with pytest.raises(w.B4FLaunchBindingError, match="not spawned by the external watchdog"):
        job.run()
    run_dir, digest, _ = _proof_plan(tmp_path, "short_364", "in_job", admit=False)
    job = w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest))
    job.containment_environ = {"B4F_CONTAINMENT_RUN_DIR": str(run_dir), "B4F_CONTAINMENT_PLAN_SHA256": digest}
    with pytest.raises(w.B4FLaunchBindingError, match="not admitted"):
        job.run()


def test_external_alone_holds_the_bound_card_and_never_arms_in_job(tmp_path, monkeypatch):
    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    w = _load_wrapper()
    session, _, registry = _lane(tmp_path, _idle_feed())
    run_dir, digest, plan = _proof_plan(tmp_path, "short_364", "in_job")
    clock, holds = StepClock(), []

    def hold(seconds):  # first hold: the job is holding; then jump past F + 30 (the path "failed")
        holds.append(seconds)
        rec = json.loads((tmp_path / "proof-root" / "proof_job.json").read_bytes())
        assert rec["status"] == "holding" and rec["uuid"] == U[6]
        assert os.environ["CUDA_VISIBLE_DEVICES"] == U[6] and list(registry.glob("*")) != []
        clock.offset = plan.F + 31 - time.time()

    job = w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest), hold=hold, clock=clock)
    job.lane_session = session
    job.containment_environ = {"B4F_CONTAINMENT_RUN_DIR": str(run_dir), "B4F_CONTAINMENT_PLAN_SHA256": digest}
    rec = job.run()
    assert holds and rec["status"] == "path_failed" and "self_released_at" in rec
    assert not (run_dir / "armed.in_job.json").exists()  # the disabled path stays untouched
    assert session.uuid is None and not [p for p in registry.glob("*") if p.is_file()]
    events = [ev["event"] for ev in session.binder._read_journal()]
    assert "acquisition" in events and events[-1] == "release"


def test_in_job_alone_arms_the_deadman_without_the_external_path(tmp_path, monkeypatch):
    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    w = _load_wrapper()
    session, _, _ = _lane(tmp_path, _idle_feed())
    run_dir, digest, plan = _proof_plan(tmp_path, "short_364", "external")
    assert not (run_dir / "armed.external.json").exists()
    clock = StepClock()

    def hold(seconds):
        armed = json.loads((run_dir / "armed.in_job.json").read_bytes())
        assert armed["plan_sha256"] == digest and armed["F"] == plan.F
        # add. 94: path 1 is a separate sentinel process; this job is its host
        assert armed["process"] is True and armed["host_pid"] == os.getpid() and armed["pid"] != os.getpid()
        clock.offset = plan.F + 31 - time.time()  # the hold loop only; the dead-man runs on real time

    job = w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest), hold=hold, clock=clock)
    job.lane_session = session
    job.containment_environ = {}  # in-job alone: no watchdog spawn
    rec = job.run()
    assert rec["status"] == "path_failed" and rec["alone"] == "in_job"
    assert not (run_dir / "armed.external.json").exists()
    assert not (run_dir / "settled.in_job.json").exists()  # disarmed long before the real F


def _load_settle():
    import importlib.util
    from r1.tests.test_b4f_lane_launch import REPO
    spec = importlib.util.spec_from_file_location("_b4f_lane_settle", REPO / "tools" / "b4f_lane_settle.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _Args:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def test_settlement_drain_and_release_after_the_job_is_gone(tmp_path):
    from r1.c3 import b4f_lane_launch as LL
    S = _load_settle()
    idle = output(used={5: 900}, apps=[(5, 11)], pids=[(5, 11, "C")])
    session, _, registry = _lane(tmp_path, Feed(idle, idle, idle, idle))
    assert session.acquire("proof-u1") == U[6]
    lease = registry / f"{U[6]}.lane-a"
    assert lease.exists()
    # drain: the bound card (6) is idle apart from its own lease; card 5 is busy and irrelevant
    rc, out = S.drain(_Args(wait_s=0.0), binder=session.binder, probe=session.probe)
    assert rc == 0 and out["drained"] and out["uuid"] == U[6] and "leases" in out["row"]
    # release: refuses another unit's name and a stray service record; then releases exactly this lease
    with pytest.raises(ValueError, match="does not name unit"):
        S.release(_Args(lane_id="lane-a", unit_id="other", no_services=True), binder=session.binder,
                  registry=registry)
    with pytest.raises(ValueError, match="no lane-service record"):
        S.release(_Args(lane_id="lane-a", unit_id="proof-u1", no_services=False), binder=session.binder,
                  registry=registry)
    assert lease.exists()
    rc, out = S.release(_Args(lane_id="lane-a", unit_id="proof-u1", no_services=True), binder=session.binder,
                        registry=registry)
    assert rc == 0 and out["released"] and not lease.exists()
    ev = session.binder._read_journal()[-1]
    assert ev["event"] == "release" and ev["unit_id"] == "proof-u1" and ev["by"] == "containment_settlement"
    with pytest.raises(ValueError, match="no lease entry"):
        S.release(_Args(lane_id="lane-a", unit_id="proof-u1", no_services=True), binder=session.binder,
                  registry=registry)
    assert LL.DRAIN_FIELDS == ("processes", "contexts", "excess_memory_bytes", "utilization")


def test_settlement_drain_reports_a_busy_bound_card(tmp_path):
    S = _load_settle()
    idle = output(used={5: 900}, apps=[(5, 11)], pids=[(5, 11, "C")])
    busy6 = output(used={6: 900}, apps=[(6, 12)], pids=[(6, 12, "C")])
    session, _, _ = _lane(tmp_path, Feed(idle, busy6, busy6, busy6, busy6))
    assert session.acquire("proof-u2") == U[6]  # one entry probe
    t = [0.0]
    rc, out = S.drain(_Args(wait_s=2.0), binder=session.binder, probe=session.probe,
                      sleep=lambda s: t.__setitem__(0, t[0] + s), clock=lambda: t[0])
    assert rc == 1 and not out["drained"] and out["row"]["processes"] == 1 and out["polls"] >= 2


def test_settle_release_refuses_when_a_service_is_not_stopped(tmp_path):
    from r1.c3 import b4f_lane_launch as LL
    idle = output(used={5: 900}, apps=[(5, 11)], pids=[(5, 11, "C")])
    session, _, registry = _lane(tmp_path, Feed(idle, idle))
    assert session.acquire("proof-u3") == U[6]
    with pytest.raises(ValueError, match="not verified stopped"):
        LL.settle_release(session.binder, "proof-u3", registry=registry,
                          stop_services=lambda: {"all_stopped": False})
    assert (registry / f"{U[6]}.lane-a").exists()


def test_held_when_the_bound_card_is_busy(tmp_path):
    w = _load_wrapper()
    busy = Feed(*[output(used={i: 900 for i in range(8)},
                         apps=[(i, 100 + i) for i in range(8)],
                         pids=[(i, 100 + i, "C") for i in range(8)])] * 4)
    session, _, registry = _lane(tmp_path, busy)
    run_dir, digest, _ = _proof_plan(tmp_path, "short_364", "in_job")
    job = w.B4FContainmentProofJob(_cfg(tmp_path, run_dir, digest), hold=lambda s: pytest.fail("held job held"))
    job.lane_session = session
    job.containment_environ = {"B4F_CONTAINMENT_RUN_DIR": str(run_dir), "B4F_CONTAINMENT_PLAN_SHA256": digest}
    rec = job.run()
    assert rec["status"] == "held" and not [p for p in registry.glob("*") if p.is_file()]
