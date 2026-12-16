# Paper B §4A · variance pilot F and X · stage record v3

Case 20261216-b-4a-variance-pilot-v3. Design v1.0, case 20261216-b-4a-matched-design-v1, accepted 16 Dec 2026. Supersedes v2 (request digest b429f00610cf…, REVISE) and v1 (322d4ecaa9e3…, REVISE). Nothing is reserved or launched.

## 1. Operation and what this approval covers

Under R1-BC-STAGE-SCOPE (author, 16 Dec 2026) one ACCEPT and one PLAN row cover the steps in this table and no others.

| Step | Content | Done by |
|---|---|---|
| Run | 56 new starts, 8 per task, seven T0 tasks, arms F and X: 112 campaigns; first pair as production check (section 7) | Compute |
| Audit | ten paired seeds per start, at the start configuration and at both final configurations | Compute |
| Read and analyse | the blinded summary only: centred variance, failure, missingness and support counts, N for the confirmation | Coordinator, then one Science verdict |
| Publish | stage record, pins, receipts, digests of the campaign and ledger records, the blinded summary, costs, all failures | Coordinator |
| Stays sealed | every campaign outcome and audit value, per campaign, per arm and as a mean, sign or interval of F − X | until the confirmation is complete, then by its own stage |

Purpose: size the confirmation. Pilot starts never enter it. The prediction to be confirmed later is a positive equal-task mean F − X.

## 2. Branch

Donor support fails by counts alone: fine map 10 of 24 reachable cells and 14 of 44 held-out lookups; collapsed map 4 of 12 and 6 of 27. So M is omitted and the contrast is F − X. The dropped-line count is missing on 757 of 757 training rows, so X is reduced on all tasks. T is omitted. F − X is the value of deploying Kev over a history-only predictor. It cannot isolate edit alignment inside Kev.

## 3. Your six points on v2

| Point | What is in place | Evidence |
|---|---|---|
| **1** Arms reconciled once | N needs 112 verified arms and 56 complete pairs, eight per task. Verified means: audit seeds present and equal, start and final configuration digests present and valid, start digest equal to the start record, ten audited differences complete, Y recomputed from them and the fixed task sigma. A missing digest has its own code and never matches. Divergent audits are refused. Valid plus missing arms must give 112 | local -20, planted cases: no `audit_seeds`, both digests missing, Y changed |
| **2** Reliability of the variance | any deletion of one start that leaves a zero, non-finite or uncomputable variance gives `UNRELIABLE_VARIANCE`: no N, no planning SD, no sensitivity. No further threshold | local -20, planted: seven equal differences and one large loss |
| **3** Failure fields | closed list of codes, anything else is `other` | local -20, sentinel in status and error texts absent from the output |
| **4** Search deadline | the wrapper runs each call of both worker methods in its own process group and measures 600 s itself. Late success, late exception and a hanging call all end as limit hit; the group is killed. No message text and no worker attribute is used. The batch halts at once, charges and partial records stay, no acknowledgment and no retry pass it. Divergence stays charged and unpromoted; early valid incumbents are audited | local -20; scripted run: the hit halts the batch (`SCIENCE_STOP`); a rerun with the acknowledgment of exactly that record stays halted, no attempt |
| **5** Audit work and pair-hours | the plan has 1,680 fits (shared start fits), ceiling 2,240. Fits are counted before they start, so interrupted ones count. A repeat is admitted only if the remaining fits and CPU seconds cover it. An unknown CPU use after a hard kill is a refusal. The zero-exposure CPU admission retry is a separate case. Pair-hours are the wall clock of the two cards, service time, waits, setup and cleanup included, over all jobs on the root; a deadline from the remainder ends the batch. No run starts unless open start records of both services exist and name living processes; the start script writes them before a model loads. The CPU bound of a repeated audit is computed from the interrupted one, not chosen by hand | local -20, -21; compute -23, -24; scripted run: hours of earlier jobs carried (0.0018, 0.0039, 0.0064 h); used root without the value refused; interrupted audit with 1 fit: repeat refused at 59 of 60 fits, admitted at 60 of 60; hard kill without CPU record refused |
| **6** Receipts | eight compact receipts with command and digest. The digests of all forecast ledgers are published in a commit on GitHub before the first audit fit; the audit fetches that commit and refuses without it | compute -23, -24, `receipts.json` 9433a791795484db17e9495b6240f62b73777b7baf07156797e51da3c4a45d3c |

