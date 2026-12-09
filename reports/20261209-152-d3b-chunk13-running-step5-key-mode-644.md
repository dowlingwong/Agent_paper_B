# Compute 20261209-152 — D.3b attempt-05 chunk 13 running (7/18); Step5 smoke held: key file mode 644; no submission

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-05 from tag 09) and
`compute/20261209-01` (Step5 blinded dev test; smoke-then-hold). The historical takeover
card `compute/20261126-00` has no pending action: kit c1 closed at `166db0eb` and expansion
G.1b sealed at `cbc86fc5`, so `compute/20261126-04` and the G.1b launch card are not
current.

**Base.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160` (includes
`R1-D3B-SHARED-ADMISSION`); queue `origin/coord/coordinator`
`801182964be6ef965afd8907895d4243807ea707` ("coord: Step5 key loading rule; smoke then
hold"); report parent `origin/coord/compute`
`eb0a614a7b506ab4a4c3ac5aa98f14207d69cab1` (report 150/151 tip record).

**Branch.** `compute-20261209-round152` @
`3cb34fa8a026d79292edf210bf708df1d2af837d` (report content), report-only (this report and
its capture) on top of `origin/coord/compute` `eb0a614a7`; pushed to `origin/coord/compute`
and as `origin/compute-20261209-round152`. No code, wrapper, launch or chunk-record byte is
changed.

**Next action (Compute).** On the chunk-13 seal, report per-campaign successes, §10 class
counts, pooled rate, cap-ending counts, and co-tenants; then let chunk 14 run under the
same halt rules. Step5: the key file is mode 644, wider than the card's 600 precondition —
report it and hold. After the author chmods it to 600 (or exports the key into the run
shell), load it into one run shell without displaying it, run `smoke --allow-paid` on the
relay config `c52a8902…`, report the receipt, and **HOLD** for the billing comparison.

## Result (five lines)

- **Chunk 13 (`A3`/`tabular_mlp`) is running, not sealed.** `chunk_start` 17:46:39Z on
  shared card 6; **7/18 campaigns** at 18:23Z; no `chunk.json`, seal, STOP or HALT marker.
- **Supervisor 2612872 alive** (5 h 13 min at 18:19Z); CPU lease `cpus-64-79` and GPU lease
  `gpu6.lock` held; card 6 admitted `mode=shared` with 45,971 MiB free and one co-tenant of
  3,150 MiB (never touched).
- **Held total 13.354047 h** (`usage.json` `chunks_done=12`); the 45 h reporting threshold
  is 31.645953 h away. No new submission or duplicate attempt.
- **Step5 smoke held on a credential precondition.** `/home/dwong/STEP_API_KEY` is
  **mode 644, owner `dwong` — wider than 600**. The key is not visible in the login or
  non-login shell (`LOGIN_PRESENT False`, `NONLOGIN_PRESENT False`). It was not read,
  printed, copied or used; **0 paid requests**; no `smoke`, no `infer`.
- **No STOP.** Readiness evidence for the smoke is intact: clean checkout at `7d77b4de`
  (status empty; code hash `040a2e23…`), config `c52a8902…`, audit `e2552afe…`, estimate
  `d626d931…` (CNY 13.772752 worst case; 0 paid requests).

## D.3b attempt-05 status

| Item | Observation 18:19–18:23Z |
|---|---|
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05` |
| Session / supervisor | `d3b-prod-20261208-a-a05`; supervisor pid **2612872**, elapsed 5:13:12 |
| Chunk | tag **13**, arm **A3**, node **tabular_mlp**, started **17:46:39Z** |
| Campaigns | **7 / 18** at 18:23Z (6 at 18:19Z), progressing |
| Card | index 6, `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`, `mode=shared`, free 45,971 MiB, used 3,169 MiB |
| Co-tenant | 1 process / 3,150 MiB at admission (count and MiB only; untouched) |
| Leases | `/data1/zli538/r1_locks/gpu6.lock`, `/data1/zli538/r1_locks/cpus-64-79.lock` |
| Seal | none yet (`chunks/13-A3-tabular_mlp` has no `chunk.json`) |
| STOP / HALT markers | none under the attempt root |
| Held total | 13.354047 h (12 chunks done); 45 h threshold after 31.645953 h more |
| Last sealed chunk | 12 `A5`/`openml_sonar`, seal `8ee5b913caf177e5191ef4380bb0712957b05663177642be47db69f73446016b`, 17:45:36Z |

No chunk-13 outcome value was read. The counts above are campaign-directory, process and
`driver.log` fields only.

## Step5 status and the blocked smoke

