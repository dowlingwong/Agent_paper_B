# Paper B §4A · variance pilot F and X · stage record, DRAFT (not submitted, nothing authorized)

Design: v1.0, accepted 16 Dec 2026 (`reports/20261216-4a-design-ruling.md`). Fields marked [ ] wait for compute/20261216-16. The code is published. Nothing is reserved or launched by this draft.

## 1. Operation asked for

One bounded batch: 56 new starts (8 per task, seven T0 tasks), arms F and X, 112 campaigns, then the terminal audits. Purpose: the within-task variance of the paired difference, failure counts and support counts for sizing the confirmation. The report contains centred variance summaries only. **No mean difference, sign or interval is computed or shown**, per design §6. Pilot starts never enter the confirmation.

## 2. Branch (settled by counts, no outcome used)

Donor support fails on the fine map (10 of 24 reachable cells, 14 of 44 held-out lookups) and on the collapsed map (4 of 12, 6 of 27). M is omitted, the primary contrast is F − X. The masked dropped-line count is missing on 757 of 757 training rows, so X is reduced for all tasks. T is omitted in the pilot. F − X measures the value of deploying Kev over a history-only predictor; it cannot isolate alignment inside Kev.

## 3. Policies and pins

| Item | Pin |
|---|---|
| F forecast | released A5 service, deployment digest a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e, checkpoint 868413fa… |
| X forecast | reduced context model cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d, fitted once on 757 rows, 42 starts |
| Proposer | Gemma 4 31B-it GGUF 2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75; rev-7 llama-server 1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609 |
| Constants | G2 file 4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93 |
| Caps | 20 charged runs, 80 manager requests, two verify runs, verify seed base 20000 |
| Code / harness | `afc57eb864c4094bb3720108ce88e0e91034c329` (on main; matched suite 187 = 187, 0 new) / 9bb416805175149eb87b71f28d77530572aa4bce |
| Batch driver | `r1/c3/a4_pilot_batch.py` f30b15dd8564cd82b59feaaedefdb7a738be7fa0205fa522ba73cabb0ecfc10c |
| Campaign runner | `r1/c3/a4_campaign_runner.py` 444a74f1198b31538bd5e1a22b8321919337841daa6e96e8680cb50b5deaa7ed |
| Audit plan, audit runner | `r1/c3/a4_audit_plan.py` 6e2d4c1ce509e9323abaf5677d5d8f12ddefe1b05bae49bc844dce3940dbc9a7; `r1/c3/a4_audit_runner.py` 417b55e0481fc3a9651f99ea3ca78604e4abfa86477a1cb81bb05a1d579ac10d |
| Blinded summary | `r1/c3/a4_variance_summary.py` 1ae2c414f07e36348a39c2f838c9121ba9a39ced1b2e3a6bce8c35a97e3198bc |
| Worker environment | `/ceph/dwong/r1_prepare_20261025/venv`: Python 3.13.15, scikit-learn 1.8.0, NumPy 2.4.4, pandas 3.0.3, SciPy 1.17.1; seven-task reproduction of the published noise runs [result from compute -16]; launch wrapper [digest] |
| Pin files, observed record, 112 manifests | [digests from compute -16; the packet of compute -15 was returned: its worker would have run scikit-learn 1.5.1] |

Both arms run the released controller and the released campaign path. Only the forecast source differs.

## 4. Two points Science must decide

**4a. Calibration of F.** The design says: temperature once on the conditional forecast of the 11 bins, bin 0 preserved. The released service applies it to all 12 logits. The conditional forecast is identical; only bin 0 differs, and with it the factor (1 − bin 0) in the execution value. Evidence (`coord/compute` 050604c40, recomputed by the Coordinator): on the first 64 development inputs, four tasks, bin 0 has median 0.0002 and maximum 0.0034; no execution decision changes when it is set to zero.
Proposal: F is the released service without change, because it is the policy that D.3b measured. Bin 0 is recorded for every decision. The deviation is disclosed in the paper (manuscript main 3476f259).

**4b. History source of X.** The prompt drops old history lines when a proposal is long, so X reads its history from the pre-action ledger and stays independent of the current edit. The fit used the same rule. On the 730 training rows with a complete prompt history the two sources agree on 730; the other 27 are the truncated rows.

## 5. Seeds (proposed, not reserved)

Starts 11,000,001–11,000,056, eight per task, the same start and data split for F and X. Audits: ten paired seeds per start, shared by both arms and the start configuration, 11,200,001–11,200,560. Confirmation starts 11,100,001–11,100,427 stay unused. Arm order balanced four to four within task, drawn from the fixed seed 20261216. Roster digest 7bf45ec34788bc70fd566bc29f7f6ac0d2467316438a2c2db7405de8d6585b79, rebuilt by the Coordinator; no collision with 110 published registry entries. The first proposal (3,000,001 on) overlapped a Paper C claim and was dropped.

## 6. Hardware and cost (measured, `coord/compute` 8bbe73f39)

deepthought2, L40S 0 proposer and L40S 1 sidecar, one campaign at a time, both arms of a start on the same pair.

| | Central | Bounded (80 calls, 95th percentile prompts) |
|---|---:|---:|
| 112 campaigns, pair-hours | 7.9 | 25.1 |
| Audit, CPU-hours | 4.3 | 1.84 measured at the slowest task mean of the released audit; the planning value 4.3 is kept as the limit [confirm in the corrected environment] |

Requested limit: 25.1 pair-hours for first attempts plus 2.5 for infrastructure retries, at most one retry per campaign. Worker at most 2,240 charged runs, 8,960 manager requests, 2,240 audit fits. If the limit is reached the batch stops and reports. Retries have their own allowance of 224 runs and 896 requests. Cards are shared: a service is loaded only with at least 23,608 MiB free on the proposer card and 11,390 MiB on the sidecar card; a campaign starts only while both services are healthy and each card keeps 2,048 MiB free.

## 7. Stops

Design §8 applies without change. Additionally: more than 1 % fallback forecasts; a digest that differs; a history or start file that differs between F and X before the first differing action; any missing audit seed. A lost service is an infrastructure stop, and the retry runs in a new directory with the same assignment. A scientific failure is never retried. Before every attempt the driver checks the health, process identity and digests of both services; a missing proposer means waiting, not a spent attempt. A campaign that ends in STOP halts the batch; it continues only after the Coordinator acknowledges that terminal record by digest, and the campaign stays a failure. If a task shows zero variance or fewer than two pairs, the summary says DEGENERATE and gives no N.

## 8. First pair as production check

The first pair of the drawn order is also the first run of the whole path with the real services. The first start of the driver uses a pin file whose audit allowance is 40 fits, so that it stops by itself after two completed campaigns. All manifests are identical to those of the full pin file. The Coordinator then checks technical facts only: both terminal records complete, digests, forecast and event ledgers, request and run counts, time. No outcome value is opened. If it passes, the batch continues and the pair stays in the pilot. [Science: agree?]

## 9. What follows

The planning SD gives N by the rule in design §6 (at least 112 starts, 80 % power at 0.20). At the measured cost, three arms (F, X, L) need about 53 pair-hours central at N = 252 and 91 at N = 427. The confirmation is a separate stage with its own decision.
