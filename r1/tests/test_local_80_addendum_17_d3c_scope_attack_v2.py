"""Local/20261219-80 addendum 17: versioned copy of the addendum 15 scope attack.

Reviewed tip: compute-20261219-76-d3c-budget @ 051257076d789a2fbc8460fff8c2434825a6d839.
Mac CPU only: no live teardown test, lease, GPU acquisition, campaign, model call,
or protected/data read.  The sibling-layout test's intent is unchanged: no worker
or audit may run outside the run's own job scope, and sibling input is refused.
"""
from __future__ import annotations

import json
import os
import re
import signal
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import d3c_budget as B
from r1.c3 import d3c_production as PX
from r1.c3 import d3c_scope as S
from r1.c3 import d3c_smoke as SM

REPO = Path(__file__).resolve().parents[2]
UNIT = "pbc-d3c-" + "a" * 32 + ".scope"
GPU = "GPU-12345678-1234-1234-1234-123456789abc"
CGROUP = "/user.slice/user-1000.slice/user@1000.service/app.slice/" + UNIT


def _scope_props(unit=UNIT, invocation="b" * 32):
    return {
        "Id": unit,
        "ActiveState": "active",
        "Transient": "yes",
        "KillMode": "control-group",
        "SendSIGKILL": "yes",
        "TimeoutStopUSec": "3s",
        "RuntimeMaxUSec": "2h 19min 40s",
        "InvocationID": invocation,
        "ControlGroup": "/user.slice/user-1000.slice/user@1000.service/app.slice/" + unit,
        "ActiveEnterTimestampMonotonic": "1000000",
    }


def _query(props, linger="yes", calls=None):
    def query(binary, *args):
        if calls is not None:
            calls.append((binary, *args))
        if binary.endswith("loginctl"):
            return linger
        return "\n".join(f"{key}={value}" for key, value in props.items())
    return query


def _prepare_run_dir(tmp_path, monkeypatch):
    root = tmp_path / "d3c-root"
    root.mkdir(mode=0o700)
    run_dir = root / "run"
    run_dir.mkdir(mode=0o700)
    monkeypatch.setattr(S, "ROOT", root)
    monkeypatch.setenv("PBC_D3C_RUN_DIR", str(run_dir))
    monkeypatch.setenv("PBC_RUN_KEY", "run-key")
    monkeypatch.setenv("PBC_ATTEMPT_ID", "attempt-1")
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", GPU)
    identity = {"pid": os.getpid(), "start_ticks": 1234, "cgroup": CGROUP, "boot_id": "boot-1"}
    monkeypatch.setattr(S, "proc_identity", lambda pid: dict(identity))
    return run_dir, identity


def _write_record(run_dir, scope, identity):
    S.persist(run_dir / (UNIT + ".json"), {
        "task": "compute/20261219-76",
        "key": "run-key",
        "attempt": "attempt-1",
        "scope": scope,
        "leader": identity,
        "gpu": GPU,
        "expiry_us": scope["activation_us"] + S.RUNTIME * 1_000_000,
    })


def test_scope_argv_is_one_whole_tree_scope_and_no_tag_reaper():
    cmd = B.host_hard_limit_argv(["python", "gpu_job.py"])
    assert cmd[:4] == ["/usr/bin/systemd-run", "--user", "--scope", "-p"]
    assert "RuntimeMaxSec=8380s" in cmd
    assert "TimeoutStopSec=3s" in cmd
    assert "KillMode=control-group" in cmd
    assert "SendSIGKILL=yes" in cmd
    assert "Delegate=yes" in cmd
    unit_args = [arg for arg in cmd if arg.startswith("--unit=")]
    assert len(unit_args) == 1
    unit = unit_args[0].split("=", 1)[1]
    assert S.UNIT.fullmatch(unit)
    assert cmd[-4:] == [str(Path(S.__file__).resolve()), unit, "python", "gpu_job.py"]
    assert S.RUNTIME + S.GRACE < B.HOST_HARD_LIMIT_S
    for forbidden in ("--sweep-tag", "--parent-pid", "PBC_HOST_HARD_LIMIT_TAG", "host_hard_limit_reaper"):
        assert forbidden not in " ".join(cmd)
    for implementation in ("reaper", "timeout", "systemd-run,reaper"):
        with pytest.raises(ValueError):
            B.host_hard_limit_argv(["python", "gpu_job.py"], implementation=implementation)
    assert B.default_host_hard_limit_implementation() == "systemd-run"


