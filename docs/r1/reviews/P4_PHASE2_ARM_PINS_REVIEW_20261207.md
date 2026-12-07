# Independent tier-E review of the P.4 phase 2 arm pins

**Task** `local/20261207-03`. **Reviewed commit** `3b801b5019995fe58da2b8599f9dd755627116ae`.
**Published base** `f2d018fff83039b6b3decc55ffd03cb4358ad92b`.
**Reviewer** Independent tier-E reviewer, separate from the pin package author.

## Verified artifacts

- The candidate changes 24 files, all in the [pin package][draft]. Its manifest verifies 23/23
  entries and covers every package file apart from itself. The published exports, export subset and
  learning manifests verify 120/120, 94/94 and 160/160. I read the reviewed Git blobs and used a
  separate verifier written for this review.
- All 22 pins match the recalculated winning variants, learning rates and seed-0 selections from
  the ten published selection exports. The roster has one full-data A5, three full-data secondary
  fits, nine fold A5 fits, and nine calibrated fold companions. The `A5@lono:` and `A5@loso:`
  identifiers match [the freeze consumer][freeze]. The fold A5 choices follow each export's
  `primary_kev`.
- All 22 temperatures and calibration completion receipts hash to their grid-seal entries. I
  matched calibration to the selection, pre-calibration predictions and both build receipts, and
  recomputed each checkpoint tree hash from the grid seal's sorted checkpoint-relative path and
  digest pairs. The two build receipts and the selection and calibration bindings agree on each
  `data_sha256`. Each `best_manifest.sha256` matches the distinct selected checkpoint manifest
  hash in the grid seal, which [the D.3b binder][binder] checks. The published
  `a5_pin_binding` resolved each checkpoint and temperature pair exactly once and rejected
  all 22 changed-temperature negative controls.
- The [signed spec][spec] and [authorization note][note] hash to
  `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` and
  `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` respectively.
  The spec bytes match project-signed commit `4b79adc34be97353213ea36217c6b3340f44c43f`.
  The grid seal has 8,851 unique paths and SHA-256
  `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3`. The learning seal has
  1,872 unique paths and SHA-256 `0288f5e5590f88c385ea2da8847a968e2acd305b9deeeaec65b8f75c9f959a93`.
  The Ada host config and model registry match the signed data-caller snapshot. All 72 published
  learning completion receipts corroborate the staged registry file digests for the four models.
  The [primary pin][primary] binds the single selected `full/pooled/kev-4b-lr0.0001-s0/attempt-02`
  and its calibrated temperature under R1-P4-PHASE2-RETRY-A. All other selected fits use
  `attempt-01`.

## Verified decision text

The [draft][draft] matches [PLAN §10][plan] and the signed P.4 note. Both primary Qwen control
readouts are the fresh LayerNorm plus linear head under R1-CONTROL-READOUT. The secondary bin-token
reporting row remains pending its own reviewed artifact binding and applicable release. A5 uses the
native Kev readout from selection, with descriptive reporting in the readout comparison. The
`suite:autoresearch` leave-one-suite-out STOP is recorded under R1-BX-D8-CONFIRM-V31, and the
MLAgentBench and MLGym fold pins are present. Learning curves remain secondary development
diagnostics and the full-grid choice determines the primary P.4 arm. The draft keeps test and
evaluation release, the proof checks and single gate read, and the D.3b smoke and launch conditions
in their prescribed order.

Review used published train/dev-stage metadata and local metadata checks. Compute still verifies
the staged private bytes when assembling the full freeze record. No labels, test or evaluation
values were accessed.

**FINAL VERDICT: ACCEPTED @ `3b801b5019995fe58da2b8599f9dd755627116ae`.**

[draft]: ../reports/trackp_p4_arm_pins_20261207/ARMS_FREEZE_DRAFT.md
[primary]: ../reports/trackp_p4_arm_pins_20261207/full/kev-4b.json
[plan]: ../PLAN.md#10-open-decisions
[note]: ../authorizations/trackp_p4_phase2_20261206.md
[spec]: ../../../r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json
[freeze]: ../../../r1/c3/arms_freeze.py
[binder]: ../../../r1/c3/d3/learned.py
