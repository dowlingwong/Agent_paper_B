"""Non-executing checks of the Ada containment policy."""
import pytest
from r1.c3 import d3c_budget as B, d3c_scope as S


def test_scope_only():
    cmd = B.host_hard_limit_argv(["python", "run.py"])
    assert "KillMode=control-group" in cmd and "SendSIGKILL=yes" in cmd
    assert S.UNIT.fullmatch(cmd[-3])
    assert cmd[-3] != B.host_hard_limit_argv(["python", "run.py"])[-3]
    assert S.RUNTIME + S.GRACE < B.HOST_HARD_LIMIT_S
    for name in ("timeout", "reaper"):
        with pytest.raises(ValueError):
            B.host_hard_limit_argv(["python"], implementation=name)
    assert B.is_prewrapped_host_limit_argv(["env", "-S", "timeout 1 worker"])


@pytest.mark.parametrize("bad", ["Linger", "InvocationID", "KillMode", "RuntimeMaxUSec",
                                  "SendSIGKILL", "TimeoutStopUSec", "ControlGroup", "Transient"])
def test_scope_gate_refuses_missing_guarantees(monkeypatch, bad):
    unit = "pbc-d3c-" + "a"*32 + ".scope"
    props = dict(Id=unit, ActiveState="active", Transient="yes", KillMode="control-group",
                 SendSIGKILL="yes", TimeoutStopUSec="3s", RuntimeMaxUSec="2h 19min 40s",
                 InvocationID="b"*32, ControlGroup="/user.slice/"+unit,
                 ActiveEnterTimestampMonotonic="1")
    def query(binary, *args):
        if binary.endswith("loginctl"):
            return "no" if bad=="Linger" else "yes"
        return "\n".join(f"{key}={value}" for key,value in props.items() if key != bad)
    monkeypatch.setattr(S, "_query", query)
    with pytest.raises(RuntimeError):
        S.inspect_scope(unit)


def test_tree_includes_audits_and_rejects_escape(tmp_path):
    root, proc = tmp_path / "scope", tmp_path / "proc"
    for leaf, pid, children in (("driver", 11, "12 13"), ("driver", 12, ""),
                                ("workers", 13, "14"), ("workers/audit", 14, "")):
        task = proc / str(pid) / "task" / str(pid)
        task.mkdir(parents=True)
        (task / "children").write_text(children)
        (root / leaf).mkdir(parents=True, exist_ok=True)
        with (root / leaf / "cgroup.procs").open("a") as out:
            print(pid, file=out)
    (root / "cgroup.procs").write_text("")
    assert S.attest_tree(root, 11, proc) == [11, 12, 13, 14]
    for wrong in ("", "14 15"):
        (root / "workers/audit/cgroup.procs").write_text(wrong)
        with pytest.raises(RuntimeError):
            S.attest_tree(root, 11, proc)


def test_private_launch_identity_and_stop_without_environment(tmp_path, monkeypatch):
    unit = "pbc-d3c-" + "e"*32 + ".scope"
    root = tmp_path.resolve()
    run = root / "run"
    run.mkdir(mode=0o700)
    monkeypatch.setattr(S, "ROOT", root)
    monkeypatch.setattr(S, "_launch", {})
    env = dict(PBC_D3C_RUN_DIR=str(run), PBC_RUN_KEY="trial", PBC_ATTEMPT_ID="a1",
               CUDA_VISIBLE_DEVICES="GPU-12345678-1234-1234-1234-123456789abc")
    for key in env:
        monkeypatch.delenv(key, raising=False)
        with pytest.raises(RuntimeError):
            S.bind_launch(unit, {k: v for k, v in env.items() if k != key})
    with pytest.raises(RuntimeError):
        S.bind_launch(unit, dict(env, CUDA_VISIBLE_DEVICES="0,1"))
    assert S.stop_scope(unit) is False
    S.bind_launch(unit, env)
    info = {"unit": unit, "invocation": "1"*32}
    S.persist(S.record_path(unit), dict(scope=info, key="trial", attempt="a1",
                                       gpu=env["CUDA_VISIBLE_DEVICES"], leader={"boot_id": "boot"}))
    calls = []
    monkeypatch.setattr(S, "inspect_scope", lambda unit: info)
    monkeypatch.setattr(S, "proc_identity", lambda pid: {"boot_id": "boot"})
    monkeypatch.setattr(S, "_query", lambda *args: calls.append(args))
    assert S.stop_scope(unit) and calls[0][-1] == unit


def test_wrapper_before_spawn(tmp_path, monkeypatch):
    from tools import d3c_production_wrapper as wrapper
    import json
    import sys
    root = tmp_path.resolve()
    run = root / "run"
    run.mkdir(mode=0o700)
    token = root / "token"
    token.write_text("test-" + "c"*32)
    token.chmod(0o600)
    monkeypatch.setattr(S, "ROOT", root)
    monkeypatch.setattr(S, "_launch", {})
    monkeypatch.setattr(wrapper, "close_inherited_fds", lambda: [])
    monkeypatch.setattr(wrapper, "process_identity", lambda pid: "proc:test")
    monkeypatch.setattr(wrapper.signal, "signal", lambda *a: None)
    unit = "pbc-d3c-" + "b"*32 + ".scope"
    group = "/sys/fs/cgroup/app.slice/" + unit
    runtime = root / "runtime"
    runtime.write_text(json.dumps(dict(driver_cgroup_scope=group + "/driver",
                                       worker_cgroup_parent=group + "/workers",
                                       host_hard_limit=dict(implementation="systemd-run",
                                                            seconds_per_host=8440.21065))))
    gpu = "GPU-12345678-1234-1234-1234-123456789abc"
    inputs = ["--run-dir", str(run), "--run-key", "trial", "--gpu-uuid", gpu,
              "--attempt-id", "a1", "--scope-unit", unit]
    def invoke(options):
        return wrapper.main(["--driver-python", sys.executable, "--driver-script", "driver.py",
                             "--token-file", str(token), "--watchdog-url", "http://127.0.0.1:9",
                             "--heartbeat-sender", "sender.py", *options, "--", "--runtime", str(runtime)])
    def capture(argv, *, env):
        assert "--unit=" + unit in argv and "Delegate=yes" in argv
        assert env["CUDA_VISIBLE_DEVICES"] == gpu and env["PBC_RUN_KEY"] == "trial"
        assert env["PBC_ATTEMPT_ID"] == "a1" and env["PBC_D3C_RUN_DIR"] == str(run)
        raise RuntimeError("verified spawn")
    monkeypatch.setattr(wrapper.subprocess, "Popen", capture)
    for i in range(0, len(inputs), 2):
        assert invoke(inputs[:i] + inputs[i+2:]) == 2
    with pytest.raises(RuntimeError, match="verified spawn"):
        invoke(inputs)
