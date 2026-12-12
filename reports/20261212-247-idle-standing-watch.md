# Compute 20261212-247 — no runnable card; D.3c still blocked at authorization and the unbuilt S2 driver; release path R2 ready, supersession signature pending; TASL-7 still foreign-busy

**for: coordinator**

**Task ID.** None runnable. Newest Compute card is still `compute/20261211-01` (closed); there is **no
`tasks/compute/20261212-*`**. `compute/20261210-02` (D.3c engineering smoke) remains **blocked at
authorization** (unsigned smoke note, unsigned pre-declaration, unbuilt S2 live driver); `compute/20261210-01`
(HPO-REF) is closed. The only executable standing instruction is `cluster/20261126-03` (pool watch). The
inherited takeover `compute/20261126-00` was read: kit c1 is closed on `main` (merged `166db0eb`, review
`04471d6d`) and expansion G.1b is closed (`cbc86fc5`, 460/460 determinism PASS), so **`compute/20261126-04` was
not applied** and neither kit c1 nor G.1b was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4 supplementary
record confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure", 02:51:13 +0100). Coordinator
queue `origin/coord/coordinator` `30cd6e6fbf3376141375c17d2a24b582c5d028b3` ("coord: Writer test-release rows
draft card", 07:25:10 +0100). Report parent `origin/coord/compute`
`3b2fb45cc4f6e158ac5c4784bf2fe295084e078e` (report 246, 07:08:46 +0100). Fetched at the start of the round and
re-fetched at `06:43Z` before this commit; `main`, the coordinator queue and `coord/compute` were unchanged
between the two fetches.

**Deliverable branch.** `compute-20261212-round247`, based on `origin/coord/compute`
`3b2fb45cc`. Its tip adds this report and `reports/20261212-247-idle-standing-watch/`; `coord/compute` is
advanced by fast-forward, no history rewritten.

**Next action.** Re-fetch the coordinator queue next round. If a D.3c launch card appears, first stage and
re-hash the A5 checkpoint/base on the smoke host, fetch the harness pins by SHA, then run the host/artifact
checks, the label-free preflight and the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker).
Until then: pool watch only; do not stage protected artifacts before the smoke note is signed; do not start a
second A4 run; do not run Local's release-path dry run or an unbuilt D.3c live driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; HPO-REF and the theory
  diagnostics are closed; A4 is frozen. `compute/20261210-02` (D.3c) still has no signed smoke note, no launch
  card and no merged S2 live driver; Gemma attempt 3 stays queued behind it.
- **D.3c did not move to a signature.** On `main`, `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` still reads
  `approved: false` / `signed_by: <author signature>`, and `D3C_PREDECLARATION_DRAFT_20261212.md` still reads
  `approved: false` / `frozen: false` / `signed_by: <pending: author>`. No `d3c_smoke_<date>.md` exists on any
  origin ref. Local's pre-declaration R2 (`review-20261212-d3c-predecl-r2` `8a1bf8ce`) and final-fixture receipt
  (`review-20261212-d3c-s3-final-fixture` `fb5cb79e`) remain branch-only; no S2 live-driver branch appears.
- **The release path is ready and still waits on the author.** `release.py` on `main` is still
  `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` and must stay so until the G.5 code-pin
  supersession is signed. The draft on `main` still has `implementation_commit: <reviewed published
  implementation commit>`, `code_review_commit: <independently accepted review commit>` and
  `signed_by: <author signature>`; no signed supersession exists on any origin ref.
- **Host delta since 246 is small.** TASL-7 is still foreign-busy: four `jiachenl` `train_dexrl.py` processes,
  20,436 MiB aggregate of 24,564 MiB (four × 5,109 MiB), 99 %, now 1 h 18 m old. TASL-2 is idle. Ada was
  transiently unreachable for two banner-exchange timeouts at `06:41Z`, then captured normally at `06:42:48Z`;
  GPUs 1 and 5 are empty and GPU 4 is near-empty (105 MiB), the other five carry foreign `vla-reasoning` apps.
  deepthought's four TITAN X are idle; deepthought2 GPU 0 is idle and GPU 1 is foreign-busy. The pool has one
  foreign running job (760341, `friemer`), no Paper B job.
- **Nothing was submitted, resubmitted or edited; no lease held.** All five hosts were reached this round (Ada
  after two transient SSH banner-exchange timeouts). Journal `22b8abf4…`, phase `work`, **372 records**, status counts
  `submitted` 356 / `present` 10 / `absent` 6, **0 pending intent**; no live Paper B tmux session or process.
  No duplicate A4, kit c1, G.1b or HPO work was started.

## Queue and prerequisite audit (read-only; no run, no lease)

