"""The engineering demo must build a manifest that validates and runs on the tip.

Round-2 finding M5 recorded that the delivered demo evidence came from an older
commit.  Hardening the manifest against inline-code flags (B1) also meant the
demo's own ``python -c`` unit commands stopped validating.  This test pins the
repaired demo: a stage-local script per unit, a manifest that passes the same
validator a production stage uses, and two verified units end to end.
"""
from __future__ import annotations

import time
from pathlib import Path

from r1.batch import demo
from r1.batch.ledger import Ledger
from r1.batch.manifest import validate
from r1.batch.monitor import Monitor, _make_adapter


def _run_until_terminal(monitor: Monitor, ledger: Ledger, units: int, timeout_s: float = 20.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        monitor.run_once(release_after=False)
        state = ledger.state()["units"]
        if len(state) == units and all(u["state"] in ("verified", "stopped") for u in state.values()):
            return
        time.sleep(0.2)
    raise AssertionError(f"units did not reach a terminal state: {ledger.state()['units']}")


def test_demo_builds_a_stage_local_manifest_that_runs_two_units(tmp_path: Path) -> None:
    root = tmp_path / "demo"
    (root / "run").mkdir(parents=True)
    doc = demo.build_manifest(root, units=2, concurrency=2, sleep_s=0.05)

    # The production validator refuses inline code and foreign script paths, so
    # this is the check that was broken by the B1 hardening.
    manifest = validate(doc)

    ledger = Ledger(root / "ledger", stale_after_s=120.0)
    adapter = _make_adapter(manifest)
    monitor = Monitor(manifest, adapter, ledger, owner="test-demo")
    ledger.acquire("test-demo", None)
    try:
        _run_until_terminal(monitor, ledger, units=2)
    finally:
        ledger.release()

    summary = ledger.summary()
    assert summary["counters"]["submitted"] == 2
    assert summary["counters"]["verified"] == 2
    assert summary["counters"]["failed"] == 0
    assert summary["counters"]["retried"] == 0
    assert summary["frozen"] is None

    artifacts = sorted(p.read_text() for p in (root / "run").rglob("artifact.txt"))
    assert artifacts == ["unit-1", "unit-2"]
