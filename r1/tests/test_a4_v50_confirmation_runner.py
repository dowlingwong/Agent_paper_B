"""§4A confirmation audit runner: pre-existing runner descendants stay out of a fit.

Linux synthetic fit and test seeds only (local/20261217-50, confirmation remedy).
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import a4_audit_runner as AR

THREADS = {k: "1" for k in AR.THREAD_VARS}
linux_only = pytest.mark.skipif(not sys.platform.startswith("linux"),
                                reason="Linux process tree and /proc")


PRE_CHILD = """
import os, sys, time
where = sys.argv[1]
pid = os.fork()
if pid == 0:
    with open(os.path.join(where, "g.pid"), "w") as fh:
        fh.write(str(os.getpid()))
    time.sleep(0.15)
    end = time.process_time() + 0.4
    x = 0
    while time.process_time() < end:
        x += 1
    with open(os.path.join(where, "g.clock"), "w") as fh:
        fh.write("%.6f" % time.process_time())
    time.sleep(5)
    os._exit(0)
with open(os.path.join(where, "p.pid"), "w") as fh:
    fh.write(str(os.getpid()))
time.sleep(0.1)
os._exit(0)
"""


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    return True


@linux_only
def test_preexisting_descendants_orphaned_during_fit_are_not_taken(tmp_path):
    """A non-fit child's grandchild, reparented to the runner during a fit, stays out.

    It must stay alive and its CPU must not be charged to the fit (nor stop it).
    """
    script = tmp_path / "pre.py"
    script.write_text(PRE_CHILD)
    parent = subprocess.Popen([sys.executable, "-I", "-S", "-B", str(script), str(tmp_path)])
    until = time.monotonic() + 5.0
    while time.monotonic() < until and not (tmp_path / "g.pid").exists():
        time.sleep(0.002)
    assert (tmp_path / "g.pid").exists()
    grandchild = int((tmp_path / "g.pid").read_text())

    def fit():
        time.sleep(0.8)
        return "ok"

    try:
        outcome = AR._run_fit_in_group(fit, (), {}, 1.0, THREADS)
        clock = float((tmp_path / "g.clock").read_text()) if (tmp_path / "g.clock").exists() else 0.0
        print(f"non-fit grandchild clock {clock:.3f}, fit charged {outcome['cpu_seconds']:.3f}")
        assert outcome["kind"] == "ok"
        assert outcome["cpu_seconds"] < 0.2
        assert _alive(grandchild)
        assert parent.poll() is not None
    finally:
        try:
            os.kill(grandchild, signal.SIGKILL)
        except OSError:
            pass
        try:
            parent.wait(timeout=2)
        except Exception:
            pass
