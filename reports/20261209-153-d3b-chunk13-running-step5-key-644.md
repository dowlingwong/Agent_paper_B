# Compute 20261209-153 — D.3b attempt-05 chunk 13 running (13/18 sealed; 257/257 successes); Step5 smoke still key-held (644); no submission

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-05 from tag 09) and
`compute/20261209-01` (Step5 blinded dev test; smoke-then-hold). The historical takeover
card `compute/20261126-00` has no pending action: kit c1 closed at `166db0eb` and expansion
G.1b sealed at `cbc86fc5`, so `compute/20261126-04` and the G.1b launch card are not
current. The live order remains D.3b, then Step5.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520` (merge of
`R1-D3B-TERMINAL-AUDIT-B`, audit commit `eb85fff4`); queue `origin/coord/coordinator`
`e1e0028b199e2e66e315783549552f958d26979e` ("coord: R1-D3B-TERMINAL-AUDIT-B published");
report parent `origin/coord/compute` `c6a432eb6c5d610dcb17ccb18cc108b31f1073b7`
(report 152).

**Branch.** `compute-20261209-round153` @
`09874ccc6780c16fed40914060756884031a780b` (report content), report-only (this report and
its capture) on top of `origin/coord/compute` `c6a432eb6`; pushed to
`origin/coord/compute` and as `origin/compute-20261209-round153`. No code, wrapper, launch
or chunk-record byte is changed.

**Next action (Compute).** On the chunk-13 seal, report per-campaign successes, §10 class
counts, pooled rate, cap-ending counts and co-tenants, then let chunk 14 run under the same
halt rules. Step5: the key file is still mode 644, wider than the card's 600 precondition —
report it and hold. After the author chmods it to 600 (or exports the key to the run shell),
load it into one run shell without displaying it, run `smoke --allow-paid` on relay config
`c52a8902…`, report the receipt, and **HOLD** for the billing comparison.

## Result (five lines)

- **Chunk 13 (`A3`/`tabular_mlp`) is running, not sealed.** `chunk_start` 17:46:39Z on
  shared card 6; **13 of 18 campaigns sealed**, `s6214` running (ledger 59 at 18:55:51Z),
  `s6215`–`s6218` not started. No `chunk.json`, seal, STOP or HALT marker.
- **The sealed prefix is clean: 257/257 charged worker runs succeeded, 0 failures** across
  13 campaigns; one campaign (`s6203`) ended on the 80-call cap at 17 worker runs, the other
  12 on the 20-run cap. No `proposal_precondition_failed`, no `budget_hit`, no OOM.
- **§10 position unchanged and safe:** chunk 13 adds no failure. Pooled stage rate is still
  `673/4,307 = 15.626 %` from chunk 12 (< 18.53 %); chunk 13's 257 runs will lower it on
  seal. No non-admitted `runtime_error` exists in the sealed prefix.
- **Continuity intact.** Supervisor 2612872 alive; CPU lease `cpus-64-79` and GPU lease
  `gpu6.lock` held; card 6 admitted `mode=shared` with 45,971 MiB free and one co-tenant of
  3,054 MiB (never touched). Held total 13.354047 h (12 chunks done); the 45 h threshold is
  31.645953 h away.
- **Step5 smoke held on the credential precondition.** `/home/dwong/STEP_API_KEY` is
  **mode 644, owner `dwong` — wider than 600**; the key is not visible in the login or
  non-login shell (booleans `False`). It was not read, printed, copied or used; **0 paid
  requests**; no `smoke`, no `infer`.

## Chunk 13 sealed-prefix counts (13 of 18 campaigns)

| Campaign | worker runs | success | failure | precond | rule skips | calls | ended on |
|---|---:|---:|---:|---:|---:|---:|---|
| `s6201` | 20 | 20 | 0 | 0 | 1 | 21 | W |
| `s6202` | 20 | 20 | 0 | 0 | 3 | 23 | W |
| `s6203` | 17 | 17 | 0 | 0 | 63 | 80 | **cap** |
| `s6204` | 20 | 20 | 0 | 0 | 2 | 22 | W |
| `s6205` | 20 | 20 | 0 | 0 | 4 | 24 | W |
| `s6206` | 20 | 20 | 0 | 0 | 6 | 26 | W |
| `s6207` | 20 | 20 | 0 | 0 | 2 | 22 | W |
| `s6208` | 20 | 20 | 0 | 0 | 2 | 22 | W |
| `s6209` | 20 | 20 | 0 | 0 | 5 | 25 | W |
| `s6210` | 20 | 20 | 0 | 0 | 1 | 21 | W |
| `s6211` | 20 | 20 | 0 | 0 | 15 | 35 | W |
| `s6212` | 20 | 20 | 0 | 0 | 2 | 22 | W |
| `s6213` | 20 | 20 | 0 | 0 | 2 | 22 | W |
| **total** | **257** | **257** | **0** | **0** | **108** | **365** | **12 W / 1 cap** |

- The 108 rule skips are `control_decision` `skip` events (duplicate proposals not
  executed); they are outside the charged worker-run denominator, as in reports 134–152.
- `s6214` is still running; no outcome value is read before the chunk seals.

## §10 failure classification

- **No failure of any class in the 257 sealed runs.** A3/tabular_mlp proposals are
  value-valid; there is no `invalid_config`, no `runtime_error`, no `budget_hit`, no OOM,
  no `host_kill` or `connection_lost`.
- **Cumulative §10 rate:** `673/4,307 = 15.626 %` through chunk 12 (report 150), unchanged
  pending the chunk-13 seal; 12 of 14 chunks are sealed (chunk 13 running). On seal, chunk
  13 adds 0 to the numerator and its charged runs to the denominator.
- **A5 forecast accounting:** not applicable to this chunk (A3 has no sidecar). Chunk 14 is
  the next A5 chunk and will carry the forecast counts.
- **Automatic enforcement is still manual:** the reviewed entry exits rc 0 regardless; the
  two STOPs are checked by hand per chunk and are re-checked at the audit-side stage
  admission (`section_10_verdict`). No such STOP exists here.

## Terminal-audit binding B (read-only readiness)

- `origin/main` now carries **R1-D3B-TERMINAL-AUDIT-B** (`b6a7e461`); the bound audit commit
  is `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` and is an **ancestor of `origin/main`**.
- The B review `docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md` is on `main`
  (sha256 `f80c066d…`). The deepthought audit checkout is still the old-binding checkout at
  `052aa576`; it must be refreshed to a fresh detached `eb85fff4` checkout after chunk 14
  seals. **`stage` is not invoked** until the coordinator posts the accepted
  stage-admission receipt (Local `local/20261209-01`).

## Step5 status

| Item | Result at 18:55Z |
|---|---|
| Config | `step5-config-air-outer-20261209.json`; sha256 `c52a8902…` (only `endpoint` differs) |
| Endpoint / model | `https://co.air-outer.com/v1`, `requested_model` `step-5` |
| Clean checkout | `code-step5-air-outer-20261209-v2`: `HEAD=7d77b4de…`; `git status --porcelain` empty |
| Code hash | `r1/c3/train/step5_dev_blind.py` `040a2e23…` |
| Audit / estimate | `e2552afe…` (181 dev rows; no target/label read) / `d626d931…` (CNY 13.772752 worst case; 364 requests; cap CNY 30) |
| Key file | `/home/dwong/STEP_API_KEY`, **mode 644**, owner `dwong`, 36 bytes — wider than 600 |
| Key in run shell | login **False**; non-login **False** |
| Paid requests | **0**; `smoke` not run; `infer` not run |

