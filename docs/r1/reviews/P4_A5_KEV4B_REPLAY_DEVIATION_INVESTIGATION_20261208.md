# Investigation: why the A5 (Kev-4B / pooled) dev replay deviates by 0.00428 when the other three arms replay at 0.0

**For:** coordinator → author (D.3b first priority). **Scope:** committed bytes only, in a fresh scratch clone.
No host access, labels, test rows or sealed payloads were read; only file hashes in the seal manifests were used.
Upstream sources were read at the pinned versions: `kev` @ `2074cc44` (public GitHub, the pip pin in
`pip_freeze_trackp-*.txt`), the `fla-core 0.5.2` wheel (PyPI) and Triton `release/3.2.x` `autotuner.py`.

**Base.** Compute measurement tip `618dec0a` (`compute-20261208-01-d3b-dev-replay`). Replay code `28fc6676`
(`local-20261208-01-a5-dev-replay`), follow-up `05903f06`. Phase-2 launcher `4b79adc3`, caller `a951e25c`.
P.4 records on `main` (`p4_phase2_exports_20261207/`, `p4_phase2_grid_final_20261207/`,
`p4_phase2_relaunch_20261207/`, `trackp_p4_arm_pins_20261207/`).

## Verdict (five lines)

1. **The binding is correct.** The replay loaded the right weights and the right temperature. Every hash link
   from the pin to the phase-2 reference is attempt-02 and agrees with the tree seal. Attempt-01 of the A5 cell
   holds only lease files.
2. **Hypothesis 1 (best ≠ last) is refuted as a discriminator.** In all four cells, including the three that
   replay at 0.0, the saved `best/` adapter differs from the final checkpoint's adapter, so every phase-2
   reference was computed after a best-checkpoint reload. The 0.00428 magnitude is also far too small for a
   wrong checkpoint.
3. **Most likely cause:** the Kev-4B bf16 forward is not reproducible from one process to the next. The A5
   reference logits were computed in a process whose runtime-chosen GPU kernel configurations differed from the
   fresh replay's (Triton 3.2.0 autotune of the fla-core 0.5.2 Gated DeltaNet kernels, with no persistent
   cache). The A5 fit was one of **eight Kev-4B fits launched at the same second (02:21:13Z) on all eight
   cards**. No other replayed reference came from such a launch. Confidence: about 60 % for this mechanism,
   about 85 % that the cause is process-level numerics of some kind, and at least 95 % that it is not a
   checkpoint, temperature, data or binding error.
4. **Cheapest confirming diagnostic, needing no GPU:** count the distinct values of the step-0 dev evaluation
   rows already in the sealed `stage_s/metrics.jsonl` of the 18 full-fold Kev-4B cells. Step 0 runs the same
   computation in every one of those processes (the same warm-started Kev-4B, the same 371 dev prompts, batch
   16). If they are not all bit-identical, the cross-process non-reproducibility is confirmed from evidence that
   already exists. A dev-only GPU probe (§5.2) then finds the fix.
5. **Fix that keeps the 0.001 ceiling:** make the predict-only runner reproduce the phase-2 kernel
   configuration exactly. Either replicate the phase-2 path, or pin the fla/Triton configs that bit-reproduce
   the sealed A5 logits. This changes only the runner and needs no author decision beyond the planned
   signature. If no configuration reproduces the reference, the A5 comparator has to be regenerated from the
   frozen tree and temperature under pinned kernels. That replaces the comparator named in the signed protocol,
   so it **needs an author decision**. Do not raise the ceiling, refit the temperature, reselect, or rerun until
   a draw passes.

## 1. What differs between A5 and the three passing arms

| | A5 = kev-4b/pooled | kev-0.8b/pooled | qwen3.5-4b-base/pooled | qwen3.5-0.8b-base/sweep2_only |
|---|---|---|---|---|
| wrapper | `PointerWrapper` (Kev rows) | `PointerWrapper` (Kev rows) | `BinTokenWrapper` | `BinTokenWrapper` |
| backbone / value heads | Qwen3.5-4B / 32 | Qwen3.5-0.8B / 16 | Qwen3.5-4B / 32 | Qwen3.5-0.8B / 16 |
| grad. checkpointing in fit (`p4_phase2_launch.py:376–384`) | on | off | on | off |
| data manifest | `9e6dd3c1…` | `9e6dd3c1…` (same dir, same val order) | `9e6dd3c1…` | `a51d7ad4…` (same 371 dev IDs) |
| attempt | **02** (retry) | 01 | 01 | 01 |
| training card / start (grid.json) | `GPU-5357dc5f` (index 5), 7 Dec 02:21:29Z | `GPU-9be33fd1`, 6 Dec 23:13:04Z | `GPU-3b36edea`, 7 Dec 03:00:45Z | `GPU-379470db`, 7 Dec 15:57:52Z |
| launch condition | **one of 8 identical Kev-4B fits leased in the same second on all 8 cards** (`p4_phase2_relaunch_20261207/captures/launch-state.txt:57–64`; grid rows 02:21:29–30Z) | ran alone (before the fix, GPU 0 lane only) | staggered start in a running grid | staggered start in a running grid |
| replay card | 0 `GPU-9be33fd1` | 1 `GPU-aa340032` | 3 `GPU-5d61f1bc` | 2 `GPU-f439cca8` |
| replay max \|Δp\| | **0.00427915704100959** | 0.0 | 0.0 | 0.0 |

