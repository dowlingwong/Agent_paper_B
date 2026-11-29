# Independent tier-E review of D.3 step (8), revision 7

29 November 2026 · `local/20261129-13` · Fresh Codex reviewer `d3_review`

**ACCEPTED** for the desk binding and unsigned Ada draft. Reviewed
`5875d7745c2eb57e8c50e959c38f92bea5c21674` against published base
`0879bae45ab192f49d2cc2edab860e070cf9261f`. The base tree matches `coord-rev7-publish`.

- Verified that the shared D.3a/D.3b/HPO-REF §8 builder and the separate HPO-REF builder
  bind frozen rev 7 SHA-256 `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`.
  The tests build each stage on the frozen document and reject the prior frozen document
  and changed bytes or digests. The signed rev 7, frozen rev 6, analysis code and tests,
  verify-seed checker and engineering records match the base bytes. `git diff --check`
  passed.
- Matched Ada route pins and P7 to the published records. The 46/276 failures equal 16.67%
  against the 18.53% threshold. The 33.83 GPU-h projection scales 1,933 engineering seconds
  from 14 to 882 campaigns. The 49 engineering launch records and the 82 root and 22 capture
  checksums passed. The engineering ID is bound and the production ID is unset. The revised
  draft identifies the historical engineering manifest's rev 6 pin and marks the exact Ada
  launch-volume free-space check pending.
- Independently reran the focused outcome-table, HPO-REF, integration, analysis and endpoint
  guard tests. 144 passed, 2 skipped and 18 subtests passed. The candidate verify-seed
  checker passed all 160 seeds (20010–20801), and the Ada record checker passed. Verified
  draft SHA-256 `f102743c02ce55413ab5e6a649740087097ad4a29af00e76ee1b5695711c7ecf`
  and all 27 relative file citations. The review ran no host job and read no sealed partition.
- The draft keeps `approved: false`, `paper_commit`, the production run ID and P9/P10/P11
  pending. The coordinator names the launch SHA. Compute supplies the rev 7 production
  record set and exact deployment checks. Local reruns P10/P11 at the named SHA before
  the P9 signature.

The reviewer verified both revision receipts and independently re-extracted the 139
failure and error IDs from the full-suite logs. The sorted lists match byte for byte,
SHA-256 `d7eac34834465d1e1690cc9d538b2aa685e1eb4c473bc458cd30cffde183104f`.
Both runs had 5,118 passes, 136 failures, 3 errors, 164 skips and 71 passing subtests.
Both used the same published-main tracking SHA `8757d8e1`. The full-suite delivery gate
is **ACCEPTED** with zero new failures or errors.
