# `compute/20261215-11` — SGD-DL per-run cost, checkpoint/restoration specification and fork-block budget (desk, engineering)

**Task ID, base SHA and next action stated before work.** Task `compute/20261215-11` (card on
`origin/coord/coordinator` `720b060e9a79023f15eef93173a632c7a0f63777`, DACBench step 1/3 dispatch);
authority PLAN §10 15 Dec (e) `R1-BC-DACBENCH` on `origin/main`
`0a295f7b3fd0f3f314762244eb18935f8afd8eea`, runbook §4E order 3, archived
`docs/r1/references/DACBench_study.md`. Planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`). Base for this deliverable: `origin/coord/compute`
`683585758d821bf352ac2cb5c1c40c9c25c3aa7c` (after the job-b STOP report of the same round).
**Next action stated before work:** read the DACBench definitions, study and host facts; produce
the analytical per-run cost on our hosts, checkpoint size/frequency, exact paired-replay
restoration specification and fork-block budget estimate; publish on a task branch and report;
no GPU/CPU training run, lease, launch or protected read.

## Result (five lines)

- **Cost model (desk estimates, no training run).** The proposed network has **60,362** FP32
  parameters. One training epoch over 45,000 records is 1.52396 TFLOPs (3× forward estimate);
  a complete paired root is **20 epoch units** (5 shared epochs + 3 rates × 5 branch epochs) =
  **31.61 TFLOPs** including 20 fixed-order validation passes. Planning bands (not measurements):
  RTX 4090 on TASL-7/TASL-2 and RTX 6000 Ada on Ada about **0.5 / 1.5 / 4.0 s per epoch**
  (optimistic / central / conservative) = **0.0083 / 0.0222 GPU-h per root**; GTX TITAN X on
  deepthought **1.5 / 3.0 / 8.0 s per epoch** = **0.0167 / 0.0444 GPU-h per root**. CPU fallback:
  TASL-7 (Ryzen 9 7900X) **15 / 45 s per epoch** = **0.0833 / 0.25 CPU-h per root**; deepthought
  (2× Xeon E5-2630 v4) **30 / 60 s per epoch** = **0.1667 / 0.3333 CPU-h per root**. A 100-root
  block is therefore 0.83 / 2.22 GPU-h on a 4090 or 6000 Ada, 1.67 / 4.44 h on a TITAN X,
  8.33 / 25 CPU-h on TASL-7 CPU and 16.67 / 33.33 CPU-h on deepthought CPU (central /
  conservative). These are analytical planning bands; a measured pilot on the chosen host/device
  is required before any stage budget is frozen.
- **Checkpoint size and frequency.** FP32 model (weights + biases) = 241,448 B; momentum buffer =
  241,448 B; model + momentum = **482,896 B (0.46 MiB)**. The full pre-fork restore bundle
  (tensor state + explicit remaining epoch batch-order arrays of 5 × 180,000 B + metadata/RNG
  under 64 KiB) is **1,448,432 B (1.38 MiB) per root**; the all-ten-epoch batch orders bundle is
  about 2.3 MiB. **One immutable pre-fork checkpoint per root after epoch 5, before drawing epoch
  6**; branches load it read-only and never overwrite it. No per-batch checkpoints; branch
  checkpoints are optional diagnostics only under separate paths. Storage is about **138 MiB per
  100 roots** (265 MiB bundle-only for 192; 530 MiB for 384; about 270 / 541 MiB including
  batch-loss traces).
- **Exact paired-replay restoration specification** (section 4): save the 6 parameter tensors and
  6 momentum tensors in FP32, the optimizer state/counters and param-group hyperparameters,
  train/eval mode flags, Python/NumPy/PyTorch/device RNG states, the explicit ordered batch
  indices and batch bounds for every remaining epoch, scheduler state explicitly `None`,
  augmentation explicitly none, and the precision/determinism flags, code/package/device/thread
  pins. Checkpoints are taken only at epoch boundaries; restore verifies every pin and checkpoint
  hash, restores all state, sets the branch epoch-6 rate from the action and 0.01 for epochs 7–10,
  and records a pre-action state digest. The restore gate is **2 distinct engineering roots ×
  3 actions × (1 uninterrupted trace + 2 fresh restores) × 5 branch epochs + 2×5 shared epochs =
  100 epoch units = 5 complete-root equivalents** (shared epochs counted once per root; the
  uninterrupted traces fork from the live epoch-5 state — rerunning them from scratch per action
  would make the gate 120 epoch units = 6 root equivalents); require zero-tolerance identical pre-action state,
  batch indices, counters, tensor bytes and loss traces through epoch 10, unchanged sibling state
  and test-loader denial; stop qualification on the first mismatch.
- **Fork-block budget estimate.** Cost scales linearly at **20 epoch units per complete root**.
  Examples (central / conservative): 16 roots = 0.13 / 0.36 GPU-h on 4090/Ada; 64 roots =
  0.53 / 1.42; 192 roots = 1.60 / 4.27; 384 roots = 3.20 / 8.53. On a TITAN X those become
  0.27 / 0.71, 1.07 / 2.84, 3.20 / 8.53 and 6.40 / 17.07 GPU-h. The restore gate costs
  0.042 / 0.111 GPU-h on 4090/Ada (0.083 / 0.222 on TITAN X; 0.417 / 1.25 h on TASL-7 CPU).
  Illustrative paired-mean sizing at 80% power, two-sided α = 0.05: N ≈ 7.85(σ_Z/δ)^2 roots
  (8 ideal / 9 with 10% attrition at δ = σ_Z; 32 / 35 at 0.5σ; 71 / 79 at σ/3; 126 / 140 at
  0.25σ; 197 / 219 at 0.2σ). A pilot of 16–32 roots would give first rough variance/switch
  estimates; the final counts, precision target and caps are a design/coordinator decision.
- **Reconciliation with `writer/20261215-02` design v1** (`DACBENCH_DEFINITIONS_20261215.md`,
  sha256 `63eaf01f33c75cc4983bed77438e3fe278a0bb870103318cfd4e668e5261586e`): the network, split
  45,000/5,000, batch 128, one shuffle per epoch, FP32, momentum SGD, rates (0.001, 0.01, 0.05),
  epoch-5 checkpoint, continuation 0.01 and 5 branch epochs all match; "20 training epochs per
  complete root" matches 5 + 3×5. I propose no scientific change; I add explicit saved batch-order
  arrays, a pre-action state digest, concrete deterministic flags/pins, restoration failure rules
  and this timing/storage budget. Validation is assumed once per epoch (20 passes); if design
  validates less often the cost falls by <4%. No GPU run, lease, launch, protected read or
  signed-file change; no stage is authorized by this costing.

## 1. Costed configuration (matches design v1)

CIFAR-10 official training records only, canonical file order: first 45,000 training, last 5,000
validation; official test split reserved and never loaded by this wrapper. RGB values divided by
255, no augmentation, batches of 128 including the last partial batch, one shuffle per training
epoch. Architecture: two 3×3 convolution blocks (stride 1, padding 1, bias), 32 then 64 channels,
ReLU and 2×2 max pool (stride 2), flatten 4,096 → 10-logit linear head. Full-precision
deterministic FP32, mean cross entropy, no dropout, mixed precision, TF32 or scheduler. Momentum
SGD: `b0=0`, `b' = 0.9 b + grad`, `w' = w - eta b'`, no dampening/decay/Nesterov. Rates
(0.001, 0.01, 0.05); 0.01 for epochs 1–5; checkpoint after epoch 5; fork all three rates for
epoch 6; continuation at 0.01 through epoch 10.

