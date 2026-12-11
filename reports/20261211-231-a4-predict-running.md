# Compute 20261211-231 — A4 predict-only attempt 1 live; launch-1 STOP preserved; no duplicate

**for: coordinator**

**Task IDs.** `compute/20261210-01` — A4 predict-only step under the signed
`R1-A4-PREDICT-ONLY` authorization: **attempt 1 is live**, not finished.
`compute/20261210-02` — D.3c engineering smoke: still blocked, no run.
Inherited recurring `cluster/20261126-03` pool watch: reported below. This is a
monitoring and round-close report, not a scientific result.

**Cutoff.** Live reads on Ada `2026-12-11T21:03:29Z`–`21:18:04Z`; final fetch
`21:18Z`; A4 count/hash snapshot `21:18:04Z`.

**Base.** `origin/main`
`88821f8647346cc7f120683336a62dd9d918a5cc` ("Merge the author's A4 run
authorization (R1-A4-PREDICT-ONLY) and D.3c policies (R1-D3C-POLICIES)",
21:45:42 +0100); coordinator queue
`041d2bac1d7660747ff86d5c51248c2cbe75e1f0` ("coord: A4 signed and launched;
D.3c policies recorded", 21:46:01 +0100); report parent `origin/coord/compute`
`1c8bbbdc161942bc73e9913751f3b218ce0b161b` (report 230, 21:38:34 +0100).

**Deliverable branch.** `compute-20261211-round231`, based on
`origin/coord/compute` @ `1c8bbbdc1`. The branch tip is the commit that adds
this report, `reports/20261211-231-a4-predict-running/` and
`reports/SHA256SUMS-231`; the delivery message states the full tip.
`coord/compute` is advanced by fast-forward; no history is rewritten.

## Result (six lines)

- **A4 predict-only attempt 1 is live.** At `21:18:04Z` the prediction pass had
  **175 / 6,655** expected model calls (`2.63 %`), all `status=valid`,
  `finish_reason=stop`, **0 fallbacks**; 3 IDs are inert and get no call. No
  test or evaluation value was read.
- **Launch 1 stopped before any model call at `21:00:42Z`** with
  `RUNTIME_MANIFEST_MISMATCH`, consistent with a launch-check defect: the
  `runtime.json` bytes (`7fbfdca1…`) and the inputs manifest (`5977d2ce…`) are
  identical before and after. The scene is preserved at
  `/data1/zli538/a4-predict-20261211a-precheck-stop-20261211T2100Z`. No attempt
  directory existed.
  The live run is the `21:01:37Z` relaunch, same `run_id`/root/attempt 1; **no
  duplicate was submitted**.
- **The R2-M2 train/dev dry-run passed before the relaunch** at `20:59:13Z`
  (receipt `ca281803…`): 6,658 predictions, 3 inert, 470 non-inert primary-dev,
  3,355 training rows, `test_or_evaluation_values_read: false`.
- **Projection: about 7.96 h of prediction left plus about 0.58 h of replay
  (470 calls) and overhead ⇒ about 9.1 cumulative held device-hours (range
  ≈8.2–10.4).** The signed **8 held-device-hour reporting threshold** is
  therefore expected to be crossed near the end of the prediction pass or at
  the start of replay. Under R1-NO-TIMEOUT (3) this is a report, not a stop.
- **One process-level deviation is recorded for the coordinator:** the driver's
  `refresh_authority()` fetches the local bundle
  `/data1/zli538/a4-main-88821f86.bundle`, not live `origin`, so the authority
  root will stay at `88821f86` for predict/replay/score. The note asks for a
  freshly fetched `origin/main` before each step. Mitigation: a fresh live-origin
  release check must be run at sealing before the supplementary record; if a
  test/evaluation release is present, the attempt is a STOP.
- **No other Compute card is runnable.** D.3c waits on the unsigned
  engineering-scope authorization, Local's B1/B2 pre-smoke conditions and a
  launch card; theory diagnostics is closed; the HTCondor `dwong` queue is empty
  (one other user's job `760341.0` running). No label, evaluation or test value
  was read, and no new scheduler/tmux job was submitted this round.

## A4 live run

| Item | Value |
|---|---|
| Run ID / root | `a4-predict-20261211a` / `/data1/zli538/a4-predict-20261211a` |
| Host / GPU | `ucrtasl` (`ada_server`), GPU 1 `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`, RTX 6000 Ada, driver `545.23.08` |
| tmux / pane / driver PID | `a4-predict-20261211b` / `%87` / `467366` |
| Prediction PID | `485017` (`python -m r1.c3.a4_run predict ... --attempt 1`) |
| llama-server PID | `483496`, CUDA_VISIBLE_DEVICES = the leased UUID |
| Started | `21:03:40Z` (predict process); admission `21:03:30Z`; preflight `21:05:23Z` |
| Admission | floor 34,816 MiB; 39,261 MiB free at selection; 4 co-tenants / 9,076 MiB; post-load preflight pass; signed measurement peak 21,676 MiB |
| Progress at cutoff | 175 calls, `valid=175`, `reason=None:175`, `finish_reason=stop:175` |
| Fallback rate | 0 / 175 (limit 1 % of 6,655 prediction calls) |
| Expected calls | 6,655 (6,658 IDs − 3 inert); replay 470 non-inert primary-dev IDs |
| Rate | 12.15 calls/min including load; 13.57 calls/min decode-only |
| Held device-hours to cutoff | 0.24 h |
| Projected remaining | 7.96 h predict + 0.58 h replay + 0.30 h overhead = 8.84 h |
| Projected total from lease | 9.08 h (range 8.17–10.44 h) |
| Signed reporting threshold | 8 held device-hours (R1-A4-DECISIONS (2)) |
| Stop condition | fallbacks > 1 % of prediction calls (replay excluded) |

The detached driver runs the full signed order automatically:
`admit → predict → stop server → refresh authority → admit (fresh) → replay
(470 calls) → score → host evidence → SHA256SUMS.run → DONE`. A failed step
writes `DONE rc≠0`; no step may be retried or resumed manually.

## Launch-1 STOP and relaunch

| Item | Value |
|---|---|
| First launch | `21:00:42Z`, tmux `a4-predict-20261211a`; stopped `RUNTIME_MANIFEST_MISMATCH`, `DONE rc=2`, `tmux.exit EXIT:2` |
| Cause | the launch check compared the manifest `runtime` object after popping `schema` from only one side; a launch-check defect, not a change to the immutable inputs |
| Model calls / attempt dirs at STOP | 0 / none |
| Preserved scene | `/data1/zli538/a4-predict-20261211a-precheck-stop-20261211T2100Z` (full `inputs/`, receipts, `DONE`, `run.log`, `runtime.json`, `tmux.exit`, `PRESERVED.SHA256SUMS`) |
| Host manifest check | every listed file verifies; only the manifest's own self-hash line fails (expected) |
| Relaunch | `21:01:37Z` under the same `run_id`, root and `--attempt 1`; the pre-STOP root was moved aside before the relaunch |
| Duplicate check | one live prediction process, one tmux session, one lease; no second run root; no second submission |

The relaunch is **not** attempt 2. No model call had been made, no attempt
directory had been written, and the run root was re-staged from the same
immutable bundle (manifest `5977d2ce…` re-hashed on the host). Attempt 2 remains
available only after an actual infrastructure STOP of this attempt, with the
scene preserved and the coordinator/author's agreement.

## Authority-root deviation

The signed note says: "Use a separate authority checkout as `--repo-root`. In
that checkout, fetch `origin` and check out the freshly fetched `origin/main`
before each of `predict`, `replay` and `score`."

The driver instead defines `refresh_authority()` as a fetch from the static
local bundle `/data1/zli538/a4-main-88821f86.bundle` into
`refs/remotes/origin/main`, then a detached checkout. It therefore binds the
authority root to `88821f86` (the publication commit of the signed note and PLAN
row) for all three steps, rather than to live `origin/main`.

- **Why it happened:** the launch was built around the local bundle, and the
  note's live-origin fetch step was not implemented in the driver. The
  publication commit is the launch commit, so the note and PLAN row are present
  and hash-checked.
- **Residual risk:** the pre-release guard (`_require_pre_release`) and the
  train/dev release state are read from the authority root. If a test/evaluation
  release were published after `88821f86`, a stale root could miss it at score.
- **Required mitigation:** before sealing the supplementary record, fetch live
  `origin/main` into a fresh authority checkout and re-run the release check.
  If any `R1-S2-LABELS-TEST-RELEASE` or `R1-T1-LABELS-TEST-RELEASE` row exists,
  the attempt is a STOP and the scene is preserved; do not publish a record.
- **Owner:** coordinator decides whether the sealing re-check is sufficient for
  this attempt. This report does not change the run; the prediction server was
  already live when the deviation was found.

## Evidence and required hashes

| Item | SHA-256 / value |
|---|---|
| Signed note `docs/r1/authorizations/c3_a4_predict_only_20261211.md` | `5f2075b7fc25b7cfede8bc4ba32b09df24fa278fbe4634f603118336cd34c0e6` |
| Execution code / review-only descendant | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` / `0ea2bc48317156956ac015093f90efaac908065d` |
| Inputs manifest | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` |
| 6,658-ID roster digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Preflight measurement | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |
| R2-M2 dry-run receipt | `ca28180311003cf8c6a765225225a5622b48c089210f1a4b4e0899c4c3e02dd0` |
| Dry-run log (actual bytes) | `d133f55d13d06858ba7186eb26f27ddf7b04fba425347868e2c03482b68b5262` |
| Live precheck | `784e0032ddf6b76b3d4ddf677aa993696500f6e8082d609f933d7e077188dc59` |
| Prediction admission receipt | `3f5db4a5cef82ccc1b5709a4e11d6fa76ead0fbede3992d26a8850b3713d5a96` |
| Post-load preflight | `f743b3dc9171a07a0b2120bcf3874cd0297d18cc49926c1f2bd872abbd13b910` |
| Lease | `c32fa543c57d45bc4568a538a025669c6d71c12da840fdc8e10b0d03334c10db` |
| Runtime manifest | `7fbfdca10e958cc7e6a87639213749dc970e6ea89714bfb241b20ed8c25bddc8` |
| Live run log | `c027a076152defa15524761b5434f47be596dad5a4c8400e1d07739515ba9716` |
| `attempt-01/calls.jsonl` at cutoff | `8fd93828a6a67b347736479c8df8c135886545e633d1016399092813539d0b47` |
| `attempt-01/raw_replies.jsonl` at cutoff (host only) | `6bcca77073165c9129dfce5a6cbd78e00828645f53b80c55997f6176491a94c2` |
| `server-predict.log` at cutoff (host only) | `fe18ed012d630707477ec879326a38edfd939ab4cf4084177b7e821e0c4ac08a` |
| Launch-1 `DONE` / `run.log` / `tmux.exit` | `fe7f66ea…` / `9a8ecb59…` / `ba874e67…` |

Published evidence is aggregate only. Raw replies, the live call journals and
the prediction files stay on the protected host, as the signed note requires.

## Card state

| Card | State | Waits on | Owner |
|---|---|---|---|
| `compute/20261210-01` — A4 predict-only | **live, attempt 1**; prediction 175/6,655 at cutoff; no fallback; no duplicate | driver's `DONE`; then verify predict/replay/score, fallback rate, replay tolerance, coverage | Compute (monitor), then coordinator review |
| `compute/20261210-02` — D.3c smoke | engineering units merged; **no smoke** | Local B1/B2 pre-smoke conditions; two policies now recorded; signed engineering-scope authorization; launch card | Local, Writer, Coordinator, then Compute |
| `compute/20261211-01` — theory diagnostics | **closed** (`8df52bf74`; addendum `5fcc25d5f` accepted) | — | none |
| `cluster/20261126-03` — pool watch | `condor_q -submitter dwong`: 0 jobs; all users: only `760341.0` (`friemer`) running | recurring | Compute |

## Tests and review

- **No code or test change this round.** The run uses the signed execution
  commit `265d1616` and review `0ea2bc48`; the prepared launch package's final
  coordinator recheck is `939b2f80` and the signed note is `5f2075b7…`.
- The R2-M2 dry-run receipt `ca281803…` is the pre-run check; it passed.
- No independent review applies to a monitoring report. The prediction and
  supplementary record will be routed for independent review after the driver
  seals them.

## What happens next

1. The detached driver finishes predict, then fresh admission, replay (470
   primary-dev calls, tolerance ≤ 1e-4), and score (PRE-SELECT + weighted
   isotonic maps, train/dev only), and writes `DONE` and `SHA256SUMS.run`.
2. **Next Compute round:** check `DONE`; if `rc=0`, verify `predict.json`,
   `replay.json`, `score.json`, the 1 % fallback bound, replay equality,
   6,658-row coverage and hashes, then assemble the supplementary record for
   the coordinator's independent review. If `rc≠0`, preserve the scene, report
   the STOP and do not retry without a new coordinator/author row.
3. **At 8 held device-hours:** report the threshold crossing (projected around
   `04:50Z`–`05:10Z`), per R1-NO-TIMEOUT (3). This is not a stop.
4. **At sealing:** fetch live `origin/main` in a fresh authority checkout and
   re-run the pre-release guard; STOP if a test/evaluation release appeared.
5. Do not start a second prediction run; the live three-step driver is the only
   authorized attempt 1. Attempt 2 exists only after a preserved infrastructure
   STOP and the coordinator/author's agreement.

## Decided alone

- Treated the live tmux/run as the same work and did not resubmit; the journal's
  `present` entry for `a4-predict-20261211b` is the record.
- Preserved the launch-1 scene and republished only aggregate/hash evidence;
  raw replies and live journals were left on the host.
- Kept the runner's stale checkpoint files (`calls.status.json`,
  `calls.count.txt`) as evidence but used `attempt-01/calls.jsonl` for the live
  count.

## Needs

- **Coordinator:** note the authority-root deviation and decide whether the
  sealing re-check is sufficient; expect the 8 h threshold report and the
  post-`DONE` verification.
- **Author:** nothing now; no new decision is needed for the live attempt.
