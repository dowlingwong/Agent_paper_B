#!/usr/bin/env python3
"""Analytical cost model for the proposed SGD-DL checkpoint-fork configuration.

Desk calculation only: standard library; no GPU run, no model training, no data read.
Inputs are the writer design v1 (DACBENCH_DEFINITIONS_20261215.md, sha256
63eaf01f33c75cc4983bed77438e3fe278a0bb870103318cfd4e668e5261586e) and read-only
host facts recorded on 2026-12-15. Timing values are planning bands, not measurements.
"""
import json, math
from pathlib import Path

OUT = Path(__file__).resolve().parent

# ---- architecture: CIFAR-10 3x32x32, conv32-conv64-fc10, bias, ReLU, 2x2 max pool ----
conv1_w = 32 * 3 * 3 * 3
conv1_b = 32
conv2_w = 64 * 32 * 3 * 3
conv2_b = 64
fc_w = 10 * (64 * 8 * 8)
fc_b = 10
params = {
    "conv1_weight": conv1_w, "conv1_bias": conv1_b,
    "conv2_weight": conv2_w, "conv2_bias": conv2_b,
    "fc_weight": fc_w, "fc_bias": fc_b,
}
total_params = sum(params.values())
assert total_params == 60362, total_params

# forward MACs per sample (conv weights * output positions; linear; biases/ReLU/pool excluded)
conv1_macs = conv1_w * 32 * 32
conv2_macs = conv2_w * 16 * 16
fc_macs = fc_w
fwd_macs = conv1_macs + conv2_macs + fc_macs
fwd_flops = 2 * fwd_macs                      # one MAC = 2 FLOPs
train_flops_per_sample = 3 * fwd_flops        # forward + backward ~= 3x forward (standard estimate)
val_flops_per_sample = fwd_flops

train_n = 45000
val_n = 5000
batch = 128
train_batches = math.ceil(train_n / batch)
val_batches = math.ceil(val_n / batch)
assert (train_batches, val_batches) == (352, 40)

train_flops_epoch = train_n * train_flops_per_sample
val_flops_pass = val_n * val_flops_per_sample

# Design v1: 5 shared epochs, pre-fork checkpoint after epoch 5;
# branches at rates (0.001, 0.01, 0.05) for epoch 6; continuation at 0.01 through epoch 10.
shared_epochs = 5
rates = 3
branch_epochs = 5
epoch_units_per_root = shared_epochs + rates * branch_epochs   # 20
assert epoch_units_per_root == 20
train_epochs_per_root = epoch_units_per_root
val_passes_per_root = epoch_units_per_root  # assume one fixed-order validation pass per epoch

train_flops_root = train_epochs_per_root * train_flops_epoch
val_flops_root = val_passes_per_root * val_flops_pass
total_flops_root = train_flops_root + val_flops_root

raw_sample_bytes = 3 * 32 * 32          # uint8 CIFAR image
raw_train_bytes = train_n * raw_sample_bytes
raw_val_bytes = val_n * raw_sample_bytes
raw_all_bytes = 60000 * raw_sample_bytes
train_read_bytes_root = train_epochs_per_root * raw_train_bytes
val_read_bytes_root = val_passes_per_root * raw_val_bytes
read_bytes_root = train_read_bytes_root + val_read_bytes_root

# state / checkpoint sizes
model_bytes = total_params * 4            # FP32 weights + biases
momentum_bytes = total_params * 4         # momentum buffer b, same shape as params
state_tensor_bytes = model_bytes + momentum_bytes
grad_bytes = total_params * 4             # not needed in a pre-fork checkpoint but useful for memory
train_index_epoch_bytes = train_n * 4     # explicit uint32 permutation per epoch
branch_order_bytes = branch_epochs * train_index_epoch_bytes
all_order_bytes = 10 * train_index_epoch_bytes
val_index_pass_bytes = val_n * 4
batch_trace_root_bytes = train_batches * train_epochs_per_root * 4   # float32 loss per batch
val_per_example_root_bytes = val_n * val_passes_per_root * 4          # optional diagnostics
# Envelope estimates (serialized): tensor state + orders for epochs 6..10 + metadata/RNG <64 KiB
prefork_bundle_bytes_est = state_tensor_bytes + branch_order_bytes + 65536
minimal_checkpoint_bytes_est = state_tensor_bytes + 4096
all10_bundle_bytes_est = state_tensor_bytes + all_order_bytes + 65536

