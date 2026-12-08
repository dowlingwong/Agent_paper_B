# local/20261208-01 — P.4 phase 2 addendum: A5-family predict-only package (Paper B mainline; prepares an author signature)

Arm pins merged on `main` `79340a7e` (Claude review `P4_PHASE2_ARM_PINS_CLAUDE_REVIEW_20261207.md` ACCEPTED WITH MINORS @ 3b801b50). Runbook
`DEEPTHOUGHT_T0_ARMS_RUNBOOK_20261123.md` II-P5 requires, for each A5-family arm (A5 kev-4b/pooled, the other Kev base, the Qwen controls, the 9
fold A5 arms — 13 arms), a predictions file `{"schema": "r1_c3_arm_predictions/v1", "predictions": {proposal_id: 12 probabilities}}` covering
**every gate-source proposal including test proposals**, at the frozen checkpoint and temperature, plus its PRE-SELECT A record, "produced by a
signed P.4 evidence phase whose code commit is on main". P.4 phase 2 wrote dev predictions only; no predict-only path exists. The checker
refuses a record without these files.

Prepare, for the author's signature (do not run anything on test proposals before a signed note and PLAN row exist):
1. A predict-only path (in the P.4 launcher or a sibling script): loads each pinned `best/` tree, verifies `best_tree_sha256`,
   `best_manifest.sha256`, `temperature_sha256` and the staged-weight digests from the merged pins, scores the gate-source proposal set
   (features/prompts only; **no labels are read or needed**), applies the frozen temperature, writes the predictions file and a receipt
   binding pin, inputs manifest and output hashes. Refuses any training, selection or calibration; refuses any label path. Tests.
2. The PRE-SELECT A records derived from the committed selections (no GPU).
3. Package: inputs manifest (which proposals; how test proposal features are read without labels — cite the sealed-reader rules and
   R1-T1-LABELS-UNSEAL scope), GPU estimate for 13 arms on Ada, a signed-note draft and a draft PLAN §10 row text for the author, and an
   explicit statement that the predictions are frozen before any test label is unsealed.
4. Fix arm-pin MINOR-2 (`launch.published_main` naming) and MINOR-3 (bind the Qwen bin-token readout definition at or before the arms-frozen
   record); NITs as convenient.
Full suite base vs merge; independent tier-E review. The coordinator then brings the signature item to the author.

## Review follow-up before the author signs (8 Dec 01:30; Claude review `review-20261208-a5-predict-only-claude` @ 51bee9c6: ACCEPTED WITH MINORS @ ee414a9b)
The note binds `code_commit`, so fix these **before** the signature item goes to the author:
1. **Dev replay check:** before sealing, compare the four full arms' dev-row vectors with the phase-2 calibrated dev predictions (hash-pinned by `calibrated/complete.json` `predictions_sha256`; no labels); stated tolerance (e.g. max |Δp| ≤ 1e-3, batch 1 vs 16 under bf16) and STOP on excess. Assert the inference modules are byte-identical to the phase-2 caller `a951e25c`.
2. **Retries:** create the output directory only after card/memory checks pass, record a stop class in the lease receipt, and define one infrastructure retry per arm (new attempt dir, before any model load or on card loss), mirroring R1-P4-PHASE2-RETRY-A, so a refusal does not permanently block an arm.
3. **Bin-token logits:** freeze the native Qwen bin-token logits from the same forward pass in a separate file (sealed with the predictions), so the secondary readout cannot be specified after test values are seen.
4. **T0 wording:** say plainly that test campaign ledgers include each proposal's own search-seed outcome (`val_score`, `delta_vs_best`) — not labels — cite the T0 basis and the A3 precedent.
5. **Coverage:** bind the committed A3 per-arm counts as expected totals (full 6,658; LONO 684/596/600/585/610/637/684; LOSO 541/1,105) and STOP on mismatch; note that runbook II.2 `set(P)==ids($T2)` covers Sweep 2 only (propose the runbook wording; do not edit the runbook).
6. **Note scope:** the signed-note draft names host, estimate/threshold, the 13 arms, stop rules and retry rule explicitly, plus a draft dated-heading prose + row for PLAN §10.
NITs as convenient. Full suite base vs merge; then the same Claude reviewer rechecks; then the coordinator brings the signature item to the author.

