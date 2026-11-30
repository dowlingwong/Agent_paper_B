# E-INT design check and Ada measurement brief

Task `local/20261129-16` under [R1-PAPERC-EINT-DESIGN-CHECK](../../docs/r1/PLAN.md#29-november-2026-d--d3a-signed-e-int-design-check-e-syn-development-study).
Desk base `76f7d6055d4486c508dd6fe1e8d8dd135d088bef`.
The existing smoke and development runs provide the loss check. Compute owns the new memory
measurements, with Paper B taking priority on Ada.

## Held-out loss

The runner reports **mean next-token negative log-likelihood in nats per eligible target**.
`eint_batches.batch_loss` converts logits to FP32 and sums PyTorch cross-entropy over
non-padding targets. `validate` uses the same evaluation context (512), unpacked validation
batches and first 65,536 development validation targets for every cell, then divides by 65,536.
The negative of this quantity is the specified quality outcome. [Scoring source](../src/paperc/eint_batches.py)

| Published baseline, seed 61005 | Training targets | Validation nats/target |
|---|---:|---:|
| Smoke, both identical repeats after update 1 | 8,192 | 159.71804189682007 |
| Development after update 128 | 1,048,576 | 20.38709370791912 |

The two authorized runs agree on cell, seed, seeded initial-weights digest, data and validation
target digests, GPU model, allocator cap, Torch/CUDA versions and the scored denominator.
The loader is byte-identical at the two launch pins. The launcher diff changes authorization
routing only. The seeded document order, batch layout, loss and optimizer are the same.
The smoke has a shorter training stream; the code makes it the first update of the longer run.
The 128-update receipt records 128 increments of 8,192 training targets. Held-out loss fell by
**139.33094818890095 nats/target (87.24%)** from the first observed endpoint. The receipts give two
training endpoints. The per-update logs only account for tokens, so they cannot establish
monotonicity or when the improvement occurred.
[Smoke](../../docs/r1/reports/paperc_eint_smoke_20261129/RECORD.md) ·
[Development](../../docs/r1/reports/paperc_eint_dev_census_20261129/RECORD.md)

At 128 updates the four cells are close *within* each seed: 20.3865–20.3961 at 61005,
19.7404–19.7459 at 61006 and 20.6546–20.6666 at 61007. A uniform distribution over 8,192
tokens scores 9.0109 nats/target. The 61005 baseline's 20.3871 nats is 29.4124 bits and implies
geometric mean true-token probability about 1.40 × 10⁻⁹. That scale is possible with the
runner's tied output weights: default-initialized embeddings feed the residual stream and
the unscaled output projection uses those same weights against layer-normalized activations.
Confident wrong predictions can then be very costly under cross-entropy. This is a
mechanistic hypothesis for the high absolute loss. No receipt includes logits or probability
calibration. The receipts establish learning between the two recorded endpoints and a weak
absolute held-out score relative to uniform. [Model and optimizer source](../src/paperc/eint_census.py)

## Short Ada measurements for Compute

1. Check the launch ledger and live attempt IDs before leasing one empty RTX 6000 Ada using
   the canonical per-card lease from the published E-INT binding. Yield to D.3a and other
   Paper B work. Reproduce the published staging receipt from the clean checkout
   `18cd410597822759d8e029eb9eec6be353d35549` and the same Ada interpreter and native allocator.
   Use a fresh measurement namespace and record the exact diagnostic driver and its digest
   with the receipts. This plan calls for short shape measurements under the design-check row.
   The approved historical census launcher and its fixed note remain the authority for that run.
   [Staging and lease procedure](PAPERC_EINT_ADA_BINDING_20261129.md)
2. On the same card UUID, measure context lengths **512, 1024, 1536 and 2048**, packed and
   unpacked, twice per setting in fresh processes. Use seed 61005, the first two real 8,192-target
   training updates, AdamW at 3e-4, four rows per microbatch, BF16 autocast with caching disabled,
   math SDPA, the existing six-block model and its 2,048-entry position table. Use the original
   18 GiB allocator setting to measure the unconstrained shape in this range. Keep data, target
   ordering, precision, optimizer configuration and device fixed.
3. Use the pinned `Model`, `train_update`, `documents` and `updates` functions. Verify the data
   with the pinned manifest, set the native allocator cap and reset peaks before constructing the
   model, call two optimizer updates and synchronize CUDA. Check that each update used 8,192
   targets and that the ordered target digest matches across all lengths and packing flags.
   From the same update's segment metadata, report each layout's row counts, max rows and
   number of microbatches; keep target IDs out of the measurement record. Check that each
   layout reached four rows. The second update includes initialized optimizer state. Report
   the allocated and reserved peaks for each update and the maximum reserved over the whole
   process, including model initialization. Also record runtime, GPU identity and driver,
   source and target digests, lease time, process-memory samples and launch/exit status.
   Process-memory readings describe total device use. The proposed cap applies to native
   allocator bytes.
4. Select B's context and the common allocator cap in integer bytes from those measurements.
   Consider 2048, 1536 and 1024 in that order. At a candidate context, find the lowest multiple
   of 64 MiB that exceeds both baselines' and both packed-B repeats' largest reserved peak by
   at least 64 MiB. Use it to test a possible packing-dependent boundary only when it is at least
   64 MiB below the smaller unpacked-B peak. If none meets that rule, use 2048 as the provisional
   B context. Round 1.05 × the larger unpacked-B peak up to the next 64 MiB for a near-cap
   calibration, provided both baselines and packed-B fit and the two unpacked-B peaks are each
   at least 90% of the proposed cap. The prior 3,296,722,944-byte peak would give **3,489,660,928
   bytes (3,328 MiB)** by this fallback rule if remeasured. The receipt is required to select a cap.
5. Confirm the candidate with one fresh two-update attempt each at baseline, A, B and A+B under
   the proposed common cap. Record all four attempts, classify CUDA OOM and infrastructure losses
   separately, and report whether the near-cap or differential criterion held. If a shape, digest
   or receipt check fails, the repeat peaks disagree with the chosen criterion, or the short
   confirmation reproduces equal feasibility, report the limitation before any next stage. The
   prior full census already showed identical B and A+B reserved peaks on every seed. Both formats
   build dense padded attention at a full four-row shape; packing can reduce the number of
   microbatches without changing the largest allocation. A non-separating cap is evidence about
   headroom, with no demonstrated packing-dependent feasibility boundary.

The requested sweep is 16 fresh two-update attempts plus at most four two-update confirmations.
The existing same-seed receipts answer the endpoint loss question. A later trajectory check
would need distinct measurements and was not required to establish this decrease. Give Local
the measurement receipt and its SHA-256, the selected context and cap, and the observed feasibility
of the four confirmations. The follow-up census draft stays pending until those results can be
bound and the author approves the stage. [Unsigned follow-up draft](../../docs/r1/proposals/PAPERC_EINT_NEAR_CAP_AUTHORIZATION_DRAFT_20261129.md)
