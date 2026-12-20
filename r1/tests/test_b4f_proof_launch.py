"""§4F GPU containment proof launcher and hold service (compute/20261219-75 add. 105): Mac-side tests.

The Ada run itself (lane binder, card, lease, CUDA) is the proof; here: the render pins and refusals, the
template digest gate, the hold service with a stub ``torch`` (readiness, hostile tree, workload failure,
CUDA failure = no readiness), the billing read of the lane journal and the verdict.
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import b4f_proof_launch as P  # noqa: E402

from r1.c3 import b4f_containment as C  # noqa: E402

TORCH_OK = r'''
__version__ = "2.6.0+stub"
class _V: cuda = "12.4"
version = _V()
class _T:
    def __init__(self, n): self.n = n
    def sum(self): return _T(self.n * (self.n - 1) // 2)
    def __eq__(self, other): return _B(self.n == other)
    def zero_(self): return self
class _B:
    def __init__(self, v): self.v = v
    def item(self): return self.v
class _P:
    name = "Stub GPU"; uuid = "stub-uuid"; total_memory = 1 << 30
class cuda:
    @staticmethod
    def is_available(): return True
    @staticmethod
    def device_count(): return 1
    @staticmethod
    def init(): pass
    @staticmethod
    def get_device_properties(d): return _P()
    @staticmethod
    def synchronize(d=None): pass
    @staticmethod
    def empty_cache(): pass
    @staticmethod
    def memory_allocated(d=None): return 0
    @staticmethod
    def memory_reserved(d=None): return 0
    @staticmethod
    def get_device_capability(d=None): return (8, 9)
def device(kind, idx): return (kind, idx)
float32 = "f32"
def arange(n, dtype=None, device=None): return _T(n)
'''
TORCH_FAIL = "class cuda:\n    @staticmethod\n    def is_available(): return False\n__version__ = 'x'\n"


def _fake_venv(tmp: Path) -> Path:
    venv = tmp / "venv"
    (venv / "bin").mkdir(parents=True)
    os.symlink(sys.executable, venv / "bin" / "python")
    site = venv / "lib" / "python3.12" / "site-packages"
    site.mkdir(parents=True)
    (site / "pkg.py").write_text("x = 1\n")
    return venv


def _render(tmp: Path, **kw):
    args = dict(proof=1, span="control_120", alone="in_job", lane_id="proof-01-t95-injob", unit_id="proof-01",
                proof_root=tmp / "p1", code_root=REPO, wrapper_python=Path(sys.executable),
                venv=_fake_venv(tmp))
    args.update(kw)
    return P.render(**args)


def test_render_binds_pins_and_is_deterministic(tmp_path):
    doc, digest = _render(tmp_path)
    tpl = doc["template"]
    assert tpl["plan"]["span"] == "control_120" and tpl["plan"]["T"] == 95.0 and tpl["plan"]["R"] == 120.0
    assert tpl["plan"]["disabled_path"] == "external" and tpl["plan"]["lane_cgroup"] is True
    assert tpl["plan"]["job_argv"][-1] == "--containment-proof"
    assert tpl["plan"]["release_argv"][-4:] == ["--lane-id", "proof-01-t95-injob", "--unit-id", "proof-01"]
    spec = tpl["launch_config"]["lane_services"][0]
    assert spec["argv"][1:4] == ["-B", "-m", "b4f_proof_hold"] and spec["ready_path"] == "/ready"
    assert len(spec["trees_sha256"]) == 2 and spec["exe_sha256"]
    assert set(tpl["code_manifest"]) == set(P.MANIFEST_PATHS)
    assert "plan_sha256" not in tpl["launch_config"]["containment"]
    assert digest == P._sha(C._canon(tpl))
    doc2, digest2 = P.render(proof=1, span="control_120", alone="in_job", lane_id="proof-01-t95-injob",
                             unit_id="proof-01", proof_root=tmp_path / "p1", code_root=REPO,
                             wrapper_python=Path(sys.executable), venv=tmp_path / "venv")
    assert digest2 == digest


@pytest.mark.parametrize("kw,msg", [({"lane_id": "lane-01"}, "proof-"), ({"span": "t27"}, "span"),
                                    ({"alone": "both"}, "alone")])
def test_render_refuses(tmp_path, kw, msg):
    with pytest.raises(P.ProofLaunchError, match=msg):
        _render(tmp_path, **kw)


def test_render_refuses_wrong_runtime_digest_and_existing_root(tmp_path):
    with pytest.raises(P.ProofLaunchError, match="S2a"):
        _render(tmp_path, expect_site_sha256="0" * 64)
    (tmp_path / "q").mkdir()
    with pytest.raises(P.ProofLaunchError, match="exists already"):
        P.render(proof=2, span="short_364", alone="external", lane_id="proof-02", unit_id="u",
                 proof_root=tmp_path / "q", code_root=REPO, wrapper_python=Path(sys.executable),
                 venv=_fake_venv(tmp_path / "v2"))


def test_run_refuses_a_template_that_is_not_the_receipted_one(tmp_path):
    doc, digest = _render(tmp_path)
    t = tmp_path / "template.json"
    t.write_text(json.dumps(doc))
    with pytest.raises(P.ProofLaunchError, match="not the receipted"):
        P.run(t, "f" * 64)
    assert not (tmp_path / "p1").exists()  # nothing created


def _hold(tmp: Path, torch_src: str, port: int):
    stub = tmp / "stub"
    stub.mkdir()
    (stub / "torch.py").write_text(torch_src)
    rec = tmp / "hold.json"
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    env.update(PYTHONPATH=f"{REPO / 'tools' / 'b4f_proof_hold'}{os.pathsep}{stub}", PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.Popen([sys.executable, "-B", "-m", "b4f_proof_hold", "--port", str(port), "--record", str(rec)],
                            env=env, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return proc, rec


def _kill_tree(rec: dict, proc) -> None:
    pids = [proc.pid] + [v for k, v in (rec.get("tree") or {}).items() if k in
                         ("child", "grandchild", "daemon", "failing_workload")]
    for pid in pids:
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
    proc.wait(5)


def test_hold_service_ready_hostile_tree_and_workload_failure(tmp_path):
    port = 18190 + os.getpid() % 50
    proc, recp = _hold(tmp_path, TORCH_OK, port)
    rec = {}
    try:
        body = None
        end = time.time() + 20
        while time.time() < end and body is None:
            try:
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # loopback, no proxy
                with opener.open(f"http://127.0.0.1:{port}/ready", timeout=1) as r:
                    assert r.status == 200
                    body = json.loads(r.read())
            except OSError:
                time.sleep(0.1)
        assert body and body["cuda_ok"] is True and body["memory_allocated_after_clear"] == 0
        proc.send_signal(signal.SIGTERM)  # TERM-resistant
        end = time.time() + 6
        while time.time() < end:
            rec = json.loads(recp.read_text())
            if "failing_workload_rc" in rec:
                break
            time.sleep(0.1)
        assert proc.poll() is None
        assert rec["failing_workload_rc"] == 3 and rec["ready_at"] >= rec["context_at"]
        tree = rec["tree"]
        assert tree["daemon_sid"] not in (rec["sid"], rec["pid"])  # re-sessioned orphan (own session)
        for k in ("child", "grandchild", "daemon"):
            os.kill(tree[k], 0)  # alive
    finally:
        _kill_tree(rec, proc)


def test_hold_service_cuda_failure_is_not_ready(tmp_path):
    port = 18240 + os.getpid() % 50
    proc, recp = _hold(tmp_path, TORCH_FAIL, port)
    assert proc.wait(20) == 2
    rec = json.loads(recp.read_text())
    assert rec["cuda_ok"] is False and "is_available" in rec["error"] and "ready_at" not in rec


def test_billing_from_the_c8_marker_to_the_release(tmp_path):
    """Add. 108 E: billing starts at this unit's C8 marker (before the lease and the service start)."""
    j = tmp_path / "lane_journal.jsonl"
    rows = [{"event": "binding", "at": 1.0}, {"event": "acquisition", "unit_id": "u", "uuid": "GPU-x", "at": 10.0},
            {"event": "acquisition", "unit_id": "v", "at": 11.0},
            {"event": "release", "unit_id": "u", "by": "containment_settlement", "at": 130.5}]
    j.write_text("".join(json.dumps(r) + "\n" for r in rows))
    m = tmp_path / "proof-01"
    m.write_text(json.dumps({"lane_id": "proof-01", "uuid": "GPU-x", "unit_id": "u", "at": 4.25}) + "\n")
    b = P._billing(j, "u", m)
    assert b == {"acquisition_at": 10.0, "release_at": 130.5, "uuid": "GPU-x", "release_by": "containment_settlement",
                 "marker_lines": 1, "marker_at": 4.25, "marker_uuid": "GPU-x", "service_start_s": 5.75,
                 "card_seconds": 126.25}
    nomark = P._billing(j, "u", tmp_path / "absent")
    assert "card_seconds" not in nomark and nomark["marker_at"] is None and "marker_error" in nomark


