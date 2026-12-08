# Review: FLA kernel pins in the P.4 predict-only runner (tier E, independent)

## Scope

- **Target.** Branch `local-20261208-01-a5-kernel-pins` @ `bd7c2189d03dcbbe6fa444c22097fb77e5066747`, one commit
  on main `4dc0d2bd`. The diff covers:
  - `p4_predict_only.py` (+106/−22);
  - a new `p4_predict_kernels.py` (131 lines);
  - tests (+85);
  - `INPUTS.json`, `MANIFEST.sha256` and `PROTOCOL.md`;
  - the authorization draft.
- **Evidence read.** The L1/L2 record on main (`docs/r1/reports/a5_l1l2_replay_20261208/`): `match.json`
  `8c982ea8…`, the L2 `pin-pass-1.json`, and the L1 and L2 `autotune.stdout` files, both empty. I also read the
  D.3b four-arm measurement (`d3b_dev_replay_20261208/measurement.json`) and the phase-2 seal manifest
  `e702c1a2…`.
- **Tests.** `test_trackp_p4_predict_only.py` and `test_trackp_p4_a5_replay_probe.py`: 54 passed, 1 skipped.
  torch and triton are not installed locally, so the GPU path was not executed.
- **Upstream.** Behaviour was checked against Triton `v3.2.0` `autotuner.py` and the `fla-core==0.5.2` wheel, as in
  my earlier L1/L2 reviews.

## 1. Pins before the first forward, for every arm (check 1): pass

- **Construction.** `execute` builds `KernelBatches(Autotuner, Heuristics, settings)` after `model.load` and
  before `score_in_order`. Model build and load run no Triton kernel.
  - The constructor resolves every module-qualified name through the reviewed `sweep.resolve_autotuner`: exact
    module path, `.fn` unwrap through `Heuristics`, exactly one `Autotuner`.
  - It STOPs if a tuner already has a cache entry or a `best_config` ("executed before its config was pinned"),
    or if two names resolve to one tuner.
  - Each assignment entry must match exactly one declared config (`choose(..., exact=True)`).
- **Per batch.** `score_in_order` and `qwen_logits` now wrap each forward in `batches.batch(len(block))`. On entry
  the scope applies the `full` or `tail` assignment (`configs=[forced]`, cache cleared, `best_config` deleted).
  For the scope's duration it also patches `Autotuner.run` at class level.
  - `CachedAutotuner.run` calls `super().run`, so every autotuner in the process passes through the patch,
    including any reached through a `Heuristics` wrapper.
  - The patch STOPs on any tuner that is not in the assignment ("unbound Triton autotuner").
  - It STOPs if a tuner's config list was changed, or if the forward's `best_config` is not the forced object.
- **Triton guarantee.** Under Triton 3.2 a one-config tuner never benchmarks, so autotuning is impossible inside
  the scope.
- **Arm coverage.** `SOURCE_BY_BASE` maps each base to its full-arm source, and `execute` requires the arm and the
  source pin to agree on `arm`, `head_form`, `staged_weights_sha256` and `host_config_sha256`. A full arm must be
  its own source. The new test checks this mapping for all 13 committed pins, and I confirmed it independently:
  - kev-4b: A5, 5 LONO folds, both LOSO folds;
  - kev-0.8b: A5-kev-0.8b, LONO `breast_w` and `sonar`;
  - the two Qwen controls map to themselves.
- **Production gate.** Production (non-engineering) mode refuses to start unless all four `kernel_settings`
  records are present and bound. Three are `null` today, so production is blocked by design.

## 2. Which configs each base gets, and the evidence (check 2)

- **Kev-4B: evidenced.** `kernel_settings.A5` is `match.json` `8c982ea8…`, which I verified in the committed
  record.
  - `checked_settings` requires its binding to equal the frozen tree `868413fa…`, the temperature `51dc1879…`, the
    sealed logits `10251774…` and the calibrated reference `114ed39e…`.
  - `execute` then requires the dev prompt digest `50961a5d…` to equal the arm's own.
  - L2 reproduced `10251774…` bit-for-bit on two passes with exactly this full and tail assignment, with
    `autotune_lines` 0. The L1 trace is empty, so no other multi-config autotuner ran in that forward.
