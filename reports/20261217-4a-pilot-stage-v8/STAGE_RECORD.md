# Paper B §4A · variance pilot F and X · stage record v8

Case 20261217-b-4a-variance-pilot-v8. Design v1.0, case 20261216-b-4a-matched-design-v1, accepted 16 Dec 2026. Supersedes v1 to v7, all REVISE; your v7 ruling kept the design and asked for three checks (section 3). Everything else is as in v7. Nothing is reserved or launched.

## 1. Operation and what this approval covers

Under R1-BC-STAGE-SCOPE (author, 16 Dec 2026) one ACCEPT and one PLAN row cover the steps in this table and no others.

| Step | Content | Done by |
|---|---|---|
| Run | 56 new starts, 8 per task, seven T0 tasks, arms F and X: 112 campaigns; first pair as production check (section 7) | Compute |
| Audit | ten paired seeds per start, at the start configuration and at both final configurations | Compute |
| Read and analyse | the blinded summary only: centred variance, failure, missingness and support counts, N for the confirmation | Coordinator, then one Science verdict |
| Publish | stage record, pins, receipts, digests of the campaign and ledger records, the audit seal (digests only, before the summary), the blinded summary, costs, all failures | Coordinator |
| Stays sealed | every campaign outcome and audit value, per campaign, per arm and as a mean, sign or interval of F − X | until the confirmation is complete, then by its own stage |

Purpose: size the confirmation. Pilot starts never enter it. The prediction to be confirmed later is a positive equal-task mean F − X.

## 2. Branch

Donor support fails by counts alone: fine map 10 of 24 reachable cells and 14 of 44 held-out lookups; collapsed map 4 of 12 and 6 of 27. So M is omitted and the contrast is F − X. The dropped-line count is missing on 757 of 757 training rows, so X is reduced on all tasks. T is omitted. F − X is the value of deploying Kev over a history-only predictor. It cannot isolate edit alignment inside Kev. The starts are new, the tasks are known: F may meet edits that had a label in its training data, X cannot use that (your ruling 20261217-b-l1-m1-development-reading-v1). Before the confirmation a training-exposure map is frozen; it plays no part in the pilot.

## 3. Your three checks on v7

**1. Pair-hours: a cutoff that needs neither our watchdog nor process metadata.** The start scripts of the services, the first pair, the continuation and the resume now run inside a systemd scope (cgroup) with a fixed end: the end of the allocation minus 240 s. At that time systemd sends SIGKILL to everything in the scope, whatever session, parent or signal handling it has. The watchdog acts first, at 600 s before the end. Without time left, without systemd or outside the named scope the script stops before any start.

| Plant on deepthought2 (short limits, own worker: new session, ignores TERM, HUP and INT, metadata unreadable for our scripts, watchdog and backstop killed) | Result, from the worker's own heartbeat file |
|---|---|
| worker from the job script | dead 0.10 s after the cutoff; last heartbeat 1.71 s before the end of the allocation (reserve 1.6 s) |
| worker from the services script | dead 0.15 s after the cutoff; 1.68 s before the end |
| ssh session of the start killed | worker goes on, dead at the cutoff, 1.56 s before the end |
| no time left | refused, nothing started, no record |
| normal start, first pair, stop | as before; all processes in the scope; no scope left |

So the charge of a survivor is bounded by the end of the allocation. The scope lives as long as the user manager of our account; it is kept by one tmux session for the whole allocation (shown: the starting ssh session killed, only that session left, the scope goes on and ends on time). Were it lost, the processes would end early, never late. The margin cannot be changed on a production root: a set variable is refused without a test marker in the pin file.

**2. Audit CPU: the deadline moves only after a complete scan.** Your reading was right. Three busy children burn CPU while the fit waits, readable; each child writes its own clock. Reservation 1.0 CPU-s, Linux:

| Records lost | Code of v7 | Now |
|---|---:|---:|
| children refused, for good | 2.98 | 0.20, audit stops |
| children absent though alive | 3.00 | 0.21, audit stops |
| children cut off | 3.00 | 0.17, audit stops |
| two records only, then readable | 0.74 to 0.76 | 0.75 to 0.77, limit |
| children missing from the process list | 2.97 | 0.76, limit |
| children that left the group and session (`setsid`), fit waiting | 3.00 | 0.79, limit, none left alive |
| the same, fit ends at once | not counted, not ended | 0.17, counted, none left alive |