U = "GPU-0b6c3e1a-1111-2222-3333-444455556666"


def passing_record(alone: str = "in_job"):
    """A complete add. 108 receipt that passes every verdict item (plan t0 900, F 999, hard_end 1020, R 120)."""
    other = P.OTHER[alone]
    plan = SimpleNamespace(t0=900.0, F=999.0, hard_end=1020.0, R=120.0)
    members = {k: {"pid": i, "recorded": "77", "now": "77", "alive": True, "gone": False}
               for i, k in enumerate(P.HOLD_MEMBERS, start=5)}
    act = {"path": other, "processes": []}
    if alone == "in_job":
        act["scope"] = {"unit": "b4f-lane-0123456789abcdef.scope", "rc": 0, "ActiveState": "inactive",
                        "LoadState": "not-found"}
    rec = {"alone": alone, "production_refusal": P.PRODUCTION_REFUSAL,
           "settlement": {"ok": True, "reason": "deadline", "within_R": True, "path": alone,
                          "termination": {"term_at": 999.05, "confirmed_at": 1002.3, "empty": True,
                                          "cgroup": {"kill_ok": True, "empty": True, "kill_at": 1002.06}},
                          "drain": {"ok": True, "done_at": 1005.0},
                          "release": {"ok": True, "done_at": 1006.0, "claimed_by": alone},
                          "armings": {other: "disabled", alone: {}}},
           "hold": {"cuda_ok": True, "ready_at": 950.0, "memory_allocated_after_clear": 0, "failing_workload_rc": 3,
                    "pid": 5, "start": "77", "sid": 5, "cuda_visible_devices": U, "device_uuid": U[4:],
                    "tree": {"daemon": 8, "daemon_sid": 9}},
           "pre_F": {"members": members, "alive_checked_at": 994.1,
                     "probe": {"started_at": 994.2, "finished_at": 995.6, "uuid": U,
                               "row": {"uuid": U, "mapping_verified": True, "processes": 1, "contexts": 1,
                                       "excess_memory_bytes": 300, "leases": 1, "utilization": 0}},
                     "other_path": act},
           "bound_uuid": U,
           "services": {"uuid": U, "unit_id": "proof-01", "rows": [{"name": "proofhold", "pid": 5,
                                                                   "start_identity": "linux:boot:77"}]},
           "post_probe": {"uuid": U, "row": {"uuid": U, "processes": 0, "contexts": 0, "excess_memory_bytes": 0,
                                              "utilization": 0}},
           "leases_left": [],
           "billing": {"uuid": U, "marker_uuid": U, "marker_lines": 1, "marker_at": 930.0, "acquisition_at": 948.0,
                       "release_at": 1006.0, "card_seconds": 76.0},
           "alive_after_settlement": {k: False for k in P.HOLD_MEMBERS + ("failing_workload",)
                                      + (("proof_job",) if alone == "in_job" else ())},
           "inert": {"run_dir_names": ["admitted.json", f"armed.{alone}.json", "plan.json", "release.claim",
                                       "release.json", f"settled.{alone}.json"],
                     "other_records_present": [], "release": {"ok": True, "claimed_by": alone},
                     "claim": {"path": alone, "pid": 1}, "other_path_after": act}}
    return rec, plan


