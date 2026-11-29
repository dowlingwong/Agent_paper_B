# Paper C E-INT Ada development census authorization draft

R1-PAPERC-EINT-CENSUS and `local/20261129-10` bind the
[development specification](../../../paperC/census/eint_ada_development_bound_20261129.json)
to the four-cell comparison in the [next-phase runbook §5](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#5-fixed-memory-variable-length-sequence-census).
This is a development census of whether the batching edit changes the feasibility or held-out
quality of the longer context under a fixed allocator cap and effective-token budget.

## Reviewed smoke prerequisite

The smoke on `main` at `30c09003f3c918d3253f5b81ddbfed089b50d68e` passed both
fresh baseline repeats at seed `61005`. The repeats agreed on validation loss and target
digests, observed the expected token counts and the runner PID in the memory sensor, stayed
within the cap and passed the receipt checks. The launch runtime's fresh CPU staging receipt
matched the reviewed binding receipt byte for byte.

| Published artifact | SHA-256 |
|---|---|
| [Smoke record](../reports/paperc_eint_smoke_20261129/RECORD.md) | `e992c1e940b80f5fc9065891feef78df2024b63c093409322b58b05601e8b22d` |
| [Smoke review, ACCEPTED WITH MINORS](../reviews/PAPERC_EINT_SMOKE_REVIEW_20261129.md) | `95905717341065d79fa751bb9bd35df7e770656175331391921e570d9ec0f0aa` |
| [Repeat 1 checksum list](../reports/paperc_eint_smoke_20261129/smoke-20261129-a/repeat-1/SHA256SUMS) | `c4144f096836a95633ef76bc7e92216a9715de1742895cb07949d34e91f22265` |
| [Repeat 2 checksum list](../reports/paperc_eint_smoke_20261129/smoke-20261129-a/repeat-2/SHA256SUMS) | `8c11a33306cbfe8608c6231c57156ba2f598e63eb5aa9bcc97793ee95176a2f7` |
| [Ada staging receipt](../reports/paperc_eint_staging_20261129/binding-receipt.json) | `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` |

## Fixed comparison and execution

| Cell | Batching | Training context |
|---|---|---:|
| `baseline` | One segment per padded row | 512 |
| `A` | Pack consecutive segments in order, with segment boundaries enforced | 512 |
| `B` | One segment per padded row | 2,048 |
| `A+B` | Pack consecutive segments in order, with segment boundaries enforced | 2,048 |

The spec orders all 12 cell and seed pairs by seed (`61005`, `61006`, `61007`),
with `baseline`, `A`, `B` and `A+B` within each seed. Each complete attempt uses
128 updates of 8,192 loss-bearing targets for 1,048,576 training targets. All cells
use the same held-out development target stream of 65,536 targets, context 512 and
scoring code. The spec binds the shared seed initialization, data manifest and stage
receipt. The PyTorch native caching allocator cap is 18 GiB (`19,327,352,832` bytes).

Under `compute/20261127-28`, use one empty RTX 6000 Ada card under `zli538` through
the [staging, attempt and receipt procedure](../../../paperC/docs/PAPERC_EINT_ADA_BINDING_20261129.md).
The smoke recorded card UUID `GPU-3719bd35-06de-4674-7c7a-e56136fed589`. Check Paper B
placement, the attempt ledger and the card's current occupancy and canonical lease before
submission. Recompute the CPU staging receipt in a fresh directory on the launch runtime and
require byte equality. Give each authorized attempt its own fresh receipt directory.

Paper B has priority on Ada. If P.4 or D.3 needs the card, yield at the next safe point.
Seal any unfinished attempt as infrastructure, charge its actual cost and repeat the same
cell and seed in a fresh directory after the next lease check, under the same bindings.

## Readout and records

- List completion, OOM, other failures by cause and missing attempts for every planned seed
  and cell. Compare `B` with `A+B` on matched seeds for completion within the cap. Keep
  infrastructure losses separate from cell outcomes.
- Charge wall time and lease-held GPU-seconds for every attempt. Record real targets per
  update, batching order and accumulation, target digests, throughput, peak allocated and
  reserved memory, sampled process memory, exit status and the receipt checksums.
- For each seed with four valid finite scores and matched receipt identities, calculate
  `Y(A+B) - Y(A) - Y(B) + Y(baseline)` with `Y` equal to negative held-out cross-entropy.
  Report the covered seeds, their paired interactions and the mean. Use the sample standard
  error across paired interactions with at least two covered seeds. With one covered seed,
  report uncertainty as unestimated. With zero, report the interaction as unestimated.
  Retain all seeds in the feasibility table and limit the quality reading to covered seeds.
- Before proposing a descriptive sequential run, check baseline repeatability, measurable
  headroom and whether the first edit changes a legal follow-up's feasibility or quality.
  Report speed as systems headroom and keep an inconclusive census descriptive.

## Launch binding STOP

At the pinned code commit below, `eint_census._launch_note` reads only
`docs/r1/authorizations/paperc_eint_census_20261127.md` on current published `main` and
requires one exact `spec_sha256`. The [signed smoke note](../authorizations/paperc_eint_census_20261127.md)
already occupies that path and authorizes the smoke digest. The pinned runner refuses the
development digest with the published note and ignores a second path. The shared key parser
also rejects duplicate keys.

The coordinator owns the next dispatch after recording this STOP. Recommend a scoped,
independently reviewed authorization-path change that selects a distinct fixed development
note by phase while preserving the signed smoke path and its receipts. Review refusal cases
and the exact runtime and development spec re-pins before routing the new binding for
publication. The P.4 `sft-data` main freeze applies to publication. The fields below identify
the current reviewed specification and launch pin for the draft review.

```text
task: local/20261127-20
approved: false
paper_commit: fc4a504d87ed6d6b5c5f0d04a510046e6a50251a
spec_sha256: 95595fad19a7adcb366c7a4746e72d45bc9745344ceb3f61d127a6f61a610805
review: 43de15f83b7cf560840a087f5fd972a2b9cc666e4b1518c3e43d850fb1a1434a
```
