# `compute/20261215-11` — SGD-DL per-run cost, checkpoint/restoration specification and fork-block budget (design v1.1 update; desk, engineering)

**Task ID, base SHA and next action stated before work.** Task `compute/20261215-11`
(original card on `origin/coord/coordinator` `720b060e9a79023f15eef93173a632c7a0f63777`,
15 Dec; update section on `origin/coord/coordinator`
`74a7c1de6f4e9aaf1e915ccf8b07b0d076ff9575`, 16 Dec ~00:25); authority PLAN §10 15 Dec (e)
`R1-BC-DACBENCH` on `origin/main` `0a295f7b3fd0f3f314762244eb18935f8afd8eea`; runbook §4E
order 3; archived `docs/r1/references/DACBench_study.md`. Design source: DACBench
definitions v1.1 on `origin/main` `11c9cdf35` at
`docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md`, sha256
`312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234` (v1 design
`63eaf01f33c75cc4983bed77438e3fe278a0bb870103318cfd4e668e5261586e` is superseded).
Planning revision `codex/paper-bc-restart-dec13`
`d24a0159efe51d4ca382e2299a9fb592050d93fa` is an ancestor of `origin/main`; `origin/main`
`11c9cdf35` later adds the 15 Dec `R1-BC-DACBENCH` procedure (§4E) and worktree/branch/plan
updates, and the published `origin/main` `canon/README.md`, PLAN, runbook and canon govern.
Base for this
update: `origin/coord/compute`
`324081cb00039e18210da315c115323a9f517286` (task branch
`compute-20261215-11-sgd-dl-costing` parent `b0dd4717d`). **Next action stated before work:**
update this desk specification and its calculation script for design v1.1 — record each
root's prefix rate (0.001 even / 0.01 odd; do not hard-code 0.01 for epochs 1–5), redo
sizing per prefix with the 18-eligible-per-prefix floor, and add the 20-nat divergence and
failure-scoring checks; publish on the task branch and report; no GPU/CPU training run,
lease, launch, remote submission or protected read.

## Result (five lines)

- **Cost model (desk estimates, design v1.1, no training run).** Network and per-epoch work
  are unchanged: **60,362** FP32 parameters, **1.52396 TFLOPs** per 45,000-record training
  epoch (3× forward estimate), **20 epoch units per complete root** (5 shared epochs + 3
  rates × 5 branch epochs) = **31.61 TFLOPs** including 20 fixed-order validation passes.
  **Prefix allocation (v1.1):** even root IDs use **0.001** and odd root IDs use **0.01**
  throughout epochs 1–5 (never hard-code 0.01); equal numbers of independent starts per
  prefix within every split before training; epoch 6 uses the branch rate in
  {0.001, 0.01, 0.05}; epochs 7–10 use continuation 0.01. Rate values change no FLOPs,
  epoch count or checkpoint bytes, so timing bands remain: RTX 4090 on TASL-7/TASL-2 and
  RTX 6000 Ada **0.5 / 1.5 / 4.0 s per epoch** (optimistic / central / conservative) =
  **0.0083 / 0.0222 GPU-h per root**; TITAN X **1.5 / 3.0 / 8.0 s** = **0.0167 / 0.0444
  GPU-h per root**; TASL-7 CPU **10 / 15 / 45 s** = **0.0833 / 0.25 CPU-h per root**;
  deepthought CPU **20 / 30 / 60 s** = **0.1667 / 0.3333 CPU-h per root**. A 100-root block
  is 0.83 / 2.22 GPU-h on a 4090 or 6000 Ada, 1.67 / 4.44 h on a TITAN X, 8.33 / 25 CPU-h on
  TASL-7 CPU and 16.67 / 33.33 CPU-h on deepthought CPU (central / conservative).