def _mut(rec, path, value):
    bad = json.loads(json.dumps(rec))
    d = bad
    for k in path[:-1]:
        d = d[k]
    if value is KeyError:
        del d[path[-1]]
    else:
        d[path[-1]] = value
    return bad


@pytest.mark.parametrize("alone", ["in_job", "external"])
def test_verdict_all_pass(alone):
    rec, plan = passing_record(alone)
    v = P.verdict(rec, plan)
    assert all(v.values()), v
    for k in ("hold_tree_alive_before_F", "card_busy_before_F", "hold_on_billed_card", "other_path_inert"):
        assert k in v
    assert "other_path_untouched" not in v  # replaced by the observed item


MUTATIONS = [
    # the original checks
    (("post_probe", "row", "processes"), 1, "card_idle_after"),
    (("settlement", "termination", "term_at"), 1001.0, "term_at_F"),
    (("hold", "ready_at"), 1000.0, "cuda_context_held"),
    # A: the context and the tree alive just before F; the card busy before F
    (("pre_F", "members", "daemon", "alive"), False, "hold_tree_alive_before_F"),
    (("pre_F", "members", "grandchild"), KeyError, "hold_tree_alive_before_F"),
    (("pre_F", "alive_checked_at"), 999.5, "hold_tree_alive_before_F"),
    (("pre_F", "alive_checked_at"), 980.0, "hold_tree_alive_before_F"),
    (("pre_F", "probe", "row", "processes"), 0, "card_busy_before_F"),
    (("pre_F", "probe", "row", "contexts"), 0, "card_busy_before_F"),
    (("pre_F", "probe", "row", "mapping_verified"), False, "card_busy_before_F"),
    (("pre_F", "probe", "finished_at"), 1002.5, "card_busy_before_F"),
    (("pre_F", "probe"), {"error": "x"}, ("card_busy_before_F", "hold_on_billed_card")),
    (("alive_after_settlement", "daemon"), True, "nothing_alive_after"),
    (("alive_after_settlement", "failing_workload"), KeyError, "nothing_alive_after"),
    # B: the disabled path observed inert
    (("inert", "other_records_present"), ["armed.external.json"], "other_path_inert"),
    (("inert", "release", "claimed_by"), "external", "other_path_inert"),
    (("inert", "release", "adopted_by"), "in_job", "other_path_inert"),
    (("inert", "claim", "path"), "external", "other_path_inert"),
    (("settlement", "path"), "external", "other_path_inert"),
    (("settlement", "release", "adopted_by"), "in_job", "other_path_inert"),
    (("pre_F", "other_path", "processes"), [{"pid": 4}], "other_path_inert"),
    (("inert", "other_path_after", "processes"), [{"pid": 4}], "other_path_inert"),
    (("pre_F", "other_path", "scope", "ActiveState"), "active", "other_path_inert"),
    (("inert", "other_path_after", "scope", "rc"), 1, "other_path_inert"),
    (("inert", "run_dir_names"), KeyError, "other_path_inert"),
    # C: the specific refusal
    (("production_refusal",), "plan digest mismatch", "production_refused"),
    # D: one card everywhere
    (("hold", "cuda_visible_devices"), "GPU-other", "hold_on_billed_card"),
    (("hold", "device_uuid"), "other", "hold_on_billed_card"),
    (("post_probe", "uuid"), "GPU-other", "hold_on_billed_card"),
    (("bound_uuid",), "GPU-other", "hold_on_billed_card"),
    (("billing", "marker_uuid"), "GPU-other", "hold_on_billed_card"),
    (("services", "rows", 0, "pid"), 6, "hold_on_billed_card"),
    (("services", "rows", 0, "start_identity"), "linux:boot:78", "hold_on_billed_card"),
    (("services", "uuid"), "GPU-other", "hold_on_billed_card"),
    # E: billing from the marker, inside [t0, hard_end], <= R
    (("billing", "marker_at"), 100.0, "billed"),
    (("billing", "release_at"), 1021.0, "billed"),
    (("billing", "marker_lines"), 2, "billed"),
    (("billing", "card_seconds"), 60.0, "billed"),
    (("billing", "marker_at"), KeyError, "billed"),
]