| Quantity | Exact value / calculation |
|---|---:|
| Conv1 weight + bias | 864 + 32 = 896 |
| Conv2 weight + bias | 18,432 + 64 = 18,496 |
| Linear weight + bias | 40,960 + 10 = 40,970 |
| Total parameters | **60,362** |
| Forward MACs per sample | 5,644,288 (conv1 884,736 + conv2 4,718,592 + linear 40,960) |
| Forward FLOPs per sample | 11,288,576 (one MAC = 2 FLOPs; biases/ReLU/pool excluded) |
| Training FLOPs per sample | 33,865,728 (forward + backward ≈ 3× forward) |
| Training FLOPs per epoch (45,000) | 1.52395776 TFLOPs |
| Validation FLOPs per pass (5,000) | 56.44288 GFLOPs (forward only) |
| FLOPs per complete root | 30.479 TFLOPs training + 1.129 TFLOPs validation = **31.608 TFLOPs** |
| Train/val batches per epoch/pass | 352 (last 72) / 40 (last 8) |
| Raw uint8 data per training epoch | 138,240,000 B (131.8 MiB) |
| Raw uint8 data read per root | 2.765 GB train + 0.307 GB validation = 3.072 GB |
| CIFAR-10 60k records, raw uint8 | 184,320,000 B (175.8 MiB); train+val 153,600,000 B |
| If preloaded as float32 | 552,960,000 B train + 61,440,000 B val (~586 MiB) |

