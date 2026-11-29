# Independent review — D.3a driver card-binding fix and live proof (compute/20261129-20)

**Verdict: NOT ACCEPTED.**

The driver fix is technically correct and the committed live-proof JSON evidence is internally
consistent, but the deliverable record is not acceptable as a sealed capture: all three
`captures/*/SHA256SUMS` fail `sha256sum -c` because 10 sealed files are gitignored and absent from
the branch. This is the same B1 blocker raised in the prior Ada-production review
(`D3A_ADA_PRODUCTION_REVIEW_20261129.md`, first pass at `b8a8eca4`), and it must be fixed before
the proof is cited by the a02 relaunch. No code change is required; the record needs its logs
force-added or its seals regenerated over the committed subset.

| Item | Value |
|---|---|
| Task | `compute/20261129-20` item 1 |
| Base | `origin/main` `fe181bac5055d29e0e3f13543e4a56eb1f4b2871` |
| Code fix | `65d8f619f5cb6c3b6fde0380080e82dda3b64e69` (parent `fe181bac`) |
| Record | `c9d5f8cf30fd843e64dd50f5ab8eca5fdf0d77b4` (parent `65d8f619`) |
| Deliverable | `origin/compute-20261129-20-d3a-driverfix` @ `c9d5f8cf` |
| Review branch | `compute-20261129-20-driverfix-review` (this record, based at `c9d5f8cf`) |
| Method | fresh worktree at `c9d5f8cf`; git objects only; no host access; no live rerun |

## 1. Scope — PASS

`git diff --name-status fe181bac..c9d5f8cf` touches exactly:

- `M docs/r1/reports/d3a_production_ada_20261129/production_driver.sh`
- `A docs/r1/reports/d3a_driverfix_20261129/` (record + captures + proof script)

`git diff --name-only fe181bac..c9d5f8cf -- r1/` is empty; `-- docs/r1/authorizations/` is empty;
`-- docs/r1/reports/d3a_launch_binding_20261129/` is empty (the 53-entry
`ROUTE_SHA256SUMS`/`d3a_launch_binding_20261129/` set is unchanged and contains no driver entry).
`git show --stat 65d8f619` is one file / 44 insertions; `c9d5f8cf^` is `65d8f619`. No signed note,
no `r1/` code, no route-seal file changed.

## 2. The card-binding fix — PASS

Old driver `186ad2ff05bdc0b2a31db37da817538e7c9b66717361d6dbd844e85474021ff5`; new driver
`025051551371da01c7335b9873a7b1563b0de95456bf588a2772c82e64cc0402`.

`bind_gpu_lease` is inserted after the manifest CPU-affinity check and before
`verify_environment`/leases/server. It:

- derives `index` from the basename `gpu<N>.lock`;
- reads `route.gpu_uuid` from the manifest;
- compares it with `nvidia-smi -i <index> --query-gpu=uuid`;
- writes `gpu_binding.json` and exits **87** on no-index, unreadable manifest UUID, or UUID
  mismatch, before any lease or server;
- on success writes `gpu_binding.json` (`ok:true`) and `export CUDA_VISIBLE_DEVICES="$index"`.

The `export` is unconditional, so it overrides an inherited empty (or stale) value. The only
change is the additive block; no guard/assertion was relaxed. `bash -n` on
`production_driver.sh` and `proof_20261129.sh` both return 0.

Minor: the block does not compare `$GPU_LEASE` with `manifest.route.gpu_lease_path` before
taking it. The guard's `lease_path` check catches a non-canonical path at rc 90 after the server,
not at bind time. The production default is canonical, so this is hardening, not a blocker.

## 3. a01 diagnosis — SUPPORTED, one detail unverified

The committed a01 STOP scene (`fe181bac:docs/r1/reports/d3a_launch_stop_20261129/scene/`) shows:

- `endpoint_check_ready.json` (`051a97f5…`) `ok:false`, `failed:"guard"`, reason
  `compute_app_pid: nvidia-smi must list the server PID exactly once as a compute process`;
- `STOP.json` (`8b7180…`) rc 90, `server_pid 1671758`;
- `launch.status` `cuda_visible_devices=unset`, `driver_rc=90`; card 7 was empty in
  `lease_start.txt`.

That is consistent with the new record's diagnosis: with no card pin and an empty
`CUDA_VISIBLE_DEVICES`, `llama-server` used the CPU, so `nvidia-smi --query-compute-apps` listed no
server PID and the guard stopped at `compute_app_pid`. The fix addresses that cause.

**Could not verify from git objects:** the record's claim that a01 `server.log` shows
`llama threadpool init, n_threads = 48` and no `ggml_cuda`/device line. The a01 `server.log` and
`driver.log` are listed in `scene/SHA256SUMS` (`server.log` `1c4725…`) but are absent from the
commit; the scene's own seal fails on those gitignored logs (plus `launch.status`, documented).
The guard failure is independent evidence, so the diagnosis stands, but the quoted log line is not
reproducible from the repository. Related wording: "The a01 STOP is reproduced" is loose; no
old-driver reproduction run is recorded — the a01 scene is the evidence.

## 4. Live proof — substantive evidence PASS; seals FAIL (blocker)

Success (`RUN_CHUNK=0`, live server on card 7):

- `captures/success/endpoint_check_ready.json` (`ced04e…`): `ok:true`, `failed:null`, 13/13 checks
  true, `server_pid 1885340`; `compute_app_pid` lists PID `1885340` on
  `GPU-3719bd35-06de-4674-7c7a-e56136fed589` (card 7) and `compute_app_uuid` is the same UUID.
