DRAFT, not submitted; TBD marks open items.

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
| **1** Pair integrity | Each arm's ledger must hold trials 1 to n without a gap, a controller row before each proposal, and the rows for execution and evidence. Two recorded cases have no execution question in the released loop (edit rejected before the worker; edit of a key without effect); they pass only with their recorded reason. A verify action and its verify evidence require each other. Training and split seeds of every run must equal the start seed, verify seeds the fixed formula (base + 10 × trial + repeat), exactly. A campaign that is shorter than its partner without a documented STOP and without an earlier different action halts | Planted: missing middle trial before a changed prefix, wrong worker seed inside the allowed range, missing verify evidence: STOP. Legitimate skip, verify, rejected edit, key without effect, documented early end: pass, all through the released loop (15 scripted pairs). TBD: the two Gemma ledgers at this commit |
| **2** Audit binding | When the audit ends, a seal with the digests of records, digest list, plan, constants and forecast publication is written and published **before** the summary. The summary entry point takes the seal only from a commit on the project remote, compares every input with it, and rebuilds each final configuration from the sealed campaign ledgers and keep records | Through the production entry point: final metric, delta and Y changed together with a new digest list: refused. Plan that contradicts the frozen incumbents: refused. Other constants, a seal known only locally: refused. Untouched: accepted (compute -30, 6 of 6) |
| **3** Search handshake | The handshake waits only until the original deadline. A child that does not confirm is killed and its end is confirmed; the call is charged and the batch stops | Planted: stalled and lost handshake: charged STOP, no survivor |
| **4** Pair-hours | Watchdog and a second, independent backstop run from a private copy on local disk. The watchdog ends job and services 600 s before the ceiling (its steps take at most 130 s) and never calls the stop script. The backstop kills every process of the allocation when the watchdog is lost, its heartbeat is 30 s old, or 300 s are left. Both use local state and `/proc` only; records go to the share afterwards, in a child with a time limit. What cannot be killed is reported as survivor and its time keeps counting | Planted: stalled shutdown, storage not available, frozen and killed watchdog during a hung call: 33 of 33 (compute -30). TBD: local interpreter, scan that hangs, old token |
| **5** Audit CPU | A fit starts only with 10 CPU-s left and only if the kernel limit could be set; the limit includes a 2 s guard. Measured CPU is charged in full, never clipped. If the accounting cannot be read three times in a row, the fit ends and the whole reservation is charged. A repeat needs the fits and 2 CPU-s per planned fit (3,360 s) for the whole plan, besides the rule of section 5 | Planted: small balance, parallel descendants, unreadable accounting, failing limit. Measured: 1.58 CPU-s per fit |

**Found by us since v4**, by an independent check of the new code (local -32), all before any launch:
- The first version of the pair check would have stopped clean pairs with a rejected edit. Fixed as in row 1.
- The limit on manager requests was tied to a method the harness does not call, so it never acted inside a campaign. The released cap of 80 per campaign did. Now every request is checked before it is sent and charged, failed attempts included.
- Run and request counts from the two records did not agree after a skip, a rejected edit, a verification or a lost proposer, so the one approved retry after a lost service would have been refused every time. They agree now; a lost proposer was played through.
- CPU accounting on macOS had the wrong time unit. Production runs on Linux, which was not affected.

Full suite at the pinned commit: 127 failed, 5,503 passed, 169 skipped, 56 errors; every failing test was failing before (known base list of 192, 9 of them pass now), none is new. Log sha256 07777515581bbe3c642a352ad3162b738688daa539c3a9ecf8b39412ab3f34f3.

Kept as you accepted: branch F and X, reduced X, first pair, centring, equal-task weights, deletion check, sizing rule, forecast publication before the first audit fit. Failures and superseded digests are listed in the receipts.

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
| Pin file, all 112 campaigns | fb6a8cff32d15d5e9035da41cf3640911e39a6221bdbea5dab7e88e0069c78a6 |
| Pin file, first pair | 05aa8773c2f5e56ef305e0aedc95e9c4951b7dbca4abc22106dfc4070c0e68f1; differs only in the admitted ids (2) and the audit fits (40) |
| Ordered manifest digests | all: cd7e6d5e90283b5cfec8776ab2e41ef3355da8daefdd29cfe3673db98823e00e; first pair: 4e679ce0c4fa28b4f20950df6f9f0f3f3b56805458c2de012f5913b2d85134fc |
| Launch wrapper, lease wrapper | d48c928153d417b78bcc02537d2238a6364d4d5cdc574e3cd4b3c49bb2659e1b, 409cd5882d20d9758a2d709ea1bcd3f2bea867c8866b36df90e9ff92c6300b26 |
| Job entry point, start check | 99f136e6308f64e59b4e8d6126a2158fe28343cfde252ebf69b6d6b8eeb7dc18, e1e1b2a40475bc339640c333d017870bc5d6ec54acc2db20d82ffa13144f9124 |
| Scripts: first pair, continuation, resume, publication | c4b6eaced7087f1f876bb18fc32084e4ba7dda37fae1a930a347522b5bc48e7d, b48817601fe3373ef866abf655fb2b7bb44611652f5a05be7785d25d4ed2a15d, 79ab1aeb9c6ae4807ba1091893d5d73411aa27f6f36e88af288b434604e72436, e469a9a0269369546c411b4801e54552d2f402e34d5770dc2f1ad9715277a979 |
| Scripts: audit, summary, watchdog | 2ed8ea37f7f97818ba23eb41fad021a7c8c559d23ed9568b55dde3a8e489af8c, a1ecb8e44def1da06276a88b5740300477d6cd53968ee7ec34143b8628c59203, 6009ff486bfa5644658a615194a4426b73378bd0aa69242997663bab36eac439 |
| Service start, service stop | 7458e43e89c5b96207cb42d0037eff0c7970277376d42b923f2e68e362dc9661, ee2d5550a93ff9194d2bf7e811130cb572127e329a01b6247504cd5141e16f85 |
| Run root, durable copy | `/var/tmp/pbc-20261217-30-a4` on deepthought2, `/work/dwong/pbc-20261216-19-a4/campaign-copy` |