## 2. Per-host timing and fork-block budget (desk bands)

Host facts are read-only captures at 2026-12-15T22:38–22:39Z plus a deepthought scheduler probe
at 22:45:06Z in `evidence/host_facts.txt` (TASL-2 unreachable; Ada SSH banner timeout, so Ada use
is from the 13 Dec inventory `reports/20261213-03-d3c-launch-readiness/evidence/host_inventory.txt`). No
training benchmark was run. `t_epoch` includes one training epoch plus one fixed-order 5,000-record
validation pass. GPU lower bound is `training epoch FLOPs / FP32 peak` and excludes data/launch
overhead; planning bands account for single-process loader/Python/batch overhead and older
hardware. Treat these as planning ranges to be replaced by a measured pilot.

| Host / device | Lower bound s/epoch | Optimistic / central / conservative s/epoch | Root h central / cons | 100-root h central / cons |
|---|---:|---:|---:|---:|
| TASL-7 RTX 4090 24 GB (shared: 2 foreign apps, 11,960 MiB) | 0.0184 | 0.5 / 1.5 / 4.0 | 0.0083 / 0.0222 | 0.833 / 2.222 |
| TASL-2 RTX 4090 24 GB (unreachable in host_facts.txt; 13 Dec inventory) | 0.0184 | 0.5 / 1.5 / 4.0 | 0.0083 / 0.0222 | 0.833 / 2.222 |
| Ada RTX 6000 Ada 48 GB (shared; 13 Dec inventory) | 0.0167 | 0.5 / 1.5 / 4.0 | 0.0083 / 0.0222 | 0.833 / 2.222 |
| deepthought GTX TITAN X 12 GB (4 cards 0 MiB at 22:39Z) | 0.2482 | 1.5 / 3.0 / 8.0 | 0.0167 / 0.0444 | 1.667 / 4.444 |
| deepthought2 L40S 46 GB (optional row; both cards show other memory) | 0.0166 | 0.5 / 1.5 / 4.0 | 0.0083 / 0.0222 | 0.833 / 2.222 |
| TASL-7 CPU: Ryzen 9 7900X 12C/24T | n/a | 10 / 15 / 45 | 0.0833 / 0.2500 | 8.333 / 25.000 |
| TASL-2 CPU: Intel Core i9-14900KF (32 logical CPUs; CPUs 8–11 excluded → 28 usable; provisional) | n/a | 10 / 15 / 45 | 0.0833 / 0.2500 | 8.333 / 25.000 |
| deepthought CPU: 2× Xeon E5-2630 v4 40T (≤16 threads) | n/a | 20 / 30 / 60 | 0.1667 / 0.3333 | 16.667 / 33.333 |
| deepthought2 CPU: EPYC 9335 128T (optional) | n/a | 6 / 10 / 30 | 0.0556 / 0.1667 | 5.556 / 16.667 |

