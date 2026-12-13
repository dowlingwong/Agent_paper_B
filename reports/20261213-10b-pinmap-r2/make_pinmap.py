#!/usr/bin/env python3
"""Render the revised D.3c launch pin map (compute/20261213-10, P-1..P-3 recheck).

No remote access; every value here was read from TASL-2/TASL-7 on 13 Dec 2026
(see pinmap-r2.md and checks/).  This script only formats the proposal.
"""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent

ROOT = "/home/dowling/r1_tracks/d3c_smoke_20261213a"
LAUNCH = f"{ROOT}/launch-r2/paper"
HARNESS = f"{ROOT}/launch-r2/harness"
TRACKP_PY = "/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3"
TORCH312_PY = "/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python"
LAUNCHER = f"{ROOT}/runtime/d3c_sidecar_launcher.py"
ADAPTER = f"{ROOT}/runtime/d3c_health_adapter.py"
OWNER = "7a15dce3a3c69c15a68f294ee329eac11b0a007f860eea4eba83b3fa8b7d2d6f"
LAUNCH_ID = "d3c-smoke-20261213b"
ATTEMPT_ROOT = f"{ROOT}/attempts/{LAUNCH_ID}/launch-01"
LAUNCH_JSON = f"{ROOT}/runtime/launch.json"
RUNTIME_JSON = f"{ROOT}/runtime/runtime.json"
INTENT = f"{ROOT}/runtime/intents/{LAUNCH_ID}-launch-01.json"
SIDECAR_PORT = 8765
PROPOSER_BASE = "http://100.106.74.51:8096/v1"
GPU = "GPU-4d623e76-7587-ee15-a633-46f60d220d94"
CGROUP_UNIT = f"d3c-smoke-worker-{LAUNCH_ID}"
CGROUP = ("/sys/fs/cgroup/user.slice/user-1008.slice/user@1008.service/app.slice/"
          f"{CGROUP_UNIT}.scope")