def test_stop_scope_stops_only_on_full_identity_match(tmp_path, monkeypatch):
    run_dir, identity = _prepare_run_dir(tmp_path, monkeypatch)
    scope = {"unit": UNIT, "invocation": "b" * 32, "cgroup": CGROUP,
             "activation_us": 1_000_000}
    _write_record(run_dir, scope, identity)

    calls = []
    monkeypatch.setattr(S, "_query", _query(_scope_props(), calls=calls))
    S.stop_scope(UNIT)
    assert any(call[:4] == ("/usr/bin/systemctl", "--user", "stop", "--no-block")
               and call[-1] == UNIT for call in calls)

    # A recreated unit name with a new invocation id is never followed.
    calls.clear()
    recreated = _query(_scope_props(invocation="c" * 32), calls=calls)
    monkeypatch.setattr(S, "_query", recreated)
    with pytest.raises(RuntimeError, match="scope identity mismatch"):
        S.stop_scope(UNIT)
    assert not any("stop" in call for call in calls)

    restore = _query(_scope_props(), calls=calls)
    for key, value in (("PBC_RUN_KEY", "another-key"),
                       ("PBC_ATTEMPT_ID", "another-attempt"),
                       ("CUDA_VISIBLE_DEVICES", "GPU-aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")):
        monkeypatch.setattr(S, "_query", restore)
        monkeypatch.setenv(key, value)
        with pytest.raises(RuntimeError, match="scope identity mismatch"):
            S.stop_scope(UNIT)
    monkeypatch.setenv("PBC_RUN_KEY", "run-key")
    monkeypatch.setenv("PBC_ATTEMPT_ID", "attempt-1")
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", GPU)
    # A different boot id or leader identity is refused too.
    other_boot = dict(identity, boot_id="boot-2")
    monkeypatch.setattr(S, "proc_identity", lambda pid: other_boot)
    monkeypatch.setattr(S, "_query", restore)
    with pytest.raises(RuntimeError, match="scope identity mismatch"):
        S.stop_scope(UNIT)
    assert not any("stop" in call for call in calls)


def test_gate_refuses_unverified_scope_gpu_or_duplicate_record(tmp_path, monkeypatch):
    run_dir, identity = _prepare_run_dir(tmp_path, monkeypatch)
    monkeypatch.setattr(S, "_query", _query(_scope_props()))
    executed = []
    monkeypatch.setattr(S.os, "execvp", lambda *args: executed.append(args) or (_ for _ in ()).throw(RuntimeError("exec-called")))

    with pytest.raises(RuntimeError, match="exec-called"):
        S.gate(UNIT, ["python", "driver.py"])
    assert executed and executed[0][0] == "python"
    record = json.loads((run_dir / (UNIT + ".json")).read_text(encoding="utf-8"))
    assert record["leader"] == identity and record["scope"]["invocation"] == "b" * 32
    assert record["gpu"] == GPU
    assert record["expiry_us"] == 1_000_000 + S.RUNTIME * 1_000_000

    # A duplicate record cannot be silently overwritten in the same run.
    with pytest.raises(FileExistsError):
        S.gate(UNIT, ["python", "driver.py"])

    fresh_dir = run_dir.parent / "run2"
    fresh_dir.mkdir(mode=0o700)
    monkeypatch.setenv("PBC_D3C_RUN_DIR", str(fresh_dir))
    for bad in (None, "", "GPU-1234", "GPU-12345678-1234-1234-1234-123456789abc,GPU-aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"):
        if bad is None:
            monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
        else:
            monkeypatch.setenv("CUDA_VISIBLE_DEVICES", bad)
        with pytest.raises((RuntimeError, KeyError)):
            S.gate(UNIT, ["python", "driver.py"])
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", GPU)
    bad_cgroup = dict(identity, cgroup="/user.slice/other/" + UNIT)
    monkeypatch.setattr(S, "proc_identity", lambda pid: bad_cgroup)
    with pytest.raises(RuntimeError):
        S.gate(UNIT, ["python", "driver.py"])


