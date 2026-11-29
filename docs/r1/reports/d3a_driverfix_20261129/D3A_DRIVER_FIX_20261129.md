# D.3a production driver: card binding fix and live proof (ENGINEERING_ONLY)

**Task `compute/20261129-20` item 1.** Base `origin/main` `fe181bac5055d29e0e3f13543e4a56eb1f4b2871`.
Deliverable branch `compute-20261129-20-d3a-driverfix`. Engineering ids
`d3a-eng-driverfix-20261129-a` (first proof) and `d3a-eng-driverfix-20261129-b` (supplement);
the production run id `d3a-prod-20261128-a` is **not** recorded or consumed by this unit.

No campaign, chunk, audit, label or evaluation value was read. The only server started here
is the 31B proposer on an empty Ada card for the endpoint proof; it was stopped after each
case.

## Result

The a01 STOP is diagnosed and fixed. The reviewed driver derived no card, so the inherited
empty `CUDA_VISIBLE_DEVICES` made `llama-server` fall back to the CPU and the endpoint guard
correctly refused at `compute_app_pid`. The fixed driver derives the index from the canonical
`gpu<N>.lock`, cross-checks the manifest `route.gpu_uuid` against `nvidia-smi` for that index,
and exports `CUDA_VISIBLE_DEVICES` for the probe, the server and the chunk. On an empty Ada
card 7 the whole driver path then passed the endpoint guard with a live server on that card,
including a repeat with an explicitly empty inherited `CUDA_VISIBLE_DEVICES`; the two refusal
cases stopped before any campaign.

| Case | Result | Key capture |
|---|---|---|
| Success: driver, live server on card 7, `RUN_CHUNK=0` | **PASS**, driver rc 0; all 13 endpoint checks true | `captures/success/` |
| Success with an explicitly empty inherited `CUDA_VISIBLE_DEVICES` | **PASS**, driver rc 0; server on card 7 | `captures/success_empty_cvd/` |
| Refusal: lease names card 6, manifest names card 7 | **PASS (refused)**, driver rc **87** before any lease or server | `captures/refusal_uuid/` |
| Refusal: live server on card 6 under the card-7 lease and manifest | **PASS (refused)**, guard rc **90** at `compute_app_uuid` | `captures/refusal_wrongcard/` |

The production run id stays unconsumed: no chunk directory, no campaign and no audit was created.
The relaunch is a separate step, after the fresh review (task item 2).

## 1. a01 cause

The a01 capture (`compute/20261129-18`, scene
`/data1/zli538/paperb_d3a_20261129/work/d3a_prod_launch_20261129/driver_launch_20261129`)
starts the server as `taskset -c "$CPU_AFFINITY" "${SERVER_ARGV[@]}" &` with no card pin. The
launch shell carried `CUDA_VISIBLE_DEVICES=` (empty; `run_production.sh` printed it as
`unset` because it used `${VAR:-unset}`). With no visible CUDA device, `llama-server` loaded
on the CPU; `server.log` is consistent with that (it shows `llama threadpool init,
n_threads = 48` and no `ggml_cuda`/device line), but the line is not distinctive: the
successful GPU server logs show the same. The direct evidence is the guard's own
`compute_app_pid` failure: the server was alive, served the listener and `/props`, yet
`nvidia-smi --query-compute-apps` did not list its PID as a GPU compute process, so the guard
stopped at `compute_app_pid` (rc 90) before the chunk module was imported. The run id was not
consumed.
Byte copies of that scene are committed at `captures/a01/` (`server.log` sha256
`1c47255411d53f5ae24425bff74a7662287548b6b7044dba3ad3e3609db12d74`, `launch.status`
`6c54524b7adba7f5029cdd794c401c03c5ae3b8c717c9f0cfc65906275afd804`, with their own
`SHA256SUMS`), so the a01 scene evidence is in this record rather than only on the host.

## 2. The fix

`production_driver.sh` sha256 `025051551371da01c7335b9873a7b1563b0de95456bf588a2772c82e64cc0402`
(was `186ad2ff05bdc0b2a31db37da817538e7c9b66717361d6dbd844e85474021ff5`). The only change is
the new `bind_gpu_lease` block after the manifest CPU-affinity check and before
`verify_environment`; the chunk, probe, guard and environment components are untouched.