PAPER_PINS = {
    "r1/c3/d3c_features.py": "4a296bf35c1985021e1c9ca9a5043c75ad54cfc918b6be6cf5c2811862be729e",
    "r1/c3/d3c_namespaces.py": "72dbf25d3fbcd7e6225c6149a8209dec70b176977dd2b8a141e0fc5dae6dc165",
    "r1/c3/d3c_outcome.py": "da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca",
    "r1/c3/d3c_sidecar.py": "d1007edcf9839784985be1749f8b7dc6dbd17e786093b61e5cd837c38d30e851",
    "r1/c3/d3c_runner.py": "e71b294856151965b3049bd7af8be1b5be539cf46c141a1f349296d07cdcc375",
    "r1/c3/d3c_audit.py": "dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e",
    "r1/c3/d3c_placement.py": "2e5d82fe5281e2862882ae793b3307ce3d83f964b3e8939739b1015acedf6743",
    "r1/c3/d3c_tree.py": "863bb247e31d65aeaa74d5ae56de9c18e71a237b19bf14aa5a87043bc3e591cd",
    "sweep2/t1_tasl/g5_features.py": "b857da4026b7f354b56114f898fd356d4d4cd3960b1f9187e214e4c4f5f8d047",
    "r1/c3/prior_model.py": "4418c08343f573262c052876af62c23a4fdb6d1638e93ae33fd0435d07c01fc9",
    "r1/c3/d3_sidecar.py": "dd35e2e687927d36253635bdfb17f0fc028c96ab7caacb78d48d2eb256ce813e",
    "r1/c3/serve.py": "70062c60e2d987d7b2368e12965d48ff9f08819e64e20840150d1ce30ba73a5e",
    "r1/c3/d3/learned.py": "edc3a2aada2e9d7c1d8ff5692da83349743c7be8733033b915003e34f4bc3f71",
    "r1/c3/d3c_smoke.py": "d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4",
    "r1/c3/d3c_control.py": "9fe873d44b29f75ee8bd0f5c97d6a002051d6f7c606523d8e72f744d2ee827f3",
    "r1/tests/fixtures/d3c_fixed_smoke/SHA256SUMS": "8b1840a50d0dc738083bc0660bf2da7f0b9c70efb9af0fd20d5c0d137329fd2d",
    "r1/tests/fixtures/d3c_fixed_smoke/e1_record.json": "f9948ba0979266154cb7ef7121ef2fdf8b07af87c55f2da2c24775549a8b859a",
    "r1/tests/fixtures/d3c_fixed_smoke/expected.json": "ce106d9e09f3398e0081496211ca90ca8acf2b67d2b5ccb850a6863f70bd9a01",
    "r1/tests/fixtures/d3c_fixed_smoke/baseline_receipt.json": "7fd5c303180a1226945170661f5383b1875c46b035f23d22b542301f7a65aee1",
    "r1/tests/fixtures/d3c_fixed_smoke/a0_proposals.json": "9da47750cc724b90f5d91fb639ddd5176914eb28a72652328506487a62a17ac0",
    "r1/tests/fixtures/d3c_fixed_smoke/controlled_proposals.json": "bd51f1718aeacde99f398796205f47cb3cf03beb8361c0452d9670a381112e05",
    "r1/tests/fixtures/d3c_fixed_smoke/node_spec.json": "2c177489dfea61b2550f85f929ae19cccc4e11a6976d3e2c0bfc98a55f505be2",
    "r1/tests/fixtures/d3c_fixed_smoke/README.md": "31bda5e9a7c135085eda1837c11aa7a024131dfc179a60e311621d2f6a3755ef",
    "docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md": "7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9",
    "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md": "4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178",
    "docs/r1/reports/arms_t1_20261206/a1_a2_constants.json": "6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c",
    "docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json": "8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd",
    "r1/scripts/configs/trackp_ada_v1.json": "bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908",
    "sweep2/t1_tasl/g1b_tasl_spec.json": "7ff3c95b963a2f1690461ca58dc98bec7ad79e31ccbbe159c57004716a8cc5f7",
}
HARNESS_PINS = {
    "src/autoresearch/trackg/campaign_v2_diff.py": "f9b637770d7d1d957c1ba1e8bb95439e72f7d1e216245233bbd5c4a4e6d650e9",
    "src/autoresearch/trackg/controller_v2_diff.py": "dd5bfbd2e1524530e2c9f3ffcfe2c7447eea2059bf3bc2983147489f3025c746",
    "tests/trackg/test_trackg_d3c_c123_integration.py": "35549596fd32daddac08d3aad9eac03d6dff6240063b466c68bf68a30ee5c3b8",
    "tests/trackg/test_trackg_d3c_verify_seed_provider.py": "afd41ee146a0e52fda91613ae2d86b745939ed6b8675e95872553a679c847251",
}
assert len(PAPER_PINS) == 29, len(PAPER_PINS)
assert len(HARNESS_PINS) == 4


def mapping_sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def write_json(name, payload):
    text = json.dumps(payload, indent=1, sort_keys=True, allow_nan=False) + "\n"
    (OUT / name).write_text(text)
    return hashlib.sha256(text.encode()).hexdigest()


proposer_identity = {
    "model": "gemma4_31b",
    "base_url": PROPOSER_BASE,
    "model_file_sha256": "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75",
    "server_build_sha256": "b70f488248ba6c77c1a0750ba666e08d827fc42cfdac918726b6704aaca47d8b",
    "context_tokens": 32768,
    "thinking": False,
    "schema": "manager_proposal/v2-diff",
    "cache_prompt": False,
}
identity_sha = write_json("proposer_identity.json", proposer_identity)

placement = {
    "schema": "r1_d3c_sidecar_request/v1",
    "host": "TASL-2",
    "mode": "beside_worker",
    "worker_gpu_uuid": GPU,
    "sidecar_gpu_uuid": GPU,
    "endpoint_gpu_uuid": GPU,
    "required_worker_mib": 1024,
    "required_sidecar_mib": 9360,
    "headroom_mib": 2048,
    "max_foreign_processes": 0,
    "deployment_digest": "a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e",
    "lease_path": "/home/dowling/r1_locks/gpu0.lock",
}

