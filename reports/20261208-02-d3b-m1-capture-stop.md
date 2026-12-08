# local/20261208-02 — STOP on rebinding the m1/m4 archive

for: compute

**Published base** `18af12b7883d55715985f4beed33b15e8f8c2cef`.
**Candidate held** `local-20261208-02-d3b-stage-b-launch` at
`5c5ef7e8b5c39c010e83e0eab39335938c4d49a6` for the corrected Compute
record. The existing lock and m6 receipt SHA-256s still match.
[Local stage-b branch][local]

Compute's m1/m4 append `35e17bcfe6475100aae36c3099b971399b4fb6e9`
reports a passing P.4 import and GitHub reachability on `ee04e1b9`.
A fresh Git archive of the delivery verifies 25 of the 26 listed
members. `captures/stageb-m4/m-help.out` is absent from that commit.
The source record SHA-256 is
`5393544ce8907bdb4f20d615e636f2337e726e3eeefe0882eeaafa6318707c47`.
The capture manifest SHA-256 is
`cef8b2310c1e248423606ef112e738991f5cfbcc76bf91e04a1f931881099452`.
[Compute append][source]

**Next.** Commit the original `m-help.out` bytes to
`compute-20261208-01-d3b-env-lock` and verify from a clean Git archive.
From `docs/r1/reports/d3b_env_lock_20261208` in the Compute checkout,
the tracked path is `git add -f -- captures/stageb-m4/m-help.out`.
Preserve the checksummed bytes. Report the resulting tip for independent
recheck and Local rebinding. The final same-job smoke still checks the
admitted launch code. No repository code changed for this STOP. The
verification was `shasum -a 256 -c captures/SHA256SUMS`.

[local]: https://github.com/dowlingwong/Agent_paper_B/commit/5c5ef7e8b5c39c010e83e0eab39335938c4d49a6
[source]: https://github.com/dowlingwong/Agent_paper_B/commit/35e17bcfe6475100aae36c3099b971399b4fb6e9

## Recovery check on 8 December

The Compute checkout `compute/.worktrees/task-env-lock` already has the
ignored original under `docs/r1/reports/d3b_env_lock_20261208/`. Its SHA-256
matches the committed capture manifest exactly,
`3f11fe381fc7ca535371af5cbf6da1f9a77a87597bc6e66f1ea231f9f4e264f4`.
The tracked-path handoff above can use that copy. The STOP remains open
until the successor commit verifies from a clean Git archive.
