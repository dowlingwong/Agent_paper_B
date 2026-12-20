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


def test_billing_reads_the_unit_acquisition_and_release(tmp_path):
    j = tmp_path / "lane_journal.jsonl"
    rows = [{"event": "binding", "at": 1.0}, {"event": "acquisition", "unit_id": "u", "uuid": "GPU-x", "at": 10.0},
            {"event": "acquisition", "unit_id": "v", "at": 11.0},
            {"event": "release", "unit_id": "u", "by": "containment_settlement", "at": 130.5}]
    j.write_text("".join(json.dumps(r) + "\n" for r in rows))
    b = P._billing(j, "u")
    assert b == {"acquisition_at": 10.0, "release_at": 130.5, "uuid": "GPU-x", "release_by": "containment_settlement",
                 "card_seconds": 120.5}


def test_verdict_all_pass_and_single_failures():
    plan = SimpleNamespace(F=1000.0)
    rec = {"alone": "in_job", "production_refusal": "proof-mode plan ...",
           "settlement": {"ok": True, "reason": "deadline", "within_R": True,
                          "termination": {"term_at": 1000.05, "confirmed_at": 1003.3, "empty": True,
                                          "cgroup": {"kill_ok": True, "empty": True}},
                          "drain": {"ok": True, "done_at": 1006.0}, "release": {"ok": True, "done_at": 1007.0},
                          "armings": {"external": "disabled", "in_job": {}}},
           "hold": {"cuda_ok": True, "ready_at": 950.0, "memory_allocated_after_clear": 0, "failing_workload_rc": 3,
                    "pid": 5, "sid": 5, "tree": {"daemon": 7, "daemon_sid": 6}},
           "post_probe": {"row": {"processes": 0, "contexts": 0, "excess_memory_bytes": 0, "utilization": 0}},
           "leases_left": [], "billing": {"release_at": 1007.0, "card_seconds": 70.0},
           "alive_after_settlement": {"child": False, "hold_service": False}}
    v = P.verdict(rec, plan)
    assert all(v.values()), v
    bad = json.loads(json.dumps(rec))
    bad["post_probe"]["row"]["processes"] = 1
    assert P.verdict(bad, plan)["card_idle_after"] is False
    bad = json.loads(json.dumps(rec))
    bad["settlement"]["termination"]["term_at"] = 1002.0
    assert P.verdict(bad, plan)["term_at_F"] is False
    bad = json.loads(json.dumps(rec))
    bad["hold"]["ready_at"] = 1001.0
    assert P.verdict(bad, plan)["cuda_context_held"] is False
