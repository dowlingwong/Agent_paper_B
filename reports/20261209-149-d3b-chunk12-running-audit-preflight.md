# Compute 20261209-149 — D.3b chunk 12 running (10/18); terminal-audit provenance preflight PASS; Step5 key absent

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-05 from tag 09) and
`compute/20261209-01` (Step5 blinded dev test; lower priority, key-blocked, nothing started).
The historical takeover card `compute/20261126-00` still has no pending action: kit c1 closed at
`166db0eb` and expansion G.1b sealed at `cbc86fc5`, so `compute/20261126-04` and the G.1b launch
card are not current. The next-phase runbook is
`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`; the live order is the Compute queue on
`coord/coordinator`, which remains D.3b then Step5.

**Base.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160` (includes
`R1-D3B-SHARED-ADMISSION`); queue `origin/coord/coordinator`
`81f776ef09f9fdec13c9ad91f32c394bfdd9b85a` ("coord: chunk 11 PASS"); report parent
`origin/coord/compute` `26b63ccc48b3a56d52f7df9842c5f5c276172ec4` (report 148).

**Branch.** `compute-20261209-round149`, report-only (this report and its capture) on top of
`origin/coord/compute` `26b63ccc4`; pushed to `origin/coord/compute` and as
`origin/compute-20261209-round149`. No code, wrapper, launch or chunk-record byte is changed.

**Next action (Compute).** On the chunk-12 seal, report per-campaign successes, §10 class
counts, pooled rate, A5 `prior_unavailable`, cap-ending counts, `budget_hit`/OOM against
co-tenants, and any STOP. Then chunks 13–14 serially under the same halt rules. Do not
resubmit or duplicate attempt 05. Re-check `STEP_API_KEY` each round.

## Result (five lines)

- **Chunk 12 (`A5`/`openml_sonar`) is running, not yet sealed.** `chunk_start` 16:31:50Z on
  the same shared card 6 (`GPU-3b36edea…`); 10 of 18 campaign directories were present at
  17:11:57Z; proposer PID 3807470 and sidecar PID 3807746 ready (digest `a27ed3f1…`). No
  `chunk_end`, no seal and no error line in `driver.log`.
- **Chunk 11 remains the last sealed chunk** at 16:31:48Z (seal
  `28c22029818fb0462b103d5ac8447f8ff6dea80c24125ff6f828c6c4b7e87c52`); cumulative held
  device time **12.124764 h** of the 45 h reporting threshold. No new §10 count exists before
  the chunk-12 seal.
- **Terminal-audit provenance preflight PASS** (read-only) at 17:13Z: the deepthought audit
  checkout is clean at `052aa576a3ae9c1a1eb998234eacf38978d0ad80`, its
  `refs/remotes/origin/main` was refreshed from `f8c0680d` to the current published main
  `8349f87e`, and `audit.evidence_paper_provenance(...)` returned
  `{"paper_code_clean": true, "paper_code_commit": "052aa576…", "published_main":
  "8349f87e…", "review_sha256": "a8912f4b…"}`. The stale `authority-probe.txt`
  `probe_rc=2` is the staging script's intentional negative probe with a synthetic
  zero admission digest; it is not a failed audit gate.
- **Step5 still blocked on the key.** Accepted tip `7d77b4de…` is an ancestor of current
  `main`; config sha256 `f62c8fb1…` PASS; `STEP_API_KEY` **ABSENT** in the non-login
  deepthought process at 17:06Z; **0 paid requests**.
- **No new submission, lease, paid call or label/outcome read.** One existing attempt-05
  session continues; this round submitted nothing.

## Chunk 12 state (read-only)

| Item | Value at 17:11–17:12Z |
|---|---|
| Chunk / run root | `12-A5-openml_sonar` under `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05` |
| Session | tmux `d3b-prod-20261208-a-a05` (pane PID 2612872; proposer 3807470; sidecar 3807746) |
| Start / card | 16:31:50Z; Ada card 6 `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`, `admit_mode=shared` |
| Admission | `free_mib=45971 used_mib=3169 co_tenants=1 co_tenant_mib=3150` (R1-D3B-SHARED-ADMISSION floor met) |
| Progress | 10 of 18 campaign directories at 17:11:57Z |
| GPU | card 6: 34,220 MiB used / 49,140 MiB, 94 % utilization |
| Driver log | last line `sidecar_ready tag=12 … digest=a27ed3f1…`; no `chunk_end`/error |
| Usage | `{"chunks_done":11,"held_device_hours_total":12.124764,...}` (not yet advanced for chunk 12) |

No campaign count, success count, failure class or outcome value is reported before the chunk
seals; the sealed `chunk.json`, `summary.json`, `runs.jsonl` and `events.jsonl` are the only
source for the next report.

## Terminal-audit readiness (read-only)

The post-14-seal audit is not started; only its staging was revalidated.

| Check | Observed 17:08–17:13Z | Verdict |
|---|---|---|
| Checkout HEAD | `052aa576a3ae9c1a1eb998234eacf38978d0ad80` | PASS (bound R1-D3B-TERMINAL-AUDIT) |
| Worktree clean (tracked + untracked under `r1`) | `git status --porcelain` empty | PASS |
| `ee80538c…` ancestor of HEAD | `git merge-base --is-ancestor` rc 0 | PASS |
| Review on published main | `docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md` sha256 `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` | PASS |
| Published main seen by the checkout | `8349f87e8cad8acfbb2b5eb644d367b313f62160` after the ref refresh | PASS |
| `evidence_paper_provenance()` | returned the JSON above | PASS |
| Interpreter / harness | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (3.13.15); `AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128` at `9bb41680…` | PASS |
| Disk / scheduler | `/ceph` 332 T free; `condor_q` 0 jobs for `dwong` | PASS |

The ref refresh is the same read-only revalidation report 120 performed (`f8c0680d` then); it
changes no commit, worktree byte or audit code, and makes the gate's
`refs/remotes/origin/main == git ls-remote origin refs/heads/main` check pass against the
current published main. The audit will still be run only after all 14 chunks are sealed, at
`052aa576`, under the reviewed `R1-D3B-TERMINAL-AUDIT` conditions (M2 `FINAL_OUT` before
`finish`; m3 D.3a-only reproduction; m4 start-config comparison; m5 completion receipt).

## Step5 gate

| Check | Observed 17:06Z | Verdict |
|---|---|---|
| Accepted tip | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` ancestor of `origin/main` `8349f87e` | PASS |
| Config sha256 | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | PASS |
| `STEP_API_KEY` non-login | `ABSENT` | **BLOCKED** |
| Paid requests this round | 0 | — |

