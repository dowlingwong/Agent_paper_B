"""§4F containment (compute/20261219-75 add. 88 item 2). Local processes only; no device, no remote host.

Short test spans (R = 27 s -> T = 2 s) keep each proof to a few seconds; the production span table is
checked arithmetically.  Each path is proven alone with the other disabled.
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

# A job whose tree is hostile: a child that ignores SIGTERM, a grandchild that re-setsids and ignores
# SIGTERM (an orphan once its parent exits), and a leader that hangs.
HOSTILE = r'''
import os, signal, subprocess, sys, time
mode = sys.argv[1]; out = sys.argv[2]
if mode == "injob":
    sys.path.insert(0, sys.argv[3])
    from r1.c3 import b4f_containment as C
    d = C.InJobDeadman(os.environ["B4F_CONTAINMENT_RUN_DIR"], os.environ["B4F_CONTAINMENT_PLAN_SHA256"])
    d.arm()
child = subprocess.Popen([sys.executable, "-c",
    "import signal,time,subprocess,sys,os\n"
    "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
    "g = subprocess.Popen([sys.executable, '-c', 'import os,signal,time; os.setsid(); signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(600)'])\n"
    "open(sys.argv[1], 'w').write(str(os.getpid()) + ' ' + str(g.pid))\n"
    "time.sleep(600)\n", out])
if mode == "leader_exit":
    time.sleep(1.0)
    sys.exit(0)
signal.signal(signal.SIGTERM, signal.SIG_IGN)
time.sleep(600)
'''


def _alive(pid: int) -> bool:
    return C.start_identity(pid) is not None and not C._is_zombie(pid)


def _plan(tmp: Path, mode: str, disabled: str | None, T: float | None = None):
    script = tmp / "hostile.py"
    script.write_text(HOSTILE)
    marker = tmp / "released"
    argv = [sys.executable, "-B", str(script), mode, str(tmp / "pids"), str(REPO)]
    plan = C.make_plan("t27", time.time(), job_argv=argv, T=T,
                       release_argv=[sys.executable, "-c", f"open({str(marker)!r}, 'w').write('ok')"],
                       drain_argv=[sys.executable, "-c", "pass"],  # add. 93 F9: a recorded drain
                       disabled_path=disabled, spans=TEST_SPANS)
    run = tmp / "run"
    run.mkdir()
    digest = C.seal_plan(run, plan)
    return run, digest, plan, marker


def _wait(path: Path, timeout: float) -> dict:
    end = time.time() + timeout
    while time.time() < end:
        if path.exists():
            return json.loads(path.read_bytes())
        time.sleep(0.1)
    raise AssertionError(f"{path.name} not written within {timeout} s")


def _timeline_ok(rec: dict, plan) -> None:
    """Add. 92 proof standard: TERM at F, tree gone by F + 5, drain by F + 15, release by F + 18, within R."""
    term = rec["termination"]
    assert rec["F"] == plan.F and rec["hard_end"] == plan.hard_end
    assert plan.F <= term["term_at"] <= plan.F + 1.0
    assert term["confirmed_at"] <= plan.F + 5.0
    assert rec["drain"]["done_at"] <= plan.F + 15.0
    assert rec["release"]["done_at"] <= plan.F + 18.0
    assert rec["settled_at"] <= plan.hard_end and rec["within_R"]


def _pids(tmp: Path) -> list[int]:
    for _ in range(50):
        p = tmp / "pids"
        if p.exists() and p.read_text().strip():
            return [int(x) for x in p.read_text().split()]
        time.sleep(0.1)
    raise AssertionError("hostile tree did not start")


def test_ruling_span_table():
    assert {k: C.useful_seconds(v) for k, v in C.PRICED_SPANS_R.items()} == {
        "short_364": 339.0, "short_526": 501.0, "row_30604": 30579.0, "control_120": 95.0}
    # The 25 s are counted once: T + 25 may equal R, never exceed it.
    assert C.useful_seconds(364, 339) == 339
    with pytest.raises(C.ContainmentError):
        C.useful_seconds(364, 339.5)
    with pytest.raises(C.ContainmentError):
        C.useful_seconds(25)
    p = C.make_plan("row_30604", 1000.0, job_argv=["x"], release_argv=["y"])
    assert (p.F, p.hard_end, p.F + C.TAIL_S) == (1000.0 + 4 + 30579, 1000.0 + 30604, 1000.0 + 30604)


def test_plan_sealed_once_and_digest_bound(tmp_path):
    p = C.make_plan("t27", 0.0, job_argv=["x"], release_argv=["y"], spans=TEST_SPANS)
    d = C.seal_plan(tmp_path, p)
    with pytest.raises(FileExistsError):
        C.seal_plan(tmp_path, p)
    assert C.load_plan(tmp_path, d) == p
    with pytest.raises(C.ContainmentError):
        C.load_plan(tmp_path, "0" * 64)
    assert (tmp_path / "plan.json").stat().st_mode & 0o777 == 0o400


def test_make_plan_refusals():
    with pytest.raises(C.ContainmentError):
        C.make_plan("nope", 0.0, job_argv=["x"], release_argv=["y"])
    with pytest.raises(C.ContainmentError):
        C.make_plan("short_364", 0.0, job_argv=["x"], release_argv=[])
    with pytest.raises(C.ContainmentError):
        C.make_plan("short_364", 0.0, job_argv=["x"], release_argv=["y"], disabled_path="both")


def test_admission_refuses_without_both_paths(tmp_path):
    run, digest, _, _ = _plan(tmp_path, "hang", "external")
    with pytest.raises(C.ContainmentError, match="proof-mode"):
        C.admit(run, digest)
    tmp2 = tmp_path / "b"
    tmp2.mkdir()
    run2, digest2, _, _ = _plan(tmp2, "hang", None)
    with pytest.raises(FileNotFoundError):  # external watchdog never armed
        C.admit(run2, digest2)
    assert not (run2 / "admitted.json").exists()


def test_external_path_alone_kills_hostile_tree_at_F(tmp_path):
    run, digest, plan, marker = _plan(tmp_path, "hang", "in_job")
    wd = C.start_external_watchdog(run, digest)
    armed = C.wait_armed(run, "external")
    assert armed["plan_sha256"] == digest and armed["F"] == plan.F
    C.admit(run, digest, production=False)
    pids = _pids(tmp_path)
    job = _wait(run / "job.external.json", 5)
    rec = _wait(run / "settled.external.json", plan.F - time.time() + C.TAIL_S)
    assert rec["reason"] == "deadline" and rec["ok"] and rec["termination"]["empty"]
    assert rec["within_R"] and rec["settled_at"] <= plan.F + C.GRACE_S + C.ESCALATION_S + C.CONFIRM_S + 1
    _timeline_ok(rec, plan)
    assert marker.read_text() == "ok"
    for pid in pids + [job["leader_pid"]]:
        assert not _alive(pid), pid
    assert not (run / "settled.in_job.json").exists()
    wd.wait(5)


def test_external_path_terminates_orphans_after_leader_exit(tmp_path):
    run, digest, plan, marker = _plan(tmp_path, "leader_exit", "in_job")
    C.start_external_watchdog(run, digest)
    C.wait_armed(run, "external")
    C.admit(run, digest, production=False)
    pids = _pids(tmp_path)
    rec = _wait(run / "settled.external.json", 15)
    assert rec["reason"] == "leader_exit" and rec["termination"]["empty"] and rec["ok"]
    for pid in pids:
        assert not _alive(pid), pid


def test_external_path_settles_when_never_admitted(tmp_path):
    run, digest, plan, _ = _plan(tmp_path, "hang", "in_job")
    C.start_external_watchdog(run, digest)
    C.wait_armed(run, "external")
    rec = _wait(run / "settled.external.json", plan.F - time.time() + 5)
    assert rec["reason"] == "not_admitted" and rec["termination"]["spawned"] is False
    assert not (tmp_path / "pids").exists()


def test_in_job_path_alone_kills_tree_at_F(tmp_path):
    run, digest, plan, marker = _plan(tmp_path, "injob", "external")
    env = {**os.environ, "B4F_CONTAINMENT_RUN_DIR": str(run), "B4F_CONTAINMENT_PLAN_SHA256": digest}
    job = subprocess.Popen(list(plan.job_argv), start_new_session=True, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    armed = C.wait_armed(run, "in_job")
    assert armed["F"] == plan.F and armed["plan_sha256"] == digest
    pids = _pids(tmp_path)
    rec = _wait(run / "settled.in_job.json", plan.F - time.time() + C.TAIL_S)
    assert rec["reason"] == "deadline" and rec["ok"] and rec["termination"]["empty"] and rec["within_R"]
    _timeline_ok(rec, plan)
    assert job.wait(5) is not None
    for pid in pids:
        assert not _alive(pid), pid
    assert marker.read_text() == "ok"
    assert not (run / "armed.external.json").exists()


def test_in_job_refuses_disabled_plan(tmp_path):
    run, digest, _, _ = _plan(tmp_path, "hang", "in_job")
    with pytest.raises(C.ContainmentError):
        C.InJobDeadman(run, digest)


def test_watchdog_deadline_immutable_after_plan_tamper(tmp_path):
    run, digest, plan, _ = _plan(tmp_path, "hang", "in_job")
    C.start_external_watchdog(run, digest)
    C.wait_armed(run, "external")
    p = run / "plan.json"
    os.chmod(p, 0o600)
    d = json.loads(p.read_bytes())
    d["F"] = d["F"] + 600
    p.write_text(json.dumps(d))
    with pytest.raises(C.ContainmentError):
        C.admit(run, digest, production=False)  # admission sees the tamper
    rec = _wait(run / "settled.external.json", plan.F - time.time() + 5)
    assert rec["reason"] == "not_admitted" and rec["settled_at"] < plan.F + 5


# ------------------------------------------------------------------ add. 93 F2/F3, add. 94 F10: path 1 as a process
P1 = r'''
import os, re, signal, subprocess, sys, time
mode, out, repo = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, repo)
from r1.c3 import b4f_containment as C
d = C.InJobDeadman(os.environ["B4F_CONTAINMENT_RUN_DIR"], os.environ["B4F_CONTAINMENT_PLAN_SHA256"])
d.arm()
open(out, "a").write(str(os.getpid()) + "\n")
if mode == "gil":
    re.match(r"(a+)+$", "a" * 34 + "b")   # the C regex engine holds the GIL
elif mode == "daemon":
    subprocess.Popen([sys.executable, "-c",
        "import os,signal,sys,time\n"
        "if os.fork() == 0:\n"
        "    os.setsid(); signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
        "    open(sys.argv[1], 'a').write(str(os.getpid()) + '\\n'); time.sleep(120)\n"
        "    os._exit(0)\n"
        "os._exit(0)\n", out + ".kids"])
    time.sleep(600)
elif mode == "crash":
    subprocess.Popen([sys.executable, "-c",
        "import os,signal,sys,time\n"
        "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
        "open(sys.argv[1], 'a').write(str(os.getpid()) + '\\n'); time.sleep(120)\n", out + ".kids"])
    time.sleep(0.5)
    os.kill(os.getpid(), signal.SIGKILL)
elif mode in ("forkcrash", "forkcrash_dup"):
    # add. 99 N18: a fork()ed worker outlives the host; with "_dup" it re-holds the control write end
    # (a dup made before the fork survives the at-fork close), so only the identity watch can see the death
    keep = os.dup(d._ctl) if mode == "forkcrash_dup" else None
    if os.fork() == 0:
        open(out + ".kids", "a").write(str(os.getpid()) + "\n")
        time.sleep(120)
        os._exit(0)
    open(out + ".killed", "w").write(repr(time.time()))
    os.kill(os.getpid(), signal.SIGKILL)
elif mode == "killpg":
    os.killpg(0, signal.SIGKILL)          # the job kills its own group (= its session)
elif mode == "disarm":
    d.disarm()
elif mode == "child_then_disarm":
    # add. 99 N19 (Local's case): a TERM-ignoring descendant is alive when the host disarms
    subprocess.Popen([sys.executable, "-c",
        "import os,signal,sys,time\n"
        "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
        "open(sys.argv[1], 'a').write(str(os.getpid()) + '\\n'); time.sleep(120)\n", out + ".kids"])
    while not os.path.exists(out + ".kids"):
        time.sleep(0.01)
    d.disarm()
    sys.exit(1)
elif mode == "fdcheck":
    # add. 99 N18: the control write end is non-inheritable and closed in a fork()ed child
    inh = os.get_inheritable(d._ctl)
    r, w = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.write(w, b"closed" if d._ctl is None else b"open")
        os._exit(0)
    os.close(w)
    os.waitpid(pid, 0)
    got = os.read(r, 16).decode()
    os.close(r)
    open(out + ".fd", "w").write(repr((inh, got, d._ctl is not None)))
    d.disarm()
'''


def _p1(tmp: Path, mode: str, new_session: bool = True):
    script = tmp / "p1.py"
    script.write_text(P1)
    marker = tmp / "released"
    argv = [sys.executable, "-B", str(script), mode, str(tmp / "pids"), str(REPO)]
    plan = C.make_plan("t27", time.time(), job_argv=argv,
                       release_argv=[sys.executable, "-c", f"open({str(marker)!r}, 'a').write('ok')"],
                       drain_argv=[sys.executable, "-c", "pass"], disabled_path="external", spans=TEST_SPANS)
    run = tmp / "run"
    run.mkdir()
    digest = C.seal_plan(run, plan)
    env = {**os.environ, "B4F_CONTAINMENT_RUN_DIR": str(run), "B4F_CONTAINMENT_PLAN_SHA256": digest}
    job = subprocess.Popen(argv, start_new_session=new_session, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    armed = C.wait_armed(run, "in_job")
    assert armed["process"] and armed["host_pid"] == job.pid and armed["pid"] != job.pid
    assert armed["sid"] == armed["pid"] != job.pid    # own session, not the job's
    assert armed["session_rule"] is new_session        # add. 99 N19: only for a session-leader host
    return run, digest, plan, marker, job, armed


def _kids(tmp: Path) -> list[int]:
    p = tmp / "pids.kids"
    return [int(x) for x in p.read_text().split()] if p.exists() else []


def _kill_kids(tmp: Path) -> None:
    for pid in _kids(tmp):
        try:
            os.kill(pid, 9)
        except OSError:
            pass


@pytest.mark.parametrize("mode", [
    "gil",
    pytest.param("daemon", marks=pytest.mark.skipif(
        not sys.platform.startswith("linux"),
        reason="F3 membership relies on the host child subreaper (Linux); macOS has none and the middle "
               "process exits before a 50 ms snapshot: OPEN on the Mac, to be proven on Linux")),
    "crash", "killpg"])
def test_path1_process_alone_survives_hostile_host(tmp_path, mode):
    """F2 (GIL-bound host), F3 (double-fork setsid daemon), F10 (host SIGKILLed; host kills its group):
    path 1 alone terminates the whole tree, drains, releases once and settles ok within R."""
    try:
        run, digest, plan, marker, job, armed = _p1(tmp_path, mode)
        if mode in ("crash", "killpg"):
            assert job.wait(5) == -9
            assert C.start_identity(armed["pid"]) == armed["start"]   # the sentinel outlived its host
        rec = _wait(run / "settled.in_job.json", plan.F - time.time() + C.TAIL_S)
        assert rec["ok"] and rec["termination"]["empty"] and rec["within_R"], rec
        assert rec["reason"] == ("host_exit" if mode in ("crash", "killpg") else "deadline")
        if rec["reason"] == "deadline":
            _timeline_ok(rec, plan)
        assert marker.read_text() == "ok"                           # exactly one release
        time.sleep(0.3)
        assert not any(_alive(p) for p in _kids(tmp_path)), _kids(tmp_path)
        if mode == "daemon":
            assert _kids(tmp_path) and set(_kids(tmp_path)) <= set(rec["termination"]["tracked"])
        assert job.wait(5) is not None
    finally:
        _kill_kids(tmp_path)


@pytest.mark.parametrize("mode", ["forkcrash", "forkcrash_dup"])
def test_n18_forked_worker_does_not_delay_host_death_detection(tmp_path, mode):
    """add. 99 N18 (Local's forked-worker case): the host forks a worker that keeps running, then dies by
    SIGKILL. Path 1 must settle host_exit at once, not at F."""
    try:
        run, digest, plan, marker, job, armed = _p1(tmp_path, mode)
        assert job.wait(5) == -9
        killed = float((tmp_path / "pids.killed").read_text())
        rec = _wait(run / "settled.in_job.json", plan.F - time.time() + C.TAIL_S)
        assert rec["reason"] == "host_exit", rec
        assert rec["termination"]["term_at"] < plan.F, (killed, plan.F, rec["termination"])   # not at F
        assert rec["termination"]["term_at"] - killed < 2.0, (killed, rec["termination"])
        assert rec["ok"] and rec["termination"]["empty"], rec
        assert marker.read_text() == "ok"
        time.sleep(0.3)
        assert _kids(tmp_path) and not any(_alive(p) for p in _kids(tmp_path))
    finally:
        _kill_kids(tmp_path)


def test_n18_control_fd_is_cloexec_and_closed_in_forked_children(tmp_path):
    """Run in a session-leader host process (not in pytest), so the N19 disarm check sees only its tree."""
    run, digest, plan, marker, job, armed = _p1(tmp_path, "fdcheck")
    assert job.wait(10) == 0
    inheritable, in_child, host_keeps = eval((tmp_path / "pids.fd").read_text())  # noqa: S307 - own file
    assert inheritable is False and in_child == "closed" and host_keeps is True
    assert _wait(run / "disarmed.in_job.json", 5)
    assert not (run / "settled.in_job.json").exists() and not marker.exists()


@pytest.mark.parametrize("shape,ok", [("exec", True), ("sh_true", False), ("sh_exec", True)])
def test_n21_arming_host_must_be_the_leader_path2_spawned(tmp_path, shape, ok):
    """add. 99 N21: with both paths enabled, path 1 arms only in the job leader that path 2 spawned (own
    session, direct child of the armed watchdog). This test process plays the armed watchdog."""
    plan = C.make_plan("t27", time.time(), job_argv=[sys.executable, "-c", "pass"], release_argv=["true"],
                       drain_argv=["true"], disabled_path=None, spans=TEST_SPANS)
    run = tmp_path / "run"
    run.mkdir()
    digest = C.seal_plan(run, plan)
    me = os.getpid()
    C._write_excl(run / "armed.external.json",
                  C._canon({"path": "external", "pid": me, "start": C.start_identity(me),
                            "plan_sha256": digest, "F": plan.F}), 0o444)
    probe = ("import sys; sys.path.insert(0, sys.argv[3]); from r1.c3 import b4f_containment as C\n"
             "try:\n    C.check_host_is_leader(sys.argv[1], sys.argv[2]); print('armed')\n"
             "except C.ContainmentError as e:\n    print('refused', e)\n")
    py = [sys.executable, "-B", "-c", probe, str(run), digest, str(REPO)]
    quoted = " ".join("'" + a.replace("'", "'\\''") + "'" for a in py)
    argv = {"exec": py, "sh_true": ["/bin/sh", "-c", quoted + "; true"],
            "sh_exec": ["/bin/sh", "-c", "exec " + quoted]}[shape]
    out = subprocess.run(argv, start_new_session=True, capture_output=True, text=True, timeout=60).stdout
    assert out.startswith("armed" if ok else "refused N21"), out
    with pytest.raises(C.ContainmentError, match="N21"):  # pytest itself is not that leader
        C.check_host_is_leader(run, digest)
    with pytest.raises(C.ContainmentError, match="N21"):
        C.check_host_is_leader(run, "cd" * 32)


def test_path1_disarm_ends_sentinel_without_firing(tmp_path):
    run, digest, plan, marker, job, armed = _p1(tmp_path, "disarm")
    assert job.wait(10) == 0
    assert _wait(run / "disarmed.in_job.json", 5)["pid"] == armed["pid"]
    time.sleep(0.3)
    assert not _alive(armed["pid"]) and not (run / "settled.in_job.json").exists() and not marker.exists()


# ------------------------------------------------------------------ add. 99 N19: disarm with a live tree
def test_n19_disarm_with_a_live_descendant_fires_and_settles(tmp_path):
    """Local's N19 case: the host disarms (e.g. a wrapper's finally) while a TERM-ignoring descendant lives.
    Path 1 alone must not stand down: it fires, kills the tree, drains, releases once and settles ok."""
    try:
        run, digest, plan, marker, job, armed = _p1(tmp_path, "child_then_disarm")
        job.wait(10)
        rec = _wait(run / "settled.in_job.json", 10)
        assert rec is not None and rec["reason"] == "disarm_tree_alive", rec
        assert rec["termination"]["alive_at_disarm"] == _kids(tmp_path), rec["termination"]
        assert rec["ok"] and rec["termination"]["empty"] and rec["within_R"], rec
        assert rec["settled_at"] < plan.F                                   # at disarm, not at F
        assert not (run / "disarmed.in_job.json").exists()
        assert marker.read_text() == "ok"                                   # exactly one release
        time.sleep(0.3)
        assert _kids(tmp_path) and not any(_alive(p) for p in _kids(tmp_path))
    finally:
        _kill_kids(tmp_path)


def test_n19_clean_disarm_records_the_empty_scans(tmp_path):
    run, digest, plan, marker, job, armed = _p1(tmp_path, "disarm")
    assert job.wait(10) == 0
    rec = _wait(run / "disarmed.in_job.json", 5)
    assert rec["tree_empty_scans"] >= C.EMPTY_SCANS
    assert not (run / "settled.in_job.json").exists() and not marker.exists()


def test_n19_non_leader_host_never_adopts_its_session(tmp_path):
    """A host that is not its own session leader (possible only without path 2, N21) shares the session of
    pytest and its shell. Path 1 must not adopt or signal those foreign processes: the session rule is off,
    so the disarm sees an empty tree and stands down without firing."""
    run, digest, plan, marker, job, armed = _p1(tmp_path, "disarm", new_session=False)
    assert job.wait(10) == 0
    assert armed["host_sid"] != job.pid
    assert _wait(run / "disarmed.in_job.json", 5)
    assert not (run / "settled.in_job.json").exists() and not marker.exists()


def test_n19_tracker_session_rule_off_ignores_the_session():
    me = os.getpid()
    t = C.TreeTracker(me, os.getsid(me))
    t.exclude = set()
    t.session_rule = False
    t.snapshot()
    parent = os.getppid()
    assert me in t.seen and parent not in t.seen                 # descendants only, never the session
    t.session_rule = True
    t.snapshot()
    if os.getsid(parent) == os.getsid(me):
        assert parent in t.seen                                  # the old rule would adopt pytest's parent


# ------------------------------------------------------------------ add. 99 N20: release-claim takeover
def _claim_plan(tmp: Path):
    marker = tmp / "released"
    plan = C.make_plan("t27", time.time(), job_argv=[sys.executable, "-c", "pass"],
                       release_argv=[sys.executable, "-c", f"open({str(marker)!r}, 'a').write('ok')"],
                       drain_argv=[sys.executable, "-c", "pass"], disabled_path="external", spans=TEST_SPANS)
    run = tmp / "run"
    run.mkdir()
    C.seal_plan(run, plan)
    return run, plan, marker


def _dead_pid() -> tuple[int, str]:
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    start = C.start_identity(p.pid)
    p.kill()
    p.wait()
    return p.pid, start


@pytest.mark.parametrize("with_start", [True, False])
def test_n20_dead_claimant_is_taken_over_exactly_once(tmp_path, with_start):
    """Local's N20 case: the claimant died between release.claim and release.json. The waiting path takes
    the claim over (one O_EXCL release.takeover) and runs the bound release once."""
    run, plan, marker = _claim_plan(tmp_path)
    pid, start = _dead_pid()
    claim = {"path": "external", "pid": pid, "at": time.time()}
    if with_start:
        claim["start"] = start
    C._write_excl(run / "release.claim", C._canon(claim), 0o444)
    rel = C._release_once(run, "in_job", plan, time.time)
    assert rel["ok"] and rel["claimed_by"] == "in_job" and rel["taken_over_from"] == claim, rel
    assert marker.read_text() == "ok"
    tk = json.loads((run / "release.takeover").read_bytes())
    assert tk["path"] == "in_job" and tk["pid"] == os.getpid() and tk["dead_claimant"] == claim
    assert json.loads((run / "release.json").read_bytes())["taken_over_from"] == claim
    again = C._release_once(run, "external", plan, time.time)          # a later path only adopts it
    assert again["adopted_by"] == "external" and marker.read_text() == "ok"


def test_n20_reused_pid_counts_as_gone(tmp_path):
    """A claim whose pid now belongs to another process (start identity differs) is a dead claimant."""
    run, plan, marker = _claim_plan(tmp_path)
    me = os.getpid()
    C._write_excl(run / "release.claim",
                  C._canon({"path": "external", "pid": me, "start": "not-" + str(C.start_identity(me)),
                            "at": time.time()}), 0o444)
    rel = C._release_once(run, "in_job", plan, time.time)
    assert rel["ok"] and rel["taken_over_from"]["pid"] == me and marker.read_text() == "ok"


def test_n20_live_claimant_is_never_taken_over(tmp_path):
    run, plan, marker = _claim_plan(tmp_path)
    me = os.getpid()
    C._write_excl(run / "release.claim",
                  C._canon({"path": "external", "pid": me, "start": C.start_identity(me), "at": time.time()}),
                  0o444)
    t0 = time.time()
    rel = C._release_once(run, "in_job", plan, time.time)
    assert rel["ok"] is False and "claimed by the other path" in rel["error"]
    assert time.time() - t0 >= C.CONFIRM_S - 0.1
    assert not marker.exists() and not (run / "release.takeover").exists()


def test_n20_second_taker_runs_nothing(tmp_path):
    """Only one path can take over: with release.takeover already held, the dead claim is not re-taken."""
    run, plan, marker = _claim_plan(tmp_path)
    pid, start = _dead_pid()
    C._write_excl(run / "release.claim",
                  C._canon({"path": "external", "pid": pid, "start": start, "at": time.time()}), 0o444)
    C._write_excl(run / "release.takeover", C._canon({"path": "other", "pid": os.getpid()}), 0o444)
    rel = C._release_once(run, "in_job", plan, time.time)
    assert rel["ok"] is False and not marker.exists()


def test_n20_claim_records_the_claimant_start_identity(tmp_path):
    run, plan, marker = _claim_plan(tmp_path)
    rel = C._release_once(run, "in_job", plan, time.time)
    claim = json.loads((run / "release.claim").read_bytes())
    assert rel["ok"] and claim["pid"] == os.getpid() and claim["start"] == C.start_identity(os.getpid())
    assert "taken_over_from" not in rel
