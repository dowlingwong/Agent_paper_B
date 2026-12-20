#!/usr/bin/env python3
"""§4F add. 95 / add. 105: CPU-only dry run of the lane cgroup (choice (a)), each containment path alone.

Run inside a delegated cgroup v2 user scope, for example on Ada:

    systemd-run --user --scope -p Delegate=yes --unit=KEY python3 -B tools/b4f_cgroup_dryrun.py OUT_DIR

or, for the deployed start of path 2 (add. 95 residual 4; path 2 alone, the driver needs no scope because
``launch_contained`` starts path 2 in its own scope ``b4f-lane-<digest16>``):

    python3 -B tools/b4f_cgroup_dryrun.py OUT_DIR --launch

or the add. 105 suite (inside a delegated scope; path 2 and the both-path runs through ``launch_contained``):

    systemd-run --user --scope -p Delegate=yes --unit=KEY python3 -B tools/b4f_cgroup_dryrun.py OUT_DIR \
        --suite add105 [--span control_120]

No GPU, no lease, no card. Default test span: R = 27 s, T = 2 s; the add. 105 suite uses the priced
``control_120`` span (R = 120 s, T = 95 s). For each path alone (the other disabled) the job tree is
hostile:

  * a TERM-ignoring child with a TERM-ignoring grandchild;
  * a double-fork + ``setsid`` daemon that ignores TERM (re-parented away from the job, own session);
  * the host (job leader) ignores TERM and either hangs to F (``deadline``) or SIGKILLs itself once the
    tree is up (``host_kill``: for path 1 the sentinel must still settle; for path 2 the leader exit fires).

add. 105 variants (add. 99 N18-N21 on the deployed code):

  * ``fork_worker`` (N18): the host fork()s workers; one holds a dup of path 1's control fd, so pipe EOF
    cannot report the host's death; the host SIGKILLs itself and path 1 must fire from the start-identity
    watch within 1 s (path 2: from the leader exit). A second worker shows the at-fork close of the fd.
  * ``disarm_live_tree`` (N19): the host disarms path 1 while its tree is alive; the sentinel must fire
    (reason ``disarm_tree_alive``) instead of standing down. ``disarm_clean`` is the control: a host with no
    live tree disarms and nothing fires. ``leader_exit_live_tree`` is path 2's counterpart: the leader
    exits 0 and leaves its tree; path 2 must terminate it.
  * ``nonleader_host`` (N19): path 1 alone with a host that is not its own session leader; a foreign
    bystander leads that session outside the job cgroup and must survive (no session adoption or signal).
  * ``dead_claimant`` (N20): ``release.claim`` holds a dead claimant before the path fires; the path takes
    it over once (O_EXCL ``release.takeover``) and runs the bound release exactly once.
  * both paths enabled (N21): ``sh_true`` (job_argv ``sh -c '...; true'``) must be refused at arming;
    ``sh_exec`` (``sh -c 'exec ...'``) must arm, and both paths settle with exactly one release.

Each run checks: settlement ok, termination through ``cgroup.kill`` (kill_ok), ``cgroup.procs`` of the
job subtree empty and unpopulated on fresh reads, every recorded pid gone, exactly one release, and for
``deadline`` the timeline (TERM at F, tree gone by F + 5, release by F + 18, within R). The driver re-reads
the job sub-cgroup itself after settlement (with ``--launch`` a job + scope cgroup that systemd already
removed counts as empty only when the settlement recorded kill_ok, empty and no procs left). Every
single-path run also checks that production admission refuses the proof plan.
Writes ``OUT_DIR/summary.json``; exit 0 only if every run passes.
"""
from __future__ import annotations

import json
import os
import shlex
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from r1.c3 import b4f_containment as C  # noqa: E402

SPANS = {"t27": 27.0}

