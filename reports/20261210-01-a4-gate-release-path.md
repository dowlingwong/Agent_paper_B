# local/20261210-01 — A4/gate release-path checkpoint

for: coordinator

**Task ID.** `local/20261210-01` (`tasks/local/20261210-01-a4-gate-release-path.md`).

**Base.** Card base `76533ec8866f54e401b30939d6b1781aa793debd`; delivery branch merges published
`origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`, including the signed A4 amendment.

**Deliverable branch.** `local-20261210-01-a4-gate-release-path-v2` at
`ab439328696d4e39866b0ff6b3100d741bfdbe2c`, pushed to GitHub. All earlier commits and review evidence remain
preserved.

## Checkpoint result

- The branch carries the A4 batch runner, development PRE-SELECT/scorer/isotonic fit, supplementary-record
  assembler/checker, two-record/omission release grammar, prerequisite checker, secondary-reader binding/refusal,
  and synthetic regression coverage.
- R2 fixes through `ab4393286` add the shared runtime/STOP/fallback/PRE-SELECT/review contract, exact 23-key
  authorization draft, committed-tier secondary reader, pre-read signed-amendment gate, malformed-envelope Protocol
  STOPs, full prior-STOP admission, signed Ada floor/template/effective-settings/co-tenant evidence, hash-only
  chain-report binding, exact structured review bindings, chain-row ordering and a final synthetic E2E. The checker
  accepts the published signed row's semicolon annotation and phrase-only bold signature header; the E2E authorization
  now derives all runtime pins from the same runtime object.
- Static checks at `ab4393286`: AST/pyflakes and `git diff --check` clean; authorization draft/checker key set
  **23/23**; `check_amendment` accepts signed amendment SHA-256
  `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9`. Final focused suite at
  `ab4393286`: **137 passed in 206.95 s** under a fresh `TMPDIR`, no cacheprovider and LightGBM absent. Final full
  suite: base **134 failed, 3807 passed, 196 skipped, 185 errors**; tip **133 failed, 3888 passed, 196 skipped,
  185 errors**; **0 new IDs**, with one known baseline failure absent. The historical **102-pass** run remains
  labelled as `1060dc253` evidence only.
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
- Fresh exact-tip R3 review `review-20261210-01-a4-gate-release-path-r3` @
  `9c07699aac790f93cebf4c75afda0ec346d80748` returned **FINAL VERDICT: NOT ACCEPTED** on R3-B1:
  `secondary_predictions` still verifies protected artifacts before publication/prerequisites. R2-B2–B8 and
  R2-M1/M3/M4 are closed; R2-M2 remains open. The ordering fix and a real-path no-open regression are pending.

## Required hashes

| Item | SHA-256 |
|---|---|
| R2 independent review | `931140c06b2c490a05cf0fe3d177cfbd7caa0d67903c35e7f725c46fc408a298` |
| R3 independent review | `40754ee159a77fbc0b160fb1f76fd4ef5e38b4bd356978ed457d0bb071ce3f1c` |
| `r1/c3/a4_contract.py` | `b52cf9b09639639fa492c2c698653aa0cc1a1ada157beb8d97150a78db80b050` |
| `r1/c3/a4_freeze.py` | `9aaec5c4d4ef98bce42c533dfbbf0f07cc904bd48f6483aa9538c5c896b4340c` |
| `r1/c3/a4_run.py` | `ae742df39d5205863b9950b2492351c1354f846e137dfbaf048a33f3c532ea84` |
| `r1/c3/release.py` | `e3130d5304e273da08d963edf28d077b3fd5fcd22544dba00216333cb77d47ba` |
| `r1/c3/release_prerequisites.py` | `769f6cfbf20cde70edb21dd09aeba6136f380b94b827e41f607a1a91f72da6a9` |
| Synthetic dry-run record | `0cfeb6a463aaaa9bac0533e19b47f1cf44a622a79353d7cb3d638dfa6a80e830` |
| Final focused-suite log | `545ad917da0070cfc3203b25c1ad35900f67adef56bfa5ffd94c829d154843c2` |
| Final full-suite log | `e66a19e67e684cc40df397f4882568ff5259136aa50ae553dac4dd3440067972` |
| Final failure-ID comparison | `b88a50cfc7390703600483ddf70bcde56bfa27166873f5a7385363366836ac63` |
| Old-tip full-suite log | `595729c49ae1e287ddb5ee0144572eb3962b3eb41ff27adc4e6b776189b99006` |
| Failure-ID comparison | `dc05173ceb1889e5533ec181c69941b6625b98a3585eab4b6af03a85858b18ba` |

## Jobs and next

- **Local jobs:** A4 and diagnostics final full-suite jobs are complete; no local suite or evidence-run job is
  registered while the R3-B1 ordering fix is prepared.
- **Running elsewhere:** HPO-REF `tmux:hpo-ref-prod-20261210a` (pane PID `122481`, launcher PID `122485`) stopped
  after 252/252 campaigns and before any audit; do not relaunch it. Remedy A is live as
  `tmux:hpo-ref-prod-20261210b` (pane PID `449132`, launcher PID `449136`) on deepthought CPUs 0–23, stage
  `stage-20261210g`; 252/252 campaigns and 5,040/5,040 worker successes are complete and audits are running with no
  STOP. Paper A HTCondor work was not touched.
- **Next:** fix R3-B1 ordering, rerun focused/full suites and obtain fresh exact-tip acceptance. Keep the production
  train/dev dry-run explicitly assigned to Compute with acceptance criteria or deliver it before the task is called
  complete. After coordinator publication, Compute owns the bound Ada dry-run and later supplementary freeze under
  the signed amendment/authorization.

**Decided alone:** resumed and pushed the existing task branch, preserved prior review evidence, and discarded the
invalid collection-aborted suite attempt. Publication to `main` remains with the coordinator.