- **Sizing per prefix (v1.1).** Splits must have equal numbers per prefix, so chosen
  block counts are even and `N_per_prefix = N/2`. At 80% power, two-sided α = 0.05, the
  normal approximation gives: δ = σ_Z → ideal 4 per prefix / **8 total**, with 10%
  attrition 5 per prefix / **10 total**; δ = 0.5σ_Z → 16 / **32**, attrition 18 / **36**;
  δ = σ_Z/3 → 36 / **72**, attrition 40 / **80**; δ = 0.25σ_Z → 63 / **126**, attrition
  70 / **140**; δ = 0.20σ_Z → 99 / **198**, attrition 110 / **220**. A model fit requires
  **at least 18 eligible development roots per prefix** (≥36 eligible dev roots total;
  ≥20 planned per prefix = 40 total with 10% attrition) and full unpenalized design rank.
  A 16–32 root pilot has only 8–16 roots per prefix and **cannot qualify a fit** (v1.1
  explicit); a 64-root block gives 32 per prefix.
- **Checkpoint size and frequency.** FP32 model (weights + biases) = 241,448 B; momentum
  buffer = 241,448 B; model + momentum = **482,896 B (0.46 MiB)**. The full pre-fork restore
  bundle (tensor state + explicit remaining epoch batch-order arrays of 5 × 180,000 B +
  metadata/RNG and saved prefix fields under 64 KiB) is **1,448,432 B (1.38 MiB) per root**;
  the all-ten-epoch batch-orders bundle is about 2.3 MiB. **One immutable pre-fork checkpoint
  per root after epoch 5, before drawing epoch 6**; branches load it read-only and never
  overwrite it. No per-batch checkpoints; branch checkpoints are optional diagnostics only
  under separate paths. Storage is about **138 MiB per 100 roots** (265 MiB bundle-only for
  192; 530 MiB for 384; about 270 / 541 MiB including batch-loss traces).
- **Exact paired-replay restoration specification and divergence checks (v1.1; section 4).**
  Save the 6 parameter tensors and 6 momentum tensors in FP32, optimizer state/counters and
  param-group hyperparameters, train/eval mode flags, Python/NumPy/PyTorch/device RNG states,
  the explicit ordered batch indices and batch bounds for every remaining epoch, scheduler
  state explicitly `None`, augmentation explicitly none, **root ID parity, saved prefix rate
  (0.001/0.01), prefix indicator p and the epochs 1–5 schedule**, and the precision/
  determinism flags and code/package/device/thread pins. Restore verifies every pin, hash and
  saved prefix rate (never assumes 0.01 for epochs 1–5), restores all state, sets the branch
  epoch-6 rate from the action and 0.01 for epochs 7–10, and records a pre-action state
  digest. The restore gate is **one engineering root per prefix (even 0.001, odd 0.01) ×
  3 actions × (1 uninterrupted trace + 2 fresh restores) × 5 branch epochs + 2 × 5 shared
  epochs = 2(5 + 3×3×5) = 100 epoch units = 5 root equivalents**; require zero-tolerance
  identical pre-action state, batch indices, counters, tensor bytes and loss traces through
  epoch 10, unchanged sibling state and test-loader denial; stop qualification on the first
  mismatch. **Divergence (v1.1):** fixed ceiling **20 nats per example** for scoring; the
  first nonfinite batch/per-example loss, gradient, weight or optimizer buffer, or an epoch
  mean training or validation loss ≥ 20 ends that trajectory as a scientific failure;
  preserve finite raw losses, record the trigger, charge all work, and assign **20 at that
  epoch and all later endpoints**; a branch failing after epoch 6 keeps its earlier target;
  failed branches are scored in both fitting and evaluation; a common-prefix failure leaves
  an empty root (zero forks, counted against coverage, kept outside the conditional fork
  estimand, never replaced); infrastructure interruptions or restoration mismatches receive
  no loss assignment and remain under the stage STOP rules; report divergence by prefix, rate
  and epoch.
