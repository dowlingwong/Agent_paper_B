# local/20261210-01 — A4/gate release-path checkpoint

for: coordinator

**Task ID.** `local/20261210-01` (`tasks/local/20261210-01-a4-gate-release-path.md`).

**Base.** Card base `76533ec8866f54e401b30939d6b1781aa793debd`; delivery branch merges published
`origin/main` `f09d73f19b1470de4467d15b4cf90609a0993201`.

**Deliverable branch.** `local-20261210-01-a4-gate-release-path-v2` at
`394d03ca112e6b211b31bf270e3dc22f0fb0260a`, pushed to GitHub. The R2 fix branch was fast-forwarded into the task
branch; all earlier commits and review evidence remain preserved.

## Checkpoint result

- The branch carries the A4 batch runner, development PRE-SELECT/scorer/isotonic fit, supplementary-record
  assembler/checker, two-record/omission release grammar, prerequisite checker, secondary-reader binding/refusal,
  and synthetic regression coverage.
- R2 fixes at `394d03ca1` add the shared runtime/STOP/fallback/PRE-SELECT/review contract, exact 23-key authorization
  draft, committed-tier secondary reader, pre-read signed-amendment gate, malformed-envelope Protocol STOPs, full
  prior-STOP admission, signed Ada floor/template/effective-settings/co-tenant evidence, hash-only chain-report binding,
  exact structured review bindings, chain-row ordering and a final synthetic E2E.
- Static checks at `394d03ca1`: AST and pyflakes clean for all changed Python files, authorization draft/checker key
  set **23/23**, `git diff --check` clean. Final-tip focused and matched full-suite runs are pending; the historical
  **102-pass** run remains labelled as `1060dc253` evidence only.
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
- The fix branch addresses R2-B1–B8 and R2-M1/M3/M4 with regressions. **R2-M2 remains open:** the production
  train/dev dry-run has not run; the record contains proposed Compute handoff text, not a coordinator scope amendment.
- No acceptance is claimed. The fixed tip requires focused/full-suite evidence and a fresh exact-tip tier-E review.

## Required hashes

| Item | SHA-256 |
|---|---|
| R2 independent review | `931140c06b2c490a05cf0fe3d177cfbd7caa0d67903c35e7f725c46fc408a298` |
| `r1/c3/a4_contract.py` | `b52cf9b09639639fa492c2c698653aa0cc1a1ada157beb8d97150a78db80b050` |
| `r1/c3/a4_freeze.py` | `eb59780c064d99d3d48aa1d95ef37d9d143d1b76a53b5b1b83c1fbd11ae4cd75` |
| `r1/c3/a4_run.py` | `c2160b9e6ca80e2f50a235e161193c52c909268dc7bf7cd48ae56da4cd0e9ec9` |
| `r1/c3/release.py` | `e3130d5304e273da08d963edf28d077b3fd5fcd22544dba00216333cb77d47ba` |
| `r1/c3/release_prerequisites.py` | `769f6cfbf20cde70edb21dd09aeba6136f380b94b827e41f607a1a91f72da6a9` |
| Synthetic dry-run record | `08cfbef42d3c05bcf4046fc8113f3a40b08e0fdf5cbc474c2b539c2db5e288e7` |
| Old-tip full-suite log | `595729c49ae1e287ddb5ee0144572eb3962b3eb41ff27adc4e6b776189b99006` |
| Failure-ID comparison | `dc05173ceb1889e5533ec181c69941b6625b98a3585eab4b6af03a85858b18ba` |

## Jobs and next

- **Local jobs:** C1 chain-checkout full-suite job `bash-f86e7f8849ce4e71` is complete. No A4 suite or evidence-run
  job is currently registered; A4 tests will run serially next.
- **Running elsewhere:** HPO-REF `tmux:hpo-ref-prod-20261210a` (pane PID `122481`, launcher PID `122485`) stopped
  after 252/252 campaigns and before any audit; do not relaunch it. The author selected remedy A and signed the
  re-issue/A4 amendment; coordinator publication is pending. Paper A HTCondor work was not touched.
- **Next:** run A4 focused and matched full suites at `394d03ca1`, obtain fresh exact-tip tier-E review, and merge the
  newly published signed amendment when available. The production train/dev dry-run must be explicitly assigned to
  Compute with acceptance criteria or delivered before the task is called complete. After coordinator publication,
  Compute owns the bound Ada dry-run and later supplementary freeze under the signed amendment/authorization.

**Decided alone:** resumed and pushed the existing task branch, preserved prior review evidence, and discarded the
invalid collection-aborted suite attempt. Publication to `main` remains with the coordinator.
