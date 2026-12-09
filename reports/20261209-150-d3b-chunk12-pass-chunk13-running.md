# Compute 20261209-150 — D.3b attempt-05 chunk 12 PASS (18/18; 57 admitted failures, pooled 15.626 %); chunk 13 running; Step5 smoke still key-held

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-05 from tag 09) and
`compute/20261209-01` (Step5 blinded dev test; author relay config + audit/estimate done,
smoke held on key visibility). The historical takeover card `compute/20261126-00` has no
pending action: kit c1 closed at `166db0eb` and expansion G.1b sealed at `cbc86fc5`, so
`compute/20261126-04` and the G.1b launch card are not current.

**Base.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160` (includes
`R1-D3B-SHARED-ADMISSION`); queue `origin/coord/coordinator`
`40a60c9813c96d7a61a097c290c5263c2cf213f0` ("coord: Step5 endpoint change; smoke-then-hold
carded"); report parent `origin/coord/compute` `9a187ba6a369eb1b1e911799646cc27012e9f962`
(report 149).

**Branch.** `compute-20261209-round150` @ `035d69f22c57065c2bcf97b41d04eeabbc14c1b1`,
report-only (this report, report 151 and their captures) on top of `origin/coord/compute`
`9a187ba6a`; pushed to `origin/coord/compute` (same tip) and as
`origin/compute-20261209-round150`. No code, wrapper, launch or chunk-record byte is
changed.

**Next action (Compute).** On the chunk-13 seal, report per-campaign successes, §10 class
counts, pooled rate, A5 forecast counts, cap-ending counts, `budget_hit`/OOM against
co-tenants, and any STOP. Then chunk 14 under the same halt rules. Do not resubmit or
duplicate attempt 05. Step5 smoke waits on the key-presence gate.

## Result (five lines)

- **Chunk 12 (`A5`/`openml_sonar`) PASS and sealed** at 17:45:35Z, rc 0: 18/18 campaigns,
  **360/360 charged worker runs, 303 successes, 57 admitted failures** (56 proposal-induced
  `invalid_config` + 1 pre-admitted YAML `ParserError` mis-tagged `runtime_error`),
  8 pre-execution `proposal_precondition_failed` (no worker run; excluded), 49 rule skips
  (duplicate proposals, not executed), 417 calls; wall 4,425 s; held 1.229283 h; cumulative
  **13.354047 h** of the 45 h reporting threshold.
- **No STOP.** Chunk-local admitted failure rate 57/360 = **15.833 %**; pooled stage rate
  through chunk 12 **673/4,307 = 15.626 %** (< 18.53 %). All 18 campaigns ended on the worker
  cap (20 runs), none on the 80-call cap (max 42 calls).
- **Zero `budget_hit` (600 s) or OOM.** Co-tenants on leased card 6 were 1 process /
  3,150 MiB at chunk start and 1 / 3,150 MiB at end (never touched; count and MiB only), so
  §3.1 item 3 forces no whole-chunk re-attempt. Chunk 12 stands.
- **Chunk 13 started on the same shared card.** `A3`/`tabular_mlp` `chunk_start` 17:46:39Z,
  `mode=shared`, `free_mib=45971 used_mib=3169 co_tenants=1 co_tenant_mib=3150`; proposer
  ready 17:46:46Z. No new submission.
- **Step5: audit + estimate PASS on the author's relay config; smoke held.** Config file
  SHA-256 `c52a8902…` (only `endpoint` changed to `https://co.air-outer.com/v1`); audit
  `e2552afe…`, estimate `d626d931…` (CNY 13.772752 worst case; 0 paid requests);
  `STEP_API_KEY` **not visible** in the login or non-login `deepthought` shell at 17:44Z.
  No paid request, no target or label read.

## Chunk 12 per-campaign counts

| Campaign | worker runs | success | invalid (incl. ParserError) | precond | rule skips | calls | ended on |
|---|---:|---:|---:|---:|---:|---:|---|
| `6201` | 20 | 16 | 4 | 0 | 0 | 20 | W |
| `6202` | 20 | 19 | 1 | 1 | 0 | 21 | W |
| `6203` | 20 | 18 | 2 | 1 | 0 | 21 | W |
| `6204` | 20 | 15 | 5 | 2 | 3 | 25 | W |
| `6205` | 20 | 18 | 2 | 0 | 1 | 21 | W |
| `6206` | 20 | 17 | 3 | 0 | 1 | 21 | W |
| `6207` | 20 | 15 | 5 | 1 | 2 | 23 | W |
| `6208` | 20 | 19 | 1 | 1 | 0 | 21 | W |
| `6209` | 20 | 15 | 5 | 0 | 9 | 29 | W |
| `6210` | 20 | 19 | 1 | 0 | 1 | 21 | W |
| `6211` | 20 | 19 | 1 | 0 | 3 | 23 | W |
| `6212` | 20 | 11 | 9 | 1 | 4 | 25 | W |
| `6213` | 20 | 16 | 4 | 0 | 0 | 20 | W |
| `6214` | 20 | 18 | 2 | 1 | 0 | 21 | W |
| `6215` | 20 | 18 | 2 | 0 | 0 | 20 | W |
| `6216` | 20 | 18 | 2 | 0 | 22 | 42 | W |
| `6217` | 20 | 13 | 7 | 0 | 1 | 21 | W |
| `6218` | 20 | 19 | 1 | 0 | 2 | 22 | W |
| **total** | **360** | **303** | **57** | **8** | **49** | **417** | **18 W / 0 cap** |

