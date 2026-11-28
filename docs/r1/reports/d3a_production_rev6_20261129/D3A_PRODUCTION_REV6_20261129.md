# D.3a revision 6 production records — manifest, 49 launch records, environment pin, scoped affinity

**ENGINEERING_ONLY. No campaign, chunk, audit, label or evaluation value was read. The production run
ID `d3a-prod-20261128-a` remains allocated and unused.**

Task `compute/20261129-01`. Base `origin/main` `fd7e98f37cf05a89baae20d1d84756753d24cf7e`.
Frozen revision 6 binds the TASL-2 direct route: `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md`,
sha256 `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` (PLAN
R1-D3-PREDECL-R6 / R1-D3-REV6). The branch tip is the commit that carries this record; the
`coord/compute` report names it.

## Result

The rev 6 production record is prepared:

1. a fresh `r1_d3_campaign_manifest/v1` with the revision 6 pre-declaration pin and the signed
   TASL-2 direct-route environment (venv interpreter and audit-shim tree);
2. an exemplar plus **all 49** `r1_d3_launch/v1` records, each carrying the new manifest digest,
   and a 49-row matrix that names every record;
3. a driver that checks the signed environment **before any lease or server**, refuses with exit 89
   on a mismatch, and runs the chunk with `taskset -c 16-31` inside the 20 GiB user scope so the
   chunk process and its workers inherit the signed CPUs;
4. the reviewed endpoint guard (`r1/c3/d3/endpoint_guard.py`, sha256
   `a1ef4184ad680bf37d5d2b1632b18b50e7706811da18266930b933423129ed92`, merged at `4196ec47`)
   unchanged, re-tested (23 passed);
5. refusal evidence for a deliberately wrong interpreter and for a wrong shim tree; and a
   scope/affinity proof showing parent and child in the same `MemoryMax=20G` cgroup with
   `Cpus_allowed_list: 16-31`.

No D.3a chunk has started. Local still binds `paper_commit`/`run_id` in the D.3a note, re-runs
P10/P11 at that SHA, and the author signs P9. The rev 5 engineering captures are unchanged in
`docs/r1/reports/d3a_production_route_20261128/`.

## 1. Revision 6 production manifest

`manifest.json`, sha256 `8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257`.
It passes `r1.c3.d3.adapter.load_manifest(..., check_files=True)` against a clean `fd7e98f3`
checkout and `validate_deployment_launch` on every record (`captures/check_records.txt`).

| Pin | Value |
|---|---|
| Pre-declaration | `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md`, `a3026628…` |
| G2 constants | `docs/r1/reports/d3_g2_20261127/d3_constants.json`, `4f5f686b…` |
| Noise summary | `results/r1/noise/D28_REPAIR_20261027/summary.json`, `3d12ce05…` |
| P3 split | `r1/c3/splits/c3_p3_split_v1.json`, `b5967dd7…` |
| Design source | `docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_REV6_LAUNCHERS_20261126.md`, `0d696535…` |
| Harness | `9bb416805175149eb87b71f28d77530572aa4bce` |
| Model / binary | GGUF `2959c1b0…`; `llama-server` `646caa00…` |
| Design values | stage a; seven nodes; A0, A0R, A1, A2, FIXR3, EGATE, LADDER; W = 20; LLM cap 80; trial budget 80; `append_only_summary`; verify seeds 20010+; split policy `vary` |
| Route | TASL-2, RTX 4090 `GPU-4d623e76-7587-ee15-a633-46f60d220d94`, driver `535.309.01`, canonical `gpu0.lock` and `cpus-16-31.lock`, `16-31`, 20 GiB scope, server argv sha256 `94ba0434…` |

The environment block now carries the signed revision 6 values:

| Item | Value |
|---|---|
| Invocation | `/home/dowling/r1_tracks/venv/bin/python`, Python 3.11.17 |
| Resolved interpreter | `/home/dowling/.local/share/uv/python/cpython-3.11.17-linux-x86_64-gnu/bin/python3.11`, sha256 `ff9b2ac4…` |
| Audit shim | `/home/dowling/r1_tracks/work/d3p7_20261128/pydeps_audit`, tree sha256 `1737028c…` (regular files, `__pycache__` excluded, exact rev 6 basis command) |
| Packages | pandas 3.0.3, scikit-learn 1.8.0, NumPy 2.4.4, SciPy 1.17.1 |

