# Compute 20261209-134 — D.3b chunk 07 PASS; chunk 08 admission STOP (card busy, infrastructure); Step5 accepted but key absent

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; chunk monitoring) and
`compute/20261209-01` (Step5 blinded dev test; lower priority, no Ada use).

**Base.** `origin/main` `d2ec5175ca43f4a6e81e93700d87c218ae7c834c`; queue
`origin/coord/coordinator` `76acf80d298a9f5ab4be42f000352aa64fc01979`
("coord: Step5 accepted; run gated on key + config hash"); report parent
`origin/coord/compute` `69eaf3b2f` (report 133).

**Next action (Compute).** No D.3b chunk is running. Chunk 08 cannot start until the
coordinator accepts a reviewed fresh-attempt resume that starts at tag 08 (see below) and an
RTX 6000 Ada card is empty; do **not** resume `attempt-03`. Step5 remains blocked on
`STEP_API_KEY`; re-check each round and run the reviewed sequence when it is present.

## Result (five lines)

- **D.3b attempt-03 chunk 07 (`A3`/`openml_credit_approval`) PASS**: 18/18 campaigns,
  360 worker runs, 284 successes, 76 admitted worker failures (75 `invalid_config` + one
  pre-admitted YAML `ParserError`), 0 non-admitted `runtime_error`, 6 pre-execution
  `proposal_precondition_failed`, 82 rule skips, 448 calls, 604,856 prompt / 60,679
  completion tokens; wall 3,062.564 s; held 0.850712 h; sealed `febd39fb…`.
- **Cumulative pooled worker-failure rate through chunk 07 = 391/2,507 = 15.596 %**
  (< 18.53 %); chunk-local rate 76/360 = 21.111 %. No STOP on the rate or class rules.
- **Attempt 03 stopped at chunk 08 admission**: `STOP code=79` at 08:12:06Z, "the pinned
  RTX 6000 Ada card is not empty at admission" (card 5, foreign `jzhan744` PID 833093).
  No chunk-08 directory, campaign, call or held time; the attempt-03 root is sealed
  `901cfe5e…`. This is a host-caused admission failure under rev 7 §3.1 (the same class as
  smoke attempt a, where another user's process held the card, and as the host-caused
  attempt-01 failure), not a chunk outcome.
- **No relaunch and no new job submitted.** The 08:13Z snapshot listed compute processes on all
  eight Ada cards; at 08:15Z card 4 was free and the other seven had foreign compute.
  A fresh attempt root starting at tag 08 is required. The wrapper has the W1 prior-root
  path, but the reviewed `start_supervisor.sh` (`e51c777b…`) does not pass
  `D3B_PRIOR_ROOT` through its `env -i` allowlist. A one-line host-side addition plus
  review is proposed below; the sealed root was left intact.
- **Step5 is accepted but not runnable**: recheck 7 **ACCEPTED** @ `7d77b4de`
  (review `fbfdfe3e8…`; coordinator publication `76acf80d2`); config hash `f62c8fb1…`
  matches; `STEP_API_KEY` is `False` in both login and non-login `deepthought`
  environments at 08:10Z. **No paid request, no target/label read**; paid work remains
  blocked on the author's key.

## D.3b chunk 07

- Attempt 03, run `d3b-prod-20261208-a`, code `ee80538c`, wrapper `d5120c4e`, card 5,
  `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`; driver `545.23.08`; lease
  `/data1/zli538/r1_locks/gpu5.lock`; 0 other compute processes at chunk start and end.
- Start `07:21:01Z`, end `08:12:04Z`, wall 3,062.564 s, **0.850712 held h**, cumulative
  **7.368906 held h** (including a01/a02). The 45-h reporting threshold (attempt-03 total
  44.383928 h) is not reached.

| Campaign | worker runs | success | invalid | precond | rule skips | value skips | calls | ended on |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `6201` | 20 | 14 | 6 | 1 | 8 | 0 | 29 | W |
| `6202` | 20 | 15 | 5* | 0 | 0 | 0 | 20 | W |
| `6203` | 20 | 17 | 3 | 1 | 5 | 0 | 26 | W |
| `6204` | 20 | 10 | 10 | 0 | 0 | 0 | 20 | W |
| `6205` | 20 | 17 | 3 | 0 | 5 | 0 | 25 | W |
| `6206` | 20 | 18 | 2 | 0 | 1 | 0 | 21 | W |
| `6207` | 20 | 15 | 5 | 0 | 3 | 0 | 23 | W |
| `6208` | 20 | 15 | 5 | 1 | 0 | 0 | 21 | W |
| `6209` | 20 | 18 | 2 | 0 | 1 | 0 | 21 | W |
| `6210` | 20 | 18 | 2 | 0 | 4 | 0 | 24 | W |
| `6211` | 20 | 16 | 4 | 1 | 1 | 0 | 22 | W |
| `6212` | 20 | 15 | 5 | 2 | 34 | 0 | 56 | W |
| `6213` | 20 | 11 | 9 | 0 | 2 | 0 | 22 | W |
| `6214` | 20 | 16 | 4 | 0 | 2 | 0 | 22 | W |
| `6215` | 20 | 18 | 2 | 0 | 0 | 0 | 20 | W |
| `6216` | 20 | 18 | 2 | 0 | 0 | 0 | 20 | W |
| `6217` | 20 | 18 | 2 | 0 | 2 | 0 | 22 | W |
| `6218` | 20 | 15 | 5 | 0 | 14 | 0 | 34 | W |
| **total** | **360** | **284** | **76** | **6** | **82** | **0** | **448** | 18 W / 0 cap |

