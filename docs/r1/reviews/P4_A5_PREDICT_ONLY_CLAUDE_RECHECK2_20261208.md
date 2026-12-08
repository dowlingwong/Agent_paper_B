# Claude recheck: A5 predict-only package after the review follow-up

Task `local/20261208-01`. Recheck of `617017c1a01421f293900448f6b01068c87dd82b` against my first review,
`P4_A5_PREDICT_ONLY_CLAUDE_REVIEW_20261208.md` @ `ee414a9b` (branch `review-20261208-a5-predict-only-claude`,
`51bee9c6`), which listed MINOR-1 to MINOR-6 and NIT-1 to NIT-4.
- I wrote this recheck myself, from a fresh clone, using committed bytes only.
- I did not rely on the worker-committed file `P4_A5_PREDICT_ONLY_CLAUDE_RECHECK_20261208.md` on
  `local-20261208-01-a5-predict-only-recheck`. It is not my work.
- I opened no host path, sealed payload, label file or credential.

Digests:
- Runner `p4_predict_only.py`: `b896529d…a790`.
- `INPUTS.json`: `42b60676…2db8`.
- Draft note file, unsigned: `e4154178…9cab`.

## Result per earlier finding

**MINOR-1 (dev replay; code identity): closed.**
- **Dev replay.** For each of the four full arms, `read_dev_reference` first verifies the committed calibration
  receipt (`sources.calibration_complete`). It checks that receipt's `best_tree_sha256`, `temperature_sha256` and
  `selection_sha256` against the pin. It then reads the original `calibrated/predictions.json` under
  `PHASE2_ROOT` through `safe_path`, checks the receipt's `predictions_sha256`, and requires the exact 10-key
  payload:
  - `arm`, `variant`, `fold=full`, `lr`, `seed`;
  - `data_sha256`, `checkpoint_sha256 = best_manifest.sha256`, `calibration_sha256 = temperature_sha256`,
    `selection_sha256`;
  - `probabilities`.

  This matches `p4_phase2_launch.calibrate` and `checkpoint_digest`. The reference IDs must be a subset of the
  arm's P3 dev IDs.
- **Comparison.** `compare_dev_replay` refuses a missing reference ID, an invalid reference vector, or any bin
  with |Δp| > 0.001 (`DEV_REPLAY_ATOL`). It runs inside the lease before `predictions.json` is written, so an
  exceedance writes no prediction file. The receipt records the digest, count, maximum error and tolerance.
- **No labels.** The reference file holds only probabilities. Phase 2's `val` population is gate-source dev
  only (`primary &= available` over `GATE_SOURCES`), so the subset check holds.
- **Code identity.** `verify_inference_code` byte-compares 15 modules with `git show a951e25c:<path>` before
  any feature read. I ran it on this tree, and it passes.

**MINOR-2 (retry): closed.**
- **Admission.** `<run>/<arm>/attempt-NN` is created only after the per-arm flock, the GPU lock, the class,
  UUID and memory-floor checks, and `_check_cuda_card`. A refusal at admission leaves no attempt directory. The
  synthetic test confirms this.
- **Receipt.** `lease-receipt.json` is written in `finally` with `stop` and `stop_class`. The class is
  `protocol` by default and `infrastructure` only when a `RuntimeError` coincides with a verified card loss
  (`card_loss`).
- **Attempts.** `--attempt` accepts only 1 or 2. Attempt 2 requires that attempt-01 has no `complete.json` and
  that its receipt records an infrastructure STOP with card loss under the same authority, ignoring
  `published_main`. There is no third attempt.
- **Documentation.** The PROTOCOL and the note state these rules.

**MINOR-3 (Qwen bin-token logits): closed.**
- `qwen_logits` performs one `forward([prompt], return_state=True)` per live proposal under `no_grad` in eval
  mode. The primary input is `belief_logits` from the selected linear head. The native readout is `state @
  _token_rows(bin_ids).T`, which is exactly `BinTokenWrapper.forward`'s `native` (`_out` returns
  `state = hb.float()`).
- The runner writes a separate private file, `qwen-bin-logits.json` (`trackp_p4_qwen_bin_logits/v1`). It holds
  raw logits for the live proposals and the rule-inert IDs. The receipt binds its SHA-256. The `INPUTS.json`
  definition now states this freeze.
