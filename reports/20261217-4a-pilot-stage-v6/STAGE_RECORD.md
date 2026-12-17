# Paper B §4A · variance pilot F and X · stage record v6

Case 20261217-b-4a-variance-pilot-v6. Design v1.0, case 20261216-b-4a-matched-design-v1, accepted 16 Dec 2026. Supersedes v1 to v5, all REVISE; your v5 ruling kept the design and named seven points. Nothing is reserved or launched.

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

## 3. Your seven points on v5

| Point | What is in place | Evidence |
|---|---|---|
| **1** Pair completeness | Terminal counts of runs and requests, controller rows, ledger rows and the execution and request events are reconciled in both directions for each arm. A controller row beyond the last ledger trial halts. An arm without COMPLETE needs a documented STOP with class and error. Each executed trial must carry its worker seed | Planted: the same tail cut from both arms, controller rows beyond the ledger, undocumented short arm, missing worker seed: all passed before, STOP now. Legitimate skips, rejected edits and documented early ends: pass |
| **2** Audit identity | The summary takes the forecast list by commit and path from the project remote and compares its digest with the seal and its content with the ledgers of the copy. Each plan row must be the accepted attempt of its campaign and arm, derived from the frozen roster and pins and not from the plan. The start configuration must equal the frozen one. The set of rows must be complete | Planted: other forecast publication; arm directories of F and X exchanged with consistent digests; start of an arm that kept nothing replaced consistently in plan, digest and final row: all refused (1 of 6 checks right before, 7 of 7 after) |
| **3** Search deadline | Any exception of the parent in the handshake ends the child and its group, confirms the end and charges the call as a STOP, within the original deadline. A child that cannot send its acknowledgement ends before it works. The audit fit uses the same rule and waits without blocking | Planted for search and audit: exception in select, exception in read, closed pipe of the child: charged STOP, no survivor, no work done |
| **4** Pair-hours | Three answers: present, absent, unknown. A failed listing, or a living own process whose environment cannot be read, is unknown; it is scanned again within the reserve and never gives a clean end | Planted: worker detached after the last scan, watchdog lost, one failed listing, one unreadable environment: ended within the reserve, no false clean closure (3 of 8 before, 8 of 8 after) |
| **5** Request ceiling | Every send is checked and debited below the retry loop of the harness, before it leaves. At most 80 sends per campaign, within the batch ceiling. Sends made before a refused resend stand in the records | Planted: success after one lost reply: 2 debited, 2 recorded. Loss at the last available request: no further send, budget STOP, 2 charged, 2 in the records, reconciled, through a whole campaign. Real proposer client against a local stand-in server on deepthought2: 4 posts, 4 charged |
| **6** Audit CPU | Each fit and all its descendants run on one CPU, so a delayed poll cannot hide more CPU than wall time; a second wall-clock guard ends the group; descendants that end between samples are counted through the subreaper. One fixed limit of 8 CPU-s per fit serves as limit, as admission minimum and as bound of a repeat: 1,680 x 8 = 13,440 s, below 15,480 s (4.3 h) | Planted on Linux: monitor delayed 1.5 s with four descendants at a limit of 0.5 CPU-s: 0.5 charged, no survivor. Room below the limit: see "audit host" |
| **7** Copies | The list must equal an inventory made from the source: every attempt of every arm, failed ones included, with ledgers, terminal record, manifest and pair check. Count and digest of the inventory stand in the receipt and are checked on both sides. Records that change later (lease, services, start checks) have a list of their own. A receipt is valid only while the records of its pair are unchanged | Planted: list without a failed attempt, without one ledger, empty, each with a matching receipt: refused (6 of 17 before, 17 of 17 after) |

**What point 6 changes.** Until v5 a fit could start with 10 CPU-s left and a repeat needed 2 CPU-s per fit. Both are 8 now. A repeat is thus possible only if at most 2,040 CPU-s were used by the interrupted audit (about 1,290 fits at the measured mean, so the fit count of 560 still binds first). A fit that reaches 8 CPU-s stops the audit and is never an outcome.

