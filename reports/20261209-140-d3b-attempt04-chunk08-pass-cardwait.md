# Compute 20261209-140 — D.3b attempt-04 chunk 08 PASS (18/18; 72 admitted worker failures; pooled 16.149 %); driver waits for card 0; Step5 key still absent

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-04 from tag 08) and
`compute/20261209-01` (Step5 blinded dev test; lower priority, key-blocked). Historical takeover
card `compute/20261126-00` has no pending action: kit c1 closed at `166db0eb` and expansion G.1b
sealed at `cbc86fc5`, so neither `compute/20261126-04` nor the G.1b launch card is current.

**Base.** `origin/main` `c153e904c4af51d62a321a460ac2c1302f5a99ba`; queue
`origin/coord/coordinator` `4901888935382c882b4a20824adcf9ab8cd9a74f` ("coord: card-share
classification rule for chunk 08"); report parent `origin/coord/compute` `5b4380963` (report 139).

**Next action (Compute).** Do not resubmit or duplicate attempt-04. Chunk 08 is sealed and the
driver is waiting for its pinned card 0 to become empty before chunk 09. Re-check `STEP_API_KEY`
each round. If the card stays busy for a long time, the coordinator decides whether to end the
attempt between chunks and move to another card (all eight Ada cards are currently occupied).

## Result (five lines)

- **Chunk 08 (`A5`/`openml_credit_approval`) PASS and sealed** at 10:44:05Z, rc 0: 18/18
  campaigns, 360/360 charged worker runs, **288 successes, 72 admitted worker failures**
  (71 `invalid_config` + one pre-admitted YAML `ParserError` mis-tagged `runtime_error`),
  6 pre-execution `proposal_precondition_failed` (no worker run; excluded from the denominator),
  111 rule skips, 0 value skips, 477 calls, 668,556 prompt / 65,371 completion tokens;
  wall 4,860.982 s; held 1.350273 h; cumulative **8.719179 h**.
- **No STOP.** Chunk-local failure rate 72/360 = **20.000 %**; pooled stage rate through chunk 08
  **463/2,867 = 16.149 %** (< 18.53 %). No non-admitted `runtime_error`, no timeout, no OOM.
- **Zero `budget_hit` (600 s) or OOM, so the card-share rule has no case to classify.** The
  recorded co-tenants are 0 at chunk start and 1 (3,256 MiB) at chunk end; a `budget_hit`/`oom`
  under `accounting.classify_worker_failure(..., card_other_processes=(0, 1))` would have been
  infrastructure, but there was none. **No §3.1 whole-chunk re-attempt is required.**
- **Seal verified:** `SHA256SUMS` sha256 `0a435dfac47f360565549277f95b29b41999d32dc1628b5da36cf97cfcf1c31b`;
  `sha256sum -c --strict SHA256SUMS` rc 0 over 1,232 entries (the 19 unlisted files are the
  chunk's own and the 18 campaign `SHA256SUMS` manifests). Prior held 7.368906 h, start tag 08,
  seven prior seals verified from attempt-03.
- **No new submission, lease, paid call or label read.** Step5: config hash
  `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` PASS; `STEP_API_KEY`
  absent in both non-login and `bash -lc` on `deepthought` at 11:59Z; 0 paid requests.

## Chunk 08 per-campaign counts

| Campaign | worker runs | success | invalid | precond | runtime | rule skips | calls | ended on |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `6201` | 20 | 14 | 6 | 1 | 0 | 8 | 29 | W |
| `6202` | 20 | 15 | 4 | 0 | 1 | 0 | 20 | W |
| `6203` | 20 | 17 | 3 | 1 | 0 | 5 | 26 | W |
| `6204` | 20 | 10 | 10 | 0 | 0 | 0 | 20 | W |
| `6205` | 20 | 17 | 3 | 0 | 0 | 5 | 25 | W |
| `6206` | 20 | 18 | 2 | 0 | 0 | 1 | 21 | W |
| `6207` | 20 | 17 | 3 | 0 | 0 | 17 | 37 | W |
| `6208` | 20 | 15 | 5 | 1 | 0 | 0 | 21 | W |
| `6209` | 20 | 18 | 2 | 0 | 0 | 2 | 22 | W |
| `6210` | 20 | 18 | 2 | 0 | 0 | 20 | 40 | W |
| `6211` | 20 | 16 | 4 | 1 | 0 | 1 | 22 | W |
| `6212` | 20 | 15 | 5 | 2 | 0 | 34 | 56 | W |
| `6213` | 20 | 11 | 9 | 0 | 0 | 2 | 22 | W |
| `6214` | 20 | 18 | 2 | 0 | 0 | 0 | 20 | W |
| `6215` | 20 | 18 | 2 | 0 | 0 | 0 | 20 | W |
| `6216` | 20 | 18 | 2 | 0 | 0 | 0 | 20 | W |
| `6217` | 20 | 18 | 2 | 0 | 0 | 2 | 22 | W |
| `6218` | 20 | 15 | 5 | 0 | 0 | 14 | 34 | W |
| **total** | **360** | **288** | **71** | **6** | **1** | **111** | **477** | 18 W / 0 cap |

- `keeps` 113; `duplicates_proposed` 111 (= the rule skips); `duplicates_executed` 0; distinct
  configs executed 288; value skips 0. Minimum per-campaign success count is 10 (`s6204`), so the
  zero-success halt rule does not fire. All 18 campaigns ended on the worker cap (20 runs); none
  reached the 80-call cap; the maximum is 56 calls (`s6212`).

## §10 classification (by exception class and location)

- **71 `invalid_config`, all proposal-induced value validation** (no traceback, no host cause):
  `class_weight` 27 (21 `'None'`, 4 `'none'`, 1 `=1`, 1 `=62`), `imputer` 22
  (17 `'mean'`, 5 `'median'`), `C` out of range 14 (1000/500/250/200/150/120),
  `scaler='robust'` 7, `model_type='svc'` 1.
- **One `runtime_error`: `ParserError: while parsing a flow mapping`** in the truncated
  `class_weight` value (`<unicode string>` line 6 column 15 / line 7 column 7). This is the
  pre-admitted truncated-YAML class of rev 7 §10, counted as `invalid_config`, not a
  non-admitted runtime error.
- **No other class:** no non-admitted `runtime_error`, no `host_kill`, `reset`,
  `connection_lost`, `walltime`, `no_progress`, `server_lost`, and no `budget_hit`/`oom`.
- **6 `proposal_precondition_failed`** are pre-execution invalid under
  R1-EXAM-B1-MODEL-OUTPUT-INVALID: the LLM call is charged, no worker ran, and they are excluded
  from the worker-run denominator (as in reports 134–139).
- **Cumulative §10 rate:** 391/2,507 through chunk 07 (report 134) + 72/360 here =
  **463/2,867 = 16.149 %**, below 18.53 %. The stage-admission receipt will be built from these
  class counts after all 14 seals and reviewed before the terminal audit.

## Card share during chunk 08 (coordinator rule, 9 Dec 13:55)

- `chunk.json` records `other_processes_start = {count: 0, used_memory_mib: 0}` and
  `other_processes_end = {count: 1, used_memory_mib: 3256}`. At 11:01Z card 0 held
  `jzhan744` PID 1404791 (`run_bake.py`, 3,256 MiB); it appeared ~09:37Z and was never touched.
- R1-CARD-SHARE permits the share. Under `accounting.classify_worker_failure`, the recorded
  `(0, 1)` co-tenant counts would classify any `budget_hit`/`oom` as infrastructure — but the
  chunk has **zero** such runs. The maximum per-run wall is 8.0 s (budget 600 s) and no OOM
  occurred. **No infrastructure-classified run exists, so §3.1 item 3 does not force a whole-chunk
  re-attempt; chunk 08 stands.**
- A5 forecast accounting: **270 fresh forecasts** carry the frozen prior digest `a27ed3f1…`
  (all E1; no fresh E2), plus 18 first-trial `no_features` priors; reply-level
  `prior_unavailable` fallbacks **0**. Cumulative **0/1,498 = 0.000 %** (STOP above 1 %). No
  `SidecarLost` or digest-mismatch event in the sealed chunk.

## Seal, provenance and the card wait

| Item | Value |
|---|---|
| Chunk | `08-A5-openml_credit_approval`, start 09:23:04Z, end 10:44:05Z |
| Card / GPU | Ada card 0, `GPU-9be33fd1-8eeb-497d-772a-87362d6720be`, driver `545.23.08` |
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04` |
| Session | tmux `d3b-prod-20261208-a-a04` (journal key `d3b-prod-20261208-a-a04`) |
| Wrapper (D2) | `f683133323e208363bb3aac635c09ba156a23edc6ab7099f9b6484205bbbb3ff` |
| `start_supervisor.sh` | `f8f732811f013898a3c5347dc6bf93471fcb669bdfa1b26fc38b715e8a1ec0a8` |
| Expected-seal allowlist | `e27ad07ef7a75419b5e8dd0d892938de98155ebcd64f5594a842bae63b98611c` |
| Prior root / held / start tag | attempt-03 / `7.368906` / `08` |
| Seal | `SHA256SUMS` sha256 `0a435dfa…`; `sha256sum -c --strict` rc 0 (1,232 entries) |
| Retry ledger | `a04 current`; no tag-08 `retry_ledger_install` |
| Usage | `{"chunks_done":8,"held_device_hours_total":8.719179,...}` |
| Disk | `/data1` 2.3 T free (66 % used) |

**Card wait.** `driver.log`: `chunk_end` 10:44:05Z → `sealed … 0a435dfa…` → `card_released`
10:45:06Z → `card_wait index=0 uuid=GPU-9be33fd1… used=3275 pids=1404791 sleep=60s` every 60 s
through the 11:01Z snapshot. No `chunks/09-*` exists yet. The driver will admit card 0 when it
is empty; all eight Ada cards were occupied at 11:01Z (card 0 `jzhan744` 3,256 MiB 97 %; cards 1–2
`jzhan744`; cards 3–5 three large `vla-reasoning` jobs; cards 6–7 `jzhan744`). The wait is about
16 minutes so far; ending the attempt between chunks to change cards is the coordinator's call.

## Step5 gate

| Check | Observed 11:59Z | Verdict |
|---|---|---|
| Accepted tip | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` (main `c153e904c`) | PASS |
| Config sha256 | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | PASS |
| `STEP_API_KEY` non-login | `False` | **BLOCKED** |
| `STEP_API_KEY` `bash -lc` | `False` | **BLOCKED** |
| Paid requests this round | 0 | — |

The reviewed sequence was not started: the card gates `audit`/`estimate`/`smoke`/`infer` on both
conditions, and the accepted sequence is a single reviewed path.

## Host state

| Host | Observation |
|---|---|
| `deepthought` | load 1.05; `condor_q` 0 jobs at 11:00Z (a Paper A route smoke `760329.0` ran and finished during the round; no Paper B job) |
| Ada | attempt-04 on card 0; all eight cards foreign-occupied as above; no Paper B process besides the waiting driver |
| TASL-2 | load 0.09; GPU 353 MiB / 0 % |
| TASL-7 | load 0.00; GPU 48 MiB / 0 % |

## Tests

No new `r1/tests` run: this round only sealed and read a production chunk and host state; no
Python, wrapper or record bytes changed. Seal integrity was checked with
`sha256sum -c --strict SHA256SUMS` (rc 0, 1,232 entries). Inherited, not rerun: the Step5 full
suite at `7d77b4de3` reports 81 identical failure IDs against base `5c62ca5f` (card
`compute/20261209-01`; report 132); attempt-04's D1 fresh-clone record check (43/43) and the D2
wrapper diff were accepted in report 137.

## Review verdict

**D.3b:** operational report under the signed `R1-D3B-LAUNCH` note (sha256
`3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`). No independent review is
claimed for a chunk; the coordinator’s review tier is the §10 stage-admission receipt after chunk 14,
then the terminal audit (m2–m5). **Step5:** ACCEPTED @ `7d77b4de` (review `fbfdfe3e`, coordinator
`76acf80d2`); not run because the key is absent.

## What happens next

1. Wait for card 0 to become empty; the driver then admits and starts chunk 09
   (`A3`/`openml_credit_approval`, seeds 6201–6218) automatically. **Do not resubmit attempt-04.**
2. On the chunk-09 seal: report per-campaign success counts, §10 class counts, pooled rate, and
   any STOP. Chunks 09–14 then follow one at a time.
3. After all 14 seals: build the §10 stage-admission receipt from the per-chunk class counts,
   route the independent review, then run the terminal audit at `052aa576` on `deepthought`
   (M2 `FINAL_OUT` before `finish`; m3 D.3a-only reproduction; m4 126-instance start-config
   comparison; m5 completion receipt and exit).
4. Step5 once `STEP_API_KEY` is present: the reviewed `audit` → `estimate` → `smoke` (+ §9
   dashboard check) → `infer` → `freeze` → independent `FREEZE.json` acceptance → `score`.
   Never take Ada or the deepthought capacity the audit needs.

## Idle, running elsewhere and blocked

- **Running here:** attempt-04 driver in `d3b-prod-20261208-a-a04`, waiting for card 0
  (`GPU-9be33fd1…`); run root `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04`;
  journal key `d3b-prod-20261208-a-a04` (outer waiter `a04-launch-wait`, pane pid 1218797).
- **Running elsewhere:** foreign `jzhan744` processes on Ada cards 0–2 and 6–7 and three large
  `vla-reasoning` jobs on cards 3–5 (other users; never touched). No Paper B HTCondor job.
- **Idle:** `deepthought` (audit checkout pre-staged), TASL-2, TASL-7.
- **Blocked:** chunk 09 on card 0 becoming empty; chunks 10–14 on each preceding seal; the terminal
  audit on all 14 seals plus the reviewed admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) whether chunk 09 started/sealed and its §10 counts; (b) the
  card-0 wait duration and whether the coordinator wants a between-chunk card change;
  (c) the `STEP_API_KEY` boolean on `deepthought`; (d) **do not resubmit a04** — the run root,
  session, chunk 08 seal and (when admitted) chunk 09 already exist under the same attempt.

## Decided alone

Did not submit, resubmit, stop or restart anything; did not touch the foreign co-tenant or any
other user's process. Classified the single `runtime_error` as the pre-admitted YAML `ParserError`
from its text and location, and counted only rows carrying the frozen prior digest as fresh A5
forecasts. Ended the round at the seal/card-wait boundary because chunk 09 is card-blocked and the
remaining work is sequential.

## Capture

`reports/20261209-140-capture.txt` (host times, tmux, verbatim `driver.log` tail, chunk status and
usage, seal check, per-campaign counts, failure classes, `nvidia-smi` per-GPU mapping, deepthought
key/config/queue, TASL state).
