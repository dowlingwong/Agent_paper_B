"""Route-supervisor state machine tests; no network, model or worker execution."""

import json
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
    with pytest.raises(R.RouteError, match="one pinned model"):
        R.probe_models("http://x/v1", opener=opener({"data": []}))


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
    assert states[0] == ("hold", 1)
    assert states[-1] == ("ready", 1)
    holds = receipts[:-1]
    assert all(r["route_state"] == "hold" for r in holds)
    assert all(r["route_hold_started_monotonic_ns"] == 0 for r in holds)
    assert [r["checked_monotonic_ns"] for r in holds] == sorted(
        r["checked_monotonic_ns"] for r in holds)
    assert all("revocation_kind" not in r for r in holds)
    assert receipts[-1]["route_generation"] == 1
    assert clock.t == 10.0


def test_exhausted_recovery_revokes_as_a_resource_stop(tmp_path):
    got, receipts, _ = watcher(tmp_path, bad)
    assert got.run(iterations=1) == 3
    value = receipts[-1]
    assert value["route_state"] == "revoked"
    assert value["paper_b_clear"] is False
    assert value["revocation_kind"] == "resource"
    assert "route_hold_started_monotonic_ns" not in value


def test_hold_never_restarts_its_deadline(tmp_path):
    got, receipts, _ = watcher(tmp_path, bad, recovery_polls=5)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["revocation_kind"] == "resource"
    assert "20 s" in receipts[-1]["route_reason"]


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
        raise R.RouteError("proposer start identity changed")

    got, receipts, _ = watcher(tmp_path, ok, attest=attest)
    assert got.run(iterations=1) == 3
    assert receipts[-1]["revocation_kind"] == "protocol"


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


def test_ssh_forward_commands_bind_loopback_only():
    commands = R.ssh_forward_commands(
        local_port=18095, ada_host="ucrtasl", ada_user="zli538", ada_port=18095,
        deepthought_host="deepthought2.etp.kit.edu", deepthought_user="dwong",
        remote_port=18095)
    assert "127.0.0.1:18095:127.0.0.1:18095" in commands["local"]
    assert "127.0.0.1:18095:127.0.0.1:18095" in commands["remote"]
    assert "-L" in commands["local"] and "-R" in commands["remote"]