The controls cover most of A5's ingredients:

- **kev-0.8b/pooled** uses the same data directory, the same val order, the same Kev encoder and row form, the
  same `PointerWrapper.load` and the same post-processing.
- **qwen3.5-4b-base/pooled** uses the same 4B backbone and kernel shapes, and the same gradient checkpointing.

Three more facts:

- Every replay ran on a different card from its training card, so a card change alone does not break
  bit-exactness.
- All four used the same host (`ucrtasl`), driver 545.23.08 and frozen runtime (`sha256_sorted e607c1d8…`,
  identical in all four `complete.json`).
- The "driver fix" between attempt-01 and attempt-02 was a shell-driver change: `export
  CUDA_VISIBLE_DEVICES=N` (`P4_PHASE2_GRID_DRIVER_FIX_REVIEW_20261207.md`), not an NVIDIA driver change. The
  passing qwen-4b cell ran under the same fixed driver and the same `published_main` (`19c40f6b`) as A5.

What A5 alone has is **Kev × 4B**, together with the **synchronised eight-process first wave** of the relaunch.

## 2. Hypotheses, ranked

### H-A (top): process-level non-reproducibility of the Kev-4B bf16 forward, through runtime kernel selection. About 60 % (about 85 % for "process-level numerics" broadly)

**Mechanism, from the pinned sources:**

- Host config `gpu.dtype = "bfloat16"` (`trackp_ada_v1.json:17`). Every arm is built in bf16 with `attn="sdpa"`
  (`r1/scripts/trackp.py:94–101` @ `a951e25c`).
- Qwen3.5's Gated DeltaNet layers run through `flash-linear-attention`/`fla-core 0.5.2`
  (`TRACKP_PHASE2_ENV_PINS_20261026.md`; the freeze is identical in phase 2 and in the replay).
- Triton is 3.2.0. Its `autotune()` has **no `cache_results`** (`python/triton/runtime/autotuner.py:310–311` on
  `release/3.2.x`). fla therefore falls back to per-process tuning:
  - `fla/utils/_compat.py:28–29` (`SUPPORTS_AUTOTUNE_CACHE` is false).
  - `fla_cache_autotune` uses its config directory only when `FLA_CACHE_MODE` is set, and the default is
    `disabled` (`fla/ops/utils/cache.py:52,62`).
  - So **every process times the candidate configs at its first forward and keeps the fastest.**
- Several autotuned forward kernels have configuration-dependent reductions:
  - `l2norm_fwd_kernel` (`fla/modules/l2norm.py:78–110`; used with `use_qk_l2norm_in_kernel`) tunes 25
    `BT × num_warps` configs under key `[D, NB]` and reduces with `tl.sum(b_x*b_x, 1)`. The layout of that
    reduction depends on the config.
  - `chunk_gated_delta_rule_fwd_kkt_solve_kernel` (`fla/ops/gated_delta_rule/chunk_fwd.py:30–37, 136–141`)
    tunes `BK ∈ {32, 64}` under key `[H, HV, K, BC]` and accumulates `K·Kᵀ` in `BK` blocks.
  - The keys hold head counts, not sequence values (`HV = 32` for both 4B arms). The choice is made by timing,
    so near-ties are resolved by noise.
- In the phase-2 process the first forward is the trainer's step-0 dev evaluation (`trainer.py:247`), on the
  same dev batches as the final prediction. The configs chosen there are the ones the reference used.

**Why A5 specifically:**

- The A5 process timed its kernels while seven other processes were importing, compiling the same Triton kernels
  and loading 9 GB models at the same moment. Triton's benchmark times launches with CUDA events, so host
  contention adds noise to the timings of small kernels.
- The replay process (and the three passing references) did not run under that load.
- One flipped choice in a reduction kernel changes bf16 roundings in every layer.

**Magnitude:**

- Changing roundings at bf16's 2⁻⁸ relative precision through 32 layers moves logits by about 1e-2. That gives
  `Δp ≈ p(1−p)·Δz ≤ 0.25 × 0.017 ≈ 0.004`, which is the observed 0.00428.
- A wrong checkpoint would move probabilities far more. Best and last are two or more evaluation intervals apart
  at lr 1e-4 (§3), which would be expected to give Δp of order 1e-2 to 1e-1.

**What would weaken H-A:**

- If the qwen-4b processes share the same timing near-ties, they could flip as well. They did not here, but
  that is one draw.
- If D1 (§5.1) finds all Kev-4B step-0 rows bit-identical across the 18 processes, H-A drops sharply and H-B
  becomes the lead.

### H-B: the in-process phase-2 path differs from a fresh build only for Kev-4B. About 15 %

Candidates:

- Gradient checkpointing enabled on the Kev-4B backbone (`p4_phase2_launch.py:376–384`; `model.py:200–202`).
- `seed_everything(0)` before the build (`:379`).
- Warm-start, train, then `model.load(best)` (`trainer.py:295`) versus a fresh `_build` + `load`
  (`p4_predict_only.py:679–680` @ `28fc6676`).

