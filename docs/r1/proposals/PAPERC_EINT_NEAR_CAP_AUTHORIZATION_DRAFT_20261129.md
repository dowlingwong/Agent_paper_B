# E-INT near-cap development census authorization draft

```text
approved: false
task: local/20261129-16
phase: development-near-cap
paper_commit: PENDING_REVIEWED_LAUNCH_COMMIT
spec_sha256: PENDING_MEASUREMENTS_AND_SPEC
review: PENDING_FINAL_REVIEW
run_id: PENDING_NEW_ID
```

The author is asked to consider a small development-only 2 × 2 census after the Ada
measurement. The [design check](../../../paperC/docs/PAPERC_EINT_DESIGN_CHECK_20261129.md)
defines the short measurement and the deterministic selection rule for the new memory cap
and B context. The previous development census completed 12/12 with ample headroom. The
purpose here is to determine feasibility near a common cap. If calibration shows no useful
packing-dependent boundary, bring the measurement back for a design decision.

| Binding | Draft value |
|---|---|
| Ada measurement receipt | PENDING, including the four confirmation receipts |
| Cap | PENDING receipt, one integer byte limit on the native CUDA caching allocator for all attempts |
| Contexts and packing | baseline 512 unpacked, A 512 packed, B selected context unpacked, A+B selected context packed |
| Host | One empty RTX 6000 Ada under the approved E-INT account and canonical per-card lease. Record one UUID and driver for the matched block. Paper B has priority. |
| Runtime and model | Published E-INT model, optimizer, precision, staging environment and seeded initialization. Pin the measured runtime receipt, model, loader and launch code, and re-verify staged bytes before CUDA. |
| Data and budget | Same verified ClimbMix manifest and tokenizer, seeds 61005–61007, 128 updates of 8,192 eligible targets per attempt. Common 65,536 development validation targets at context 512. Bind train and validation stream identity. |
| Planned attempts | 12 in a fresh run namespace, four cells for each of three seeds. Storage, lease and job IDs are checked before launch. |
| Outcome and coverage | Report each cell's completion, CUDA OOM, infrastructure loss or missingness. Compare B with A+B at each seed. Compute negative held-out CE interaction only on matched seeds with four complete finite scores. Report covered seeds, individual interactions, mean and sample SE where at least two seeds are eligible. Charge all observed wall and lease time. |

Before any census launch, Local fills the draft and builds a distinct reviewed spec and fail-closed
launch path for this phase with fixed published-note routing. The current runner only accepts its
fixed smoke and development phases and hard-codes the old contexts. The final reviewed note binds the
new clean checkout, spec digest, review digest and run ID. The coordinator publishes after the
author approves the new stage. Until then Compute's authority is the short measurement in
R1-PAPERC-EINT-DESIGN-CHECK.
