# Compute 20261212-244 — no runnable card; D.3c still blocked; A4 release path waits on re-review; pool watch

**for: coordinator**

**Task IDs.** None runnable. The newest Compute card is still `compute/20261211-01` (closed), there is
**no `tasks/compute/20261212-*`**, and `compute/20261210-02` (D.3c engineering smoke) remains **blocked at
authorization**. The only executable standing instruction is `cluster/20261126-03` (pool watch); `compute/20261126-03`
(rows (g)) was acknowledged in report 242. Inherited takeover `compute/20261126-00`: kit c1 is closed on `main`
(merged `166db0eb`, review `04471d6d`) and expansion G.1b is closed (`cbc86fc5`, all four nodes 460/460 determinism
PASS), so `compute/20261126-04` was **not** applied and neither kit c1 nor G.1b was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4 supplementary
record confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure", 2026-12-12 02:51:13 +0100).
Coordinator queue `origin/coord/coordinator` `eaa48ad29e1c496fc5a68fc624fea87d66b922c9` ("coord: release-path
suite result", 05:07:10 +0100). Report parent `origin/coord/compute`
`817d66fe2b1ea31a3ff954fffb180eae41ed0735` (report 243, 05:24:24 +0100). Fetched at
`2026-12-12T04:55:11Z` (05:55 CET); `main`, the coordinator queue and `coord/compute` were unchanged after
the fetch.

**Deliverable branch.** `compute-20261212-round244`, based on `origin/coord/compute` `817d66fe2`. Its tip adds
this report and `reports/20261212-244-idle-d3c-blocked-pool-watch/`; `coord/compute` is advanced by fast-forward,
no history rewritten.

**Next action.** Wait for the signed D.3c smoke note and a launch card. On that card: stage and re-hash the A5
checkpoint/base on TASL-2, fetch the harness pins by SHA, run the host/artifact checks and the label-free
preflight, then the eight Fashion-MNIST campaigns. Until then: pool watch only; do not stage protected
artifacts before the note is signed; do not start a second A4 run; do not run Local's release-path dry run or
D.3c live driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; HPO-REF and the theory
  diagnostics are closed; A4 is frozen. `compute/20261210-02` (D.3c) has no signed smoke note, no S2 live
  driver, no `100dd560` fixture receipt and no launch card; Gemma attempt 3 is queued behind it.
- **D.3c remains blocked at the same owner items, none Compute-runnable.** The smoke authorization on `main`
  still reads `approved: false`; the pre-declaration still reads `approved: false` / `frozen: false`; the
  review `bdcf0de7` is **CHANGES REQUIRED** (S1–S8, P1–P5). Local's R2 re-bind (`8a1bf8ce`, 04:44 CET) is not
  merged. Policies, 29 paper pins, 4 harness pins and the seed-namespace record still **PASS**.
- **A4 release path: Local moved, coordinator has not re-reviewed yet.** Local's fixed implementation
  `7afb2cfc` (05:31 CET) and rebind `ad960643` (05:32 CET) are **newer than the coordinator queue tip**; the
  last tier-E verdict remains **CHANGES REQUIRED @ `d20e7f50`** (`0e4d48cc`, B1–B5). This returns work to
  Local/Coordinator and authorizes no Compute action. A4 is frozen under R1-A4-STAGED-FREEZE; no test or
  evaluation label was read.
- **Host delta: Ada GPU 1 changed but is still foreign; the one empty Ada card is GPU 4.** TASL-2 and TASL-7
  are idle. deepthought's four TITAN X are idle; deepthought2 GPU 0 is idle and GPU 1 is foreign-busy. The
  pool has one foreign running job (760341, `friemer`), no Paper B job; NEMO2 H200s are advertised but
  `Retiring`/`Drained`, so they are not treated as durable capacity.
- **Nothing was submitted, resubmitted or edited; no lease held.** All five hosts are reachable. Journal
  `6f137217…`, phase `work`, **372 records**, status counts `submitted` 356 / `present` 10 / `absent` 6,
  **0 pending intent**; no live Paper B tmux session or process. No duplicate A4, kit c1 or G.1b work was
  started.

## Queue and D.3c prerequisite audit (read-only; no run, no lease)

Newest Compute card is still `compute/20261211-01`; there is no `tasks/compute/20261212-*` and no current
Compute priority file (`tasks/compute/20261208-01-d3b-priority.md` is the old D.3b priority card). The cards
`local/20261212-01-release-path-supersession` and `writer/20261212-01-a4-calibration-disclosure` are other
roles' cards.

The authoritative gap list remains the coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`. Re-checked at `04:58Z`:

| # | Prerequisite | State at `04:58Z` | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two tests skip | **PASS at `0af0a49c` / gap S3** | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false`, `signed_by: <author signature>`; Writer revision on `origin/writer-20261212-03-d3c-smoke-review-fixes` @ `d9adc780`; re-review deferred | coordinator → writer |
| 6 | Live S2 smoke driver (campaign loop, proposer client, A2/A3/A5 controllers, sidecar lifecycle, TASL leases, note-hash/`approved: true` refusal) | **ABSENT**; `main` has the C5 `r1/c3/d3c_runner.py` but no driver (review S2 names the unbuilt live unit) | local (`local/20261210-05`) |
| 7 | Final fixture receipt on harness `100dd560` | **ABSENT**; no receipt file on `main`; `100dd560` is a harness-repo commit, not an object in this repo | local |
| 8 | Pre-declaration fixes P1–P5 (re-bind candidate/tree, matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED on `main`** (`D3C_PREDECLARATION_DRAFT_20261212.md`: `approved: false`, `frozen: false`, candidate `53f38821…` / tree `2d79dc06…`); Local R2 re-bind `origin/local-20261212-d3c-b3-rebind` @ `8a1bf8ce` (04:44 CET) not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (no `d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

Concurrent context, not a Compute action: the Local P0 release-path fix is
`origin/local-20261212-01-release-path-supersession` @ `ad9606433` ("docs(r1): rebind supersession draft to fixed
implementation", 05:32 CET), on top of implementation `7afb2cfc` ("fix(r1): unblock real-shape test release
prerequisites", 05:31 CET). The last tier-E review `origin/review-20261212-release-path-claude` @ `0e4d48cc`
is **CHANGES REQUIRED @ `d20e7f50`** (B1 review-only binding, B2 C1 chain receipt, B3 exact A4 amendment row,
B4 PRE-SELECT node set, B5 real-shape dry run). The coordinator queue tip `eaa48ad` predates that fix, so a
re-review is pending; nothing there authorizes a partition read or Compute work.

## A4 / run state

- A4 is **frozen** under R1-A4-STAGED-FREEZE. Record `2a47a64e…`, PRE-SELECT `15c33271…`, host check
  `5f7a6c75…` and worker review `4eb3f2e7…` are unchanged from reports 237–243.
- `a4-predict-20261211a` is terminal: `/data1/zli538/a4-predict-20261211a/DONE` reads `DONE rc=0`; no tmux
  session or process.
- `a4-record-20261212a` is terminal: `/data1/zli538/a4_record_20261212a/render.log` ends `DONE rc=0` at
  `utc_end=2026-12-12T00:42:43Z`, `record_sha256=2a47a64e…`, `host_check_sha256=5f7a6c75…`; no tmux session or
  process.
- **Do not resubmit** either run. No test/evaluation partition was opened.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T04:56–04:58Z`; full captures in the files listed under Captures.

| Host | Observation |
|---|---|
| deepthought | Load 1.68 / 1.62 / 1.28; 40 CPUs; 472 GiB RAM available; all four GTX TITAN X at 0 MiB, 0–1 %; `/work` 672 G free, `/ceph` 332 T free; no tmux server. One stale own-user pytest fake llama server (pid 3951598, 19 days old) remains from an old test tree; it is not a Paper B run and was not touched. |
| deepthought2 | Load 24.32 / 19.36 / 18.60; 128 CPUs; 881 GiB RAM available; GPU 0 idle (3 MiB), GPU 1 `16,395 / 46,068 MiB` at 99 % with three foreign compute apps (16,376 MiB aggregate); only old `mem_sample_G1_job*` tmux sessions; no Paper B process. |
| TASL-2 | Idle; RTX 4090 `353 / 24,564 MiB`, 0 %; 57 GiB RAM available; 320 G free on `/`; no tmux server, no Paper B process. |
| TASL-7 | Idle; RTX 4090 `48 / 24,564 MiB`, 0 %; 59 GiB RAM available; 409 G free; no tmux server, no Paper B process. |
| Ada | 8 × RTX 6000 Ada: GPU 0 `26,292 MiB / 75 %`, GPU 1 `1,114 MiB / 8 %`, GPU 2 `26,404 / 76 %`, GPU 3 `26,292 / 75 %`, **GPU 4 `105 MiB / 0 %` (free)**, GPU 5 `27,030 / 88 %`, GPU 6 `26,938 / 95 %`, GPU 7 `27,050 / 90 %`; 280 GiB RAM available; `/data1` 2.1 T free; tmux only `hfup`/`perm`/`perm2`; no Paper B process. GPU 1 changed from 3.3 GiB / 0 % (report 243) to 1.1 GiB / 8 %, still foreign. |

**Pool (ETP collector, from deepthought).** `condor_q -allusers` holds **one foreign running job** (760341,
owner `friemer`); no Paper B job is queued or running. GPU advertisements:

| Machine | State / activity | GPUs |
|---|---|---|
| g4402.nemo.privat (NEMO2, H200) | 2 unclaimed Idle (partitionable, 4 total) + 2 claimed Retiring | 2 free / 4 |
| g4401.nemo.privat (NEMO2, H200) | 1 drained Retiring + 1 claimed Retiring | 0 free / 1 |
| deepthought2.etp.kit.edu (L40S) | 1 unclaimed Idle | 1 free / 1 |
| deepthought.etp.kit.edu (TITAN X) | 2 unclaimed Idle | 2 free / 2 advertised |

The NEMO2 H200 return persists but the machines are `Retiring`/`Drained`, so it is **not** treated as durable
capacity. No Paper B run is waiting on these GPUs: T1 and P.4 are complete, and the D.3c smoke binds the TASL
pair. `condor_history 760065` reports JobStatus 3 (removed), consistent with the 28 Nov cleanup; no request was
changed. `canon/COMPUTE.md` §1's 26 Nov "no H200" line remains stale for this observation; the coordinator may
refresh it.

## Journal and job IDs

- Round `6f1372178a32428a88b696cab0fcb8ba`, phase `work`, **372 records**, status counts `submitted` 356 /
  `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or remote ID this round.
- `a4-predict-20261211a` / `a4-predict-20261211b` | tmux / `ada_server` | terminal `DONE rc=0`; no live session
  or process; **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | terminal `DONE rc=0`; no live session or process;
  **do not resubmit**.
- **No Paper B HTCondor job.** `condor_q -allusers` has only the foreign 760341; no submission, resubmission or
  request edit was made this round.

## Rows (g) acknowledgement (compute/20261126-03)

Read R1-CARD-SHARE, R1-NO-TIMEOUT and R1-STEP-ORDER with the SOUL on `main`. This round took no card and no
lease, so the reviewed empty-card lease check for G.1b/G.5 was neither used nor bypassed. The host snapshot
names foreign compute by count and memory only (Ada GPU 1: one foreign app, 1,075 MiB; deepthought2 GPU 1:
three foreign apps, 16,376 MiB aggregate). A live label campaign will keep the 60 s
`nvidia-smi --query-compute-apps=pid,used_memory` log beside it. No attempt was lost; a lost attempt is
sealed and repeated, and no latest-start time or cutoff was applied. No GPU-hour figure was reached.

## Tests and review

- **No code or evidence run this round**; the deliverable is a report plus read-only captures. `git diff
  --check` on the report branch passes; `SHA256SUMS-244` verifies with `sha256sum -c`.
- No new review is required for a status report. The D.3c documents keep their recorded verdicts:
  coordinator review `bdcf0de7` = **CHANGES REQUIRED** on the smoke draft / pre-declaration accepted as
  a draft with fixes P1–P5; Writer S1–S8 revision pending re-review; bundle review `529d7ff8` = ACCEPTED
  WITH CONDITIONS (B1/B2 closed on `main`); A4 coordinator review = ACCEPTED WITH MINORS; A4 worker review
  = ACCEPTED. The release-path review `0e4d48cc` = **CHANGES REQUIRED** and is Local/Coordinator work.
- No `r1/tests` run: no code changed. Host checks used `date`, `hostname`, `uptime`, `nproc`, `free`,
  `nvidia-smi`, `df`, `tmux`, `ps`, `pgrep`, `condor_q`, `condor_status` and `condor_history` only.

## What happens next

1. **Coordinator:** re-fetch Local's `ad960643` and run the release-path re-review (B1–B5) at the fixed tip;
   re-review the D.3c draft + S2 driver + `100dd560` fixture pins once they exist; decide whether to refresh
   the `canon/COMPUTE.md` H200 line.
2. **Local:** produce the S2 live driver, the `100dd560` final fixture receipt and P1–P5; land the
   release-path fixes and the review-only binding for the coordinator.
3. **Author:** sign the D.3c smoke note only after the re-review; sign the G.5 code-pin supersession only
   after the fixed implementation and a passing real-shape dry run.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, first stage/re-hash
   the A5 artifacts on TASL-2, fetch the harness pins by SHA, then run the host/artifact checks, the
   label-free preflight and the eight Fashion-MNIST campaigns. Until then keep the pool watch; do not stage
   protected artifacts before the note is signed; do not start a second A4 run.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`;
  G.1b `cbc86fc5`, 460/460 determinism PASS).
- Did not treat the NEMO2 H200 advertisements as usable capacity: no card names the pool, T1/P.4 are closed,
  and the machines show `Retiring`/`Drained`.
- Did not touch any foreign process or the all-user pool (one foreign job, 760341, left alone) and did not
  record any non-Paper-B job as a Paper B job.
- Did not run Local's release-path dry run or the absent D.3c live driver: both are other roles' cards.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in the
  recorder.
- Did not stop or touch the stale own-user pytest fake llama server on deepthought (pid 3951598); it is not a
  Paper B run and removing it is an owner decision.

## Needs

- **Coordinator:** re-review Local's release-path fix `ad960643`; re-review D.3c once Local's driver and
  `100dd560` fixture receipt exist; decide whether to refresh the `canon/COMPUTE.md` H200 line.
- **Author:** sign the D.3c smoke note after the re-review; later sign the G.5 code-pin supersession.
- **Nobody else now.** No Compute GPU is held.

## Captures

`a4.txt`, `ada.txt`, `d3c.txt`, `deepthought.txt`, `deepthought2.txt`, `host_capture.sh`, `journal-tail.txt`,
`pool.txt`, `queue.txt`, `release-path.txt`, `tasl2.txt`, `tasl7.txt` under
`reports/20261212-244-idle-d3c-blocked-pool-watch/`. Hashes are in `reports/SHA256SUMS-244` and verified
with `sha256sum -c`.
