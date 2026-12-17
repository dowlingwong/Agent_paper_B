# Paper B §4A · variance pilot F and X · stage record v7

Case 20261217-b-4a-variance-pilot-v7. Design v1.0, case 20261216-b-4a-matched-design-v1, accepted 16 Dec 2026. Supersedes v1 to v6, all REVISE; your v6 ruling kept the design and named five points. Nothing is reserved or launched.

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

## 3. Your five points on v6

| Point | What is in place | Evidence |
|---|---|---|
| **1** Prior exposure | Every run record of the engineering work of 16 and 17 Dec on both hosts was searched for the frozen numbers: starts, confirmation block, audit seeds and reserve. None occurs. The rehearsals, the real-worker pair and the 30 metric lines belong to a test roster in the 13 million block; the timing runs used seeds 901 to 911. Frozen numbers occur only in rosters, pin files, dry runs and checks | `SEED_FRESHNESS.md`: 210 folders searched, 64 hold run records, 19,604 seed entries of the test block, 0 of a frozen block. Deleted folders cannot be searched |
| **2** Pair identity | A COMPLETE arm may hold rows behind its last trial only if its final snapshot says `stop`, and then exactly one: E0 of the next trial with the action `stop`. The E0 row of that trial is compared across the arms: history and inputs first, then the action | Real stopped pair changed on disk: other history, other proposal digest, orphan E1 or E2 row, another action, stop end without its row, row without a stop end: all halt. Before, the unequal history passed. Genuine stop in one arm or in both: passes. A second, independent implementation gives the same verdicts on its own planted cases for completed arms |
| **3** Audit completeness | Before the first fit and again before the summary, the assigned identities come from the frozen roster and the pins, never from the plan or the folders. Each needs one accepted COMPLETE attempt (an earlier one only as an infrastructure stop with its retry), each start its stored pair check and a fresh one on exactly these attempts. Every recorded observation must equal the entry of the audit cache under task, configuration digest and seed, and the cache must hold exactly the planned keys | Omitted pair, failed attempt with a snapshot, missing or failed pair check, observation copied from another seed, runs of F under X with all digests made new: 11 cases accepted before, refused now, no N. The summary itself already counted every arm against the roster |
| **4** Pair-hours | A process is absent only if the kernel says so or a successful read shows another owner. Any other failure, of the environment, the metadata, the owner or the list, is unknown: scanned again within the reserve, never a clean end | Environment and metadata unreadable at once on a live detached worker, watchdog lost. Once: found again, ended within the reserve; before, reported clean with the worker alive. For the whole reserve: reported as a survivor, never clean. Normal shutdown unchanged |
| **5** Audit CPU | The fit sets its limits and waits. It works only after the guard has reported and its clock runs. The rolling figure holds the live group and everything already reaped. The margin inside the 8 CPU-s is 0.25 s | Linux, each process writing its own CPU clock: up to 60 orphans one after another. Old code used 7.3 CPU-s at a limit of 1.0; now at most 0.67 at a limit of 1.0 and 1.57 at 2.0, also with the monitor delayed by 0.3 s; a second worker's own plants agree, with the remaining whole-audit budget (0.8 CPU-s) as the limit too. Guard 1.5 s late: no work before it. Guard missing: no work, STOP |

**What point 4 cannot do.** If the kernel refuses every read about a process until the reserve ends, the process is named as a survivor and the hours are not closed. We cannot end what we cannot identify.

**What point 5 changes.** The usable CPU of a fit is 7.75 s and not 7.95 s. The worker's training process is an ordinary child and stays in the group.

Kept from v6 as you asked: search handshake, count of every send, source inventory of the copies.

**Audit host.** A fit that reaches 8 CPU-s stops the whole audit, so we measured how near real configurations come. On deepthought, where v5 placed the audit, the kept configurations of 72 earlier campaigns took at most 6.2 CPU-s and nine of the slowest over ten seeds at most 7.2. The same function on deepthought2 needs 1.9 CPU-s for the slowest of these settings, 3.8 for 4,096 units and 1,000 iterations, about 0.8 for the start configurations. The audit runs on deepthought2 from the run root, whose record list is verified first, and is then copied. This is an expectation, not a proof: proposals have no upper bound.

**Found by us before v6, kept in force:** client packages of the controller pinned and checked; a rejected or unparseable first proposal no longer ends the batch; a legal stop by the controller is COMPLETE; the worker's metric messages are silenced; a campaign that uses all 80 calls after a transport retry ends as a budget STOP. Details: v6 record.

**Code.** The pin moves from 137dadabd to 37c2a3100ae38a81c36655b3a7821de93fb7aebc. The difference is two files, `a4_pair_check.py` and `a4_audit_runner.py`, with their tests; main also gained a Paper C module that the pilot never imports. No arm, seed or constant of the pilot changes. Full suite, change against its base in the same environment: no new failure (one test met a lock file held by a parallel suite and passes alone). The changes of points 2 and 5 were written by the Coordinator and attacked by another worker: on completed arms and normal fits nothing was found. Two things were found elsewhere and stay as they are for the pilot. (i) Two arms that did not complete, with different rows behind the last trial, pass the pair check; the audit gate needs all 112 arms COMPLETE, so no such pair reaches a number. (ii) An exception inside the monitor loop leaves the fit process running; the guard still ends it (measured 1.74 and 1.72 CPU-s at a limit of 2.0) and the audit stops. Both are corrected in the confirmation code.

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
| Code on main | 37c2a3100ae38a81c36655b3a7821de93fb7aebc; on main, full suite without a new failing test |
| Pin file, all 112 campaigns | 868529513153f9eb99a3dca49c3801904ed6a530f2cfb706d44cf038acce84d1 |
| Pin file, first pair | f0a48f4bfd1a525b5d44c6ca26e41e6ab55b1429ffc4623c6a38f25edad42b0b; differs only in the admitted ids (2) and the audit fits (40) |
| Ordered manifest digests | all: e67046aa906e0640dc18dea449fc8c095bdde4216cc351e4e9aae76c9f915cda; first pair: 8621385e5739e8a545ff14feeb40fe17d0ae817f97f9888e1da4af6232a4bd4c |
| Job, scripts, wrappers, inputs | 24 files, digests in `receipts.json`, field `deployed_sha256` |
| Run root, durable copy | `/var/tmp/pbc-20261217-39-a4` on deepthought2, `/work/dwong/pbc-20261217-39-a4/campaign-copy` |

