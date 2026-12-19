# compute/20261219-75 addendum 25 part 2 — §4F launch binding draft: guards wired into runner and job wrapper (tier 2, no launch)

- **Task ID / base.** `compute/20261219-75` addendum 25 part 2 (P0 §4F preparation, tier 2 CPU
  only; no lease, campaign, GPU, model call, data read or submission). Card on fetched
  `origin/coord/coordinator` `42f6a0d71` (addendum 25); changed inputs arriving after the code
  push: `bdc646d30` (`-75` addendum 26, Science §4F stage REVISE, and `-76` addendum 13);
  `origin/main` `a4c3262c6bf3ba7b16a1f53f3361b40d58547d8a`; base `origin/coord/compute`
  `0ebe3e8b358ef6904e6f0b847d2148418aabe484` (my part-1 rebind report). **Pause/holder checked
  first:** local `PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `COORDINATOR` names the same holder; tmux pane `%40` live; queue RUNNING. **-63 first and
  untouched:** watcher line `2026-12-19T06:16:27Z` iteration 83: `complete_attempts=232`,
  `attempt_dirs=233`, `pair_checks_pass=77`, `pair_checks_nonpass=0`, `retried_arms=0`,
  `stopped_terminals=0`, `pair_hours_used=13.976586500803629` of `243.313125`,
  `last_verified_campaign=openml_breast_w__s11100077`, `services_alive=2`, `return_code=null`;
  Mac relay `06:14:40Z SHARED_VERIFIED files=101 list_sha256=7905f00b… attempt=1`; live
  sessions unchanged. No §4A/§4F/D.3c file, pair, root, service, charge, lease or protected
  read touched.

## Result (five lines)

- **Draft delivered on new remote task branch `compute-20261219-75-b4f-launch-binding` @
  `04414f9f0b75d3101dfb0f8ca30655340cc48c24`** (parent `a4c3262c6`; pushed without force,
  advertised SHA verified). Files (sha256):
  `r1/c3/b4f_guards.py` `d61d00ce1deb676bf38e028c349631fdbb697c98e0f289c14f693442334a48a3`;
  `r1/c3/b4f_runner.py` `ac4b0f161d23d99f0402e0f2a8262b175790bc6a06c808955b289e39e8598e61`;
  `tools/b4f_job_wrapper.py` `18d28152de0f91d53e0558f684ccd965dc2631ac4f568beb58dee64e7050b962`;
  `tools/b4f_submit_deadman.py` `1e5b923f324a125efdc8f0986bd906a6e933ff2fda0707e63a34b111932b97e2`;
  `r1/tests/test_b4f_launch_binding.py` `a67e361c29e38a3caa7e7f383b7ba6ac357f1f91db432354441ee7f9afbbe644`.
- **§4F guard equivalents wired into the actual runner and wrapper.** `b4f_guards.py` carries
  §4F-constant `B4FBudgetGuard`, `DeadmanLeaseRelease` and `B4FStorageGuard` adapted from the
  -76 revision-5 pattern (provenance: `d3c_budget.py` @ `fb31ff281` sha `e7430c00…`), with
  stage-record constants 260 GPU-h cap, U_max 1.0, R 1.0, H 60/3600, admission reserve
  2.0166667, one-card 5 s/55 s dead-man bound, held-card wall-floor undercount STOP, uncapped
  actual ledger, clamped charge, and §4F storage byte+entry projections. `b4f_runner.py`
  constructs both guards, checks storage base + pre-attempt before budget admit, admits and
  starts the dead-man, runs heartbeat/watchdog ticks, and settles (stopping the dead-man).
  `tools/b4f_job_wrapper.py` binds release callbacks from launch config (fail closed; exact
  `{job_id}` substitution for `condor_rm`), runs `B4FUnitRunner.admit`, drives the heartbeat
  thread calling `runner.heartbeat` and writing an atomic heartbeat file plus a heartbeat line
  to the HTCondor output log, runs `runner.execute`, and stops the heartbeat/records receipts.
  `tools/b4f_submit_deadman.py` is the independent submit-host monitor that watches the
  heartbeat and issues the bound `condor_rm` command on the exact `ClusterId.ProcId` after the
  5 s stale threshold within the 55 s release bound.
- **Call sites (file:line at `04414f9f0`; full list in artifact `call-sites.txt`).**
  `r1/c3/b4f_runner.py`: guard construction `:83-84`; `base_admission_check` `:164`;
  `pre_attempt_check` `:165`; `budget.admit` (dead-man start) `:179`; `budget.watchdog`
  `:210`; `budget.settle` (dead-man stop) `:307`; admission root created after both checks.
  `r1/c3/b4f_guards.py`: `base_admission_check` `:266`; `pre_attempt_check` `:288`;
  `admit` `:398` with `deadman.start()` `:435`; undercount wall floor `:538-544`; `watchdog`
  `:559` with `deadman.heartbeat` `:566`; `settle` `:630` with `deadman.stop()` `:679`.
  `tools/b4f_job_wrapper.py`: release binding `:64,136,139`; runner construction `:208`;
  `runner.admit` `:222`; heartbeat start `:228`; heartbeat loop calling `runner.heartbeat`
  `:179-189`; `runner.execute` `:230`; stop heartbeat `:232`.
  `tools/b4f_submit_deadman.py`: `evaluate_once` `:99`; 5 s stale check `:114`; bound
  `condor_rm` release `:119`; release bound `:71`.
- **Affected tests PASS (CPU-only, synthetic):** `pytest -v r1/tests/test_b4f_launch_binding.py`
  → **8 passed in 0.15 s** (Python 3.12.8, pytest 9.2.0, fresh TMPDIR, `-p no:cacheprovider`;
  log sha256 `79197ea1…`). The four required paths are covered: admission refused
  (`test_admission_refused_before_attempt_root`), stall leading to dead-man release
  (`test_stall_leads_to_deadman_release`), undercount leading to STOP with withheld outcome
  (`test_undercount_leads_to_stop_and_withheld_outcome`), storage refusal through the wrapper
  (`test_wrapper_storage_refusal_before_any_arm`); additionally primary→fallback dead-man
  release, wrapper heartbeat/arm-order/complete settlement, submit-host dead-man release on
  stale heartbeat, and stage-record constant checks. Code compiles (`py_compile`); wrapper and
  monitor CLIs load. Tier 2 draft: only affected tests; no matched full suite (new files only,
  Local review next). No STOP.
- **No formal operation, no review claimed.** No launch, lease, GPU, campaign, refit, audit,
  model call, submission or protected read; all STOPs, pins, attempts, limits and remote jobs
  preserved. `-75` engineering remainder 1.16 GPU-h unspent; HTCondor queue empty; `-63`
  untouched. **Next:** card `-75` addendum 26 (Science §4F stage REVISE items 1, 3 consumers
  and 5; Coordinator note rev 1 items 4 and 6) is the next ready Compute card; Local reviews
  this launch-binding branch next (`-74` addendum 5 includes consumer isolation identity).
  D.3c add. 13 follows after `-75` add. 26; `-77` waits Local `-78` add. 11 matched suite and
  Science ACCEPT + PLAN; `-69` add. 7 delivered; `-68` parked; `-63` continues first.

## Changed inputs, decisions, delivery and next

- **Changed inputs:** addendum 25 `42f6a0d71`; main `a4c3262c6`; Science §4F stage REVISE
  ruling and Coordinator note rev 1, cards `-75` add. 26 and `-76` add. 13 at `bdc646d30`
  arrived after the code push and are recorded as the next work, not applied here.
- **Decided alone:** implemented §4F equivalents in `r1/c3/b4f_guards.py` rather than importing
  the D3c modules (main does not carry them; §4F needs single-card H, cap 260/U_max 1.0 and
  entries-aware storage); added the submit-host dead-man monitor and wrapper heartbeat
  file/stdout line; bound heartbeat interval to be below the 5 s detection latency and release
  commands to fail closed when unconfigured. The actual arm/audit executors remain launch-bound
  callables because Local -74 carries no closed-loop campaign executor; no launch authority
  was inferred.
- **Review verdict:** none requested here; Local reviews the branch next (`-74` add. 5) and
  will check consumer isolation in addendum 26.
- **Delivery / slots:** report and artifacts pushed from detached HEAD of reused slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  (`--check-reuse` passed; switched detached from the code commit back to the fetched
  `origin/coord/compute` tip `0ebe3e8b3`) to `HEAD:refs/heads/coord/compute` without force;
  advertised SHA verified. **Zero new worktrees and zero local branches created;** worktrees
  **321/32** (full, inherited excess), local branches **24/20** (over-limit inherited); no
  prune/delete/detach of another worker. Inherited worker-home local name
  `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged
  (pre-existing staged/WIP preserved; remaining dependencies: live `-63` and that state;
  Coordinator collection after acceptance). Remote task branch
  `compute-20261219-75-b4f-launch-binding` @ `04414f9f0` remains for Local/Coordinator review.
  **Job IDs:** no new scheduler/tmux submission; `-63` existing sessions/IDs unchanged and
  running (anchor-2 PID `2633041`, continuation PID `2646823`, watch-2 PID `2664232`, Mac relay
  PID `77734`); HTCondor `condor_q` for `dwong` empty.
- **`-63` handoff:** `reports/20261218-63-a4-confirmation-handoff.md` updated in this commit
  with the `06:16:27Z` watcher line, `06:14:40Z` relay line and current pair-hours.