The `manifest_sha256` is the digest of `manifest.json` itself; every launch record pins it and the
retry ledger repeats it in `chunk.manifest_sha256`.

## 2. The 49 launch records

`launch_records/<ARM>__<node>__r0.json` has one record for each of the 7 nodes × 7 arms. The root
`launch_A0_digits_mlp_r0.json` is byte-identical to `launch_records/A0__digits_mlp__r0.json`
(sha256 `3c588d9bd9c74b5cf350745b758d04b4f94e11ce550f584624b79dd1ad6bcbd9`). Each record carries:

| Item | Value |
|---|---|
| Schema / status | `r1_d3_launch/v1`, `prepared-engineering-only` |
| Run / attempt | `d3a-prod-20261128-a`, `a01`, state `current` |
| Manifest | `{"path": "manifest.json", "sha256": "8ddc723d…"}` |
| Instances | seeds 6201–6218, repetition 0, W = 20, LLM cap 80 |
| Routing | arm, node, `remote_dir`, GPU model/UUID, canonical leases, 20 GiB scope, server argv hash |
| Observed | `{"path": "observed.json", "probe": true}` — generated on the host by the next real launch, not copied from an older run |

`chunk_matrix.json` (sha256 `ff167545…`) has 49 unique `(node, arm)` rows, one seed list, one run ID,
one manifest digest and one `launch_record` path and digest per row. `render_records.py` regenerates
the records and matrix deterministically from `manifest.json`; `captures/render_records.txt` shows
byte-identical hashes before and after a regeneration.

`run_id_ledger.json` (sha256 `462085f8…`) keeps `d3a-prod-20261128-a` in
`state: allocated_unused`, `used_by: []`, with the checks recorded. No host run directory matching
`*d3a-prod-20261128*` exists (`captures/active_jobs.txt`).

## 3. Environment pin is fail-closed

`production_driver.sh` (sha256 `abe0d23f…`) calls `environment_pin.py` (sha256 `74718dc1…`) before
the cache check, the canonical leases and every server/probe step. `environment_pin.py` reads the
expected paths and hashes from the manifest, hashes the resolved interpreter, reproduces the exact
rev 6 shim tree command, imports the four packages only when the interpreter/shim already match,
and writes `environment_check.json` (`r1_d3_environment_pin/v1`). Any mismatch exits **89** with the
record kept; no assertion can be relaxed by editing only the driver, because the expected values
come from the manifest the launch records pin.

| Case | Result | Capture |
|---|---|---|
| Correct venv, shim, packages | PASS, exit 0; interpreter `ff9b2ac4…`, shim `1737028c…`, four versions match | `captures/environment_check_pass.json`, `captures/driver_env_pass.status.log` |
| Wrong shim tree (`/tmp/d3a_empty_shim`) | exit 89, `shim_tree_sha256: false`, refusal record | `captures/environment_check_refusal.json` |
| Driver with `D3A_PYTHON=/usr/bin/python3` | exit 89 before any lease; interpreter path and sha256 both false | `captures/driver_env_refusal.environment_check.json`, `captures/driver_env_refusal.status.log` |

## 4. Scoped chunk command and inherited affinity

The chunk line is now

```
systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0 \
  taskset -c 16-31 "$PYTHON" -B -m r1.c3.d3.campaign_chunk ...
```

so the reviewed chunk argv is unchanged but its process, and every worker it starts, inherits CPUs
16–31 inside the 20 GiB scope. The probe and server already used `taskset`; the driver refuses if
the manifest's `route.cpu_affinity` differs from the set it applies.

`captures/scope_affinity_check.txt` is the engineering proof (no GPU, no server, no campaign):

```
parent_cgroup=…/run-r3921d28701284697842dd68521bc0201.scope
parent_memory_max=21474836480
parent_cpus=16-31
child_cgroup=…/run-r3921d28701284697842dd68521bc0201.scope
child_cpus=16-31
```

## 5. Endpoint guard and tests

The reviewed endpoint guard is unchanged and still runs after readiness and immediately before every
chunk; its code sha256 is `a1ef4184…`. The focused checks on the clean `fd7e98f3` checkout with the
signed venv/shim/harness:

| Check | Result | Capture |
|---|---|---|
| `test_d3_endpoint_guard.py` | 23 passed | `captures/pytest_endpoint_guard.txt` |
| `test_d3_launchers.py`, `test_d3_g1_chunk.py`, `test_d3_adapter.py`, `test_d3_g8_accounting.py` | 97 passed | `captures/pytest_focused_d3.txt` |
| `bash -n production_driver.sh`, `bash -n scope_affinity_check.sh` | rc 0 | `captures/shell_syntax.txt` |
| `check_records.py --repo-root <clean fd7e98f3>` | PASS, 49 records | `captures/check_records.txt` |
| `render_records.py` twice | byte-identical 49 records | `captures/render_records.txt` |
| Pin hashes | all five pinned files, interpreter, shim, model, binary | `captures/pins.txt` |

No `r1/` code is changed by this record, so a new full-suite baseline is not claimed here; the
focused suite that consumes the launch/manifest/ledger path is above. The independent review checks
the diff and re-runs these commands.

## 6. Hashes

| Object | sha256 |
|---|---|
| `manifest.json` | `8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257` |
| `launch_A0_digits_mlp_r0.json` | `3c588d9bd9c74b5cf350745b758d04b4f94e11ce550f584624b79dd1ad6bcbd9` |
| `chunk_matrix.json` | `ff1675456b77006be990a6968e9b40bc4370d42ced69d5dda6e0b9c684c2ce83` |
| `run_id_ledger.json` | `462085f88a7e58a89af7f66cfdc7ba4b7026bae232e2b7a8653a0a9548fba8bc` |
| `production_driver.sh` | `abe0d23ffcdf6e54d9e7fdd7ef45fb1623f9a0735430068057d6f6a6e18baa80` |
| `environment_pin.py` | `74718dc1ebe3f51b945c2dd4eee780a52835564893b61a3e053a826f0f61fd7d` |
| `scope_affinity_check.sh` | `93b4afc9462a0423b7b3d5d6a845b5d105d203462b18b3e6f46bfe15bd6643c7` |
| `check_records.py` | `71439020f478d1bd9b037195e550207b742dc8ecb22d80edc50976a06a2ede36` |
| `render_records.py` | `01e8c3e0695566f958793d4a2f4a061f1db089129920d4cf612e7e1c2e72b6ac` |
| Rev 6 pre-declaration | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| `endpoint_guard.py` | `a1ef4184ad680bf37d5d2b1632b18b50e7706811da18266930b933423129ed92` |
| `captures/SHA256SUMS` | stated in the `coord/compute` report after sealing |
| root `SHA256SUMS` | binds this report and `captures/SHA256SUMS`; stated in the `coord/compute` report |

## 7. What remains before an evidence launch

1. Local binds `paper_commit` to the published launch commit (a docs-only descendant whose code
   tree outside `docs/` and the spec equals `fd7e98f3`) and `run_id = d3a-prod-20261128-a` in the
   D.3a note, then re-runs P10/P11 at that SHA.
2. The author signs P9; the coordinator publishes the D.3a note byte-identically on `main`.
3. Only then does a chunk start, after the strict note check, `validate --launch`, the canonical
   leases, the empty/foreign-card check and the endpoint identity guard. G.5 has the TASL pair
   first; the main G.5 run's wave 2 finished at `2026-11-28T23:40:34Z` and its `audits-wave2`
   chunk 0 is running on TASL-2 at this record's close.

No production run ID is consumed by this engineering record; the 49 records are routing records.
A4/A5/A6 learned-arm artefacts and the D.3b sidecar remain outside this task.

## 8. Decided alone

To build the fresh rev 6 records rather than patch the rev 5 files in place (the rev 5 directory
stays as its engineering capture); to make the expected environment values part of the manifest and
therefore part of every launch record's hash chain; to refuse before any lease when the environment
does not match; to use `taskset` inside the existing scope for the chunk and prove inheritance with
a real child process; to keep the reviewed endpoint guard and chunk argv unchanged; and to leave
the run ID unused and no chunk started.

## 9. Rows (g) acknowledged

Placement is free within the rows; no request was edited to get a slot; no wall-clock limit decided
anything; no sealed, test or label value was read; no other user's process was touched. Five
orphaned `fake_llama.py` endpoint-guard test servers from earlier runs, each pinned to CPUs 16–31,
were stopped and recorded in `captures/orphan_cleanup.txt`; the G.5 `mlab_cifar10` campaign wave
held CPUs 0–7 and the GPU, and the CPU 16–31 affinity checks used the canonical CPU lease and took
no GPU lease.
