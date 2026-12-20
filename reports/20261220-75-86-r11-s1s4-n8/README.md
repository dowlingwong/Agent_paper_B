# compute/20261219-75 add. 86 (R11, S1–S4, N8): unit report

Task: `compute/20261219-75`, addendum 86. Base `378a20b7ce0a5448b0ff9c4932674c844e400c4d` (add. 83 item 3).
Branch `compute-20261219-75-b4f-launch-binding`, tip **`808ae025d4d60c427d5df5d7a710077c8ef4a5aa`** (tree `8375526b2a98dc0e8bca961308191d523c45dff4`). Two fast-forward commits: `e81e64194` (R11, S1–S4, N8) and `808ae025d` (R11 narrowing: only an `OSError` from `Popen` marks a row `spawn_failed`).
Tier 2. Inactive until launch. No remote job submitted this round. No new local branch or worktree.
`b4f_executor.py` is unchanged, so the executor identity pin stays `c5eed2f974b6d325ae27cfabf0545c5315642240dd4f28eab03b43ea43bb4bfc`.

## R11: a wrapper killed between spawn and pid row is never "all clear"

| Requirement (add. 86) | Where | Test |
|---|---|---|
| Intent row fsynced **before** each `Popen` | `LaneServices._start_one`: pins are verified first. Then a row (name, port, argv, cwd, pins, `state: spawning`, `pid: null`) is appended and written with `_write_json_durably` (atomic replace, fsync file and directory). Only then `Popen`. After the spawn the same row gets pid, pgid and start identity (`starting`, then `verified`). If `Popen` raises an `OSError` (exec or cwd failure, reported after Popen reaped the child, so no child exists), the row becomes `spawn_failed` and is persisted. Any other exception (e.g. `KeyboardInterrupt`, which may arrive after the fork) leaves the row `spawning` without a pid. | `test_r11_interrupted_spawn_is_never_called_clear`; `test_r11_wrapper_killed_between_spawn_and_pid_row_is_never_all_clear[1,2]`: a real subprocess wrapper `os._exit`s right after the 1st/2nd `Popen` returns. The last row is `spawning` with no pid. `tools/b4f_lane_services_stop.py` exits **1**, `all_stopped: false`, `rows_without_pid` names that service. `test_r11_spawn_failed_in_process_leaves_a_clear_row` |
| Any row without a pid is not clear | `stop_from_record`: a `spawning`/`starting` row without a pid gives action `no_pid_not_clear` and `all_stopped: false`. Only `spawn_failed` (Popen raised an `OSError` in-process, so no child) counts as clear. | as above |
| An empty record is not clear | `stop_from_record` returns `all_stopped: false`, `empty_record: true` for a record with no rows; the tool exits 1. | `test_r11_empty_record_is_not_all_clear` |

**Note for Local's re-check (add. 86 says the two FINDING tests run unchanged).** The add. 28 `DRIVER` builds `LaneServices(..., production=True)` with `argv = [sys.executable, "-B", child, ...]`. Under S2 (below) a production Python service must be `<venv python> -B -m <module>` with cwd, env and tree pins. So that driver is now refused by `validate_specs` at construction (`LaneServiceError`, exit 1, no spawn). Both FINDING tests would then fail at `p.returncode == 9`, **before** reaching R11. That is not evidence either way. To exercise R11 the driver needs either `production=False` (R11 does not depend on the flag) or a compliant spec; `_prod()` in `r1/tests/test_b4f_lane_services.py` shows a compliant fixture (fake venv symlinked to `sys.executable`, package and site-packages trees bound). The R11 crash window Local targets (inside `identity()` after `Popen`) is the same as in my test: the pid is written into the row only together with the identity.

**Recovery-table row for 8h r3 (C10 row, updated by R11):**

| Case | Steps |
|---|---|
| Wrapper gone (killed, OOM, dead-man thread gone with it) while lane services may still run on the bound card | 1. On Ada: `python3 -B tools/b4f_lane_services_stop.py --run-root <lane run root> --unit-id <unit_id>`. 2. Exit 1, for any reason (no record, empty record, a row without a pid, a group or port that stays up): **do not release**. The lease stays, the card stays busy and the Coordinator decides. 3. Exit 0: every recorded group is gone and every port closed. **Then run the lane busy probe** (`r1/c3/b4f_busy_probe.sh`, parsed by `b4f_busy.parse`). **Required:** it must show the bound UUID idle (no compute app, memory at idle). If not idle: do not release; the Coordinator decides. 4. Only then the existing out-of-band release row: `note("release")`, then unlink the lease, under `binder.locked()`. |