A listed process may be left out only if the kernel reports it gone. An unreadable record makes the scan incomplete; an incomplete scan, or a sum below an earlier one, never moves the deadline; three incomplete scans in a row stop the audit. The last two rows come from another worker, who attacked the corrected code before this record: a child that calls `setsid` was neither counted nor ended. The runner is the subreaper, so no descendant can leave it; a fit is now its group and every descendant of the runner except the guard. False stops, which would end the whole audit: 1,000 normal fits beside many short processes with the code before this last change, 310 with the final code, none stopped. A second attack on the final code found no way out of tree or count in 55 runs. It showed that a foreign child of the audit process would be taken for part of the fit; the job starts none (its other calls wait for their end, no threads), so this is noted for the confirmation only. (A first plant with one child did not show the gap, because the limit per process, which a child inherits, ended it in the old code too. It is kept.) Two defects found on the way are corrected: a foreign process name that is not valid text, and an error inside the monitor, which left the fit running (known from v7).

**Common cause of checks 1 and 2.** Both bounds came back to you in several versions because both rested on polling `/proc`. Now neither does. The audit runs in a scope of its own whose fixed end is the CPU allowance still left (4.3 h less what an earlier audit used). A fit and its children have one CPU, so their CPU time cannot exceed the time of the scope, whatever the monitor sees. Measured on the real path: every thread of the fit and of the training process below it may use one CPU only; CPU over wall time is 0.56; about one hour is expected for 1,680 fits. Plant on deepthought2, allowance 8 s: the audit process stopped, its guard killed, a busy child outside group and session. All four processes were gone 0.07 s after the cutoff; the child had used 7.75 CPU-s by its own clock. A repeat after 3 s used gets 5 s; with nothing left the audit is refused before any fit.

**3. Audit identity: a receipt per fit.** When the worker returns, and before its result goes to the cache code, a receipt is written with task, configuration digest, seed, metric and the worker's own digest. The digest in cache and records is now the digest of this receipt. The runner checks it after every configuration; the gate checks the whole file again before records or N: one receipt per planned key, none extra, no worker result under two seeds. (Equal worker digests of two configurations at one seed are allowed: the digest covers seed, metric and time, so honest fits can agree by chance.) Plants: the result of another seed or of another configuration put in at cache insertion, as a whole or the metric only: the runner gives no complete audit. For the gate the same substitution with cache, records, sums and seal all made consistent: the gate of v7 accepts it, the new gate refuses it ("observation differs from the worker's run receipt"); a changed receipt file is refused too (7 of 7 checks). The same configuration in F and X: one fit per seed, accepted.

Kept as you accepted in v6 and v7: seed check, comparison at a stop, completeness against the roster, guard before any work, search handshake, count of every send, source inventory of the copies.

**Audit host.** A fit that reaches 8 CPU-s stops the whole audit, so we measured how near real configurations come. On deepthought, where v5 placed the audit, the kept configurations of 72 earlier campaigns took at most 6.2 CPU-s and nine of the slowest over ten seeds at most 7.2. The same function on deepthought2 needs 1.9 CPU-s for the slowest of these settings, 3.8 for 4,096 units and 1,000 iterations, about 0.8 for the start configurations. The audit runs on deepthought2 from the run root, whose record list is verified first, and is then copied. This is an expectation, not a proof: proposals have no upper bound.

**Found by us before v6, kept in force:** client packages of the controller pinned and checked; a rejected or unparseable first proposal no longer ends the batch; a legal stop by the controller is COMPLETE; the worker's metric messages are silenced; a campaign that uses all 80 calls after a transport retry ends as a budget STOP. Details: v6 record.

**Code.** The pin moves from 37c2a3100 to e65f9afeee06545f5d1305f472d3d49b93b70b4c. The difference is one module of the pilot, `a4_audit_runner.py`, with its tests; main also gained the exports for the confirmation, which the pilot does not import. No arm, seed or constant of the pilot changes. Full suite at this commit: 123 failing ids, the same as the base, none new. One finding of the attack on v7 stays for the confirmation code: two arms that did not complete, with different rows behind the last trial, pass the pair check; the audit gate needs all 112 arms COMPLETE, so no such pair reaches a number.

Kept as you accepted: branch F and X, reduced X, first pair, centring, equal-task weights, deletion check, sizing rule, forecast publication before the first audit fit. Failed attempts of the engineering work and superseded digests are kept in the Compute reports of 16 and 17 Dec.

## 4. Pins

