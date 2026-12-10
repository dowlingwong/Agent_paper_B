# Compute 20261210-180 — HPO-REF remedy A: tier-E review ACCEPTED, no launch

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF preparation: STOP remedy A (engineering fix, input
audit, re-issued note draft, tier-E review). `compute/20261210-02` — D.3c code-diff sidecar
engineering smoke: unchanged, still **BLOCKED** at its six prerequisites (report 166); no new work.

**Base.** `origin/main` `f09d73f19b1470de4467d15b4cf90609a0993201` (signed note `b2c4fa1f…`,
paper commit `e97890db…`). **Queue.** `origin/coord/coordinator`
`8de702dd4a391db50c82bd3e30a0f03089f3d0c2` ("coord: round check"). **Report parent.**
`origin/coord/compute` `a02d1db4b1bae4ab3cc2d8f85e58568254616252` (report 179).

**Deliverable branch.** `compute-20261210-hpo-remedy` @
`d098cf62246d34947148b286565233e59709e747`, pushed to
`origin/compute-20261210-hpo-remedy`. **Review branch.** `review-20261210-hpo-remedy` @
`ed6b1bdc4136f7ceb4ed62ab3cbbb2eb62697693`, pushed to
`origin/review-20261210-hpo-remedy`; it adds `docs/r1/reviews/HPO_REF_REMEDY_REVIEW_20261210.md`
(sha256 `e6aa3b5dcf3e5e2b02b716092fde44ebe3e09108aa36adc9ce907f85b01cb5b6`).

## Result (five lines)

- **Review ACCEPTED @ `d098cf622`.** The independent tier-E review first returned
  **ACCEPTED WITH MINORS @ `d27fee8f6`** (M1–M3 docs/wording, N1–N2 nits); the three minors were
  fixed in a docs-only commit and the recheck returned **ACCEPTED @ `d098cf622`**. No blocking
  finding remains.
- **Remedy A is fully prepared, not run.** `_sigma_table()` now reads exactly the pinned D28
  summary (`3d12ce05…`), requires all seven D.3 nodes, compares every `sigma_node` bit for bit with
  the frozen G2 constants (`4f5f686b…`), and raises `StageStop` on any mismatch; the preflight adds
  a `sigma_source` check and a regression test reproduces the old `KeyError: 'openml_climate'`.
- **The re-issued note is ready for the author's row.** It is unsigned (`approved: false`,
  `signed_by: <pending>`), binds launcher `b6babb5d…`, canonical plan `7d831adc…`, receipt
  `f3bc87c1…` and the fresh stage directory `stage-20261210g`, and discloses the stopped first
  attempt (252/252 campaigns, 5,040/5,040 successes, 3.218482943 worker-CPU-h, no audit).
- **No submission, relaunch, GPU or CPU charge.** Only the inert preflight ran (`worker_runs: 0`,
  `manager_calls: 0`); attempt-1's stopped scene is untouched; no Paper B job is running on any
  host re-read; the only `dwong` HTCondor job is Paper A `760343.0`, untouched.
- **Next: the author signs remedy A; only then does Compute launch once.** D.3c stays blocked and
  A4 item 9 still waits on Local's runner; Gemma attempt 3 remains deferred behind both.

## What was delivered