- **Fork-block budget and prediction scoring (v1.1).** Cost stays linear at **20 epoch units
  per complete root**: 16 roots = 0.13 / 0.36 GPU-h on 4090/Ada (8 per prefix); 64 roots =
  0.53 / 1.42 (32 per prefix); 192 roots = 1.60 / 4.27 (96 per prefix); 384 roots = 3.20 /
  8.53 (192 per prefix). On TITAN X those become 0.27 / 0.71, 1.07 / 2.84, 3.20 / 8.53 and
  6.40 / 17.07 GPU-h. The restore gate costs 0.042 / 0.111 GPU-h on 4090/Ada (0.083 / 0.222
  on TITAN X; 0.417 / 1.25 h on TASL-7 CPU). The v1.1 predictor uses only prefix indicator p
  (1 for 0.01), standardized epoch-5 validation loss z and candidate rate in a nine-column
  ridge fit (≥18 eligible dev roots per prefix, full unpenalized rank), predictions unclipped
  then rounded to 12 places, ties to lower rate; the primary saving is
  `Z = L(a_immediate, π) − L(a_lookahead, π)` with agreements 0, both-failed pairs retained,
  and failed lookahead against successful immediate contributing `L(a_immediate, π) − 20`.
  Reports give each prefix mean and their equally weighted mean with root-level resampling.

## 1. Costed configuration (matches design v1.1)

CIFAR-10 official training records only, canonical file order: first 45,000 training, last
5,000 validation; official test split reserved and never loaded by this wrapper. RGB values
divided by 255, no augmentation, batches of 128 including the last partial batch, one shuffle
per training epoch. Architecture: two 3×3 convolution blocks (stride 1, padding 1, bias), 32
then 64 channels, ReLU and 2×2 max pool (stride 2), flatten 4,096 → 10-logit linear head.
Full-precision deterministic FP32, mean cross entropy, no dropout, mixed precision, TF32 or
scheduler. Momentum SGD: `b0=0`, `b' = 0.9 b + grad`, `w' = w - η b'`, no dampening/decay/
Nesterov. Legal epoch rates (0.001, 0.01, 0.05). **Prefix allocation (v1.1):** one prefix per
root; even root IDs take prefix rate **0.001** and odd root IDs take **0.01** throughout
epochs 1–5; equal numbers of independent starts per prefix within every split before
training. Save one checkpoint after epoch 5 before consuming epoch 6; fork all three rates
for epoch 6, then use fixed continuation π at 0.01 through epoch 10. Horizon five includes
the intervention; one complete root costs 5 shared + 3 × 5 = 20 epoch units with 20
validation passes.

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

**Per-root epoch schedule (v1.1; examples, epochs 1–10).** Epochs 1–5 = saved prefix rate;
epoch 6 = branch rate; epochs 7–10 = continuation 0.01.

| Root ID parity | Prefix rate (epochs 1–5) | Branch rate epoch 6 | Continuation (epochs 7–10) |
|---|---:|---:|---:|
| even (e.g. 0) | 0.001 | 0.001 / 0.01 / 0.05 | 0.01 |
| odd (e.g. 1) | 0.01 | 0.001 / 0.01 / 0.05 | 0.01 |

**Predictor and fitting qualification (v1.1).** Only three inputs enter prediction: prefix
indicator `p` (1 for 0.01, 0 for 0.001), epoch-5 validation loss `z` standardized by the
mean and population SD across eligible development roots (zero if constant), and candidate
rate. Fit one binary64 ridge regression with nine columns: `(1, p, z)` and its products with
the two rate indicators for 0.01 and 0.05 (0.001 reference), common intercept unpenalized,
eligible development roots weighted equally and rates equally within root. Change only the
target: scored validation loss at epoch 6 versus epoch 10. Compare predictions without
clipping after the same 12-place rounding, choose minimum, ties to lower rate. Include a
global constant first rate minimizing mean scored terminal loss on eligible development
roots under π and a separate constant within each prefix under π, with the same tie rule.
**Require at least 18 eligible development
roots per prefix and full unpenalized design rank before freezing either model; a smaller
timing pilot cannot qualify a fit.** Freeze fits, transforms, constants, schema and per-root
features/forecasts/recommendations by digest before any fork outcome.

## 2. Per-host timing and fork-block budget (desk bands)

Design v1.1 keeps the same network, splits, epoch count and rate set with the same epoch
structure (epochs 1–5 prefix, epoch 6 branch, epochs 7–10 continuation); only the root-parity
prefix rate in epochs 1–5 changes, which does not affect FLOPs, timing or storage. The host facts
remain the read-only captures at 2026-12-15T22:38–22:39Z plus the deepthought scheduler probe
at 22:45:06Z in `evidence/host_facts.txt` (TASL-2 unreachable; Ada SSH banner timeout, so Ada
use is from the 13 Dec inventory `reports/20261213-03-d3c-launch-readiness/evidence/host_inventory.txt`).
No training benchmark was run for either revision. `t_epoch` includes one training epoch plus
one fixed-order 5,000-record validation pass. GPU lower bound is `training epoch FLOPs / FP32
peak` and excludes data/launch overhead; planning bands account for single-process loader/
Python/batch overhead and older hardware. Treat these as planning ranges to be replaced by a
measured pilot.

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

