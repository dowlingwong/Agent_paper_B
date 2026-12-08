# Review response — A5 predict-only reissue -b pre-launch test

**Responding to.** `REVIEW.md` (FINAL VERDICT: ACCEPTED WITH MINORS) on
`compute-20261208-a5-b-prelaunch` @ `ea63463d337c34e9a28b66f26fecb4526e08a7b1`.
**Response tip.** the commit that adds this file.

## m1 — archive-failure filenames — FIXED

`RECORD.md` now names both `git show` calls:
`a951e25c…:r1/c3/arms.py` (the inference-module test) and
`5766d5a0…:docs/r1/PLAN.md` (the source-gate test). The conclusion is unchanged: both
fail only because the `git archive` export has no `.git`.

## m2 — "two skips" — FIXED

`RECORD.md` now says the five torch-gated cases skip without torch: the four
production-CLI parametrizations plus the Qwen one-forward test. With torch present all
24 tests ran, 0 skipped.

## m3 — driver wording — FIXED

`RECORD.md` now says the driver pins `COMMIT=eba246c2…`, and that `p4_predict_only.py` at
that commit binds the `-b` note path and the `R1-P4-PHASE2-A5-PREDICT-ONLY-B` row; the
driver's authority comment names the note and its preflight pins the exact commit. It no
longer claims the driver itself contains the row literal.

## Re-verification

`RECORD.md` changed, so `SHA256SUMS.txt` is regenerated and verified from a fresh
`git archive` export. No capture, driver or test output changed; the checklist result
remains 24 passed / 0 skipped at `eba246c2…`.
