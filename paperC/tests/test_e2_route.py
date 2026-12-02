"""Route-supervisor state machine tests; no network, model or worker execution."""

import json
import time
from pathlib import Path

import pytest

from paperc import e2_route as R

SECOND = 1_000_000_000


class Clock:
    def __init__(self, start=0.0):
        self.t = start

    def monotonic_ns(self):
        return int(self.t * SECOND)

    def monotonic(self):
        return self.t

    def sleep(self, seconds):
        self.t += seconds


def watcher(tmp_path, probe, *, attest=lambda: None, clock=None, publish=None, **kwargs):
    clock = clock or Clock()
    receipts = []

    def default_publish(value):
        receipts.append(value)
        R.atomic_json(tmp_path / "admission.json", value)

    identity = {"attempt_id": "20261201T1430Z-a02", "cpu_host": "deepthought2",
                "paper_b_clear": True, "server_host": "ucrtasl"}
    got = R.RouteWatcher(tmp_path / "admission.json", identity,
                         base_url="http://127.0.0.1:18095/v1",
                         expected_model="gemma4_31b",
                         monotonic_ns=clock.monotonic_ns, sleep=clock.sleep,
                         probe=probe, attest=attest,
                         publish=publish or default_publish, **kwargs)
    return got, receipts, clock


def ok(_base, _model):
    return "gemma4_31b"


def bad(_base, _model):
    raise R.RouteError("forwarded /v1/models unavailable: URLError")


def test_atomic_json_is_canonical_and_leaves_no_temporary(tmp_path):
    path = tmp_path / "state.json"
    R.atomic_json(path, {"b": 1, "a": [2]})
    assert json.loads(path.read_text()) == {"a": [2], "b": 1}
    assert path.read_text().startswith('{\n "a"')
    assert list(tmp_path.iterdir()) == [path]


def test_probe_models_requires_one_model():
    class Response:
        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps(self.body).encode()

    def opener(body):
        return lambda url, timeout: Response(body)

    ok_opener = opener({"data": [{"id": "gemma4_31b"}]})
    assert R.probe_models("http://x/v1", opener=ok_opener) == "gemma4_31b"
    with pytest.raises(R.ProtocolRouteError, match="pinned model absent"):
        R.probe_models("http://x/v1", opener=opener({"data": []}))
    with pytest.raises(R.ProtocolRouteError, match="one pinned model"):
        R.probe_models("http://x/v1", opener=opener(
            {"data": [{"id": "a"}, {"id": "b"}]}))


def test_ready_heartbeat_carries_monotonic_time_and_no_revocation_marker(tmp_path):
    got, receipts, _ = watcher(tmp_path, ok)
    assert got.run(iterations=1) == 0
    value = receipts[-1]
    assert value["route_state"] == "ready"
    assert value["route_generation"] == 0
    assert value["paper_b_clear"] is True
    assert isinstance(value["checked_monotonic_ns"], int)
    assert "revocation_kind" not in value
    assert "route_hold_started_monotonic_ns" not in value


def test_brief_loss_holds_then_recovers_on_the_same_generation(tmp_path):
    clock = Clock()
    calls = {"n": 0}

    def probe(_base, _model):
        calls["n"] += 1
        if calls["n"] == 1:
            raise R.RouteError("forwarded /v1/models unavailable: URLError")
        return "gemma4_31b"

    got, receipts, _ = watcher(tmp_path, probe, clock=clock)
    assert got.run(iterations=1) == 0
    states = [(r["route_state"], r["route_generation"]) for r in receipts]
    first_ready = next(i for i, state in enumerate(states) if state[0] == "ready")
    holds = receipts[:first_ready]
    assert states[0] == ("hold", 1)
    assert states[-1] == ("ready", 1)
    assert all(r["route_state"] == "hold" for r in holds)
    assert all(r["route_hold_started_monotonic_ns"] == 0 for r in holds)
    assert [r["checked_monotonic_ns"] for r in holds] == sorted(
        r["checked_monotonic_ns"] for r in holds)
    assert all("revocation_kind" not in r for r in holds)
    assert receipts[-1]["route_generation"] == 1
    assert clock.t == 10.0  # recovery at 10 s, then one more heartbeat


def test_exhausted_recovery_revokes_as_a_resource_stop(tmp_path):
    got, receipts, _ = watcher(tmp_path, bad)
    assert got.run(iterations=1) == 3
    value = receipts[-1]
    assert value["route_state"] == "revoked"
    assert value["paper_b_clear"] is False
    assert value["revocation_kind"] == "resource"
    assert "route_hold_started_monotonic_ns" not in value


def test_hold_never_restarts_its_deadline(tmp_path):
    got, receipts, _ = watcher(tmp_path, bad)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["revocation_kind"] == "resource"
    assert "20 s" in receipts[-1]["route_reason"]


