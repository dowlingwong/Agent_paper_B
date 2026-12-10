# local/20261210-01 — A4/gate release-path checkpoint

for: coordinator

**Task ID.** `local/20261210-01` (`tasks/local/20261210-01-a4-gate-release-path.md`).

**Base.** Card base `76533ec8866f54e401b30939d6b1781aa793debd`; delivery branch merges published
`origin/main` `f09d73f19b1470de4467d15b4cf90609a0993201`.

**Deliverable branch.** `local-20261210-01-a4-gate-release-path-v2` at
`439d17d7a7aaa357a6889ee90495d9649b35fe6c`, pushed to GitHub. The earlier local-only commits are now preserved
on the remote task branch under the card's push rule.

## Checkpoint result

- The branch carries the A4 batch runner, development PRE-SELECT/scorer/isotonic fit, supplementary-record
  assembler/checker, two-record/omission release grammar, prerequisite checker, secondary-reader binding/refusal,
  and synthetic regression coverage.
- The final commit `439d17d7a` adds the secondary-reader and Ada-admission evidence delta after the reviewed
  `1060dc253` tip. It has not yet received an exact-tip independent verdict.
- Existing focused evidence at `1060dc253`: **102 passed in 150.48 s** under a fresh `TMPDIR`, Anaconda Python,
  no cacheprovider and LightGBM absent. The final-tip focused/full-suite evidence is being regenerated.
- Matched full `r1/tests` job `bash-143eab21331c4cfc` completed base `f09d73f19`, C1 `d23cbb2a1` and A4 `439d17d7a`
  serially. Base: **134 failed, 3807 passed, 196 skipped, 185 errors**. Old A4 tip: **134 failed, 3852 passed,
  196 skipped, 185 errors**, with **1 new failure** (`test_end_to_end_artifacts_pass_assemble_and_check_record`, the
  R2-B1 runtime-schema incompatibility) and 1 baseline failure absent. The earlier attempt
  `bash-a1ee8fe6fbca4ea4` aborted during collection for lack of the harness path and is discarded.
- No test/evaluation label, real proposal, credential, SSH session or job was accessed. No production freeze or
  release is authorized by this checkpoint.

## Independent review state

- R1 review `docs/r1/reviews/A4_GATE_RELEASE_PATH_INDEPENDENT_REVIEW_20261210.md` at `1060dc253` returned
  **FINAL VERDICT: NOT ACCEPTED** (B1–B6, M1–M3).
- Fresh exact-tip R2 review `docs/r1/reviews/A4_GATE_RELEASE_PATH_INDEPENDENT_REVIEW_R2_20261210.md`, review tip
  `389401677bfce6802cabb12f1f9d34c224526a4c`, returned **FINAL VERDICT: NOT ACCEPTED** at `439d17d7a`.
  R2-B1–B8 and M1–M4 remain: incompatible runner/checker runtime schemas; an authorization draft that fails its
  checker; secondary-reader authority bypass; missing signed-amendment gate in `build-inputs`; malformed-envelope
  fallbacks; incomplete attempt-2 STOP admission; unenforced signed Ada floor/template/effective settings/co-tenant
  evidence; free-text chain-report reads; verdict-only review binding; synthetic-only dry-run; under-validated
  PRE-SELECT/transitive evidence; and missing chain-row ordering.
- No acceptance is claimed. The running suite is baseline evidence for the old tip only; the fixed tip will require a
  new matched suite and exact-tip review.

## Required hashes

| Item | SHA-256 |
|---|---|
| R2 independent review | `931140c06b2c490a05cf0fe3d177cfbd7caa0d67903c35e7f725c46fc408a298` |
| Old-tip full-suite log | `595729c49ae1e287ddb5ee0144572eb3962b3eb41ff27adc4e6b776189b99006` |
| Failure-ID comparison | `dc05173ceb1889e5533ec181c69941b6625b98a3585eab4b6af03a85858b18ba` |

## Jobs and next

- **Local jobs:** `bash-143eab21331c4cfc` is complete; no suite or evidence-run job is currently registered.
- **Running elsewhere:** Compute report 180 records no active Paper B job. HPO-REF
  `tmux:hpo-ref-prod-20261210a` (pane PID `122481`, launcher PID `122485`) stopped after 252/252 campaigns and
  before any audit; do not relaunch it. Remedy A awaits the author's signature/publication.
- **Next:** fix R2-B1–B8/M1–M4 on the task branch, push each commit immediately, rerun focused and matched full suites,
  and obtain a fresh exact-tip tier-E review. The production train/dev dry-run must be explicitly assigned to Compute
  with acceptance criteria or delivered before the task is called complete. After coordinator publication, Compute
  owns the bound Ada dry-run and later supplementary freeze under the signed amendment/authorization.

**Decided alone:** resumed and pushed the existing task branch, preserved prior review evidence, and discarded the
invalid collection-aborted suite attempt. Publication to `main` remains with the coordinator.