- **Kev-0.8B and both Qwen bases: neither asserted nor evidenced yet. Their records are `null`.** The runner does
  not invent configs for them. It adds a dev-only `--capture-kernel-pins` mode (refused for A5 and outside
  `--dev-replay-only`):
  - It runs the normal autotuned forward in a fresh process and records every autotuner's selected config per
    batch class. Each autotuner must resolve back to itself by `fla.` module path.
  - It STOPs on any within-class conflict.
  - It writes `kernel-settings.json` only when **all 371 raw rows are bit-identical** to that arm's sealed
    `pred_val_logits.npy`, max |Δp| is 0 against the calibrated reference, and both classes were observed.
  - `kernel_reference_logits` binds those sealed digests in `INPUTS.json`, and the code checks each against the
    seal manifest before opening the file. I verified that all four entries equal the seal members for their
    selected run dirs.
  - The records then go back for independent review and binding. That is the right evidential standard: a
    bit-exact reproduction cannot happen by chance.
- **Shape keying.** Assignment is by batch row count: 16 rows uses `full`, 1–15 rows uses `tail`. It does not use
  the Triton tuning key. Because a pinned tuner has one config, any shape uses the forced config, with no
  autotuning and no STOP. Production will see shapes the dev evidence never saw:
  - the L2 keys were `B=16, NB=7` for all 23 full batches and `B=3, NB=2` for the tail;
  - test-proposal tails will have other `B`, and long prompts may give other `NB`.

  So test forecasts are **deterministic pinned-config outputs**, not reproductions of a phase-2 process. No
  phase-2 reference exists for test rows. Any config is a valid execution of the same function, so this is the
  right design, but the freeze record should state it (m2). An autotuner the dev forward never reached would
  STOP rather than tune, which is fail-closed.
- **Fold arms.** Fold arms share their base's configs. The kernel shapes are identical: same architecture, so the
  same `H/K/V/BT` keys; the folds differ only in adapter and head weights. Folds have no dev comparator, so the
  justification is determinism, not reproduction. Each fold's phase-2 in-process scores may have used other
  configs, so predict-only fold forecasts can differ from them at bf16-noise scale (about 4e-3 in p, as for A5),
  and no check compares them. That is inherent and acceptable, but it should be disclosed (m2).

## 3. Autotune STOP and receipts (check 3): pass

- **Trace capture.** Python stdout during scoring goes to `autotune.stdout`. `check_trace` runs before
  `predictions.json` is written and STOPs on any "Triton autotuning for function" line outside capture mode.
- **Receipts.** Every receipt's `kernel_replay` carries:
  - `source_arm`, `settings_sha256` and the full `assignments`;
  - the `observed` configs per class;
  - `autotune_lines` and the trace SHA-256.

  Measurement receipts also carry the raw-logit metrics against the sealed digest (bit-identical rows, max
  |Δlogit|, per-batch maxima) and `gpu_check`.

## 4. Dev replay check (check 4): pass

- **Comparator unchanged.** `compare_dev_replay` still runs against the phase-2 `calibrated/predictions.json` via
  `read_dev_reference`.
- **Thresholds.** `DEV_REPLAY_ATOL = 1e-3` applies in measurement mode, and the signed `dev_replay_tolerance`
  (≤ 1e-3, from the note) applies in production. The pass rule is still `max_abs_error <= 0.001`.
- **Unchanged inputs.** The temperature, checkpoint and comparator are untouched.
- **New dev-prompt check.** In production, the dev-prompt digest must equal the settings binding.
- **Separate roots.** Measurement now writes under `trackp-p4-p2-a5-dev-replay-20261208-pinned`, and capture
  under `…-kernel-capture`. Both are separate from the production run ID, and each has a fresh `attempt-01`.

## 5. Labels, isolation, tests (check 5): pass, with minors

- **Inputs.** The new reads are the committed `match.json`, the seal manifest and the source arm's committed
  calibration receipt. There is no new data-host path.
- **`prepare-dev-replay`.** It now verifies an existing projection instead of failing, and the staging code is
  unchanged.
- **Environment.** `check_environment` requires `TRITON_PRINT_AUTOTUNING=1` and refuses `FLA_CACHE_MODE`,
  `FLA_CONFIG_DIR` and `PYTORCH_CUDA_ALLOC_CONF`. That matches the L2 conditions.
- **`PATH` in the protocol.** The added `/home/zli538/.local/bin` is for `uv`; its absence caused the L1/L2
  run-a STOP.
- **Lease.** It is unchanged.
- **Tests cover:**
  - the source roster and fold-to-base identity on the real committed pins;
  - the refusal of capture outside dev scope;
  - capture versus pinning on a Heuristics-wrapped fake (executed-before-pin refusal, unbound-decoy STOP, forced
    config used for either size);
  - `check_trace` in both modes.