def test_final_window_still_revokes_a_protocol_change(tmp_path):
    """The last slice of the 20 s window still attests and reports protocol."""
    clock = Clock()

    def attest():
        if clock.t >= 16:
            raise R.ProtocolRouteError("proposer start identity changed")

    got, receipts, _ = watcher(tmp_path, bad, attest=attest, clock=clock)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["route_state"] == "revoked"
    assert receipts[-1]["revocation_kind"] == "protocol"
    assert "identity" in receipts[-1]["route_reason"]


def test_final_window_still_revokes_paper_b_demand(tmp_path):
    """Paper B demand in the last slice is immediate, not a generic timeout."""
    clock = Clock()

    def attest():
        if clock.t >= 16:
            raise R.RouteError("Paper B needs the slot")

    got, receipts, _ = watcher(tmp_path, bad, attest=attest, clock=clock)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["revocation_kind"] == "resource"
    assert "Paper B" in receipts[-1]["route_reason"]


def test_restarting_supervisor_with_a_healthy_probe_holds(tmp_path):
    """A visible restarting supervisor is not an immediate resource stop."""
    clock = Clock()
    calls = {"n": 0}

    def attest():
        calls["n"] += 1
        if calls["n"] == 1:
            raise R.RouteError("route supervisor is restarting")

    got, receipts, _ = watcher(tmp_path, ok, attest=attest, clock=clock)
    assert got.run(iterations=1) == 0
    assert receipts[-1]["route_state"] == "ready"
    assert receipts[-1]["route_generation"] == 1


def test_hold_survives_a_restarting_supervisor(tmp_path):
    """A supervisor that is restarting its own hop must not be revoked at once."""
    clock = Clock()
    calls = {"probe": 0, "attest": 0}

    def probe(_base, _model):
        calls["probe"] += 1
        if calls["probe"] == 1:
            raise R.RouteError("forwarded /v1/models unavailable: URLError")
        return "gemma4_31b"

    def attest():
        calls["attest"] += 1
        if calls["attest"] == 1:
            raise R.RouteError("route supervisor is restarting")
        return None

    got, receipts, _ = watcher(tmp_path, probe, attest=attest, clock=clock)
    assert got.run(iterations=1) == 0
    assert receipts[-1]["route_state"] == "ready"
    assert receipts[-1]["route_generation"] == 1
    assert all(r.get("revocation_kind") is None for r in receipts)


def test_restarting_supervisor_state_is_not_a_revocation(tmp_path):
    state = tmp_path / "supervisor.json"
    got, _receipts, _ = watcher(tmp_path, ok)
    got.identity["supervisor_state_path"] = str(state)

    state.write_text(json.dumps({"state": "restarting", "identity_ok": False,
                                 "checked_unix": time.time()}))
    with pytest.raises(R.RouteError, match="restarting"):
        got._supervisor_state()

    state.write_text(json.dumps({"state": "revoked", "identity_ok": False,
                                 "checked_unix": time.time(),
                                 "reason": "route did not recover within 20 s",
                                 "revocation_kind": "resource"}))
    with pytest.raises(R.RouteError, match="not ready"):
        got._supervisor_state()


def test_paper_b_demand_revokes_immediately_as_resource(tmp_path):
    def attest():
        raise R.RouteError("Paper B needs the slot")

    got, receipts, _ = watcher(tmp_path, ok, attest=attest)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["route_state"] == "revoked"
    assert receipts[-1]["revocation_kind"] == "resource"
    assert "Paper B" in receipts[-1]["route_reason"]


def test_confirmed_identity_change_revokes_as_protocol(tmp_path):
    def attest():
        raise R.ProtocolRouteError("proposer start identity changed")

    got, receipts, _ = watcher(tmp_path, ok, attest=attest)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["revocation_kind"] == "protocol"


def test_confirmed_model_change_is_protocol_not_a_hold(tmp_path):
    def probe(_base, _model):
        raise R.ProtocolRouteError("pinned model changed: other != gemma4_31b")

    got, receipts, _ = watcher(tmp_path, probe)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["route_state"] == "revoked"
    assert receipts[-1]["revocation_kind"] == "protocol"
    assert len(receipts) == 1  # no hold was published before the protocol revoke


def test_malformed_models_body_is_a_route_error(tmp_path):
    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return b"[]"

    with pytest.raises(R.RouteError, match="malformed"):
        R.probe_models("http://x/v1", opener=lambda *a, **k: Response())


