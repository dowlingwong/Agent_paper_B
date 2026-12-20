"""§4F containment add. 95 residual 4: path 2 starts inside the delegated user scope in the deployed chain.

Local processes only; no device, no remote host. The real scope (``systemd-run --user --scope``) exists on
Ada; here a fake ``systemd-run`` records what it was given and execs the payload, as ``--scope`` does.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_containment as C

REPO = Path(__file__).resolve().parents[2]
TEST_SPANS = {"t27": 27.0}


def _seal(tmp: Path, *, lane_cgroup: bool, disabled: str | None = None, argv=None):
    plan = C.make_plan("t27", time.time(), job_argv=argv or [sys.executable, "-c", "pass"],
                       release_argv=["true"], drain_argv=["true"], disabled_path=disabled,
                       spans=TEST_SPANS, lane_cgroup=lane_cgroup)
    run = tmp / "run"
    run.mkdir()
    return run, C.seal_plan(run, plan), plan


def _delegated_cgroup_writable() -> bool:
    cg = C.cgroup_of("self")
    return bool(cg) and (C.CGROUP_FS / "cgroup.controllers").exists() and os.access(cg, os.W_OK) \
        and os.access(cg / "cgroup.procs", os.W_OK)


def _fake_systemd_run(tmp: Path) -> Path:
    p = tmp / "systemd-run"
    p.write_text(f"#!{sys.executable}\n"
                 "import json, os, sys\n"
                 "a = sys.argv[1:]\n"
                 "i = a.index('--')\n"
                 "rec = {'options': a[:i], 'payload': a[i + 1:], 'ld': sorted(k for k in os.environ if k.startswith('LD_'))}\n"
                 "open(os.path.join(a[i + 5], 'fake_systemd_run.json'), 'w').write(json.dumps(rec))\n"
                 "os.execv(a[i + 1], a[i + 1:])\n")
    p.chmod(0o755)
    return p


def test_watchdog_argv_wraps_the_scope_only_with_the_lane_cgroup(tmp_path):
    d = "ab" * 32
    plain = C.watchdog_argv(tmp_path, d, lane_cgroup=False, python="/py")
    assert plain[:3] == ["/py", "-I", "-B"] and plain[3].endswith("tools/b4f_containment_watchdog.py")
    assert plain[4:] == [str(tmp_path), d]
    wrapped = C.watchdog_argv(tmp_path, d, lane_cgroup=True, python="/py", systemd_run="/sr")
    assert wrapped[:8] == ["/sr", "--user", "--scope", "-p", "Delegate=yes", "--quiet",
                           f"--unit=b4f-lane-{d[:16]}", "--"]
    assert wrapped[8:] == plain
    assert C.scope_unit(d) == f"b4f-lane-{d[:16]}"


def test_launch_refuses_production_on_linux_without_the_lane_cgroup(tmp_path, monkeypatch):
    run, digest, _ = _seal(tmp_path, lane_cgroup=False)
    monkeypatch.setattr(C, "_LINUX", True)
    with pytest.raises(C.ContainmentError, match="lane cgroup"):
        C.launch_contained(run, digest, production=True)
    assert not (run / "armed.external.json").exists() and not (run / C.LAUNCH_RECORD).exists()


@pytest.mark.parametrize("disabled", ["in_job", "external"])
def test_r13_launch_refuses_every_linux_proof_plan_without_the_lane_cgroup(tmp_path, monkeypatch, disabled):
    run, digest, _ = _seal(tmp_path, lane_cgroup=False, disabled=disabled)
    monkeypatch.setattr(C, "_LINUX", True)
    with pytest.raises(C.ContainmentError, match="lane cgroup"):
        C.launch_contained(run, digest, production=False)
    assert not (run / "armed.external.json").exists() and not (run / C.LAUNCH_RECORD).exists()


def test_launch_refuses_without_systemd_run(tmp_path):
    run, digest, _ = _seal(tmp_path, lane_cgroup=True, disabled="in_job")
    with pytest.raises(C.ContainmentError, match="not available"):
        C.launch_contained(run, digest, production=False, systemd_run=str(tmp_path / "missing"))
    assert not (run / "armed.external.json").exists() and not (run / C.LAUNCH_RECORD).exists()


def test_launch_refuses_a_proof_plan_for_production(tmp_path):
    run, digest, _ = _seal(tmp_path, lane_cgroup=True, disabled="external")
    with pytest.raises(C.ContainmentError, match="both paths"):
        C.launch_contained(run, digest, production=True)


@pytest.mark.skipif(_delegated_cgroup_writable(), reason="a delegated cgroup v2 is available here")
def test_launch_goes_through_the_scope_wrapper_without_ld_and_plumbs_a_refusal(tmp_path, monkeypatch):
    run, digest, _ = _seal(tmp_path, lane_cgroup=True, disabled="in_job")
    monkeypatch.setenv("LD_B4F_TEST", "1")
    sr = _fake_systemd_run(tmp_path)
    with pytest.raises(C.ContainmentError, match="refused to arm"):
        C.launch_contained(run, digest, production=False, systemd_run=str(sr))
    rec = json.loads((run / "fake_systemd_run.json").read_text())
    assert rec["options"] == ["--user", "--scope", "-p", "Delegate=yes", "--quiet", f"--unit=b4f-lane-{digest[:16]}"]
    assert rec["payload"][-2:] == [str(run), digest] and rec["ld"] == []
    # no cgroup v2 here: path 2 refused inside the wrapper, so nothing armed, nothing launched or admitted
    assert (run / "refused.external.json").exists()
    assert not (run / "armed.external.json").exists() and not (run / C.LAUNCH_RECORD).exists()


def test_check_armed_scope(tmp_path):
    d = "cd" * 32
    scope = f"/sys/fs/cgroup/user.slice/user@1008.service/app.slice/b4f-lane-{d[:16]}.scope"
    good = {"own_cgroup": scope, "job_cgroup": f"{scope}/b4f-job-{d[:16]}"}
    C.check_armed_scope(good, d)
    with pytest.raises(C.ContainmentError, match="not in scope"):
        C.check_armed_scope(dict(good, own_cgroup="/sys/fs/cgroup/user.slice/other.scope"), d)
    with pytest.raises(C.ContainmentError, match="not a child"):
        C.check_armed_scope(dict(good, job_cgroup=f"{scope}/x/b4f-job-{d[:16]}"), d)
    with pytest.raises(C.ContainmentError, match="recorded"):
        C.check_armed_scope({"own_cgroup": scope, "job_cgroup": None}, d)


def test_launch_without_the_lane_cgroup_arms_admits_and_settles(tmp_path):
    """Proof mode on a host without cgroups: the same start path arms, records the launch, admits, settles."""
    run, digest, _ = _seal(tmp_path, lane_cgroup=False, disabled="in_job")
    proc, rec = C.launch_contained(run, digest, production=False)
    assert rec["pid"] == proc.pid and rec["scope_unit"] is None and rec["argv"][1:3] == ["-I", "-B"]
    assert json.loads((run / C.LAUNCH_RECORD).read_bytes())["pid"] == proc.pid
    C.admit(run, digest, production=False)
    assert proc.wait(20) == 0
    settled = json.loads((run / "settled.external.json").read_bytes())
    assert settled["reason"] == "leader_exit"


@pytest.mark.skipif(os.path.exists(C.SYSTEMD_RUN), reason="systemd-run exists here")
def test_cli_refuses_and_records_without_a_scope(tmp_path):
    run, digest, _ = _seal(tmp_path, lane_cgroup=True)
    r = subprocess.run([sys.executable, "-I", "-B", str(REPO / "tools" / "b4f_contained_launch.py"), str(run), digest],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 4
    err = json.loads((run / "refused.launch.json").read_bytes())
    assert err["production"] is True and "not available" in err["error"]
    assert not (run / "armed.external.json").exists() and not (run / "admitted.json").exists()