# activation memory per batch (FP32 feature maps; excludes cuDNN workspace/context)
act = {
    "input": batch * 3 * 32 * 32 * 4,
    "conv1_out": batch * 32 * 32 * 32 * 4,
    "pool1_out": batch * 32 * 16 * 16 * 4,
    "conv2_out": batch * 64 * 16 * 16 * 4,
    "pool2_out": batch * 64 * 8 * 8 * 4,
    "maxpool_indices_int64": (batch * 32 * 16 * 16 + batch * 64 * 8 * 8) * 8,
}
forward_maps_bytes = sum(act[k] for k in ("input", "conv1_out", "pool1_out", "conv2_out", "pool2_out"))
activation_estimate_bytes = forward_maps_bytes + act["maxpool_indices_int64"]

# ---- read-only host facts and planning timing bands (seconds per training epoch incl. one val pass) ----
# t_opt / t_central / t_conservative are desk planning bands, not measurements.
# GPU lower bound = train_flops_epoch / peak_fp32 (forward+backward lower bound; data/validation overhead excluded).
hosts = [
    dict(key="tasl7_gpu", host="TASL-7", device="RTX 4090 24 GB", kind="gpu", peak_tflops=82.6,
         t_opt=0.5, t_central=1.5, t_conservative=4.0, status="reachable; 2 foreign GPU apps 11,960 MiB aggregate at 22:39Z"),
    dict(key="tasl2_gpu", host="TASL-2", device="RTX 4090 24 GB", kind="gpu", peak_tflops=82.6,
         t_opt=0.5, t_central=1.5, t_conservative=4.0, status="unreachable (SSH timeout in host_facts.txt); last verified inventory 13 Dec"),
    dict(key="ada_gpu", host="Ada (ucrtasl)", device="RTX 6000 Ada 48 GB", kind="gpu", peak_tflops=91.1,
         t_opt=0.5, t_central=1.5, t_conservative=4.0, status="SSH banner timeout in host_facts.txt; 13 Dec inventory shows shared cards"),
    dict(key="dt_gpu", host="deepthought", device="GTX TITAN X 12 GB", kind="gpu", peak_tflops=6.14,
         t_opt=1.5, t_central=3.0, t_conservative=8.0, status="reachable; 4 TITAN X 0 MiB; 0 dwong HTCondor jobs (scheduler probe in host_facts.txt)"),
    dict(key="dt2_gpu", host="deepthought2", device="L40S 46 GB (optional)", kind="gpu", peak_tflops=91.6,
         t_opt=0.5, t_central=1.5, t_conservative=4.0, status="reachable; both L40S show foreign/other memory at 22:32Z; optional row"),
    dict(key="tasl7_cpu", host="TASL-7 CPU", device="Ryzen 9 7900X 12C/24T", kind="cpu", peak_tflops=None,
         t_opt=10.0, t_central=15.0, t_conservative=45.0, status="reachable; CPU-only fallback"),
    dict(key="tasl2_cpu", host="TASL-2 CPU", device="Intel Core i9-14900KF (32 logical CPUs; CPUs 8-11 excluded -> 28 usable)", kind="cpu", peak_tflops=None,
         t_opt=10.0, t_central=15.0, t_conservative=45.0, provisional=True, status="unreachable (SSH timeout in host_facts.txt); inventory nproc=32; canon/COMPUTE.md model i9-14900KF; R1-TASL2-CPU excludes CPUs 8-11; timing bands provisional"),
    dict(key="dt_cpu", host="deepthought CPU", device="2x Xeon E5-2630 v4 40T (<=16 threads)", kind="cpu", peak_tflops=None,
         t_opt=20.0, t_central=30.0, t_conservative=60.0, status="reachable; audit limit <=16 workers, keep >=10 cores free"),
    dict(key="dt2_cpu", host="deepthought2 CPU", device="AMD EPYC 9335 128T", kind="cpu", peak_tflops=None,
         t_opt=6.0, t_central=10.0, t_conservative=30.0, status="reachable; optional CPU row"),
]

