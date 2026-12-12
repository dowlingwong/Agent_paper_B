# Compute 20261212-246 — no runnable card; D.3c still blocked at authorization; release path R2 accepted, signature pending; TASL-7 still foreign-busy

**for: coordinator**

**Task IDs.** None runnable. The newest Compute card is still `compute/20261211-01` (closed); there is **no
`tasks/compute/20261212-*`**. `compute/20261210-02` (D.3c engineering smoke) remains **blocked at
authorization**; `compute/20261210-01` (HPO-REF) is closed. The only executable standing instruction is
`cluster/20261126-03` (pool watch); `compute/20261126-03` (rows (g)) was acknowledged in report 242. Inherited
takeover `compute/20261126-00`: kit c1 is closed on `main` (merged `166db0eb`, review `04471d6d`) and expansion
G.1b is closed (`cbc86fc5`, all four nodes 460/460 determinism PASS), so `compute/20261126-04` was **not
applied** and neither kit c1 nor G.1b was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4 supplementary
record confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure", 02:51:13 +0100). Coordinator queue
`origin/coord/coordinator` `f479863139c05a80cf3fcb8bebca9cdb0fd42c99` ("coord: round 07:00", 06:54:55 +0100).
Report parent `origin/coord/compute` `036598d571c5cfcd2c311d4b05914c4a82aa6f63` (report 245, 06:34:59 +0100).
Fetched at `2026-12-12T06:07:47Z` and re-fetched before this commit; `main`, the coordinator queue and
`coord/compute` were unchanged. The assigned `compute` checkout is still the stale round-155 worktree
(`b787b04b9`, 0 ahead / 114 behind `coord/compute`, 320 changed index entries + 521 untracked); this report
uses a clean worktree from `origin/coord/compute`.

**Deliverable branch.** `compute-20261212-round246`, based on `origin/coord/compute` `036598d57`. Its tip adds
this report and `reports/20261212-246-idle-d3c-blocked-standing-watch/`; `coord/compute` is advanced by
fast-forward, no history rewritten.

**Next action.** Wait for the signed D.3c smoke note and a launch card. On that card: stage and re-hash the A5
checkpoint/base on TASL-2, fetch the harness pins by SHA, run the host/artifact checks and the label-free
preflight, then the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then: pool watch only;
do not stage protected artifacts before the note is signed; do not start a second A4 run; do not run Local's
release-path dry run or an unbuilt D.3c live driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; HPO-REF and the theory
  diagnostics are closed; A4 is frozen. `compute/20261210-02` (D.3c) has no signed smoke note, no launch card
  and still no merged S2 live driver; Gemma attempt 3 is queued behind it.
- **D.3c moved on Local's side only, not to a signature.** The smoke authorization on `main` still reads
  `approved: false` / `<author signature>`; the pre-declaration still reads `approved: false` / `frozen: false`.
  Local's R2 pre-declaration re-bind `8a1bf8ce` (04:44 CET) and the final-fixture receipt branch
  `local-20261212-d3c-s3-final-fixture` `982a1779` (06:45 CET) exist but are **not merged**; the combined
  D.3c re-review still waits on the S2 live driver.
- **A4 release path reached R2 acceptance; no Compute action yet.** Local's fixed implementation `7afb2cfc`
  (branch `local-20261212-01-release-path-supersession` `8c375cea6`) and the independent R2 worker review
  `6c248b6c` are ready; STATE 07:00 records the tier-E re-review ACCEPTED WITH MINORS (review-only binding
  `bd7c6a32`, child of `7afb2cfc`). The supersession draft on `main` still has placeholders
  (`implementation_commit: <…>`, `code_review_commit: <…>`, `signed_by: <author signature>`), and no signed
  supersession exists on any ref. The author signature is the gate; the one-push recipe is coordinator work.
