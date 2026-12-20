#!/usr/bin/env python3
"""§4F GPU containment proof launcher (compute/20261219-75 add. 92 item 3, add. 101, add. 105).

One proof = one span with one path left enabled, on the deployed chain: sealed plan -> path (external:
``launch_contained`` in its own delegated scope; in_job: the job sub-cgroup of this launcher's delegated
scope) -> admission -> the proof job (``tools/b4f_job_wrapper.py --containment-proof``: ``ada_lane`` lane
binder in the frozen order 5, 6, 7, 4 under the lane lock, the pinned busy probe, lease, the hold service
``b4f_proof_hold`` on the bound card) -> the enabled path terminates the tree at F -> bound drain
(``b4f_lane_settle.py drain``) and release (``b4f_lane_settle.py release``) -> durable settlement.

Two steps, so that the Coordinator's per-proof receipt can name what will run before anything runs:

    render  writes ``template.json`` (launch config without the plan digest, plan template without t0, the
            hold-service spec with its re-hashed pins, the code manifest) and prints its SHA-256. CPU only;
            no card, lease or GPU.
    run     re-verifies the template digest given on the command line, seals the plan at t0 = now, writes
            ``launch_config.json``, checks the production refusal, starts the enabled path, waits for its
            settlement and writes ``receipt.json`` (timeline, billing from the lane journal, post-probe of the
            bound card, hold record, tree identities, verdicts). Exit 0 only if every check passes.

The lane id must start with ``proof-`` (reserved; never a production lane id) so that a proof's run root and
its permanent C8 marker can never count as start evidence of a production lane (``durable_starts`` treats
any lanes-parent entry that starts with a lane id as evidence of that lane). ``render`` and ``run`` both
check it (add. 108 F).

Add. 108 (Local -80 add. 37 findings A-F), all read-only observations by this launcher:
  A  at F - 5 s: the start identity of every hold process (service, child, grandchild, daemon), each required
     alive, and one pinned busy-probe row of the bound card with processes >= 1 and contexts >= 1, finished
     before the cgroup kill (verdict ``hold_tree_alive_before_F``, ``card_busy_before_F``). The hold records
     ``/proc`` starttime without the ``proc:`` prefix of ``C.start_identity``; both checks compare in the
     hold's format, so ``nothing_alive_after`` is no longer vacuous on Linux.
  B  the disabled path observed inert: no ``armed/settled/disarmed.<other>.json`` or ``release.takeover`` in
     the run dir; in-job proofs no ``launch.external.json``, no active ``b4f-lane-<digest16>.scope`` and no
     watchdog process; external proofs no in-job sentinel; release claimed by the alone path, never adopted;
     settlement path = alone (``other_path_inert``).
  C  the production refusal is the specific proof-mode refusal text.
  D  hold ``cuda_visible_devices`` = ``device_uuid`` (normalised) = billed UUID = post-probe UUID = pre-F probe
     UUID = the binder's bound UUID; the hold pid is the unit's ``proofhold`` service row (``hold_on_billed_card``).
  E  billing from this unit's C8 marker ``at`` (under the lane lock, before the lease) to the journal release;
     t0 <= marker, release <= hard_end, card-seconds <= R, exactly one marker line.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from r1.c3 import b4f_containment as C  # noqa: E402
from r1.c3 import b4f_lane_launch as LL  # noqa: E402
from r1.c3 import b4f_lane_services as LS  # noqa: E402

SCHEMA = "b4f_proof_template/v1"
RECEIPT_SCHEMA = "b4f_proof_receipt/v1"
HOLD_PORT = 18097
HOLD_PKG = "b4f_proof_hold"
LANE_PREFIX = "proof-"
OTHER = {"in_job": "external", "external": "in_job"}
WAIT_AFTER_F_S = C.TAIL_S + 30.0
PRE_F_S = 5.0            # add. 108 A: the pre-F observation starts at F - 5 s
PRE_F_EARLY_SLACK_S = 1.0  # ... and counts only if its alive check falls in [F - 5 - 1, F)
HOLD_MEMBERS = ("hold_service", "child", "grandchild", "daemon")  # alive at F - 5 (the workload exited with 3)
PRODUCTION_REFUSAL = "proof-mode plan (a path disabled) is not admissible for production"  # add. 108 C
PATH_SCRIPTS = {"external": "b4f_containment_watchdog.py", "in_job": "b4f_injob_sentinel.py"}
SYSTEMCTL = "/usr/bin/systemctl"


class ProofLaunchError(RuntimeError):
    pass


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def code_manifest(code_root: Path, paths: list[str]) -> dict[str, str]:
    out = {}
    for p in paths:
        f = code_root / p
        if not f.is_file() or f.is_symlink():
            raise ProofLaunchError(f"code file missing or a link: {p}")
        out[p] = _sha(f.read_bytes())
    return out


MANIFEST_PATHS = ("r1/c3/b4f_containment.py", "r1/c3/b4f_lane.py", "r1/c3/b4f_lane_launch.py",
                  "r1/c3/b4f_busy.py", "r1/c3/b4f_busy_probe.sh", "r1/c3/b4f_lane_services.py",
                  "r1/c3/b4f_reservation.py",  # add. 122 B: imported by the job wrapper
                  "tools/b4f_job_wrapper.py", "tools/b4f_lane_settle.py", "tools/b4f_lane_services_stop.py",
                  "tools/b4f_containment_watchdog.py", "tools/b4f_injob_sentinel.py", "tools/b4f_proof_launch.py",
                  f"tools/{HOLD_PKG}/{HOLD_PKG}/__init__.py", f"tools/{HOLD_PKG}/{HOLD_PKG}/__main__.py")


def hold_spec(*, venv: Path, hold_cwd: Path, record: Path, port: int = HOLD_PORT,
              ready_timeout_s: float = 240.0) -> tuple[dict, dict]:
    """The production-validated spec of the hold service, with its pins re-hashed now (and the times)."""
    py = venv / "bin" / "python"
    site = sorted((venv / "lib").glob("python3.*/site-packages"))
    if len(site) != 1:
        raise ProofLaunchError(f"expected one site-packages under {venv}/lib, found {site}")
    t = time.time()
    exe_sha = LS.file_sha256(LS._resolve_exe(str(py)))
    t_exe = time.time()
    cwd_sha = LS.tree_sha256(hold_cwd)
    t_cwd = time.time()
    site_sha = LS.tree_sha256(site[0])
    t_site = time.time()
    spec = {"name": "proofhold", "argv": [str(py), "-B", "-m", HOLD_PKG, "--port", str(port), "--record", str(record)],
            "port": port, "ready_path": "/ready", "ready_timeout_s": ready_timeout_s, "stop_timeout_s": 15.0,
            "exe_sha256": exe_sha, "cwd": str(hold_cwd),
            "env": {"PYTHONPATH": str(hold_cwd), "PYTHONNOUSERSITE": "1"},
            "trees_sha256": {str(hold_cwd): cwd_sha, str(site[0]): site_sha}}
    LS.validate_specs([spec], production=True)
    timing = {"exe_s": round(t_exe - t, 3), "hold_tree_s": round(t_cwd - t_exe, 3),
              "site_packages_tree_s": round(t_site - t_cwd, 3)}
    return spec, timing


def render(*, proof: int, span: str, alone: str, lane_id: str, unit_id: str, proof_root: Path, code_root: Path,
           wrapper_python: Path, venv: Path, expect_site_sha256: str | None = None,
           reservation: dict | None = None) -> tuple[dict, str]:
    """``reservation`` (add. 122 B) = {path, sha256} of the active reservation record; the file must exist with that
    digest now. The job's admission guard re-reads and re-checks it (window, identity, binding) at acquisition."""
    if reservation is not None:
        if (type(reservation) is not dict or set(reservation) != {"path", "sha256"}
                or not Path(reservation["path"]).is_absolute()
                or re.fullmatch(r"[0-9a-f]{64}", str(reservation["sha256"])) is None):
            raise ProofLaunchError("reservation must be exactly {path (absolute), sha256 (hex)}")
        if _sha(Path(reservation["path"]).read_bytes()) != reservation["sha256"]:
            raise ProofLaunchError("reservation record differs from the given digest")
    if span not in C.PRICED_SPANS_R:
        raise ProofLaunchError(f"span must be one of {sorted(C.PRICED_SPANS_R)}")
    if alone not in OTHER:
        raise ProofLaunchError("alone must be in_job or external")
    if not lane_id.startswith(LANE_PREFIX):
        raise ProofLaunchError(f"a proof lane id starts with {LANE_PREFIX!r} (never a production lane)")
    LL.run_root(lane_id)  # the lane id rule
    for p in (proof_root, code_root, wrapper_python, venv):
        if not p.is_absolute():
            raise ProofLaunchError(f"absolute paths only: {p}")
    if proof_root.exists():
        raise ProofLaunchError(f"proof root {proof_root} exists already (one proof per root)")
    hold_cwd = code_root / "tools" / HOLD_PKG
    spec, timing = hold_spec(venv=venv, hold_cwd=hold_cwd, record=proof_root / "hold.json")
    site = [p for p in spec["trees_sha256"] if p.endswith("site-packages")][0]
    if expect_site_sha256 is not None and spec["trees_sha256"][site] != expect_site_sha256:
        raise ProofLaunchError(f"runtime site-packages digest {spec['trees_sha256'][site]} is not the bound "
                               f"S2a {expect_site_sha256}")
    py, settle = str(wrapper_python), str(code_root / "tools" / "b4f_lane_settle.py")
    config = {"placement": "ada_lane", "unit_id": unit_id, "lane_id": lane_id,
              "proof_root": str(proof_root / "job"), "lane_services": [spec],
              "containment": {"run_dir": str(proof_root / "run"), "span": span}}
    if reservation is not None:
        config["reservation"] = {"path": str(reservation["path"]), "sha256": reservation["sha256"]}
    plan = {"span": span, "R": C.PRICED_SPANS_R[span], "T": C.useful_seconds(C.PRICED_SPANS_R[span]),
            "disabled_path": OTHER[alone], "lane_cgroup": True,
            "job_argv": [py, "-B", str(code_root / "tools" / "b4f_job_wrapper.py"), "--launch-config",
                         str(proof_root / "launch_config.json"), "--containment-proof"],
            "release_argv": [py, "-B", settle, "release", "--lane-id", lane_id, "--unit-id", unit_id],
            "drain_argv": [py, "-B", settle, "drain", "--lane-id", lane_id]}
    tpl = {"schema": SCHEMA, "proof": proof, "alone": alone, "launch_config": config, "plan": plan,
           "code_root": str(code_root), "code_manifest": code_manifest(code_root, list(MANIFEST_PATHS)),
           "wrapper_python": py, "venv": str(venv), "registry": str(LL.REGISTRY),
           "lanes_parent": str(LL.LANES_PARENT), "frozen_order": list(LL.B.FROZEN_ORDER)}
    return {"template": tpl, "pin_timing_s": timing}, _sha(C._canon(tpl))


