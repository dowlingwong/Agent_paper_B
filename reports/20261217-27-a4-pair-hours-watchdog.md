# compute/20261217-27 — P0 · §4A pair-hours watchdog and receipt 3 correction (tier 2, NO launch) — part 1

for: coordinator / science

## Stated before the work

- **Task ID.** `compute/20261217-27`, P0 first, tier 2 engineering, NO launch. D.3c stayed P2 and untouched.
- **Pause and holder.** Checked first: no `PAUSED` marker; fetched `origin/coord/coordinator:COORDINATOR` names Claude Code session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `c573f4e620b51e8a623c1319566a4afe30174f9e`; `origin/coord/coordinator` `0281963c84efb5687a9439340bf9e25370ea119b` (at report time `967b12cf58c46ff5be904547f7608f5f053d48af`, no card change); `origin/coord/compute` `12b9a97abe4103e87d4691c453c3c07edb4664f3`. Report slot reused clean/detached after `--check-reuse`.
- **Next action stated before the work.** Implement Science ruling v3 point 5 from card `compute/20261217-27`: a pair-hours watchdog started before the services with one absolute deadline, ending a running job through the lease wrapper and stopping both services at the deadline, refusing starts after watchdog death or limit, stopping a running batch at its next operation, and writing stop records plus `pair-hours-limit.json`. Correct receipt 3 with `RECEIPT3_FINDING.md`. Test the five planted cases on a throwaway test root with a short allowance. Keep `compute/20261217-26` item 1 (one copy of the 27 Kev fits) moving in the background; wait for Local -24 for the final clone/pins/dry runs/scripted run.

## Result (five lines)

- **Watchdog implemented and focused-tested PASS 67/67 (attempt 5).** `scripts/start_services.sh` starts `scripts/pair_hours_watchdog.py` in its own session before the two services. It reads used pair-hours through the same union of service and lease intervals as `_pair_hours_before` (shared `a4_job._used_pair_hours`), takes the hard total from pins `limits.pair_hours_first + limits.pair_hours_retry` (27.6 h) and subtracts a shutdown margin (default 120 s) for one absolute deadline. At the deadline it ends the running job through the lease wrapper (TERM, then KILL after the grace time), stops both services through `stop_services.sh`, checks recorded processes are gone, and writes stop records and `pair-hours-limit.json`. It signals only processes named in this study's records with equal start ticks. `stop_services.sh` ends the watchdog and writes its stop record. Job starts require a live watchdog start record with matching start ticks and host and refuse if `pair-hours-limit.json` exists. A running batch checks the watchdog before each campaign and stops as `STOPPED: campaign runner failed: WatchdogLost` at its next operation. Partial records stay.
- **Planted cases on a test root with short allowance.** Idle services with no job; normal shutdown before the deadline (no limit file); a service start that never gets healthy; a proposer call that never returns (deadline ended the lease-wrapped job, partial `intent.json`/`chunk` kept, observed lease restored); watchdog killed (no job starts; a running batch stopped at its next operation after 2.9 s). Each ended within the hard allowance, recorded processes gone, stop records closed, hours counted. Shutdown after the deadline took 0.41–0.88 s against margins of 1.5–4 s (and a default margin of 120 s is ample). Final pair-hours stayed below the short allowance.
- **Receipt 3 corrected with `RECEIPT3_FINDING.md`.** The digest `74234e98…` in receipt 3 is SHA-256 of JSON null: the proposal digest of row 0 where no proposal exists yet (epoch E0), not the start configuration hash; the start-files digest `d8b8c17b…` is equal in both campaigns. The first policy divergence is the keep decision of trial 8 (F keeps, X discards): history and proposal digests are equal through 24 rows (trials 1 to 8), history differs from row 24/trial 9 as it must, and the first different proposal is row 31/trial 11. All 60 execute actions were `continue`, which is why the old comparison missed the divergence. From now on receipt 3 comes from Local -24 point 1 automatic pair check. Corrected copy and source in evidence.
- **No real root, pin, launch, service or campaign touched.** `/work/dwong/pbc-20261216-19-a4` and its pins/scripts/code commit `361e40628` are unchanged; no service start or campaign ran on the real root. The final clone, pins, dry runs and one scripted run including new planted cases wait for Local -24 on main, as the card orders.
- **`compute/20261217-26` item 1 copy is active.** Source `/home/dowling/r1_tracks/pbc-20261216-12-kev-fold-fit/runs` (27 run directories, 14 GiB, read-only on TASL-7) is being copied once to `/work/dwong/kev-fold-fits-20261217/runs` (free `/work` 610 GiB before copy; target absent). Copy runs in detached Mac tmux session `pbc-20261217-26-kev-copy` (pane `%45`, pid `51617`; ssh relay TASL-7 → deepthought). At the report time it was ~285 MiB in (15 files); verification of all digests is pending completion. The selector second run waits for Local -23 on main; Ada write root is `/data1/zli538/paperb_a4_confirmation_20261217/`, nothing copied there yet.

