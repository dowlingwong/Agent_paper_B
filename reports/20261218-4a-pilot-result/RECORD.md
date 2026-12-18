# §4A variance pilot · released result (18 Dec 2026, 04:37 CET)

Stage 20261217-b-4a-variance-pilot-v10 with amendments 1 and 2 (PLAN rows R1-B-4A-VARIANCE-PILOT, -A1, -A2). Code 61499926743081aa83d500a1870dc566721a8db9.

**Released summary, verified by receipt.** `summary.json` sha256 3554d69bcbe768e301212164ebf451f07d4bbf513a8edc4e2e3ffe9f42d5bd96, schema `paperb_a4_blinded_variance/v2`, 2,143 bytes. `summary-receipt.json` names `summary/summary.json` with that digest and audit records 76e55b2da1982b894329798a8302176edf1abf57bc811aa3746b10d37f705114, equal to the published seal (`audit-seal.json` 7cc047d1…, commit 3d09b984a0539133166a8423f5b1d6573adb5e10). Forecast digests (d87db102…) were published at 65107da5… before the audit. The publication list (4b51516a…, 407 entries: receipts, manifests, pins, scripts, one released summary) carries paths and hashes only; no entry under `audit/*/out` or `private/`. The Coordinator read only `summary.json` of the sealed products.

**Costs.** 10.12 of 27.6 pair-hours (failed first service start included), 2,198 of 2,464 charged runs, 3,262 of 9,856 manager requests, no retry; one audit of 1,680 of 1,680 fits, 0 failures, 1,334.6 CPU-s (0.37 of 4.3 CPU-h). Fallback forecasts 0 of 1,212.

**Failures, all kept.** (1) First start of the first pair refused at the lease memory check (17 Dec 17:23, code 78), amendment 1. (2) Local watcher lost its ssh connection 22:11Z to 22:29Z; the batch's own log shows no gap above 23 s; watcher restarted. (3) First audit start `pbc-20261217-55-audit` refused at the copy-list check before any audit folder (the end-of-batch card omitted the relay's `--finalize`), amendment 2. No campaign failed, no pair check failed.

**Summary in words (centred quantities only, no direction).** Status OK, all seven tasks positive reliable variance; 56 complete pairs, 112 valid arms, no missing arm. Pooled RMS SD 0.957 (df 49); upper 90 % variance allowance 1.585, planning SD 1.259; planning rule (margin 0.20, two-sided 5 %, power 0.80): **47 starts per task, 329 starts in all** (power 0.805). Task variances from 0.00096 (openml_breast_w) to 4.12 (tabular_mlp). Leave one task out: planning SD 0.756 (without tabular_mlp) to 1.360; leave one start out: 1.070 to 1.380.

**Confirmation cost at this N (arithmetic, Local -56):** 329 starts × three arms = 987 campaigns, about 0.19 pair-hours per start: about 63 pair-hours on one L40S pair.
