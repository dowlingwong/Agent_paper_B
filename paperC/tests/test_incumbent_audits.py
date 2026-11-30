from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from paperc import incumbent_audits as audits


def test_replay_includes_trial_one_and_keeps_the_final_files():
    rows = [{"budget_index": i, "decision": "discarded"} for i in range(1, 21)]
    for index, old, new in ((0, 2, 4), (7, 4, 8)):
        rows[index] = {"budget_index": index + 1, "decision": "kept",
                       "delta_vs_best": 0.5 if index else None,
                       "extra": {"manager": {"structured_edit": {"path": "train.py", "symbol": "WIDTH",
                                                                 "old": old, "new": new}}}}
    got = audits.replay_retained(rows, {"train.py": "WIDTH = 2\n"}, "digits_mlp", "digits_mlp__s17", "none")
    assert [r["trial"] for r in got["retained"]] == [1, 8]
    assert got["retained"][0]["previous"] == got["start"]
    assert got["retained"][1]["previous"] == got["retained"][0]["candidate"]
    assert got["configs"][got["terminal"]] == {"train.py": "WIDTH = 8\n"}
    rows.append({"budget_index": 21, "decision": "failed_invalid", "worker_mode": "local_worker_precheck"})
    assert audits.replay_retained(rows, {"train.py": "WIDTH = 2\n"}, "digits_mlp", "digits_mlp__s17", "none") == got
    with pytest.raises(ValueError, match="exactly 20"):
        audits.replay_retained(rows[:-2], {}, "digits_mlp", "digits_mlp__s17", "none")


def test_registry_check_refuses_overlap(tmp_path):
    registry = Path(__file__).resolve().parents[1] / "seeds" / "registry_v1.json"
    audits.check_seeds(registry, 72)
    altered = json.loads(registry.read_bytes())
    altered["paper_b"].append({"name": "collision", "lo": audits.AUDIT_START + 1, "hi": audits.AUDIT_START + 2})
    copy = tmp_path / "registry.json"
    copy.write_text(json.dumps(altered))
    with pytest.raises(ValueError, match="collision"):
        audits.check_seeds(copy, 72)


def test_stakes_uses_either_floor_and_keeps_trial_one_separate():
    root = {"node": "digits_mlp", "mode": "none", "audit_seeds": [1, 2], "start": "s", "terminal": "u",
            "retained": [{"trial": 1, "previous": "s", "candidate": "t", "recorded_delta": None},
                         {"trial": 3, "previous": "t", "candidate": "u", "recorded_delta": 1.0}]}
    values = {("digits_mlp", (1, 2), key): [{"metric": a}, {"metric": b}]
              for key, (a, b) in {"s": (2, 3), "t": (1, 2), "u": (1, 2)}.items()}
    c1 = {"nodes": {"digits_mlp": {"edits": [{"decision_regret": 0.15}]}}}
    summary, = audits.summarise([root], values, {"digits_mlp": {"sigma_node": 1.0}}, c1)
    assert summary["stakes_floor"] and summary["kept_increment_sigma_d"] == 0
    assert summary["terminal_gain_median"] == summary["first_keep_median"] == -1
    assert summary["false_keeps"] == summary["subsequent_keeps"] == 1


def test_unpublished_or_wrong_note_cannot_create_job_paths(monkeypatch, tmp_path):
    monkeypatch.setattr(audits.audit, "_published_bytes", lambda *args: b"approved: false\n")
    out, scratch = tmp_path / "output", tmp_path / "scratch"
    with pytest.raises(ValueError, match="published authorization"):
        audits.run(Path.cwd(), Path.cwd(), b'{}', b'{}', scratch, out)
    assert not out.exists() and not scratch.exists()


@pytest.mark.parametrize("host,workers,width,reserve", [
    ("deepthought", 48, 64, 10),
    ("deepthought2", 0, 64, 10),
    ("deepthought2", 55, 64, 10),
    ("deepthought2", 48, 57, 10),
    ("deepthought2", 48, 65, 10),
    ("deepthought2", 48, 64, 9),
])
def test_retry_cpu_layout_refuses_unsigned_host_or_capacity(monkeypatch, host, workers, width, reserve):
    monkeypatch.setattr(audits.socket, "gethostname", lambda: host)
    monkeypatch.setattr(audits.os, "sched_getaffinity", lambda _: set(range(width)), raising=False)
    with pytest.raises(ValueError, match="signed deepthought2"):
        audits._check_retry_cpu_layout(workers, {"free_cpu_floor": reserve})


@pytest.mark.parametrize("workers,width", [(1, 11), (48, 58), (54, 64)])
def test_retry_cpu_layout_accepts_signed_bounds(monkeypatch, workers, width):
    monkeypatch.setattr(audits.socket, "gethostname", lambda: "deepthought2.etp.kit.edu")
    monkeypatch.setattr(audits.os, "sched_getaffinity", lambda _: set(range(width)), raising=False)
    audits._check_retry_cpu_layout(workers, {"free_cpu_floor": 10})


def test_worker_thread_limits_reach_a_fresh_node_process(monkeypatch):
    limits = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS")
    for name in limits:
        monkeypatch.setenv(name, "8")
    read_limits = f"import os; print([os.environ[name] for name in {limits!r}])"
    with ProcessPoolExecutor(max_workers=1, initializer=audits._limit_worker_threads) as pool:
        result = pool.submit(subprocess.check_output, [sys.executable, "-c", read_limits], text=True).result()
    assert result.strip() == "['1', '1', '1', '1']"
    assert all(os.environ[name] == "8" for name in limits)


@pytest.mark.parametrize("name", tuple(audits.WORKER_THREAD_LIMITS))
def test_audit_work_refuses_wrong_thread_limit_before_task_access(monkeypatch, name):
    for variable in audits.WORKER_THREAD_LIMITS:
        monkeypatch.setenv(variable, "1")
    monkeypatch.setenv(name, "8")
    with pytest.raises(ValueError, match="all four one-thread caps"):
        audits._audit_config(None)
