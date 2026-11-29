# P.4 signed spec and filled note independent re-check

29 November 2026 · Tier E · `local/20261129-08` · Independent Codex reviewer `p4_review`

**ACCEPTED** for coordinator publication review. The signed spec commit
`eda949ed2dae3049458da2820a4020971ea2c189` changes only the spec on parent
`67292ac46a7d21a0bcd5a9434b344c5d27ea2531`. The spec matches the reviewed
`ddd60759e45ad1e04d935e5a4479dcf7a53dd992` blob with SHA-256
`459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa`.
`git verify-commit` against the published allowed signers returned a good
SSH signature for `r1-p4-phase1-20261128`, ED25519 fingerprint
`SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`.

Commit `3f94d4ba9fe32b3d613e9fbf591507397ed13955` filled exactly the two signed
commit placeholders. The only later note change at
`48e996cced20534a230f49426ca9dcd0d2753810` corrects the submit checkout
description to the joint publication checkout. The staged note's SHA-256 is
`2556ce2b40023578c7345aa1e97d7c16ded8043fca17b42b73b96bd517c33582`.
Both signed commit references and all parsed fields from the exact-fill
re-check are unchanged. A checkout at the bare signed spec commit still contains
the earlier note. The joint checkout can satisfy `p4_switch.check`'s requirement
for the actual published note in-tree and `verify_launch_p4`'s clean tracked tree
and ancestry requirements.

Launch-strength validation, note parsing and binding passed with the actual
signed spec and approval rendered only in memory. The live guard refused the
unpublished candidate, and the joint-merge fixture passed the launch binding.
`git diff --check` passed. No partition was opened and no job was submitted.

The coordinator verifies the joint publication's exact spec, signature, note,
PLAN, ancestry and tree before Compute stages a fresh attempt.
