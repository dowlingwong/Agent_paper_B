# Recheck: A5 L1/L2 after the B1 fix (tier E, independent)

**Target.** `local-20261208-01-a5-l1l2-recheck` @ `00de608ae0afa959506bc2b7cb9f09c1f745b839`, one commit on
`7a7c6897`: "Resolve wrapped FLA autotuners by exact module path". It changes four files: `p4_a5_kernel_sweep.py`,
`p4_a5_replay_probe.py`, the probe tests and the proposal section.

**Prior review.** `P4_A5_L1L2_CLAUDE_REVIEW_20261208.md` (NOT ACCEPTED @ `7a7c6897`, branch
`review-20261208-a5-l1l2-claude` @ `8b4403c5`).

**Method.**

- Committed bytes, read in a scratch clone.
- The upstream code was re-read from the PyPI `fla-core==0.5.2` wheel and Triton `v3.2.0` `autotuner.py`.
- `test_trackp_p4_a5_replay_probe.py` and `test_trackp_p4_predict_only.py`: 51 passed, 1 skipped.
- torch and triton are not installed locally, so the GPU path was not executed.

## B1: closed

**Lookup by exact module path.** `sweep.MODULES` maps each kernel to its defining module, and each module path
matches the fla-core 0.5.2 wheel:

| Kernel | Module | Wheel location | Wrapping |
|---|---|---|---|
| `l2norm_fwd_kernel` | `fla.modules.l2norm` | `:78-84` | no heuristics wrapper, so `CachedAutotuner` is outermost |
| `chunk_local_cumsum_scalar_kernel` | `fla.ops.utils.cumsum` | `:20-33` | Heuristics → `CachedAutotuner` |
| `chunk_gated_delta_rule_fwd_kkt_solve_kernel` | `fla.ops.gated_delta_rule.chunk_fwd` | `:26-40` | Heuristics → `CachedAutotuner` |
| `recompute_w_u_fwd_kernel` | `fla.ops.gated_delta_rule.wy_fast` | `:25-39` | Heuristics → `CachedAutotuner` |
| `chunk_gated_delta_rule_fwd_kernel_h_blockdim64` | `fla.ops.common.chunk_delta_h` | `:31-50` | Heuristics → `CachedAutotuner` |
| `chunk_fwd_kernel_o` | `fla.ops.common.chunk_o` | `:28-43` | Heuristics → `CachedAutotuner` |

These are the modules the Gated DeltaNet forward actually calls. `fla/ops/gated_delta_rule/chunk.py:12-27`
imports `l2norm_fwd`, `chunk_gated_delta_rule_fwd_h`, `chunk_fwd_o`, `chunk_gated_delta_rule_fwd_intra`,
`recompute_w_u_fwd` and `chunk_local_cumsum` from exactly these modules. The kernel launches are at
`chunk_fwd.py:383` and `wy_fast.py:271`.

The same-name decoys are no longer consulted, because lookup is by module path rather than by scanning
`sys.modules`. Those decoys are `delta_rule`, `comba` and `gated_oja_rule` for `recompute_w_u_fwd_kernel`, and
`gated_delta_product` for `chunk_fwd_kernel_o`.

**Unwrapping.** `resolve_autotuner` imports `module` and takes `attribute`. It then follows `.fn` through any
chain of `triton.runtime.autotuner.Heuristics`, guarding against cycles, and STOPs unless it ends at an
`Autotuner`. `discover` also STOPs if two names resolve to the same autotuner. The `--kernel-pins` path
(`pin_kernel_configs`) now uses the same resolver, with `Heuristics` passed in `execute`. Its default
`heuristics_type=()` unwraps nothing, which fails closed.

**Backstop.** The fail-closed `check_used` is unchanged: after every forward, each forced kernel must hold its
forced config.

**Tests.** A double `Heuristics` wrapper resolves to the exact autotuner while a same-name decoy in another module
is left untouched; `load_module` is called only with the declared path. `pin_kernel_configs` works through the
wrapper. A wrapper with `fn=None` STOPs ("expected a Triton autotuner"), and so does a cyclic wrapper.

**`--discover-only`.** This leg sits in the same mutually exclusive group as `--sweep` and `--pin`. It requires
the A5 fresh leg, the sealed reference SHA, no `--batches` and one pass. Under the lease it:

- builds the model (it loads no checkpoint and runs no forward);
- resolves the six kernels;
- records each kernel's module and config count;
- resolves both the `FULL` and the `TAIL` assignment against the installed configs, which would STOP on any
  missing or ambiguous selector;