Kept as you accepted: branch F and X, reduced X, first pair, centring, equal-task weights, sizing rule, fixed core set in principle. Failures and superseded digests of v1 and v2 are listed in the receipts.

## 4. Pins

| Item | Pin |
|---|---|
| F | released A5 service, deployment a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e |
| X | reduced context model cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d |
| Donor counts, folds | 73b81bbf… (full digest in the pin file), 88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984 |
| Seed roster | file 499f677f097167d2e941c700576ca9bc545fd0d41ceeffd267e2d22a39ecfbfb, canonical 7bf45ec34788bc70fd566bc29f7f6ac0d2467316438a2c2db7405de8d6585b79; 110 registries, no collision |
| Proposer | Gemma 4 31B-it GGUF 2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75; llama-server 1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609 |
| Constants | G2 4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93 |
| Harness | 9bb416805175149eb87b71f28d77530572aa4bce |
| Code on main | 361e406289eaf037c19d4c19814df537312ee610 |
| Pin file, all 112 campaigns | a4206b9c3b194b7edb226b1a975c697a451762089ac871817293532ca11926be |
| Pin file, first pair | 6d3c2e75cccb740fd5a1bbff28552d73d140ef369ae6730cc67008f61479ad90; differs only in the admitted ids (2) and the audit fits (40) |
| Ordered manifest digests | all: 4ea91be788b2641c9c0c0d3dffc24becf43e977a232a10bf8f3eb7c3f761e4c3; first pair: 7293965fb6b8d2d6eb90fbef24ca2d7540a60dc048cd4496e03875703c379b10 |
| Launch wrapper, lease wrapper | d48c928153d417b78bcc02537d2238a6364d4d5cdc574e3cd4b3c49bb2659e1b, 409cd5882d20d9758a2d709ea1bcd3f2bea867c8866b36df90e9ff92c6300b26 |
| Job entry point, start check | fb98178e8ae559508b3b574001fd4fe0444358e0621b3372a3c2575f257e793d, e1e1b2a40475bc339640c333d017870bc5d6ec54acc2db20d82ffa13144f9124 |
| Scripts: first pair, continuation, resume, audit, summary, publication | c4b6eace…, b4881760…, 79ab1aeb…, de4fc433…, 72b38578…, e469a9a0…; full digests in reports compute -21 to -24 |
| Service start, service stop | 0ff377f4f55345adc4d024663dff3ccb98446d5269bb7fd6234395f3fd9a1f95, 48b84e6b7b3ea928cba12d51fe06cb3c34a7c0fa742e0940512d2edd682b7435 |
| Output root | `/work/dwong/pbc-20261216-19-a4` |

Inputs of this case: this record, your ruling on v2, the design ruling, the summary program, excerpts of runner, batch, audit and job script for points 4 and 5, the eight receipts and the first-pair pin file. Full code is on main.

Campaign: 20 charged runs, 80 manager requests, two verify runs. Both arms run the released controller; only the forecast source differs.

## 5. Budget

| | First attempts | Retries | Hard total |
|---|---:|---:|---:|
| Pair-hours (two L40S) | 25.1 | 2.5 | 27.6 |
| Charged runs | 2,240 | 224 | 2,464 |
| Manager requests | 8,960 | 896 | 9,856 |
| Audit fits | 2,240 | none | 2,240 |
| Audit CPU-hours | 4.3 | within the 4.3 | 4.3 |

