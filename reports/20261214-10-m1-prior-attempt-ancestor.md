# `compute/20261213-10` — M-1: a prior attempt may bind an ancestor paper commit (delivered for tier-E)

**Task.** `compute/20261213-10`, coordinator card of 14 Dec ~03:55 (`origin/coord/coordinator`
`e65f02a7`), implementing the tier-E review `5ec5761d` of the D.3c option-A launch-fixture fix.
**Status: M-1 code and regression tests delivered; independent review ACCEPT WITH MINORS; focused and
matched suites pass on TASL-2 with zero skips in every focused lane and no new FAILED/ERROR id.
No lease, GPU, model load, sidecar start, campaign or protected read; no attempt 4.**

**Base SHAs when this delivery started.** `origin/main` `bb5dcae4f77737910220f6eeb1889c1a1280a5f9`;
`origin/coord/coordinator` `e65f02a7352c5e1bf54c153276eb26b985b917e7`; `origin/coord/compute`
`dbb44baa7108a7377d669d60d2d0dea90ef18c28`. Branch base `8b7ba65f383da9d1184b682ae820b417cdfad346`
(the option-A delivery); the M-1 commit is `2bd42a462cd403fefda8a207b80099e4f7bbecdb`.

**Next action stated before the work.** Fix `_validate_prior_attempts` on the same branch so each
prior-attempts row carries its own `paper_commit`, require it to be an ancestor of the launch commit,
add ancestor-PASS / non-ancestor-STOP / missing-field-STOP regression tests, re-run the focused and
matched suites on TASL-2 with zero skips, then STOP and report for the coordinator's tier-E diff check
and M-2 supersession. No lease, GPU, model or campaign.

## Result (five lines)

- **M-1 PASS.** `_validate_prior_attempts` now requires `paper_commit` in every row, checks it is a
  lowercase 40-hex commit, and requires it to be an ancestor of `spec.paper_commit` through the
  existing `_git_ancestor` (`git merge-base --is-ancestor`). The committed terminal STOP, the
  smoke-summary launch block and every completed campaign `run.json` are now compared with the
  **row's** commit, not the launch commit; pins, harness commit and worker hardware stay equal.
- **Three regression tests.** Ancestor PASS, real non-ancestor STOP (a child commit of the tested
  tip), and missing-field STOP. The independent reviewer confirmed all three fail against the base
  driver, so they pin the behaviour rather than restating it.
- **Focused lanes on TASL-2: zero skips.** `fixture-static` 5, `fixture-launch` 1, `feature-bytes`
  18, `audit-readiness` 12, `smoke-driver` 47, `noise-floor` 2, `t0-identity` 2; total 87 passed,
  0 failed, 0 skipped.
- **Matched full suite on TASL-2 (base then tip): 0 new FAILED/ERROR ids.** Base `8d7b1a3e`
  59 failed / 6 errors / 5,958 passed / 145 skipped; tip `2bd42a462` 58 failed / 6 errors /
  6,365 passed / 138 skipped; `new_failure_error_ids` is `[]`.
- **Review: ACCEPT WITH MINORS** (`review-20261214-m1` @
  `250211e4530f6f7719c8ac41bd0d4ac4c2afad84`; `REVIEW.md` sha256
  `cabe75b42e56975629b149e01f15b17ed7e391d36413881ac9d20b6dbe35e030`); no blocking issue.
  Minors are test-coverage/error-message notes, listed under Review and next.

## What changed

| File | Change |
|---|---|
| `r1/c3/d3c_smoke.py` | +12/−4: `paper_commit` added to the exact prior-attempt row key set; `COMMIT.fullmatch` format check; ancestor check with a precise STOP; the three terminal/run `paper_commit` comparisons changed from `spec.paper_commit` to `row["paper_commit"]`. |
| `r1/tests/test_d3c_smoke.py` | +57/−5: `_prior_attempt` and `_early_stop` accept the row's commit; three new tests (ancestor PASS, non-ancestor STOP, missing field STOP); the one hand-built summary receipt carries the new field. |

Only `r1/c3/d3c_smoke.py` is a pinned research file in this diff; `r1/tests/test_d3c_smoke.py` is not
a launch/runtime pin. `d3c_control.py`, `d3c_runner.py`, the harness and all other pinned artifacts are
unchanged. `git diff --check` is clean.

Why this is sufficient for launch-04: launch-01..03 ran on `e277cf48` while launch-04 runs on a
descendant that changes only the driver and its test. The driver is not in `spec.pins`
(`SMOKE_REQUIRED_PINS` are artifact digests), so the sealed attempts' `pins` still equal the launch
spec; ancestry, not tree equality, is the right prior-attempt relation. The prior-attempts receipt is
itself bound by sha256 in the launch binding.

