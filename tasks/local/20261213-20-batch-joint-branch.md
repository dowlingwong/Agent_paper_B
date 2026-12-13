# local/20261213-20 — batch: one integrated branch for the inert merge (conflict between the two halves)

Merging `compute-20261213-16-batch-accounting-fixes` (537f87c6b) and `review-20261213-17-batch-generator-caps` (c1627ddfb) onto main 4bc6d8b2b
conflicts in r1/tests/test_batch_integration.py. The tier-E delta (002da7f9 §9) reviewed a joint tree of exactly these two tips. Build ONE
branch `local-20261213-20-batch-joint` from origin/main 4bc6d8b2b that merges both, resolve the test conflict so both halves' tests are kept,
and show the resulting r1/batch + test tree is identical to the tree the reviewer reviewed (or list every difference). 350 batch tests,
matched full suite 0 new IDs, worker review. The coordinator then merges it to main as INERT code.