Inputs of this case: this record, your ruling on v3, the finding on receipt 3, excerpts of pair check, search deadline, audit, summary and watchdog for your six points, the receipts (the Compute file with sha256 8bae8753c461933de82209bbe5d040583c0648bfb5b4eaeca2c90aaa0ac1032e, white space removed here for size), the first-pair pin file (compact copy; the pinned original lies beside it) and the design ruling. Full code is on main. The Coordinator compared the deployed files with main: all 165 files of `r1/c3` equal, pins, scripts, wrappers, roster, X and inputs equal to this table, no output in the root. Model files were not hashed again.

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

Used so far under this stage: nothing. No service, campaign or audit fit has run on the real root. Before it, compute -17 ran both services once for 187 s (0.052 pair-hours) for the placement check; that is engineering and not part of these totals.

Storage: 110 MiB and 26,196 entries expected. Before every start and resume the root must have twice the remaining need in free bytes and in free entries.

## 6. Hardware, lease and the run limit

deepthought2, card 0 proposer, card 1 sidecar, one campaign at a time, both arms of a start on the same pair. The released `check_hardware` accepts only a record made by the running job while it holds one lock per card. The record at rest says `lease: false` and is refused. The wrapper keeps the locks until the job has ended. The lease binds our own jobs. It cannot bind other users, who hold memory on both cards; so free memory is checked before each start. The audit and its worker run on deepthought, which shares the root and needs no card.

**The run root is now on the local disk of deepthought2.** Since 16 Dec the shared file system `/work` at times cannot open files there (the NFS client of that host fails to start its recovery; deepthought is not affected). Everything a running campaign opens therefore lies in `/var/tmp/pbc-20261217-30-a4`. After each finished pair the records are copied to `/work` through deepthought with a digest list on both sides; the first copy is verified before the continuation, and the audit reads only the complete verified copy. TBD: deployed digests and wrapper check on deepthought2.

**The 600-second rule.** You accepted shared CPU affinity in principle, with a verified fail-closed deadline. The deadline is point 4 of section 3. The measured margin (longest run 4.68 s under shared load) is no longer an argument for it, only an expectation. A hit is never a training failure and never an outcome: the start is held and the batch halts until you decide.

## 7. First pair

As you accepted: the first pair of the drawn order, unchanged production conditions, technical checks without outcome values (both terminal records, digests, ledgers, counts, time). The pair stays in the pilot. If the checks pass, the batch goes on under the same approval. A resume keeps this boundary: it takes the phase as an argument, uses the pin file of that phase, and refuses the full phase unless both campaigns are COMPLETE and a continuation was started. Shown in one scripted run of the final code through the real scripts: 96 of 96 checks. It covers loss of a service in the second campaign, a limit hit, refused early full resume, continuation, an interrupted and one repeated audit, a refused second repeat, a planted measurement mismatch, a surviving descendant, one start audited with the real worker (30 of 30 fits), a summary without N, and a publication list without any outcome value.

Not shown before the launch: the new start script with the real models. It starts the same commands as compute -17 and checks the digest the A5 service reports. If it fails, no campaign has started; the time counts as pair-hours.

## 8. Closed A5 forecast file

On 16 Dec a worker opened a closed file of A5 forecasts because of a wrong path in the Coordinator's card. It holds forecasts, test proposals included, and no label or outcome. Nothing from it was used; the path is now forbidden; the manuscript discloses it (`sections/app_deviations.tex`, main 17f6f11a). Note: `reports/20261216-incident-predict-only-open.md`.

**Author decision, 16 Dec 2026:** closed as contained, not used, disclosed in the paper, and no obstacle to §4A. Words: `reports/20261216-author-a5-disposition/AUTHOR_WORDS.md`; PLAN row R1-B-A5-FORECAST-FILE-CLOSED. The file stays closed.

## 9. Analysis (frozen)

For each task the variance of the paired difference over eight starts from pairwise differences; equal-task RMS SD; upper 90 % allowance with Satterthwaite degrees of freedom; N by the noncentral t at two-sided 5 %, 80 % power and 0.20, at least 112 starts. Zero variance or fewer than two pairs in a task: DEGENERATE, no N. An unestimable deletion of one start: UNRELIABLE_VARIANCE, no N.

## 10. Stops

Design section 8. Also: more than 1 % fallback forecasts; any digest that differs; history or start files that differ between F and X before the first differing action; a missing audit seed; a run limit. Scientific failures stay in the record and are never retried.
