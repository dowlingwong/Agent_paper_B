#!/usr/bin/env python3
"""§4F ladder bounds A, S and delta measured on the host it runs on (compute/20261219-75 add. 129 item 1;
Science ladder r4 item 1). CPU only: no GPU, no lease, no card, loopback only. Writes only under OUTDIR.

    b4f_ladder_measure.py settle  OUTDIR [--n 100] [--units 5]
    b4f_ladder_measure.py delta   OUTDIR [--n 10] [--child 5]
    b4f_ladder_measure.py audit   OUTDIR --harness ROOT --tasks t1,t2 [--reps 5] [--cache-map JSON]
    b4f_ladder_measure.py summarize OUTDIR

* **S** (durable settlement): (a) the fsynced write set of one settlement (unit terminal, settlement, two
  journal appends, the budget-guard state) n times; (b) the real independent controller over real unit
  processes (``r1.tests.b4f_unit_stub`` ok mode): from the unit's ``audit_complete`` journal record to the
  controller's ``span_closed`` record (settlement written and journaled, start settled, finalization).
* **delta** (detection + interruption, confirmed): the real ``Controller.supervise`` against a stalled
  loopback endpoint (a unit whose request never returns and which ignores SIGTERM: KILL escalation), and a
  unit whose leader exits on SIGTERM while a child ignores it (process-group confirmation). delta = exit and
  empty group confirmed minus the crossed deadline.
* **A** (audit elapsed per start): the production audit path for each task: ``verify_harness_tree``,
  ``production_audit_environment_probe``, then 5 x 10 fits through ``d3.audit.audit_config`` with the
  pinned ``production_audit_runner`` (``r1.c3.audit.run_config``, ``b4f_audit_cache_stager`` re-checking
  the data cache after every seed), each fit charged first through a durable ``B4FAuditGuard``, as
  ``b4f_executor.audit_executor.run_fit`` does. The configuration is the node's own editable files (the
  start configuration); a fresh cache per repetition forces 50 real fits.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import resource
import signal
import socket
import statistics
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from r1.c3 import b4f_controller as BC  # noqa: E402
from r1.c3 import b4f_durable as D  # noqa: E402
from r1.c3 import b4f_guards as G  # noqa: E402
from r1.c3 import b4f_ladder as L  # noqa: E402
from r1.c3 import b4f_roster as R  # noqa: E402

SCHEMA_PART = "b4f_ladder_measure_part/v1"


def _host() -> dict:
    return {"hostname": socket.gethostname(), "platform": platform.platform(), "python": sys.version.split()[0],
            "executable": sys.executable, "cpu_count": os.cpu_count(),
            "loadavg": list(os.getloadavg()) if hasattr(os, "getloadavg") else None,
            "time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def _write(out: Path, name: str, doc: dict) -> None:
    D.atomic_json_durable(out / f"{name}.json", {"schema": SCHEMA_PART, "part": name, "host": _host(), **doc})


def _stats(xs):
    xs = sorted(float(x) for x in xs)
    if not xs:
        return {"n": 0}
    return {"n": len(xs), "min": round(xs[0], 6), "median": round(statistics.median(xs), 6),
            "p95": round(xs[min(len(xs) - 1, int(0.95 * len(xs)))], 6), "max": round(xs[-1], 6)}


def _env():
    return {"PYTHONPATH": str(REPO), "PYTHONDONTWRITEBYTECODE": "1"}


def _stub(root, cid, mode, *extra):
    return [sys.executable, "-B", "-m", "r1.tests.b4f_unit_stub", str(root), cid, mode, *map(str, extra)]


# ====================================================================== S
def cmd_settle(out: Path, n: int, units: int) -> dict:
    d = out / "settle"
    d.mkdir(parents=True, exist_ok=True)
    doc = {"unit_id": "u", "status": "complete", "evidence": {"terminal_seals": {a: "0" * 64 for a in "KPLX"},
                                                             "pad": "x" * 20000}}
    guard = G.B4FBudgetGuard(d / "budget_state.json")
    for i in range(40):     # a realistic state size: settled units and events
        guard.state["units"].append({"unit_id": f"u{i}", "charged_card_seconds": 30604.0, "evidence": {"x": "y" * 400}})
        guard.state["events"].append({"at": "t", "event": "settled", "unit_id": f"u{i}"})
    log = D.DurableLog(d / "j.jsonl", name="s")
    write_set = []
    for i in range(n):
        t = time.perf_counter()
        D.atomic_json_durable(d / "terminal.json", doc)
        D.atomic_json_durable(d / "settlement.json", doc)
        log.append("settlement", i=i)
        log.append("finalized", i=i)
        guard._save()
        write_set.append(time.perf_counter() - t)
    # the real controller over real unit processes
    roster = R.build_roster(n=14)
    cids = [r["campaign_id"] for r in sorted(roster["starts"], key=lambda r: r["order"])]
    ctl_runs = []
    for k in range(units):
        root = d / f"ctl-{k}"
        ctl = BC.Controller(root, roster)
        ctl.begin_span(0)
        far = L.make_ladder(time.time(), 30579.0, 30604.0)
        res = ctl.supervise(cids[0], _stub(root, cids[0], "ok"), far, env=_env())
        closed = ctl.close_span(0)
        unit = D.DurableLog(ctl.start_root(cids[0]) / "unit.jsonl", name=BC.UNIT_LOG).read()["records"]
        t_audit = next(r["t"] for r in unit if r["event"] == "audit_complete")
        t_settle = next(r["t"] for r in unit if r["event"] == "settlement")
        recs = ctl.log.read()["records"]
        t_closed = next(r["t"] for r in recs if r["event"] == "span_closed")
        ctl_runs.append({"returncode": res["returncode"], "valid": closed["valid"],
                         "settlement_write_s": round(t_settle - t_audit, 6),
                         "audit_complete_to_span_closed_s": round(t_closed - t_audit, 6),
                         "finalized": cids[0] in ctl.state()["finalized"]})
    S_values = [r["audit_complete_to_span_closed_s"] for r in ctl_runs]
    result = {"write_set_s": _stats(write_set), "controller_runs": ctl_runs,
              "controller_S_s": _stats(S_values),
              "max_s": max(max(write_set), max(S_values) if S_values else 0.0),
              "dir": str(d)}
    _write(out, "settle", result)
    return result


# ====================================================================== delta
class _SilentServer:
    """Loopback endpoint that accepts and never answers (a hung proposer or sidecar request)."""

    def __init__(self):
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(16)
        self.port = self.sock.getsockname()[1]
        self.conns = []
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            while True:
                conn, _ = self.sock.accept()
                self.conns.append(conn)
        except OSError:
            pass

    def close(self):
        for c in self.conns:
            c.close()
        self.sock.close()


def _delta_once(root: Path, mode: str, port: int | None) -> dict:
    roster = R.build_roster(n=14)
    cids = [r["campaign_id"] for r in sorted(roster["starts"], key=lambda r: r["order"])]
    ctl = BC.Controller(root, roster)
    released = []
    now = time.time()
    lad = L.Ladder(t0=now, T=60.0, R=85.0, t_acq=now, bounds=L.PROVISIONAL, F=now + 64.0,
                   hard_end=now + 85.0, audit_deadline=now + 40.0, search_deadline=now + 2.0)
    ctl.begin_span(0)
    extra = (port,) if port is not None else ()
    res = ctl.supervise(cids[0], _stub(root, cids[0], mode, *extra), lad, env=_env(),
                        release=lambda cid, cause: (released.append((cid, cause)), {"released": True})[1])
    ctl.close_span(0)
    st = ctl.state()
    pids_file = root / "child.pid"
    child_gone = None
    if pids_file.is_file():
        pid = int(pids_file.read_text().strip())
        try:
            os.kill(pid, 0)
            child_gone = False
        except ProcessLookupError:
            child_gone = True
        except PermissionError:
            child_gone = False
    return {"mode": mode, "returncode": res["returncode"], "verdict": res["verdict"],
            "delta_s": res.get("delta_measured_s"), "kill": res.get("kill"),
            "release_calls": len(released), "cut_first_cause": st["cut"].get(cids[0], {}).get("first_cause"),
            "campaign_stopped": st["campaign_stopped"], "term_ignoring_child_gone": child_gone}


def cmd_delta(out: Path, n: int, child: int) -> dict:
    d = out / "delta"
    d.mkdir(parents=True, exist_ok=True)
    server = _SilentServer()
    runs = []
    try:
        for k in range(n):
            runs.append(_delta_once(d / f"hung-{k}", "hung_request", server.port))
        for k in range(child):
            runs.append(_delta_once(d / f"child-{k}", "term_ignoring_child", None))
    finally:
        server.close()
    deltas = [r["delta_s"] for r in runs if r["delta_s"] is not None]
    ok = all(r["kill"] and r["kill"].get("group_empty_confirmed") for r in runs) and \
        all(r["term_ignoring_child_gone"] in (None, True) for r in runs) and \
        all(r["release_calls"] == 1 for r in runs)
    result = {"runs": runs, "delta_s": _stats(deltas), "max_s": max(deltas) if deltas else None,
              "all_groups_empty_and_released_once": ok, "provisional_delta_s": L.DELTA_PROVISIONAL_S}
    _write(out, "delta", result)
    return result


# ====================================================================== A
def _node_files(harness: Path, task: str) -> dict:
    from r1.harness import import_harness
    import_harness()
    from autoresearch.nodes.registry import load_registered_node
    spec = load_registered_node(task, repo_root=harness)
    return {p: (harness / "nodes" / task / p).read_text(encoding="utf-8") for p in spec.editable_paths}


_PROBE = """import hashlib, importlib.metadata as m, json, os, sys
p={}
for d in m.distributions():
 n=(d.metadata.get('Name') or '').lower().replace('_','-')
 if not n or n in p: raise ValueError('duplicate or missing package name')
 p[n]=d.version