- `captures/success/gpu_binding.json` (`662ca6…`): `ok:true`, index 7; `DRIVER_EXIT` is 0.

UUID refusal:

- `captures/refusal_uuid/gpu_binding.json` (`aa3aa0…`): `ok:false`, `reason:"uuid_mismatch"`,
  index 6, manifest UUID card 7 vs live UUID card 6; `DRIVER_EXIT` is **87**.

Wrong-card refusal:

- `captures/refusal_wrongcard/endpoint_check_wrongcard.json` (`a609e0…`): `ok:false`,
  reason `compute_app_uuid: the server PID must compute on the manifest GPU UUID`,
  `server_pid 1885882`; `GUARD_EXIT` is **90**.
- `compute_apps.txt` lists PID `1885882` on `GPU-3b36edea-…`; `card6_uuid.txt` is that UUID and
  `card7_uuid.txt` is the manifest card-7 UUID; `server.pid` is `1885882`.

The record's quoted key hashes all recompute: precondition `ac994c…`, success `gpu_binding`
`662ca6…`, success endpoint `ced04e…`, UUID-refusal `gpu_binding` `aa3aa0…`, wrong-card endpoint
`a609e0…`; `observed_card7.json` is `97d0ca…` in both success and wrong-card captures. The proof's
manifest is the production binding `2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577`
(`d3a_launch_binding_20261129/manifest.json` = `d3a_launch_stop_20261129/records/manifest.json`),
not the engineering record's `3278871b…`.

No campaign/chunk/audit directory is added by the branch, and the production run id
`d3a-prod-20261128-a` is not recorded or consumed (only disclaimers; the production
`run_id_ledger.json` on main still says `launch_stopped_before_campaign`, `used_by: []`).

**Blocker — all three capture seals fail.** `cd <capture> && sha256sum -c SHA256SUMS`:

| Capture | Result |
|---|---|
| `success` | 16 OK, 5 missing: `driver.log`, `environment_pin.log`, `guard.log`, `server.log`, `status.log` |
| `refusal_uuid` | 3 OK, 2 missing: `driver.log`, `status.log` |
| `refusal_wrongcard` | 12 OK, 3 missing: `guard.out`, `server.log`, `status.log` |

Every committed entry verifies; there is no hash mismatch. The 10 absent files are gitignored
(`.gitignore:3 *.log`, `:4 *.out`) and were not force-added. The record therefore cannot be cited
as a sealed capture. Fix: `git add -f` the 10 files (the prior review's B1 fix) or regenerate the
seals over the committed subset and state the exclusion; no live rerun is needed.

## 5. Honesty and id separation — PASS with one note

The record explicitly leaves the fresh tier-E review **pending**; it does not claim a review that
has not happened. Engineering id `d3a-eng-driverfix-20261129-a` and production id
`d3a-prod-20261128-a` are clearly separated; the production id is not used. One unverified claim:
"The full `r1/tests` suite was run anyway … see the round report" has no test capture in this
record. I ran only the focused endpoint-guard tests.

## 6. Tests run

```
$ cd <worktree at c9d5f8cf>
$ PYTHONDONTWRITEBYTECODE=1 AR_HARNESS_ROOT=/private/var/folders/.../opencode/harness9bb \
  .venv/bin/python -m pytest -q -p no:cacheprovider r1/tests/test_d3_endpoint_guard.py
22 passed, 1 skipped in 0.22s   (rc 0)
```

The test file `r1/tests/test_d3_endpoint_guard.py` is `6f23da…` at `fe181bac` and at the tip
(unchanged; no `r1/` diff). `bash -n` on the driver and proof script both pass.

## Findings to fix (M1 is the blocker; M2–M5 are minors)

- M1 (blocker) — broken capture seals / 10 gitignored files absent; see §4.
- M2 — a01 `server.log` `n_threads = 48`/no-CUDA-line claim is not in the committed a01 scene;
  add the log (force-add) or soften the claim. The guard failure supports the diagnosis.
- M3 — the success proof does not record the inherited `CUDA_VISIBLE_DEVICES`; the override is
  proved by code inspection (unconditional `export`), not by the capture. Add the inherited value
  to `preconditions.txt` or a driver status line (the `status.log` is currently missing anyway).
- M4 — `bind_gpu_lease` does not compare `$GPU_LEASE` to `manifest.route.gpu_lease_path` before
  taking the lease; the guard catches it later at rc 90. Optional hardening.
- M5 — "The a01 STOP is reproduced" should say the a01 scene is the evidence; no reproduction run
  is recorded.

## What I could not verify

- The a01 `server.log` line and the success/wrong-card `server.log`, `driver.log`, `status.log`,
  `guard.log`, `environment_pin.log`, `guard.out` (all absent).
- The inherited `CUDA_VISIBLE_DEVICES` of the success shell.
- The live host run itself (git objects only; no host access).
- The full `r1/tests` suite claim (not captured; focused tests only).
- The a02 relaunch (out of scope; untracked a02 scripts in the author's worktree are not part of
  this branch).

## Recommendation

Fix the seals (force-add the sealed logs, as in the prior accepted Ada record), optionally add the
a01 `server.log` or soften the claim, then request a re-review. The driver fix itself is correct
and needs no code change for the a01 cause; the relaunch record should cite the reviewed driver
sha `025051…` only after the record is re-sealed and re-reviewed.
