# compute/20261217-48 · P0 · §4A v7 ruling: independent allocation cutoff, receipt gate, refresh (tier 2)

Science on v7: REVISE, design kept, three checks (`reports/20261217-4a-pilot-stage-v7/SCIENCE_RULING.md`). No further full-model rehearsal, and no further 112-campaign run. Point 2 and the runner side of point 3 are in `r1/c3` and are written by the Coordinator now. Yours: point 1, the gate side of point 3, then one refresh. Start with point 1 at once; it needs no new commit.

## Point 1. A cutoff by the kernel's process group of systemd, not by us

Probed on deepthought2 at 12:52 CET: `systemd-run --user --scope -p RuntimeMaxSec=3` works (systemd 252, cgroup2, user manager running), holds a `setsid` child in the same cgroup and ends the scope on time. With the default signal a child that ignores TERM lives on for the stop timeout, so KILL is needed. The cutoff needs no watchdog, no `/proc` and no process id.

1. New `scripts/allocation_scope.py ROOT SCRIPT ARGS…`: seconds left = (allowed pair-hours − `a4_job._used_pair_hours()`) × 3600 − cut, with the same two limits as `start_services.sh`; cut = 0.4 × margin (240 s of the 600). Not above zero, or `systemd-run` missing or failing: STOP, nothing started. Otherwise `exec systemd-run --user --scope --collect --quiet --unit=pbc-a4-<script>-<utc>-<pid> -p RuntimeMaxSec=<s> -p KillSignal=SIGKILL -p TimeoutStopSec=5 …` of the same script with `A4_SCOPE_UNIT` set.
2. `start_services.sh`, `start_first_pair.sh`, `start_continuation.sh`, `resume_after_stop.sh`: first statement, if `A4_SCOPE_UNIT` is empty, exec through it. If it is set, the script checks that `/proc/self/cgroup` ends in exactly that unit, else STOP. So services, watchdog, backstop, lease wrapper, guardian, job, worker and anything detached from them are in a scope with a fixed end. Write unit name, seconds and start time into a record under `lease-records` or `service-records` that the pair-hours scan does not mistake for a start (check this).
3. The order inside the reserve stays: watchdog at 600 s before the end, done after at most 130 s; scope at 240 s before the end; end.
4. **Plants on deepthought2, staging root, short limits:** (a) watchdog **and** backstop killed, a detached worker of our own (`setsid`, ignores TERM, HUP, INT) alive, all reads of its metadata failing for our scripts: it is gone before the end of the allocation; measure the time with something outside our code (its own heartbeat file). (b) the same started from the services script. (c) scope refused when no time is left. (d) normal start, first pair, stop: exit codes, output and records as before, no scope left over. (e) the ssh session that started it is closed meanwhile: the scope goes on.

## Point 3, gate side, `a4_job.py`

The runner will write `out/run_receipts.jsonl`, one row for every fit at the moment the worker returns: `schema, node, config_sha256, seed, metric, worker_run_sha256`; the `run_sha256` in cache and records is the digest of that row. In `_validate_audit_observations`, after the key check: digest of the file in `SHA256SUMS`, then `AR.check_run_receipts(path, cache)` with the cache dictionary you already build (`{(node, config, seed): (metric, run_sha256)}`); `AuditRunError` becomes `AuditSealError`. Plant: a result stored under another seed at the moment of the cache insertion, so that cache and records agree, all digests made new: refused; before: accepted. Same configuration in F and X: passes with one row.

## Then

I name the merged commit here. One refresh of both roots (your scripts of -42, new old/new hashes), prep and wrapper checks, the full scripted rehearsal once with the new plants, and the real-worker case once. Nothing else. Deliver point 1 as soon as it stands, before the commit exists.

Also: where the scripts read `/proc/<pid>/stat`, read bytes, not UTF-8 text; a process name of another user cut inside a character would raise.

Rules as before: no start on the real roots, test seeds only, no outcome value in any output, one rehearsal at a time.

