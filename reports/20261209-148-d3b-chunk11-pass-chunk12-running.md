# Compute 20261209-148 — D.3b attempt-05 chunk 11 PASS (18/18; 50 invalid_config, pooled 15.607 %); chunk 12 running shared; Step5 key absent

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
`92e5c27df7631b1d4253d2789bff39fdbcb627c5` ("coord: chunk 10 PASS"); report parent
`origin/coord/compute` `ec003e4c3ae4c232fb0488ce68f18762748dfcc7` (report 147).

**Branch.** `compute-20261209-round148`, report-only (this report and its capture) on top of
`origin/coord/compute` `ec003e4c3`; pushed to `origin/coord/compute` and as
`origin/compute-20261209-round148`. No code, wrapper, launch or record byte is changed.

**Next action (Compute).** On the chunk-12 seal, report per-campaign successes, §10 class
counts, pooled rate, A5 `prior_unavailable` counts, cap-ending counts and co-tenants. Then
chunks 13–14 serially. Do not resubmit or duplicate attempt 05. Re-check `STEP_API_KEY` each
round.

## Result (five lines)

- **Chunk 11 (`A3`/`openml_sonar`) PASS and sealed** at 16:31:48Z, rc 0: 18/18 campaigns,
  **360/360 charged worker runs, 310 successes, 50 admitted failures** (all `invalid_config`),
  6 pre-execution `proposal_precondition_failed` (no worker run; excluded), 54 rule skips
  (duplicate proposals, not executed), 420 calls; wall 4,322 s; held 1.200803 h; cumulative
  **12.124764 h**.
- **No STOP.** Chunk-local failure rate 50/360 = **13.889 %**; pooled stage rate through chunk 11
  **616/3,947 = 15.607 %** (< 18.53 %). All 18 campaigns ended on the worker cap (20 runs),
  none on the 80-call cap (max 42 calls).
- **Zero `budget_hit` (600 s) or OOM.** Maximum worker wall is 2.0 s. The recorded co-tenants
  are 1 (3,150 MiB) at chunk start and 1 (3,150 MiB) at end; with no `budget_hit`/OOM there is
  no case to classify under the card-share rule and **no §3.1 whole-chunk re-attempt is
  required**. Chunk 11 stands.
- **Chunk 12 started on the same shared card.** `A5`/`openml_sonar` `chunk_start` 16:31:50Z on
  card 6, `mode=shared free_mib=45971 used_mib=3169 co_tenants=1 co_tenant_mib=3150`; proposer
  ready 16:31:56Z; sidecar ready 16:32:19Z with digest `a27ed3f1…`. One campaign directory was
  present at 16:34Z. No new submission.
- **No new submission, lease, paid call or label read; no outcome value read.** Step5: accepted
  code `7d77b4de` on `main`, config hash `f62c8fb1…` PASS, `STEP_API_KEY` `ABSENT` on
  `deepthought` at 16:33Z; **0 paid requests**.

## Chunk 11 per-campaign counts

| Campaign | worker runs | success | invalid_config | precond | rule skips | calls | ended on |
|---|---:|---:|---:|---:|---:|---:|---|
| `6201` | 20 | 19 | 1 | 0 | 2 | 22 | W |
| `6202` | 20 | 19 | 1 | 1 | 0 | 21 | W |
| `6203` | 20 | 17 | 3 | 1 | 0 | 21 | W |
| `6204` | 20 | 18 | 2 | 0 | 0 | 20 | W |
| `6205` | 20 | 19 | 1 | 0 | 1 | 21 | W |
| `6206` | 20 | 18 | 2 | 0 | 7 | 27 | W |
| `6207` | 20 | 15 | 5 | 0 | 0 | 20 | W |
| `6208` | 20 | 17 | 3 | 0 | 1 | 21 | W |
| `6209` | 20 | 17 | 3 | 1 | 5 | 26 | W |
| `6210` | 20 | 19 | 1 | 0 | 1 | 21 | W |
| `6211` | 20 | 19 | 1 | 0 | 3 | 23 | W |
| `6212` | 20 | 11 | 9 | 1 | 4 | 25 | W |
| `6213` | 20 | 17 | 3 | 0 | 0 | 20 | W |
| `6214` | 20 | 18 | 2 | 1 | 2 | 23 | W |
| `6215` | 20 | 18 | 2 | 1 | 3 | 24 | W |
| `6216` | 20 | 18 | 2 | 0 | 22 | 42 | W |
| `6217` | 20 | 12 | 8 | 0 | 1 | 21 | W |
| `6218` | 20 | 19 | 1 | 0 | 2 | 22 | W |
| **total** | **360** | **310** | **50** | **6** | **54** | **420** | **18 W / 0 cap** |

