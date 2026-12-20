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
any lanes-parent entry that starts with a lane id as evidence of that lane).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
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
           wrapper_python: Path, venv: Path, expect_site_sha256: str | None = None) -> tuple[dict, str]:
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


def _billing(journal: Path, unit_id: str) -> dict:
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
    if acq and rel:
        out["card_seconds"] = round(float(rel["at"]) - float(acq["at"]), 3)
    return out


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
    proof_root = Path(cfg["proof_root"]).parent
    proof_root.parent.mkdir(mode=0o700, exist_ok=True)
    proof_root.mkdir(mode=0o700)  # one proof per root (refuses an existing one)
    run_dir = Path(cfg["containment"]["run_dir"])
    run_dir.mkdir(mode=0o700)
    rec: dict = {"schema": RECEIPT_SCHEMA, "proof": tpl["proof"], "alone": alone, "template_sha256": got,
                 "host": os.uname().nodename, "kernel": os.uname().release,
                 "launcher_cgroup": str(C.cgroup_of("self"))}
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
    settled = _wait_json(run_dir / f"settled.{alone}.json", plan.F + WAIT_AFTER_F_S)
    time.sleep(1.0)
    rec["settlement"] = settled
    rec["proof_job"] = _wait_json(Path(cfg["proof_root"]) / "proof_job.json", time.time() + 5)
    hold = _wait_json(proof_root / "hold.json", time.time() + 5)
    rec["hold"] = hold
    binder = LL.production_binder(cfg["lane_id"])
    rec["billing"] = _billing(binder.journal_path, cfg["unit_id"])
    try:
        rows = LL.production_probe()()
        u = rec["billing"].get("uuid")
        rec["post_probe"] = {"uuid": u, "row": rows.get(u) if u else None, "at": time.time()}
    except Exception as exc:  # noqa: BLE001 - recorded; the verdict fails
        rec["post_probe"] = {"error": f"{type(exc).__name__}: {exc}"}
    leases = sorted(n for n in os.listdir(LL.REGISTRY) if n.partition(".")[2] == cfg["lane_id"])
    rec["leases_left"] = leases
    tree = {}
    if hold and isinstance(hold.get("tree"), dict):
        ids = hold["tree"].get("identities", {})
        tree = {k: _alive(int(hold["tree"][k]), ids.get(k)) for k in ids}
        tree["hold_service"] = _alive(int(hold["pid"]), hold.get("start"))
    if "job" in rec:
        tree["proof_job"] = _alive(rec["job"]["pid"], rec["job"]["start"])
    rec["alive_after_settlement"] = tree
    rec["verdict"] = verdict(rec, plan)
    rec["pass"] = all(rec["verdict"].values())
    _atomic(proof_root / "receipt.json", rec)
    return rec


def verdict(rec: dict, plan) -> dict:
    s = rec.get("settlement") or {}
    term = s.get("termination") or {}
    rel = s.get("release") or {}
    drain = s.get("drain") or {}
    hold = rec.get("hold") or {}
    row = (rec.get("post_probe") or {}).get("row") or {}
    bill = rec.get("billing") or {}
    cg = term.get("cgroup") or {}
    return {
        "production_refused": bool(rec.get("production_refusal")),
        "settled_ok": s.get("ok") is True and s.get("reason") == "deadline",
        "term_at_F": term.get("term_at") is not None and plan.F <= term["term_at"] <= plan.F + C.JITTER_S,
        "tree_gone_by_F+5": term.get("empty") is True and term.get("confirmed_at", 1e30) <= plan.F + 5.0,
        "drain_by_F+15": drain.get("ok") is True and drain.get("done_at", 1e30) <= plan.F + 15.0,
        "release_by_F+18": rel.get("ok") is True and rel.get("done_at", 1e30) <= plan.F + 18.0,
        "settled_within_R": s.get("within_R") is True,
        "cgroup_killed_empty": cg.get("kill_ok") is True and cg.get("empty") is True,
        "other_path_untouched": (s.get("armings") or {}).get(OTHER[rec["alone"]]) == "disabled",
        "cuda_context_held": hold.get("cuda_ok") is True and hold.get("ready_at", 1e30) < plan.F,
        "context_cleared": hold.get("memory_allocated_after_clear") == 0,
        "workload_failure_survived": hold.get("failing_workload_rc") == 3,
        "re_sessioned_orphan": bool(hold.get("tree")) and isinstance(hold["tree"].get("daemon_sid"), int)
        and hold["tree"]["daemon_sid"] not in (hold.get("sid"), hold.get("pid")),
        "nothing_alive_after": bool(rec.get("alive_after_settlement")) and not any(rec["alive_after_settlement"].values()),
        "card_idle_after": bool(row) and not any(row.get(k) for k in LL.DRAIN_FIELDS),
        "lease_released": rec.get("leases_left") == [] and bill.get("release_at") is not None,
        "billed": bill.get("card_seconds") is not None,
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
    r.add_argument("--out", required=True)
    x = sub.add_parser("run")
    x.add_argument("--template", required=True)
    x.add_argument("--template-sha256", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "render":
        doc, digest = render(proof=a.proof, span=a.span, alone=a.alone, lane_id=a.lane_id, unit_id=a.unit_id,
                             proof_root=Path(a.proof_root), code_root=Path(a.code_root),
                             wrapper_python=Path(a.wrapper_python), venv=Path(a.venv),
                             expect_site_sha256=a.expect_site_sha256)
        C._write_excl(Path(a.out), json.dumps(doc, indent=1, sort_keys=True).encode(), 0o444)
        print(json.dumps({"template_sha256": digest, "pin_timing_s": doc["pin_timing_s"]}, sort_keys=True))
        return 0
    rec = run(Path(a.template), a.template_sha256)
    print(json.dumps({"pass": rec["pass"], "verdict": rec["verdict"]}, sort_keys=True))
    return 0 if rec["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