**Fork-block budget table** (20 epoch units per complete root; v1.1 equal prefix split
requires even total roots; storage is the pre-fork restore bundle; GPU rows use the RTX
4090/RTX 6000 Ada band):

| Roots N | Roots per prefix | Epoch units | Total TFLOPs | Pre-fork storage MiB | 4090/Ada GPU-h central / cons | TITAN X GPU-h central / cons | TASL-7 CPU-h central / cons |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | 8 | 320 | 505.7 | 22.1 | 0.133 / 0.356 | 0.267 / 0.711 | 1.333 / 4.000 |
| 32 | 16 | 640 | 1,011.5 | 44.2 | 0.267 / 0.711 | 0.533 / 1.422 | 2.667 / 8.000 |
| 64 | 32 | 1,280 | 2,022.9 | 88.4 | 0.533 / 1.422 | 1.067 / 2.844 | 5.333 / 16.000 |
| 100 | 50 | 2,000 | 3,160.8 | 138.1 | 0.833 / 2.222 | 1.667 / 4.444 | 8.333 / 25.000 |
| 192 | 96 | 3,840 | 6,068.7 | 265.2 | 1.600 / 4.267 | 3.200 / 8.533 | 16.000 / 48.000 |
| 384 | 192 | 7,680 | 12,137.5 | 530.4 | 3.200 / 8.533 | 6.400 / 17.067 | 32.000 / 96.000 |

Wall-clock on one 4090 or 6000 Ada: serial 20 epoch units/root (same as GPU-h); if all three
branch epochs run concurrently on three free devices, a root needs 5 shared + 5 branch epochs =
10 epoch units of wall time (96 roots: ~24 min central / 64 min conservative at 1.5/4.0 s per
epoch), while the compute cost remains 20 epoch units. **Restore qualification gate** costs
100 epoch units = 5 root equivalents: 0.0417 / 0.1111 GPU-h on 4090/Ada, 0.0833 / 0.2222 on
TITAN X, 0.4167 / 1.25 CPU-h on TASL-7 CPU, 0.8333 / 1.6667 CPU-h on deepthought CPU.
A development block and an evaluation block cost the same per root; ridge predictor fitting on
root features is negligible CPU time (<1 s) and is not included in epoch hours.

**Illustrative paired-mean sizing per prefix** (v1.1 equal split: even total, equal counts
per prefix; two-sided α = 0.05, 80% power, normal approximation using unrounded
`N = (1.96 + 0.8416)²(σ_Z/δ)²`; not a binding count; inflate for attrition, coverage,
non-normal/t intervals; switch prevalence may require more roots):

| δ / σ_Z | Ideal total (unrounded) | Ideal per prefix | Ideal equal-split total | With 10% attrition per prefix | With 10% attrition total | 4090/Ada GPU-h central (ideal→attrition) / conservative (ideal→attrition) |
|---:|---:|---:|---:|---:|---:|---:|
| 1.0 | 7.85 | 4 | 8 | 5 | 10 | 0.067–0.083 / 0.178–0.222 |
| 0.5 | 31.40 | 16 | 32 | 18 | 36 | 0.267–0.300 / 0.711–0.800 |
| 1/3 | 70.64 | 36 | 72 | 40 | 80 | 0.600–0.667 / 1.600–1.778 |
| 0.25 | 125.58 | 63 | 126 | 70 | 140 | 1.050–1.167 / 2.800–3.111 |
| 0.20 | 196.22 | 99 | 198 | 110 | 220 | 1.650–1.833 / 4.400–4.889 |

Attrition convention: planned roots per prefix = `ceil(ideal_per_prefix / 0.9)`, and the total
is twice that per-prefix count (matching `compute_cost_model.py`; not `1.1 × per_prefix`).

