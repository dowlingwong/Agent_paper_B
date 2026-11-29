# E-INT next step after the Ada shape measurements

**Decision for the author · local/20261129-18.** Approve one bounded cap check at context
1536, then stop work on this E-INT configuration if the check fails to reproduce a packing-dependent
feasibility boundary. Keep a census behind a separate stage decision.

**Measured on one RTX 6000 Ada.** Sixteen two-update measurements selected context 1536 and
a 2240 MiB native allocator cap. In four fresh confirmations, all four cells completed. At context
1536, B alone reserved 2210 MiB (30 MiB below the cap) and A+B reserved 2156 MiB (84 MiB
below). B alone reserved 2354 MiB in the 18 GiB sweep. Its peak allocated bytes were identical
in the sweep and confirmation. This makes the high-cap reserved peak an unreliable predictor of
OOM at a lower cap. At context 2048, both layouts reserved 3144 MiB in the sweep. Both layouts
reached four rows in a dense attention microbatch, even though packing reduced the number of
microbatches. [Published shape record and receipts](../reports/paperc_eint_shape_20261129/RECORD.md)

| Choice | What it could answer | Estimated cost |
|---|---|---|
| **A. Refine the cap grid (recommended)** | At context 1536, try 2176 and 2208 MiB, two fresh processes per layout at each cap, at seed 61005. Both caps lie between the capped reserved peaks. A candidate needs both B attempts to hit CUDA OOM and both A+B attempts to finish. Confirm the highest qualifying cap, if any, with all four cells at each of seeds 61006 and 61007. A replicated boundary requires baseline, A and A+B to finish and B to OOM on both seeds. Infrastructure failures leave the check inconclusive. A finer context sweep could find another candidate, but the existing measurements show no reason to expand the grid before trying this small interval. | 8 two-update attempts, plus at most 8 confirmations. About 0.02–0.04 Ada GPU-h based on the prior 144-second lease for 20 attempts. Use the same model, ordered training targets and allocator on one empty leased card. Recheck the target and runtime bindings, and record actual lease time. Paper B has priority. |
| **B. Run the census at 1536 / 2240 MiB** | A matched four-cell development census can estimate the quality interaction on seeds with four valid held-out scores. With `Y` equal to negative held-out cross-entropy on the common validation targets, report `Y(A+B) − Y(A) − Y(B) + Y(base)`, coverage, and paired uncertainty where estimable. Report completion and OOM by cell and seed. The current confirmations supply no feasibility contrast, and the older development census found little within-seed loss separation. | 12 attempts (four cells × three seeds), each with 128 updates of 8192 targets. Budget roughly 0.2 GPU-h using the previous 559-second successful lease as a planning analogue, with actual cost dependent on the new cap and retries. Requires a reviewed launcher and new signed binding. |
| **C. Stop E-INT here** | Retain the equal-feasibility result at 2240 MiB and the development loss check. A boundary at another cap and the quality interaction at the selected point both remain open. | 0 additional GPU-h. |

**Decision requested.** *Approve the bounded E-INT cap check in A.* It tests the proposed mechanism
directly at lower cost than a census. Record the grid, seed block, stop rule and cost in the author
decision before Compute measures. Any reproducible split supports a proposal for a longer
development census. A cap-sensitive, unreplicated split supplies only a calibration finding.
The current unsigned draft stays pending. [PLAN authority](../PLAN.md#29-november-2026-d--d3a-signed-e-int-design-check-e-syn-development-study-author) ·
[Unsigned census draft](PAPERC_EINT_NEAR_CAP_AUTHORIZATION_DRAFT_20261129.md) ·
[Prior development census](../reports/paperc_eint_dev_census_20261129/RECORD.md)
