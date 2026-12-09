# Compute 20261209-144 — D.3b attempt-05 chunk 09 PASS (18/18; 56 admitted `invalid_config`; pooled 16.083 %); chunk 10 running on a shared card; Step5 key absent

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-05 from tag 09) and
`compute/20261209-01` (Step5 blinded dev test; lower priority, key-blocked, nothing started).
The historical takeover card `compute/20261126-00` has no pending action: kit c1 closed at
`166db0eb` and expansion G.1b sealed at `cbc86fc5`, so `compute/20261126-04` and the G.1b
launch card are not current.

**Base.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160`; queue
`origin/coord/coordinator` `969918196114634cb0c456b42cd216e1870c6b5f` ("coord: attempt 05
launched", 14:25 CET); report parent `origin/coord/compute` `91ccbde56` (report 143).

**Branch.** `compute-20261209-round144`, report-only (this report and its capture) on top of
`origin/coord/compute` `91ccbde56`; pushed to `origin/coord/compute` and as
`origin/compute-20261209-round144`. No `docs/` record is added for a per-chunk operational
report; the launch record is the accepted `compute-20261209-d3b-attempt05-launch` @ `0143faf39`.

**Next action (Compute).** Chunk 10 (`A5`/`openml_ionosphere`) is running in the detached
session `d3b-prod-20261208-a-a05`. Report it on its seal with per-campaign successes, §10 class
counts, pooled rate, A5 `prior_unavailable` and cap-ending counts, and co-tenants. Then chunks
11–14 one at a time. Do not resubmit or duplicate attempt 05. Re-check `STEP_API_KEY` each round.

## Result (five lines)

- **Chunk 09 (`A3`/`openml_ionosphere`) PASS and sealed** at 14:11:31Z, rc 0: 18/18 campaigns,
  **360/360 charged worker runs, 304 successes, 56 admitted `invalid_config`**, 10
  pre-execution `proposal_precondition_failed` (no worker run; excluded from the denominator),
  66 rule skips (duplicate proposals, not executed), 436 calls; wall 3,909 s; held 1.086043 h;
  cumulative **9.805222 h**.
- **No STOP.** Chunk-local failure rate 56/360 = **15.556 %**; pooled stage rate through chunk 09
  **519/3,227 = 16.083 %** (< 18.53 %). All 18 campaigns ended on the worker cap (20 runs), none
  on the 80-call cap (max 67); minimum per-campaign success 12 (`s6211`), so the zero-success
  halt rule did not fire.
- **Zero `budget_hit` (600 s) or OOM.** Maximum worker wall is 2.0 s. The recorded co-tenants are
  0 at chunk start and 1 (3,054 MiB) at end; with no `budget_hit`/OOM there is no case to classify
  under the card-share rule and **no §3.1 whole-chunk re-attempt is required**. Chunk 09 stands.
- **Chunk 10 started on a shared card.** `A5`/`openml_ionosphere` `chunk_start` 14:11:34Z on
  card 6, `mode=shared free_mib=46067 used_mib=3073 co_tenants=1 co_tenant_mib=3054`; sidecar
  ready 14:12:08Z with digest `a27ed3f1…`. This is the first chunk admitted under
  R1-D3B-SHARED-ADMISSION (≥ 34 GiB free floor satisfied).
- **No new submission, lease, paid call or label read; no outcome value read.** Step5: accepted
  code `7d77b4de` on `main`, config hash `f62c8fb1…` PASS, `STEP_API_KEY` absent on
  `deepthought` at 14:14Z; **0 paid requests**.

## Chunk 09 per-campaign counts

| Campaign | worker runs | success | invalid | precond | rule skips | calls | ended on |
|---|---:|---:|---:|---:|---:|---:|---|
| `6201` | 20 | 18 | 2 | 0 | 1 | 21 | W |
| `6202` | 20 | 16 | 4 | 0 | 2 | 22 | W |
| `6203` | 20 | 19 | 1 | 1 | 1 | 22 | W |
| `6204` | 20 | 18 | 2 | 1 | 0 | 21 | W |
| `6205` | 20 | 16 | 4 | 1 | 46 | 67 | W |
| `6206` | 20 | 15 | 5 | 0 | 2 | 22 | W |
| `6207` | 20 | 17 | 3 | 1 | 2 | 23 | W |
| `6208` | 20 | 18 | 2 | 0 | 1 | 21 | W |
| `6209` | 20 | 16 | 4 | 0 | 1 | 21 | W |
| `6210` | 20 | 17 | 3 | 4 | 2 | 26 | W |
| `6211` | 20 | 12 | 8 | 1 | 0 | 21 | W |
| `6212` | 20 | 17 | 3 | 0 | 1 | 21 | W |
| `6213` | 20 | 20 | 0 | 0 | 4 | 24 | W |
| `6214` | 20 | 18 | 2 | 1 | 1 | 22 | W |
| `6215` | 20 | 14 | 6 | 0 | 1 | 21 | W |
| `6216` | 20 | 16 | 4 | 0 | 1 | 21 | W |
| `6217` | 20 | 18 | 2 | 0 | 0 | 20 | W |
| `6218` | 20 | 19 | 1 | 0 | 0 | 20 | W |
| **total** | **360** | **304** | **56** | **10** | **66** | **436** | 18 W / 0 cap |

- The 66 rule skips are `control_decision` `skip` events: duplicate proposals not executed
  (wall 0.0 s, no patch hash); they are outside the 360 worker-run denominator, exactly as in
  reports 134–140.
- The 10 `proposal_precondition_failed` are pre-execution invalid under
  R1-EXAM-B1-MODEL-OUTPUT-INVALID ("structured edit is a no-op: `class_weight` already equals
  balanced"): the LLM call is charged, no worker ran, and they are excluded from the worker-run
  denominator.
- All 18 campaigns carry the `w20_pre.json` pre-decision snapshot. The `keeps` count was not read
  as an outcome; the audit reads it at the §10 stage admission.

## §10 classification (by exception class and location)

- **56 `invalid_config`, all proposal-induced value validation**, no traceback and no host cause:
  `class_weight` 53 (33 quoted `'None'`, 18 `'none'`, one `61`, one `1.2`; allowed
  `['None', 'balanced']`) and `scaler='robust'` 3 (allowed `['minmax', 'none', 'standard']`).
- **No other class:** no non-admitted `runtime_error`, no `ParserError`, no `host_kill`, `reset`,
  `connection_lost`, `walltime`, `no_progress`, `server_lost`, and no `budget_hit` or `oom`.
- **10 `proposal_precondition_failed`** as above.
- **Cumulative §10 rate:** 463/2,867 through chunk 08 (report 140) + 56/360 here =
  **519/3,227 = 16.083 %**, below 18.53 %. The stage-admission receipt is built from these class
  counts after all 14 seals and reviewed before the terminal audit.

## Card share during chunk 09 and at the chunk-10 admission

- `chunk.json` records `other_processes_start = {count: 0, used_memory_mib: 0}` and
  `other_processes_end = {count: 1, used_memory_mib: 3054}`. At capture card 6 held our proposer
  (21,682 MiB) and sidecar (9,360 MiB) plus one foreign process (3,054 MiB, PID 2685884); it was
  never touched and is named here by count and memory only.
- R1-CARD-SHARE permits the share. Under `accounting.classify_worker_failure`, the recorded
  `(0, 1)` co-tenant counts would classify a `budget_hit`/`oom` as infrastructure — but the
  chunk has **zero** such runs (max wall 2.0 s, no OOM). **No infrastructure-classified run
  exists, so §3.1 item 3 does not force a whole-chunk re-attempt.**
- Chunk 10 was admitted after the chunk-09 release with `mode=shared free_mib=46067 used_mib=3073
  co_tenants=1 co_tenant_mib=3054`, i.e. above the signed 34 GiB floor; the one-GPU-UUID binding
  and the CPU 64–79 lease are unchanged.
- A5 forecast accounting belongs to chunk 10, not chunk 09 (`A3` has no sidecar priors). The
  chunk-10 sidecar is ready with the frozen prior digest `a27ed3f1…`; its `prior_unavailable`
  count will be reported on the chunk-10 seal.

## Seal, provenance and usage

| Item | Value |
|---|---|
| Chunk | `09-A3-openml_ionosphere`, start 13:06:22Z, end 14:11:31Z |
| Card / GPU | Ada card 6, `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`, driver `545.23.08` |
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05` |
| Session | tmux `d3b-prod-20261208-a-a05` (journal key `d3b-prod-20261208-a-a05`) |
| Wrapper / launcher | `c486f284…` / `384f14ca…` (accepted attempt-05 prep) |
| Expected-seal allowlist | `a065e22f…` (tags 01–08) |
| Prior roots / held / start tag | attempt-03 : attempt-04 / `8.719179` / `09` |
| Prior seals | eight `chunk_skip_sealed` lines (01–07 a03, 08 a04), all allowlisted |
| Seal | `SHA256SUMS` sha256 `19d2fb6d910176e1597dedbb77ad97794c795daa17d985110cedc3d88e0e0791`; `sha256sum -c --strict` rc 0 (1,195 entries) |
| Retry ledger | `attempts: [{a05, current}]`; no tag-09 `retry_ledger_install` |
| Usage | `{"chunks_done":9,"held_device_hours_total":9.805222,...}` |
| Disk | `/data1` 2.3 T free (66 % used) |

