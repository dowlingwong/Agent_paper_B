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