- The 54 rule skips are `control_decision` `skip` events: duplicate proposals not executed (wall
  0.0 s, no patch hash); they are outside the 360 worker-run denominator, exactly as in reports
  134–146.
- The 6 `proposal_precondition_failed` are pre-execution invalid under
  R1-EXAM-B1-MODEL-OUTPUT-INVALID (structured edit is a no-op or otherwise refused before a
  worker starts): the LLM call is charged, no worker ran, and they are excluded from the
  worker-run denominator.
- All 18 campaigns carry the `w20_pre.json` pre-decision snapshot. The `keeps` count was not read
  as an outcome; the audit reads it at the §10 stage admission.

## §10 classification (by exception class and location)

- **31 `class_weight` value validation**: 25 quoted `'None'` and 6 lowercase `'none'`; allowed
  `['None', 'balanced']`.
- **6 `scaler` value validation**: `scaler='robust'`; allowed `['minmax', 'none', 'standard']`.
- **12 `C` range validation**: below `[0.001, 100.0]` — four `0.0005`, three `0.0001`, two
  `0.0008`, two `0.0009`, one `0.0007`.
- **1 `model_type` value validation**: `model_type='svc'`; allowed
  `['gradient_boosting', 'logistic_regression', 'random_forest']`.
- All 50 are proposal-induced value validation with `FAILURE_CATEGORY=invalid_config`, no
  traceback and no host cause. **6 `proposal_precondition_failed`** and **54 rule skips** as
  above.
- **No other class:** no `host_kill`, `connection_lost`, `walltime`, `no_progress`,
  `server_lost`, `reset`, `budget_hit` or `oom`; no non-admitted `runtime_error`, and no
  `ParserError` this chunk.
- **Cumulative §10 rate:** 566/3,587 through chunk 10 (report 146) + 50/360 here =
  **616/3,947 = 15.607 %**, below 18.53 %. The stage-admission receipt is built from these
  class counts after all 14 seals and reviewed before the terminal audit.

## A5 forecast accounting

- **Chunk 11 is A3**, so it adds no A5 forecast or `prior_unavailable` count.
- Cumulative through chunk 11 remains **0/1,793 fresh forecasts** = **0.000 %** (chunk 10's
  295 fresh E1 forecasts included; STOP above 1 %). No `SidecarLost`, no health or forecast
  digest mismatch in chunk 11. Chunk 12's sidecar is ready with digest `a27ed3f1…`.

## Card share during chunk 11 and at the chunk-12 admission

- `chunk.json` records `other_processes_start = {count: 1, used_memory_mib: 3150}` and
  `other_processes_end = {count: 1, used_memory_mib: 3150}`; the co-tenant was another user's
  process on leased card 6, never touched and named here by count and memory only.
- R1-CARD-SHARE (1) and R1-D3B-SHARED-ADMISSION permit the share (34 GiB free floor satisfied at
  admission: 45,971 MiB free). No `budget_hit`/OOM exists, so §3.1 item 3 does not force a
  whole-chunk re-attempt.
- Chunk 12 was admitted after the chunk-11 release with `mode=shared free_mib=45971
  used_mib=3169 co_tenants=1 co_tenant_mib=3150`; the one-GPU-UUID binding and the CPU 64–79
  lease are unchanged.

## Seal, provenance and usage

| Item | Value |
|---|---|
| Chunk | `11-A3-openml_sonar`, start 15:19:45Z, end 16:31:47Z |
| Card / GPU | Ada card 6, `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`, driver `545.23.08` |
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05` |
| Session | tmux `d3b-prod-20261208-a-a05` (journal key `d3b-prod-20261208-a-a05`) |
| Wrapper / launcher | `c486f284…` / `384f14ca…` (accepted attempt-05 prep) |
| Expected-seal allowlist | `a065e22f…` (tags 01–08) |
| Prior roots / held / start tag | attempt-03 : attempt-04 / `8.719179` / `09` |
| Prior seals | eight `chunk_skip_sealed` lines (01–07 a03, 08 a04), all allowlisted |
| Seal | `SHA256SUMS` sha256 `28c22029818fb0462b103d5ac8447f8ff6dea80c24125ff6f828c6c4b7e87c52`; `sha256sum -c --strict` rc 0 (1,298 entries) |
| Retry ledger | `attempts: [{a05, current}]`; no tag-11 `retry_ledger_install` |
| Usage | `{"chunks_done":11,"held_device_hours_total":12.124764,...}` |
| Disk | `/data1` 2.3 T free (66 % used) |

The 45 h reporting threshold under R1-NO-TIMEOUT (3) leaves **32.875236 h**
(45 − 12.124764) of held device time before the report is due.

## Step5 gate

| Check | Observed 16:33Z | Verdict |
|---|---|---|
| Accepted tip | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` ancestor of `origin/main` `8349f87e` | PASS |
| Config sha256 | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | PASS |
| `STEP_API_KEY` non-login | `ABSENT` | **BLOCKED** |
| Paid requests this round | 0 | — |

