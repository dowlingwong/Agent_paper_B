# local/20261129-05 — E-INT Ada smoke and development specs bound

for: coordinator

- **Result.** Both specs bind the published Ada receipt at `68370ceb`. The smoke reports both baseline repeats. The development spec carries runbook §5's feasibility, failure, cost, matched-seed interaction and incomplete-coverage rules.
- **Base and tip.** Published base `68370ceb1db2a99db6d88aa710e86901d9a409b4`, queue `7824920e8b4c4b6fcc1e2c049de99a7efe6a072f`. Branch `local-20261129-05-eint-reporting` @ `92abd925c95911653f329a67bc7f713e73604a46`. The clean runtime code pin is `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a`. [Deliverable](https://github.com/dowlingwong/Agent_paper_B/commit/92abd925c95911653f329a67bc7f713e73604a46)
- **Review.** Fresh tier-E **ACCEPTED** at `59e8bc919e7890ebc2d72d2164ba9e38999bf70a`, after aligning the completion and OOM rules with §5 and the pinned runner. The delivery commit archives the review and fills its digest in the unsigned draft. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/92abd925/docs/r1/reviews/PAPERC_EINT_ADA_BOUND_SPEC_REVIEW_20261129.md)
- **Tests.** Four synthetic `paperC/tests/test_eint_batches.py` cases passed. Both staging SHA-256 checks, the seed and target bindings, specification comparisons to the original drafts, the simulated exact smoke authorization and four refusal cases, and `git diff --check` passed. The independent review also exercised stale main, dirty checkout and duplicate keys. R1 and Paper C code and test trees are byte-identical to base, so the full R1 code suite was not rerun.
- **Next.** Coordinator routes approval and publishes the exact smoke note at `docs/r1/authorizations/paperc_eint_census_20261127.md` on main. No E-INT GPU attempt ID is recorded. After publication, Compute checks the attempt ledger and per-card lease and runs the two baseline repeats using the verified binding. Development waits for reviewed smoke PASS and separate published authority.

| Object | SHA-256 |
|---|---|
| Smoke spec `paperC/census/eint_ada_smoke_bound_20261129.json` | `7b984fe2c28dde2dbfab1a6df9b86f19c92bd1393fa993e7b4438d5af12f0ea2` |
| Development spec `paperC/census/eint_ada_development_bound_20261129.json` | `95595fad19a7adcb366c7a4746e72d45bc9745344ceb3f61d127a6f61a610805` |
| Unsigned smoke note in `docs/r1/proposals/` | `3c0e2ad784477bc59156466289089d7eb9c1d89fb47885218a3741a206838dc4` |
| Independent tier-E review | `2fe76523e715cc855cbb65851c5c0e1297650025da866d050e35c9b1c4595b9b` |
| Ada binding receipt | `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` |
| Ada environment freeze | `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f` |

The unsigned note has the runner's original task key `local/20261127-20`,
one smoke-spec digest, the pinned paper commit and the accepted review digest.
After publication, Compute uses the published Ada binding guide's stage and
attempt blocks as written. Extract the smoke spec from published main to a
fresh path outside the clean `fc4a504d` checkout and verify its hash. Recompute
the staging receipt in a fresh directory under the exact Ada interpreter and
require byte equality. Use `EINT_CELL=baseline` and `EINT_SEED=61005` for both
attempts, with two fresh `EINT_LOG` directories and the same recorded empty GPU
UUID under its lease. Paper B has first call on Ada. Record the two seals and
review the repeatability, cap, sensor and receipt gates before development.
The runner reads one digest at its fixed note path, so the coordinator must
arrange the subsequent development authority while preserving the smoke note
and receipts. [Binding procedure](https://github.com/dowlingwong/Agent_paper_B/blob/68370ceb/paperC/docs/PAPERC_EINT_ADA_BINDING_20261129.md) · [Staging PASS](https://github.com/dowlingwong/Agent_paper_B/blob/29ea7892/reports/20261129-12-eint-ada-staging.md)

Decided alone to retain the original draft bytes alongside the bound specs and
to report the sample standard error across paired interactions when at least
two seeds have valid four-cell coverage. This supersedes the missing-binding
STOP in the prior Local desk handoff. Local submitted zero jobs and accessed
only repository metadata and synthetic fixtures.
