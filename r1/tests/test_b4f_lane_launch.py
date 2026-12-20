"""§4F lane wiring on the launch path (compute/20261219-75 add. 80 C1, C2, C6, R7, N5). CPU only.

Canned probe outputs come from ``test_b4f_busy.output``; the probe script is the real pinned file.
No device, lease or remote host is touched; the lanes parent and registry are temporary dirs.
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import os
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_busy as B
from r1.c3 import b4f_containment as CT
from r1.c3 import b4f_executor as E
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_lane as L
from r1.c3 import b4f_lane_launch as LL
from r1.c3 import b4f_runner as R
from r1.tests.test_b4f_busy import U, output


@pytest.fixture(autouse=True)
def _in_process_path2_leader(monkeypatch):
    """add. 99 N21: these wrapper tests play path 2 inside the pytest process (a fake armed.external.json
    naming this pid), so the host cannot be a leader spawned by it. Only the leader check is stubbed here;
    the real check is exercised in test_b4f_containment.py (test_n21_*) and by the watchdog-spawned tests."""
    monkeypatch.setattr(CT, "check_host_is_leader", lambda run_dir, digest: None)

REPO = Path(__file__).resolve().parents[2]


class Clock:
    def __init__(self, t=1_000.0):
        self.t = float(t)

    def __call__(self):
        return self.t


class Feed:
    """The injected ``execute``: returns the next canned probe output."""

    def __init__(self, *outputs):
        self.outputs = list(outputs)
        self.calls = 0

    def __call__(self, script_bytes):
        assert script_bytes == LL.PROBE_SCRIPT.read_bytes()
        self.calls += 1
        return self.outputs.pop(0)


def _lane(tmp_path, feed, lane_id="lane-a", clock=None):
    parent, registry = tmp_path / "lanes", tmp_path / "leases"
    parent.mkdir(exist_ok=True)
    registry.mkdir(exist_ok=True)
    root = LL.run_root(lane_id, parent)
    root.mkdir(exist_ok=True)
    binder = L.LaneBinder(root, list(B.FROZEN_ORDER), lane_id=lane_id,
                          probe_sha256=LL.PROBE_SHA256, execute=feed, parse=B.parse,
                          prior_starts=lambda: LL.durable_starts(lane_id, lanes_parent=parent,
                                                                 registry=registry),
                          clock=clock or Clock())
    probe = L.PinnedProbe(LL.PROBE_SCRIPT, LL.PROBE_SHA256, feed, B.parse)
    return LL.LaneSession(binder, probe, registry=registry), parent, registry


def _events(session):
    return [ev["event"] for ev in session.binder._read_journal()]


# ------------------------------------------------------------------------------- R7, N5, identity

def test_r7_unparseable_process_id_line_refuses():
    bad = output(pids=[(6, 4242, "C")]).replace(b"Process ID                        : 4242",
                                                 b"Process ID                        : N/A")
    with pytest.raises(ValueError, match="unparseable PIDS process line"):
        B.parse(bad)
    trailing = output(pids=[(6, 4242, "C")]).replace(b": 4242", b": 4242x")
    with pytest.raises(ValueError, match="unparseable PIDS process line"):
        B.parse(trailing)
    assert B.parse(output(pids=[(6, 4242, "C")]))[U[6]]["processes"] == 1


def test_n5_subclass_of_pinned_probe_refused(tmp_path):
    feed = Feed(output())
    session, *_ = _lane(tmp_path, feed)

    class Sub(L.PinnedProbe):
        def __call__(self):
            return B.parse(output())

    with session.binder.locked(), pytest.raises(ValueError, match="pinned producer"):
        session.binder.entry(Sub(LL.PROBE_SCRIPT, LL.PROBE_SHA256, feed, B.parse))


def test_c1_execute_and_parse_bound_by_identity(tmp_path):
    feed = Feed(output(), output())
    session, *_ = _lane(tmp_path, feed)
    canned = L.PinnedProbe(LL.PROBE_SCRIPT, LL.PROBE_SHA256, lambda b: output(), B.parse)
    with session.binder.locked(), pytest.raises(ValueError, match="not the bound ones"):
        session.binder.entry(canned)
    other_parse = L.PinnedProbe(LL.PROBE_SCRIPT, LL.PROBE_SHA256, feed, lambda o: B.parse(o))
    with session.binder.locked(), pytest.raises(ValueError, match="not the bound ones"):
        session.binder.entry(other_parse)
    assert feed.calls == 0 and not session.binder.record_path.exists()


def test_c1_production_factories_bind_the_pinned_objects():
    probe = LL.production_probe()
    assert type(probe) is L.PinnedProbe and probe.producer_sha256 == LL.PROBE_SHA256
    assert probe._execute is B.run_local and probe._parse is B.parse
    binder = LL.production_binder("lane-x")
    assert binder._execute is B.run_local and binder._parse is B.parse
    assert binder.dir == LL.LANES_PARENT / "lane-x" and binder.probe_sha256 == LL.PROBE_SHA256
    assert binder.ordered == B.FROZEN_ORDER and binder._prior_starts is not None
    assert LL.REGISTRY == LL.ADA_ROOT / "leases"
    assert b"/data1/zli538/paperbc_ada_20261219/b4f/leases" in LL.PROBE_SCRIPT.read_bytes()
    for bad in ("", ".", "..", "a/b", "../x"):
        with pytest.raises(ValueError):
            LL.run_root(bad)


def test_binder_refuses_half_bound_identity():
    with pytest.raises(ValueError, match="together"):
        L.LaneBinder("/tmp/x", list(B.FROZEN_ORDER), lane_id="l", probe_sha256=LL.PROBE_SHA256,
                     execute=lambda b: b"")


# ------------------------------------------------------------------------------- C1 session

def test_c1_session_acquire_journal_and_release(tmp_path):
    feed = Feed(output(used={5: 900}, util={5: 40}, apps=[(5, 11)], pids=[(5, 11, "C")]))
    session, parent, registry = _lane(tmp_path, feed)
    seen = []
    u = session.acquire("unit-1", acquire_card=seen.append)
    assert u == U[6] and seen == [U[6]]  # 5 busy -> the frozen order gives 6
    assert (registry / f"{U[6]}.lane-a").is_file()
    assert json.loads((registry / f"{U[6]}.lane-a").read_text())["unit_id"] == "unit-1"
    session.campaign_start("b4f:K:unit-1")
    session.release("unit-1", {"released": True})
    assert not (registry / f"{U[6]}.lane-a").exists()
    assert _events(session) == ["open", "bound", "acquisition", "campaign_start", "release"]
    # the next unit re-checks only the bound card; card 6 busy -> hold, nothing written
    feed.outputs.append(output(used={6: 900}, apps=[(6, 12)], pids=[(6, 12, "C")]))
    assert session.acquire("unit-2") is None
    assert _events(session)[-1] == "release" and not list(registry.iterdir())


def test_c1_busy_at_first_entry_holds_without_record(tmp_path):
    busy = {i: 900 for i in (4, 5, 6, 7)}
    feed = Feed(output(used=busy, apps=[(i, 20 + i) for i in (4, 5, 6, 7)],
                       pids=[(i, 20 + i, "C") for i in (4, 5, 6, 7)]))
    session, _, registry = _lane(tmp_path, feed)
    assert session.acquire("unit-1") is None
    assert not session.binder.record_path.exists() and not list(registry.iterdir())
    assert _events(session) == ["open"]


def test_c1_failed_acquisition_leaves_no_lease_and_no_acquisition(tmp_path):
    feed = Feed(output())
    session, _, registry = _lane(tmp_path, feed)

    def boom(u):
        raise RuntimeError("card setup failed")

    with pytest.raises(RuntimeError):
        session.acquire("unit-1", acquire_card=boom)
    assert not list(registry.iterdir()) and session.uuid is None
    assert _events(session) == ["open", "bound"]


def test_c1_our_own_lease_makes_the_card_busy_for_another_lane(tmp_path):
    feed = Feed(output())
    session, parent, registry = _lane(tmp_path, feed)
    assert session.acquire("unit-1") == U[5]
    lease = f"{U[5]}.lane-a"
    rows = B.parse(output(leases=[lease]))
    assert rows[U[5]]["leases"] == 1 and L.choose(list(B.FROZEN_ORDER), rows, None, True) == U[6]


def test_c1_campaign_start_and_release_need_an_acquired_card(tmp_path):
    session, *_ = _lane(tmp_path, Feed())
    with pytest.raises(ValueError):
        session.campaign_start("b4f:K:x")
    with pytest.raises(ValueError):
        session.release("x")


# ------------------------------------------------------------------------------- C2 durable starts

@pytest.mark.parametrize("plant", ["registry", "attempt", "moved_root"])
def test_c2_durable_start_refuses_first_k(tmp_path, plant):
    feed = Feed(output())
    session, parent, registry = _lane(tmp_path, feed)
    if plant == "registry":
        (registry / f"{U[7]}.lane-a").write_text("{}")
    elif plant == "attempt":
        (session.attempts_root / "unit-0__a01").mkdir(parents=True)
    else:
        (parent / "lane-a.old").mkdir()
    with pytest.raises(ValueError, match="durable records show a start"):
        session.acquire("unit-1")
    assert not session.binder.record_path.exists()


def test_c2_local_tail_truncation_plus_record_loss_is_refused(tmp_path):
    feed = Feed(output(), output())
    session, parent, registry = _lane(tmp_path, feed)
    assert session.acquire("unit-1") == U[5]
    session.binder.dir.joinpath(LL.ATTEMPTS_NAME, "unit-1__a01").mkdir(parents=True)
    session.release("unit-1", {"released": True})
    # attack: cut the journal back to "open" at a line boundary and delete the record
    jpath = session.binder.journal_path
    jpath.write_bytes(jpath.read_bytes().split(b"\n")[0] + b"\n")
    session.binder.record_path.unlink()
    fresh = LL.LaneSession(session.binder, session.probe, registry=registry)
    with pytest.raises(ValueError, match="durable records show a start"):
        fresh.acquire("unit-2")


def test_c2_other_lanes_do_not_count(tmp_path):
    feed = Feed(output())
    session, parent, registry = _lane(tmp_path, feed)
    (registry / f"{U[7]}.lane-b").write_text("{}")
    (parent / "lane-b").mkdir()
    assert LL.durable_starts("lane-a", lanes_parent=parent, registry=registry) == []


def test_c2_missing_registry_counts_as_evidence(tmp_path):
    assert LL.durable_starts("lane-a", lanes_parent=tmp_path, registry=tmp_path / "nope")


def test_c2_journal_starts_on_the_submit_host(tmp_path):
    journal = tmp_path / "round.json"
    journal.write_text(json.dumps({"intents": [
        {"key": "pbc-20261221-75-lane-a-u1", "status": "submitted"},
        {"key": "pbc-20261221-75-lane-b-u1", "status": "submitted"}]}))
    assert [i["key"] for i in LL.journal_starts(journal, "lane-a")] == ["pbc-20261221-75-lane-a-u1"]


# ------------------------------------------------------------------------------- runner and wrapper

class _WatchdogSpawnEnv:
    """Test stand-in for the environment the external watchdog gives the job it spawns (add. 88).

    A non-data descriptor: a test that sets ``wrapper.containment_environ`` overrides it per instance.
    """

    def __get__(self, wrapper, owner):
        if wrapper is None or wrapper.containment is None:
            return None
        return _spawn_env(wrapper)


def _load_wrapper():
    spec = importlib.util.spec_from_file_location("_b4f_lane_wrapper", REPO / "tools" / "b4f_job_wrapper.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.B4FJobWrapper.containment_environ = _WatchdogSpawnEnv()
    return module


_PLAN_IDS = itertools.count()


def _sealed_plan(tmp_path, span, useful_s=None, *, disabled_path=None, admit=True):
    """Add. 88 item 2: seal a real plan; admit it against an external record naming a live process."""
    run_dir = tmp_path / f"containment-{next(_PLAN_IDS)}"
    run_dir.mkdir()
    plan = CT.make_plan(span, time.time(), job_argv=["b4f_job_wrapper"], release_argv=["true"],
                        drain_argv=["true"],  # add. 93 F9: production needs a bound drain
                        T=useful_s, disabled_path=disabled_path)
    digest = CT.seal_plan(run_dir, plan)
    if admit:
        me = os.getpid()
        CT._write_excl(run_dir / "armed.external.json",
                       CT._canon({"path": "external", "pid": me, "start": CT.start_identity(me),
                                  "plan_sha256": digest, "F": plan.F}), 0o444)
        CT.admit(run_dir, digest, production=disabled_path is None)
    return run_dir, digest


def _spawn_env(wrapper):
    """The environment the external watchdog gives the job it spawns."""
    return {"B4F_CONTAINMENT_RUN_DIR": wrapper.containment["run_dir"],
            "B4F_CONTAINMENT_PLAN_SHA256": wrapper.containment["plan_sha256"]}


def _wrapper_config(tmp_path, session, **extra):
    cont = extra.get("containment", {"span": "short_364"})
    if (isinstance(cont, dict) and cont.get("span") in CT.PRICED_SPANS_R
            and "plan_sha256" not in cont and "run_dir" not in cont):
        try:
            run_dir, digest = _sealed_plan(tmp_path, cont["span"], cont.get("useful_s"))
        except CT.ContainmentError:
            pass  # the wrapper refuses this span/T before it reads any plan
        else:
            cont = dict(cont, run_dir=str(run_dir), plan_sha256=digest)
    extra = dict(extra, containment=cont)
    host = "ada_server"
    cfg = {
        "executor_config": {"schema": "paperb_b4f_executor_config/v1",
                            "proposer_manifest": {"proposer": {}},
                            "audit_environment_probe": lambda: {"ok": True}},
        "placement": "ada_lane", "lane_id": "lane-a", "containment": {"span": "short_364"},
        "unit_id": "digits_mlp__s11300001", "attempt_id": "digits_mlp__s11300001__a01",
        "host": host, "attempt_root": str(session.attempts_root / "digits_mlp__s11300001__a01"),
        "launch_root": str(tmp_path / "launch"),
        "heartbeat_path": str(tmp_path / "hb.json"),
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "wg.json"),
        "budget_state_path": str(tmp_path / "budget.json"),
        "storage_state_path": str(tmp_path / "storage.json"),
        "roster_row": {"campaign_id": "digits_mlp__s11300001", "order": 1,
                       "arm_order": ["P", "K", "X", "L"],
                       "audit_seeds": list(range(11400001, 11400011))},
        "host_free_bytes": {host: 20 * G.GIB}, "host_free_entries": {host: 2_000_000},
        "copy_host": host, "copy_free_bytes": 20 * G.GIB, "copy_free_entries": 2_000_000,
        "retained_bytes": 0, "retained_entries": 0,
    }
    cfg.update(extra)
    (tmp_path / "launch").mkdir(exist_ok=True)
    return cfg


def test_c1_wrapper_runs_a_unit_on_the_bound_card(tmp_path, monkeypatch):
    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    wrapper_mod = _load_wrapper()
    feed = Feed(output(used={5: 900}, apps=[(5, 11)], pids=[(5, 11, "C")]))
    session, parent, registry = _lane(tmp_path, feed)
    released, arms = [], []
    wrapper = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session),
        release_primary=lambda u, r: released.append(r) or {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: arms.append(kw["campaign_id"]),
        audit_executor=lambda **kw: None, clock=Clock(), heartbeat_interval_s=0.02)
    wrapper.lane_session = session
    import os
    seen_visible = []
    orig = wrapper_mod._bind_visible_card
    monkeypatch.setattr(wrapper_mod, "_bind_visible_card",
                        lambda u: (orig(u), seen_visible.append(os.environ["CUDA_VISIBLE_DEVICES"])))
    terminal = wrapper.run()
    assert terminal["status"] == "complete" and wrapper.runner.card == U[6]
    assert seen_visible == [U[6]]
    ev = session.binder._read_journal()
    assert [e["event"] for e in ev] == ["open", "bound", "acquisition"] + ["campaign_start"] * 4 + ["release"]
    assert [e["campaign_id"] for e in ev if e["event"] == "campaign_start"] == arms
    assert not list(registry.iterdir())  # lease dropped after the confirmed release
    receipt = json.loads((session.attempts_root / "digits_mlp__s11300001__a01" / "wrapper.json").read_text())
    assert receipt["lane"]["bound_uuid"] == U[6] and receipt["lane"]["lane_id"] == "lane-a"


def test_c1_wrapper_holds_when_the_bound_card_is_busy(tmp_path):
    wrapper_mod = _load_wrapper()
    busy = {i: 900 for i in (4, 5, 6, 7)}
    feed = Feed(output(used=busy, apps=[(i, 20 + i) for i in (4, 5, 6, 7)],
                       pids=[(i, 20 + i, "C") for i in (4, 5, 6, 7)]))
    session, _, registry = _lane(tmp_path, feed)
    arms = []
    wrapper = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session), release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: arms.append(kw), audit_executor=lambda **kw: None)
    wrapper.lane_session = session
    assert wrapper.run()["status"] == "held"
    assert arms == [] and wrapper.runner is None and not list(registry.iterdir())


def test_c1_wrapper_admission_refusal_releases_the_lane(tmp_path):
    wrapper_mod = _load_wrapper()
    feed = Feed(output())
    session, _, registry = _lane(tmp_path, feed)
    cfg = _wrapper_config(tmp_path, session, host_free_bytes={"ada_server": 1},
                          copy_free_bytes=1)
    wrapper = wrapper_mod.B4FJobWrapper(
        cfg, release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    wrapper.lane_session = session
    with pytest.raises(G.B4FStorageStop):
        wrapper.run()
    assert wrapper.runner is not None and wrapper.runner.admitted is False
    assert [e["event"] for e in session.binder._read_journal()] == ["open", "bound", "acquisition", "release"]
    assert not list(registry.iterdir())


def test_add88_ada_lane_duration_is_the_span_T_not_3599(tmp_path):
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed())
    mk = lambda **kw: wrapper_mod.B4FJobWrapper(_wrapper_config(tmp_path, session, **kw),
                                                release_primary=lambda u, r: {"released": True},
                                                release_fallback=lambda u, r: {"released": True},
                                                arm_executor=lambda **k: None, audit_executor=lambda **k: None)
    assert mk().allowed_job_duration_s == 339.0
    w = mk(containment={"span": "row_30604"})
    assert w.allowed_job_duration_s == 30579.0 and w.containment_span == "row_30604"
    assert mk(containment={"span": "control_120"}).allowed_job_duration_s == 95.0
    assert mk(containment={"span": "short_526"}, allowed_job_duration_s=400).allowed_job_duration_s == 400
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="T = 501"):
        mk(containment={"span": "short_526"}, allowed_job_duration_s=502)
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="R - 25"):
        mk(containment={"span": "short_364", "useful_s": 340})  # the 25 s are counted once
    for bad in (None, {}, {"span": "row_3599"}):
        with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="containment.span"):
            mk(containment=bad)


def _kw():
    return dict(release_primary=lambda u, r: {"released": True}, release_fallback=lambda u, r: {"released": True},
                arm_executor=lambda **k: None, audit_executor=lambda **k: None)


def test_add88_wrapper_binds_the_sealed_plan(tmp_path):
    """Path 1 wiring: an ada_lane config names its sealed plan; span, T and digest must agree."""
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed())
    mk = lambda cont: wrapper_mod.B4FJobWrapper(_wrapper_config(tmp_path, session, containment=cont), **_kw())
    w = mk({"span": "short_526"})
    assert w.containment["span"] == "short_526" and w.containment["T"] == 501.0
    t0 = json.loads((Path(w.containment["run_dir"]) / "plan.json").read_bytes())["t0"]
    assert w.containment["F"] == pytest.approx(t0 + CT.LEAD_S + 501.0, abs=1e-6)
    run_dir, digest = _sealed_plan(tmp_path, "short_364")
    for cont in ({"span": "short_364", "run_dir": str(run_dir)},                         # no digest
                 {"span": "short_364", "plan_sha256": digest},                           # no run dir
                 {"span": "short_364", "run_dir": "rel/dir", "plan_sha256": digest}):    # not absolute
        with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="containment.run_dir"):
            mk(cont)
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="sealed plan refused"):
        mk({"span": "short_364", "run_dir": str(run_dir), "plan_sha256": "0" * 64})       # digest mismatch
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="binds span short_364"):
        mk({"span": "short_526", "run_dir": str(run_dir), "plan_sha256": digest})         # another span
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="binds span short_364"):
        mk({"span": "short_364", "useful_s": 300, "run_dir": str(run_dir), "plan_sha256": digest})  # another T
    proof_dir, proof_digest = _sealed_plan(tmp_path, "short_364", disabled_path="in_job")
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="proof-mode"):
        mk({"span": "short_364", "run_dir": str(proof_dir), "plan_sha256": proof_digest})


def test_add88_wrapper_arms_the_in_job_deadman_before_any_work(tmp_path, monkeypatch):
    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    wrapper_mod = _load_wrapper()
    feed = Feed(output(used={5: 900}, apps=[(5, 11)], pids=[(5, 11, "C")]))
    session, parent, registry = _lane(tmp_path, feed)
    seen = []
    w = wrapper_mod.B4FJobWrapper(_wrapper_config(tmp_path, session), clock=Clock(), heartbeat_interval_s=0.02,
                                  **dict(_kw(), arm_executor=lambda **kw: seen.append(
                                      (Path(w.containment["run_dir"]) / "armed.in_job.json").is_file())))
    w.lane_session = session
    armed_before_lane = []
    real_acquire = session.acquire
    monkeypatch.setattr(session, "acquire", lambda *a, **k: (
        armed_before_lane.append((Path(w.containment["run_dir"]) / "armed.in_job.json").is_file()),
        real_acquire(*a, **k))[1])
    import threading
    assert not any(t.name == "b4f-injob-deadman" for t in threading.enumerate())
    assert w.run()["status"] == "complete"
    assert armed_before_lane == [True] and seen == [True] * 4
    armed = json.loads((Path(w.containment["run_dir"]) / "armed.in_job.json").read_bytes())
    assert armed["plan_sha256"] == w.containment["plan_sha256"] and armed["F"] == w.containment["F"]
    # add. 94: path 1 is a separate sentinel process; the wrapper is its host
    assert armed["process"] is True and armed["host_pid"] == os.getpid() and armed["pid"] != os.getpid()
    receipt = json.loads((session.attempts_root / "digits_mlp__s11300001__a01" / "wrapper.json").read_text())
    assert receipt["containment"]["plan_sha256"] == w.containment["plan_sha256"]
    assert receipt["containment"]["in_job_armed"] == armed
    deadline = time.time() + 2.0  # disarmed on exit: the dead-man thread ends at its next poll
    while time.time() < deadline and any(t.name == "b4f-injob-deadman" and t.is_alive()
                                         for t in threading.enumerate()):
        time.sleep(0.05)
    assert not any(t.name == "b4f-injob-deadman" and t.is_alive() for t in threading.enumerate())
    assert not (Path(w.containment["run_dir"]) / "settled.in_job.json").exists()  # never fired


def test_add88_wrapper_refuses_to_start_unarmed(tmp_path, monkeypatch):
    """No spawn environment, no admission, a past deadline or a second arming: no lane, no card, no work."""
    wrapper_mod = _load_wrapper()

    def attempt(tmp, cont=None, env=None, prep=None):
        tmp.mkdir()
        session, _, registry = _lane(tmp, Feed(output()))
        arms = []
        w = wrapper_mod.B4FJobWrapper(
            _wrapper_config(tmp, session, **({} if cont is None else {"containment": cont})),
            **dict(_kw(), arm_executor=lambda **kw: arms.append(kw)))
        w.lane_session = session
        if env is not None:
            w.containment_environ = env(w)
        if prep is not None:
            prep(w)
        with pytest.raises(wrapper_mod.B4FLaunchBindingError) as info:
            w.run()
        assert arms == [] and w.runner is None and not session.binder.record_path.exists()
        assert not list(registry.iterdir())
        return str(info.value)

    assert "not spawned" in attempt(tmp_path / "a", env=lambda w: {})
    assert "not spawned" in attempt(tmp_path / "b", env=lambda w: dict(
        _spawn_env(w), B4F_CONTAINMENT_PLAN_SHA256="f" * 64))
    run_dir, digest = _sealed_plan(tmp_path, "short_364", admit=False)
    assert "not admitted" in attempt(tmp_path / "c", cont={"span": "short_364", "run_dir": str(run_dir),
                                                           "plan_sha256": digest})
    assert "did not arm" in attempt(  # one job per plan: armed.in_job.json is O_EXCL
        tmp_path / "d", prep=lambda w: (Path(w.containment["run_dir"]) / "armed.in_job.json").write_text("{}"))
    assert "F has passed" in attempt(tmp_path / "e", prep=lambda w: monkeypatch.setattr(
        wrapper_mod.time, "time", lambda: w.containment["F"] + 1.0))
    monkeypatch.undo()


def test_c1_wrapper_refuses_configured_card_and_ada_without_lane(tmp_path):
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed())
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="lane binder"):
        wrapper_mod.B4FJobWrapper(_wrapper_config(tmp_path, session, card=U[5]),
                                  arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    cfg = _wrapper_config(tmp_path, session, card=U[5])
    cfg.pop("placement")
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="placement ada_lane"):
        wrapper_mod.B4FJobWrapper(cfg, arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)


def test_c1_wrapper_refuses_attempt_root_outside_the_lane(tmp_path):
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed(output()))
    wrapper = wrapper_mod.B4FJobWrapper(
        _wrapper_config(tmp_path, session, attempt_root=str(tmp_path / "elsewhere" / "a01")),
        release_primary=lambda u, r: {"released": True},
        release_fallback=lambda u, r: {"released": True},
        arm_executor=lambda **kw: None, audit_executor=lambda **kw: None)
    wrapper.lane_session = session
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="attempt_root"):
        wrapper.run()
    assert not session.binder.record_path.exists()


def test_c1_runner_refuses_a_card_that_is_not_the_lane_card(tmp_path):
    session, *_ = _lane(tmp_path, Feed(output()))
    assert session.acquire("u") == U[5]
    ecfg = {"schema": "paperb_b4f_executor_config/v1", "proposer_manifest": {"proposer": {}},
            "audit_environment_probe": lambda: {"ok": True}}
    with pytest.raises(R.B4FRunnerError, match="bound card"):
        R.B4FUnitRunner(unit_id="u", attempt_id="u__a01", host="ada_server", card=U[6],
                        attempt_root=session.attempts_root / "u__a01", lane=session,
                        executor_config=ecfg)
    with pytest.raises(R.B4FRunnerError, match="attempts root"):
        R.B4FUnitRunner(unit_id="u", attempt_id="u__a01", host="ada_server", card=U[5],
                        attempt_root=tmp_path / "u__a01", lane=session, executor_config=ecfg)
    with pytest.raises(R.B4FRunnerError, match="bound card"):
        R.B4FUnitRunner(unit_id="u", attempt_id="u__a01", host="ada_server", card=U[5],
                        attempt_root=session.attempts_root / "u__a01", lane=object(),
                        executor_config=ecfg)


# ------------------------------------------------------------------------------- C6 environment

def test_c6_bytecode_rule_needs_the_environment(monkeypatch):
    monkeypatch.setattr(E.sys, "dont_write_bytecode", True)
    monkeypatch.setattr(E.sys, "pycache_prefix", None, raising=False)
    monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "1")
    monkeypatch.delenv("PYTHONPYCACHEPREFIX", raising=False)
    assert E._bytecode_rule_refusal() is None
    monkeypatch.delenv("PYTHONDONTWRITEBYTECODE")
    assert "environment" in E._bytecode_rule_refusal()
    monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "1")
    monkeypatch.setenv("PYTHONPYCACHEPREFIX", "/tmp/elsewhere")
    assert "PYTHONPYCACHEPREFIX" in E._bytecode_rule_refusal()


def test_c6_wrapper_main_sets_the_environment(monkeypatch, tmp_path):
    wrapper_mod = _load_wrapper()
    monkeypatch.delenv("PYTHONDONTWRITEBYTECODE", raising=False)
    monkeypatch.setenv("PYTHONPYCACHEPREFIX", "/tmp/x")
    monkeypatch.setattr(wrapper_mod.sys, "dont_write_bytecode", False)
    (tmp_path / "cfg.json").write_text("{}")
    with pytest.raises(wrapper_mod.B4FLaunchBindingError):
        wrapper_mod.main(["--launch-config", str(tmp_path / "cfg.json")])
    import os
    assert wrapper_mod.sys.dont_write_bytecode is True
    assert os.environ["PYTHONDONTWRITEBYTECODE"] == "1" and "PYTHONPYCACHEPREFIX" not in os.environ


# ------------------------------------------------------------------------------- add. 82 R8, R9, C8

def test_r8_dotted_lane_id_refused_and_whole_suffix_compared(tmp_path):
    """Local add. 26 R8 case: with a dotted id the lane's own lease was invisible to durable_starts."""
    for bad in ("b4f.L1", "lane.a", "a.", "lane-a.old"):
        with pytest.raises(ValueError, match="lane id"):
            LL.run_root(bad, tmp_path)
        with pytest.raises(ValueError, match="lane id"):
            L.LaneBinder(tmp_path / "x", list(B.FROZEN_ORDER), lane_id=bad, probe_sha256=LL.PROBE_SHA256)
    feed = Feed(output())
    session, parent, registry = _lane(tmp_path, feed, lane_id="b4f-L1")
    (registry / f"{U[5]}.b4f-L1").write_text("{}")       # the lane's own lease, journal and record lost
    (registry / f"{U[6]}.b4f-L10").write_text("{}")      # another lane: not this lane's evidence
    assert LL.durable_starts("b4f-L1", lanes_parent=parent, registry=registry) == [f"registry:{U[5]}.b4f-L1"]
    with pytest.raises(ValueError, match="durable records show a start"):
        session.acquire("u2")
    assert not session.binder.record_path.exists()