| Item | Value |
|---|---|
| Launcher fix | `r1/c3/d3/hpo_stage.py` sha256 `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Tests | `r1/tests/test_d3_hpo_stage.py` sha256 `de25b3212dfa5e360be8356d89011f4fb63d8ca5f8636e681060c0b071412de9` |
| Re-issued draft note | `docs/r1/authorizations/HPO_REF_STAGE_REISSUE_DRAFT_20261210.md` sha256 `273c796437a8ff7aa348909d436da140f2d38f5fd8b9f2f93047fad801e30e45` |
| Remedy record | `docs/r1/reports/hpo_ref_remedy_20261210/RECORD.md` sha256 `cd141cc1cd577929359798c2846f7913266d8f570b8c83f9d93ff801a2cf1c98` |
| Inert preflight | `stage-20261210g/preflight.json` sha256 `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` (`PASS`, `inert: true`) |
| Plan | `stage-20261210g/plan.json` sha256 `f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec`; canonical `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` |
| Review verdict | initial `ACCEPTED WITH MINORS @ d27fee8f6`; recheck **`ACCEPTED @ d098cf622`** |

The fix touches only the launcher and its test; the frozen signed note, the rev-7 pre-declaration,
`d3_analysis.py` (`e10118d3…`) and `dataset.py` are unchanged. The D28 summary
(`3d12ce05…`) and the frozen G2 constants (`4f5f686b…`) are hashed in code and in the preflight.

## Tests and checks

| Check | Result |
|---|---|
| `pytest -q r1/tests/test_d3_hpo_stage.py` | **22 passed** |
| `pytest -q r1/tests/test_d3_hpo_ref.py test_d3_hpo_runner.py test_d3_analysis.py test_d3_outcome_table.py` | **127 passed, 2 skipped, 18 subtests passed** |
| Full `r1/tests`, base `f09d73f1` vs code tip (`59bcae484`) | same **136** FAILED/ERROR IDs, zero new; base 5446 passed / 133 failed / 3 errors, tip 5450 / 133 / 3; `captures/suite-comparison.txt` |
| Hash checks | every row of the record recomputed from committed bytes; `captures/SHA256SUMS` **4/4** |
| Note binding | fenced key block byte-identical to the reviewed draft; `paper_commit f2e134ced...` is a descendant of the code commit and contains the fixed launcher |
| `git diff --check` | clean; the post-review commit is docs-only |

The reviewer independently reran the two targeted test groups and rechecked the suite logs and all
hashes; the recheck confirmed M1–M3 closed and the binding unchanged.

## Independent review

| Item | Value |
|---|---|
| Reviewer | `hpo-remedy-reviewer`, fresh tier-E agent; no SSH, no host write, no job |
| First verdict | `ACCEPTED WITH MINORS @ d27fee8f6` (`REVIEW.md` sha256 `0ec42113…`) |
| Findings | M1 record overstated the analysis read-side gap (it omitted `check_pair(d3a, hpo)`); M2 note pointed at the old receipt copy; M3 record overclaimed the stale draft prose was fixed. N1–N2 test/root-resolution nits left disclosed (changing them would alter the preflight/note binding for no evidence gain). |
| Fix commit | `d098cf622` (docs only: note + record) |
| Recheck verdict | **`FINAL VERDICT: ACCEPTED @ d098cf622`** |
| Review branch tip | `ed6b1bdc4136f7ceb4ed62ab3cbbb2eb62697693` |

## Live state (read-only, 2026-12-10 ~11:24–11:40Z)

| Host | Observation |
|---|---|
| deepthought | no tmux server, no HPO-REF/`d3_analysis`/D.3b process; `stage-20261210g/preflight.json` hashes to `f3bc87c1…`; `stage-20261210f/run/STOP.json` still `KeyError: 'openml_climate'`, `records: 252`; `run/audits/` empty; `cpus-0-23.lock` file exists with no holder; `/work` 708 GB free |
| deepthought (HTCondor) | `dwong` has one running job `760343.0` = Paper A `pa-19-ft-20261207-r35` on TOpAS `c03-001-107`; not Paper B, untouched |
| Ada | no Paper B process; cards 0–4 and 6 foreign-occupied, card 5 4,391 MiB used, card 7 6 MiB; no lease taken |
| TASL-2 / TASL-7 | no tmux server and no Paper B process; GPU 353 MiB / 0 % and 48 MiB / 0 %; no lease taken |
| deepthought2 | only the old `mem_sample_*` sessions; no Paper B process; both L40S busy with foreign work |

**No compute event was recorded** because this round submitted no job: the only remote work was
the already-recorded preflight `stage-20261210g`, and no intent/submitted pair applies. The journal
therefore needs no new ID for this round; the stable names to check next are
`tmux:hpo-ref-prod-20261210a` (ended, must not be reused) and any future remedy launch name.

## What happens next

1. **Coordinator:** take remedy A to the author (already in `AUTHOR.md` as the pending HPO-REF
   remedy item); publish the signed note and the release row after the author's row.
2. **Author:** sign the re-issued note after the coordinator's check; the signing instruction in the
   note now also removes the stale "draft"/"authorizes nothing" prose from the signed copy.
3. **Compute after signature:** launch exactly once with
   `--stage-dir /work/dwong/hpo_ref_stage_20261210/stage-20261210g`, `--note` the signed copy,
   `--jobs 8`, CPUs 0–23; report per batch; seal; independent review; then the single
   `d3_analysis analyse --hpo-ref` run. **Do not relaunch attempt 1 and do not reuse its stage.**
4. **Blocked / idle:** `compute/20261210-02` D.3c at its six prerequisites (report 166; the draft
   still hashes `588c7d6e…`); A4 item 9 waits for Local's runner and coordinator admission; Gemma
   attempt 3 waits behind HPO-REF and D.3c.
5. **Next round should check:** the author's remedy-A signature/publication, D.3c prerequisite
   commits, and A4 item 9 readiness.

**Decided alone:** fixed only the three review minors in documentation, left N1–N2 disclosed rather
than changing reviewed code/tests, kept the note unsigned, and did not run any further preflight or
production job because no author row exists.

Publication to `main` remains the coordinator's.