for h in hosts:
    t = h["t_central"]
    h["lower_bound_s_epoch"] = (train_flops_epoch / (h["peak_tflops"] * 1e12)) if h["peak_tflops"] else None
    h["root_derived"] = {
        "optimistic_s": epoch_units_per_root * h["t_opt"],
        "central_s": epoch_units_per_root * h["t_central"],
        "conservative_s": epoch_units_per_root * h["t_conservative"],
        "central_h": epoch_units_per_root * h["t_central"] / 3600.0,
        "conservative_h": epoch_units_per_root * h["t_conservative"] / 3600.0,
        "central_h_per_100_roots": 100 * epoch_units_per_root * h["t_central"] / 3600.0,
        "conservative_h_per_100_roots": 100 * epoch_units_per_root * h["t_conservative"] / 3600.0,
        "central_wall_h_with_3_parallel_devices": (shared_epochs + branch_epochs) * h["t_central"] / 3600.0,
        "conservative_wall_h_with_3_parallel_devices": (shared_epochs + branch_epochs) * h["t_conservative"] / 3600.0,
    }

# restore qualification gate: 2 roots x 3 actions x (1 uninterrupted + 2 fresh restores) x 5 branch epochs
# plus 5 shared epochs per root = 100 epoch units = 5 complete-root equivalents
restore_gate_epoch_units = 2 * (shared_epochs + 3 * 3 * branch_epochs)
assert restore_gate_epoch_units == 100
for h in hosts:
    h["restore_gate"] = {
        "epoch_units": restore_gate_epoch_units,
        "root_equivalents": restore_gate_epoch_units / epoch_units_per_root,
        "central_h": restore_gate_epoch_units * h["t_central"] / 3600.0,
        "conservative_h": restore_gate_epoch_units * h["t_conservative"] / 3600.0,
    }

block_sizes = [16, 32, 64, 100, 192, 384]
blocks = {}
for n in block_sizes:
    blocks[str(n)] = {
        "roots": n,
        "epoch_units": n * epoch_units_per_root,
        "train_flops_tflops": n * train_flops_root / 1e12,
        "val_flops_tflops": n * val_flops_root / 1e12,
        "total_flops_tflops": n * total_flops_root / 1e12,
        "raw_train_read_gb": n * train_read_bytes_root / 1e9,
        "checkpoint_bundle_storage_mb": n * prefork_bundle_bytes_est / 1024**2,
        "hosts_central_h": {h["key"]: n * epoch_units_per_root * h["t_central"] / 3600.0 for h in hosts},
        "hosts_conservative_h": {h["key"]: n * epoch_units_per_root * h["t_conservative"] / 3600.0 for h in hosts},
        "central_wall_h_3_parallel_devices_4090_or_ada": (n * (shared_epochs + branch_epochs) * 1.5) / 3600.0,
        "conservative_wall_h_3_parallel_devices_4090_or_ada": (n * (shared_epochs + branch_epochs) * 4.0) / 3600.0,
        "central_wall_h_serial_4090_or_ada": n * epoch_units_per_root * 1.5 / 3600.0,
        "conservative_wall_h_serial_4090_or_ada": n * epoch_units_per_root * 4.0 / 3600.0,
    }

# sample-size arithmetic for a paired root-level mean (desk guidance only; not a binding count)
# two-sided alpha=0.05, 80% power normal approximation: N = (z_0.975+z_0.80)^2 * (sigma_Z/delta)^2
z_alpha = 1.959963984540054
z_beta = 0.8416212335729143
power_factor = (z_alpha + z_beta) ** 2
sizing = {}
for ratio in [1.0, 0.5, 1/3, 0.25, 0.2]:
    n = power_factor / (ratio ** 2)
    sizing[str(ratio)] = {
        "delta_over_sd": ratio,
        "ideal_roots_80pct_power_alpha_0.05": math.ceil(n),
        "with_10pct_attrition_roots": math.ceil(n / 0.9),
    }

