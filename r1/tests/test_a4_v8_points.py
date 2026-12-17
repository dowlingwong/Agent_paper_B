"""Ruling on §4A pilot v7: guard deadline after an incomplete scan, results bound to their identity."""
from __future__ import annotations

import copy
import dataclasses
import json
import os
import signal
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import a4_audit_runner as AR
from r1.tests import test_a4_pilot_batch as PT

THREADS = {k: "1" for k in AR.THREAD_VARS}
linux_only = pytest.mark.skipif(not sys.platform.startswith("linux"), reason="reads /proc")

BUSY = """
import os, sys, time
fd = os.open(sys.argv[1], os.O_WRONLY | os.O_CREAT, 0o600)
while True:
    os.pwrite(fd, b"%012.6f" % time.process_time(), 0)
"""


CHILDREN = 3


def _busy_fit(tmp_path: Path):
    """A fit that only waits for busy children, each writing its own CPU clock.

    The limit per process is inherited, so one child alone would be stopped by it.
    Several children stay below it one by one and exceed the reservation together.
    """
    script, clocks, pid_file = tmp_path / "busy.py", tmp_path / "clocks", tmp_path / "pids"
    script.write_text(BUSY)
    clocks.mkdir()

    def fit():
        pids = [os.posix_spawn(sys.executable,
                               [sys.executable, "-I", "-S", "-B", str(script),
                                str(clocks / f"c{i}")], dict(os.environ))
                for i in range(CHILDREN)]
        tmp = pid_file.with_suffix(".tmp")
        tmp.write_text(" ".join(map(str, pids)))
        os.replace(tmp, pid_file)
        for pid in pids:
            os.waitpid(pid, 0)
        return "not stopped"
    return fit, clocks, pid_file


def _used(clocks: Path) -> float:
    return sum(float(p.read_bytes()[:12] or b"0") for p in clocks.iterdir())


def _pids(pid_file: Path) -> list:
    if not pid_file.exists():
        return []
    with open(pid_file) as fh:
        return fh.read().split()


def _hide_children(monkeypatch, pid_file: Path, how: str, until: list):
    """Lose the records of the busy children only; every other process stays readable.

    ``until`` is [looks still to lose, or -1 for all; records lost so far].
    """
    real_bytes, real_text = Path.read_bytes, Path.read_text

    def lost(path, real, *args, **kwargs):
        if path.name == "stat" and until[0] != 0 and path.parent.name in _pids(pid_file):
            until[0] -= 1
            until[1] += 1
            if how == "denied":
                raise PermissionError(13, "planted")
            if how == "absent":
                raise FileNotFoundError(2, "planted")
            return real(path, *args, **kwargs)[:20]
        return real(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_bytes", lambda self: lost(self, real_bytes))
    monkeypatch.setattr(Path, "read_text", lambda self, *a, **k: lost(self, real_text, *a, **k))


@linux_only
@pytest.mark.parametrize("how", ["denied", "absent", "truncated"])
@pytest.mark.parametrize("looks", [-1, 2])
def test_hidden_busy_children_never_exceed_the_reservation(tmp_path, monkeypatch, how, looks):
    fit, clocks, pid_file = _busy_fit(tmp_path)
    until = [looks, 0]
    _hide_children(monkeypatch, pid_file, how, until)
    began = time.monotonic()
    with pytest.raises((AR.AuditRunError, AR._FitCpuLimit)) as caught:
        AR._run_fit_in_group(fit, (), {}, 1.0, THREADS)
    used = _used(clocks)
    print(f"hidden children {how}, {until[1]} records lost: independent {used:.3f} of 1.0 CPU-s, "
          f"ended after {time.monotonic() - began:.2f} s")
    assert until[1] > 0
    assert used <= 1.0, used
    # Lost for good: ended at once.  Lost for two looks: seen again and held to the limit.
    if looks < 0:
        assert isinstance(caught.value, AR.AuditRunError)
    else:
        assert isinstance(caught.value, AR._FitCpuLimit) and used > 0.5


@linux_only
def test_children_left_out_of_the_sum_do_not_move_the_deadline(tmp_path, monkeypatch):
    """The listing itself loses the children after a while: the sum falls, the guard ends the fit."""
    fit, clocks, pid_file = _busy_fit(tmp_path)
    real = Path.iterdir
    began = time.monotonic()

    def listing(self):
        hidden = _pids(pid_file) if time.monotonic() - began > 0.5 else []
        return [p for p in real(self) if not (str(self) == "/proc" and p.name in hidden)]

    monkeypatch.setattr(Path, "iterdir", listing)
    with pytest.raises(AR._FitCpuLimit):
        AR._run_fit_in_group(fit, (), {}, 1.0, THREADS)
    monkeypatch.undo()
    used = _used(clocks)
    print(f"children left out of the listing: independent {used:.3f} of 1.0 CPU-s")
    assert 0.3 < used <= 1.0, used


@linux_only
def test_foreign_name_that_is_not_utf8_does_not_break_the_scan(tmp_path):
    code = ("import ctypes,time;ctypes.CDLL(None).prctl(15, b'\\xe4\\xbd\\xa0\\xe5 ) (x', 0, 0, 0);"
            "print('up', flush=True);time.sleep(30)")
    import subprocess
    other = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE)
    try:
        other.stdout.readline()
        assert AR._linux_group_cpu(os.getpgrp()) is not None
    finally:
        other.kill()
        other.wait()