**Audit host.** One such fit costs the whole audit, so we measured how near real configurations come. On deepthought, where v5 placed the audit, the finally kept configurations of 72 earlier campaigns (D.3b, digits and tabular) took a median of 2.8 and 2.3 CPU-s and at most 6.2; nine of the slowest over ten seeds at most 7.2. That is too near. The same audit function on deepthought2 needs 1.9 CPU-s for the slowest of these settings (1,024 units, 500 iterations, batch 16), 3.8 for 4,096 units and 1,000 iterations, and about 0.8 for the start configuration of each of the seven tasks. The audit therefore runs on deepthought2 from the run root, whose record list is verified first, and is then copied. Only seconds were recorded. This is a timing expectation, not a proof: proposals have no upper bound on units or iterations.

**Found by us since v5, before any launch:**
- **The controller could not have reached the proposer.** Its interpreter lacked the client packages (langgraph, langchain-openai); the first proposal would have ended in an import error. All rehearsals had replaced the proposer manager by a scripted one. The packages now stand in a folder of their own with the versions of the released worker environment, pinned in the wrapper check, for the controller only; the A5 service keeps its environment. Replayed before and after: before, the import error; after, one F and one X campaign with the real manager, client and worker complete, 41 posts at the stand-in server (one HTTP 500) = 41 charged = 41 recorded, pair check passed.
- A refused resend left the sends already made without an event, so charges and records would have disagreed. Fixed and tested as in row 5.
- **A rejected or unparseable first proposal ended the batch.** The snapshot hook expected a state that such a trial never has. With a language model as proposer this can happen at any start. The state before the trial is now taken at the rejection. On later trials the hook had reused the state of the trial before; also corrected.
- A legal stop by the controller ended as a STOP and not as COMPLETE, and the pair check refused the shorter arm. It is now a documented end; the returned incumbent is audited, as your design asks.
- **The worker wrote every metric to the error stream**, so campaign scores and audit values would have appeared on the operator's terminal. The job entry now silences these messages for all modes; a planted check looks for them in every output and log.
- If a campaign has a transport retry and also uses all its 80 calls, it now ends as a budget STOP and not at the normal request cap. Then the batch stops and there is no N. Expected mean is about 26 calls, so we accept this and do not raise the cap.

**Code.** The pin moves from 3c7628f38 to 137dadabd. Besides the points above it holds the three-arm pair check, pins of the first start, a planned-audit field and corrections of the confirmation analysis (local -33), and the training-exposure map (local -29). Those serve the confirmation; none changes an arm, a seed or a constant of the pilot. Pilot and confirmation run one version.

Full suite of the last code change (b2fe163a2, the second parent of the pin, whose tree differs from the pin only by the Paper C exact-control module with its test and a T1 report, which nothing here imports): 127 failed, 5,551 passed, 174 skipped, 56 errors; the 183 failing ids equal those of the run before the change, none is new. Log sha256 7d833d219f1dc56d14889d913c7c0b1e13799799509b4b989d56c32a8d733512. On the merge 236 tests of this study pass, 5 skipped. The last three findings and the corrections come from an independent attack on the merged code by another worker (local -40, 18 planted tests).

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
| Code on main | 137dadabdb5e2ea91712a35143f444ee1f440932; on main, full suite without a new failing test |
| Pin file, all 112 campaigns | 63833d1908d5b05cd03f6926c3aa6189c34ab782af581f790ed8ba3762129580 |
| Pin file, first pair | ce92e7518dd8cdb10907bc7514dbdfc875eea952642963d3e95770a4228751a6; differs only in the admitted ids (2) and the audit fits (40) |
| Ordered manifest digests | all: 0e52963aabb2a7c5a51d5840ebec5ff19bddeafbf4b8bb249d4cdcb188551b22; first pair: 143897f4e93abcf269ef6746c67dee10110cbda872ce9d48f56e045126eeb266 |
| Job, scripts, wrappers, inputs | 24 files, digests in `receipts.json`, field `deployed_sha256` |
| Run root, durable copy | `/var/tmp/pbc-20261217-39-a4` on deepthought2, `/work/dwong/pbc-20261217-39-a4/campaign-copy` |

Inputs of this case: this record, your ruling on v5, excerpts of the code for your seven points, the receipts, the first-pair pin file (compact copy, the pinned original lies beside it) and the design ruling. Full code is on main. The Coordinator fetched the deployed job, scripts, wrappers and pins from deepthought2 and compared digests: equal; the code checkout there is at the pinned commit without a local change; no output in the root. The base model's 13 files were hashed after the copy and equal the released deployment pins.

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