runtime = {
    "schema": "d3c_smoke_runtime/v1",
    "harness_root": HARNESS,
    "node_spec_path": f"{ROOT}/runtime/node_spec.json",
    "node_dir": f"{ROOT}/node/mlgym_fmnist",
    "constants_path": f"{LAUNCH}/docs/r1/reports/arms_t1_20261206/a1_a2_constants.json",
    "arms_record_path": f"{LAUNCH}/docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md",
    "a3_artifacts": f"{ROOT}/artefacts",
    "a5_artifacts": f"{ROOT}/artefacts",
    "a5_base": "/home/dowling/r1_trackp/models/Qwen__Qwen3.5-4B-Base@1001bb4d826a",
    "a5_host_config": f"{LAUNCH}/r1/scripts/configs/trackp_ada_v1.json",
    "a5_manifest_path": f"{LAUNCH}/docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json",
    "proposer": {"base_url": PROPOSER_BASE, "model": "gemma4_31b", "max_tokens": 4096,
                 "temperature": 0.2, "cache_prompt": False},
    "sidecar_url": f"http://127.0.0.1:{SIDECAR_PORT}",
    "sidecar_command": [TRACKP_PY, "-I", "-B", LAUNCHER, "--launch", LAUNCH_JSON, "--runtime",
                        RUNTIME_JSON, "--paper", LAUNCH, "--record", INTENT, "--owner", OWNER,
                        "--port", str(SIDECAR_PORT)],
    "sidecar_runtime_path": LAUNCHER,
    "interpreter": TORCH312_PY,
    "measured_run_seconds": 122.385,
    "timeout_basis_path": f"{LAUNCH}/sweep2/t1_tasl/g1b_tasl_spec.json",
    "timeout_basis_sha256": "7ff3c95b963a2f1690461ca58dc98bec7ad79e31ccbbe159c57004716a8cc5f7",
    "placement": placement,
    "worker_runtime_path": f"{ROOT}/runtime/worker_runtime_torch312.json",
    "dataset_manifest_path": "/home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist/data_manifest.json",
    "lease_paths": ["/home/dowling/r1_locks/gpu0.lock", "/home/dowling/r1_locks/cpus-0-3.lock",
                    "/home/dowling/r1_locks/cpus-4-7.lock"],
    "own_pids": ["<STEP3_TMUX_LAUNCH_SHELL_PID>"],
    "worker_pids": [],
    "unisolated_reason": "the reviewed FMNIST node spec declares the harness isolation block; no waiver",
    "worker_cpu_list": [0, 1, 2, 3, 4, 5, 6, 7],
    "worker_memory_limit": "8G",
    "worker_cgroup_parent": "<STEP3_DELEGATED_SCOPE_PATH>",
    "paper_file_pins": PAPER_PINS,
    "harness_file_pins": HARNESS_PINS,
    "fixture_e1_record_path": f"{LAUNCH}/r1/tests/fixtures/d3c_fixed_smoke/e1_record.json",
    "fixture_e1_record_sha256": "f9948ba0979266154cb7ef7121ef2fdf8b07af87c55f2da2c24775549a8b859a",
    "proposer_identity_path": f"{ROOT}/runtime/proposer_identity.json",
    "proposer_identity_sha256": identity_sha,
    "proposer_attestation_path": f"{ROOT}/runtime/proposer_attestation.json",
    "proposer_attestation_sha256": "<STEP2_ATTESTATION_SHA256>",
    # Extra runtime keys (the driver's required set is a subset; these bind the
    # adapter, server argv and the worker scope to the addendum record).
    "driver_interpreter": TRACKP_PY,
    "proposer_adapter": {
        "path": ADAPTER,
        "sha256": "02e745223e5cc35eb64a10c9d1e103740ceb32637a55a7d8a6a61be4cce51c8d",
        "argv": ["python3", ADAPTER, "--bind", "100.106.74.51", "--port", "8096", "--pid",
                 "<LLAMA_PID>", "--lease", "/home/dowling/r1_locks/gpu0.lock"],
        "upstream": "127.0.0.1:8095",
    },
    "proposer_server": {
        "binary": "/home/dowling/exam-x/work/llama.cpp/build-exam/bin/llama-server",
        "binary_sha256": "b70f488248ba6c77c1a0750ba666e08d827fc42cfdac918726b6704aaca47d8b",
        "model": "/home/dowling/exam-x/models/gemma4_31b/google_gemma-4-31B-it-Q4_K_M.gguf",
        "model_sha256": "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75",
        "model_bytes": 19598489952,
        "argv": ["<LLAMA_BIN>", "-m", "<GGUF>", "--alias", "gemma4_31b", "-c", "32768",
                 "-ngl", "999", "-np", "1", "--jinja", "--chat-template-kwargs",
                 "{\"enable_thinking\":false}", "--cache-type-k", "q8_0", "--cache-type-v",
                 "q8_0", "--no-webui", "--host", "0.0.0.0", "--port", "8095"],
    },
    "worker_scope": {
        "unit": CGROUP_UNIT,
        "create_argv": ["systemd-run", "--user", "--scope", "--collect", "--unit", CGROUP_UNIT,
                        "-p", "Delegate=yes", "-p", "MemoryMax=8G", "-p", "MemorySwapMax=0",
                        "sleep", "86400"],
        "delegated": True,
        "memory_max_bytes": 8589934592,
        "memory_swap_max": "0",
        "child_cgroup_creation": "verified: mkdir in the delegated scope succeeded",
        "driver_and_sidecar_outside": True,
    },
    "worker_reserve": {
        "measured_max_rss_mib": 912,
        "measured_source": "docs/r1/reports/trackg_g0_20261117/TRACKG_U4_CENSUS_20261120.md (mlgym_fmnist whole-smoke max RSS)",
        "declared_worker_mib": 1024,
        "sidecar_peak_mib": 9360,
        "sidecar_source": "docs/r1/reports/d3b_final_20261210/signed_d3b_note.md (live A5 co-resident peak, Ada)",
        "headroom_mib": 2048,
        "sum_mib": 12432,
    },
}
runtime_sha = write_json("runtime.proposed.json", runtime)