def _wait_json(path: Path, until: float, poll: float = 1.0) -> dict | None:
    while True:
        try:
            return json.loads(path.read_bytes())
        except (OSError, ValueError):
            pass
        if time.time() >= until:
            return None
        time.sleep(poll)


def _alive(pid: int, start: str | None) -> bool:
    return start is not None and C.start_identity(pid) == start and not C._is_zombie(pid)


def _hold_ident_now(pid: int) -> str | None:
    """Add. 108 A: the current start identity of ``pid`` in the hold's own format. ``b4f_proof_hold`` records
    the raw ``/proc/<pid>/stat`` starttime; ``C.start_identity`` returns it as ``proc:<starttime>`` on Linux."""
    s = C.start_identity(pid)
    if s is None:
        return None
    return s[len("proc:"):] if s.startswith("proc:") else s


def _member_state(pid, recorded) -> dict:
    """alive = same start identity as recorded and not a zombie; gone = no such process, a zombie or another
    process on the pid. A member without a recorded identity is never alive and is gone only if no process has
    the pid (fail closed both ways)."""
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return {"pid": pid, "recorded": recorded, "now": None, "alive": False, "gone": False,
                "error": "no pid"}
    now = _hold_ident_now(pid)
    zombie = now is not None and C._is_zombie(pid)
    return {"pid": pid, "recorded": recorded, "now": now,
            "alive": recorded is not None and now == recorded and not zombie,
            "gone": now is None or zombie or (recorded is not None and now != recorded)}


