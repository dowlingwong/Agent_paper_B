#!/usr/bin/env python3
"""C1 engineering probe: one real GPU root through monitor -> adapter -> ledger.

Engineering only (<= 1 GPU-h; the card caps this attempt at 1 GPU-h).  Builds a
one-root local stage, runs a small CUDA matmul unit that keeps the card busy
longer than the sampling cadence, and checks that the wrapper's measured device
time and the monitor's independent ``charge.host_charge_probe`` lower bound both
reach the durable ledger with non-zero GPU hours.

This is not an evidence run and touches no sealed data.  It records the foreign
compute processes on the chosen card before and after (count and memory only)
and never signals another user's process.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from r1.batch import charge  # noqa: E402
from r1.batch.ledger import Ledger  # noqa: E402
from r1.batch.manifest import validate  # noqa: E402
from r1.batch.monitor import Monitor, _make_adapter  # noqa: E402


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def runner(argv):
    return subprocess.run(argv, text=True, capture_output=True)


def _visible_uuids() -> list[str]:
    out = subprocess.run(
        ["nvidia-smi", "--query-gpu=uuid", "--format=csv,noheader"],
        text=True,
        capture_output=True,
    )
    return [line.strip() for line in out.stdout.splitlines() if line.strip()]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--gpu-uuid", required=True)
    parser.add_argument("--python", default="python")
    parser.add_argument("--seconds", type=float, default=180.0)
    parser.add_argument("--cadence", type=float, default=60.0)
    parser.add_argument("--timeout", type=float, default=900.0)
    args = parser.parse_args(argv)
    if not (0.0 < args.seconds <= 3600.0):
        parser.error("--seconds must be in (0, 3600] so one attempt stays within 1 GPU-h")
    if args.cadence <= 0.0:
        parser.error("--cadence must be positive")
    if "/" in args.python:
        parser.error("--python must be a bare allowlisted interpreter name; the batch manifest "
                     "refuses an executable outside the stage roots")

    root = Path(args.root).resolve()
    if (root / "ledger" / "ledger.jsonl").exists():
        print(
            f"STOP: {root} already has a ledger; rerunning would report a previous unit. "
            "Use a fresh --root for each attempt.",
            file=sys.stderr,
        )
        return 2
    run_root = root / "run"
    scripts = run_root / "scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    script = scripts / "gpu_unit.py"
    script.write_text(
        "import pathlib\n"
        "import time\n"
        "import torch\n"
        "\n"
        "device = torch.device('cuda')\n"
        "x = torch.randn(4096, 4096, device=device, dtype=torch.float32)\n"
        "deadline = time.time() + %r\n"
        "iterations = 0\n"
        "while time.time() < deadline:\n"
        "    y = x @ x\n"
        "    torch.cuda.synchronize()\n"
        "    iterations += 1\n"
        "pathlib.Path('artifact.txt').write_text(f'gpu-iterations={iterations}\\n')\n"
        "print(f'device={torch.cuda.get_device_name(0)} iterations={iterations}', flush=True)\n"
        % float(args.seconds)
    )
    resolved_python = shutil.which(args.python)
    if resolved_python is None:
        print(f"STOP: interpreter {args.python!r} is not on PATH", file=sys.stderr)
        return 2
    if args.gpu_uuid not in _visible_uuids():
        print(f"STOP: GPU {args.gpu_uuid} is not visible on this host", file=sys.stderr)
        return 2
    suffix = re.sub(r"[^A-Za-z0-9._:-]", "-", root.name)[:80] or "probe"
    stage_id = f"c1-gpu-accounting-{suffix}"
    doc = {
        "schema": "r1.batch.stage/v1",
        "stage_id": stage_id,
        "stage_digest": hashlib.sha256(stage_id.encode()).hexdigest(),
        "authorization": {"authorized": True, "scope": "engineering"},
        "host": {"kind": "local", "run_root": str(run_root)},
        "roots": [
            {
                "root_id": "c1-gpu-1",
                "command": [args.python, str(script)],
                "script_sha256": sha256_file(script),
                "reserved_bytes": 0,
                "peak_bytes": 0,
                "gpu_uuid": args.gpu_uuid,
                "gpu_hours": 0.1,
                "cpu_hours": 0.5,
                "money_cny": 0.0,
            }
        ],
        "batch": {"size": 1, "concurrency": 1},
        "caps": {"max_units": 1, "gpu_hours": 1.0, "cpu_hours": 2.0, "money_cny": 0.0},
        "retry": {"allowlist": [], "max_per_unit": 1, "streak_limit": 2},
        "stop": {"max_consecutive_failures": 2},
        "accounting": {
            "require_independent_charge": True,
            "max_charge_age_seconds": 300,
            "charge_tolerance": 1e-6,
        },
    }
    manifest = validate(doc)
    ledger = Ledger(root / "ledger", stale_after_s=0)
    adapter = _make_adapter(manifest)
    probe = charge.host_charge_probe(runner)
    monitor = Monitor(
        manifest,
        adapter,
        ledger,
        owner="compute-c1-probe",
        host=platform.node(),
        charge_probe=probe,
        gpu_probe=lambda uuid: uuid in _visible_uuids(),
    )
    foreign_before = subprocess.run(
        ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits"],
        text=True,
        capture_output=True,
    ).stdout
    started = time.time()
    ledger.acquire("compute-c1-probe", None)
    cancelled = False
    try:
        deadline = started + args.timeout
        while time.time() < deadline:
            result = monitor.run_once(release_after=False)
            if ledger.frozen() or result.frozen:
                break
            units = ledger.state()["units"]
            if units and all(u["state"] in ("verified", "stopped", "failed") for u in units.values()):
                break
            time.sleep(max(0.0, float(args.cadence)))
        # Never leave a CUDA child behind on a freeze or timeout.  Cancel by the
        # adapter's launch record, then wait for the wrapper to seal the unit.
        for key, unit in ledger.state()["units"].items():
            if unit["state"] in ("verified", "stopped", "failed"):
                continue
            attempt = int(unit.get("attempt", 1))
            name = unit.get("remote_name") or monitor.remote_name(key, attempt)
            try:
                cancelled = adapter.cancel(name, monitor.run_dir(name), monitor._token_for(key, attempt)) or cancelled
            except Exception:  # noqa: BLE001 - cancellation is best effort, evidence says so
                pass
        if cancelled:
            for _ in range(30):
                units = ledger.state()["units"]
                if units and all(u["state"] in ("verified", "stopped", "failed") for u in units.values()):
                    break
                time.sleep(1.0)
    finally:
        ledger.release()
    foreign_after = subprocess.run(
        ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits"],
        text=True,
        capture_output=True,
    ).stdout
    summary = ledger.summary()
    units = ledger.state()["units"]
    unit = next(iter(units.values())) if units else {}
    charge_record = unit.get("charge") or {}
    sample = unit.get("charge_sample") or {}
    evidence = {
        "schema": "r1_c1_gpu_accounting_engineering/v1",
        "host": platform.node(),
        "user": os.environ.get("USER", ""),
        "gpu_uuid": args.gpu_uuid,
        "stage_id": stage_id,
        "python": args.python,
        "resolved_python": resolved_python,
        "python_version": platform.python_version(),
        "seconds_requested": args.seconds,
        "cadence_seconds": args.cadence,
        "command": [args.python, str(script)],
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
        "ended_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "seconds": round(time.time() - started, 3),
        "unit_state": unit.get("state"),
        "gpu_hours": charge_record.get("gpu_hours"),
        "gpu_hours_source": charge_record.get("gpu_hours_source"),
        "probe_lower_bound_gpu_hours": sample.get("gpu_hours"),
        "probe_sample_kind": sample.get("sample_kind"),
        "probe_sample": sample,
        "charge_ok": unit.get("charge_ok"),
        "charge_detail": unit.get("charge_detail"),
        "charge_record": charge_record,
        "cancelled": cancelled,
        "frozen": ledger.frozen(),
        "summary": summary,
        "foreign_apps_before": foreign_before.splitlines(),
        "foreign_apps_after": foreign_after.splitlines(),
    }
    (root / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
    print(json.dumps(evidence, indent=2, sort_keys=True))
    in_unit = float(evidence.get("gpu_hours") or 0.0)
    lower = float(evidence.get("probe_lower_bound_gpu_hours") or 0.0)
    ok = (
        evidence["unit_state"] == "verified"
        and evidence["frozen"] is None
        and evidence["charge_ok"] is True
        and in_unit > 0.0
        and lower > 0.0
        and evidence["gpu_hours_source"] == "nvidia_smi_session"
    )
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
