# compute/20261219-75 add. 84 (C10, C11) and add. 85 (slot w): unit report

Task: `compute/20261219-75`, addenda 84 and 85. Base `3c67894da391b7154fbfca7257c361d4ded91428` (Local ACCEPT (code), -80 add. 27).
Branch `compute-20261219-75-b4f-launch-binding`, tip **`8fd1bb8099b6b425cdb34b04b0271792f67b2579`** (fast-forward, tree `20de7483843a68060722932a38074c83d5b29832`).
Tier 2. Inactive until launch. No remote job submitted this round. No new local branch or worktree.

## C10: releases reach the lane services

| Requirement (add. 84) | Where | Test |
|---|---|---|
| Runner stops the lane services **before any release callback**, dead-man included | `tools/b4f_job_wrapper.py` `_services_first`: `release_primary` and `release_fallback` are both wrapped (`release_after_services`). The runner's stop hook, its bounded release and the `B4FBudgetGuard` dead-man all receive these wrapped callbacks. | `test_c10_every_release_callback_stops_the_services_first` (the bound command observes all three ports closed); `test_c10_runner_and_deadman_are_built_with_the_wrapped_callbacks` (identity of `runner.release_*` and `budget.deadman_*_release` inside a running unit) |
| Fits the release bound | `LaneServices.stop_for_release`: SIGTERM to all groups at once, SIGKILL to survivors after 15 s, then up to 5 s (`RELEASE_STOP_BOUND_S` 22 s). On `ada_lane` a `release.*.timeout_s` above 54 − 22 = 32 s is refused at binding. | `test_c10_parallel_stop_fits_the_release_share`, `test_c10_release_command_must_leave_room_for_the_service_stop` |
| Fail-closed on an unverified stop | The bound command still runs (it ends the job's own GPU use), but the result is `released: False` with `lane_services_stop.error`. The lease stays, the card stays busy and the dead-man retries; each retry stops the services first. | `test_c10_unverified_stop_makes_the_release_unconfirmed_but_still_runs_the_command` |
| pid, pgid and start time durable **before admission** | `<lane run root>/services/<unit_id>.json` (`b4f_lane_services_record/v1`). Written atomically and fsynced: empty before the first spawn, one row per service **right after the spawn and before readiness** (state `starting`), then `verified`, then `stopped`. Start identity is the Linux boot id plus `/proc/<pid>/stat` field 22. The path is in `record()`, so also in the unit terminal and `wrapper.json`. | `test_c10_durable_record_exists_before_the_acquisition_note` (record read inside the `acquisition` note) |
| The bound Ada release command can stop them | `tools/b4f_lane_services_stop.py --run-root R --unit-id U` (or `--record P`) → `stop_from_record`. A group is signalled only if the recorded leader is the same process (pid plus start identity), or the leader is gone and the group still exists (Linux never reuses a pid that is still a live pgid). A reused pid is never signalled. Exit 0 only when every group is gone and every port closed. It never touches the lease or the journal. | `test_c10_stop_tool_stops_orphaned_services_from_the_record` (a real orphan: the spawning process `os._exit`s, the services keep serving, the tool stops them, the second call reports `already_stopped`, a missing record exits 1); `test_c10_stop_from_record_never_signals_a_reused_pid` |

**Recovery-table row for 8h r3 (C10):**

| Case | Steps |
|---|---|
| Wrapper gone (killed, OOM, dead-man thread gone with it) while lane services may still run on the bound card | 1. On Ada: `python3 -B tools/b4f_lane_services_stop.py --run-root <lane run root> --unit-id <unit_id>`. 2. Exit 0: every recorded group is gone and every port is closed. Continue with the existing out-of-band release row: `note("release")`, then unlink the lease, under `binder.locked()`. 3. Exit 1, or `no record`: do not release. The lease stays, the card stays busy and the Coordinator decides. No record means the wrapper died before the first spawn (the record is written before it); the lane journal then has no `acquisition` either. |

## C11: production `lane_services` specs

- Code: `validate_specs(specs, production=True)` requires `ready_path` and `exe_sha256`. The wrapper validates `ada_lane` specs in production mode at construction (`test_c11_production_specs_need_ready_path_and_exe_sha256`, both fields, spec level and wrapper level). Readiness is an HTTP 200 on `ready_path`, not a bare TCP connect.
- Specs for Local's single review: `lane_services_specs.draft.json` (this directory).
  - **Proposer:** the Ada llama-server build, `exe_sha256` `7a9465659b4c5ddb25ff6e717ec7334090e432c7d797073bc3aabb97d2d55607`, port 18097, `/health`.
  - **Kev K and P sidecars:** `r1.c3.serve --torch`, ports 18098 and 18099, `/health`.
- **Open binding condition (new, launch only):**
  - The K/P sidecars need torch. The bound Ada runtime `venv-9bb4168` has no torch, and no Ada sidecar interpreter is bound or hashed.
  - The sidecar `exe_sha256` therefore cannot be given yet, and the production wrapper refuses the specs until it is.
  - The proposer's GPU serving flags also still have to be rendered from the bound `proposer_manifest`. The B1 flags were CPU-only.

## Tests (Tier 2, Mac, loopback 127.0.0.1, compute venv, harness = clean 9bb4168 clone via `run_pytest.py`)

- `r1/tests/test_b4f_lane_services.py`: **32 passed**: the 22 existing C9 items (two wrapper fixtures now carry `exe_sha256`) plus 10 new C10/C11 items.
- All `r1/tests/test_b4f*.py` (18 files): **439 passed**, 0 failed. At `3c67894da` the same set gave 429 passed; the +10 are the new tests.
- The harness clone stayed clean.
- **C4 (full suite) is not claimed here.**
  - A full run on `3c67894da` started by the previous session (`work-rbc-75-add81/c4`) was still running at 04:18 CET (34 %). It is interim evidence only.
  - C4 is run once on the final candidate tip, after the remaining add. 83 items, including `test_b4f_lane_services.py` with loopback.

## Changed files (SHA-256 at `8fd1bb809`)

```
b8b3a2ad6eaa465fd23a6cd335198f742a5f07be198cf64fd3e14b1ef2648aa0  r1/c3/b4f_lane_services.py
8b4f4fd5ef3a0b8cb4e8cca002a7536ff83bfe7d11ddf4411fd555c7d680226f  r1/tests/test_b4f_lane_services.py
1d138418a2e33af96933e9a68532b96ba8831b3bfa6a6d2accddbfab12d14f8a  tools/b4f_job_wrapper.py
6b2c7f5e02dc96218ac388240b2ac7fbc4516d8c9bc88cb876f4cdfdf7925966  tools/b4f_lane_services_stop.py
```

## Add. 85: slot w

- The guarded alignment to `3c67894da` was attempted at this round's start. The guards passed: HEAD was `75efeb829` as expected, the index was clean with no `index.lock`, and the 19 dirty paths equalled the 19-path target diff, each byte-exact.
- The sandbox then refused `index.lock` creation in the slot's git directory (`Operation not permitted`). Nothing was staged or checked out, and the index is unchanged.
- **Slot w is not needed at the tip.** Commits go through a private index (as for 497360736, 3c67894da and 8fd1bb809).
- Slot w's working tree holds exactly the `8fd1bb809` content, with HEAD still at `75efeb829`.

## Remote state and blockers

- No Ada or HTCondor submission this round. No new job ID. Inherited jobs are unchanged; none was queried.
- **Launch-link check:**
  - `round.json` `verified_link` equals the round's supervisor connection id.
  - There is **no fresh `health.json`** in the compute state; the only `health.json` is a 13 Dec D.3c file.
  - So no remote dispatch this round. The add. 83 item 2 R6.3 place-only job (new clean 9bb4168 runtime root, new journal key, no fetch) waits for a round with a matching fresh health link.
- New launch binding condition: the K/P sidecar interpreter on Ada (C11, above).

## Next

1. **Local:** one review of C10, C11 and the spec draft at `8fd1bb809`.
2. **Compute, same card (add. 83), CPU only:**
   - §2 corrections: denominator against r5, blinded per-arm reconciliation, replay 1,024 enforcement, joint prompt+decode bound;
   - stage-condition evidence;
   - consolidation extracts;
   - the PLAN row draft;
   - rebinding on the final tree.
3. **Compute, needs a matching health link:** the R6.3 place-only job.
4. **Compute, last:** C4 on the final tip, then the final candidate to the Coordinator for Science.
