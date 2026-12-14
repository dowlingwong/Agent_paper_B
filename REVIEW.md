# Tier-E review — M-1: prior attempts may bind an ancestor paper commit

**Reviewer statement.** I am an independent tier-E reviewer (`reviewer-m1`) for Paper B
compute task `compute/20261213-10` (D.3c engineering smoke). I did not write, edit, or
generate the change under review. I worked only in the detached review checkout
`/Users/wongdowling/Documents/agent_paper_B-workers/compute/.wt-review-m1-1797218024`
and in throwaway scratch worktrees. I did not run remote hosts, take leases, or use the
network beyond the local git repository. I did not modify any file under review.

**Target.** Commit `2bd42a462cd403fefda8a207b80099e4f7bbecdb` ("compute/20261213-10: M-1
prior attempts may bind an ancestor paper commit") on branch
`compute-20261214-10-launch-fixture`; base `8b7ba65f383da9d1184b682ae820b417cdfad346`.
The detached checkout was verified at the target with a clean working tree before review.

## Verdict

**ACCEPT WITH MINORS**

No blocking issues. The M-1 code is minimal, correct, and fail-closed. The three required
regression behaviours (ancestor PASS, non-ancestor STOP, missing-field STOP) are present
and I confirmed they fail against the base driver. The minors are test-coverage and
error-message precision notes, not correctness defects.

## Blocking issues

None.

## Scope confirmation

`git show --stat 2bd42a462…` and `git diff --name-status 8b7ba65f3..HEAD` show exactly two
changed files, and `git diff --numstat` shows a small change:

```
12	4	r1/c3/d3c_smoke.py
57	5	r1/tests/test_d3c_smoke.py
2 files changed, 69 insertions(+), 9 deletions(-)
```

Pinned research files: `runtime.paper_file_pins` covers
`r1/c3/d3c_smoke.py`, `r1/c3/d3c_control.py`, `r1/c3/d3c_runner.py`; only
`r1/c3/d3c_smoke.py` changed. `SMOKE_REQUIRED_PINS` (arms_frozen_record, analysis,
a2_constants, a3_model, a5_model, sidecar, worker_runtime, dataset, start_code) does not
contain the driver, and `git diff --name-status e277cf48d..HEAD` also shows only the
driver and its test. So `r1/c3/d3c_smoke.py` is the only pinned research file involved.
The test file is not itself a launch/runtime pin.

## M-1 code checklist (`_validate_prior_attempts`, `r1/c3/d3c_smoke.py`)

| Requirement | Location | Result |
|---|---|---|
| Exact row key set includes `paper_commit` | line 680 | PASS |
| 40-hex commit format check | line 685, `COMMIT.fullmatch(str(...))` | PASS (lowercase `[0-9a-f]{40}`, anchored) |
| Ancestor check uses `_git_ancestor` | lines 690–696 | PASS |
| STOP terminal `paper_commit` compared to row commit | line 731 | PASS |
| Smoke-summary `launch.paper_commit` compared to row commit | line 754 | PASS |
| Per-campaign `run.json` `paper_commit` compared to row commit | line 800 | PASS |
| Pins still equal to launch spec | lines 733, 755, 801 | PASS (unchanged) |
| Harness commit still equal | lines 732, 754, 800 | PASS (unchanged) |
| Hardware host/GPU model still equal | lines 686–688, 761–767, 782–783, 806–808 | PASS (unchanged) |
| Failure message for non-ancestor is precise | line 696 | PASS |
| No fail-open path | see probe below | PASS |

The shape check short-circuits on the exact key-set mismatch before `row["paper_commit"]`
is dereferenced, so a missing field raises the intended `SmokeStop` ("incomplete…"), not
`KeyError`. A malformed or wrong-typed value fails `COMMIT.fullmatch`, an unknown 40-hex
value fails `git merge-base --is-ancestor` (exit 128 → `CalledProcessError` → `SmokeStop`),
and a real non-ancestor fails it with exit 1 (→ `SmokeStop`). I verified all of these
dynamically against the HEAD driver:

```
row == launch commit               -> ACCEPT
real ancestor                      -> ACCEPT
non-ancestor (child of HEAD)       -> STOP: a prior-attempts receipt paper commit is not an ancestor of the launch commit
unknown 40-hex commit              -> STOP: a prior-attempts receipt paper commit is not an ancestor of the launch commit
uppercase ancestor commit          -> STOP: a prior-attempts receipt row is incomplete, aliases the current root, or changes hardware class
malformed commit (non-hex)         -> STOP: a prior-attempts receipt row is incomplete, aliases the current root, or changes hardware class
missing paper_commit field         -> STOP: a prior-attempts receipt row is incomplete, aliases the current root, or changes hardware class
paper_commit wrong type (int)      -> STOP: a prior-attempts receipt row is incomplete, aliases the current root, or changes hardware class
```

I also exercised the two comparison sites that the new unit tests do not distinguish with
an ancestor commit (I built the sealed prior roots by hand, using real `git rev-parse
HEAD~1`):

```
A) ancestor + completed campaign/run.json -> ACCEPT
B) ancestor + smoke-summary              -> ACCEPT
```

## Interaction and correctness analysis

- **Different trees / different commits.** `_git_ancestor` uses `git merge-base
  --is-ancestor`, which is purely commit-graph reachability and ignores tree contents. That
  is the correct semantics for M-1: the prior commit's tree legitimately differs because
  the driver changed. In the live path `repo = Path(__file__).resolve().parents[2]` is the
  same checkout that `_validate_live_checkout(repo, spec)` later requires to be detached at
  `spec.paper_commit`, so the ancestry check and the live-checkout check operate on the
  same repository.
- **Pins across the ancestor chain.** `SMOKE_REQUIRED_PINS` are artifact digests, not a
  driver pin, and only `r1/c3/d3c_smoke.py` changed between `e277cf48` and the launch
  commit. The attempt-time `pins` recorded in the sealed terminal/run records therefore
  still compare equal to the launch spec's pins, which is exactly why M-1 is sufficient for
  launch-04.
- **Can a row bind an arbitrary ancestor whose pins differ?** The row's commit is only
  checked for ancestry; the validator does not re-derive the ancestor commit's tree and
  compare its file hashes to the row. It compares the sealed record's self-reported `pins`
  to the launch spec. That is a residual trust assumption in the coordinator-pinned
  prior-attempts receipt (whose SHA-256 is bound in the launch binding), not a new
  fail-open path: a fabricated row changes the pinned receipt hash. For the actual
  `e277cf48..2bd42a4` chain no pinned artifact changed.
- **`_git_ancestor` robustness.** An unknown/missing commit is a `CalledProcessError`,
  which `_git_ancestor` converts to `SmokeStop` (verified above). It does not catch
  `OSError`/`FileNotFoundError` (e.g. `git` absent), which would propagate as a crash
  rather than `SmokeStop`; that is fail-closed, not fail-open.
- **Real ancestry in tests.** The ancestor test uses `git rev-parse HEAD~1` and the
  non-ancestor test creates a real child commit with `git commit-tree`; neither
  monkeypatches `_git_ancestor` or `subprocess`. The real `git merge-base` path runs.
- **Shallow checkouts (operational note).** Because the check needs the prior commit
  objects, a shallow launch checkout would STOP "not an ancestor". This is fail-closed, but
  launch-04 must be run from a checkout with the prior history (the normal worktree has it;
  `e277cf48` is an ancestor of `2bd42a4`).

## Tests

Exact commands and results (desk run, macOS; one platform skip expected):

```
$ cd /Users/wongdowling/Documents/agent_paper_B-workers/compute/.wt-review-m1-1797218024 && \
  AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/compute/.harness-9bb-clone \
  PYTHONDONTWRITEBYTECODE=1 .../.venv/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py
46 passed, 1 skipped in 25.53s

$ … pytest -q -p no:cacheprovider -rs r1/tests/test_d3c_smoke.py
SKIPPED [1] r1/tests/test_d3c_smoke.py:1121: Linux process metadata only
46 passed, 1 skipped in 23.93s

$ … pytest -q -p no:cacheprovider -rfE -k prior_attempt r1/tests/test_d3c_smoke.py
4 passed, 43 deselected in 2.73s

$ … pytest -q -p no:cacheprovider -rfE -k "ancestor or requires_its_paper_commit" r1/tests/test_d3c_smoke.py
3 passed, 44 deselected in 1.18s
```

The `-k prior_attempt` set is the four tests
`test_prior_attempts_receipt_must_cover_every_earlier_attempt` plus the three new tests.

**Negative control.** In a throwaway worktree at the base commit `8b7ba65f3`, with only the
new test file copied in, the three new tests fail against the old driver:

```
$ … pytest -q -p no:cacheprovider -rfE -k "ancestor or requires_its_paper_commit" r1/tests/test_d3c_smoke.py
FAILED test_prior_attempt_paper_commit_may_be_an_ancestor
FAILED test_prior_attempt_paper_commit_must_be_an_ancestor
FAILED test_prior_attempt_each_row_requires_its_paper_commit
3 failed, 44 deselected in 1.57s
```

The ancestor test fails on old code (the old equality to `spec.paper_commit` rejects
`HEAD~1`), the non-ancestor test fails on the old generic message, and the missing-field
test fails because the old key set did not require `paper_commit` (`DID NOT RAISE`). This
confirms the three tests actually pin the M-1 behaviour. The worktree was removed
afterward.

**Helper changes.** `_prior_attempt` now writes `paper_commit` into the receipt row and
`run.json`, defaulting to `spec.paper_commit`; `_early_stop` gains an optional
`paper_commit` defaulting to `spec.paper_commit`. Existing callers are unchanged in
behaviour, the one hand-built receipt at line 978 was updated to include the field, and
all 46 focused tests pass. No existing test was weakened.

## Minors (non-blocking)

1. **Ancestor coverage is partial at the two secondary comparison sites.** The new
   ancestor-PASS test uses a `STOP.json` terminal and no completed campaigns, so it
   distinguishes only line 731. The `smoke-summary.json` `launch.paper_commit` (line 754)
   and per-campaign `run.json` (line 800) changes are identical one-token changes and I
   confirmed both ACCEPT dynamically, but no committed test would catch a regression at
   those two lines under an ancestor commit. Adding one ancestor case with one completed
   campaign (and optionally a summary terminal) would lock them down.
2. **Shape/malformed failures use the generic row message.** Missing, malformed, uppercase
   or wrong-typed `paper_commit` all report "…incomplete, aliases the current root, or
   changes hardware class"; only the non-ancestor case names `paper_commit`. A dedicated
   "malformed paper commit" message would be more precise. Uppercase 40-hex is rejected
   because `COMMIT` is lowercase-only, consistent with the rest of the driver.
3. **Residual trust / no tree re-derivation.** Ancestry proves the declared commit is in
   history, not that the sealed attempt ran at that tree; pins are record-attested. This is
   acceptable given the pinned receipt, but worth stating as the trust boundary.
4. **`_git_ancestor` catches only `CalledProcessError`.** A missing `git` binary raises
   `FileNotFoundError` (crash, not `SmokeStop`). Fail-closed, minor.
5. **No cross-row commit ordering.** Each row's commit only has to be an ancestor of the
   launch commit; a later attempt row could name an older ancestor than an earlier row.
   M-1 does not require monotonicity, so this is an observation, not a defect.
6. **Test hygiene.** `_synthetic_non_ancestor_commit` leaves a dangling commit object in the
   repo each run and relies on pytest's cwd being the repo root (the existing `_world`
   fixture has the same cwd dependency). Harmless in this desk run.

