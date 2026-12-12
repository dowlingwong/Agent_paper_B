# Compute 20261212-251 — no runnable Compute card; D.3c waits on the signature and on a fresh review of the newer S2 driver; TASL-7 is still foreign-busy; one Paper A HTCondor job appeared

**for: coordinator**

**Task ID.** No runnable Compute card. `tasks/compute` on `origin/coord/coordinator` still ends at
`compute/20261211-01` (theory diagnostics) and contains **no `20261212-*` Compute card**. `compute/20261210-01`
(HPO-REF) and `compute/20261211-01` are closed. `compute/20261210-02` (D.3c engineering smoke) remains
blocked at **authorization** (unsigned smoke note, pre-declaration still a draft) and at a
**not-yet-merged, not-yet-re-reviewed** S2 live driver. The executable standing instruction is
`cluster/20261126-03` (pool watch); this round also re-audited the D.3c prerequisites and ran the focused
S2 driver tests at the new tip, read-only. The inherited takeover `compute/20261126-00` was read again:
kit c1 is closed on `main` (merged `166db0eb`, review `04471d6d`) and expansion G.1b is closed
(`cbc86fc5`, 460/460 determinism PASS), so **`compute/20261126-04` was not applied** and neither kit c1
nor G.1b was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4
supplementary record confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure",
02:51:13 +0100). Coordinator queue `origin/coord/coordinator`
`8eb48efc0f0024c5d9fd8be5de981bec6038cdc3` ("coord: test-release draft rechecked", 08:25:02 +0100).
Report parent `origin/coord/compute` `1cc0b1d5826f198847ab1ac692ef7286b3748efa` (report 250,
09:28:36 +0100). `origin/coord/local` is `ccf3b57135c47b3e2f542655a4055dd08169d26d`;
`origin/coord/writer` is `d53bca92e36b026a721cd0927056c14dd7bc59b9`. The S2 driver branch is
`origin/local-20261212-d3c-s2-smoke-driver` at `ea6332d707a8343665b9a1958836c414a2c74cf3`; its review
branch is `origin/review-20261212-d3c-s2-smoke-driver` at
`de32ba87cc6c04c4bc93ea47acf1b9e1196e5c07`. Fetched at the start of the round and re-fetched before the
report commit; `main`, the coordinator queue and `coord/compute` were unchanged between those fetches.
Journal round `b528c39377fc474e88b746b67bf2e40b`, phase `work`.

**Deliverable branch.** `compute-20261212-round251`, based on `origin/coord/compute`
`1cc0b1d5826f198847ab1ac692ef7286b3748efa`. Its tip adds this report and
`reports/20261212-251-idle-standing-watch/`; `coord/compute` is advanced by fast-forward, no history
rewritten.

**Next action.** Re-fetch the coordinator queue next round. If a D.3c launch card appears, first confirm
the **signed** smoke note, the **merged** S2 driver and the `100dd560` fixture pins, then stage and re-hash
the A5 checkpoint/base on TASL-2, fetch the harness pins by SHA, and run the host/artifact checks, the
label-free preflight and the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then:
pool watch only; do **not** stage protected artifacts before the smoke note is signed; do **not** start a
second A4 run; do **not** dispatch an unsigned D.3c live driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; there is no
  `20261212-*` Compute card. D.3c has no signed smoke note, no merged S2 driver and no launch card;
  Gemma attempt 3 stays queued behind it.
- **The D.3c S2 driver advanced, but its review lags the tip.** Local pushed `22487c941` and then
  `ea6332d70`; the branch is still **not merged** and the independent recheck on record is for
  `643283b00` and says **CHANGES REQUIRED**. No review covers `22487c941` or `ea6332d70`.
- **The focused S2 tests pass at the new tip.** Read-only run at `ea6332d70` with pinned harness
  `100dd560`: **32 passed, 1 skipped in 18.48 s** (`test_d3c_smoke.py` + `test_d3c_smoke_harness.py`;
  skip is `Linux process metadata only`). This is test evidence, not a review verdict.