Code reading finds no eval-time effect:

- HF gradient checkpointing acts only when `self.training` is true. `predict_logits` calls `model.eval()` under
  `@torch.no_grad()` (`sft.py:78–85`).
- `PointerWrapper.load` restores every trained tensor: the full peft state dict, refusing partial loads
  (`model.py:231–257`); the heads, strict, including Kev's pointer head; and `pointer_temperature`
  (`:322–326`).
- Kev's `_rows_hidden` chunks rows in eval by token budget alone (`kev/model.py:41–47, 335–342`). That chunking
  is identical in both processes.
- `warm_start` loads only adapter tensors and the head (`kev/checkpoint.py:318–357`).

The Qwen-4B control was checkpointed too and replays exactly. H-B therefore stays a minority hypothesis, tested
by the probe's phase-2-path leg (§5.2).

### H-C: card-dependent deterministic numerics (card 5 against card 0). About 5 % on its own

All three passing replays ran on cards other than their training cards. That argues against a deterministic
card effect. A card-biased autotune choice is part of H-A, and the probe's card-5 leg tests it.

### H-D: refuted or near-refuted (at most 5 % combined)

- **D1, best ≠ last / reload skipped.** The seal manifest shows `best/adapter/adapter_model.safetensors` ≠ the
  final checkpoint's adapter in **all four** cells:

  | cell | best | final ckpt |
  |---|---|---|
  | kev-4b | `6783cfd2…` | step 150 `9170fef4…` |
  | kev-0.8b | `dfaafd50…` | step 420 `1080f8f3…` |
  | qwen-0.8b | `75209f77…` | step 180 `6e37f556…` |
  | qwen-4b | `a81eecdb…` | step 330 `addb7681…` |

  Heads and manifests differ too; `adapter_config.json` is the same. So best ≠ last for every arm and every
  reference went through the reload (`trainer.py:293–297`, then `sft.py:143–144`). With patience 2 and evals
  every quarter epoch, the best step lies two or more evals before the last. That is an inference: `best.json`
  bytes are not committed, only hash `28338213…`.
- **D2, attempt-02 provenance / wrong artefact.** Every link is attempt-02 and matches the seal
  (`SEAL_MANIFEST.sha256` `e702c1a2…`):
  - pin `full/kev-4b.json` (`5b2f9da7…` at `28fc6676`; `629f3aaa…` on main, differing only in the renamed
    `launch.published_main` → `calibration_published_main`) →
  - `best_tree 868413fa…`, `best/manifest.json 395c313d…` →
  - selection `4fa03146…` candidate `kev-4b/pooled` (attempt-02, `prediction_sha256 29fdad2d…`, checkpoint
    `395c313d…`) →
  - `temperature.json 51dc1879…` (checkpoint `395c313d…`, data `9e6dd3c1…`, source predictions `29fdad2d…`,
    T = 1.0392511862253513, fit_rows 371) →
  - calibration `complete.json 02f12930…` → `calibrated/predictions.json 114ed39e…`, which is exactly the
    replay's `phase2_predictions_sha256`.

  Attempt-01 holds only `lease-start.json`, `lease-receipt.json` and `gpu-lease.jsonl` in the seal: no
  `stage_s`, no model and no predictions. The replay's `verify_pin` re-hashed the tree, the manifest files, the
  temperature binding and the staged weights before the forward (`p4_predict_only.py:321–353`).
- **D3, staged weights / base mismatch.** `verify_pin` passed `model_config(arm) == staged_weights_sha256`. The
  arm-pins review found that digest equal to `model_files` in all 72 committed learning-cell receipts
  (`P4_PHASE2_ARM_PINS_CLAUDE_REVIEW_20261207.md` §8).
- **D4, batch size / order / prompts.** The reference is `predict_logits(model, val_prompts)` at the default
  batch 16 (`sft.py:78, 144`), and the replay uses batch 16 in sorted phase-2 order (`p4_predict_only.py:46,
  497–515`). kev-0.8b/pooled uses the same data directory and wrapper and replays exactly, so a Kev-specific
  order or prompt difference would have shown there.
- **D5, dtype / attention chosen by model size.** The only size-dependent branch in the fit is gradient
  checkpointing (H-B). The dtype comes from the host config for every arm, and Kev always uses `attn="sdpa"`.
  Post-processing (float32 softmax, `apply_calibration`, inert rows set to one-hot) is identical, which the three
  exact matches prove.

## 3. Quantitative notes

- 0.00428 max |Δp| over 371 × 12 values is bf16-noise scale (§2 H-A). It is not checkpoint scale. For A5 the
  final checkpoint is step 150, with about 119 steps per epoch (1904 train rows / 16) and evaluations about every
  30 steps. Patience 2 puts the best step two evaluations (about 60 steps at lr 1e-4) before the end.
- The temperature (1.0393) was fitted on the in-process draw. A shift of a few 1e-3 in p moves the fitted T only
  negligibly. T stays frozen in every fix path anyway.
- The selection is not in question. No fix path recomputes it, and the frozen choice (`primary_kev =
  kev-4b/pooled`) stands.

