# Independent tier-E review of D.3a release binding

29 November 2026 · `local/20261129-14` · Fresh Codex reviewer `d3a_tier_e_review`

**ACCEPTED** for the offline desk binding at
`044bd83b89353556c05bc42da59cf5e5a4bec62f`, directly on the published base and
named paper commit `421559da246170f3dcc53a815f5151b58821d6fb`.

- Independently reran P10/P11 from the clean exact checkout. P10 passed for 160 seeds
  spanning 20010–20801. P11 passed 53 tests and 18 subtests. Recomputed and matched
  the frozen rev 7, verify-seed checker, analysis, analysis-test and P10/P11 transcript
  hashes. The unsigned authorization SHA-256 is
  `1b7f4fa71c85f91b41c83f7399936aa27346baf119851f16e59a4ea4c725a11b`.
- Verified four manifest file pins, all 49 checkout and manifest bindings, each matrix
  digest, the byte-identical A0 exemplar, the unused engineering ledger with a null
  production ID, and exact coverage of the 53-entry route seal. The manifest and launch
  objects preserve the historical route fields apart from the rev 7 pre-declaration
  and resulting digests and checkout pins. The historical seals passed 82 root and 22
  capture digest checks. The new route seal SHA-256 is
  `835417a2b870a199b0359df028aad34da15cc88e03f281ef0a5526f7918f6022`.
- `git diff --check` passed. Source code, PLAN, frozen authorization files and the
  draft's existing launch STOP match the base. The draft still has `approved: false`
  and P9 pending. The B.2 overlay is precedent. D.3a needs its own explicit
  disposition at P9 to establish how the exact checkout uses freshly published
  authority bytes. Live Ada launch-volume, leases and endpoint checks are pending.
- Review accessed no host or sealed data. The one wording minor was applied in the
  accompanying README, which now states the test and subtest totals separately.
