"""Compute -45, first start: the memory floor must count what our own running services hold, and nothing else."""
import importlib.util, json, os, subprocess, sys
from pathlib import Path
import pytest
spec = importlib.util.spec_from_file_location("lease_t", Path(os.environ["DEP"]) / "lease_runner.py")
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
pytestmark = pytest.mark.skipif(not Path("/proc/self/stat").exists(), reason="needs /proc")

@pytest.fixture
def root(tmp_path):
    (tmp_path / "service-records").mkdir()
    kids = [subprocess.Popen(["sh", "-c", "sleep 60 & echo $!; wait"], stdout=subprocess.PIPE, text=True) for _ in range(2)]
    below = [int(k.stdout.readline()) for k in kids]
    yield tmp_path, [k.pid for k in kids], below
    for p in below + [k.pid for k in kids]:
        try: os.kill(p, 9)
        except ProcessLookupError: pass
    for k in kids: k.wait()

def record(root, service, pid, ticks=None):
    doc = {"pid": pid, "start_ticks": ticks or L.proc_start_ticks(pid)}
    (root / "service-records" / f"service-start-{service}-{pid}-x.json").write_text(json.dumps(doc))

def snap(*apps): return {"apps": [{"gpu_uuid": g, "pid": p, "used_memory_mib": m} for g, p, m in apps]}

def test_own_services_and_their_children_count_others_do_not(root):
    r, (prop, side), (prop_child, _) = root
    record(r, "proposer", prop); record(r, "sidecar", side); record(r, "watchdog", os.getpid())
    s = snap(("A", prop, 100), ("A", prop_child, 7), ("A", os.getpid(), 5000), ("A", 999999999, 3000), ("B", side, 40))
    assert L.own_service_memory(r / "service-records", s) == {"A": 107, "B": 40}

def test_no_record_reused_pid_or_dead_service_counts_nothing(root):
    r, (prop, side), _ = root
    s = snap(("A", prop, 100), ("B", side, 40))
    assert L.own_service_memory(r / "service-records", s) == {} and L.own_service_memory(r / "none", s) == {}
    record(r, "proposer", prop, ticks=1); record(r, "sidecar", 999999999, ticks=1)
    assert L.own_service_memory(r / "service-records", s) == {}

@pytest.mark.parametrize("others,ok", [(0, True), (9000, False)])
def test_floor_as_at_the_real_start(root, others, ok, monkeypatch, capsys):
    r, (prop, side), _ = root
    record(r, "proposer", prop); record(r, "sidecar", side)
    gpus = {u: {"index": i, "uuid": u, "name": "L40S", "total_mib": 46068, "free_mib": f, "driver": "d"} for i, (u, f) in enumerate((("A", 10611 - others), ("B", 23386)))}
    monkeypatch.setattr(L, "nvidia_snapshot", lambda: {"gpus": gpus, **snap(("A", prop, 21560), ("B", side, 8688))})
    (r / "pins.json").write_text(json.dumps({"memory": {"proposer_gpu_uuid": "A", "sidecar_gpu_uuid": "B", "proposer_min_free_mib": 23608, "sidecar_min_free_mib": 11390}}))
    (r / "observed.json").write_text('{"lease": false, "proposer_model": "m", "model": "L40S"}')
    rc = L.main(["--pins", str(r / "pins.json"), "--observed", str(r / "observed.json"), "--lock-dir", str(r / "locks"), "--record-dir", str(r / "lease-records"), "--job-id", "t", "--", "true"])
    running = list((r / "lease-records").glob("lease-running-*"))
    if ok:
        assert rc == 0 and json.loads(running[0].read_text())["own_services_memory_mib"] == {"proposer_card": 21560, "sidecar_card": 8688}
    else:
        assert rc == 78 and not running and "below pinned floors" in capsys.readouterr().err