def test_ready_receipt_drops_stale_volatile_identity_fields(tmp_path):
    identity = {"attempt_id": "20261201T1430Z-a02", "cpu_host": "deepthought2",
                "revocation_kind": "resource", "route_state": "revoked",
                "route_hold_started_monotonic_ns": 1, "checked_utc": "old"}
    watcher_obj = R.RouteWatcher(tmp_path / "admission.json", identity,
                                 base_url="http://127.0.0.1:18095/v1")
    value = watcher_obj.receipt(state=R.READY, now_ns=5)
    assert value["route_state"] == "ready"
    assert "revocation_kind" not in value
    assert "route_hold_started_monotonic_ns" not in value
    assert value["checked_utc"] != "old"


def test_pid_start_ticks_is_proc_field_22(tmp_path):
    proc = tmp_path / "proc"
    path = proc / "1234"
    path.mkdir(parents=True)
    # comm, state, then 18 filler fields, then starttime (field 22).
    (path / "stat").write_text("1234 (watcher) S " + " ".join(["0"] * 18) + " 4321\n")
    assert R.pid_start_ticks(1234, proc) == 4321


def test_remote_proposer_without_supervisor_state_fails_closed(tmp_path):
    identity = {"attempt_id": "20261201T1430Z-a02", "cpu_host": "deepthought2",
                "server_host": "ucrtasl", "server_pid": 3885947,
                "server_process_started": 525041780}
    receipts = []
    watcher_obj = R.RouteWatcher(tmp_path / "admission.json", identity,
                                 base_url="http://127.0.0.1:18095/v1",
                                 probe=ok, publish=receipts.append)
    assert watcher_obj.run(iterations=1) == 3
    assert receipts[-1]["route_state"] == "revoked"
    assert receipts[-1]["revocation_kind"] == "resource"
    assert "supervisor state" in receipts[-1]["route_reason"]


def test_fresh_supervisor_state_attests_the_remote_identity(tmp_path):
    state = tmp_path / "supervisor.json"
    R.atomic_json(state, {"state": "ready", "identity_ok": True,
                          "checked_unix": time.time(),
                          "server_pid": 3885947, "server_process_started": 525041780,
                          "gpu_uuid": "GPU-fixture", "lease_held": True})
    identity = {"attempt_id": "20261201T1430Z-a02", "cpu_host": "deepthought2",
                "server_host": "ucrtasl", "server_pid": 3885947,
                "server_process_started": 525041780, "gpu_uuid": "GPU-fixture",
                "lease_path": "/lease", "supervisor_state_path": str(state)}
    got, receipts, _ = watcher(tmp_path, ok, attest=None)
    got.identity.update(identity)
    # Use the real _attest, but avoid the host's load/Paper B probes.
    got.attest = lambda: got._supervisor_state()
    assert got.run(iterations=1) == 0
    assert receipts[-1]["route_state"] == "ready"


def test_paper_b_process_scan_is_metadata_only(tmp_path):
    proc = tmp_path / "proc"
    for pid, cmdline in ((11, b"g5_tasl.py\0run\0"), (12, b"python3\0train.py\0"),
                         (13, b"audit_g5\0audit\0")):
        path = proc / str(pid)
        path.mkdir(parents=True)
        (path / "cmdline").write_bytes(cmdline)
    found = R.paper_b_procs(proc, self_pid=99)
    assert [item.split(":", 1)[0] for item in found] == ["11", "13"]


class FakeChild:
    def __init__(self, pid, alive=True):
        self.pid = pid
        self.alive = alive
        self.terminated = False

    def poll(self):
        return None if self.alive else 1

    def terminate(self):
        self.terminated = True
        self.alive = False

    def wait(self, timeout=None):
        return 1

    def kill(self):
        self.alive = False


class DeadPollChild(FakeChild):
    """A child whose ssh process has already exited (``poll`` returns 1)."""

    def poll(self):
        return 1


def test_supervisor_restarts_a_failed_hop_and_reverifies_both_legs(tmp_path):
    clock = Clock()
    spawned = []
    probes = {"local": 0, "remote": 0}
    current = {"local": None, "remote": None}
    restarted = {"local": 0}

    def spawn(cmd):
        hop = "local" if cmd[1] == "local" else "remote"
        if hop == "local" and restarted["local"] == 0:
            restarted["local"] += 1
            child = DeadPollChild(1000 + len(spawned), alive=True)
        else:
            child = FakeChild(1000 + len(spawned), alive=True)
        current[hop] = child
        spawned.append((hop, child))
        return child

    def local_probe():
        probes["local"] += 1
        if current["local"] is None or not current["local"].alive:
            raise R.RouteError("local leg down")

    def remote_probe():
        probes["remote"] += 1

    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=local_probe, remote_probe=remote_probe,
        state_path=tmp_path / "supervisor.json",
        restart_delay_s=1, check_interval_s=1, deadline_s=20, max_checks=2,
        monotonic=clock.monotonic, sleep=clock.sleep, spawn=spawn)

    assert supervisor.run() == 0
    # Initial local/remote plus one local restart; both legs verified again.
    assert [hop for hop, _ in spawned] == ["local", "remote", "local"]
    assert probes["local"] >= 2 and probes["remote"] >= 2
    state = json.loads((tmp_path / "supervisor.json").read_text())
    assert state["state"] == "ready"