## 4. Live-run risk this exposes (all arms)

Local's follow-up formula is `tolerance = min(0.001, max(10 × measured_max, 1e-4))` (`05903f06`). If the
measured maximum becomes 0.0 after a fix, the live predict-only tolerance is **1e-4**. Under H-A, any arm's live
process can pick a different config and STOP at that tolerance, even an arm that passed at 0.0 today. The fix
should therefore pin the kernel configuration for **all four** full arms, not only A5.

## 5. Recommended diagnostics

### 5.1 D1: step-0 census (no GPU, dev aggregates only, minutes). The single cheapest confirming check

**Why it works:** the trainer's step-0 evaluation (`trainer.py:246–248`) runs the same forward in every
full-fold cell of one arm.

- **Kev:** the warm-started released adapter and pointer head. The belief logits do not depend on seed or lr;
  the action head plays no part in them.
- **Qwen:** the LoRA B matrix starts at zero and the token rows start at their mean, so the step-0 logits do not
  depend on the seed either.
- **Inputs:** the same 371 dev prompts in the same order, for pooled and sweep2_only (same pre-dedup IDs
  `fdd8e96e…`, same scored digest `50961a5d…`).
- **Kernels:** step 0 is the process's first forward, so it is where that process's autotuned configs are fixed.

Bit-identical step-0 rows across processes therefore mean identical numerics, and differing rows mean
process-level non-reproducibility.

**What to run:** on Ada, read-only, inside the phase-2 run root:

```bash
cd /data1/zli538/paperb_p4_phase2_20261206
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
SEAL="$CODE/docs/r1/reports/p4_phase2_exports_20261207/seal/SEAL_MANIFEST.sha256"   # e702c1a2…
"$PY" -I - "$SEAL" > step0_census.json <<'EOF'
import collections, glob, hashlib, json, sys
seal = {}
for line in open(sys.argv[1]).read().splitlines():
    sha, path = line.split(None, 1); seal[path] = sha
out = {}
for arm in ("kev-4b", "kev-0.8b", "qwen3.5-4b-base", "qwen3.5-0.8b-base"):
    classes, rows = collections.defaultdict(list), {}
    for p in sorted(glob.glob(f"out/trackp-p4-p2-a5-20261206-a/full/*/{arm}-lr*-s*/attempt-0*/stage_s/metrics.jsonl")):
        if p not in seal: continue                      # unsealed / STOP-era trees are skipped
        raw = open(p, "rb").read()
        assert hashlib.sha256(raw).hexdigest() == seal[p], p
        r = next(d for d in map(json.loads, raw.decode().splitlines()) if d.get("kind") == "eval" and d.get("step") == 0)
        key = tuple(sorted((k, repr(v)) for k, v in r.items() if k.startswith("val_") and k != "val_rps_skill"))
        classes[key].append(p.split("/")[3] + "/" + p.split("/")[4] + "/" + p.split("/")[5]); rows[p] = r
    fields = [k for k in next(iter(rows.values())) if k.startswith("val_") and isinstance(next(iter(rows.values()))[k], float) and k != "val_rps_skill"]
    spread = {k: max(r[k] for r in rows.values()) - min(r[k] for r in rows.values()) for k in fields}
    out[arm] = {"n_cells": len(rows), "n_distinct_step0": len(classes),
                "classes": sorted(classes.values(), key=len, reverse=True), "max_minus_min": spread}
print(json.dumps(out, indent=1))
EOF
```

- **Output:** equality classes (cell lists) and spreads only. No metric value is printed; the spread is a
  difference, not a value. It is dev-only, reads nothing from test, and reads no label file; `metrics.jsonl` holds
  aggregate dev metrics like the exported `selection.json` skills. Join the classes offline with
  `p4_phase2_grid_final_20261207/captures/grid.json` (card, start time, attempt). The A5 `metrics.jsonl` is
  `80b83f8a…` in the seal.
- **If Kev-4B shows more than one class** while Kev-0.8B and Qwen show one each, or the eight 02:21:29Z
  first-wave cells split from the lone `kev-4b-lr1e-05-s0/attempt-01` (card 0, 6 Dec 23:42Z): H-A is confirmed
  from existing evidence. Go to §5.2 to find the pinnable config.
- **If all 18 Kev-4B step-0 rows are bit-identical**, including across the contended wave: H-A is unlikely. The
  deviation then arises after step 0 in the training process (H-B), and §5.2's phase-2-path leg is the test.

### 5.2 D2: A5 replay-determinism probe (GPU, dev rows only, about 0.07 device-h; needs a Compute card and a small reviewed script)

**What it is:**

- A new engineering-only script, for example `r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py`, on a Local
  branch from `28fc6676`.
- It reuses `load_arm`, `verify_pin`, `load_dev_prompts`, `score_in_order` and `sft.predict_logits`.
- **Inputs:** the staged feature-only A5 projection (`dev_prompts_sha256 19deafd5…`), the pinned best tree
  (`868413fa…`), and the sealed raw dev logits `…/kev-4b-lr0.0001-s0/attempt-02/stage_s/pred_val_logits.npy`
  (seal `10251774…`). It reads no test features and no labels.

