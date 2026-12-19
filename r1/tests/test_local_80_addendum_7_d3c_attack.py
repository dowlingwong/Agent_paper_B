"""Local/20261219-80 addendum 7 adversarial tests for the D.3c whole-tree host limit.

These tests attack the reviewed code at 4a8e55869ed0fb7d6cfb385576bf0871dab1d80d.
They launch only short-lived synthetic local processes with tiny time bounds; no
D.3c campaign, GPU, lease, model call or protected read is involved.
"""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import d3c_budget as B

REAPER = Path(B.HOST_HARD_LIMIT_REAPER)


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _kill(pid: int) -> None:
    for sig in (signal.SIGKILL,):
        try:
            os.kill(pid, sig)
        except OSError:
            pass


def _wait_for_pid(path: Path, timeout: float = 3.0) -> int:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if path.is_file():
            text = path.read_text(encoding="utf-8").strip()
            if text.isdigit():
                return int(text)
        time.sleep(0.02)
    raise AssertionError(f"child did not write its pid to {path}")


def _escape_script(out: Path, mode: str) -> str:
    """Child inherits the reaper tag and starts an untagged new-session grandchild."""
    return (
        "import os, subprocess, sys, time\n"
        "from pathlib import Path\n"
        f"out = Path({str(out)!r})\n"
        "env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin')}\n"
        f"if {mode!r} == 'rewrite':\n"
        "    env['PBC_HOST_HARD_LIMIT_TAG'] = 'rewritten-by-child'\n"
        "g = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'],\n"
        "                     env=env, start_new_session=True, stdin=subprocess.DEVNULL,\n"
        "                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
        "out.write_text(str(g.pid), encoding='utf-8')\n"
        "time.sleep(30)\n"
    )


@pytest.mark.parametrize("mode", ["clear", "rewrite"])
def test_reaper_cannot_bound_untagged_new_session_child(tmp_path, mode):
    out = tmp_path / f"grandchild-{mode}.pid"
    script = _escape_script(out, mode)
    try:
        result = subprocess.run(
            [sys.executable, "-B", str(REAPER), "--seconds", "0.6", "--grace", "0.2",
             "--", sys.executable, "-B", "-c", script],
            capture_output=True, text=True, timeout=10)
        assert result.returncode == 124, (result.returncode, result.stderr[-500:])
        grandchild = _wait_for_pid(out)
        if _alive(grandchild):
            pytest.fail(f"untagged grandchild {grandchild} survived the reaper deadline "
                        f"(PBC_HOST_HARD_LIMIT_TAG {mode} attack)")
    finally:
        if out.is_file():
            try:
                _kill(int(out.read_text().strip()))
            except (OSError, ValueError):
                pass


def test_reaper_killed_before_deadline_leaves_child_unbounded(tmp_path):
    out = tmp_path / "child.pid"
    script = (
        "import os, sys, time\n"
        "from pathlib import Path\n"
        f"Path({str(out)!r}).write_text(str(os.getpid()), encoding='utf-8')\n"
        "time.sleep(30)\n"
    )
    child_pid = None
    reaper = None
    try:
        reaper = subprocess.Popen(
            [sys.executable, "-B", str(REAPER), "--seconds", "5", "--grace", "0.2",
             "--", sys.executable, "-B", "-c", script])
        child_pid = _wait_for_pid(out)
        os.kill(reaper.pid, signal.SIGKILL)
        reaper.wait(timeout=5)
        time.sleep(0.2)
        if _alive(child_pid):
            pytest.fail(f"child {child_pid} survived after the reaper was killed before its deadline")
    finally:
        if child_pid is not None:
            _kill(child_pid)
        if reaper is not None and reaper.poll() is None:
            reaper.kill()


def test_companion_sweeper_cannot_bound_untagged_sibling_worker(tmp_path):
    tag = "local80add7tag"
    out = tmp_path / "worker-child.pid"
    child_script = _escape_script(out, "clear")
    env = dict(os.environ)
    env["PBC_HOST_HARD_LIMIT_TAG"] = tag
    worker = None
    sweeper = None
    grandchild = None
    try:
        sweeper = subprocess.Popen(
            [sys.executable, "-B", str(REAPER), "--sweep-tag", tag, "--seconds", "0.6",
             "--parent-pid", str(os.getpid()), "--grace", "0.2"])
        worker = subprocess.Popen([sys.executable, "-B", "-c", child_script], env=env)
        grandchild = _wait_for_pid(out)
        sweeper.wait(timeout=5)
        time.sleep(0.2)
        if _alive(grandchild):
            pytest.fail(f"untagged sibling worker descendant {grandchild} survived the companion sweeper")
    finally:
        if worker is not None and worker.poll() is None:
            worker.kill()
        if sweeper is not None and sweeper.poll() is None:
            sweeper.kill()
        if grandchild is not None:
            _kill(grandchild)


def test_prewrapped_env_split_string_is_refused():
    # GNU env -S/--split-string splits its argument into a command line, so it can hide a
    # prewrapped launcher behind an allowed env prefix. The bare-argv rule must refuse it.
    asserted = B.is_prewrapped_host_limit_argv(
        ["env", "-S", "timeout 10s /usr/bin/python driver.py"])
    assert asserted is True, "env -S split-string prewrapped launcher was accepted by the bare-argv rule"