def test_owned_child_signals_direct_child_only_via_pidfd(tmp_path, monkeypatch):
    run_dir, identity = _prepare_run_dir(tmp_path, monkeypatch)

    class FakeProcess:
        pid = 424242

        def poll(self):
            return None

    sent = []
    monkeypatch.setattr(S.os, "pidfd_open",
                        lambda pid: os.open(os.devnull, os.O_RDONLY), raising=False)
    monkeypatch.setattr(S.signal, "pidfd_send_signal",
                        lambda fd, sig: sent.append((fd, sig)), raising=False)
    child_identity = {"pid": 424242, "start_ticks": 999, "cgroup": "/user.slice/other",
                      "boot_id": "boot-1"}
    monkeypatch.setattr(S, "proc_identity", lambda pid: dict(child_identity))
    child = S.OwnedChild(FakeProcess(), UNIT, "sender")
    assert (run_dir / (UNIT + ".sender-424242.json")).is_file()

    child.send(signal.SIGTERM)
    assert len(sent) == 1 and sent[0][1] == signal.SIGTERM

    # A changed start time (PID reuse) or tampered durable record refuses to signal.
    sent.clear()
    monkeypatch.setattr(S, "proc_identity",
                        lambda pid: dict(child_identity, start_ticks=1000))
    with pytest.raises(RuntimeError, match="child identity mismatch"):
        child.send(signal.SIGTERM)
    assert sent == []
    monkeypatch.setattr(S, "proc_identity", lambda pid: dict(child_identity))
    path = run_dir / (UNIT + ".sender-424242.json")
    path.write_text(json.dumps(dict(child.identity, role="sender", marker="changed")), encoding="utf-8")
    with pytest.raises(RuntimeError, match="child identity mismatch"):
        child.send(signal.SIGTERM)
    assert sent == []


def test_sidecar_stays_inside_driver_scope_and_refuses_env_override(tmp_path, monkeypatch):
    run_dir, identity = _prepare_run_dir(tmp_path, monkeypatch)
    monkeypatch.setenv("PBC_D3C_SCOPE", UNIT)
    monkeypatch.setattr(SM, "_assert_port_free", lambda url: None)
    active = {"unit": UNIT, "invocation": "b" * 32, "cgroup": CGROUP,
              "activation_us": 1_000_000}
    monkeypatch.setattr(S, "verified", lambda unit: dict(active))
    monkeypatch.setattr(S, "proc_identity", lambda pid: dict(identity))

    calls = []

    class FakeProcess:
        pid = 515151

        def poll(self):
            return None

    def fake_popen(argv, **kwargs):
        calls.append((argv, kwargs))
        return FakeProcess()

    monkeypatch.setattr(SM.subprocess, "Popen", fake_popen)
    runtime = {"sidecar_command": ["python", "-m", "sidecar"],
               "sidecar_url": "http://127.0.0.1:9",
               "host_hard_limit": {"implementation": "systemd-run",
                                   "seconds_per_host": B.HOST_HARD_LIMIT_S},
               "sidecar_env": {}}
    SM.ProcessSidecar(runtime, SimpleNamespace(digest="a" * 64)).start()
    assert len(calls) == 1
    argv, kwargs = calls[0]
    assert argv == ["python", "-m", "sidecar"]
    assert kwargs["env"]["PBC_D3C_SCOPE"] == UNIT
    assert not any("systemd-run" in arg for arg in argv)

    calls.clear()
    for override in ({"CUDA_VISIBLE_DEVICES": "GPU-aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"},
                     {"PBC_D3C_RUN_DIR": str(tmp_path)}):
        bad = dict(runtime, sidecar_env=override)
        with pytest.raises(SM.SmokeStop, match="verified driver scope"):
            SM.ProcessSidecar(bad, SimpleNamespace(digest="a" * 64)).start()
    assert calls == []

    # The driver process must itself be in the verified scope cgroup.
    monkeypatch.setattr(S, "proc_identity", lambda pid: dict(identity, cgroup="/user.slice/other"))
    with pytest.raises(SM.SmokeStop, match="verified driver scope"):
        SM.ProcessSidecar(runtime, SimpleNamespace(digest="a" * 64)).start()