def test_supervisor_restarts_only_the_stale_local_leg(tmp_path):
    """Both ssh children alive but the local forward is stale: restart local only."""
    clock = Clock()
    spawned = []
    restarts = {"local": 0, "remote": 0}

    def spawn(cmd):
        hop = cmd[1]
        restarts[hop] += 1
        spawned.append(hop)
        return FakeChild(2000 + len(spawned), alive=True)

    calls = {"n": 0}

    def local_probe():
        calls["n"] += 1
        if calls["n"] == 2:  # the forward goes stale after the initial check
            raise R.RouteError("local forward stale")

    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=local_probe, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json",
        restart_delay_s=1, check_interval_s=1, deadline_s=20, max_checks=2,
        monotonic=clock.monotonic, sleep=clock.sleep, spawn=spawn)

    assert supervisor.run() == 0
    assert spawned == ["local", "remote", "local"]
    state = json.loads((tmp_path / "supervisor.json").read_text())
    assert state["state"] == "ready"


def test_local_restart_does_not_tear_down_a_live_reverse_hop(tmp_path):
    """A reverse probe that outlasts the first verification slice is still retried."""
    clock = Clock()
    spawned = []
    state = {"local_calls": 0, "local_spawns": 0, "restarted": False,
             "remote_failures": 0}

    def spawn(cmd):
        hop = cmd[1]
        if hop == "local":
            state["local_spawns"] += 1
            if state["local_spawns"] == 2:
                state["restarted"] = True
        spawned.append(hop)
        return FakeChild(3000 + len(spawned), alive=True)

    def local_probe():
        state["local_calls"] += 1
        if state["local_calls"] == 2:  # the forward goes stale after the initial check
            raise R.RouteError("local forward stale")

    def remote_probe():
        # Five failures outlast the first post-restart verification slice, so
        # the next restart decision is reached while the reverse probe fails.
        if state["restarted"] and state["remote_failures"] < 5:
            state["remote_failures"] += 1
            raise R.RouteError("reverse probe has not recovered yet")

    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=local_probe, remote_probe=remote_probe,
        state_path=tmp_path / "supervisor.json",
        # Production defaults of paperC/scripts/e2_route_supervisor.py.
        restart_delay_s=1, check_interval_s=2, settle_s=2,
        deadline_s=20, max_checks=2,
        monotonic=clock.monotonic, sleep=clock.sleep, spawn=spawn)

    assert supervisor.run() == 0
    # Only the local hop is restarted; the live reverse hop is retried through
    # the grace, not torn down and made to rebind its remote listener.
    assert spawned == ["local", "remote", "local"]
    assert state["remote_failures"] == 5
    value = json.loads((tmp_path / "supervisor.json").read_text())
    assert value["state"] == "ready"


def test_restart_target_holds_a_live_reverse_hop_only_inside_the_grace(tmp_path):
    """The grace predicate: keep a live reverse child, restart a dead one."""
    clock = Clock()
    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=lambda: None, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json",
        monotonic=clock.monotonic, sleep=clock.sleep,
        spawn=lambda cmd: FakeChild(4000, alive=True))
    supervisor.children["remote"] = FakeChild(4001, alive=True)
    supervisor.local_restart_grace_until = 10.0
    assert supervisor.restart_target({"local": True, "remote": False}) == []
    clock.sleep(10.0)
    assert supervisor.restart_target({"local": True, "remote": False}) == ["remote"]
    supervisor.children["remote"] = DeadPollChild(4002)
    supervisor.local_restart_grace_until = 20.0
    assert supervisor.restart_target({"local": True, "remote": False}) == ["remote"]


def test_supervisor_restarts_only_the_stale_remote_leg(tmp_path):
    """A healthy local leg is never torn down to repair the reverse leg."""
    clock = Clock()
    spawned = []
    restarts = {"local": 0, "remote": 0}

    def spawn(cmd):
        hop = cmd[1]
        restarts[hop] += 1
        spawned.append(hop)
        return FakeChild(2500 + len(spawned), alive=True)

    calls = {"n": 0}

    def remote_probe():
        calls["n"] += 1
        if calls["n"] == 2:  # the reverse forward goes stale after the initial check
            raise R.RouteError("reverse forward stale")

    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=lambda: None, remote_probe=remote_probe,
        state_path=tmp_path / "supervisor.json",
        restart_delay_s=1, check_interval_s=1, deadline_s=20, max_checks=2,
        monotonic=clock.monotonic, sleep=clock.sleep, spawn=spawn)

    assert supervisor.run() == 0
    assert spawned == ["local", "remote", "remote"]
    state = json.loads((tmp_path / "supervisor.json").read_text())
    assert state["state"] == "ready"


