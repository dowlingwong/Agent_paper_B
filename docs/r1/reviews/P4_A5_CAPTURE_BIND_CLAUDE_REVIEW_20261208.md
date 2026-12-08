# Review: binding of the three captured FLA kernel settings (tier E, independent)

**Target.** Branch `local-20261208-01-a5-capture-bind` @ `127898913820e203cf84acbc692bcd4817238ba7`, one commit on
main `ad611c1d`.

**Evidence.** Compute branch `compute-20261208-01-a5-pinned` @ `b6756738`
(`docs/r1/reports/a5_pinned_dev_20261208/`).

**Method.**

- I read committed bytes only. The bytes were hashed directly from both commits.
- `test_trackp_p4_predict_only.py` and `test_trackp_p4_a5_replay_probe.py`: 54 passed, 1 skipped.
- `MANIFEST.sha256` verifies at `12789891`.

## 1. The bound settings equal Compute's files and receipts: pass

| Arm | Bound in `INPUTS.json` | Compute `captures-kernel-settings/…/kernel-settings.json` and `receipts/…` |
|---|---|---|
| A5-kev-0.8b | `f5bc3163157dd348dd1502d8ec33b03e726051e8d007ec3a7845569a78f79ba8` | identical (both copies, and `SHA256SUMS.host`) |
| A5-qwen3.5-0.8b-base | `1b88e9d548d49b8f5d688ec3d13cc84d05c89d310a21a931a827bacb396c62f8` | identical |
| A5-qwen3.5-4b-base | `cdac3f4c3b0cf4404af2bead0ef0ad2a1db295f92f5d69bcb66c015e123770b9` | identical |

The committed copies under `docs/r1/proposals/trackp_p4_predict_only_20261208/kernel-settings/` are byte-for-byte
the Compute files.

**Which digests are which.** The digests quoted in the dispatch (`45491a7f…`, `21ff8772…`, `f6e89652…`) are each
arm's **sealed reference logits**, not the settings-file digests. They are bound separately in
`kernel_reference_logits` (unchanged), and every record's `binding.reference_logits_sha256` equals them.

**The three capture receipts.** Each `complete.json` at code `bd7c2189`, run
`…-kernel-capture`, records:

- `kernel_replay.settings_sha256` equal to the bound digest;
- `bit_identical_rows` 371/371 and max |Δlogit| 0.0 against its sealed logits;
- `dev_replay.max_abs_error` 0.0 over `n_compared` 371;
- `gpu_isolation` on card 0 (`GPU-9be33fd1…`).

`pred.kernel_settings` accepts all four records against their arm pins: tree, temperature, sealed logits and
calibrated reference. The updated test asserts this for every base, with six kernels each in `full` and `tail`.

## 2. The A5 binding is unchanged, so the A5 pinned receipt stands: pass

- `kernel_settings.A5` is still `match.json` `8c982ea8…` at the same path, and `kernel_reference_logits` is
  unchanged.
- The A5 pinned receipt (`captures-pinned/A5/attempt-01/complete.json`, code `bd7c2189`, inputs `561c2e51…`)
  records settings `8c982ea8…`, 371/371 bit-identical, `autotune_lines` 0, max |Δp| 0.0 and `within_ceiling` true.
- The dev inference path between `bd7c2189` and `12789891` changes only one thing. The all-card `gpu_check`,
  which already ran in measurement mode, now runs in every mode. So the receipt remains valid.
- The protocol correctly asks the four-arm manifest to record that receipt's own commit and inputs digest
  (`bd7c2189` and `561c2e51…`), and the new commit and digest for the three new measurements.

## 3. No other code change: pass

- `bd7c2189` is an ancestor of main `ad611c1d`, and `r1/` is identical between them.
- The `r1/` diff `ad611c1d..12789891` touches two files:
  - `p4_predict_only.py`: one line. `gpu_check(uuid)` is now unconditional, after `check_trace` and before
    `predictions(...)` and any `predictions.json` write.
  - the test update in §1.
- The only other files touched are the docs: the three settings copies, `INPUTS.json`, `MANIFEST.sha256`,
  `PROTOCOL.md` and the authorization draft.
- The draft's `inputs_manifest_sha256` is `1447c879…`, which equals the new `INPUTS.json`.

## 4. m2 and m3 from my last review: both addressed

- **m2.** `PROTOCOL.md` and the authorization draft now state three things:
  - the reproduction evidence covers the measured dev shapes (`B=16, NB=7` and `B=3, NB=2` for Kev-4B);
  - test-row and fold forecasts are outputs of the pinned configs;
  - the phase-2 reproduction claim applies only to the four full-arm dev projections.

  They also require this scope to be recorded at freeze.
- **m3.** Production now runs the all-card PID/UUID check after scoring and before writing predictions. It
  records the result in `kernel_replay.gpu_isolation` and is documented in both texts.

The remaining earlier minors m1, m4 and m5 are moot or unchanged and non-blocking. m1 is moot because all three
captures succeeded first time. m5 is answered by evidence: the A5 pinned run had zero unbound autotuners.

## Commands for the three-arm pinned dev measurement at `12789891`

Run one process at a time on an idle Ada card (card 0 shown), from a clean checkout at `12789891`. Reconcile the
`…-dev-replay-20261208-pinned` run ID, each arm's attempt directory and the job journal first. Capture stdout and
stderr separately and record their SHA-256.

```bash
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
export PATH="/home/zli538/.local/bin:$PATH"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TRITON_PRINT_AUTOTUNING=1
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
T=(timeout -s INT -k 60 1800)
dev=(--attempt 1 --assets "$ASSETS" --harness "$AR_HARNESS_ROOT" --dev-replay-only)
CUDA_VISIBLE_DEVICES="$C0" "${T[@]}" "$PY" -IB "$ENTRY" predict --arm A5-kev-0.8b "${dev[@]}" \
  --dev-prompts-sha256 f1ed96656895e93f79b892a193a0d5bfec0dac75f37057d70e702b23be90a07d >kev08-pinned.out 2>kev08-pinned.err
CUDA_VISIBLE_DEVICES="$C0" "${T[@]}" "$PY" -IB "$ENTRY" predict --arm A5-qwen3.5-0.8b-base "${dev[@]}" \
  --dev-prompts-sha256 298e893e90324623f747b7f7c4dc3c2fbbcb97cbcec2a76f1dbe50a4404b51bd >q08-pinned.out 2>q08-pinned.err
CUDA_VISIBLE_DEVICES="$C0" "${T[@]}" "$PY" -IB "$ENTRY" predict --arm A5-qwen3.5-4b-base "${dev[@]}" \
  --dev-prompts-sha256 11d8a2086e6ac692c3fe8116a9be4dc6022994a607b1bcea66a7b3f8c7fbc6e2 >q4-pinned.out 2>q4-pinned.err
```

**Expected result per arm:**

- `kernel_replay.settings_sha256` equal to the bound digest;
- `bit_identical_rows` 371;
- `autotune_lines` 0;
- `dev_replay.max_abs_error` 0.0;
- `within_ceiling` true;
- `gpu_isolation` on the leased UUID.

The four-arm manifest then combines these three receipts with the existing A5 receipt, recording its own commit
`bd7c2189` and inputs digest `561c2e51…`.

FINAL VERDICT: ACCEPTED @ 127898913820e203cf84acbc692bcd4817238ba7
