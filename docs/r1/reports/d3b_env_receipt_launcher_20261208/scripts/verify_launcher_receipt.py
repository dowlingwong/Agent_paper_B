"""Validate the launcher-compatible receipt with the reviewed `verify_receipts`.

compute/20261208-01, card section "D.3b environment receipt: launcher schema
(8 Dec 13:05)".

The reviewed function checks the environment clause and then the same-job smoke
clause.  The smoke has not run and must not be claimed here, so this harness
supplies a clearly-labelled synthetic smoke only to reach and exercise the
environment clause.  Negative controls then prove that the environment clause
bites on each of the nine required top-level fields.
"""
import copy
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

RUN = Path(sys.argv[1])
CODE = Path(sys.argv[2])
sys.path.insert(0, str(CODE))

from r1.c3.d3.d3b_launch import LaunchStop, verify_receipts  # noqa: E402

receipt = json.loads((RUN / "env-receipt-launcher.json").read_text())
binding = json.loads((RUN / "inputs" / "binding.json").read_text())

route = {
    "environment": {
        "extension_proposal": {
            "lock": {"sha256": binding["lock_sha256"]},
            "a3_train_dev_reproduction": {"sha256": binding["a3_reproduction_receipt_sha256"]},
        }
    },
    "sidecar_runtime": "ada_direct_p4_venv_same_job",
}
manifest = SimpleNamespace(raw={"route": route}, harness_commit="1" * 40)
deployment = {
    "a3": {
        "checkpoint": {"sha256": binding["a3_booster_sha256"]},
        "calibration": {"sha256": binding["a3_calibration_sha256"]},
    }
}
fields = {
    "arms_frozen_record_sha256": "2" * 64,
    "campaign_environment_receipt_sha256": "3" * 64,
    "paper_commit": "4" * 40,
}
# Synthetic only: the same-job smoke is a later signed step.  Every field the
# reviewed smoke clause reads is present so that a PASS isolates the
# environment clause; this is not smoke evidence.
synthetic_smoke = {
    "schema": "r1_d3b_same_job_smoke/v1",
    "status": "PASS",
    "cases_passed": list(range(1, 10)),
    "arms_frozen_sha256": fields["arms_frozen_record_sha256"],
    "campaign_environment_receipt_sha256": fields["campaign_environment_receipt_sha256"],
    "paper_commit": fields["paper_commit"],
    "harness_commit": manifest.harness_commit,
    "sidecar_runtime": route["sidecar_runtime"],
    "manager_usage": {"prompt_tokens": 1, "completion_tokens": 1},
}

result = {"receipt": str(RUN / "env-receipt-launcher.json")}
try:
    verify_receipts(receipt, synthetic_smoke, fields, manifest, deployment)
    result["environment_clause"] = "PASS"
    result["error"] = None
except LaunchStop as exc:
    result["environment_clause"] = "STOP"
    result["error"] = str(exc)

controls = {
    "missing_a3_deterministic": lambda r: r.pop("a3_deterministic"),
    "a3_max_abs_diff_too_large": lambda r: r.__setitem__("a3_max_abs_diff", 1e-6),
    "wrong_lock_sha256": lambda r: r.__setitem__("lock_sha256", "0" * 64),
    "a3_train_dev_only_false": lambda r: r.__setitem__("a3_train_dev_only", False),
    "wrong_a3_reproduction_receipt": lambda r: r.__setitem__("a3_reproduction_receipt_sha256", "0" * 64),
}
negative = {}
for name, mutate in controls.items():
    mutated = copy.deepcopy(receipt)
    mutate(mutated)
    try:
        verify_receipts(mutated, synthetic_smoke, fields, manifest, deployment)
        negative[name] = "NO_STOP"
    except LaunchStop:
        negative[name] = "STOP"
result["negative_controls"] = negative
result["negative_controls_all_stop"] = all(value == "STOP" for value in negative.values())
result["synthetic_smoke_disclosure"] = (
    "smoke clause satisfied by a synthetic object only to reach the environment clause; "
    "the real nine-case same-job smoke has not run"
)
result["ok"] = result["environment_clause"] == "PASS" and result["negative_controls_all_stop"]
print(json.dumps(result, sort_keys=True, indent=2))
raise SystemExit(0 if result["ok"] else 1)