**Fit eligibility floor (v1.1).** Every model fit requires **≥18 eligible development roots
per prefix** (≥36 eligible development roots total) and full unpenalized design rank before
freezing either model. Allowing 10% attrition before eligibility requires planning ≥20 roots
per prefix = **40 development roots total**. A timing pilot of 16–32 roots provides only 8–16
roots per prefix and therefore cannot qualify a fit; the smallest listed fork block that
clears the planning floor is 64 roots (32 per prefix). Precision target, exact development/
evaluation counts, host, caps and failure handling remain design/coordinator decisions; this
report reserves nothing.

## 3. Checkpoint size, format and frequency

One pre-fork checkpoint per root, taken **after epoch 5 and before drawing epoch 6**. Branches
load it read-only; it is never overwritten. No per-batch checkpoints. Optional branch-final
weights (3 × 241,448 B = 724,344 B = 0.691 MiB/root) are diagnostics only under separate paths and are not
needed for the endpoint. The v1.1 saved prefix fields (root ID parity, prefix rate 0.001/0.01,
prefix indicator p, epochs 1–5 schedule) fit inside the existing metadata/RNG envelope; no
bundle size or frequency change results.

| Bundle | Bytes | MiB | Notes |
|---|---:|---:|---|
| Model weights + biases (6 FP32 tensors) | 241,448 | 0.230 | conv1 896, conv2 18,496, linear 40,970 params × 4 B |
| Momentum buffer (6 FP32 tensors, same shapes) | 241,448 | 0.230 | `b0=0` at root start; stored for all params |
| Model + momentum tensor state | 482,896 | 0.461 | minimum restore state |
| Explicit train order, one epoch (45,000 × uint32) | 180,000 | 0.172 | one permutation per epoch |
| Explicit branch epoch orders 6–10 (5 epochs) | 900,000 | 0.858 | primary exact data-order record |
| All ten epoch orders (1–10) | 1,800,000 | 1.717 | for full uninterrupted-trace replay if needed |
| Metadata + RNG states + counters + saved prefix fields + loss history | < 65,536 | <0.063 | schema, pins, seeds, counts, prefix rate/parity/indicator, batch-loss trace 28,160 B |
| **Pre-fork restore bundle (tensors + epochs 6–10 orders + metadata)** | **1,448,432** | **1.381** | storage budget used below |
| Minimal checkpoint (tensors + small metadata, no orders) | 486,992 | 0.464 | only if orders are regenerated and verified |
| All-ten-epoch-orders bundle | 2,348,432 | 2.240 | recommended for the unrestricted trace check |
| Optional per-example validation losses (5,000 × 20 × FP32) | 400,000 | 0.381 | only if diagnostics need per-example values |

Per-root batch loss trace is 7,040 float32 values = 28,160 B. Per 100 roots the pre-fork bundle
plus traces/logs is ~141 MiB; 192 roots ~270 MiB; 384 roots ~541 MiB. Dataset staging is a
one-time ~165–180 MiB CIFAR-10 archive plus digests; no float32 preload cache is required (if
used, ~586 MiB per host). Checkpoint frequency rule: epoch boundary only (mid-epoch checkpointing is out of
scope and must be refused unless a future schema and replay gate explicitly support it).

## 4. Restoration specification for exact paired replay (`sgd_dl_checkpoint/v1.1`; design v1.1)

The v1.1 restoration gate requires **one engineering root per prefix** (one even root with
prefix 0.001, one odd root with prefix 0.01), each action restored twice from fresh
checkpoints and compared with an uninterrupted trace for that action, with zero tolerance on
the pinned stack. The following specification makes that test concrete; it adds no scientific
change and stops qualification on the first mismatch.

**What is saved (all mandatory).**

1. **Model state.** All six FP32 tensors with exact shapes: `conv1.weight [32,3,3,3]`,
   `conv1.bias [32]`, `conv2.weight [64,32,3,3]`, `conv2.bias [64]`, `fc.weight [10,4096]`,
   `fc.bias [10]`; model and every submodule mode (`train`/`eval`; training mode at epoch 5
   boundary); no buffers exist (no BatchNorm/dropout). Canonical tensor-byte digests (name,
   dtype, shape, little-endian bytes) are stored and verified on load; loading uses strict key
   and shape checks.
