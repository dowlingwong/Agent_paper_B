# Compute 20261209-147 — no runnable card: D.3b attempt-05 chunk 11 running shared; Step5 key still absent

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
`origin/coord/compute` `23ab57ce920d3f1146839136b6ff1dc946d49adb` (report 146).

**Branch.** `compute-20261209-round147`, report-only (this report and its capture) on top of
`origin/coord/compute` `23ab57ce9`; pushed to `origin/coord/compute` and as
`origin/compute-20261209-round147`. No code, wrapper, launch or record byte is changed.

**Next action (Compute).** On the chunk-11 seal, report per-campaign successes, §10 class
counts, the pooled rate, cap-ending counts and co-tenants. Chunk 11 is A3, so there are no A5
forecast counts. Then chunks 12–14 serially. Do not resubmit or duplicate attempt 05. Re-check
`STEP_API_KEY` each round.

## Result (five lines)

- **Chunk 11 is still running, not sealed.** `A3`/`openml_sonar` started 15:19:45Z on Ada
  card 6 (`GPU-3b36edea…`), session `d3b-prod-20261208-a-a05`, admitted under
  R1-D3B-SHARED-ADMISSION (`mode=shared free_mib=45971 used_mib=3169 co_tenants=1`).
- **Progress at 16:01:11Z:** 11 of 18 campaign directories present, 10 with `summary.json`;
  campaign `s6211` is the current one (directory mtime 16:01Z). No `SHA256SUMS` under the chunk
  yet; `usage.json` still `chunks_done=10`, held total `10.923961 h` (unchanged from the
  chunk-10 seal). No STOP line in `driver.log`.
- **Step5 remains key-blocked.** Accepted tip `7d77b4de3` is an ancestor of `origin/main`; the
  config hash `f62c8fb1…` matches; `STEP_API_KEY` is `False` in the non-login environment on
  `deepthought` at 16:00:33Z. **0 paid requests, 0 Step5 processes.**
- **No new submission, lease, paid call, record change or label read; no outcome value read.**
  The running chunk was already submitted in report 143 and is not duplicated.
- **No other runnable Compute card.** The only gates are the chunk-11 seal, chunks 12–14, the
  post-14-seal stage-admission receipt plus terminal audit, and `STEP_API_KEY`.

## Chunk 11 accounting metadata (not an outcome read)

| Item | Observation 16:01:11Z |
|---|---|
| Session / key | tmux `d3b-prod-20261208-a-a05`; journal key `d3b-prod-20261208-a-a05` |
| Supervisor PID | 2612872 (`run_d3b_prod_20261208a.sh`); chunk campaign PID 3417477; proposer PID 3416624 |
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05` |
| Card / GPU | Ada card 6, `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`; 24,858 MiB used of 49,140 MiB |
| Admission | `chunk_start tag=11 … admit_mode=shared`; one foreign co-tenant, 3,150 MiB; untouched |
| Campaign dirs / summaries | 11 / 10 of 18 (`s6201`–`s6211`) |
| Chunk seal | not yet present |
| `usage.json` | `{"chunks_done":10,"held_device_hours_total":10.923961,...}` |
| 45 h reporting threshold | 34.076039 h of held device time remain (45 − 10.923961) |

The per-campaign, per-worker and §10 counts are deliberately not reported before the seal; the
chunk is sealed before any value is read, exactly as in reports 134–146.

## Step5 gate

| Check | Observation | Verdict |
|---|---|---|
| Accepted tip | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` ancestor of `origin/main` `8349f87e` | PASS |
| Config sha256 | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | PASS |
| `STEP_API_KEY` non-login | `False` at 16:00:33Z | **BLOCKED** |
| Paid requests this round | 0 | — |

No part of the reviewed `audit → estimate → smoke → infer → freeze → score` sequence was
started. The terminal-audit capacity on `deepthought` was not taken.

## Host state