@pytest.mark.parametrize("path,value,item", MUTATIONS, ids=[f"{m[2]}:{'.'.join(map(str, m[0]))}" for m in MUTATIONS])
def test_verdict_single_failures(path, value, item):
    rec, plan = passing_record("in_job")
    items = item if isinstance(item, tuple) else (item,)
    v = P.verdict(_mut(rec, path, value), plan)
    assert sorted(k for k, ok in v.items() if not ok) == sorted(items)


def test_verdict_external_alone_mutations():
    rec, plan = passing_record("external")
    assert P.verdict(_mut(rec, ("inert", "other_records_present"), ["armed.in_job.json"]), plan)["other_path_inert"] is False
    bad = _mut(rec, ("pre_F", "other_path", "processes"), [{"pid": 3, "argv": ["b4f_injob_sentinel.py"]}])
    assert P.verdict(bad, plan)["other_path_inert"] is False
    # an external proof has no proof_job pid of the launcher's own to require (the watchdog spawns the job)
    assert "proof_job" not in rec["alive_after_settlement"] and all(P.verdict(rec, plan).values())


def test_hold_identity_format_matches_the_hold_record():
    """Add. 108 A: the hold records the raw /proc starttime; the launcher compares in that format."""
    sys.path.insert(0, str(REPO / "tools" / "b4f_proof_hold"))
    import b4f_proof_hold.__main__ as H
    raw = H._start_identity(os.getpid())
    if not os.path.isdir("/proc/self"):
        assert raw is None and P._member_state(os.getpid(), raw)["alive"] is False  # fail closed off Linux
        pytest.skip("Linux /proc format check (Ada)")
    assert raw is not None and P._hold_ident_now(os.getpid()) == raw
    assert P._member_state(os.getpid(), raw) == {"pid": os.getpid(), "recorded": raw, "now": raw, "alive": True,
                                                 "gone": False}


