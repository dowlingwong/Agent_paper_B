# compute/20261213-10 — D.3c proposer attestation: **steps 1–2 DONE; step 3 STOP on the live `/health` contract**

**for: coordinator** · **Result: STOP (step 3), after a complete step 1 and step 2.**
Card `compute/20261213-10`, coordinator GO for steps 1–3 at `13 Dec ~18:55` (PLAN §10
`R1-D3C-LAUNCH-SEQUENCE`). Proposer is **running and kept up**; nothing was launched.

## Stated before the work

- **Task ID.** `compute/20261213-10`, phase-2 preparation steps 1–3.
- **Base SHAs.** `origin/main` `737ca469d`; `origin/coord/coordinator` `702dccbbf`;
  `origin/coord/compute` `4e75df6c8`. Planning revision `codex/paper-bc-restart-dec13`
  `d24a0159e` (published in main `66cd5088`; later main decisions supersede).
- **Launch commit.** `e277cf48dbfa0ea811329f457e19ee3ff13c19b7`, tree
  `6126764e5e650c7cba17ffc1589fc5f2bfd16075`; harness
  `100dd560a3819853aebe2d366eca581e0bd3014a`, tree `43d9078b2fa514efc3c1a982073d196cffd855aa`.
- **Existing work resumed.** Reused the completed M9 attempt-2 receipts and the
  focused evidence; did not rerun the matched suite or the final fixture; did not
  touch the preserved attempt-1/attempt-2 scenes.

## Step 1 — pre-lease checks: PASS

Hashes computed at the exact launch commit `e277cf48` (clean detached worktree)
and against the staged copies consumed by the driver:

| Item | Value |
|---|---|
| signed note `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md` | `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440` |
| launch commit / tree | `e277cf48…` / `6126764e…` |
| harness / tree | `100dd560…` / `43d9078b…` |
| driver `r1/c3/d3c_smoke.py` | `d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4` |
| C7 analysis `r1/c3/d3c_outcome.py` | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |
| A5 sidecar runtime `r1/c3/serve.py` | `70062c60e2d987d7b2368e12965d48ff9f08819e64e20840150d1ce30ba73a5e` |
| arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| A2 constants | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` |
| A5 deployment manifest | `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd` |
| smoke specification | `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |
| final-fixture receipt (attempt 2, driver-validated) | `372092d7adcdd173507ad8239b7f5c9fef4387b0ca0866050e495dfbdf210205` |
| matched-suite receipt (M9 attempt 2, driver-validated) | `17a885080f8a1904e6166930cf69af78172ecaf519b9240a58d3a8e386b1374f` |

A draft `r1_d3c_launch/v1` manifest does not exist anywhere in the repository or
the compute state (searched all refs and the staging roots); step 3 was to create
it. That artifact cannot be finalised while the `/health` contract fails (below).

## Step 2 — TASL-7 proposer start for the attestation: DONE, server kept up

- **Remote name.** `d3c-proposer-attest-20261213a` (TASL-7 tmux at start; the
  server is now a detached `setsid` process under the same root, by design: it
  must survive the round).
- **Root (outside every checkout).** `/home/dowling/r1_tracks/d3c_proposer_20261213a`.
- **Journal.** `intent` then `submitted` recorded before/after submission; the
  round journal carries the same key and `remote_id`.
- **Lease.** `/home/dowling/r1_locks/gpu0.lock` held by the server PID **3279975**
  (fd 9 → the lock; `fuser` confirms). `gpu-lease.json` (`d3c_gpu_lease/v1`) has
  `pid=proposer_pid=3279975`, `started_utc=2026-12-13T18:03:59Z`, and a monitor
  PID `3280571` writes `ended_utc`/`held_seconds` when the server exits.
- **GPU.** TASL-7 `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`, RTX 4090
  `24564 MiB`, driver `580.196.07`; 48 MiB used at admission, no foreign compute
  app; 21,570 MiB after model load.
- **Model/binary.** GGUF `2959c1b0…`, `19,598,489,952` bytes; `llama-server`
  `b70f488248ba6c77c1a0750ba666e08d827fc42cfdac918726b6704aaca47d8b`, version
  `0.7.0-dev (build 1, commit 620d222)`. Flags: `--alias gemma4_31b -c 32768
  -ngl 999 -np 1 --jinja --chat-template-kwargs {"enable_thinking":false}
  --cache-type-k q8_0 --cache-type-v q8_0 --no-webui --host 0.0.0.0 --port 8095`.
- **Endpoint from the worker host.** `http://100.106.74.50:8095/v1` answers
  `/health` and `/v1/models` from TASL-2; `/v1/models` exposes `id=gemma4_31b`,
  `n_ctx=32768`, one slot.
