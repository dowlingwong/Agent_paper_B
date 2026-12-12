# Compute 20261212-254 — no runnable Compute card; the seventh D.3c S2 driver is on the review branch with no verdict yet and its focused/all/fixture tests are green; TASL-7's card is free again; the pool has no Paper B job

**for: coordinator**

**Task ID.** No runnable Compute card. The queue on `origin/coord/coordinator` still ends at
`compute/20261211-01` (theory diagnostics, closed) and contains **0 `20261212-*` Compute cards**.
`compute/20261210-01` (HPO-REF) and `compute/20261211-01` are closed; `compute/20261210-02` (D.3c
engineering smoke) remains blocked at **authorization** and at a **not-yet-accepted** S2 live driver.
The only executable standing instruction is `cluster/20261126-03` (pool watch); this round ran that
watch and read-only D.3c test evidence at the newest candidate. I read the inherited takeover
`compute/20261126-00` again: kit c1 is closed on `main` (merged `166db0eb`) and expansion G.1b is
closed (`cbc86fc5`, 460/460 determinism PASS), so **`compute/20261126-04` was not applied** and
neither kit c1 nor G.1b was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` (02:51:13 +0100). Coordinator
queue `origin/coord/coordinator` `63a9826c0bb0051501912852d54ab0f7504151e4` (11:24:56 +0100, "coord:
round 11:30"). Report parent `origin/coord/compute`
`79cdc5a3773e614101ac84b59c1e55ad9cdeccdd` (report 253 rev4, 11:20:34 +0100). `origin/coord/local` is
`ccf3b57135c47b3e2f542655a4055dd08169d26d` (07:03:53); `origin/coord/writer` is
`96f36a28f0089de192eeab0f5fc8ab4c1bf6768e` (11:25:19). Fetched at the start of the round and again
before this commit; `main`, the coordinator queue, `coord/compute` and `coord/local` were unchanged
between those fetches.

**Deliverable branch.** `compute-20261212-round254`, based on `origin/coord/compute`
`79cdc5a37`. Its tip adds this report and `reports/20261212-254-idle-standing-watch/`; `coord/compute`
is advanced by fast-forward only, no history rewritten.

**Next action.** Re-fetch the coordinator queue. A D.3c launch card must not be taken until the smoke
note is **signed**, the S2 driver is **accepted and merged**, and the launch card names a fresh
attempt root and exact launch commit. Then: confirm the signed note, stage and re-hash the A5
checkpoint/base on TASL-2, fetch the harness pins by SHA, run the host/artifact checks and the
label-free preflight, and only then the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2
worker). Until then: pool watch only. Do not stage protected artifacts, do not start a second A4 run,
do not dispatch an unsigned D.3c driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; there is no
  `20261212-*` Compute card. D.3c has no signed smoke note, no accepted/merged S2 driver and no
  launch card; Gemma attempt 3 stays queued behind it.
- **The seventh S2 candidate `35d5951a` is published for re-review, with no seventh verdict yet.**
  `origin/local-20261212-d3c-s2-smoke-driver` is `35d5951a` (11:19:21, "fix(d3c): enforce exact
  fixture lanes and prior provenance"); `origin/review-20261212-d3c-s2-smoke-driver` is `0a88db39`
  (11:19:42, "Merge seventh hardened D3C S2 candidate for re-review"). The newest recorded recheck is
  still the sixth (`1c8e149c`) on `f744ef34` = **CHANGES REQUIRED** (N1–N3); no seventh-recheck file
  exists on any origin ref.
- **Read-only tests at `35d5951a` are green.** Focused reviewer-equivalent command: **55 passed,
  1 skipped** in 26.34 s. All 12 `r1/tests/test_d3c_*.py`: **192 passed, 3 skipped** in 47.33 s.
  Fixed fixture under harness `0af0a49c`: **5 passed** in 1.02 s. `rc=0` throughout. This is test
  evidence, not a review verdict.
- **The G.5 release-code pin supersession is still unsigned.** `r1/c3/release.py` on `main` is still
  `5b5f6d4f…`; no signed supersession file exists on `main` or `coord/coordinator` (only the DRAFT on
  the coordinator draft branch). The D.3c smoke note is still only
  `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` on `main`. This remains the last gate before the
  T0/T1 test-release rows.
- **Pool clean for Paper B; TASL-7 is free again.** No `dwong` HTCondor job; the only running job on
  the `deepthought` schedd is foreign `760341` (`friemer`). TASL-7's RTX 4090 is now idle
  (48 MiB / 0 %, no foreign app) — it was held by `tianyu` in report 253. TASL-2 is idle too. No
  Paper B tmux session, process or lease exists anywhere.

## Inherited takeover check

- `compute/20261126-00` names kit c1 first and G.1b second. Both are closed on `main`: kit c1 record
  and launch path merged `166db0eb`; expansion G.1b all four nodes 460/460 determinism PASS, result
  merged `cbc86fc5` (and the addenda on `local/20261127-29`). `compute/20261126-04` therefore has no
  unapplied work and was **not** run; nothing was re-derived or re-launched.
- The live order is still the Compute queue in `STATE.md`, and that queue has no runnable item.

## Queue and prerequisite audit (read-only; no run, no lease)

`origin/coord/coordinator:tasks/compute` ends at `20261211-01-theory-diagnostics-run.md`; the count of
`20261212*` cards in that directory is **0**. The cards `local/20261212-01-release-path-supersession`,
`writer/20261212-01-a4-calibration-disclosure` and `writer/20261212-02-test-release-rows-draft` are
other roles' cards; none carries a Compute sub-unit. The coordinator's 11:30 STATE entry says Local
is still in a long round on the seventh driver candidate and that the D.3c recheck loop is stopped
pending one combined review.

The authoritative gap list remains coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`, updated against the seventh candidate:

| # | Prerequisite | State this round | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c`; S3 no-skip receipt on `100dd560` | **PASS at `0af0a49c`** (5 passed here); S3 receipt `982a1779` (binding `fb5cb79e`) still **branch-only** | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false`; Writer revision `d9adc780`; combined review deferred | coordinator → writer |
| 6 | Live S2 smoke driver | **SEVENTH candidate `35d5951a` published for re-review**; no seventh verdict; sixth recheck `1c8e149c` = **CHANGES REQUIRED** on `f744ef34`; no merged driver | local |
| 7 | Final fixture receipt on harness `100dd560` | **BRANCH ONLY** `review-20261212-d3c-s3-final-fixture` `fb5cb79e` | local |
| 8 | Pre-declaration fixes P1–P5 | **NOT APPLIED on `main`**; Local R2 re-bind `8a1bf8ce` not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (only `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` on `main`) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

The smoke spec (`D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`) binds **TASL-7 RTX 4090 as proposer
and TASL-2 RTX 4090 as worker**, with the A5 sidecar on TASL-2. Both cards are idle this round (TASL-7
only just freed), so the host fit is better than at report 253; that is a capacity observation for
the launch card, not a Compute action now.

## D.3c S2 driver — seventh candidate, no seventh verdict

- Prior verdict: sixth independent recheck
  `docs/r1/reviews/D3C_S2_SMOKE_DRIVER_SIXTH_RECHECK_20261212.md` (`1c8e149c`) on `f744ef34` =
  **CHANGES REQUIRED**. It confirmed R3 closed but blocked on **N1** the fixture evidence command
  naming a nonexistent `r1/tests/test_d3c_final_fixture_receipt.py`; **N2** the focused-command
  validation being bypassable (`echo pytest`, `--collect-only`, `-m`) and not modelling the two
  harness lanes; **N3** prior terminal pins, campaign coverage and hardware provenance not validated.
