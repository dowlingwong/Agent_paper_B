# Independent review of the Paper C measurement (b) seed registry

Task `local/20261130-14`, tier E. Reviewed by a fresh Codex agent that did
not implement the change.

Base-Commit: `cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47`

Code-Commit: `db3936e4f33d24a766e1177e4cc14148a59c8ad3`

## Checks

- The candidate has the exact base as its parent and changes only the
  generator, its generated registry and the guarded-first reservation test.
  `git diff --check` passed.
- Independently rendered the registry with `seeds.build_registry` and
  `seeds.dumps` and compared its bytes to the candidate Git blob. The
  SHA-256 equals the signed spec and R1-PAPERC-MEASURE-B-LAUNCH digest
  `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733`.
  The parsed registry is identical to the base after removing the exact
  signed entry appended after the four existing Paper C blocks.
- Resolved `INSTANCE_SEEDS` by AST at the signed provenance commit
  `d6ac990dc449dad9262a27260a760b5a30a0b4cf`. The two node ranges yield all
  12 ordered roots in the signed half-open interval `[62000, 62012)`.
  The generator's Paper B allocation scan and 1,000-seed margin check passed.
- The guarded-first reservation check returned unpublished for the base
  registry and published for the candidate, with audit bounds 10,901,000
  through 10,901,119. The D.3 declared and verify namespace checks passed.
  These direct seed checks used a placeholder for the unused `scipy.stats`
  import in the review environment. The code's normal dependency path is
  covered by the worker's tests.
- The signed executable pin can consume the registry because the launch
  guard takes its authority and registry bytes from published `origin/main`.

No experiment ran and no sealed partition was opened. The worker records the
sequential full-suite comparison separately in the delivery report.

Verdict: ACCEPTED

Publication requires the card's test checks and a coordinator merge.
Compute can then verify the published digest and follow the signed note and
`compute/20261130-10` for dispatch.

## Re-check after historical E-SYN test failures

Code-Commit: `d9168997285e8729ea888b7aa80349d0e83e47ad`

The generator and emitted registry have the same bytes as the first
reviewed code commit. Six stored-result and report checks now use the
two historical seed files while retaining their existing assertions.
The fixture independently verified the live file hashes before
substituting the exact two base blobs, passed through an unrelated read
and rejected a simulated live registry mismatch before substitution.
The standalone scaling test entry point now uses pytest so its fixture
also applies there. The live report renderer still checks current bytes
when it renders a historical artifact.

`git diff --check` passed. The worker records the broad test runs and
standalone test result separately.

Verdict: ACCEPTED
