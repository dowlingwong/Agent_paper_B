# Track P P.4 phase 2 / A5 SFT authorization draft

`local/20261130-05` · desk base `7bfa1c902d9a6054e45117faa1e98e24a88551ed` · Tier E.
This stage binds evidence training, selection and calibration for the arms-frozen
record. It awaits G.5 completion, train/dev release, reviewed implementation,
an accepted exact-path preflight and the author's signature.

```text
approved: false
phase: 2
label: EVIDENCE (train/dev only, proposed)
run_id: <pending: reserve at author signature>
paper_commit: <pending: reviewed evidence caller and launch commit>
spec_sha256: <pending: project-signed exact launch spec>
data_spec_sha256: <pending: exact phase-2 data spec and release receipts>
phase1_run_id: trackp-p4-p1-20261122-a
T0_train_dev_receipts_sha256s: <pending: exact receipted sweep-1 and sweep-2 sources>
T1_train_dev_receipt_sha256: <pending: R1-T1-LABELS-UNSEAL>
split_and_tail_amendment_sha256s: <pending: exact published bindings>
per_suite_logging_review: <pending: P4 evidence prerequisite>
phase2_second_guard_preflight_sha256: <pending: accepted label-free receipt>
hardware: NVIDIA RTX 6000 Ada Generation
host: ucrtasl under zli538 (proposed)
P4_gpu_hours: <pending: exact roster, planning estimate and reporting threshold>
signed_by: <pending: author>
```

## Four operationally ready bases

| Base | Accepted scope of the successful phase-1 attempt | Phase-2 proposal |
|---|---|---|
| `kev-0.8b` | Attempt 5, sealed with no STOP, 1.0127 GPU-h, seal `c9175e28ed2331c802ea7539d9bfe8dfaf7ff8cd513895fff36777a399db3a79` | Primary A5 candidate |
| `kev-4b` | Attempt 3, seal verified, exit 0, 2.3719 GPU-h, seal `af34c67198fd4e4ddd2c91c0f3299d84a063e443e0ccf6c3526caa71d9b18e14` | Primary A5 candidate |
| `qwen3.5-0.8b-base` | Attempt 2, sealed with no STOP, 0.7404 GPU-h, seal `c2d4f6e1ec520110c0da2070366a962658e52e081bef015d9880b0da747cb3aa` | Smaller matched control, secondary |
| `qwen3.5-4b-base` | Attempt 2, sealed with no STOP, 2.3726 GPU-h, seal `afae9e92f371945986aa86e6ab15280ca1b0d3726d1856f3fad255fe0c928d0c` | Larger matched control, secondary |

