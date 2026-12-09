# Compute 20261209-155 — D.3b production complete at 14/14 seals; completion and stage admission built; Step5 still key-held

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-05 completion and
admission) and `compute/20261209-01` (Step5 blinded dev test; smoke-then-hold). The
historical takeover card `compute/20261126-00` has no pending action: kit c1 closed at
`166db0eb` and expansion G.1b sealed at `cbc86fc5`, so `compute/20261126-04` and the
G.1b launch card are not current. The live order remains D.3b, then Step5.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`; queue
`origin/coord/coordinator` `e52116873832b6b4e17a6119001ff0a74fa04a7c` ("coord: chunk 13
PASS; ceph quota; Step5 output location"); report parent `origin/coord/compute`
`0a96a5696dd4c40e2f9075950b41f952648b0c37` (report 154 tip record).

**Deliverable branch.** `compute-20261209-d3b-admission-b` @
`877fa9a2cb97cb918a03fd53639642fa1e261dbf`, on base `origin/main` `b6a7e461`, pushed to
`origin/compute-20261209-d3b-admission-b`. It carries the read-only completion-projection
script, the `COMPLETION.json`, the pinned-builder `ADMISSION.json`, the builder disclosure
and a command/hash README. No production byte, wrapper, launch, chunk record or signed file
changed.

**Next action at round start.** Check attempt-05 chunk 14; on its seal build the completion
projection and run the pinned admission builder, then hold the terminal audit for the
independent admission review. Step5 remained blocked on the key mode. This is the action
taken.

## Result (five lines)

- **D.3b attempt-05 chunk 14 (`A5`/`tabular_mlp`, last) PASS and sealed** at 20:45:55Z,
  rc 0: 18/18 campaigns, **351/351 charged worker runs succeeded, 0 failures**, 178 rule
  skips, 535 LLM calls, 1 campaign on the 80-call cap (`s6201`) and 17 on the 20-run bound;
  held 1.514187 h. **All 14 chunks are sealed; the production run is complete**
  (`DONE`, `run_done … chunks=14`, no `STOP.json`, supervisor pid 2612872 gone).
- **Cumulative stage accounting:** 5,012 charged runs, 4,339 successes, **673 failures =
  667 `invalid_config` + 6 admitted YAML `ParserError`, 0 other** → **13.4278 %** < 18.53 %;
  83 pre-execution `proposal_precondition_failed` outside the denominator; 1,516 rule
  skips; 6,611 LLM calls; 917,420 completion tokens; **0 parse failures, 0 calls with
  reasoning tokens, 0/2,675 A5 fallbacks**. Held **16.340926 h** of the 45 h reporting
  threshold (28.659074 h below it; report, not STOP).
- **Completion receipt built:** `COMPLETION.json`
  sha256 `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479`, 14 chunks,
  `driver_exit 0`, `other_section_10_checks PASS`, `chunk_roots_sha256`
  `6eefc3f5515215e77bfdb2b020c0227c526ab70f85cd740de374dcfe58809381`. The projection
  re-ran `sha256sum --check --strict` at every original root: 14/14 PASS.
- **Admission receipt built by the accepted builder** (`2fd7bb2b`, builder file sha256
  `3dbc2309…`): `ADMISSION.json`
  sha256 `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30`,
  `r1_d3b_audit_admission/v1`, 14 arm/node rows, `section_10_verdict PASS`,
  `driver_exit 0`, completion digest bound. Builder exit 0, stderr empty, six disclosures.
- **Step5 remains blocked:** `/home/dwong/STEP_API_KEY` is still mode **644** and the key is
  not exported in the login or non-login shell on deepthought; **0 paid requests**. The
  reviewed checkout is clean at `7d77b4de`, relay config sha256 `c52a8902…`, and a fresh
  `/work/dwong/step5_20261209` output directory is writable with 58 GiB free.

## D.3b production completion

| Item | Observation |
|---|---|
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05` |
| Session / supervisor | `d3b-prod-20261208-a-a05`; pid **2612872**, gone after `run_done` |
| Chunk 14 | tag 14, `A5`/`tabular_mlp`, 19:15:04Z → 20:45:55Z, rc 0, wall 5,451.072 s |
| Chunk 14 seal | `SHA256SUMS` sha256 `dc3ea465fc23b6af0f50f0164319f05585d8314e8a77aef0e4608f92e37b1369` (1,059 entries) |
| Final markers | `DONE` = `DONE`; `RUN_ID` = `d3b-prod-20261208-a`; driver `run_done run_id=d3b-prod-20261208-a chunks=14 held_device_hours_total=16.340926`; no `STOP.json` |
| `usage.json` | `chunks_done 14`, `held_device_hours_total 16.340926`, utc `2026-12-09T20:45:55Z` |
| Chunk 14 co-tenants | start 1 process / 3,054 MiB; end 1 / 3,150 MiB (another user's; count and MiB only) |
| Card after seal | card 6 `GPU-3b36edea…`; only the foreign 3,150 MiB process remains; no a05 process |
| GPU class / driver | `NVIDIA RTX 6000 Ada Generation`, driver `545.23.08` for every chunk |

### Per-chunk accounting (charged runs; original seals)

| Tag | Arm | Node | Charged | Success | Invalid | Other | Runtime | Pre-exec | Original seal SHA-256 |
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
| **Σ** | | | **5,012** | **4,339** | **667** | **0** | **6** | **83** | |

The six admitted runtime incidents (all counted as `invalid_config`) are tags 03, 06, 07,
08, 10, 12, each `yaml.parser.ParserError` / `truncated_mapping_value`; their trial IDs and
source-log hashes are in `DISCLOSURE.txt` and the per-chunk captures. The `TypeError /
max_depth_null_benchmark.py:164` class was admitted but did not occur.

## Completion and admission hashes

| Binding | SHA-256 |
| --- | --- |
| Completion projection script (`classify_d3b_charged_runs.py`) | `b0ab7db2ed51c0ea95a52a9a42ca609d90d33bbac495a60a3c20d8fa536be646` |
| Completion receipt `COMPLETION.json` | `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` |
| Final attempt-05 `chunk_roots.json` | `6eefc3f5515215e77bfdb2b020c0227c526ab70f85cd740de374dcfe58809381` |
| Admission receipt `ADMISSION.json` | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Pinned builder receipt file | `3dbc23094b1f9180a0c5b3fcfbf80479a8396bb51cc189a130e41eb050352b91` |
| Accepted prior-seal allowlist | `a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Signed campaign manifest file | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Audit commit | `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` |

The completion and admission files are also committed on the deliverable branch;
the 14 per-chunk classification captures (bound by `evidence_sha256`) remain at
`/data1/zli538/paperb_d3b_admission_20261209/completion-20261209T2050Z/`.

## Section-10 attestations (also in `COMPLETION.json`)

| Check | Result |
| --- | --- |
| Original seals | 14/14 `sha256sum --check --strict` PASS inside the projection |
| Pooled worker failures | 673 / 5,012 = **0.134278** ≤ 0.1853 |
| Runtime errors | 6, all two admitted classes; 0 non-admitted |
| Pre-execution failures | 83, excluded from the charged denominator |
| Caps | 252 campaigns: 246 on 20 runs, 6 on 80 calls, 0 `no_fundable_candidate` |
| Thinking | 0 calls with reasoning tokens of 6,611 |
| Parse failures | 0 of 6,611 |
| A5 fallback | 0 of 2,675 forecasts (0.000 ≤ 0.01) |
| GPU class | one model (`NVIDIA RTX 6000 Ada Generation`) for all 14 chunks |
| Shared card | 01–06 empty; 07–09 acquired one co-tenant during the chunk; 10–14 admitted beside one; no `budget_hit`/OOM, no re-attempt forced |
| Retries | attempt-03 01–07, attempt-04 08, attempt-05 09–14; no pre-admission refusal counted |
| Driver | `DONE`, `run_done`, no `STOP.json`, supervisor ended |

## Tests

- Completion projection: `python3 classify.py …` exit 0 on Ada; it re-verified every
  original seal and reconciled every campaign's charged runs to its sealed summary. The
  earlier 13-chunk dry run had the same per-chunk counts as the sealed reports (673/4,661
  through tag 13), which is an independent arithmetic check on the final run.
- Pinned admission builder: `python3 -B -m r1.c3.d3.d3b_admission_receipt …` exit 0,
  stderr empty; six disclosures printed.
- Focused builder tests in the builder checkout: **13 passed, 1 failed only because
  `AR_HARNESS_ROOT` has no checkout on Ada** (`r1/harness.py`), not a code failure. The
  builder receipt file's sha256 is the accepted `3dbc2309…`.
- Projection script compiles (`py_compile` OK); hash-match between the reviewed local file
  and the copy run on Ada.

## Review verdict

**Pending.** No independent admission review has been performed yet; no `stage`, audit,
`finish` or outcome read occurred. The coordinator should route the C1–C6 independent
review of `COMPLETION.json` (sha256 `922f5ae7…`) and `ADMISSION.json` (sha256 `73287077…`)
against the sealed run records, then post the accepted admission digest.

## What happens next

1. **Independent admission review** (C1–C6). The reviewer re-derives every per-chunk
   classification by exception class and location from the sealed `runs.jsonl` / `run.log`,
   checks all §10 attestations, and records the accepted admission digest.
2. **After the coordinator posts it:** copy the 14 original sealed chunk trees to
   `CAMPAIGNS/<ARM>__<node>__r0` with `cp -a`/`rsync -a` and `sha256sum --check --strict`;
   run the m6 Ada staging preflight; `stage` at `eb85fff4`; transfer; then the deepthought
   `run`, review, and one `finish` at the recorded `FINAL_OUT`. No `stage` was invoked this
   round. The audit checkout B at `/work/dwong/d3b_audit_20261209b` is still clean at
   `eb85fff4` and its authority gate PASSES.
3. **Step5:** blocked until the author chmods `/home/dwong/STEP_API_KEY` to 600 or exports
   it; then load without display, run `smoke --allow-paid` on relay config `c52a8902…`,
   report the receipt, and hold for the billing comparison. No paid request is made now.

## Idle, running elsewhere and blocked

- **Running here:** none. The a05 supervisor exited at 20:46:58Z; Ada card 6 shows only the
  foreign 3,150 MiB co-tenant.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`,
  host `Ada`, kind `tmux`, remote_id `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`;
  session ended after `run_done`. Audit checkout key `d3b-audit-b-checkout-20261209b`,
  `/work/dwong/d3b_audit_20261209b`, HEAD `eb85fff4`, clean, authority PASS, no stage.
  No new scheduler job was submitted this round.
- **Prep, not a job:** an Ada clone for the later stage checkout was started under
  `/data1/zli538/paperb_d3b_stage_20261209` (pid 1106388); it had not completed and is not
  needed until admission is accepted. It will be recreated or resumed then.
- **Running elsewhere:** one foreign process on Ada card 6 (count/MiB only, untouched); no
  Paper B HTCondor job.
- **Idle:** deepthought (Step5 blocked, no audit job); TASL-2 and TASL-7.
- **Blocked:** the terminal audit on the independent admission review and coordinator GO;
  Step5 on the key mode/export and the author's billing check.
- **Next round should check:** (a) the coordinator's admission digest and any C1–C6
  conditions; (b) `CAMPAIGNS`/m6/`stage` readiness; (c)
  `stat -c '%a %U' /home/dwong/STEP_API_KEY` and both shell presence booleans; (d) **do not
  resubmit or duplicate attempt-05**, which is complete.

## Capture

`reports/20261209-155-capture.txt` (branch tips, chunk-14 seal and markers, per-chunk
arithmetic, completion/admission digests, builder exit and disclosures, key/mode and Step5
readiness, host state).