def hold_members(hold: dict | None) -> dict[str, dict]:
    """The hold's processes with their recorded identities (service, child, grandchild, daemon, workload)."""
    if not isinstance(hold, dict) or "pid" not in hold:
        return {}
    out = {"hold_service": (hold.get("pid"), hold.get("start"))}
    tree = hold.get("tree")
    if isinstance(tree, dict):
        ids = tree.get("identities") or {}
        for k in ("child", "grandchild", "daemon", "failing_workload"):
            if k in tree:
                out[k] = (tree[k], ids.get(k))
    return out


def _path_processes(digest: str, path: str) -> list[dict]:
    """Add. 108 B: live processes of one containment path for this plan (its script and the plan digest in
    the argv). Linux: /proc/*/cmdline. Elsewhere (Mac tests): ``ps``."""
    script, me, found = PATH_SCRIPTS[path], os.getpid(), []
    if os.path.isdir("/proc/self"):
        for name in os.listdir("/proc"):
            if not name.isdigit() or int(name) == me:
                continue
            try:
                args = Path(f"/proc/{name}/cmdline").read_bytes().split(b"\0")
            except OSError:
                continue
            argv = [a.decode(errors="replace") for a in args if a]
            if digest in argv and any(a.endswith(script) for a in argv):
                found.append({"pid": int(name), "argv": argv})
        return found
    try:
        out = subprocess.run(["ps", "-ax", "-o", "pid=,command="], capture_output=True, text=True,
                             timeout=10).stdout
    except (OSError, subprocess.TimeoutExpired) as exc:  # unknown is never "none found"
        return [{"error": f"process list unavailable: {exc!r}"}]
    for line in out.splitlines():
        pid, _, cmd = line.strip().partition(" ")
        if pid.isdigit() and int(pid) != me and script in cmd and digest in cmd.split():
            found.append({"pid": int(pid), "argv": cmd.split()})
    return found