The reviewed sequence (`audit` → `estimate` → `smoke` → `infer` → `freeze` → independent
`FREEZE.json` acceptance → `score`) is not started; a paid request must not start without the
key. No Ada or deepthought capacity was taken from the terminal audit.

## Host state

| Host | Observation 16:33–16:35Z |
|---|---|
| Ada | Chunk 12 on card 6 (34,218 MiB used of 49,140 MiB, 100 %); cards 0–5 and 7 carry other users' processes (counts/MiB only, untouched); `/data1` 2.3 T free |
| `deepthought` | load 3.44 / 2.80 / 2.46; audit checkout pre-staged, `checkout-head.txt` = `052aa576…`; `condor_q` 1 own Paper A route-smoke job (not Paper B) |
| `deepthought` Step5 | `STEP_API_KEY` `ABSENT`; config hash PASS |
| TASL-2 | load 0.06; RTX 4090 353 MiB / 0 % |
| TASL-7 | load 0.00; RTX 4090 48 MiB / 0 % |

## Tests

No `r1/tests` run: this round made no code, wrapper or record change. Checks performed:
chunk-11 `SHA256SUMS` `sha256sum -c --strict` rc 0 over 1,298 entries; chunk-11 accounting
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
left the accepted attempt-05 launch tip unchanged. Reported chunk 11 immediately on its seal and
continued with the already-running chunk 12.

## What happens next

1. On the chunk-12 seal: per-campaign successes, §10 class counts, pooled rate, A5
   `prior_unavailable` counts, cap-ending counts, `budget_hit`/OOM versus co-tenants, any STOP.
2. Chunks 13–14 serially under the same halt rules; report at the 45 h threshold after
   32.875236 h more.
3. After all 14 seals: §10 stage-admission receipt → independent review → terminal audit at
   `052aa576` on `deepthought` (M2 `FINAL_OUT`; m3 D.3a-only reproduction; m4 start-config
   comparison; m5 completion receipt).
4. Step5 when `STEP_API_KEY` appears on `deepthought`: accepted `audit → estimate → smoke`
   (+ §9 dashboard check) `→ infer → freeze` → independent `FREEZE.json` acceptance `→ score`.
   Never take Ada or the deepthought capacity the terminal audit needs.

## Idle, running elsewhere and blocked

- **Running here:** attempt-05 chunk 12 (`A5`/`openml_sonar`), session
  `d3b-prod-20261208-a-a05`, run root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05`, card 6
  `GPU-3b36edea…`, started 16:31:50Z. Supervisor PID 2612872; proposer PID 3807470; sidecar
  PID 3807746. No other Paper B job.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`, host
  `Ada`, kind `tmux`, intent and submitted recorded at 13:06:11Z with remote_id
  `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`. No new intent or submission this round.
- **Running elsewhere:** foreign processes on Ada's other cards (counts/MiB only; untouched);
  one own Paper A route-smoke HTCondor job on `deepthought`; no Paper B HTCondor job.
- **Idle:** `deepthought` (audit checkout `052aa576` pre-staged), TASL-2, TASL-7.
- **Blocked:** chunks 13–14 on the preceding seals; the terminal audit on all 14 seals plus the
  reviewed admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) the chunk-12 seal and its §10 counts / A5
  `prior_unavailable`; (b) the a05 session, card-6 co-tenant and `usage.json` held total;
  (c) the `STEP_API_KEY` boolean; (d) **do not resubmit or duplicate attempt 05**.

## Capture

`reports/20261209-148-capture.txt` (git tips, journal/session IDs, chunk-11 per-campaign counts,
§10 class messages, seal check, card/co-tenant state, chunk-12 progress, Step5 gate, host state).
