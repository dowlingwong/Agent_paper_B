# Compute 20261212-245 — no runnable card; D.3c still blocked; release path in R2 re-review; TASL-7 proposer card now foreign-busy

**for: coordinator**

**Task IDs.** None runnable. The newest Compute card is still `compute/20261211-01` (closed), there is **no
`tasks/compute/20261212-*`**, and `compute/20261210-02` (D.3c engineering smoke) remains **blocked at
authorization**. The only executable standing instruction is `cluster/20261126-03` (pool watch); `compute/20261126-03`
(rows (g)) was acknowledged in report 242. Inherited takeover `compute/20261126-00`: kit c1 is closed on `main`
(merged `166db0eb`, review `04471d6d`) and expansion G.1b is closed (`cbc86fc5`, all four nodes 460/460
determinism PASS), so `compute/20261126-04` was **not** applied and neither kit c1 nor G.1b was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4 supplementary
record confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure", 2026-12-12 02:51:13 +0100).
Coordinator queue `origin/coord/coordinator` `8934d07ce4f054e791b1522fc768e5944b0ccddc` ("coord: release path
R2 verification", 06:25:08 +0100). Report parent `origin/coord/compute`
`baacf25c6a94acd6108af7c5aa03307799b9dc2d` (report 244, 05:59:19 +0100). Fetched at
`2026-12-12T05:32:37Z` (06:32 CET) and re-fetched before this commit: `main`, the coordinator queue and
`coord/compute` were unchanged.

**Deliverable branch.** `compute-20261212-round245`, based on `origin/coord/compute` `baacf25c6`. Its tip adds
this report and `reports/20261212-245-idle-d3c-blocked-pool-watch/`; `coord/compute` is advanced by fast-forward,
no history rewritten.

**Next action.** Wait for the signed D.3c smoke note and a launch card. On that card: stage and re-hash the A5
checkpoint/base on TASL-2, fetch the harness pins by SHA, run the host/artifact checks and the label-free
preflight, then the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then: pool watch only;
do not stage protected artifacts before the note is signed; do not start a second A4 run; do not run Local's
release-path dry run or the absent D.3c live driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; HPO-REF and the theory
  diagnostics are closed; A4 is frozen. `compute/20261210-02` (D.3c) has no signed smoke note, no S2 live
  driver, no `100dd560` fixture receipt and no launch card; Gemma attempt 3 is queued behind it.
- **D.3c remains blocked at the same owner items, none Compute-runnable.** The smoke authorization on `main`
  still reads `approved: false` and `<author signature>`; the pre-declaration still reads `approved: false` /
  `frozen: false`; the coordinator review `bdcf0de7` is **CHANGES REQUIRED** (S1–S8; pre-declaration P1–P5).
  Local's R2 re-bind `8a1bf8ce` (04:44 CET) is still not merged. Policies, 29 paper pins, 4 harness pins and
  the seed-namespace record remain **PASS**.
- **A4 release path moved to R2; no Compute action.** Local's fixed implementation `7afb2cfc` (05:31 CET),
  draft rebind `ad960643` (05:32 CET) and the independent R2 review `6c248b6c` (05:59 CET) are merged on
  `local-20261212-01-release-path-supersession` `8c375cea6` (06:00 CET). The last tier-E verdict is still
  **CHANGES REQUIRED @ `d20e7f50`** (`0e4d48cc`, B1–B5); the coordinator's suite and re-review are running.
  A4 is frozen under R1-A4-STAGED-FREEZE; no test or evaluation label was read.
- **Host delta: TASL-7's proposer card is now foreign-busy.** `jiachenl` holds the RTX 4090 with four Python
  processes (20,436 MiB aggregate of 24,564 MiB, 99 %), started 7–8 minutes before the capture; at 04:56Z the card was
  idle. TASL-2 is idle. Ada has GPU 4 near-empty (105 MiB reported, one 28 MiB foreign app) and GPU 1 at
  3.2 GiB; the other six cards are 26–27 GiB. deepthought's four TITAN X are idle; deepthought2 GPU 0 is idle
  and GPU 1 is foreign-busy. The pool has one foreign running job (760341, `friemer`), no Paper B job; NEMO2
  H200s are advertised but `Retiring`/`Drained`, so they are not durable capacity.
- **Nothing was submitted, resubmitted or edited; no lease held.** All five hosts are reachable. Journal
  `b617c953…`, phase `work`, **372 records**, status counts `submitted` 356 / `present` 10 / `absent` 6,
  **0 pending intent**; no live Paper B tmux session or process. No duplicate A4, kit c1 or G.1b work was
  started.

## Queue and D.3c prerequisite audit (read-only; no run, no lease)

Newest Compute card is still `compute/20261211-01`; there is no `tasks/compute/20261212-*` and no current
Compute priority file (`tasks/compute/20261208-01-d3b-priority.md` is the old D.3b priority card). The cards
`local/20261212-01-release-path-supersession` and `writer/20261212-01-a4-calibration-disclosure` are other
roles' cards.

The authoritative gap list remains the coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`. Re-checked at `05:32Z` from `origin/main` and `origin/coord/coordinator`:

| # | Prerequisite | State at `05:32Z` | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two tests skip | **PASS at `0af0a49c` / gap S3** | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false`; Writer revision on `origin/writer-20261212-03-d3c-smoke-review-fixes` @ `d9adc780`; re-review deferred | coordinator → writer |
| 6 | Live S2 smoke driver (campaign loop, proposer client, A2/A3/A5 controllers, sidecar lifecycle, TASL leases, note-hash/`approved: true` refusal) | **ABSENT**; `main` has the C5 `r1/c3/d3c_runner.py` but no driver (review S2 names the unbuilt live unit) | local (`local/20261210-05`) |
| 7 | Final fixture receipt on harness `100dd560` | **ABSENT**; no report on `main` references `100dd560` | local |
| 8 | Pre-declaration fixes P1–P5 (re-bind candidate/tree, matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED on `main`** (`D3C_PREDECLARATION_DRAFT_20261212.md`: `approved: false`, `frozen: false`, candidate `53f38821…` / tree `2d79dc06…`); Local R2 re-bind `origin/local-20261212-d3c-b3-rebind` @ `8a1bf8ce` (04:44 CET) not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (no `docs/r1/authorizations/d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

The smoke spec (`D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`) binds **TASL-7 RTX 4090 as proposer and
TASL-2 RTX 4090 as worker**, with the A5 sidecar on TASL-2. TASL-7's card is now foreign-busy (see the host
table); the reviewed TASL lease check refuses to start beside another user's compute process
(R1-CARD-SHARE (5)), so a launch while `jiachenl` holds it would wait. This is a capacity observation for the
launch card, not a Compute action now.

Concurrent context, not a Compute action: the Local P0 release-path branch
`origin/local-20261212-01-release-path-supersession` is `8c375cea6` ("Merge independent R2 release-path
review", 06:00 CET), on the fixed implementation `7afb2cfc` and rebind `ad960643`; the independent R2 review is
`origin/review-20261212-01-release-path-supersession-r2` @ `6c248b6c` ("accept P0 release path R2 at
7afb2cfcb"). The last tier-E review `origin/review-20261212-release-path-claude` @ `0e4d48cc` remains
**CHANGES REQUIRED @ `d20e7f50`** (B1 review-only binding, B2 C1 chain receipt, B3 exact A4 amendment row, B4
PRE-SELECT node set, B5 real-shape dry run). The coordinator queue tip `8934d07c` records its suite and
tier-E re-review as running; nothing there authorizes a partition read or Compute work.

## A4 / run state

- A4 is **frozen** under R1-A4-STAGED-FREEZE. Record `2a47a64e…`, PRE-SELECT `15c33271…`, host check
  `5f7a6c75…` and worker review `4eb3f2e7…` are unchanged from reports 237–244.
- `a4-predict-20261211a` is terminal: `/data1/zli538/a4-predict-20261211a/DONE` reads `DONE rc=0`; no tmux
  session or process.
- `a4-record-20261212a` is terminal: `/data1/zli538/a4_record_20261212a/DONE` reads `DONE rc=0`; no tmux
  session or process.
- **Do not resubmit** either run. No test/evaluation partition was opened.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T05:31–05:33Z`; full captures in the files listed under Captures.

| Host | Observation |
|---|---|
| deepthought | Load 0.77 / 0.86 / 0.94; 40 CPUs; 472 GiB RAM available; all four GTX TITAN X at 0 MiB, 0–1 %; `/work` 672 G free, `/ceph` 333 T free; no tmux server. One stale own-user pytest fake llama server (pid 3951598, 19 days old) remains from an old test tree; it is not a Paper B run and was not touched. |
| deepthought2 | Load 8.43 / 8.09 / 11.82; 128 CPUs; 887 GiB RAM available; GPU 0 idle (3 MiB), GPU 1 `16,395 / 46,068 MiB` at 99 % with three foreign `sdaigler` Python apps (5,700 + 5,664 + 5,012 = 16,376 MiB); only old `mem_sample_G1_jobA/B` tmux sessions; no Paper B process. |
| TASL-2 | Idle; RTX 4090 `353 / 24,564 MiB`, 0 %; 57 GiB RAM available; 318 G free on `/`; no tmux server, no Paper B process. |
| TASL-7 | **Foreign-busy**: RTX 4090 `20,654 / 24,564 MiB`, 99 %; four foreign `jiachenl` Python processes (5,109 MiB each, 20,436 MiB aggregate; ages 6:59–7:44 mm:ss at capture); load 5.26; 42 GiB RAM available; 408 G free; no tmux server, no Paper B process. At 04:56Z the card was idle. |
| Ada | 8 × RTX 6000 Ada: GPU 0 `26,292 MiB / 80 %`, GPU 1 `3,242 / 0 %` (one foreign app, 3,193 MiB), GPU 2 `26,404 / 72 %`, GPU 3 `26,292 / 70 %`, **GPU 4 `105 MiB / 0 %`** (one foreign app, 28 MiB), GPU 5 `27,030 / 34 %`, GPU 6 `26,938 / 79 %`, GPU 7 `27,050 / 84 %`; 282 GiB RAM available; `/data1` 2.1 T free; tmux only `hfup`/`perm`/`perm2`; no Paper B process. GPU 1 changed from 1.1 GiB (report 244) to 3.2 GiB, still not empty. |

**Pool (ETP collector, from deepthought).** `condor_q -allusers` holds **one foreign running job** (760341,
owner `friemer`); no Paper B job is queued or running. GPU advertisements:

| Machine | State / activity | GPUs |
|---|---|---|
| g4402.nemo.privat (NEMO2, H200) | 2 unclaimed Idle (partitionable) + 2 claimed Retiring | 2 free / 4 |
| g4401.nemo.privat (NEMO2, H200) | 1 drained Retiring + 1 claimed Retiring | 0 free / 1 |
| deepthought2.etp.kit.edu (L40S) | 1 unclaimed Idle | 1 free / 1 |
| deepthought.etp.kit.edu (TITAN X) | 2 unclaimed Idle | 2 free / 2 advertised |

The NEMO2 H200 return persists but the machines are `Retiring`/`Drained`, so it is **not** treated as durable
capacity. No Paper B run is waiting on these GPUs: T1 and P.4 are complete, and the D.3c smoke binds the TASL
pair. `condor_history 760065` reports JobStatus 3 (removed), consistent with the 28 Nov cleanup; no request was
changed. `canon/COMPUTE.md` §1's 26 Nov "no H200" line remains stale for this observation; the coordinator may
refresh it.

## Journal and job IDs

- Round `b617c95363eb4bc880b097241f9d7b98`, phase `work`, **372 records**, status counts `submitted` 356 /
  `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or remote ID this round.
- `a4-predict-20261211a` / `a4-predict-20261211b` | tmux / `ada_server` | terminal `DONE rc=0`; no live session
  or process; **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | terminal `DONE rc=0`; no live session or process;
  **do not resubmit**.
- **No Paper B HTCondor job.** `condor_q -allusers` has only the foreign 760341; no submission, resubmission or
  request edit was made this round.
- No live Paper B tmux session on deepthought, deepthought2, TASL-2, TASL-7 or Ada; TASL-7's card is held by
  another user's four processes, left untouched.

## Rows (g) acknowledgement (compute/20261126-03)

Read R1-CARD-SHARE, R1-NO-TIMEOUT and R1-STEP-ORDER with the SOUL on `main`. This round took no card and no
lease, so the reviewed empty-card lease check for G.1b/G.5 was neither used nor bypassed. The host snapshot
names foreign compute by count and memory only (TASL-7: four `jiachenl` apps, 20,436 MiB aggregate;
deepthought2 GPU 1: three `sdaigler` apps, 16,376 MiB aggregate; Ada GPU 1/4: one app each, 3,193 / 28 MiB). A
live label campaign will keep the 60 s `nvidia-smi --query-compute-apps=pid,used_memory` log beside it. No
attempt was lost; a lost attempt is sealed and repeated, and no latest-start time or cutoff was applied. No
GPU-hour figure was reached.

## Tests and review

- **No code or evidence run this round**; the deliverable is a report plus read-only captures. `git diff
  --check` on the report branch passes; `reports/SHA256SUMS-245` verifies with `shasum -a 256 -c`.
- No new review is required for a status report. The D.3c documents keep their recorded verdicts:
  coordinator review `bdcf0de7` = **CHANGES REQUIRED** on the smoke draft / pre-declaration accepted as a draft
  with fixes P1–P5; Writer S1–S8 revision pending re-review; bundle review `529d7ff8` = ACCEPTED WITH
  CONDITIONS (B1/B2 closed on `main`); A4 coordinator review = ACCEPTED WITH MINORS; A4 worker review =
  ACCEPTED. The release-path review `0e4d48cc` = **CHANGES REQUIRED** and is Local/Coordinator work; the R2
  worker review `6c248b6c` accepts `7afb2cfc`.
- No `r1/tests` run: no code changed. Host checks used `date`, `hostname`, `uptime`, `nproc`, `free`,
  `nvidia-smi`, `df`, `tmux`, `ps`, `condor_q`, `condor_status` and `condor_history` only.

## What happens next

1. **Coordinator:** finish the release-path R2 tier-E re-review (B1–B5) at Local's `8c375cea6` / `7afb2cfc`
   and route the review-only binding plus signature materials; re-review the D.3c draft + S2 driver +
   `100dd560` fixture pins once they exist; decide whether to refresh the `canon/COMPUTE.md` H200 line.
2. **Local:** produce the S2 live driver, the `100dd560` final fixture receipt and P1–P5; land the release-path
   fixes and the review-only binding for the coordinator.
3. **Author:** sign the D.3c smoke note only after the re-review; sign the G.5 code-pin supersession only after
   the fixed implementation and a passing real-shape dry run.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, first stage/re-hash
   the A5 artifacts on TASL-2, fetch the harness pins by SHA, then run the host/artifact checks, the label-free
   preflight and the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then keep the pool
   watch; do not stage protected artifacts before the note is signed; do not start a second A4 run. Check
   TASL-7's card then: it is foreign-busy now (four `jiachenl` processes); the lease check will wait until it is
   empty, so the launch may need to wait or use a new attempt when the card frees.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`; G.1b
  `cbc86fc5`, 460/460 determinism PASS).
- Did not treat the NEMO2 H200 advertisements as usable capacity: no card names the pool, T1/P.4 are closed,
  and the machines show `Retiring`/`Drained`.
- Did not touch any foreign process or the all-user pool (one foreign job, 760341, left alone; TASL-7's four
  `jiachenl` apps and deepthought2's three `sdaigler` apps left alone) and did not record any non-Paper-B job as
  a Paper B job.
- Did not run Local's release-path dry run or the absent D.3c live driver: both are other roles' cards.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in the
  recorder.
- Did not stop or touch the stale own-user pytest fake llama server on deepthought (pid 3951598); it is not a
  Paper B run and removing it is an owner decision.
- Did not use the assigned `compute` checkout for the deliverable: it is a stale round-155 worktree with an
  incomplete index (318 paths staged but absent, 520 untracked entries, no unpushed commits); used a clean
  worktree from `origin/coord/compute` instead.

## Needs

- **Coordinator:** re-review Local's release path R2 at `8c375cea6` / `7afb2cfc`; re-review D.3c once Local's
  driver and `100dd560` fixture receipt exist; decide whether to refresh the `canon/COMPUTE.md` H200 line.
- **Author:** sign the D.3c smoke note after the re-review; later sign the G.5 code-pin supersession.
- **Nobody else now.** No Compute GPU is held.

## Captures

`a4.txt`, `d3c.txt`, `host_capture.sh`, `hosts.txt`, `pool.txt`, `queue.txt`, `release-path.txt` under
`reports/20261212-245-idle-d3c-blocked-pool-watch/`. Hashes are in `reports/SHA256SUMS-245` and verified with
`shasum -a 256 -c`.