## Changed script digests (old → new)

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `a4_job.py` | `fb98178e8ae559508b3b574001fd4fe0444358e0621b3372a3c2575f257e793d` | `0d98818cf58d88e0be5a6e260285ebad61a38748a69f13eb54eed8774cef6984` |
| `scripts/start_services.sh` | `0ff377f4f55345adc4d024663dff3ccb98446d5269bb7fd6234395f3fd9a1f95` | `7458e43e89c5b96207cb42d0037eff0c7970277376d42b923f2e68e362dc9661` |
| `scripts/stop_services.sh` | `48b84e6b7b3ea928cba12d51fe06cb3c34a7c0fa742e0940512d2edd682b7435` | `ee2d5550a93ff9194d2bf7e811130cb572127e329a01b6247504cd5141e16f85` |
| `scripts/pair_hours_watchdog.py` | absent | `d2395824f6cadaae2d355103f9a6487d5bb7a6d03ce0011b25e36582830e6c31` |

Unchanged: `lease_runner.py` `409cd588…`, `launch_wrapper.py` `d48c9281…`, `a4_start_check.py` `e1e1b2a4…`, `resume_after_stop.sh` `79ab1aeb…`, `run_audit.sh` `de4fc433…`, `run_blinded_summary.sh` `72b38578…`, `make_publication_list.sh` `e469a9a0…`, code commit `361e40628`, pin files `a4206b9c…` / `6d3c2e75…`, manifests, limits and STOPs. Deployment to the real root is pending Local -24.

## What decided alone

Host and test-root choices (deepthought `/tmp` copies with fake services and scripted manager/worker; no GPU, no real model, no real root write); the default 120 s shutdown margin and 15 s wrapper grace (configurable for tests only via environment); short test allowances; keeping the copy job in a detached Mac tmux while continuing watchdog work. No scientific decision, comparison, limit, pin, protocol or STOP changed. Coordinator technical acceptance owns acceptance.

## Tests

- **Focused scripted watchdog test, attempt 5: PASS 67/67** at 2026-12-16T23:37:41Z–23:40:04Z on deepthought, base `/tmp/pbc-20261217-27-a5`; `result.json` sha256 `731e6bb7d1abeeef8b34ff53c1b523ac63163a6622a63667729bbd433834a444`, log sha256 `624c6c81e6e80a2ee837a25f5a6baea0fd06f9d5396af4b2c7099444cfed9656`.
- **Attempts preserved.** a1 `/tmp/pbc-20261217-27-a1` failed in the test script (`Popen` `capture_output` TypeError; idle/normal checks had passed, a1 kept); a2 `/tmp/pbc-20261217-27-a2` hit test-harness timing timeouts (launch_wrapper startup measured 14.76 s; idle/normal/never_healthy/hang-kill passed, a2 kept); a3 `/tmp/pbc-20261217-27-a3` 66/67 (test pins lacked a small `manager_request_timeout_s`, so BudgetGuard reserved 600 s against a short allowance; a3 kept); a4 `/tmp/pbc-20261217-27-a4` 66/67 (test pins also needed a small search-run reserve; a4 kept). None was a watchdog-code failure; every failed check was a test-harness/pin-configuration defect, corrected in the next attempt. a5 is the accepted receipt.
- **Repo code/tests.** No repository code changed; no focused or full repo suite run. The focused scripted test exercises the changed `a4_job.py`, `start_services.sh`, `stop_services.sh` and new `pair_hours_watchdog.py` through the real scripts and real lease wrapper. Tier 2; no Science review, PLAN row, signature or release.

## Jobs