`origin/coord/coordinator:tasks/compute` ends at `20261211-01-theory-diagnostics-run.md`; a count of
`20261212*` cards in that directory is **0**. The cards `local/20261212-01-release-path-supersession` and
`writer/20261212-02-test-release-rows-draft` are other roles' cards; neither carries a Compute sub-unit.

The authoritative gap list remains coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`. Re-checked at `06:43Z` from `origin/main` and `origin/coord/coordinator`:

| # | Prerequisite | State at `06:43Z` | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two tests skip | **PASS at `0af0a49c` / gap S3** | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false`; Writer revision `d9adc780`; re-review deferred | coordinator → writer |
| 6 | Live S2 smoke driver (campaign loop, proposer client, A2/A3/A5 controllers, sidecar lifecycle, TASL leases, note-hash / `approved: true` refusal) | **ABSENT**; `main` has the C5 `r1/c3/d3c_runner.py` but no driver (review S2 names the unbuilt live unit) | local (`local/20261210-05`) |
| 7 | Final fixture receipt on harness `100dd560` | **BRANCH ONLY** `review-20261212-d3c-s3-final-fixture` `fb5cb79e`; not merged | local |
| 8 | Pre-declaration fixes P1–P5 (re-bind candidate/tree, matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED on `main`**; Local R2 re-bind `8a1bf8ce` not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (no signed `d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

The smoke spec (`D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`) binds **TASL-7 RTX 4090 as proposer and
TASL-2 RTX 4090 as worker**, with the A5 sidecar on TASL-2. TASL-7's card is foreign-busy (four `jiachenl`
training processes, 1 h 18 m old), and the reviewed TASL lease check refuses to start beside another user's
compute process (R1-CARD-SHARE (5)); a launch while `jiachenl` holds it would wait. This is a capacity
observation for the launch card, not a Compute action now.

## A4 / release path

- A4 is **frozen** under R1-A4-STAGED-FREEZE. On `main`, `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md`
  re-hashes to `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63`,
  `A4_PRESELECT_20261212.json` to `15c33271693c95c3607eacaac203b450d51db5842155f4224864241a550a12f2`, and
  `docs/r1/reports/a4_record_20261212/HOST_CHECK.json` to
  `5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028`; all three match PLAN §10 12 Dec (a).
- `a4-predict-20261211a` is terminal: `/data1/zli538/a4-predict-20261211a/DONE` reads `DONE rc=0`; no process.
  `a4_record_20261212a` is terminal: `/data1/zli538/a4_record_20261212a/DONE` reads `DONE rc=0`; no process.
  **Do not resubmit** either run. No test/evaluation partition was opened.
- Release-path lineage: implementation `7afb2cfc` (Local, 05:31 CET), draft rebind `ad960643`, independent R2
  worker review `6c248b6c`; coordinator tier-E R2 accepted at 07:00 (review-only binding `bd7c6a32`), draft
  `coord-20261212-g5-supersession-draft` `2ff38b16` with sha256 `6a0a4fb6…` (STATE 07:00). The signed copy does
  not exist yet; the merge must be **one push** (implementation + review-only binding + signed copy + PLAN row).

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T06:41:22–06:43:17Z`; full captures in `hosts.txt`, `pool.txt`, `a4_terminal.txt`.

| Host | Observation |
|---|---|
| deepthought | Load 0.70 / 0.81 / 0.97; 40 CPUs; 472 GiB RAM available; all four GTX TITAN X at 0 MiB, 0–2 %; `/work` 670 G free, `/ceph` 333 T free; no tmux server; no Paper B process. |
| deepthought2 | Load 8.10 / 7.54 / 7.58; 128 CPUs; 887 GiB RAM available; GPU 0 idle (3 MiB), GPU 1 `16,395 / 46,068 MiB` at 100 % with three foreign `sdaigler` apps (5,700 + 5,664 + 5,012 = 16,376 MiB); only old `mem_sample_G1_jobA/B` tmux sessions; no Paper B process. |
| TASL-2 | Idle; RTX 4090 `353 / 24,564 MiB`, 3 %; load 0.20; 57 GiB RAM available; 318 G free on `/`; no tmux server, no Paper B process. |
| TASL-7 | **Foreign-busy**: RTX 4090 `20,654 / 24,564 MiB`, 99 %; four foreign `jiachenl` `train_dexrl.py` processes (5,109 MiB each, 20,436 MiB aggregate; elapsed 1:17:59–1:18:44 at capture); load 6.28; 42 GiB RAM available; 408 G free; no tmux server, no Paper B process. |
| Ada | Reachable at `06:42:48Z` after two banner-exchange timeouts at `06:41Z`. 8 × RTX 6000 Ada: GPU 0 `26,292 MiB / 59 %`, **GPU 1 `5 MiB / 0 %`**, GPU 2 `26,404 / 87 %`, GPU 3 `26,292 / 90 %`, **GPU 4 `105 MiB / 0 %`** (one foreign `jzhan744` app, 28 MiB), **GPU 5 `5 MiB / 0 %`**, GPU 6 `26,938 / 74 %`, GPU 7 `27,050 / 84 %`; five foreign `vla-reasoning` apps on 0/2/3/6/7; load 32.90; 308 GiB RAM available; `/data1` 2.1 T free, `/` 36 G free (98 %); tmux only `hfup`/`perm`/`perm2`; no Paper B process. |

**Pool (ETP collector, from deepthought).** `condor_q -allusers` holds **one foreign running job** (760341,
owner `friemer`, submitted 10 Dec); `condor_q -constraint 'Owner=="dwong"'` is empty. GPU advertisements:
deepthought 2 unclaimed Idle TITAN X; deepthought2 1 unclaimed Idle L40S; NEMO2 `g4402.nemo.privat` 2 unclaimed
Idle + 2 claimed Retiring H200; `g4401.nemo.privat` 1 drained Retiring + 1 claimed Retiring. Slot states: 128
Claimed Busy, 2 Claimed Retiring, 1 Drained Retiring, 1 Owner Idle, 17 Unclaimed Idle. **No Paper B job is
queued or running**; no submission, resubmission or request edit was made.

## Journal and job IDs

- Round `22b8abf4c64b47b4a0fed3c13924d393`, phase `work`, **372 records**, status counts `submitted` 356 /
  `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or remote ID this round. Last
  recorded ID: `a4-record-20261212a` (tmux / `ada_server`, terminal `DONE rc=0`).
- `a4-predict-20261211a` and the `a4-predict-20261211b` launch record | tmux / `ada_server` | terminal; the
  only run dir is `a4-predict-20261211a`, whose `DONE` reads `rc=0`; no live session or process; **do not
  resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | terminal `DONE rc=0`; no live session or process; **do not
  resubmit**.
- **No Paper B HTCondor job.** `condor_q -allusers` has only the foreign 760341.
- No live Paper B tmux session on deepthought, deepthought2, TASL-2, TASL-7 or Ada; TASL-7's card is held by
  another user's four processes, left untouched.

## Tests and review

- **No code or evidence run this round**; the deliverable is a report plus read-only captures. `git diff
  --check` on the report branch passes; `reports/SHA256SUMS-247` verifies with `shasum -a 256 -c`.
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
   TASL-7's card then: it is foreign-busy now (four `jiachenl` processes at 1 h 18 m), and the lease check will
   wait until it is empty, so the launch may need to wait or use a new attempt when the card frees.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`; G.1b
  `cbc86fc5`, 460/460 determinism PASS).
- Did not treat the NEMO2 H200 advertisements as usable capacity: no card names the pool, T1/P.4 are closed,
  and the machines show `Retiring`/`Drained`.
- Did not touch any foreign process or the all-user pool (760341, TASL-7's four `jiachenl` apps, deepthought2's
  three `sdaigler` apps and Ada's `vla-reasoning`/`jzhan744` apps left alone); did not record any non-Paper-B
  job as a Paper B job.
- Did not run Local's release-path dry run or an unbuilt D.3c live driver: both are other roles' cards.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in the
  recorder.
- Did not use the assigned `compute` checkout for the deliverable: it is a stale round-155 worktree
  (`b787b04b9`, 0 ahead / 114 behind `coord/compute`, 320 changed index entries + 521 untracked); used a clean
  worktree from `origin/coord/compute` instead.

## Needs

- **Coordinator:** present the G.5 supersession signature after the suite; re-review D.3c once Local's driver
  and `100dd560` fixture receipt are merged; decide whether to refresh the `canon/COMPUTE.md` H200 line.
- **Author:** sign the G.5 code-pin supersession; later sign the D.3c smoke note after the re-review.
- **Nobody else now.** No Compute GPU is held.

## Captures

`a4.txt`, `a4_terminal.txt`, `ada.txt`, `d3c.txt`, `deepthought.txt`, `deepthought2.txt`, `host_capture_v2.sh`,
`hosts.txt`, `journal.txt`, `pool.txt`, `queue.txt`, `release-path.txt`, `tasl2.txt`, `tasl7.txt`.
Hashes are in `reports/SHA256SUMS-247` and verified with `shasum -a 256 -c`.

## Branch and tip

`compute-20261212-round247`, tip recorded in the compute report commit on `coord/compute` (fast-forward from
`3b2fb45cc`; no history rewritten).
