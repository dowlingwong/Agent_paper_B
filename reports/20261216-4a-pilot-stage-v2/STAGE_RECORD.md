# Paper B §4A · variance pilot F and X · stage record v2 (16 Dec 2026)

Case 20261216-b-4a-variance-pilot-v2. Design v1.0, case 20261216-b-4a-matched-design-v1, accepted 16 Dec 2026. Supersedes v1 (request digest 322d4ecaa9e3…, REVISE). Nothing is reserved or launched.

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

## 3. Your rulings on v1, point by point

| Your point | What is in place | Evidence |
|---|---|---|
| **4a** F with the released 12-logit temperature | accepted by you; temperature bound through the deployment digest; bin 0 recorded for every decision; scaling disclosed in the paper. We claim no decision equivalence from the 64 development examples | deployment a27ed3f1…; manuscript 3476f259 |
| **4b** X from the pre-action ledger | training-only provenance: 757 rows, 42 starts, recomputed row digest 7fc2ad8b… equals the fit receipt, no forbidden path opened. Budget index strictly increasing in 144 of 144 campaigns. X unchanged when the edit, its options or the prompt history change: 757 of 757 rows, 27 of 27 truncated ones included | compute -17 |
| **8** Two-campaign boundary | the first pin file admits exactly two campaign ids. Driver start, failure, acknowledgment and resume all stop there | local -17, -18 |
| A/A restoration and isolation before exposure | A/A: two fresh scripted campaigns per task equal in start files, inputs, configurations, ledgers and restored files, 7 of 7 tasks, every discard restored. Ten repeats per task on a fixed core set: equal decisions, longest run 4.68 s under shared load | compute -17 |
| **11** Run limit | a search run that reaches 600 s raises at once, before its result can reach a decision. The attempt ends as infrastructure stop; spending and partial records stay. No scan after the fact | local -17, -18 |
| 600 s only under exclusive use | **not met in the strict sense.** No exclusive CPU allocation exists on this host. Section 6 gives the substitute | section 6 |
| Training divergence | charged, not promoted, campaign goes on. Campaigns that end early are audited at their last kept configuration; incomplete or divergent audits are missing | local -18 |
| Generic acknowledgments | cannot release a scientific STOP. A STOP without a class counts as scientific and needs your decision, bound to the digest of its terminal record | local -18 |
| Bindings | before launch: X model, donor counts, folds, seed registry as path and digest, hashed at each campaign start. After each campaign: digests of the sealed forecast ledger and the shadow file. Audit plan and audit runner hash all of them again before the first fit | local -18 |
| Lease, placement, model source | section 6 | compute -17, -19, -20 |
| Reconcile every arm | the summary requires the roster. An absent start, arm or audit seed is reported by task, arm and reason code | local -17, -18 |
| Suppress N | any status other than OK gives no N, no planning SD and no sensitivity value | local -18 |
| Weights, centring, sensitivity | equal task weights; pairwise differences between starts, so no mean is computed; sensitivity without sign: largest and smallest task variance, planning SD without one task and without one start | local -17 |
| Outcome-blind events | records hold reason codes and exception classes; texts go to a private file that nobody opens before the confirmation | local -18 |
| Ceilings | section 5. The guard reserves the largest possible next operation before each run, request and audit fit | local -18 |
| 224 runs and 896 requests | section 5 | |
| Retry | one per campaign, only for a lost service or transport, with the cause named, the launcher's job id and spending confirmed by two independent counts | local -18 |
| CPU admission retry | in force for audit admissions within its 15-minute bound: measured zero exposure and enough remaining budget, otherwise refused. It cannot be combined with a campaign retry | local -18 |
| Closed A5 file | section 8 | author |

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
| Code on main | 974f215c081b0fa46dbe215d45f17586ca9c52ef |
| Pin file, all 112 campaigns | 2536f12fb2e40a455228b543525bb74490d6fb55f812c8c9aa51a1ea04f0ecb3 |
| Pin file, first pair | 26ed4d2cae12cad5ce384907f9f45e9fd1f545b69dd5ce5904659c95b57208a3; differs only in the admitted ids (2) and the audit fits (40) |
| Ordered manifest digests | all: 936b8e0d4c9400154e093da66cf35f2bb626bc6a737dce7cc12f578bb9536c89; first pair: 49cf44e5f52004b45bf17a5c1d79d5ba9799bd16b6644c7aba15324ce0039262 |
| Launch wrapper, lease wrapper | d48c928153d417b78bcc02537d2238a6364d4d5cdc574e3cd4b3c49bb2659e1b, 9e00c86d6727c6c16a82169f113f9384456339de4176374b256ee7ffbcb8a201 |
| Job entry point, start check | fddc8580b529a06bfe3e6b6249a2b3f397ca65f945998d237443e1c4fd3151fe, e1e1b2a40475bc339640c333d017870bc5d6ec54acc2db20d82ffa13144f9124 |
| Scripts: first pair, continuation, resume, audit, summary, publication | c4b6eace…, b4881760…, 79ab1aeb…, 115ea1c2…, 72b38578…, e469a9a0…; full digests in reports compute -21 and -22 |
| Output root | `/work/dwong/pbc-20261216-19-a4` |