**What it writes, per leg:**

- the 371×12 logits;
- max |Δlogit| and max |Δp| against the reference (after float32 softmax, T = 1.0392511862253513, inert rows
  one-hot, against `114ed39e…`);
- the number of bit-identical rows and the per-batch maximum for the 24 batches;
- the leg-to-leg comparisons;
- stderr with `TRITON_PRINT_AUTOTUNING=1`, which shows each kernel's chosen config.

```bash
# same clean checkout, venv, assets, harness and offline env as run-20261208c; no other job on cards 0 and 5
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TRITON_PRINT_AUTOTUNING=1
P="$PY -IB $CODE/r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py --arm A5 --dev-prompts-sha256 19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc --reference-logits-sha256 10251774…"
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be; C5=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
CUDA_VISIBLE_DEVICES=$C0 $P --leg fresh --passes 2 --out probe/fresh-a  2> probe/fresh-a.err   # F1a, F1b (same process)
CUDA_VISIBLE_DEVICES=$C0 $P --leg fresh --passes 1 --out probe/fresh-b  2> probe/fresh-b.err   # F2 (second process)
CUDA_VISIBLE_DEVICES=$C5 $P --leg fresh --passes 1 --out probe/card5    2> probe/card5.err     # F3 (A5's training card)
CUDA_VISIBLE_DEVICES=$C0 $P --leg phase2-path   --out probe/p2path      2> probe/p2path.err    # E
```

**The phase-2-path leg (E):**

- It runs `seed_everything(0)`, then `trackp._build(SimpleNamespace(base="kev-4b", seed=0, tiny=False,
  head_form="softmax12"), config)`, then `enable_gradient_checkpointing()`.
- It then runs one `sft.predict_logits` over the dev prompts with the warm-start weights. This mirrors the
  step-0 forward without computing metrics, so no labels are needed.
- Then `model.train()`, `model.load(best)` and `sft.predict_logits` again, as in `p4_phase2_launch.py:379–387`,
  `trainer.py:247, 295` and `sft.py:144`.
- Training steps are not emulated, because they would need labels.

Optional controls, at about 0.016 device-h each:

- the same `fresh` leg on `kev-4b-lr1e-05-s0/attempt-01` (seal `best/manifest.json ca1e900d…`, logits
  `1fb3a573…`, a lone pre-fix run);
- the same leg on one first-wave sibling such as `kev-4b-lr0.0001-s1/attempt-02` (manifest `7ffe9c32…`, logits
  `c38f35fb…`).

| Outcome | Reading | Next |
|---|---|---|
| F1a ≠ F1b | within-process nondeterminism (atomics); bit-exact replay impossible | measure the spread; author decision (§6 fallback) |
| F1 ≠ F2, autotune lines differ | **H-A confirmed** | pinned-config sweep (below) |
| F3 = reference bit-exactly | card-biased selection (H-A or H-C) | pin the card-5 configs (from `card5.err`) |
| E = reference, F1 = F2 ≠ reference | **H-B confirmed** | replicate the phase-2 path in the runner (§6.1) |
| F1 = F2 = F3 = E ≠ reference | the phase-2 process state cannot be recreated | sweep; if that fails, fallback (§6.2) |

**Pinned-config sweep** (conditional, about 0.015 device-h per point):

- Before the first forward in a `fresh` leg, restrict the autotuners of the config-sensitive kernels to a single
  config. The kernels are `fla.modules.l2norm.l2norm_fwd_kernel` and
  `fla.ops.gated_delta_rule.chunk_fwd.chunk_gated_delta_rule_fwd_kkt_solve_kernel`, plus any kernel whose chosen
  config differs between legs in the `*.err` logs. Restrict each by setting its `.configs` list to one entry.
- Then enumerate the few combinations that differ numerically.
- **A combination that reproduces the 371×12 sealed logits bit-for-bit identifies the phase-2 configuration.**
  Bit-exact agreement cannot happen by chance, so this is a reproduction, not a tolerance pass.

## 6. Recommended fix path (0.001 ceiling kept)

**What the freeze binds:** the frozen checkpoint (`best_tree 868413fa…`, manifest `395c313d…`) and the frozen
temperature (`51dc1879…`, T = 1.0392511862253513). The dev replay is an engineering fidelity check: it shows the
predict-only path computes what phase 2 computed. Every legitimate fix keeps both objects untouched.

1. **Preferred, no author decision beyond the planned signature: make the runner reproduce phase 2.**
   - If H-B is confirmed, `p4_predict_only.py` replicates the phase-2 inference preamble for every arm: the seed,
     `enable_gradient_checkpointing()` exactly where `p4_phase2_launch.py:376` enables it, and the step-0-style
     warm-up forward before `load(best)`.
   - If H-A is confirmed and the sweep finds the configuration, the runner pins those kernel configs before the
     first forward. Use per-arm pins recorded from the probe; for the three passing arms, pin the configs their
     own replays chose, so the live run cannot flip under the 1e-4 tolerance floor (§4).
   - Either way it is a reviewed Local code change with tests. The comparator stays the sealed phase-2
     `calibrated/predictions.json` (`114ed39e…`).
   - Then Compute re-runs the four-arm dev measurement under a new card, with the expected result 0.0 × 4, and
     the signature formula proceeds as drafted.