## Addendum 1, 13:07 CET. Runner code is ready to build against

Branch `coord-20261217-49-a4-v7-points`, commit e0e2be93671f74cd34ab5640a463a595244c4253: `AR.check_run_receipts`, `AR.RUN_RECEIPTS`. Build and test the gate side on it in staging. The refresh of the real roots waits for the merged commit, which I name after the full suite. Report with numbers: `reports/20261217-49-a4-v7-points/README.md`.

## Addendum 2, 13:08 CET. Point 1 (07d641f70) accepted

Read: scripts against the deployed ones (digests equal, differences only the scope block and bytes), 39 of 39 and 9 of 9 checks, all evidence digests right. Go on with the gate side of point 3. With it, two small things, no new plants on the scope needed beyond the one rehearsal:

1. `allocation_scope.py` and `start_services.sh` take the margin from `A4_WATCHDOG_MARGIN_SECONDS`. On a production root (`pins-full.json` without the test marker you use in staging) a set variable is a STOP, so that a leftover from a test cannot move the cutoff.
2. Linger is off on deepthought2, so the user manager and every scope live only while a session of ours lives. State in the report whether a tmux session of ours was alive during the closed-ssh plant, and show with a short run that a scope survives the end of the starting ssh session when only a tmux session remains. Do not change the linger setting. The launch card will require that tmux session for the whole allocation.

## Addendum 3, 13:20 CET. Gate side and addendum 2 (9b749a71c) accepted; candidate commit

The commit to pin is **fd94713181fc3f564bd269bd7fd29ee731fe45cd** (branch `coord-20261217-49-a4-v7-points`; same tree as e0e2be936, which your gate tests used). It is not on main yet: the full suite is running. So that nobody waits:

1. **Now:** build the staging copy from root A with this commit, your final files and new pins, then the full scripted rehearsal once (with the cutoff, the seed substitution and the margin guard as cases) and the real-worker case once, one after the other.
2. **Only after I write "merged" here:** the refresh of the real roots A and B with exactly the same files, prep and wrapper checks on both, digest lists. The real pins carry no test marker.
3. If the suite fails, I say so here and the commit changes.

Evidence folder: the report names `.../evidence/`, the files lie one level higher; no need to change it.

## Addendum 4, 13:40 CET. Merged

Full suite: 94 failed and 29 errors, the same 123 ids as the base, none new. **fd94713181fc3f564bd269bd7fd29ee731fe45cd is on main.** Pin this commit, not the later head of main, which adds only the confirmation exports. Once the staging rehearsal and the real-worker case pass, refresh the real roots A and B (item 2 of addendum 3) and deliver: pins and first-pair pins, ordered manifest digests, digests of all deployed files, prep and wrapper checks on both roots, the results with numbers. No start on the real roots.

## Addendum 5, 13:56 CET. The failed rehearsals a1 to a3, read by me

- a1 (151 of 152): the plant script looked for the text line of the former `proc_stat`. Test script only.
- a2 and a3, `fault_once`: scan limit 1.0 s or kill wait 1.6 s in the test against 5 s and 10 s in production, on a host with load 16 to 24 (a start of Python takes a second or more; the scan itself takes 0.02 s over 1,903 processes). Your wider windows in a4 are right, as long as they stay at or below the production values.
- a3, `planted_descendant_limit_enforced`: the test left 3.6 s between the watchdog's deadline and the new cutoff. The watchdog had not finished; the cutoff ended the job. That is correct behaviour with a wrong expectation. In production 360 s lie between them, against at most 130 s needed. If it returns, give this case a margin of 20 s (12 s between); change nothing in the scripts.

Report all attempts with these causes. After a cutoff the start records of the services stay open until the stop script has run; keep it so, the raw records are not rewritten. The cost table charges up to the cutoff in the scope record.

If a4 passes: real-worker case, then the refresh of both roots, as in addendum 4. One window change in a test needs no new full rehearsal if only that case is repeated and passes.

