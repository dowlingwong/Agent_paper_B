# Independent tier-E review of the E-INT development binding draft

Task `local/20261129-10`. Base `30c09003f3c918d3253f5b81ddbfed089b50d68e`.
Reviewed commit `bf706b236111e01d1534a5b50cc971fb1cc32517` on
`local-20261129-10-eint-dev-binding`. Queue snapshot
`6a6b7f5d8b65af95ba4a6053beaff00883561f40`. The reviewer took no part in writing
the draft.

## Verdict

**ACCEPTED** for the unsigned draft and its launch-binding STOP. The published
runner refuses the development spec before CUDA or data access. Development
publication and launch remain blocked on a reviewed path and exact rebind, the
coordinator's P.4 publication freeze, and Compute's lease and priority checks.

## Checks

- The diff is one new proposal. `git diff --check` passed. The approved smoke
  note is byte-identical to `29d28e77`, and all proposal links resolve on the
  published base. The five cited digests matched the published Git blobs, and
  both committed smoke manifests verified 17/17 files apiece. The published smoke
  review's timing-table minor has no bearing on the smoke PASS.
- The development SHA-256 is
  `95595fad19a7adcb366c7a4746e72d45bc9745344ceb3f61d127a6f61a610805`.
  Runner and loader digests match the published spec at the clean runtime pin
  `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a`. The draft matches all 12 ordered
  cell/seed pairs, the packed/unpacked and context definitions, the 18 GiB
  native allocator cap, the 128 × 8,192 training-target budget and common
  65,536-target evaluation. It retains the separate process-memory sensor,
  runbook §5 feasibility and interaction readouts, and Paper B's Ada priority.
- The exact pinned `_launch_note`, `_key_block`, `_published_bytes` and
  `_published_bytes_ref` functions were extracted by Python AST and run with
  real Git lookups from the clean pinned checkout. The published smoke spec
  passed and the development spec raised `published E-INT authorization does
  not bind the clean code, spec and review`. In synthetic publication-response
  cases the runner requested only the smoke path, a second `spec_sha256` key
  was rejected, and the draft's `approved: false` was refused even with a
  well-formed review digest. These checks ran without importing Torch or
  entering the training or validation path.

The STOP disposition follows from the exact guard and the signed-note
preservation rule. A phase-specific development path can address the conflict
under a separately reviewed runner/spec rebind. This review covers the current
draft and STOP only. The pending review field may be filled with the SHA-256 of
this record. Publication requires review of the eventual exact binding.

The review used Git blobs, receipt checksums and synthetic authorization
responses. No host connection, GPU job or access to sealed partitions was used.
