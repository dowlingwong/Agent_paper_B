# `compute/20261213-10` — proposed `r1_d3c_launch/v1` pin map and runtime bindings

**Status: PROPOSAL for coordinator review. Nothing here is published, signed or launched.**
Task `compute/20261213-10` (D.3c engineering smoke), after the coordinator's 13 Dec ~19:45 ruling A.
Launch commit `e277cf48dbfa0ea811329f457e19ee3ff13c19b7`, tree
`6126764e5e650c7cba17ffc1589fc5f2bfd16075`; harness `100dd560a3819853aebe2d366eca581e0bd3014a`,
tree `43d9078b2fa514efc3c1a982073d196cffd855aa`; signed note
`519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`.

All paths below are absolute on the host that consumes them. Hashes are lowercase SHA-256.

## 1. Launch pins (`pins` of the `d3c_smoke` stage)

The smoke stage requires exactly `SMOKE_REQUIRED_PINS = REQUIRED_PINS - {smoke_receipt}`
(`r1/c3/d3c_runner.py:68-72`), so `smoke_receipt` is deliberately absent.

| Pin | Proposed value | Source / basis |
|---|---|---|
| `arms_frozen_record` | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` | `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` at `e277cf48`; published value in the signed note |
| `analysis` | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` | `r1/c3/d3c_outcome.py` at `e277cf48` |
| `a2_constants` | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` | `docs/r1/reports/arms_t1_20261206/a1_a2_constants.json`; signed-note value |
| `a3_model` | `a5ca8500122144a5ec96534a87f16333caee4f196b52c618854a9dcf7bc0f523` | `sha256(bytes.fromhex(A3.checkpoint.sha256) + bytes.fromhex(A3.calibration.sha256))`, the `FrozenA3Prior.digest`; reproduced by `docs/r1/reports/d3b_env_lock_20261208/captures/a3_reproduction.json` |
| `a5_model` | `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e` | `DEPLOYMENT_PINS.json` `a5.composite_digest`; signed-note value |
| `sidecar` | `70062c60e2d987d7b2368e12965d48ff9f08819e64e20840150d1ce30ba73a5e` | `r1/c3/serve.py` at `e277cf48`; signed-note value |
| `worker_runtime` | `2fd57be273938516119420be2fceb2859925f02f31907c57a870db5fa53cd6fd` | proposed new record `/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/worker_runtime.json`, probed from `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` (Python 3.12.16; numpy 2.4.4, scipy 1.17.1, scikit-learn 1.8.0, pandas 3.0.3, torch 2.6.0+cu124, lightgbm 4.7.0; package-list hash `12cc1b3b…`). **Needs review**: G.1b used `torch312`; `trackp-gpu` is the complete A5/D.3b environment and the only one on TASL-2 that contains `lightgbm`, which `learned.load_a3` imports. |
| `dataset` | `24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32` | `/home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist/data_manifest.json`; the census-erratum value in the G.1b FMNIST note |
| `start_code` | `f2823aafbe3dd5ec35a3da15ac9ffde06977bf4e8f4546a4feb8e26a31a77eef` | `r1.c3.d3c_smoke._node_code_manifest()` on `harness/third_party/mlgym/nodes/mlgym_fmnist` at `100dd560`; 17 files, 3 directories; confirmed by the driver's own function on TASL-2 |

## 2. Runtime JSON fields (proposed)

| Field | Proposed value | Source / caveat |
|---|---|---|
| `a3_artifacts` | `/home/dowling/r1_tracks/d3c_smoke_20261213a/artefacts` | contains `arms_t1_20261206/a3/A3/…`; record paths bind 2/2 |
| `a5_artifacts` | same root | contains `out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/…` **and** the added `docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json`; record paths bind 3/3 |
| `a5_base` | `/home/dowling/r1_trackp/models/Qwen__Qwen3.5-4B-Base@1001bb4d826a` | 13/13 file hashes match `DEPLOYMENT_PINS.json` on 13 Dec 18:45Z |
| `a5_host_config` | `<launch>/paper/r1/scripts/configs/trackp_ada_v1.json`; hash `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908` | `DEPLOYMENT_PINS.json` `a5.host_config_sha256` |
| `a5_manifest_path` | `<launch>/paper/docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json`; hash `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd` | signed-note value |
| `timeout_basis_path` | `<launch>/paper/sweep2/t1_tasl/g1b_tasl_spec.json`; hash `7ff3c95b963a2f1690461ca58dc98bec7ad79e31ccbbe159c57004716a8cc5f7` | the G.1b FMNIST spec records `slowest_census_seconds: 40.795`; this hash is the FMNIST note's `spec_sha256` |
| `timeout_basis_sha256` | `7ff3c95b963a2f1690461ca58dc98bec7ad79e31ccbbe159c57004716a8cc5f7` | same file |
| `measured_run_seconds` | `122.385` | `3 × 40.795` (R1-G1B-TIMEOUT, `census_slowest_x3`); recorded in `g1b_t1_tasl_20261123.md` |
| `worker_runtime_path` | `/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/worker_runtime.json` | proposed record above; hash `2fd57be2…` |
| `dataset_manifest_path` | `/home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist/data_manifest.json` | pin above |
| `sidecar_runtime_path` | `<launch>/paper/r1/c3/serve.py` | pin `70062c60…`; this is the reviewed service implementation |
| `interpreter` | `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` | same environment as `worker_runtime`; used as the harness worker command interpreter |
| `sidecar_url` | `http://127.0.0.1:8765` | proposal; the driver requires an exact loopback URL and checks the port is free before starting |
| `sidecar_command` | **no reviewed value exists** | `r1/c3/d3c_sidecar.py` exposes `serve(deployment)` but has no CLI; `r1/c3/serve.py --torch` uses `TorchLoraLoader`, not the A5 `FrozenA5Loader`. A small wrapper (or a new `--deployment` mode) must be written and tier-E reviewed before this field can be bound. **Blocker.** |
| `placement` | see §3 | proposal; measured worker reserve still open |
| `worker` (launch field) | `{"host":"TASL-2","gpu_uuid":"GPU-4d623e76-7587-ee15-a633-46f60d220d94","required_mib":8192}` | GPU UUID from the TASL-2 observation; 8192 is the enforced worker cgroup `MemoryMax`, a conservative upper bound, not a measured FMNIST peak |
| `worker_cpu_list` | `[0,1,2,3,4,5,6,7]` | TASL-2 CPUs 8–11 excluded (R1-TASL2-CPU) |
| `worker_memory_limit` | `8G` | the enforced `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0` |
| `lease_paths` | `/home/dowling/r1_locks/gpu0.lock`, `/home/dowling/r1_locks/cpus-0-3.lock`, `/home/dowling/r1_locks/cpus-4-7.lock` | launch-card draft; the placement request's `lease_path` is `gpu0.lock` |
| `a5_sidecar` placement | see §3 | Q6(a) `beside_worker` |