def _scope_state(digest: str) -> dict:
    """Add. 108 B: the systemd state of the external path's delegated scope for this plan (in-job proofs)."""
    unit = f"{C.scope_unit(digest)}.scope"
    if not os.path.exists(SYSTEMCTL):
        return {"unit": unit, "unavailable": f"{SYSTEMCTL} absent"}
    try:
        r = subprocess.run([SYSTEMCTL, "--user", "show", "-p", "ActiveState", "-p", "LoadState", unit],
                           capture_output=True, text=True, timeout=10, env=C._launch_env())
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"unit": unit, "error": repr(exc)}
    out = {"unit": unit, "rc": r.returncode}
    for line in r.stdout.splitlines():
        k, _, v = line.partition("=")
        if k in ("ActiveState", "LoadState"):
            out[k] = v
    return out


def other_path_activity(alone: str, digest: str) -> dict:
    """Add. 108 B: live evidence of the disabled path (its processes; for in-job proofs its scope)."""
    other = OTHER[alone]
    out = {"path": other, "processes": _path_processes(digest, other)}
    if alone == "in_job":
        out["scope"] = _scope_state(digest)
    return out


def inert_record(run_dir: Path, alone: str) -> dict:
    """Add. 108 B: the run dir after settlement: no record of the disabled path, one release by the alone path."""
    other = OTHER[alone]
    forbidden = [f"armed.{other}.json", f"settled.{other}.json", f"disarmed.{other}.json", "release.takeover"]
    if alone == "in_job":
        forbidden.append(C.LAUNCH_RECORD)
    try:
        names = sorted(os.listdir(run_dir))
    except OSError as exc:
        return {"error": f"run dir unreadable: {exc}"}
    out: dict = {"run_dir_names": names, "other_records_present": [n for n in forbidden if n in names]}
    for key, name in (("release", "release.json"), ("claim", "release.claim")):
        try:
            out[key] = json.loads((Path(run_dir) / name).read_bytes())
        except (OSError, ValueError):
            out[key] = None
    return out


def pre_F_observation(*, F: float, hold_path: Path, binder, probe_factory, settled_path: Path, alone: str,
                      digest: str, clock=time.time, sleep=time.sleep) -> dict:
    """Add. 108 A (+ B): read-only, at F - PRE_F_S (at once if the enabled path has already settled). Records
    each hold member's start identity (alive?), then one pinned busy-probe row of the bound card."""
    while clock() < F - PRE_F_S and not settled_path.exists():
        sleep(min(0.5, max(0.0, F - PRE_F_S - clock())))
    obs: dict = {"started_at": clock(), "settled_already": settled_path.exists()}
    try:
        hold = json.loads(hold_path.read_bytes())
    except (OSError, ValueError) as exc:
        hold = None
        obs["hold_error"] = repr(exc)
    obs["members"] = {k: _member_state(pid, ident) for k, (pid, ident) in hold_members(hold).items()
                      if k != "failing_workload"}
    obs["alive_checked_at"] = clock()
    try:
        u = binder.bound()
        obs["bound_uuid"] = u
        probe = probe_factory()
        t1 = clock()
        rows = probe()
        t2 = clock()
        obs["probe"] = {"started_at": t1, "finished_at": t2, "uuid": u, "row": rows.get(u) if u else None,
                        "producer_sha256": getattr(probe, "producer_sha256", None)}
    except Exception as exc:  # noqa: BLE001 - recorded; the verdict fails
        obs["probe"] = {"error": f"{type(exc).__name__}: {exc}"}
    obs["other_path"] = other_path_activity(alone, digest)
    obs["finished_at"] = clock()
    return obs


