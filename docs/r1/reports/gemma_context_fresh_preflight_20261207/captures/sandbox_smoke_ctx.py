#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
R = Path("/data1/zli538/paperb_gemma_context_20261207/fresh-20261207")
PY = "/data1/zli538/paperb_p4_20261127/venv/bin/python"
GPU = "GPU-3b36edea-1a09-a37e-aa42-8277c7319e77"
CG = "/sys/fs/cgroup/user.slice/user-1008.slice/user@1008.service/app.slice/gemma-context-worker-cg-20261207.service"

def sha(path):
    return hashlib.file_digest(Path(path).open("rb"), "sha256").hexdigest()

def main():
    spec_path, harness, out, tag = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    sys.path.insert(0, str(harness / "src"))
    sys.path.insert(0, str(R / "repo"))
    from autoresearch.trackg.node_template import load_trackg_node_spec
    from autoresearch.trackg.noise_floor import check_node_pins
    from autoresearch.trackg.runner import ResourceLimits, WorkingCopyRunner
    from r1.c3.train.run import gpu_lease
    spec = json.loads(Path(spec_path).read_bytes())
    node = harness / "nodes/mlab_cifar10"
    node_spec = load_trackg_node_spec(harness / "configs/trackg/nodes/mlab_cifar10.yaml")
    data_sha = sha(node / "data/data_manifest.json")
    frozen = check_node_pins(node_spec, node, spec["validation_kit_frozen_sha256"], data_sha)
    out.mkdir(parents=True, exist_ok=False)
    occupancy = []
    limits = ResourceLimits(gpu_uuids=(GPU,), cpu_list=(0, 1, 2, 3), memory_method="external",
                            external_limit="16G", cgroup_parent=CG,
                            measured_run_seconds=spec["candidate_timeout_census_seconds"])
    with gpu_lease(f"gemma-context-sandbox-{tag}", lock_path=Path("/data1/zli538/r1_locks/gpu6.lock"),
                   log_path=R / "lease-smoke.jsonl", gpu=GPU, run_log=occupancy):
        result = WorkingCopyRunner(node_spec, node, out, frozen_pin=frozen,
                                   protect_paths=(node,)).run(
            "sandbox_smoke", limits, train_seed=33210101, split_seed=33210101,
            interpreter=PY, keep_code_snapshot=False)
    record = dict(result.record)
    record["outcome"] = {"kind": result.outcome.kind, "reason": result.outcome.reason,
                         "value": result.outcome.value}
    record["occupancy"] = occupancy
    record["spec_sha256"] = sha(spec_path)
    record["data_manifest_sha256"] = data_sha
    (out / "smoke.json").write_text(json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({"tag": tag, "outcome": record["outcome"],
                      "isolation": record.get("isolation"),
                      "smoke_sha256": sha(out / "smoke.json")}, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
