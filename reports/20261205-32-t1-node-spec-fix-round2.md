# Compute task `compute/20261205-01` round 2 — B1/M1/M2 fixed; independent re-review pending

**Task ID.** `compute/20261205-01` round 2 (R1-T1-FIX-ROUTE; re-routed from `local/20261205-01`; FIRST priority).
**Base SHA.** `origin/main` `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`; queue `origin/coord/coordinator`
`871cf45b0` (no new card after the 19:40 review).
**Deliverable branch.** `compute-20261205-01-t1-node-spec-fix`, tip
`c538edc4d76852a930abfed9549ee3b00edc61a3`; code commit `a481d13c239b778ece63e638fc24a8195c9aaca2` on
`4694361e6`/`96c50f3c`.

**Next action stated before the work.** Take `compute/20261205-01` round 2 first (fix the review's B1/M1/M2, take
m1/m3), push the new tip, report; then the `compute/20261205-02` capture follow-up. Kit c1/G.1b and the takeover
conditionals remain closed.

## Result

Round 2 changes only the review's findings. The canonical-digest code fix is unchanged in substance.

- **B1 (blocking) fixed.** `r1/tests/test_t1_g5_addendum.py::test_release_routes_mlgym_to_primary_and_1gc_to_own_output`
  now monkeypatches `AS.node_spec_preflight` with a recording fake and asserts the exact calls: the base roster, then
  each addendum node, all **before** the first `derive()`. It passes at the candidate and fails at the base only
  because the base has no preflight (expected new-behavior difference). Every test file that imports `g5_assemble` was
  run.
- **M1 fixed.** `docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` is restored **byte-identical** to
  the signed bytes `sha256 13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96`; it is not in the
  candidate diff. The correction, corrected command, pin table and the m4 preflight snippet are in the separate
  `docs/r1/reports/t1_node_spec_fix_20261205/RELEASE_DELTA.md`.
- **M2 fixed.** `RECORD.md` now states that **two pins change** — the executable-diff base
  (`a70c8872…` → `a481d13c…`) and the C15 candidate-code manifest (`8f36c16d…` → `ba44d787…`) — and that under
  R1-T1-FIX-ROUTE they go to the author in one short confirmation with the revised C15 SPEC re-authorization. The
  signed cell text does not change.
- **m1 taken.** `node_metric(..., raw=, rc=)` keeps the `git show` return code; `node_spec_preflight` passes both, so
  a failed fetch STOPs as missing rather than as an empty blob. A preflight missing-spec test was added.
- **m3 taken.** A new test drives `_derive_runs` with a bad **addendum** spec and asserts the STOP happens before
  `SE.SealedTree`/`derive` (the eight-node property).
- m2/n1–n4 were not taken: m2 is unreachable today (only caller supplies the full roster), and the nits are
  fail-closed and tied to the pinned blob.

## Tests (this worktree; base `96c50f3c`)

| Check | Candidate `c538edc4d` | Base `96c50f3c` |
|---|---|---|
| `test_t1_node_spec_canonical.py` (new, 9 tests) | **9 passed** | 8 failed, 1 passed (expected: new behavior) |
| `test_t1_g5_addendum.py` | **36 passed** | 1 failed, 35 passed (the B1 test; expected) |
| `test_t1_g5_seal.py` + `test_t1_g5_tasl.py` + `test_t1_g5_p11.py` | 25 failed, 255 passed, 2 skipped | same 25 failed, 255 passed, 2 skipped |
| `test_c3_release.py` | 1 failed, 56 passed | same 1 failed, 56 passed |
| `test_t1_features.py` | 9 failed, 21 passed, 1 skipped | same 9 failed, 21 passed, 1 skipped |

Base-vs-candidate failure-ID comparison over the four failure-bearing files: **35 common IDs, 0 only at the
candidate, 0 only at the base**. The 25 seal/tasl failures are the known macOS `tar`/`/home/dowling` environment
failures; the c3 one is the known real-PLAN author-row failure. No assertion was relaxed.

## Review verdict

The previous independent tier-E review (`docs/r1/reviews/T1_NODE_SPEC_FIX_REVIEW_20261205.md` @ `8732b643`) was
**NOT ACCEPTED @ 4694361e6** (B1/M1/M2, m1/m3 worth taking). Round 2 is **not self-reviewed**; it awaits the
delta re-check of the same reviewer and the coordinator's full suite at the new tip.

## Hashes that matter

| Item | Value |
|---|---|
| Code commit | `a481d13c239b778ece63e638fc24a8195c9aaca2` |
| Branch tip | `c538edc4d76852a930abfed9549ee3b00edc61a3` |
| `sweep2/t1_tasl/g5_assemble.py` | `79fc97d48ea8e67cd77052a94e0a64cd0a51a1d79f6cb70489a798b23d0f3ff7` |
| C15 candidate-code manifest (`candidate-code.sha256`) | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| Signed package (unchanged) | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| `RECORD.md` | `9e43d95406a00b2093d7a43dbc7687a56f499cc4bdb1e138dfdea2a65bcc0726` |
| `RELEASE_DELTA.md` | `6de07fff17fa5a3ba09a714efd1b6f0e4373a73147438de6d352af65dde2a5c3` |
| `MANIFEST.sha256` | `5c85a82619b3ade31cccb1ad6c6cb8bb1fe743cb45b6add93268d1d1457c2937` |

`candidate-code.sha256` verifies 7/7 at the tip; `MANIFEST.sha256` verifies 3/3.

## What happens next

1. Coordinator: delta re-review of `c538edc4d` by the same independent tier-E reviewer, then the full `r1/tests`
   suite base vs merge. On acceptance, publish.
2. Then, in order: the revised C15 synthetic-lane re-coverage and its independent coverage review; the author's one
   short confirmation of the two pins and the revised C15 SPEC; rerun the authorised train/dev release in a fresh
   private directory. Do not resume `t1-traindev-release-20261204-3b6abfb0`; do not edit the signed package.
3. `compute/20261205-02` (Paper C A/A) is running; its capture follow-up (force-add `captures/driver.log` and
   `captures/preflight.out`, independent review) is next and is reported separately.
4. T1 release remains blocked on the `-01` review; no TASL-2 job started this round.

**Decided alone.** To keep the candidate code commit separate from the record commit; to add the `_derive_runs`
addendum-ordering test rather than only the mocked B1 fake; to bind `RELEASE_DELTA.md` in `MANIFEST.sha256`; to leave
m2 and the nits (fail-closed, unreachable or pinned-blob-only) unchanged. No assertion relaxed, no sealed byte read,
no signed file changed, no scheduler request, nothing deleted.

**Branch.** `coord-compute-report-20261205-32`; this report is its tip.