def _services_hold_row(path: Path) -> dict:
    """Add. 108 D: the unit's durable lane-service record (``<run root>/services/<unit>.json``)."""
    try:
        rec = json.loads(path.read_bytes())
    except (OSError, ValueError) as exc:
        return {"error": f"services record unreadable: {exc}"}
    rows = [r for r in rec.get("services") or [] if isinstance(r, dict) and r.get("name") == "proofhold"]
    return {"uuid": rec.get("uuid"), "unit_id": rec.get("unit_id"), "rows": rows}


def _billing(journal: Path, unit_id: str, marker: Path | None = None) -> dict:
    """Add. 108 E: card-seconds from this unit's C8 marker line (written under the lane lock before the lease
    exists, so service start-up on the leased card is billed) to the journal release of the unit. The release
    note precedes the lease unlink by about a millisecond (``settle_release``); that is not added."""
    acq = rel = None
    try:
        lines = journal.read_text().splitlines()
    except OSError as exc:
        return {"error": f"journal unreadable: {exc}"}
    for line in lines:
        ev = json.loads(line)
        if ev.get("unit_id") != unit_id:
            continue
        if ev.get("event") == "acquisition" and acq is None:
            acq = ev
        if ev.get("event") == "release":
            rel = ev
    out = {"acquisition_at": acq and acq.get("at"), "release_at": rel and rel.get("at"),
           "uuid": acq and acq.get("uuid"), "release_by": rel and rel.get("by")}
    mk = []
    if marker is not None:
        try:
            mk = [json.loads(x) for x in Path(marker).read_text().splitlines() if x.strip()]
        except (OSError, ValueError) as exc:
            out["marker_error"] = f"marker unreadable: {exc}"
    mine = [m for m in mk if isinstance(m, dict) and m.get("unit_id") == unit_id]
    out["marker_lines"] = len(mk)
    out["marker_at"] = mine[0].get("at") if mine else None
    out["marker_uuid"] = mine[0].get("uuid") if mine else None
    if out["marker_at"] is not None and acq:
        out["service_start_s"] = round(float(acq["at"]) - float(out["marker_at"]), 3)
    if out["marker_at"] is not None and rel:
        out["card_seconds"] = round(float(rel["at"]) - float(out["marker_at"]), 3)
    return out


def lane_before(lane_id: str, *, lanes_parent: Path = LL.LANES_PARENT, registry: Path = LL.REGISTRY) -> dict:
    """Read-only, before the job: the proof lane is fresh (no root, no C2/C8 start evidence). The root itself
    is created by the job's ``production_binder(..., create_root=True)`` (add. 109), never by this launcher."""
    root = LL.run_root(lane_id, lanes_parent)
    return {"root": str(root), "root_exists": os.path.lexists(root),
            "durable_starts": LL.durable_starts(lane_id, lanes_parent=lanes_parent, registry=registry)}


