# local/20261210-05 — D.3c A5 sidecar deployment binding (unit 3, ACCEPTED)

for: coordinator

**Task ID.** `local/20261210-05`, ordered unit (3): code-diff sidecar
adapter/head/calibration digests.

**Base.** `9f7732dcbe659b7d80c04d8529e5570bb65c70b9` — accepted fixture
`b8081b6a4477dc9cb045430a935b90f085ec245f` merged with published `main`
`1353f8fb2d75151983749a45772816a4e09218db`.

**Deliverable branch.** `local-20261211-d3c-sidecar-digests` at
`d514a6259e3aadc717361bf84b414b29f32decb2`, pushed.

## Result (five lines)

- Adds a thin D.3c A5 deployment binder and C4 composition module; no new HTTP
  serializer and no change to the frozen prior, sidecar, server or loader modules.
- Binds the published arms-frozen record, checkpoint tree, manifest, trained
  adapter/head, calibration, P.4 pin, host config, every base file and the composite
  serving digest `a27ed3f1…`.
- Sends C4's exact `OnlineT1Proposal.model_row`/`model_input_bytes` through the
  reviewed `D3SidecarPrior`; rejects T0 serialization, inconsistent row/prompt/bytes,
  wrong cache keys, non-A5 priors and wrong artifact identities before I/O.
- Adds synthetic health, calibration, exact-byte, fallback, digest-mismatch,
  connection-loss and pin-mutation tests. No host job, GPU lease, credential, real
  label or test/evaluation value was touched.
- This is an engineering binding unit only: it does not choose Q6 placement,
  authorize the D.3c smoke, or fill/sign the final pre-declaration.

## Required artifact pins

| Item | SHA-256 / value |
|---|---|
| Arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Checkpoint tree | `868413fab4b89da4670ec7f8fd34905324cb811997cf983cb94f58cb4564a4ed` |
| Checkpoint manifest | `395c313d0b8198ddd203b93ffb9b20be872b465b13f6de308742ffc98931e779` |
| Trained adapter | `6783cfd2d77b6d54ff75b12878799ae1d9c7afbffd9452306e3fa0304057b8e8` |
| Trained head | `df9271c83c0966e87a28e150c7604a0ab41e7a62e16d12eabdc570661690645f` |
| Calibration | `51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551` |
| Temperature | `1.0392511862253513` |
| P.4 arm pin | `5b2f9da7cafd6d1a2d84185f558d4daef81a72d91d01e28aca05c45aba93a5ee` |
| Host config | `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908` |
| Composite A5 digest | `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e` |
| Deployment manifest | `docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json` |
| Candidate tip | `d514a6259e3aadc717361bf84b414b29f32decb2` |
| Candidate patch versus base | `7a849c67eabe9ca8f1c504ff9ec70f36f9dd7949cd0b8796e5ed1f84e52ccce2` |
| `r1/c3/d3c_sidecar.py` | `d1007edcf9839784985be1749f8b7dc6dbd17e786093b61e5cd837c38d30e851` |
| `r1/tests/test_d3c_sidecar.py` | `29f972772633b7fa4922fe2e0f81a1171e1ab89a502fdc91dd92db4d53ccfa17` |
| Deployment manifest SHA-256 | `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd` |
| Final review tip | `40d8b61238f9ff16825d8b0015b284cdb0ce8bab` |
| Final review file | `119d39d288212b48f580891615124988b33a6e3bb1f2a4d98b0734866db9185b` |
| Base full-suite log | `2c309c9ed1148810b512ef0c484009cdfca666fb39d6887efc294dd3218e3cc0` |
| Tip full-suite log | `e8b85f9322000fcd4e3dc7d8a067acd744047d9b087ddd4f6a22f601c0511afd` |
| Failure IDs (base = tip) | `7f29c6ba341e946305ac14e85cf83178a73b4f82306b8d7adc6a8cc2123aa8c3` |

The protected checkpoint/base binaries are not on this Mac. Their published
hashes are bound and the composite digest is independently recomputed in tests;
a real-file rehash remains a Compute/host-staging check before any live smoke.

## Tests

- New focused suite: **25 passed in 6.43 s** with the accepted D.3c harness
  `0af0a49c4bee598231ab6f2193d3e25a93838a9b`, fresh `TMPDIR`, no cacheprovider,
  one-thread BLAS/OpenMP and LightGBM absent.
- Related C4 + fixture + D.3 sidecar + learned run: **82 passed, 1 skipped,
  1 failed**. The failure is the accepted fixture's tree-hash assertion
  `test_controlled_fixture_exercises_e1_skip_verify_e2_and_duplicate_skip`; it
  fails identically on base `9f7732dcb`, so it is not introduced by this unit.
- `python -m py_compile` and `git diff --check`: **PASS**.
- Matched full `r1/tests`, serial, fresh `TMPDIR` per lane, no cacheprovider,
  one-thread BLAS/OpenMP, accepted D.3c harness `0af0a49c`, LightGBM absent:
  - Base `9f7732dcb`: **173 failed, 5348 passed, 183 skipped, 2 warnings,
    27 errors in 755.09 s**.
  - Tip `d514a6259`: **173 failed, 5373 passed, 183 skipped, 2 warnings,
    27 errors**.
  - Exact FAILED/ERROR IDs: **200 base / 200 tip, 0 new, 0 missing**. The 25
    additional passes are the new tests. Job `bash-3c4dc18d797c4008` completed.

## Independent review

Fresh tier-E reviewer `d3c-sidecar-reviewer` returned **FINAL VERDICT: ACCEPTED**
for exact tip `d514a6259`, with no open blocking or major issue. Review branch
`review-20261211-d3c-sidecar-digests` at
`40d8b61238f9ff16825d8b0015b284cdb0ce8bab`; review file SHA-256
`119d39d288212b48f580891615124988b33a6e3bb1f2a4d98b0734866db9185b`.
The reviewer independently reran the focused suite (**25 passed in 6.30 s**),
recomputed the published pins/composite digest, and cleared the matched-suite
condition after the 200/200 ID comparison. The candidate closed the review's
temperature, exact base/code pin-set, manifest-path, C4 row/byte and A5
prior-identity findings. Two non-blocking API observations remain documented in
the review.

## Jobs and recorded IDs

- Local matched full-suite job: `bash-3c4dc18d797c4008` (completed; 0 new IDs).
- Earlier matched-suite jobs `bash-1a4b63739f2b4a32` and
  `bash-9f710f96636c400e` were killed when review findings required new tips;
  neither is final evidence.
- No Local host job, SSH session, GPU lease or remote submission exists.
- Compute 217 records no live Paper B job. D.3c has no smoke job; C5/C6/C8 remain
  Compute-owned after the interfaces and authorization exist.

## What happens next

1. **Coordinator:** review/merge the accepted unit and its review-only descendant;
   publication to `main` belongs to the coordinator.
2. **Local:** continue the ordered card with the seed-namespace check, then the
   pre-declaration pins. Do not fill or sign the declaration before its prerequisites.
3. **Compute/C8:** stage and rehash the protected A5 checkpoint/base artefacts on an
   approved host, bind a TASL-compatible runtime, and measure Q6(a) co-residency or
   return Q6(d) to the author. Do not start the smoke before the separate engineering
   authorization and all remaining prerequisites.
4. **Do not rerun** houseprice, HPO-REF, theory diagnostics or A4 attempts `c`–`h`.

**Decided alone:** reused the frozen D.3 client/server/loader rather than writing a
new serializer; kept the unit synthetic and host-free; preserved the dirty assigned
worktree; made no remote job submission.
