# C1 unit 5 independent tier-E review R7 — 10 December 2026

## Reviewed scope and evidence

- Exact candidate tip: `d23cbb2a1a906af4f5e5b4b9fbff27365536e062` (`local-20261210-02-c1-unit5`).
- Exact comparison base: `f09d73f19b1470de4467d15b4cf90609a0993201` (`origin/main`).
- R6 accepted tip: `987b3a09354926c3d57e19a11ce6f3884daf6ca5`.
- The R7 candidate commit `d23cbb2a1a906af4f5e5b4b9fbff27365536e062` has exactly one parent, `987b3a09354926c3d57e19a11ce6f3884daf6ca5`.
- Full base-to-tip delta: only two added files, `r1/c3/c1_rates.py` (1,381 lines) and `r1/tests/test_c3_c1_rates.py` (985 lines), 2,366 insertions total. Both complete files were reviewed from a worktree verified byte-identical to the candidate tip.
- R6-to-R7 delta: only `r1/tests/test_c3_c1_rates.py`, 12 insertions and no deletions. No production or other file changed.
- Reviewed file sha256s at the candidate tip:
  - `r1/c3/c1_rates.py`: `9ca9dc66b62d57d24099f1e5dd410045f72b133e53812a9182805a954289acaf` — identical to the R6-reviewed production file.
  - `r1/tests/test_c3_c1_rates.py`: `1403a58520dc41273bff0325e50b20358c71f353f38953d9437c7d528f385bc0`.
- The frozen amendment sha256 was rechecked as `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`, matching the production binding.
- `git diff --check` passes for both the full base-to-tip diff and the R6-to-R7 diff. The exact base is an ancestor of the candidate tip.

Read the task card, `canon/README.md`, `canon/agents/local_worker/SOUL.md`, the frozen post-freeze amendment, the R6 review, the complete candidate files and the exact R7 diff. No candidate code was edited. No credential, real label, evaluation, sealed-outcome or ledger evidence file was opened. No SSH or job submission was used.

## R6 minor disposition

**MINOR T1 — no direct regression forcing the defensive canonical/presence mismatch branch: RESOLVED.**

The new `test_t0_release_state_refuses_canonical_presence_mismatch` (`r1/tests/test_c3_c1_rates.py:501-510`) directly forces the intended defensive path:

1. It constructs a synthetic, structurally valid PLAN §10 author table and asserts that the real `release.author_rows` returns exactly one canonical `R1-S2-LABELS-TEST-RELEASE` candidate.
2. It monkeypatches only the committed-PLAN source and `_release_row_presence`; the presence scanner is forced to zero while the canonical candidate remains present.
3. It makes `release.release_row` fail if called, then requires `C1Refusal` matching `canonical/presence mismatch`.

Tracing `_t0_test_release_state` (`r1/c3/c1_rates.py:1227-1235`) shows that this fixture reaches `presence == 0` with a non-empty `candidates` list and therefore executes the explicit `_refuse(...)` at lines 1233-1234. If that defensive branch were removed or bypassed, the function would return `absent` and the regression would fail. The test therefore protects the exact invariant identified in R6; it is not merely an adjacent malformed-row case.

## Other static checks

- Confirmed that no production code changed after R6: the only R6-to-tip path is the test file, and `r1/c3/c1_rates.py` is byte-identical with the same sha256 as R6.
- Rechecked the previously reviewed release-authority behavior: the conservative whole-PLAN presence scan and the canonical parser are both consulted before an `absent` result; malformed, duplicate, non-unique or otherwise invalid present rows still refuse rather than falling back.
- Rechecked the candidate's label-free chain-check boundary, full/partial release guards, rate denominators and exclusions, record-bias chain eligibility, wasted-run accounting, node-stratified bootstrap and zero-denominator coverage, synthetic end-to-end path and write-once outputs. No new issue was found.
- Confirmed unit 3 (`r1/c3/descriptive_rows.py`) and unit 4 (`r1/c3/dispersion_estimate.py`) remain absent: neither path exists in the candidate tree, and `git log --all --full-history` finds no path history for either. The frozen amendment A§13 still marks the unit 3, unit 4 and unit 5 sha256 fields pending. Under A§12 item 22, units 3-5 require an author CONFIRM-type row binding each final sha256 before the test release row, or the unbound item must be listed as an omission.

