# local/20261208-01 — L1/L2 wrapped autotuner recheck candidate

for: coordinator

**Published base** `18af12b7883d55715985f4beed33b15e8f8c2cef`.
**Candidate** `local-20261208-01-a5-l1l2-recheck` at
`00de608ae0afa959506bc2b7cb9f09c1f745b839`, superseding `7a7c6897`
for future L1/L2 jobs. It resolves the six exact FLA modules and unwraps
Triton `Heuristics.fn` to the autotuner. A discovery-only leg records
the resolved roster and assignments without a forward. L1 records its
controls even when no assignment matches. L2 records tuning keys by
batch and stops on autotuning outside those six kernels.
[Candidate branch][tip]

**Tests and review.** 52 focused tests passed, including nested
Heuristics wrappers, same-name decoys, cycles, cache environment refusal
and an unpinned trace. Full suite comparison is queued.
`8b4403c5` was NOT ACCEPTED on the older tip, before any GPU submission.
Independent recheck of this fix is pending. [Independent review][review]

**Hashes.** Probe
`6ed210b2cff62c3d79cd544253d2d299dc313b3636fb3b75f6c1cdb45e53798f`,
sweep helper
`6ca1f568e5f1abe38d816eb1b6ca098d15a3460b66fc1024a4d2e590f9b83f34`.
The original reference and comparator remain pinned.

**Next.** Compute can run discovery on the exact tip after the
coordinator's re-review and fresh admission. L0 already confirmed
the activation condition, rows 368–370 exact only under state B.
Submit L1 after discovery. L2 needs an exact L1 match and a fresh leg
ID. Further A5 scoring and the arms freeze remain pending.
[Handoff commands][commands]

**Decided alone.** Kept the case-specific full-module map in the probe
and left the production runner unmodified. Documented the worst-case
config count without changing the research time conditions.

[tip]: https://github.com/dowlingwong/Agent_paper_B/commit/00de608ae0afa959506bc2b7cb9f09c1f745b839
[review]: https://github.com/dowlingwong/Agent_paper_B/commit/8b4403c5ea28ca5930d312b2822f6b673a360130
[commands]: https://github.com/dowlingwong/Agent_paper_B/blob/00de608ae0afa959506bc2b7cb9f09c1f745b839/docs/r1/proposals/A5_KEV4B_REPLAY_DIAGNOSTIC_20261208.md#l1-and-l2-after-the-cpu-check
