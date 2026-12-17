"""§4A audit: a process that leaves the fit's group still belongs to the fit."""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import a4_audit_runner as AR
from r1.tests import test_a4_pilot_batch as PT
from r1.tests.test_a4_v8_points import _observed, _worker

THREADS = {k: "1" for k in AR.THREAD_VARS}
linux_only = pytest.mark.skipif(not sys.platform.startswith("linux"), reason="reads /proc")

# Leaves session and group; "twice" also loses its parent.  Writes its own CPU clock.
DETACHED = """
import os, sys, time
where, how = sys.argv[1:3]
if how == "twice" and os.fork():
    os._exit(0)
os.setsid()
fd = os.open(os.path.join(where, str(os.getpid())), os.O_WRONLY | os.O_CREAT, 0o600)
while True:
    os.pwrite(fd, b"%012.6f" % time.process_time(), 0)
"""


def _gone(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    return False


@linux_only
@pytest.mark.parametrize("how", ["once", "twice"])
@pytest.mark.parametrize("fit_ends", [False, True])
@pytest.mark.parametrize("late", [False, True])
def test_detached_children_are_counted_and_ended(tmp_path, monkeypatch, how, fit_ends, late):
    script, clocks = tmp_path / "detached.py", tmp_path / "clocks"
    script.write_text(DETACHED)
    clocks.mkdir()

    def fit():
        for _ in range(3):
            os.posix_spawn(sys.executable, [sys.executable, "-I", "-S", "-B", str(script),
                                            str(clocks), how], dict(os.environ))
        while len(list(clocks.iterdir())) < 3:
            time.sleep(0.005)
        while not fit_ends:
            time.sleep(0.01)
        return "ok"

    if late:
        real = AR._group_cpu_seconds

        def slow(pgid):
            time.sleep(0.3)
            return real(pgid)
        monkeypatch.setattr(AR, "_group_cpu_seconds", slow)
    try:
        if fit_ends:
            out = AR._run_fit_in_group(fit, (), {}, 1.0, THREADS)
            assert out["kind"] == "ok"
            charged = out["cpu_seconds"]
        else:
            with pytest.raises(AR._FitCpuLimit) as caught:
                AR._run_fit_in_group(fit, (), {}, 1.0, THREADS)
            charged = caught.value.cpu_seconds
        left = [p.name for p in clocks.iterdir() if not _gone(int(p.name))]
        used = sum(float(p.read_bytes()[:12] or b"0") for p in clocks.iterdir())
        print(f"detached {how}, fit ends {fit_ends}, monitor late {late}: independent {used:.3f} "
              f"of 1.0 CPU-s, charged {charged:.3f}, left {len(left)}")
        assert not left
        assert used <= 1.0
        assert charged >= used - 0.05
    finally:
        for p in clocks.iterdir():
            try:
                os.kill(int(p.name), signal.SIGKILL)
            except OSError:
                pass


@linux_only
def test_other_children_of_the_runner_are_left_alone():
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        out = AR._run_fit_in_group(lambda: "ok", (), {}, 1.0, THREADS)
        assert out["value"] == "ok" and other.poll() is None
        with pytest.raises(AR._FitCpuLimit):
            AR._run_fit_in_group(_spin, (), {}, 0.4, THREADS)
        assert other.poll() is None
    finally:
        other.kill()
        other.wait()


def _spin():
    while True:
        pass


@linux_only
def test_many_short_processes_on_the_host_do_not_stop_a_fit(tmp_path):
    # Not children of this process: the shell in between ends before any fit starts.
    mark = tmp_path / "groups"
    loop = "while [ ! -e \"$0\" ]; do /bin/true; (/bin/true &) ; done"
    for _ in range(6):
        subprocess.run(["/bin/sh", "-c", 'setsid timeout 120 /bin/sh -c "$1" "$0" &', str(mark), loop],
                       check=True)
    errors, began = 0, time.monotonic()
    try:
        for _ in range(60):
            try:
                assert AR._run_fit_in_group(_work, (), {}, 1.0, THREADS)["value"] == "ok"
            except (AR.AuditRunError, AR._FitCpuLimit):
                errors += 1
    finally:
        mark.write_text("end")
    print(f"60 fits beside 6 loops of short processes: {errors} errors, "
          f"{time.monotonic() - began:.1f} s")
    assert errors == 0


def _work():
    end = time.process_time() + 0.05
    while time.process_time() < end:
        pass
    return "ok"


def test_result_stored_under_another_configuration_gives_no_complete_audit(tmp_path, monkeypatch):
    plan = PT._synthetic_plan(tmp_path)
    start = plan["campaigns"][0]["start_files_sha256"]
    real, kept = AR.G6.Cache.put, {}
    mark = tmp_path / "start.pickle"

    def put(self, node, sha, run):
        if sha == start:
            with open(mark, "ab") as fh:
                AR.pickle.dump(run, fh)
        else:
            with open(mark, "rb") as fh:
                while True:
                    try:
                        other = AR.pickle.load(fh)
                    except EOFError:
                        break
                    kept[other.seed] = other
            run = kept.get(run.seed, run)
        return real(self, node, sha, run)

    monkeypatch.setattr(AR.G6.Cache, "put", put)
    records = PT._run_audit(plan, tmp_path / "audit", sigma_by_task={"digits_mlp": 0.5},
                            runner=_worker)
    assert records["status"] != "COMPLETE"
    with pytest.raises(AR.AuditRunError):
        AR.check_run_receipts(tmp_path / "audit" / AR.RUN_RECEIPTS, _observed(tmp_path / "audit"))
