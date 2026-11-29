# E-SYN value of verification, development study

Task `local/20261129-17`, R1-PAPERC-ESYN-VERIFICATION-DEV. Desk base
`76f7d6055d4486c508dd6fe1e8d8dd135d088bef`. The approved finite world and
its review supply the seed mapping, actions and comparison. The proposal's published
revision already includes both review minors.
[Proposal](../PAPERC_E_SYN_VERIFICATION_VALUE_PROPOSAL_20261129.md) ·
[Proposal review](../../../docs/r1/reviews/PAPERC_E_SYN_VERIFICATION_VALUE_REVIEW_20261129.md)

Both policies observed the same exogenous proposals and shared caps, likelihoods, forecasts, ties
and per-action costs. The one-step reference uses the expected payoff change for the current keep
and the finite-budget price of additional runs under its current information. The sequential
policy branches on later signal delivery when pricing the continuation. The simulator charges
verification at request time and exposes the signal only at its delivery point. The terminal
scorer uses the private world state after the controller has finished. [Implementation](../../src/paperc/esyn/verification.py)

## Fixed-price NF/NI reduction

Both controls agreed on every action for all 32 paired seeds. At price 1/16, both keep C,
pass on verification, execute and keep D, and skip E; gain is 3/8 and gain minus charged
run prices is 1/4. At price 1/8, D ties and both skip it; gain is 1/4 and the priced
objective is 1/8. Both use three manager calls. The cap is four worker runs, with two used at
price 1/16 and one at price 1/8. The controls ran before the hard-cap settings.

## Hard-cap comparison

All eight settings use three worker-run credits and three manager calls per policy. The one-step
mean is 3/8 throughout. Each row enumerates the same 32 evenly weighted paired seed IDs. Counts
for D and E record changed execute or keep decisions. The current edit C is kept by both
policies on every seed. Changes at its opportunity are verification requests.

| Setting | Sequential mean gain | Paired mean difference | Changed requests / D / E out of 32 | Seeds with all decisions equal |
|---|---:|---:|---:|---:|
| q = 3/4, one run, before D | 9/16 | +3/16 | 32 / 16 / 16 | 0 |
| Cost two runs | 3/8 | 0 | 0 / 0 / 0 | 32 |
| Delivery before E | 1/2 | +1/8 | 32 / 32 / 16 | 0 |
| Delivery after E | 3/8 | 0 | 0 / 0 / 0 | 32 |
| q = 1/2 | 3/8 | 0 | 0 / 0 / 0 | 32 |
| q = 9/16 | 3/8 | 0 | 0 / 0 / 0 | 32 |
| q = 5/8 | 7/16 | +1/16 | 32 / 16 / 16 | 0 |
| q = 1 | 13/16 | +7/16 | 32 / 16 / 16 | 0 |

With immediate delivery at q = 3/4, the sequential policy uses E on positive signals and D
on negative signals. It gains 7/8 over the reference on 12 seeds, ties on 16, and loses 9/8
on four false positives. When the signal arrives after D's decision, the sequential policy
reserves its last run for E and loses another 1/8 relative to the reference on the 16 seeds
with a negative signal. The request ties at q = 9/16 and the shared rule passes. Cost two
uses all remaining runs, and delivery after E arrives after the last useful decision.

The exact finite distribution is the uncertainty description for each paired mean. Every seed
has weight 1/32, so there is no Monte Carlo error or sampling interval. The sign of the expected
difference is determined in this world. Individual paired gains can be negative and the
comparison gives no estimate for real workloads or other synthetic worlds.
[Exact distributions and counts](../../esyn/verification_value_20261129/summary.json)

## Recorded run

The desk ran exactly 320 pairs and 640 trajectories with no real node, model, GPU, or external
data. The generator accepts a fresh output directory and uses only the Python standard library.

```bash
PYTHONPATH=paperC/src python -B -m paperc.esyn.verification NEW_OUTPUT_DIR
```

The public traces contain the synthetic pair ID, charged actions, decisions, delivered
observations and budget status. The test recomputes the paired histogram from these traces
and the written seed law without running a second study. The three focused tests cover the
fixed-price ties, budget and delivery effects, and every trace's pairing, timing and spending.

| Output | SHA-256 |
|---|---|
| [Summary](../../esyn/verification_value_20261129/summary.json) | `4cce14b6e871cae47041b9307ed9ceee558cd890333881ac97d03b90b92ab780` |
| [Paired traces](../../esyn/verification_value_20261129/traces.jsonl) | `39c09f8f7cfbb5d8c702aab9ee67177aee923c36981e1c399de4bcffbcf42011` |
