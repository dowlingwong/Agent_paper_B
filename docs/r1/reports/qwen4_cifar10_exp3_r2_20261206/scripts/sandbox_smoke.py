#!/usr/bin/env python3
"""Exp 3 revision-2 sandbox smoke: one isolated worker run, no campaign cohort."""
import hashlib
import json
import sys
from pathlib import Path

R = Path("/data1/zli538/paperb_qwen4_20261206/exp3-r2")
B = Path("/data1/zli538/paperb_qwen4_20261206")
HARNESS = R / "harness"
REPO = R / "repo"
PY = "/data1/zli538/paperb_p4_20261127/venv/bin/python"
GPU = "GPU-3719bd35-06de-4674-7c7a-e56136fed589"
CG = __import__("os").environ.get("EXP3_R2_CG", "/sys/fs/cgroup/user.slice/user-1008.slice/user@1008.service/app.slice/qwen4-exp3-r2-worker-cg-20261206.service")


def sha(path):
    return hashlib.file_digest(Path(path).open("rb"), "sha256").hexdigest()


def main():
    sys.path.insert(0, str(HARNESS / "src"))
    sys.path.insert(0, str(REPO))
    from autoresearch.trackg.node_template import load_trackg_node_spec
    from autoresearch.trackg.noise_floor import check_node_pins
    from autoresearch.trackg.runner import ResourceLimits, WorkingCopyRunner
    from r1.c3.train.run import gpu_lease

    spec = json.loads((R / "SPEC.json").read_bytes())
    node = HARNESS / "nodes/mlab_cifar10"
    node_spec = load_trackg_node_spec(HARNESS / "configs/trackg/nodes/mlab_cifar10.yaml")
    data_sha = sha(node / "data/data_manifest.json")
    frozen = check_node_pins(node_spec, node, spec["validation_kit_frozen_sha256"], data_sha)
    out = R / "smoke" / __import__("os").environ.get("EXP3_R2_SMOKE", "sandbox-r2")
    out.mkdir(parents=True, exist_ok=False)
    occupancy = []
    limits = ResourceLimits(gpu_uuids=(GPU,), cpu_list=(0, 1, 2, 3), memory_method="external",
                            external_limit="16G", cgroup_parent=CG,
                            measured_run_seconds=spec["candidate_timeout_census_seconds"])
    with gpu_lease("qwen4-exp3-r2-sandbox-smoke", lock_path=Path("/data1/zli538/r1_locks/gpu7.lock"),
                   log_path=R / "lease-smoke.jsonl", gpu=GPU, run_log=occupancy):
        result = WorkingCopyRunner(node_spec, node, out, frozen_pin=frozen,
                                   protect_paths=(node,)).run(
            "sandbox_smoke", limits, train_seed=33110101, split_seed=33110101,
            interpreter=PY, keep_code_snapshot=False)
    record = dict(result.record)
    record["outcome"] = {"kind": result.outcome.kind, "reason": result.outcome.reason,
                         "value": result.outcome.value}
    record["occupancy"] = occupancy
    record["spec_sha256"] = sha(R / "SPEC.json")
    record["data_manifest_sha256"] = data_sha
    (out / "smoke.json").write_text(json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({"outcome": record["outcome"],
                      "isolation": record.get("isolation"),
                      "smoke_sha256": sha(out / "smoke.json")}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