## Hashes

Reviewed files at HEAD (`git rev-parse HEAD` = `2bd42a462cd403fefda8a207b80099e4f7bbecdb`,
tree `33efee4c7ead05cd437061557caa88640725608f`):

```
83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d  r1/c3/d3c_smoke.py
268c36cea417bd48127ceb0d8a816d340d1c0fbff6f43aa24afb24152c5b9d2b  r1/tests/test_d3c_smoke.py
```

`83d68cce…` matches the expected new driver SHA-256. Git blob hashes:
`8bf8daafeb531bdc9bef4e00ac13a95ab0d47bdb` (driver) and
`fd0139bb62aed5d1c21e4fe5808fa8bfbeac8332` (tests). For context, the driver SHA-256 was
`101d4bb386115c7f1599156e224a4195fca717088d69ae1cf00062f810a1b241` at base `8b7ba65f3` and
`d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4` at `e277cf48d`.

## What I could not verify

- I did not run the full repository test suite (per instruction); only
  `r1/tests/test_d3c_smoke.py` was run.
- I did not run a live smoke, touch remote hosts, acquire leases, start a sidecar, or use
  the network. The review is desk-only.
- I did not inspect the real launch-04 prior-attempts receipt/addendum or the signed
  binding, so I could not confirm that the three real rows will carry `e277cf48` and
  attempt-time pins. The code path is correct for that case, but the artifact must be
  regenerated with the new required `paper_commit` field; existing v1 receipts without it
  are refused by design.
- I did not verify the coordinator's signing chain for the launch binding/addendum.
- One focused test is skipped on this platform ("Linux process metadata only"); I did not
  investigate that pre-existing skip.
- I did not push any branch.

## Review artifact

This file is committed on a new branch `review-20261214-m1` created from the target commit
in the review checkout. The reviewed source commits are unchanged; only `REVIEW.md` is
added.
