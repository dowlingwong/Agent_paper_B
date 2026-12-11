# A4 authority/execution roots: structured acceptance binding (tier E, independent)

This is a review-only record that accepts execution commit `265d16162c1e1738d5677dcf0b1894fb7d18cb64` ("fix(r1):
separate A4 authority and execution roots"). It changes no code byte.

## Basis

**Independent tier-E recheck.** `docs/r1/reviews/A4_CODE_CLAUDE_RECHECK_20261210.md`, addendum "Separate authority
and execution roots", on `review-20261210-a4-code-claude` @ `4514f256`. Verdict: **ACCEPTED WITH MINORS @
`265d1616`**.

**What the commit does.**

- Authority is read from the published-main `--repo-root`: PLAN, the signed note, the amendment and the confirmed
  record.
- `verify_code_review_commits` runs without `head` (ancestry, review-only, one binding).
- The executing checkout's HEAD must equal `code_commit`.
- `build-inputs` keeps its execution-root HEAD check.
- The end-to-end test publishes the note after the execution commit, runs `load_authorized_inputs` → `predict` →
  `replay` → `score`, and STOPs a mismatched execution checkout.
- `release.py` is still `5b5f6d4f`, and the G.5 code pins are unchanged.

**Focused tests.** `test_c3_a4_run.py` and `test_c3_a4_freeze.py`: 119 passed, 8 skipped.

**Matched full suite.** This is a coordinator run; 0 new failures are required before the merge.

**Minors (non-blocking).**

- Also require a clean execution checkout, or matching A4 module blobs, in addition to HEAD.
- Fetch and check out `origin/main` in the authority checkout before each `predict`, `replay` and `score`.

## Binding

```json
{"schema": "r1_c3_independent_review_binding/v1", "verdict": "ACCEPTED WITH MINORS", "code_commit": "265d16162c1e1738d5677dcf0b1894fb7d18cb64"}
```

FINAL VERDICT: ACCEPTED WITH MINORS @ 265d16162c1e1738d5677dcf0b1894fb7d18cb64
