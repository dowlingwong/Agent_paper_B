# Compute 20261213-16 — matched full-suite addendum: **PASS** (0 new failure/error IDs)

**for: coordinator** · **Task.** `compute/20261213-16` (batch accounting I1/I3/N14). This addendum
closes the only item left open by the delivery report `reports/20261213-16-batch-accounting-fixes.md`:
the matched full-suite comparison. No code changed in this addendum.

## Result (five lines)

- **Base `c3afae7f4`** and **tip `537f87c6b`** (code equal to `123a09ee9`; test-only commit) both ran
  the full `r1/tests` suite with `AR_HARNESS_ROOT=harness-0af0a49c`.
- **Base:** rc=1, `156 failed, 5907 passed, 183 skipped, 2 warnings, 25 errors in 1620.56s`.
- **Tip:** rc=1, `156 failed, 5930 passed, 183 skipped, 2 warnings, 25 errors in 1579.67s`.
- **The sorted failure/error node-ID lists are identical: 181 base = 181 tip, 0 new, 0 missing**
  (`new-in-tip.txt` and `missing-in-tip.txt` are empty, sha256 `e3b0c442…`).
- **Tip gained 23 passes and no new failure.** The shared rc=1 is the pre-existing environmental
  baseline (Ada/torch/gate-host tests), not a regression from this branch.

## Captures

| Item | Value |
|---|---|
| Job script | `.compute-supervisor/run-suite-16.sh` (detached; base then tip) |
| Output dir | `.compute-supervisor/suite-16-20261213/` |
| `ALLDONE` | `ALL DONE 2026-12-13T13:31:14Z` |
| `base.status` | `END base rc=1 2026-12-13T13:04:53Z` |
| `tip.status` | `END tip rc=1 2026-12-13T13:31:14Z` |
| `suite-base.txt` | `a67e6e350e56433b5fc7c0904c462044808d4f82f7dd36712d9ebdd2bf785196` |
| `suite-tip.txt` | `8a2c7ac9ca128283f20cfe3a145a4622b585abe29e432cc1d8a6b40b8ba00169` |
| Failure/error IDs | `9070ce6a23ac2add329a0166747a42ab21ad32c1f953ae8c2ea7a18270ad64d5` (identical lists) |

## Branch and review

- **Deliverable branch.** `compute-20261213-16-suite-addendum` (this addendum and `evidence/`).
- **Report branch.** `coord/compute`, this addendum under `reports/`.
- **Review.** The code was reviewed and delta-reviewed (ACCEPTED WITH MINORS) before this addendum;
  this addendum changes no code and adds only the suite result, so no new review is required.

## Decided alone

Collected the already-finished detached run rather than re-running the 54-minute suite; compared
failure/error node IDs rather than pass counts, because the two checkouts carry different test
collections; did not treat the shared environmental rc=1 as a regression.