- The dev replay also covers the Qwen primary output.

**MINOR-4 (T0 wording): closed.** The PROTOCOL says plainly:
- Test-campaign ledgers carry each proposal's own search-seed outcome (`val_score`/`parsed_metrics`,
  `delta_vs_best`).
- The replay uses these outcomes only to filter rows and to reconstruct later history.
- They are distinct from the fresh-seed audit labels and from evaluation values.

It cites `PRECONDITION2_20261122.md` (present), R1-S2-LABELS-TRAINDEV-RELEASE and the A3 coverage precedent. The
note repeats the point.

**MINOR-5 (coverage; runbook): closed.**
- **Counts.** Each arm in `INPUTS.json` carries `n_predictions`: 6,658 ×4; 684, 596, 600, 585, 610, 637, 684;
  541; 1,105. `coverage_reference` pins `arms_t1_20261206/fit-summary.json` (`8e1b9ac2…`).
- **Enforcement.** `verify_coverage_binding` re-derives every count from that committed A3 file, and `arm_rows`
  enforces the exact count. I ran the binding check, and it passes.
- **Runbook.** The II.2 issue is handled by proposal text only: use the union of Sweep 2 and G.5, or its
  projection onto a fold, plus the signed count. No runbook file changed.

**MINOR-6 (note): closed.**
- **Note prose.** The note now names the 13 arms, `ucrtasl`/`zli538`, the Track P venv, one RTX 6000 Ada per
  process, the plan of 4.2–9.9 held device-hours at 32,674 forecasts, and the 12 held device-hour reporting
  threshold.
- **Rules in the note.** It also states the admission rule, the stop rules (including dev replay above 0.001
  and inference-code mismatch), the single retry after card loss, the inputs disclosure, and the
  freeze-before-release rule.
- **PLAN materials.** The dated-heading prose and the PLAN §10 row are drafted.
- **Arithmetic.** 32,674 × 0.25–0.75 s = 2.27–6.81 h. Adding 13 × 5 min and 25% gives 4.19–9.86 h.

**NITs.**
- NIT-1 is fixed: the inert vector now uses `labels.INERT`.
- NIT-3 is documented: the run directory is a sibling of the phase-2 tree, and fold directory names contain
  colons.
- NIT-2 (re-read after hash check) is unchanged. It is acceptable.
- NIT-4 is partly addressed: there are new tests for the dev reference, the code identity, the Qwen single
  forward and the attempt/retry state machine. There is still no committed `verify_pin` mutation test.

## Other checks

- **No label path introduced.** The only new reads are the committed calibration receipt and A3 fit summary,
  and the probability-only phase-2 `calibrated/predictions.json`. All three are hash-pinned and pass through
  `safe_path`. Nothing touches `inputs/release`, `label_block*`, `evaluation_block*` or `runs.jsonl`.
- **Pins and manifests.**
  - The arm-pin tree is unchanged since `ee414a9b`. Its manifest passes 23/23.
  - The package manifest passes 15/15.
  - All 26 pin and PRE-SELECT digests in `INPUTS.json` match.
  - `git diff --check` is clean.
- **Authority gate unchanged.** `binding` is byte-identical in logic. It refuses without the published dated
  author row, the matching note digest, an approved and signed note, a clean `code_commit` on main, the run ID,
  the threshold of 12 and the exact scope, or if a test-release row exists. The synthetic test still passes.
- **Tests.**
  - `test_trackp_p4_predict_only.py` gives 11 passed and 1 skipped. The skip is the Qwen single-forward test,
    because `torch` is absent here.
  - With the arms-freeze and phase-2 launch tests, the IDs are the same as on base `5766d5a0`: 3 failed and
    3 errors from `lightgbm`, and 3 skipped for `torch`.

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

**MINOR-A. The 0.001 dev-replay tolerance is unvalidated, and an exceedance is terminal for the arm under this
note.**
- **Why it may be too tight.** Phase 2 scored dev at batch 16. This run scores at batch 1, with bf16 weights.
  A GEMM's shape and reduction order can shift final-layer logits by around 1e-2. After the temperature, that
  can move a bin probability by more than 1e-3. No committed measurement bounds this.
- **Fail-safe.** An exceedance is a protocol STOP. It writes no prediction file and records the maximum error
  in the receipt. It does not permit a retry.