def test_supervisor_revokes_after_the_bounded_window(tmp_path):
    clock = Clock()

    restarts = {"n": 0}

    def spawn(cmd):
        restarts["n"] += 1
        # Initial children verify through ``alive``; the local one then polls
        # dead and every replacement is dead too.
        if cmd[1] == "local" and restarts["n"] == 1:
            return DeadPollChild(3000 + restarts["n"], alive=True)
        return FakeChild(3000 + restarts["n"], alive=False)

    def local_probe():
        if not current["local"].alive:
            raise R.RouteError("local leg down")

    current = {"local": None, "remote": None}

    def tracked_spawn(cmd):
        child = spawn(cmd)
        current["local" if cmd[1] == "local" else "remote"] = child
        return child

    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=local_probe, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json",
        restart_delay_s=5, check_interval_s=5, deadline_s=20, max_checks=10,
        monotonic=clock.monotonic, sleep=clock.sleep, spawn=tracked_spawn)

    # The first loop sees the initial local child exit; the replacement is dead.
    assert supervisor.run() == 3
    state = json.loads((tmp_path / "supervisor.json").read_text())
    assert state["state"] == "revoked"
    assert "20 s" in state["reason"]


def test_supervisor_deadline_blocks_a_late_healthy_sample(tmp_path):
    """A healthy sample at the 20 s boundary does not re-open the route."""
    clock = Clock()
    spawned = []

    def spawn(cmd):
        spawned.append(cmd[1])
        return FakeChild(3500 + len(spawned), alive=True)

    def local_probe():
        if 2.0 <= clock.t < 21.0:
            raise R.RouteError("local leg down")

    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=local_probe, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json",
        restart_delay_s=2, check_interval_s=2, deadline_s=20, max_checks=6,
        monotonic=clock.monotonic, sleep=clock.sleep, spawn=spawn)

    assert supervisor.run() == 3
    state = json.loads((tmp_path / "supervisor.json").read_text())
    assert state["state"] == "revoked"
    assert "20 s" in state["reason"]


def test_ssh_forward_commands_bind_loopback_only():
    commands = R.ssh_forward_commands(
        local_port=18095, ada_host="ucrtasl", ada_user="zli538", ada_port=18095,
        deepthought_host="deepthought2.etp.kit.edu", deepthought_user="dwong",
        remote_port=18095)
    assert "127.0.0.1:18095:127.0.0.1:18095" in commands["local"]
    assert "127.0.0.1:18095:127.0.0.1:18095" in commands["remote"]
    assert "-L" in commands["local"] and "-R" in commands["remote"]


def test_supervisor_settles_and_retries_before_revoking(tmp_path):
    clock = Clock()
    attempts = {"n": 0}

    def local_probe():
        attempts["n"] += 1
        if attempts["n"] < 2:
            raise R.RouteError("listener not up yet")

    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=local_probe, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json",
        restart_delay_s=0, check_interval_s=1, deadline_s=20,
        settle_s=1, verify_attempts=3, max_checks=1,
        monotonic=clock.monotonic, sleep=clock.sleep,
        spawn=lambda _cmd: FakeChild(4000, alive=True))

    assert supervisor.run() == 0
    state = json.loads((tmp_path / "supervisor.json").read_text())
    assert state["state"] == "ready"
    assert attempts["n"] >= 2


def test_supervisor_identity_change_revokes_protocol(tmp_path):
    clock = Clock()
    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=lambda: None, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json",
        max_checks=1, monotonic=clock.monotonic, sleep=clock.sleep,
        spawn=lambda _cmd: FakeChild(5000, alive=True),
        identity_probe=lambda: {"server_pid": 9, "server_process_started": 2},
        expected_identity={"server_pid": 9, "server_process_started": 1})

    assert supervisor.run() == 3
    state = json.loads((tmp_path / "supervisor.json").read_text())
    assert state["state"] == "revoked"
    assert state["revocation_kind"] == "protocol"


def test_brief_loss_keeps_heartbeating_after_recovery(tmp_path):
    clock = Clock()
    calls = {"n": 0}

    def probe(_base, _model):
        calls["n"] += 1
        if calls["n"] == 1:
            raise R.RouteError("forwarded /v1/models unavailable: URLError")
        return "gemma4_31b"

    got, receipts, _ = watcher(tmp_path, probe, clock=clock)
    assert got.run(iterations=3) == 0
    ready = [r for r in receipts if r["route_state"] == "ready"]
    assert len(ready) >= 3
    assert all(r["route_generation"] == 1 for r in ready)
    assert receipts[0]["route_state"] == "hold"