## 3. Proposed Q6(a) placement request

The C8 request schema is `r1_d3c_sidecar_request/v1`; `Request.from_mapping` requires exactly these
fields. Proposed values:

```json
{
 "schema": "r1_d3c_sidecar_request/v1",
 "host": "TASL-2",
 "mode": "beside_worker",
 "worker_gpu_uuid": "GPU-4d623e76-7587-ee15-a633-46f60d220d94",
 "sidecar_gpu_uuid": "GPU-4d623e76-7587-ee15-a633-46f60d220d94",
 "endpoint_gpu_uuid": "GPU-4d623e76-7587-ee15-a633-46f60d220d94",
 "required_worker_mib": 8192,
 "required_sidecar_mib": 9360,
 "headroom_mib": 2048,
 "max_foreign_processes": 0,
 "deployment_digest": "a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e",
 "lease_path": "/home/dowling/r1_locks/gpu0.lock"
}
```

- `required_sidecar_mib = 9360` is the measured live A5 sidecar peak in the D.3b smoke on Ada
  (`docs/r1/reports/d3b_final_20261210/signed_d3b_note.md`, 2026-12-08), not an estimate.
- `required_worker_mib = 8192` is the **enforced worker cgroup upper bound**, not a measured FMNIST
  peak. If the coordinator wants a measured value, a non-evidence FMNIST dry run on TASL-2 must
  measure it first; until then this is a conservative admission bound.
- The three terms sum to 19,600 MiB, leaving 4,964 MiB of the 24,564 MiB card. Admission still
  requires a fresh observation with `memory_free_mib ≥ 19,600`, `max_foreign_processes = 0`, the
  lease held, and the live endpoint digest equal to `a27ed3f1…`. On the 13 Dec 18:46Z observation
  TASL-2 had 394 MiB used and no compute app.
- `headroom_mib = 2048` is the launch-card draft's value.

## 4. Still open (not a pin value today)

1. **Health adapter**: coordinator ruling A; Local `local/20261213-22` must deliver it, tier-E must
   accept it, then Compute deploys it and redoes the proposer attestation. The 18:05:32Z attestation
   `ede5220e…` became stale when the proposer was stopped at 18:41:05Z.
2. **`sidecar_command`**: no reviewed command exists (above). This is a code unit, not a value.
3. **`node_dir`**: `_validate_staged_node_tree` requires `<node_dir>/data` to be an external symlink.
   The harness checkout at `100dd560` has no `data` entry. Proposal: stage
   `<root>/node/mlgym_fmnist` from that checkout and create
   `data -> /home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist`; `start_code` is unchanged because
   `_node_code_manifest` excludes the root `data` link. This is launch prep, not a code change.
4. **`worker_cgroup_parent`**: the driver requires a non-empty cgroup v2 path; it is not in the signed
   note. It must come from the actual `systemd-run --user --scope` invocation at launch.
5. **A5 live memory measurement on TASL-2**: 9,360 MiB is the D.3b Ada measurement; the first D.3c
   admission should record the TASL-2 peak (the smoke's M8 accounting already requires it).

## 5. Evidence

This proposal is supported by `reports/20261213-10-lease-release-and-pinmap/evidence/`
(`SHA256SUMS`): `pinmap-values.txt`, `worker-runtime-write.txt`, `path-audit-before.txt`,
`path-audit-after.txt`, `fix-copy.txt`, `artefacts-12.sha256`. No protected partition was read.