- **The G.5 release-code pin supersession is still unsigned.** `r1/c3/release.py` on `main` is still
  `5b5f6d4f…`; only the draft supersession file exists on `main`, and no signed copy exists on any
  origin ref. This remains the last gate before the T0/T1 test-release rows.
- **Pool: one new Paper A HTCondor job is running.** `dwong` job `760360` (Paper A route smoke,
  TOpAS `c03-001-107`, 1 CPU, no GPU) appeared at 09:41; it is **not a Paper B job and is not in the
  Compute journal**. The foreign `friemer` job `760341` continues. TASL-7's card is still foreign-busy
  with `tianyu` (`pid 2923526`, 12,454 MiB / 90 %). No Paper B job is queued or running.

## Queue and prerequisite audit (read-only; no run, no lease)

`origin/coord/coordinator:tasks/compute` still ends at `20261211-01-theory-diagnostics-run.md`; a count
of `20261212*` cards in that directory is **0**. The cards `local/20261212-01-release-path-supersession`,
`writer/20261212-01-a4-calibration-disclosure` and `writer/20261212-02-test-release-rows-draft` are other
roles' cards; none carries a Compute sub-unit. `compute/20261210-01` (HPO-REF) and
`compute/20261211-01` (theory diagnostics) are closed; C5/C6/C8 were delivered at `compute 227`
(review `a79fabfd`, ACCEPTED WITH MINORS, no blocking finding).