- **Host delta since 245 is small.** TASL-7 is still foreign-busy: four `jiachenl` `train_dexrl.py` processes,
  20,436 MiB aggregate of 24,564 MiB (four × 5,109 MiB), 99 %, now ~43 min old (started ~05:24Z; report 245 saw
  the same four at ~7 min). TASL-2 is idle. Ada GPU 1 dropped from 3,242 MiB to 5 MiB (foreign app exited) and
  GPU 4 remains near-empty at 105 MiB; the other six cards are 26–27 GiB. deepthought's four TITAN X are idle;
  deepthought2 GPU 0 is idle and GPU 1 is foreign-busy. The pool has one foreign running job (760341,
  `friemer`), no Paper B job.
- **Nothing was submitted, resubmitted or edited; no lease held.** All five hosts are reachable. Journal
  `a3038a66…`, phase `work`, **372 records**, status counts `submitted` 356 / `present` 10 / `absent` 6,
  **0 pending intent**; no live Paper B tmux session or process. No duplicate A4, kit c1, G.1b or HPO work was
  started.

## Queue and prerequisite audit (read-only; no run, no lease)

Newest Compute card is still `compute/20261211-01`; there is no `tasks/compute/20261212-*` and no current
Compute priority file (`tasks/compute/20261208-01-d3b-priority.md` is the old D.3b priority card). The cards
`local/20261212-01-release-path-supersession` and `writer/20261212-01-a4-calibration-disclosure` are other
roles' cards; neither carries a Compute sub-unit.

