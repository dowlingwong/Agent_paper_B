"""§4F containment add. 95 (F3, choice (a)): the lane cgroup. Local processes only; no device, no remote host.

On the Mac (no cgroup v2) these tests prove the binding and the refusals; the kernel part (cgroup.kill,
empty cgroup.procs, a double-fork + setsid daemon and host SIGKILL with each path alone) runs where a
delegated cgroup v2 is writable, i.e. the Ada CPU dry run (``tools/b4f_cgroup_dryrun.py``).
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
    plan = C.make_plan("t27", time.time(), job_argv=argv or [sys.executable, "-c", "import time; time.sleep(60)"],
                       release_argv=["true"], drain_argv=["true"], disabled_path=disabled,
                       spans=TEST_SPANS, lane_cgroup=lane_cgroup)
    run = tmp / "run"
    run.mkdir()
    return run, C.seal_plan(run, plan), plan


def _delegated_cgroup_writable() -> bool:
    cg = C.cgroup_of("self")
    return bool(cg) and (C.CGROUP_FS / "cgroup.controllers").exists() and os.access(cg, os.W_OK) \
        and os.access(cg / "cgroup.procs", os.W_OK)


def test_plan_binds_lane_cgroup(tmp_path):
    run, digest, plan = _seal(tmp_path, lane_cgroup=True)
    assert plan.lane_cgroup is True and C.load_plan(run, digest).lane_cgroup is True
    assert json.loads((run / "plan.json").read_bytes())["lane_cgroup"] is True
    # a plan that does not bind the choice is refused, never defaulted
    d = plan.to_json()
    del d["lane_cgroup"]
    run2 = tmp_path / "r2"
    run2.mkdir()
    data = C._canon(d)
    C._write_excl(run2 / "plan.json", data)
    import hashlib
    with pytest.raises(C.ContainmentError, match="lane_cgroup"):
        C.load_plan(run2, hashlib.sha256(data).hexdigest())


def test_admission_refuses_lane_cgroup_plan_without_job_subcgroup(tmp_path):
    run, digest, _ = _seal(tmp_path, lane_cgroup=True, disabled="external")
    with pytest.raises(C.ContainmentError, match="no job sub-cgroup record"):
        C.admit(run, digest, production=False)
    assert not (run / "admitted.json").exists()


def test_production_on_linux_refuses_without_lane_cgroup(tmp_path, monkeypatch):
    run, digest, plan = _seal(tmp_path, lane_cgroup=False)
    me = os.getpid()
    C._write_excl(run / "armed.external.json",
                  C._canon({"path": "external", "pid": me, "start": C.start_identity(me),
                            "plan_sha256": digest, "F": plan.F}), 0o444)
    monkeypatch.setattr(C, "_LINUX", True)
    with pytest.raises(C.ContainmentError, match="lane cgroup"):
        C.admit(run, digest, production=True)
    assert not (run / "admitted.json").exists()


@pytest.mark.parametrize("disabled", ["in_job", "external"])
def test_r13_proof_admission_on_linux_refuses_without_lane_cgroup(tmp_path, monkeypatch, disabled):
    run, digest, plan = _seal(tmp_path, lane_cgroup=False, disabled=disabled)
    me = os.getpid()
    if disabled != "external":
        C._write_excl(run / "armed.external.json",
                      C._canon({"path": "external", "pid": me, "start": C.start_identity(me),
                                "plan_sha256": digest, "F": plan.F}), 0o444)
    monkeypatch.setattr(C, "_LINUX", True)
    with pytest.raises(C.ContainmentError, match="lane cgroup"):
        C.admit(run, digest, production=False)
    assert not (run / "admitted.json").exists()


@pytest.mark.skipif(_delegated_cgroup_writable(), reason="a delegated cgroup v2 is available here")
def test_watchdog_never_arms_without_the_job_subcgroup(tmp_path):
    run, digest, _ = _seal(tmp_path, lane_cgroup=True, disabled="in_job")
    wd = C.start_external_watchdog(run, digest)
    assert wd.wait(10) == 4
    assert not (run / "armed.external.json").exists()
    assert "lane cgroup" in json.loads((run / "refused.external.json").read_bytes())["error"]
    with pytest.raises(C.ContainmentError):
        C.admit(run, digest, production=False)


@pytest.mark.skipif(_delegated_cgroup_writable(), reason="a delegated cgroup v2 is available here")
def test_sentinel_refuses_to_arm_without_the_job_subcgroup(tmp_path):
    run, digest, _ = _seal(tmp_path, lane_cgroup=True, disabled="external")
    d = C.InJobDeadman(run, digest)
    t = time.time()
    with pytest.raises(C.ContainmentError, match="refused to arm"):
        d.arm()
    assert time.time() - t < 5  # the host learns at once; it never starts work
    assert not (run / "armed.in_job.json").exists()
    assert (run / "refused.in_job.json").exists()


def _fake_cgroup(tmp: Path, procs: list[int], populated: bool) -> Path:
    cg = tmp / "fakecg" / "b4f-job-x"
    cg.mkdir(parents=True)
    (cg / "cgroup.procs").write_text("".join(f"{p}\n" for p in procs))
    (cg / "cgroup.events").write_text(f"populated {int(populated)}\nfrozen 0\n")
    (cg / "cgroup.kill").write_text("")
    return cg


def test_cgroup_reads_fail_closed(tmp_path):
    cg = _fake_cgroup(tmp_path, [], False)
    assert C.cgroup_empty(cg) and C.cgroup_kill(cg) and (cg / "cgroup.kill").read_text() == "1"
    (cg / "cgroup.events").write_text("populated 1\n")
    assert not C.cgroup_empty(cg)                 # a populated subtree is not empty
    sub = cg / "nested"
    sub.mkdir()
    (sub / "cgroup.procs").write_text("4242\n")
    (cg / "cgroup.events").write_text("populated 0\n")
    assert C.cgroup_tree_procs(cg) == [4242] and not C.cgroup_empty(cg)   # descendants count
    gone = tmp_path / "nope"
    assert C.cgroup_tree_procs(gone) is None and not C.cgroup_empty(gone) and not C.cgroup_kill(gone)


def test_terminate_reports_not_empty_while_the_cgroup_is_populated(tmp_path):
    """The tracker kills its own members, but a populated job cgroup still means not empty (fail closed)."""
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)
    try:
        cg = _fake_cgroup(tmp_path, [child.pid], True)
        tr = C.TreeTracker(child.pid, child.pid, cgroup=cg)
        tr.snapshot()
        assert child.pid in tr.seen
        term = C.terminate_tree(tr)
        assert child.wait(5) is not None
        assert term["cgroup"]["kill_ok"] and term["cgroup"]["empty"] is False and term["empty"] is False
        assert term["cgroup"]["procs_left"] == [child.pid]
    finally:
        child.kill()
        child.wait()


def test_terminate_counts_an_empty_cgroup(tmp_path):
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)
    try:
        cg = _fake_cgroup(tmp_path, [], False)
        tr = C.TreeTracker(child.pid, child.pid, cgroup=cg)
        tr.snapshot()
        term = C.terminate_tree(tr)
        assert child.wait(5) is not None
        assert term["empty"] and term["cgroup"] == dict(term["cgroup"], kill_ok=True, empty=True, procs_left=[],
                                                        populated=False)
    finally:
        child.kill()
        child.wait()


def test_settlement_needs_the_cgroup_phase(tmp_path):
    run, digest, plan = _seal(tmp_path, lane_cgroup=True, disabled="in_job")
    now = plan.F
    term = {"term_at": now, "confirmed_at": now + 1, "empty": True, "left": [], "tracked": []}
    rec = C.settle(run, "external", plan, digest, "deadline", term, clock=lambda: now + 2)
    assert rec["phases"]["lane_cgroup_killed_and_empty"] is False and rec["ok"] is False


def test_load_job_cgroup_checks_layout(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "CGROUP_FS", tmp_path / "cgfs")
    run, digest, _ = _seal(tmp_path, lane_cgroup=True, disabled="external")
    base = tmp_path / "cgfs" / "user.slice" / "x.scope"
    job = base / C.cgroup_names(digest)[0]
    job.mkdir(parents=True)
    (job / "cgroup.kill").write_text("")
    C._write_excl(run / C.JOB_CGROUP_RECORD, C._canon({"base": str(base), "job": str(base / "other"),
                                                        "plan_sha256": digest}), 0o444)
    with pytest.raises(C.ContainmentError, match="layout"):
        C.load_job_cgroup(run, digest)
    os.chmod(run / C.JOB_CGROUP_RECORD, 0o644)
    (run / C.JOB_CGROUP_RECORD).unlink()
    C._write_excl(run / C.JOB_CGROUP_RECORD, C._canon({"base": str(base), "job": str(job),
                                                        "plan_sha256": digest}), 0o444)
    assert C.load_job_cgroup(run, digest) == (job, base)


@pytest.mark.skipif(not _delegated_cgroup_writable(), reason="needs a delegated, writable cgroup v2 (Ada scope)")
def test_dry_run_each_path_alone_in_the_lane_cgroup(tmp_path):
    sys.path.insert(0, str(REPO / "tools"))
    import b4f_cgroup_dryrun as D
    for alone in ("in_job", "external"):
        for variant in ("deadline", "host_kill"):
            r = D.run_one(tmp_path / f"{alone}-{variant}", alone, variant)
            assert r["pass"], json.dumps(r, default=str)[:4000]


def _dryrun_module():
    sys.path.insert(0, str(REPO / "tools"))
    import b4f_cgroup_dryrun as D
    return D


def test_add105_suite_covers_the_required_scenarios():
    """add. 105: each path alone at the 95 s span with the N18-N21 scenarios, plus the N21 both-path pair."""
    D = _dryrun_module()
    suite = set(D.SUITE_ADD105)
    for alone in ("in_job", "external"):
        for variant in ("deadline", "host_kill", "fork_worker", "dead_claimant"):
            assert (alone, variant) in suite
    assert {("in_job", "disarm_live_tree"), ("in_job", "disarm_clean"), ("in_job", "nonleader_host"),
            ("external", "leader_exit_live_tree"), ("both", "sh_true"), ("both", "sh_exec")} <= suite
    assert C.useful_seconds(C.PRICED_SPANS_R["control_120"]) == 95.0


@pytest.mark.skipif(C._LINUX, reason="Mac driver smoke (no lane cgroup); on Linux the suite runs in the cgroup")
@pytest.mark.parametrize("alone,variant", [("in_job", "disarm_clean"), ("both", "sh_true")])
def test_add105_driver_smoke_without_cgroup(tmp_path, alone, variant):
    """The two add. 105 runs that need no subreaper pass end to end on the Mac (driver logic only)."""
    D = _dryrun_module()
    r = D.run_one(tmp_path / f"{alone}-{variant}", alone, variant, span="t27", cgroup=False)
    assert r["pass"], json.dumps(r, default=str)[:4000]
    if variant == "sh_true":
        assert r["checks"]["n21_refused"] and r["checks"]["in_job_never_armed"]
    else:
        assert r["checks"]["disarmed"] and r["checks"]["nothing_fired"] and r["checks"]["no_release"]


@pytest.mark.skipif(not _delegated_cgroup_writable(), reason="needs a delegated, writable cgroup v2 (Ada scope)")
def test_add105_n18_n20_in_the_lane_cgroup(tmp_path):
    D = _dryrun_module()
    for alone, variant in (("in_job", "fork_worker"), ("in_job", "disarm_live_tree"), ("in_job", "dead_claimant")):
        r = D.run_one(tmp_path / f"{alone}-{variant}", alone, variant)
        assert r["pass"], json.dumps(r, default=str)[:4000]