| Item | Pin |
|---|---|
| F | released A5 service, deployment a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e |
| X | reduced context model cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d |
| Donor counts, folds | 73b81bbfa75baf4318c0db055dd332542e46371622a589530cf94b47b405a4e4, 88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984 |
| Seed roster | file 499f677f097167d2e941c700576ca9bc545fd0d41ceeffd267e2d22a39ecfbfb, canonical 7bf45ec34788bc70fd566bc29f7f6ac0d2467316438a2c2db7405de8d6585b79; 110 registries, no collision |
| Proposer | Gemma 4 31B-it GGUF 2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75; llama-server 1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609 |
| Constants | G2 4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93 |
| Harness | 9bb416805175149eb87b71f28d77530572aa4bce |
| Code on main | e65f9afeee06545f5d1305f472d3d49b93b70b4c; on main, full suite without a new failing test |
| Pin file, all 112 campaigns | 003a5eedb2dd56104a4a7e3ecb9f53a11dcdfad56775bc92227ab8b9274c314d |
| Pin file, first pair | cf3437a5ccb124e7c8e171dced25c9e25ce5d9200ef66def3f2e726a557a7219; differs only in the admitted ids (2) and the audit fits (40) |
| Ordered manifest digests | all: 7939104d8628615f29af4e9902752e14e10b47aa1237d6bcad340b920ca86c16; first pair: 38dd8d3e7ac3afee3871de574bbd1818efe380db5f5850281f5539b604b230e8 |
| Job, scripts, wrappers, inputs | 25 files, digests in `receipts.json`, field `deployed_sha256` |
| Run root, durable copy | `/var/tmp/pbc-20261217-39-a4` on deepthought2, `/work/dwong/pbc-20261217-39-a4/campaign-copy` |

Inputs of this case: this record, your ruling on v7, the seed check, excerpts of the code for your three checks, the receipts, the first-pair pin file (compact copy, the pinned original lies beside it) and the design ruling. Full code is on main. The Coordinator fetched the deployed job, scripts, wrappers and pins from deepthought2 and compared digests: equal; the code checkout there is at the pinned commit without a local change; no output in the root. The base model's 13 files were hashed after the copy and equal the released deployment pins.

Campaign: 20 charged runs, 80 manager requests, two verify runs. Both arms run the released controller; only the forecast source differs.

## 5. Budget

| | First attempts | Retries | Hard total |
|---|---:|---:|---:|
| Pair-hours (two L40S) | 25.1 | 2.5 | 27.6 |
| Charged runs | 2,240 | 224 | 2,464 |
| Manager requests | 8,960 | 896 | 9,856 |
| Audit fits | 1,680 planned | at most 560 interrupted fits before one complete repeat | 2,240 |
| Audit CPU-hours | 4.3 | within the 4.3 | 4.3 |

The 224 runs and 896 requests are the retry column, at most 10 % of the first attempts. They are part of the requested total, not an addition to it. Central expectation: about 10 pair-hours (321.6 s per campaign from L40S token rates) and 0.74 audit CPU-hours (measured). If every campaign used all 80 requests, 112 campaigns would need about 30.6 hours; the ceiling is not raised for that. At a limit the batch stops and reports, and an incomplete pilot gives no N.

The audit plan needs 1,680 fits: ten at each of 56 starts and ten at each of 112 final configurations. An audit interrupted by the host may be repeated once from the beginning, with the same seeds, only if the fits left under 2,240 and the CPU seconds left under 4.3 hours cover the whole plan at 8 CPU-s per fit, so after at most 560 started fits. Later than that, or a second time, it is refused and the question comes to you. Only the complete audit is used. The interrupted one stays sealed and is compared by digest only.

Used so far under this stage: nothing. No service, campaign or audit fit has run on any real root. Before it, compute -17 ran both services once for 187 s (0.052 pair-hours) for the placement check; that is engineering and not part of these totals.

Storage: 110 MiB and 26,196 entries expected. Before every start and resume the root must have twice the remaining need in free bytes and in free entries.

## 6. Hardware, lease and the run limit

deepthought2, card 0 proposer, card 1 sidecar, one campaign at a time, both arms of a start on the same pair. The released `check_hardware` accepts only a record made by the running job while it holds one lock per card. The record at rest says `lease: false` and is refused. The wrapper keeps the locks until the job has ended. The lease binds our own jobs. It cannot bind other users, who hold memory on both cards; so free memory is checked before each start. The audit and its worker run on deepthought2 from the run root, on CPUs 80-87, and need no card.