## S1–S4: production spec conditions (bound in the rendered specs and to be stated in 8h r3)

- **S1:** `validate_specs` serialises every rendered spec and refuses any `TO_BIND` text (argv, env, cwd, pins, anywhere). The wrapper also scans the whole `ada_lane` launch config for `TO_BIND` before validating. Test: `test_s1_placeholder_text_is_refused_mechanically`.
- **S2 (sidecars):** a production Python service must be `<venv>/bin/python -B -m <module>`. `-I` is refused because it would drop `PYTHONPATH`. It must give an absolute `cwd`, `env.PYTHONPATH == cwd` and `env.PYTHONNOUSERSITE == "1"`. `trees_sha256` must bind `<cwd>/<top package>` (for `r1.c3.serve`: `<cwd>/r1`) and a `site-packages` tree under the interpreter's venv (`Path(argv[0]).parent.parent`). Every pin is re-hashed before **every** spawn; a mismatch refuses the start before anything is written or spawned. `env` may not set `CUDA_VISIBLE_DEVICES`, `PYTHONHOME`, `PYTHONSTARTUP`, `PYTHONUSERBASE`, `PYTHONPYCACHEPREFIX`, `LD_PRELOAD` or `LD_LIBRARY_PATH`. The child gets `os.environ` + spec `env` + `CUDA_VISIBLE_DEVICES=<bound UUID>` and runs in `cwd`. Tests: `test_s2_python_service_must_bind_venv_cwd_and_import_root` (parametrised refusals), `test_s2_changed_served_tree_refuses_the_start_before_any_spawn`, `test_s2_served_module_runs_from_the_bound_cwd` (the running child reports its own environment: `PYTHONPATH` = the bound cwd, `PYTHONNOUSERSITE=1`).
- **S3 (proposer):** a `llama-server` spec must give exactly one absolute `-m` model, bound in `files_sha256`; verified at every start. Test: `test_s3_llama_server_binds_its_model_file`. **Cost:** the 31B Q4_K_M model file and a torch site-packages tree are re-hashed inside the lease before each start. 8h r3 should state the measured verify time on Ada; it is outside `ready_timeout_s`.
- **S4:** fixed ports 18097 (proposer), 18098 (K), 18099 (P). One lane per host, consistent with the single-card design. A second lane on the same host is refused at start ("port already in use before the start"), which is fail-closed.
- Any other service kind is refused in production.
- Pin digests: `tools/b4f_tree_digest.py --tree <dir> ... --file <path> ...` prints the `trees_sha256` / `files_sha256` JSON (tree schema `b4f_tree_sha256/v1`: sorted relative paths with mode, symlink target or file sha256). Test: `test_tree_digest_is_content_exact`.
- Updated draft: `lane_services_specs.draft.json` (v2, this directory). It carries `cwd`, `env`, `files_sha256`, `trees_sha256`. Its `TO_BIND` fields cannot pass S1; the final render binds them.
- **Open binding condition (unchanged, launch only):** the K/P sidecars need torch. The bound Ada runtime `venv-9bb4168` has none and no sidecar venv is bound, so the sidecar interpreter, its site-packages tree digest and `exe_sha256` cannot be given yet. The proposer's GPU serving flags are still to be rendered from the bound `proposer_manifest`.

## N8: every channel's command keeps its full admitted time

