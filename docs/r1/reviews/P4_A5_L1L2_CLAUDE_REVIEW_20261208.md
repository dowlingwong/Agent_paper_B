# Review: A5 L1/L2 kernel sweep and pinned full replay (tier E, independent)

**Target.** Branch `local-20261208-01-a5-l1l2` @ `7a7c689757dede8aeb2abadcd596880775f8e234`. The diff against
`64e45a3e` covers three files:

- `r1/scripts/htcondor/trackp_p4/p4_a5_kernel_sweep.py` (new, 172 lines);
- `r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py` (+233/−57, including the follow-ups `e7ccc688` and
  `3cfe36a5`);
- `r1/tests/test_trackp_p4_a5_replay_probe.py` (+190).

The proposal section in `docs/r1/proposals/A5_KEV4B_REPLAY_DIAGNOSTIC_20261208.md` is also new. The other ~100
files in the diff are merged Compute records from main and are out of scope.

**Context.** Two documents set the background. The first is L0 (`compute-20261208-01-a5-l0` @ `e9fb18a2`): the
sealed logits match state B only on rows 368–370, and all 23 full batches differ from both fresh states. The
second is investigation addendum A (`fc2b1247`).

**Method.**

- I used committed bytes only, in a scratch clone.
- Upstream code was read at the pinned versions:
  - Triton `v3.2.0` `python/triton/runtime/autotuner.py`;
  - the **PyPI `fla-core==0.5.2` wheel**, which is the version in the committed `trackp-gpu` freezes alongside
    torch 2.6.0+cu124 and triton 3.2.0. I cross-checked it against the GitHub tag `v0.5.2`.
- The probe test file passes 30/30. torch and triton are not installed locally, so the GPU path was not executed.
- No host bytes, sealed payloads, labels or credentials were read.

## 1. Blocking finding

### B1. Kernel discovery cannot find 5 of the 6 FLA kernels, so L1 and L2 STOP before the first forward

`sweep.discover(Autotuner)` scans the loaded `fla.*` modules for an attribute named after each kernel and keeps
the attribute only if it `isinstance(..., triton.runtime.autotuner.Autotuner)`. `pin_kernel_configs` (the
`--kernel-pins` path) does the same.

In fla-core 0.5.2 the decorator order of five of the six kernels is
`@triton.heuristics(...)` → `@fla_cache_autotune(...)` → `@triton.jit`, so `heuristics` is the outermost wrapper:

| Kernel | Module and line |
|---|---|
| `chunk_local_cumsum_scalar_kernel` | `fla/ops/utils/cumsum.py:20-33` |
| `chunk_gated_delta_rule_fwd_kkt_solve_kernel` | `fla/ops/gated_delta_rule/chunk_fwd.py:26-40` |
| `recompute_w_u_fwd_kernel` | `fla/ops/gated_delta_rule/wy_fast.py:25-39` |
| `chunk_gated_delta_rule_fwd_kernel_h_blockdim64` | `fla/ops/common/chunk_delta_h.py:31-50` |
| `chunk_fwd_kernel_o` | `fla/ops/common/chunk_o.py:28-43` |

The module attribute is therefore a `triton.runtime.autotuner.Heuristics`. In Triton 3.2 that is a sibling of
`Autotuner` under `KernelInterface`, not a subclass. The `CachedAutotuner`, which is a real `Autotuner` subclass,
sits at `.fn`. Only `fla/modules/l2norm.py:78-84` (`l2norm_fwd_kernel`) has the autotuner as its outermost wrapper.

Bare names are also ambiguous across loaded modules. `fla/ops/__init__.py` imports every op family, so importing
`fla.ops.gated_delta_rule` loads them all:

- `recompute_w_u_fwd_kernel` is defined in `delta_rule`, `gated_delta_rule`, `comba` and `gated_oja_rule`;
- `chunk_fwd_kernel_o` is defined in `common/chunk_o` and `gated_delta_product`.

I reproduced the failure with a CPU mock that mirrors this layout (Heuristics wrapping an Autotuner at `.fn`).
`discover` raises `PredictStop: cannot identify one loaded autotuner for each kernel: [...]`.

On the host, both L1 (`--sweep`) and L2 (`--pin`) would take the lease, build the 4B model, load the checkpoint
and then STOP. They fail closed: no forward runs and no wrong receipt is written. But they cost a model load each
and produce no evidence. The committed tests never exercise `discover` against a wrapped kernel; the fakes put
the autotuner directly on the module.