def _gone(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    return False


def test_error_of_the_monitor_leaves_neither_fit_nor_guard(tmp_path, monkeypatch):
    pids, real = [], os.fork

    def fork():
        pid = real()
        if pid:
            pids.append(pid)
        return pid

    def broken(_pgid):
        raise RuntimeError("planted")

    monkeypatch.setattr(AR.os, "fork", fork)
    monkeypatch.setattr(AR, "_group_cpu_seconds", broken)

    def fit():
        while True:
            pass

    with pytest.raises(RuntimeError, match="planted"):
        AR._run_fit_in_group(fit, (), {}, 2.0, THREADS)
    if not sys.platform.startswith("linux"):
        for pid in pids:
            try:
                os.waitpid(pid, 0)
            except ChildProcessError:
                pass
    assert len(pids) == 2 and all(_gone(pid) for pid in pids)


# ---------------------------------------------------------------- results and identities

def _worker(node, files, seeds):
    sha = AR.config_sha256(dict(files))
    return [AR.G6.Run(seed=int(s), metric=float(int(sha[:6], 16) % 97) + 0.001 * (int(s) % 1000),
                      run_sha256=AR.hashlib.sha256(f"{node}:{sha}:{s}".encode()).hexdigest())
            for s in seeds]


def _audit(tmp_path, name="audit", plan=None):
    plan = plan or PT._synthetic_plan(tmp_path)
    out = tmp_path / name
    return plan, out, PT._run_audit(plan, out, sigma_by_task={"digits_mlp": 0.5}, runner=_worker)


def _observed(out: Path):
    rows = [json.loads(x) for x in (out / "cache.jsonl").read_text().splitlines()]
    return {(r["node"], r["config_sha256"], r["seed"]): (r["metric"], r["run_sha256"]) for r in rows}


def test_complete_audit_binds_every_observation(tmp_path):
    _, out, records = _audit(tmp_path)
    assert records["status"] == "COMPLETE"
    observed = _observed(out)
    assert len(observed) == 30
    AR.check_run_receipts(out / AR.RUN_RECEIPTS, observed)
    assert AR.RUN_RECEIPTS in (out / "SHA256SUMS").read_text()


@pytest.mark.parametrize("what", ["whole result", "metric only"])
def test_result_stored_under_another_seed_gives_no_complete_audit(tmp_path, monkeypatch, what):
    """Cache, records and sums agree with each other; only the worker's receipt does not."""
    plan = PT._synthetic_plan(tmp_path)
    first, second = plan["campaigns"][0]["audit_seeds"][:2]
    real, kept = AR.G6.Cache.put, tmp_path / "first.json"

    def put(self, node, sha, run):
        if run.seed == first and not kept.exists():
            kept.write_text(json.dumps([run.metric, run.run_sha256]))
        elif run.seed == second and sha == plan["campaigns"][0]["start_files_sha256"]:
            metric, digest = json.loads(kept.read_text())
            run = dataclasses.replace(run, metric=metric, run_sha256=digest
                                      if what == "whole result" else run.run_sha256)
        return real(self, node, sha, run)

    monkeypatch.setattr(AR.G6.Cache, "put", put)
    _, out, records = _audit(tmp_path, plan=plan)
    assert kept.exists()
    assert records["status"] != "COMPLETE"
    with pytest.raises(AR.AuditRunError):
        AR.check_run_receipts(out / AR.RUN_RECEIPTS, _observed(out))


def test_same_configuration_in_both_arms_is_one_fit_per_seed(tmp_path):
    plan = PT._synthetic_plan(tmp_path)
    plan["campaigns"][1]["configs"][1] = copy.deepcopy(plan["campaigns"][0]["configs"][1])
    _, out, records = _audit(tmp_path, plan=plan)
    assert records["status"] == "COMPLETE"
    assert len((out / AR.RUN_RECEIPTS).read_text().splitlines()) == 20
    AR.check_run_receipts(out / AR.RUN_RECEIPTS, _observed(out))
    runs = [[r["final"]["run_sha256"] for r in c["runs"]] for c in records["campaigns"]]
    assert runs[0] == runs[1]


def test_changed_receipts_are_refused(tmp_path):
    _, out, _ = _audit(tmp_path)
    observed, path = _observed(out), out / AR.RUN_RECEIPTS
    rows = [json.loads(x) for x in path.read_text().splitlines()]

    def refused(new):
        bad = tmp_path / "bad.jsonl"
        bad.write_bytes(b"".join(AR._canonical_bytes(r) + b"\n" for r in new))
        with pytest.raises(AR.AuditRunError):
            AR.check_run_receipts(bad, observed)

    refused(rows[:-1])
    refused(rows + [rows[0]])
    refused([{**rows[0], "metric": rows[0]["metric"] + 1.0}] + rows[1:])
    refused([rows[0], {**rows[1], "worker_run_sha256": rows[0]["worker_run_sha256"]}] + rows[2:])
    refused([{**rows[0], "note": "x"}] + rows[1:])
    with pytest.raises(AR.AuditRunError):
        AR.check_run_receipts(tmp_path / "none.jsonl", observed)