2. **Fallback, needs an author decision: regenerate the A5 dev comparator** if no configuration reproduces the
   phase-2 logits (the reference was a non-reproducible draw).
   - Under a reviewed procedure, compute the A5 dev predictions from the frozen tree and frozen T in a fresh
     process under pinned kernel configs.
   - Show a second fresh process reproduces them at 0.0.
   - Record the regenerated hash and its max |Δp| against `114ed39e…` (expected about 0.0043).
   - Do not refit the temperature and do not recompute the selection.
   - This is legitimate because the freeze binds the checkpoint and temperature, not the training process's
     logits. It does replace the comparator that the signed predict-only protocol names for A5, and the freeze
     record has to disclose that the phase-2 A5 dev predictions reproduce only to about 4e-3. So the author
     decides.
3. **Not legitimate:**
   - raising the 0.001 ceiling (the author kept it);
   - retrying the measurement until a draw falls under 0.001, which is selection on noise;
   - refitting the temperature, reselecting, retraining, or substituting another attempt or checkpoint.

## 7. Limits of this investigation

- No host bytes were read. `best.json`, `metrics.jsonl` and `pred_val_logits.npy` are known by hash only. Which
  kernel config each process chose is not recorded anywhere committed: phase 2 did not set
  `TRITON_PRINT_AUTOTUNING`.
- The fla/Triton reading is from the public sources at the pinned versions. Whether a given config flip changes
  bits for these shapes is an inference, which D1/D2 settle.
- The H-A probability rests on the unique launch condition of the A5 process and on the absence of any
  deterministic Kev-4B-only difference in the code.

## Addendum A (8 Dec): after the §5.2 probe and the §5.1 census

**Inputs.** The probe record `compute-20261208-01-a5-probe` @ `e378544d`
(`docs/r1/reports/a5_kev4b_probe_20261208/RECORD.md`) and the census record in the same branch
(`docs/r1/reports/d3b_kev4b_step0_census_20261208/RECORD.md`). Code read at `a951e25c`, `kev` @ `2074cc44` and
fla-core 0.5.2. Committed bytes only, as before.

### A.1 What the probe settles

**Census (§5.1).**
- Kev-4B step 0 has 2 states across its 18 cells (10/8). Kev-0.8B has 3 (15/2/1).
- So the warm-started Kev forward differs from process to process in both sizes. The spreads are tiny
  (`val_nll` 3e-5 for Kev-4B).
- The first-wave contention story in §2 is **not** supported: the 10/8 split does not follow the launch wave.

**Probe (§5.2).**
- The fresh legs fall into two states: A (`fresh-a` = `phase2-path`) and B (`fresh-b` = `original-card`).
  They differ on 3/371 rows (max |Δlogit| 0.0444), and those differences line up with the Triton autotune picks.
- The sealed `pred_val_logits.npy` (`10251774…`) is a third state. Against every leg: max |Δlogit| 0.14103,
  max |Δp| 0.004279, median per-row max |Δlogit| about 0.034. The per-row scalar fit is about 0.9996, so the
  difference is **not** a logit scale or temperature effect.

**Key inference from the probe's own counts: the sealed logits came from the frozen weights.**
- State B matches the sealed logits bit-for-bit on 3/371 rows, and state A on 0/371.
- A and B differ on exactly 3 rows. If B matched the sealed logits on any row where A = B, A would match there
  too. So the 3 rows where B is exact are exactly the 3 rows where A ≠ B.
- **371 = 23 × 16 + 3.** The replay scores the dev rows in phase-2 order at batch 16, so the last batch has
  exactly 3 rows. The natural reading is that those 3 rows are the final 3-row batch.
- A row's 12 logits depend on every LoRA tensor (backbone and DeltaNet projections), the pointer head and the
  base weights. Bit-identical logits on any row therefore mean **the sealed process ran the same weights as the
  frozen tree** (`868413fa…`).
- What differs is the computation of the 23 full 16-row batches. Several autotuned fla kernels have keys that
  depend on batch shape:
  - `chunk_local_cumsum` keys on `B` (`fla/ops/utils/cumsum.py:147`);
  - `l2norm_fwd_kernel` keys on `NB = cdiv(B·L·H, 65536)` (`fla/modules/l2norm.py:78–83, 173`).
- In the sealed process, the 16-row-batch keys got a config that neither fresh state chose. The 3-row-batch key
  got the config that state B chose.
- **To verify (CPU, minutes):** the indices of the 3 B-exact rows should be 368–370 in phase-2 order, and the
  per-batch maximum |Δlogit| should be 0 for batch 23 under state B and above 0 for batches 0–22 under both
  states.

### A.2 Answers to the coordinator's question (1): which model state wrote `pred_val_logits.npy`

**Writer.**
- `sft.run_stage_s` writes it (`sft.py:144, 172`), immediately after `trainer.train()` returns.
- `trainer.train()` ends with `self.model.load(self.run_dir / "best")` (`trainer.py:293–297`; patience 2 is
  set, so the branch runs).