**Fork-block budget table** (20 epoch units per complete root; storage is the pre-fork restore
bundle; GPU rows use the RTX 4090/RTX 6000 Ada band):

| Roots N | Epoch units | Total TFLOPs | Pre-fork storage MiB | 4090/Ada GPU-h central / cons | TITAN X GPU-h central / cons | TASL-7 CPU-h central / cons |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 320 | 505.7 | 22.1 | 0.133 / 0.356 | 0.267 / 0.711 | 1.333 / 4.000 |
| 32 | 640 | 1,011.5 | 44.2 | 0.267 / 0.711 | 0.533 / 1.422 | 2.667 / 8.000 |
| 64 | 1,280 | 2,022.9 | 88.4 | 0.533 / 1.422 | 1.067 / 2.844 | 5.333 / 16.000 |
| 100 | 2,000 | 3,160.8 | 138.1 | 0.833 / 2.222 | 1.667 / 4.444 | 8.333 / 25.000 |
| 192 | 3,840 | 6,068.7 | 265.2 | 1.600 / 4.267 | 3.200 / 8.533 | 16.000 / 48.000 |
| 384 | 7,680 | 12,137.5 | 530.4 | 3.200 / 8.533 | 6.400 / 17.067 | 32.000 / 96.000 |

Wall-clock on one 4090 or 6000 Ada: serial 20 epoch units/root (same as GPU-h); if all three
branch epochs run concurrently on three free devices, a root needs 5 shared + 5 branch epochs =
10 epoch units of wall time (96 roots: ~24 min central / 64 min conservative at 1.5/4.0 s per
epoch), while the compute cost remains 20 epoch units. **Restore qualification gate** costs 100
epoch units = 5 root equivalents: 0.0417 / 0.1111 GPU-h on 4090/Ada, 0.0833 / 0.2222 on
TITAN X, 0.4167 / 1.25 CPU-h on TASL-7 CPU, 0.8333 / 1.6667 CPU-h on deepthought CPU.
A development block and an evaluation block cost the same per root; ridge predictor fitting on
root features is negligible CPU time (<1 s) and is not included in epoch hours.

**Illustrative paired-mean sizing** (two-sided α = 0.05, 80% power, normal approximation
N ≈ (1.96 + 0.8416)²(σ_Z/δ)² = 7.85(σ_Z/δ)²; not a binding count; inflate for attrition,
coverage and non-normal/t intervals; switch prevalence may require more roots):

| δ / σ_Z | Ideal roots | With 10% attrition | 4090/Ada GPU-h central / cons (ideal / with attrition) |
|---:|---:|---:|---:|
| 1.0 | 8 | 9 | 0.067–0.075 / 0.178–0.200 |
| 0.5 | 32 | 35 | 0.267–0.292 / 0.711–0.778 |
| σ/3 | 71 | 79 | 0.592–0.658 / 1.578–1.756 |
| 0.25 | 126 | 140 | 1.050–1.167 / 2.800–3.111 |
| 0.20 | 197 | 219 | 1.642–1.825 / 4.378–4.867 |

A 16–32 root pilot would give first rough estimates of paired variance and switch prevalence
(relative SD uncertainty ~18% at 16 roots and ~13% at 32 roots; worst-case switch-prevalence SE
≤0.5/√N), but the design/coordinator chooses the pilot count, target precision, host, caps and
failure handling; this report reserves nothing.

## 3. Checkpoint size, format and frequency

One pre-fork checkpoint per root, taken **after epoch 5 and before drawing epoch 6**. Branches
load it read-only; it is never overwritten. No per-batch checkpoints. Optional branch-final
weights (3 × 241,448 B = 724,344 B = 0.691 MiB/root) are diagnostics only under separate paths and are not
needed for the endpoint.

