# local/20261210-05 — D.3c S3 final-fixture receipt on the launch harness

for: coordinator

**Task ID.** `local/20261210-05`, coordinator draft-review S3.

**Base.** Published `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47`.

**Code commit.** `181f1a8cc86962fe35a0baec2555f21f0e3c3664` (tests and receipt generator, including the supported-Python goldens and smoke instance seed).

**Deliverable branch.** `local-20261212-d3c-s3-final-fixture` @ `982a1779bd50599fb3e0120563c7f978daab90a5`, pushed.

## Result

- Adds a launch-harness fixture module that fails closed unless `AR_HARNESS_ROOT` is exactly `100dd560a3819853aebe2d366eca581e0bd3014a`; on any other harness it skips normally, while the required receipt command treats any skip as failure.
- The static path reproduces the reviewed controlled fixture: seeds `[201, 202]`, 6 worker runs, 3 calls, `ended_on=llm_call_cap`.
- The per-call path executes two funded verifies at proposer-call indices 2 and 3 with disjoint pairs `[79203, 79204]` and `[79205, 79206]`, 11 worker runs and 3 calls.
- `tools/d3c_final_fixture_receipt.py` creates a preserved fresh clone, runs the required module, rejects a nonzero exit or any skip, hashes the synthetic ledgers/log, and writes `d3c_final_fixture_receipt/v1`.
- No real label/test/evaluation value, host, lease, server or job was touched. The fixture remains synthetic and the receipt grants no smoke or production authority.

## Tests and receipt

- Focused launch-harness runs: **3 passed** on Python 3.11.5 and **3 passed** on Python 3.12.8 (`test_d3c_final_fixture_receipt.py` plus `test_d3c_per_call_integration.py`).
- Fresh-clone receipt: **2 passed, 0 skipped**, exit 0. `docs/r1/reports/d3c_final_fixture_20261212/receipt.json` SHA-256 `99aaa501fc3bc296b1d572a7d2428da5835127e292ffbcb2143d8527a4454688`.
- Matched full `r1/tests` at exact tip `982a1779b`, same Python 3.11.5 / pytest 7.4.0 / harness `9bb41680` environment as the retained base lane: base **105 failed, 5,558 passed, 187 skipped, 2 warnings, 27 errors**; tip **105 failed, 5,558 passed, 188 skipped, 2 warnings, 27 errors**. **0 new and 0 missing FAILED/ERROR IDs.** The one extra skip is the new module on the non-launch harness; the required launch-harness receipt separately runs it with 0 skips.
- `git diff --check` and `py_compile`: PASS.

## Independent review

- Reviewer: `d3c-s3-reviewer` (fresh; did not write the candidate).
- Review branch/tip: `review-20261212-d3c-s3-final-fixture` @ `fb5cb79e7d43471b10d7ebaa5612e1a6b849ce59`. The original CHANGES REQUIRED review is preserved at `93e10c003`; the final review-only update is `fb5cb79e7`.
- Review record: `docs/r1/reviews/D3C_S3_FINAL_FIXTURE_INDEPENDENT_REVIEW_20261212.md`, SHA-256 `04592c12ef8e75325cab011f1ce7c0d4ec5e6c07a73b62790148cfbeaf0f9d9f`.
- Verdict: **FINAL VERDICT: ACCEPTED** at `982a1779bd50599fb3e0120563c7f978daab90a5`. The initial supported-Python golden blocker and the smoke-instance/log minors are closed; the reviewer independently reran 3 focused tests and the exact-tip fresh-clone receipt (2 passed, 0 skipped).
- Coordinator tier-E review remains the publication gate.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Base | `33e4625f6af8b04a4745f08508b0440cef783d47` |
| Code commit / tree | `181f1a8cc86962fe35a0baec2555f21f0e3c3664` / `77c81597483cbc287d1fdd7136a6bfbba87a71f7` |
| Final branch tip / tree | `982a1779bd50599fb3e0120563c7f978daab90a5` / `bcc80b5360b94bd24d3f5fd54e6057ee92b393a1` |
| Harness / tree | `100dd560a3819853aebe2d366eca581e0bd3014a` / `43d9078b2fa514efc3c1a982073d196cffd855aa` |
| Final-fixture receipt | `99aaa501fc3bc296b1d572a7d2428da5835127e292ffbcb2143d8527a4454688` |
| Pytest log | `6e61e7fc6bc685a6a29271cd7c25342a061e5fc88ad286ee67c8640bdd37434a` |
| Static synthetic ledger evidence | `f63391c04e046d7b5a3dbdbfae9f0a13462caf66e43adc2dd8a9456cee953766` |
| Per-call synthetic ledger evidence | `1182645f34a4b5c49c5f061d918dc5054cc76c651ce00756d1c6de9da0da7879` |
| Independent review commit | `fb5cb79e7d43471b10d7ebaa5612e1a6b849ce59` |
| Independent review record | `04592c12ef8e75325cab011f1ce7c0d4ec5e6c07a73b62790148cfbeaf0f9d9f` |
| Independent exact-tip receipt | `33528f028ecc56b9e5d814916a295faed35b41316575d61dc0f826528d9d9df6` |
| Matched-suite summary | `e536c4ca9b1bc329e1d89b9bbbc1e1193f231b7616154bd6fe61b5932313b0d7` |

## Jobs and recorded IDs

- Full-suite exact S3 tip `bash-0ff26753eb66451c`: completed, 105 failed / 5,558 passed / 188 skipped / 27 errors; 0 new IDs. Earlier jobs `bash-6b6ed7d5b76045c7` and `bash-56bf2e62b20a41f8` were killed before the portability/log fixes and are not evidence.
- P0 jobs are complete; no D.3c smoke job, lease or server exists. No duplicate submission was made.

## What happens next

1. Coordinator reviews/publishes S3 and binds the receipt pin in the D.3c pre-declaration/smoke package.
2. Local proceeds to S2, the live smoke driver and its fault-injection stub, after this unit.
3. The engineering smoke still requires the signed note, staged A5 artifacts, host/runtime pins and separate authorization; this receipt is not that authorization.

**Decided alone:** kept the reviewed static goldens unchanged, used the smoke seed namespace for the two funded pairs, made the receipt generator clone fresh and reject skips, and preserved the full synthetic scene.