## Findings by severity

No blocking or minor finding remains in the R7 delta. R6 MINOR T1 is resolved by the direct regression described above. This is a static review conclusion only; it is not final acceptance of the candidate tip.

## Tests not run and acceptance condition

No pytest invocation, focused test, full suite or other test suite was run in R7. The serial full-suite job `bash-143eab21331c4cfc` was left untouched and was not duplicated or polled. R6's focused result of 72 passed applies to parent `987b3a093`, not to the final tip `d23cbb2a1`, and is not represented here as R7 execution evidence.

Final acceptance remains conditional on a matched full `r1/tests` base-versus-tip result for `d23cbb2a1a906af4f5e5b4b9fbff27365536e062` showing zero new failures. The author CONFIRM-type binding of the final unit-5 sha256 (and the unit 3/4 binding-or-omission disposition) remains a separate pre-test-release procedural requirement under A§12 item 22.

R7 INITIAL VERDICT: PENDING FULL SUITE

## Final addendum — matched full-suite condition met (10 December 2026)

The coordinator subsequently completed the required serial matched full-suite comparison. This addendum verifies that evidence and supersedes the initial pending verdict; the reviewer did not run any suite.

- Base: `f09d73f19b1470de4467d15b4cf90609a0993201`; log `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/p0-suite-20261210-r2/base-full.log`, sha256 `b3b4e5b542b5855db573d66f632870f1e2125df8053f9e71e50708ec1ce79937`.
- Candidate: `d23cbb2a1a906af4f5e5b4b9fbff27365536e062`; log `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/p0-suite-20261210-r2/c1-full.log`, sha256 `721d63e9d79d2dcc4f1b0ee2ffe3263779a470b199afcd501ff0c2b107e7ee01`.
- The matched-run record reports identical conditions: Anaconda Python 3.11.5, LightGBM absent, fresh `TMPDIR`, `PYTHONDONTWRITEBYTECODE=1`, `COLUMNS=1000`, `-p no:cacheprovider`, and `--continue-on-collection-errors`. The logs corroborate Python 3.11/Anaconda tracebacks, LightGBM-absent errors and distinct fresh temporary directories (`/tmp/base-full-r2-20261210.fS13vN` and `/tmp/c1-full-r2-20261210.c4EIvy`).
- Base summary: **134 failed, 3807 passed, 196 skipped, 2 warnings, 185 errors in 476.78s**.
- Candidate summary: **134 failed, 3880 passed, 196 skipped, 2 warnings, 185 errors in 484.12s**.
- Both recorded exit codes are `1`, as expected with the unchanged baseline failures/errors.
- Independent parse of each short-test-summary section found 134 `FAILED` IDs plus 185 `ERROR` IDs: **319 unique IDs at base and 319 unique IDs at tip**, with no duplicate or malformed parsed IDs. The two ID sets are identical: **0 new, 0 missing**.
- Neither log contains a `FAILED` or `ERROR` ID for `r1/tests/test_c3_c1_rates.py`. The candidate has exactly 73 more passing tests and no change in failures, errors or skips, consistent with the complete C1 test file's 73 cases.

The matched full-suite condition in this review is therefore met at the exact candidate tip `d23cbb2a1a906af4f5e5b4b9fbff27365536e062`. No new finding was introduced by this evidence check. The author CONFIRM-type sha256 binding and the unit 3/4 binding-or-omission disposition remain separate pre-test-release procedural requirements under A§12 item 22; they do not alter this code-review acceptance. No pytest or other suite was run during this addendum review, and the concurrently running A4 suite was not read, polled or disturbed.

FINAL VERDICT: ACCEPTED
