# D.3b production completion and stage-admission record

Task `compute/20261208-01`, 9 December 2026. Delivery branch
`compute-20261209-d3b-admission-b` on base `origin/main`
`b6a7e4613e9262f294cac0a39e0d490e1f6ab520` (published
`R1-D3B-TERMINAL-AUDIT-B`). Read-only accounting over the sealed D.3b
production tree; no metric, label, prediction or outcome value is read,
printed or written.

## What this branch carries

| File | SHA-256 | Content |
| --- | --- | --- |
| `classify_d3b_charged_runs.py` | `b0ab7db2ed51c0ea95a52a9a42ca609d90d33bbac495a60a3c20d8fa536be646` | Read-only completion projection and per-chunk classification capture |
| `COMPLETION.json` | `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` | `r1_d3b_production_completion/v1` |
| `ADMISSION.json` | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` | `r1_d3b_audit_admission/v1` produced by the pinned builder |
| `DISCLOSURE.txt` | see file | Six admitted YAML `ParserError` incidents printed by the builder |

The full 14 per-chunk classification captures stay with the completion
directory on Ada:
`/data1/zli538/paperb_d3b_admission_20261209/completion-20261209T2050Z/`
(`classification-01.json` … `classification-14.json`). The completion
receipt binds each capture by `evidence_sha256`. A byte-identical copy is
committed under `classification/` on this branch; each local file's
SHA-256 equals the corresponding `COMPLETION.chunks[tag].evidence_sha256`
(K1, 14/14 `True`).

## Exact commands (Ada `ucrtasl`, 9 Dec 2026)

```bash
B=/data1/zli538/paperb_d3b_admission_20261209
python3 "$B/classify.py" \
  --production-root /data1/zli538/paperb_d3b_prod_20261208 \
  --expected-seals /data1/zli538/paperb_d3b_attempt05_prep_20261209/scripts/expected_seals.json \
  --out-dir "$B/completion-20261209T2050Z"

cd "$B/code-builder-2fd7bb2b"          # detached 2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9
unset PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1
python3 -B -m r1.c3.d3.d3b_admission_receipt \
  --production-root /data1/zli538/paperb_d3b_prod_20261208 \
  --expected-seals /data1/zli538/paperb_d3b_attempt05_prep_20261209/scripts/expected_seals.json \
  --completion "$B/completion-20261209T2050Z/COMPLETION.json" \
  --completion-sha256 922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479 \
  --out "$B/admission-20261209T2052Z/ADMISSION.json"