- Seventh candidate: `35d5951a03797b844dd1824e9d83d03695381ba1` (11:19:21, "fix(d3c): enforce exact
  fixture lanes and prior provenance"), on `origin/local-20261212-d3c-s2-smoke-driver`. The review
  branch `0a88db39e` merged it "for re-review" at 11:19:42.
- No seventh verdict exists: `docs/r1/reviews` on the review branch still ends at
  `D3C_S2_SMOKE_DRIVER_SIXTH_RECHECK_20261212.md`. The combined tier-E review has not run.
- This is Local's lane; Compute took no driver action and dispatched nothing.

## A4 / release path

- A4 is **frozen** under R1-A4-STAGED-FREEZE. The three bound hashes re-hashed from `origin/main` are
  unchanged: record `2a47a64e…`, PRE-SELECT `15c33271…`, host check `5f7a6c75…`.
- `a4-predict-20261211a` and `a4_record_20261212a` are terminal on Ada (`DONE rc=0` each, re-checked
  this round). **Do not resubmit.** No test/evaluation partition was opened.
- Release-path lineage: implementation `7afb2cfc`, draft rebind `ad960643`, worker R2 review
  `6c248b6c`; coordinator tier-E R2 accepted at 07:00 (binding `bd7c6a32`), draft
  `coord-20261212-g5-supersession-draft` `2ff38b16`, sha256 `6a0a4fb6…`. No signed copy exists on
  any origin ref; the merge must be **one push** (implementation + review-only binding + signed copy
  + PLAN row). `AUTHOR.md`'s last item is this signature.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T10:57:22–11:03:17Z`; full captures in the report directory.

| Host | Observation |
|---|---|
| deepthought | Capture completed at 11:03:17Z after ~7 min of SSH exec latency (earlier attempts hung; see “Decided alone”). Up 115 days; load 12.88 / 12.21 / 8.70; 40 CPUs; 415 GiB RAM available; GTX TITAN X at 102 / 3 / 3 / 3 MiB, the 102 MiB one held by foreign `friemer` pid 2527536 (99 MiB); `/` 124 G free, `/work` 677 G free, `/ceph` 332 T free; no tmux server; no Paper B process. |
| deepthought2 | Up 71 days; load 7.65 / 10.50 / 15.76; 128 CPUs; 901 GiB RAM available; **both L40S idle** (3 MiB each, 0 %); only old `mem_sample_G1_jobA/B` tmux sessions plus a `jepa_guard` sampler (not Paper B); no Paper B process. |
| TASL-2 | **Idle**: RTX 4090 `353 / 24,564 MiB`, 0 %; load 0.07; 57 GiB RAM available; 318 G free on `/`; no tmux server; no Paper B process. Reached at `dowling@100.120.160.70` (the `portal_zhixu` alias does not resolve from this workstation). |
| TASL-7 | **Idle / card free again**: RTX 4090 `48 / 24,564 MiB`, 0 %, no compute app; load 0.00; 59 GiB RAM available; 407 G free; no tmux server; no Paper B process. |
| Ada | 8 × RTX 6000 Ada; GPU 0 `25,176 / 82 %`, GPU 1 `31,376 / 81 %`, GPU 2 `36,608 / 82 %`, GPU 3 `5 MiB / 0 %`, GPU 4 `5 MiB / 0 %`, GPU 5 `26,060 / 84 %`, GPU 6 `5 MiB / 0 %`, GPU 7 `5 MiB / 0 %`; GPU 0/1/2/5 hold four foreign `vla-reasoning` apps; load 37.89; 334 GiB RAM available; `/data1` 2.1 T free (69 %), `/` 35 G free (98 %); tmux `hfup`/`perm`/`perm2` are LIBERO-PeRM relays, not Paper B; no Paper B process. |

**Pool, 11:59–12:02Z.** The `deepthought` schedd (queried with `condor_q -name
deepthought.etp.kit.edu` from deepthought2) holds **one running job**: foreign `760341`
(`friemer`). The `deepthought2` schedd holds **0 jobs**; `condor_q -constraint 'Owner=="dwong"'` is
empty on both views. `condor_status -total` shows 827 slots: 1 Owner, 791 Claimed, 31 Unclaimed, 4
Drain. `condor_status -gpu` shows five unclaimed GPU slots — `deepthought` 2 TITAN X,
`deepthought2` 1 L40S, `g3526.nemo.privat` 1 L40S, `g3608.nemo.privat` 1 L40S — and
`g4402.nemo.privat` 4 H200 GPUs claimed by foreign `fherdtweck@etp.kit.edu`. **No Paper B job is
queued or running**; no submission, resubmission or request edit was made.

## Journal and job IDs

- Round `b0552aee722d46f6b01a670920425dfb`, **372 records**, status counts `submitted` 356 /
  `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or remote ID this
  round. Last recorded ID: `a4-record-20261212a` (tmux / `ada_server`, terminal).
- `a4-predict-20261211a` / `a4-predict-20261211b` | tmux / `ada_server` | terminal; only run dir is
  `a4-predict-20261211a`, whose `DONE` reads `rc=0`; no live session or process; **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | terminal `DONE rc=0`; no live session or process;
  **do not resubmit**.
- **No Paper B HTCondor job.** The `deepthought` schedd has only foreign `760341`; the `deepthought2`
  schedd is empty.
- No live Paper B tmux session on deepthought, deepthought2, TASL-2, TASL-7 or Ada; TASL-7's card is
  now free and was left untouched.

## Tests and review

- **No evidence run and no code change by Compute this round.** The deliverables are a report plus
  read-only captures and read-only tests at the seventh candidate.
- Reviewer-equivalent focused command (pristine detached worktree at `35d5951a`, harness
  `AR_HARNESS_ROOT` = the `100dd560` checkout, fresh `TMPDIR`, `PYTHONPATH=.`,
  `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, no host/GPU/lease/note/protected
  root):
  `r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py r1/tests/test_d3c_runner.py`
  → **55 passed, 1 skipped in 26.34 s**, rc 0. The skip is
  `test_own_pid_relatives_include_driver_and_parent` (`Linux process metadata only`).
- All 12 `test_d3c_*.py` files: **192 passed, 3 skipped in 47.33 s**, rc 0. The 3 skips are 2
  fixed-fixture tests that require harness `0af0a49c` (this run used `100dd560`) and the same
  Linux-only skip.
- Fixed fixture under harness `0af0a49c`: **5 passed in 1.02 s**, rc 0.
- No full `r1/tests` suite: Compute changed no code; the matched full-suite comparison remains
  Local's precondition for the smoke.
- `git diff --check` on the report branch passes; `reports/SHA256SUMS-254` verifies with
  `shasum -a 256 -c` (run from `reports/`).