| Bundle | Bytes | MiB | Notes |
|---|---:|---:|---|
| Model weights + biases (6 FP32 tensors) | 241,448 | 0.230 | conv1 896, conv2 18,496, linear 40,970 params × 4 B |
| Momentum buffer (6 FP32 tensors, same shapes) | 241,448 | 0.230 | `b0=0` at root start; stored for all params |
| Model + momentum tensor state | 482,896 | 0.461 | minimum restore state |
| Explicit train order, one epoch (45,000 × uint32) | 180,000 | 0.172 | one permutation per epoch |
| Explicit branch epoch orders 6–10 (5 epochs) | 900,000 | 0.858 | primary exact data-order record |
| All ten epoch orders (1–10) | 1,800,000 | 1.717 | for full uninterrupted-trace replay if needed |
| Metadata + RNG states + counters + loss history | < 65,536 | <0.063 | schema, pins, seeds, counts, batch-loss trace 28,160 B |
| **Pre-fork restore bundle (tensors + epochs 6–10 orders + metadata)** | **1,448,432** | **1.381** | storage budget used below |
| Minimal checkpoint (tensors + small metadata, no orders) | 486,992 | 0.464 | only if orders are regenerated and verified |
| All-ten-epoch-orders bundle | 2,348,432 | 2.240 | recommended for the unrestricted trace check |
| Optional per-example validation losses (5,000 × 20 × FP32) | 400,000 | 0.381 | only if diagnostics need per-example values |

Per-root batch loss trace is 7,040 float32 values = 28,160 B. Per 100 roots the pre-fork bundle
plus traces/logs is ~141 MiB; 192 roots ~270 MiB; 384 roots ~541 MiB. Dataset staging is a
one-time ~165–180 MiB CIFAR-10 archive plus digests; no float32 preload cache is required (if
used, ~586 MiB per host). Checkpoint frequency rule: epoch boundary only (mid-epoch checkpointing is out of
scope and must be refused unless a future schema and replay gate explicitly support it).

## 4. Restoration specification for exact paired replay (`sgd_dl_checkpoint/v1`)

The design v1 restoration gate requires two distinct engineering roots, each action restored
twice from fresh checkpoints and compared with an uninterrupted trace for that action, with zero
tolerance on the pinned stack. The following specification makes that test concrete; it adds no
scientific change and stops qualification on the first mismatch.

**What is saved (all mandatory).**

1. **Model state.** All six FP32 tensors with exact shapes: `conv1.weight [32,3,3,3]`,
   `conv1.bias [32]`, `conv2.weight [64,32,3,3]`, `conv2.bias [64]`, `fc.weight [10,4096]`,
   `fc.bias [10]`; model and every submodule mode (`train`/`eval`; training mode at epoch 5
   boundary); no buffers exist (no BatchNorm/dropout). Canonical tensor-byte digests (name,
   dtype, shape, little-endian bytes) are stored and verified on load; loading uses strict key
   and shape checks.
2. **Optimizer state.** Momentum SGD state dict exactly: per-parameter momentum buffers (same six
   shapes, FP32), optimizer step/counters, param-group hyperparameters (`lr`, `momentum=0.9`,
   `dampening=0`, `weight_decay=0`, `nesterov=False`). Gradients are zeroed before save and after
   each step; record `grads_zeroed: true`. Explicit per-epoch learning-rate schedule is adapter
   state: epochs 1–5 = 0.01; epoch 6 = branch rate in {0.001, 0.01, 0.05}; epochs 7–10 = 0.01.
3. **Scheduler and augmentation.** Scheduler explicitly `None`; no torch scheduler object; no
   augmentation, no dropout, no random crop/flip, no normalization beyond RGB/255. Store explicit
   `scheduler_state: null` and `augmentation: none` and assert at restore.
