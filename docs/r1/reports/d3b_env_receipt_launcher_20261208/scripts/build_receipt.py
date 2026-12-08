"""Build the launcher-compatible D.3b campaign environment receipt.

compute/20261208-01, card section "D.3b environment receipt: launcher schema
(8 Dec 13:05)".  Keeps the original nested receipt intact and adds the nine
new top-level fields that the reviewed launcher reads (`schema` was already
top-level in the original), plus the install-evidence digest and the
same-overlay A3 train/dev reproduction digests.

Reads the reviewed summary JSONs only: scored train/dev only; the feature
tables were loaded in full, as in the A3 fit; no labels read.
"""
import hashlib
import json
import sys
from pathlib import Path

RUN = Path(sys.argv[1])
INP = RUN / "inputs"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fail(message):
    raise SystemExit(f"BUILD_FAIL: {message}")


def load(path):
    return json.loads(Path(path).read_text())


orig = load(INP / "env-receipt.json")
binding = load(INP / "binding.json")
m6 = load(INP / "a3_reproduction_traindev.json")
install = load(INP / "install-evidence.json")
run1 = load(RUN / "a3-traindev-run-1.json")
run2 = load(RUN / "a3-traindev-run-2.json")
h1 = sha(RUN / "a3-traindev-run-1.json")
h2 = sha(RUN / "a3-traindev-run-2.json")
install_sha = sha(INP / "install-evidence.json")
if install_sha != "8a668ad016246923cde59d5a409ea3c96d725dda464b71c3ec6e5e12bc45abf6":
    fail(f"install evidence digest differs: {install_sha}")

if h1 != h2:
    fail(f"the two installed-overlay runs differ: {h1} != {h2}")

# The two runs must reproduce the reviewed m6 receipt on every numeric and
# provenance field.  sys_path differs by construction (installed overlay vs the
# rehearsal overlay) and is recorded separately.
compare_keys = (
    "python",
    "record_sha256",
    "restriction",
    "all_gate_source_rows",
    "all_gate_source_split_counts",
    "n_targets",
    "a3",
    "gate_sources",
    "table_rows",
    "exact_rows",
    "max_abs_diff",
    "n_over_1e_12",
    "n_nonzero_rows",
    "min_nonzero_diff",
    "max_nonzero_diff",
    "distinct_diffs",
    "distinct_diffs_rounded15",
)
for key in compare_keys:
    if run1.get(key) != m6.get(key):
        fail(f"run1 {key} differs from the reviewed m6 receipt: {run1.get(key)!r} != {m6.get(key)!r}")
    if run2.get(key) != m6.get(key):
        fail(f"run2 {key} differs from the reviewed m6 receipt: {run2.get(key)!r} != {m6.get(key)!r}")

max_abs = m6["max_abs_diff"]
if not (isinstance(max_abs, (int, float)) and 0 <= max_abs <= 1e-12):
    fail(f"m6 max_abs_diff outside the launcher bound: {max_abs!r}")
if m6.get("n_targets") != 3355 or m6.get("n_over_1e_12") != 0:
    fail("m6 row counts are not the reviewed train/dev-only result")

# Binding values must agree with the reviewed install receipt before they are
# promoted to top level.
checks = {
    "lock_sha256": (binding["lock_sha256"], "d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06"),
    "overlay_path": (orig["overlay"]["path"], "/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208"),
    "overlay_tree_sha256": (orig["overlay"]["tree_sha256"], "daece9a84e2eda0d96596e69bb9005c6824ba446861a8f9b45d7a94c69eb1528"),
    "a3_booster_sha256": (orig["a3"]["booster_sha256"], "0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3"),
    "a3_calibration_sha256": (orig["a3"]["calibration_sha256"], "dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8"),
    "a3_reproduction_receipt_sha256": (sha(INP / "a3_reproduction_traindev.json"), "7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc"),
}
for name, (got, want) in checks.items():
    if got != want:
        fail(f"{name} differs from the reviewed value: {got} != {want}")

install_checks = {
    "overlay_path": (install["overlay_path"], orig["overlay"]["path"]),
    "requirements_lock_sha256": (install["requirements_lock_sha256"], binding["lock_sha256"]),
    "campaign_venv_freeze_sha256": (install["campaign_venv_freeze_sha256"], "4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6"),
    "audit_shim_tree_sha256": (install["audit_shim_tree_sha256"], "b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804"),
    "a3_reproduction_receipt_sha256": (install["a3_reproduction_receipt_sha256"], "7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc"),
}
for name, (got, want) in install_checks.items():
    if got != want:
        fail(f"install evidence {name} differs from the reviewed value: {got} != {want}")

