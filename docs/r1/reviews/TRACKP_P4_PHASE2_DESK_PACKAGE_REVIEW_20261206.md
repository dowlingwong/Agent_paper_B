# Independent tier-E review of the P.4 phase 2 desk package

**ACCEPTED for desk delivery and Ada metadata-only preflight handoff** at
`0eee591ce2ad41e2112db76813cbcefd34b966f2`, against published base
`a951e25c430c5626786829f87417dbf76c32fe60`. Review task `local/20261206-12`.

- The pinned caller's `p4_phase2._spec(..., preflight=True)` accepted the exact three-source
  spec, SHA-256 `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb`.
  I independently matched all 12 receipt/table/index hashes against the two published T0 receipts,
  the accepted FEAT-ONE/A3 records and the public G.5 summary. The Ada paths are proposed and
  require Compute attestation. When the package and caller are separate, export the absolute `SPEC`
  path because the command changes to the caller checkout.
- The approved release contains 8 eligible T1 nodes across MLAgentBench and MLGym. The missing
  autoresearch suite implies the signed leave-one-suite-out test STOP. The proposed freeze roster
  includes the 7 T0 node folds and the 2 nonempty T1 suite folds and discloses that STOP.
- The receipt sizing reproduces 1,930 and 1,337 proxy train rows and 605 and 420 steps at five epochs.
  The 72 full, 324 fold and 72 proxy learning-curve jobs are 35.13, 155.44 and 12.68 step GPU-h.
  The 25% allowance gives 254.07 GPU-h. The estimate correctly depends on post-filter SFT counts
  and Ada timing for final sizing.
- The handoff calls the metadata-only code path with the exact code/spec hashes, fresh capture and
  Ada lease. It requires three matching receipt probes, both T1 publication flags and zero opened
  label files, and preserves the published guard and signed `neg_inf` binding. The note remains a
  draft. A verified Ada receipt, capacity evidence, reviewed training launcher, exact project-signed
  launch spec and author signature are still required for production admission.
- `git diff --check`, 13 local path links, `bash -n` on the handoff snippet, and the published code's
  schema parser passed. No protected files, jobs, GPU allocation or signing were involved in review.
