# Independent preparation review of the deepthought2 retry

Task `local/20261130-15`. This review covers the engineering preparation.

Base-Commit: `61f6f872ee0205da9270b93f3830ad34a1f1c4a6`

Code-Commit: `424690967e5111fde083530d003e0b3758042971`

A fresh reviewer verified that the retry authorizes deepthought2, at most
54 workers, an effective affinity size from `workers + 10` through 64, and
an attested reserve of ten. The guard runs before attempt paths are created.
Checks of 7,353 worker-count and affinity-width combinations passed.

The pinned harness passes the executor worker's environment to each fresh
node subprocess and adds its two seed variables. In the original collection,
the pinned Sweep 1 launcher set OpenMP, MKL and OpenBLAS to one thread on both
memory-mode routes. The retry also caps NumExpr. Exact cross-host metric
parity remains unverified.

The unsigned draft retains the plan, seeds, harness, analysis and attempt
output conventions. The reviewer asked to carry over Compute's live load
and Paper B yield instructions. The note adds those instructions at
`26ebd3a803a9d29c88199510008c97cdabd22170`.

The reviewer accepted the runner in the preparation scope and did not run
pytest. Final tier-E review awaits the Compute runtime, timings and worker
count, then the exact executable merge and completed unsigned note.
