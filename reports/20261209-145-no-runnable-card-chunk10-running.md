# Compute 20261209-145 — no runnable card: D.3b attempt-05 chunk 10 running on shared card 6; Step5 key still absent

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-05 from tag 09) and
`compute/20261209-01` (Step5 blinded dev test; lower priority, key-blocked, nothing started).
The historical takeover card `compute/20261126-00` has no pending action: kit c1 closed at
`166db0eb` and expansion G.1b sealed at `cbc86fc5`, so `compute/20261126-04` and the G.1b
launch card are not current.

**Base.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160`; queue
`origin/coord/coordinator` `aefa9c501b3dde06f349e5c9031b4a24a7b6ef72` ("coord: chunk 09 PASS;
chunk 10 shared", STATE line 887); report parent `origin/coord/compute` `4227acaff` (report 144).

**Branch.** `compute-20261209-round145`, report-only (this report and its capture) on top of
`origin/coord/compute` `4227acaff`; pushed as `origin/coord/compute` and
`origin/compute-20261209-round145`. No code, wrapper, launch or record byte is changed.

**Next action (Compute).** On the chunk-10 seal, report per-campaign successes, §10 class
counts, the pooled rate, A5 `prior_unavailable` and cap-ending counts, and co-tenants. Then
chunks 11–14 serially. Do not resubmit or duplicate attempt 05. Re-check `STEP_API_KEY` each
round.

## Result (five lines)

- **Chunk 10 is still running, not sealed.** `A5`/`openml_ionosphere` started 14:11:34Z on Ada
  card 6 (`GPU-3b36edea…`), session `d3b-prod-20261208-a-a05`; it is the first chunk admitted
  under R1-D3B-SHARED-ADMISSION (`mode=shared free_mib=46067 used_mib=3073 co_tenants=1`).
- **Progress at 14:49:46Z:** 11 of 18 campaign directories present, 10 with `summary.json`;
  chunk directory not sealed; `usage.json` still `chunks_done=9`, held total `9.805222 h`
  (unchanged from the chunk-09 seal). No STOP and no new submission.
- **Step5 remains key-blocked.** Accepted tip `7d77b4de3` is an ancestor of `origin/main`; the
  config hash `f62c8fb1…` matches; `STEP_API_KEY` is `False` in both the non-login and
  `bash -lc` login environments on `deepthought` at 14:48:23Z. **0 paid requests, 0 Step5
  processes.**
- **No new submission, lease, paid call, record change or label read; no outcome value read.**
  The running chunk was already submitted in report 143 and is not duplicated.
- **No other runnable Compute card.** The only gates are the chunk-10 seal, chunks 11–14, the
  post-14-seal stage-admission receipt plus terminal audit, and `STEP_API_KEY`.

## Chunk 10 accounting metadata (not an outcome read)

| Item | Observation 14:49:46Z |
|---|---|
| Session / key | tmux `d3b-prod-20261208-a-a05`; journal key `d3b-prod-20261208-a-a05` |
| Supervisor / proposer / sidecar PIDs | `2612872` / `3028779` / `3029141`; campaign-chunk PID `3031198` |
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05` |
| Card / GPU | Ada card 6, `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`; 34,128 MiB used of 49,140 MiB |
| Admission | `chunk_start tag=10 … admit_mode=shared`; one foreign co-tenant, 3,054 MiB; untouched |
| Campaign dirs / summaries | 11 / 10 of 18 |
| Chunk seal | not yet present |
| `usage.json` | `{"chunks_done":9,"held_device_hours_total":9.805222,...}` |
| 45 h reporting threshold | 35.194778 h of held device time remain (44.999999 − 9.805222) |

The per-campaign, per-worker and §10 counts are deliberately not reported before the seal; the
chunk is sealed before any value is read, exactly as in reports 134–144.

## Step5 gate

| Check | Observation | Verdict |
|---|---|---|
| Accepted tip | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` ancestor of `origin/main` `8349f87e` | PASS |
| Config sha256 | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | PASS |
| `STEP_API_KEY` non-login | `False` | **BLOCKED** |
| `STEP_API_KEY` `bash -lc` | `False` | **BLOCKED** |
| Paid requests this round | 0 | — |

No part of the reviewed `audit → estimate → smoke → infer → freeze → score` sequence was
started. The terminal-audit capacity on `deepthought` was not taken.

## Host state

| Host | Observation 14:48–14:49Z |
|---|---|
| Ada | Chunk 10 running on card 6; other cards foreign-occupied (not touched); `/data1` unchanged |
| `deepthought` | load 0.89 / 0.96 / 0.99; `condor_q` 0 jobs (our user and all users); no Paper B process; audit checkout still pre-staged |
| TASL-2 | load 0.02 / 0.04 / 0.07; RTX 4090 353 MiB used, 0 % |
| TASL-7 | load 0.00; RTX 4090 48 MiB used, 0 % |

## Tests

No `r1/tests` run: this round made no code, wrapper or record change. Checks performed:
journal and session reconciliation (PIDs and run root), `usage.json` read, `STEP_API_KEY`
boolean (never printed), Step5 config `sha256sum`, and `git merge-base --is-ancestor` for
`7d77b4de`, `166db0eb`, `cbc86fc5` and `052aa576` against `origin/main`. The chunk-09 seal and
its review remain inherited from report 144, not rerun.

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

1. Chunk-10 seal: per-campaign worker successes, §10 exception-class counts and location,
   pooled stage failure rate against 18.53 %, A5 fresh/`prior_unavailable` fraction against the
   1 % STOP, worker-cap vs 80-call-cap endings, and `budget_hit`/OOM versus co-tenants.
2. Chunks 11–14 serially under the same halt rules; report at the 45 h threshold if reached.
3. After all 14 seals: §10 stage-admission receipt → independent review → terminal audit at
   `052aa576` on `deepthought` (M2 `FINAL_OUT`; m3 D.3a-only reproduction; m4 start-config
   comparison; m5 completion receipt).
4. Step5 when `STEP_API_KEY` appears on `deepthought`; never take the Ada/deepthought capacity
   the terminal audit needs.

## Idle, running elsewhere and blocked

- **Running here:** D.3b attempt-05 chunk 10 (`A5`/`openml_ionosphere`), session
  `d3b-prod-20261208-a-a05`, run root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05`, card 6
  `GPU-3b36edea…`, started 14:11:34Z. Supervisor PID 2612872; proposer PID 3028779; sidecar
  PID 3029141; campaign-chunk PID 3031198.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`, host
  `Ada`, kind `tmux`, intent and submitted recorded at 13:06:11Z with remote_id
  `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`. No new intent or submission this round.
- **Running elsewhere:** foreign processes on Ada's other cards (counts/MiB only; untouched);
  no own HTCondor job; no Paper B job on `deepthought`.
- **Idle:** `deepthought` (audit checkout pre-staged), TASL-2, TASL-7.
- **Blocked:** chunks 11–14 on the preceding seals; the terminal audit on all 14 seals plus the
  reviewed admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) the chunk-10 seal and its §10/A5 counts; (b) the a05 session,
  card-6 co-tenant and `usage.json` held total; (c) the `STEP_API_KEY` boolean; (d) **do not
  resubmit or duplicate attempt 05**.

## Capture

`reports/20261209-145-capture.txt` (git tips, journal/session IDs, chunk-10 metadata, Step5 gate,
host state).