## Follow-up 2 before signature (8 Dec 02:40; Claude recheck `review-20261208-a5-predict-only-claude-recheck` @ c3db7cf6: ACCEPTED WITH MINORS @ 617017c1 — all six earlier MINORs closed)
**MINOR-A (must close before the author signs):** the 0.001 dev-replay tolerance is unmeasured; phase 2 scored dev at batch 16, this runner at batch 1 (bf16), and an exceedance is a no-retry protocol STOP. Fix by **scoring the dev-replay rows (and preferably all rows) at batch 16 in phase-2 order with the same padding/collation as the phase-2 caller**, so the replay is expected bit-identical or within bf16 noise; keep the 0.001 STOP. Add a `--dev-replay-only` mode that reads **dev rows only** (refuses any test feature path; writes nothing under the run's prediction dirs) so Compute can measure max |Δp| for the four full arms on Ada **before** signature, as train/dev-only development under the signed P.4 phase-2 note (no test proposal read). Record the measured max and set the tolerance from it with a stated margin in the note draft.
**NITs:** add `r1/c3/train/metrics.py` and `r1/c3/arms.py` to the identity list; refuse attempt 2 if attempt 1 wrote `predictions.json`; add a test of the checkpoint-verification refusals.
Do not commit files named as Claude reviews; reviews are routed by the coordinator. Full suite base vs merge; the coordinator then routes the recheck and a Compute dev-only measurement card.

## Follow-up 3 (8 Dec 03:00; Claude review @ 92f6e8c8 ACCEPTED WITH MINORS @ 28fc6676)
Small, before the signature item: (1) note draft states tolerance = min(0.001, max(10 × measured max, 1e-4)) with the measurement manifest digest; (2) at freeze assembly require the measurement's `dev_prompt_sha256` to equal the real run's replayed dev prompt digest (recorded check); (3) the note's measurement manifest SHA-256 covers each arm's prepare digest and receipt digest. Fill the measured values once Compute reports. Then D.3b prep (`local/20261208-02`) continues.

## Prepare in parallel (8 Dec 03:45)
Per the investigation (caa9b74f §6): prepare a runner change that reproduces phase 2 exactly for **all four arms** — either the exact phase-2 evaluation path or fixed Triton/fla kernel configs (to be determined by Compute's §5.2 probe), with the comparator unchanged (`114ed39e`) and the 0.001 ceiling kept. Do not merge a guess; wait for the probe result to fix the configs. Then four-arm re-measurement on a new card.

## Probe follow-up (8 Dec 04:30; review @ ff69458c ACCEPTED WITH MINORS)
Prepare (do not merge a guess) the kernel-config pinning hook (M2: pin l2norm and kkt_solve and any kernel whose config differs between legs, before the first forward), record `PYTORCH_CUDA_ALLOC_CONF` and the autotune trace in `complete.json` (M1/M3), tests for `gpu_check` and the env/-IB refusals (M4). Finalize once Compute's probe shows which configs reproduce the sealed logits.

## L1/L2 probe flags (8 Dec 05:10) — critical path
Add to the reviewed probe (`64e45a3e`, follow-up branch 3cfe36a5): `--batches` (score selected 16-row batches only), `--sweep one-at-a-time,pairs` (force a single config per setting-sensitive fla/Triton kernel listed in the probe autotune traces: `kernel.configs = [c]`, clear `kernel.cache`, before the first forward; compare bit-for-bit with sealed rows of batch 0; write `match.json`), `--pin <match.json>` (apply the configs for a full 371-row replay, `--passes 2`), and `--reference-logits-sha256`. Keep all existing isolation/refusal checks. Tests. The coordinator routes a fast review. Then the same pinning in predict-only for all four arms.

## L1/L2 fix required (8 Dec 05:20; Claude review `review-20261208-a5-l1l2-claude` @ 8b4403c5: NOT ACCEPTED @ 7a7c6897) — critical path, do first
**B1:** in fla-core 0.5.2, five of the six kernels have `@triton.heuristics` outermost (`chunk_local_cumsum_scalar_kernel`, `chunk_gated_delta_rule_fwd_kkt_solve_kernel`, `recompute_w_u_fwd_kernel`, `chunk_gated_delta_rule_fwd_kernel_h_blockdim64`, `chunk_fwd_kernel_o`); the module attribute is a `Heuristics` object and the `Autotuner` is at `.fn`; bare names are ambiguous (`recompute_w_u_fwd_kernel` in 4 modules, `chunk_fwd_kernel_o` in 2). Fix `sweep.discover` and `pin_kernel_configs`: (1) resolve by full module path (the review lists all six), (2) unwrap `Heuristics` via `.fn` until exactly one `Autotuner`, STOP otherwise, (3) test with a Heuristics-style wrapper and same-name decoys, (4) add `--discover-only` (build + resolve, no forward, ~0.005 device-h) to confirm on the host before L1. Minors: write FULL/TAIL assignments to `sweep.jsonl` (M1); count/stop on any autotune line in L2 outside the six (M3); require `FLA_CACHE_MODE`/`FLA_CONFIG_DIR` unset (M4); record tuning keys per batch in L2 (M5). The coordinator routes the re-review.

## A5 reproduced — integrate the pins (8 Dec 06:20) — critical path
Compute L1/L2 (merged on main `4dc0d2bd`): with the six FLA kernels pinned to `match.json` `8c982ea8…` (full + tail assignments), the frozen Kev-4B tree regenerates the sealed phase-2 logits `10251774…` bit-for-bit (371/371 twice, max |Δp| 0.0). The fallback is not needed.
1. Integrate kernel-config pinning into `p4_predict_only.py` for **every arm it runs** (13 arms): Kev-4B uses the L1 match; for the other arms record and pin the configs that reproduce their sealed phase-2 dev logits (the three full arms already replayed at 0.0 — capture their configs via discover/autotune trace, then pin; fold arms use the config of their base model/shape, stated in PROTOCOL). Pin before the first forward; STOP if any autotune line appears; record configs in receipts.
2. Tolerance per your formula from the re-measurement; the note draft states it.
3. Full suite base vs merge; the coordinator routes the review; then Compute re-measures the four full arms dev-only with pins.

## After the captures (8 Dec 07:00; kernel-pins review @ 4658c049 ACCEPTED WITH MINORS @ bd7c2189)
Bind the three captured `kernel-settings.json` records in `INPUTS.json` (new commit) once Compute publishes them; then Compute runs the pinned dev measurement for those three arms. Minors: m2 — freeze/PROTOCOL text states configs are evidenced only at dev shapes (B=16/NB=7 full, B=3/NB=2 tail) and that test and fold forecasts are pinned-config outputs, not phase-2 reproductions; m3 — production runs the all-card PID check after scoring.