4. **RNG states.** Python `random.getstate()`, NumPy legacy state if used, and the exact state of
   any NumPy `Generator` (e.g. `PCG64` bit-generator state) used for shuffles; PyTorch CPU
   `get_rng_state()`; PyTorch CUDA states (`torch.cuda.get_rng_state_all()`, or explicit
   per-device generator states) if GPU; loader has `num_workers=0` so no worker RNG. Record the
   actual root-initialization and epoch-order seeds as numbers, pin library versions, and
   restore RNG states before epoch 6. Validation must not advance RNG state (verify).
5. **Data order and split.** Record CIFAR-10 file names, canonical order, byte digests and the
   exact 45,000/5,000 split; never open or load the test split (test-loader denial guard).
   Save explicit `train_permutation[epoch]` uint32 arrays for epochs 6–10 (and 1–10 when doing
   the uninterrupted trace), each a permutation of 0..44,999, plus the fixed validation order
   0..4,999. Batch boundaries follow the fixed batch size 128: 352 training batches (last 72),
   40 validation batches (last 8). Store the decoder/preprocessing identifier and verify the
   first restored batch's indices and tensor bytes against the uninterrupted trace. Loader must
   be single-process and must not depend on filesystem enumeration order.
6. **Counters, modes and features.** Epoch index (`5`, next `6`), validation epoch/pass count,
   loss history needed for predictor features (last two training and validation losses), the
   current parameter and momentum-buffer Euclidean norms (can be recomputed and checked), and
   the previous rate. Record branch action, remaining-epoch cap and schedule.
7. **Precision and determinism pins.** FP32 model/data/gradients; `torch.set_float32_matmul_precision('highest')`;
   `torch.backends.cuda.matmul.allow_tf32=False`; `torch.backends.cudnn.allow_tf32=False`;
   `torch.backends.cudnn.deterministic=True`; `torch.backends.cudnn.benchmark=False`;
   `torch.use_deterministic_algorithms(True)` with `CUBLAS_WORKSPACE_CONFIG=:4096:8` on CUDA;
   autocast/AMP and grad scaling off; no `torch.compile`; no TF32/quantization. CPU runs pin
   `torch.set_num_threads(k)` plus `OMP_NUM_THREADS`/`MKL_NUM_THREADS`/`OPENBLAS_NUM_THREADS`
   to the same fixed value and record the CPU model; GPU runs pin hostname, GPU UUID, driver,
   CUDA/cuDNN and PyTorch versions and run all branches/restores of a root on the same stack.
   Any host/device/library change requires a new cross-host PASS before comparing zero-tolerance
   traces; zero-tolerance failure is not patched by widening a tolerance without review.
8. **Schema, integrity and isolation.** One immutable checkpoint directory per root with an
   atomic write (temp + fsync + rename), `manifest.json` carrying the schema, config digest,
   tensor digests, order-array digests, RNG-state digests and checkpoint SHA-256. Load verifies
   all hashes and refuses mismatch. Separate branch working/output directories; separate process
   per branch where possible; no shared mutable cache or conversation; test-loader guard raises
   if the reserved test split is requested; sibling-state hash check before/after each branch.

**Design-v1 details carried unchanged.** Root initialization uses the pinned framework's seeded
default layer initialization from the recorded root seed; record the seed and initial parameter
digest, and use the same initialization when reconstructing the uninterrupted trace (branch
restores start from the saved post-epoch-5 checkpoint). Validation takes the mean of unrounded
per-example cross entropy over all 5,000 records in fixed order, returns the model to training
mode, and must not advance any RNG state; record each epoch validation mean (optional per-example
diagnostics go under separate paths). With `num_workers=0` and epoch-boundary checkpoints, loader/
sampler RNG state and sampler position are explicitly `null`; the explicit batch-order arrays are
the authoritative order record. Pins include the adapter/wrapper code commit and digest, dataset
file digests and canonical order, package versions, code/environment freeze and host/device/thread
pins. Predictor inputs and leakage rules, ridge recipe, tie rule, freeze-before-outcomes and
seed-key allocation remain as specified in design v1 and are unchanged by this cost/restoration
specification. Per design v1, validation is inside the 20 epoch units (~3.6% of root FLOPs), while
checkpoint I/O, dataset staging, pilot, tuning, A/A replay, failures and authorized retries are
charged separately.

