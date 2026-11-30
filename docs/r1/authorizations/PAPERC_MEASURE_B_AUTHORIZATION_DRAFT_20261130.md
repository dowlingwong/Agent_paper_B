# Paper C measurement (b) authorization draft

Task `local/20261130-01`. Desk base `2872041548bc27bfe69e40d4bc27eb10692fe5ff`.
Scope follows R1-PAPERC-MEASURE-FIRST (b), R1-PAPERC-ROWS-CONFIRMED and the
[reviewed runbook](../../../paperC/docs/PAPERC_MEASURE_B_RUNBOOK_20261127.md).
For the author, the recommendation is the Track X pick with thinking off and
the 12-root roster and compute caps below. The exact spec needs review before signature.

```text
task: local/20261127-19b
approved: false
paper_commit: d6ac990dc449dad9262a27260a760b5a30a0b4cf
spec_sha256: <pending: reviewed bound run spec>
proposer: gemma4_31b
review_path: docs/r1/reviews/PAPERC_MEASURE_B_REVIEW_20261127.md
review_sha256: 06ec30c48ecb800ac3b32d6e92657305438366e5d22467cfcbaccb65f49d68e3
signed_by: <pending: author>
```

Use the exact independently reviewed paper commit, merged at `c3cc155d1`, and
the clean harness `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`
(R1-PAPERC-HARNESS-PIN-SET). Use the classified Sweep 1 provenance in
[measurement (a)](PAPERC_MEASURE_A_AUTHORIZATION_DRAFT_20261130.md) as historical
context. This run starts new campaigns from the pinned harness defaults and
uses the same frozen C1 noise and regret source. It uses no Paper B audit partition.

Assign seeds 62,000–62,005 to `digits_mlp` and 62,006–62,011 to `tabular_mlp`.
The current registry, historical sweep, declared and reserved D.3 ranges and D.3
verify seeds were checked. The current registry SHA-256 is
`15ed0260952ace21c635c4c06dadbbe3bf41c8a4a557f9cce30f8842c495f0f9`.
The proposed worker/instance extension `paperc_guarded_first_instances` has
half-open bounds [62,000, 62,012) and awaits author approval and publication.
Each root uses ten fresh joint train/split seeds beginning at
10,901,000 + 10 × (root seed − 62,000), ending at 10,901,119 for the last root.
This block is disjoint from measurement (a) and the E-SYN nominal audit labels.

Charge one separate start evaluation per root at its campaign seed and require
its finite validation metric as the initial incumbent. Trial one and subsequent
keeps require strict improvement, with append-only summary memory. Cap each
root at 20 charged candidate runs, 80 proposer calls and 40 raw proposal indices.
The population bounds are 12 starts, 240 candidate-run charges, 960 proposer
calls and at most 2,520 fresh seed executions (21 distinct configurations per
root × 10 seeds × 12 roots). The CPU workers run on deepthought, at most 16
with at least ten of forty logical CPUs free. The proposer calls require a
reviewed backend. Compute binds its approved placement, model digest, endpoint,
transport, temperature, schema and thinking-off server record in the handoff.
Bind the worker fingerprint and published registry SHA-256 in the spec too.
The earlier Sweep 1 4,660-run, 16-worker B.2 receipt gives about 4 worker-slot
hours as an upper-population planning estimate for 2,772 evaluations at the same
throughput. It excludes proposer latency and staging. Compute must confirm
the scratch and output estimates, free space, worker count and lease.

For each root, seal the spec, start record, first comparison, ledger and events,
kept-edit replay, terminal snapshot, runtime fingerprints, counts and matched
fresh audit rows. Report trial-one acceptance, paired terminal gain, retained
increments and audit coverage per node. Using the same scale and frozen C1
regret, the stakes floor is met if median retained increment is at least 0.5 σ_d
**or** median C1 decision regret is at least 0.1 σ_d. This development readout
informs the later R1-PAPERC-CORE decision.

After the coordinator publishes the registry extension and
`docs/r1/authorizations/paperc_measure_b_20261127.md` with its exact digest in
R1-PAPERC-MEASURE-B-LAUNCH, verify published refs and run from the clean reviewed
code checkout using a fresh attempt path per root.

```sh
PYTHONPATH=paperC/src python -m paperc.guarded_first_accept --paper "$PAPER" \
  --spec "$SIGNED_SPEC" --node "$NODE" --seed "$SEED" --out "$OUT" --scratch "$SCRATCH"
```

Preserve the scene and report a STOP for an invalid start, seed/runtime or
roster mismatch, a first comparison against the wrong incumbent, a kept tie,
inconsistent charging or failed audit. The coordinator presents the proposer,
budgets, seed extension and exact launch checks in one author decision, alongside
measurement (a). Review and publish each note separately.