- **Attestation** (`d3c_proposer_attestation/v1`, sha256
  `ede5220e00f36dc60e7bdc8ce91ae5041511acd9fc550d6019fd04293d4d52f3`):
  `host=TASL-7`, the TASL-7 UUID, RTX 4090, `base_url`, `lease_path`,
  `lease_held=true`, `pid=3279975`, both file hashes,
  `observed_utc=2026-12-13T18:05:32Z` (after the note's `signed_utc`).
- **Proposer identity** (`sha256 3a1b8a7ea66a8d070779641f53504388dbf4ac436c7c10a146a327a8a946b960`):
  model `gemma4_31b`, `context_tokens=32768`, `thinking=false`,
  `schema=manager_proposal/v2-diff`, `cache_prompt=false`.
- **Cost.** One TASL-7 lease, ~2 min to first health, no worker lease, no sidecar,
  no campaign, no protected read. Held proposer time counts toward the 6.2 GPU-h
  reporting threshold.

## Step 3 — STOP: the pinned server cannot satisfy the driver's live `/health` check

The reviewed driver requires `/health` to echo the attestation's `pid`,
`gpu_uuid` and `lease_path` (`r1/c3/d3c_smoke.py:268-293`; the same check runs at
launch in `_validate_live_runtime`, line 1972). The pinned `llama-server` returns
only `{"status":"ok"}` — there is no wrapper and no reviewed endpoint component
that adds the identity fields.

Reproduced with the driver's own validator against the live endpoint from
TASL-2 (launch checkout `e277cf48`, harness `100dd560`, NumPy-2.4.4 venv):

```text
SMOKE_STOP: SmokeStop the live proposer health identity differs from the signed host/GPU/lease attestation
LIVE_HEALTH {"status": "ok"}
```

Consequence: any addendum published now would pass the static validators but the
step-5 launch would STOP at admission on this check. I did not fabricate a
`/health` response and did not add an unreviewed proxy: either would change what
the signed note binds (the "proposer server/flags/schema and network endpoint").

**Second, independent blocker for the live step (not for step 3's static
artifacts):** the A3/A5 frozen artifacts are still absent on TASL-2 (readiness
report `compute/20261213-03`, blocker 1; the minimal non-sealed subset has to be
copied from `ada:/data1/zli538/paperb_arms_frozen_20261208/artefacts` and
rehashed 6/6 before a live sidecar). The `r1_d3c_launch/v1` pin slots
`worker_runtime`, `dataset`, `start_code` and the runtime fields
`timeout_basis`, `measured_run_seconds`, `sidecar_command` and `placement` also
have no instantiated values in the signed note, predeclaration or reviews, so a
manifest builder would need those bindings fixed first.

### Decision needed (recommendation)

- **A (recommended, smallest honest change).** Authorize one reviewed
  TASL-7 loopback health-attestation adapter (a tiny process that serves
  `/health` with `status/pid/gpu_uuid/lease_path` from the live server and
  proxies `/v1/*` to `127.0.0.1:8095`) plus its pin in `proposer_identity`.
  Code + tests + tier-E before the addendum; no change to the signed note, model,
  flags or lease. Cost: a few lines and one review; the proposer stays up.
- **B.** Relax `_validate_live_proposer` to check the attestation against live
  `/proc`/`nvidia-smi`/lease facts instead of `/health` echoing them. A driver
  code change and tier-E re-review; weakens the current end-to-end binding.
- **C.** Point at a different already-running proposer that exposes the fields
  (none exists on TASL-2/TASL-7/Ada at 17:59Z and 18:05Z).

Also needed for either route: the launch-manifest pin map above (a short
coordinator/design binding decision) and the A3/A5 staging on TASL-2.

## Branch, evidence and tests

- Report branch `coord/compute`; tip recorded in the round-close report.
- Evidence: `reports/20261213-10-attestation-stop/evidence/` (16 files,
  `SHA256SUMS`): attestation, identity, health, models, lease, GPU before/after,
  apps, driver and server logs, start/finalize scripts.
- Tests: the driver's own `_validate_live_proposer` was executed against the live
  endpoint (output above). No `r1/tests` run was needed: no code changed.
- Independent review: none requested — this is a STOP/evidence report, not a code
  deliverable.

## Decided alone

Started the proposer as the note's §3 staging session under the coordinator's
step-1/2 GO; kept the server up rather than restarting after my fd-check race;
recorded the lease under the server as holder with a monitor for `ended_utc`;
did not restart the proposer after the attestation; did not publish, launch,
take a worker lease, start the sidecar or read any protected partition.

## What runs next / what waits

1. **Coordinator:** rule A, B or C on the `/health` contract.
2. **Compute, next round:** on A, build the adapter + tests, then the runtime,
   launch spec, addendum draft and dry validation; on B, rebuild on the new
   driver pin.
3. **Compute, independent:** stage the A3/A5 minimal subset on TASL-2 and rehash
   6/6 (launch prep, non-sealed).
4. **Compute, independent now:** `compute/20261213-20` (22 cleared SCRATCH
   items) is runnable and does not touch the D.3c line.
5. Proposer stays up: PID `3279975`, lease `gpu0.lock`, attestation valid until
   `2026-12-14T18:05:32Z`; do not restart it.