**Restore-verify-compare procedure.** Verify pins and checkpoint hashes → instantiate
model/optimizer deterministically → load model/optimizer state with strict checks → set epoch-6
branch lr (and schedule through epoch 10) → restore modes, counters and all RNG states → load
and verify epoch permutations and batch bounds → compute and record the pre-action state digest
(model bytes, momentum bytes, counters, RNG states, order arrays, schedule, flags) → run epochs
6–10 logging per-batch indices, unrounded FP32 losses, parameter/momentum tensor digests at each
epoch boundary and final validation loss on fixed order → compare against the uninterrupted
trace for that action. **Gate:** identical pre-action state, per-batch indices, counters, tensor
bytes and loss traces through epoch 10 on all cases (zero tolerance); unchanged sibling state;
test-loader denial; record first mismatch and stop on divergence. **Gate cost:** 2 roots ×
3 actions × (1 uninterrupted + 2 fresh restores) × 5 branch epochs + 2 × 5 shared epochs = 100
epoch units = 5 root equivalents (GPU: 0.042/0.111 h central/conservative on 4090/Ada). The 5
shared epochs are counted once per root and the uninterrupted traces fork from the live epoch-5
state; rerunning them from scratch per action would make the gate 120 epoch units = 6 root
equivalents. A root
with a failed restore is ineligible (zero forks, explicit receipt), never replaced or imputed.
Additional development-checkpoint A/A replay required by runbook §4E item 2 (same actions restored
twice on development checkpoints, within declared tolerances) costs up to ~1 root equivalent per
selected development checkpoint and should be budgeted separately from the 5-root-equivalent
engineering gate.

## 5. Host feasibility and conflicts

All cards have far more memory than this network needs (GPU process planning peak ~0.6–1.2 GiB
including CUDA context and activations; CPU process ~0.6–1.2 GiB with uint8 dataset in RAM, up to
~1.8 GiB if float32 preloaded; largest saved tensor state <0.5 MiB). TASL-7's card is shared by
two foreign GPU processes (11,960 MiB aggregate at 22:39Z) but a 4090 24 GB card still has room
under R1-CARD-SHARE if a future stage chooses GPU; TASL-2 is unreachable; Ada cards are shared
(13 Dec inventory) and SSH timed out at capture; deepthought's four TITAN X cards were idle
(0 MiB) with 0 `dwong` HTCondor jobs (scheduler probe appended in `host_facts.txt`), and its CPU
use must respect the audit limit (≤16 workers, keep ≥10 cores free); TASL-2 CPU is an i9-14900KF
hardware class with CPUs 8–11 excluded (28 usable logical CPUs per `canon/COMPUTE.md`). No placement or lease is claimed here; any
future run needs a separately reviewed stage, host selection and launch pins. This desk work
does not touch the running Linux-receipts job or any other job.

**What this establishes / does not establish.** It provides a reproducible analytical cost,
checkpoint-size and exact-restoration specification for the design v1 SGD-DL configuration. It
contains no measured SGD-DL timing, no restore-gate result, no fork outcome, no switch benefit
and no evidence claim. A small CPU/GPU timing pilot and the two-root restoration gate are still
required; if a GPU stack cannot satisfy zero tolerance, stop and report for a reviewed decision
(CPU fallback is an option only after qualification). Sample counts, precision target, host,
caps and failure/retry handling remain pending design/coordinator decisions.

