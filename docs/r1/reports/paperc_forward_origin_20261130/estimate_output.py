#!/usr/bin/env python3
"""Conservative output-size estimate for Paper C measurement (b).

Label-free planning arithmetic. It uses the draft run spec's population and a
representative audit-journal row built from the spec's `expected_worker` block
and the `worker_runtime()` fields the reviewed audit code writes. Event and
ledger sizes are explicit upper bounds; nothing is run and no data is read.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SPEC = ROOT / "docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json"

# Upper bounds per root. The event store carries 80 LLM calls, ~40 proposal
# events and campaign lifecycle events; 16 KiB per event is a deliberately
# loose bound because prompts/responses are text.
EVENTS_PER_ROOT = 200
EVENT_BYTES = 16 * 1024
LEDGER_ROWS_PER_ROOT = 20
LEDGER_ROW_BYTES = 8 * 1024
FIXED_FILES_PER_ROOT = 128 * 1024  # spec, worker_runtime, result, STOP margin
AUDIT_ROW_BYTES_MEASURED = 1073  # real audited row upper bound (tabular_mlp)
MARGIN_FACTOR = 4  # reported "planning bound" = 4x the expected figure


def representative_audit_row(expected_worker: dict) -> bytes:
    """Conservative journal-row model.

    Guarded-first measure() currently writes only the nested `expected_worker`; the
    parallel audit path also writes `node` and `config_hash`. Including both here
    overstates the row slightly and keeps the estimate safe for either path.
    """
    row = {
        "node": "tabular_mlp",
        "config_hash": "0" * 20,
        "expected_worker": expected_worker,
        "seed": 10901000,
        "success": True,
        "failure": None,
        "metric": 0.123456789,
        "changed_files": False,
        "wall_seconds": 1.2345,
        "worker_runtime": {
            "worker_python": "/ceph/dwong/r1_prepare_20261025/venv/bin/python3",
            "worker_python_realpath": "/ceph/dwong/r1_prepare_20261025/venv/bin/python3",
            "prefix": "/ceph/dwong/r1_prepare_20261025/venv",
            "base_prefix": "/usr",
            "versions": {"scikit-learn": "1.8.0", "numpy": "2.4.4",
                         "scipy": "1.17.1", "pandas": "3.0.3"},
            "package_list_sha256": "0" * 64,
            "worker_command_python": "/ceph/dwong/r1_prepare_20261025/venv/bin/python3",
        },
    }
    return (json.dumps(row, sort_keys=True) + "\n").encode()


def main() -> int:
    spec = json.loads(SPEC.read_text())
    roots = len(spec["roots"])
    lim = spec["limits"]
    audit_rows_per_root = (lim["max_unique_audit_configurations_per_root"]
                           * lim["audit_seeds_per_root_configuration"])
    audit_row = max(len(representative_audit_row(spec["expected_worker"])),
                    AUDIT_ROW_BYTES_MEASURED)

    expected_per_root = (
        audit_rows_per_root * audit_row
        + EVENTS_PER_ROOT * EVENT_BYTES
        + LEDGER_ROWS_PER_ROOT * LEDGER_ROW_BYTES
        + FIXED_FILES_PER_ROOT
    )
    expected = expected_per_root * roots
    bound = expected * MARGIN_FACTOR

    out = {
        "schema": "paperc_measure_b_output_estimate/1",
        "spec_sha256": hashlib.sha256(SPEC.read_bytes()).hexdigest(),
        "roots": roots,
        "charged_runs_per_root": lim["charged_candidate_runs_per_root"],
        "audit_rows_per_root": audit_rows_per_root,
        "audit_journal_row_bytes": audit_row,
        "assumptions": {
            "events_per_root": EVENTS_PER_ROOT,
            "event_bytes": EVENT_BYTES,
            "ledger_rows_per_root": LEDGER_ROWS_PER_ROOT,
            "ledger_row_bytes": LEDGER_ROW_BYTES,
            "fixed_files_per_root": FIXED_FILES_PER_ROOT,
            "margin_factor": MARGIN_FACTOR,
            "note": "upper bounds; no output was produced by this estimate",
        },
        "expected_bytes": expected,
        "expected_mib": round(expected / (1024 * 1024), 2),
        "planning_bound_bytes": bound,
        "planning_bound_mib": round(bound / (1024 * 1024), 2),
        "work_free_bytes": 4698112 * 1024,
        "work_free_gib": round(4698112 * 1024 / (1024 ** 3), 2),
        "expected_share_of_work_free": round(expected / (4698112 * 1024), 6),
        "bound_share_of_work_free": round(bound / (4698112 * 1024), 6),
        "recommendation": "move paths.out to /ceph; keep paths.scratch on /tmp",
        "reason": ("the output is small enough to fit, but /work/dwong is 98% used "
                   "with only 4.48 GiB free; /ceph has 331.25 TiB free and already "
                   "holds the spec's seal path"),
    }
    print(json.dumps(out, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
