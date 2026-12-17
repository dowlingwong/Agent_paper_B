# Paper B §4A · variance pilot F and X · stage record v10

Case 20261217-b-4a-variance-pilot-v10. Design v1.0, case 20261216-b-4a-matched-design-v1, accepted 16 Dec 2026. Supersedes v1 to v9, all REVISE; your v9 ruling kept the design and named four points (section 3). Everything else is as in v9. Nothing is reserved or launched.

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

## 3. Your four points on v9

**Points 1 and 2 have one cause, the repeat of an interrupted audit.** It came back to you in several versions, each time with another path. We do not prove it once more: **it is taken out of this stage.** The request is smaller by the 560 fits kept for it.

**1. One audit per root.** The output folder of an audit is created before its first fit. Once it exists, no other audit starts in this root, whatever the first one recorded or lost; the arguments for a repeat are refused. Both the scope script and the job check this. So no failure can be erased, and no 1,681st fit can start. An interrupted audit stays sealed and gives no N; what to do then is a new question to you. Plant through the real scripts: a real training failure in a final configuration (reported by the worker, kept as a failure), then the whole scope killed with SIGKILL during the next configuration, so that no audit records exist: 20 of 20 checks. A second audit under a new job id was refused with and without the arguments for a repeat; no new scope record, no fit, the state file (12 fits, 16.88 CPU-s) unchanged. The summary step refused: no summary, no N.

**2. No start after a restart of the host.** Only a host that goes down can lose a finished write; a killed process cannot. Each start (services, first pair, continuation, resume, audit) writes the boot id into its record, synced with both folders before anything runs. If any earlier record in the root has another boot id, or cannot be read, nothing starts and the question comes to you. This covers the campaigns too, whose records had the same weakness. Plant: on a copy with finished runs, the boot id of one record changed: all five start scripts refuse in under 0.1 s, nothing starts, no file changes (15 of 15).

**3. Released summary.** The summary step writes a receipt: path and digest of the file it made from the sealed audit, and the digest of the audit records. The publication list takes only that file: same path, same digest, schema of the blinded summary, no link. One summary per root. The Coordinator reads and publishes only the file with that digest. Plant with the real audit records, a copy of the summary and one changed byte: all three refused, no list written; the true summary is listed, once, and no audit file is (part of the 21 checks of the real-worker run, section 7).

**4. Matched full suite.** Repeated at the pinned commit with its own empty temporary folder: 6,539 passed, 94 failed, 29 errors; the 123 failing ids are exactly the 123 of the base, none new and none gone. The two extra ids of v9 pass.

**Kept from v9** (your ruling: the exception handling, the refusal while a scope lives and the sealed scratch folder address the v8 faults): any fault stops the audit except a training failure that the worker itself reports; every exit charges its fit; receipts are checked after each fit; result files lie only below the audit folder (0700, 0600). 24 planted faults, 15 more by another worker. The seed scan is repeated with the new runs: four new folders with seeds, 1,716 entries, none in a frozen block.

**Unchanged from v8, section 3** (your ruling: cutoff and receipts address the v7 failures)**:** the pair-hours cutoff by systemd 240 s before the end of the allocation (worker dead 0.10 and 0.15 s after it, also after the ssh session was killed); the audit in its own scope of at most 4.3 h, every fit on one CPU (plant: all four processes gone 0.07 s after the cutoff, 7.75 of 8.0 CPU-s); the count over the whole process tree of a fit; a receipt per fit written before the cache, checked again by the gate against records made consistent.

Kept as you accepted in v6 and v7: seed check, comparison at a stop, completeness against the roster, guard before any work, search handshake, count of every send, source inventory of the copies.

**Audit host.** A fit that reaches 8 CPU-s stops the whole audit, so we measured how near real configurations come. On deepthought, where v5 placed the audit, the kept configurations of 72 earlier campaigns took at most 6.2 CPU-s and nine of the slowest over ten seeds at most 7.2. The same function on deepthought2 needs 1.9 CPU-s for the slowest of these settings, 3.8 for 4,096 units and 1,000 iterations, about 0.8 for the start configurations. The audit runs on deepthought2 from the run root, whose record list is verified first, and is then copied. This is an expectation, not a proof: proposals have no upper bound.

**Found by us before v6, kept in force:** client packages of the controller pinned and checked; a rejected or unparseable first proposal no longer ends the batch; a legal stop by the controller is COMPLETE; the worker's metric messages are silenced; a campaign that uses all 80 calls after a transport retry ends as a budget STOP. Details: v6 record.

**Code.** The pin is 61499926743081aa83d500a1870dc566721a8db9. Against v8 the difference is `a4_audit_runner.py` and four lines in `d3/audit.py` (a name for the training failure; changed files are checked first), with tests; main also gained the exports for the confirmation, which the pilot does not import. No arm, seed or constant of the pilot changes. It is the pin of v9. The deployed job and two scripts changed since (`reports/20261217-54-a4-one-audit/`). One finding of the attack on v7 stays for the confirmation code: two arms that did not complete, with different rows behind the last trial, pass the pair check; the audit gate needs all 112 arms COMPLETE, so no such pair reaches a number.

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
| Code on main | 61499926743081aa83d500a1870dc566721a8db9; on main |
| Pin file, all 112 campaigns | 41aca36bc1ae25013851ba228ce59607f81bf3cd1e8dddb74628fba99266bb05 |
| Pin file, first pair | 7c65606c638683640704c470549cc956e84a95572c92376ff4c27a3758fdb15a; differs only in the admitted ids (2) and the audit fits (40) |
| Ordered manifest digests | all: abadab0d523c5ddadfe695a2edd68ecc3ec1a5ac3777cd6a79e5d7645dfa65c8; first pair: aaf4e3c6b854feb2b909df036b15121885dd43e137ccbddb4bad094132c25a53 |
| Job, scripts, wrappers, inputs | 25 files, digests in `receipts.json`, field `deployed_sha256` |
| Run root, durable copy | `/var/tmp/pbc-20261217-39-a4` on deepthought2, `/work/dwong/pbc-20261217-39-a4/campaign-copy` |