```

Builder exit `0`, stderr empty. Pinned builder receipt file
`r1/c3/d3/d3b_admission_receipt.py` SHA-256
`3dbc23094b1f9180a0c5b3fcfbf80479a8396bb51cc189a130e41eb050352b91`
(the accepted builder). Accepted prior-seal allowlist
`a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c`.
Final `chunk_roots.json` SHA-256
`6eefc3f5515215e77bfdb2b020c0227c526ab70f85cd740de374dcfe58809381`.

## Completion result

- Every chunk's original `SHA256SUMS` re-verified with
  `sha256sum --check --strict` in the projection; all 14 PASS.
- `driver_exit = 0`; a05 `DONE`, `RUN_ID=d3b-prod-20261208-a`,
  `run_done run_id=d3b-prod-20261208-a chunks=14
  held_device_hours_total=16.340926`; no `STOP.json`; supervisor gone.
- Charged runs **5,012**; successes **4,339**; worker failures **673**
  (`667 invalid_config` + `6` admitted YAML `ParserError`; `0` other),
  pooled **13.4278 %** < 18.53 %.
- Pre-execution `proposal_precondition_failed` **83** (outside the
  denominator); rule/control-plane skips **1,516**.
- Campaigns: `246` ended on the 20-run bound, `6` on the 80-call cap,
  `0` on `no_fundable_candidate` (252 total).
- LLM calls **6,611**; completion tokens **917,420**; parse failures
  **0**; calls carrying reasoning tokens **0** (thinking rate 0).
- A5 forecasts **2,675**; fallback **0**; share 0.000.
- One GPU model for every chunk: `NVIDIA RTX 6000 Ada Generation`;
  driver `545.23.08`; one campaign-manifest hash across chunks
  `678e4e60c1cea950937351436cf8edd4a5fd51d875ae4d6971e5b495a62cf996`
  (canonical per-chunk manifest hash; the signed campaign-manifest file
  hash in the admission is `e3a6db2b…`).
- Shared-card disposition: chunks 01–06 admitted and ended empty;
  chunks 07–09 acquired one co-tenant during the chunk; chunks 10–14
  admitted beside one co-tenant. Counts and MiB only; no other user's
  process was touched. No `budget_hit` or OOM exists, so §3.1 item 3
  forces no chunk re-attempt.
- Held device-hours **16.340926** of the 45 h reporting threshold
  (28.659074 h below it); not a STOP.
- Retry roots: attempt-03 tags 01–07, attempt-04 tag 08, attempt-05
  tags 09–14; no pre-admission refusal counted.

## Per-chunk accounting

| Tag | Arm | Node | Charged | Successes | Invalid | Other | Runtime | Pre-exec | Original seal SHA-256 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 01 | A3 | digits_mlp | 360 | 360 | 0 | 0 | 0 | 0 | `fc41de337567998f44463985243ea2d551666067f42eaa9f2db387152f8647b7` |
| 02 | A5 | digits_mlp | 359 | 359 | 0 | 0 | 0 | 0 | `f076798757c13e172d995f4f6b73d26b936b990f223c3b27b36b27d9299c429d` |
| 03 | A3 | openml_breast_w | 360 | 260 | 99 | 0 | 1 | 12 | `18fd9a7835c0e64f8d4223aa85840efc0e6284414029d2f89ea63757feeac146` |
| 04 | A5 | openml_breast_w | 360 | 264 | 96 | 0 | 0 | 19 | `5addb46cf5f9857cd51e89c3bbfd87b1bcf88b9f56e41bdb2c201e06ee82e519` |
| 05 | A3 | openml_climate | 350 | 292 | 58 | 0 | 0 | 4 | `5153ea54ef50a058b0e5bd8928947afa7f7042bd913a859f1664a5ac38eabe26` |
| 06 | A5 | openml_climate | 358 | 297 | 60 | 0 | 1 | 1 | `f83b111f7080b5e874d361eb8b15aefbc1bf03be82ddb61ce811140aae2d0c41` |
| 07 | A3 | openml_credit_approval | 360 | 284 | 75 | 0 | 1 | 6 | `febd39fb0258dbb1173d3f7bf74722c83936c7b57ecd9e5c2bfc1ed4e2ec5e20` |
| 08 | A5 | openml_credit_approval | 360 | 288 | 71 | 0 | 1 | 6 | `0a435dfac47f360565549277f95b29b41999d32dc1628b5da36cf97cfcf1c31b` |
| 09 | A3 | openml_ionosphere | 360 | 304 | 56 | 0 | 0 | 10 | `19d2fb6d910176e1597dedbb77ad97794c795daa17d985110cedc3d88e0e0791` |
| 10 | A5 | openml_ionosphere | 360 | 313 | 46 | 0 | 1 | 5 | `dc2f57069ea02817b8eeb512b15a429cef670a89574a178dd8400fc709dd7a98` |
| 11 | A3 | openml_sonar | 360 | 310 | 50 | 0 | 0 | 6 | `28c22029818fb0462b103d5ac8447f8ff6dea80c24125ff6f828c6c4b7e87c52` |
| 12 | A5 | openml_sonar | 360 | 303 | 56 | 0 | 1 | 8 | `8ee5b913caf177e5191ef4380bb0712957b05663177642be47db69f73446016b` |
| 13 | A3 | tabular_mlp | 354 | 354 | 0 | 0 | 0 | 0 | `7ed2af8f2b49ef75a33b9cf4320c91e45bc41a426af5d5260e5b83ac501dfe44` |
| 14 | A5 | tabular_mlp | 351 | 351 | 0 | 0 | 0 | 6 | `dc3ea465fc23b6af0f50f0164319f05585d8314e8a77aef0e4608f92e37b1369` |

The six admitted runtime incidents (all counted as `invalid_config`) are
listed with `trial_id`, exception class and diagnosis in
`DISCLOSURE.txt` and in each affected chunk's classification capture:
tags 03, 06, 07, 08, 10 and 12.

## Scope and safety

The projection reads only sealed accounting metadata: `SHA256SUMS`,
`chunk.json`, `summary.json`, campaign `runs.jsonl` / `events.jsonl`,
the runtime `run.log` of a charged failure, and the retry ledger. It
does not open a metric value, label, prediction, audit or T1 partition.
The builder reads the original seals and chunk summaries only and writes
the admission outside the production tree.

## Admission-review host checks K0–K7 (10 December 2026)

Task `compute/20261208-01`, branch `compute-20261210-d3b-admission-checks`
from `877fa9a2cb97cb918a03fd53639642fa1e261dbf`. The checks are the
read-only commands in
`docs/r1/reviews/D3B_ADMISSION_RECEIPT_CLAUDE_REVIEW_20261209.md`
(review commit `8d06aa71`, `ACCEPTED WITH CONDITIONS R1–R2`). No receipt,
production byte, wrapper or signed file was changed; no `stage` was
invoked. The script is
`checks-20261210/run_admission_review_checks.sh` SHA-256
`056865f1ab2348f55ad8d417baf1f4966be3a8b13b4db89127e5b40037b64d33`
(run on Ada as `zli538`; output in `captures/`).

| Check | Output |
| --- | --- |
| K0 | `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` = `COMPLETION.json` |
| K1 | 14/14 `True`; every `classification-NN.json` hash equals its `evidence_sha256` |
| K2 | Charged/successes/pre-execution match the receipt for all 14 tags; `invalid_config` totals match; six `runtime_error` rows are `ParserError` at the YAML config load; **no Python traceback frame anywhere**; no other category or class |
| K3 | Calls per tag sum to **6,611**. Actual payload key names: `parse_failed`, `parse_ok`, `reasoning_tokens` (also `prompt_tokens`, `completion_tokens`, `latency_ms`, `seed`, `transport_attempts`, `transport_retry_policy`, `cache_prompt`, `response_chars`, `schema_version`). `parse_ok == true` on 6,611/6,611, `parse_failed == true` on 0, `reasoning_tokens` sum 0 |
| K4 | Signed `fallback_stop`: `{"fallbacks": 0, "forecasts": 2675, "share": 0.0, "stop": false, "threshold": 0.01}` |
| K5 | 01–02 `[('a02','infrastructure_lost'),('a03','current')]`; 03–07 `[('a03','current')]`; 08 `[('a04','current')]`; 09–14 `[('a05','current')]` |
| K6 | `run_done … chunks=14` appears exactly once; `DONE`; no `STOP.json` |
| K7 | Tag 07 log under attempt-03 and tag 08 log under attempt-04; same trial ID `openml_credit_approval__s6202-trial-011`; both SHA-256 `5711a23c047dbd07f343a36e1545673dab2ede5f9e2eb7d92606cb39f4370aa6` (the review permits equal hashes; the paths differ) |

### Two deviations from the review text, both read-only

1. **K2 as written does not print a value-validation class.** The
   review's regex expects a `Class:` prefix and a Python traceback. The
   667 `invalid_config` rows carry a value-validation *message* with no
   exception prefix (`… is not in allowed values …` or `… outside allowed
   range […]`) and no traceback; the six `ParserError` rows carry the
   YAML location in the message body (`in "<unicode string>", line 6,
   column 15`), not a Python frame. The review's exact K2 output is
   therefore `invalid_config <unparsed> <no-traceback>` and
   `runtime_error ParserError <no-traceback>` in
   `captures/admission-review-checks.txt`. The read-only supplement
   `captures/admission-review-k2-supplement.txt` classifies the same rows
   by their actual message form and location:
   **511** `ValueValidation:not-in-allowed-values` + **156**
   `ValueValidation:outside-allowed-range` = **667** `invalid_config`,
   all `<no-traceback>`; **6** `ParserError` at
   `yaml:<unicode string>:6:15`; **no** Python traceback frame in any
   failure log. This is the same data, classified as R1 requires; the
   review's script (g1/g2) needs the fix before it can print it itself.
2. **K4 as written omits `AR_HARNESS_ROOT`.** Import of
   `r1.c3.d3_sidecar` fails at `r1/harness.py:25` without it. The
   production wrapper `run_d3b_prod_20261208a.sh:39,78` pins
   `AR_HARNESS_ROOT=/data1/zli538/paperb_d3a_20261129/repo/harness`.
   `captures/admission-review-k4-production-env.txt` records the
   identical K4 command with only that production variable added; it
   prints the expected `forecasts 2,675`, `fallbacks 0`, `stop false`.

**Status.** K0, K1, K3, K4, K5, K6, K7 print the expected values. K2's
exact output form differs only because the review script does not
classify message-form validation failures or YAML locations; the
supplement closes R1 on the same data. No admission digest was posted by
Compute and no `stage` was invoked; the coordinator decides whether the
supplement is sufficient or routes a K2 script fix and re-check.

## Next

1. Independent admission review (C1–C6): re-derive the classifications
   from the sealed run records, verify every hash and the §10
   attestations, and record the accepted admission digest.
2. After the coordinator posts that digest: original-seal `CAMPAIGNS`
   copies, m6 Ada staging preflight, `stage` at audit commit
   `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`, transfer to deepthought,
   audit `run`, review, then one `finish` at the recorded `FINAL_OUT`.
   No `stage` was invoked here.