def test_paper_b_demand_during_a_failing_hold_revokes_immediately(tmp_path):
    def attest():
        raise R.RouteError("Paper B needs the slot")

    got, receipts, _ = watcher(tmp_path, bad, attest=attest)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["route_state"] == "revoked"
    assert receipts[-1]["revocation_kind"] == "resource"
    assert "Paper B" in receipts[-1]["route_reason"]
    assert sum(1 for r in receipts if r["route_state"] == "hold") == 1


def test_lease_loss_during_a_failing_hold_revokes_immediately(tmp_path):
    def attest():
        raise R.RouteError("proposer GPU lease is not held")

    got, receipts, _ = watcher(tmp_path, bad, attest=attest)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["revocation_kind"] == "resource"
    assert "lease" in receipts[-1]["route_reason"]


def test_dead_proposer_during_a_failing_hold_revokes_immediately(tmp_path):
    def attest():
        raise R.RouteError("bound proposer is not running")

    got, receipts, _ = watcher(tmp_path, bad, attest=attest)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["revocation_kind"] == "resource"
    assert "not running" in receipts[-1]["route_reason"]
    assert sum(1 for r in receipts if r["route_state"] == "hold") == 1


def test_identity_change_during_a_failing_hold_revokes_protocol(tmp_path):
    def attest():
        raise R.ProtocolRouteError("proposer start identity changed")

    got, receipts, _ = watcher(tmp_path, bad, attest=attest)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["revocation_kind"] == "protocol"


def test_real_attest_accepts_string_start_ticks_from_the_admission(tmp_path):
    import time
    proc = tmp_path / "proc"
    proc.mkdir()
    state = tmp_path / "supervisor.json"
    R.atomic_json(state, {"state": "ready", "identity_ok": True,
                          "checked_unix": time.time(),
                          "server_pid": 3885947, "server_process_started": 525041780,
                          "gpu_uuid": "GPU-fixture", "lease_held": True})
    identity = {"attempt_id": "20261201T1430Z-a02", "cpu_host": "deepthought2",
                "server_host": "ucrtasl", "server_pid": 3885947,
                "server_process_started": "525041780", "gpu_uuid": "GPU-fixture",
                "lease_path": "/lease", "supervisor_state_path": str(state)}
    receipts = []
    got = R.RouteWatcher(tmp_path / "admission.json", identity,
                         base_url="http://127.0.0.1:18095/v1", probe=ok,
                         publish=receipts.append, proc_root=proc)
    assert got.run(iterations=1) == 0
    assert receipts[-1]["route_state"] == "ready"


def test_supervisor_accepts_the_canonical_admission_identity_shape(tmp_path):
    clock = Clock()
    expected = {"attempt_id": "20261201T1430Z-a02", "affinity": list(range(63)),
                "cpu_host": "deepthought2", "server_pid": 3885947,
                "server_process_started": "525041780", "gpu_uuid": "GPU-fixture",
                "lease_path": "/lease"}
    current = {"server_pid": 3885947, "server_process_started": 525041780,
               "gpu_uuid": "GPU-fixture", "lease_held": True,
               "gguf_identity": {"size": 1}, "server_identity": {"size": 2}}
    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=lambda: None, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json", max_checks=1,
        monotonic=clock.monotonic, sleep=clock.sleep,
        spawn=lambda _cmd: FakeChild(6000, alive=True),
        identity_probe=lambda: current, expected_identity=expected)
    assert supervisor.run() == 0
    state = json.loads((tmp_path / "supervisor.json").read_text())
    assert state["state"] == "ready"
    assert state["server_process_started"] == 525041780
    assert state["gguf_identity"] == {"size": 1}


def test_supervisor_transient_identity_probe_failure_is_resource(tmp_path):
    clock = Clock()

    def probe():
        raise TimeoutError("ssh to Ada timed out")

    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=lambda: None, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json", max_checks=1,
        monotonic=clock.monotonic, sleep=clock.sleep,
        spawn=lambda _cmd: FakeChild(7000, alive=True),
        identity_probe=probe,
        expected_identity={"server_pid": 1})
    assert supervisor.run() == 3
    state = json.loads((tmp_path / "supervisor.json").read_text())
    assert state["state"] == "revoked"
    assert state["revocation_kind"] == "resource"


def test_supervisor_initial_startup_can_use_the_full_deadline(tmp_path):
    clock = Clock()
    attempts = {"n": 0}

    def local_probe():
        attempts["n"] += 1
        if clock.t < 4:
            raise R.RouteError("listener not up yet")

    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=local_probe, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json",
        deadline_s=20, settle_s=1, verify_attempts=2, max_checks=1,
        monotonic=clock.monotonic, sleep=clock.sleep,
        spawn=lambda _cmd: FakeChild(8000, alive=True))
    assert supervisor.run() == 0
    assert clock.t >= 4