**Design-review update (received after this draft, coordinator `6b8b1ab34`, 15 Dec ~23:44Z).**
The fresh design review of DACBench definitions v1 returned ACCEPT WITH CHANGES and routes writer
v1.1. Its SGD-DL items M4/M4b/M5 require genuine pre-action state variation (for example a per-root
prefix rate or two checkpoint epochs), a predictor-capacity cap, and a pre-declared outcome value
and handling for diverged branches. If v1.1 changes the epoch schedule or number of fork points,
the 20-epoch-units-per-root equation and block hours above must be recomputed for the revised
design; the per-epoch cost model, checkpoint/restoration components and five-root-equivalent gate
template remain the basis. This costing is for design v1 as handed off and claims no v1.1 result.

## 6. Evidence, tests, review and next

Evidence under `reports/20261215-11-sgd-dl-costing/evidence/` (5 files + manifest `SHA256SUMS`,
seal **`ef27d0344861eee22ba11882ab479c1c37c5b3a8ec16c6a83940a73e7e58db5a`**;
`shasum -a 256 -c SHA256SUMS` passes 5/5):

| Evidence | sha256 | Content |
|---|---|---|
| `compute_cost_model.py` | `d67cdd9bbdd5aeb7a5cc186dabfad67615e1cfbc0a4c81ecf935c9b712c2bb89` | standard-library desk calculation (`/opt/homebrew/bin/python3` 3.14.5, exit 0; no training run) |
| `cost_model.json` | `ff68d0690cb6a68491e3a4eda901f4c7c1fad8e51f6fda3461413a715e65bb91` | all exact sizes, FLOPs, host bands, blocks, sizing and reconciliation fields |
| `cost_tables.txt` | `fc67a7ada554f8654a35bfbc6892f15b183dd429a14576647b85d5dba050ee4f` | printable host/restore-gate/block tables (with provisional TASL-2 CPU bands) |
| `host_facts.txt` | `c4e9ae2e8a1f9d155a59e1ad7ff0c2eab36d57c5cdf4774d4bfbfe8ef3499082` | read-only host probes at 22:38–22:39Z, deepthought scheduler probe at 22:45:06Z, TASL-2/Ada timeouts and inventory notes |
| `REVIEW.md` | `bb08eedfbfeea0226aaa4352121bddd56a76122703497ea63b6f67abe4f2dbe5` | fresh independent read-only review verdict and minor-fix record |

**Tests.** None: no repository code, test or pinned file changed; calculation script is standard
library and ran exit 0. **Review verdict:** fresh independent read-only desk review by subagent
`sgd-dl-cost-review` returned **ACCEPT WITH MINORS**; all seven minors are applied in this
revision and recorded in `evidence/REVIEW.md` (reviewer independently recomputed the arithmetic,
re-ran the script byte-for-byte and checked coverage against design v1). Independent design/
coordinator review of the design v1 package and this reconciliation remains pending; publication
to `main` belongs to the coordinator. **Decided alone:** chose analytical planning bands rather
than running even a CPU/GPU microbenchmark (card: desk work only, no GPU run; running
Linux-receipts job not disturbed); chose to save explicit epoch order arrays and a pre-action
digest to make exact replay independent of sampler RNG semantics; used read-only host probes
only. No journal intent/job ID/submission was created; journal unchanged by this task.

**Required hashes / next.** Design reference `63eaf01f33c75cc4983bed77438e3fe278a0bb870103318cfd4e668e5261586e`;
evidence seal `ef27d034…`; base refs `origin/main` `0a295f7b3…`, `origin/coord/coordinator`
`720b060e9…`, `origin/coord/compute` `683585758…`, planning `d24a0159…`. Next: coordinator/design
review; then a measured timing pilot and the two-root restore gate under a separate approved
stage (not authorized here); place next to Writer's SGD-DL definition section and update counts,
precision target and caps before any collection. Publication to `main` belongs to the coordinator.
This report is on branch `compute-20261215-11-sgd-dl-costing` and `coord/compute` only.