2. **Optimizer state and v1.1 prefix state.** Momentum SGD state dict exactly: per-parameter
   momentum buffers (same six shapes, FP32), optimizer step/counters, param-group
   hyperparameters (`lr`, `momentum=0.9`, `dampening=0`, `weight_decay=0`, `nesterov=False`).
   Gradients are zeroed before save and after each step; record `grads_zeroed: true`. Save
   **root ID parity (`even`/`odd`), saved prefix rate (0.001 for even, 0.01 for odd), prefix
   indicator `p` (1 for 0.01, 0 for 0.001) and the epochs 1–5 schedule**. Restore verifies the
   saved prefix rate matches root parity and the checkpoint manifest; **do not assume or
   hard-code 0.01 for epochs 1–5**. Explicit per-epoch learning-rate schedule is adapter
   state: epochs 1–5 = saved prefix rate; epoch 6 = branch rate in {0.001, 0.01, 0.05};
   epochs 7–10 = continuation 0.01.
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
   loss history needed for predictor features (last two training and validation losses),
   the current parameter and momentum-buffer Euclidean norms (can be recomputed and checked),
   the previous rate, **saved prefix rate/parity/indicator**, and the branch action,
   remaining-epoch cap and schedule.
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
   tensor digests, order-array digests, RNG-state digests, saved prefix fields and checkpoint
   SHA-256. Load verifies all hashes and refuses mismatch. Separate branch working/output
   directories; separate process per branch where possible; no shared mutable cache or
   conversation; test-loader guard raises if the reserved test split is requested; sibling-state
   hash check before/after each branch.

**Design-v1.1 rules restated in this specification.** Root initialization uses the pinned framework's
seeded default layer initialization from the recorded root seed; record the seed and initial
parameter digest, and use the same initialization when reconstructing the uninterrupted trace
(branch restores start from the saved post-epoch-5 checkpoint). Validation averages unrounded
per-example cross entropy over all 5,000 records in fixed order, returns the model to training
mode, and must not advance any RNG state; record each epoch validation mean (optional
per-example diagnostics go under separate paths). Training loss is the example-weighted mean
of batch losses before each update in that epoch. With `num_workers=0` and epoch-boundary
checkpoints, loader/sampler RNG state and sampler position are explicitly `null`; the explicit
batch-order arrays are the authoritative order record. Pins include the adapter/wrapper code
commit and digest, dataset file digests and canonical order, package versions, code/
environment freeze and host/device/thread pins. The updated predictor features,
standardization, nine-column ridge recipe and ≥18-per-prefix eligibility are specified in
section 1 above; leakage rules, tie rule, freeze-before-outcomes and seed-key allocation
follow design v1.1. Per design v1.1, validation is inside the 20 epoch units (~3.6% of root
FLOPs), while checkpoint I/O, dataset staging, pilot, tuning, restores, A/A replay, failures
and authorized retries are charged separately.

**Restore-verify-compare procedure.** Verify pins and checkpoint hashes → verify saved prefix
parity/rate against the root ID → instantiate model/optimizer deterministically → load model/
optimizer state with strict checks → preserve saved epochs 1–5 prefix rate and set epoch-6
branch lr (and continuation schedule through epoch 10) → restore modes, counters and all RNG
states → load and verify epoch permutations and batch bounds → compute and record the
pre-action state digest (model bytes, momentum bytes, counters, saved prefix rate, RNG states,
order arrays, schedule, flags) → run epochs 6–10 logging per-batch indices, unrounded FP32
losses, parameter/momentum tensor digests at each epoch boundary and final validation loss on
fixed order → compare against the uninterrupted trace for that action. **Gate:** identical
pre-action state, per-batch indices, counters, tensor bytes and loss traces through epoch 10
on all cases (zero tolerance); unchanged sibling state; test-loader denial; record first
mismatch and stop on divergence. **Gate cost:** one engineering root per prefix (even 0.001,
odd 0.01) × 3 actions × (1 uninterrupted + 2 fresh restores) × 5 branch epochs + 2 × 5 shared
epochs = **2(5 + 3×3×5) = 100 epoch units = 5 root equivalents** (GPU: 0.042/0.111 h
central/conservative on 4090/Ada). The 2 × 5 shared epochs are counted once per prefix root and
the uninterrupted traces fork from the live epoch-5 state; rerunning them from scratch per
action would make the gate 120 epoch units = 6 root equivalents. A root with a failed restore
is ineligible (zero forks, explicit receipt), never replaced or imputed. Additional
development-checkpoint A/A replay required by runbook §4E item 2 costs up to ~1 root
equivalent per selected development checkpoint and should be budgeted separately from the
5-root-equivalent engineering gate.