def _non_lane_config(tmp_path, session, host):
    cfg = _wrapper_config(tmp_path, session, card=U[5])
    for k in ("placement", "lane_id"):
        cfg.pop(k)
    cfg.update(host=host, copy_host=host, host_free_bytes={host: 1 << 34}, host_free_entries={host: 2_000_000})
    return cfg


def test_r9_ada_refusal_keys_on_the_executing_host_and_the_ada_root(tmp_path, monkeypatch):
    wrapper_mod = _load_wrapper()
    session, *_ = _lane(tmp_path, Feed())
    kw = dict(release_primary=lambda u, r: {"released": True}, release_fallback=lambda u, r: {"released": True},
              arm_executor=lambda **k: None, audit_executor=lambda **k: None)
    # Ada's own hostname in the config (Local's add. 26 case) and the alias are both refused
    for host in ("ucrtasl", "UCRTASL.local", "ada_server"):
        with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="placement ada_lane"):
            wrapper_mod.B4FJobWrapper(_non_lane_config(tmp_path, session, host), **kw)
    # any config host string, when the wrapper actually runs on Ada
    monkeypatch.setattr(wrapper_mod.socket, "gethostname", lambda: "ucrtasl")
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="executing host"):
        wrapper_mod.B4FJobWrapper(_non_lane_config(tmp_path, session, "deepthought"), **kw)
    monkeypatch.undo()
    # any config host string, when the Ada run root exists on this host
    monkeypatch.setattr(wrapper_mod.LL, "ADA_ROOT", tmp_path)
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="Ada run root"):
        wrapper_mod.B4FJobWrapper(_non_lane_config(tmp_path, session, "deepthought"), **kw)
    monkeypatch.undo()
    # elsewhere a non-lane launch stays possible; lane_services needs a lane
    w = wrapper_mod.B4FJobWrapper(_non_lane_config(tmp_path, session, "c03-001-175.gridka.de"), **kw)
    assert w.ada_lane is False and w.config["card"] == U[5]
    with pytest.raises(wrapper_mod.B4FLaunchBindingError, match="lane_services needs placement ada_lane"):
        wrapper_mod.B4FJobWrapper(dict(_non_lane_config(tmp_path, session, "c03-001-175.gridka.de"),
                                       lane_services=[{"name": "a", "argv": ["x"], "port": 1}]), **kw)


