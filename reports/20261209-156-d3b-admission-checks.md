# Compute 20261209-156 — D.3b admission-review host checks K0–K7: conditional pass; K2 supplement; no stage

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority: terminal-audit admission,
host checks K0–K7) and `compute/20261209-01` (Step5 blinded dev test; still key-held).
The historical takeover card `compute/20261126-00` has no pending action: kit c1 closed
at `166db0eb` and expansion G.1b sealed at `cbc86fc5`, so `compute/20261126-04` and the
G.1b launch card are not current. The live order remains D.3b, then Step5.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`; queue
`origin/coord/coordinator` `438504d310850f0a4a3efd80173e95f7f1e1ffc8` ("coord: admission
receipt accepted with R1–R2; host checks K0–K7 carded"); report parent `origin/coord/compute`
`b787b04b9bc52df53fcedafec55c928a1e639bcf` (report 155).

**Deliverable branch.** `compute-20261210-d3b-admission-checks` @
`41c105bb85c181a2d7830a7ecb5d3a84935a86fe`, branched from the reviewed deliverable
`877fa9a2cb97cb918a03fd53639642fa1e261dbf`, pushed to
`origin/compute-20261210-d3b-admission-checks`. It carries the read-only check script,
its raw output, the 14 `classification-NN.json` captures, the K2 supplement, the K4
production-environment capture, the K3 values capture and the README update. No receipt,
production byte, wrapper, launch record or signed file changed. **No `stage` was invoked.**

## Result (five lines)

- **K0, K1, K3, K5–K7 print the expected values exactly; K4 prints them once the production wrapper's `AR_HARNESS_ROOT` is supplied.** `COMPLETION.json` is
  `922f5ae7…`; K1 is 14/14 `True`; K3 sums to 6,611 calls with `parse_failed` /
  `reasoning_tokens` as the real payload keys (`parse_ok` 6,611, `parse_failed` 0,
  reasoning-token sum 0); K4 is `{forecasts: 2675, fallbacks: 0, stop: false}`; K5
  ledgers match the expected per-tag states; K6 is exactly one `run_done … chunks=14`,
  `DONE`, no `STOP.json`; K7 resolves the shared trial ID to distinct a03/a04 paths.
- **K2 as written under-reports the class/location form.** Its exact output is
  `invalid_config <unparsed> <no-traceback>` for all 667 value-validation failures and
  `runtime_error ParserError <no-traceback>` for the six config-load rows, because the
  review script expects a `Class:` prefix and a Python traceback frame. A read-only
  supplement over the same logs classifies all 667 as value-validation messages
  (**511** not-in-allowed-values + **156** outside-allowed-range, no traceback) and the
  six `ParserError` at `yaml:<unicode string>:6:15`; **no Python traceback frame exists
  in any failure log**. This is the same data R1 asks for; the review script needs the
  g1/g2 fix before it prints it itself.
- **K4 as written omits `AR_HARNESS_ROOT`.** Import fails at `r1/harness.py:25`. The
  production wrapper pins `AR_HARNESS_ROOT=/data1/zli538/paperb_d3a_20261129/repo/harness`;
  the identical K4 command with only that production variable added prints the expected
  `forecasts 2,675`, `fallbacks 0`, `stop false`.
- **No receipt number differs.** Charged 5,012; successes 4,339; failures 673 =
  667 `invalid_config` + 6 admitted `ParserError`; 13.4278 % < 18.53 %; pre-execution 83;
  `ADMISSION.json` remains `73287077…`; `section_10_verdict PASS`. No rebuild, no digest
  posted by Compute, no `stage`.
- **Step5 remains blocked:** `/home/dwong/STEP_API_KEY` is still mode **644** and the key
  is not exported in a login or non-login shell on deepthought; **0 paid requests**.
  The reviewed checkout is clean at `7d77b4de`, relay config `c52a8902…`, output dir
  `/work/dwong/step5_20261209` writable.

## Host checks K0–K7 (Ada `ucrtasl`, user `zli538`, read-only)

Script: `docs/r1/reports/d3b_admission_20261209/checks-20261210/run_admission_review_checks.sh`
SHA-256 `056865f1ab2348f55ad8d417baf1f4966be3a8b13b4db89127e5b40037b64d33`, the exact
commands of review `8d06aa71` (`D3B_ADMISSION_RECEIPT_CLAUDE_REVIEW_20261209.md`). Raw
output: `captures/admission-review-checks.txt` (branch tip).

| Check | Actual output |
| --- | --- |
| K0 | `K0 completion 922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` |
| K1 | 14/14 `True`; local capture hashes equal `COMPLETION.chunks[tag].evidence_sha256` |
| K2 counts | Charged/successes/pre-execution match the receipt for every tag; `invalid_config` totals match every tag (0,0,99,96,58,60,75,71,56,46,50,56,0,0) |
| K2 classes (exact script) | `invalid_config <unparsed> <no-traceback>` ×667; `runtime_error ParserError <no-traceback>` ×6 |
| K2 classes (supplement) | `invalid_config` **ValueValidation:not-in-allowed-values** ×511, **ValueValidation:outside-allowed-range** ×156, all `<no-traceback>`; `runtime_error ParserError` ×6 at `yaml:<unicode string>:6:15`; Python traceback frames in failure logs: **none** |
| K3 | Calls per tag 378, 491, 437, 424, 658, 566, 448, 477, 436, 385, 420, 417, 539, 535 → **6,611**. Payload keys: `parse_failed`, `parse_ok`, `reasoning_tokens`, plus `prompt_tokens`, `completion_tokens`, `latency_ms`, `seed`, `transport_attempts`, `transport_retry_policy`, `cache_prompt`, `response_chars`, `schema_version`. Values: `parse_ok` true 6,611; `parse_failed` true 0; reasoning-token sum 0 |
| K4 | `{"fallbacks": 0, "forecasts": 2675, "share": 0.0, "stop": false, "threshold": 0.01}` |
| K5 | 01–02 `[('a02','infrastructure_lost'),('a03','current')]`; 03–07 `[('a03','current')]`; 08 `[('a04','current')]`; 09–14 `[('a05','current')]` |
| K6 | `run_done … chunks=14` count **1**; `DONE`; `K6 no-STOP` |
| K7 | tag 07 path `…/run-20261208a-attempt-03/chunks/07-A3-openml_credit_approval/campaigns/openml_credit_approval__s6202/art/trial-011/run.log`; tag 08 path `…/run-20261208a-attempt-04/chunks/08-A5-openml_credit_approval/…/trial-011/run.log`; same trial ID `openml_credit_approval__s6202-trial-011`; both SHA-256 `5711a23c047dbd07f343a36e1545673dab2ede5f9e2eb7d92606cb39f4370aa6` (the review permits equal hashes; the paths differ) |

### The two deviations, recorded in full

1. **K2 class/location form.** The review script reads `FAILURE_MESSAGE=` and matches a
   leading `ExceptionClass:`; the 667 `invalid_config` rows instead carry a plain
   value-validation sentence, and the six `ParserError` rows carry the YAML location on
   the continuation lines. The exact output is therefore `<unparsed>` /
   `<no-traceback>`. `captures/admission-review-k2-supplement.txt` is a read-only
   re-read of the same logs that prints the actual class and location; it does not
   modify a receipt and reads no metric, label or outcome. If the coordinator requires
   the review's script itself to print this form, that is the non-blocking R3 g1/g2 fix
   plus a re-check, not a rebuild of `ADMISSION.json`.
2. **K4 environment.** The review command has no `AR_HARNESS_ROOT`; the pinned
   production wrapper (`run_d3b_prod_20261208a.sh:39,78`) supplies
   `/data1/zli538/paperb_d3a_20261129/repo/harness`. `captures/admission-review-k4-production-env.txt`
   records the identical command with only that variable added and the expected result.
   No input, pin or check was changed.

## Required hashes

| Binding | SHA-256 |
| --- | --- |
| `COMPLETION.json` | `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` |
| `ADMISSION.json` (unchanged) | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Check script | `056865f1ab2348f55ad8d417baf1f4966be3a8b13b4db89127e5b40037b64d33` |
| 14 classification captures | each equals its `COMPLETION.chunks[tag].evidence_sha256` (K1) |
| Pinned builder receipt file | `3dbc23094b1f9180a0c5b3fcfbf80479a8396bb51cc189a130e41eb050352b91` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Audit commit | `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` |
| K7 trial-011 log (both a03/a04) | `5711a23c047dbd07f343a36e1545673dab2ede5f9e2eb7d92606cb39f4370aa6` |

## Tests and checks

- The check script passes `bash -n`; it is the review's exact K0–K7 block plus the K4
  block, run in a detached tmux session.
- Local re-hash of all 14 captures against `COMPLETION.json`: 14/14 equal (K1
  reproduced on the committed bytes, not just on Ada).
- No code changed on the deliverable branch; no repository test suite is implicated by
  these read-only captures. No metric, label, prediction or outcome value was read.

## Review verdict

The admission receipt review is `review-20261209-d3b-admission-receipt-claude` @
`8d06aa71` (`docs/r1/reviews/D3B_ADMISSION_RECEIPT_CLAUDE_REVIEW_20261209.md`),
**ACCEPTED WITH CONDITIONS R1–R2**, conditional digest `73287077…`. Compute's verdict:
**K0, K1, K3, K4, K5, K6, K7 PASS; K2 passes in substance, its exact script output form
does not.** There is no receipt discrepancy and no non-admitted failure class. The
coordinator decides whether the K2 supplement closes R1 or a K2-script fix and short
re-check is required before posting the digest. **No `stage` until that decision.**

## What happens next

1. Coordinator decision on the K2 output form; if accepted, post the admission digest
   `73287077…` (or route the g1/g2 check-script fix and a re-check).
2. After the digest is posted: copy the 14 original sealed chunk trees to
   `CAMPAIGNS/<ARM>__<node>__r0` with `cp -a`/`rsync -a` and
   `sha256sum --check --strict` in each; run the m6 Ada staging preflight; `stage` at
   detached `eb85fff4`; transfer to deepthought; `run`; audit-seal review; m2 `FINAL_OUT`;
   m3; `finish`; m4 seed table only after `finish` seals; m5 handoff (C6 order).
3. Step5: load the key into the run shell only after it is mode 600 (never display,
   log, copy or commit it), run `smoke --allow-paid` on relay config `c52a8902…`, report
   the receipt, then HOLD for the author's billing comparison. `infer` only after the
   coordinator posts that confirmation.

## Idle, running elsewhere and blocked

- **Running here:** none. The check tmux session `d3b-admission-checks-20261210` ran to
  completion and exited (EXIT=1 only because the as-written K4 lacked the harness
  variable; the K4 re-run with the production variable exits 0). Ada cards show only
  other users' processes; no Paper B job of ours runs.
- **Journal / remote IDs:** key `d3b-admission-checks-20261210`, task
  `compute/20261208-01`, host `Ada`, kind `tmux`, remote_id
  `tmux:d3b-admission-checks-20261210 (session finished; output
  /data1/zli538/paperb_d3b_admission_20261209/checks-20261210/captures/admission-review-checks.txt)`.
  No HTCondor job was submitted. **Do not resubmit or duplicate** this read-only check;
  the outputs are committed on the deliverable branch.
- **Running elsewhere:** other users' processes occupy several Ada cards (cards 0, 1, 2,
  4, 5, 6 and 7 showed used memory at the check); none is ours and none was touched. No
  Paper B HTCondor job.
- **Idle:** deepthought (Step5 blocked; no audit job), TASL-2, TASL-7.
- **Blocked:** the terminal audit on the coordinator's admission digest and `stage` GO;
  Step5 on the key mode/export and the author's billing check.
- **Next round should check:** (a) the coordinator's digest / K2 decision; (b)
  `CAMPAIGNS`/m6/`stage` readiness; (c) `stat -c '%a %U' /home/dwong/STEP_API_KEY` and
  both shell presence booleans; (d) no duplicate check or audit job.

## Capture

`reports/20261209-156-capture.txt`.