### 4.1 Divergence, failure scoring and prediction (design v1.1)

- **Ceiling and triggers.** Use a fixed ceiling of **20 nats per example** for scoring;
  preserve finite raw losses. The first nonfinite batch loss or per-example loss, gradient,
  weight or optimizer buffer, or an epoch mean training or validation loss ≥ 20, ends that
  trajectory as a scientific failure. Record the trigger and charge all work.
- **Endpoint assignment.** Assign **20 at the failing epoch and all later endpoints**. A
  branch failing after epoch 6 keeps its earlier (epoch-6) target. Score failed branches in
  both fitting and evaluation. A failure in the common prefix leaves no eligible checkpoint:
  record an empty root with zero forks, count it against coverage, keep it outside the
  conditional fork estimand and never replace it. Report divergence by prefix, rate and
  epoch.
- **Infrastructure / restoration distinction.** Infrastructure interruptions or restoration
  mismatches have no loss assignment; preserve them under the stage STOP rules.
- **Prediction score and intervals.** Let `L` be scored terminal validation loss. Score
  `Z = L(a_immediate, π) − L(a_lookahead, π)`, positive for savings. Agreements contribute
  zero, including two choices of the same failed branch. A failed lookahead choice against a
  successful immediate choice contributes `L(a_immediate, π) − 20`. Retain both-failed pairs
  and all adverse switches. Report each prefix mean and their equally weighted mean. Resample
  whole eligible roots within prefix at their observed counts, keeping all actions, failures
  and comparators together; recompute the equal-prefix mean in each of 10,000 draws and use
  the same percentile indices as in design v1.1. If either prefix has no eligible roots,
  withhold the comparison. An incomplete required fork blocks it. Report planned and eligible
  counts separately.
- **Prediction rule.** Predict a positive mean saving over immediate choice; a lower 95%
  endpoint above zero supports the prediction, an upper endpoint below zero contradicts it,
  and overlap with zero leaves it unresolved. No switches means zero observed benefit. Report
  next-epoch errors, both switch directions, conditional switch payoffs and the same paired
  savings against both constant rules. Withhold a within-prefix state claim unless
  recommendations vary within prefix and the lower endpoints against both constant controls
  also exceed zero. These comparisons concern the tested choices under π at eligible
  checkpoints. Whole-policy improvement still requires deployment.
- **Script checks.** `compute_cost_model.py` self-checks the evaluation rule on examples:
  successful endpoints `(1.2, 1.0)`, common-prefix failure `None` (no eligible checkpoint),
  epoch-7 failure `(1.2, 20.0)`, epoch-6 failure `(20.0, 20.0)`, failed-lookahead vs
  successful-immediate `Z = 2.0 − 20 = −18.0`, both-failed agreement `0.0`, successful
  agreement `0.0`, plus the parity/prefix schedule (`root 0 → 0.001`, `root 1 → 0.01`), even
  block sizes, eligibility floor (18 per prefix, 36 total; 20/40 planned at 10% attrition;
  16/32 fail the floor, 64/384 pass) and all JSON/text generation assertions. All assertions
  pass (exit 0).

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
does not touch any running job or the Linux-receipts task.

**What this establishes / does not establish.** It provides a reproducible analytical cost,
checkpoint-size and exact-restoration specification and the v1.1 prefix/sizing/divergence
rules for the SGD-DL configuration. It contains no measured SGD-DL timing, no restore-gate
result, no fork outcome, no switch benefit and no evidence claim. A small CPU/GPU timing
pilot (not a fit-qualifying development block) and the two-prefix restoration gate are still
required; if a GPU stack cannot satisfy zero tolerance, stop and report for a reviewed
decision (CPU fallback is an option only after qualification). Sample counts, precision
target, host, caps and failure/retry handling remain pending design/coordinator decisions.

