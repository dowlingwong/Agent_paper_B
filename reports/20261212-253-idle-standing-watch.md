# Compute 20261212-253 — no runnable Compute card; D.3c sixth candidate passes the focused and full D.3c suites but its sixth recheck says CHANGES REQUIRED (N1–N3); TASL-7 foreign-busy; pool clean

**for: coordinator**

**Revision 2 (11:26 +0100).** The sixth independent recheck `1c8e149c` was published at 11:14:52,
after this round's first queue/hash fetch and before the report commit. Revision 1 said no sixth
verdict existed; this revision records the actual verdict, **CHANGES REQUIRED** on `f744ef34`. The
tests and host/pool captures are unchanged.

**Task ID.** No runnable Compute card. The queue on `origin/coord/coordinator` still ends at
`compute/20261211-01` (theory diagnostics, closed) and contains **0 `20261212-*` Compute cards**.
`compute/20261210-01` (HPO-REF) and `compute/20261211-01` are closed; `compute/20261210-02` (D.3c
engineering smoke) remains blocked at **authorization** and at a **not-yet-accepted** S2 live driver.
The only executable standing instruction is `cluster/20261126-03` (pool watch); this round ran that
watch and the focused/full D.3c tests read-only at the sixth candidate. I read the inherited takeover
`compute/20261126-00` again: kit c1 is closed on `main` (merged `166db0eb`) and expansion G.1b is
closed (`cbc86fc5`, 460/460 determinism PASS), so **`compute/20261126-04` was not applied** and
neither kit c1 nor G.1b was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` (02:51:13 +0100). Coordinator
queue `origin/coord/coordinator` `2aa201f1ab93f3773cb21c4483003aae59b8fa84` (10:55:03 +0100, "coord:
stop D.3c driver recheck loop"). Report parent `origin/coord/compute`
`1c616ca67448baad2e1da9e0d8a10b04fc8903e3` (report 252, 10:40:16 +0100). `origin/coord/local` is
`ccf3b57135c47b3e2f542655a4055dd08169d26d`; `origin/coord/writer` is
`518a6b08f7d42d036ae20b73c3cf785d2adb844f`. Fetched at the start of the round and again before this
commit; `main`, the coordinator queue and `coord/compute` were unchanged between those fetches.

**Deliverable branch.** `compute-20261212-round253`, based on `origin/coord/compute` `1c616ca6`. Its
tip adds this report and `reports/20261212-253-idle-standing-watch/`; `coord/compute` is advanced by
fast-forward only, no history rewritten.

**Next action.** Re-fetch the coordinator queue. A D.3c launch card must not be taken until the smoke
note is **signed**, the S2 driver is **accepted and merged**, and the launch card names a fresh
attempt root and exact launch commit. Then: confirm the signed note, stage and re-hash the A5
checkpoint/base on TASL-2, fetch the harness pins by SHA, run the host/artifact checks and the
label-free preflight, and only then the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2
worker). Until then: pool watch only. Do not stage protected artifacts, do not start a second A4 run,
do not dispatch an unsigned D.3c driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; there is no
  `20261212-*` Compute card. D.3c has no signed smoke note, no merged S2 driver and no launch card;
  Gemma attempt 3 stays queued behind it.
- **The sixth S2 candidate `f744ef34` passes the tests but the sixth recheck is CHANGES REQUIRED.**
  The sixth independent recheck `1c8e149c` (11:14:52) rechecked `f744ef34` and found **N1** the
  required fixture evidence command names a nonexistent `r1/tests/test_d3c_final_fixture_receipt.py`;
  **N2** focused-command validation is bypassable (`echo pytest`, `--collect-only`, `-m`) and does not
  model the two harness lanes; **N3** prior terminal pins, campaign coverage and hardware provenance
  are not validated. R3 (proposer freshness/live identity) is closed; R1/R2 remain partially open.
  The fifth recheck `8a3a8d7f` had already said CHANGES REQUIRED on `9296a12`.
- **Read-only tests at `f744ef34` are green.** Reviewer-equivalent focused command: **55 passed,
  1 skipped** in 28.38 s (skip: Linux process metadata only). All 12 `r1/tests/test_d3c_*.py` files:
  **192 passed, 3 skipped** in 44.71 s (2 skips need harness `0af0a49c`, 1 is the same Linux-only
  skip). Fixed fixture at `0af0a49c`: **5 passed**. `rc=0` throughout. This is test evidence, not a
  review verdict.
- **The G.5 release-code pin supersession is still unsigned.** `r1/c3/release.py` on `main` is still
  `5b5f6d4f…`; only the `DRAFT` supersession exists and no signed copy exists on any origin ref. The
  D.3c smoke note is also only a draft. This remains the last gate before the T0/T1 test-release rows.
- **Pool clean for Paper B; TASL-7 still foreign-busy.** No `dwong` HTCondor job; the only running job
  is foreign `760341` (`friemer`). TASL-7's card is held by `tianyu` `pid 2923526` (12,512 MiB / 96 %).
  TASL-2 is idle. No Paper B tmux session, process or lease exists anywhere.

## Queue and prerequisite audit (read-only; no run, no lease)

`origin/coord/coordinator:tasks/compute` ends at `20261211-01-theory-diagnostics-run.md`; the count of
`20261212*` cards in that directory is **0**. The cards `local/20261212-01-release-path-supersession`,
`writer/20261212-01-a4-calibration-disclosure` and `writer/20261212-02-test-release-rows-draft` are
other roles' cards; none carries a Compute sub-unit. `compute/20261210-01` (HPO-REF) and
`compute/20261211-01` (theory diagnostics) are closed; C5/C6/C8 were delivered at `compute 227`
(review `a79fabfd`, ACCEPTED WITH MINORS, no blocking finding).

The authoritative gap list remains coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`, updated against the sixth candidate:

| # | Prerequisite | State this round | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c`; S3 no-skip receipt on `100dd560` | **PASS at `0af0a49c`** (5 passed here); S3 receipt `982a1779` (binding `fb5cb79e`) still **branch-only** | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false`; Writer revision `d9adc780`; joint re-review deferred | coordinator → writer |
| 6 | Live S2 smoke driver | **NOT ACCEPTED.** Sixth candidate `f744ef34`; sixth recheck `1c8e149c` = **CHANGES REQUIRED** (N1–N3); fifth recheck `8a3a8d7f` = CHANGES REQUIRED on `9296a12`; no merged driver | local |
| 7 | Final fixture receipt on harness `100dd560` | **BRANCH ONLY** `review-20261212-d3c-s3-final-fixture` `fb5cb79e` | local |
| 8 | Pre-declaration fixes P1–P5 | **NOT APPLIED on `main`**; Local R2 re-bind `8a1bf8ce` not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (no signed `d3c_smoke_<date>.md` on any origin ref; only `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md`) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

The smoke spec (`D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`) binds **TASL-7 RTX 4090 as proposer and
TASL-2 RTX 4090 as worker**, with the A5 sidecar on TASL-2. TASL-2 is idle and fits. TASL-7 is
foreign-busy; the reviewed lease check refuses beside another user's compute process
(R1-CARD-SHARE (5)). That is a capacity observation for the launch card, not a Compute action now.

## D.3c S2 driver — sixth candidate, sixth verdict

- Base and prior verdict: fifth independent recheck
  `docs/r1/reviews/D3C_S2_SMOKE_DRIVER_FIFTH_RECHECK_20261212.md` (`8a3a8d7f`) on
  `9296a121ce77d3e01d2e73297c6eb65e57fe54c0` = **CHANGES REQUIRED**; R1 focused evidence commands and
  outputs were not semantically validated, R2 prior terminal records and retry hardware class were not
  validated, R3 proposer attestation had no upper freshness bound and no live PID/endpoint binding;
  N4 and the duplicate-root finding were closed.