def test_malformed_supervisor_state_is_a_resource_failure(tmp_path):
    state = tmp_path / "supervisor.json"
    R.atomic_json(state, {"state": "ready", "identity_ok": True,
                          "checked_unix": None})
    identity = {"attempt_id": "20261201T1430Z-a02", "server_host": "ucrtasl",
                "server_pid": 1, "server_process_started": 2,
                "supervisor_state_path": str(state)}
    receipts = []
    got = R.RouteWatcher(tmp_path / "admission.json", identity,
                         base_url="http://127.0.0.1:18095/v1", probe=ok,
                         publish=receipts.append, proc_root=tmp_path / "proc")
    assert got.run(iterations=1) == 3
    assert receipts[-1]["route_state"] == "revoked"
    assert receipts[-1]["revocation_kind"] == "resource"


def test_resolve_supervisor_identity_accepts_the_canonical_admission():
    admission = {"attempt_id": "20261201T1430Z-a02", "affinity": list(range(63)),
                 "cpu_host": "deepthought2", "server_host": "ucrtasl",
                 "server_pid": 3885947, "server_process_started": "525041780",
                 "gpu_uuid": "GPU-fixture", "lease_path": "/data1/zli538/r1_locks/gpu2.lock",
                 "supervisor_state_path": "/ceph/dwong/e2/supervisor.json"}
    resolved, state = R.resolve_supervisor_identity(admission)
    assert resolved["server_pid"] == 3885947
    assert resolved["server_process_started"] == 525041780
    assert resolved["lease_path"] == "/data1/zli538/r1_locks/gpu2.lock"
    assert state == "/ceph/dwong/e2/supervisor.json"
    assert resolved["attempt_id"] == admission["attempt_id"]


def test_resolve_supervisor_identity_rejects_missing_or_conflicting_bindings():
    with pytest.raises(ValueError, match="server_pid"):
        R.resolve_supervisor_identity({"server_process_started": 1})
    with pytest.raises(ValueError, match="start-tick"):
        R.resolve_supervisor_identity({"server_pid": 1, "server_process_started": "x"})
    with pytest.raises(ValueError, match="differs"):
        R.resolve_supervisor_identity(
            {"server_pid": 1, "server_process_started": 2,
             "supervisor_state_path": "/a"}, remote_state="/b")


def test_watcher_receipt_start_ticks_match_the_runner_parse(tmp_path):
    # The runner (paperC/src/paperc/e2_pilot_run.py) parses proc(5) as
    # ``state, *fields = stat.rsplit(")", 1)[1].split(); int(fields[18])``.
    proc = tmp_path / "proc"
    path = proc / "4321"
    path.mkdir(parents=True)
    (path / "stat").write_text("4321 (watcher) S " + " ".join(["0"] * 18) + " 987654\n")
    receipt = {"watcher_pid": 4321, "watcher_start_ticks": R.pid_start_ticks(4321, proc)}
    raw = (proc / str(receipt["watcher_pid"]) / "stat").read_text()
    _state, *fields = raw.rsplit(")", 1)[1].split()
    assert receipt["watcher_start_ticks"] == int(fields[18])


def test_supervisor_dead_or_zombie_proposer_is_a_resource_stop(tmp_path):
    clock = Clock()
    for state in ("X", "Z", "T"):
        current = {"server_pid": 3885947, "server_process_started": None,
                   "server_state": state, "gpu_uuid": "GPU-fixture",
                   "lease_held": True}
        supervisor = R.HopSupervisor(
            local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
            local_probe=lambda: None, remote_probe=lambda: None,
            state_path=tmp_path / f"supervisor-{state}.json", max_checks=1,
            monotonic=clock.monotonic, sleep=clock.sleep,
            spawn=lambda _cmd: FakeChild(9000, alive=True),
            identity_probe=lambda current=current: current,
            expected_identity={"server_pid": 3885947,
                               "server_process_started": 525041780,
                               "lease_path": "/lease"})
        assert supervisor.run() == 3
        value = json.loads((tmp_path / f"supervisor-{state}.json").read_text())
        assert value["state"] == "revoked"
        assert value["revocation_kind"] == "resource"
        assert "not running" in value["reason"]


def test_supervisor_lease_loss_is_a_resource_stop(tmp_path):
    clock = Clock()
    current = {"server_pid": 3885947, "server_process_started": 525041780,
               "server_state": "S", "gpu_uuid": "GPU-fixture", "lease_held": False}
    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=lambda: None, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json", max_checks=1,
        monotonic=clock.monotonic, sleep=clock.sleep,
        spawn=lambda _cmd: FakeChild(9100, alive=True),
        identity_probe=lambda: current,
        expected_identity={"server_pid": 3885947,
                           "server_process_started": 525041780,
                           "lease_path": "/lease"})
    assert supervisor.run() == 3
    value = json.loads((tmp_path / "supervisor.json").read_text())
    assert value["revocation_kind"] == "resource"
    assert "lease" in value["reason"]