The authoritative gap list remains the coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`. Re-checked at `06:08Z` from `origin/main` and `origin/coord/coordinator`:

| # | Prerequisite | State at `06:08Z` | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two tests skip | **PASS at `0af0a49c` / gap S3** | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false`; Writer revision `d9adc780`; re-review deferred | coordinator → writer |
| 6 | Live S2 smoke driver (campaign loop, proposer client, A2/A3/A5 controllers, sidecar lifecycle, TASL leases, note-hash / `approved: true` refusal) | **ABSENT**; `main` has the C5 `r1/c3/d3c_runner.py` but no driver (review S2 names the unbuilt live unit) | local (`local/20261210-05`) |
| 7 | Final fixture receipt on harness `100dd560` | **BRANCH ONLY** `local-20261212-d3c-s3-final-fixture` `982a1779` (06:45 CET); not merged | local |
| 8 | Pre-declaration fixes P1–P5 (re-bind candidate/tree, matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED on `main`** (`D3C_PREDECLARATION_DRAFT_20261212.md`: `approved: false`, `frozen: false`); Local R2 re-bind `8a1bf8ce` (04:44 CET) not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (no signed `d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

The smoke spec (`D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`) binds **TASL-7 RTX 4090 as proposer and
TASL-2 RTX 4090 as worker**, with the A5 sidecar on TASL-2. TASL-7's card is still foreign-busy (four
`jiachenl` training processes), and the reviewed TASL lease check refuses to start beside another user's
compute process (R1-CARD-SHARE (5)), so a launch while `jiachenl` holds it would wait. This is a capacity
observation for the launch card, not a Compute action now.

## A4 / release path

- A4 is **frozen** under R1-A4-STAGED-FREEZE. Record `A4_SUPPLEMENTARY_20261212.md` re-hashes to
  `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63`; `A4_PRESELECT_20261212.json`
  re-hashes to `15c33271693c95c3607eacaac203b450d51db5842155f4224864241a550a12f2`, both matching PLAN §10
  12 Dec (a).
- `a4-predict-20261211a` is terminal: `/data1/zli538/a4-predict-20261211a/DONE` reads `DONE rc=0`; no process.
- `a4-record-20261212a` is terminal: `/data1/zli538/a4_record_20261212a/DONE` reads `DONE rc=0`; no process.
- **Do not resubmit** either run. No test/evaluation partition was opened.
- Release-path lineage: implementation `7afb2cfc` (Local, 05:31 CET), draft rebind `ad960643`, independent R2
  worker review `6c248b6c` (05:59 CET), branch `8c375cea6` (06:00 CET); coordinator tier-E R2 accepted at
  07:00 (binding `bd7c6a32`), draft `coord-20261212-g5-supersession-draft` `2ff38b16` with sha256
  `6a0a4fb6…`. `release.py` on `main` is still `5b5f6d4f` and must stay so until the supersession is signed;
  the merge must be **one push** (implementation + review-only binding + signed copy + PLAN row).

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T06:07:28–06:07:50Z`; full captures in the files listed under Captures.

| Host | Observation |
|---|---|
| deepthought | Load 0.92 / 0.83 / 1.03; 40 CPUs; 472 GiB RAM available; all four GTX TITAN X at 0 MiB, 0–1 %; `/work` 672 G free, `/ceph` 333 T free; no tmux server. One stale own-user pytest fake llama server (pid 3951598, 19 days old) remains from an old test tree; it is not a Paper B run and was not touched. |
| deepthought2 | Load 7.50 / 7.60 / 7.77; 128 CPUs; 887 GiB RAM available; GPU 0 idle (3 MiB), GPU 1 `16,395 / 46,068 MiB` at 99 % with three foreign `sdaigler` Python apps (5,700 + 5,664 + 5,012 = 16,376 MiB); only old `mem_sample_G1_jobA/B` tmux sessions; no Paper B process. |
| TASL-2 | Idle; RTX 4090 `353 / 24,564 MiB`, 0 %; load 0.19; 57 GiB RAM available; 318 G free on `/`; no tmux server, no Paper B process. |
| TASL-7 | **Foreign-busy**: RTX 4090 `20,654 / 24,564 MiB`, 99 %; four foreign `jiachenl` `train_dexrl.py` processes (5,109 MiB each, 20,436 MiB aggregate; elapsed 42:17–43:02 at capture, started ~05:24Z); load 5.15; 42 GiB RAM available; 408 G free; no tmux server, no Paper B process. |
| Ada | 8 × RTX 6000 Ada: GPU 0 `26,292 MiB / 72 %`, GPU 1 `5 / 0 %`, GPU 2 `26,404 / 85 %`, GPU 3 `26,292 / 83 %`, **GPU 4 `105 MiB / 0 %`** (one foreign app, 28 MiB), GPU 5 `27,030 / 88 %`, GPU 6 `26,938 / 85 %`, GPU 7 `27,050 / 92 %`; load 44.30; 262 GiB RAM available; `/data1` 2.1 T free; tmux only `hfup`/`perm`/`perm2`; no Paper B or A4 process. |

**Pool (ETP collector, from deepthought).** `condor_q -allusers` holds **one foreign running job** (760341,
owner `friemer`, submitted 10 Dec); no Paper B job is queued or running. GPU advertisements: NEMO2
`g4402.nemo.privat` has 2 unclaimed Idle (partitionable) + 2 claimed Retiring H200; `g4401.nemo.privat` has 1
drained Retiring + 1 claimed Retiring; deepthought2 has 1 unclaimed Idle L40S; deepthought has 2 unclaimed Idle
TITAN X. The NEMO2 H200 return persists but the machines are `Retiring`/`Drained`, so it is **not** treated as
durable capacity. No Paper B run is waiting on these GPUs: T1 and P.4 are complete, and the D.3c smoke binds
the TASL pair.

## Journal and job IDs

- Round `a3038a6651bd4de3bfaa92bf63606e5d`, phase `work`, **372 records**, status counts `submitted` 356 /
  `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or remote ID this round. Last
  recorded ID: `a4-record-20261212a` (tmux / `ada_server`, terminal `DONE rc=0`).
- `a4-predict-20261211a` / `a4-predict-20261211b` | tmux / `ada_server` | terminal `DONE rc=0`; no live
  session or process; **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | terminal `DONE rc=0`; no live session or process; **do not
  resubmit**.
- **No Paper B HTCondor job.** `condor_q -allusers` has only the foreign 760341; no submission, resubmission or
  request edit was made this round.
- No live Paper B tmux session on deepthought, deepthought2, TASL-2, TASL-7 or Ada; TASL-7's card is held by
  another user's four processes, left untouched.

## Rows (g) acknowledgement (compute/20261126-03)

Read R1-CARD-SHARE, R1-NO-TIMEOUT and R1-STEP-ORDER with the SOUL on `main`. This round took no card and no
lease, so the reviewed empty-card lease check for G.1b/G.5 was neither used nor bypassed. The host snapshot
names foreign compute by count and memory only (TASL-7: four `jiachenl` apps, 20,436 MiB aggregate;
deepthought2 GPU 1: three `sdaigler` apps, 16,376 MiB aggregate; Ada GPU 4: one 28 MiB app). A live label
campaign will keep the 60 s `nvidia-smi --query-compute-apps=pid,used_memory` log beside it. No attempt was
lost; a lost attempt is sealed and repeated, and no latest-start time or cutoff was applied. No GPU-hour figure
was reached.

## Tests and review

- **No code or evidence run this round**; the deliverable is a report plus read-only captures. `git diff
  --check` on the report branch passes; `reports/SHA256SUMS-246` verifies with `shasum -a 256 -c`.
- No new review is required for a status report. The D.3c documents keep their recorded verdicts: coordinator
  review `bdcf0de7` = **CHANGES REQUIRED** on the smoke draft / pre-declaration accepted as a draft with fixes
  P1–P5. The release-path R2 worker review `6c248b6c` accepts `7afb2cfc`; the tier-E R2 review is recorded
  ACCEPTED WITH MINORS in STATE 07:00 (binding `bd7c6a32`), while the earlier tier-E verdict at `d20e7f50`
  (`0e4d48cc`) remains **CHANGES REQUIRED** for the historical record.
- No `r1/tests` run: no code changed. Host checks used `date`, `hostname`, `uptime`, `nproc`, `free`,
  `nvidia-smi`, `df`, `tmux`, `ps`, `condor_q` and `condor_status` only.

## What happens next

1. **Coordinator:** finish the supersession one-push package and present the signature; re-review the D.3c
   draft + S2 driver + `100dd560` fixture pins once Local's driver exists; decide whether to refresh the
   `canon/COMPUTE.md` H200 line.
2. **Local:** produce the S2 live driver, merge the `100dd560` final fixture receipt and P1–P5; finish the
   release-path one-push binding for the coordinator.
3. **Author:** sign the D.3c smoke note only after the re-review; sign the G.5 code-pin supersession after the
   coordinator's suite shows 0 new.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, first stage/re-hash
   the A5 artifacts on TASL-2, fetch the harness pins by SHA, then run the host/artifact checks, the label-free
   preflight and the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then keep the pool
   watch; do not stage protected artifacts before the note is signed; do not start a second A4 run. Check
   TASL-7's card then: it is foreign-busy now (four `jiachenl` processes), and the lease check will wait until
   it is empty, so the launch may need to wait or use a new attempt when the card frees.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`; G.1b
  `cbc86fc5`, 460/460 determinism PASS).
- Did not treat the NEMO2 H200 advertisements as usable capacity: no card names the pool, T1/P.4 are closed,
  and the machines show `Retiring`/`Drained`.
- Did not touch any foreign process or the all-user pool (one foreign job, 760341, left alone; TASL-7's four
  `jiachenl` apps and deepthought2's three `sdaigler` apps left alone) and did not record any non-Paper-B job
  as a Paper B job.
- Did not run Local's release-path dry run or an unbuilt D.3c live driver: both are other roles' cards.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in the
  recorder.
- Did not stop or touch the stale own-user pytest fake llama server on deepthought (pid 3951598); it is not a
  Paper B run and removing it is an owner decision.
- Did not use the assigned `compute` checkout for the deliverable: it is a stale round-155 worktree with an
  incomplete index (320 changed entries, 521 untracked, no unpushed commits); used a clean worktree from
  `origin/coord/compute` instead.

## Needs

- **Coordinator:** present the G.5 supersession signature after the suite; re-review D.3c once Local's driver
  and `100dd560` fixture receipt are merged; decide whether to refresh the `canon/COMPUTE.md` H200 line.
- **Author:** sign the G.5 code-pin supersession; later sign the D.3c smoke note after the re-review.
- **Nobody else now.** No Compute GPU is held.

## Captures

`a4.txt`, `d3c.txt`, `hosts.txt`, `host_capture.sh`, `journal-tail.txt`, `pool.txt`, `queue.txt`,
`release-path.txt` under `reports/20261212-246-idle-d3c-blocked-standing-watch/`. Hashes are in
`reports/SHA256SUMS-246` and verified with `shasum -a 256 -c`.
