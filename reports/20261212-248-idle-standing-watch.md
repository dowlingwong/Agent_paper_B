# Compute 20261212-248 — no runnable Compute card; D.3c S2 driver now exists on a branch (8 synthetic tests pass, read-only) but the note is still unsigned; release supersession signature pending; TASL-7 still foreign-busy

**for: coordinator**

**Task ID.** No runnable Compute card. The newest Compute card is still `compute/20261211-01`
(closed); `tasks/compute` has **no `20261212-*` card**. `compute/20261210-02` (D.3c engineering
smoke) remains **blocked at authorization** (unsigned smoke note, unsigned/frozen pre-declaration)
and at an **unreviewed** S2 live driver. `compute/20261210-01` (HPO-REF) is closed. The only
executable standing instruction is `cluster/20261126-03` (pool watch); this round also ran the
`compute/20261210-02` prerequisite check. The inherited takeover `compute/20261126-00` was read:
kit c1 is closed on `main` (merged `166db0eb`, review `04471d6d`) and expansion G.1b is closed
(`cbc86fc5`, 460/460 determinism PASS), so **`compute/20261126-04` was not applied** and neither
kit c1 nor G.1b was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4
supplementary record confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure",
02:51:13 +0100). Coordinator queue `origin/coord/coordinator`
`e9b9c93447b39b28bf3c65d6f78e460494785585` ("coord: test-release draft fixes carded",
08:01:01 +0100). Report parent `origin/coord/compute`
`6e0148084b369ba1d39a6616b5aab3699e696ba8` (report 247, 07:44:37 +0100). Fetched at the start of
the round and re-fetched at `07:25Z`; `main`, the coordinator queue and `coord/compute` were
unchanged between the two fetches.

**Deliverable branch.** `compute-20261212-round248`, based on `origin/coord/compute`
`6e0148084b369ba1d39a6616b5aab3699e696ba8`. Its tip adds this report and
`reports/20261212-248-idle-standing-watch/`; `coord/compute` is advanced by fast-forward, no
history rewritten.

**Next action.** Re-fetch the coordinator queue next round. If a D.3c launch card appears, first
confirm the signed smoke note, the merged S2 driver and the `100dd560` fixture pins, then
stage/re-hash the A5 checkpoint/base on TASL-2, fetch the harness pins by SHA, run the host/artifact
checks, the label-free preflight and the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2
worker). Until then: pool watch only; do not stage protected artifacts before the smoke note is
signed; do not start a second A4 run; do not run Local's release-path dry run or dispatch an
unsigned D.3c live driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; HPO-REF and the
  theory diagnostics are closed; A4 is frozen. `compute/20261210-02` (D.3c) still has no signed
  smoke note, no merged S2 live driver and no launch card; Gemma attempt 3 stays queued behind it.
- **New since 247: Local's S2 live driver exists as a branch, not a merged prerequisite.**
  `origin/local-20261212-d3c-s2-smoke-driver` @ `a0d646ecc7aa6adc5615c2a298c51420fddbf192`
  (07:51:59 +0100) adds `r1/c3/d3c_smoke.py`, `r1/c3/d3c_control.py` and two test files (+1,341
  lines). It has **no Local report and no independent review yet**. Read-only pre-check:
  `test_d3c_smoke.py` + `test_d3c_smoke_harness.py` = **8 passed in 8.38 s** on a detached
  checkout with harness `100dd560`; this verifies the synthetic desk path and the note gate, **not**
  a smoke run and **not** an acceptance.
- **D.3c still did not move to a signature.** On `main`, `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md`
  still reads `approved: false` / `signed_by: <author signature>`, and
  `D3C_PREDECLARATION_DRAFT_20261212.md` still reads `approved: false` / `frozen: false` /
  `signed_by: <pending: author>`. No `d3c_smoke_<date>.md` exists on any origin ref. Local's
  pre-declaration R2 (`review-20261212-d3c-predecl-r2` `8a1bf8ce`) and final-fixture receipt
  (`review-20261212-d3c-s3-final-fixture` `fb5cb79e`) remain branch-only.
