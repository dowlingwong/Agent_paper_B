#!/home/dwong/anaconda3/bin/python3
"""Build the final §4A full and first-pair pin files for the /work root."""
from __future__ import annotations

import copy
import datetime
import hashlib
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "/work/dwong/pbc-20261216-19-a4")
TEMPLATES = Path(__file__).resolve().parent / "templates"
CODE_COMMIT = os.environ.get("A4_CODE_COMMIT")
if not CODE_COMMIT or len(CODE_COMMIT) != 40:
    raise SystemExit("A4_CODE_COMMIT must be a full 40-hex commit")
HARNESS_ROOT = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS_ROOT = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
EXPECTED = {
    "roster.json": "499f677f097167d2e941c700576ca9bc545fd0d41ceeffd267e2d22a39ecfbfb",
    "x_model.json": "cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d",
    "donor_counts_by_cell_and_fold.json": "73b81bbfa75baf4318c0db055dd332542e46371622a589530cf94b47b405a4e4",
    "folds.json": "88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984",
    "observed.json": "4fee0fcf7cedf516e21928240a6fd07195e21b384162421c2e1eac6a52ce58f2",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> int:
    for name, expected in EXPECTED.items():
        path = ROOT / name
        if not path.is_file():
            raise SystemExit(f"missing root input: {path}")
        actual = sha256_file(path)
        if actual != expected:
            raise SystemExit(f"digest mismatch for {path}: {actual} != {expected}")
    wrapper = ROOT / "launch_wrapper.py"
    lease = ROOT / "lease_runner.py"
    for path in (wrapper, lease, ROOT / "a4_job.py", ROOT / "a4_start_check.py"):
        if not path.is_file():
            raise SystemExit(f"missing wrapper/helper: {path}")
    roster = json.loads((ROOT / "roster.json").read_text())
    admissible = [f"{row['campaign_id']}:{arm}"
                  for row in roster["starts"] for arm in row["arm_order"]]
    if len(admissible) != 112 or len(set(admissible)) != 112:
        raise SystemExit("roster does not yield 112 distinct campaign:arm ids")
    first = roster["starts"][0]
    first_pair = [f"{first['campaign_id']}:{arm}" for arm in first["arm_order"]]
    if len(first_pair) != 2 or any(x not in admissible for x in first_pair):
        raise SystemExit("first pair ids invalid")
    st = os.statvfs(ROOT)
    free_bytes = int(st.f_bavail) * int(st.f_frsize)
    free_entries = int(st.f_favail)
    storage_values = {
        "schema": "paperb_a4_storage/v1",
        "checked_utc": utc(),
        "root": str(ROOT),
        "filesystem": "/work",
        "free_bytes": free_bytes,
        "free_entries": free_entries,
        "command_free_bytes": f"python3 -c 'import os; s=os.statvfs(\"{ROOT}\"); print(s.f_bavail*s.f_frsize)'",
        "command_free_entries": f"python3 -c 'import os; s=os.statvfs(\"{ROOT}\"); print(s.f_favail)'",
        "per_campaign": {"bytes": 853754, "entries": 127},
        "per_audit_fit_source": {
            "total_fits": 2240, "total_bytes": 19221276, "total_entries": 11972,
            "accounting": "10 fits per shared start configuration + 10 fits per campaign final configuration; plan 1680=10*(56+112) and 30=10*(1+2); ceiling 2240/40",
        },
        "full_projection": {
            "campaigns": 112, "audit_fits": 2240,
            "bytes": 114841724, "entries": 26196,
            "required_free_bytes_twice": 229683448,
            "required_free_entries_twice": 52392,
        },
        "first_pair_projection": {
            "campaigns": 2, "audit_fits": 40,
            "bytes": 2050746, "entries": 468,
            "required_free_bytes_twice": 4101492,
            "required_free_entries_twice": 936,
        },
        "start_check": {
            "multiplier": 2,
            "rule": "free_bytes >= 2*remaining_need_bytes and free_entries >= 2*remaining_need_entries",
            "script": str(ROOT / "a4_start_check.py"),
            "prints": ["free_bytes", "free_entries"],
            "when": "before the first start and before every resume",
        },
        "note": "All durable writes, pins, inputs, output, locks and receipts are under /work/dwong/pbc-20261216-19-a4; worker env, pydeps and harness are read in place from /ceph; nothing under /ceph/dwong is written.",
    }
    bindings = {
        "x_model": {"path": str(ROOT / "x_model.json"), "sha256": EXPECTED["x_model.json"]},
        "donor_counts": {"path": str(ROOT / "donor_counts_by_cell_and_fold.json"),
                         "sha256": EXPECTED["donor_counts_by_cell_and_fold.json"]},
        "folds": {"path": str(ROOT / "folds.json"), "sha256": EXPECTED["folds.json"]},
        "seed_registry": {"path": str(ROOT / "roster.json"), "sha256": EXPECTED["roster.json"]},
    }
    limits_common = {
        "pair_hours_first": 25.1,
        "pair_hours_retry": 2.5,
        "charged_runs_first": 2240,
        "charged_runs_retry": 224,
        "manager_requests_first": 8960,
        "manager_requests_retry": 896,
        "audit_cpu_hours": 4.3,
        "max_attempts": 2,
        "manager_request_timeout_s": 600.0,
        "bounded_pair_hours_per_campaign": 25.1 / 112,
    }
    def make(base_name: str, first_pair_file: bool) -> dict:
        base = json.loads((TEMPLATES / base_name).read_text())
        doc = copy.deepcopy(base)
        doc["code_commit"] = CODE_COMMIT
        doc["repo_root"] = str(ROOT / "src")
        doc["harness_root"] = str(HARNESS_ROOT)
        doc["observed_path"] = str(ROOT / "observed.json")
        doc["durable_root"] = str(ROOT)
        doc["batch_output_root"] = str(ROOT / "batch-output")
        doc["durable_root_storage"] = copy.deepcopy(storage_values)
        doc["storage"] = copy.deepcopy(storage_values)
        doc["a4_pins"]["x_model"]["path"] = str(ROOT / "x_model.json")
        doc["a4_pins"]["x_model"]["sha256"] = EXPECTED["x_model.json"]
        doc["bindings"] = copy.deepcopy(bindings)
        limits = dict(limits_common)
        limits["audit_fits"] = 40 if first_pair_file else 2240
        doc["limits"] = limits
        doc["admissible_campaign_ids"] = first_pair if first_pair_file else list(admissible)
        doc["first_pair_campaign_ids"] = list(first_pair)
        doc["launch_wrapper"] = {"path": str(wrapper), "sha256": sha256_file(wrapper)}
        doc["lease_runner"] = {"path": str(lease), "sha256": sha256_file(lease)}
        doc["lease_lock_dir"] = str(ROOT / "r1_locks")
        doc["lease_record_dir"] = str(ROOT / "lease-records")
        doc["lease_scope"] = "deepthought2 L40S card 0 proposer / card 1 sidecar; Paper B §4A own-job flock lease"
        doc["cpu_affinity"] = "80-87"
        doc["cpu_affinity_list"] = list(range(80, 88))
        doc["d3"]["route"]["cpu_affinity"] = "80-87"
        doc["d3"]["route"]["environment"]["site_packages_extra"] = str(PYDEPS_ROOT)
        doc["d3"]["route"]["controller_environment"]["site_packages_extra"] = str(PYDEPS_ROOT)
        doc["d3"]["route"]["sidecar_runtime"]["site_packages_extra"] = str(PYDEPS_ROOT)
        doc["d3"]["route"]["controller_environment"]["note"] = (
            "Controller environment: pinned anaconda interpreter with durable pydeps read in place "
            "at /ceph/dwong/pbc-20261216-16-a4/pydeps; launch wrapper applies and checks CPU set 80-87."
        )
        doc["d3"]["route"]["environment"]["note"] = (
            "Worker environment: frozen venv read in place; launch wrapper puts it first on PATH, "
            "checks the interpreter and package versions, and verifies CPU affinity 80-87 in children."
        )
        doc["d3"]["route"]["sidecar_runtime"]["note"] = (
            "Sidecar environment: same anaconda interpreter and durable pydeps read in place; "
            "service-start memory floors unchanged."
        )
        # No /tmp path may remain anywhere in the pin file.
        def walk(value):
            if isinstance(value, dict):
                for v in value.values():
                    if walk(v):
                        return True
            elif isinstance(value, list):
                for v in value:
                    if walk(v):
                        return True
            elif isinstance(value, str) and (value.startswith("/tmp/") or value == "/tmp"):
                return True
            return False
        if walk(doc):
            raise SystemExit(f"{base_name}: /tmp path remains in pins")
        return doc
    full = make("pins-full.base.json", False)
    first_doc = make("pins-first-pair.base.json", True)
    (ROOT / "pins-full.json").write_text(json.dumps(full, indent=1, sort_keys=True, allow_nan=False) + "\n")
    (ROOT / "pins-first-pair.json").write_text(json.dumps(first_doc, indent=1, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({
        "root": str(ROOT),
        "pins_full_sha256": sha256_file(ROOT / "pins-full.json"),
        "pins_first_pair_sha256": sha256_file(ROOT / "pins-first-pair.json"),
        "launch_wrapper_sha256": sha256_file(wrapper),
        "lease_runner_sha256": sha256_file(lease),
        "free_bytes": free_bytes,
        "free_entries": free_entries,
        "first_pair_ids": first_pair,
        "admissible_count": len(admissible),
    }, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