- **Fix.** Before signature, the coordinator should state the disposition path for an exceedance: for
  example, a new authorization at a stated looser bound, or batch-16 dev scoring in phase-2 order. Then a STOP
  on this check does not stall the freeze near the 20 Dec cut-off.

### NIT

1. `INFERENCE_PATHS` omits `r1/c3/train/metrics.py` (`apply_temperature`) and `r1/c3/arms.py` (`is_noop`). Both
   are byte-identical to `a951e25c` today, and the dev replay covers the full arms. Add them for completeness.
2. If `predictions.json` was written and the post-yield card check then fails, attempt 2 may still run. Its
   output is deterministic and both attempts are preserved, so this is harmless. Consider refusing attempt 2
   when attempt-01 holds `predictions.json`.
3. There is still no committed `verify_pin` mutation test (earlier NIT-4).

## What the author would sign

The note's SHA-256 cannot be fixed yet. The published note
`docs/r1/authorizations/trackp_p4_predict_only_20261208.md` is the draft text with three fields filled:
`approved: true`, `code_commit: <reviewed executable commit on main>` (for this package, `617017c1…` or the
reviewed merge carrying it), and `signed_by`. Its SHA-256 is computed on publication and pasted into the row.
The draft file as committed, unsigned, hashes to `e4154178fc2b97a7b7cec41db012d693c9a6be3d7e71694a57388d3b53629cab`.
The key block must keep:
- `run_id: trackp-p4-p2-a5-predict-20261208-a`;
- `inputs_manifest_sha256: 42b606768ab3ca975be4f0480760fd08db86ff669d1d70b7e32e86bc32762db8`;
- `scope: gate-source proposal features only; freeze before test label release`;
- `reporting_threshold_held_device_hours: 12`.

PLAN §10 row, the exact text the runner matches:

```text
| R1-P4-PHASE2-A5-PREDICT-ONLY | Use the signed P.4 phase-2 A5 predict-only authorization `docs/r1/authorizations/trackp_p4_predict_only_20261208.md` (sha256 `<signed-note-sha256>`). |
```

## What is authorized

One frozen-checkpoint inference pass for each of 13 A5-family arms under run `trackp-p4-p2-a5-predict-20261208-a`:
- **Arms.**
  - The full-population arms are A5 = Kev-4B pooled (attempt 02), Kev-0.8B pooled, Qwen3.5-0.8B Base
    Sweep 2 only, and Qwen3.5-4B Base pooled. Both Qwen arms use the LayerNorm+linear head.
  - The seven LONO folds hold out digits_mlp, openml_breast_w, openml_climate, openml_credit_approval,
    openml_ionosphere, openml_sonar and tabular_mlp. The two LOSO folds hold out MLAgentBench and MLGym.
  - Each arm uses exactly its pinned checkpoint and phase-2 temperature. There is no training, selection or
    calibration.
- **Inputs.** Features only: the Sweep 2 table `379b17ca`, the Sweep 2 ledger and root replay pinned by
  `EXTRACT.json` `82c76052`, the G.5 table `e00dcaaa` and P3 split v2. This includes test proposals.
  - The test ledgers' own search-seed outcomes are read for filtering and history only.
  - For the full-arm dev check, the hash-pinned phase-2 calibrated dev probabilities are also read.
  - No label, evaluation value or sealed reader is used.
- **Outputs.** 32,674 private 12-bin forecasts in 13 prediction files with exact counts. The four full arms are
  verified against phase-2 dev within 0.001. Raw native bin-token logits are written for the two Qwen arms.
  Every output is bound in a receipt.
- **Compute.** A planned 4.2–9.9 held device-hours, with a 12 held device-hour reporting threshold under
  R1-NO-TIMEOUT. It is not a stop.
- **Host.** `ucrtasl` (Ada), account `zli538`, the Track P venv, one RTX 6000 Ada per process.
- **Retries.** At most one retry per arm, and only after a recorded infrastructure STOP with verified card loss.
- **Freeze.** All artifacts are sealed and bound into the arms-frozen record before any test-label or
  evaluation release, and the runner refuses to run if a test-release row exists. No other release is
  authorized.

FINAL VERDICT: ACCEPTED WITH MINORS @ 617017c1a01421f293900448f6b01068c87dd82b