def test_resolver_rejects_a_malformed_pid_type():
    with pytest.raises(ValueError, match="not an integer"):
        R.resolve_supervisor_identity(
            {"server_pid": {"bad": 1}, "server_process_started": 2})


def test_supervisor_nan_checked_unix_is_a_resource_failure(tmp_path):
    import time
    state = tmp_path / "supervisor.json"
    R.atomic_json(state, {"state": "ready", "identity_ok": True,
                          "checked_unix": float("nan"),
                          "server_pid": 1, "server_process_started": 2})
    identity = {"attempt_id": "20261201T1430Z-a02", "server_host": "ucrtasl",
                "server_pid": 1, "server_process_started": 2,
                "supervisor_state_path": str(state)}
    receipts = []
    got = R.RouteWatcher(tmp_path / "admission.json", identity,
                         base_url="http://127.0.0.1:18095/v1", probe=ok,
                         publish=receipts.append, proc_root=tmp_path / "proc")
    assert got.run(iterations=1) == 3
    assert receipts[-1]["revocation_kind"] == "resource"


def test_publish_failure_preserves_a_protocol_revocation(tmp_path):
    clock = Clock()

    def refuse(_value):
        raise TimeoutError("ssh to deepthought2 timed out")

    supervisor = R.HopSupervisor(
        local_cmd=["ssh", "local"], remote_cmd=["ssh", "remote"],
        local_probe=lambda: None, remote_probe=lambda: None,
        state_path=tmp_path / "supervisor.json", max_checks=1,
        monotonic=clock.monotonic, sleep=clock.sleep,
        spawn=lambda _cmd: FakeChild(9200, alive=True),
        remote_publish=refuse)
    supervisor.publish(R.REVOKED, "identity changed", kind=R.PROTOCOL)
    assert supervisor.publish_failed is True
    value = json.loads((tmp_path / "supervisor.json").read_text())
    assert value["state"] == "revoked"
    assert value["revocation_kind"] == "protocol"


def _load_supervisor_module():
    import importlib.util
    path = Path(__file__).resolve().parents[1] / "scripts" / "e2_route_supervisor.py"
    spec = importlib.util.spec_from_file_location("e2_route_supervisor_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ada_identity_probe_sends_script_on_stdin_and_valid_json(tmp_path, monkeypatch):
    import subprocess
    import sys

    module = _load_supervisor_module()
    real_run = subprocess.run
    gguf = tmp_path / "gg uf's.gguf"
    server = tmp_path / "ser ver's.bin"
    lease = tmp_path / "missing lease.lock"
    gguf.write_bytes(b"gguf")
    server.write_bytes(b"server")
    captured = {}

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured["input"] = kwargs.get("input")
        return subprocess.CompletedProcess(command, 0,
                                           stdout='{"server_pid": 7}', stderr="")

    monkeypatch.setattr(module.subprocess, "run", fake_run)
    assert module.ada_identity_probe("user", "host", 7, str(lease),
                                     str(gguf), str(server)) == {"server_pid": 7}
    command = captured["command"]
    assert command[command.index("python3") + 1] == "-"
    import shlex
    assert shlex.quote(str(gguf)) in command
    assert shlex.quote(str(server)) in command
    script = captured["input"]
    assert str(gguf) not in script
    assert str(server) not in script
    compile(script, "<ada-identity-probe>", "exec")

    import shutil
    shell = shutil.which("bash")
    if shell is None:
        pytest.skip("bash is needed to simulate the remote shell")
    remote = " ".join(command[command.index("python3"):])
    result = real_run([shell, "-c", remote], input=script, text=True,
                      capture_output=True, check=True, env={"PATH": "/usr/bin:/bin"})
    value = json.loads(result.stdout)
    assert value["server_pid"] == 7
    assert value["server_state"] == "X"
    assert value["server_process_started"] is None
    assert value["gguf_identity"]["size"] == gguf.stat().st_size
    assert value["server_identity"]["size"] == server.stat().st_size


def test_remote_probe_script_compiles_and_passes_inputs_as_argv(monkeypatch):
    import subprocess

    module = _load_supervisor_module()
    real_run = subprocess.run
    captured = {}

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured["input"] = kwargs.get("input")
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

    monkeypatch.setattr(module.subprocess, "run", fake_run)
    module.remote_probe("host", "user", 18095, "gemma4_31b")
    command = captured["command"]
    assert command[-2:] == ["18095", "gemma4_31b"]
    assert "18095" not in captured["input"]
    assert "gemma4_31b" not in captured["input"]
    compile(captured["input"], "<remote-probe>", "exec")
    assert real_run is not fake_run
