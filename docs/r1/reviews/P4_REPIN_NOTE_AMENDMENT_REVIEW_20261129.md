# P.4 re-pin and note amendment independent review

29 November 2026 · Tier E · `local/20261129-08` · Fresh Codex reviewer `p4_review`

**ACCEPTED** for spec re-pin and staged note amendment. No findings.

- Reviewed spec commit `ddd60759e45ad1e04d935e5a4479dcf7a53dd992` has one file and parent
  `67292ac46a7d21a0bcd5a9434b344c5d27ea2531`, the published guard fix and tested code pin.
  Replacing the single old commit string in the signed blob from `fcfd63f3` produces the exact
  candidate bytes. Old SHA-256 `d9ab62698828adc459c8084c17e2ffd4ae000df71957a155d9e0cb83bf6d5ca6`.
  Candidate SHA-256 `459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa`.
- Reviewed note candidate `39516b334e5cb520883d87dd8fc7467f6d495d5f` on
  `137105071d8c8419cdd03f9ed78406a838d7ac8f` updates the code pin, spec digest, pending
  signed commit references and guard/preflight citation. Its SHA-256 is
  `d6db5fab07d783d759635f0b54a66b63ffd53a99134c451c399ee479445710cc`.
  `git diff --check` passed on both units.
- `validate_spec(launch=True)` passed. The official parser refused the draft at the P3
  placeholder. Parsing and binding passed with the candidate hash and approved state filled
  in memory. The live GitHub check refused the unpublished candidate.
  `verify_launch_p4` passed with only the publication refs substituted, using real ancestry,
  cleanliness, committed bytes, code-tree and PLAN checks. No partition was opened or job submitted.

Compute signs a one-file commit on the reviewed parent. Local verifies the SSH signature,
parent and bytes and fills both commit references. The coordinator publishes the signed
spec and amended note together before phase 1 proceeds.