## Minors

- **m1. Capture is one-shot.** Attempt 2 requires an infrastructure STOP, and the L1 sweep tool is A5-only. If a
  capture lands in a non-sealed process state, that arm has no path to a record.
  - The earlier unpinned replays of all three arms measured max |Δp| 0.0, so the risk is low.
  - If it happens, the fix is a generalized sweep (`--arm` beyond A5) under review. It must not be a retry loop.
- **m2. Disclose the limits of the evidence.** The freeze or authorization text should say:
  - pinned configs are evidenced only at the dev shapes;
  - test-row and fold forecasts are deterministic pinned-config outputs, not phase-2 process reproductions.
- **m3. Isolation parity.** Production mode does not call `gpu_check` (all-card PID) after scoring. Only
  measurement and capture do. The lease's start and end foreign-process checks remain. Add the call for parity.
- **m4. Self-referential binding.** `checked_settings` passes `data["binding"]` to `load_match` as its own
  identity, which is a tautology. The effective binding is the explicit `expected` comparison plus the
  dev-prompt check, and that is sufficient. The match's `projection_sha256` is not compared with
  `--dev-prompts-sha256`; the content digest covers it.
- **m5. Strict unbound-tuner rule.** The rule would STOP on any single-config autotuner outside the six. The
  empty L1 trace excludes other multi-config tuners but cannot exclude single-config ones. The A5 pinned
  measurement below is that test.

## Dev-only commands for Compute

Run one process at a time on an idle Ada card (card 0 shown), from a clean checkout at `bd7c2189`. Reconcile the
lease and journal first, use a fresh `attempt-01` under the new run IDs, and capture stdout and stderr separately
with their SHA-256.

```bash
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
export PATH="/home/zli538/.local/bin:$PATH"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TRITON_PRINT_AUTOTUNING=1
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
T=(timeout -s INT -k 60 1800)
dev=(--attempt 1 --assets "$ASSETS" --harness "$AR_HARNESS_ROOT" --dev-replay-only)

# (a) A5 pinned measurement (match.json 8c982ea8…). Expect 371/371 bit-identical, max |Δp| 0.0, autotune_lines 0
CUDA_VISIBLE_DEVICES="$C0" "${T[@]}" "$PY" -IB "$ENTRY" predict --arm A5 "${dev[@]}" \
  --dev-prompts-sha256 19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc >A5-pinned.out 2>A5-pinned.err

# (b) Capture for the other three full arms (writes kernel-settings.json only on a bit-exact 371/371 reproduction)
CUDA_VISIBLE_DEVICES="$C0" "${T[@]}" "$PY" -IB "$ENTRY" predict --arm A5-kev-0.8b "${dev[@]}" --capture-kernel-pins \
  --dev-prompts-sha256 f1ed96656895e93f79b892a193a0d5bfec0dac75f37057d70e702b23be90a07d >kev08-capture.out 2>kev08-capture.err
CUDA_VISIBLE_DEVICES="$C0" "${T[@]}" "$PY" -IB "$ENTRY" predict --arm A5-qwen3.5-0.8b-base "${dev[@]}" --capture-kernel-pins \
  --dev-prompts-sha256 298e893e90324623f747b7f7c4dc3c2fbbcb97cbcec2a76f1dbe50a4404b51bd >q08-capture.out 2>q08-capture.err
CUDA_VISIBLE_DEVICES="$C0" "${T[@]}" "$PY" -IB "$ENTRY" predict --arm A5-qwen3.5-4b-base "${dev[@]}" --capture-kernel-pins \
  --dev-prompts-sha256 11d8a2086e6ac692c3fe8116a9be4dc6022994a607b1bcea66a7b3f8c7fbc6e2 >q4-capture.out 2>q4-capture.err
```

The pinned four-arm measurement for the signature needs the three `kernel-settings.json` records to be
independently reviewed and bound in `INPUTS.json` first, which means a new code commit. Then run the same
`predict ... --dev-replay-only` command without `--capture-kernel-pins` for those three arms. The (a) receipt for
A5 can stand if the binding of `kernel_settings.A5` is unchanged; otherwise rerun it on the new commit.

FINAL VERDICT: ACCEPTED WITH MINORS @ bd7c2189d03dcbbe6fa444c22097fb77e5066747