model = {
    "schema": "compute_sgd_dl_cost_model/v1",
    "authority": "R1-BC-DACBENCH; runbook §4E order 3; compute/20261215-11",
    "design_reference": "docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md sha256 63eaf01f33c75cc4983bed77438e3fe278a0bb870103318cfd4e668e5261586e (writer-20261215-02-dacbench-definitions 402230fe)",
    "reconciliation": {
        "network": "matches design v1 exactly",
        "split": "45,000 train / 5,000 validation, test reserved and never loaded; matches",
        "epochs_per_root": "5 shared + 3 branches x 5 = 20 training epochs per complete root; matches",
        "restore_gate": "2 engineering roots x 3 actions x (1 uninterrupted trace + 2 fresh restores), zero tolerance through epoch 10; matches design v1 and adds explicit pre-action digest/order arrays/pins",
        "predictor_rules": "predictor features/leakage rules, ridge recipe, tie rule, freeze-before-outcomes and seed-key allocation remain per design v1; unchanged by this costing",
        "overhead_accounting": "validation (20 fixed-order passes) is inside the 20 epoch units (~3.6% of root FLOPs); checkpoint I/O, dataset staging, pilot, tuning, A/A replay, failures and authorized retries are charged separately, per design v1",
    },
    "caveat": "Desk analytical estimates only; no GPU/CPU training run was performed. t_epoch bands are planning assumptions; a measured pilot on the chosen host/device is required before a stage budget is frozen.",
    "architecture": {
        "conv1": "3->32, 3x3, stride 1, padding 1, bias", "conv2": "32->64, 3x3, stride 1, padding 1, bias",
        "pool": "2x2 max pool stride 2 after each conv", "head": "flatten 4096 -> linear 10 logits, bias",
        "activation": "ReLU", "params": params, "total_params": total_params,
        "param_bytes_fp32": model_bytes, "momentum_bytes_fp32": momentum_bytes,
        "forward_macs_per_sample": fwd_macs, "forward_flops_per_sample": fwd_flops,
        "train_flops_per_sample_3x_forward": train_flops_per_sample,
    },
    "data": {
        "train_records": train_n, "val_records": val_n, "test_records_reserved_unread": 10000,
        "batch_size": batch, "train_batches": train_batches, "val_batches": val_batches,
        "last_train_batch": train_n - (train_batches - 1) * batch,
        "last_val_batch": val_n - (val_batches - 1) * batch,
        "preprocess": "RGB/255, no augmentation, one shuffle per training epoch, validation fixed order",
        "raw_uint8_train_bytes": raw_train_bytes, "raw_uint8_val_bytes": raw_val_bytes,
        "raw_uint8_all60k_bytes": raw_all_bytes,
        "float32_train_bytes_if_preloaded": train_n * raw_sample_bytes * 4,
        "float32_val_bytes_if_preloaded": val_n * raw_sample_bytes * 4,
    },
    "epoch_and_root": {
        "shared_epochs": shared_epochs, "branch_epochs": branch_epochs, "rates": [0.001, 0.01, 0.05],
        "continuation_rate": 0.01, "epoch_units_per_root": epoch_units_per_root,
        "train_epochs_per_root": train_epochs_per_root, "val_passes_per_root_assumed": val_passes_per_root,
        "train_flops_per_epoch_tflops": train_flops_epoch / 1e12,
        "val_flops_per_pass_gflops": val_flops_pass / 1e9,
        "train_flops_per_root_tflops": train_flops_root / 1e12,
        "val_flops_per_root_tflops": val_flops_root / 1e12,
        "total_flops_per_root_tflops": total_flops_root / 1e12,
        "train_batch_iterations_per_root": train_batches * train_epochs_per_root,
        "val_batch_iterations_per_root": val_batches * val_passes_per_root,
        "raw_train_read_bytes_per_epoch": raw_train_bytes,
        "raw_train_read_bytes_per_root": train_read_bytes_root,
        "raw_validation_read_bytes_per_root": val_read_bytes_root,
        "raw_total_read_bytes_per_root": read_bytes_root,
        "note_validation_assumption": "One fixed-order 5,000-record validation pass per training epoch is assumed because predictors use validation losses and validation averages all 5,000 records; if validation runs less often, total cost falls by <4%.",
    },
    "checkpoint_restoration": {
        "state_tensor_bytes_model": model_bytes, "state_tensor_bytes_momentum": momentum_bytes,
        "state_tensor_bytes_model_plus_momentum": state_tensor_bytes,
        "gradient_bytes_if_materialized": grad_bytes,
        "train_index_epoch_uint32_bytes": train_index_epoch_bytes,
        "branch_epoch_order_bytes_epochs_6_to_10": branch_order_bytes,
        "all_ten_epoch_order_bytes": all_order_bytes,
        "val_index_pass_uint32_bytes": val_index_pass_bytes,
        "batch_loss_trace_bytes_per_root": batch_trace_root_bytes,
        "val_per_example_losses_optional_bytes_per_root": val_per_example_root_bytes,
        "minimal_checkpoint_bytes_est": minimal_checkpoint_bytes_est,
        "prefork_bundle_bytes_est_with_remaining_orders": prefork_bundle_bytes_est,
        "all_ten_epoch_orders_bundle_bytes_est": all10_bundle_bytes_est,
        "prefork_bundle_mib": prefork_bundle_bytes_est / 1024**2,
        "minimal_checkpoint_mib": minimal_checkpoint_bytes_est / 1024**2,
        "note": "Per-root pre-fork checkpoint after epoch 5: FP32 model weights/biases, momentum buffer, optimizer/epoch counters, modes, RNG states, explicit remaining epoch batch-order arrays, and metadata. Stored once per root; branches load read-only copies. Optional per-epoch engineering replay copies are kept under separate paths and are not needed for production evidence.",
        "activation_memory_per_batch": act,
        "forward_feature_maps_bytes": forward_maps_bytes,
        "activation_estimate_with_pool_indices_bytes": activation_estimate_bytes,
        "gpu_process_peak_planning_gib": "0.6-1.2 (CUDA context ~0.3-0.6 GiB + activations/workspace ~0.1-0.3 GiB + state <0.01 GiB)",
        "cpu_process_peak_planning_gib": "0.6-1.2 with uint8 dataset in RAM (~0.15 GiB) plus framework/activations; up to ~1.8 if float32 dataset preloaded",
    },
    "hosts": hosts,
    "blocks": blocks,
    "restore_gate_epoch_units": restore_gate_epoch_units,
    "restore_gate_root_equivalents": restore_gate_epoch_units / epoch_units_per_root,
    "sample_size_guidance": {
        "formula": "N_ideal = (z_0.975 + z_0.80)^2 * (sigma_Z/delta)^2 for a two-sided 0.05 paired mean comparison at 80% power; inflate for attrition and coverage; illustrative only, not a binding sample size",
        "power_factor": power_factor, "table": sizing,
    },
}
(OUT / "cost_model.json").write_text(json.dumps(model, indent=2, sort_keys=True) + "\n")

