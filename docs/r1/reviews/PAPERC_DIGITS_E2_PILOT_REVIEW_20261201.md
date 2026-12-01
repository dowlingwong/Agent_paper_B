# Independent tier-E review of the digits E2 relevance pilot

Task `local/20261201-04`. Reviewed against the published base
`157888da3263048b33b7430b8bdbf98e18b8d986`, R1-PAPERC-E2-STAGE-A and the
reviewed digits stage design. I wrote none of the task implementation.

Code-Commit: d7d1d02165f5bab594b11b72539b616cc69a3678
Spec-SHA256: 4d484fc61835fb308b8e6fe5b184a8eeacb1c135cd5297922bb1dd3911c2deb4
Verdict: ACCEPTED

The verdict covers the desk implementation, seed extension, exact draft
bindings and unsigned procedure at `5702b91d9969530c6e2da39350ad985dceb628a1`.
The reviewed unsigned note had SHA-256
`ccca82e395a7bdd222d3cd67177daa40ee46a0c6c66e27ca9efc62e12495abcd`
with the review digest and signature pending. The live resource attestation,
full base-versus-tip suite comparison and separate signed launch authorization
are outstanding gates. This review grants no collection or release.

- **Design and accounting.** The pinned guarded start supplies the first
  incumbent on the paired campaign seed. The harness executes valid proposals
  under fixed E1 and applies the G2 A1 prior to the E2 paired increment at
  `h = 0`. The extractor joins campaign event identities, verifies incumbent
  continuity and the policy metadata, records proposal failures and no-ops,
  and includes the eligible guarded first and last budgeted comparisons.
  The final incumbent is obtained by replaying the keeps and verified against
  the terminal workspace. The serial fixed roster, 20 candidate runs,
  80 calls and up to 21 distinct audited configurations per root bound the
  population at 4,800 calls and 13,860 worker executions, including the 60
  measured starts. The pinned client disables transport retries. The roster
  lock and fresh attempt directories preserve the cap after interruption.
- **Analysis.** The estimate pools eligible decisions and reuses the declared
  CR1/Wilson procedure with root clusters. I independently reproduced the
  sparse-cluster Wilson upper bound on an uneven synthetic two-root fixture
  and checked inclusion of an exact half-sigma value. Missing forecasts
  preserve the denominator and withhold the band decision. The matched K = 10
  audit draws share fresh train/split keys across a root's configurations.
  The bootstrap resamples whole roots including zero-edge roots and withholds
  its interval if any draw has an undefined median. A separate all-zero-edge
  fixture produced 9,999 undefined draws. The frozen C1 floor, post-first
  sensitivity and the dominance of incomplete coverage over a pass match
  the stage design.
- **Seed and byte bindings.** I verified all seven spec artifact hashes in
  the pinned executable commit and the reviewed draft tip. The pinned harness
  `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` reproduces the start config
  hash `213559b90437efe6307b898091cb9b8d0c9efd93a02a45334014ce3588916d0c`.
  The additive registry preserves the bytes already bound by C(b).
  The manifest regenerates to
  `c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265`
  with 60 roots, 600 distinct joint audit seeds, 14,400 unique possible
  D26 keys and no exploration stream. I checked its reservation
  comparisons against the registered ranges, the reported C(a) and C(b)
  blocks, D.3 smoke/deployment D26 and D.3 instance, replicate, audit and
  verify namespaces. The deliberate overlapping reservation is rejected.
- **Launch and preservation boundaries.** The initial review raised the
  runtime cache override, circular signed-only preflight, missing STOP
  coverage and stale or replaced admission identities. The revised
  candidate checks the client cache setting before use, has a read-only
  pre-signature probe, writes STOP coverage as relevance unevaluated,
  and pins the live watcher and proposer identities across the roster.
  The draft requires Compute to demonstrate watcher revocation or exit
  under a failed or stalled status or forward probe before signing.
  The signed execution runs only after remotely checked publication of the
  exact code, spec, independent review and authorization row. An in-memory
  authorization fixture accepted matching published bytes and refused a
  mutated published spec. Output path and copy checks preserve the scene and
  write the seal receipt last. The draft keeps paired forks, test and model
  training outside the pilot.

The exact-harness focused suite passed independently with **9 passed**.
`git diff --check 157888da3 5702b91d` passed. No live host, proposer or node
execution, sealed label or prospective data access, or job submission was
performed. Compute must attest the selected deepthought2 environment,
the ucrtasl Ada lease and two-hop forward, and watcher failure behavior.
The coordinator verifies and publishes the launch authorization only after
the full-suite gate and that attestation are complete and the author signs.