- It reads the card index from the basename of `$GPU_LEASE` (`gpu<N>.lock`) and reads
  `route.gpu_uuid` from the manifest.
- It compares that UUID with `nvidia-smi -i <index> --query-gpu=uuid`.
- On success it writes `gpu_binding.json` (`r1_d3_gpu_binding/v1`, `ok: true`) and exports
  `CUDA_VISIBLE_DEVICES=<index>`; every child, including the server, is pinned to the leased
  card regardless of what the launch shell inherited.
- It fails closed with **rc 87** and `gpu_binding.json` (`ok: false`, with `reason`) before
  any lease, environment check or server when the lease name carries no index, the manifest
  UUID is unreadable, or the UUIDs differ.

The block deliberately does not duplicate the endpoint guard's `lease_path` equality check.
Two different lease files for the same card (for example a `D3A_GPU_LEASE` copy of
`gpu7.lock`) pass this block and are then refused by the guard at rc 90 before any chunk;
the guard is the single authority for the lease inode and its card UUID. This is recorded as
a known minor, not relaxed: nothing can start a chunk on a card the guard has not proved.

The success `gpu_binding.json` sha256
`662ca6ef4bfbfe0762a24a7025b0c2eb6452f9caee61f8ecda8f930078f3d1d8`:

```
{"schema":"r1_d3_gpu_binding/v1","utc":"2026-11-29T18:01:49Z","ok":true,
 "lease":"/data1/zli538/r1_locks/gpu7.lock","index":7,
 "manifest_uuid":"GPU-3719bd35-06de-4674-7c7a-e56136fed589",
 "live_uuid":"GPU-3719bd35-06de-4674-7c7a-e56136fed589"}
```

## 3. Live proof

Run as `zli538` on `ucrtasl` at `2026-11-29T18:01:49Z–18:02:06Z`, with the reviewed manifest
`2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577`. Preconditions
(`captures/preconditions.txt` sha256
`ac994c5ffb446bcb7a492ed7d2c859fe36a1b71072e5e19d3e16e94cedc5d871`): cards 6 and 7 both
empty (5 MiB used, 0 apps of ours), both leases free, no P.4/D.3/E-INT process of ours.

### 3.1 Success — driver with a live server on card 7

`RUN_CHUNK=0`; the driver took `gpu7.lock` and `cpus-64-79.lock`, wrote the probe, started the
server (pid `1885340`) and the guard ran `endpoint_check_ready`. Every check passed:

```
lease_path, observed_uuid, observed_lease, server_alive, guard_lease_fd,
server_lease_fd, listener_pid, props_model, props_n_ctx, props_slots,
compute_app_pid, compute_app_uuid, lease_card_uuid   all true
```

`endpoint_check_ready.json` sha256
`ced04eca12dba80265476a366da048f10475b7c5dae4c201f5436a55b23c160e`; `ok: true`,
`failed: null`. The driver then skipped the chunk by design and released the leases
(`driver_rc 0`).

**Repeat with the exact a01 condition.** The success path was run again under
`d3a-eng-driverfix-20261129-b` with `CUDA_VISIBLE_DEVICES` explicitly exported as the empty
string (`captures/success_empty_cvd/supplement_preconditions.txt` sha256
`53954ddd0d30d41bf851ed49a535b21502f680cd38eb268971db53bc21aa6d68` records
`inherit_cuda_visible_devices=<unset>` before the export and
`exported_empty_cuda_visible_devices=` after it). The driver derived index 7,
the live server (pid `1935952`) passed all 13 endpoint checks, and `driver_rc` was 0:
`captures/success_empty_cvd/endpoint_check_ready.json` sha256
`8529cc2f1b2c5c0aaa0c9437e3988ed14341d961cb1aa88e9dfa41c8496613df`,
`gpu_binding.json` sha256 `3c5f78591b31dfb8bb97154864976751c84ee9ac4cce4c671bc83675d6173e66`.
This is the M3 proof that an empty inherited value cannot reach the server.

### 3.2 Refusal — lease/manifest UUID mismatch