## 6. Evidence, tests, review and next

Evidence under `reports/20261215-11-sgd-dl-costing/evidence/` (manifest `SHA256SUMS` seal
**`c27ce7105edc197d6252f96dcd72696effe53cde48bae74da8c5311a56f7e8f9`**; `sha256sum -c
SHA256SUMS` passes 6/6):

| Evidence | sha256 | Content |
|---|---|---|
| `compute_cost_model.py` | `dfe88bb15638274835aadf3b7aa2953e8028cc7f10b36d95409c82d47bfcd903` | standard-library desk calculation (`/opt/homebrew/bin/python3` 3.14.5, exit 0; no training run); v1.1 prefix/epoch schedule, per-prefix sizing, divergence checks |
| `cost_model.json` | `53950e4d64d0661c3839c815a37efa0dc85bb1e56970c491b96e446fd5811aab` | all exact sizes, FLOPs, host bands, blocks, per-prefix sizing, prefix/schedule examples, divergence checks and reconciliation fields |
| `cost_tables.txt` | `2a75ebe27c03b4452bfa41bb906e7970c375570d57ed31ac2747500af62ed545` | printable prefix schedule, restore-gate, host, block, per-prefix sizing and divergence tables |
| `host_facts.txt` | `c4e9ae2e8a1f9d155a59e1ad7ff0c2eab36d57c5cdf4774d4bfbfe8ef3499082` | read-only host probes at 22:38–22:39Z and deepthought scheduler probe at 22:45:06Z from the design-v1 pass; no new host probe was needed for the desk v1.1 update |
| `REVIEW.md` | `bb08eedfbfeea0226aaa4352121bddd56a76122703497ea63b6f67abe4f2dbe5` | fresh independent read-only desk review of the design-v1 draft (`ACCEPT WITH MINORS`, all seven applied) |
| `REVIEW-v1.1.md` | `31156d9cddd173b639440b7de7323203c92ee38bb37e8217ec3ae290299f23e8` | fresh independent read-only review of this design-v1.1 update (`ACCEPT WITH MINORS`, all eight applied; recheck `ACCEPTED`) |

**Tests.** The standard-library script ran exit 0 with all v1.1 assertions passing, and a
fresh independent `/tmp` copy reproduced `cost_model.json` and `cost_tables.txt`
byte-for-byte (no repository code, test or pinned file changed). **Review verdict:**
design-v1 review recorded in `evidence/REVIEW.md` was **ACCEPT WITH MINORS** (all seven
applied); the design-v1.1 update review by fresh read-only subagent `sgd-dl-v11-review`
returned **ACCEPT WITH MINORS** (no blocking defect; eight minors applied) and the focused
recheck returned **ACCEPTED** (all eight resolved, no remaining blocker or minor), recorded
in `evidence/REVIEW-v1.1.md`. Publication to `main` belongs to the coordinator. **Decided
alone:** chose analytical planning bands rather than running even a CPU/GPU microbenchmark
(card: desk work only, no GPU run; running tasks not disturbed); kept explicit epoch order
arrays and pre-action digest; added explicit saved prefix fields and per-prefix sizing;
used read-only host facts from the design-v1 pass; did not create any journal intent/job ID/
submission. Journal unchanged by this task.

**Required hashes / next.** Design reference v1.1
`312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234`; evidence seal
`c27ce7105edc197d6252f96dcd72696effe53cde48bae74da8c5311a56f7e8f9`; base refs
`origin/main` `11c9cdf35`, `origin/coord/coordinator` `74a7c1de6` (task update card),
`origin/coord/compute` `324081cb0`, planning `d24a0159`. Next: coordinator/design review;
then a measured timing pilot and the two-prefix restoration gate under a separate approved
stage (not authorized here); place next to Writer's SGD-DL definition section and update
counts, precision target, caps and divergence handling before any collection. Publication to
`main` belongs to the coordinator. This report is on branch
`compute-20261215-11-sgd-dl-costing` and `coord/compute` only.