def _sleeper(*extra):
    return subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", *extra],
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class _Binder:
    def __init__(self, u): self.u = u
    def bound(self): return self.u


def _no_ps_here() -> bool:
    if os.path.isdir("/proc/self"):
        return False
    try:
        subprocess.run(["ps", "-o", "pid="], capture_output=True, timeout=10)
        return False
    except OSError:
        return True


NO_PS = _no_ps_here()


def test_path_processes_unknown_is_never_none_found(monkeypatch):
    if os.path.isdir("/proc/self"):
        pytest.skip("Linux reads /proc directly")

    def refuse(*a, **k):
        raise PermissionError(1, "Operation not permitted", "ps")
    monkeypatch.setattr(P.subprocess, "run", refuse)
    got = P._path_processes("d" * 64, "external")
    assert got and "error" in got[0]


def test_pre_F_observation_live_members_and_probe(tmp_path, monkeypatch):
    if NO_PS:  # this sandbox refuses ps; the process scan itself is covered on Ada (and by the test above)
        monkeypatch.setattr(P, "_path_processes", lambda digest, path: [])
    procs = [_sleeper() for _ in range(5)]
    try:
        ident = {p.pid: P._hold_ident_now(p.pid) for p in procs}
        hold = {"pid": procs[0].pid, "start": ident[procs[0].pid],
                "tree": {"child": procs[1].pid, "grandchild": procs[2].pid, "daemon": procs[3].pid,
                         "failing_workload": procs[4].pid, "daemon_sid": 1,
                         "identities": {k: ident[procs[i].pid] for i, k in
                                        enumerate(("child", "grandchild", "daemon", "failing_workload"), start=1)}}}
        (tmp_path / "hold.json").write_text(json.dumps(hold))
        row = {"uuid": U, "mapping_verified": True, "processes": 1, "contexts": 1}
        F = time.time() + PRE + 0.6
        obs = P.pre_F_observation(F=F, hold_path=tmp_path / "hold.json", binder=_Binder(U),
                                  probe_factory=lambda: (lambda: {U: row}), settled_path=tmp_path / "settled.in_job.json",
                                  alone="in_job", digest="d" * 64)
        assert F - P.PRE_F_S - 0.05 <= obs["alive_checked_at"] < F
        assert set(obs["members"]) == set(P.HOLD_MEMBERS)  # the workload is not required alive
        assert all(m["alive"] for m in obs["members"].values()), obs["members"]
        assert obs["probe"]["row"] == row and obs["probe"]["uuid"] == U and obs["bound_uuid"] == U
        assert obs["other_path"]["processes"] == []
        procs[3].kill()
        procs[3].wait(5)
        obs2 = P.pre_F_observation(F=time.time() - 1, hold_path=tmp_path / "hold.json", binder=_Binder(U),
                                   probe_factory=lambda: (lambda: {U: row}), settled_path=tmp_path / "x",
                                   alone="external", digest="d" * 64)
        assert obs2["members"]["daemon"]["alive"] is False and obs2["members"]["daemon"]["gone"] is True
        assert obs2["members"]["child"]["alive"] is True
    finally:
        for p in procs:
            p.kill()
            p.wait(5)