Inputs of this case: the first-pair pin file (the two pin files differ only in the admitted ids and the audit fits), the summary program, excerpts of runner and batch for limits, stops, bindings and retry, and the evidence of compute -17 and -22. Full code is on main.

Campaign: 20 charged runs, 80 manager requests, two verify runs. Both arms run the released controller; only the forecast source differs.

## 5. Budget

| | First attempts | Retries | Hard total |
|---|---:|---:|---:|
| Pair-hours (two L40S) | 25.1 | 2.5 | 27.6 |
| Charged runs | 2,240 | 224 | 2,464 |
| Manager requests | 8,960 | 896 | 9,856 |
| Audit fits | 2,240 | none | 2,240 |
| Audit CPU-hours | 4.3 | within the 4.3 | 4.3 |

The 224 runs and 896 requests are the retry column, at most 10 % of the first attempts. They are part of the requested total, not an addition to it. Central expectation: 7.9 pair-hours and 1.84 audit CPU-hours. At a limit the batch stops and reports.

An audit interrupted by the host may be repeated once from the beginning, with the same seeds, inside the same 4.3 CPU-hours; the CPU time already used counts. Only the complete audit is used. The interrupted one stays sealed and is compared by digest only.

Storage: 110 MiB and 26,196 entries expected. Before every start and resume the root must have twice the remaining need in free bytes and in free entries.

## 6. Hardware, lease and the run limit

deepthought2, card 0 proposer, card 1 sidecar, one campaign at a time, both arms of a start on the same pair. The released `check_hardware` accepts only a record made by the running job while it holds one lock per card. The record at rest says `lease: false` and is refused. The wrapper keeps the locks until the job has ended. The lease binds our own jobs. It cannot bind other users, who hold memory on both cards; so free memory is checked before each start.

**The 600-second rule.** You asked for exclusive use. We cannot reserve cores on this host. Substitute: a fixed set of cores, the measured margin (longest run 4.68 s with other load on the same cores, 128 times below the limit), and the direction of the rule: a hit is never a training failure and never an outcome. It ends the attempt as infrastructure stop, the start is held and the batch halts. Contention can therefore cost a campaign, but cannot change a decision in silence. **Question: does this meet the purpose of your condition for the pilot?**

## 7. First pair

As you accepted: the first pair of the drawn order, unchanged production conditions, technical checks without outcome values (both terminal records, digests, ledgers, counts, time). The pair stays in the pilot. If the checks pass, the batch goes on under the same approval. A resume keeps this boundary: it takes the phase as an argument, uses the pin file of that phase, and refuses the full phase unless both campaigns are COMPLETE and a continuation was started. Shown in one scripted run through the real scripts (two starts, loss of a service in the second campaign, resume, refused early full resume, continuation, audit, summary without N, publication list without any outcome value): 37 of 37 checks.

## 8. Closed A5 forecast file

On 16 Dec a worker opened a closed file of A5 forecasts because of a wrong path in the Coordinator's card. It holds forecasts, test proposals included, and no label or outcome. Nothing from it was used; the path is now forbidden; the manuscript will disclose it. Note: `reports/20261216-incident-predict-only-open.md`. The author was asked on 16 Dec to close it as contained, not used, disclosed in the paper, and as no obstacle to this stage. **The answer is open.** No service and no campaign starts before that decision stands in a PLAN row; an ACCEPT of yours is under this condition, and a different answer comes back to you.

## 9. Analysis (frozen)

For each task the variance of the paired difference over eight starts from pairwise differences; equal-task RMS SD; upper 90 % allowance with Satterthwaite degrees of freedom; N by the noncentral t at two-sided 5 %, 80 % power and 0.20, at least 112 starts. Zero variance or fewer than two pairs in a task: DEGENERATE, no N.

## 10. Stops

Design section 8. Also: more than 1 % fallback forecasts; any digest that differs; history or start files that differ between F and X before the first differing action; a missing audit seed; a run limit. Scientific failures stay in the record and are never retried.
