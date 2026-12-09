# Compute 20261209-154 — D.3b attempt-05 chunk 13 PASS (18/18; 354/354 charged runs); chunk 14 running; audit checkout B staged on `/work`; Step5 still key-held

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-05 from tag 09) and
`compute/20261209-01` (Step5 blinded dev test; smoke-then-hold). The historical takeover
card `compute/20261126-00` has no pending action: kit c1 closed at `166db0eb` and expansion
G.1b sealed at `cbc86fc5`, so `compute/20261126-04` and the G.1b launch card are not
current. The live order remains D.3b, then Step5.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520` (merge of
`R1-D3B-TERMINAL-AUDIT-B`, audit commit `eb85fff4`); queue `origin/coord/coordinator`
`834200550abc4b86a852a70e9599d134e4ef877c` ("coord: admission builder in review");
report parent `origin/coord/compute` `ac297b1603972147a399aca054f8ee2ec8bbaa4f`
(report 153 tip record).

**Branch.** `compute-20261209-round154` @
`94927e5ac98e48a5554cf67a8ffd9052ac3a763b` (report content), report-only (this report and
its capture) on top of `origin/coord/compute` `ac297b160`; pushed to `origin/coord/compute`
and as `origin/compute-20261209-round154`. No code, wrapper, launch or chunk-record byte is
changed.

**Next action (Compute).** On the chunk-14 seal, report per-campaign successes, §10 class
counts, pooled rate, A5 forecast counts, cap endings and co-tenants. Then hold the audit at
the staged `eb85fff4` checkout until the coordinator posts the accepted stage-admission
receipt; invoke `stage` only after that. Step5: the key is still mode 644 and not visible
in either shell — report and hold; no paid request.

## Result (five lines)

- **Chunk 13 (`A3`/`tabular_mlp`) PASS and sealed** at 19:15:01Z, rc 0: 18/18 campaigns,
  **354/354 charged worker runs succeeded, 0 failures**, 185 rule skips (duplicate
  proposals, not executed), 539 LLM calls, 2 campaigns ended on the 80-call cap
  (`s6203`, `s6214`) and 16 on the 20-run cap; held 1.472692 h.
- **No STOP and no §10 failure of any class.** Pooled stage rate through chunk 13 is
  `673/4,661 = 14.439 %` (< 18.53 %), down from 15.626 % through chunk 12. A5 forecast
  accounting is not applicable to this A3 chunk.
- **Chunk 14 (`A5`/`tabular_mlp`, the last chunk) started 19:15:04Z** on shared card 6
  with 46,067 MiB free and one co-tenant of 3,054 MiB; sidecar ready 19:15:31Z with the
  frozen digest; 3/18 campaigns at 19:44Z, no seal, STOP or HALT marker. Cumulative held
  **14.826739 h** of the 45 h reporting threshold (30.173261 h away).
- **Audit checkout B staged on `deepthought` `/work`.** Fresh detached
  `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`, clean status, harness
  `9bb416805175149eb87b71f28d77530572aa4bce`; the real `_authority` gate **PASSES**
  (`audit_commit eb85fff4`, `review_sha256 f80c066d…`, `note_sha256 3410b8dd…`,
  `manifest_sha256 e3a6db2b…`). **No `stage` and no audit job were invoked.**
- **`/ceph/dwong` is out of quota** (`touch` returns `EDQUOT`); a first checkout attempt
  there failed before downloading the tree. The audit checkout was placed on `/work/dwong`
  (59 GiB free) instead; `/ceph/srv/dwong/paperb` remains writable. The failed partial
  clone is preserved and renamed; nothing was deleted. Step5 key remains mode **644** and
  invisible to both shells; **0 paid requests**.

## D.3b attempt-05 status

| Item | Observation |
|---|---|
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05` |
| Session / supervisor | `d3b-prod-20261208-a-a05`; supervisor pid **2612872** (6 h 31 min at 19:46Z) |
| Chunk 13 | tag 13, `A3`/`tabular_mlp`, 17:46:39Z → 19:15:01Z, rc 0, sealed |
| Chunk 13 seal | `SHA256SUMS` sha256 `7ed2af8f2b49ef75a33b9cf4320c91e45bc41a426af5d5260e5b83ac501dfe44` (1,004 entries) |
| Chunk 13 record hashes | `chunk.json` `7e8c492d…`, `summary.json` `13529bf1…`, `retry_ledger.json` `f66747ef…` |
| Chunk 13 cgroup/scope | `systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0`; `memory_check` pass; 45,263 MiB free at start |
| Chunk 14 | tag 14, `A5`/`tabular_mlp`, started **19:15:04Z**, card 6 `GPU-3b36edea…`, `mode=shared` |
| Chunk 14 progress | 3/18 campaigns at 19:44Z (`s6201` ended on the 80-call cap, `s6202` 24 calls, `s6203` 36 calls); no `chunk.json` |
| Held total | **14.826739 h** (`usage.json` `chunks_done=13`, 19:15:01Z) of the 45 h threshold |
| Leases | `gpu6.lock`, `cpus-64-79.lock`; other cards' foreign processes untouched |