## Tests

### Desk (macOS; `compute/.venv`, Python 3.12.8; harness root `.harness-9bb-clone`)

| Lane | Result |
|---|---|
| `r1/tests/test_d3c_smoke.py` | 46 passed, 1 skipped (pre-existing Linux-only `/proc` test) |
| `-k prior_attempt` | 4 passed |
| new three (`-k "ancestor or requires_its_paper_commit"`) | 3 passed |

### TASL-2 (Python 3.12.16, NumPy 2.4.4, harness `100dd560`, static harness `0af0a49c`)

Focused lanes — every lane zero skipped:

| Lane | Result |
|---|---|
| `test_d3c_fixed_smoke_fixture.py` (static harness) | 5 passed, 0 skipped |
| `test_d3c_per_call_integration.py` (launch harness) | 1 passed, 0 skipped |
| `test_d3c_c4_features.py` | 18 passed, 0 skipped |
| `test_d3c_audit.py` | 12 passed, 0 skipped |
| `test_d3c_smoke.py` | 47 passed, 0 skipped |
| `tests/trackg/test_trackg_noise_floor.py` (2 selected) | 2 passed, 0 skipped |
| `tests/trackg/test_trackg_t0_identity.py` (2 selected) | 2 passed, 0 skipped |

Matched full suite (`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors
r1/tests`; base `8d7b1a3e` then tip `2bd42a462`, same interpreter, harness and environment):

| Run | Failed | Errors | Passed | Skipped | New FAILED/ERROR ids |
|---|---:|---:|---:|---:|---|
| base `8d7b1a3e` | 59 | 6 | 5,958 | 145 | — |
| tip `2bd42a462` | 58 | 6 | 6,365 | 138 | **none** |