## Addendum 6, 14:31 CET. bda7e35cc accepted; one more commit, then the last refresh

Accepted: rehearsal a4 with a5, real-worker case 19 of 19, both roots, the finding on systemd 239 (root B only holds copies and starts nothing; right as it is). Local's attack then found a real gap in my runner code: a child of a fit that calls `setsid` was neither counted nor ended. Corrected; on Linux the new tests pass. The pin moves once more.

**Candidate commit: e65f9afeee06545f5d1305f472d3d49b93b70b4c** (branch `coord-20261217-51-a4-fit-tree`; main plus this change in `a4_audit_runner.py` and its test; the confirmation exports came to main before and the pilot does not import them). Your files stay as they are.

1. **Now, in staging at this commit:** the full scripted rehearsal once, with the windows of a5 and a margin of 20 s for the planted descendant, so that one run holds all checks; then the real-worker case once. One after the other.
2. **After I write "merged" here:** refresh A and B to this commit, only the code pin and the storage stamps change; prep and wrapper checks, digests.
3. Remove the allocation-scope records that the prep checks left in `lease-records` of both roots (3 on A, 6 on B): move them to a folder beside the root and name it in the report. The production roots start with no record of a test. If the prep checks write new ones, do the same after them.

## Addendum 7, 14:44 CET. One closing round for §4A: root cause, readiness, last refresh

By author decision of today the work on §4A converges: one owner per change, only affected checks, one final suite, readiness in parallel. Canonical wording follows separately. Real safety, budgets, data limits, STOPs and Science ACCEPT + PLAN before any production start stay as they are.

**Keep the running rehearsal `add6-v9full-a1`.** It counts; do not restart it for what follows. My regression on Linux for e65f9afee: 11, 14 and 150 passed, 1 skipped; the full suite is running. Do not run either again.

**A. Audit CPU, root cause (owner: you; nobody else edits these scripts).** Pair-hours and audit CPU came back several times because both were bounded by polling `/proc`. Pair-hours now end by the scope. Do the same for the audit:
1. `run_audit.sh` runs in a scope with `RuntimeMaxSec` = 4.3 h − CPU seconds already used by an earlier audit (the figure the job already takes from `--prior-audit-dir`), KILL, the same self-check. Every fit and its children are on one CPU, so their CPU time cannot exceed the wall time of the scope. The bound then holds whatever the monitor sees. Extend `allocation_scope.py` by this mode; no second tool. Not above zero: STOP before any fit.
2. One plant: the runner of the audit stopped with SIGSTOP, its guard killed, a fit with a busy child that called `setsid`, short allowance: all gone at the cutoff, CPU by the child's own clock within the allowance. One case for the repeat: the second audit gets the allowance minus the used seconds.
3. Affected and to be repeated: the real-worker case (it runs audit, seal, summary, copy) with the final scripts. Not affected: everything before the audit.

**B. Readiness with the real models (start as soon as the rehearsal is off the disk; parallel to A).** Until now both models were stand-ins in every rehearsal. In a staging root, engineering only: start both real services through the final `start_services.sh` (released A5 service, Gemma; read-only links to the model files of root A), health, pinned digest of the service, then **one pair F and X on one start of the 13 million test roster** through `start_first_pair.sh` with the real manager, controller, worker and harness; technical check as in the launch card; stop script; one scope record per start; no process left. At most 0.5 pair-hours, reported apart, not part of the stage totals. Check free memory on both cards first and leave other users alone. Forecasts, metrics and final values stay sealed and unread, also for test seeds. No frozen seed, no protected file, nothing on the production roots. Reuse the placement evidence of -17; do not repeat it.
   Measure: time of the service start, seconds per campaign, calls, fallback count, memory.

**C.** Last refresh of A and B once I write "merged" (addendum 6, items 2 and 3), with the final scripts of A. Report A and B each as soon as done.