def test_workers_and_audits_live_inside_job_scope_and_sibling_input_refused(monkeypatch):
    monkeypatch.delenv("PBC_D3C_SCOPE", raising=False)
    parent = Path("/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice")
    job = parent / UNIT
    runtime = {"driver_cgroup_scope": str(job / "driver"),
               "worker_cgroup_parent": str(job / "workers")}
    spec = SimpleNamespace(worker={"gpu_uuid": GPU})
    info = PX.validate_cgroup_scopes(runtime, spec, live=False)
    assert info["driver_scope"] != info["worker_scope"]
    assert Path(info["driver_scope"]).is_relative_to(job)
    assert Path(info["worker_scope"]).is_relative_to(job)
    assert Path(info["parent"]) == job and S.UNIT.fullmatch(job.name)

    captured = {}

    class Limits:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    build_runtime = dict(
        runtime, worker_cpu_list=[0], worker_memory_limit="10G",
        nodes={"n0": {"measured_run_seconds": 1.0}})
    PX.build_resource_limits(spec, "n0", build_runtime,
                             SimpleNamespace(ResourceLimits=Limits))
    assert captured["cgroup_parent"] == str(job / "workers")
    assert Path(captured["cgroup_parent"]).is_relative_to(job)

    # Sibling/older layout and any worker parent outside the job scope are refused.
    bad_layouts = (
        {"driver_cgroup_scope": str(parent / "d3c-driver"),
         "worker_cgroup_parent": str(parent / "d3c-worker")},
        {"driver_cgroup_scope": str(job / "driver"),
         "worker_cgroup_parent": str(parent / "d3c-worker")},
        {"driver_cgroup_scope": str(job / "driver"),
         "worker_cgroup_parent": str(parent / "d3c-worker.scope" / "workers")},
        {"driver_cgroup_scope": str(job / "driver"),
         "worker_cgroup_parent": str(job / "other")},
        {"driver_cgroup_scope": str(job / "nested.scope"),
         "worker_cgroup_parent": str(job / "workers")},
    )
    for bad in bad_layouts:
        with pytest.raises(PX.ProductionStop):
            PX.validate_cgroup_scopes(bad, spec, live=False)
        bad_build = dict(build_runtime, **bad)
        with pytest.raises(PX.ProductionStop):
            PX.build_resource_limits(spec, "n0", bad_build,
                                     SimpleNamespace(ResourceLimits=Limits))


def test_scope_identity_env_has_a_production_producer_and_validation():
    sources = [
        REPO / "tools" / "d3c_production_wrapper.py",
        REPO / "r1" / "c3" / "d3c_production.py",
        REPO / "r1" / "c3" / "d3c_smoke.py",
        REPO / "r1" / "c3" / "d3c_budget.py",
    ]
    text = "\n".join(path.read_text(encoding="utf-8") for path in sources)
    for name in ("PBC_D3C_RUN_DIR", "PBC_RUN_KEY", "PBC_ATTEMPT_ID"):
        assert re.search(re.escape(name) + r"\s*\]?\s*=|setdefault\(" + re.escape(name), text)
    assert "bind_launch" in text


def test_no_uid_tag_or_gpu_occupancy_signalling_in_scope_or_wrapper():
    scope_text = (REPO / "r1" / "c3" / "d3c_scope.py").read_text(encoding="utf-8")
    wrapper_text = (REPO / "tools" / "d3c_production_wrapper.py").read_text(encoding="utf-8")
    assert "PBC_HOST_HARD_LIMIT_TAG" not in scope_text
    assert "PBC_HOST_HARD_LIMIT_TAG" not in wrapper_text
    assert "nvidia-smi" not in scope_text and "nvidia-smi" not in wrapper_text
    assert "os.kill" not in scope_text and "os.kill" not in wrapper_text
    assert "pkill" not in scope_text and "killall" not in scope_text
    assert ".terminate()" not in wrapper_text and ".kill()" not in wrapper_text
    uid_lines = [line for line in scope_text.splitlines() if "getuid" in line]
    assert uid_lines and all("loginctl" in line or "show-user" in line for line in uid_lines)
    assert "pidfd_send_signal" in scope_text
    assert "systemctl" in scope_text and "stop" in scope_text