## Chunk 13 per-campaign counts

| Campaign | worker runs | success | failure | rule skips | calls | ended on |
|---|---:|---:|---:|---:|---:|---|
| `tabular_mlp__s6201` | 20 | 20 | 0 | 1 | 21 | W |
| `tabular_mlp__s6202` | 20 | 20 | 0 | 3 | 23 | W |
| `tabular_mlp__s6203` | 17 | 17 | 0 | 63 | 80 | **cap** |
| `tabular_mlp__s6204` | 20 | 20 | 0 | 2 | 22 | W |
| `tabular_mlp__s6205` | 20 | 20 | 0 | 4 | 24 | W |
| `tabular_mlp__s6206` | 20 | 20 | 0 | 6 | 26 | W |
| `tabular_mlp__s6207` | 20 | 20 | 0 | 2 | 22 | W |
| `tabular_mlp__s6208` | 20 | 20 | 0 | 2 | 22 | W |
| `tabular_mlp__s6209` | 20 | 20 | 0 | 5 | 25 | W |
| `tabular_mlp__s6210` | 20 | 20 | 0 | 1 | 21 | W |
| `tabular_mlp__s6211` | 20 | 20 | 0 | 15 | 35 | W |
| `tabular_mlp__s6212` | 20 | 20 | 0 | 2 | 22 | W |
| `tabular_mlp__s6213` | 20 | 20 | 0 | 2 | 22 | W |
| `tabular_mlp__s6214` | 17 | 17 | 0 | 63 | 80 | **cap** |
| `tabular_mlp__s6215` | 20 | 20 | 0 | 3 | 23 | W |
| `tabular_mlp__s6216` | 20 | 20 | 0 | 8 | 28 | W |
| `tabular_mlp__s6217` | 20 | 20 | 0 | 1 | 21 | W |
| `tabular_mlp__s6218` | 20 | 20 | 0 | 2 | 22 | W |
| **total** | **354** | **354** | **0** | **185** | **539** | **16 W / 2 cap** |

- The 185 rule skips are `control_decision` `skip` events (duplicate proposals not
  executed); they are outside the charged worker-run denominator, as in reports 134–153.
- No `proposal_precondition_failed`, `invalid_config`, `runtime_error`, `budget_hit`, OOM,
  `host_kill` or `connection_lost` in the sealed chunk.

## §10 failure classification

- **No failure class in 354 charged runs.** A3/tabular_mlp proposals are value-valid.
- **Cumulative §10 rate:** `673/4,307 = 15.626 %` through chunk 12 (report 150) + `0/354`
  here = **`673/4,661 = 14.439 %`**, below 18.53 %. The stage-admission receipt is built
  from these class counts after all 14 seals and reviewed before the terminal audit.
- **A5 forecast accounting:** not applicable to chunk 13 (A3 has no sidecar). Chunk 14 is
  the final A5 chunk and will carry the forecast counts in the next report.

## Card share during chunks 13 and 14

