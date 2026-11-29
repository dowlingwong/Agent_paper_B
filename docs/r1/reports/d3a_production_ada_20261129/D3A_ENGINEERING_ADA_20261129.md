# D.3a Ada route pre-P9 engineering records — manifest, 49 launch records, environment pin, scoped affinity

**ENGINEERING_ONLY. No campaign, chunk, audit, label or evaluation value was read. The records
carry the engineering run id `d3a-eng-rev7-ada-20261129-a`; the reserved production run id is not
recorded and is a field filled only at the P9 binding (R1-D3A-RUNID-HOLD).**

Task `compute/20261129-06` item 3, base `origin/main` `3eae683e` (PLAN **R1-D3A-ADA**,
`5169a72c`). The route is the one measured by the Ada environment record
`compute-d3a-ada-20261129` (`ENVIRONMENT.md`, P7 PASS at 16.67 % against 18.53 %). Revision 7 will
add the Ada route and the analysis pins to revision 6; these records are the pre-P9 routing
records for that draft, not a signed note.

## Result

The Ada-route pre-P9 engineering record is prepared:

1. a fresh `r1_d3_campaign_manifest/v1` with the revision 6 pins and the Ada direct-route
   environment;
2. an exemplar plus **all 49** `r1_d3_launch/v1` records (7 nodes × 7 arms, repetition 0), each
   carrying the new manifest digest and the engineering run id, and a 49-row matrix;
3. `production_driver.sh` with the Ada defaults (card 7 lease, CPUs 64–79 lease, route venv and
   audit shim, 20 GiB user scope) and the fail-closed `environment_pin.py` check before any lease
   or server;
4. the reviewed endpoint guard (`r1/c3/d3/endpoint_guard.py`, sha256
   `a1ef4184ad680bf37d5d2b1632b18b50e7706811da18266930b933423129ed92`) unchanged, re-tested on
   Ada: 23 passed; the focused D.3 suite 97 passed;
5. PASS and refusal evidence for the Ada environment pin, and a scope/affinity proof showing the
   parent and child in the same `MemoryMax=20G` cgroup with `Cpus_allowed_list: 64-79`.

No D.3a chunk has started. The production run id is not recorded in this directory: the
`production_run_id` field is `null` in every launch record, the matrix and the ledger, with
`production_run_id_binding = "unset; filled only at the P9 binding (R1-D3A-RUNID-HOLD)"`.
`check_records.py` rejects any file here that records the reserved production id. Local fills the
production field at the P9 binding, together with `paper_commit`, and re-runs P10/P11 at that SHA;
the author then signs P9.

## 1. Ada-route production manifest

`manifest.json`, sha256 `3278871ba30666eea4b5bb2de068f19df4f1bc1c86b349dcd6be29e7335cc051`.
It passes `r1.c3.d3.adapter.load_manifest(..., check_files=True)` against the clean `3eae683e`
checkout and `validate_deployment_launch` on every record (`captures/check_records.txt`).

