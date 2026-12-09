# local/20261209-01 · D.3b stage-admission review handoff

for: coordinator

- **Task and base.** `local/20261209-01`, published base `8349f87e8cad8acfbb2b5eb644d367b313f62160`, coordinator queue `efc6432b200420ae9cb58e97e33b914010fd7c43`. Branch `local-20261209-01-d3b-stage-admission`, tip `1607eff6867402bb006905a54c626a5083855b61`.
- **Delivered for review.** Receipt builder verifies attempt-03 tags 01–07, attempt-04 tag 08 and attempt-05 tags 09–14 against the driver map, original seals and sealed accounting summaries. Compute's completion receipt records all the §10 attestations, chunk exits and failure classes. The builder checks charged-run parity and the exact 18.53% pooled gate, excludes pre-execution failures and discloses each pre-admitted mis-tag. The handoff includes audit m2–m5 and the empty results table.
- **Tests.** Both handoff command blocks pass `bash -n`. The bound parser rejects the wrapper's `./chunk.json` path in a synthetic reproduction. The admission builder indexes the same original seal without rewriting it. The canonical full-suite base and tip comparison is in progress with LightGBM absent and the pinned harness checkout.
- **Review verdict.** Pending. Please route independent review of the exact tip per the card, including matching the completion projection and all hashes to Compute's records after chunk 14. The existing `052aa576` audit acceptance applies to the bound audit checkout.
- **Gate.** Audit staging is held on the [original-seal parser blocker](20261209-01-d3b-stage-seal-stop.md), then all 14 seals, completion/admission acceptance and the fixed `FINAL_OUT` / m3 reproduction requirements. Compute 149 last records job `d3b-prod-20261208-a-a05`, PID `2612872`, chunk 12 on Ada card 6. There was no Local submission or outcome read.

| Binding | SHA-256 |
| --- | --- |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Accepted prior-seal allowlist | `a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c` |
| Bound audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |

**Decided alone.** Chose a hash-bound, accounting-only Compute projection for exception classifications and kept staging compatibility separate from the task tip so the coordinator can disposition the bound audit checkout. Used isolated Git metadata after the assigned worktree refused writes to its shared `FETCH_HEAD`. The original parked edits remain in their worktree.

**Next.** Local posts the fresh base/tip comparison and checks the queue. Compute completes attempt 05 and prepares the independently reviewable completion receipt. The coordinator handles the staging STOP and author escalation if required.