`chunk.json` records `other_processes_start = {count: 1, used_memory_mib: 3150}` and
`other_processes_end = {count: 1, used_memory_mib: 3054}` for chunk 13; chunk 14 admitted
at 46,067 MiB free with 1 co-tenant of 3,054 MiB. Both are another user's process on leased
card 6, never touched and named here by count and memory only. R1-CARD-SHARE (1) and
R1-D3B-SHARED-ADMISSION permit the share (above the 34 GiB floor). No `budget_hit`/OOM
exists, so §3.1 item 3 forces no re-attempt.

## Terminal-audit checkout B (prep only; no `stage`)

| Item | Result |
|---|---|
| Root | `/work/dwong/d3b_audit_20261209b` (deepthought) |
| Checkout | `code/` detached at **`eb85fff43947efcdb124ac4a19e2b30a8b761ec7`**; `git status --porcelain` empty |
| History | deepened to 4,507 commits so the paper commit `ee80538c` is an ancestor (the first shallow checkout could not answer `merge-base`) |
| Harness | `/work/dwong/d3-audit-harness-20261128` @ `9bb416805175149eb87b71f28d77530572aa4bce` |
| Gate | real `d3b_audit._authority(Path("."))` **rc 0**: `audit_commit eb85fff4`, `review_sha256 f80c066d…`, `note_sha256 3410b8dd…`, `manifest_sha256 e3a6db2b…` |
| Stage | **not invoked**; no audit job, no `audit.lock`, no `--out` |
| `/ceph/dwong` quota | write probe returns `EDQUOT`; first checkout attempt failed there before the tree was fetched |
| Preserved failure | `/work/dwong/d3b_audit_20261209b-a01-quota-failed` (190 MB copy) and `/ceph/dwong/d3b_audit_20261209b-a01-partial-quota` (19 MB partial, renamed) |
| Writable paths | `/work/dwong` 59 GiB available; `/ceph/srv/dwong/paperb` write probe OK; `/ceph/dwong` not writable |

This is a read-only prep step, not an evidence run. The audit still waits on the reviewed
§10 stage-admission receipt (`local/20261209-01`) and the coordinator's GO. The binding is
`R1-D3B-TERMINAL-AUDIT-B`, not the older `052aa576` checkout.

## Step5 status (task `compute/20261209-01`)

| Item | Result at 19:28Z |
|---|---|
| Config | `/ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json`; sha256 `c52a8902…` (only `endpoint` differs) |
| Endpoint / model | `https://co.air-outer.com/v1`, `requested_model` `step-5` |
| Clean checkout | `code-step5-air-outer-20261209-v2`: `HEAD=7d77b4de…`; status empty |
| Audit / estimate | `e2552afe…` (181 dev rows; no target/label read) / `d626d931…` (CNY 13.772752 worst case; 364 requests; cap CNY 30) |
| Key file | `/home/dwong/STEP_API_KEY`, **mode 644**, owner `dwong`, 36 bytes — wider than 600 |
| Key in run shell | login **False**; non-login **False** |
| Paid requests | **0**; `smoke` not run; `infer` not run |

The key's contents were never read, printed, copied, hashed or committed. The author's
chmod/export step is still outstanding; the smoke stays held.

## Host state

| Host | Observation |
|---|---|
| Ada | attempt-05 chunk 14 running on shared card 6; supervisor 2612872; no other Paper B job |
| `deepthought` | no Step5 process; `condor_q -submitter dwong` not re-queried; `/ceph/dwong` EDQUOT; audit checkout B staged on `/work`; no audit job |
| TASL-7 | not reached this round (no Paper B job assigned) |
| TASL-2 | not reached this round (`portal_zhixu` alias does not resolve from this shell; use `tasl2`) |

## Tests

No `r1/tests` run this round: no code, wrapper, launch or chunk-record byte changed.
Checks performed read-only: chunk-13 seal/SHA256SUMS and per-campaign ledger counts by
execution status; §10 class counts; `chunk.json` co-tenants; `usage.json` held total;
chunk-14 start/campaign count; Step5 checkout/config/audit/estimate hashes and key
mode/presence booleans; audit-checkout HEAD/status/harness and the real `_authority` gate.
Inherited, not rerun: the Step5 code acceptance (`fbfdfe3e` @ `7d77b4de`) and the
attempt-05 launch review (`0143faf39`; accepted prep hashes `c486f284` / `384f14ca` /
`a065e22f`).