| Pin | Value |
|---|---|
| Pre-declaration | `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md`, `a3026628…` (revision 7 will update the analysis pins) |
| G2 constants | `docs/r1/reports/d3_g2_20261127/d3_constants.json`, `4f5f686b…` |
| Noise summary | `results/r1/noise/D28_REPAIR_20261027/summary.json`, `3d12ce05…` |
| P3 split | `r1/c3/splits/c3_p3_split_v1.json`, `b5967dd7…` |
| Design source | `docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_REV6_LAUNCHERS_20261126.md`, `0d696535…` |
| Route source | `docs/r1/PLAN.md` at base `3eae683e`, row **R1-D3A-ADA**, sha256 `1ee1f92e…` |
| Harness | `9bb416805175149eb87b71f28d77530572aa4bce` |
| Model / binary | GGUF `2959c1b0…`; Ada `llama-server` installation `1d01aca7…` (upstream `646caa00…`, build `0.7.0-dev` build 11669, commit `620d2225c`) |
| Design values | stage a; seven nodes; A0, A0R, A1, A2, FIXR3, EGATE, LADDER; W = 20; LLM cap 80; trial budget 80; `append_only_summary`; verify seeds 20010+; split policy `vary` |
| Route | Ada (`ucrtasl`), RTX 6000 Ada `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, driver `545.23.08`, canonical `gpu7.lock` and `cpus-64-79.lock`, CPUs `64-79`, 20 GiB scope, server argv sha256 `723133a3…` |

The environment block carries the Ada-route values:

| Item | Value |
|---|---|
| Invocation | `/data1/zli538/paperb_d3a_20261129/venv/bin/python`, Python 3.11.12 |
| Resolved interpreter | `/home/zli538/.local/share/uv/python/cpython-3.11.12-linux-x86_64-gnu/bin/python3.11`, sha256 `89b2f516…` |
| Audit shim | `/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada`, tree sha256 `b69a44d0…` |
| Packages | pandas 3.0.3, scikit-learn 1.8.0, NumPy 2.4.4, SciPy 1.17.1 |
| Proposer client | `langchain-openai` 1.7.3 (installed in the route venv; not one of the four audit pins) |

The `manifest_sha256` is the digest of `manifest.json` itself; every launch record pins it and the
retry ledger repeats it in `chunk.manifest_sha256`.

## 2. The 49 launch records

`launch_records/<ARM>__<node>__r0.json` has one record for each of the 7 nodes × 7 arms. The root
`launch_A0_digits_mlp_r0.json` is byte-identical to `launch_records/A0__digits_mlp__r0.json`
(sha256 `e6831bbdc249ec62ae3c11e7642664e3c71359ca35f860f079dca9c4e916e103`). Each record carries:

| Item | Value |
|---|---|
| Schema / status | `r1_d3_launch/v1`, `prepared-engineering-only` |
| Engineering run / attempt | `d3a-eng-rev7-ada-20261129-a`, `a01`, state `current` |
| Production run id | `null`; `production_run_id_binding` says it is filled only at the P9 binding |
| Manifest | `{"path": "manifest.json", "sha256": "3278871b…"}` |
| Instances | seeds 6201–6218, repetition 0, W = 20, LLM cap 80 |
| Routing | arm, node, `remote_dir`, Ada GPU model/UUID, canonical leases, 20 GiB scope, server argv hash |
| Observed | `{"path": "observed.json", "probe": true}` — generated on the host by the next real launch, not copied from an older run |

`chunk_matrix.json` (sha256 `17a3fabe…`) has 49 unique `(node, arm)` rows, one seed list, the
engineering run id, the unset production field, one manifest digest and one `launch_record` path and
digest per row. The records' `remote_dir` is `/data1/zli538/paperb_d3a_20261129/runs/<ARM>__<node>__r0`;
no such run directory exists yet. `render_records.py` regenerates the records and matrix
deterministically from `manifest.json`; `captures/render_records.txt` shows byte-identical hashes
before and after two regenerations.

`run_id_ledger.json` (sha256 `d9cb573b…`, schema `r1_d3_production_run_id_ledger/v2`) records the
engineering run id in `state: engineering_unused`, `used_by: []`, with the host and record checks.
Its `production_run_id` is `null` and its binding line names P9; the reserved production id itself
is not written in the ledger or anywhere else in this record. No host run directory matching
`*d3a-eng-rev7-ada-20261129*` exists (`captures/active_jobs_recheck.txt`).

## 3. Environment pin is fail-closed

`production_driver.sh` (sha256 `186ad2ff…`) calls `environment_pin.py` (sha256 `74718dc1…`) before
the cache check, the canonical leases and every server/probe step. `environment_pin.py` reads the
expected paths and hashes from the manifest, hashes the resolved interpreter, reproduces the exact
rev 6 shim tree command, imports the four packages only when the interpreter/shim already match,
and writes `environment_check.json` (`r1_d3_environment_pin/v1`). Any mismatch exits **89** with
the record kept. The expected values come from the manifest the launch records pin; changing the
driver's manifest path would not change the bytes those records bind, and the chunk checks the
manifest digest again.

| Case | Result | Capture |
|---|---|---|
| Correct Ada venv, shim, packages | PASS, exit 0; interpreter `89b2f516…`, shim `b69a44d0…`, four versions match | `captures/environment_check_pass.json`, `captures/driver_env_pass.status.log`, the fresh re-check `captures/environment_check_recheck.json` and `captures/driver_env_recheck.status.log` |
| Wrong shim tree (`/tmp/d3a_empty_shim_ada`) | exit 89, `shim_tree_sha256: false`, refusal record | `captures/environment_check_refusal_shim.json`, `captures/driver_env_refusal_shim.status.log` |
| Driver with `D3A_PYTHON=/usr/bin/python3` | exit 89 before any lease; interpreter path and sha256 both false | `captures/environment_check_refusal_python.json`, `captures/driver_env_refusal_python.status.log` |

The PASS re-check at `2026-11-29T03:20:21Z` repeats the same manifest, interpreter, shim and
package pins; it takes no lease and starts no server.

## 4. Scoped chunk command and inherited affinity

The chunk line is

```
systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0 \
  taskset -c 64-79 "$PYTHON" -B -m r1.c3.d3.campaign_chunk ...
