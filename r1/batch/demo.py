"""ENGINEERING_ONLY demonstration of the batch adapter and monitor.

Runs two tiny CPU units in the requested concurrency, with the monitor as a
separate process.  ``--crash-after-ticks`` exits without releasing the writer
lock so a second invocation can demonstrate stale-fence takeover and
reconciliation without a duplicate submission.  It reads no evidence input,
writes only under ``--root`` and never touches a GPU.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

from .ledger import Ledger
from .manifest import validate
from .monitor import Monitor, _make_adapter
from .util import sha256_file


def _unit_script(root: Path, index: int, sleep_s: float) -> Path:
    """Write a stage-local unit script.

    The manifest refuses inline-code flags (``python -c``) and absolute script
    paths outside the stage's run/code roots, so the demo must use a real
    script under ``<root>/run/scripts`` rather than an inline payload.
    """
    scripts = root / "run" / "scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    path = scripts / f"unit-{index}.py"
    path.write_text(
        "import pathlib\n"
        "import time\n"
        "\n"
        f"pathlib.Path('artifact.txt').write_text('unit-{index}')\n"
        f"time.sleep({float(sleep_s)!r})\n"
    )
    return path


def build_manifest(root: Path, units: int, concurrency: int, sleep_s: float) -> dict:
    roots = []
    for i in range(units):
        script = _unit_script(root, i + 1, sleep_s)
        roots.append(
            {
                "root_id": f"demo-{i + 1}",
                "command": [os.path.basename(sys.executable), str(script)],
                # The reviewed manifest binds the script content (B5).
                "script_sha256": sha256_file(script),
                "reserved_bytes": 0,
                "peak_bytes": 0,
                "cpu_hours": 0.01,
            }
        )
    return {
        "schema": "r1.batch.stage/v1",
        # Stable for a given run root: a restart must bind the same stage as
        # the ledger, not mint a new id from the current clock.
        "stage_id": f"batch-adapter-demo-{root.name}",
        "stage_digest": "d" * 64,
        "authorization": {"authorized": True, "scope": "engineering"},
        "host": {"kind": "local", "run_root": str(root / "run")},
        "roots": roots,
        "batch": {"size": units, "concurrency": concurrency},
        "caps": {"max_units": units, "gpu_hours": 0.0, "cpu_hours": 1.0, "money_cny": 0.0},
        "retry": {"allowlist": [], "max_per_unit": 1, "streak_limit": 2},
        "stop": {"max_consecutive_failures": 2},
        # Engineering only: the local subprocess backend has no independent
        # scheduler charge report, so the demo records unit estimates as
        # unverified.  A production manifest leaves this at the safe default
        # (true) and freezes when the report is missing.
        "accounting": {"require_independent_charge": False},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="r1.batch.demo")
    parser.add_argument("--root", required=True)
    parser.add_argument("--units", type=int, default=2)
    parser.add_argument("--concurrency", type=int, default=2)
    parser.add_argument("--sleep", type=float, default=5.0)
    parser.add_argument("--interval", type=float, default=5.0)
    parser.add_argument("--ticks", type=int, default=10)
    parser.add_argument("--crash-after-ticks", type=int, default=None)
    parser.add_argument("--stale-after", type=float, default=120.0)
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    (root / "run").mkdir(exist_ok=True)
    doc = build_manifest(root, args.units, args.concurrency, args.sleep)
    manifest_path = root / "manifest.json"
    manifest_path.write_text(json.dumps(doc, indent=2) + "\n")
    manifest = validate(doc)
    ledger = Ledger(root / "ledger", stale_after_s=args.stale_after)
    adapter = _make_adapter(manifest)
    monitor = Monitor(manifest, adapter, ledger, owner="batch-demo")
    ticks = []
    ledger.acquire("batch-demo", None)
    for i in range(args.ticks):
        result = monitor.run_once(release_after=False)
        ticks.append(result.as_dict())
        (root / "ticks.jsonl").open("a").write(json.dumps({"tick": i + 1, **result.as_dict()}) + "\n")
        if args.crash_after_ticks is not None and i + 1 >= args.crash_after_ticks:
            # Simulated crash: no release, no atexit hook, no state cleanup.
            os._exit(9)
        if all(u["state"] in ("verified", "stopped") for u in ledger.state()["units"].values()) and len(ledger.state()["units"]) >= args.units:
            break
        time.sleep(args.interval)
    ledger.release()
    summary = {"summary": ledger.summary(), "ticks": ticks, "engineering_only": True}
    (root / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if not ledger.frozen() else 2


if __name__ == "__main__":
    raise SystemExit(main())
