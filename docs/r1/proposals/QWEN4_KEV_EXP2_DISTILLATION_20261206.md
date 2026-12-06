# Kev-0.8B paired distillation pilot

`local/20261206-05` · development only · uses the manifest and forecast
interchange from `local/20261206-04`. The two students begin from the same
verified Phase 1 Kev-0.8B checkpoint (seed 0, selected learning rate,
best Stage S checkpoint at pointer temperature 1). Freeze the same
base weights, tokenizer, runtime, BF16 and SDPA for both. The assigned
Compute worker keeps TASL-2 reserved for T1 and does not use deepthought2
for this pilot.

Both arms run on the identical audited Sweep 2 training examples with
valid aligned Qwen4 probability vectors. Report excluded training IDs
and per-task counts. Missing or invalid teacher targets have the same
consequence for both arms. A teacher prediction on a dev ID or an
unexpected ID stops the join. Preserve the teacher report's extraction
and training roster hashes. The dev targets stay out of fit.

Use seeds 0, 1 and 2, two epochs, micro-batch 8, effective batch 16,
LoRA and belief-head learning rates of 3e-5, the existing Track P
AdamW/cosine schedule and final optimizer step selection. Use the same
per-seed shuffle, order, optimizer steps and schedule for the two arms.
The direct arm uses the standard audit RPS plus cross-entropy. The
distillation arm adds 0.5 times KL(teacher || student). Fix the training
config before looking at dev, with no early stopping or dev calibration.
This comparison proceeds once the teacher's training predictions and
split checks pass, independently of its dev performance.

Compute stages the pinned Kev base and the captured Phase 1 checkpoint
from the Exp 1 roster's provenance. Supply a JSON base manifest with
`base_revision` and `files`, where every base directory file is named
and independently matched to the Phase 1 staged weight record. Record
the matcher and manifest digest in the independent launch receipt.
Use a fresh output directory for each seed. Run under the compatible
host's guardian GPU lock and normal journal procedure.

```sh
python -m r1.c3.train.kev_distill_pilot fit \
  --roster "$FROZEN_ROSTER_DIR" --roster-sha256 "$ROSTER_SHA256" \
  --teacher "$TEACHER_TRAIN_PREDICTIONS" --teacher-sha256 "$TEACHER_SHA256" \
  --checkpoint "$KEV_08B_STAGE_S_BEST" --base "$KEV_08B_PINNED_BASE" \
  --base-manifest "$BASE_MANIFEST" --base-manifest-sha256 "$BASE_MANIFEST_SHA256" \
  --gpu "$GPU_INDEX_OR_UUID" --gpu-lock "$HOST_GPU_LOCK" --lease-log "$LEASE_LOG" \
  --seed "$TRAIN_SEED" --out "$FRESH_SEED_DIR"
```

Record training receipt hashes, actual GPU-time, tokens and wall time.
Measure teacher-only inference cost from the Exp 1 training-row forecast
job. Report incremental training cost as distill minus direct by seed
and in aggregate, with lease and measurement boundaries disclosed.
Score both arms on the measured audit distribution. The same full dev
roster is offered to each seed and arm. Reports use the common valid
intersection and disclose invalid/missing forecasts and the per-task
row and start counts. The contrast is distillation minus direct RPS,
so negative is better for distillation. Use the Exp 1 search-start
bootstrap with all seeds paired in each draw. Intervals describe
search-start variation conditional on the three fixed training seeds.
Report every training seed and their mean, with pooled and equal-task
aggregates.

```sh
python -m r1.c3.train.kev_distill_pilot score \
  --roster "$FROZEN_ROSTER_DIR" --roster-sha256 "$ROSTER_SHA256" \
  --fit 0 "$SEED0_DIR" "$SEED0_FIT_SHA256" \
  --fit 1 "$SEED1_DIR" "$SEED1_FIT_SHA256" \
  --fit 2 "$SEED2_DIR" "$SEED2_FIT_SHA256" --out "$FRESH_SCORE_JSON"
```