| Key (journal intent/submitted) | Host / kind | ID and state | Output |
|---|---|---|---|
| `pbc-20261217-27-watchdog-test` | deepthought / tmux | pane `%0`, pid `2742534`; ended, a1 preserved | `/tmp/pbc-20261217-27-a1` |
| `pbc-20261217-27-watchdog-test-a2` | deepthought / tmux | pane `%0`, pid `2743449`; ended, a2 preserved | `/tmp/pbc-20261217-27-a2` |
| `pbc-20261217-27-watchdog-test-a3` | deepthought / tmux | pane `%0`, pid `2746187`; ended, a3 preserved | `/tmp/pbc-20261217-27-a3` |
| `pbc-20261217-27-watchdog-test-a4` | deepthought / tmux | pane `%0`, pid `2749642`; ended, a4 preserved | `/tmp/pbc-20261217-27-a4` |
| `pbc-20261217-27-watchdog-test-a5` | deepthought / tmux | pane `%0`, pid `2752545`; ended, PASS 67/67 | `/tmp/pbc-20261217-27-a5` |
| `pbc-20261217-26-kev-copy` | Mac tmux relay TASL-7 → deepthought / tmux | session `pbc-20261217-26-kev-copy`, pane `%45`, pid `51617`; **ACTIVE** | `/work/dwong/kev-fold-fits-20261217/runs`; log `.rbc-compute-27/copy/copy.log` |

HTCondor: 0 `dwong` jobs on deepthought and deepthought2. No tmux session of ours remains on deepthought or TASL-7. The copy job touches only the target under `/work` and reads TASL-7; source unchanged.

## Evidence and key digests

Evidence is under `reports/20261217-27-a4-pair-hours-watchdog/evidence/`:

| Item | SHA-256 |
|---|---|
| `a4_job.py` | `0d98818cf58d88e0be5a6e260285ebad61a38748a69f13eb54eed8774cef6984` |
| `start_services.sh` | `7458e43e89c5b96207cb42d0037eff0c7970277376d42b923f2e68e362dc9661` |
| `stop_services.sh` | `ee2d5550a93ff9194d2bf7e811130cb572127e329a01b6247504cd5141e16f85` |
| `pair_hours_watchdog.py` | `d2395824f6cadaae2d355103f9a6487d5bb7a6d03ce0011b25e36582830e6c31` |
| `run_test_27_watchdog.py` | `67fc0169302dd6f8313b804588a2d7a54d932e58153bf21ed0def4f18eb942fc` |
| `sitecustomize.py` (test-only shim) | `4ea757e9b172674ef1cf22d8d039347e517bd533610e78a536fb0b81d9c32159` |
| `result_attempt5.json` | `731e6bb7d1abeeef8b34ff53c1b523ac63163a6622a63667729bbd433834a444` |
| `test_attempt5.log` | `624c6c81e6e80a2ee837a25f5a6baea0fd06f9d5396af4b2c7099444cfed9656` |
| `receipts.json` (corrected receipt 3) | `7ac9e35cd8a994f838d285a5413ed24c838c950634f4e3d250b9e0e5f97d2a12` |
| `RECEIPT3_FINDING.md` | `ef40615d5864fa1822ddc52c9f8f314873c25fbc61666b32b5948b30f869048a` |
| `idle_pair-hours-limit.json` | `c9f7764b90f6b5c80d90ed0e3a5b7b3139fedd7b65c1c520552b360af35691f6` |
| `never_healthy_pair-hours-limit.json` | `5e1a3bd7b125a8b4904deea7bc897941fde8f0f94a44532fd8f4a8c0546e5c1d` |
| `hang_pair-hours-limit.json` | `c62dc7f2f2cfbfef227424a3a69b166a2a13dd0a90eed14eb25630bf9085adb9` |
| `wkb_batch_result.json` | `b1342fbb2b3faeeb13e127d41608556a4a7f6b586dbfc8c497f305bca1e32298` |

## Slots, local name, next

- **Branch / slot.** Report delivered on `coord/compute` from fetched tip `12b9a97abe4103e87d4691c453c3c07edb4664f3`; report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` reused detached after `--check-reuse`; no new branch or worktree created. Local branches 20/20 (`local_branches.py` after counts 20/20); worktrees 321/32 (additions frozen).
- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the assigned worker-home worktree with its old WIP preserved and untouched; remaining dependency: Coordinator collection after acceptance/publication and completion of active remote jobs.
- **Next / changed blockers.** Local -24 on main → clone, pins, dry runs, one scripted run including the new planted cases (new `run_blinded_summary.sh` arguments from Local -24), receipts and table old → new; then deploy the new scripts/pins to `/work/dwong/pbc-20261216-19-a4` and report. `compute/20261217-26` item 1 copy continues in background; after completion verify all 27 run digests; selector second run waits for Local -23 on main. D.3c remains P2 and untouched. Publication to `main` belongs to the Coordinator.
