# local/20261216-09 — P0 · §4A: bind the four policies to the real controller (tier 2) · after -07 and the LeadingOnes scorer (-08)

local/20261216-04 (00cad53e5): the components are technically ACCEPTED (donor bank, context model, ledger, analysis; 326 = 326 failing ids). They are not yet the live policies, so §4A cannot use them alone:

1. `SharedRuleLayer` wraps the OFFLINE rule (`rules.decide`, no verification). The design (reports/20261216-4a-design-ruling.md §2) fixes the OPERATIONAL A5 rule: filter, noise lookup, prior moments, index, price, posterior, retention AND verification access, four charged runs for the two paired two-seed repeats.
   Use the released controller class itself (`D3SidecarRuleController`) for F, M, X (and T), unchanged, and substitute only its prior: F = the sidecar forecast, M = the donor vector, X = the context forecast. Keep `SharedRuleLayer` for replay only and say so in its docstring.
2. Prove it: with equal supplied vectors, F, M and X give identical actions, verification requests, charges and keeps over a whole synthetic campaign; with one changed vector, the first difference is at that decision. Compare F against the released A5 path on the same synthetic campaign: identical.
3. The sidecar is called for the actual edit in M and X only for shadow records, after the action is sealed, and never visible to the policy or the proposer. A sidecar loss follows the released `SidecarLost` handling in every arm alike.
4. Ledger records before every action; LADDER through the released `LadderController` with the G2 constants.
5. Temperature 1.0392511862253513 is applied exactly once, on the non-inert bins.
Synthetic proposer and worker only. No model service, no real campaign. One matched full suite on the final code.

## Update 16 Dec, 05:45 — branch settled, read before starting

Donor support failed on the fine AND the collapsed map (coord/compute 8abd22ddf, `donor_support.json` a313d73e…; checked by the Coordinator). By the accepted design §3: **arm M is omitted, F−X is primary, X is the reduced model** (masked dropped-line count unavailable on 757/757 rows).
- Live arms are F, X and L; T only if the whole core already fits. Do not build a live M arm. Keep the donor code for the offline record, marked unused in live runs. No shadow donor calls.
- Fit command for reduced X: one script that reads the 757 Sweep 2 training rows through the same cleared reader, fits once (k = 20, shrinkage 10 as specified), writes the frozen model file and a receipt with digests. No score, no comparison, no tuning. Hand the command to Compute.
- The sidecar call for the actual edit in X stays a shadow record after the sealed action.
- The equality proof (point 2) now covers F and X.

## First: fix local/20261216-08 (be5e70eb), returned by the Coordinator

1. `exact_rule_metrics_for_cell` writes `context_gap_to_exact_informed = "0"` for the exact context rule. That is wrong wherever the exact informed rule earns more. It must be exact informed net minus exact context net. Compute all three gaps, hard-code none, and add a planted test on a fit-length cell with a strict straddle (there it equals a quarter of the gain spread).
2. Verify all four published files, `SHA256SUMS` included, and check SHA256SUMS against the listed digests (private `training.jsonl` and `fits.jsonl` digests come from the same file).
3. The formal command must not accept other values: remove `--bootstrap-draws` and `--replay-roots` from the CLI, and make the cleared entry refuse any grid, draws or roots other than the frozen ones. The test hooks stay in-process only.
4. `first_computation_utc` cannot be known when clearance is written. The scorer records its own start time before the first validation number and refuses if it is not later than the publication time in the clearance.
5. Write an intent file exclusively before the first validation number, a terminal record on success and on failure, and keep partial output. One attempt, no retry.