With `D3A_GPU_LEASE=/data1/zli538/r1_locks/gpu6.lock` and the card-7 manifest, the new
block stopped at **rc 87** before any lease, environment check or server. `gpu_binding.json`
sha256 `aa3aa041027dbf7856f2e86c1846255b9a6d1424a45d25bf8083fd88b01dd5c7`:

```
{"ok":false,"reason":"uuid_mismatch","lease":".../gpu6.lock","index":6,
 "manifest_uuid":"GPU-3719bd35-06de-4674-7c7a-e56136fed589",
 "live_uuid":"GPU-3b36edea-1a09-a37e-aa42-8277c7319e77"}
```

No server or lease was created by this case.

### 3.3 Refusal — a live server that lands on another card

A server was started deliberately with `CUDA_VISIBLE_DEVICES=6` on port 8095 under the
card-7 lease (fd 9) and the card-7 manifest. `compute_apps.txt` records pid `1885882` on
`GPU-3b36edea-1a09-a37e-aa42-8277c7319e77` (card 6, 21,660 MiB). The endpoint guard refused
at **rc 90**; its `failed` field is the generic `guard` and its `reason` is
`compute_app_uuid: the server PID must compute on the manifest GPU UUID`.
`endpoint_check_wrongcard.json` sha256
`a609e09a499315fcbd7ab16f7f55046d16027a222f94dab8fe0d8e9b27f8c16f`. The listener, `/props`
model/context/slots and lease-inode checks all matched, so this is exactly the wrong-card
case the guard must catch.

## 4. Tests and review

- `bash -n production_driver.sh` and `bash -n proof_20261129.sh`: PASS.
- The change is a `docs/` shell driver; no `r1/` code changed. The full `r1/tests` suite was
  run at the tip and at base `fe181bac` with the same pinned harness
  `9bb416805175149eb87b71f28d77530572aa4bce` and venv. Both runs report
  **128 failed, 5127 passed, 165 skipped, 3 errors, 71 subtests passed**; the sorted
  `FAILED`/`ERROR` lists are identical (`diff` empty, rc 0), so **zero new failures**. The 131
  pre-existing failures are Mac-checkout environment/data failures, not this unit. Captures:
  `captures/tests_tip.log` sha256 `fdf8fc7511e1f73dc6de766f85919035fa7466d8beb5ed7236000e64ee13fbd5`,
  `captures/tests_base.log` sha256 `2713cbcd2db395a5cc73042dcc0ad7b20d77ede941e9395fd8c2b4e6711b2a3b`,
  `captures/tests_diff.txt` sha256 `36d040f8fbba61f9b4dcf381f95e8ba3507ca5144009643d1ac77b433c6a1b7d`.
- The focused endpoint-guard suite is unchanged and passes (22 passed, 1 skipped, reviewer R1).
- Fresh tier-E review: R1 returned **NOT ACCEPTED** solely on the capture seals (10 gitignored
  logs listed but absent); the code and live-proof JSON were found consistent. The seals are now
  force-added and verify from a clean `git archive`, the a01 logs are committed, and the
  empty-inherited-`CUDA_VISIBLE_DEVICES` repeat answers M3. R2 (on the sealed tip `67ab7906`,
  review tip `bf5e977b`, file sha256
  `7c034254e7d4f700b9218e02a412fcde6cbcec0a4152d717a848a07e3209fb4b`) returned
  **ACCEPTED WITH MINORS**; the remaining minors are record-evidence wording and are applied
  here without changing the reviewed driver sha256 `02505155…`. The a02 relaunch cites that
  reviewed driver.

## 5. Next

Item 2 of the card: relaunch as **attempt a02** with the same signed note
(`docs/r1/authorizations/d3a_20261129.md`, `approved: true`), paper commit
`421559da246170f3dcc53a815f5151b58821d6fb`, production run id `d3a-prod-20261128-a`, and a
relaunch record that cites the reviewed driver sha256 above. Attempt a01 stays sealed as a
pre-campaign STOP.

**Decided alone:** to put the binding before `verify_environment` so a bad lease/UUID costs
neither the environment check nor a lease; to use rc 87 (unused by this driver) and a
`gpu_binding.json` record; to prove the wrong-card refusal with a direct guard invocation
rather than a test hook inside the production driver; to keep the engineering id and
production id separate. No request was edited, no other user's process or file was touched,
no `main` push, no deletion.
