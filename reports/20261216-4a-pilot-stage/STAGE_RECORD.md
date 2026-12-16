# Paper B §4A · variance pilot F and X · stage record v1 (16 Dec 2026)

Case 20261216-b-4a-variance-pilot-v1. Design: v1.0, case 20261216-b-4a-matched-design-v1, accepted 16 Dec 2026; the design ruling is an input. Nothing is reserved or launched. Launch needs your ACCEPT on this record and a PLAN row on main that names this decision, the two pin files and the launch wrapper by digest. The owner put §4A first among new experiments in the restart message of 16 Dec; that message also says that design approval is not launch approval, which is why this case exists.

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
| Code / harness | `afc57eb864c4094bb3720108ce88e0e91034c329` (on main; full suite 187 failing IDs, all known before, 0 new) / 9bb416805175149eb87b71f28d77530572aa4bce |
| Batch driver | `r1/c3/a4_pilot_batch.py` f30b15dd8564cd82b59feaaedefdb7a738be7fa0205fa522ba73cabb0ecfc10c |
| Campaign runner | `r1/c3/a4_campaign_runner.py` 444a74f1198b31538bd5e1a22b8321919337841daa6e96e8680cb50b5deaa7ed |
| Audit plan, audit runner | `r1/c3/a4_audit_plan.py` 6e2d4c1ce509e9323abaf5677d5d8f12ddefe1b05bae49bc844dce3940dbc9a7; `r1/c3/a4_audit_runner.py` 417b55e0481fc3a9651f99ea3ca78604e4abfa86477a1cb81bb05a1d579ac10d |
| Blinded summary | `r1/c3/a4_variance_summary.py` 1ae2c414f07e36348a39c2f838c9121ba9a39ced1b2e3a6bce8c35a97e3198bc |
| Worker environment | `/ceph/dwong/r1_prepare_20261025/venv`: Python 3.13.15, scikit-learn 1.8.0, NumPy 2.4.4, pandas 3.0.3, SciPy 1.17.1, the versions behind the noise scales and G2. Default configuration of all seven tasks at three published seed pairs each: 21 of 21 metrics equal to the published ones |
| Launch wrapper | 072a483299fc809267009331f441c2fb978c2907394f14af4e031b2ee873ffe4; every start, resume and audit goes through it; it exits before any study process if an interpreter or package differs (tested) |
| Pin files | full 7fb04757bb31e3070740e1ab039042e2b7269b6b5ab718ca7fa03b00ef7ec36a; first pair ed9f08297ea6322a107e0eeb56d98225919885f8ac9fc39dcd1fc740b5bacc6a; they differ only in `audit_fits` (2,240 and 40) |
| 112 campaign manifests | ordered digest list 1add662e82967a8b9ec06396f1c5201a6f548d307a6ad72d4e5f2eb9aa6fd8f3, identical for both pin files |
| Output root | `/ceph/dwong/pbc-20261216-16-a4/batch-output` |

Both arms run the released controller and the released campaign path. Only the forecast source differs.

## 4. Points Science must decide (4a, 4b here; the first pair in section 8; the run limit in section 11)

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
| Audit, CPU-hours | 4.3 | 1.84 measured at the slowest task mean of the released audit; the planning value 4.3 is kept as the limit  |

Requested limit: 25.1 pair-hours for first attempts plus 2.5 for infrastructure retries, at most one retry per campaign. Worker at most 2,240 charged runs, 8,960 manager requests, 2,240 audit fits. If the limit is reached the batch stops and reports. Retries have their own allowance of 224 runs and 896 requests. Cards are shared: a service is loaded only with at least 23,608 MiB free on the proposer card and 11,390 MiB on the sidecar card; a campaign starts only while both services are healthy and each card keeps 2,048 MiB free.

## 7. Stops

Design §8 applies without change. Additionally: more than 1 % fallback forecasts; a digest that differs; a history or start file that differs between F and X before the first differing action; any missing audit seed. A lost service is an infrastructure stop, and the retry runs in a new directory with the same assignment. A scientific failure is never retried. Before every attempt the driver checks the health, process identity and digests of both services; a missing proposer means waiting, not a spent attempt. A campaign that ends in STOP halts the batch; it continues only after the Coordinator acknowledges that terminal record by digest, and the campaign stays a failure. If a task shows zero variance or fewer than two pairs, the summary says DEGENERATE and gives no N.