The reviewed sequence (`audit` → `estimate` → `smoke` → `infer` → `freeze` → independent
`FREEZE.json` acceptance → `score`) is not started. The card's "nothing to run" hold is
respected; no Ada or deepthought capacity was taken from the audit.

## Host state

| Host | Observation 17:06–17:13Z |
|---|---|
| Ada | Chunk 12 on card 6 (34,220 MiB / 49,140 MiB, 94 %); card 6 co-tenant 1 process / 3,150 MiB, untouched; cards 0–5 and 7 carry other users' processes (counts/MiB only, untouched); `/data1` 2.3 T free (report 148) |
| `deepthought` | load 1.13 / 1.07 / 1.43; audit provenance PASS; `condor_q` 0 jobs for `dwong`; `STEP_API_KEY` absent |
| TASL-2 | idle (no Paper B job; last report: load 0.06, RTX 4090 353 MiB / 0 %) |
| TASL-7 | idle (no Paper B job; last report: load 0.00, RTX 4090 48 MiB / 0 %) |

## Tests

No `r1/tests` run: this round made no code, wrapper or record change. Checks performed:
chunk-12 progress and `driver.log` state; chunk-11 seal constant; audit checkout HEAD, clean
status, ancestor check and review sha against published main; `evidence_paper_provenance()`
under the audit interpreter; Step5 config hash and key boolean; ancestry of `166db0eb`,
`cbc86fc5`, `7d77b4de` and `052aa576` against `origin/main`; journal/session reconciliation.
Inherited, not rerun: the attempt-05 launch record review (ACCEPTED @ `0143faf39`, report 143)
and the accepted prep hashes `c486f284` / `384f14ca` / `a065e22f`.

## Review verdict

No new unit is delivered for review. D.3b continues under the signed `R1-D3B-LAUNCH` note
(sha256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`) and
`R1-D3B-SHARED-ADMISSION` (PLAN §10, 9 Dec 2026 (b)); the coordinator's review tier is the
§10 stage-admission receipt after chunk 14, then the terminal audit at `052aa576`. Step5 is
ACCEPTED @ `7d77b4de` (review `fbfdfe3e`); not run because the key is absent.

## Decided alone

Did not submit, resubmit, stop or restart anything; did not touch the co-tenant or any other
user's process; did not start Step5; read only accounting/progress metadata from the running
chunk and the audit checkout. Refreshed the audit checkout's `refs/remotes/origin/main` to the
current published main as a read-only preflight (report 120 precedent); no commit, worktree
byte or code changed.

## What happens next

1. On the chunk-12 seal: per-campaign successes, §10 class counts, pooled rate, A5
   `prior_unavailable`, cap-ending counts, `budget_hit`/OOM versus co-tenants, any STOP.
2. Chunks 13–14 serially under the same halt rules; report at the 45 h threshold after
   32.875236 h more.
3. After all 14 seals: §10 stage-admission receipt → independent review → terminal audit at
   `052aa576` on `deepthought` (M2–m5 conditions); then G7 and the one frozen paired analysis.
4. Step5 when `STEP_API_KEY` appears on `deepthought`: accepted `audit → estimate → smoke`
   (+ §9 dashboard check) `→ infer → freeze` → independent `FREEZE.json` acceptance `→ score`.
   Never take Ada or the deepthought capacity the terminal audit needs.

## Idle, running elsewhere and blocked

- **Running here:** attempt-05 chunk 12 (`A5`/`openml_sonar`), session
  `d3b-prod-20261208-a-a05`, root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05`, card 6
  `GPU-3b36edea…`, started 16:31:50Z. Supervisor PID 2612872; proposer PID 3807470; sidecar
  PID 3807746. No other Paper B job.
- **Journal / remote IDs:** key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`, host
  `Ada`, kind `tmux`, intent and submitted recorded at 13:06:11Z with remote_id
  `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`. No new intent or submission this round.
- **Running elsewhere:** foreign processes on Ada's other cards (counts/MiB only; untouched);
  no Paper B HTCondor job; `condor_q` 0 jobs for `dwong` at 17:08Z.
- **Idle:** `deepthought` (audit checkout pre-staged and provenance PASS), TASL-2, TASL-7.
- **Blocked:** chunk 13 on the chunk-12 seal and chunk 14 on chunk 13; the terminal audit on
  all 14 seals plus the reviewed admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) the chunk-12 seal and its §10 counts / A5
  `prior_unavailable`; (b) the a05 session, card-6 co-tenant and `usage.json` held total;
  (c) the `STEP_API_KEY` boolean; (d) **do not resubmit or duplicate attempt 05**.

## Capture

`reports/20261209-149-capture.txt` (git tips, session/PIDs, chunk-12 progress, GPU and
co-tenant state, audit provenance JSON, Step5 gate, host state).