- The release stop is now `RELEASE_TERM_WAIT_S` 8 s + `RELEASE_KILL_WAIT_S` 4 s + checks, bounded by **`RELEASE_STOP_BOUND_S` = 14 s** (was 15 + 5 + checks = 22 s).
- Admission uses the share `bc_lease_guard._two_channel_until` actually gives: with a fallback configured, `share = bound/2 = 27 s`, else `54 s`.
  - **Primary:** stops the services, then runs its command. Admitted at `timeout_s ≤ share − 14 = 13 s` (40 s without a fallback).
  - **Fallback:** does **not** repeat the stop, so its command keeps its whole share. Admitted at `timeout_s ≤ bound − share = 27 s`. After its command it reads the service record. If any service still runs, the result is `released: False` with `lane_services_running` (the lease stays, the dead-man retries, and each retry's primary stops first).
  - The default `timeout_s` (30 s) is checked the same way, so an unset primary timeout with a fallback is refused.
- Hence a slow or failed stop costs at most 14 s of the primary's 27 s, which leaves its admitted 13 s. The fallback's 27 s is never spent on a stop.
- Tests: `test_n8_commands_are_admitted_against_their_real_channel_share`; `test_n8_a_slow_failed_stop_leaves_the_fallback_its_whole_share` (a real running service; `stop_for_release` replaced by a slow stop that fails; through `bc_lease_guard.bounded_release_callbacks` the stop runs exactly once, in the primary channel; the fallback command runs without a second stop and reports `lane_services_running: ["proposer"]`; overall `released: False`). The 14 s stop bound (8 s TERM wait + 4 s KILL wait + 2 s for reap and port checks) rests on `stop()` waiting once for all groups, not once per service: `test_c10_parallel_stop_fits_the_release_share` (three SIGTERM-ignoring services, one shared wait). `stop_for_release` is the same `stop()` with the 8 s/4 s constants. Known polish, deferred: an explicit `timeout_s: null` on an `ada_lane` release channel raises a plain `TypeError` at construction instead of `B4FLaunchBindingError` (still refused). The runner/dead-man wiring test now expects the fallback callback `release_if_services_stopped`.

## Tests (Tier 2, Mac, loopback 127.0.0.1, compute venv, harness = clean 9bb4168 clone via `run_pytest.py`)

- `r1/tests/test_b4f_lane_services.py`: **52 passed** at `808ae025d` (32 at `8fd1bb809` + 20 new R11/S1–S4/N8/tree-digest items; 51 at `e81e64194`).
- All `r1/tests/test_b4f*.py` (18 files) on the committed bytes of `808ae025d`: **471 passed**, 0 failed (470 at `e81e64194`, 451 at `378a20b7c`). The harness clone stayed clean.
- Local's add. 28 independent file was not run here: it imports Local's add. 26/27 fixtures, and its driver is refused by S2 (see the note above).
- **C4 (full suite) is not claimed.** It runs once on the final candidate tip.

## Changed files (SHA-256 at `808ae025d`)

```
27cb8818c947983c58a40447e3531b44c90dff5378cbce19a0ecdddcbd08733b  r1/c3/b4f_lane_services.py
5dae0d7a8387d42fe45a0c0274278ba21451f1f78310e4d46576f7829f1fbeaf  r1/tests/test_b4f_lane_services.py
4c050a63b43a7559f7cb21d04dea0f2e16525c23c66a768c2238afd9bc46be46  tools/b4f_job_wrapper.py
ebc1e7a99e01529c3d2b982a70cde74324aad8a50df03c64dbdb93f9f32d112a  tools/b4f_tree_digest.py
```

## Remote state and blockers

- No Ada or HTCondor submission this round. No new job ID. Inherited jobs are unchanged; none was queried.
- Launch-link check unchanged this round: `round.json` `verified_link` matches, but there is **no fresh `health.json`** (only a 13 Dec D.3c file). So there is no remote dispatch, and the add. 83 item 2 R6.3 place-only job waits for a round with a matching fresh health link.
- Launch binding conditions: the sidecar venv (C11/S2) and the proposer GPU flags, as above.
- Inherited temporary local names: none new. Slot w (`wt-report-round-close-w-20261215T190424Z`) still has HEAD `75efeb829`; its working tree holds the `808ae025d` content. It is a working copy only; every commit goes through a private index.

## Next

1. **Local:** one re-check of R11 at `808ae025d` (with the driver note above), plus add. 83 item 3 at `378a20b7c` (already in this tip).
2. **Compute, same card (add. 83), CPU only:** stage-condition evidence (item 4), consolidation extracts and superseded digests (item 1), the PLAN row draft (item 6), rebinding on the final tree.
3. **Compute, needs a matching health link:** the R6.3 place-only job (item 2).
4. **Compute, last:** C4 once on the final tip, including `test_b4f_lane_services.py` with loopback. Then the final candidate goes to the Coordinator for Science.