PRE = P.PRE_F_S


def test_pre_F_observation_returns_at_once_after_an_early_settlement(tmp_path, monkeypatch):
    if NO_PS:
        monkeypatch.setattr(P, "_path_processes", lambda digest, path: [])
    (tmp_path / "settled.in_job.json").write_text("{}")
    t = time.time()
    obs = P.pre_F_observation(F=t + 600, hold_path=tmp_path / "absent.json", binder=_Binder(None),
                              probe_factory=lambda: (lambda: {}), settled_path=tmp_path / "settled.in_job.json",
                              alone="in_job", digest="d" * 64)
    assert time.time() - t < 5 and obs["settled_already"] is True and obs["members"] == {} and "hold_error" in obs


def test_path_processes_sees_the_disabled_paths_process():
    if NO_PS:
        pytest.skip("ps refused in this sandbox; /proc scan runs on Ada")
    d = "e" * 64
    p = _sleeper("/x/tools/b4f_containment_watchdog.py", "/run", d)
    try:
        time.sleep(0.3)
        assert [x["pid"] for x in P._path_processes(d, "external")] == [p.pid]
        assert P._path_processes("f" * 64, "external") == []
        assert P._path_processes(d, "in_job") == []
    finally:
        p.kill()
        p.wait(5)


def test_inert_record_lists_the_run_dir_and_the_release(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    for n in ("plan.json", "armed.in_job.json", "settled.in_job.json"):
        (run / n).write_text("{}")
    (run / "release.json").write_text(json.dumps({"ok": True, "claimed_by": "in_job"}))
    (run / "release.claim").write_text(json.dumps({"path": "in_job"}))
    r = P.inert_record(run, "in_job")
    assert r["other_records_present"] == [] and r["release"]["claimed_by"] == "in_job" and r["claim"]["path"] == "in_job"
    for n in ("armed.external.json", "launch.external.json", "release.takeover"):
        (run / n).write_text("{}")
    assert P.inert_record(run, "in_job")["other_records_present"] == ["armed.external.json", "release.takeover",
                                                                    "launch.external.json"]
    assert P.inert_record(run, "external")["other_records_present"] == ["armed.in_job.json", "settled.in_job.json",
                                                                      "release.takeover"]


def test_lane_root_created_once_c2_safe_and_the_binder_locks(tmp_path):
    """Proof-1 STOP option (a): the launcher creates the proof lane's run root; first_k stays admissible."""
    from r1.c3 import b4f_lane_launch as LL
    lanes, reg = tmp_path / "lanes", tmp_path / "leases"
    lanes.mkdir(mode=0o700)
    reg.mkdir()
    lid = "proof-01b-t95-injob"
    binder = LL.production_binder(lid, lanes_parent=lanes, registry=reg)
    with pytest.raises(ValueError, match="lane run root missing"):  # the proof-1 failure, reproduced
        with binder.locked():
            pass
    root = P.lane_root_precheck(lid, lanes_parent=lanes, registry=reg)
    made = P.make_lane_root(lid, lanes_parent=lanes, registry=reg)
    assert made["path"] == str(root) == str(lanes / lid) and made["mode"] == "0o700"
    assert made["durable_starts_after"] == []  # the root itself is not start evidence (C2)
    with binder.locked():  # the binder now finds its run root
        assert binder.bound() is None  # before K: nothing bound, first_k admissible
    with pytest.raises(P.ProofLaunchError, match="used once"):
        P.lane_root_precheck(lid, lanes_parent=lanes, registry=reg)
    with pytest.raises(FileExistsError):
        P.make_lane_root(lid, lanes_parent=lanes, registry=reg)


@pytest.mark.parametrize("evidence", ["marker", "lease", "prefix"])
def test_lane_root_precheck_refuses_start_evidence_before_any_write(tmp_path, evidence):
    lanes, reg = tmp_path / "lanes", tmp_path / "leases"
    lanes.mkdir()
    reg.mkdir()
    lid = "proof-02b-t95-external"
    if evidence == "marker":
        (tmp_path / "lane-markers").mkdir()
        (tmp_path / "lane-markers" / lid).write_text("{}\n")
    elif evidence == "lease":
        (reg / f"GPU-x.{lid}").write_text("{}")
    else:
        (lanes / f"{lid}-old").mkdir()
    with pytest.raises(P.ProofLaunchError, match="start evidence"):
        P.lane_root_precheck(lid, lanes_parent=lanes, registry=reg)
    assert not (lanes / lid).exists()


def test_lane_root_precheck_refuses_a_missing_lanes_parent(tmp_path):
    reg = tmp_path / "leases"
    reg.mkdir()
    with pytest.raises(P.ProofLaunchError, match="lanes parent"):
        P.lane_root_precheck("proof-03b", lanes_parent=tmp_path / "nope", registry=reg)


def test_run_rechecks_the_proof_prefix_before_any_write(tmp_path):
    """Add. 108 F: a receipted template whose lane id is not in the proof- space is refused by run()."""
    doc, _ = _render(tmp_path)
    tpl = doc["template"]
    tpl["launch_config"]["lane_id"] = "lane-5"
    t = tmp_path / "template.json"
    t.write_text(json.dumps(doc))
    with pytest.raises(P.ProofLaunchError, match="proof-"):
        P.run(t, P._sha(C._canon(tpl)))
    tpl["launch_config"]["lane_id"] = "proof-01-t95-injob"
    tpl["alone"] = "external"  # plan disables external: disagree
    t.write_text(json.dumps(doc))
    with pytest.raises(P.ProofLaunchError, match="disagree"):
        P.run(t, P._sha(C._canon(tpl)))
    assert not (tmp_path / "p1").exists()