**Required fix:**

1. Resolve each of the six kernels by a **fully qualified module path**:
   - `fla.modules.l2norm.l2norm_fwd_kernel`
   - `fla.ops.utils.cumsum.chunk_local_cumsum_scalar_kernel`
   - `fla.ops.gated_delta_rule.chunk_fwd.chunk_gated_delta_rule_fwd_kkt_solve_kernel`
   - `fla.ops.gated_delta_rule.wy_fast.recompute_w_u_fwd_kernel`
   - `fla.ops.common.chunk_delta_h.chunk_gated_delta_rule_fwd_kernel_h_blockdim64`
   - `fla.ops.common.chunk_o.chunk_fwd_kernel_o`
2. Unwrap `Heuristics` (`.fn`) until exactly one `Autotuner` is reached, and STOP otherwise.
3. Apply the same change to `pin_kernel_configs`.
4. Add a test with a `Heuristics`-style wrapper and duplicate-name decoys.
5. Optionally, add a `--discover-only` leg under the same lease (build and resolve, no forward). It costs about
   0.005 device-h and confirms resolution on the host before L1.

The existing `check_used` guard stays the right backstop. It deletes `best_config` before each forward and
requires the forced config afterwards, so a resolved but unused object still STOPs.

## 2. What is otherwise correct

### Isolation and refusals: unchanged from `64e45a3e`, pass

- **Lease:** the same `prediction_lease` and the same single-UUID `CUDA_VISIBLE_DEVICES` requirement. The probe
  still refuses a card that is busy at the start.
- **Per-forward check:** `gpu_check` (all-card PID check plus foreign processes on the leased card) now runs after
  **every** sweep trial and every batch of the pinned replay.
- **Inputs:** dev projection rows, the frozen tree and temperature through `verify_pin`, the calibrated dev
  reference, and the seal member. No test features, labels, tables or ledgers are read.
- **Reference-hash refusal:** `sealed_logits(..., expected=)` compares the manifest digest with
  `--reference-logits-sha256` before `pred.checked` opens the file (tested). `--sweep` and `--pin` both require
  that flag.
- **Outputs:** `autotune.stdout`, `sweep.jsonl`, `match.json`, `pin-pass-N.json`, `logits-N.npy` and
  `complete.json`. All are exclusive-create in the fresh attempt directory under
  `PHASE2_ROOT/trackp-p4-p2-a5-dev-diagnostics-20261208/`, outside the sealed `out/` and the prediction run IDs.
- **The `--pin` input:** it must be a `match.json` under that root. `load_match` requires the exact binding
  (reference logits, projection, ordered prompts, best tree, temperature and reference-predictions digests),
  `tested_batch` 0 and `exact_rows` 16.
- **Untouched:** nothing writes to pins, the comparator, the temperature, `ROOT` or `out/`.
- **Allocator:** `PYTORCH_CUDA_ALLOC_CONF` must be unset for fresh legs and set to the phase-2 value for
  phase2-path, and it is recorded. This closes my M1 from the probe review.

### Forcing mechanism: sound once B1 is fixed

- **Triton 3.2 behaviour.** `Autotuner.run` (`autotuner.py:170-205`) benchmarks only when `len(self.configs) > 1`.
  With one config it uses `configs[0]` unconditionally, without reading the key or the cache.
- **Effect of `apply`.** `apply` sets `configs=[forced]`, clears `cache` and deletes `best_config` before each
  scored forward, so there is no silent fallback to autotuning. Shape keys such as `B` on cumsum and `NB` on
  l2norm cannot route around the forced config either.
- **fla's cache wrapper.** `CachedAutotuner.run` only pre-fills `self.cache` from FLA's config directory (and only
  when `FLA_CACHE_MODE` is set), then calls `super().run`. The single-config path ignores that cache.
- **Proof of use.** `check_used` proves after each forward that each forced kernel ran with its forced config.
  `observe_keys` records the tuning keys even though tuning is bypassed, and it removes its instance-level `run`
  shadow afterwards.
- **Pinned replay.** L2 forces the `full` assignment before each 16-row batch and the `tail` assignment before the
  3-row batch, and checks use after each one.

### Bounded sweep: pass, with minors

The config counts in fla-core 0.5.2 on Ada are:

| Kernel | Configs |
|---|---|
| l2norm | 25 |
| cumsum | 4 |
| kkt_solve | 6 |
| recompute_w_u | 9 |
| h_blockdim64 | 8 (stages {2,1} × BV {32,64} × warps {2,4}) |
| chunk_o | 3 |

That gives at most 49 single-kernel trials. The pair phase is limited to kernels whose single changes altered
bits; the worst case is under about 1,000 trials and the realistic case is a few hundred. Each trial is one
16-row forward plus a first-time JIT. Each trial writes overrides, aggregate discrepancies and tuning keys to
`sweep.jsonl` with a flush. The first bit-exact assignment is serialized in full (`all_kwargs`) in `match.json`.
Configs that fail with OutOfResources or CompileTimeAssertionFailure are recorded and skipped. There is no
in-script trial cap or time cap (M2).

### L2 pass criterion: pass

- In `--pin` mode both passes must have `bit_identical_rows == 371` against the sealed `10251774…` and
  `max_abs_error == 0` from `compare_dev_replay` against `114ed39e…`, after the frozen T with inert rows set to
  one-hot. Any miss STOPs after writing `pin-pass-N.json`.
- `--passes 2` and the full roster (no `--batches`) are enforced, along with `against_first_pass`.
- The 0.001 ceiling, the comparator and the temperature are unchanged.

## 3. Minors (fix with B1, or record at run time)

- **M1.** `sweep.jsonl` records only the overrides. The baseline (`FULL`) and `TAIL` assignments are not
  serialized there, and they are serialized in `match.json` only when a match is found. Write them on the
  baseline line.
- **M2.** Add a trial cap (for example 1,500), or document the worst case and run under
  `timeout -s INT 3600`. With SIGINT the lease writes its receipt and `sweep.jsonl` keeps every flushed trial.
- **M3.** In L2 any line in `autotune.stdout` means an unpinned kernel autotuned in this process. Two
  same-process passes cannot show that such a kernel is process-stable. Record the count of autotune lines in
  `complete.json` and report it; ideally STOP or flag when it is nonzero.
- **M4.** `check_environment` does not check `FLA_CACHE_MODE` or `FLA_CONFIG_DIR`. Require them unset, as in
  phase 2 by default, so unforced kernels cannot load configs from a directory.
- **M5.** L1 tunes batch 0 only. If a full-batch key such as `NB` (l2norm) varies with padded length, phase 2
  may have selected different configs for different full batches. L2 would then fail closed, which is correct.
  Recording keys per batch in L2 (`observe_keys` around each batch) would show it directly.
- **M6.** Fresh legs, including L1 and L2, refuse the phase-2 `expandable_segments:True`. If L2 fails, one
  untested phase-2 difference remains. This is not a blocker.

## 4. Run conditions after the B1 fix (not before)

These apply only after the B1 fix has been re-reviewed and admitted:

- Use card 0 only, with a clean checkout of the fixed commit.
- Reconcile the lease and journal, and confirm no compute processes are on card 0.
- Run one process at a time, with fresh leg IDs.
- Capture stdout and stderr separately and keep their SHA-256.
- Keep `PYTORCH_CUDA_ALLOC_CONF`, `FLA_CACHE_MODE` and `FLA_CONFIG_DIR` unset.

```bash
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TRITON_PRINT_AUTOTUNING=1
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
DEVP=19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc
REF=10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be
common=(--arm A5 --leg fresh --dev-prompts-sha256 "$DEVP" --reference-logits-sha256 "$REF" --assets "$ASSETS" --harness "$AR_HARNESS_ROOT")
CUDA_VISIBLE_DEVICES="$C0" timeout -s INT -k 60 3600 "$PY" -IB "$ENTRY" "${common[@]}" --leg-id l1-sweep-a --batches 0 --sweep one-at-a-time,pairs >l1.out 2>l1.err
# only if L1 printed matched=true; SWEEP_MATCH = .../A5-l1-sweep-a/attempt-01/match.json (record its sha256)
CUDA_VISIBLE_DEVICES="$C0" timeout -s INT -k 60 1200 "$PY" -IB "$ENTRY" "${common[@]}" --leg-id l2-pin-a --pin "$SWEEP_MATCH" --passes 2 >l2.out 2>l2.err
```

FINAL VERDICT: NOT ACCEPTED @ 7a7c689757dede8aeb2abadcd596880775f8e234