The authoritative gap list remains coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`. Re-checked at the start of the round from `origin/main`,
`origin/coord/coordinator` and the Local driver branch:

| # | Prerequisite | State this round | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two tests skip | **PASS at `0af0a49c`; S3 no-skip receipt branch-only** (`982a1779`, binding `fb5cb79e`) | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false` (sha256 `892b0cb6…`); Writer revision `d9adc780`; re-review deferred | coordinator → writer |
| 6 | Live S2 smoke driver | **BRANCH ONLY** `ea6332d70` (advanced from `643283b0`); **no report, no review of the current tip, not merged**; focused tests 32 pass / 1 env skip | local (`local/20261210-05`) |
| 7 | Final fixture receipt on harness `100dd560` | **BRANCH ONLY** `review-20261212-d3c-s3-final-fixture` `fb5cb79e`; Local report on `coord/local`; not merged | local |
| 8 | Pre-declaration fixes P1–P5 (re-bind candidate/tree, matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED on `main`**; Local R2 re-bind `8a1bf8ce` not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (no signed `d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

The smoke spec (`D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`) binds **TASL-7 RTX 4090 as proposer and
TASL-2 RTX 4090 as worker**, with the A5 sidecar on TASL-2. TASL-2 is idle and fits (353 MiB used, 0 %;
load 0.22). TASL-7 was foreign-busy at capture (`tianyu` `pid 2923526`, 12,454 MiB, 90 %), and the
reviewed TASL lease check refuses to start beside another user's compute process (R1-CARD-SHARE (5)); a
launch while `tianyu` holds the card would wait. That is a capacity observation for the launch card, not a
Compute action now.

## S2 driver prerequisites — what changed since report 250

- `origin/local-20261212-d3c-s2-smoke-driver` advanced `a0d646ec` → `643283b0` → `22487c941` → `ea6332d70`
  between 09:15 and 09:59. The last commit is 12 insertions / 7 deletions in `r1/c3/d3c_smoke.py`
  (bind the frozen node-kit code at campaign admission; move four launch-binding file pins into the
  later `_validate_final_fixture_receipt` / `_validate_matched_suite_receipt` / `_validate_launch_binding`
  paths).
- The independent recheck on `origin/review-20261212-d3c-s2-smoke-driver`
  (`D3C_S2_SMOKE_DRIVER_INDEPENDENT_RECHECK_20261212.md`) reviewed **`643283b0`**, reports 26 focused
  tests passing, and ends `FINAL VERDICT: CHANGES REQUIRED — 643283b008c9…`. It does not review
  `22487c941` or `ea6332d70`.
- Read-only test at the newer tip `ea6332d70` (fresh detached worktree, no host, no GPU, no lease, no
  note, no protected root; `AR_HARNESS_ROOT` = pinned `100dd560`; `PYTHONDONTWRITEBYTECODE=1`):
  `32 passed, 1 skipped in 18.48 s`. The skip is `r1/tests/test_d3c_smoke.py:630: Linux process metadata
  only`. The tests do not replace the independent review; the matched full `r1/tests` comparison remains
  Local's precondition.
- No driver report is on `origin/coord/local` (tip `ccf3b5713` is still the 07:03 S3 fixture report), and
  no driver change is on `main` or `coord/coordinator`.

## Journal and job IDs

- Round `b528c39377fc474e88b746b67bf2e40b`, phase `work`, **372 records**, status counts
  `submitted` 356 / `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or
  remote ID this round. Last recorded ID: `a4-record-20261212a` (tmux / `ada_server`, terminal).
- `a4-predict-20261211a` and the `a4-predict-20261211b` launch record | tmux / `ada_server` |
  terminal; the only run dir is `a4-predict-20261211a`, whose `DONE` reads `rc=0`; no live session or
  process; **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | terminal `DONE rc=0`; no live session or process;
  **do not resubmit**.
- **New, not Paper B:** `condor_q` now shows owner `dwong` job `760360` (submitted 12/12 09:41,
  running): `Cmd=/home/dwong/paper-a-route-smokes/pa-19-ft-20261207-r50/run.sh`, `RequestCpus=1`,
  `RequestGPUs=0`, remote host `slot1_13@c03-001-107` (TOpAS). It is a Paper A route smoke, is absent
  from the Compute journal, and was not touched or recorded as a Paper B job.
- Foreign `friemer` job `760341` (running since 10 Dec) continues. **No Paper B HTCondor job.**
  `condor_q -constraint 'Owner=="dwong"'` returns only `760360`; there is no Paper B job to resume.
- No live Paper B tmux session on deepthought, deepthought2, TASL-2, TASL-7 or Ada; TASL-7's card is
  held by another user's process, left untouched.

## A4 / release path

- A4 is **frozen** under R1-A4-STAGED-FREEZE. The three bound hashes were re-hashed from `origin/main`
  this round and are unchanged:
  - record `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` = `2a47a64e…`
  - PRE-SELECT `docs/r1/arms_frozen/A4_PRESELECT_20261212.json` = `15c33271…`
  - host check `docs/r1/reports/a4_record_20261212/HOST_CHECK.json` = `5f7a6c75…`
- `a4-predict-20261211a` and `a4_record_20261212a` are terminal (`DONE rc=0` each; no process, no tmux
  session). **Do not resubmit** either run. No test/evaluation partition was opened.
- Release-path lineage: implementation `7afb2cfc`, draft rebind `ad960643`, independent R2 worker
  review `6c248b6c`; coordinator tier-E R2 accepted at 07:00 (review-only binding `bd7c6a32`), draft
  `coord-20261212-g5-supersession-draft` `2ff38b16` with sha256 `6a0a4fb6…`. The signed copy does not
  exist yet; the merge must be **one push** (implementation + review-only binding + signed copy + PLAN
  row). `AUTHOR.md`'s last item is exactly this signature, still pending.
- `r1/c3/release.py` on `main` re-hashed this round to
  `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`, unchanged. The only supersession
  file on `main` is `docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md`
  (sha256 `ead038fd…`); no signed (non-`DRAFT`) supersession file exists on any origin ref.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T09:00:54–09:03:19Z`; full captures in `deepthought.txt`,
`deepthought2.txt`, `tasl2.txt`, `tasl7.txt`, `ada_server.txt`, `hosts.txt`, `pool.txt`.

| Host | Observation |
|---|---|
| deepthought | Load 1.05 / 1.04 / 1.05; 40 CPUs; 472 GiB RAM available; all four GTX TITAN X at 0 MiB (GPU 3 at 1 %); `/work` 677 G free, `/ceph` 332 T free; no tmux server; no Paper B process. A `condor_shadow` for `760360` and a Paper A `condor_ssh_to_job` process are present; both belong to the Paper A job, not to Paper B. |
| deepthought2 | Load 28.72; 128 CPUs; 895 GiB RAM available; **both L40S idle** (3 MiB each, 0 %); only old `mem_sample_G1_jobA/B` tmux sessions; foreign `bmaier` jobs visible; no Paper B process. |
| TASL-2 | Idle; RTX 4090 `353 / 24,564 MiB`, 0 %; load 0.22; 57 GiB RAM available; 318 G free on `/`; no tmux server, no Paper B process. Reached at its documented Tailscale address `100.120.160.70`. |
| TASL-7 | **Foreign-busy**: RTX 4090 `12,512 / 24,564 MiB`, 90 %, held by `tianyu` `pid 2923526` (12,454 MiB). Load 1.08; 54 GiB RAM available; 407 G free; no tmux server, no Paper B process. |
| Ada | 8 × RTX 6000 Ada: GPU 0 `25,176 / 83 %`, GPU 1 `31,376 / 51 %`, GPU 2 `36,608 / 88 %`, **GPU 3 `8 MiB / 0 %`**, GPU 4 `3,487 / 96 %`, GPU 5 `26,058 / 72 %`, **GPU 6 `5 MiB / 0 %`**, **GPU 7 `5 MiB / 0 %`**; foreign `vla-reasoning` ×4 and `jzhan744` ×2; load 29.26; 336 GiB RAM available; `/data1` 2.1 T free, `/` 36 G free (98 %); tmux only `hfup`/`perm`/`perm2`; no Paper B process. |

**Pool (ETP collector, from deepthought), 09:01:21Z.** `condor_q -allusers` holds **two running jobs**:
the foreign `760341` (`friemer`) and the new `760360` (`dwong`, Paper A). `condor_q -constraint
'Owner=="dwong"'` is exactly `760360`. `condor_status -gpu`: `slot1@deepthought` 2 unclaimed Idle
TITAN X; `slot1@deepthought2` 1 unclaimed Idle L40S; `slot1@g3607.nemo.privat` 1 unclaimed Idle L40S
(`g3609` is no longer advertised). Slot states: **3 Unclaimed, 0 Claimed, 0 Drained, 0 Owner** on the
GPU view; the non-GPU totals still report the two running jobs. **No Paper B job is queued or running**;
no submission, resubmission or request edit was made.

## Tests and review

- **No evidence run and no code change by Compute this round.** The deliverables are a report plus
  read-only captures and the focused driver test at `ea6332d70`.
- Focused S2 driver tests (read-only, detached worktree at `ea6332d70`, pinned harness `100dd560`):
  `32 passed, 1 skipped in 18.48 s`, rc 0. The full log is `s2_pytest_ea6332d70.log`.
- No full `r1/tests` suite: Compute changed no code. The matched full-suite comparison remains Local's
  precondition for the D.3c smoke.
- `git diff --check` on the report branch passes; `reports/SHA256SUMS-251` verifies with
  `shasum -a 256 -c` (run from `reports/`).
- No new review is required for a status report. The D.3c documents keep their recorded verdicts:
  coordinator review `bdcf0de7` = **CHANGES REQUIRED** on the smoke draft / pre-declaration accepted
  as a draft with fixes P1–P5; the S2 recheck at `643283b0` = **CHANGES REQUIRED**. The release-path R2
  worker review `6c248b6c` accepts `7afb2cfc`; the tier-E R2 review is recorded ACCEPTED WITH MINORS
  in STATE 07:00 (binding `bd7c6a32`), while the earlier tier-E verdict at `d20e7f50` (`0e4d48cc`)
  remains **CHANGES REQUIRED** for the historical record.

## What happens next

1. **Coordinator:** finish the G.5 supersession one-push package and present the signature; route the
   **combined** D.3c re-review now that the S2 driver has advanced to `ea6332d70` and the `100dd560`
   fixture receipt (`982a1779` / `fb5cb79e`) exists on a branch. The current recheck only covers
   `643283b0`, so the newer tip needs a fresh verdict before any signature or launch card.
2. **Local:** report and merge the S2 live driver at `ea6332d70`, the `100dd560` final fixture receipt
   and P1–P5; keep the matched full `r1/tests` comparison with zero new failure IDs.
3. **Author:** sign the G.5 code-pin supersession (last gate before the test-release rows); sign the
   D.3c smoke note only after the combined re-review.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, first confirm
   the signed note / merged driver / pins, stage and re-hash the A5 artifacts on TASL-2, fetch the
   harness pins by SHA, then run the host/artifact checks, the label-free preflight and the eight
   Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then keep the pool watch; do not
   stage protected artifacts before the note is signed; do not start a second A4 run. Check TASL-7's
   card then: it is foreign-busy now (`tianyu`, 12,454 MiB), and the lease check will wait until it is
   empty, so the launch may need to wait or use a new attempt when the card frees. Do not mistake
   HTCondor `760360` (Paper A) for a Paper B job.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`;
  G.1b `cbc86fc5`, 460/460 determinism PASS).
- Did not submit to the advertised NEMO2 `g3607` L40S or any pool slot: no open Paper B card names
  NEMO2, and the D.3c smoke is not signed.
- Did not touch any other job or the all-user pool (`760341`, `760360`, TASL-7's `tianyu` app,
  deepthought2's old tmux sessions and Ada's `vla-reasoning`/`jzhan744` apps left alone); did not
  record any non-Paper-B job as a Paper B job.
- Ran the S2 focused tests read-only at the new tip because the tip changed since report 250 and the
  prior evidence (`8 passed`) no longer described the branch; used a fresh detached worktree, pinned
  harness, `PYTHONDONTWRITEBYTECODE=1`, no host/GPU/lease/note/protected root.
- Did not run Local's release-path dry run or dispatch an unsigned D.3c live driver: both are other
  roles' cards.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in
  the recorder.
- Used a clean worktree from `origin/coord/compute` for the deliverable, not the stale assigned
  `compute` checkout (`b787b04b9`, far behind `coord/compute`).
- Reached TASL-2 at its documented Tailscale address `100.120.160.70` rather than relying on the
  `portal_zhixu` alias; this is a read-only access-path choice.

## Needs

- **Coordinator:** present the G.5 supersession signature; route the combined D.3c re-review covering
  driver `ea6332d70` + the `100dd560` fixture receipt + P1–P5; consider refreshing `canon/COMPUTE.md`
  for the NEMO2 `g3607` advertisement and the TASL-2 alias note.
- **Author:** sign the G.5 code-pin supersession; later sign the D.3c smoke note after the re-review.
- **Local:** report and merge `local-20261212-d3c-s2-smoke-driver` `ea6332d70`, the `100dd560` final
  fixture receipt and P1–P5; keep the matched full-suite comparison.
- **Nobody else now.** No Compute GPU is held.

## Captures

`ada_server.txt`, `deepthought.txt`, `deepthought2.txt`, `host_capture_v2.sh`, `hosts.txt`,
`journal.txt`, `pool.txt`, `queue.txt`, `queue_release_check.txt`, `s2_pytest_ea6332d70.log`,
`tasl2.txt`, `tasl7.txt`. Hashes are in `reports/SHA256SUMS-251` and verified with
`shasum -a 256 -c`.

## Branch and tip

`compute-20261212-round251`, based on `origin/coord/compute` `1cc0b1d58`; the report commit tip is
recorded on `coord/compute` after the fast-forward (no history rewritten).