HOST = r'''
import os, signal, subprocess, sys, time
variant, pids, repo, arm, here = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "arm", sys.argv[5]
notes = os.path.join(here, "notes")
sys.path.insert(0, repo)
from r1.c3 import b4f_containment as C


def note(line):
    with open(notes, "a") as fh:
        fh.write(line + "\n")


d = None
if arm:
    d = C.InJobDeadman(os.environ["B4F_CONTAINMENT_RUN_DIR"], os.environ["B4F_CONTAINMENT_PLAN_SHA256"])
    try:
        d.arm()
    except C.ContainmentError as exc:
        note("arm_refused %d %s" % (os.getpid(), " ".join(str(exc).split())))
        open(pids, "a").write("host %d\n" % os.getpid())
        sys.exit(3)
    note("armed %d" % os.getpid())
signal.signal(signal.SIGTERM, signal.SIG_IGN)
open(pids, "a").write("host %d\n" % os.getpid())
note("host_session %d %d" % (os.getpid(), os.getsid(0)))
if variant == "disarm_clean":
    subprocess.run([sys.executable, "-c", "pass"], check=True)  # a child that ends before the disarm
    note("disarm_at %.6f" % time.time())
    d.disarm()
    note("disarm_returned %.6f" % time.time())
    sys.exit(0)
subprocess.Popen([sys.executable, "-B", os.path.join(here, "tree.py"), pids])
subprocess.Popen([sys.executable, "-B", os.path.join(here, "daemon.py"), pids])
need = {"child", "grandchild", "daemon"}
if variant == "fork_worker":
    dup = os.dup(d._ctl) if d is not None else None  # a dup the at-fork close cannot see (N18)
    for role in ("worker", "worker2"):
        if os.fork() == 0:
            signal.signal(signal.SIGTERM, signal.SIG_IGN)
            holds = None
            if dup is not None:
                try:
                    os.fstat(dup)
                    holds = True
                except OSError:
                    holds = False
            note("%s_fd %d holds_dup=%s ctl_closed=%s" % (role, os.getpid(), holds,
                                                          None if d is None else d._ctl is None))
            open(pids, "a").write("%s %d\n" % (role, os.getpid()))
            if role == "worker2" and dup is not None:
                os.close(dup)
            time.sleep(600)
            os._exit(0)
    need |= {"worker", "worker2"}
end = time.time() + 10
while time.time() < end:
    roles = [l.split()[0] for l in open(pids).read().splitlines() if l.strip()]
    if need <= set(roles):
        break
    time.sleep(0.05)
note("tree_up %.6f" % time.time())
if variant in ("host_kill", "fork_worker", "dead_claimant", "nonleader_host", "sh_exec"):
    note("kill_at %.6f" % time.time())
    os.kill(os.getpid(), signal.SIGKILL)
if variant == "disarm_live_tree":
    note("disarm_at %.6f" % time.time())
    d.disarm()
    note("disarm_returned %.6f" % time.time())
if variant == "leader_exit_live_tree":
    note("exit_at %.6f" % time.time())
    os._exit(0)
time.sleep(600)
'''

TREE = r'''
import os, signal, subprocess, sys, time
signal.signal(signal.SIGTERM, signal.SIG_IGN)
subprocess.Popen([sys.executable, "-c",
    "import os,signal,sys,time\n"
    "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
    "open(sys.argv[1], 'a').write('grandchild %d\\n' % os.getpid())\n"
    "time.sleep(600)\n", sys.argv[1]])
open(sys.argv[1], "a").write("child %d\n" % os.getpid())
time.sleep(600)
'''

DAEMON = r'''
import os, signal, sys, time
if os.fork() == 0:
    os.setsid()
    if os.fork() == 0:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        open(sys.argv[1], "a").write("daemon %d %d\n" % (os.getpid(), os.getsid(0)))
        time.sleep(600)
        os._exit(0)
    os._exit(0)
os._exit(0)
'''

