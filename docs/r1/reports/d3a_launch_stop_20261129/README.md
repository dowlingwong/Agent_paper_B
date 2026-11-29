# D.3a launch STOP — endpoint identity refused before any campaign

**Task:** `compute/20261129-18` (launch D.3a; signed note `docs/r1/authorizations/d3a_20261129.md`, P9,
`main` `76f7d605`). **Result: STOP (launch refused), no campaign started, production run ID not consumed.**
The scene is sealed under [`scene/`](scene); the production records are under [`records/`](records).

## What the launch did

The launch used a fresh checkout at the signed paper commit
`421559da246170f3dcc53a815f5151b58821d6fb` with the authority files overlaid byte-for-byte from then-published
`main` `76f7d605` (the B.2 authority-overlay precedent recommended by
[`docs/r1/reports/d3a_launch_binding_20261129/README.md`](../d3a_launch_binding_20261129/README.md); the task
card allows a launch checkout whose tree equals `421559da` outside `docs/`). The code, harness and all pins are
unchanged; `git diff 421559da -- . ':(exclude)docs'` is empty and `r1/` is clean.

All pre-launch checks passed:

| Check | Result |
|---|---|
| Note published on `main`, `approved: true`, `run_id` / `paper_commit` | PASS; note sha256 `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Frozen rev 7 pre-declaration sha256 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| P10 verify-seed checker | PASS (160 seeds, 20010–20801); checker `62a13172…` |
| P11 analysis script and tests at the paper commit | PASS; `d3_analysis.py` `e10118d3…`, tests `704b599d…`, 53 passed + 18 subtests |
| Production launch records | 49 of 49 validated by `load_manifest(check_files=True)` + `validate_deployment_launch`; manifest `2b7e4470…`; `PRODUCTION_RECORDS_SHA256SUMS` `364ce1f5…` |
| Reviewed screening cache | `read_data_cache` total `3843b53c…`; all six node trees equal the published MANIFEST |
| Environment pin | PASS; interpreter `89b2f516…`, shim `b69a44d0…`, packages 2.4.4 / 3.0.3 / 1.8.0 / 1.17.1 |
| Run ID ledger before binding | production ID unused: no `*d3a-prod-20261128*` run directory on Ada, TASL-2, TASL-7 or deepthought; the engineering binding ledger had a null production ID and the historical route ledger was `allocated_unused` with `used_by: []` |
| Ada card 7 and CPUs 64–79 | card `GPU-3719bd35-06de-4674-7c7a-e56136fed589` empty (5 MiB, 0 apps); both canonical leases free; 1.6 TiB free |

The driver then passed the environment pin, took `gpu7.lock` and `cpus-64-79.lock`, built the live
`observed.json`, loaded the pinned GGUF with the pinned `llama-server`, answered `/props`, and ran the endpoint
guard.

## The STOP

The endpoint guard refused at its first GPU-identity check, before any chunk:

```
STOP endpoint_guard: compute_app_pid: nvidia-smi must list the server PID exactly once as a compute process
```

`scene/STOP.json` records `rc 90`, `server_pid 1671758`, `port 8095`, `stage endpoint_identity`;
`scene/endpoint_check_ready.json` has `ok: false`, `failed: compute_app_pid`; the earlier guard checks (lease path,
observed UUID/lease, server alive, inherited lease fd, server lease fd, listener PID, `/props` model/context/slots)
passed. The driver killed the server, released both leases and sealed the scene. **No chunk directory was created,
no campaign or audit ran, no label/test/evaluation value was read, and no other user's process was touched.**

## Likely cause and the fix to review

The reviewed production driver starts the server without pinning it to the leased card:

```bash
# docs/r1/reports/d3a_production_ada_20261129/production_driver.sh (sha256 186ad2ff…)
taskset -c "$CPU_AFFINITY" "${SERVER_ARGV[@]}" > "$V/server.log" 2>&1 &
```

The Ada P7 engineering script, which did use the card successfully, set the device explicitly:

```bash
# docs/r1/reports/d3a_ada_20261129/p7/run_p7_ada.sh
CUDA_VISIBLE_DEVICES="$GPU_INDEX" taskset -c "$CPUS" "${SERVER_ARGV[@]}" > "$P7/server.log" 2>&1 &
```

With `CUDA_VISIBLE_DEVICES` unset the server is not bound to the manifest's card 7; the guard correctly refused. P7
did not run the endpoint guard, so this defect was not caught in engineering. The fix is a reviewed unit on
`production_driver.sh` that derives the card index from the canonical lease (or the manifest UUID) and exports
`CUDA_VISIBLE_DEVICES` before starting the server, plus a short endpoint-guard test with a live server. The signed
manifest, route and pins need not change; whether the driver hash must enter the launch record is the coordinator's
decision.

## Run ID and next action

The production run ID `d3a-prod-20261128-a` was bound for this launch but **no campaign consumed it**
(`records/run_id_ledger.json`: `state: launch_stopped_before_campaign`, `used_by: []`, attempt `a01`
`stopped_endpoint_identity`, sealed scene named). A relaunch after a reviewed driver fix is a new launch attempt;
the coordinator decides whether it reuses `a01` or opens a new attempt and whether a note/record update is needed.
`compute/20261129-19` (E-INT short shape measurements) stays behind D.3a and is not started.

## Hashes

| Item | sha256 |
|---|---|
| Signed note `d3a_20261129.md` | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Frozen rev 7 pre-declaration | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Manifest (rev 7 binding) | `2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577` |
| 49-record set seal `PRODUCTION_RECORDS_SHA256SUMS` | `364ce1f53e3c3c327c37ba3d09c604e20a0024976e872e8a5bf71f03a5e17aff` |
| 49-chunk matrix | `9c8ade7bbe7af21efd8c0fd2c3694bd991aeae0319344ce7bf8a4de6835b6d78` |
| Run-ID ledger | `e387d112e154e8616e96dde2977b8eafda6cbb49df02732dd2c4ecf8b28b7e10` |
| `chunks.tsv` | `2114b8817cc5757e7ad5acedfd58adb9646b93e34f0a56bebb3601c8f0d1b2f4` |
| Production driver | `186ad2ff05bdc0b2a31db37da817538e7c9b66717361d6dbd844e85474021ff5` |
| `STOP.json` | `8b7180759fc0d4f6dc0cee4b64c43212ff4dc935350331da00c751f8ab7b9001` |
| `endpoint_check_ready.json` | `051a97f58a8f4d7531fc182607142708ceff14b9b59f95f6141ee81f539ffac9` |
| Scene final seal `SCENE_SHA256SUMS.final` | `5a98449536037867308fc1f3b8a3fbb12bc92479d84b34a5c51679e8a557fd81` |
| Stop evidence tarball | `4b58d54f9336e951a990c7eb025fe34af3858eb622c360acb35e8a301d3fcc51` |

`scene/SHA256SUMS` is the driver's seal from before the wrapper appended its end lines to `launch.status`; every
file in it matches except `launch.status`, whose final two end lines were written after the seal.
`scene/SCENE_SHA256SUMS.final` seals the final scene. `records/PRODUCTION_RECORDS_SHA256SUMS` covers the manifest,
the matrix, the exemplar, the run-ID ledger and all 49 production launch records.

**Decided alone:** to use the B.2 docs-only authority overlay on the `421559da` checkout (the card's
“tree equals it outside `docs/`”); to stage the reviewed screening cache at the manifest's `data_cache_root` and
install the climate/sonar caches into the two harness node placeholders; to bind the signed production run ID into
the 49 launch records and write a production run-ID ledger; and to seal and report the endpoint STOP rather than
retry with an unreviewed driver change.

**No main push, no force push, no deletion; no other user's process or file touched.**