The key's contents were never read, printed, copied, hashed or committed.

## Host state

| Host | Observation |
|---|---|
| Ada | attempt-05 chunk 13 running on shared card 6; supervisor 2612872; no other Paper B job |
| `deepthought` | no Step5 process; `condor_q -submitter dwong` empty; key file 644 |
| TASL-7 | not reached this round (no Paper B job assigned) |
| TASL-2 | not reached this round (`portal_zhixu` alias did not resolve from this shell) |

## Tests

No `r1/tests` run this round: no code, wrapper, launch or record byte changed. Checks
performed were read-only: chunk-13 campaign/process/lease state, `usage.json`, driver tail,
sealed-prefix per-campaign counts, Step5 checkout/config/audit/estimate hashes and key
mode/presence booleans, and the audit-B ancestry/review hashes. Inherited, not rerun: the
Step5 code acceptance (`fbfdfe3e` @ `7d77b4de`) and the attempt-05 launch review
(`0143faf39`; accepted prep hashes `c486f284` / `384f14ca` / `a065e22f`).

## Review verdict

No new D.3b unit is delivered for review. Attempt 05 continues under the signed
`R1-D3B-LAUNCH` note (sha256 `3410b8dd…`), `R1-D3B-SHARED-ADMISSION` (PLAN §10, 9 December
2026 (b)) and `R1-D3B-TERMINAL-AUDIT-B`. The next review is the §10 stage-admission receipt
after chunk 14, then the terminal audit at `eb85fff4`. Step5 code is ACCEPTED @ `7d77b4de`
(review `fbfdfe3e`).