# simple text tables for use in the report
lines = []
lines.append("HOST TIMING PLAN (seconds per training epoch incl. one val pass; desk bands, not measurements)")
lines.append("key | host | device | lower_bound_s | opt | central | cons | root_h_central | root_h_cons | 100root_h_central | 100root_h_cons")
for h in hosts:
    lb = f"{h['lower_bound_s_epoch']:.4f}" if h['lower_bound_s_epoch'] is not None else "n/a"
    d = h["root_derived"]
    lines.append(f"{h['key']} | {h['host']} | {h['device']} | {lb} | {h['t_opt']} | {h['t_central']} | {h['t_conservative']} | {d['central_h']:.4f} | {d['conservative_h']:.4f} | {d['central_h_per_100_roots']:.3f} | {d['conservative_h_per_100_roots']:.3f}")
lines.append("")
lines.append("RESTORE GATE (100 epoch units = 5 root equivalents)")
for h in hosts:
    g = h["restore_gate"]
    lines.append(f"{h['key']} | central_h {g['central_h']:.4f} | conservative_h {g['conservative_h']:.4f}")
lines.append("")
lines.append("BLOCK SIZES (epoch units, central/conservative hours for key hosts, prefork storage MB)")
for n in block_sizes:
    b = blocks[str(n)]
    lines.append(f"N={n} | epoch_units {b['epoch_units']} | flops_TFLOPs {b['total_flops_tflops']:.2f} | storage_MB {b['checkpoint_bundle_storage_mb']:.1f} | 4090_or_Ada central {b['hosts_central_h']['tasl7_gpu']:.3f} cons {b['hosts_conservative_h']['tasl7_gpu']:.3f} | TITANX central {b['hosts_central_h']['dt_gpu']:.3f} cons {b['hosts_conservative_h']['dt_gpu']:.3f} | tasl7_cpu central {b['hosts_central_h']['tasl7_cpu']:.3f} cons {b['hosts_conservative_h']['tasl7_cpu']:.3f}")
(OUT / "cost_tables.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