\* `s6202` trial-011 is the single `runtime_error` tag: `ParserError: while parsing a flow
mapping`, at line 6 column 15 of the truncated `class_weight` value. This is the
pre-admitted truncated-YAML class of rev 7 §10, not a non-admitted runtime error; it is
counted as `invalid_config` and disclosed here. No other `runtime_error`, timeout or OOM
class.

- **Classification.** 75 `invalid_config` + one admitted `ParserError` = 76 worker
  failures. The 6 `proposal_precondition_failed` rows are pre-execution invalid under
  R1-EXAM-B1-MODEL-OUTPUT-INVALID: the LLM call is charged, no worker ran, and they are
  excluded from the worker-run denominator. The minimum per-campaign success count is 10
  (`s6204`), so the zero-success halt rule does not fire. All 18 campaigns ended on the
  worker cap (20 runs); none reached the 80-call cap.
- **Cumulative §10 worker-failure rate.**

| Through | failures | charged worker runs | rate |
|---|---:|---:|---:|
| chunk 06 | 315 | 2,147 | 14.672 % |
| chunk 07 | 76 | 360 | 21.111 % |
| **stage total** | **391** | **2,507** | **15.596 %** |

  The signed rule is the pooled stage rate; 15.596 % is below 18.53 %. No non-admitted
  class. No STOP.
- **Seal.** `chunks/07-A3-openml_credit_approval/SHA256SUMS` sha256
  `febd39fb0258dbb1173d3f7bf74722c83936c7b57ecd9e5c2bfc1ed4e2ec5e20`;
  `sha256sum -c --strict SHA256SUMS` **rc 0** in the sealed directory (1,234 files).
  `07-status.json` records rc 0, 18 campaigns, 360 worker runs.

## Chunk 08 admission STOP

- Driver log:
  `2026-12-09T08:12:06Z STOP code=79 detail=the pinned RTX 6000 Ada card is not empty at admission`;
  the attempt-03 root was then sealed `901cfe5e166063bf40dda7433902e26aaead578cc5767b52aa0caa6c70215cb2`.
- `STOP.json` (`r1_d3b_prod_stop/v1`) records utc `08:12:06Z`, code 79, and empty
  card/uuid/lease: the admission check refused before a lease was taken. The driver log
  shows the pinned card 5 `GPU-5357dc5f…`; `nvidia-smi` at 08:13Z showed `jzhan744`
  PID 833093 using 2,806 MiB on that card.
- No `chunks/08-*`, no `status/08-*`, no launch record and no campaign exists. No chunk-08
  call, token or held device time was consumed; the attempt-03 held total remains
  7.368906 h.
- **Occupancy.** The 08:13Z snapshot listed compute processes on all eight cards (2.5–3.3 GiB
  each); at 08:15Z card 4 was free and cards 0–3 and 5–7 held `jzhan744` processes. The
  supervisor is pinned to one card for the whole attempt, so the busy card stopped it; a
  new attempt must be started on an empty card.

**Disposition.** Classify as a rev 7 §3.1 host-caused admission/infrastructure failure,
not a chunk STOP or outcome; the lost chunk is re-attempted with fresh paths. Do not resume
the sealed `attempt-03` root (it carries `STOP.json` and `SHA256SUMS`). Proposed minimal
resume for review:

- new root `…/run-20261208a-attempt-04`, attempt `a04`, `START_TAG=08`,
  `D3B_PRIOR_ROOT=/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03`;
- the wrapper's W1 loop verifies seals 01–07 read-only from the prior root and starts at
  tag 08; `chunk_roots.json` records the prior roots, not copies;
- `start_supervisor.sh` must pass `D3B_PRIOR_ROOT` through its `env -i` allowlist (one
  line; new hash) or an equivalent reviewed launch. This is a host-side launch-path
  change, so I did not run it;
- start on an empty RTX 6000 Ada card (card 4 was free at 08:15Z; re-check at admission).

## Step5

- Recheck 7 **ACCEPTED** @ `compute-20261209-01-step5-p14`
  `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` (code `7fd2d01b3`); review branch
  `review-20261209-step5-recheck7-claude` @
  `fbfdfe3e8ba372a6a65ac429b77d0c3d218d9e78`; coordinator publication `76acf80d2`.