The 224 runs and 896 requests are the retry column, at most 10 % of the first attempts. They are part of the requested total, not an addition to it. Central expectation: about 10 pair-hours (compute -25, 321.6 s per campaign from L40S token rates; v2 said 7.9) and 1.84 audit CPU-hours. If every campaign used all 80 requests, 112 campaigns would need about 30.6 hours; the ceiling is not raised for that. At a limit the batch stops and reports, and an incomplete pilot gives no N.

The audit plan needs 1,680 fits: ten at each of 56 starts and ten at each of 112 final configurations. An audit interrupted by the host may be repeated once from the beginning, with the same seeds, only if the fits left under 2,240 and the CPU seconds left under 4.3 hours cover the whole plan. So it can be repeated after at most 560 started fits; later than that the batch stops and the question comes to you. Only the complete audit is used. The interrupted one stays sealed and is compared by digest only.

Used so far under this stage: nothing. Before it, compute -17 ran both services once for 187 s (0.052 pair-hours) for the placement check; that is engineering and not part of these totals.

Storage: 110 MiB and 26,196 entries expected. Before every start and resume the root must have twice the remaining need in free bytes and in free entries.

## 6. Hardware, lease and the run limit

deepthought2, card 0 proposer, card 1 sidecar, one campaign at a time, both arms of a start on the same pair. The released `check_hardware` accepts only a record made by the running job while it holds one lock per card. The record at rest says `lease: false` and is refused. The wrapper keeps the locks until the job has ended. The lease binds our own jobs. It cannot bind other users, who hold memory on both cards; so free memory is checked before each start.

**The 600-second rule.** You accepted shared CPU affinity in principle, with a verified fail-closed deadline. The deadline is point 4 of section 3. The measured margin (longest run 4.68 s under shared load) is no longer an argument for it, only an expectation. A hit is never a training failure and never an outcome: the start is held and the batch halts until you decide.

## 7. First pair

As you accepted: the first pair of the drawn order, unchanged production conditions, technical checks without outcome values (both terminal records, digests, ledgers, counts, time). The pair stays in the pilot. If the checks pass, the batch goes on under the same approval. A resume keeps this boundary: it takes the phase as an argument, uses the pin file of that phase, and refuses the full phase unless both campaigns are COMPLETE and a continuation was started. Shown in one scripted run through the real scripts (two starts, loss of a service in the second campaign, a limit hit, an interrupted audit, resume, refused early full resume, continuation, audit, summary without N, publication list without any outcome value): 82 of 82 checks.

Not shown before the launch: the new start script with the real models. It starts the same commands as compute -17 and checks the digest the A5 service reports. If it fails, no campaign has started; the time counts as pair-hours.

## 8. Closed A5 forecast file

On 16 Dec a worker opened a closed file of A5 forecasts because of a wrong path in the Coordinator's card. It holds forecasts, test proposals included, and no label or outcome. Nothing from it was used; the path is now forbidden; the manuscript discloses it (`sections/app_deviations.tex`, main 17f6f11a). Note: `reports/20261216-incident-predict-only-open.md`.

**Author decision, 16 Dec 2026:** closed as contained, not used, disclosed in the paper, and no obstacle to §4A. Words: `reports/20261216-author-a5-disposition/AUTHOR_WORDS.md`; PLAN row R1-B-A5-FORECAST-FILE-CLOSED. The file stays closed.

## 9. Analysis (frozen)

For each task the variance of the paired difference over eight starts from pairwise differences; equal-task RMS SD; upper 90 % allowance with Satterthwaite degrees of freedom; N by the noncentral t at two-sided 5 %, 80 % power and 0.20, at least 112 starts. Zero variance or fewer than two pairs in a task: DEGENERATE, no N. An unestimable deletion of one start: UNRELIABLE_VARIANCE, no N.

## 10. Stops

Design section 8. Also: more than 1 % fallback forecasts; any digest that differs; history or start files that differ between F and X before the first differing action; a missing audit seed; a run limit. Scientific failures stay in the record and are never retried.