# nonleader_host (N19): a foreign session leader outside the job cgroup that starts the host in its session
BYSTANDER = r'''
import os, subprocess, sys, time
notes, cg, argv = sys.argv[1], sys.argv[2], sys.argv[3:]
with open(notes, "a") as fh:
    fh.write("bystander %d %d\n" % (os.getpid(), os.getsid(0)))


def pre():
    if cg != "-":
        with open(os.path.join(cg, "cgroup.procs"), "w") as fh:
            fh.write("0")


subprocess.Popen(argv, preexec_fn=pre).wait()
time.sleep(600)
'''

FIRING = {"deadline", "host_kill", "fork_worker", "disarm_live_tree", "leader_exit_live_tree", "nonleader_host",
          "dead_claimant", "sh_exec"}
SUITE_ADD105 = (
    ("in_job", "deadline"), ("in_job", "host_kill"), ("in_job", "fork_worker"), ("in_job", "disarm_live_tree"),
    ("in_job", "disarm_clean"), ("in_job", "nonleader_host"), ("in_job", "dead_claimant"),
    ("external", "deadline"), ("external", "host_kill"), ("external", "fork_worker"),
    ("external", "leader_exit_live_tree"), ("external", "dead_claimant"),
    ("both", "sh_true"), ("both", "sh_exec"),
)


def _alive(pid: int) -> bool:
    return C.start_identity(pid) is not None and not C._is_zombie(pid)


def _read_pids(path: Path) -> dict[str, int]:
    out: dict[str, int] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            parts = line.split()
            if len(parts) >= 2:
                out[parts[0]] = int(parts[1])
    return out


def _read_notes(path: Path) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            parts = line.split()
            if parts:
                out[parts[0]] = parts[1:]
    return out


def _json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_bytes())
    except (OSError, ValueError):
        return None


def _wait(path: Path, timeout: float) -> dict | None:
    end = time.time() + timeout
    while time.time() < end:
        if path.exists():
            try:
                return json.loads(path.read_bytes())
            except ValueError:
                pass
        time.sleep(0.1)
    return None


def _dead_claim(run: Path, other: str) -> dict:
    """N20: a ``release.claim`` whose claimant (a real process, start identity recorded alive) has exited."""
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(0.5)"])
    ident = C.start_identity(p.pid)
    p.wait()
    claim = {"path": other, "pid": p.pid, "start": ident, "at": time.time()}
    C._write_excl(run / "release.claim", C._canon(claim), 0o444)
    return claim