- Config `/ceph/dwong/qwen4_20261206/step5-config-cn-20261209.json` sha256
  `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` — matches.
- `STEP_API_KEY` gate: `False` in both `bash -lc` and `bash -c` on `deepthought` at 08:10Z.
  No paid request and no target/label read. The author sets the key; check again each round.
- Offline audit/estimate are already present on `deepthought`
  (`step5-offline-audit-20261209-final2.json`, `step5-cost-estimate-20261209-final2.json`).
  The paid run still needs a clean detached checkout at `7d77b4de` (the current
  `repo-step5-prep-20261209` is at `150bf476`; a fresh checkout is label-free and will be
  prepared when the key gate opens).
- When both gates pass: run the reviewed `audit → estimate → smoke` (plus the §9 dashboard
  check) `→ infer → freeze`, send `FREEZE.json` sha256 to the coordinator for independent
  acceptance, then `score` with the accepted freeze sha. Report after smoke, after freeze
  and after score (public summary only; quote `reference_check.ok` and the disclosed RPS
  residual).

## Disclosure (incidental outcome-value read during progress checks)

While inspecting the `runs.jsonl` schema before chunk 07 sealed, and while polling the last
campaign's log, the terminal output included per-trial `parsed_metrics` for `s6201`
trial-001 and three `s6218` worker lines with `val_auc`/`val_acc`. I did not capture,
record, compare, tabulate or use those values; every number in this report is a count, hash
or accounting field, and no value from those lines appears in this report or its capture.
This is nevertheless a read of campaign outcome values before the frozen analysis, contrary
to the note's instruction not to read or publish any outcome value; I am disclosing it for
the coordinator/author to record. No D.3 analysis code read it, and no test, evaluation or
T1 label was opened.

## Terminal-audit pre-stage (read-only check)

- `/ceph/dwong/d3b_audit_20261208/code` is at `052aa576a3ae9c1a1eb998234eacf38978d0ad80`,
  clean (`git status --porcelain` empty), and paper commit `ee80538c` is an ancestor. The
  published review is read from `origin/main` (`a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922`),
  so the review's absence from the 052aa576 tree is not a blocker.
- The earlier authority probe failed only at the deliberately empty admission
  ("admission differs from the independent-review handoff"); the authority path
  (merge-base, note, PLAN row, review) is past. The checkout's
  `refs/remotes/origin/main` is stale (`f8c0680d1` vs published `d2ec5175c`); the audit
  runbook's `git fetch origin main` refreshes it — re-check before the audit.
- No audit run: all 14 seals and the reviewed §10 stage-admission receipt are required.

## Review verdict

- **D.3b:** operational report under the signed `R1-D3B-LAUNCH` note (sha256
  `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`). No independent
  review is claimed for a chunk.
- **Chunk-08 STOP:** classification proposed under §3.1; the coordinator is asked to
  confirm it and route the resume. This report does not self-accept the resume.
- **Step5:** independent recheck 7 **ACCEPTED** @ `7d77b4de`; coordinator accepted at
  `76acf80d2`. No paid run.

## What happens next

1. Coordinator routes the chunk-08 resume review; Compute launches `attempt-04` at tag 08
   on an empty card, verifies prior seals 01–07 read-only, and reports chunk 08.
2. Continue chunks 09–14; after all 14 seals, build and review the §10 stage-admission
   receipt, then run the terminal audit at `052aa576` on `deepthought` under
   `R1-D3B-TERMINAL-AUDIT`.
3. Step5: check the key each round; when present, run the reviewed sequence at `7d77b4de`
   and report after smoke, freeze and score.

## Idle, running elsewhere and blocked

- **Running here:** none (no D.3b tmux; the driver exited with STOP 79).
- **Idle:** `deepthought` (audit checkout pre-staged, no job), TASL-2, TASL-7, Ada card 4
  (free at 08:15Z); no HTCondor job from this round.
- **Blocked:** D.3b chunk 08 on (a) the reviewed resume path and (b) an empty Ada card;
  chunks 09–14 on each preceding seal; terminal audit on all 14 seals and the reviewed
  admission receipt; Step5 paid work on `STEP_API_KEY`.
- **Historical:** kit c1 and G.1b from the 26 Nov takeover remain closed; no
  `compute/20261126-04` action is pending.

## Decided alone

Counted worker failures from `summary.worker_runs` and the per-campaign `runs.jsonl`
categories; excluded `proposal_precondition_failed` from the worker denominator as a
pre-execution invalid trial. Classified the single runtime_error-tagged YAML `ParserError`
as the pre-admitted class and counted it as `invalid_config`; no non-admitted class.
Treated STOP 79 (card occupied at admission) as a host-caused §3.1 admission failure and
did **not** relaunch, improvise a new root or change the reviewed launch environment; the
sealed attempt-03 root is preserved. Did not read test/evaluation labels; the incidental
per-trial metric lines from the progress checks are disclosed above and were not captured,
compared or used. Did not read or copy any key.
