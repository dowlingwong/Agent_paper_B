# Paper B §4A · variance pilot F and X · stage record v5

Case 20261217-b-4a-variance-pilot-v5. Design v1.0, case 20261216-b-4a-matched-design-v1, accepted 16 Dec 2026. Supersedes v1 to v4, all REVISE; your v4 ruling kept design, branch, sizing and budget and named five points. Nothing is reserved or launched.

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

## 3. Your five points on v4

| Point | What is in place | Evidence |
|---|---|---|
| **1** Pair integrity | Each arm's ledger must hold trials 1 to n without a gap, a controller row before each proposal, and the rows for execution and evidence. Two recorded cases have no execution question in the released loop (edit rejected before the worker; edit of a key without effect); they pass only with their recorded reason. A verify action and its verify evidence require each other. Training and split seeds of every run must equal the start seed, verify seeds the fixed formula (base + 10 × trial + repeat), exactly. A campaign that is shorter than its partner without a documented STOP and without an earlier different action halts | Planted: missing middle trial before a changed prefix, wrong worker seed inside the allowed range, missing verify evidence: STOP. Legitimate skip, verify, rejected edit, key without effect, documented early end: pass, all through the released loop (15 scripted pairs). Two real Gemma ledgers of earlier released campaigns (80 and 48 rows, 64 and 28 skips): pass |
| **2** Audit binding | When the audit ends, a seal with the digests of records, digest list, plan, constants and forecast publication is written and published **before** the summary. The summary entry point takes the seal only from a commit on the project remote, compares every input with it, and rebuilds each final configuration from the sealed campaign ledgers and keep records | Through the production entry point: final metric, delta and Y changed together with a new digest list: refused. Plan that contradicts the frozen incumbents: refused. Other constants, a seal known only locally: refused. Untouched: accepted (6 of 6; since then this code gained only the check of the copied records) |
| **3** Search handshake | The handshake waits only until the original deadline. A child that does not confirm is killed and its end is confirmed; the call is charged and the batch stops | Planted: stalled and lost handshake: charged STOP, no survivor |
| **4** Pair-hours | Watchdog and a second, independent backstop run from a private copy on local disk with the host's own Python. The watchdog ends job and services 600 s before the ceiling (its steps take at most 130 s) and never calls the stop script. The backstop acts when the watchdog is lost, its heartbeat is 30 s old, or 300 s are left: it first kills the recorded services and every known process of the allocation, using `/proc/<pid>/stat` only, and then scans for others in a child with a time limit. A scan that does not return counts as survivors, never as none left; their time keeps counting. Raw shutdown diagnostics stay private. A job without the token of the running allocation is refused | Planted: shutdown ignored, stop script that hangs, root not available, watchdog killed and frozen, scan that hangs, old and missing token: 42 of 42 |
| **5** Audit CPU | A fit starts only with 10 CPU-s left and only if the kernel limit could be set; the limit includes a 2 s guard. Measured CPU is charged in full, never clipped. If the accounting cannot be read three times in a row, the fit ends and the whole reservation is charged. A repeat needs the fits and 2 CPU-s per planned fit (3,360 s) for the whole plan, besides the rule of section 5 | Planted: small balance, parallel descendants, unreadable accounting, failing limit. Measured: 1.58 CPU-s per fit |

**Found by us since v4**, by an independent check of the new code (local -32), all before any launch:
- The first version of the pair check would have stopped clean pairs with a rejected edit. Fixed as in row 1.
- The limit on manager requests was tied to a method the harness does not call, so it never acted inside a campaign. The released cap of 80 per campaign did. Now every request is checked before it is sent and charged; when a request fails for good, each of its attempts is charged. The harness may repeat a request after a transport error, at most three attempts; if a later one succeeds, the request counts once. The time of every attempt counts as pair-hours, which is the binding ceiling.
- Run and request counts from the two records did not agree after a skip, a rejected edit, a verification or a lost proposer, so the one approved retry after a lost service would have been refused every time. They agree now; a lost proposer was played through.
- CPU accounting on macOS had the wrong time unit. Production runs on Linux, which was not affected.

Full suite at the pinned commit: 127 failed, 5,503 passed, 169 skipped, 56 errors; every failing test was failing before (known base list of 192, 9 of them pass now), none is new. Log sha256 07777515581bbe3c642a352ad3162b738688daa539c3a9ecf8b39412ab3f34f3.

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
| Code on main | 3c7628f38f496c9a232c00dc7ded72be15a2a25e; on main, full suite without a new failing test |
| Pin file, all 112 campaigns | cc3e56c7721b64d7ac028722e492948d9cafcd513e935c345924332617100106 |
| Pin file, first pair | 233fa4e645f6fc9a6b3cd20358c03fe48a3e320d9ccca9be25e0f4a467b2fcac; differs only in the admitted ids (2) and the audit fits (40) |
| Ordered manifest digests | all: dae7b632f757ccbd40d3c487299691a85b7bb85d5ab305c448392a71ee984f5d; first pair: 4512a9a6111decc05623370abbb248313bd139555a50b86f3e3495535c444f98 |
| Job, scripts, wrappers, inputs | 23 files, digests in `receipts.json`, field `deployed_sha256` |
| Run root, durable copy | `/var/tmp/pbc-20261217-30-a4` on deepthought2, `/work/dwong/pbc-20261216-19-a4/campaign-copy` |

