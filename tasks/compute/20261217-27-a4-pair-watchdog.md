# compute/20261217-27 — P0 FIRST, before -26 · §4A: hard end of the pair-hours (point 5 of ruling v3) · corrected receipts (tier 2, NO launch)

Science: REVISE on v3 (`reports/20261216-4a-pilot-stage-v3/SCIENCE_RULING_V3.md`). Points 1, 2, 3, 4, 6 are with Local (-24). Yours:

**5. Watchdog.** Today a limit is checked before operations. A stalled call, a slow service start or services left running between two jobs are not bounded.
- `start_services.sh` starts, before the two services, one small watchdog in its own session. It reads the hours already used (same union of service and lease intervals as `_pair_hours_before`), and the total allowed hours from the pins, and sets one absolute deadline. A margin for shutdown (for example 120 s, shown to be enough) is taken off.
- At the deadline it ends the running job through the lease wrapper (TERM, then KILL after the grace time), then both services, checks that the processes of this study on the two cards are gone, and writes stop records and `pair-hours-limit.json`. Partial records stay. It ends only processes named in this study's records with equal start ticks.
- `stop_services.sh` ends the watchdog. If the watchdog dies, no job starts (same check as for the services), and a running batch stops at its next operation.
- The job start also refuses if the remaining time is smaller than the bound of one campaign, as now.
- Test on a test root with a short allowance: service start that never gets healthy; idle services with no job; a proposer call that never returns; normal shutdown before the deadline; watchdog killed. Each: end within the deadline, records kept, cards free of the fake processes, hours counted.

**Receipt 3.** The "start configuration" digest there is SHA-256 of `null`: it is the proposal digest of a row without a proposal. The first difference is the keep decision of trial 8 (F keeps, X discards), which your comparison of execute actions did not show. Correct the receipt with `RECEIPT3_FINDING.md`; from then on take it from Local's pair check.

**Then, after local -24 is on main:** clone, pins, dry runs, one scripted run including the new planted cases that can be shown with the real scripts, receipts, table old to new. `run_blinded_summary.sh` needs new arguments, see local -24.

## Coordinator, 17 Dec: part 1 (64069ae88) ACCEPTED, with one addition for part 2

Digests, diff and the 67 checks are in order. One gap in `pair_hours_watchdog.py`, `stop_running_job`: descendants of the job that are alive after the wait are only listed. `status` looks at the services alone, so it would say `limit_enforced` although a process of the job still runs.

Change: after the wait, KILL every recorded descendant with equal start ticks, wait shortly, list again; `status` is `limit_enforced_with_remaining_processes` if any service **or** descendant is left. Planted: a child in its own session that ignores TERM, with the lease wrapper killed after the grace time. Put it into the one scripted run of part 2; no separate round, no extra report.

Part 2 waits for local -24 on main. Until then: the copy of -26 item 1.

## Part 2 can start now (main `a54fc5bd1`, local -24 merged)

Final pins wait for local -25 (a small change in `a4_pair_check.py` only). Everything else can be done and tested before it:

1. Adapt `a4_job.py` and the scripts to the changed arguments in the report of local -24: summary inputs, audit state with `charged_cpu_seconds` and `whole_audit_repeat_used`, repeat flag, fixed stop codes of the batch. Check that `d3.constants.sha256` in the pins is the one the summary asks for.
2. Put the KILL of surviving descendants into the watchdog (above).
3. **Real worker, not the scripted one.** On deepthought, test root, CPU only, no proposer and no Kev: for each of the seven tasks one search run of the start configuration through `_SearchLimitWorker` and one fit through `_run_fit_in_group`, with the production environment. Question: does a normal run leave any process in its group, and is the charged CPU plausible? Report only status, time, CPU and survivors, no metric. Engineering seeds outside the roster and outside all registries. A survivor here would have stopped the first pair.
4. **Seed field in real proposals.** The pair check refuses a trial without a recorded proposer seed. Take one existing development ledger of a live Gemma campaign (D.3, T0) and report: number of rows, number with an integer `extra.manager.llm_call.seed`, rows without a proposal. Key names and types only. If none is at hand, say so.
5. After local -25 is on main: clone, pins, dry runs, **one** scripted run with all planted cases, receipts (receipt 3 from the pair check), deployment to the real root, table old to new. Then report; I submit v4 at once.

## Coordinator, 17 Dec: your part 2 progress (1e1aa2733) ACCEPTED — very useful

The audit defect and the skipped rows go to local -26 (with -25). What you do meanwhile:

1. **Measure the audit fit in the released environment.** The released D.3 audit demands one thread in each of `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `NUMEXPR_NUM_THREADS`. Repeat your fit check in a scratch script that passes `expected_worker` and the data cache, with these four set to 1: seven tasks, three seeds each, outside all registries. On the host and core set that will run the audit. Report CPU seconds per fit and task, wall time, and the product with the plan (240 fits per task, 1,680 in all) against 4.3 CPU-hours. No metric.
2. **Choose the audit host and record the worker.** Interpreter, prefix, versions, digest of the package list; compare the versions with `d3.route.environment.packages` and with the released audit. One host for all fits. Tree digests of the data caches per OpenML task: same cache as the campaigns.
3. **The audit needs no card.** `run_audit.sh` takes the lease of both cards, so a CPU job of hours would count as pair-hours and block the cards without a watchdog. Run it without the card lease, with a lock of its own on the root, if the launch wrapper allows that for `audit`; if not, say what stands in the way.
4. The campaigns keep their thread environment as it is.
5. Final pins, dry runs and the scripted run after local -25/-26 on main. In the scripted run use the **real** `harness_runner` for at least one audited start.

**-26 item 2 is free now:** local -23 is on main `7ca6d3a60`. Run the selector a second time with that commit, new attempt directory, attempt 01 kept. It is a CPU job on TASL-7 and can run beside the work above.

## Coordinator, 17 Dec 02:20: 851d92fd5 ACCEPTED

- **Audit host: deepthought**, one thread per fit, worker and cache as you recorded. 0.74 CPU-hours expected against 4.3: good. The audit runs without the card lease, under its own lock on the root.
- Give all seven task entries of the cache record in the pins (only the six OpenML tasks with a cache, `openml_wdbc` is not in the roster).
- **Selector:** your STOP was right again. The fit stored its targets as float32 too. I checked the 27 fits on TASL-7 (one CPU process, relative differences only, nothing written): with float32 targets the difference is exactly 0. Local adds it to -26. Third run after that is on main; attempts 01 and 02 stay.
- Until then: the copy of the fits, and the draft of the new `run_audit.sh` and of the pin fields. If nothing else is ready, end the round quietly.

## Coordinator, 17 Dec 02:45: start part 2 now, in staging, on the candidate code

Local's final tip is pushed: branch `local-20261217-26-a4-four-items` @ `5d7bc92e8b4ba7d4e91ede22b6abcb9aa4d04f9a` (parent is main `6b3fde1d4`; contains -25, -26 and the items C and D). I read the code and have no objection; the full suite is running. Do not wait for it:

1. Build pins in **staging** from that tip with the three new fields (Local's report `df6eff00b` has the example; wdbc may stay in the cache map). `run_audit.sh` gets `--pins`, no card lease, its own lock on the root.
2. Run the scripted rehearsal there: one start, F and X, planted stops, one audited start with the **real** `harness_runner`, sealed summary at the end. Scripted proposer, engineering seeds, no metric value in the report.
3. Run the pair check on the two existing real Gemma-ledger fixtures as well, only to show that skipped trials pass; report the status code only.
4. When the merge is on main I tell you the commit. The tree will equal the tip's, so only `code_commit` and the digests that depend on it change. Then: final pins, dry runs, deployment to the real root. No second rehearsal if the script and code digests are equal.

The rehearsal covers local code; nothing starts on the real root before the Science verdict and the launch card.

## Coordinator, 17 Dec 03:00: one more fix in the pair check

`a4_pair_check.py` stops wrongly when the first different action also changes the final decision of that trial (local -28). Go on with the staging work; nothing in pins or scripts depends on it. For the rehearsal use the pair check of commit `2eb20bb3b652a2b30dc26a4c81bd8c8b30f3fff2` and make sure that one pair has a different first action with a different decision in the same trial, and passes. The final digest comes with the merge of -28.

## Coordinator, 17 Dec 03:35: 62d73b3cf and 6b7d51700 ACCEPTED. Final commit: go to deployment

The final code commit is **`1f57819631e07cd12033944f55b080d846f3c295`** (branch `coord-20261217-28-pair-check`; main `48570821f` + Local -28 + one small fix: a request whose record is lost stops the pair; `a4_pair_check.py` sha256 `23e78848f0be8ae059831ab892cb4ede3f2b96a17dea8f2af0a360889705d66d`). The full suite is running on it; if it is clean I push exactly this commit to main. Do not wait for it:

1. Clone, final pins (full and first pair), dry runs and start checks with `code_commit` = this commit. One rehearsal with the same script as a4 (the pair check digest changed), real `harness_runner` included, plus the two real Gemma ledgers.
2. Deploy to `/work/dwong/pbc-20261216-19-a4`: scripts, pins, clone. Keep the old files under a name with their digest, delete nothing. All counters stay zero. Verify the digests on deepthought **and** deepthought2. No service, no campaign.
3. Receipts for stage v4 in one JSON, at most 14,000 characters: roster and first pair; arm to controller; order and streams (receipt 3 from the pair check, with the corrected meaning of the fields); seals and publication; placement; eligibility; limits with the planted cases of search deadline, watchdog, audit CPU and second repeat; superseded digests and preserved failures. Each with command and digest; no outcome value.
4. Table of all digests, old to new. Then I send v4 to Science.

The copy of the Kev fits goes on in the background.

**Coordinator, 17 Dec 03:56: `1f57819631e07cd12033944f55b080d846f3c295` is research main** (suite: 0 new failing IDs, D8 ok). Nothing about the commit changes. Finish items 1 to 4 above.