launch = {
    "schema": "r1_d3c_launch/v1",
    "stage": "d3c_smoke",
    "launch_id": LAUNCH_ID,
    "attempt": 1,
    "paper_commit": "e277cf48dbfa0ea811329f457e19ee3ff13c19b7",
    "harness_commit": "100dd560a3819853aebe2d366eca581e0bd3014a",
    "node_spec_sha256": {"mlgym_fmnist": "65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9"},
    "gpu_models": {"mlgym_fmnist": "NVIDIA GeForce RTX 4090"},
    "metric_directions": {"mlgym_fmnist": "maximize"},
    "nodes": ["mlgym_fmnist"],
    "instance_seeds": {"mlgym_fmnist": [79001, 79002]},
    "arms": ["A0", "A2", "A3", "A5"],
    "W": 20,
    "llm_call_cap": 80,
    "memory_mode": "history",
    "audit_k": 10,
    "baseline_policy": "counted_in_w",
    "verify_seed_policy": "per_call",
    "fixed_verify_call_index": None,
    "worker": {"host": "TASL-2", "gpu_uuid": GPU, "required_mib": 1024},
    "pins": {
        "arms_frozen_record": "4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178",
        "analysis": "da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca",
        "a2_constants": "6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c",
        "a3_model": "a5ca8500122144a5ec96534a87f16333caee4f196b52c618854a9dcf7bc0f523",
        "a5_model": "a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e",
        "sidecar": "ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857",
        "worker_runtime": "ede7ef63e8e4887eba14357fa00294671606eaca196fcd893dd8c0943484c338",
        "dataset": "24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32",
        "start_code": "f2823aafbe3dd5ec35a3da15ac9ffde06977bf4e8f4546a4feb8e26a31a77eef",
    },
    "notes": {
        "smoke_runtime_sha256": "<STEP3_RUNTIME_SHA256>",
        "independent_review_commit": "fe1af60f34c5f1990ef1940524570ce9747be56d",
        "launch_id_and_fresh_attempt_root": f"{LAUNCH_ID}:{ATTEMPT_ROOT}",
    },
}
launch_sha = write_json("launch.proposed.json", launch)