- So it is the **in-memory model after reloading `best/`**. Nothing runs between the reload and
  `predict_logits`, which calls `model.eval()` under `@torch.no_grad()` (`sft.py:76–85`).

**What the reload replaces** (`model.py:231–257, 322–326`):
- **Adapter:** the full peft adapter state dict, every LoRA A/B including the DeltaNet `in_proj_*`/`out_proj`
  targets. It refuses a partial adapter or unexpected keys.
- **Heads:** strict, covering Kev's pointer head `q`/`k` (the same module object as `self.kev.head`) and the
  action head.
- **`pointer_temperature`:** restored (1.0, checked by `verify_pin`).

**What it does not replace, and why that is harmless:**
- It does not replace base weights or buffers. They are not trainable:
  - peft leaves only `lora_` tensors trainable (`bias="none"`);
  - the optimizer holds only `model.trainable_parameters()` (`trainer.py`, `__init__` groups;
    `kev/model.py:507–508`);
  - Kev's config has no `modules_to_save` and no `trainable_token_indices` (`special_embeddings=False`,
    `kev/model.py:262–271`).
- Nothing in the training path merges the adapter. `merge_and_unload` exists only in Kev's serving loader
  (`kev/checkpoint.py:297–312`), and this project does not call it.

**Dtypes:**
- The base is bf16 (host config). The pointer and action heads are fp32 `nn.Linear`. The LoRA tensors keep
  whatever dtype peft gives them at `get_peft_model`.
- The saved and reloaded bytes go through the same build, so the in-memory dtype after reload equals the
  fresh-process dtype by construction. A dtype gap could not survive the bit-exact last batch anyway.

**Kev-4B against Kev-0.8B in the code:**
- The same wrapper, the same LoRA targets and rank, the same save/load, the same tokenizer files
  (`tokenizer.json` identical) and the same post-processing.
- The only differences are (a) gradient checkpointing, which acts only in training and which the
  `phase2-path` leg reproduced without effect, and (b) the kernel shapes (`HV = 32` against 16, hidden 2560
  against 1024). (b) changes which autotune keys and timings arise.
- No tied-weight, quantisation or `modules_to_save` difference exists.

**Conclusion for (1).** The weight-state hypotheses are refuted: in-memory post-training state, partial reload,
dtype gap, unsaved trainable tensor, merge. The sealed logits are the frozen tree's output under a
runtime-chosen kernel configuration for the 16-row batches that the fresh legs did not pick. This is a refined
H-A: process-level kernel selection with no contention cause. I now put it at about 80 %, conditional on the
last-batch check in A.1.

### A.3 Question (2): minimal dev-only legs (≤ 0.05 device-h, one card, card 0)

All legs use the reviewed probe (`local-20261208-01-a5-replay-probe` @ `64e45a3e`) plus three small flags for
Local to add: `--batches`, `--pin`, `--sweep`. They use the same env, prompts (`19deafd5…`), tree (`868413fa…`)
and sealed logits (`10251774…`) as the run in `e378544d`, and add no labels and no test rows.

**L0 (host CPU, 0 device-h). Locate the matching rows.** From the saved leg logits and the sealed `.npy`, print
the indices of the bit-exact rows and the per-batch maximum |Δlogit| (24 batches of 16, the last of 3).
- **Rows 368–370 and only batch 23 exact:** go to L1.
- **Anything else:** run the fallback legs L3–L4.

**L1 (GPU, about 0.02 device-h, one process). Per-kernel config sweep on batch 0 only.**
- Build and load best once. Then, for each config-sensitive kernel in `analysis/autotune.txt`
  (`l2norm_fwd_kernel`, `chunk_local_cumsum_scalar_kernel`, `recompute_w_u_fwd_kernel`,
  `chunk_gated_delta_rule_fwd_kkt_solve_kernel`, `chunk_gated_delta_rule_fwd_kernel_h`, `chunk_fwd_kernel_o`,
  `solve_tril`):
  1. restrict the autotuner to one config (`kernel.configs = [c]`; clear `kernel.cache`);
  2. score dev batch 0 (16 rows, about 2 s);
  3. compare those rows bit-for-bit with sealed rows 0–15.
- Vary one kernel at a time from the state-A picks, about 60 passes. Then try pairs among the kernels that change
  bits.
- Print the matching assignment(s) with their autotune keys. Command shape:

```bash
CUDA_VISIBLE_DEVICES=GPU-9be33fd1-8eeb-497d-772a-87362d6720be TRITON_PRINT_AUTOTUNING=1 \
  "$PY" -IB "$CODE/r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py" --arm A5 --leg fresh \
  --dev-prompts-sha256 19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc \
  --reference-logits-sha256 10251774… --batches 0 --sweep one-at-a-time,pairs --out probe/sweep 2> probe/sweep.err
```

**L2 (GPU, about 0.015 device-h). Confirm.** Pin the L1 assignment for the 16-row keys and the state-B picks for
the 3-row key, then score all 371 rows. Require **371/371 bit-exact** against `10251774…`, then 0.0 against
`114ed39e…` after T = 1.0392511862253513.