def run(template_path: Path, want_sha256: str, *, popen=subprocess.Popen) -> dict:
    doc = json.loads(template_path.read_bytes())
    tpl = doc["template"]
    got = _sha(C._canon(tpl))
    if got != want_sha256:
        raise ProofLaunchError(f"template digest {got} is not the receipted {want_sha256}")
    code_root = Path(tpl["code_root"])
    if code_manifest(code_root, list(tpl["code_manifest"])) != tpl["code_manifest"]:
        raise ProofLaunchError("the code under code_root differs from the template manifest")
    cfg, p, alone = dict(tpl["launch_config"]), tpl["plan"], tpl["alone"]
    lane_id = cfg.get("lane_id")
    if type(lane_id) is not str or not lane_id.startswith(LANE_PREFIX):  # add. 108 F: re-checked before any write
        raise ProofLaunchError(f"a proof lane id starts with {LANE_PREFIX!r} (never a production lane): {lane_id!r}")
    LL.run_root(lane_id)  # the lane id rule
    if alone not in OTHER or p.get("disabled_path") != OTHER[alone]:
        raise ProofLaunchError("the template's alone path and the plan's disabled path disagree")
    fresh = lane_before(lane_id)  # a proof lane is used once: refused before any write if not fresh
    if fresh["root_exists"] or fresh["durable_starts"]:
        raise ProofLaunchError(f"proof lane {lane_id} is not fresh (a proof lane is used once): {fresh!r}")
    proof_root = Path(cfg["proof_root"]).parent
    proof_root.parent.mkdir(mode=0o700, exist_ok=True)
    proof_root.mkdir(mode=0o700)  # one proof per root (refuses an existing one)
    run_dir = Path(cfg["containment"]["run_dir"])
    run_dir.mkdir(mode=0o700)
    rec: dict = {"schema": RECEIPT_SCHEMA, "proof": tpl["proof"], "alone": alone, "template_sha256": got,
                 "host": os.uname().nodename, "kernel": os.uname().release,
                 "launcher_cgroup": str(C.cgroup_of("self"))}
    rec["lane_before"] = fresh
    plan = C.make_plan(p["span"], time.time(), job_argv=p["job_argv"], release_argv=p["release_argv"],
                       drain_argv=p["drain_argv"], disabled_path=p["disabled_path"], lane_cgroup=True)
    digest = C.seal_plan(run_dir, plan)
    rec["plan"] = dict(plan.to_json(), plan_sha256=digest)
    cfg["containment"] = dict(cfg["containment"], plan_sha256=digest)
    C._write_excl(proof_root / "launch_config.json", C._canon(cfg), 0o444)
    try:  # the production refusal of a proof plan (no side effect: refused before any write)
        C.admit(run_dir, digest, production=True)
        rec["production_refusal"] = None
    except C.ContainmentError as exc:
        rec["production_refusal"] = str(exc)
    env = {k: v for k, v in os.environ.items() if not LS.env_forbidden(k) or k == "CUDA_VISIBLE_DEVICES"}
    env.pop("CUDA_VISIBLE_DEVICES", None)
    if alone == "external":
        _, rec["launch"] = C.launch_contained(run_dir, digest, production=False)
        rec["admitted"] = C.admit(run_dir, digest, production=False)
    else:
        job_cg = Path(C.prepare_job_cgroup(run_dir, digest)["job"])
        rec["admitted"] = C.admit(run_dir, digest, production=False)
        out = open(proof_root / "job.out", "ab")
        job = popen(list(plan.job_argv), start_new_session=True, close_fds=True, stdin=subprocess.DEVNULL,
                    stdout=out, stderr=subprocess.STDOUT,
                    env={**env, "B4F_CONTAINMENT_RUN_DIR": str(run_dir), "B4F_CONTAINMENT_PLAN_SHA256": digest},
                    preexec_fn=lambda: C.enter_cgroup(job_cg))
        rec["job"] = {"pid": job.pid, "start": C.start_identity(job.pid), "cgroup": str(job_cg)}
    rec["launched_at"] = time.time()
    _atomic(proof_root / "receipt.json", rec)
    binder = LL.production_binder(lane_id)
    settled_path = run_dir / f"settled.{alone}.json"
    rec["pre_F"] = pre_F_observation(F=plan.F, hold_path=proof_root / "hold.json", binder=binder,
                                     probe_factory=LL.production_probe, settled_path=settled_path,
                                     alone=alone, digest=digest)
    _atomic(proof_root / "receipt.json", rec)
    settled = _wait_json(settled_path, plan.F + WAIT_AFTER_F_S)
    time.sleep(1.0)
    rec["settlement"] = settled
    rec["proof_job"] = _wait_json(Path(cfg["proof_root"]) / "proof_job.json", time.time() + 5)
    hold = _wait_json(proof_root / "hold.json", time.time() + 5)
    rec["hold"] = hold
    rec["billing"] = _billing(binder.journal_path, cfg["unit_id"], LL.markers_dir(LL.REGISTRY) / lane_id)
    try:
        rec["bound_uuid"] = binder.bound()
    except Exception as exc:  # noqa: BLE001 - recorded; the verdict fails
        rec["bound_uuid"] = None
        rec["bound_error"] = f"{type(exc).__name__}: {exc}"
    rec["services"] = _services_hold_row(binder.dir / "services" / f"{cfg['unit_id']}.json")
    try:
        rows = LL.production_probe()()
        u = rec["billing"].get("uuid")
        rec["post_probe"] = {"uuid": u, "row": rows.get(u) if u else None, "at": time.time()}
    except Exception as exc:  # noqa: BLE001 - recorded; the verdict fails
        rec["post_probe"] = {"error": f"{type(exc).__name__}: {exc}"}
    leases = sorted(n for n in os.listdir(LL.REGISTRY) if n.partition(".")[2] == lane_id)
    rec["leases_left"] = leases
    after = {k: _member_state(pid, ident) for k, (pid, ident) in hold_members(hold).items()}
    if "job" in rec:
        now = C.start_identity(rec["job"]["pid"])
        after["proof_job"] = {"pid": rec["job"]["pid"], "recorded": rec["job"]["start"], "now": now,
                              "gone": now is None or now != rec["job"]["start"] or C._is_zombie(rec["job"]["pid"])}
    rec["after_settlement"] = after
    rec["alive_after_settlement"] = {k: not v["gone"] for k, v in after.items()}
    rec["inert"] = dict(inert_record(run_dir, alone), other_path_after=other_path_activity(alone, digest))
    rec["verdict"] = verdict(rec, plan)
    rec["pass"] = all(rec["verdict"].values())
    _atomic(proof_root / "receipt.json", rec)
    return rec


