# Paper C E-SYN verification-value study independent review

29 November 2026 · Tier E · `local/20261129-17` · Fresh Codex reviewer `esyn_review`

**ACCEPTED.** Reviewed `36ea7f2093611d91e8649baa01a86cc2158e7fcb` against
published base `76f7d6055d4486c508dd6fe1e8d8dd135d088bef`. This verdict covers
the development implementation, archived outputs and report. The serial
`r1/tests` comparison is the reporting worker's separate delivery check.

- Matched the author-approved PLAN row, card, proposal and applied proposal review
  minors. The implementation maps all pair IDs to the declared synthetic state/draw
  logic. Policy decisions receive only setting, credits and public observations.
  The simulator alone receives the latent signal and releases it on schedule after
  charging the request. Terminal scoring alone receives the private state after
  both policies act.
- Independently derived the no-verification continuation of 1/8, immediate
  verification continuation of `(max(1/8, 2q−1) + 1/8)/2`, and delayed
  before-E continuation of `(2q−1)/2` when buying verification leaves one run.
  Checked the exact tie at q = 9/16, cost two exhausting the remaining runs,
  late delivery having no decision value, and the fixed-price controls.
- Independently reconstructed expected actions, delivery order, running charges,
  kept IDs and privately scored gains for all 320 archived pairs. All 640 archived
  trajectories matched. Recomputed all means, paired histograms and changes at C,
  D and E, including the fixed-price objectives 1/4 and 1/8. The informative
  paired mean is 3/16, the delayed paired mean is 1/8, and the q = 5/8 and q = 1
  means are 1/16 and 7/16. The other hard-cap comparisons agree on every decision.
  The informative histogram gives 4 losses of 9/8, 16 ties and 12 gains of 7/8.
- The report describes the exact finite distribution and confines the result to
  synthetic development. The three focused tests and `git diff --check` passed.
  Review used archived traces and independently computed expectations without
  executing the full generator again.

| Archived output | Verified SHA-256 |
|---|---|
| Summary | `4cce14b6e871cae47041b9307ed9ceee558cd890333881ac97d03b90b92ab780` |
| Paired traces | `39c09f8f7cfbb5d8c702aab9ee67177aee923c36981e1c399de4bcffbcf42011` |