pinmap = {
    "schema": "d3c_pinmap_proposal/v2",
    "task": "compute/20261213-10",
    "status": "PROPOSAL for coordinator diff-only recheck; no lease, no model, no campaign",
    "base_main": "737ca469d3b1193972893f5f6485a5f5dfea1ce2",
    "coordinator_queue_tip": "9a21ca7b7",
    "signed_note": {
        "path": "docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md",
        "sha256": "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440",
    },
    "launch_commit": "e277cf48dbfa0ea811329f457e19ee3ff13c19b7",
    "paper_tree": "6126764e5e650c7cba17ffc1589fc5f2bfd16075",
    "harness_commit": "100dd560a3819853aebe2d366eca581e0bd3014a",
    "revisions_vs_0e8536d31": {
        "P-1_sidecar": {
            "old": {"pins.sidecar": "70062c60e2d987d7b2368e12965d48ff9f08819e64e20840150d1ce30ba73a5e",
                    "sidecar_runtime_path": f"{LAUNCH}/r1/c3/serve.py"},
            "new": {"pins.sidecar": "ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857",
                    "sidecar_runtime_path": LAUNCHER},
            "source": "local/20261213-23 @ 1aa56d377; review-review-20261213-23-sidecar @ e2b6cf986 (ACCEPTED); sha re-hashed on TASL-2",
        },
        "P-2_worker_runtime": {
            "old": {"pins.worker_runtime": "2fd57be273938516119420be2fceb2859925f02f31907c57a870db5fa53cd6fd",
                    "interpreter": TRACKP_PY},
            "new": {"pins.worker_runtime": "ede7ef63e8e4887eba14357fa00294671606eaca196fcd893dd8c0943484c338",
                    "interpreter": TORCH312_PY,
                    "driver_interpreter": TRACKP_PY},
            "source": "G.1b torch312 env freeze d2e70fe45ce8db8dcf478c28a89a4d3c40fe448edd83b834c0eb8cd63ad09a42 (77 packages); python 3.12.16",
        },
        "P-3_host": {
            "old": {"worker.host": "TASL-2", "placement.host": "TASL-2"},
            "new": {"worker.host": "TASL-2", "placement.host": "TASL-2",
                    "verification": "socket.gethostname() = TASL-2 on the worker host"},
            "source": "read-only host check 13 Dec 2026",
        },
        "admission": {
            "old": {"required_worker_mib": 8192, "sum_mib": 19600,
                    "post_load_projected_free_mib": 14294, "verdict": "FAIL"},
            "new": {"required_worker_mib": 1024, "sidecar_mib": 9360, "headroom_mib": 2048,
                    "sum_mib": 12432, "post_load_projected_free_mib": 14294, "verdict": "PASS"},
            "source": "worker 912 MiB measured (U4 census) rounded up to 1 GiB; cgroup cap stays 8 GiB",
        },
        "cgroup": {
            "old": "not instantiated",
            "new": {"unit": CGROUP_UNIT, "delegate": True, "memory_max_bytes": 8589934592,
                    "memory_swap_max": "0",
                    "driver_and_sidecar_outside": True},
            "source": "delegated-scope probe on TASL-2 13 Dec 2026 (mkdir in the scope passed)",
        },
        "node": {
            "old": "not staged; no node spec value",
            "new": {"node_dir": f"{ROOT}/node/mlgym_fmnist",
                    "node_spec_path": f"{ROOT}/runtime/node_spec.json",
                    "node_spec_raw_sha256": "65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9",
                    "start_code": "f2823aafbe3dd5ec35a3da15ac9ffde06977bf4e8f4546a4feb8e26a31a77eef"},
            "source": "harness mlgym_fmnist.yaml converted to trackg_node/v1 JSON; G.1b pin reproduced; node kit staged with external data symlink",
        },
    },
    "pins": launch["pins"],
    "worker": launch["worker"],
    "placement": placement,
    "worker_runtime": {
        "path": f"{ROOT}/runtime/worker_runtime_torch312.json",
        "sha256": "ede7ef63e8e4887eba14357fa00294671606eaca196fcd893dd8c0943484c338",
    },
    "driver_runtime": {"interpreter": TRACKP_PY, "numpy": "2.4.4",
                       "note": "driver and A5 sidecar launcher only; harness workers run torch312"},
    "cgroup": runtime["worker_scope"],
    "node": {"node_dir": runtime["node_dir"], "node_spec_path": runtime["node_spec_path"],
             "node_spec_raw_sha256": "65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9",
             "data_symlink": "/home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist",
             "dataset_manifest_sha256": "24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32"},
    "proposer": {"base_url": PROPOSER_BASE, "identity_sha256": identity_sha,
                 "adapter": runtime["proposer_adapter"], "server": runtime["proposer_server"],
                 "attestation": "STEP 2: fresh TASL-7 /health attestation with the adapter, observed_utc >= signed_utc, <24h old"},
    "admission": {"worker_required_mib": 1024, "sidecar_mib": 9360, "headroom_mib": 2048,
                  "sum_mib": 12432, "card_total_mib": 24564,
                  "projected_free_after_sidecar_mib": 14294,
                  "first_check_free_mib_observed": 23654,
                  "rule": "free >= worker + sidecar peak + headroom at both C8 admissions and inside the launcher",
                  "verdict_projection": "PASS with 1862 MiB spare after the sidecar loads"},
    "file_pins": {"paper": PAPER_PINS, "paper_map_sha256": mapping_sha(PAPER_PINS),
                  "harness": HARNESS_PINS, "harness_map_sha256": mapping_sha(HARNESS_PINS),
                  "paper_count": len(PAPER_PINS), "harness_count": len(HARNESS_PINS)},
    "launch_orchestration": {
        "launch_id": LAUNCH_ID,
        "fresh_attempt_root": ATTEMPT_ROOT,
        "step3_inputs": ["tmux launch-shell PID (the driver must run as its child)",
                         "delegated 8 GiB scope path",
                         "fresh proposer attestation path and sha256"],
        "runtime_template": "runtime.proposed.json (fill the three STEP3/STEP2 placeholders, then hash)",
        "sidecar_command": runtime["sidecar_command"],
        "release_gate": "coordinator publishes r1_d3c_launch_binding/v1 with launch_spec_sha256 and writes 'D.3c launch go'",
    },
    "open_blockers": [
        "STEP 2 proposer attestation with the accepted health adapter must be produced (<24 h before launch); no lease taken for it in this round.",
        "STEP 3 tmux launch-shell PID and delegated-scope path are launch-time values; the runtime hash and launch_spec_sha256 bind them after they exist.",
        "The coordinator must accept 1024 MiB as the measured-worker-reserve reading (912 MiB measured, rounded up) so the post-load C8 admission passes.",
        "The coordinator must confirm independent_review_commit = fe1af60f... for the addendum (launch-commit acceptance), or supply the addendum review commit.",
    ],
}
pinmap_sha = write_json("pinmap-r2.json", pinmap)

print("proposer_identity_sha256", identity_sha)
print("runtime.proposed.json sha256", runtime_sha)
print("launch.proposed.json sha256", launch_sha)
print("pinmap-r2.json sha256", pinmap_sha)
print("paper_map_sha256", mapping_sha(PAPER_PINS))
print("harness_map_sha256", mapping_sha(HARNESS_PINS))