def _norm_uuid(u) -> str | None:
    """torch prints the device UUID without the ``GPU-`` prefix that nvidia-smi and the binder use."""
    if not isinstance(u, str) or not u:
        return None
    u = u.strip().lower()
    return u[4:] if u.startswith("gpu-") else u


def _hold_alive_before_F(rec: dict, plan) -> bool:
    pre = rec.get("pre_F") or {}
    members = pre.get("members") or {}
    at = pre.get("alive_checked_at")
    return (set(HOLD_MEMBERS) <= set(members) and all(members[k].get("alive") is True for k in HOLD_MEMBERS)
            and isinstance(at, (int, float)) and plan.F - PRE_F_S - PRE_F_EARLY_SLACK_S <= at < plan.F)


def _card_busy_before_F(rec: dict, plan, billed: str | None) -> bool:
    probe = (rec.get("pre_F") or {}).get("probe") or {}
    row = probe.get("row") or {}
    kill_at = ((((rec.get("settlement") or {}).get("termination") or {}).get("cgroup")) or {}).get("kill_at")
    end = kill_at if isinstance(kill_at, (int, float)) else plan.F + C.GRACE_S
    t1, t2 = probe.get("started_at"), probe.get("finished_at")
    return (billed is not None and probe.get("uuid") == billed and row.get("uuid") == billed
            and row.get("mapping_verified") is True
            and type(row.get("processes")) is int and row["processes"] >= 1
            and type(row.get("contexts")) is int and row["contexts"] >= 1
            and isinstance(t1, (int, float)) and isinstance(t2, (int, float))
            and plan.F - PRE_F_S - PRE_F_EARLY_SLACK_S <= t1 < plan.F and t2 < end)


def _other_path_inert(rec: dict) -> bool:
    alone = rec["alone"]
    other = OTHER[alone]
    s = rec.get("settlement") or {}
    inert = rec.get("inert") or {}
    release, claim = inert.get("release") or {}, inert.get("claim") or {}
    acts = [(rec.get("pre_F") or {}).get("other_path") or {}, inert.get("other_path_after") or {}]

    def quiet(a: dict) -> bool:
        if a.get("path") != other or a.get("processes") != []:
            return False
        if alone == "in_job":  # no delegated scope of the external path was ever active
            sc = a.get("scope") or {}
            return sc.get("rc") == 0 and sc.get("ActiveState") == "inactive"
        return True
    return ("run_dir_names" in inert and inert.get("other_records_present") == []
            and (s.get("armings") or {}).get(other) == "disabled"
            and s.get("path") == alone and "adopted_by" not in (s.get("release") or {})
            and release.get("claimed_by") == alone and "adopted_by" not in release
            and "taken_over_from" not in release and claim.get("path") == alone
            and all(quiet(a) for a in acts))


def _hold_on_billed_card(rec: dict, billed: str | None) -> bool:
    hold = rec.get("hold") or {}
    svc = rec.get("services") or {}
    rows = svc.get("rows") or []
    bill = rec.get("billing") or {}
    start = hold.get("start")
    pid_ok = any(r.get("pid") == hold.get("pid") and isinstance(r.get("start_identity"), str)
                 and isinstance(start, str) and r["start_identity"].endswith(f":{start}") for r in rows)
    return (billed is not None and hold.get("cuda_visible_devices") == billed
            and _norm_uuid(hold.get("device_uuid")) == _norm_uuid(billed)
            and bill.get("marker_uuid") == billed
            and (rec.get("post_probe") or {}).get("uuid") == billed
            and ((rec.get("pre_F") or {}).get("probe") or {}).get("uuid") == billed
            and rec.get("bound_uuid") == billed and svc.get("uuid") == billed and pid_ok)


def _billed_in_window(rec: dict, plan) -> bool:
    bill = rec.get("billing") or {}
    t0, hard_end, R = getattr(plan, "t0", None), getattr(plan, "hard_end", None), getattr(plan, "R", None)
    m, r, cs = bill.get("marker_at"), bill.get("release_at"), bill.get("card_seconds")
    nums = all(isinstance(x, (int, float)) for x in (t0, hard_end, R, m, r, cs))
    return (nums and bill.get("marker_lines") == 1 and t0 <= m <= r <= hard_end and 0 < cs <= R
            and abs((r - m) - cs) < 1e-3)