def test_c8_marker_outside_the_run_root_is_written_before_the_lease(tmp_path):
    feed = Feed(output(), output())
    session, parent, registry = _lane(tmp_path, feed)
    marker = LL.markers_dir(registry) / "lane-a"
    assert session.markers == tmp_path / "lane-markers" and LL.LANE_MARKERS == LL.markers_dir(LL.REGISTRY)
    seen = []
    u = session.acquire("unit-1", acquire_card=lambda u: seen.append(marker.read_bytes()))
    assert len(seen) == 1 and json.loads(seen[0])["uuid"] == u  # the marker existed inside the lease
    assert oct(marker.stat().st_mode & 0o777) == "0o600"
    session.release("unit-1", {"released": True})
    assert session.acquire("unit-2") == u
    lines = [json.loads(x) for x in marker.read_bytes().splitlines()]
    assert [(x["lane_id"], x["uuid"], x["unit_id"]) for x in lines] == [
        ("lane-a", u, "unit-1"), ("lane-a", u, "unit-2")]
    session.release("unit-2", {"released": True})
    assert marker.is_file() and not list(registry.iterdir())  # never removed by a release


def test_c8_hold_writes_no_marker(tmp_path):
    busy = {i: 900 for i in (4, 5, 6, 7)}
    feed = Feed(output(used=busy, apps=[(i, 20 + i) for i in (4, 5, 6, 7)],
                       pids=[(i, 20 + i, "C") for i in (4, 5, 6, 7)]))
    session, _, registry = _lane(tmp_path, feed)
    assert session.acquire("unit-1") is None
    assert not (LL.markers_dir(registry) / "lane-a").exists()


def test_c8_renamed_run_root_cannot_reopen_first_k(tmp_path):
    """Local add. 26 C8 case: after a released unit the run root is renamed; the marker still refuses."""
    feed = Feed(output(), output())
    session, parent, registry = _lane(tmp_path, feed)
    u = session.acquire("u1")
    (session.attempts_root / "u1__a01").mkdir(parents=True)
    session.campaign_start("b4f:K:u1")
    session.release("u1", {"released": True})
    (parent / "lane-a").rename(parent / "old-lane-a")
    assert LL.durable_starts("lane-a", lanes_parent=parent, registry=registry) == ["marker:lane-a"]
    idx = {v: k for k, v in U.items()}[u]
    fresh, _, _ = _lane(tmp_path, Feed(output(used={idx: 900}, apps=[(idx, 9)], pids=[(idx, 9, "C")])))
    with pytest.raises(ValueError, match="durable records show a start"):
        fresh.acquire("u2")
    assert not fresh.binder.record_path.exists()