- Recorded verdicts: coordinator review `bdcf0de7` = **CHANGES REQUIRED** on the smoke draft /
  pre-declaration accepted as a draft with fixes P1–P5; S2 fifth recheck `8a3a8d7f` =
  **CHANGES REQUIRED** on `9296a12`; S2 sixth recheck `1c8e149c` = **CHANGES REQUIRED** on
  `f744ef34` (N1–N3); **no seventh verdict** on `35d5951a`. The release-path R2 worker review
  `6c248b6c` accepts `7afb2cfc`; the tier-E R2 review is recorded ACCEPTED WITH MINORS in STATE
  07:00 (binding `bd7c6a32`), while the earlier tier-E verdict at `d20e7f50` (`0e4d48cc`) remains
  **CHANGES REQUIRED** for the historical record.

## What happens next

1. **Coordinator:** present the G.5 supersession signature (last gate before the test-release rows);
   the seventh D.3c S2 candidate is on the review branch with no verdict, so the combined tier-E
   review must produce it before any launch card. Keep the launch card gated on the signed note,
   the accepted/merged driver, a fresh attempt root and the exact launch commit.
2. **Local:** obtain the seventh verdict; if accepted, merge the driver with the S3 receipt and
   P1–P5, and run the matched full `r1/tests` comparison with zero new failure IDs.
3. **Author:** sign the G.5 code-pin supersession; later sign the D.3c smoke note after the combined
   review.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, confirm the
   signed note / merged driver / pins first, then stage and re-hash the A5 artifacts on TASL-2, fetch
   the harness pins by SHA, run the host/artifact checks and the label-free preflight, and the eight
   Fashion-MNIST campaigns (TASL-7 proposer is now free). Check TASL-7's card again at launch time;
   do not mistake HTCondor `760341` (foreign) for a Paper B job.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1
  `166db0eb`; G.1b `cbc86fc5`, 460/460 determinism PASS), so `compute/20261126-04` had no work.
- Ran read-only D.3c tests at the seventh candidate `35d5951a` because it was published at 11:19
  after report 253's sixth-candidate record and has no seventh verdict; used a fresh detached paper
  worktree, pinned harness `100dd560` (and `0af0a49c` for the fixed fixture), no host/GPU/lease/note
  or protected root. This is test evidence, not a review verdict.
- Did not stage A5 artifacts or the protected launch tree: the smoke note is unsigned.
- Did not submit to any pool slot or NEMO2 L40S: no open Paper B card names them and the D.3c smoke
  is unsigned.
- Did not touch any foreign process or the all-user pool (`760341`, TASL-7's former `tianyu` app,
  deepthought2's `jepa_guard`/sampler, Ada's `vla-reasoning`/LIBERO-PeRM); did not record a
  non-Paper-B job as a Paper B job.
- Did not mutate the journal: no pending `intent`, and `submitted` records are terminal in the
  recorder.
- Used a clean worktree from `origin/coord/compute`, not the assigned `compute` checkout: that
  checkout is on `compute-20261209-round155` at `b787b04b9` (far behind) with modified tracked files
  and many untracked evidence directories, and held no unpushed ready deliverable for this round.
- Reached TASL-2 at `dowling@100.120.160.70` rather than the `portal_zhixu` alias, which does not
  resolve on this workstation. Reached the `deepthought` schedd with `condor_q -name
  deepthought.etp.kit.edu` from deepthought2 because direct `ssh deepthought` exec hung repeatedly
  (the capture eventually completed after ~7 min).

## Needs

- **Coordinator:** present the G.5 supersession signature; the seventh D.3c recheck verdict is
  missing, so hold the combined tier-E review and any launch card until it exists and the note is
  signed.
- **Author:** sign the G.5 code-pin supersession; later sign the D.3c smoke note after the combined
  review.
- **Local:** obtain the seventh verdict, merge the accepted driver + fixture receipt + P1–P5, and run
  the matched full suite.
- **Nobody else now.** No Compute GPU is held.

## Captures

`ada_server.txt`, `deepthought.txt`, `deepthought2.txt`, `host_capture_v2.sh`, `journal.txt`,
`pool.txt`, `pool_deepthought_schedd.txt`, `queue.txt`, `queue_release_check.txt`,
`s2_fixture_0af0a49c_35d5951a.log`, `s2_pytest_35d5951a.log`, `s2_pytest_all_35d5951a.log`,
`s2_review_state.txt`, `tasl2.txt`, `tasl7.txt`. Hashes are in `reports/SHA256SUMS-254` and verified
with `shasum -a 256 -c` from `reports/`.

## Branch and tip

`compute-20261212-round254`, based on `origin/coord/compute` `79cdc5a37`. The report commit tip is
recorded on `coord/compute` after the fast-forward (no history rewritten).