def verdict(rec: dict, plan) -> dict:
    s = rec.get("settlement") or {}
    term = s.get("termination") or {}
    rel = s.get("release") or {}
    drain = s.get("drain") or {}
    hold = rec.get("hold") or {}
    row = (rec.get("post_probe") or {}).get("row") or {}
    bill = rec.get("billing") or {}
    cg = term.get("cgroup") or {}
    billed = bill.get("uuid") if isinstance(bill.get("uuid"), str) else None
    after = rec.get("alive_after_settlement") or {}
    want_after = set(HOLD_MEMBERS) | {"failing_workload"} | ({"proof_job"} if rec.get("alone") == "in_job" else set())
    return {
        "production_refused": rec.get("production_refusal") == PRODUCTION_REFUSAL,
        "settled_ok": s.get("ok") is True and s.get("reason") == "deadline",
        "term_at_F": term.get("term_at") is not None and plan.F <= term["term_at"] <= plan.F + C.JITTER_S,
        "tree_gone_by_F+5": term.get("empty") is True and term.get("confirmed_at", 1e30) <= plan.F + 5.0,
        "drain_by_F+15": drain.get("ok") is True and drain.get("done_at", 1e30) <= plan.F + 15.0,
        "release_by_F+18": rel.get("ok") is True and rel.get("done_at", 1e30) <= plan.F + 18.0,
        "settled_within_R": s.get("within_R") is True,
        "cgroup_killed_empty": cg.get("kill_ok") is True and cg.get("empty") is True,
        "other_path_inert": _other_path_inert(rec),
        "cuda_context_held": hold.get("cuda_ok") is True and hold.get("ready_at", 1e30) < plan.F,
        "context_cleared": hold.get("memory_allocated_after_clear") == 0,
        "workload_failure_survived": hold.get("failing_workload_rc") == 3,
        "re_sessioned_orphan": bool(hold.get("tree")) and isinstance(hold["tree"].get("daemon_sid"), int)
        and hold["tree"]["daemon_sid"] not in (hold.get("sid"), hold.get("pid")),
        "hold_tree_alive_before_F": _hold_alive_before_F(rec, plan),
        "card_busy_before_F": _card_busy_before_F(rec, plan, billed),
        "hold_on_billed_card": _hold_on_billed_card(rec, billed),
        "nothing_alive_after": want_after <= set(after) and not any(after.values()),
        "card_idle_after": bool(row) and row.get("uuid", billed) == billed
        and not any(row.get(k) for k in LL.DRAIN_FIELDS),
        "lease_released": rec.get("leases_left") == [] and bill.get("release_at") is not None,
        "billed": _billed_in_window(rec, plan),
    }


def _atomic(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=1, sort_keys=True, default=str))
    os.replace(tmp, path)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render")
    r.add_argument("--proof", type=int, required=True)
    r.add_argument("--span", required=True)
    r.add_argument("--alone", required=True)
    r.add_argument("--lane-id", required=True)
    r.add_argument("--unit-id", required=True)
    r.add_argument("--proof-root", required=True)
    r.add_argument("--code-root", required=True)
    r.add_argument("--wrapper-python", required=True)
    r.add_argument("--venv", required=True)
    r.add_argument("--expect-site-sha256")
    r.add_argument("--reservation-path")    # add. 122 B: both or neither
    r.add_argument("--reservation-sha256")
    r.add_argument("--out", required=True)
    x = sub.add_parser("run")
    x.add_argument("--template", required=True)
    x.add_argument("--template-sha256", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "render":
        if (a.reservation_path is None) != (a.reservation_sha256 is None):
            raise ProofLaunchError("--reservation-path and --reservation-sha256 go together")
        res = (None if a.reservation_path is None
               else {"path": a.reservation_path, "sha256": a.reservation_sha256})
        doc, digest = render(proof=a.proof, span=a.span, alone=a.alone, lane_id=a.lane_id, unit_id=a.unit_id,
                             proof_root=Path(a.proof_root), code_root=Path(a.code_root),
                             wrapper_python=Path(a.wrapper_python), venv=Path(a.venv),
                             expect_site_sha256=a.expect_site_sha256, reservation=res)
        C._write_excl(Path(a.out), json.dumps(doc, indent=1, sort_keys=True).encode(), 0o444)
        print(json.dumps({"template_sha256": digest, "pin_timing_s": doc["pin_timing_s"]}, sort_keys=True))
        return 0
    rec = run(Path(a.template), a.template_sha256)
    print(json.dumps({"pass": rec["pass"], "verdict": rec["verdict"]}, sort_keys=True))
    return 0 if rec["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