## 8. First pair as production check

The first pair of the drawn order is also the first run of the whole path with the real services. The first start of the driver uses a pin file whose audit allowance is 40 fits, so that it stops by itself after two completed campaigns. All manifests are identical to those of the full pin file. The Coordinator then checks technical facts only: both terminal records complete, digests, forecast and event ledgers, request and run counts, time. No outcome value is opened. If it passes, the batch continues and the pair stays in the pilot. **Question to Science: is this split of the first pair acceptable, and may the pair stay in the pilot?**

## 9. What follows

The planning SD gives N by the rule in design §6 (at least 112 starts, 80 % power at 0.20). At the measured cost, three arms (F, X, L) need about 53 pair-hours central at N = 252 and 91 at N = 427. The confirmation is a separate stage with its own decision.

## 10. The open fields of design section 9

| Field | Filled by |
|---|---|
| GROUPS, SUPPORT | roots, folds, donor counts and the reachable-cell proof: `coord/compute` reports/20261216-06-a4-donor-support-counts.md; result in section 2. Counts only, no gain or ranking was used |
| DEV_PROJECTION | not needed: M is omitted, so no stored development forecast is read |
| READER_AND_CONTROLS | X is fitted from the 757 training rows through the approved label reader; live serialization and edit-invariance are tested in the code commit |
| BRANCH_AND_BANK | F against X, no bank, no T |
| PRECISION | this pilot. The blinded summary gives RMS paired SD, the upper variance allowance and N by design section 6 |
| SEEDS | section 5 |
| COST | section 6 |
| QUALIFICATION | same card pair for both arms of a start, one campaign at a time. Repeatability: a synthetic prompt of campaign shape (1,370 tokens, temperature 0.2, fixed seed) gave the same 160 tokens three times. Sidecar: 64 development inputs twice, difference 0. Worker: one configuration twice, same log |
| STAGE_PINS | section 3. The observed hardware record passes the released `check_hardware` |
| ALLOWANCES | section 6. No start used, no charge, no reservation |
| Owner RESTART | given 16 Dec 2026; checked again directly before launch |

## 11. Disclosures

- **Cards are shared.** Other users hold memory on both L40S cards. The design asks for leases or isolation; what exists is a free-memory floor and a stop rule. Contention can change run time, not the text of a reply as far as tested.
- **Run limit, a difference from design section 8.** The design names a 600-second limit, applied only under exclusive use. The code does something else. Search runs use the harness default of 3,600 s, as the released D.3b path does; audit runs use 600 s. A search run that reaches its limit is stored as one charged failed run and the campaign still ends COMPLETE. The driver does not stop. The seven tasks are small CPU programs: the longest of the published pilot runs on them took 3.6 s or less, so a hit is unlikely, but a proposal can raise the training length.
  **Proposal:** code unchanged. `limit_check.py.txt` (aac034d8636bf38915e2202db6e2007375618926cf56608881a2e1f5f0678113) scans finished attempts for the limit message and prints counts only. Compute runs it at every collection and on all attempts before any audit. A hit ends the batch by hand; that start is held, neither audited nor counted as a training failure, and comes to you. The check was tested on the real campaign path with a planted limit message: found in the planted case, nothing in the normal one. An audit run that reaches 600 s is missing evidence under design section 8. **Question to Science: is this acceptable for the pilot?**
- **An earlier file opening.** On 16 Dec a worker opened a closed A5 prediction file for a few minutes while looking for pins (`reports/20261216-incident-predict-only-open.md`). It contains forecasts only, no outcome. It is used nowhere in this stage.
- **Environment of the released campaigns.** D.3b ran on another host with Python 3.11.12; its record names the same NumPy, SciPy and scikit-learn versions. The first pins packet would have started scikit-learn 1.5.1; it was returned. The 21 reference rows give the same metrics under both versions.
- **Reading.** Until the batch and the audits are complete, nobody opens an outcome value. The summary program reads the audits and writes centred variances, failure counts and support counts. It writes no mean, sign or interval, per task or overall.
