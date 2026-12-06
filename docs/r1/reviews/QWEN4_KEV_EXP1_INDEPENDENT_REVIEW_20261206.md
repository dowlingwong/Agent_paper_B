# Qwen4 and Kev Exp 1 independent tier-E review

**ACCEPTED** at `5220e2bca9544642258c6ef3366e66c3095aca9e` for the
protocol, roster builder and scorer. Fresh independent reviewer
`review_exp1` did not author the unit. Seven focused tests passed
and the diff check against `1171f19f` passed. This file records the
independent review trail.

- At `5ff5c54f`, the reviewer refused arbitrary input reads,
  unfrozen prediction bytes, ambiguous Kev checkpoint choice,
  unbound exposure completeness and missing Sweep 1 train repeats.
- At `bf7ba59b`, the reviewer closed the digest, checkpoint,
  exposure and duplicate issues. A synthetic evidence-marker
  sentinel reproduced one remaining raw-path read before refusal.
- At `5220e2bc`, the reviewer verified the existing release-tree
  check was used before file reads and reran all seven focused tests.
  All blocking findings are closed.

The review covers implementation and synthetic checks. Before model
inference and scoring, Compute stages the exact release, table and
index/ledger inputs and both Seal → arm pin → Stage S trees, records
the dataset and checkpoint digests, freezes the real roster and
verifies the serving settings with a synthetic smoke. For scoring,
Compute returns hashed prediction outputs and its independent run
record. No real data or models were opened by the reviewer.
