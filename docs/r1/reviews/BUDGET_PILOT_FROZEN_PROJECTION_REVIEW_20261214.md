# Independent review — local/20261213-18 frozen exclusion validation

**Verdict: ACCEPTED — synthetic-only validation and desk projection.**

- Candidate: `004262fdb0748c6b6a5dbdb059768e2a577a5cb6`
- Base: `f852ed997`
- Scope: `r1/c3/budget_pilot.py`, `r1/c3/budget_pilot_batch.py`, and `r1/tests/test_budget_pilot_frozen.py`.

## Findings

No blocking issues found within the stated scope.

1. **No re-selection.** The frozen path verifies the exact byte pin and canonical representation, reads the existing assignment, and checks current exclusions without calling `build_manifest`, `_generator`, or a nonce search. The pre-freeze replay path now rejects a changed snapshot pin before rebuilding. A collision or stream mismatch stops rather than assigning a replacement.
2. **Stream validity.** Both cap streams are checked for each root, with 80 verification pairs and all three proposer revision positions per call. The formulas and arguments agree with the inspected harness (`campaign.py` verification indexing and `langgraph_manager.py` seed-key, budget-index, repetition and revision handling). F and S intentionally share each cap stream. The check covers 56 instances, 560 audits, 17,920 verification draws, 26,880 proposer positions and the master, requiring exactly 45,417 distinct seeds.
3. **Exclusions and pins.** The current inventory is pinned separately from the accepted assignment snapshot. The checker covers supplied prior D26 values, Paper B and pending half-open ranges, both pinned Paper C registries and the existing built-in exclusions. Inventory structure, completeness declaration and seed/range validation fail closed for the inspected cases. The accepted canonical byte pin binds the previously reviewed assignment; this is not a new review of nonce optimality.
4. **Privacy and projection.** The private assignment remains with the trusted checker. The projection constructs public fields explicitly, retaining root and cell order without copying audit draws, stream keys, verification tables, proposer draws, master, nonces or start hashes. The new path introduces no dispatcher, registry write or logging of private values.

## Checks performed

- Read the coordinator seed-block ruling and frozen-map handoff, inspected the complete candidate diff, relevant runner and projection code, synthetic fixtures, committed registry structure and matched harness seed formulas.
- `git diff --check f852ed997 004262fdb0748c6b6a5dbdb059768e2a577a5cb6` passed.
- Ran an isolated synthetic Python check with the specified interpreter and harness, disabling assignment and generator functions after synthetic construction. A non-overlapping half-open boundary passed; inclusion of the final proposer draw through Paper B, prior D26 or pending reservations stopped. Paper C pin drift and a deliberately altered final proposer draw also stopped.
- Inspected the new regression tests, including exact public projection, late overlaps across seed classes, canonical-byte and pin rejection, inventory gaps and stream drift. Did not run pytest; the matched suite is separate.

## Limits

Acceptance depends on independently trusted assignment and inventory pins and an actually complete, correctly interpreted external inventory. This code does not authenticate those inputs, discover missing reservations, or establish that the current harness and registry schemas are approved for production. No private assignment, credentials, sealed data, model, host or launch was accessed. No Git changes were made.

This review is not a live exclusion check, input-provider approval, registry authorization or production clearance. All launch-time STOP conditions remain in force.
