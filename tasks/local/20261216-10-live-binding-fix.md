# local/20261216-10 — P0 FIRST · fix the §4A live binding (tier 2) · returns local/20261216-09 (2a3937794)

Accepted from -09: released controller reused unchanged, live M refused, ledger before the action, LADDER, matched suite 326 = 326. Four points must change before any pilot.

1. **The temperature is applied twice.** The released A5 sidecar (digest a27ed3f1…, `r1/c3/d3/learned.py:177` `FrozenA5Loader`) already returns calibrated probabilities. `CalibratedSidecarPrior` scales them again, so F would not be the released A5.
   Remove the second scaling. F supplies the sidecar reply unchanged, in the policy and in every shadow record. The Coordinator's card -09 point 5 was misleading here.
   Add a test that runs known logits through `FrozenA5Loader._probabilities`, a local service and the F arm, and shows that the vector reaching the rule equals the released one exactly. Keep `apply_temperature_once` only if something offline needs it.
   Open question for Science, do not decide it: the temperature was fitted on the 11 non-inert bins, the released server scales all 12 logits, and offline calibration sets bin 0 to zero on material edits. The conditional 11-bin forecast is the same in all three. Only the factor (1 - bin 0) in the execution value differs. Record bin 0 in every F decision.
2. **X has no live predictor yet.** `make_x_arm` takes a `supply` callable that nobody provides. Write it: load `model.json` (digest checked), build the row from the live prompt state with the SAME parser as the fit, predict, return the vector. No second parser.
   Tests: for the same state text, the live row equals the training row field by field; changing the proposal alone leaves the X vector byte-identical (check whether the proposal length changes history truncation, and if it does, derive the history from the pre-action ledger in fit and live alike and say so); a missing field refuses.
3. **Shadows on both histories.** The accepted design §5 asks for F and X on both histories. Add the CPU shadow X on F campaigns, after the action is sealed. If a forecast is made at E2, shadow it there too.
4. **Campaign runner.** One entry that runs a single (start, arm) campaign from a frozen manifest, using the released harness path, resumable only as the infrastructure rule allows, with terminal records. Synthetic proposer, worker and sidecar in tests. No real campaign.
One matched full suite on the final code. Then hand Compute the reduced-X fit command again (nobody has run it; the fit waits for this commit).

Accepted besides: -08 scorer, -05 Paper C checks (rerun by the Coordinator: same output digest 737f3a80…, lengths 10, 20, 50 only), -03 A fold builder (6b6c4df94).

## Then: the missing half of -03 A

`kev_fold_inputs build` needs a rows bundle that no code produces. Write the `materialize` command: the cleared readers of `r1/c3/grouped_dev_audit.py` (allowlist before decode, `release.traindev_labels` with pinned receipts), the pinned prompt replay, the exact fields you listed, and refusal of any root outside the 72. Synthetic tests. Hand both commands to Compute in one report.