# Optional supporting pair: the same script with default thread counts.  It is
# the same bytes as the pinned-thread pair when present; record it explicitly.
dt1_path = RUN / "a3-traindev-defaultthreads-run-1.json"
dt2_path = RUN / "a3-traindev-defaultthreads-run-2.json"
default_threads = None
if dt1_path.is_file() and dt2_path.is_file():
    d1, d2 = sha(dt1_path), sha(dt2_path)
    default_threads = {
        "run_1_sha256": d1,
        "run_2_sha256": d2,
        "runs_identical": d1 == d2,
        "equal_to_pinned_runs": d1 == h1,
    }
    if not (default_threads["runs_identical"] and default_threads["equal_to_pinned_runs"]):
        fail("the default-thread supporting pair differs from the pinned pair")

receipt = dict(orig)  # keep every nested field of the reviewed receipt
receipt.update({
    "schema": "r1_d3b_campaign_environment/v1",
    "lock_sha256": binding["lock_sha256"],
    "overlay_path": orig["overlay"]["path"],
    "overlay_tree_sha256": orig["overlay"]["tree_sha256"],
    "a3_booster_sha256": orig["a3"]["booster_sha256"],
    "a3_calibration_sha256": orig["a3"]["calibration_sha256"],
    "a3_train_dev_only": True,
    "a3_deterministic": True,
    "a3_max_abs_diff": max_abs,
    "a3_reproduction_receipt_sha256": checks["a3_reproduction_receipt_sha256"][0],
    "a3_predictions_sha256": binding["a3_predictions_sha256"],
    "a3_deterministic_run_1_sha256": h1,
    "a3_deterministic_run_2_sha256": h2,
    "a3_deterministic_runs_identical": True,
    "a3_deterministic_scope": (
        "scored train/dev only; the feature tables were loaded in full, as in the A3 fit; "
        "no labels read"
    ),
    "a3_deterministic_default_threads": default_threads,
    "a3_deterministic_code_commit": "64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda",
    "a3_deterministic_environment": (
        "installed overlay /data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208 "
        "after the audit shim; campaign interpreter 3.11.12"
    ),
    "install_evidence": {
        "sha256": install_sha,
        "overlay_path": install["overlay_path"],
        "requirements_lock_sha256": install["requirements_lock_sha256"],
        "campaign_venv_freeze_sha256": install["campaign_venv_freeze_sha256"],
        "audit_shim_tree_sha256": install["audit_shim_tree_sha256"],
        "a3_reproduction_receipt_sha256": install["a3_reproduction_receipt_sha256"],
    },
    "derived_from": {
        "install_env_receipt_sha256": sha(INP / "env-receipt.json"),
        "install_binding_sha256": sha(INP / "binding.json"),
        "install_evidence_sha256": install_sha,
        "a3_m6_receipt_sha256": sha(INP / "a3_reproduction_traindev.json"),
        "env_record_branch_tip": "6e0c14ecebe1db93a9b1c85d6319460893a64ba7",
    },
    "supersedes": (
        "docs/r1/reports/d3b_campaign_environment_20261208/captures/env-receipt.json "
        "(nested form); that file is kept byte-identical"
    ),
})

out = RUN / "env-receipt-launcher.json"
out.write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")

check = {
    "schema": "r1_d3b_campaign_environment_launcher_check/v1",
    "receipt": str(out),
    "receipt_sha256": sha(out),
    "run_1_sha256": h1,
    "run_2_sha256": h2,
    "runs_identical": True,
    "matches_reviewed_m6": True,
    "n_targets": m6["n_targets"],
    "exact_rows": m6["exact_rows"],
    "max_abs_diff": max_abs,
    "n_over_1e_12": m6["n_over_1e_12"],
    "top_level_fields_present": sorted(
        key for key in (
            "schema", "lock_sha256", "overlay_path", "overlay_tree_sha256",
            "a3_booster_sha256", "a3_calibration_sha256", "a3_train_dev_only",
            "a3_deterministic", "a3_max_abs_diff", "a3_reproduction_receipt_sha256",
        ) if key in receipt
    ),
    "new_top_level_fields": [
        "lock_sha256", "overlay_path", "overlay_tree_sha256", "a3_booster_sha256",
        "a3_calibration_sha256", "a3_train_dev_only", "a3_deterministic",
        "a3_max_abs_diff", "a3_reproduction_receipt_sha256",
    ],
    "install_evidence_sha256": install_sha,
    "a3_deterministic_default_threads": default_threads,
    "sys_path_run_1": run1["sys_path"],
}
(RUN / "env-receipt-launcher-check.json").write_text(json.dumps(check, sort_keys=True, indent=2) + "\n")
print(json.dumps(check, sort_keys=True, indent=2))
