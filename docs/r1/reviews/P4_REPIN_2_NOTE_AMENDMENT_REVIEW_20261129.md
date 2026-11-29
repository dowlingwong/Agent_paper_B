# P.4 second guard re-pin and note amendment independent review

29 November 2026 · Tier E · local/20261129-15 · Fresh Codex reviewer p4_repin_review

**ACCEPTED** for the signing handoff. The reviewer did not write the candidates.
Reviewed spec commit `75887b3fc2e0bac301a766b83f46f147ac8bae2e` and unsigned
note commit `154a3e3ce7370582d652647064d5149791a5dced` on published
`e624ef3166f34eccc06d4c8c79e594b6243ab375`.

- The previous spec commit `eda949ed2dae3049458da2820a4020971ea2c189`
  passed verification with the published allowed signers as
  `r1-p4-phase1-20261128` with ED25519 fingerprint
  `SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`. Its spec bytes
  match the published base and hash to
  `459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa`.
  Replacing the paper pin once reproduces the candidate SHA-256
  `b1213009ec66ea71c340facb91cee9b0b23e0d4a1c8f107a9ddde404270e576f`.
  The candidate changes one file and has sole parent
  `421559da246170f3dcc53a815f5151b58821d6fb`, the code tested on Ada and
  an ancestor of the docs-only preflight publication.
- The staged note hashes to
  `9384c1915a08f207a9b9f6c9a028333dccb8ec2a11973ce533370c4cae654209`.
  Its changed key lines are the approval state, spec digest, code pin
  and P3's parent and signed-commit placeholder. The prose adds the
  R1-P4-GUARD-FIX-2 production preflight citation. It contains two
  pending signed-commit references.
- Both diff checks and `validate_spec(launch=True)` passed. The official
  parser refused the draft at the P3 placeholder and refused the
  placeholder-filled draft at its approval check. The filled and
  approved fixture passed parsing, spec binding and the note-on-main
  byte check. `verify_launch_p4` refused the unpublished merge against
  real GitHub. It passed on private joint-publication fixture
  `983ac5d1f550f89295090ddebc601e206958be35` with only the remote ref
  advertisement simulated and real Git ancestry, tree and spec checks.
  The review used no job, training, label read, approval or signing.

The phase-1 ordering prose is inherited. The phase-1 completion and
phase-2 dependency belong in the handoff. Compute signs the exact
reviewed bytes on the stated parent. Publication requires the signing
receipt, verified signature and filled note checks.