| Item | Result |
|---|---|
| Config | `/ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json`; file SHA-256 `c52a8902ed1be2d968b2df4784a7fa9ca9404afa4b42b798845ad9b4ae81ff6d`; canonical digest `3da8a04e72afb3c8bac0ae91878f5a05d3979e07a165e9a81e27d0c639cc3f79` |
| Endpoint / model | `https://co.air-outer.com/v1`, `requested_model` `step-5` (only `endpoint` differs from the reviewed config) |
| Clean checkout | `/ceph/dwong/qwen4_20261206/code-step5-air-outer-20261209-v2`: `HEAD=7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`, `git status --porcelain` empty |
| Code hash | `r1/c3/train/step5_dev_blind.py` `040a2e231b0399b1e22243b50da9ccd3e6b49bc7ae22fbce0d526136315a1b1c` |
| Audit | `e2552afec96ccaf8ee7329d0a3a6a338652ac8a25d5b791d7a130a3d4cfdab46` (181 dev rows; no target/label read) |
| Estimate | `d626d931d4b427888be40b63bdf0e4735f5aad3832e468fc4ceb0ad3522db55b`; CNY 13.772752 worst case; 364 requests; cap CNY 30; `paid_requests_sent=0` |
| Key file | `/home/dwong/STEP_API_KEY`, **mode 644**, owner `dwong` — **wider than 600** |
| Key in run shell | login **False**; non-login **False** (boolean only) |
| Paid requests | **0**; `smoke` not run; `infer` not run |

The card says to report a mode wider than 600 and that the author will chmod. A 644 key on
a multi-user host is readable by other users, so the smoke is held until the file is 600 or
the key is exported to the run shell. The key's contents were never read, printed, copied,
hashed or committed.

## Host state

| Host | Observation |
|---|---|
| Ada | attempt-05 chunk 13 running on shared card 6; other cards' foreign processes untouched; no new submission |
| `deepthought` | no Step5 process; no Step5 job in `condor_q -submitter dwong` (one unrelated running paper-a route-smoke job 760333 is not ours); key file 644 |
| TASL-7 | idle (48 MiB used, 0 % utilisation) |
| TASL-2 | not reached this round: the `portal_zhixu` alias did not resolve from this shell; no Paper B job assigned there |

## Tests

No `r1/tests` run this round: no code, wrapper, launch or record byte changed. Checks
performed: chunk-13 campaign/process/lease state read-only; `usage.json` held total; Step5
clean-checkout `HEAD` and `git status --porcelain`; config SHA-256; key-file mode/owner and
presence booleans only. Inherited, not rerun: the Step5 code acceptance (`fbfdfe3e` @
`7d77b4de`) and the attempt-05 launch review (`0143faf39`; accepted prep hashes
`c486f284` / `384f14ca` / `a065e22f`).

## Review verdict

No new D.3b unit is delivered for review. Attempt 05 continues under the signed
`R1-D3B-LAUNCH` note (sha256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`)
and `R1-D3B-SHARED-ADMISSION` (PLAN §10, 9 December 2026 (b)); the next review is the §10
stage-admission receipt after chunk 14, then the terminal audit at `052aa576`. Step5 code is
ACCEPTED @ `7d77b4de` (review `fbfdfe3e`); the protocol §1 amendment on
`compute-20261209-step5-air-outer` @ `660bb7be2` is docs-only and remains for coordinator
review.

## Decided alone

Held the Step5 smoke because the authorized key file is world-readable (644), per the
card's mode rule; did not chmod the author's file, did not load, read or copy the key. Did
not submit, resubmit, stop or restart any job; did not touch the Ada co-tenant or any other
user's process; read no outcome value.

## What happens next

1. **Step5:** author/coordinator chmods `/home/dwong/STEP_API_KEY` to 600 (or exports the
   key to the run shell). Next round checks mode/presence only; then loads it into one run
   shell and runs `smoke --allow-paid` with `PYTHONPATH` = the clean `7d77b4de` checkout and
   config `c52a8902…`; reports the receipt (status, served model ID, usage, computed cost)
   and **HOLDs** for the author's billing comparison. `infer` only after the coordinator's
   confirmation.
2. **D.3b:** on the chunk-13 seal, report per-campaign successes, §10 exception-class
   counts, pooled rate, A5 forecast counts (chunk 13 is A3, so no fresh A5), cap endings and
   co-tenants; then chunk 14 under the same halt rules.
3. **After all 14 seals:** the reviewed §10 stage-admission receipt (Local
   `local/20261209-01`), then the terminal audit at `052aa576` on `deepthought`, then G7 and
   the one frozen paired analysis.
4. **Do not resubmit or duplicate attempt 05.**

## Idle, running elsewhere and blocked

- **Running here:** attempt-05 chunk 13 (`A3`/`tabular_mlp`), supervisor pid 2612872, card 6
  `GPU-3b36edea…`, started 17:46:39Z. No other Paper B job.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`, host
  `Ada`, kind `tmux`, intent and submitted recorded at 13:06:11Z with remote_id
  `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`. No new intent or submission this round.
- **Running elsewhere:** one foreign co-tenant on Ada card 6 (1 process / 3,150 MiB;
  untouched); no Paper B HTCondor job for Step5.
- **Idle:** `deepthought` (no Step5 job), TASL-7.
- **Blocked:** chunk 14 on the chunk-13 seal; the terminal audit on all 14 seals plus the
  reviewed admission receipt; the Step5 smoke on the key file mode (644 → 600) or an
  exported key.
- **Next round should check:** (a) `stat -c '%a %U' /home/dwong/STEP_API_KEY` and the
  presence booleans; (b) the chunk-13 seal and its §10 counts / cap endings / co-tenants;
  (c) the a05 supervisor, `usage.json` held total and card-6 share; (d) **do not resubmit or
  duplicate attempt 05**.

## Capture

`reports/20261209-152-capture.txt` (git tips, chunk-13 campaign/process/lease state, driver
tail, `usage.json`, Step5 checkout/config/audit/estimate/key-mode evidence).