```

so the reviewed chunk argv is unchanged but its process, and every worker it starts, inherits CPUs
64–79 inside the 20 GiB scope. The probe and server already used `taskset`; the driver refuses if
the manifest's `route.cpu_affinity` differs from the set it applies.

The root `SHA256SUMS` binds `captures/SHA256SUMS`; the captures seal is therefore covered by the
record seal. `captures/scope_affinity_check.txt` is the Ada engineering proof (no GPU, no server,
no campaign):

```
parent_cgroup=…/run-r2177bc84c18344ea885419027331ead1.scope
parent_memory_max=21474836480
parent_cpus=64-79
child_cgroup=…/run-r2177bc84c18344ea885419027331ead1.scope
child_cpus=64-79
```

It held `cpus-64-79.lock` with `flock -n`, took no GPU lease and started no server.

## 5. Endpoint guard and focused checks

The reviewed endpoint guard is unchanged and still runs after readiness and immediately before
every chunk; its code sha256 is `a1ef4184…`. The focused checks on the clean `3eae683e` checkout
with the Ada route venv and a separate `pytest` target directory (the route venv has no pytest;
the four audited package versions are unchanged):

| Check | Result | Capture |
|---|---|---|
| `test_d3_endpoint_guard.py` | 23 passed (host, checkout, command in the capture) | `captures/pytest_endpoint_guard.txt` |
| `test_d3_launchers.py`, `test_d3_g1_chunk.py`, `test_d3_adapter.py`, `test_d3_g8_accounting.py` | 97 passed (host, checkout, command in the capture) | `captures/pytest_focused_d3.txt` |
| `bash -n` on the two shell drivers; `py_compile` on the three Python assets | PASS | `captures/shell_syntax.txt` |
| `check_records.py` on the clean checkout | PASS; 49 records; production id unset | `captures/check_records.txt` |

These are engineering tests, not a signed-note check; the full `r1/tests` suite is not claimed here
and no campaign code path was executed. The independent review transcript is on its own branch.

## 6. What this record does not do

- It does not start a D.3a chunk, campaign, audit or label read. No `observed.json` is present.
- It does not record the reserved production run id or the production `paper_commit`; Local fills
  both at the P9 binding (R1-D3A-RUNID-HOLD).
- It does not freeze revision 7. The analysis pins (`d3_analysis.py` and its tests) and the Ada
  route are Local's revision-7 unit; this record supplies the Ada route and environment evidence.
- It does not claim the P7 worker-gate result; that is in `compute-d3a-ada-20261129` with its own
  review.

**Decided alone:** used the engineering run id `d3a-eng-rev7-ada-20261129-a`; based the record on
`3eae683e` (the first main with R1-D3A-ADA and the rev 6 pins); pinned card 7 and CPUs 64–79
because P.4 has first call on card 2; installed `pytest` into a separate target directory instead
of changing the route venv; and kept the rev 6 pre-declaration pin, leaving the revision-7
analysis pins to Local. No signed value, request, seed, budget or assertion was changed.