Inputs of this case: this record, your ruling on v9, the seed check, excerpts of the code for your four points, the receipts, the first-pair pin file (compact copy, the pinned original lies beside it) and the design ruling. Full code is on main. The Coordinator fetched the deployed job, scripts, wrappers and pins from deepthought2 and compared digests: equal; the code checkout there is at the pinned commit without a local change; no output in the root. The base model's 13 files were hashed after the copy and equal the released deployment pins.

Campaign: 20 charged runs, 80 manager requests, two verify runs. Both arms run the released controller; only the forecast source differs.

## 5. Budget

| | First attempts | Retries | Hard total |
|---|---:|---:|---:|
| Pair-hours (two L40S) | 25.1 | 2.5 | 27.6 |
| Charged runs | 2,240 | 224 | 2,464 |
| Manager requests | 8,960 | 896 | 9,856 |
| Audit fits | 1,680 | none | 1,680 |
| Audit CPU-hours | 4.3 | none | 4.3 |

The 224 runs and 896 requests are the retry column, at most 10 % of the first attempts. They are part of the requested total, not an addition to it. Central expectation: about 10 pair-hours (321.6 s per campaign from L40S token rates) and 0.74 audit CPU-hours (measured). If every campaign used all 80 requests, 112 campaigns would need about 30.6 hours; the ceiling is not raised for that. At a limit the batch stops and reports, and an incomplete pilot gives no N.

The audit plan needs 1,680 fits: ten at each of 56 starts and ten at each of 112 final configurations. There is one start and no repeat. The pin file still carries the ceiling 2,240 of the design; with one start of a plan of 1,680 it cannot be reached.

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
| Scripted rehearsal, pin of v8 | 165 of 169 in one run; the four others are two groups of plants (hanging descendant, unreadable metadata) whose test windows were too short on a loaded host; repeated with production values: 3 of 3 and 6 of 6 | as in v7, with the plants of v8 |
| Real worker, pin and final scripts | 21 of 21 | one pair and one audited start, seal, summary, publication list; no metric outside the sealed job folders |
| All 112 campaigns; early ends | 41 of 41; 17 of 17 | at 37c2a3100, not repeated, as you said |

**Replaced in these runs** as in v7: the two models and `nvidia-smi` everywhere; in the scripted rehearsal also the worker, the fits except for one start, and the manager in 4 of 9 campaigns. Real in the second row: worker, manager, client, fits and all scripts.

**Attempts kept.** Five full scripted rehearsals ran today for v8. The first failed on a text anchor in a plant script. The others failed only in these two groups, always for time windows far below the production values at a host load of 16 to 43. In the last run the watchdog's own record says `limit_enforced` 1.5 s after the deadline with nothing left; only its copy to the root missed the test's limit. With the new cutoff the second group has a new expectation: nothing is alive after the cutoff, whether or not the backstop still names a survivor. Not repeated since then, because only the audit runner and the audit scope script changed: the audit with its downstream steps ran again in the real-worker case at the pinned commit with the final scripts, and in the two cutoff runs of section 3.

**Failed service start.** One earlier test run stopped in the start script: the second of two local guards was not ready within 30 s, shortly after a large copy on the same disk; the likely reason is slow writes, not proven. No service was up and no campaign began, but the first guard's start record stayed open and would go on counting hours. Rule: run the stop script, which closes the record (shown on a copy of that root), keep both records, count the time as pair-hours, start again. This is a start of services, not a campaign attempt or retry. After a second failure in a row the Coordinator looks for the cause first.

Not shown before the launch, as in v7: the new start scripts with the real models. They start the same commands as compute -17 and check the digest the A5 service reports. If the start fails, no campaign has begun; the time counts as pair-hours.

## 8. Closed A5 forecast file

On 16 Dec a worker opened a closed file of A5 forecasts because of a wrong path in the Coordinator's card. It holds forecasts, test proposals included, and no label or outcome. Nothing from it was used; the path is now forbidden; the manuscript discloses it (`sections/app_deviations.tex`, main 17f6f11a). Note: `reports/20261216-incident-predict-only-open.md`.

**Author decision, 16 Dec 2026:** closed as contained, not used, disclosed in the paper, and no obstacle to §4A. Words: `reports/20261216-author-a5-disposition/AUTHOR_WORDS.md`; PLAN row R1-B-A5-FORECAST-FILE-CLOSED. The file stays closed.

## 9. Analysis (frozen)

For each task the variance of the paired difference over eight starts from pairwise differences; equal-task RMS SD; upper 90 % allowance with Satterthwaite degrees of freedom; N by the noncentral t at two-sided 5 %, 80 % power and 0.20, at least 112 starts. Zero variance or fewer than two pairs in a task: DEGENERATE, no N. An unestimable deletion of one start: UNRELIABLE_VARIANCE, no N.

## 10. Stops

Design section 8. Also: more than 1 % fallback forecasts; any digest that differs; history or start files that differ between F and X before the first differing action; a missing audit seed; a run limit. Scientific failures stay in the record and are never retried.
