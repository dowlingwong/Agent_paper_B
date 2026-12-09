# Compute 20261209-146 — D.3b attempt-05 chunk 10 PASS (18/18; 47 admitted failures, 1 is the pre-admitted ParserError; pooled 15.779 %); chunk 11 running shared; Step5 key absent

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-05 from tag 09) and
`compute/20261209-01` (Step5 blinded dev test; lower priority, key-blocked, nothing started).
The historical takeover card `compute/20261126-00` has no pending action: kit c1 closed at
`166db0eb` and expansion G.1b sealed at `cbc86fc5`, so `compute/20261126-04` and the G.1b
launch card are not current. The next-phase runbook's §2 order is the published
`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`; the live order is the Compute queue
on `coord/coordinator`, which is now D.3b and Step5.

**Base.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160` (includes
`R1-D3B-SHARED-ADMISSION`); queue `origin/coord/coordinator`
`aefa9c501b3dde06f349e5c9031b4a24a7b6ef72` ("coord: chunk 09 PASS; chunk 10 shared");
report parent `origin/coord/compute` `c4768fdaa` (report 145).

**Branch.** `compute-20261209-round146`, report-only (this report and its capture) on top of
`origin/coord/compute` `c4768fdaa`; pushed to `origin/coord/compute` and as
`origin/compute-20261209-round146`. No code, wrapper, launch or record byte is changed.

**Next action (Compute).** On the chunk-11 seal, report per-campaign successes, §10 class
counts, the pooled rate, A5 forecast counts (chunk 11 is A3, so none), cap-ending counts and
co-tenants. Then chunks 12–14 serially. Do not resubmit or duplicate attempt 05. Re-check
`STEP_API_KEY` each round.

## Result (five lines)

- **Chunk 10 (`A5`/`openml_ionosphere`) PASS and sealed** at 15:18:41Z, rc 0: 18/18 campaigns,
  **360/360 charged worker runs, 313 successes, 47 admitted failures** (46 `invalid_config` +
  1 `ParserError` counted as `invalid_config` under the 9 Dec card), 5 pre-execution
  `proposal_precondition_failed` (no worker run; excluded), 20 rule skips (duplicate
  proposals, not executed), 385 calls; wall 4,027 s; held 1.118739 h; cumulative **10.923961 h**.
- **No STOP.** Chunk-local failure rate 47/360 = **13.056 %**; pooled stage rate through
  chunk 10 **566/3,587 = 15.779 %** (< 18.53 %). All 18 campaigns ended on the worker cap
  (20 runs), none on the 80-call cap (max 25 calls); minimum per-campaign success 14.
- **Zero `budget_hit` (600 s) or OOM.** Maximum worker wall is 10.0 s. The recorded co-tenants
  are 1 (3,054 MiB) at chunk start and 1 (3,150 MiB) at end; with no `budget_hit`/OOM there is
  no case to classify under the card-share rule and **no §3.1 whole-chunk re-attempt is
  required**. Chunk 10 stands.
- **Chunk 11 started on the same shared card.** `A3`/`openml_sonar` `chunk_start` 15:19:45Z on
  card 6, `mode=shared free_mib=45971 used_mib=3169 co_tenants=1 co_tenant_mib=3150`; proposer
  ready 15:20:06Z. Two campaign directories were present at 15:25:26Z. The a05 supervisor is
  advancing serially; no new submission.
- **No new submission, lease, paid call or label read; no outcome value read.** Step5: accepted
  code `7d77b4de` on `main`, config hash `f62c8fb1…` PASS, `STEP_API_KEY` `False` in both the
  non-login and login environments on `deepthought` at 15:24Z; **0 paid requests**.

## Chunk 10 per-campaign counts

| Campaign | worker runs | success | invalid | precond | rule skips | calls | ended on |
|---|---:|---:|---:|---:|---:|---:|---|
| `6201` | 20 | 19 | 1 | 0 | 1 | 21 | W |
| `6202` | 20 | 17 | 3 | 0 | 2 | 22 | W |
| `6203` | 20 | 19 | 1 | 1 | 1 | 22 | W |
| `6204` | 20 | 18 | 2 | 1 | 0 | 21 | W |
| `6205` | 20 | 18 | 2 | 0 | 0 | 20 | W |
| `6206` | 20 | 14 | 6 | 0 | 0 | 20 | W |
| `6207` | 20 | 17 | 3 | 1 | 2 | 23 | W |
| `6208` | 20 | 18 | 2 | 0 | 1 | 21 | W |
| `6209` | 20 | 16 | 4 | 0 | 1 | 21 | W |
| `6210` | 20 | 17 | 3 | 1 | 1 | 22 | W |
| `6211` | 20 | 16 | 4 | 0 | 1 | 21 | W |
| `6212` | 20 | 18 | 2 | 0 | 1 | 21 | W |
| `6213` | 20 | 20 | 0 | 0 | 5 | 25 | W |
| `6214` | 20 | 18 | 2 | 1 | 1 | 22 | W |
| `6215` | 20 | 14 | 6 | 0 | 1 | 21 | W |
| `6216` | 20 | 17 | 3 | 0 | 2 | 22 | W |
| `6217` | 20 | 18 | 2 | 0 | 0 | 20 | W |
| `6218` | 20 | 19 | 1 | 0 | 0 | 20 | W |
| **total** | **360** | **313** | **47** | **5** | **20** | **385** | 18 W / 0 cap |

- The 20 rule skips are `control_decision` `skip` events: duplicate proposals not executed
  (wall 0.0 s, no patch hash); they are outside the 360 worker-run denominator, exactly as in
  reports 134–144.
- The 5 `proposal_precondition_failed` are pre-execution invalid under
  R1-EXAM-B1-MODEL-OUTPUT-INVALID (structured edit is a no-op or otherwise refused before a
  worker starts): the LLM call is charged, no worker ran, and they are excluded from the
  worker-run denominator.
- All 18 campaigns carry the `w20_pre.json` pre-decision snapshot. The `keeps` count was not read
  as an outcome; the audit reads it at the §10 stage admission.

## §10 classification (by exception class and location)

- **46 `invalid_config`, all proposal-induced value validation**, no traceback and no host cause:
  `class_weight` 41 (23 quoted `'None'`, 17 `'none'`, one `1:1`; allowed `['None', 'balanced']`),
  `scaler='robust'` 4 (allowed `['minmax', 'none', 'standard']`), `max_iter='5000'` 1.
- **1 admitted `ParserError`**: campaign `openml_ionosphere__s6206` trial 018, YAML
  "while parsing a flow mapping" on `class_weight: {'0'`, tagged `runtime_error` by the worker.
  Under the 9 Dec card this is the pre-admitted class and is counted as `invalid_config` with
  this disclosure; it is **not** a non-admitted runtime error and not a STOP.
- **5 `proposal_precondition_failed`** as above; **20 rule skips** as above.
- **No other class:** no `host_kill`, `connection_lost`, `walltime`, `no_progress`,
  `server_lost`, `reset`, `budget_hit` or `oom`; no non-admitted `runtime_error`.
- **Cumulative §10 rate:** 519/3,227 through chunk 09 (report 144) + 47/360 here =
  **566/3,587 = 15.779 %**, below 18.53 %. The stage-admission receipt is built from these
  class counts after all 14 seals and reviewed before the terminal audit.

## A5 forecast accounting

- **295 fresh E1 forecasts** carry the frozen prior digest `a27ed3f1…`; 18 first-trial
  `no_features` priors add no forecast; **0 reply-level `prior_unavailable`** (0 of 295 =
  0.000 %, STOP above 1 %).
- Cumulative through chunk 10: **0/1,793 fresh forecasts** (1,498 through chunk 08 + 295 here;
  chunk 09 was A3 and added none) = **0.000 %**.
- No `SidecarLost`, no health or forecast digest mismatch. Sidecar ready 14:12:08Z with digest
  `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`; `/health` `ok`.

## Card share during chunk 10 and at the chunk-11 admission

- `chunk.json` records `other_processes_start = {count: 1, used_memory_mib: 3054}` and
  `other_processes_end = {count: 1, used_memory_mib: 3150}`; both were another user's process
  on leased card 6, never touched and named here by count and memory only.
- R1-CARD-SHARE (1) and R1-D3B-SHARED-ADMISSION permit the share (34 GiB free floor satisfied at
  admission: 46,067 MiB free). No `budget_hit`/OOM exists, so §3.1 item 3 does not force a
  whole-chunk re-attempt.
- Chunk 11 was admitted after the chunk-10 release with `mode=shared free_mib=45971
  used_mib=3169 co_tenants=1 co_tenant_mib=3150`; the one-GPU-UUID binding and the CPU 64–79
  lease are unchanged.

## Seal, provenance and usage

| Item | Value |
|---|---|
| Chunk | `10-A5-openml_ionosphere`, start 14:11:34Z, end 15:18:41Z |
| Card / GPU | Ada card 6, `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`, driver `545.23.08` |
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05` |
| Session | tmux `d3b-prod-20261208-a-a05` (journal key `d3b-prod-20261208-a-a05`) |
| Wrapper / launcher | `c486f284…` / `384f14ca…` (accepted attempt-05 prep) |
| Expected-seal allowlist | `a065e22f…` (tags 01–08) |
| Prior roots / held / start tag | attempt-03 : attempt-04 / `8.719179` / `09` |
| Prior seals | eight `chunk_skip_sealed` lines (01–07 a03, 08 a04), all allowlisted |
| Seal | `SHA256SUMS` sha256 `dc2f57069ea02817b8eeb512b15a429cef670a89574a178dd8400fc709dd7a98`; `sha256sum -c --strict` rc 0 (1,230 entries) |
| Retry ledger | `attempts: [{a05, current}]`; no tag-10 `retry_ledger_install` |
| Usage | `{"chunks_done":10,"held_device_hours_total":10.923961,...}` |
| Disk | `/data1` 2.3 T free (66 % used) |

The 45 h reporting threshold under R1-NO-TIMEOUT (3) leaves **34.076039 h**
(45 − 10.923961) of held device time before the report is due.

## Step5 gate

| Check | Observed 15:24Z | Verdict |
|---|---|---|
| Accepted tip | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` on `main` (`8349f87e`) | PASS |
| Config sha256 | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | PASS |
| `STEP_API_KEY` non-login | `False` | **BLOCKED** |
| `STEP_API_KEY` `bash -lc` | `False` | **BLOCKED** |
| Paid requests this round | 0 | — |

The reviewed sequence (`audit` → `estimate` → `smoke` → `infer` → `freeze` → independent
`FREEZE.json` acceptance → `score`) is not started; a paid request must not start without the
key. No Ada or deepthought capacity was taken from the terminal audit.

## Host state

| Host | Observation 15:24–15:26Z |
|---|---|
| Ada | Chunk 11 running on card 6 (24,858 MiB used of 49,140 MiB); cards 0–5 and 7 carry other users' processes (counts/MiB only, untouched); `/data1` 2.3 T free |
| `deepthought` | load 0.79 / 0.94 / 0.92; `condor_q` 0 jobs (our user and all users); no Paper B process; audit checkout pre-staged, `checkout-head.txt` = `052aa576…` |
| `deepthought` Step5 | `STEP_API_KEY` `False`; config hash PASS |
| TASL-2 | load 0.24; RTX 4090 353 MiB / 0 % |
| TASL-7 | load 0.00; RTX 4090 48 MiB / 0 % |

## Tests

No `r1/tests` run: this round made no code, wrapper or record change. Checks performed:
chunk-10 `SHA256SUMS` `sha256sum -c --strict` rc 0 over 1,230 entries; chunk-10 accounting
derived only from the sealed `chunk.json`, `summary.json`, `runs.jsonl` and `events.jsonl`
status/class fields (no metric or outcome value); seal hash matches the driver log; ancestry
checks for `166db0eb`, `cbc86fc5`, `7d77b4de` and `052aa576` against `origin/main`; journal and
session reconciliation (PIDs and run root). Inherited, not rerun: the attempt-05 launch record
review (ACCEPTED @ `0143faf39`, report 143) and the accepted prep hashes
`c486f284` / `384f14ca` / `a065e22f`.

## Review verdict

**D.3b:** operational report under the signed `R1-D3B-LAUNCH` note (sha256
`3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`) and
`R1-D3B-SHARED-ADMISSION` (PLAN §10, 9 Dec 2026 (b)). No independent review is claimed for a
chunk; the coordinator's review tier is the §10 stage-admission receipt after chunk 14, then
the terminal audit (M2 `FINAL_OUT` before `finish`; m3 D.3a-only reproduction; m4 start-config
comparison; m5 completion receipt) at `052aa576` on `deepthought`. **Step5:** ACCEPTED @
`7d77b4de` (review `fbfdfe3e`); not run because the key is absent.

## Decided alone

Did not submit, resubmit, stop or restart anything; did not touch the co-tenant or any other
user's process; did not start Step5; read only accounting metadata from the sealed chunk and
left the accepted attempt-05 launch tip unchanged. Reported chunk 10 immediately on its seal and
continued with the already-running chunk 11.

## What happens next

1. On the chunk-11 seal: per-campaign successes, §10 class counts, pooled rate, cap-ending
   counts, `budget_hit`/OOM versus co-tenants, any STOP. Chunk 11 is A3, so no A5 forecast
   counts.
2. Chunks 12–14 serially under the same halt rules; report at the 45 h threshold after
   34.076039 h more.
3. After all 14 seals: §10 stage-admission receipt → independent review → terminal audit at
   `052aa576` on `deepthought` (M2 `FINAL_OUT`; m3 D.3a-only reproduction; m4 start-config
   comparison; m5 completion receipt).
4. Step5 when `STEP_API_KEY` appears on `deepthought`: accepted `audit → estimate → smoke`
   (+ §9 dashboard check) `→ infer → freeze` → independent `FREEZE.json` acceptance `→ score`.
   Never take Ada or the deepthought capacity the terminal audit needs.

## Idle, running elsewhere and blocked

- **Running here:** attempt-05 chunk 11 (`A3`/`openml_sonar`), session
  `d3b-prod-20261208-a-a05`, run root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05`, card 6
  `GPU-3b36edea…`, started 15:19:45Z. Supervisor PID 2612872; chunk campaign PID 3417477;
  proposer PID 3416624. No other Paper B job.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`, host
  `Ada`, kind `tmux`, intent and submitted recorded at 13:06:11Z with remote_id
  `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`. No new intent or submission this round.
- **Running elsewhere:** foreign processes on Ada's other cards (counts/MiB only; untouched);
  no own HTCondor job; no Paper B job on `deepthought`.
- **Idle:** `deepthought` (audit checkout `052aa576` pre-staged), TASL-2, TASL-7.
- **Blocked:** chunks 12–14 on the preceding seals; the terminal audit on all 14 seals plus the
  reviewed admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) the chunk-11 seal and its §10 counts; (b) the a05 session,
  card-6 co-tenant and `usage.json` held total; (c) the `STEP_API_KEY` boolean; (d) **do not
  resubmit or duplicate attempt 05**.

## Capture

`reports/20261209-146-capture.txt` (git tips, journal/session IDs, chunk-10 accounting, seal
check, per-campaign counts, card/co-tenant state, Step5 gate, host state).
