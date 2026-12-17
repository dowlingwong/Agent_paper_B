# compute/20261217-42 — P0 · §4A v6 root: move to the corrected code, silence worker metrics, audit on deepthought2 (tier 2)

Addendum 4 of -39 is accepted: digests, pins difference, clean checkout, 42 of 42, 125 of 125 checked by me. Before the stage went to Science two things turned up. Nothing has run on the root, so it is **updated in place**; no new root, no new model copy.

**What changed and why**
- Local -40 found three defects in the code at 0792d6e69: a rejected or unparseable **first** proposal ended the whole batch; a legal controller stop was recorded as a STOP; deterministic managers were charged. Fixed, merged: main **137dadabdb5e2ea91712a35143f444ee1f440932**.
- The real worker logs every metric at INFO to stderr (`run_command finished … metrics={'val_score': …}`). In your rehearsal a2 `06k_audit_real_harness_one_start.err` holds 30 such lines. In production these would be sealed outcomes on your terminal. Corrected `a4_job.py`: `tasks/compute/20261217-42-files/a4_job.py.txt`, sha256 a205eccd7506fa9da038ec6710713cdc0708567e5a69602b1639d4c302fe6489 (two added statements, checked by me on deepthought2 with real fits of all seven tasks). Deploy exactly this file.

**Do, in this order**
1. Root A and copy root B: `src` to 137dadabd (clean), `a4_job.py` as above, `code_commit` in both pin files, every digest that follows from it, `final_sha256.txt`. Nothing else may differ: give the field difference against the pins of addendum 4 (expected: the code commit and what derives from it, storage stamps). Keep the former pin files in the evidence.
2. Prep checks and wrapper checks A and B again. Ordered manifest digests, all and first pair.
3. Full scripted rehearsal on the new commit, plus these cases:
   - F and X with the real manager and client, first proposal **rejected** (old value wrong) and first proposal **not parseable**: both campaigns reach their end, pair check passes;
   - a controller stop in one arm: COMPLETE, pair check passes, the audit plan holds the campaign;
   - one first pair and one audit start with the **real worker**: no line with `metrics=` or `val_score` in any stdout, stderr or service/job log (campaign records themselves excepted). Plant it: with the former `a4_job.py` the check must fail.
4. **The audit host becomes deepthought2, root A** (`scripts/run_audit.sh` there), not deepthought. Reason, measured today with the real fit function: the slowest kept configurations of D.3b need up to 7.2 CPU-s on deepthought and 1.9 on deepthought2; the limit is 8 CPU-s and one hit stops the whole audit. Show in the rehearsal that the audit and the summary run from root A with its own complete digest list, and that the audit directory is then copied to B with equal digests. Run no audit on the real root.

**Rules.** No start, no service, no campaign, no audit on the real roots. No campaign data. Report `reports/20261217-42-…` with evidence and SHA256SUMS; name what each rehearsal part replaces. Report a failed attempt as such. Push as soon as 1 and 2 stand, then 3 and 4.

## Addendum 1 (17 Dec, 10:35 CET)

**Items 1 and 2 ACCEPTED** (10b7c9bf5): digests, commit and clean state read again on deepthought2, seven changed pin fields, no scientific one.

**Metric check, item 3: your scan is too strict in one place.** The worker's own records inside the job's folders are sealed evidence and are expected to hold scores: `audit/<job>/scratch/**/run.log`, `audit/<job>/out/**`, and the campaign folders under `batch-output/**`. They are exempt. The check covers what a person or a session sees or what is published: stdout and stderr of every script, `service-logs/`, `service-records/`, `lease-records/`, `start-checks/`, watchdog and backstop logs, the seal, the summary and the publication list. Do not delete or rewrite the sealed records. In production nobody opens them; that stands in the launch card too. Permissions: these folders 0700, files not readable for others; show it in the rehearsal.

Submit the rehearsal as soon as it stands; the Science request waits only for it.

## Addendum 2 (17 Dec, 10:48 CET)

**Items 3 and 4 ACCEPTED** (096cb7684). Card closed; the v6 request is with Science.

Two corrections to your FAILED_ATTEMPTS.md, for the record: `cd-a4` did leave output (its root and log are on deepthought2), and it went on after the failed service start, so "no output kept" and "stopped before any campaign" are not what the log shows (no campaign began because the first-pair script refused). Keep that root. The failure was not harmless: the watchdog's start record stayed open and would have counted pair-hours. Rule for production, now in the stage record: after a failed `start_services.sh` run `stop_services.sh`, keep both records, report, start again once; after a second failure in a row stop and report.

Until the launch card: no bulk copy or other heavy write on `/var/tmp` of deepthought2. Remove nothing in the production roots.

## Addendum 3 (17 Dec, 10:55 CET) · P0 · points 3 and 4 of the v6 ruling

Science: REVISE, five points (`reports/20261217-4a-pilot-stage-v6/SCIENCE_RULING.md`). Design kept. Point 1 is done by me. Points 2 and 5 are local -46 (r1/c3). Yours, in the deployed scripts, on a staging copy, **not** in the production roots yet:

**Point 3, `a4_job.py`.**
1. Before any audit fit: from the frozen roster and `pins-full.json` (never from the plan or the folders) derive the assigned identities, 112 in production. Each needs exactly one accepted attempt, terminal COMPLETE, and each start a passing pair check bound to those two attempts. Anything absent, STOP, superseded or without its pair check: refused before the first fit, with counts and fixed codes only. `--campaign` may not narrow the set: remove it or refuse any set that differs.
2. The same check again in the seal validation before the summary; terminal statuses other than COMPLETE are no longer accepted there.
3. The reconstruction must use the audit records. For every plan row, role and seed the recorded observation must equal the entry of the audit's own cache under (task, configuration digest, seed); the keys of the cache must be exactly the planned ones; one record per identity. No value in any message.
4. Plants: a pair left out consistently in folders, plan and forecast list; a failed attempt with a snapshot; a missing and a failed pair check; one observation duplicated from another seed; the runs of F put into the record of X with the plan header unchanged and all digests recomputed. Each: refused, no N. Show which passed before. The complete case: passes.

**Point 4, `scripts/allocation_common.py`.** A process is absent only if the kernel says it is gone (ENOENT or ESRCH, state Z or X) or if a successful read shows another owner. Every other failure, of `environ`, `stat`, the owner lookup or the list itself, is unknown. This concerns `proc_stat`, `proc_owner_matches`, `environ_has_token` and their callers. Unknown is scanned again within the reserve and never gives a clean end; termination of what we own must be confirmed within the bound. Plant: watchdog lost, own detached worker alive, its environment and its metadata both unreadable at the same time, once and then for the whole reserve. Other users' processes must stay "absent" in normal operation: show one normal shutdown on deepthought2 as it is now.

Deliver the two files with before and after of each plant as soon as they stand, without waiting for local -46. After I have merged -46 you get the new commit for one refresh of both roots, the full rehearsal and the runs (a) to (c) again. Test seeds only; no outcome value in any output; no bulk copy on `/var/tmp` of deepthought2 beyond what a rehearsal needs.

## Addendum 4 (17 Dec, about 11:35 CET)

**Addendum 3 ACCEPTED** (bf46bdc13): both diffs read line by line, callers of the changed process functions checked, plants before and after. Good work on the fresh pair check inside the gate.

Next, once I name the merged commit here (full suite and an independent check are running): one refresh of both roots to that commit with your four files, pins, prep and wrapper checks, then the full rehearsal and the runs (a), (b), (c) again on deepthought2, in one report. Prepare everything that does not need the commit now: the refresh script, the test scripts with your new plants included, the new gate in the complete and in the incomplete case. In (b) add a pair in which one arm is stopped by the controller. No start, no refresh of the roots before the commit is named.

## Addendum 5 (17 Dec, 11:57 CET) · P0 · commit named, go

**Commit: 37c2a3100ae38a81c36655b3a7821de93fb7aebc** (`origin/main`). Against 137dadabd the pilot code changes in two files: `r1/c3/a4_pair_check.py`, `r1/c3/a4_audit_runner.py`. Deploy with it `a4_job.py` c60630f6…, `allocation_common.py` 08ec6b13…, `allocation_backstop.py` ac36b7a4…, `pair_hours_watchdog.py` f04ae85c….

1. Roots A and B in place: `src` to that commit (clean), the four files, `code_commit` in both pin files and what derives from it, `final_sha256.txt`. Field difference against the v6 pins; keep the v6 pin files as evidence. Prep and wrapper checks. **Push this part first.**
2. One scripted rehearsal on deepthought2 from a staging copy of root A as it then stands: all 112 campaigns through `a4_job.py`, first pair, continuation, forecast digests, audit with the new gate, seal, summary, copy to B; once complete (N comes out) and once with one arm missing (refused before the first fit). With it: a pair with a controller stop in one arm; watchdog lost with environment and metadata unreadable; one normal service start and stop with the new scripts.
3. One real-worker first pair and one audit start with the real fit function, metric scan as before.

Science asked for **no** further rehearsal with the loaded model: none. No start on the real roots. Nothing beyond this list; a failed attempt is reported as such, with the output kept.

## Addendum 6 (17 Dec, 11:58 CET)

**Addendum 4 ACCEPTED** (bb8789f7a): both refresh scripts, the staging script and the pin check read; 161 of 161. Your scripts cover addendum 5 fully. **Run them now with 37c2a3100ae38a81c36655b3a7821de93fb7aebc**: A, B, staging, full, AB, CD. The refresh result first, as its own push; the Science packet is written and waits only for the numbers. If a refresh stops half way, do not repair by hand: report the state.

## Addendum 7 (17 Dec, 12:30 CET)

**Addendum 5 item 1 ACCEPTED** (834faaa5f): evidence digests equal; the deployed digest list, commit and clean state read again on deepthought2; seven changed pin fields.

Your run `add5-rehearsal-full-a1` failed and `-a2` passed. Read at my side: the plant sets a deadline of a few seconds, the service start took 25.4 s while three rehearsals shared the disk, the watchdog refused correctly, and the planted hang (it sits before the wrapper's own checks) then ran into the 180 s limit. Put exactly that into the report as a failed attempt, keep its folder, and confirm that the planted process of `-a1` has ended (end it if not: it is yours). Run one rehearsal at a time from now on.

The packet for Science waits for your report on items 2 and 3 only.

## Addendum 8 (17 Dec, 12:47 CET)

**Addendum 5 items 2 and 3 ACCEPTED** (752819a29): 353 evidence digests equal, 161 of 161, 41 of 41, 17 of 17, 20 of 20 counted again; both failed attempts explained and kept. **Card closed.** §4A v7 is with Science. Next is the launch card -45 after an ACCEPT. Until then nothing on deepthought2: no rehearsal, no copy, no deletion.