- The 49 rule skips are `control_decision` `skip` events: duplicate proposals not executed
  (wall 0.0 s, no patch hash); they are outside the 360 worker-run denominator, exactly as in
  reports 134–148.
- The 8 `proposal_precondition_failed` are pre-execution invalid under
  R1-EXAM-B1-MODEL-OUTPUT-INVALID: the LLM call is charged, no worker ran, and they are
  excluded from the worker-run denominator.

## §10 failure classification

- **56 `invalid_config`, all proposal-induced value validation**, no traceback and no host
  cause: `class_weight` with disallowed strings (e.g. `'None'`, `'none'`, `1:1`) and
  `scaler`/`max_iter` values outside the node's allowed sets.
- **1 pre-admitted `ParserError`**: campaign `openml_sonar__s6201` trial 020, YAML "while
  parsing a flow mapping" on `class_weight: {'0'` (truncated mapping value), tagged
  `runtime_error` by the worker. Under the 9 Dec card this is the pre-admitted class and is
  counted as `invalid_config` with this disclosure; it is **not** a non-admitted runtime
  error and not a STOP.
- **No other class:** no `host_kill`, `connection_lost`, `walltime`, `no_progress`,
  `server_lost`, `reset`, `budget_hit` or `oom`; no non-admitted `runtime_error`.
- **Cumulative §10 rate:** 616/3,947 through chunk 11 (report 148) + 57/360 here =
  **673/4,307 = 15.626 %**, below 18.53 %. The stage-admission receipt is built from these
  class counts after all 14 seals and reviewed before the terminal audit.

## A5 forecast accounting

- **345 fresh E1 forecasts** carry the frozen prior digest `a27ed3f1…`; 18 first-trial
  `no_features` priors and 2 E1 `featurize_failed: KeyError('svm')` (campaigns `s6204`,
  `s6209`) add no forecast; **0 reply-level `prior_unavailable`** (0 of 345 = 0.000 %, STOP
  above 1 %). The two `featurize_failed` events are disclosed for the coordinator: they are
  controller-side no-feature continuations (the same branch `summary.py` treats like
  `no_features`), not sidecar reply failures, but they are new relative to earlier A5 chunks.
- Cumulative through chunk 12: **0/2,138 fresh forecasts** (1,793 through chunk 10; chunk 11
  was A3 and added none) = **0.000 %**.
- No `SidecarLost`, no health or forecast digest mismatch. Sidecar ready 16:32:19Z with
  digest `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`.

## Card share during chunk 12

`chunk.json` records `other_processes_start = {count: 1, used_memory_mib: 3150}` and
`other_processes_end = {count: 1, used_memory_mib: 3150}`; both were another user's process
on leased card 6, never touched and named here by count and memory only. R1-CARD-SHARE (1)
and R1-D3B-SHARED-ADMISSION permit the share (45,971 MiB free at admission, above the 34 GiB
floor). No `budget_hit`/OOM exists, so §3.1 item 3 does not force a re-attempt.

## Step5 status (task `compute/20261209-01`)

- **New config, only the endpoint changed:** `/ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json`,
  file SHA-256 `c52a8902ed1be2d968b2df4784a7fa9ca9404afa4b42b798845ad9b4ae81ff6d`,
  canonical config digest `3da8a04e72afb3c8bac0ae91878f5a05d3979e07a165e9a81e27d0c639cc3f79`.
  `requested_model` stays `step-5`; reasoning, token cap, temperature, top-p, timeout,
  transport attempts, currency, cap and prices are unchanged.
- **Clean execution checkout:** sparse detached worktree at
  `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`, `git status --porcelain` empty; code hash
  `step5_dev_blind.py` `040a2e231b0399b1e22243b50da9ccd3e6b49bc7ae22fbce0d526136315a1b1c`.
- **Audit PASS:** `e2552afec96ccaf8ee7329d0a3a6a338652ac8a25d5b791d7a130a3d4cfdab46`;
  181 dev rows; roster `dd10715a…`, dev inputs `6e9f4355…`, prompt serialization
  `f8958d67…`. No target or label read.
- **Estimate PASS:** `d626d931d4b427888be40b63bdf0e4735f5aad3832e468fc4ceb0ad3522db55b`;
  CNY 13.772752 worst case, 364 requests, cap CNY 30; `paid_requests_sent=0`.