## Decided alone

Held the Step5 smoke because the authorized key file is world-readable (644), per the
card's mode rule; did not chmod the author's file, did not load, read or copy the key. Did
not submit, resubmit, stop or restart any job; did not touch the Ada co-tenant or any other
user's process; read no outcome value; did not refresh or invoke the audit checkout.

## What happens next

1. **D.3b:** on the chunk-13 seal, report per-campaign successes, §10 class counts, pooled
   rate, cap endings and co-tenants; then chunk 14 under the same halt rules. Do not
   resubmit or duplicate attempt 05.
2. **Step5:** next round checks mode/presence only; blocked until the author chmods
   `/home/dwong/STEP_API_KEY` to 600 or exports the key to the run shell. Then smoke only
   (config `c52a8902…`) and **HOLD** for the billing comparison; `infer` only after the
   coordinator's confirmation.
3. **After all 14 seals:** the reviewed §10 stage-admission receipt (Local
   `local/20261209-01`), then a fresh detached audit checkout at `eb85fff4` on
   `deepthought` with operator steps m2–m6; `stage` only after the coordinator posts the
   accepted receipt.

## Idle, running elsewhere and blocked

- **Running here:** attempt-05 chunk 13 (`A3`/`tabular_mlp`), supervisor pid 2612872,
  card 6 `GPU-3b36edea…`, started 17:46:39Z.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`, host
  `Ada`, kind `tmux`, remote_id `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`. No new
  intent or submission this round.
- **Running elsewhere:** one foreign co-tenant on Ada card 6 (1 process / 3,054 MiB;
  untouched).
- **Idle:** `deepthought` (no Step5 job), TASL-7.
- **Blocked:** chunk 14 on the chunk-13 seal; the terminal audit on all 14 seals plus the
  reviewed admission receipt; the Step5 smoke on the key file mode (644 → 600) or an
  exported key.
- **Next round should check:** (a) the chunk-13 seal and its §10 counts / cap endings /
  co-tenants; (b) the a05 supervisor, `usage.json` held total and card-6 share; (c)
  `stat -c '%a %U' /home/dwong/STEP_API_KEY` and the presence booleans; (d) **do not
  resubmit or duplicate attempt 05**.

## Capture

`reports/20261209-153-capture.txt` (git tips, chunk-13 campaign/process/lease state, sealed
prefix table, driver tail, `usage.json`, Step5 checkout/config/audit/estimate/key evidence,
audit-B ancestry).