| Host | Observation 16:00–16:01Z |
|---|---|
| Ada | Chunk 11 running on card 6; cards 0–5 and 7 carry other users' processes (counts/MiB only, untouched); `/data1` 2.3 T free |
| `deepthought` | load 1.01 / 1.03 / 0.95; one own Paper A route-smoke HTCondor job (`paper-a-route-smokes/pa-19-ft-20261207-r25`, not Paper B); no Paper B process; audit checkout pre-staged, `checkout-head.txt` = `052aa576…` |
| `deepthought` Step5 | `STEP_API_KEY` `False`; config hash PASS |
| TASL-2 | load 0.43 / 0.29 / 0.18; RTX 4090 353 MiB / 0 % |
| TASL-7 | load 0.03 / 0.03 / 0.00; RTX 4090 48 MiB / 0 % |

## Tests

No `r1/tests` run: this round made no code, wrapper or record change. Checks performed:
journal and session reconciliation (PIDs and run root), `usage.json` read, chunk-11 progress
counts only, `STEP_API_KEY` boolean (never printed), Step5 config `sha256sum`, and
`git merge-base --is-ancestor` for `166db0eb`, `cbc86fc5`, `7d77b4de` and `052aa576` against
`origin/main`. The chunk-10 seal and its review remain inherited from report 146, not rerun.

## Review verdict

No independent review is claimed for a monitoring round. D.3b chunk accounting is reviewed at
the §10 stage admission after chunk 14; the terminal audit then follows the accepted
`052aa576` checkout and its m2–m5 conditions. Step5 code is ACCEPTED at `7d77b4de`
(review `fbfdfe3e`); only the operational key is missing.

## Decided alone

Did not submit, resubmit, stop or restart anything; did not touch the co-tenant or any other
user's process; did not start Step5; did not open a campaign log or read an outcome value. Kept
the existing attempt-05 launch and its seals unchanged.

## What happens next

1. Chunk-11 seal: per-campaign worker successes, §10 exception-class counts and location,
   pooled stage failure rate against 18.53 %, worker-cap vs 80-call-cap endings, and
   `budget_hit`/OOM versus co-tenants.
2. Chunks 12–14 serially under the same halt rules; report at the 45 h threshold if reached.
3. After all 14 seals: §10 stage-admission receipt → independent review → terminal audit at
   `052aa576` on `deepthought` (M2 `FINAL_OUT`; m3 D.3a-only reproduction; m4 start-config
   comparison; m5 completion receipt).
4. Step5 when `STEP_API_KEY` appears on `deepthought`; never take the Ada/deepthought capacity
   the terminal audit needs.

## Idle, running elsewhere and blocked

- **Running here:** D.3b attempt-05 chunk 11 (`A3`/`openml_sonar`), session
  `d3b-prod-20261208-a-a05`, run root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05`, card 6
  `GPU-3b36edea…`, started 15:19:45Z. Supervisor PID 2612872; chunk campaign PID 3417477;
  proposer PID 3416624. No other Paper B job.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`, host
  `Ada`, kind `tmux`, intent and submitted recorded at 13:06:11Z with remote_id
  `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`. No new intent or submission this round.
- **Running elsewhere:** foreign processes on Ada's other cards (counts/MiB only; untouched);
  one own Paper A route-smoke HTCondor job on `deepthought`; no Paper B HTCondor job.
- **Idle:** `deepthought` (audit checkout `052aa576` pre-staged), TASL-2, TASL-7.
- **Blocked:** chunks 12–14 on the preceding seals; the terminal audit on all 14 seals plus the
  reviewed admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) the chunk-11 seal and its §10 counts; (b) the a05 session,
  card-6 co-tenant and `usage.json` held total; (c) the `STEP_API_KEY` boolean; (d) **do not
  resubmit or duplicate attempt 05**.

## Capture

`reports/20261209-147-capture.txt` (git tips, journal/session IDs, chunk-11 progress, Step5 gate,
host state).