## Review verdict

No new D.3b unit is delivered for review. Attempt 05 continues under the signed
`R1-D3B-LAUNCH` note (sha256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`),
`R1-D3B-SHARED-ADMISSION` (PLAN §10, 9 December 2026 (b)) and
`R1-D3B-TERMINAL-AUDIT-B`. The next review is the §10 stage-admission receipt after chunk
14, then the terminal audit at `eb85fff4`. Step5 code is ACCEPTED @ `7d77b4de`
(review `fbfdfe3e`); the protocol §1 amendment on
`compute-20261209-step5-air-outer` @ `660bb7be2` remains docs-only for coordinator review.

## Decided alone

Retried the audit checkout on `/work` after the `/ceph/dwong` EDQUOT failure, in a new
attempt directory, and preserved/renamed the failed partial clone without deleting it.
Deepened the checkout history only so the audit gate's `merge-base` check could run; the
checked-out code and bytes are unchanged. Did not invoke `stage`, did not start an audit
job, did not chmod or load the Step5 key, did not submit/resubmit/stop/restart D.3b, and
did not touch the Ada co-tenant or any other user's process. Read no outcome value.

## What happens next

1. **D.3b:** on the chunk-14 seal, report per-campaign successes, §10 class counts, pooled
   rate, A5 forecast counts, cap endings and co-tenants. Do not resubmit or duplicate
   attempt 05.
2. **After all 14 seals:** the reviewed §10 stage-admission receipt (Local
   `local/20261209-01`), then the terminal audit at `eb85fff4` on `deepthought` from the
   staged `/work` checkout; `stage` only after the coordinator posts the accepted receipt.
3. **Step5:** blocked until `/home/dwong/STEP_API_KEY` is mode 600 or exported into the run
   shell. Then load it without display, run `smoke --allow-paid` on config `c52a8902…`,
   report the receipt, and HOLD for the author's billing comparison.
4. **Host condition:** `/ceph/dwong` is out of quota; new writes should use `/work/dwong`
   or `/ceph/srv/dwong/paperb` until the author clears space. Nothing was deleted.

## Idle, running elsewhere and blocked

- **Running here:** attempt-05 chunk 14 (`A5`/`tabular_mlp`), supervisor pid 2612872,
  card 6 `GPU-3b36edea…`, started 19:15:04Z. No other Paper B job.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`,
  host `Ada`, kind `tmux`, remote_id `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`.
  Audit checkout: key `d3b-audit-b-checkout-20261209b`, session ended rc 0; authority PASS;
  no stage. No new D.3b submission this round.
- **Running elsewhere:** one foreign co-tenant on Ada card 6 (1 process / 3,054 MiB;
  untouched); no Paper B HTCondor job.
- **Idle:** `deepthought` (audit checkout staged, no job), TASL-7.
- **Blocked:** chunk 14 on its own seal; the terminal audit on all 14 seals plus the
  reviewed admission receipt; Step5 smoke on the key mode/export.
- **Next round should check:** (a) the chunk-14 seal and its §10 counts / A5 forecast
  counts; (b) the a05 supervisor, `usage.json` held total and card-6 share; (c) the audit
  checkout at `/work/dwong/d3b_audit_20261209b` (HEAD `eb85fff4`, clean) and the
  coordinator's admission-receipt post; (d) `stat -c '%a %U' /home/dwong/STEP_API_KEY` and
  the presence booleans; (e) **do not resubmit or duplicate attempt 05**.

## Capture

`reports/20261209-154-capture.txt` (git tips, chunk-13 seal and SHA256SUMS, per-campaign
counts, §10 arithmetic, chunk-14 start, audit-checkout gate output summary, quota probes,
Step5 config/audit/estimate and key booleans).