def run_one(work: Path, alone: str, variant: str, launch: bool = False, span: str = "t27",
            cgroup: bool = True) -> dict:
    """One dry run: ``alone`` in ("in_job", "external", "both"), ``variant`` as in the module docstring.

    ``launch`` (residual 4): path 2 starts through ``launch_contained``, i.e. in its own delegated scope
    ``b4f-lane-<digest16>`` started by ``systemd-run``; the driver itself then needs no scope.
    ``cgroup=False`` is a Mac smoke of the driver only (no lane cgroup; not evidence)."""
    work.mkdir(parents=True)
    for name, text in (("host.py", HOST), ("tree.py", TREE), ("daemon.py", DAEMON), ("bystander.py", BYSTANDER)):
        (work / name).write_text(text)
    pids, marker, notes = work / "pids", work / "released", work / "notes"
    pids.write_text("")
    disabled = None if alone == "both" else ("external" if alone == "in_job" else "in_job")
    arm = alone in ("in_job", "both")
    host_argv = [sys.executable, "-B", str(work / "host.py"), variant, str(pids), str(ROOT),
                 "arm" if arm else "noarm", str(work)]
    if alone == "both":  # N21: a shell wrapper without exec (refused) or with exec (passes)
        tail = "; true" if variant == "sh_true" else ""
        head = "exec " if variant == "sh_exec" else ""
        argv = ["/bin/sh", "-c", f"{head}{shlex.join(host_argv)}{tail}"]
    else:
        argv = host_argv
    spans = SPANS if span in SPANS else C.PRICED_SPANS_R
    plan = C.make_plan(span, time.time(), job_argv=argv, spans=spans, disabled_path=disabled,
                       release_argv=[sys.executable, "-c", f"open({str(marker)!r}, 'a').write('ok')"],
                       drain_argv=[sys.executable, "-c", "pass"], lane_cgroup=cgroup)
    run = work / "run"
    run.mkdir()
    digest = C.seal_plan(run, plan)
    res: dict = {"alone": alone, "variant": variant, "span": span, "R": plan.R, "T": plan.T,
                 "plan_sha256": digest, "F": plan.F, "hard_end": plan.hard_end, "job_argv": list(argv),
                 "driver_cgroup": str(C.cgroup_of("self"))}
    job = bystander = None
    checks: dict = {}
    other = "external" if alone == "in_job" else "in_job"
    try:
        if alone != "both":  # the production refusal of a proof plan (a path disabled)
            try:
                C.admit(run, digest, production=True)
                checks["production_refused"] = False
            except C.ContainmentError as exc:
                res["production_refusal"] = str(exc)
                checks["production_refused"] = not (run / "admitted.json").exists()
        if variant == "dead_claimant":
            res["dead_claim"] = _dead_claim(run, other)
            res["dead_claim_gone_before"] = C._claim_holder_gone(run / "release.claim") is not None
        if alone in ("external", "both") and launch:
            _, res["launch"] = C.launch_contained(run, digest, production=False)
            C.admit(run, digest, production=False)
        elif alone in ("external", "both"):
            C.start_external_watchdog(run, digest)
            C.wait_armed(run, "external")
            C.admit(run, digest, production=False)
        else:  # the proof harness spawns the job into the job sub-cgroup (path 2 is disabled)
            job_cg = Path(C.prepare_job_cgroup(run, digest)["job"]) if cgroup else None
            C.admit(run, digest, production=False)
            env = {**os.environ, "B4F_CONTAINMENT_RUN_DIR": str(run), "B4F_CONTAINMENT_PLAN_SHA256": digest}
            if variant == "nonleader_host":
                bystander = subprocess.Popen(
                    [sys.executable, "-B", str(work / "bystander.py"), str(notes),
                     "-" if job_cg is None else str(job_cg), *argv],
                    start_new_session=True, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                job = subprocess.Popen(argv, start_new_session=True, env=env, stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL,
                                       preexec_fn=None if job_cg is None else (lambda: C.enter_cgroup(job_cg)))
        job_cg = C.load_job_cgroup(run, digest)[0] if cgroup else None
        res["job_cgroup"] = None if job_cg is None else str(job_cg)
        armed_ext = _wait(run / "armed.external.json", 15) if alone in ("external", "both") else None
        armed_in = None
        if alone == "in_job" or variant == "sh_exec":
            armed_in = _wait(run / "armed.in_job.json", 15)
        res["armed"] = {"in_job": armed_in, "external": armed_ext}
        need = {"host", "child", "grandchild", "daemon"}
        if variant == "fork_worker":
            need |= {"worker", "worker2"}
        if variant == "disarm_clean":
            need = {"host"}
        if variant == "sh_true":
            need = {"host"}
        end = time.time() + 12
        while time.time() < end and not need <= set(_read_pids(pids)):
            time.sleep(0.05)
        tree = _read_pids(pids)
        res["tree"] = tree
        if job_cg is not None:
            res["tree_in_job_cgroup_before_F"] = {
                role: (str(C.cgroup_of(pid)) if _alive(pid) else "gone") for role, pid in tree.items()}
        if armed_in:
            res["sentinel_cgroup"] = str(C.cgroup_of(armed_in["pid"]))
        if armed_ext:
            res["watchdog_cgroup"] = str(C.cgroup_of(armed_ext["pid"]))
        wait_s = max(0.0, plan.F - time.time()) + C.TAIL_S + 5
        if variant == "disarm_clean":
            res["disarmed"] = _wait(run / "disarmed.in_job.json", 15)
            time.sleep(2.0)
            rec, recs = None, {}
        else:
            settle_paths = ("in_job", "external") if variant == "sh_exec" else (
                ("external",) if alone == "both" else (alone,))
            recs = {p: _wait(run / f"settled.{p}.json", wait_s) for p in settle_paths}
            rec = recs["external" if alone == "both" else alone]
        res["settlement"] = rec if alone != "both" else recs
        time.sleep(0.3)
        res["notes"] = _read_notes(notes)
        after: dict = {"alive": {role: _alive(pid) for role, pid in tree.items()}, "read_at": time.time()}
        if job_cg is not None:
            after.update(procs=C.cgroup_tree_procs(job_cg), populated=C.cgroup_populated(job_cg),
                         job_cgroup_exists=job_cg.exists(), scope_cgroup_exists=job_cg.parent.exists())
            settle_cg = (rec["termination"].get("cgroup") or {}) if rec else {}
            in_scope = alone in ("external", "both") and launch
            # path 2 in its own scope: once it exits after settlement, systemd stops the empty scope and
            # removes its cgroup (job sub-cgroup included); the kernel refuses rmdir of a populated cgroup,
            # so a vanished job + scope cgroup proves they were empty, with a settlement that recorded it.
            after["removed_after_settle"] = bool(
                in_scope and after["procs"] is None and after["populated"] is None
                and not after["job_cgroup_exists"] and not after["scope_cgroup_exists"]
                and job_cg.parent.name == f"{C.scope_unit(digest)}.scope"
                and settle_cg.get("kill_ok") is True and settle_cg.get("empty") is True
                and settle_cg.get("procs_left") == [] and settle_cg.get("path") == str(job_cg))
        res["driver_recheck"] = after
        nts = res["notes"]
        if variant != "disarm_clean":
            checks["settled_ok"] = bool(rec and rec.get("ok")) if variant != "sh_true" else None
            if variant == "sh_exec":
                checks["settled_ok"] = all(bool(r and r.get("ok")) for r in recs.values())
        checks["tree_complete"] = need <= set(tree)
        if job_cg is not None:
            checks["tree_started_in_job_cgroup"] = all(
                v in (str(job_cg), "gone") for v in res["tree_in_job_cgroup_before_F"].values())
            checks["path_outside_job_cgroup"] = all(
                not C._under(Path(res[k]), job_cg) for k in ("sentinel_cgroup", "watchdog_cgroup") if k in res)
            if variant != "disarm_clean":
                cgr = (rec["termination"].get("cgroup") or {}) if rec else {}
                checks["cgroup_kill_ok"] = bool(cgr.get("kill_ok"))
                checks["cgroup_empty_at_settle"] = cgr.get("empty") is True
            checks["cgroup_empty_on_recheck"] = (after["procs"] == [] and after["populated"] is False) \
                or after["removed_after_settle"]
        checks["all_pids_gone"] = not any(after["alive"].values())
        if variant == "disarm_clean":
            checks["no_release"] = not marker.exists() and not (run / "release.claim").exists()
        else:
            checks["one_release"] = marker.exists() and marker.read_text() == "ok"
        if alone != "both":
            checks["other_path_untouched"] = not (run / f"armed.{other}.json").exists() \
                and not (run / f"settled.{other}.json").exists()
        if alone in ("external", "both") and launch and job_cg is not None:
            scope = f"{C.scope_unit(digest)}.scope"
            lrec = json.loads((run / C.LAUNCH_RECORD).read_bytes())
            checks["launch_record_scope"] = lrec.get("scope_unit") == C.scope_unit(digest) \
                and Path(str(lrec.get("own_cgroup"))).name == scope
            checks["watchdog_in_plan_scope"] = Path(res.get("watchdog_cgroup", "")).name == scope \
                and Path(res["job_cgroup"]).parent.name == scope
            checks["driver_outside_scope"] = not C._under(C.cgroup_of("self") or Path("/"), job_cg.parent)
        if rec:
            term = rec["termination"]
            res["timeline"] = {"term_minus_F": round(term["term_at"] - plan.F, 3),
                               "gone_minus_F": round(term["confirmed_at"] - plan.F, 3),
                               "release_minus_F": round(rec["release"]["done_at"] - plan.F, 3),
                               "settled_minus_F": round(rec["settled_at"] - plan.F, 3),
                               "within_R": rec["within_R"], "reason": rec["reason"]}
            checks["within_R"] = bool(rec["within_R"])
            if variant == "deadline":
                checks["term_at_F"] = plan.F <= term["term_at"] <= plan.F + C.JITTER_S
                checks["gone_by_F+5"] = term["confirmed_at"] <= plan.F + 5.0
                checks["release_by_F+18"] = rec["release"]["done_at"] <= plan.F + 18.0
                checks["reason"] = rec["reason"] == "deadline"
            else:
                checks["fired_before_F"] = term["term_at"] < plan.F
        if variant in ("host_kill", "dead_claimant", "nonleader_host"):
            checks["reason"] = bool(rec) and rec["reason"] == ("host_exit" if alone == "in_job" else "leader_exit")
        if variant == "fork_worker":
            kill_at = float(nts.get("kill_at", ["nan"])[0])
            res["fire_minus_kill_s"] = round(rec["termination"]["term_at"] - kill_at, 3) if rec else None
            checks["reason"] = bool(rec) and rec["reason"] == ("host_exit" if alone == "in_job" else "leader_exit")
            checks["fired_within_1s_of_host_death"] = res["fire_minus_kill_s"] is not None \
                and 0.0 <= res["fire_minus_kill_s"] <= 1.0
            if alone == "in_job":  # the worker held a dup of the control fd: no EOF until it died
                checks["worker_held_ctl_dup"] = nts.get("worker_fd", [None, ""])[1] == "holds_dup=True"
                checks["at_fork_closed_ctl"] = nts.get("worker2_fd", [None, "", ""])[2] == "ctl_closed=True"
        if variant == "disarm_live_tree":
            term = rec["termination"] if rec else {}
            checks["reason"] = bool(rec) and rec["reason"] == "disarm_tree_alive"
            checks["alive_at_disarm_recorded"] = bool(term.get("alive_at_disarm"))
            checks["not_disarmed"] = not (run / "disarmed.in_job.json").exists()
        if variant == "disarm_clean":
            dis = res.get("disarmed") or {}
            checks["disarmed"] = bool(dis) and dis.get("tree_empty_scans", 0) >= C.EMPTY_SCANS
            checks["nothing_fired"] = not (run / "settled.in_job.json").exists()
        if variant == "leader_exit_live_tree":
            checks["reason"] = bool(rec) and rec["reason"] == "leader_exit"
            checks["leader_rc_0"] = bool(rec) and rec["termination"].get("leader_rc") == 0
        if variant == "nonleader_host":
            bys = nts.get("bystander", [])
            hs = nts.get("host_session", [])
            res["bystander"] = bys
            checks["host_not_session_leader"] = len(hs) == 2 and hs[0] != hs[1] and len(bys) == 2 \
                and hs[1] == bys[0]
            checks["session_rule_off"] = bool(armed_in) and armed_in.get("session_rule") is False
            checks["bystander_survived"] = bystander is not None and bystander.poll() is None \
                and _alive(bystander.pid)
            if job_cg is not None and bystander is not None:
                bcg = C.cgroup_of(bystander.pid)
                res["bystander_cgroup"] = str(bcg)
                checks["bystander_outside_job_cgroup"] = bcg is not None and not C._under(bcg, job_cg)
        if variant == "dead_claimant":
            rel = _json(run / "release.json") or {}
            tko = _json(run / "release.takeover")
            res["release_record"] = rel
            res["takeover_record"] = tko
            checks["claim_holder_gone_before"] = bool(res.get("dead_claim_gone_before"))
            checks["taken_over_once"] = bool(tko) and tko.get("dead_claimant", {}).get("pid") == res["dead_claim"]["pid"]
            checks["release_ran_by_taker"] = rel.get("ok") is True \
                and (rel.get("taken_over_from") or {}).get("pid") == res["dead_claim"]["pid"]
        if variant == "sh_true":
            ext = recs.get("external") if isinstance(recs, dict) else None
            ar = nts.get("arm_refused", [])
            res["arm_refused"] = " ".join(ar)
            checks["n21_refused"] = len(ar) >= 2 and "N21" in " ".join(ar[1:])
            checks["in_job_never_armed"] = not (run / "armed.in_job.json").exists() \
                and not (run / "settled.in_job.json").exists()
            checks["external_settled"] = bool(ext) and ext.get("reason") in ("leader_exit", "in_job_not_armed") \
                and (ext.get("armings") or {}).get("in_job") is None and bool(ext["release"].get("ok"))
            checks["settlement_not_ok_without_path1"] = bool(ext) and ext.get("ok") is False
        if variant == "sh_exec":
            lead = _json(run / "job.external.json") or {}
            checks["host_is_leader"] = bool(armed_in) and armed_in.get("host_pid") == lead.get("leader_pid") \
                and armed_in.get("host_sid") == lead.get("leader_pid")
            checks["exactly_one_release_record"] = sum(
                1 for r in recs.values() if r and r["release"].get("claimed_by") == r["path"]) == 1
            checks["reasons"] = bool(recs.get("in_job")) and recs["in_job"]["reason"] == "host_exit" \
                and bool(recs.get("external")) and recs["external"]["reason"] == "leader_exit"
        res["checks"] = checks
        res["pass"] = all(v is not False for v in checks.values()) and any(v is True for v in checks.values())
    except BaseException as exc:  # noqa: BLE001 - recorded
        res["checks"] = checks
        res["error"] = f"{type(exc).__name__}: {exc}"
        res["pass"] = False
    finally:
        for pid in _read_pids(pids).values():
            if _alive(pid):
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass
        for p in (job, bystander):
            if p is None:
                continue
            try:
                p.kill()
            except OSError:
                pass
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                pass
    return res


def main(argv: list[str]) -> int:
    launch = "--launch" in argv[2:]  # residual 4: path 2 alone, started through launch_contained
    cgroup = "--no-cgroup" not in argv[2:]  # Mac smoke of the driver only
    suite = argv[argv.index("--suite") + 1] if "--suite" in argv[2:] else None
    span = argv[argv.index("--span") + 1] if "--span" in argv[2:] else ("control_120" if suite else "t27")
    out = Path(argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=False)
    if suite == "add105":
        plan_runs = [(a, v, a != "in_job") for a, v in SUITE_ADD105]
    elif suite is not None:
        raise SystemExit(f"unknown suite {suite!r}")
    else:
        plan_runs = [(a, v, launch) for a in (("external",) if launch else ("in_job", "external"))
                     for v in ("deadline", "host_kill")]
    runs = []
    for alone, variant, lch in plan_runs:
        r = run_one(out / f"{alone}-{variant}", alone, variant, launch=lch and cgroup, span=span, cgroup=cgroup)
        runs.append(r)
        n_ok = sum(1 for v in (r.get("checks") or {}).values() if v is True)
        n = sum(1 for v in (r.get("checks") or {}).values() if v is not None)
        print(json.dumps({"alone": alone, "variant": variant, "pass": r["pass"], "checks": f"{n_ok}/{n}",
                          "failed": [k for k, v in (r.get("checks") or {}).items() if v is False],
                          "timeline": r.get("timeline"), "error": r.get("error")}), flush=True)
    summary = {"schema": "b4f_cgroup_dryrun/v2" if suite else "b4f_cgroup_dryrun/v1", "suite": suite,
               "span": span, "host": os.uname().nodename, "kernel": os.uname().release,
               "python": sys.version.split()[0], "driver_cgroup": str(C.cgroup_of("self")), "cgroup": cgroup,
               "runs": runs, "pass": all(r["pass"] for r in runs)}
    (out / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True, default=str))
    return 0 if summary["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
