# M1 desk page — four models, public local weights (16 December 2026)

Tier 1/2 desk and read-only metadata (HF API/tree at the exact revisions below). **Public weights only;
no project row goes to a hosted API or demo; all inference will be local.** Estimates are planning
numbers, not measured peaks; measure the actual peak on the chosen card before scheduling a workload.

| Model | Repo @ exact revision | Licence | Parameters / precision | Weight / repo download size | Peak-memory estimate | Host that fits now | Disk check |
|---|---|---|---|---|---|---|---|
| **D3-Mini** | `vllm-sr/d3-mini` @ `df99bf4ca4418bc6908ee68e9b7479af1f3b8800` | Apache-2.0 (not gated) | 4.54B total (incl. 0.33B vision), **BF16** | weights **8.46 GiB** (9,081,227,360 B) + tiny readout; repo **8.48 GiB** | ~**10–12 GiB** (weights + KV/activations at ≤1k tokens); tight on 16 GB | **TASL-7** RTX 4090 24 GB (free); **dual-v100 GPU1** 16 GB only if measured peak clears (~fp16); deepthought2 L40S 46 GB shared (≈32 GiB free); Ada 48 GB when back. Not deepthought TITAN X 12 GB (sm_52, tight) | 8.48 GiB; all qualified paths have room (`/data/paperb` 351G free on dual-v100; TASL-7 333G; deepthought2 `/work` 632G) |
| **D3-Ultra** | `vllm-sr/d3-ultra` @ `3ac9ff15579ca9193a0d44f4fa9056f2ea62731d` | Apache-2.0 (not gated) | 26.09B total (incl. 0.46B vision), **BF16** | weights **48.59 GiB** (52,176,025,120 B); repo **48.63 GiB** | ~**51–56 GiB** (weights alone exceed every current single card: Ada 48 GB, L40S 46 GB, 4090 24 GB, V100 16 GB) | **None at BF16 today** (needs ≥56–64 GB GPU or a qualified quantization change; no host fits) | 48.63 GiB; fits `/data/paperb` sequentially (351G free) |
| **GLiDE-27B** | `fastino/GLiDE-27B` @ `061c7d4312670f98261c007f5fd24851a64124dc` | `other` — **fastino-community** custom licence (not gated) | 26.085B total (incl. 0.86 GiB vision), **BF16** | weights **48.59 GiB** (52,173,420,384 B; 51.2 GB text LM + 0.92 GB vision per card); repo **48.61 GiB** | Card: **52.2 GB** after loading, **56.4 GB peak**; needs **one 80 GB GPU** | **None today** (no ≥80 GB GPU: Ada 48 GB back later, L40S 46 GB, 4090 24 GB, V100 16 GB) | 48.61 GiB; fits `/data/paperb` sequentially |
| **Nemotron 3.5 Lightning** | `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16` @ `a9904d24bcc1d289a1950fa9d2b978c47cf903b9` | `other` — **openmdw-1.1** (not gated) | 31.58B total (30.91B BF16 + 3k F32), MoE A3B, **BF16**, generative reasoning | weights **61.31 GiB** (65,827,374,264 B, 14 shards); repo **61.32 GiB** | ~**64–70 GiB** BF16 (weights + KV/activations); no current single card fits (max 48 GB Ada when back) | **None at BF16 today**; a 4-bit quantized route (~17–20 GiB estimate, not downloaded/qualified) would need a separate precision/interface check and measured peak | 61.32 GiB; fits `/data/paperb` sequentially |

## Notes on interfaces and disk

- **Structured-choice models (D3-Mini, D3-Ultra, GLiDE-27B):** state + typed `choice` question with 12
  criteria; answer is a full probability map for every option, no generated text. Adapter presents the 12
  canonical options as `cat_00`…`cat_11` keyed by category ID and maps the returned probabilities back by
  ID; option order never changes the mapping. D3 cards' `decision_config.json` is `d3-code-readout-v1`
  (BF16, Qwen3.5 lineage); GLiDE uses `glide-v1` and its local `glide` package.
- **Nemotron 3.5 Lightning:** generative model; forecast is a **fixed constrained next-token readout**
  over 12 verified single-token identifiers after one common prefix, with the **reasoning mode recorded**
  in the binding. A multi-token/duplicate identifier or a changed reasoning mode that alters the binding
  is an incompatible interface (coverage result, not silently re-bound).
- **Disk and paths:** per the Coordinator's 04:25 update, environments, models and caches on dual-v100 go
  under `/data/paperb` (`/dev/sda1`, 469G, 351G free), not `/` (152G free). The four repos total ~167 GiB
  and fit `/data/paperb` with sequential or all-at-once staging; do not touch existing `/data/models`
  content. Other reachable hosts: TASL-7 333G free, deepthought2 `/work` 632G and `/ceph` 330T free.
  Ada and TASL-2 are currently unreachable, so their disk state is unknown.
- **What does not fit now:** D3-Ultra, GLiDE-27B and Lightning at BF16 have **no qualified current
  single-GPU host**; D3-Mini is the first feasible real-model download/run (TASL-7 24 GB or dual-v100
  GPU1 16 GB after a measured peak check). The structured adapter (all three choice models) and the
  Lightning readout binding/parser are implemented and fixture-tested now; no model weights were
  downloaded or inferred in this delivery.