`suite/compare.json` is the machine-readable receipt; `new_failure_error_ids` is `[]`. The tip
interpreter was `/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python3`
(Python 3.12.16, NumPy 2.4.4) on TASL-2; the exact command was
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`.

## Evidence

| Item | Value |
|---|---|
| Code branch | `compute-20261214-10-launch-fixture` @ `2bd42a462cd403fefda8a207b80099e4f7bbecdb` (pushed) |
| Base | `8b7ba65f383da9d1184b682ae820b417cdfad346` |
| Tree | `33efee4c7ead05cd437061557caa88640725608f` |
| New driver sha256 | `83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d` |
| Previous driver sha256 | `101d4bb386115c7f1599156e224a4195fca717088d69ae1cf00062f810a1b241` |
| New test-file sha256 | `268c36cea417bd48127ceb0d8a816d340d1c0fbff6f43aa24afb24152c5b9d2b` |
| Review branch / tip | `review-20261214-m1` @ `250211e4530f6f7719c8ac41bd0d4ac4c2afad84` (pushed) |
| `REVIEW.md` sha256 | `cabe75b42e56975629b149e01f15b17ed7e391d36413881ac9d20b6dbe35e030` |
| Verdict | **ACCEPT WITH MINORS** (independent; no blocking issue) |
| Evidence directory | `reports/20261214-10-m1-prior-attempt-ancestor/evidence/` on `coord/compute` |
| Evidence seal | `SHA256SUMS` sha256 `d422d9cdf2a36c9bcf0171aebca43cd2808918d6d0a274d5366f34719f9a14e8` (51,091 entries; subset seal verifies with `sha256sum -c`) |
| Remote root | `/home/dowling/r1_tracks/d3c_launch_fixture_m1_20261214c` on TASL-2; its `SHA256SUMS` re-hashed `d422d9cd…`; `DONE` `2026-12-14T03:27:56Z` |
| Remote run root | `/home/dowling/r1_tracks/d3c_launch_fixture_m1_20261214c` on TASL-2 |
| Remote-name / journal | `d3c-launchfixture-m1-20261214c`; intent then submitted recorded before launch |
| Remote launcher sha256 | `8cdfb5d95f2e29f85a58450bd0e220941ce48ce13a182e04a3cdc4238b665fb8` |

## Pins for addendum E (launch-04)

- `driver_sha256` → `83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d`.
- The only changed `paper_file_pins` entry is `r1/c3/d3c_smoke.py`; the pin-map digest therefore
  changes again from `f98967b8a3f060578eb8938b6da4ffdfec3958521a6e0ecfff3e43fda9fb24ec`
  (option A) to the value the launch-04 runtime will carry.
- `d3c_prior_attempts/v4` must add `paper_commit: e277cf48dbfa0ea811329f457e19ee3ff13c19b7` to
  each of the launch-01..03 rows. Old v1 receipts without the field are refused by design.
- The coordinator's M-2 supersession of the signed-note `d3c_smoke.py` pin
  (`d44cb10f…` → the final hash) is still required before addendum E; the final driver hash after
  any further accepted change will supersede `83d68cce…` in the same way.

## Review and next

Independent review (fresh agent, did not write the change) is **ACCEPT WITH MINORS, no blocking
issue**. It confirmed: the two-file minimal diff; the exact row key set and format check; the real
`_git_ancestor` path; the three row-based comparisons; pins/harness/hardware still enforced; and no
fail-open path for missing, malformed, uppercase, wrong-typed, unknown or non-ancestor commits. It
also built sealed ancestor roots by hand and confirmed the smoke-summary and per-campaign `run.json`
paths accept. Negative control against base `8b7ba65f` failed all three new tests.

Minors, all non-blocking:

1. The committed ancestor-PASS test covers only the `STOP.json` branch; the summary and `run.json`
   comparisons are verified dynamically but not pinned by a committed test. A later change adding
   one ancestor case with a completed campaign would close this.
2. Missing/malformed `paper_commit` reuses the generic row-shape message; only the non-ancestor case
   names the field.
3. Ancestry proves graph position, not that the sealed attempt ran at that tree; the pinned
   prior-attempts receipt (bound in the launch binding) is the trust anchor.
4. `_git_ancestor` converts `CalledProcessError` to `SmokeStop` but not `FileNotFoundError` (a
   missing `git` binary would crash rather than STOP; fail-closed).
5. No cross-row commit ordering is required.

No code change was made for the minors: the card requires a minimal diff, the matched suite would
have to be rerun, and none is a correctness defect.

**Next:** coordinator tier-E diff check of `2bd42a462`, then the M-2 signed-note pin supersession.
After that, on the coordinator's go: launch-04 prior-attempts-v4 (with commits), runtime-04, launch-04,
addendum E with the new review commit, Gate A, Gate B and a fresh TASL-7 proposer attestation. No
lease, GPU, model or proposer before then; no attempt 4 and no resume of launch-03.

## Decided alone

Kept the fix on the existing delivery branch and in the existing driver (the card says "on the same
branch", and the note's minimal-diff rule); used a real `git commit-tree` child for the
non-ancestor regression so the test exercises real `git merge-base` rather than a monkeypatch;
carried the row's commit into `run.json` as well as the terminal records because the per-campaign
check is the same identity invariant; ran the remote suites from a fresh clone of the pushed branch
on TASL-2 with no lease or GPU.

## Idle, running elsewhere and blocked

- **Finished this round:** the M-1 code, tests, independent review and the TASL-2 focused + matched
  suites. Journal entries `intent` then `submitted` for `d3c-launchfixture-m1-20261214c`; the remote
  root is sealed when the run writes `DONE`.
- **Pool watch (read-only, deepthought):** at 03:12Z the ETP pool again advertises NEMO2 GPUs —
  `g4401.nemo.privat` 5 × H200 (1 + 4 slots `Unclaimed`), `g4402.nemo.privat` 1 × H200 (`Drained`),
  `g3526` 4 × L40S (`Drained`), `g3606`/`g3609`/`g3612` L40S `Unclaimed`, and deepthought2 1 × L40S
  `Unclaimed`. `condor_q` shows 0 `dwong` jobs and 1 running job for another user. No request was
  edited and nothing was launched; this is reported because the standing card asks for NEMO2 GPUs
  when they return.
- **Ada (read-only, 03:12Z):** cards 4, 5 and 6 are empty (5 MiB used of 49,140 MiB), so the budget
  pilot's P1 condition ("two cards with no foreign process") is satisfiable at that instant. Not
  used; `compute/20261213-13` still follows the D.3c launch work in the queue.
- **TASL-7:** free (48 MiB used, no tmux); no proposer or model was started.
- **Blocked:** launch-04 waits on the coordinator's tier-E ACCEPT of M-1 and the M-2 supersession;
  `compute/20261213-13` waits for its declared slot after the D.3c launch work and the pilot
  declaration/pins. No other runnable card was on `origin/coord/coordinator` at `e65f02a7`.
- **Next round should check:** `origin/coord/coordinator` for the M-1 ACCEPT, the M-2 supersession and
  any launch-04 card/addendum; then the standing pool watch and the budget-pilot readiness card when
  it becomes first in order.