**The run root is on the local disk of deepthought2.** Since 16 Dec the shared file system `/work` at times cannot open files there (the NFS client of that host fails to start its recovery; deepthought is not affected). Everything that lay on `/work` (code, pins, inputs, base model, data cache, locks, output) therefore lies in `/var/tmp/pbc-20261217-39-a4`. After each finished pair the records are copied to `/work` through deepthought with a digest list on both sides. Gates in the job itself: no continuation before the copy of the first pair is verified; no resume with more than ten finished pairs without a verified copy; audit, publication list and summary check the complete record list of their root first. No record is rewritten; absolute paths resolve through a link. Rehearsed, with one changed byte in the copy: the audit refuses. Prep checks (42 of 42) and the wrapper check passed on deepthought2 in this root. Copy root and link are built and pass the same checks.

**The 600-second rule.** You accepted shared CPU affinity in principle, with a verified fail-closed deadline. The deadline is described in the v6 record and kept. The measured margin (longest run 4.68 s under shared load) is no longer an argument for it, only an expectation. A hit is never a training failure and never an outcome: the start is held and the batch halts until you decide.

## 7. First pair

As you accepted: the first pair of the drawn order, unchanged production conditions, technical checks without outcome values (both terminal records, digests, ledgers, counts, time). The pair stays in the pilot. If the checks pass, the batch goes on under the same approval. A resume keeps this boundary: it takes the phase as an argument, uses the pin file of that phase, and refuses the full phase unless both campaigns are COMPLETE and a continuation was started. Shown on deepthought2 from a copy of the root through the real scripts (`receipts.json`):

| Run | Result | Content |
|---|---|---|
| Scripted rehearsal, new pin | 165 of 169 in one run; the four others are two groups of plants (hanging descendant, unreadable metadata) whose test windows were too short on a loaded host; repeated with production values: 3 of 3 and 6 of 6 | as in v7, with the plants of section 3 |
| Real worker, new pin | 19 of 19 | one pair and one audited start, seal, summary, copy with equal lists; no metric outside the sealed job folders |
| All 112 campaigns; early ends | 41 of 41; 17 of 17 | at 37c2a3100, not repeated, as you said |

**Replaced in these runs** as in v7: the two models and `nvidia-smi` everywhere; in the scripted rehearsal also the worker, the fits except for one start, and the manager in 4 of 9 campaigns. Real in the second row: worker, manager, client, fits and all scripts.

**Attempts kept.** Five full scripted rehearsals ran today for this version. The first failed on a text anchor in a plant script. The others failed only in these two groups, always for time windows far below the production values at a host load of 16 to 43. In the last run the watchdog's own record says `limit_enforced` 1.5 s after the deadline with nothing left; only its copy to the root missed the test's limit. With the new cutoff the second group has a new expectation: nothing is alive after the cutoff, whether or not the backstop still names a survivor. Last rehearsal and real-worker case ran at the pinned commit; the rehearsal before the audit scope was added to `run_audit.sh`, the real-worker case after it.

**Failed service start.** One earlier test run stopped in the start script: the second of two local guards was not ready within 30 s, shortly after a large copy on the same disk; the likely reason is slow writes, not proven. No service was up and no campaign began, but the first guard's start record stayed open and would go on counting hours. Rule: run the stop script, which closes the record (shown on a copy of that root), keep both records, count the time as pair-hours, start again. This is a start of services, not a campaign attempt or retry. After a second failure in a row the Coordinator looks for the cause first.

Not shown before the launch, as in v7: the new start scripts with the real models. They start the same commands as compute -17 and check the digest the A5 service reports. If the start fails, no campaign has begun; the time counts as pair-hours.

## 8. Closed A5 forecast file

On 16 Dec a worker opened a closed file of A5 forecasts because of a wrong path in the Coordinator's card. It holds forecasts, test proposals included, and no label or outcome. Nothing from it was used; the path is now forbidden; the manuscript discloses it (`sections/app_deviations.tex`, main 17f6f11a). Note: `reports/20261216-incident-predict-only-open.md`.

**Author decision, 16 Dec 2026:** closed as contained, not used, disclosed in the paper, and no obstacle to §4A. Words: `reports/20261216-author-a5-disposition/AUTHOR_WORDS.md`; PLAN row R1-B-A5-FORECAST-FILE-CLOSED. The file stays closed.

## 9. Analysis (frozen)

For each task the variance of the paired difference over eight starts from pairwise differences; equal-task RMS SD; upper 90 % allowance with Satterthwaite degrees of freedom; N by the noncentral t at two-sided 5 %, 80 % power and 0.20, at least 112 starts. Zero variance or fewer than two pairs in a task: DEGENERATE, no N. An unestimable deletion of one start: UNRELIABLE_VARIANCE, no N.

## 10. Stops

Design section 8. Also: more than 1 % fallback forecasts; any digest that differs; history or start files that differ between F and X before the first differing action; a missing audit seed; a run limit. Scientific failures stay in the record and are never retried.