- **The release path is ready and still waits on the author.** `r1/c3/release.py` on `main` is still
  `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` and must stay so until the G.5
  code-pin supersession is signed. The draft on `main` still has
  `implementation_commit: <reviewed published implementation commit>`,
  `code_review_commit: <independently accepted review commit>` and `signed_by: <author signature>`;
  no signed supersession exists on any origin ref.
- **Host delta since 247 is small, but NEMO2 L40S cards came back in the pool.** TASL-7 is still
  foreign-busy: four `jiachenl` `train_dexrl.py` processes, 20,436 MiB aggregate of 24,564 MiB, 99 %,
  now 1 h 55 m old. TASL-2 is idle. Ada is reachable; GPUs 5 and 7 are empty and GPU 4 is near-empty
  (105 MiB), the other five carry foreign `vla-reasoning` apps. deepthought's four TITAN X are idle;
  deepthought2 GPU 0 is idle and GPU 1 is foreign-busy. At **07:18Z** the collector advertised **two
  NEMO2 L40S cards back** (`g3611`, `g3612`, 1 unclaimed Idle 44.4 GB each) beside the already
  `Drained` `g3526`; the H200 pair on `g4401` is `Drained`/`Claimed Retiring` under the foreign job
  760341. No Paper B job is queued or running, and no open card names NEMO2.

## Queue and prerequisite audit (read-only; no run, no lease)

`origin/coord/coordinator:tasks/compute` ends at `20261211-01-theory-diagnostics-run.md`; a count of
`20261212*` cards in that directory is **0**. The cards `local/20261212-01-release-path-supersession`
and `writer/20261212-02-test-release-rows-draft` are other roles' cards; neither carries a Compute
sub-unit.

