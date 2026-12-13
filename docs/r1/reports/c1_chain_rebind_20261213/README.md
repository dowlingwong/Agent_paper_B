# C1 chain rebind preparation — label-free

Task: `local/20261213-03`. Base: current main `9e44891ca0d98675095dc4ad465e47160c8616fe`.
Proposed side branch: `local-20261213-03-c1-chain-rebind`. Immutable execution code pin: `63824c96380b4771e7bde3bff45a56aa063539bb`; later documentation-only commits are not execution inputs.

No C1 rate, test label, evaluation value, release or retry was read or run.

## Delivered preparation

- Compared all ten `c1_rates._code_bindings()` files between signed chain checkout `3c5d3597` and current main; see `dependency_comparison.json`.
- Restored only the signed sweep-2 `dataset.py` bytes on the side branch; kept current `release.py` for the signed T0-v1/T1-v2 row grammar and current `audit.py` because its probe-retry change is outside the chain-check path.
- Restored the accepted `r1/scripts/c1_chain_check_run.py` and its tests from the signed chain checkout.
- Focused tests: **84 passed** (`test_c3_c1_rates.py`, `test_c1_chain_check_run.py`, `test_c3_dataset.py`). Log: `focused.log`.
- Drafted unsigned `approved:false` decision `docs/r1/proposals/C1_CHAIN_REBIND_DRAFT_20261213.md` with options A/B/C and recommendation A.

## Pending execution

The 576-campaign replacement chain check requires the authorized Compute host and the existing train/dev data. Local has no SSH and did not attempt it. `COMPUTE_HANDOFF.md` gives the exact command, preconditions and required values-free return. The task remains pending until that receipt is independently reviewed and the unsigned row is filled.