Inputs of this case: this record, your ruling on v4, excerpts of the code for your five points and for the copy rule of section 6, the receipts, the first-pair pin file (compact copy, the pinned original lies beside it) and the design ruling. Full code is on main. The Coordinator fetched the deployed job, scripts, wrappers and pins from deepthought2 and compared digests: equal; the code checkout there is at the pinned commit without a local change; no output in the root. The base model's 13 files were hashed after the copy and equal the released deployment pins.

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

The audit plan needs 1,680 fits: ten at each of 56 starts and ten at each of 112 final configurations. An audit interrupted by the host may be repeated once from the beginning, with the same seeds, only if the fits left under 2,240 and the CPU seconds left under 4.3 hours cover the whole plan, so after at most 560 started fits. Later than that, or a second time, it is refused and the question comes to you. Only the complete audit is used. The interrupted one stays sealed and is compared by digest only.

Used so far under this stage: nothing. No service, campaign or audit fit has run on any real root. Before it, compute -17 ran both services once for 187 s (0.052 pair-hours) for the placement check; that is engineering and not part of these totals.

Storage: 110 MiB and 26,196 entries expected. Before every start and resume the root must have twice the remaining need in free bytes and in free entries.

## 6. Hardware, lease and the run limit

deepthought2, card 0 proposer, card 1 sidecar, one campaign at a time, both arms of a start on the same pair. The released `check_hardware` accepts only a record made by the running job while it holds one lock per card. The record at rest says `lease: false` and is refused. The wrapper keeps the locks until the job has ended. The lease binds our own jobs. It cannot bind other users, who hold memory on both cards; so free memory is checked before each start. The audit and its worker run on deepthought on the verified copy and need no card.

**The run root is on the local disk of deepthought2.** Since 16 Dec the shared file system `/work` at times cannot open files there (the NFS client of that host fails to start its recovery; deepthought is not affected). Everything that lay on `/work` (code, pins, inputs, base model, data cache, locks, output) therefore lies in `/var/tmp/pbc-20261217-30-a4`. After each finished pair the records are copied to `/work` through deepthought with a digest list on both sides. Gates in the job itself: no continuation before the copy of the first pair is verified; no resume with more than ten finished pairs without a verified copy; audit, publication list and summary check the complete list first and then read only the copy. No record is rewritten; absolute paths resolve through a link. Rehearsed, with one changed byte in the copy: the audit refuses. Prep checks 39 of 39 and the wrapper check passed on deepthought2 in this root. Copy root and link on deepthought are being prepared; the launch card requires them.

**The 600-second rule.** You accepted shared CPU affinity in principle, with a verified fail-closed deadline. The deadline is point 4 of section 3. The measured margin (longest run 4.68 s under shared load) is no longer an argument for it, only an expectation. A hit is never a training failure and never an outcome: the start is held and the batch halts until you decide.

## 7. First pair

As you accepted: the first pair of the drawn order, unchanged production conditions, technical checks without outcome values (both terminal records, digests, ledgers, counts, time). The pair stays in the pilot. If the checks pass, the batch goes on under the same approval. A resume keeps this boundary: it takes the phase as an argument, uses the pin file of that phase, and refuses the full phase unless both campaigns are COMPLETE and a continuation was started. Shown in one scripted run of the final code through the real scripts: 118 of 118 checks. It covers loss of a service in the second campaign, a limit hit, refused early full resume, continuation, an interrupted and one repeated audit, a refused second repeat, a lost proposer with its one retry, a rejected edit, a key without effect, a planted measurement mismatch, a surviving descendant, copy, audit and summary from a second root, one start audited with the real worker (30 of 30 fits), a summary without N, and a publication list without any outcome value.

Not shown before the launch: the new start script with the real models. It starts the same commands as compute -17 and checks the digest the A5 service reports. If it fails, no campaign has started; the time counts as pair-hours.

## 8. Closed A5 forecast file

On 16 Dec a worker opened a closed file of A5 forecasts because of a wrong path in the Coordinator's card. It holds forecasts, test proposals included, and no label or outcome. Nothing from it was used; the path is now forbidden; the manuscript discloses it (`sections/app_deviations.tex`, main 17f6f11a). Note: `reports/20261216-incident-predict-only-open.md`.

**Author decision, 16 Dec 2026:** closed as contained, not used, disclosed in the paper, and no obstacle to §4A. Words: `reports/20261216-author-a5-disposition/AUTHOR_WORDS.md`; PLAN row R1-B-A5-FORECAST-FILE-CLOSED. The file stays closed.

## 9. Analysis (frozen)

For each task the variance of the paired difference over eight starts from pairwise differences; equal-task RMS SD; upper 90 % allowance with Satterthwaite degrees of freedom; N by the noncentral t at two-sided 5 %, 80 % power and 0.20, at least 112 starts. Zero variance or fewer than two pairs in a task: DEGENERATE, no N. An unestimable deletion of one start: UNRELIABLE_VARIANCE, no N.

## 10. Stops

Design section 8. Also: more than 1 % fallback forecasts; any digest that differs; history or start files that differ between F and X before the first differing action; a missing audit seed; a run limit. Scientific failures stay in the record and are never retried.
