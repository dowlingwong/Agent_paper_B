# Independent tier-E review of the digits E2 paired-fork launch note

**Task** `local/20261206-02`. **Candidate** `b300ff5c60f9d68031854a4e19d914b62cc6d3f3`
on `local-20261206-02-paperc-fork-launch-note`, directly based on published
`7c5f408c12b54f393fc693e3ecbea416b222d053`. **Queue** `532c4c8f7ddb91d6580ffdf12650a6dae827b879`.
The candidate adds the unsigned note at the runner's fixed authorization path
and the proposed PLAN row. The approval block has `approved: false` and
`signed_by: pending`. Its `task` value `local/20261205-04` matches the constant
in the bound runner. The card for rendering and reviewing this note is
`local/20261206-02`.

## Findings and checks

- **Scope and inputs.** The reference, selection, fork, charge and STOP
  sections match the reviewed preparation draft byte for byte. The executable
  is an ancestor of the base, and all 23 spec pins match at the executable,
  base and candidate. The relative note links resolve to committed documents.
  The candidate preserves the exact spec, manifest, binding review, preflight
  and PLAN bytes. `git diff --check` passed.
- **Host review disclosures.** The note identifies which host resource facts
  lack captures and explains the `SESSION_PRESENT` readings from both cleanup
  captures. Subsequent Compute reporting supports the observation that the
  preflight sessions ended. The preflight manifest independently verified
  75 of 75 entries. Its accepted bytes stay pinned by the proposed row.
- **Resources and priority.** The note discloses an L40S hold of about 55 hours
  before overhead under the planning assumptions. At the hard ceilings,
  9,600 × 7 s is 18.67 serial proposer-hours and 4,344 × 30 s is 36.20
  CPU-core-hours. The bound CPU layout has one worker, which gives about
  54.87 hours of lease occupancy if the serial work consumes both estimates.
  The note keeps Paper B priority, fresh admission, the existing hard ceilings
  and the partial-attempt STOP procedure.
- **Publication fixture.** On CPython 3.11.5 I invoked the unmodified
  `authorize()` with a temporary local bare Git remote and the real published-ref
  and PLAN parsers. I set the two approval fields to synthetic values and
  instantiated the proposed row under a dated PLAN §10 author heading in the
  temporary fixture. The guard accepted that fixture and returned its note
  digest. Five controls refused as expected: unsigned note, absent launch
  row, changed preflight bytes, changed manifest bytes, and stale fetched
  `origin/main`. The fixture used committed Git objects and exercised only
  authority parsing and binding. There were zero host accesses or dispatches.

## Checked SHA-256 digests

| Binding | SHA-256 |
| --- | --- |
| Exact unsigned note | `d62b85de9998b42bb194aef9406bce054b0db2bf3e70329816a9d95f0e9a72fe` |
| Proposed PLAN row document | `531c1011348de4c00afb03c38023487c55726f37637aa4031619d77913985019` |
| Published PLAN | `b1077f2b63d8e1a6fde09ec221256ade3189d2981eda1d1ff02654fc0306b9e2` |
| Exact spec | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Seed manifest | `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d` |
| Executable binding review | `a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64` |
| Published preflight | `7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031` |
| Independent binding fixture transcript | `4ab380e6d0ca2300b9e85f6be133fe4afda5700d831fd44b236fbdb1e15e249b` |
| Independent preflight manifest transcript | `c64070c5dc7fc5686f62fa8078280a2d6cc6b0ad411b20a2c4140584cc4eda53` |

The coordinator owns the publication fixture gate and brings the exact
unsigned note to the author. Following approval the coordinator substitutes
the actual reply and the signed note digest in the proposed row. Compute
then requires published authority and its own fresh production admission.

FINAL VERDICT: ACCEPTED @ b300ff5c60f9d68031854a4e19d914b62cc6d3f3