## Addendum 8, 14:45 CET. Part B of addendum 7 is WITHDRAWN: do not start the real models

My error: I ordered a start of Gemma and the A5 service on the authority of today's working rules. Those rules say the opposite: no model is started on their authority. Science also asked for no further full-model rehearsal. So:

- **Not started yet:** do not start. **Already started:** stop it now with `stop_services.sh` of that staging root, touch nothing else, keep all records, open no forecast, metric or campaign file. Report at once: start and stop time, pair-hours, what ran.
- Readiness is shown with what exists: the real-worker case (real manager, controller, client, worker, fits, audit; stand-ins for the two models) and the placement check of -17. The start of the real models stays the named gap and is met by step 2 of the launch card, after ACCEPT and PLAN.
- Parts A and C of addendum 7 stay as they are. A is first.

## Addendum 9, 14:47 CET. Rehearsal add6-v9full-a1: 165 of 169, one joint correction, no further full run

The rules are on main now (5fc5b56d5, `canon/SCIENTIFIC_AUTHORITY.md`, "Protect experiment time"). Read by me on the host; both failures are the same kind as in a2 to a5, time windows of the test on a loaded host, so they are settled together:

- `planted_descendant_limit_enforced`: the watchdog did its work. Its own record in `/dev/shm/pbc-a4-wd-yfxvrpx_/pair-hours-limit.json` says `limit_enforced`, 1.5 s after the deadline, wrapper and three descendants killed, nothing left. Only the copy of the record to the root hit the test's limit of 0.4 s (production 10 s), and the test looks only at the root.
- `fault_persist_*`: allocation margin 3 s in the test, so the new cutoff comes 1.2 s before the end, while the backstop may wait 10 s before it names a survivor. The cutoff can end the backstop first. The expectation "survivors are named" is out of date: what has to hold is that nothing is alive after the cutoff.

**Exit tests, one time, only these two cases:** (1) copy limits at the production value of 10 s and a margin that leaves at least 30 s between watchdog and cutoff; the test reads the local record if the copy is missing and says which one it read. (2) `fault_persist`: pass if either survivors are named, or the cutoff ended all; in both cases the worker is dead at the cutoff by its own heartbeat. Any other result: stop and tell me, no third change of windows. The 165 other checks count as they are; the scripts they used change only in `run_audit.sh` and the new mode of `allocation_scope.py`, which the real-worker case covers.

Order now: A of addendum 7 with its plant, these two cases, the real-worker case with the final scripts, report. The refresh follows the merge.

## Addendum 10, 14:59 CET. d342e3563 accepted. Refresh both roots now

Read: scripts, differences, 48 of 48 digests; audit cutoff 8 of 8 (child 7.75 of 8.0 CPU-s, all four processes gone 0.07 s after the cutoff; repeat 5.0 of 8.0; nothing left: refused), exit cases 3 of 3 and 6 of 6, real worker 19 of 19.

**Do not wait for "merged".** The suite needs about 20 minutes more; the roots are unused and a refresh can be repeated. Refresh A and B now to e65f9afeee06545f5d1305f472d3d49b93b70b4c with your prepared scripts, A first. If the suite fails, I say so and the refresh is void; nothing starts from it before Science ACCEPT, PLAN and the launch card in any case.

Deliver: both pin digests, ordered manifest digests, digest list of all deployed files with their number, prep and wrapper checks on both roots, proof that neither root holds output or a record (scope records of the prep checks moved away), the pin difference against the former pins. As soon as it stands; then keep the session free for card -45.

## Addendum 11, 15:08 CET. Merged; c5e0241d9 accepted; card -48 closed

e65f9afee is on main (merge 1bafc9ed4); full suite 123 failing ids, all in the base, none new. The refresh stands. Checked here: 42 of 42 digests; job, scripts, wrapper and pins fetched from root A equal your list; checkout clean at the pin; no output. **Touch neither root any more.** Next is card -45, only after Science ACCEPT and the PLAN row; keep the session free.
