"""Independent attack on the v7 ruling code (local/20261217-50, section A).

Small synthetic fits and test seeds only; no campaign data, real root, launch or
outcome.  Failing tests are findings, not repairs of the runner.
"""
from __future__ import annotations

import hashlib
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
linux_only = pytest.mark.skipif(not sys.platform.startswith("linux"),
                                reason="Linux process groups and /proc")


# ---------------------------------------------------------------- CPU: detached descendants

DETACHED_BURN = """
import os, sys, time
where, name, seconds = sys.argv[1], sys.argv[2], float(sys.argv[3])
os.setsid()
with open(os.path.join(where, name + ".pid"), "w") as fh:
    fh.write(str(os.getpid()))
end = time.process_time() + seconds
x = 0
while time.process_time() < end:
    x += 1
with open(os.path.join(where, name + ".clock"), "w") as fh:
    fh.write("%.6f" % time.process_time())
"""


def _pids(tmp_path: Path) -> list[int]:
    return [int(p.read_text()) for p in sorted(tmp_path.glob("c*.pid"))]


def _kill(pids: list[int]) -> None:
    for pid in pids:
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass


@linux_only
def test_detached_orphans_exceed_the_reservation(tmp_path):
    """A fit that detaches children with setsid leaves the group accounting.

    Each child writes its own CPU clock.  The fit returns once all three have
    detached; their independent total exceeds the 1.0 CPU-s reservation while
    the runner reports a small CPU use and kind 'ok'.
    """
    script = tmp_path / "burn.py"
    script.write_text(DETACHED_BURN)
    children = 3
    seconds = 0.45
    limit_s = 1.0
    pids: list[int] = []

    def fit():
        for i in range(children):
            os.posix_spawn(
                sys.executable,
                [sys.executable, "-I", "-S", "-B", str(script), str(tmp_path),
                 f"c{i}", str(seconds)],
                dict(os.environ),
            )
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline and len(list(tmp_path.glob("c*.pid"))) < children:
            time.sleep(0.005)
        return "ok"

    try:
        outcome = AR._run_fit_in_group(fit, (), {}, limit_s, THREADS)
        pids = _pids(tmp_path)
        until = time.monotonic() + 5.0
        while time.monotonic() < until and len(list(tmp_path.glob("c*.clock"))) < children:
            time.sleep(0.02)
        clocks = [float(p.read_text()) for p in sorted(tmp_path.glob("c*.clock"))]
        independent = sum(clocks)
        print(f"detached children: runner {outcome['kind']} cpu_seconds={outcome['cpu_seconds']:.3f}, "
              f"independent {independent:.3f} of {limit_s} CPU-s in {len(clocks)} clocks")
        assert outcome["kind"] == "ok" and outcome["cpu_seconds"] < limit_s
        assert independent <= limit_s, independent
    finally:
        _kill(pids or _pids(tmp_path))


# ---------------------------------------------------------------- identity: duplicate worker result

def _worker_for_seed(seed_to_digest: dict[int, str], metric: float = 0.5):
    def runner(node, files, seeds):
        return [AR.G6.Run(seed=int(s), metric=metric,
                          run_sha256=seed_to_digest[int(s)]) for s in seeds]
    return runner


def _shared_result(seeds: list[int]) -> dict[int, str]:
    return {int(s): hashlib.sha256(f"one-worker-result:{s}".encode()).hexdigest()
            for s in seeds}


def _observed(out: Path):
    rows = [json.loads(line) for line in (out / "cache.jsonl").read_text().splitlines()]
    return {(r["node"], r["config_sha256"], r["seed"]): (r["metric"], r["run_sha256"])
            for r in rows}


def test_one_worker_result_under_another_configuration_is_refused(tmp_path):
    """The same genuine worker result is returned for two configurations at one seed.

    The receipts carry one worker_run_sha256 under two different config_sha256
    values at the same seed; the pair of observations matches both receipts.
    """
    plan = PT._synthetic_plan(tmp_path)
    seeds = [int(s) for s in plan["campaigns"][0]["audit_seeds"]]
    runner = _worker_for_seed(_shared_result(seeds))
    out = tmp_path / "audit-config-copy"
    records = PT._run_audit(plan, out, sigma_by_task={"digits_mlp": 0.5}, runner=runner)
    observed = _observed(out)
    assert len({key[:2] for key in observed}) == 3  # start, final F, final X
    with pytest.raises(AR.AuditRunError):
        AR.check_run_receipts(out / AR.RUN_RECEIPTS, observed)
    assert records["status"] != "COMPLETE"


def test_one_worker_result_under_another_task_is_refused(tmp_path):
    """The same worker result digest used under two tasks at the same seed."""
    receipts = tmp_path / "receipts.jsonl"
    seed = 11_200_001
    digest = hashlib.sha256(b"one-worker-result-for-both-tasks").hexdigest()

    def runner(node, files, seeds):
        return [AR.G6.Run(seed=int(s), metric=0.5, run_sha256=digest) for s in seeds]

    bound = AR._receipt_runner(runner, receipts)
    files = {"train.py": "X = 1\n"}
    run_a = bound("digits_mlp", files, [seed])[0]
    run_b = bound("openml_breast_w", {"train.py": "X = 2\n"}, [seed])[0]
    # Both observations agree with their own receipt; only the worker result
    # digest is shared across two task identities at one seed.
    observed = {
        ("digits_mlp", AR.config_sha256(files), seed): (run_a.metric, run_a.run_sha256),
        ("openml_breast_w", AR.config_sha256({"train.py": "X = 2\n"}), seed):
            (run_b.metric, run_b.run_sha256),
    }
    AR.check_run_receipts(receipts, observed)
    with pytest.raises(AR.AuditRunError):
        AR.load_run_receipts(receipts)