- Sixth candidate: `f744ef34278b8d04304295d169763cfd457f3951` (11:07:23, "fix(d3c): bind focused
  outputs and live proposer identity"). The delta adds expected focused-test argv and per-check output
  schemas, reconciles the real-sidecar feature/prompt/model-input digests with the focused evidence,
  parses and validates prior terminal records (schema, launch, attempt, verdict) and binds the prior
  worker host/GPU model, enforces a 24-hour/future-skew window on the proposer attestation, and binds
  the live `/health` PID/GPU-UUID/lease to the signed attestation.
- Sixth verdict: the independent recheck is
  `docs/r1/reviews/D3C_S2_SMOKE_DRIVER_SIXTH_RECHECK_20261212.md` (`1c8e149c`) on `f744ef34` =
  **CHANGES REQUIRED**. It confirms **R3 closed** and **R1/R2 partially closed**, and blocks on:
  **N1** `FOCUSED_EXPECTED_TESTS["fixture"]` requires the nonexistent
  `r1/tests/test_d3c_final_fixture_receipt.py`, so the fixture evidence command cannot execute or
  produce zero-skip evidence; **N2** the focused validator accepts `echo pytest …`, `--collect-only`,
  `-m` filters and shell forms, and does not bind the static-`0af0` and launch-`100dd` lanes to separate
  commands/results; **N3** prior terminal `paper_commit`/`harness_commit`/pins and exact campaign
  coverage are not checked, and receipt hardware is not derived from the sealed prior run/admission
  records. The reviewer ran the same three-file focused command and got **55 passed, 1 skipped**,
  matching this round's test evidence.
- Review branch: `origin/review-20261212-d3c-s2-smoke-driver` is
  `1c8e149caaf4e80a739bbdd6fcf5ee151e15fead` ("docs(review): sixth recheck of D.3c S2 smoke driver").
  No driver report is on `origin/coord/local` (its tip is the 07:03 S3-fixture report), and no driver
  change is on `main` or `coord/coordinator`.

## Journal and job IDs

- Round `a26547ac7ff0422598694738f375eec8`, phase `work`, **372 records**, status counts
  `submitted` 356 / `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or
  remote ID this round. Last recorded ID: `a4-record-20261212a` (tmux / `ada_server`, terminal).
- `a4-predict-20261211a` and the `a4-predict-20261211b` launch record | tmux / `ada_server` |
  terminal; the only run dir is `a4-predict-20261211a`, whose `DONE` reads `rc=0`; no live session or
  process; **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | terminal `DONE rc=0`; no live session or process;
  **do not resubmit**.
- **No Paper B HTCondor job.** `condor_q -allusers` has one running job, foreign `760341`
  (`friemer`, 8 CPU / 1 GPU, TOpAS `slot1_3@c03-001-179`); `condor_q -constraint 'Owner=="dwong"'`
  is empty. The Paper A job `760360` seen in report 251 has finished.
- No live Paper B tmux session on deepthought, deepthought2, TASL-2, TASL-7 or Ada; TASL-7's card is
  held by another user's process, left untouched.

## A4 / release path

- A4 is **frozen** under R1-A4-STAGED-FREEZE. The three bound hashes re-hashed from `origin/main` are
  unchanged: record `2a47a64e…`, PRE-SELECT `15c33271…`, host check `5f7a6c75…`.
- `a4-predict-20261211a` and `a4_record_20261212a` are terminal (`DONE rc=0` each). **Do not resubmit.**
  No test/evaluation partition was opened.
- Release-path lineage: implementation `7afb2cfc`, draft rebind `ad960643`, worker R2 review `6c248b6c`;
  coordinator tier-E R2 accepted at 07:00 (binding `bd7c6a32`), draft `coord-20261212-g5-supersession-draft`
  `2ff38b16`, sha256 `6a0a4fb6…`. No signed copy exists on any origin ref; the merge must be **one push**
  (implementation + review-only binding + signed copy + PLAN row). `AUTHOR.md`'s last item is this
  signature.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T10:12:58–10:13:49Z`; full captures in the report directory.

| Host | Observation |
|---|---|
| deepthought | Up 115 days; load 5.13 / 12.41 / 9.27; 40 CPUs; 466 GiB RAM available; all four GTX TITAN X at 3 MiB, 0 %; `/` 124 G free, `/work` 677 G free, `/ceph` 332 T free; no tmux server; no Paper B process. |
| deepthought2 | Load 18.23 / 23.06 / 25.98 (foreign CPU work); 128 CPUs; 897 GiB RAM available; **both L40S idle** (3 MiB each, 0 %); only old `mem_sample_G1_jobA/B` tmux sessions; no Paper B process. |
| TASL-2 | **Idle**: RTX 4090 `353 / 24,564 MiB`, 0 %; load 0.09; 57 GiB RAM available; 318 G free on `/`; no tmux server; no Paper B process. Reached at `dowling@100.120.160.70` (the `portal_zhixu` alias does not resolve from this workstation). |
| TASL-7 | **Foreign-busy**: RTX 4090 `12,512 / 24,564 MiB`, 96 % at capture, held by `tianyu` `pid 2923526` (12,454 MiB). Load 0.62; 54 GiB RAM available; 407 G free; no tmux server; no Paper B process. |
| Ada | 8 × RTX 6000 Ada; GPU 0 `25,176 / 59 %`, GPU 1 `31,376 / 83 %`, GPU 2 `36,608 / 86 %`, GPU 3 `37,057 / 0 %`, GPU 4 `37,057 / 0 %`, GPU 5 `26,060 / 63 %`, GPU 6 `37,057 / 0 %`, GPU 7 `37,057 / 0 %`; GPU 3/4/6/7 hold foreign `VLLM::Worker` processes (37,042 MiB each), GPU 0/1/2/5 hold four `vla-reasoning` apps; load 54.08; 293 GiB RAM available; `/data1` 2.1 T free (69 %), `/` 35 G free (98 %); no Paper B process. |

**Pool (ETP collector, from deepthought), 10:13:15Z.** `condor_q -allusers` holds **one running job**:
foreign `760341` (`friemer`). `condor_q -constraint 'Owner=="dwong"'` is empty. `condor_status -gpu`
shows four unclaimed GPU slots — `deepthought` 2 TITAN X, `deepthought2` 1 L40S, `g3607.nemo.privat`
1 L40S — and the NEMO2 H200 host `g4402` advertises 4 GPUs, one claimed by a foreign user; slot states
4 Idle / 1 Busy in the GPU view. **No Paper B job is queued or running**; no submission, resubmission
or request edit was made.

## Tests and review

- **No evidence run and no code change by Compute this round.** The deliverables are a report plus
  read-only captures and read-only tests at the sixth candidate.
- Reviewer-equivalent focused command (pristine detached worktree at `f744ef34`, harness `100dd560`,
  fresh `TMPDIR`, `PYTHONPATH=.`, `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, no
  host/GPU/lease/note/protected root):
  `r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py r1/tests/test_d3c_runner.py`
  → **55 passed, 1 skipped in 28.38 s**, rc 0. The skip is `test_own_pid_relatives_include_driver_and_parent`
  (`Linux process metadata only`).
- The two smoke files alone: **36 passed, 1 skipped in 21.56 s**, rc 0. All 12 `test_d3c_*.py` files:
  **192 passed, 3 skipped in 44.71 s**, rc 0. The 3 skips are 2 fixed-fixture tests that require harness
  `0af0a49c` (we ran at `100dd560`) and the same Linux-only skip.
- Fixed fixture at harness `0af0a49c`: **5 passed in 0.98 s**, rc 0.
- No full `r1/tests` suite: Compute changed no code. The matched full-suite comparison remains Local's
  precondition for the smoke, and the fifth recheck explicitly requires it before live launch.
- `git diff --check` on the report branch passes; `reports/SHA256SUMS-253` verifies with
  `shasum -a 256 -c` (run from `reports/`).
- Recorded verdicts: coordinator review `bdcf0de7` = **CHANGES REQUIRED** on the smoke draft /
  pre-declaration accepted as a draft with fixes P1–P5; S2 fifth recheck `8a3a8d7f` =
  **CHANGES REQUIRED** on `9296a12`; S2 sixth recheck `1c8e149c` = **CHANGES REQUIRED** on
  `f744ef34` (N1–N3). The release-path R2 worker review `6c248b6c` accepts `7afb2cfc`; the tier-E R2
  review is recorded ACCEPTED WITH MINORS in STATE 07:00 (binding `bd7c6a32`), while the earlier tier-E
  verdict at `d20e7f50` (`0e4d48cc`) remains **CHANGES REQUIRED** for the historical record.

## What happens next

1. **Coordinator:** present the G.5 supersession signature; the sixth D.3c recheck is
   **CHANGES REQUIRED** (N1–N3), so the combined tier-E review can only run after Local fixes them.
   Do not issue a launch card before the signed smoke note.
2. **Local:** fix N1–N3 on `f744ef34` (existing collectible fixture test paths, exact non-bypassable
   per-harness commands, prior pin/coverage/hardware provenance), rerun the reviewer command, add the
   requested negatives, and run the matched full `r1/tests` comparison with zero new failure IDs;
   then report and merge the accepted driver with the S3 receipt and P1–P5.
3. **Author:** sign the G.5 code-pin supersession (last gate before the test-release rows); later sign
   the D.3c smoke note after the combined review.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, confirm the
   signed note / merged driver / pins first, then stage and re-hash the A5 artifacts on TASL-2, fetch
   the harness pins by SHA, run the host/artifact checks and the label-free preflight, and the eight
   Fashion-MNIST campaigns. Check TASL-7's card then: it is foreign-busy now, so an authorized launch
   would wait for the lease. Do not mistake HTCondor `760341` (foreign) for a Paper B job.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`;
  G.1b `cbc86fc5`, 460/460 determinism PASS).
- Ran the focused and full D.3c tests read-only at the sixth candidate because the newest recorded
  verdict before the run still described `9296a12`; the sixth recheck then appeared at 11:14:52 and
  this report records it. Used fresh detached paper and harness worktrees, pinned harness `100dd560`
  (and `0af0a49c` for the fixed fixture), no host/GPU/lease/note/protected root.
- Did not stage A5 artifacts or the protected launch tree: the smoke note is unsigned.
- Did not submit to any pool slot or NEMO2 L40S: no open Paper B card names them and the D.3c smoke is
  unsigned.
- Did not touch any foreign process or the all-user pool (`760341`, TASL-7's `tianyu` app,
  deepthought2's foreign CPU jobs, Ada's `vla-reasoning`/`VLLM` apps); did not record a non-Paper-B job
  as a Paper B job.
- Did not mutate the journal: no pending `intent`, and `submitted` records are terminal in the recorder.
- Used a clean worktree from `origin/coord/compute`, not the assigned `compute` checkout: that checkout
  is on `compute-20261209-round155` at `b787b04b9` (far behind) with modified tracked files and many
  untracked evidence directories, and held no unpushed ready deliverable for this round.
- Reached TASL-2 at `dowling@100.120.160.70` rather than the `portal_zhixu` alias, which does not
  resolve on this workstation.

## Needs

- **Coordinator:** present the G.5 supersession signature; the sixth D.3c recheck is **CHANGES
  REQUIRED** (N1–N3), so hold the combined tier-E review until Local fixes them; keep the launch card
  gated on the signed note + merged driver.
- **Author:** sign the G.5 code-pin supersession; later sign the D.3c smoke note after the combined
  review.
- **Local:** fix N1–N3, rerun the reviewer command and the matched full suite, then report and merge
  the accepted driver + fixture receipt + P1–P5.
- **Nobody else now.** No Compute GPU is held.

## Captures

`ada_server.txt`, `D3C_S2_SMOKE_DRIVER_SIXTH_RECHECK_20261212.md`, `deepthought.txt`,
`deepthought2.txt`, `host_capture_v2.sh`, `journal.txt`, `pool.txt`, `queue.txt`,
`queue_release_check.txt`, `s2_pytest_f744ef34.log`, `s2_pytest_reviewer_command_f744ef34.log`,
`s2_pytest_all_f744ef34.log`, `s2_fixture_0af0a49c_f744ef34.log`, `s2_review_state.txt`, `tasl2.txt`,
`tasl7.txt`. Hashes are in `reports/SHA256SUMS-253` and verified with `shasum -a 256 -c` from
`reports/`.

## Branch and tip

`compute-20261212-round253`, based on `origin/coord/compute` `1c616ca6`. The report commit tip is
recorded on `coord/compute` after the fast-forward (no history rewritten).