```bash
CUDA_VISIBLE_DEVICES=GPU-9be33fd1-8eeb-497d-772a-87362d6720be "$PY" -IB …/p4_a5_replay_probe.py --arm A5 \
  --leg fresh --pin probe/sweep/match.json --passes 2 --out probe/pinned 2> probe/pinned.err
```

This reproduces the sealed state from the frozen tree. The fix is §6.1: the runner pins these configs for all
four arms, and the comparator does not change.

**Fallback legs (only if L0 refutes the last-batch reading).** About 0.016 device-h each; pick at most two.
- **L3, final checkpoint and component swap (one process).**
  - Load `ckpt/step_0000150/model` (manifest `85215986…`, adapter `9170fef4…`, heads `8bd2cec3…`) and score.
  - Then score the best adapter with the final heads, and the final adapter with the best heads.
  - With `--audit-state`, also print every `requires_grad` parameter and buffer (name, dtype, shape), whether
    each is covered by the adapter or head keys, and per-tensor equality of the loaded parameter against the
    saved safetensors tensor. Names, dtypes and booleans only.
  - A match against the sealed logits localises a reload failure.
- **L4, crossed-lr controls (two fresh processes).**
  - `full/pooled/kev-0.8b-lr0.0001-s0/attempt-01`: best manifest `2d0e18a6…`, sealed logits `df0e4e82…`.
    This is Kev-0.8B at A5's rate.
  - `full/pooled/kev-4b-lr1e-05-s0/attempt-01`: best manifest `ca1e900d…`, sealed logits `1fb3a573…`.
    This is Kev-4B at Kev-0.8B's rate.
  - Kev-0.8B at 1e-4 deviating while Kev-4B at 1e-5 replays would point to training-amount state rather than
    size.

### A.4 Question (3): the decision the author faces if the sealed state cannot be reproduced

This arises only if L1–L2 find no pinned configuration that bit-reproduces the sealed logits.

**What the freeze binds:** the checkpoint `868413fa…`/`395c313d…` and the temperature `51dc1879…`
(T = 1.0392511862253513). The sealed dev logits are a by-product of the phase-2 process.

**The option on the table: regenerate the A5 dev comparator.**
- Compute it from the frozen tree and frozen T under pinned kernel configs (state A, recorded per kernel).
- Prove it reproducible: a second fresh process at 0.0.
- Record its hash and the 0.004279 max |Δp| (0.14103 max |Δlogit|) against the sealed file.
- Then hold the predict-only replay to it at the unchanged 0.001 ceiling. This replaces the comparator named in
  the signed protocol, so it needs the author's decision.

**Selection impact.**
- `primary_kev` compares uncalibrated mean dev RPS skill over seeds: `kev-4b/pooled` 0.14717 at lr 1e-4 against
  `kev-0.8b/pooled` 0.09588, a margin of 0.0513. The best rate inside `kev-4b/pooled` is 0.14717 against
  0.10573.
- The A5 cell is one of three seeds in the 0.14717 mean. Its own skill would have to fall by 3 × 0.0513 ≈ 0.154
  to flip `primary_kev`, and by about 0.124 to flip the rate.
- A perturbation whose largest probability change is 0.0043 cannot plausibly do that. The exact figure needs dev
  labels. Compute can recompute the seed-0 skill from the regenerated predictions **as a disclosure check, not a
  reselection**.
- The seven first-wave sibling cells also have process-dependent logits, at the same tiny scale.

**Temperature.**
- T was fitted by the signed `calibrate` step on the sealed predictions and is bound by hash in the pin.
- Refitting it on regenerated predictions would create a calibration that the signed launcher never produced.
  It is **not permitted under the freeze without an explicit author decision**, and not worth one: a 0.004 shift
  in p moves the T optimum negligibly.
- Compute may report a refit **for information only**: the refitted T and the change in dev ECE, never adopted.

**Is the frozen pair (checkpoint, T) still coherent?** Yes. Both are fixed objects, and the gap between the two
kernel states is far below anything the temperature resolves. The freeze record should disclose:
- the A5 phase-2 dev logits reproduce from the frozen tree only to max |Δp| 0.0043 because of runtime kernel
  selection;
- T was fitted on that phase-2 draw;
- the predict-only path is verified against the regenerated, reproducible comparator.

**Not acceptable:** raising the ceiling; retrying until a draw passes; refitting or reselecting silently;
retraining A5.

**Options for the author** (proposed reply strings; the author has not given any of these):

- Proposed reply (NOT yet given by the author): "A5: run the L0–L2 pinned-config legs first; if a pinned
  configuration reproduces the sealed logits 371/371, pin it in predict-only for all four arms and keep the
  sealed comparator and the 0.001 ceiling."
- Proposed reply (NOT yet given by the author): "A5: if no pinned configuration reproduces the sealed logits,
  regenerate the A5 dev comparator from the frozen tree 868413fa and frozen T 1.0392511862253513 (no refit, no
  reselection) under pinned kernels, record the 0.004279 difference and a dev selection/calibration disclosure
  check, and keep the 0.001 ceiling against the regenerated file."
- Proposed reply (NOT yet given by the author): "A5: keep the sealed phase-2 comparator as the only reference;
  A5 predict-only and the arms freeze stay blocked until a reviewed path reproduces it exactly."