- **Key gate still closed:** `LOGIN_PRESENT False`, `NONLOGIN_PRESENT False` on
  `deepthought` at 17:44Z. Per the card, presence only was checked; no key file was read,
  listed or copied. **Smoke not run; `infer` not run; 0 paid requests.**
- **Protocol amendment** on branch `compute-20261209-step5-air-outer` @ `660bb7be2`
  (docs only): records the author's relay endpoint, the new config path/digests, and the
  audit/estimate hashes; code unchanged at `7d77b4de`.

## Host state

| Host | Observation 17:44–17:52Z |
|---|---|
| Ada | Chunk 12 sealed on shared card 6; chunk 13 started 17:46:39Z; card 6 co-tenant 1 / ~3.1 GiB, untouched; cards 0–5 and 7 carry other users' processes (counts/MiB only, untouched) |
| `deepthought` | audit/estimate run under the data-host interpreter; `STEP_API_KEY` not visible in login or non-login shell; no HTCondor job |
| TASL-2 | idle (no Paper B job; last report: 353 MiB / 0 %) |
| TASL-7 | idle (no Paper B job; last report: 48 MiB / 0 %) |

## Tests

No `r1/tests` run this round: no code, wrapper or record change. Checks performed: chunk-12
seal and SHA256SUMS; per-campaign ledger classification by exception class and location;
pooled rate arithmetic; A5 forecast counts from `control_decision` events; co-tenant
start/end from `chunk.json`; chunk-13 start; Step5 audit/estimate under the clean
`7d77b4de` checkout; key-presence booleans only. Inherited, not rerun: the attempt-05 launch
record review (ACCEPTED @ `0143faf39`, report 143) and the accepted prep hashes
`c486f284` / `384f14ca` / `a065e22f`.

## Review verdict

No new D.3b unit is delivered for review. D.3b continues under the signed `R1-D3B-LAUNCH`
note (sha256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`) and
`R1-D3B-SHARED-ADMISSION` (PLAN §10, 9 Dec 2026 (b)); the coordinator's review tier is the
§10 stage-admission receipt after chunk 14, then the terminal audit at `052aa576`. The Step5
protocol amendment (docs only) is a new unit for coordinator review; Step5 code is ACCEPTED
@ `7d77b4de` (review `fbfdfe3e`).

## Decided alone

Did not submit, resubmit, stop or restart anything; did not touch the co-tenant or any other
user's process; ran only the Step5 non-paid `audit`/`estimate` under the clean accepted
checkout and wrote the relay config by changing only `endpoint`; checked the key's presence
only. No outcome value was read.

## What happens next

1. On the chunk-13 seal: per-campaign successes, §10 class counts, pooled rate, A5 forecast
   counts, cap-ending counts, `budget_hit`/OOM versus co-tenants, any STOP.
2. Chunk 14 under the same halt rules; report at the 45 h threshold after 31.645953 h more.
3. After all 14 seals: §10 stage-admission receipt → independent review → terminal audit at
   `052aa576` on `deepthought` (M2–m5 conditions); then G7 and the one frozen paired analysis.
4. Step5: the coordinator/author must expose `STEP_API_KEY` to the run shell (the card's
   check is presence only). Then `smoke --allow-paid` on the relay config, report the receipt
   and HOLD for the author's billing comparison before `infer`.

## Idle, running elsewhere and blocked

- **Running here:** attempt-05 chunk 13 (`A3`/`tabular_mlp`), session
  `d3b-prod-20261208-a-a05`, root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05`, card 6
  `GPU-3b36edea…`, started 17:46:39Z. Supervisor PID 2612872; chunk-12 seal
  `8ee5b913caf177e5191ef4380bb0712957b05663177642be47db69f73446016b`. No other Paper B job.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`, host
  `Ada`, kind `tmux`, intent and submitted recorded at 13:06:11Z with remote_id
  `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`. No new intent or submission this round.
- **Running elsewhere:** foreign processes on Ada's other cards (counts/MiB only; untouched);
  no Paper B HTCondor job.
- **Idle:** `deepthought` (audit/estimate done; audit checkout pre-staged), TASL-2, TASL-7.
- **Blocked:** chunk 14 on the chunk-13 seal; the terminal audit on all 14 seals plus the
  reviewed admission receipt; Step5 smoke on `STEP_API_KEY` visibility in the run shell.
- **Next round should check:** (a) the chunk-13 seal and its §10 counts / A5 forecast counts;
  (b) the a05 session, card-6 co-tenant and `usage.json` held total; (c) `STEP_API_KEY`
  presence; (d) **do not resubmit or duplicate attempt 05**.

## Capture

`reports/20261209-150-capture.txt` (git tips, chunk-12 seal/SHA256SUMS, per-campaign counts,
§10 classification, A5 forecast counts, chunk-13 start, Step5 config/audit/estimate and key
booleans).
