# Compute 20261209-141 — no runnable card: D.3b attempt-04 chunk 09 waits on Ada card 0; Step5 key still absent

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-04 from tag 08) and
`compute/20261209-01` (Step5 blinded dev test; lower priority, key-blocked). The historical
takeover card `compute/20261126-00` has no pending action: kit c1 closed at `166db0eb` and
expansion G.1b sealed at `cbc86fc5`, so `compute/20261126-04` and the G.1b launch card are not
current.

**Base.** `origin/main` `c153e904c4af51d62a321a460ac2c1302f5a99ba`; queue
`origin/coord/coordinator` `6e85443f0192af7c609aa6b1858a32da640a9e91` ("coord: chunk 08 PASS;
waiting for card", 12:25 CET); report parent `origin/coord/compute` `fc5f38bc6` (report 140).
No new coordinator commit or card was published between 12:25 CET and this round's fetch at
11:52Z.

**Next action (Compute).** Do not resubmit or duplicate attempt-04. The chunk-09 admission wait
continues: the driver re-checks its pinned card 0 every 60 s and starts chunk 09 automatically
when the card is empty. Re-check `STEP_API_KEY` and the card each round.

## Result (five lines)

- **No new chunk.** Only `chunks/08-A5-openml_credit_approval` exists under attempt-04;
  `usage.json` is unchanged (`chunks_done: 8`, `held_device_hours_total: 8.719179`). The driver
  (`run_d3b_prod_20261208a.sh`, PID 1278561) is alive and its last event is
  `card_wait index=0 … used=3371 pids=1404791 sleep=60s` at 11:51:25Z; its child is `sleep 60`.
  The wait is about 66 minutes (card released 10:45:06Z after the chunk-08 seal).
- **Card 0 is still foreign-occupied.** PID 1404791 (`jzhan744`, `run_bake.py`) holds
  `GPU-9be33fd1…` with 3,352 MiB at 97 %. All eight Ada cards are occupied; the other
  occupants are `jzhan744` on cards 1–2 and 6–7 and three large `vla-reasoning` jobs on cards
  3–5 (22.1–22.7 GiB each). None was touched. R1-CARD-SHARE permits sharing, but the reviewed
  chunk admission requires an empty card.
- **Cumulative D.3b state unchanged:** 8/14 chunks sealed, 463/2,867 charged worker runs failed
  (16.149 %, below the 18.53 % STOP), no non-admitted `runtime_error`. The next chunk is 09
  (`A3`/`openml_credit_approval`, seeds 6201–6218).
- **Step5 remains key-blocked.** `STEP_API_KEY` is absent in both the non-login and `bash -lc`
  environments on `deepthought` at 11:51Z. The config hash passes
  (`f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf`), the accepted code tip
  `7d77b4de…` is on `main`, and **0 paid requests** were made. No Step5 process was started.
- **Hosts otherwise idle:** `deepthought` load 1.01, `condor_q` 0 jobs; TASL-2 and TASL-7 GPUs
  at 353 MiB / 48 MiB idle. No Paper B job is running elsewhere.

## Card-0 wait and duplicacy check

| Item | Observation 11:51Z |
|---|---|
| Attempt-04 root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04` |
| Driver | PID 1278561, `run_d3b_prod_20261208a.sh`, elapsed 2 h 28 m, alive |
| Session | tmux `d3b-prod-20261208-a-a04` (journal key `d3b-prod-20261208-a-a04`) |
| Last chunk event | `chunk_end tag=08 rc=0 held=1.350273 total_held=8.719179` at 10:44:05Z |
| Seal | `sealed … sha256=0a435dfa…` at 10:44:05Z; `card_released` 10:45:06Z |
| Wait | `card_wait index=0 uuid=GPU-9be33fd1… used=3371 pids=1404791` every 60 s |
| Chunk 09 dir | absent (no `chunks/09-*`) |
| Retry ledger | `a04 current`; no tag-08 `retry_ledger_install` |
| Held | 8.719179 h usage (plus attempt-01 0.0203 h in the disclosed total) |

- No second attempt-04 root, session, driver or chunk-09 process exists. The attempt-04 launch
  (`start tag 08`, `prior_held=7.368906`, expected-seal allowlist `e27ad07e…`) is unchanged. The
  seven prior chunks are still resolved from attempt-03 (`source=prior_root`).
- **Seal integrity rechecked:** `SHA256SUMS` sha256
  `0a435dfac47f360565549277f95b29b41999d32dc1628b5da36cf97cfcf1c31b`;
  `sha256sum -c --strict SHA256SUMS` rc 0 (`chunk.json`, `retry_ledger.json`, `summary.json`
  OK in the tail; the full 1,232-entry check was already rc 0 in report 140 and the seal hash is
  identical).

## Step5 gate

| Check | Observed 11:51Z | Verdict |
|---|---|---|
| Accepted tip | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` on `main` (`c153e904c`) | PASS |
| Config sha256 | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | PASS |
| `STEP_API_KEY` non-login | `False` | **BLOCKED** |
| `STEP_API_KEY` `bash -lc` | `False` | **BLOCKED** |
| Paid requests this round | 0 | — |

The reviewed sequence (`audit` → `estimate` → `smoke` → `infer` → `freeze` → independent
`FREEZE.json` acceptance → `score`) is not started; it is gated on both conditions, and a paid
request must not start without the key. No Ada or deepthought capacity was taken from the
terminal audit.

## Host state

| Host | Observation |
|---|---|
| Ada | attempt-04 driver waiting on card 0; all eight cards foreign-occupied (details above); no Paper B process besides the waiting driver |
| `deepthought` | load 1.01; `condor_q` 0 jobs at 11:51Z; audit checkout remains pre-staged |
| TASL-2 | load 0.15; GPU 353 MiB / 0 % |
| TASL-7 | load 0.02; GPU 48 MiB / 0 % |

## Tests

No `r1/tests` run: this round made no code, wrapper or record change. The only check was the
chunk-08 seal recheck above (`sha256sum -c --strict`, rc 0). Inherited, not rerun: the Step5 full
suite at `7d77b4de` reports 81 identical failure IDs against base `5c62ca5f` (report 132), and
the attempt-04 D1 record check (43/43) and D2 wrapper diff were accepted in report 137.

## Review verdict

**D.3b:** operational report under the signed `R1-D3B-LAUNCH` note (sha256
`3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`). No independent review is
claimed for a chunk; the coordinator's review tier is the §10 stage-admission receipt after
chunk 14, then the terminal audit (m2–m5). **Step5:** ACCEPTED @ `7d77b4de` (review
`fbfdfe3e`, coordinator `76acf80d2`); not run because the key is absent.

## What happens next

1. Wait for card 0 to become empty; the driver then admits and starts chunk 09
   (`A3`/`openml_credit_approval`) automatically. **Do not resubmit attempt-04.** If the wait
   persists, the coordinator decides whether to end the attempt between chunks to change cards;
   all eight cards are occupied now, so a change would not help yet.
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
  journal key `d3b-prod-20261208-a-a04`; driver PID 1278561.
- **Running elsewhere:** foreign `jzhan744` processes on Ada cards 0–2 and 6–7 and three large
  `vla-reasoning` jobs on cards 3–5 (other users; never touched). No Paper B HTCondor job.
- **Idle:** `deepthought` (audit checkout pre-staged), TASL-2, TASL-7.
- **Blocked:** chunk 09 on card 0 becoming empty; chunks 10–14 on each preceding seal; the
  terminal audit on all 14 seals plus the reviewed admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) whether chunk 09 started/sealed and its §10 counts; (b) the
  card-0 wait duration and whether the coordinator wants a between-chunk card change;
  (c) the `STEP_API_KEY` boolean on `deepthought`; (d) **do not resubmit a04** — the run root,
  session, chunk 08 seal and (when admitted) chunk 09 already exist under the same attempt.

## Decided alone

Did not submit, resubmit, stop or restart anything; did not touch the foreign co-tenant or any
other user's process; did not start Step5. Rechecked the seal, the driver and the two gate
conditions, and ended the round because chunk 09 is card-blocked and the remaining work is
sequential.

## Capture

`reports/20261209-141-capture.txt` (host times, git tips, tmux, driver events and verbatim
`driver.log` tail, usage, seal recheck, per-GPU mapping and card-0 owner, `deepthought` key
booleans / load / queue, TASL-2 and TASL-7 state, Step5 config hash and accepted-tip ancestry).
