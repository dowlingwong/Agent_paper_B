# Paper C E-SYN verification-value proposal independent review

29 November 2026 · Tier S · `local/20261129-06` · Fresh Codex reviewer `verification_review`

**ACCEPTED WITH MINORS.** Reviewed `a72b0e65e2aa65b322ad1aac04dd51dca2bede8c` on
`137105071d8c8419cdd03f9ed78406a838d7ac8f`. Reviewed proposal SHA-256
`f124131e3f9202ac1dcb78b963f4b7679a2f415c0ba47c1a867a389e6f6bb824`.

The reviewer independently implemented a recursion using exact fractions and enumerated
all 32 private states for each setting. Shared caps, observation timing and action
availability are explicit. The terminal scorer can use the state that the policies
cannot observe. Both fixed-price NF/NI controls agree on every decision, including
the skip tie at price 1/8. In the eight informative settings the one-step mean
is 3/8. The sequential means in accuracy order are 3/8, 3/8, 7/16, 9/16 and 13/16.
Cost 2 and after-E delivery each give 3/8, and before-E delivery gives 1/2.
The 320-pair design and 640-trajectory cap are correct. `git diff --check` passed.

Two editorial minors were applied after review. Published seed IDs now map explicitly
to their private state and draw. The policy observation text says "unobserved potential
outcome" so it allows the realised gains revealed by C and D. No result or remaining
gate changes. The design is ready for author stage approval. The review used
synthetic arithmetic only.