The positive readiness receipts support carrying both Kev bases and both signed
controls at their reviewed runtime settings. Phase-1 results determine
operational eligibility and inform cost. For phase 2 choose the A5 base and data
variant by PRE-SELECT on released dev alone. Retain both Qwen controls and the
other Kev base's frozen entry for the declared secondary reporting.
The successful seals consumed 6.4976 GPU-h. All 12 phase-1 seal receipts consumed
10.4173 GPU-h, excluding the probe charges. Identify successful and failed
attempts separately. [0.8B Kev seal](https://github.com/dowlingwong/Agent_paper_B/blob/de2755df5/reports/20261129-11-round-status.md) ·
[0.8B Qwen seal](https://github.com/dowlingwong/Agent_paper_B/blob/4d4bacb9e/reports/20261129-20-kev4b-qwen08b-sealed.md) ·
[4B Qwen seal](https://github.com/dowlingwong/Agent_paper_B/blob/24f27c1bc/reports/20261129-22-round-kev4b-eint-dev-g5.md) ·
[4B Kev seal and phase-1 total](https://github.com/dowlingwong/Agent_paper_B/blob/49d34c254/reports/20261129-25-round-p4fix2-seal-g5.md)

## Train, select, calibrate

1. Verify the signed PREREG, S9 v2 split and R1-G5-TAILS-PREREG-AMEND.
   After G.5, bind T1 train/dev release and all table, target-law, G.1b noise,
   schema and receipt bytes. Use the declared sd-matched T1 targets in re-derived
   SFT bytes. The primary inputs include eligible MLGym additions. The S9 1GC
   outputs have a separate scope. Use the two T0 sources by the reviewed FEAT-ONE
   and provenance checks and R1-S2-LABELS-TRAINDEV-RELEASE for both sources.
   Bind R1-T1-A5-DECISIONS and `trackp_prompt_t1/1`, with its signed history
   and the bounded diff excerpt (1,200 characters, 40 lines, 160 characters
   per line, cut history before diff). Keep one PRE-SPLIT assignment across candidates,
   source/tier strata, the signed memory and duplicate-weight semantics, and
   the common PRE-DUP dev eligibility and per-node reference. The pooled T0
   variant includes sweep 1 and sweep 2. The sweep-2-only T0 variant excludes
   sweep 1. Hold the eligible G.5 train/dev basis fixed for both variants.
2. Propose the reviewed P.4 belief-only settings. Use soft-label RPS+CE, LoRA
   rank 16, learning rates 1e-5, 3e-5, 1e-4 with training seeds 0, 1 and 2 for
   each rate, effective batch 16, and dev-RPS early stopping. Bind exact weights,
   optimizer, epochs, tokenizer, prompts, kernel state and schedule. Mirror the
   reviewed phase-1 fit path with gradient checkpointing on both 4B bases, off
   on 0.8B bases, and verify fit on the combined prompts. Use a fresh checkpoint
   per declared run. For fold models exclude the held-out node or suite from
   all train, selection and calibration inputs and record each split digest.
3. On the common primary dev population, select with uncalibrated predictions
   using PRE-SELECT's equal-node mean RPS skill. The common base rate is the
   node's P3 sweep-2 train block for T0 or G.5 train block for T1. Exclude and
   list the same nodes for all candidates when a node has no scored dev row
   or zero base-rate RPS under R1-ARMS-DECISIONS. For ties to 1e-9, prefer
   sweep 2 only, then smaller Kev. Use the lowest seed
   at the selected rate for the deployable checkpoint under R1-ARMS-DECISIONS.
   Fit temperature on dev only after selection, with the declared non-inert
   population. Apply the same sequencing for folds. Freeze both secondary
   controls with the declared dev metadata.
4. **P4 per-suite prerequisite.** Before launch, prove the evidence caller
   emits train and dev counts, RPS skill, NLL, ECE (all-bins and top-1), PIT,
   interval width ratio, missingness and selection/calibration provenance per
   suite as well as the aggregate. Identify fold, node, source, tier, variant,
   arm, LR and seed. The phase-1 single-suite waiver in R1-P4-PHASE1-SIGNATURE (2)
   does not cover this work. Tier-E review with synthetic positive and
   refusal fixtures and the required full-suite comparison for code.
5. Seal the model, adapter/head, tokenizer and calibration, grid manifests,
   dev and suite reports, selected checkpoint provenance and timing. Hand the
   entries to the arms-frozen record. Test-label/evaluation metrics and
   offline test value await a distinct post-freeze stage and the explicit
   population releases. A6 is a separate P.5 decision after a passing B.7 gate.

## Ada capacity and second guard

Recommend one compatible, leased RTX 6000 Ada card per active job through the
reviewed `zli538` route. Bind exact runtime, host config, model storage, GPU IDs
and available scratch. Carry forward the approved prompt-replay harness
`897d83c8efa364ec2fdd37288241cc42e01d7274` and Ada P5 kernel, fresh E0
equivalence and timing receipts as the readiness basis. Recheck the exact
phase-2 runtime and per-card kernels before binding. Choose an empty eligible card first and attest free
memory and shared-card behavior as applicable. Seal stopped or lost attempts
and charge actual resource use under R1-CARD-SHARE and R1-NO-TIMEOUT.

The proposed grid contains 72 full-population fits (four bases × two variants
× three rates × three seeds), plus 360 Kev fold fits (seven T0 leave-one-node-out
and three T1 leave-one-suite-out folds × two Kev bases × two variants × nine).
Confirm the precise roster and any reusable identical bindings before signature.
Size the learning-curve jobs separately for feasible 250/500/1,000/2,000-row
points of the released populations, in addition to the full fit. Compute's
[accepted phase-1 timing record](../reports/trackp_p4_p5_timing_20261128/P4_P5_TIMING_20261128.md)
provides mean steady training seconds per step around 1.16/5.58 for Kev 0.8B/4B
and 1.17/5.80 for Qwen 0.8B/4B. Multiply each measured or projected step count
by its compatible per-step time, add staged loading, dev scoring, calibration,
learning-curve and seal time, report slot and GPU-hours separately, and give
the author a reviewed total and reporting threshold. Exact train/fold row and
token counts and memory for the combined path are pending. Phase 1's 40 GPU-h
reporting figure belongs to phase 1. R1-NO-TIMEOUT governs the new phase.

R1-P4-GUARD-FIX-2 requires live fetch at each evidence data call,
additions-only PLAN checking within the authorized P.4 scope, and byte
identity for the other bound authority and data files. The [accepted-with-minors
phase-1 re-check](../reviews/P4_FIX2_LABELFREE_PREFLIGHT_RECHECK_20261129.md) and
official check `93591d0c` establish that behavior for phase 1. The existing
`trackp.py sft-data --p4-phase1` caller is restricted to classified sweep 1 and
emits engineering data. Deliver and review the combined evidence caller and
its exact production path. Its label-free preflight must accept an allowed
PLAN append with a stale job clone and reject protected statement edits,
changed release/authority bindings, failed fetch, mismatched checkout and scope
creep. No global `main` freeze is needed after that path passes. Finalize one
project-signed spec and author-signed note on the code carrying the checked fix.

## Sign-off

The coordinator presents one stage decision covering the four bases, data
variants and folds, seed and budget roster, Ada runtime, targets, preflight,
suites and outputs. Any missing or mismatched pin, unreadable protected boundary,
scope violation, P4 log omission or incomplete required population stops before
read or release. Preserve diagnostics. Only after independent acceptance, the
label-free production check, G.5/T1 train-dev and the author decision does the
coordinator publish the final note. The draft supplies no launch command for
a phase-1-only caller.