**The 600-second rule.** You accepted shared CPU affinity in principle, with a verified fail-closed deadline. The deadline is point 3 of section 3. The measured margin (longest run 4.68 s under shared load) is no longer an argument for it, only an expectation. A hit is never a training failure and never an outcome: the start is held and the batch halts until you decide.

## 7. First pair

As you accepted: the first pair of the drawn order, unchanged production conditions, technical checks without outcome values (both terminal records, digests, ledgers, counts, time). The pair stays in the pilot. If the checks pass, the batch goes on under the same approval. A resume keeps this boundary: it takes the phase as an argument, uses the pin file of that phase, and refuses the full phase unless both campaigns are COMPLETE and a continuation was started. Shown in one scripted run of the final code through the real scripts: 125 of 125, on deepthought2 with the pinned commit (result fea10b8dd6a9ae7c…). It covers loss of a service in the second campaign, a limit hit, refused early full resume, continuation, an interrupted and one repeated audit, a refused second repeat, a lost proposer with its one retry, a rejected edit, a key without effect, a planted measurement mismatch, a surviving descendant, copy, audit and summary from a second root, one start audited with the real worker (30 of 30 fits), a summary without N, and a publication list without any outcome value.

Three runs were added on deepthought2 (`receipts.json`). (a) First proposal rejected or unparseable, F and X, and a controller stop in one arm: 13 of 13; all campaigns COMPLETE, pair checks pass, the stopped campaign is in the audit plan. (b) One pair and one audited start with the real worker, then seal, summary and copy to deepthought with equal digest lists: 10 of 10, no metric in any output or log outside the sealed job folders, which hold the worker records by design. (c) The same audit start with the former job file: the check finds 30 metric lines, so it can fail.

**Replaced in these runs.** Everywhere: the two models (a local stand-in server, a sidecar with a fake loader) and `nvidia-smi`. In the scripted run also the worker of the campaigns, the audit runner except for one start, and the manager in 4 of 9 campaigns. In (a) the worker and the stop decision. Real in (b): worker, manager, client, audit runner and all scripts.

**Failed service start.** One test run stopped in the start script: the second of two local guards was not ready within 30 s, shortly after a large copy on the same disk; the likely reason is slow writes, not proven. No service was up and no campaign began, but the first guard's start record stayed open and would go on counting hours. Rule: run the stop script, which closes the record (shown on a copy of that root), keep both records, count the time as pair-hours, start again. This is a start of services, not a campaign attempt or retry. After a second failure in a row the Coordinator looks for the cause first.

Not shown before the launch: the new start script with the real models. It starts the same commands as compute -17 and checks the digest the A5 service reports. If it fails, no campaign has started; the time counts as pair-hours.

## 8. Closed A5 forecast file

On 16 Dec a worker opened a closed file of A5 forecasts because of a wrong path in the Coordinator's card. It holds forecasts, test proposals included, and no label or outcome. Nothing from it was used; the path is now forbidden; the manuscript discloses it (`sections/app_deviations.tex`, main 17f6f11a). Note: `reports/20261216-incident-predict-only-open.md`.

**Author decision, 16 Dec 2026:** closed as contained, not used, disclosed in the paper, and no obstacle to §4A. Words: `reports/20261216-author-a5-disposition/AUTHOR_WORDS.md`; PLAN row R1-B-A5-FORECAST-FILE-CLOSED. The file stays closed.

## 9. Analysis (frozen)

For each task the variance of the paired difference over eight starts from pairwise differences; equal-task RMS SD; upper 90 % allowance with Satterthwaite degrees of freedom; N by the noncentral t at two-sided 5 %, 80 % power and 0.20, at least 112 starts. Zero variance or fewer than two pairs in a task: DEGENERATE, no N. An unestimable deletion of one start: UNRELIABLE_VARIANCE, no N.

## 10. Stops

Design section 8. Also: more than 1 % fallback forecasts; any digest that differs; history or start files that differ between F and X before the first differing action; a missing audit seed; a run limit. Scientific failures stay in the record and are never retried.