v={n:m.version(n) for n in ('scikit-learn','numpy','scipy','pandas')}
print(json.dumps({'worker_python':sys.executable,'worker_python_realpath':os.path.realpath(sys.executable),
 'prefix':sys.prefix,'base_prefix':sys.base_prefix,
 'versions':v,'package_list_sha256':hashlib.sha256(json.dumps(p,sort_keys=True,separators=(',',':')).encode()).hexdigest()}))
"""


def _expected_worker() -> dict:
    """The identity r1.c3.audit.worker_runtime compares (same probe code, same PATH lookup of python3).
    D21: the pinned production_audit_runner passes no expected_worker, so run_config compares against {}
    and every fit STOPs; this measurement binds the observed runtime explicitly (disclosed)."""
    import shutil
    import subprocess
    cmd = shutil.which("python3", path=os.environ.get("PATH"))
    obs = json.loads(subprocess.check_output([cmd, "-B", "-c", _PROBE], text=True, timeout=60))
    return {"worker_python": obs["worker_python"], "worker_prefix": obs["prefix"],
            "worker_versions": obs["versions"], "package_list_sha256": obs["package_list_sha256"],
            "observed": obs}


def _measurement_runner(harness: Path, scratch: Path, expected: dict):
    """production_audit_runner with ONE disclosed difference: expected_worker is bound (D21)."""
    from r1.c3 import b4f_executor as X
    from r1.c3.d3 import audit as G6
    inner = G6.harness_runner(scratch, prepare_cache=X.b4f_audit_cache_stager(str(harness)),
                              expected_worker={k: v for k, v in expected.items() if k != "observed"})

    def runner(node, files, seeds):
        X.production_audit_environment_probe()
        os.environ["AR_HARNESS_ROOT"] = str(harness)
        return inner(node, dict(files), [int(s) for s in seeds])
    return runner


def _cpu_children() -> float:
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    return ru.ru_utime + ru.ru_stime


def cmd_audit(out: Path, harness: Path, tasks: list[str], reps: int, cache_map: Path | None) -> dict:
    from r1.c3 import b4f_executor as X
    from r1.c3.d3 import audit as G6
    d = out / "audit"
    d.mkdir(parents=True, exist_ok=True)
    os.environ["B4F_AUDIT_PYTHON"] = sys.executable
    # the node's run command is `python3 ...` from PATH: the audit worker runtime must come first
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin")
    os.environ["B4F_AUDIT_HARNESS_ROOT"] = str(harness)
    scratch = d / "scratch"
    scratch.mkdir(exist_ok=True)
    os.environ["B4F_AUDIT_SCRATCH_ROOT"] = str(scratch)
    declared = json.loads(cache_map.read_text()) if cache_map else None
    expected = _expected_worker()
    runner = _measurement_runner(harness, scratch, expected)
    roster = R.build_roster(n=28, order_rule=R.ORDER_RULE_PAIRED)
    per_task = {}
    for task in tasks:
        row = next(r for r in sorted(roster["starts"], key=lambda r: r["order"]) if r["task"] == task)
        seeds = [int(s) for s in row["audit_seeds"]]
        rec = {"campaign_id": row["campaign_id"], "seeds": seeds, "fits": [], "error": None}
        t0 = time.perf_counter()
        c0 = _cpu_children()
        try:
            ts = time.perf_counter()
            tree = X.verify_harness_tree(harness, data_cache_sha256=declared)
            rec["verify_harness_tree_s"] = round(time.perf_counter() - ts, 6)
            rec["harness"] = {k: tree.get(k) for k in ("commit", "tree", "verified_files", "data_cache_files")}
            ts = time.perf_counter()
            X.production_audit_environment_probe()
            rec["environment_probe_s"] = round(time.perf_counter() - ts, 6)
            files = _node_files(harness, task)
            rec["editable_paths"] = sorted(files)
            guard = G.B4FAuditGuard(d / f"audit_guard_{task}.json")
            uid = row["campaign_id"]
            guard.admit_unit(uid, time.time(), seeds=seeds)
            for rep in range(reps):
                cache = G6.Cache(d / f"cache-{task}-{rep}.jsonl")
                for seed in seeds:
                    tf = time.perf_counter()
                    cf = _cpu_children()
                    guard.charge_fit(uid, cpu_seconds=G.AUDIT_FIT_CEILING_S)
                    runs = G6.audit_config(task, dict(files), (int(seed),), runner, cache)
                    rec["fits"].append({"rep": rep, "seed": seed, "wall_s": round(time.perf_counter() - tf, 6),
                                        "child_cpu_s": round(_cpu_children() - cf, 6),
                                        "metric": float(runs[int(seed)].metric),
                                        "cached": bool(getattr(runs[int(seed)], "cached", False))})
            guard.settle_unit(uid)
        except BaseException as exc:  # noqa: BLE001 - a measurement failure is recorded, not hidden
            rec["error"] = f"{type(exc).__name__}: {exc}"[:2000]
        rec["start_elapsed_s"] = round(time.perf_counter() - t0, 6)
        rec["start_child_cpu_s"] = round(_cpu_children() - c0, 6)
        walls = [f["wall_s"] for f in rec["fits"]]
        rec["fit_wall_s"] = _stats(walls)
        rec["fit_child_cpu_s"] = _stats([f["child_cpu_s"] for f in rec["fits"]])
        rec["complete"] = rec["error"] is None and len(rec["fits"]) == reps * len(seeds) and \
            not any(f["cached"] for f in rec["fits"])
        per_task[task] = rec
        _write(out, f"audit_{task}", rec)
    complete = {t: r for t, r in per_task.items() if r["complete"]}
    result = {"tasks": {t: {k: r.get(k) for k in ("complete", "error", "start_elapsed_s", "start_child_cpu_s",
                                                    "fit_wall_s", "verify_harness_tree_s", "environment_probe_s")}
                        for t, r in per_task.items()},
              "fits_per_start": reps * 10, "expected_worker": expected,
              "deviation": "expected_worker bound to the observed runtime (D21: production passes none)",
              "worst_start_elapsed_s": max((r["start_elapsed_s"] for r in complete.values()), default=None),
              "worst_task": max(complete, key=lambda t: complete[t]["start_elapsed_s"]) if complete else None,
              "max_fit_wall_s": max((r["fit_wall_s"]["max"] for r in complete.values()), default=None),
              "tasks_complete": sorted(complete), "tasks_incomplete": sorted(set(per_task) - set(complete))}
    _write(out, "audit", result)
    return result


# ====================================================================== summary
def cmd_summarize(out: Path) -> dict:
    def part(name):
        p = out / f"{name}.json"
        return json.loads(p.read_text()) if p.is_file() else None
    s, dl, a = part("settle"), part("delta"), part("audit")
    doc = {"schema": L.MEASUREMENT_SCHEMA, "host": _host(),
           "S": {"max_s": s["max_s"] if s else None, "write_set_s": s and s["write_set_s"],
                 "controller_S_s": s and s["controller_S_s"]},
           "delta": {"max_s": dl["max_s"] if dl else None, "stats": dl and dl["delta_s"],
                     "all_groups_empty_and_released_once": dl and dl["all_groups_empty_and_released_once"]},
           "A": {"worst_start_elapsed_s": a["worst_start_elapsed_s"] if a else None,
                 "worst_task": a and a["worst_task"], "max_fit_wall_s": a and a["max_fit_wall_s"],
                 "tasks_complete": a and a["tasks_complete"], "tasks_incomplete": a and a["tasks_incomplete"]}}
    try:
        b = L.bounds_from_measurement(doc)
        doc["bounds"] = {"A_s": b.A_s, "S_s": b.S_s, "delta_s": b.delta_s}
        plans = {"x1.00": (24464.0, 24489.0), "x1.25": (30579.0, 30604.0)}
        doc["ladder_table"] = L.ladder_table(plans, bounds=b)
    except L.LadderError as exc:
        doc["bounds"] = None
        doc["bounds_error"] = str(exc)
    D.atomic_json_durable(out / "measurement.json", doc)
    return doc


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("settle")
    p.add_argument("out")
    p.add_argument("--n", type=int, default=100)
    p.add_argument("--units", type=int, default=5)
    p = sub.add_parser("delta")
    p.add_argument("out")
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--child", type=int, default=5)
    p = sub.add_parser("audit")
    p.add_argument("out")
    p.add_argument("--harness", required=True)
    p.add_argument("--tasks", required=True)
    p.add_argument("--reps", type=int, default=5)
    p.add_argument("--cache-map")
    p = sub.add_parser("summarize")
    p.add_argument("out")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "settle":
        res = cmd_settle(out, a.n, a.units)
    elif a.cmd == "delta":
        res = cmd_delta(out, a.n, a.child)
    elif a.cmd == "audit":
        res = cmd_audit(out, Path(a.harness), [t for t in a.tasks.split(",") if t], a.reps,
                        Path(a.cache_map) if a.cache_map else None)
    else:
        res = cmd_summarize(out)
    print(json.dumps(res, indent=1, default=str)[:4000])
    return 0


if __name__ == "__main__":
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