Inputs of this case: this record, your ruling on v6, the seed check, excerpts of the code for your five points, the receipts, the first-pair pin file (compact copy, the pinned original lies beside it) and the design ruling. Full code is on main. The Coordinator fetched the deployed job, scripts, wrappers and pins from deepthought2 and compared digests: equal; the code checkout there is at the pinned commit without a local change; no output in the root. The base model's 13 files were hashed after the copy and equal the released deployment pins.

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

As you accepted: the first pair of the drawn order, unchanged production conditions, technical checks without outcome values (both terminal records, digests, ledgers, counts, time). The pair stays in the pilot. If the checks pass, the batch goes on under the same approval. A resume keeps this boundary: it takes the phase as an argument, uses the pin file of that phase, and refuses the full phase unless both campaigns are COMPLETE and a continuation was started. Shown on deepthought2 from a copy of the refreshed root, at the pinned commit, through the real scripts (`receipts.json`):

| Run | Result | Content |
|---|---|---|
| Scripted rehearsal | 161 of 161 | loss of a service, limit hit, refused early full resume, continuation, interrupted and one repeated audit, refused second repeat, lost proposer with its one retry, rejected edit, measurement mismatch, surviving descendant, copy, audit and summary from a second root, one start audited with the real fit function (30 fits), publication list without outcome values; 16 plants of the audit gate (point 3), 17 of the process state (point 4) |
| All 112 campaigns | 41 of 41 | first pair, continuation, 56 pair checks, 112 forecast digests, 1,680 of 1,680 fits, seal, summary with an N, copy. Then one arm taken away: refused before the first fit |
| Early ends | 17 of 17 | first proposal rejected or unparseable in F and X; two pairs with a controller stop in one arm: COMPLETE, pair checks pass, in the audit plan |
| Real worker | 20 of 20 | one pair and one audited start, seal, summary, copy to deepthought with equal lists; no metric in any output or log outside the sealed job folders. With the former job file the same check finds 30 lines |

**Replaced in these runs.** Everywhere: the two models (a local stand-in server, a sidecar with a fake loader) and `nvidia-smi`. In the 112-campaign run also the manager, the worker and the fits. In the scripted rehearsal the worker, the fits except for one start, and the manager in 4 of 9 campaigns. In the early ends the worker and the stop decision. Real in the last row: worker, manager, client, fits and all scripts.

**Two failed attempts, kept.** (1) The first scripted rehearsal: a planted deadline of 6 s had passed before the services were up (25.4 s, three rehearsals on one disk); the watchdog refused as it must. Production reserves 600 s. (2) The first 112-campaign run passed every check of the complete case and then failed in the test script's own copy step.

**Failed service start.** One earlier test run stopped in the start script: the second of two local guards was not ready within 30 s, shortly after a large copy on the same disk; the likely reason is slow writes, not proven. No service was up and no campaign began, but the first guard's start record stayed open and would go on counting hours. Rule: run the stop script, which closes the record (shown on a copy of that root), keep both records, count the time as pair-hours, start again. This is a start of services, not a campaign attempt or retry. After a second failure in a row the Coordinator looks for the cause first.

Not shown before the launch: the new start script with the real models. It starts the same commands as compute -17 and checks the digest the A5 service reports. If it fails, no campaign has started; the time counts as pair-hours.

## 8. Closed A5 forecast file

On 16 Dec a worker opened a closed file of A5 forecasts because of a wrong path in the Coordinator's card. It holds forecasts, test proposals included, and no label or outcome. Nothing from it was used; the path is now forbidden; the manuscript discloses it (`sections/app_deviations.tex`, main 17f6f11a). Note: `reports/20261216-incident-predict-only-open.md`.

**Author decision, 16 Dec 2026:** closed as contained, not used, disclosed in the paper, and no obstacle to §4A. Words: `reports/20261216-author-a5-disposition/AUTHOR_WORDS.md`; PLAN row R1-B-A5-FORECAST-FILE-CLOSED. The file stays closed.

## 9. Analysis (frozen)

For each task the variance of the paired difference over eight starts from pairwise differences; equal-task RMS SD; upper 90 % allowance with Satterthwaite degrees of freedom; N by the noncentral t at two-sided 5 %, 80 % power and 0.20, at least 112 starts. Zero variance or fewer than two pairs in a task: DEGENERATE, no N. An unestimable deletion of one start: UNRELIABLE_VARIANCE, no N.

## 10. Stops

Design section 8. Also: more than 1 % fallback forecasts; any digest that differs; history or start files that differ between F and X before the first differing action; a missing audit seed; a run limit. Scientific failures stay in the record and are never retried.