The 45 h reporting threshold under R1-NO-TIMEOUT (3) leaves **35.194778 h**
(45 − 9.805222) of held device time before the report is due.

## Step5 gate

| Check | Observed 14:14Z | Verdict |
|---|---|---|
| Accepted tip | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` on `main` (`8349f87e`) | PASS |
| Config sha256 | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | PASS |
| `STEP_API_KEY` non-login | `False` (`python3 -c '... bool(os.environ.get(...))'`) | **BLOCKED** |
| Paid requests this round | 0 | — |

The reviewed sequence (`audit` → `estimate` → `smoke` → `infer` → `freeze` → independent
`FREEZE.json` acceptance → `score`) is not started; a paid request must not start without the
key. No Ada or deepthought capacity was taken from the terminal audit.

## Host state

| Host | Observation 14:13–14:14Z |
|---|---|
| Ada | Chunk 10 running on card 6; cards 0–5 and 7 carry other users' processes (counts/MiB only, untouched); `/data1` 2.3 T free |
| `deepthought` | load 1.25; audit checkout pre-staged, `checkout-head.txt` = `052aa576…`; one own Paper A route-smoke HTCondor job running (`paper-a-route-smokes/pa-19-ft-20261207-r24`), not Paper B; no Paper B HTCondor job |
| `deepthought` Step5 | `STEP_API_KEY_PRESENT False`; config hash PASS |
| TASL-2 | load 0.35; GPU 353 MiB / 0 % |
| TASL-7 | load 0.00; GPU 48 MiB / 0 % |

## Tests

No `r1/tests` run: this round made no code, wrapper or record change. Checks: chunk-09
`SHA256SUMS` `sha256sum -c --strict` rc 0 over 1,195 entries; chunk-09 accounting derived only
from the sealed `chunk.json`, `summary.json`, `runs.jsonl` and `events.jsonl` status/class fields
(no metric or outcome value); seal hash matches the driver log. Inherited, not rerun: the
attempt-05 launch record review (ACCEPTED @ `0143faf39`, report 143) and the accepted prep hashes
`c486f284` / `384f14ca` / `a065e22f`.

## Review verdict

**D.3b:** operational report under the signed `R1-D3B-LAUNCH` note (sha256
`3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`). No independent review is
claimed for a chunk; the coordinator's review tier is the §10 stage-admission receipt after
chunk 14, then the terminal audit (M2 `FINAL_OUT` before `finish`; m3 D.3a-only reproduction;
m4 start-config comparison; m5 completion receipt). **Step5:** ACCEPTED @ `7d77b4de` (review
`fbfdfe3e`); not run because the key is absent.

## Decided alone

Did not submit, resubmit, stop or restart anything; did not touch the co-tenant or any other
user's process; did not start Step5; read only accounting metadata from the sealed chunk and
left the accepted attempt-05 launch tip unchanged. Reported chunk 09 immediately on its seal and
continued with the already-running chunk 10.

## What happens next

1. On the chunk-10 seal: per-campaign successes, §10 class counts, pooled rate, A5
   `prior_unavailable` fraction (signed 1 % STOP), cap-ending counts, `budget_hit`/OOM versus
   co-tenants, any STOP.
2. Chunks 11–14 serially under the same halt rules; report at the 45 h threshold after
   35.194778 h more.
3. After all 14 seals: §10 stage-admission receipt → independent review → terminal audit at
   `052aa576` on `deepthought` (M2 `FINAL_OUT`; m3 D.3a-only reproduction; m4 start-config
   comparison; m5 completion receipt).
4. Step5 when `STEP_API_KEY` appears on `deepthought`: accepted `audit → estimate → smoke`
   (+ §9 dashboard check) `→ infer → freeze` → independent `FREEZE.json` acceptance `→ score`.
   Never take Ada or the deepthought capacity the terminal audit needs.

## Idle, running elsewhere and blocked

- **Running here:** attempt-05 chunk 10 (`A5`/`openml_ionosphere`), session
  `d3b-prod-20261208-a-a05`, run root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05`, card 6
  `GPU-3b36edea…`, started 14:11:34Z. Supervisor PID 2612872; proposer PID 3028779; sidecar
  PID 3029141. No other Paper B job.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`, host
  `Ada`, kind `tmux`, intent and submitted recorded at 13:06:11Z with remote_id
  `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`. No new intent or submission this round.
- **Running elsewhere:** foreign processes on Ada cards 0–5 and 7 (counts/MiB only; untouched);
  one own Paper A route-smoke HTCondor job on `deepthought`; no Paper B HTCondor job.
- **Idle:** TASL-2, TASL-7; `deepthought` otherwise (audit checkout pre-staged).
- **Blocked:** chunks 11–14 on the preceding seals; the terminal audit on all 14 seals plus the
  reviewed admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) chunk-10 seal and its §10/A5 counts; (b) the a05 session and
  `usage.json` held total (started at 8.719179, now 9.805222); (c) the `STEP_API_KEY` boolean;
  (d) **do not resubmit or duplicate attempt 05**.

## Capture

`reports/20261209-144-capture.txt` (git tips, journal IDs, chunk-09 accounting, seal check,
per-campaign counts, card/co-tenant state, Step5 gate, host state).