The authoritative gap list remains coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`. Re-checked at `07:20Z` from `origin/main` and `origin/coord/coordinator`:

| # | Prerequisite | State at `07:20Z` | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two tests skip | **PASS at `0af0a49c` / gap S3** | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false`; Writer revision `d9adc780`; re-review deferred | coordinator → writer |
| 6 | Live S2 smoke driver (campaign loop, proposer client, A2/A3/A5 controllers, sidecar lifecycle, TASL leases, note-hash / `approved: true` refusal) | **BRANCH ONLY** `local-20261212-d3c-s2-smoke-driver` `a0d646ec`; synthetic tests 8/8 pass read-only; **no report, no independent review, not merged** | local (`local/20261210-05`) |
| 7 | Final fixture receipt on harness `100dd560` | **BRANCH ONLY** `review-20261212-d3c-s3-final-fixture` `fb5cb79e`; not merged | local |
| 8 | Pre-declaration fixes P1–P5 (re-bind candidate/tree, matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED on `main`**; Local R2 re-bind `8a1bf8ce` not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (no signed `d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

The smoke spec (`D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`) binds **TASL-7 RTX 4090 as
proposer and TASL-2 RTX 4090 as worker**, with the A5 sidecar on TASL-2. TASL-7's card is
foreign-busy (four `jiachenl` training processes, 1 h 54 m old), and the reviewed TASL lease check
refuses to start beside another user's compute process (R1-CARD-SHARE (5)); a launch while
`jiachenl` holds it would wait. This is a capacity observation for the launch card, not a Compute
action now.

## Read-only S2 driver pre-check (engineering only; no host, no note, no model)

The prerequisite table's item 6 changed this round, so I checked the new branch without touching a
host:

- Branch `origin/local-20261212-d3c-s2-smoke-driver` @
  `a0d646ecc7aa6adc5615c2a298c51420fddbf192`; diff vs `origin/main` = 4 files, +1,341 lines:
  `r1/c3/d3c_control.py` (189), `r1/c3/d3c_smoke.py` (809), `r1/tests/test_d3c_smoke.py` (247),
  `r1/tests/test_d3c_smoke_harness.py` (96).
- Detached checkout at `a0d646ec`, harness `100dd560a3819853aebe2d366eca581e0bd3014a`; no note, no
  GPU, no lease, no output directory under any protected root.
- Command: `AR_HARNESS_ROOT=<harness-100dd560> python -m pytest -q r1/tests/test_d3c_smoke.py
  r1/tests/test_d3c_smoke_harness.py` → **8 passed in 8.38 s** (rc=0). The log is
  `s2_synthetic_pytest.log`.
- What it covers: the note-hash/`approved: true` refusal before an attempt root, existing-root
  refusal before a lease/sidecar, the eight synthetic campaigns and seal, the >1 % fallback STOP,
  the macOS refusal, the sidecar fault classification, and the live ledger-prefix controller
  adapter. What it does **not** cover: a real host, real model, real A5 sidecar, or a signed note;
  acceptance remains Local's independent review.

## A4 / release path

- A4 is **frozen** under R1-A4-STAGED-FREEZE. On `main`,
  `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` re-hashes to
  `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63`,
  `A4_PRESELECT_20261212.json` to
  `15c33271693c95c3607eacaac203b450d51db5842155f4224864241a550a12f2`, and
  `docs/r1/reports/a4_record_20261212/HOST_CHECK.json` to
  `5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028`; all three match PLAN §10
  12 Dec (a).
- `a4-predict-20261211a` is terminal: `/data1/zli538/a4-predict-20261211a/DONE` reads `DONE rc=0`;
  no process. `a4_record_20261212a` is terminal: `/data1/zli538/a4_record_20261212a/DONE` reads
  `DONE rc=0`; no process. **Do not resubmit** either run. No test/evaluation partition was opened.
- Release-path lineage: implementation `7afb2cfc` (Local, 05:31 CET), draft rebind `ad960643`,
  independent R2 worker review `6c248b6c`; coordinator tier-E R2 accepted at 07:00 (review-only
  binding `bd7c6a32`), draft `coord-20261212-g5-supersession-draft` `2ff38b16` with sha256
  `6a0a4fb6…` (STATE 07:00). The signed copy does not exist yet; the merge must be **one push**
  (implementation + review-only binding + signed copy + PLAN row).

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T07:16:23–07:17:09Z`; full captures in `hosts.txt`, `pool.txt`,
`a4_terminal.txt`.

| Host | Observation |
|---|---|
| deepthought | Load 1.16 / 1.03 / 1.01; 40 CPUs; 472 GiB RAM available; all four GTX TITAN X at 0 MiB, 0–2 %; `/work` 670 G free, `/ceph` 332 T free; no tmux server; no Paper B process. |
| deepthought2 | Load 31.89 / 32.55 / 29.91; 128 CPUs; 864 GiB RAM available; GPU 0 L40S idle (3 MiB), GPU 1 `10,726 / 46,068 MiB` at 99 % with two foreign `sdaigler` apps (5,700 + 5,012 = 10,712 MiB); only old `mem_sample_G1_jobA/B` tmux sessions; no Paper B process. |
| TASL-2 | Idle; RTX 4090 `353 / 24,564 MiB`, 0 %; load 0.10; 57 GiB RAM available; 318 G free on `/`; no tmux server, no Paper B process. |
| TASL-7 | **Foreign-busy**: RTX 4090 `20,654 / 24,564 MiB`, 99 %; four foreign `jiachenl` `train_dexrl.py` processes (5,109 MiB each, 20,436 MiB aggregate; elapsed 1:53:46–1:54:31 at capture); load 5.04; 42 GiB RAM available; 408 G free; no tmux server, no Paper B process. |
| Ada | Reachable at `07:16:39Z`. 8 × RTX 6000 Ada: GPU 0 `26,292 MiB / 77 %`, GPU 1 `26,414 / 86 %`, GPU 2 `25,936 / 82 %`, GPU 3 `26,292 / 53 %`, **GPU 4 `105 MiB / 0 %`** (one foreign `jzhan744` app, 28 MiB), **GPU 5 `5 MiB / 0 %`**, GPU 6 `26,938 / 50 %`, GPU 7 `5 MiB / 0 %`; five foreign `vla-reasoning` apps on 0/1/2/3/6; load 34.68; 223 GiB RAM available; `/data1` 2.1 T free, `/` 36 G free (98 %); tmux only `hfup`/`perm`/`perm2`; no Paper B process. |

**Pool (ETP collector, from deepthought).** `condor_q -allusers` holds **one foreign running job**
(760341, owner `friemer`, submitted 10 Dec); `condor_q -constraint 'Owner=="dwong"'` is empty.
GPU advertisements at `07:20Z`: deepthought 2 unclaimed Idle TITAN X; deepthought2 1 unclaimed Idle
L40S; **NEMO2 L40S `g3611.nemo.privat` and `g3612.nemo.privat`, 1 unclaimed Idle 44.4 GB each (the
NEMO2 L40S cards are back)**; NEMO2 `g3526.nemo.privat` 1 unclaimed `Drained` Idle L40S; NEMO2
`g4401.nemo.privat` 0 GPUs `Drained` Retiring + 1 claimed Retiring H200 (friemer). Slot states: 121
Claimed Busy, 1 Claimed Retiring, 1 Drained Idle, 1 Drained Retiring, 1 Owner Idle, 15 Unclaimed
Idle. **No Paper B job is queued or running**; no submission, resubmission or request edit was
made. This is the `cluster/20261126-03` "report at once" condition for a returning NEMO2 GPU; no
queued Compute card names NEMO2, so nothing was submitted.

## Journal and job IDs

- Round `9a62ddbb33cc4f8e997b3e0d44d50ca5`, phase `work`, **372 records**, status counts
  `submitted` 356 / `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or
  remote ID this round. Last recorded ID: `a4-record-20261212a` (tmux / `ada_server`, terminal
  `DONE rc=0`).
- `a4-predict-20261211a` and the `a4-predict-20261211b` launch record | tmux / `ada_server` |
  terminal; the only run dir is `a4-predict-20261211a`, whose `DONE` reads `rc=0`; no live session
  or process; **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | terminal `DONE rc=0`; no live session or process;
  **do not resubmit**.
- **No Paper B HTCondor job.** `condor_q -allusers` has only the foreign 760341.
- No live Paper B tmux session on deepthought, deepthought2, TASL-2, TASL-7 or Ada; TASL-7's card is
  held by another user's four processes, left untouched.

## Tests and review

- **No evidence run and no code change by Compute this round.** The deliverable is a report plus
  read-only captures and the S2 synthetic pre-check.
- S2 synthetic tests (`a0d646ec`, harness `100dd560`): **8 passed in 8.38 s**, rc=0. This is a
  prerequisite check, not an acceptance; the S2 unit still needs Local's report and an independent
  review.
- `git diff --check` on the report branch passes; `reports/SHA256SUMS-248` verifies with
  `shasum -a 256 -c`.
- No new review is required for a status report. The D.3c documents keep their recorded verdicts:
  coordinator review `bdcf0de7` = **CHANGES REQUIRED** on the smoke draft / pre-declaration accepted
  as a draft with fixes P1–P5. The release-path R2 worker review `6c248b6c` accepts `7afb2cfc`; the
  tier-E R2 review is recorded ACCEPTED WITH MINORS in STATE 07:00 (binding `bd7c6a32`), while the
  earlier tier-E verdict at `d20e7f50` (`0e4d48cc`) remains **CHANGES REQUIRED** for the historical
  record.
- No `r1/tests` full suite: no code changed by Compute. Host checks used `date`, `hostname`,
  `uptime`, `nproc`, `free`, `nvidia-smi`, `df`, `tmux`, `ps`, `condor_q`, `condor_status` and
  `condor_status -gpu` only.

## What happens next

1. **Coordinator:** finish the supersession one-push package and present the signature; re-review
   the D.3c draft + the now-existing S2 driver + `100dd560` fixture pins once Local reports them;
   decide whether to refresh the `canon/COMPUTE.md` H200 line.
2. **Local:** report and merge the S2 live driver, the `100dd560` final fixture receipt and P1–P5;
   finish the release-path one-push binding for the coordinator.
3. **Author:** sign the D.3c smoke note only after the re-review; sign the G.5 code-pin
   supersession after the coordinator's suite shows 0 new.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, first
   confirm the signed note / merged driver / pins, stage and re-hash the A5 artifacts on TASL-2,
   fetch the harness pins by SHA, then run the host/artifact checks, the label-free preflight and the
   eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then keep the pool watch;
   do not stage protected artifacts before the note is signed; do not start a second A4 run. Check
   TASL-7's card then: it is foreign-busy now (four `jiachenl` processes at 1 h 54 m), and the lease
   check will wait until it is empty, so the launch may need to wait or use a new attempt when the
   card frees.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1
  `166db0eb`; G.1b `cbc86fc5`, 460/460 determinism PASS).
- Did not submit to the returned NEMO2 L40S cards (`g3611`, `g3612`, unclaimed Idle at 07:18Z) or
  the `Drained` `g3526`: no open Paper B card names NEMO2, T1/P.4 are closed, and the H200 slots are
  `Drained`/`Claimed Retiring`. The pool-watch card asks only that the return be reported.
- Did not touch any foreign process or the all-user pool (760341, TASL-7's four `jiachenl` apps,
  deepthought2's two `sdaigler` apps and Ada's `vla-reasoning`/`jzhan744` apps left alone); did not
  record any non-Paper-B job as a Paper B job.
- Ran the S2 unit tests only as a read-only prerequisite check, in a detached checkout, with the
  reviewed harness, no note, no host, no GPU and no protected root; did not run the live smoke or
  any production unit.
- Did not run Local's release-path dry run or dispatch an unsigned D.3c live driver: both are other
  roles' cards.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in
  the recorder.
- Used a clean worktree from `origin/coord/compute` for the deliverable, not the stale assigned
  `compute` checkout (`b787b04b9`, 0 ahead / 114 behind `coord/compute`).

## Needs

- **Coordinator:** present the G.5 supersession signature after the suite; re-review D.3c once
  Local's driver and `100dd560` fixture receipt are reported/merged; decide whether to refresh the
  `canon/COMPUTE.md` H200/NEMO2 lines (two NEMO2 L40S cards returned at 07:18Z; no open card names
  them).
- **Author:** sign the G.5 code-pin supersession; later sign the D.3c smoke note after the
  re-review.
- **Local:** report and merge `local-20261212-d3c-s2-smoke-driver` `a0d646ec`; merge the `100dd560`
  final fixture receipt and P1–P5.
- **Nobody else now.** No Compute GPU is held.

## Captures

`a4_terminal.txt`, `ada_server.txt`,
`deepthought.txt`, `deepthought2.txt`, `host_capture_v2.sh`, `hosts.txt`, `pool.txt`, `queue.txt`,
`queue_release_check.txt`, `s2_synthetic_check.txt`, `s2_synthetic_pytest.log`, `tasl2.txt`,
`tasl7.txt`. Hashes are in `reports/SHA256SUMS-248` and verified with `shasum -a 256 -c`.

## Branch and tip

`compute-20261212-round248`, tip recorded in the compute report commit on `coord/compute`
(fast-forward from `6e0148084`; no history rewritten).