- runs `gpu_check`.

The cost is one model build, about 0.005 device-h.

## Minors from the prior review

- **M1: closed.** The baseline `sweep.jsonl` line now carries the serialized `full` and `tail` assignments.
- **M2: open, as a run condition.** There is still no in-script trial cap. The proposal states the bound (at
  most 49 singles and fewer than 1,000 pairs). Run L1 under `timeout -s INT`.
- **M3: closed, with a residual (R1).** Each L2 pass flushes the trace and records `autotune_lines` and
  `unpinned_autotuners` in `pin-pass-N.json`. It STOPs if any autotuned kernel name is outside the six, and the
  counts are also written to `complete.json`.
- **M4: closed.** `check_environment` refuses a set `FLA_CACHE_MODE` or `FLA_CONFIG_DIR` (tested), and the
  receipt records both as `None`.
- **M5: closed.** L2 wraps each batch in `observe_keys` and records `tuning_keys_by_batch` for every pass.
- **M6: open, by design.** Fresh legs still refuse the phase-2 `expandable_segments` allocator setting. This is
  not a blocker.

## Residual minors (non-blocking)

- **R1.** `unpinned_autotuners` compares bare function names (`base_fn.__name__`) with `MODULES`. An autotune
  of a *different-module* kernel with one of the six names would be counted but not flagged. In L2 the forced
  kernels have a single config and can never print, so any autotune line there is unexpected. Compute should
  treat `autotune_lines > 0` in L2 as a flag to report, and a later revision could STOP on it.
- **R2.** `--discover-only` cannot prove that a kernel is used. The L1 baseline trial's `check_used` does that and
  STOPs on non-use.

## Isolation and invariants

These are unchanged from `7a7c6897` and still pass:

- a single leased UUID and the lease checks;
- the all-card PID check after every trial, every batch and the discovery step;
- dev rows, the frozen tree and the frozen temperature only;
- the reference hash checked before the logits are opened;
- exclusive-create outputs in the diagnostics root;
- `--pin` bound to the identity in `match.json`;
- the L2 criterion: 371/371 bit-identical against `10251774…` and max |Δp| = 0 against `114ed39e…`, on both
  passes;
- no writes to pins, the comparator, the temperature or sealed files.

## Commands for Compute

Run on card 0 only, one process at a time, from a clean checkout at `00de608a`. Reconcile the lease and journal
first and confirm card 0 has no compute processes. Use fresh leg IDs. Capture stdout and stderr separately and
record the SHA-256 of each.

```bash
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TRITON_PRINT_AUTOTUNING=1
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py"
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
DEVP=19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc
REF=10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be
common=(--arm A5 --leg fresh --dev-prompts-sha256 "$DEVP" --reference-logits-sha256 "$REF" --assets "$ASSETS" --harness "$AR_HARNESS_ROOT")
# 1. discovery (no forward); proceed only on exit 0 with six kernels resolved
CUDA_VISIBLE_DEVICES="$C0" timeout -s INT -k 60 900 "$PY" -IB "$ENTRY" "${common[@]}" --leg-id disc-a --discover-only >disc-a.out 2>disc-a.err
# 2. L1 batch-0 sweep
CUDA_VISIBLE_DEVICES="$C0" timeout -s INT -k 60 3600 "$PY" -IB "$ENTRY" "${common[@]}" --leg-id l1-sweep-a --batches 0 --sweep one-at-a-time,pairs >l1-sweep-a.out 2>l1-sweep-a.err
# 3. L2 only if L1 reports matched=true; SWEEP_MATCH=$PHASE2/trackp-p4-p2-a5-dev-diagnostics-20261208/A5-l1-sweep-a/attempt-01/match.json (record its sha256)
CUDA_VISIBLE_DEVICES="$C0" timeout -s INT -k 60 1200 "$PY" -IB "$ENTRY" "${common[@]}" --leg-id l2-pin-a --pin "$SWEEP_MATCH" --passes 2 >l2-pin-a.out 2>l2-pin-a.err
```

`$PHASE2` is `/data1/zli538/paperb_p4_phase2_20261206`. In the L2 receipts, report `autotune_lines`; it is
expected to be 0 (R1).

FINAL VERDICT: ACCEPTED WITH MINORS @ 00de608ae0afa959506bc2b7cb9f09c1f745b839
